"""Lab 02: AM and FM, synthetic first, then a real broadcast FM receiver.

Run:  make lab L=02
      make lab L=02 ARGS="--file captures/fm.sigmf-data --station-offset 0"
      (capture with: python -m sdrlab capture --backend uhd --freq <station Hz> \
                      --rate 2.4e6 --seconds 5 -o captures/fm)
"""

# %% Setup
import argparse

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile

from sdrlab import dsp, iqfile, plots, signals

ap = argparse.ArgumentParser()
ap.add_argument("--file", help="SigMF capture of broadcast FM (>= 1 MS/s)")
ap.add_argument("--station-offset", type=float, default=0.0, help="station freq - centre, Hz")
args, _ = ap.parse_known_args()
out = plots.outdir(__file__)
rng = np.random.default_rng(0)

# %% 1. A message: two audio tones (what an airband controller's voice is to AM)
fs = 240e3
t = np.arange(int(0.05 * fs)) / fs
msg = 0.6 * np.sin(2 * np.pi * 700 * t) + 0.4 * np.sin(2 * np.pi * 1900 * t)

# %% 2. AM (used on the 118–137 MHz airband): information in the envelope
am = signals.awgn(signals.am_modulate(msg, depth=0.8), 20, rng)
am_rx = dsp.am_demod(am)

# %% 3. FM (broadcast 88–108 MHz, ham 2 m/70 cm voice): information in the frequency
dev = 5e3  # narrowband FM deviation (ham voice). Broadcast uses 75 kHz.
fm = signals.awgn(signals.fm_modulate(msg, fs, dev), 10, rng)
fm_rx = dsp.lowpass(dsp.fm_demod(fm, fs, dev), 4e3, fs)

fig, ax = plt.subplots(3, 1, figsize=(10, 8))
ms = t * 1e3
ax[0].plot(ms, msg)
ax[0].set_title("Message")
ax[1].plot(ms, am_rx / np.max(np.abs(am_rx)), label="AM out")
ax[1].set_title("AM demod (envelope), 20 dB SNR")
ax[2].plot(ms, fm_rx, label="FM out")
ax[2].set_title("FM demod (quadrature discriminator + LPF), 10 dB SNR")
for a in ax:
    a.set_xlim(0, 10)
    a.grid(alpha=0.3)
ax[2].set_xlabel("Time [ms]")
plots.save(fig, out, "00_am_fm")

fig, ax = plt.subplots(1, 2, figsize=(12, 4))
plots.spectrum(ax[0], am, fs, nfft=4096)
ax[0].set_xlim(-10, 10)
ax[0].set_title("AM spectrum: carrier + 2 sidebands")
plots.spectrum(ax[1], fm, fs, nfft=4096)
ax[1].set_xlim(-30, 30)
ax[1].set_title("FM spectrum: Carson BW ≈ 2(Δf + fm)")
plots.save(fig, out, "01_spectra")

# %% 4. Real broadcast FM: wideband FM receiver chain
#      capture (2.4 MS/s) -> shift station to 0 Hz -> LPF+decimate to 240 kS/s
#      -> FM discriminator -> 50 µs de-emphasis -> decimate to 48 kHz audio -> WAV
if args.file:
    x = iqfile.read_iq(args.file)
    meta = iqfile.read_meta(args.file)
    fs_in = meta.get("sample_rate") or 2.4e6
    if args.station_offset:
        x = signals.freq_shift(x, -args.station_offset, fs_in)
    if int(fs_in) % 240_000:
        raise SystemExit("this simple chain expects a sample rate that is a multiple of 240 kHz")
    bb = dsp.resample(x, 1, int(fs_in // 240_000))
    audio = dsp.fm_demod(bb, 240e3, 75e3)
    audio = dsp.deemphasis(audio, 240e3, 50e-6)
    audio = dsp.resample(audio.astype(np.float32), 1, 5)
    audio = audio / (np.max(np.abs(audio)) + 1e-9)
    wav = out / "fm_audio.wav"
    wavfile.write(wav, 48_000, (audio * 0.8 * 32767).astype(np.int16))
    print(f"  wrote {wav}: play with `mpv {wav}`")

    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    plots.spectrum(ax[0], x, fs_in, fc=meta.get("frequency") or 0.0, nfft=4096)
    ax[0].set_title("Captured band")
    f_a, p_a = dsp.psd(audio, 48e3, 4096)
    keep = f_a >= 0
    ax[1].plot(f_a[keep] / 1e3, p_a[keep])
    ax[1].set_xlabel("kHz")
    ax[1].set_title("Demodulated multiplex (mono, < 15 kHz after decimation)")
    plots.save(fig, out, "02_real_fm")

plots.finish()
