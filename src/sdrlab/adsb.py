"""ADS-B / Mode S at 1090 MHz: PPM modulator, detector and a minimal decoder.

Reference: Junzi Sun, "The 1090 Megahertz Riddle" (https://mode-s.org/1090mhz/).

Air interface (sampled at 2 MS/s, i.e. 2 samples per 1 µs bit):
  preamble  8 µs, pulses at 0, 1.0, 3.5, 4.5 µs  -> samples 0, 2, 7, 9
  data      112 bits (DF17 extended squitter), pulse-position modulated:
            bit 1 = pulse in first half of the µs, bit 0 = second half
"""

from __future__ import annotations

import numpy as np

FS = 2_000_000
SPS = 2  # samples per bit at 2 MS/s
PREAMBLE = np.array([1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0], dtype=np.float32)
LONG_BITS = 112
GENERATOR = 0x1FFF409  # Mode S CRC-24 polynomial
CALLSIGN_CHARS = "#ABCDEFGHIJKLMNOPQRSTUVWXYZ##### ###############0123456789######"


def hex_to_bits(msg: str) -> np.ndarray:
    n = len(msg) * 4
    return np.array([(int(msg, 16) >> (n - 1 - i)) & 1 for i in range(n)], dtype=np.uint8)


def bits_to_hex(bits: np.ndarray) -> str:
    v = 0
    for b in bits:
        v = (v << 1) | int(b)
    return f"{v:0{len(bits) // 4}X}"


def crc24_remainder(msg: str) -> int:
    """Remainder of the whole message (data + parity). 0 means a valid DF17/18 frame."""
    v = int(msg, 16)
    nbits = len(msg) * 4
    for i in range(nbits - 1, 23, -1):
        if v & (1 << i):
            v ^= GENERATOR << (i - 24)
    return v & 0xFFFFFF


def modulate(msg: str, fs: int = FS) -> np.ndarray:
    """Pulse-amplitude envelope (real, 0/1) of preamble + PPM data at 2 MS/s."""
    if fs != FS:
        raise ValueError("this teaching modulator assumes 2 MS/s")
    data = np.zeros(len(msg) * 4 * SPS, dtype=np.float32)
    bits = hex_to_bits(msg)
    data[0::2] = bits
    data[1::2] = 1 - bits
    return np.concatenate([PREAMBLE, data])


def detect(mag: np.ndarray, min_ratio: float = 2.0) -> list[tuple[int, str]]:
    """Find CRC-valid 112-bit frames in a magnitude signal sampled at 2 MS/s.

    Returns [(sample_index, hex_message)].
    """
    mag = np.asarray(mag, dtype=np.float32)
    frame_len = len(PREAMBLE) + LONG_BITS * SPS
    n = len(mag) - frame_len
    if n <= 0:
        return []
    hi = mag[0:n] + mag[2 : n + 2] + mag[7 : n + 7] + mag[9 : n + 9]
    lo = mag[1 : n + 1] + mag[3 : n + 3] + mag[4 : n + 4] + mag[5 : n + 5] + mag[6 : n + 6]
    lo += mag[8 : n + 8]
    # 4 pulse samples vs 6 quiet samples: compare averages
    noise = np.median(mag) + 1e-12
    cand = np.flatnonzero((hi / 4 > min_ratio * (lo / 6 + 1e-12)) & (hi / 4 > 3 * noise))

    found: list[tuple[int, str]] = []
    last_end = -1
    for i in cand:
        if i < last_end:
            continue
        d = mag[i + len(PREAMBLE) : i + frame_len]
        bits = (d[0::2] > d[1::2]).astype(np.uint8)
        msg = bits_to_hex(bits)
        if (bits[0:5] @ [16, 8, 4, 2, 1]) in (17, 18) and crc24_remainder(msg) == 0:
            found.append((int(i), msg))
            last_end = i + frame_len
    return found


def downlink_format(msg: str) -> int:
    return int(msg[:2], 16) >> 3


def icao(msg: str) -> str:
    return msg[2:8]


def typecode(msg: str) -> int:
    return int(msg[8:10], 16) >> 3


def callsign(msg: str) -> str | None:
    """Decode the flight identification (type codes 1–4), else None."""
    if not 1 <= typecode(msg) <= 4:
        return None
    me = int(msg[8:22], 16)  # 56-bit ME field
    chars = [(me >> (42 - 6 * k)) & 0x3F for k in range(8)]
    return "".join(CALLSIGN_CHARS[c] for c in chars).replace("#", "").strip()
