"""Signal generators: tones, noise and modulators producing complex baseband."""

from __future__ import annotations

import numpy as np

Array = np.ndarray


def tone(freq: float, fs: float, n: int, amp: float = 1.0, phase: float = 0.0) -> Array:
    """Complex exponential at `freq` Hz (may be negative) sampled at `fs`."""
    t = np.arange(n) / fs
    return (amp * np.exp(1j * (2 * np.pi * freq * t + phase))).astype(np.complex64)


def awgn(x: Array, snr_db: float, rng: np.random.Generator | None = None) -> Array:
    """Add complex white Gaussian noise so that signal power / noise power = snr_db."""
    rng = rng or np.random.default_rng()
    p_sig = np.mean(np.abs(x) ** 2)
    p_noise = p_sig / 10 ** (snr_db / 10)
    noise = np.sqrt(p_noise / 2) * (
        rng.standard_normal(x.shape) + 1j * rng.standard_normal(x.shape)
    )
    return (x + noise).astype(np.complex64)


def freq_shift(x: Array, f: float, fs: float) -> Array:
    """Move a signal by `f` Hz: multiply by e^{j2πft} (a digital mixer)."""
    return (x * np.exp(2j * np.pi * f * np.arange(len(x)) / fs)).astype(np.complex64)


def am_modulate(msg: Array, depth: float = 0.5) -> Array:
    """Classic DSB-AM with carrier, at 0 Hz baseband. `msg` should be in [-1, 1]."""
    return ((1 + depth * np.asarray(msg, dtype=float)) + 0j).astype(np.complex64)


def fm_modulate(msg: Array, fs: float, deviation: float) -> Array:
    """Frequency modulation: instantaneous frequency = deviation * msg."""
    phase = 2 * np.pi * deviation * np.cumsum(msg) / fs
    return np.exp(1j * phase).astype(np.complex64)


def random_bits(n: int, rng: np.random.Generator | None = None) -> Array:
    rng = rng or np.random.default_rng()
    return rng.integers(0, 2, n, dtype=np.uint8)


def psk_map(bits: Array, order: int = 4) -> Array:
    """Map bits to unit-energy BPSK (order=2) or Gray-coded QPSK (order=4) symbols."""
    bits = np.asarray(bits, dtype=np.uint8)
    if order == 2:
        return (1 - 2 * bits.astype(np.float32)).astype(np.complex64)
    if order == 4:
        if len(bits) % 2:
            raise ValueError("QPSK needs an even number of bits")
        b = bits.reshape(-1, 2).astype(np.float32)
        return (((1 - 2 * b[:, 0]) + 1j * (1 - 2 * b[:, 1])) / np.sqrt(2)).astype(np.complex64)
    raise ValueError("order must be 2 or 4")


def psk_demap(symbols: Array, order: int = 4) -> Array:
    """Hard-decision inverse of `psk_map`."""
    if order == 2:
        return (symbols.real < 0).astype(np.uint8)
    if order == 4:
        out = np.empty((len(symbols), 2), dtype=np.uint8)
        out[:, 0] = symbols.real < 0
        out[:, 1] = symbols.imag < 0
        return out.reshape(-1)
    raise ValueError("order must be 2 or 4")


def rrc_taps(sps: int, span: int = 10, beta: float = 0.35) -> Array:
    """Root-raised-cosine FIR taps, `span` symbols long, unit energy.

    A TX RRC followed by an RX RRC gives a raised-cosine response with zero
    inter-symbol interference at the symbol instants.
    """
    t = np.arange(-span * sps / 2, span * sps / 2 + 1) / sps  # in symbol periods
    h = np.empty_like(t)
    for i, ti in enumerate(t):
        if np.isclose(ti, 0.0):
            h[i] = 1 - beta + 4 * beta / np.pi
        elif beta > 0 and np.isclose(abs(ti), 1 / (4 * beta)):
            h[i] = (beta / np.sqrt(2)) * (
                (1 + 2 / np.pi) * np.sin(np.pi / (4 * beta))
                + (1 - 2 / np.pi) * np.cos(np.pi / (4 * beta))
            )
        else:
            h[i] = (
                np.sin(np.pi * ti * (1 - beta)) + 4 * beta * ti * np.cos(np.pi * ti * (1 + beta))
            ) / (np.pi * ti * (1 - (4 * beta * ti) ** 2))
    return (h / np.sqrt(np.sum(h**2))).astype(np.float32)


def pulse_shape(symbols: Array, sps: int, taps: Array) -> Array:
    """Upsample symbols by `sps` (zero-stuffing) and filter with `taps`."""
    up = np.zeros(len(symbols) * sps, dtype=np.complex64)
    up[::sps] = symbols
    return np.convolve(up, taps).astype(np.complex64)
