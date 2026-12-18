"""Lab 00: complex IQ samples, negative frequencies, mixing and the spectrum.

Run:  make lab L=00        (add ARGS=--show to open the figures)
"""

# %% Setup
import matplotlib.pyplot as plt
import numpy as np

from sdrlab import dsp, plots, signals

out = plots.outdir(__file__)
fs = 1e6  # 1 MS/s: the SDR delivers 1e6 complex samples per second
n = 4096

# %% 1. A complex tone is a point spinning around the unit circle
x = signals.tone(50e3, fs, n)
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
t_us = np.arange(60) / fs * 1e6
ax[0].plot(t_us, x[:60].real, ".-", label="I (real)")
ax[0].plot(t_us, x[:60].imag, ".-", label="Q (imag)")
ax[0].set_xlabel("Time [µs]")
ax[0].legend()
ax[0].set_title("+50 kHz: Q lags I by 90°")
plots.constellation(ax[1], x[:60])
ax[1].set_title("Same samples on the IQ plane")
plots.save(fig, out, "00_iq_tone")

# %% 2. Negative frequencies exist in complex baseband
#      +f and -f are distinguishable with IQ; with only I (real) they are mirror images.
pos, neg = signals.tone(+100e3, fs, n), signals.tone(-200e3, fs, n, amp=0.5)
mix = pos + neg
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
plots.spectrum(ax[0], mix, fs)
ax[0].set_title("Complex: +100 kHz and -200 kHz")
plots.spectrum(ax[1], mix.real.astype(np.complex64), fs)
ax[1].set_title("Real part only: mirrored, ambiguous")
plots.save(fig, out, "01_negative_freqs")

# %% 3. Mixing = multiplying by a complex exponential = shifting the spectrum
#      This is exactly what "tuning" does inside an SDR (and what you do in software
#      to pick one station out of a wideband capture).
shifted = signals.freq_shift(mix, -100e3, fs)
print(f"strongest line before shift: {dsp.estimate_cfo_tone(mix, fs) / 1e3:+.1f} kHz")
print(f"strongest line after  shift: {dsp.estimate_cfo_tone(shifted, fs) / 1e3:+.1f} kHz")

# %% 4. Noise, SNR and the noise floor in dB
rng = np.random.default_rng(0)
fig, ax = plt.subplots(figsize=(8, 4))
for snr in (30, 10, 0):
    plots.spectrum(ax, signals.awgn(pos, snr, rng), fs, label=f"SNR {snr} dB")
ax.legend()
ax.set_title("Same tone, rising noise floor")
plots.save(fig, out, "02_snr")

# %% 5. Spectrogram (waterfall): frequency over time, like gqrx / SDR++
t = np.arange(200_000) / fs
chirp = np.exp(1j * np.pi * (400e3 / t[-1]) * t**2 - 1j * 2 * np.pi * 200e3 * t)
chirp = signals.awgn(chirp.astype(np.complex64), 20, rng)
fig, ax = plt.subplots(figsize=(8, 4))
plots.spectrogram(ax, chirp, fs)
ax.set_title("Chirp sweeping -200 kHz → +200 kHz")
plots.save(fig, out, "03_spectrogram")

plots.finish()
