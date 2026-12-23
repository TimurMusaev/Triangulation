"""Inspect one synchronized recording. Use broadband test sounds to check wiring.

Positive lag i->j means the event reached j later than i. No bearing, position,
or insect classification is inferred. The default spacing is only valid for
the stock bar or ideal regular tetrahedron. See README.md for examples.
"""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.fft import next_fast_len, rfft, irfft
from scipy.io import wavfile

SPEED_M_S = 343.0
RATE = 48000


def sweep(fs=RATE):
    t = np.arange(round(.12 * fs)) / fs
    return .15 * signal.chirp(t, 400, .12, 6000) * signal.windows.tukey(t.size, .12)


def chirp_track():
    track = np.zeros(8 * RATE)
    event = sweep()
    for k in range(1, 8):
        track[k*RATE:k*RATE+event.size] = event
    return track


def synthetic():
    a = chirp_track()[:2*RATE]
    b = np.concatenate((np.zeros(6), a[:-6]))
    return RATE, np.column_stack((a,b))


def normalized(a):
    if a.dtype == np.uint8:
        return (a.astype(float) - 128) / 128
    if np.issubdtype(a.dtype, np.signedinteger):
        return a.astype(float) / float(-np.iinfo(a.dtype).min)
    if np.issubdtype(a.dtype, np.floating) and np.isfinite(a).all():
        return a.astype(float)
    raise ValueError('Expected finite PCM or floating-point WAV samples')


def read_clip(path, ids, start, duration):
    fs, raw = wavfile.read(path)
    if raw.ndim != 2 or min(ids)<1 or max(ids)>raw.shape[1] or len(set(ids))!=len(ids):
        raise ValueError('Select distinct existing channels from a multichannel WAV (numbered from 1)')
    if start<0 or duration<=0 or fs<8000:
        raise ValueError('Expected a non-negative start, positive duration and rate of at least 8 kHz')
    lo = round(start*fs)
    block = raw[lo:lo+round(duration*fs),np.array(ids)-1]
    if len(block)<round(.025*fs):
        raise ValueError('Choose a section with at least 25 ms of data')
    return fs, normalized(block)


def estimate(a, b, fs, spacing_mm):
    """Diagnostic GCC-PHAT for a broadband transient. Return lag in samples and a status.

    Inspect a wider delay range first so wiring/timing faults do not get forced
    onto a physically possible delay. Thresholds are experimental, not confidence.
    """
    if not (spacing_mm>0 and np.isfinite(spacing_mm)):
        raise ValueError('Spacing must be positive and finite')
    x, y = a-np.mean(a), b-np.mean(b)
    if min(np.std(x), np.std(y)) < 1e-9:
        return None, 'silent or DC channel'
    if np.array_equal(a,b):
        return None, 'identical samples, check for a duplicated channel'
    n = next_fast_len(2*len(x)-1)
    win = signal.windows.tukey(len(x), .1)
    z = rfft(y*win,n)*rfft(x*win,n).conj()
    mag = np.abs(z)
    high = np.max(mag)
    if high < 1e-20:
        return None, 'no common signal'
    # Avoid normalizing inaudible frequency bins into full-scale noise.
    active = mag > high*1e-4
    hz_per_bin = fs/n
    if np.count_nonzero(mag > high*.01)*hz_per_bin < 350:
        return None, 'narrow spectrum, try a broadband chirp'
    z[~active] = 0
    z[active] /= mag[active]
    corr = irfft(z,n)
    bound = spacing_mm * fs / (1000*SPEED_M_S)
    search = min(len(x)-1, int(np.ceil(max(bound*2, fs*.002))))
    lags = np.arange(-search,search+1)
    values = corr[lags % n]
    k = int(np.argmax(values))
    lag = float(lags[k])
    if k==0 or k==len(lags)-1 or values[k]<=0:
        return None, 'no clear peak in search window'
    left, peak, right = values[k-1:k+2]
    denom = left-2*peak+right
    if denom < 0:
        lag += .5*(left-right)/denom
    if abs(lag)>bound+.5:
        return lag, 'outside expected delay, check spacing and synchronization'
    # Exclude the main lobe before looking for competing peaks.
    mask = np.abs(lags-lag)>max(3,fs*.00015)
    competitor = np.max(values[mask],initial=0)
    if competitor > .8*peak or peak < .1*(2*active.sum()/n):
        return lag, 'weak or competing peaks, repeat with a clean chirp'
    return lag, 'candidate'


