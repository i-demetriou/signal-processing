"""Lab 06: LTE cell search, step 1: find the Primary Synchronisation Signal.

Run:  make lab L=06
      make lab L=06 ARGS="--file captures/lte.sigmf-data"
      (capture at the carrier centre: python -m sdrlab capture --backend uhd \
        --freq <EARFCN centre Hz> --rate 1.92e6 --seconds 0.05 --gain 40 -o captures/lte)

Receive-only: we look at the broadcast synchronisation signals every phone uses.
"""

# %% Setup
import argparse

import matplotlib.pyplot as plt
import numpy as np

from sdrlab import iqfile, lte, plots, signals

ap = argparse.ArgumentParser()
ap.add_argument("--file", help="SigMF capture at 1.92 MS/s centred on an LTE carrier")
args, _ = ap.parse_known_args()
out = plots.outdir(__file__)
rng = np.random.default_rng(0)

# %% 1. The three PSS sequences are Zadoff–Chu: constant amplitude, sharp autocorrelation
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for nid2 in range(3):
    d = lte.pss_sequence(nid2)
    ax[0].plot(np.unwrap(np.angle(d)), label=f"N_ID_2={nid2} (root {lte.PSS_ROOTS[nid2]})")
ax[0].set_title("PSS phase per subcarrier (|d| = 1)")
ax[0].set_xlabel("n")
ax[0].legend()
p0 = lte.pss_time(0)
ac = np.abs(np.correlate(np.tile(p0, 3), p0, mode="valid")) / np.vdot(p0, p0).real
ax[1].plot(ac)
ax[1].set_title("Periodic autocorrelation of PSS 0 (time domain)")
plots.save(fig, out, "00_pss")

# %% 2. Synthetic cell (N_ID_2 = 1) at 0 dB SNR with a 2 kHz frequency offset
if args.file:
    x = iqfile.read_iq(args.file)
    rate = iqfile.read_meta(args.file).get("sample_rate")
    if rate and abs(rate - lte.FS) > 1:
        raise SystemExit(f"capture is {rate} S/s; resample to 1.92 MS/s first")
    title = args.file
else:
    x, _ = lte.synth_downlink(1, num_half_frames=6, rng=rng)
    x = signals.freq_shift(signals.awgn(x, 0.0, rng), 2e3, lte.FS)
    title = "synthetic cell, N_ID_2 = 1, SNR 0 dB, CFO 2 kHz"

# %% 3. Correlate against all three PSS candidates
c = lte.pss_correlate(x)
nid2, idx, peak = lte.detect_pss(x)
print(f"detected N_ID_2 = {nid2}, strongest peak at sample {idx}, metric {peak:.2f}")

peaks = np.flatnonzero(c[nid2] > 0.6 * peak)
if len(peaks) > 1:
    spacing = np.diff(peaks)
    spacing = spacing[spacing > 100]
    if len(spacing):
        print(
            f"peak spacing ≈ {np.median(spacing):.0f} samples = "
            f"{np.median(spacing) / lte.FS * 1e3:.2f} ms (expect 9600 = 5 ms)"
        )

fig, ax = plt.subplots(figsize=(11, 4))
t_ms = np.arange(c.shape[1]) / lte.FS * 1e3
for k in range(3):
    ax.plot(t_ms, c[k], lw=0.8, label=f"N_ID_2 = {k}")
ax.set_xlabel("Time [ms]")
ax.set_ylabel("normalised correlation")
ax.set_title(title)
ax.legend()
plots.save(fig, out, "01_pss_search")

plots.finish()
