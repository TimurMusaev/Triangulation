# Triangulation

Build and evaluate a passive acoustic measurement system. Begin with two INMP441s on a Raspberry Pi 4. The next stage uses four synchronized channels on a noncoplanar mount. The current output is offline diagnostics. Keep results on a plot, log or camera overlay.

## Project conventions

- Start with README.md and docs/build.md. Treat the dimensions as nominal until actual acoustic-port coordinates are available.
- Raw WAV recordings live under recordings/. Preserve original samples, sample rate, channel identity and timing. Keep computer-generated test data distinct from measured results.
- Number microphones from 1 in logs and interfaces. Positive lag(i,j) means mic j heard the sound later. Use meters and seconds in the solver. CAD and bench measurements use millimeters.
- The Pi's onboard capture path accepts one stereo pair. Four channels need synchronized data lines. Check the exact interface, firmware and channel mapping before changing capture commands.
- After changing code, run Python's unittest discovery with the tests directory and check_audio.py --demo. When changing geometry regenerate the STLs with cad/export.py and rerun mesh tests. Record hardware-dependent steps that were not tested.
- Report poor signal, conflicting measurements and ambiguous locations as unknown. Evaluate on held-out recordings. Do not characterize simulation accuracy as real-world performance.
- Keep changes focused on the requested milestone. For algorithm work, see docs/experiments.md for references, experiment design and possible next steps.

