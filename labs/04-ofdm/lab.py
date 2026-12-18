"""Lab 04: OFDM, the waveform underneath LTE, 5G NR, Wi-Fi and DVB-T.

Run:  make lab L=04
"""

# %% Setup
import matplotlib.pyplot as plt
import numpy as np

from sdrlab import dsp, plots, signals

out = plots.outdir(__file__)
rng = np.random.default_rng(0)

N = 64  # FFT size
active = np.r_[-26:0, 1:27]  # 52 used subcarriers, DC empty (like LTE/Wi-Fi)
bins = active % N  # FFT bin index of each active subcarrier
n_sym = 100


def ofdm_tx(grid: np.ndarray, cp: int) -> np.ndarray:
    """grid: (n_symbols, len(active)) of QPSK values -> time samples with CP."""
    freq = np.zeros((len(grid), N), dtype=np.complex64)
    freq[:, bins] = grid
    t = np.fft.ifft(freq, axis=1) * np.sqrt(N)
    return np.hstack([t[:, -cp:], t]).reshape(-1) if cp else t.reshape(-1)


def ofdm_rx(x: np.ndarray, cp: int, n: int) -> np.ndarray:
    blocks = x[: n * (N + cp)].reshape(n, N + cp)[:, cp:]
    return (np.fft.fft(blocks, axis=1) / np.sqrt(N))[:, bins]


# %% 1. Build a frame: one known "preamble" symbol, then data
preamble = signals.psk_map(signals.random_bits(2 * len(active), rng), 4)
bits = signals.random_bits(2 * len(active) * n_sym, rng)
data = signals.psk_map(bits, 4).reshape(n_sym, len(active))
grid = np.vstack([preamble, data])

# %% 2. Multipath channel: direct path + echoes (delay spread 5 samples)
h = np.array([1.0, 0, 0.5j, 0, 0, -0.3], dtype=np.complex64)
H_true = np.fft.fft(h, N)[bins]


def channel(x):
    return signals.awgn(np.convolve(x, h)[: len(x)], 25, rng)


# %% 3. With a cyclic prefix >= delay spread, multipath = one complex gain per subcarrier
for cp in (16, 0):
    rx_grid = ofdm_rx(channel(ofdm_tx(grid, cp)), cp, n_sym + 1)
    H_est = rx_grid[0] / preamble  # least-squares channel estimate from the preamble
    eq = rx_grid[1:] / H_est  # one-tap zero-forcing equaliser per subcarrier
    b = dsp.ber(bits, signals.psk_demap(eq.reshape(-1), 4))
    print(f"CP = {cp:2d}: BER after equalisation = {b:.2e}")
    if cp == 16:
        raw, equalised, H_cp = rx_grid[1:], eq, H_est

fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
plots.constellation(ax[0], raw.reshape(-1))
ax[0].set_title("Received (CP=16), before equalisation")
plots.constellation(ax[1], equalised.reshape(-1))
ax[1].set_title("After 1-tap equaliser")
ax[2].plot(active, dsp.db(H_true, power=False), "k-", label="true |H(f)|")
ax[2].plot(active, dsp.db(H_cp, power=False), ".", label="LS estimate")
ax[2].set_xlabel("subcarrier")
ax[2].set_ylabel("dB")
ax[2].legend()
ax[2].grid(alpha=0.3)
ax[2].set_title("Frequency-selective channel")
plots.save(fig, out, "00_ofdm_equalisation")

# %% 4. OFDM spectrum and the peak-to-average power problem
tx = ofdm_tx(grid, 16)
papr = 10 * np.log10(np.max(np.abs(tx) ** 2) / np.mean(np.abs(tx) ** 2))
print(f"PAPR of this frame: {papr:.1f} dB (why LTE uplink uses SC-FDMA)")
fig, ax = plt.subplots(figsize=(8, 4))
plots.spectrum(ax, tx, 1.0, nfft=512)
ax.set_xlabel("Normalised frequency")
ax.set_title("52 of 64 subcarriers used: flat top, guard bands, empty DC")
plots.save(fig, out, "01_ofdm_spectrum")

plots.finish()
