"""Lab 01: sampling, Nyquist, aliasing, decimation and filtering.

Run:  make lab L=01
"""

# %% Setup
import matplotlib.pyplot as plt
import numpy as np

from sdrlab import dsp, plots, signals

out = plots.outdir(__file__)

# %% 1. Aliasing: a complex sampler at fs sees frequencies modulo fs
#      in the band [-fs/2, +fs/2). A 1.3 MHz tone sampled at 1 MS/s shows up at +300 kHz.
fs = 1e6
for f_true in (300e3, 1.3e6, -700e3):
    seen = dsp.estimate_cfo_tone(signals.tone(f_true, fs, 8192), fs)
    print(f"true {f_true / 1e3:+8.0f} kHz  ->  observed {seen / 1e3:+6.0f} kHz")

# %% 2. Decimation WITHOUT an anti-alias filter folds unwanted signals into your band
fs = 2e6
rng = np.random.default_rng(1)
wanted = signals.tone(50e3, fs, 1 << 16)
interferer = signals.tone(620e3, fs, 1 << 16, amp=0.8)  # outside the post-decimation band
x = signals.awgn(wanted + interferer, 40, rng)

naive = x[::4]  # 500 kS/s: interferer at 620k aliases to 620k - 500k = 120 kHz
proper = dsp.resample(x, 1, 4)  # low-pass first, then decimate

fig, ax = plt.subplots(1, 3, figsize=(14, 4))
plots.spectrum(ax[0], x, fs)
ax[0].set_title("Original, 2 MS/s")
plots.spectrum(ax[1], naive, fs / 4)
ax[1].set_title("x[::4]: interferer aliased in at 120 kHz")
plots.spectrum(ax[2], proper, fs / 4)
ax[2].set_title("resample_poly(1,4): interferer removed")
plots.save(fig, out, "00_decimation")

# %% 3. FIR low-pass filter: frequency response vs number of taps
from scipy import signal  # noqa: E402

fig, ax = plt.subplots(figsize=(8, 4))
for taps in (31, 101, 301):
    h = signal.firwin(taps, 100e3, fs=fs)
    w, H = signal.freqz(h, worN=4096, fs=fs)
    ax.plot(w / 1e3, dsp.db(H, power=False), label=f"{taps} taps")
ax.set_xlim(0, 400)
ax.set_ylim(-100, 5)
ax.set_xlabel("Frequency [kHz]")
ax.set_ylabel("|H| [dB]")
ax.legend()
ax.grid(alpha=0.3)
ax.set_title("More taps → sharper transition, more delay & CPU")
plots.save(fig, out, "01_fir_response")

plots.finish()
