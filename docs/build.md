# Four-channel hardware and printed parts

## Capture one sample clock across four mics

The Pi 4 has one conventional PCM data input. Mics 1 and 2 take its two slots. Mic 3 needs a second data input, so the extra hardware for the third mic can also support a fourth. Use two stereo data wires with the **same** bit clock and word clock. Two unsynchronized USB sound cards can drift even when both are nominally set to 48 kHz.

My first choice for reusing the four modules without firmware development is the [miniDSP MCHStreamer Lite](https://www.minidsp.com/products/usb-audio-interface/mchstreamer-lite). The manufacturer listed it at USD 95 when checked. Its I²S clocking, 3.3 V logic and Linux USB audio support match the requirements on paper. I have not tested this combination. Check the actual board revision, harness orientation and installed firmware. The [manual](https://www.minidsp.com/images/documents/MCHStreamer%20User%20Manual.pdf#page=20) covers power in §2.4, pin numbering and clock timing in §2.5, and I2S_TOSLINK in §3.4. The supplied harnesses use 2 mm headers. Allow for adapting the free ends to your breadboard. Check whether you also need a mating connector or wire for the J3 power pins.

**Use this map only with the Lite and I2S_TOSLINK firmware.** Shut down and disconnect power first. Disconnect the Pi GPIO connections from all of the microphones. The Lite becomes the only clock source, and USB connects the Lite to the Pi. Keep the Pi and Lite 3.3 V supply rails separate. With the mics disconnected, confirm the 3.3 V supply against ground with your multimeter before attaching them. Run at 48 kHz. Higher rates such as 96 kHz exceed the INMP441 clock specification. At 48 kHz, BCLK is 3.072 MHz. A multimeter cannot verify this digital timing.

| Lite connector | Signal | Microphone connection |
|---|---|---|
| J3 pin 2 | 3.3 V output | All VDD, plus L/R on mics 2 and 4 |
| J3 pin 1 or J1 pin 11 | Common ground | All GND, plus L/R on mics 1 and 3 |
| J1 pin 10 | BCLK | All SCK |
| J1 pin 12 | LRCLK | All WS |
| J1 pin 2 | Data in, channels 1 and 2 | SD from mics 1 and 2 only |
| J1 pin 4 | Data in, channels 3 and 4 | SD from mics 3 and 4 only |

Leave MCLK disconnected. Use the two separate SD pull-downs if absent from your modules. Keep clock and data runs short, route grounds alongside them and avoid long breadboard stubs. Place the interface near the array and use USB for the longer connection to the Pi.

The Lite exposes **eight input channels** in this mode. Use native capture and select the first four in software. Recheck `arecord -l` after connecting USB. Card 2 and device 0 are examples. Confirm the supported PCM container with `--dump-hw-params`. An S32_LE container can carry 24 useful bits.

```bash
arecord -l
arecord -D hw:2,0 --dump-hw-params -c 8 -r 48000 -f S32_LE -d 1 -t raw /dev/null
arecord -D hw:2,0 -c 8 -r 48000 -f S32_LE -t wav -d 12 recordings/four.wav
python3 check_audio.py --wav recordings/four.wav --channels 1 2 3 4 --duration 12 --plot recordings/four.png
```

If the hardware lists a different native format, use that format. Check the four channel identities by playing a quiet chirp near each microphone in turn. Before mounting, cluster the ports side by side and put a speaker broadside to the group. Repeat after power cycles to look for offsets between pairs. After mounting, compare the six measured lags to the calculated differences for known speaker positions. At 48 kHz, 8 channels in 32-bit containers generate about 92 MB per minute. Short captures are practical on a 32 GB card.

**Firmware alternative.** [PJRC's Teensy 4.0/4.1 hardware](https://www.pjrc.com/teensy/techspecs.html) can receive multiple stereo data streams on one I²S peripheral. This is a lower-cost development route if you want to implement synchronized capture, sample buffering, multichannel transfer and loss detection. A stock development board alone does not expose four channels to ALSA.

## Print the fixtures

![Nominal mounting positions](Array_layout.png)

Use [OpenSCAD](https://openscad.org/) to edit [array.scad](../cad/array.scad) and [Bambu Studio](https://github.com/bambulab/BambuStudio) to slice the supplied binary STL files. [FreeCAD](https://www.freecad.org/features/) is a good option for drawing a custom case or clip from measured sketches. Keep the editable source for future changes. All dimensions below are in millimeters.

| File | Print count | Purpose |
|---|---:|---|
| [bar.stl](../prints/bar.stl) | 1 for stereo | Two open pads with 80 mm centers. Try just this first. |
| [base.stl](../prints/base.stl) | 1 for four mics | Three base pads and two upright posts, printed as one piece |
| [cap.stl](../prints/cap.stl) | 1 for four mics | Seat for the fourth mic. Print flat, flip, then slide the sockets onto the posts. |
| [tray.stl](../prints/tray.stl) | 1 optional | Strap the existing Pi case to the tray through the four slots. |
| [link.stl](../prints/link.stl) | 1 optional | Connect either the bar or the base to the tray. |

1. Measure your case footprint, mic PCB, port offset, solder joints and header clearance. Each pad has a 32 × 26 footprint with a 9 mm center opening and two 13 × 2.8 strap slots. The center opening is for clearance and alignment. Face the actual sound inlet toward open air and keep the acoustic path short. If connectors hit the pad, use identical small insulating edge spacers or adjust the design.
2. Use the bar for a low-cost fit check. A Bambu A1 starting profile for indoor PLA is 0.20 mm layers and three walls. Import in millimeters at 100%. Use the supplied print orientation. The parts are designed for printing without supports. Check the slicer preview, especially the two cap sockets. No parts have been physically test-printed.
3. Fasten the PCB edges with thin removable tape or soft ties. Keep any straps clear of the sound inlet. Seat the cap fully. Its nominal clearance is 0.30 per side. Keep wire strain off the cap. Mark the actual port positions and measure them after assembly.
4. The tray assumes up to **104 × 72** for the cased Pi. Use two straps up to 10 wide and check fan, GPIO and cable access. For the optional link, leave an 8 mm gap between the two tab ends. Lay the link on top and align all four holes. Use four M3 × 12 screws and nuts. Add rubber feet under both parts to clear the fasteners and prevent rocking. If fan noise reaches the microphones through the frame, leave the link off.
5. In OpenSCAD, set `part` to one printable item. The default `layout` is an assembled preview. Change `edge`, `case_x`, `case_y`, `window_d` or `clearance` as needed, render with F6 and export STL. To regenerate all five from the current defaults, run `python3 cad/export.py` from the project root with the OpenSCAD executable on your PATH or set the `OPENSCAD` environment variable to its full path. Rerun the tests. The diagram represents the supplied defaults.

## Array coordinates

With the tray behind the mics, +x points right, +y toward the tray and +z up. The origin is the center of the lower triangle in the plane of its three ports. For a regular tetrahedron with edge length `d`, use `r = d / √3` and `h = d × √(2/3)`. The table assumes identical mounting offsets at all four seats.

| Mic | Pair and slot | x | y | z |
|---|---|---:|---:|---:|
| 1 | A left | −40.00 | −23.09 | 0 |
| 2 | A right | 40.00 | −23.09 | 0 |
| 3 | B left | 0 | 46.19 | 0 |
| 4 | B right | 0 | 0 | 65.32 |

Use actual port centers in your solver. Change `--spacing-mm` when changing the common edge length. If the built array is irregular, inspect each pair separately with its own measured distance. The included diagnostic assumes a common spacing when it checks all four at once.

