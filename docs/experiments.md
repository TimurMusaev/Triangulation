# Experiments and sources

## What the recordings can tell you

- **Detection** asks whether a buzz is present. Use a spectrogram to look for a moving fundamental and several related harmonics. Collect fan, music, speech, electrical hum and empty-room examples. A peak around 500 Hz alone is weak evidence for a mosquito.
- **Time difference of arrival (TDOA)** measures how much later the same sound reaches one sensor than another. GCC-PHAT uses the phase of the cross spectrum to emphasize timing. The diagnostic applies a frequency mask, estimates the peak and interpolates over three nearby samples. Its warnings are heuristics. It deliberately rejects some very tonal sounds. A broadband chirp is a much better starting signal than a pure tone.
- **Direction of arrival** describes a bearing. Three microphones in one plane give identical travel times for a source and its reflection across that plane. Placing the fourth mic above it removes that particular ambiguity. For distant sources, compare directions on a sphere. If the source distance is comparable to the array size, model spherical travel times.
- **Near-field multilateration** estimates a point from range differences. Four microphones give six pairs but only three independent delays. Multiple points can fit. A fifth synchronized microphone can provide redundancy later. In the far field the timing changes very little with distance, so report direction alone if range is poorly constrained.

For known source position `p` and microphone positions `m_i` and `m_j` in meters, the expected sample delay with this project's sign convention is

```text
lag(i,j) = sample_rate × (distance(p, m_j) − distance(p, m_i)) / speed_of_sound
```

Try a fixed speaker near the plane of the test bar. At 48 kHz and 343 m/s, if its distances to mics 1 and 2 are 0.10 m and 0.15 m, expect about **+7.00 samples**. For any three microphones, lag(1,2) + lag(2,3) should approximately equal lag(1,3). Large disagreement can indicate a reflection, weak channel, unaligned streams, multiple sources or motion. Perfect agreement alone does not prove the wiring is correct.

## Suggested milestones

| Experiment | Record | Decision |
|---|---|---|
| Stereo bench | Same speaker at center, left and right | Keep raw WAVs. Require the correct sign and repeatable center timing before buying an interface. |
| Buzz feasibility | Ambient, playback, natural buzz, fan and speech at measured distances | Estimate how often the same harmonics appear on all required channels. Make the array smaller if the common detection region is tiny. |
| Four-channel validation | Single speaker at measured x, y, z locations, including different heights | Plot the error for each pair against the predicted delay. Repeat after several cold starts and again at the end of a long take. |
| Localization | Separate calibration and held-out speaker positions | Compare a robust least-squares fit of range differences with a grid search using SRP-PHAT. Use a near-field grid for close sounds. Record median and 90th-percentile errors, plus how often the result was unknown. |
| Dynamic tests | Moving speaker with synchronized video or time markers | Use short overlapping windows. Compare coarse tracking to marked positions. Measure latency and false detections per minute. Reject weak or ambiguous results. |

**SRP-PHAT** scores each candidate position or direction using the correlations predicted across the microphone pairs. It avoids trusting one peak per pair too early. It can still struggle when nearly all energy is in a narrow band. Compare conventional cross-correlation, partial PHAT weighting, and a version that only uses frequency bins with coherent signal. Do not narrow the signal to a single wingbeat frequency and expect precise timing. Keep the broadband test set for diagnosing the capture hardware.

Measure the port positions directly. Keep the source fixed for the included diagnostic. Use a video overlay or recorded heatmap to validate the eventual tracker.

## Prompts to use in VS Code

1. “Run the test suite and the demo. Explain the sign convention. Inspect my stereo WAVs under recordings. Make a table of RMS, peak, sample lag and diagnostic warnings. Leave the WAVs unchanged.”
2. “Add a per-channel spectrogram comparison between a background recording and a buzz recording. Track candidate harmonic stacks over time, and test against fans and pure tones. Clearly separate detection from localization.”
3. “Read the measured mic and speaker coordinates in my experiment log. Implement a spherical time-of-flight simulator and compare all six predicted lags with the recording. Add tests for channel swaps, offsets, reflections and consistent units.”
4. “Compare near-field SRP-PHAT and robust least squares on held-out stationary speaker data. Plot error versus distance, include ambiguous cases and report runtime on the Pi. Return unknown for low-confidence windows.”

## Reading order

1. [Pyroomacoustics TDOA and GCC-PHAT implementation](https://pyroomacoustics.readthedocs.io/en/stable/pyroomacoustics.experimental.localization.html) gives a compact reference for the pairwise estimator. Confirm sign conventions with a simulated shift before comparing code.
2. [Grinstein et al., Steered Response Power for Sound Source Localization](https://doi.org/10.1186/s13636-024-00377-z) covers the near/far distinction, algorithms and narrowband limitations. [Pyroomacoustics SRP](https://pyroomacoustics.readthedocs.io/en/stable/pyroomacoustics.doa.srp.html) documents the API.
3. [Multiple Sound Sources 3D Localization System Using TDOA and Tetrahedral Microphone Array](https://ojs.as-pub.com/index.php/ESTA/article/view/1401) illustrates the four-sensor arrangement. [3D TDOA Problem Solution with Four Receiving Nodes](https://pmc.ncbi.nlm.nih.gov/articles/PMC6651820/) explains why multiple spatial solutions can arise.
4. [Oxford HumBugDB](https://humbug.ox.ac.uk/article/neurips) and the [dataset paper](https://arxiv.org/abs/2110.07607) offer labeled insect recordings for detector work. The audio does not provide ground truth for your array's geometry.
5. [Using mobile phones as acoustic sensors for high-throughput mosquito surveillance](https://pmc.ncbi.nlm.nih.gov/articles/PMC5663474/) is a useful reality check for testing quiet sounds, especially Figure 2 and its supplements.

