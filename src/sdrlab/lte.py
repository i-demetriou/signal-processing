"""LTE downlink synchronisation basics: the Primary Synchronisation Signal (PSS).

Reference: 3GPP TS 36.211 §6.11.1.

A UE switching on knows nothing about the cell. It searches for the PSS: a
length-63 Zadoff–Chu sequence (root 25, 29 or 34 for N_ID^(2) = 0, 1, 2),
sent on the 62 subcarriers around DC in the last OFDM symbol of slots 0 and 10
(every 5 ms). Because it only occupies the centre 6 resource blocks, a
1.92 MS/s capture (128-point FFT) at the carrier centre is enough to find it,
regardless of the cell bandwidth.

Numerology used here (normal cyclic prefix, 1.92 MS/s):
  FFT 128, CP 10 samples (first symbol of a slot) / 9 (others)
  slot = 960 samples (0.5 ms), half-frame = 9600 samples (5 ms)
"""

from __future__ import annotations

import numpy as np

FS = 1.92e6
NFFT = 128
CP_FIRST, CP_OTHER = 10, 9
SLOT = 960
HALF_FRAME = 9600
PSS_ROOTS = {0: 25, 1: 29, 2: 34}


def pss_sequence(nid2: int) -> np.ndarray:
    """d_u(n), n = 0..61 (frequency domain)."""
    u = PSS_ROOTS[nid2]
    n = np.arange(62)
    d = np.where(
        n <= 30,
        np.exp(-1j * np.pi * u * n * (n + 1) / 63),
        np.exp(-1j * np.pi * u * (n + 1) * (n + 2) / 63),
    )
    return d.astype(np.complex64)


def map_centre(values: np.ndarray, nfft: int = NFFT) -> np.ndarray:
    """Place 2*K values on subcarriers -K..-1, +1..+K (DC unused) of an FFT grid."""
    k = len(values) // 2
    grid = np.zeros(nfft, dtype=np.complex64)
    grid[-k:] = values[:k]  # negative subcarriers
    grid[1 : k + 1] = values[k:]  # positive subcarriers
    return grid


def pss_time(nid2: int, nfft: int = NFFT) -> np.ndarray:
    """Time-domain PSS symbol (no CP), unit average power over the useful part."""
    x = np.fft.ifft(map_centre(pss_sequence(nid2), nfft)) * np.sqrt(nfft)
    return (x / np.sqrt(np.mean(np.abs(x) ** 2))).astype(np.complex64)


def synth_downlink(
    nid2: int,
    num_half_frames: int = 4,
    n_subcarriers: int = 72,
    rng: np.random.Generator | None = None,
) -> tuple[np.ndarray, list[int]]:
    """Toy LTE-like downlink at 1.92 MS/s: random QPSK on the centre RBs + PSS.

    Returns (samples, list of sample indices where each PSS symbol's useful part starts).
    """
    rng = rng or np.random.default_rng()
    out = []
    pss_starts = []
    pos = 0
    for _hf in range(num_half_frames):
        for slot in range(10):
            for sym in range(7):
                cp = CP_FIRST if sym == 0 else CP_OTHER
                if slot == 0 and sym == 6:
                    body = pss_time(nid2)
                    pss_starts.append(pos + cp)
                else:
                    q = rng.choice([-1, 1], n_subcarriers) + 1j * rng.choice([-1, 1], n_subcarriers)
                    body = np.fft.ifft(map_centre(q / np.sqrt(2))) * np.sqrt(NFFT)
                    body /= np.sqrt(n_subcarriers / NFFT)  # unit average power, like the PSS
                out.append(np.concatenate([body[-cp:], body]))
                pos += cp + NFFT
    return np.concatenate(out).astype(np.complex64), pss_starts


def pss_correlate(x: np.ndarray) -> np.ndarray:
    """|normalised cross-correlation| of x with each PSS, shape (3, len(x)-NFFT+1)."""
    from scipy.signal import correlate

    energy = np.convolve(np.abs(x) ** 2, np.ones(NFFT), mode="valid")
    out = []
    for nid2 in range(3):
        ref = pss_time(nid2)
        c = correlate(x, ref, mode="valid") / np.linalg.norm(ref)
        out.append(np.abs(c) / np.sqrt(energy + 1e-12))
    return np.array(out)


def detect_pss(x: np.ndarray) -> tuple[int, int, float]:
    """Return (N_ID_2, sample index of PSS useful part, peak normalised correlation)."""
    c = pss_correlate(x)
    nid2, idx = np.unravel_index(int(np.argmax(c)), c.shape)
    return int(nid2), int(idx), float(c[nid2, idx])
