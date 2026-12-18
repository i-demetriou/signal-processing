# Lab 02: AM and FM

**Goal:** demodulate the two analog modes you'll hear most: AM (aircraft
voice, 118–137 MHz) and FM (broadcast, ham repeaters). Then build a working
broadcast FM receiver from a real capture.

Read first: PySDR ch. "Frequency Domain" and the FM section of the GNU Radio
tutorials (`wiki.gnuradio.org` → Tutorials → "Simulation example: FM").

## Run

```bash
make lab L=02
# Real station (pick a strong local one; tune exactly on it):
python -m sdrlab capture --backend uhd --freq 98.5e6 --rate 2.4e6 --seconds 5 --gain 25 -o captures/fm
make lab L=02 ARGS="--file captures/fm.sigmf-data"
mpv labs/02-analog-modulation/out/fm_audio.wav
```

ANTSDR in Pluto mode: `--backend iio --args ip:<board-ip>`. Through SoapySDR:
`--backend soapy --args driver=uhd`.

## Exercises

- [ ] Drop the FM SNR until the output breaks up. That cliff is the FM *threshold effect*. AM degrades gracefully instead.
- [ ] Add 50 µs de-emphasis to the synthetic chain and pre-emphasis before the modulator.
- [ ] On the real capture, plot the demodulated signal *before* decimating to 48 kHz. Find the 19 kHz stereo pilot, the 38 kHz L−R stereo band and RDS at 57 kHz.
- [ ] Build the same receiver in GNU Radio Companion (UHD Source → Low Pass → WBFM Receive → Audio Sink) and compare.

## Airband next

Tune gqrx/SDR++ to your nearest airport's tower or approach frequency (AM
mode, 8.33 kHz channels in Europe). Capture 30 s and demodulate with
`dsp.am_demod` after shifting the channel to 0 Hz and low-pass filtering to ~4 kHz.

## With the FieldFox

- Measure an FM station's channel power (200 kHz) in dBm and calibrate your SDR with `dsp.band_power_dbfs` ([R2](../../hardware/fieldfox.md#r2-calibrate-sdr-receive-level-dbfs--dbm-sa-mode-labs-0002-05-06)).
- Compare the station's occupied bandwidth on the FieldFox with Carson's rule.