def spectrogram(path, x, ids, fs):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    nwin = min(round(fs*.05),len(x))
    fig,axes = plt.subplots(len(ids),1,figsize=(10,2.15*len(ids)+.75),
                            sharex=True, sharey=True, layout='constrained')
    for i,ax in enumerate(axes):
        f,t,s = signal.stft(x[:,i], fs=fs, window='hann', nperseg=nwin,
                            noverlap=round(.8*nwin), boundary=None, padded=False)
        take = f<=4000
        z = 20*np.log10(np.maximum(1e-8, np.abs(s[take])))
        im=ax.pcolormesh(t,f[take],z,shading='nearest',vmin=-105,vmax=-30,cmap='magma')
        ax.set_ylabel(f'Mic {ids[i]}  (Hz)')
    axes[-1].set_xlabel('Seconds from selection start')
    fig.colorbar(im, ax=axes, label='STFT magnitude (dB relative to 1)')
    fig.savefig(path,dpi=140)
    plt.close(fig)


def main():
    p = ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--wav', type=Path, help='One multichannel PCM WAV')
    mode.add_argument('--demo', action='store_true', help='Two simulated channels, channel 2 six samples later')
    mode.add_argument('--make-chirp', type=Path, help='Write a mono playback WAV with seven test sweeps')
    p.add_argument('--channels', type=int, nargs='+', default=[1,2], help='Two or four channels, counted from 1')
    p.add_argument('--spacing-mm', type=float, default=80.0, help='Common port-to-port spacing')
    p.add_argument('--start',type=float,default=0,help='Skip this many seconds of the input WAV')
    p.add_argument('--duration',type=float,default=8,help='Analyze up to this many seconds')
    p.add_argument('--plot',type=Path,help='Save one spectrogram per channel in a single PNG')
    opt=p.parse_args()
    if opt.make_chirp:
        if opt.make_chirp.suffix.lower()!='.wav' or opt.make_chirp.exists():
            p.error('Choose a new .wav filename for the playback sound')
        wavfile.write(opt.make_chirp,RATE,np.round(chirp_track()*32767).astype(np.int16))
        print(f'Wrote {opt.make_chirp}. Play on one speaker at low volume.')
        return
    if not np.isfinite(opt.spacing_mm) or opt.spacing_mm<=0:
        p.error('Spacing must be positive and finite')
    if opt.plot and (opt.plot.suffix.lower()!='.png' or opt.plot.exists()):
        p.error('Choose a new .png filename to avoid overwriting an existing file')
    ids = opt.channels
    if opt.demo:
        fs,x = synthetic()
        ids = [1,2]
        print('Synthetic test. Expected lag +6 samples.')
    else:
        if len(ids) not in [2,4]:
            p.error('Provide two or four channel numbers')
        try:
            fs,x=read_clip(opt.wav,ids,opt.start,opt.duration)
        except (OSError, ValueError) as exc:
            p.error(str(exc))
    bound=opt.spacing_mm*fs/(1000*SPEED_M_S)
    print(f'{fs} Hz | {len(x)/fs:.3f} s | {opt.spacing_mm:g} mm | physical limit ±{bound:.2f} samples')
    for i,channel in enumerate(ids):
        rms = np.sqrt(np.mean(x[:,i]**2))
        db = 20*np.log10(max(rms,1e-12))
        pk = np.max(np.abs(x[:,i]))
        print(f'Ch {channel}: RMS {db:.1f} dBFS, peak {pk:.5f}' + (' (near clipping)' if pk>=.999 else ''))
    for i,j in combinations(range(len(ids)),2):
        lag,status = estimate(x[:,i], x[:,j], fs, opt.spacing_mm)
        msg = 'unknown' if lag is None else f'{lag:+.2f} samples ({lag*1e6/fs:+.1f} us)'
        print(f'{ids[i]} -> {ids[j]}: {msg} | {status}')
    if opt.plot:
        spectrogram(opt.plot,x,ids,fs)
        print(f'Saved {opt.plot}')

if __name__=='__main__':
    main()
