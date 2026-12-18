# Keysight FieldFox (handheld RF analyser)

The FieldFox is the lab's **reference instrument**. An SDR tells you
signal levels in dBFS, relative to its own ADC. The FieldFox tells you
**absolute power in dBm**, a **calibrated spectrum**, and (in cable &
antenna / VNA modes) **how well an antenna or cable is matched**. Use it to
check what the SDR shows, to calibrate the SDR, and to verify every
transmit setup before it is connected to anything else.

In this course the FieldFox is operated **from its front panel**. Each
recipe says which mode it needs, because not every unit has every mode.

## What does our unit have?

**Keysight N9915C**, firmware A.13.30: a vector network analyser plus
microwave spectrum analyser, **5 kHz – 10 GHz**. That covers every band in
this course, including n78 (3.3–3.8 GHz) and 2.4/5.8 GHz ISM.

Installed options (from *System → Installed Options*; names from Keysight's N9915C product page):

| Option | Name | Used in |
|---|---|---|
| 210 | VNA transmission/reflection (S21, S11) | R3, R5 |
| 211 | VNA full 2-port S-parameters (S11, S21, S12, S22) | R3 |
| 233 | Spectrum analyser | R1, R2, R4, R6 |
| 235 | Pre-amplifier (lower noise floor) | R1, R6: weak signals |
| 236 | Interference analyser and spectrogram | R1, R6: waterfall view, like gqrx |
| 238 | SA time gating | R6: spectrum of TDD (n78) / GSM bursts only while on |
| 307 | GPS receiver | geotagging drive/walk measurements |
| 308 | Vector voltmeter | phase/electrical length of cables |
| 309 | DC bias variable voltage source | powering an active (LNA) antenna, e.g. GPS |
| 310 | Built-in power meter | R2, R4: channel power / TX output power |
| 312 | Channel scanner | R6: scanning many carriers at once |
| 350 | Real-time spectrum analyser (100 MHz real-time BW) | catching short bursts: ADS-B, GSM, TDD |
| 370 | Over-the-air LTE FDD | R6: decode cell info / PCI |
| 371 | Over-the-air LTE TDD | R6 |
| 378 | Over-the-air 5G NR | R6: SSB / PCI, n78 |
| B10 | 120 MHz analysis bandwidth | wideband NR captures |

Still to check on the unit:

| | |
|---|---|
| Cable & Antenna Test (CAT) mode in the *Mode* menu | yes / no (otherwise use NA mode, S11) |
| Tracking generator (SA mode with source on, from 210 + 233) | yes / no |
| Max safe input (printed next to the RF port) | ______ dBm |

## Safety first

- **Check the maximum input level** printed next to the port before connecting anything that transmits. When in doubt, put a **30–40 dB attenuator** in front and add its loss back in as a reference-level offset (*Amplitude → Ref Level Offset* or *External Gain*).
- Never connect a power amplifier output directly.
- The same transmit rules apply as everywhere else in this repo: [`docs/legal.md`](../docs/legal.md). The FieldFox measures *conducted* signals here, through cables.

## Recipes

### R1. Is my SDR seeing what's really there? (SA mode, any lab with a receiver)

1. Connect the antenna to the FieldFox, tune to the band (e.g. 88–108 MHz, centre 98 MHz, span 20 MHz).
2. Note the strongest station's level in dBm with a marker (*Marker → Peak*).
3. Move the antenna to the SDR, capture the same span, and compare the spectrum shapes in `inspectrum` or with `plots.spectrum`.
4. Look for what's on one and not the other: SDR **DC spike**, **IQ-image** spurs mirrored around the centre, **aliasing** of out-of-band stations (lab 01), front-end overload when gain is too high.

### R2. Calibrate SDR receive level: dBFS → dBm (SA mode, labs 00–02, 05, 06)

Goal: one number, the *offset* in dB, so that `dBm = dBFS + offset` at a
given frequency and gain setting.

1. With R1's setup, measure **channel power** of one FM station on the FieldFox (*Measure → Channel Power*, 200 kHz bandwidth), or read a marker on a narrow signal. Call it `P_ff` dBm.
2. Capture the same station with the SDR at a fixed gain.
3. In Python:

   ```python
   from sdrlab import dsp, iqfile
   x = iqfile.read_iq("captures/fm.sigmf-data")
   p_sdr = dsp.band_power_dbfs(x, 2.4e6, -100e3, 100e3)   # station at the centre
   offset = P_ff - p_sdr                                   # dB, valid for this freq + gain
   ```

4. Repeat at another gain setting and at 1090 MHz. How linear is the SDR gain control? Record a small table in `hardware/usrp.md`.

Use the offset to report real levels: ADS-B bursts in dBm, the LTE cell's RSRP estimate, the noise floor in dBm/Hz.

### R3. Measure the loss of cables and attenuators (source + SA, or NA S21)

Your TX → attenuator → RX bench (labs 03 and 08) depends on knowing the loss.

- **NA mode:** calibrate (*Cal → Response/Thru*), then measure S21 of each cable and attenuator across the band you'll use.
- **No NA:** use the FieldFox source, or a known SDR TX tone, measured once direct and once through the component. The difference is the loss.

Write the measured losses on a label on each attenuator.

### R4. Check what your SDR transmits (SA mode, labs 03 and 08, before any real use)

Cable the SDR TX → **30–40 dB attenuator** → FieldFox. Then measure:

1. **Output power** (channel power) versus the UHD/IIO TX gain setting: build a gain → dBm table.
2. **Occupied bandwidth** of your QPSK signal for RRC roll-off β = 0.1, 0.35, 1.0. Compare with `Rs(1+β)` from lab 03.
3. **Spurs and harmonics:** widen the span to 3× the carrier. Expect the LO leakage at centre, the IQ image, and the 2nd/3rd harmonics. **This check is mandatory before any licensed on-air transmission.** Ham rules limit spurious emissions.
4. **ACPR** (adjacent channel power ratio) as you raise TX gain: watch spectral regrowth when the SDR's output starts to compress.
5. For lab 08: the **eNodeB/gNB output** of your own srsRAN/OAI cell, and the T2K small cell, before connecting a UE.

### R5. Tune and verify an antenna (CAT or NA mode, lab 05 and ham bands)

1. Calibrate at the end of the cable (*Cal → Open/Short/Load*, or the QuickCal function if available).
2. Measure **return loss / VSWR** of a home-made 1090 MHz quarter-wave ground plane (about 69 mm).
3. Trim the radiator and watch the dip move. Aim for VSWR < 1.5 (return loss > 14 dB) at 1090 MHz.
4. Do the same for a 2 m / 70 cm antenna (144–146 / 430–440 MHz).
5. Use **distance-to-fault** to find a bad connector or damaged cable.

Then compare ADS-B decode rates (lab 05) before and after trimming.

### R6. Look at real cellular carriers (SA mode; LTE/NR option if installed; labs 06–07)

- SA: find GSM/LTE/NR carriers, measure channel power and occupied bandwidth, and see the TDD on/off pattern of n78 in zero-span mode.
- If the LTE/5G option is installed, it decodes the cell's **PCI**. Check it against the N_ID_2 your PSS detector finds in lab 06 (`PCI mod 3`).

## Learning material

- Keysight *Spectrum Analysis Basics* (Application Note 150): how an SA works, RBW/VBW, noise floor, detectors.
- Keysight *Network Analyzer Basics*: S-parameters, calibration, return loss.
- The FieldFox *User's Guide* for your model (Keysight website): each mode's front-panel workflow.
