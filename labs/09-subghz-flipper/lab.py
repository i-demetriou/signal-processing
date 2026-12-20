"""Lab 09: sub-GHz OOK / 2-FSK with a Flipper Zero as the transmitter.

Run:  make lab L=09                     # synthetic; also writes .sub files for the Flipper
      make lab L=09 ARGS="--file captures/flipper.sigmf-data --mod ook"
      (capture, SDR tuned 200 kHz below the Flipper to dodge the DC spike:
       python -m sdrlab capture --backend uhd --freq 433.72e6 --rate 1e6 \
              --seconds 3 --gain 30 -o captures/flipper)
"""

# %% Setup
import argparse

import matplotlib.pyplot as plt
import numpy as np

from sdrlab import dsp, iqfile, ook, plots, signals

ap = argparse.ArgumentParser()
ap.add_argument("--file", help="SigMF capture containing the Flipper's bursts")
ap.add_argument("--mod", choices=["ook", "fsk"], default="ook")
ap.add_argument("--offset", type=float, help="burst freq - capture centre, Hz (default: auto)")
ap.add_argument("--code", default="A5C3F0", help="hex code to put in the generated .sub files")
ap.add_argument("--te", type=float, default=350.0, help="short pulse length, µs")
ap.add_argument("--freq", type=float, default=433.92e6, help="Flipper TX frequency, Hz")
args, _ = ap.parse_known_args()
out = plots.outdir(__file__)
rng = np.random.default_rng(0)


def hex_to_bits(h: str) -> np.ndarray:
    return np.array([int(b) for b in bin(int(h, 16))[2:].zfill(4 * len(h))], dtype=np.uint8)


def bits_to_hex(b: np.ndarray) -> str:
    v = int("".join(map(str, b)), 2) if len(b) else 0
    return f"{v:0{(len(b) + 3) // 4}X}"


# %% 1. Make the code and the Flipper files
#      Copy these to the Flipper's SD card (qFlipper, or USB mass storage) under
#      /ext/subghz/, then play them from Sub-GHz → Saved → <file> → Send.
bits = hex_to_bits(args.code)
timings = ook.pwm_encode(bits, te_us=args.te, repeats=4)
for mod, preset in (("ook", "ook650"), ("fsk", "fsk476")):
    p = ook.write_flipper_sub(out / f"sdrlab_{mod}.sub", timings, int(args.freq), preset)
    print(f"  wrote {p.name}: code {args.code} ({len(bits)} bits), te {args.te:.0f} µs, {preset}")

# %% 2. The signal: synthetic (what the SDR would see) or a real capture
if args.file:
    x = iqfile.read_iq(args.file)
    meta = iqfile.read_meta(args.file)
    fs = meta.get("sample_rate") or 1e6
    fc = meta.get("frequency") or 0.0
    mod = args.mod
    title = f"{args.file} ({mod.upper()})"
else:
    fs, fc, mod = 1e6, args.freq - 200e3, args.mod
    off = np.zeros(int(0.02 * fs), dtype=np.complex64)
    burst = ook.modulate(ook.timings_to_levels(timings, fs), fs, mod, deviation=47.6e3)
    x = np.concatenate([off, burst, off])
    x = signals.freq_shift(x, 200e3 + 2.5e3, fs)  # 200 kHz offset tuning + 2.5 kHz crystal error
    x = signals.awgn(x.astype(np.complex64), 10, rng)
    title = f"synthetic {mod.upper()}, code {args.code}, SNR 10 dB"


# %% 3. Find the burst in frequency (skip the SDR's DC spike), shift it to 0 Hz, filter
def find_offset(x: np.ndarray, fs: float, mod: str) -> float:
    """OOK: the carrier peak. FSK: midway between the two tone peaks."""
    f, p = dsp.psd(x, fs, nfft=8192)
    p = p.copy()
    p[np.abs(f) < 5e3] = -np.inf  # ignore the SDR's DC spike / LO leakage
    k1 = int(np.argmax(p))
    if mod == "ook":
        return float(f[k1])
    p[np.abs(f - f[k1]) < 10e3] = -np.inf  # mask the first tone, find the second
    k2 = int(np.argmax(p))
    return float((f[k1] + f[k2]) / 2)


offset = find_offset(x, fs, mod) if args.offset is None else args.offset
print(f"  burst offset from centre: {offset / 1e3:+.1f} kHz  →  {(fc + offset) / 1e6:.4f} MHz")
bb = signals.freq_shift(x, -offset, fs)
bb = dsp.lowpass(bb, 60e3 if mod == "ook" else 120e3, fs, numtaps=101)

# %% 4. Demodulate to levels → timings → bits
if mod == "ook":
    levels, trace, thr = ook.ook_levels(bb, fs)
else:
    levels, trace = ook.fsk_levels(bb, fs)
    thr = 0.0
t_us = ook.clean_timings(ook.levels_to_timings(levels, fs))
frames = ook.pwm_decode(t_us)
print(f"  {len(frames)} frame(s) decoded")
for k, fr in enumerate(frames):
    ok = "✓" if args.file is None and np.array_equal(fr.bits, bits) else ""
    print(
        f"   #{k}: {bits_to_hex(fr.bits)}  ({len(fr.bits)} bits, te ≈ {fr.te_us:.0f} µs, "
        f"t = {fr.start_us / 1e3:.1f} ms) {ok}"
    )

# %% 5. Plots: one frame of the demodulated trace, the spectrum, the waterfall
fig, ax = plt.subplots(3, 1, figsize=(11, 10))
if frames:
    t0 = frames[0].start_us * 1e-6
    frame_s = (len(frames[0].bits) * 4 + 32) * frames[0].te_us * 1e-6
    a, b = int(t0 * fs), int((t0 + frame_s) * fs)
else:
    a, b = 0, min(len(trace), int(0.05 * fs))
tt = np.arange(a, b) / fs * 1e3
ax[0].plot(tt, trace[a:b], lw=0.8, label="envelope" if mod == "ook" else "inst. freq [Hz]")
ax[0].axhline(thr, color="r", ls="--", lw=0.8, label="threshold")
scale = np.max(np.abs(trace[a:b])) if b > a else 1.0
ax[0].plot(tt, levels[a:b] * scale, "k", lw=0.8, alpha=0.6, label="sliced")
ax[0].set_xlabel("Time [ms]")
ax[0].legend(loc="upper right")
ax[0].set_title(title)
plots.spectrum(ax[1], x, fs, fc=fc, nfft=4096)
ax[1].set_title("Captured spectrum (note the DC spike at the centre on real SDRs)")
plots.spectrogram(ax[2], x, fs, fc=fc, nfft=512)
ax[2].set_title("Waterfall: the repeated frames")
plots.save(fig, out, "00_subghz")

plots.finish()
