"""Plotting helpers shared by the labs. Figures are saved; pass --show to also display."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

if "--show" not in sys.argv:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from sdrlab.dsp import psd  # noqa: E402


def outdir(lab_file: str) -> Path:
    """`labs/NN-name/out/` next to the calling lab script."""
    d = Path(lab_file).resolve().parent / "out"
    d.mkdir(exist_ok=True)
    return d


def save(fig: plt.Figure, out: Path, name: str) -> Path:
    path = out / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    print(f"  saved {path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path}")
    return path


def finish() -> None:
    """Show figures when run with --show, otherwise close them."""
    if "--show" in sys.argv:
        plt.show()
    plt.close("all")


def spectrum(ax: plt.Axes, x: np.ndarray, fs: float, fc: float = 0.0, nfft: int = 1024, **kw):
    f, p = psd(x, fs, nfft)
    scale, unit = _freq_unit(max(abs(fc), fs))
    ax.plot((f + fc) / scale, p, **kw)
    ax.set_xlabel(f"Frequency [{unit}]")
    ax.set_ylabel("PSD [dB/Hz]")
    ax.grid(True, alpha=0.3)


def spectrogram(ax: plt.Axes, x: np.ndarray, fs: float, fc: float = 0.0, nfft: int = 256):
    from matplotlib.ticker import FuncFormatter

    scale, unit = _freq_unit(max(abs(fc), fs))
    # Pass the true rate so the time axis is in seconds; relabel frequency ticks only.
    ax.specgram(x, NFFT=nfft, Fs=fs, Fc=fc, noverlap=nfft // 2, cmap="viridis")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / scale:g}"))
    ax.set_xlabel("Time [s]")
    ax.set_ylabel(f"Frequency [{unit}]")


def constellation(ax: plt.Axes, symbols: np.ndarray, **kw):
    kw.setdefault("s", 4)
    kw.setdefault("alpha", 0.5)
    ax.scatter(symbols.real, symbols.imag, **kw)
    ax.axhline(0, color="k", lw=0.5)
    ax.axvline(0, color="k", lw=0.5)
    ax.set_aspect("equal")
    ax.set_xlabel("I")
    ax.set_ylabel("Q")
    ax.grid(True, alpha=0.3)


def _freq_unit(f: float) -> tuple[float, str]:
    if f >= 1e9:
        return 1e9, "GHz"
    if f >= 1e6:
        return 1e6, "MHz"
    if f >= 1e3:
        return 1e3, "kHz"
    return 1.0, "Hz"
