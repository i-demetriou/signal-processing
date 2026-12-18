# Lab 01: Sampling, aliasing and filtering

**Goal:** understand why the sample rate you choose limits what you see, why
radios have analog filters before the ADC, and why software decimation must
filter first.

Read first: PySDR ch. "Sampling" and "Filters"; Lyons ch. 2 & 5.

## Exercises

- [ ] Predict, then verify, where a 2.7 MHz tone lands when sampled at 1 MS/s.
- [ ] In part 2, move the interferer to 260 kHz (inside the new band). Can any filter save you now?
- [ ] Measure the group delay of the 301-tap filter in samples and in µs at 2 MS/s.

## With hardware

The AD9361 (USRP B2xx, ANTSDR) has a configurable analog bandwidth.
Capture the FM band at 2 MS/s with `--bandwidth 2e6` and again with
`--bandwidth 56e6`. Compare the spectra edges: strong stations outside the
sample band fold in when the analog filter is wide open.

## With the FieldFox

Use the FieldFox (SA mode, wide span) to list the strong signals *outside*
your SDR's sample band. Predict where each will alias in the SDR capture,
then check your prediction with `--bandwidth 56e6`.
