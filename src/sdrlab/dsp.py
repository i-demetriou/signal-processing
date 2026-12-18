"""Receiver-side DSP: spectra, filtering, resampling and demodulators."""

from __future__ import annotations

import numpy as np
from scipy import signal

Array = np.ndarray


def db(x: Array | float, power: bool = True) -> Array:
    """Convert to decibels. power=True: 10log10(x); power=False (amplitude): 20log10(x)."""
    x = np.maximum(np.abs(x), 1e-20)
    return (10 if power else 20) * np.log10(x)


def power_dbfs(x: Array) -> float:
    """Mean power relative to full scale: a complex tone with |x| = 1 reads 0 dBFS."""
    return float(db(np.mean(np.abs(x) ** 2)))


def band_power_dbfs(x: Array, fs: float, f_lo: float, f_hi: float) -> float:
    """Power between f_lo and f_hi (Hz, relative to the tuned centre), in dBFS.

    The software equivalent of a spectrum analyser's channel-power measurement:
    compare it with the analyser's dBm reading to calibrate the SDR (dBFS -> dBm).
    """
    n = len(x)
    w = np.hanning(n)
    spec = np.abs(np.fft.fft(x * w)) ** 2 / (n * np.sum(w**2))
    f = np.fft.fftfreq(n, 1 / fs)
    return float(db(np.sum(spec[(f >= f_lo) & (f <= f_hi)])))


def psd(x: Array, fs: float, nfft: int = 1024) -> tuple[Array, Array]:
    """Two-sided Welch power spectral density, frequencies centred on 0 Hz.

    Returns (freqs_hz, psd_db_per_hz).
    """
    f, p = signal.welch(
        x, fs=fs, nperseg=min(nfft, len(x)), return_onesided=False, scaling="density"
    )
    return np.fft.fftshift(f), db(np.fft.fftshift(p))


def lowpass(x: Array, cutoff: float, fs: float, numtaps: int = 129) -> Array:
    """Linear-phase FIR low-pass filter (zero-phase via filtfilt is avoided: causal like HW)."""
    taps = signal.firwin(numtaps, cutoff, fs=fs)
    return signal.lfilter(taps, 1.0, x).astype(x.dtype)


def resample(x: Array, up: int, down: int) -> Array:
    """Rational resampling with built-in anti-alias filtering."""
    return signal.resample_poly(x, up, down).astype(x.dtype)


def am_demod(x: Array) -> Array:
    """Envelope detector with DC removed."""
    env = np.abs(x)
    return env - env.mean()


def fm_demod(x: Array, fs: float, deviation: float) -> Array:
    """Quadrature (polar discriminator) FM demodulator, output scaled to the message."""
    d = np.angle(x[1:] * np.conj(x[:-1]))
    return np.concatenate([[0.0], d]) * fs / (2 * np.pi * deviation)


def deemphasis(x: Array, fs: float, tau: float = 50e-6) -> Array:
    """Broadcast FM de-emphasis (50 µs in Europe, 75 µs in the Americas)."""
    a = np.exp(-1 / (fs * tau))
    return signal.lfilter([1 - a], [1, -a], x)


def estimate_cfo_tone(x: Array, fs: float) -> float:
    """Frequency of the strongest spectral line, in Hz (coarse CFO / tone finder)."""
    n = len(x)
    spec = np.abs(np.fft.fft(x * np.hanning(n)))
    k = int(np.argmax(spec))
    return float(np.fft.fftfreq(n, 1 / fs)[k])


def ber(tx_bits: Array, rx_bits: Array) -> float:
    n = min(len(tx_bits), len(rx_bits))
    return float(np.mean(tx_bits[:n] != rx_bits[:n]))
