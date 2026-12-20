"""Sub-GHz OOK / 2-FSK bursts: pulse timings, Flipper Zero .sub files, decoding.

Short-range devices (remotes, sensors, doorbells) at 433.92 / 868 MHz mostly
send a few dozen bits as *pulse timings*: the carrier is keyed on and off
(OOK) or switched between two frequencies (2-FSK), and the bit value lives in
how long each pulse lasts. A Flipper Zero stores and replays exactly that, as
a list of signed durations in microseconds (+ = carrier on / mark,
- = off / space) in a RAW `.sub` file.

Pipeline used by lab 09:
  IQ  --(envelope or FM discriminator)-->  level per sample
      --(slice)-->  0/1 per sample  --(run lengths)-->  signed timings (µs)
      --(PWM decode)-->  frames of bits
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import signal

Array = np.ndarray

PRESETS = {
    "ook270": "FuriHalSubGhzPresetOok270Async",
    "ook650": "FuriHalSubGhzPresetOok650Async",
    "fsk238": "FuriHalSubGhzPreset2FSKDev238Async",
    "fsk476": "FuriHalSubGhzPreset2FSKDev476Async",
}

# --------------------------------------------------------------------------
# PWM line code (the scheme of PT2262/"Princeton"-style fixed-code remotes)
#   bit 0: mark 1·te, space 3·te      bit 1: mark 3·te, space 1·te
#   after the code: mark 1·te, then a long space (sync / guard) of ~31·te
# --------------------------------------------------------------------------


def pwm_encode(bits: Array, te_us: float = 350.0, repeats: int = 4, guard: int = 31) -> list[int]:
    """Bits -> signed timings in µs (repeated `repeats` times, as remotes do)."""
    te = int(round(te_us))
    frame: list[int] = []
    for b in bits:
        frame += [3 * te, -te] if b else [te, -3 * te]
    frame += [te, -guard * te]
    return frame * repeats


@dataclass
class Frame:
    bits: Array
    te_us: float
    start_us: float


def pwm_decode(timings_us: list[int] | Array, min_bits: int = 8) -> list[Frame]:
    """Signed timings -> PWM frames. Frames are split at long spaces (> 8·te).

    te (the short pulse) is estimated from the data, so the decoder works
    for any bit rate.
    """
    t = np.asarray(timings_us, dtype=float)
    if len(t) < 2 * min_bits:
        return []
    marks = t[t > 0]
    if len(marks) == 0:
        return []
    # short pulse: median of the marks shorter than 2x the shortest robust mark
    floor = np.percentile(marks, 10)
    te = float(np.median(marks[marks < 2 * floor]))

    frames: list[Frame] = []
    bits: list[int] = []
    start = 0.0
    clock = 0.0
    i = 0
    if t[0] < 0:  # skip leading silence
        clock += -t[0]
        i = 1
    start = clock
    while i + 1 < len(t):
        mark, space = t[i], -t[i + 1]
        if mark <= 0 or space <= 0:  # malformed pair: resynchronise
            clock += abs(t[i])
            i += 1
            continue
        if space > 8 * te:  # sync/guard: end of frame (its mark is the stop pulse)
            if len(bits) >= min_bits:
                frames.append(Frame(np.array(bits, dtype=np.uint8), te, start))
            bits = []
            clock += mark + space
            start = clock
        else:
            bits.append(1 if mark > space else 0)
            clock += mark + space
        i += 2
    if len(bits) >= min_bits:
        frames.append(Frame(np.array(bits, dtype=np.uint8), te, start))
    return frames


# --------------------------------------------------------------------------
# Timings <-> waveforms
# --------------------------------------------------------------------------


def timings_to_levels(timings_us: list[int] | Array, fs: float) -> Array:
    """Signed µs timings -> 0/1 per sample at rate fs."""
    out = [np.full(int(round(abs(d) * 1e-6 * fs)), 1 if d > 0 else 0, np.uint8) for d in timings_us]
    return np.concatenate(out) if out else np.zeros(0, np.uint8)


def modulate(levels: Array, fs: float, mod: str = "ook", deviation: float = 47.6e3) -> Array:
    """0/1 levels -> complex baseband. OOK: carrier on/off. FSK: ±deviation."""
    if mod == "ook":
        return levels.astype(np.complex64)
    if mod == "fsk":
        f = np.where(levels > 0, deviation, -deviation)
        return np.exp(2j * np.pi * np.cumsum(f) / fs).astype(np.complex64)
    raise ValueError("mod must be 'ook' or 'fsk'")


def levels_to_timings(levels: Array, fs: float) -> list[int]:
    """0/1 per sample -> signed µs run lengths (inverse of timings_to_levels)."""
    levels = np.asarray(levels).astype(np.int8)
    if len(levels) == 0:
        return []
    change = np.flatnonzero(np.diff(levels)) + 1
    bounds = np.concatenate([[0], change, [len(levels)]])
    out = []
    for a, b in zip(bounds[:-1], bounds[1:], strict=True):
        us = int(round((b - a) / fs * 1e6))
        out.append(us if levels[a] else -us)
    return out


# --------------------------------------------------------------------------
# Demodulation: IQ -> 0/1 levels
# --------------------------------------------------------------------------


def _smooth(x: Array, fs: float, smooth_us: float) -> Array:
    n = max(1, int(smooth_us * 1e-6 * fs))
    return signal.lfilter(np.ones(n) / n, 1.0, x)[n // 2 :]  # moving average, delay removed


def ook_levels(x: Array, fs: float, smooth_us: float = 20.0) -> tuple[Array, Array, float]:
    """Envelope detect and slice. Returns (levels, envelope, threshold)."""
    env = _smooth(np.abs(x), fs, smooth_us)
    lo, hi = np.percentile(env, 5), np.percentile(env, 99.5)
    thr = (lo + hi) / 2
    return (env > thr).astype(np.uint8), env, float(thr)


def fsk_levels(
    x: Array, fs: float, smooth_us: float = 20.0, squelch: float | None = None
) -> tuple[Array, Array]:
    """FM-discriminate and slice by sign. Returns (levels, instantaneous freq Hz).

    An FSK transmitter's carrier stays on for the whole transmission (a space
    is just the other frequency), so the envelope is flat during a burst and
    only drops when the transmitter is off. There the discriminator outputs
    noise, so samples below `squelch` (default: half the burst envelope) are
    forced to 0 and come out as one long space.
    """
    f_inst = np.angle(x[1:] * np.conj(x[:-1])) * fs / (2 * np.pi)
    f_inst = _smooth(np.concatenate([[0.0], f_inst]), fs, smooth_us)
    env = _smooth(np.abs(x), fs, smooth_us)
    if squelch is None:
        squelch = 0.5 * np.percentile(env, 99.5)
    n = min(len(f_inst), len(env))
    levels = ((f_inst[:n] > 0) & (env[:n] > squelch)).astype(np.uint8)
    return levels, f_inst[:n]


def clean_timings(timings_us: list[int], min_us: float = 60.0) -> list[int]:
    """Merge glitches shorter than `min_us` into their neighbours (noise spikes)."""
    out: list[int] = []
    for d in timings_us:
        if out and (abs(d) < min_us or (d > 0) == (out[-1] > 0)):
            # same sign or a glitch: absorb into the previous run
            out[-1] = out[-1] + (abs(d) if out[-1] > 0 else -abs(d))
        else:
            out.append(d)
    return out


# --------------------------------------------------------------------------
# Flipper Zero RAW .sub files
# --------------------------------------------------------------------------


def write_flipper_sub(
    path: str | Path,
    timings_us: list[int],
    frequency: int = 433_920_000,
    preset: str = "ook650",
    per_line: int = 512,
) -> Path:
    """Write a Flipper Zero Sub-GHz RAW file (play it from Sub-GHz → Saved)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "Filetype: Flipper SubGhz RAW File",
        "Version: 1",
        f"Frequency: {int(frequency)}",
        f"Preset: {PRESETS.get(preset, preset)}",
        "Protocol: RAW",
    ]
    for k in range(0, len(timings_us), per_line):
        lines.append("RAW_Data: " + " ".join(str(int(d)) for d in timings_us[k : k + per_line]))
    path.write_text("\n".join(lines) + "\n")
    return path


def read_flipper_sub(path: str | Path) -> tuple[list[int], dict[str, str]]:
    """Read a RAW .sub file -> (timings_us, header fields)."""
    timings: list[int] = []
    header: dict[str, str] = {}
    for line in Path(path).read_text().splitlines():
        key, _, value = line.partition(":")
        if key.strip() == "RAW_Data":
            timings += [int(v) for v in value.split()]
        elif value:
            header[key.strip()] = value.strip()
    return timings, header
