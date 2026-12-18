# Lab 03: Digital modulation

**Goal:** the core of every digital radio (GSM's GMSK, LTE's QPSK–256QAM,
ADS-B's PPM are all variations): map bits to symbols, shape pulses, filter
on receive, sample at the right instant, and measure errors.

Read first: PySDR ch. "Digital Modulation", "Pulse Shaping", "Synchronization";
Proakis & Salehi ch. 3–4 (or MIT 6.02 lecture notes on modulation).

## Exercises

- [ ] Implement 16-QAM (Gray-coded) and add its theoretical BER curve.
- [ ] Sample the matched filter output one sample early/late. Watch the constellation smear (timing error).
- [ ] Remove the 150 Hz CFO: estimate it by raising QPSK symbols to the 4th power (`np.angle(np.mean(s**4))`), or build a Costas loop (PySDR "Synchronization").
- [ ] Implement Mueller & Müller timing recovery so you no longer need to know `delay`.

## With hardware (cabled loopback only)

Connect USRP TX → **30–40 dB attenuator** → RX (or ANTSDR TX → RX).
In GNU Radio Companion: Random Source → Constellation Modulator (QPSK) →
UHD Sink, and UHD Source → Symbol Sync → Costas Loop → Constellation Sink.
See `docs/legal.md` before you remove the cable.

## With the FieldFox

Measure the loss of your cables and attenuators first ([R3](../../hardware/fieldfox.md#r3-measure-the-loss-of-cables-and-attenuators-source--sa-or-na-s21)).
Then put the cabled QPSK transmitter into the FieldFox through ≥ 30 dB of
attenuation ([R4](../../hardware/fieldfox.md#r4-check-what-your-sdr-transmits-sa-mode-labs-03-and-08-before-any-real-use)):
build a TX gain → dBm table, measure occupied bandwidth for each roll-off β,
and find the LO leakage, IQ image and harmonics.
