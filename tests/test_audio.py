"""Deterministic offline wiring and signal checks. No audio input required."""
import unittest
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.io import wavfile

from check_audio import RATE, estimate, read_clip, synthetic, normalized


class Audio(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(91)
        self.a = .05 * self.rng.standard_normal(4096)

    def test_chirp_sign(self):
        fs, x = synthetic()
        for a,b,expected in [(0,1,6),(1,0,-6)]:
            t,status = estimate(x[:,a], x[:,b], fs, 80)
            self.assertEqual(status,'candidate')
            self.assertAlmostEqual(t,expected,places=2)

    def test_fractional_delay(self):
        f = np.fft.rfftfreq(len(self.a))
        # Fractional delay in a synthetic, periodic, oversampled reference band.
        spec = np.fft.rfft(self.a) * (f<.25)
        a = np.fft.irfft(spec)
        b = np.fft.irfft(spec*np.exp(-2j*np.pi*f*3.38))
        t,status = estimate(a,b,RATE,80)
        self.assertEqual(status,'candidate')
        self.assertLess(abs(t-3.38),.1)

    def test_8channel_wav(self):
        shifts=[0,4,-3,7]
        audio=np.column_stack([np.roll(self.a,shift)+self.rng.normal(0,.0001,len(self.a))
                               for shift in shifts]+[np.zeros_like(self.a)]*4)
        with TemporaryDirectory() as folder:
            path = Path(folder)/'test.wav'
            wavfile.write(path, RATE, (audio*2**31).astype(np.int32))
            fs,x=read_clip(path,[1,2,3,4],0,1)
            self.assertEqual(x.shape,(4096,4))
            self.assertLess(np.max(np.abs(x-audio[:,:4])),1e-8)
            for i,j in combinations(range(4),2):
                t,status=estimate(x[:,i],x[:,j],fs,80)
                self.assertEqual(status,'candidate')
                self.assertAlmostEqual(t,shifts[j]-shifts[i],places=2)
            with self.assertRaises(ValueError):
                read_clip(path,[1,9],0,1)
            with self.assertRaises(ValueError):
                read_clip(path,[1,1],0,1)

    def test_diagnostic_flags(self):
        zero=np.zeros_like(self.a)
        for b,flag in [(zero,'silent'),(self.a,'identical'),(np.roll(self.a,30),'outside')]:
            self.assertIn(flag,estimate(self.a,b,RATE,80)[1])
        tone = np.sin(2*np.pi*500*np.arange(RATE)/RATE)
        self.assertIn('narrow',estimate(tone,np.roll(tone,3),RATE,80)[1])

    def test_center_and_lower_rate(self):
        b = .5*self.a+self.rng.normal(0,.00001,len(self.a))
        lag,status=estimate(self.a,b,44100,80)
        self.assertEqual(status,'candidate')
        self.assertLess(abs(lag),.02)

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            normalized(np.array([np.nan,0.5]))

if __name__ == '__main__':
    unittest.main()
