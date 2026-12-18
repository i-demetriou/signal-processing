# Lab 06: LTE cell search (receive only)

**Goal:** repeat the first thing a phone does at power-on: find the PSS
(timing + N_ID_2), then the SSS (frame timing + N_ID_1, cell ID =
3·N_ID_1 + N_ID_2), then decode the MIB on the PBCH. This lab implements
the PSS step; the rest are exercises with srsRAN as a reference.

Read first: 3GPP TS 36.211 §6.11 (sync signals) and §6.6 (PBCH);
ShareTechnote "LTE Cell Search"; Sesia et al. *LTE: The UMTS Long Term
Evolution* ch. 7.

> Receiving and decoding broadcast sync/system information is how every
> phone finds a network. Decoding or recording user traffic is not allowed.
> See `docs/legal.md`.

## Run

```bash
make lab L=06       # synthetic cell
```

## Real cells in Cyprus

LTE carriers in Cyprus are on bands 3 (1800), 7 (2600) and 20 (800). Find
centre frequencies first, either with srsRAN 4G's scanner or a phone's
engineering/field-test screen (EARFCN → frequency: ShareTechnote has a
calculator):

```bash
# srsRAN 4G: build from source (github.com/srsran/srsRAN_4G). Example names vary by version; look in lib/examples.
cell_search -b 3          # scan band 3, prints cell ID, PRBs, frequency
```

Then capture 50 ms at 1.92 MS/s exactly on the carrier centre:

```bash
python -m sdrlab capture --backend uhd --freq 1815e6 --rate 1.92e6 --seconds 0.05 --gain 40 -o captures/lte
make lab L=06 ARGS="--file captures/lte.sigmf-data"
```

The B210 and ANTSDR reach 1.92 MS/s exactly (AD9361 supports it). Your N_ID_2
should match what `cell_search` reports (`cell_id % 3`).

## Exercises

- [ ] Estimate the fractional CFO from the cyclic prefix (correlate CP with the symbol end) and remove it.
- [ ] Implement SSS detection (36.211 §6.11.2): m-sequences, find N_ID_1 and whether you're in subframe 0 or 5.
- [ ] Compute the cell ID and compare with srsRAN `cell_search`.
- [ ] Stretch: extract the PBCH resource elements and decode the MIB (bandwidth, SFN), checking against srsRAN `pdsch_ue` output.
- [ ] 5G NR: the SSB uses PSS/SSS m-sequences of length 127 (TS 38.211 §7.4.2). Adapt `lte.py` for an n78 cell. Note: NR SSB is not necessarily at carrier centre (GSCN raster).

## With the FieldFox

Find carriers and measure their channel power and bandwidth in SA mode.
Then use our N9915C's over-the-air LTE (options 370/371) or 5G NR (378)
mode on the same carrier. The PCI it decodes should satisfy
`PCI mod 3 == N_ID_2` from your detector ([R6](../../hardware/fieldfox.md#r6-look-at-real-cellular-carriers-sa-mode-ltenr-option-if-installed-labs-0607)).
