"""Lab 05: ADS-B at 1090 MHz: find aircraft in IQ samples.

Run:  make lab L=05
      make lab L=05 ARGS="--file captures/adsb.sigmf-data"
      (capture: python -m sdrlab capture --backend uhd --freq 1090e6 --rate 2e6 \
                --seconds 10 --gain 40 -o captures/adsb)
"""

# %% Setup
import argparse

import matplotlib.pyplot as plt
import numpy as np

from sdrlab import adsb, iqfile, plots

ap = argparse.ArgumentParser()
ap.add_argument("--file", help="SigMF capture at 1090 MHz, 2 MS/s")
args, _ = ap.parse_known_args()
out = plots.outdir(__file__)
rng = np.random.default_rng(0)

# %% 1. Synthesise a capture: three squitters from two aircraft, random phase, noise
messages = [
    "8D4840D6202CC371C32CE0576098",  # KLM1023 identification (mode-s.org reference)
    "8D406B902015A678D4D220AA4BDA",  # EZY85MH identification (mode-s.org reference)
    "8D4840D6202CC371C32CE0576098",
]
x = np.zeros(60_000, dtype=np.complex64)
starts = [5_000, 23_000, 47_000]
for s, m in zip(starts, messages, strict=True):
    burst = adsb.modulate(m) * rng.uniform(0.5, 1.0)
    x[s : s + len(burst)] += burst * np.exp(1j * rng.uniform(0, 2 * np.pi))
x += 0.08 * (rng.standard_normal(len(x)) + 1j * rng.standard_normal(len(x)))

if args.file:
    x = iqfile.read_iq(args.file)
    rate = iqfile.read_meta(args.file).get("sample_rate")
    if rate and rate != adsb.FS:
        raise SystemExit(f"capture is {rate} S/s; this decoder expects 2 MS/s")

# %% 2. Pulse-position modulation lives in the magnitude: phase is irrelevant
mag = np.abs(x)
frames = adsb.detect(mag)

print(f"{len(frames)} CRC-valid frame(s)")
for i, m in frames:
    cs = adsb.callsign(m)
    tc = adsb.typecode(m)
    print(f"  t={i / adsb.FS * 1e3:9.3f} ms  ICAO {adsb.icao(m)}  TC {tc:2d}  {m}  {cs or ''}")

# %% 3. Look at one burst: preamble pulses at 0, 1, 3.5, 4.5 µs then 1 µs bits
if frames:
    i0 = frames[0][0]
    seg = mag[i0 - 10 : i0 + 16 + 40]
    fig, ax = plt.subplots(figsize=(11, 3.5))
    ax.step((np.arange(len(seg)) - 10) / 2, seg, where="post")
    ax.axvspan(0, 8, alpha=0.15, color="orange", label="preamble (8 µs)")
    ax.set_xlabel("µs from preamble start")
    ax.set_ylabel("|x|")
    ax.legend()
    ax.set_title(f"Mode S burst from {adsb.icao(frames[0][1])}")
    plots.save(fig, out, "00_burst")

plots.finish()
