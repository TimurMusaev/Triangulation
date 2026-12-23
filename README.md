# Triangulation · acoustic bench prototype

Use two INMP441s and your Raspberry Pi 4 to answer two questions first. Can both microphones hear the same faint sound? Does moving a speaker left and right reverse the measured time delay?

This kit includes an offline audio diagnostic, a mono test sound, CAD, printable parts, and a plan for a four-mic experiment. It does not yet classify insects or estimate a live 3D position. The printed geometry and capture paths have not been tested on your hardware.

![Two-mic bar, four-mic frame and detachable Raspberry Pi case tray](docs/Array_layout.png)

## 1. Run the software test in VS Code

Open the extracted **Triangulation** folder in VS Code. Use the integrated terminal in this directory. Python 3.10 or newer is a good starting point.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe check_audio.py --demo --plot recordings/demo.png
```

**Raspberry Pi OS Lite, 64-bit**  
Use a spare card or back up the existing card before installing an OS. The distro packages avoid lengthy builds on the Pi.

```bash
sudo apt update
sudo apt install alsa-utils python3-numpy python3-scipy python3-matplotlib
python3 -m unittest discover -s tests -v
python3 check_audio.py --demo --plot recordings/demo.png
```

Expected result on either system is **+6.00 samples (+125.0 µs)**. Positive means the second mic heard the sound later. The script protects existing plot files. Pick a fresh PNG name to repeat a plot. The demo and unit tests use simulated data.

## 2. Wire one stereo pair

Use the [INMP441 datasheet, pp. 8–12](https://invensense.tdk.com/wp-content/uploads/2015/02/INMP441.pdf#page=11), [Pi header map](https://pinout.xyz/) and [Adafruit stereo guide](https://learn.adafruit.com/adafruit-i2s-mems-microphone-breakout/raspberry-pi-wiring-test). Adafruit uses a different breakout. Match signal names on your boards, never the physical order of pins on a photo. These instructions assume standard I²S breakouts with exposed L/R select. Check for fixed solder jumpers before strapping L/R.

Unplug power before wiring and use short jumpers. Use the multimeter on an unpowered circuit to check continuity, split breadboard rails and unintended shorts. Power the microphones at **3.3 V**. Keep 5 V away from the mics and GPIO.

| INMP441 marking | Mic 1, left | Mic 2, right | Pi 4 physical header pin |
|---|---|---|---|
| VDD or 3V3 | 3.3 V | 3.3 V | 1 |
| GND | Ground | Ground | 6 |
| SCK or BCLK | Common bit clock | Same | 12, GPIO18 |
| WS or LRCLK | Common word clock | Same | 35, GPIO19 |
| SD or DOUT | Shared serial data | Same | 38, GPIO20 |
| L/R or SEL | Ground | 3.3 V | 6 for mic 1, 1 for mic 2 |

**WS and L/R do different jobs.** WS changes continuously. L/R stays high or low. A pair shares a data wire because the microphones drive alternate slots. Two microphones on the same wire with identical L/R settings can electrically contend. If the breakout exposes CHIPEN, follow the datasheet to enable it.

- Check whether the modules already include a 100 nF ceramic bypass capacitor per microphone and a 100 kΩ pull-down from shared SD to ground per data line. Add missing components close to the boards. An external analog preamp or ADC is unnecessary.
- If loose headers came in the bag, use a soldering iron and solder or a secured connector. Use removable tape to hold the boards and strain-relieve the wires. Keep adhesive, dust and air jets away from the acoustic holes.
- A ruler, masking tape and a phone speaker are enough for your first trial. A caliper helps for CAD. A logic analyzer with I²S decoding is optional if timing is suspect.

## 3. Record two channels

The [Pi 4 PCM peripheral](https://datasheets.raspberrypi.com/bcm2711/bcm2711-peripherals.pdf#page=113) handles a stereo pair directly. Check the overlay on your installed OS with `dtoverlay -h googlevoicehat-soundcard`. The Adafruit procedure documents Bookworm and Bullseye. Check for conflicting audio HAT settings before continuing. On Bookworm and newer OS layouts, back up `/boot/firmware/config.txt`, then add this line once in an active `[all]` section and reboot. Earlier releases may use `/boot/config.txt`.

```ini
dtoverlay=googlevoicehat-soundcard
```

Run `arecord -l` to identify the capture card and device. The commands below use card **1**, device **0** as an example. Replace these numbers with yours. Start recording, then play the included **test_chirps.wav** through one phone speaker at modest volume. Hold it still for each recording. The file has seven 120 ms sweeps, one per second, from 400 Hz to 6 kHz.

```bash
arecord -l
arecord -D hw:1,0 -c 2 -r 48000 -f S32_LE -t wav -d 12 recordings/center.wav
python3 check_audio.py --wav recordings/center.wav --duration 12 --plot recordings/center.png
```

Start each capture with about a second of quiet to allow the clocks and microphones to settle. Use new filenames for subsequent captures. For a single chirp, select a short section around it with `--start 2.8 --duration 0.6`, adjusting the time using your plot. The diagnostic analyzes one fixed source per selection. For failures, inspect [ALSA hardware parameters](https://manpages.debian.org/bookworm/alsa-utils/arecord.1.en.html) with `arecord -D hw:1,0 --dump-hw-params -c 2 -r 48000 -f S32_LE -d 1 -t raw /dev/null`. Avoid software channel duplication, mixing, resampling, independent gain control and noise suppression for timing measurements.

| Speaker placement | Expected delay from mic 1 to mic 2 |
|---|---|
| Centered, equal distance from both ports | Near zero |
| Closer to mic 1 | Positive |
| Closer to mic 2 | Negative |
| Far to one side along the line of the mics | Up to about 11.2 samples either way at 80 mm and 48 kHz |

The physical limit in samples is `spacing_m × sample_rate / 343` at about room temperature. One sample corresponds to about 7.15 mm of **path difference**. Position error depends on geometry, sound and reflections. A two-mic lag by itself cannot specify a unique direction in space.

**First checkpoint.** Use the [trial log template](docs/trials.csv) to record five trials at each of the three main positions. Aim for a center error within one sample and the correct sign in at least four of five side trials. These are suggested bench targets. Test after a restart too. If the center offset persists, swap the boards and repeat. If the trace is identical or silent, inspect channel select, power, clock and card selection. If peaks jump, shorten wiring and retry away from walls or a bare tabletop.

## 4. Establish the usable distance before buying hardware

Record 10 seconds of ambient sound. Compare it with a fixed-volume playback of a mosquito clip at 5, 10 and 20 cm, measuring from the speaker to the midpoint of the pair. Look for the same moving fundamental and harmonics on both spectrograms. Repeat at the same volume with a fan and other common background sounds. Keep the Pi ventilated and physically separate if the case fan interferes.

[Oxford HumBugDB](https://humbug.ox.ac.uk/article/neurips) provides examples for detection work. A replayed recording tests the signal path but its loudness depends on your speaker. Confirm real-world range with naturally occurring sounds before extrapolating. In [Mukundarajan et al., eLife, Fig. 2E](https://pmc.ncbi.nlm.nih.gov/articles/PMC5663474/), the phones tested picked up a tethered mosquito at roughly 5–10 cm under their conditions. These numbers do not predict the performance of an INMP441.

For the 80 mm regular tetrahedron, its center is **49 mm** from every port. If a real buzz is only detectable within 50 mm of one microphone, the region audible to all four will be tiny. Try a smaller spacing on cardboard before reprinting. A smaller array trades timing resolution for a larger common listening region.

## 5. Move to four microphones

See the [hardware and assembly notes](docs/build.md) for the USB interface, CAD parameters, optional tray and exact channel assignments. The [research and test plan](docs/experiments.md) explains how to use all six pairs, when range is ambiguous, and what to ask Codex to implement next. Leave the fifth microphone as a spare until the four channels are calibrated.

Keep the output on a plot or camera overlay. An automatic open-beam laser can expose people or pets to a direct or reflected beam. The [FDA explains the eye hazard](https://www.fda.gov/consumers/consumer-updates/laser-toys-how-keep-kids-safe).

