"""Lab 03: BPSK/QPSK, pulse shaping (RRC), eye diagrams and BER vs theory.

Run:  make lab L=03
"""

# %% Setup
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import erfc

from sdrlab import dsp, plots, signals

out = plots.outdir(__file__)
rng = np.random.default_rng(0)
sps, span, beta = 8, 10, 0.35

# %% 1. Bits -> QPSK symbols -> RRC pulse-shaped baseband
bits = signals.random_bits(4000, rng)
sym = signals.psk_map(bits, 4)
taps = signals.rrc_taps(sps, span, beta)
tx = signals.pulse_shape(sym, sps, taps)

# %% 2. Channel: noise, a small carrier frequency offset and phase rotation
fs = 1e6  # i.e. 125 ksym/s at 8 samples/symbol
rx = signals.awgn(tx, 15, rng)
rx_cfo = signals.freq_shift(rx, 150.0, fs) * np.exp(1j * 0.4)

# %% 3. Matched filter (RRC again) and sampling at the symbol instants
delay = span * sps  # two filters, each delays span*sps/2
mf = np.convolve(rx, taps)
samples = mf[delay : delay + len(sym) * sps : sps]
mf_cfo = np.convolve(rx_cfo, taps)
samples_cfo = mf_cfo[delay : delay + len(sym) * sps : sps]
print(f"BER at 15 dB SNR/sample, no CFO : {dsp.ber(bits, signals.psk_demap(samples, 4)):.2e}")
print(f"BER with 150 Hz CFO + 0.4 rad   : {dsp.ber(bits, signals.psk_demap(samples_cfo, 4)):.2e}")

fig, ax = plt.subplots(1, 3, figsize=(14, 4.5))
plots.constellation(ax[0], samples)
ax[0].set_title("Matched-filtered symbols")
plots.constellation(ax[1], samples_cfo, c=np.arange(len(samples_cfo)), cmap="viridis")
ax[1].set_title("With CFO: constellation rotates (colour = time)")
# eye diagram: overlay 2-symbol windows of the matched filter output (I branch)
seg = mf[delay : delay + 300 * sps].real
for k in range(0, len(seg) - 2 * sps, sps):
    ax[2].plot(np.arange(2 * sps + 1) - sps, seg[k : k + 2 * sps + 1], "b", alpha=0.1)
ax[2].set_title("Eye diagram (I): open at sampling instant 0")
ax[2].set_xlabel("samples")
plots.save(fig, out, "00_constellations_eye")

# %% 4. Spectrum: RRC roll-off controls occupied bandwidth = Rs (1 + beta)
fig, ax = plt.subplots(figsize=(8, 4))
for b in (0.1, 0.35, 1.0):
    t = signals.pulse_shape(sym, sps, signals.rrc_taps(sps, span, b))
    plots.spectrum(ax, t, fs, nfft=2048, label=f"β = {b}")
ax.legend()
ax.set_title("Occupied bandwidth vs roll-off (Rs = 125 kBd)")
plots.save(fig, out, "01_rolloff")

# %% 5. BER curve vs theory (symbol-level AWGN, the textbook experiment)
ebn0_db = np.arange(0, 11)
measured = []
nbits = 200_000
for e in ebn0_db:
    b = signals.random_bits(nbits, rng)
    s = signals.psk_map(b, 4)
    r = signals.awgn(s, 10 * np.log10(2 * 10 ** (e / 10)), rng)  # Es/N0 = 2 Eb/N0
    measured.append(max(dsp.ber(b, signals.psk_demap(r, 4)), 1 / nbits))
theory = 0.5 * erfc(np.sqrt(10 ** (ebn0_db / 10)))

fig, ax = plt.subplots(figsize=(7, 5))
ax.semilogy(ebn0_db, theory, "k-", label="theory Q(√(2Eb/N0))")
ax.semilogy(ebn0_db, measured, "o", label="simulated QPSK")
ax.set_xlabel("Eb/N0 [dB]")
ax.set_ylabel("BER")
ax.grid(True, which="both", alpha=0.3)
ax.legend()
plots.save(fig, out, "02_ber")

plots.finish()
