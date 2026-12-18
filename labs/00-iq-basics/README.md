# Lab 00: IQ basics

**Goal:** be comfortable with what an SDR actually gives you: a stream of
complex numbers `I + jQ` at a sample rate `fs`, centred on a tuned frequency
`fc`. Everything later builds on this.

Read first: [PySDR ch. 2–4](https://pysdr.org) (Frequency domain, IQ sampling,
digital modulation intro).

## Run

```bash
make lab L=00              # figures -> labs/00-iq-basics/out/
make lab L=00 ARGS=--show  # also open them
```

## What to look at

1. `00_iq_tone`: a complex tone is a rotating phasor; Q lags I for positive frequencies.
2. `01_negative_freqs`: why SDRs sample I *and* Q. A real signal can't tell +f from −f.
3. Mixing: multiplying by `e^{j2πft}` moves the spectrum. That's how tuning works.
4. `02_snr`: dB, SNR and the noise floor.
5. `03_spectrogram`: the waterfall view you'll see in gqrx / SDR++.

## Exercises

- [ ] Change the tone to −50 kHz. What happens to the I/Q phase relationship?
- [ ] Put two tones 1 kHz apart and shrink `n`. When can you no longer separate them? (resolution ≈ fs/n)
- [ ] Add a DC offset (`x + 0.2`) and an IQ imbalance (`x.real + 1j*0.8*x.imag`). Where do the spurs appear? These artefacts are real on direct-conversion radios (AD9361 in USRP B2xx / ANTSDR).

## With hardware

```bash
uhd_fft -f 100e6 -s 2e6 -g 30                     # USRP: live FFT around FM band
python -m sdrlab capture --backend uhd --freq 100e6 --rate 2e6 --seconds 1 -o captures/fm_band
inspectrum captures/fm_band.sigmf-data
```

Look for the DC spike in the centre of the spectrum. Then tune slightly off a
station ("offset tuning") and shift it back in software, as in step 3.

## With the FieldFox

Put the FieldFox (SA mode) and the SDR on the same antenna in turn ([R1](../../hardware/fieldfox.md#r1-is-my-sdr-seeing-whats-really-there-sa-mode-any-lab-with-a-receiver)).
The DC spike and any mirrored "image" signals appear only on the SDR. The
FieldFox shows what is really on the air.
