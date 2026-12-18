# Lab 04: OFDM

**Goal:** understand why LTE and NR use OFDM. A wideband channel with
echoes becomes many narrow, flat subchannels. The cyclic prefix absorbs
the echoes, and equalisation becomes one complex division per subcarrier.

Read first: PySDR "OFDM"; Dahlman et al. *5G NR* ch. on OFDM numerology;
Tse & Viswanath ch. 3.4; ShareTechnote "LTE Frame Structure".

## Map to LTE/NR

| This lab | LTE | 5G NR |
|---|---|---|
| N = 64 FFT | 128 … 2048 FFT (1.4–20 MHz) | up to 4096 |
| 52 subcarriers | 72 … 1200 (12 per RB) | 12 per RB, up to 3300 |
| subcarrier spacing (arbitrary) | 15 kHz | 15·2^µ kHz (15/30/60/120) |
| preamble symbol | Cell-specific Reference Signals, scattered | DM-RS, CSI-RS |
| CP = 16 | normal CP ≈ 4.7 µs | scales with µ |

## Exercises

- [ ] Increase the echo delay beyond the CP length. Watch the BER explode (inter-symbol interference).
- [ ] Replace the preamble with LTE-style scattered pilots (every 6th subcarrier) and interpolate H between them.
- [ ] Add a 0.1-subcarrier frequency offset. What does inter-carrier interference look like? Estimate CFO from the CP correlation.
- [ ] Switch to 16-QAM and see how much better the channel estimate needs to be.
