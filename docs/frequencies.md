# Frequency cheat sheet (Europe / Cyprus)

Verify against the current national frequency allocation table. Band
edges below are the common European allocations.

## Easy receive targets

| Signal | Frequency | Mode / notes | Lab |
|---|---|---|---|
| Broadcast FM | 87.5–108 MHz | WBFM, 75 kHz dev, 50 µs de-emphasis, RDS at 57 kHz | 02 |
| Airband voice | 118–137 MHz | AM, 8.33 kHz channel spacing | 02 |
| ACARS | 131.525 / 131.725 / 131.825 MHz | 2400 bps MSK on AM (`acarsdec`) | |
| VDL Mode 2 | 136.975 MHz (+ others) | D8PSK (`dumpvdl2`) | |
| Weather satellites | 137–138 MHz | Meteor-M LRPT (QPSK). NOAA APT was retired in 2025 (`SatDump`) | |
| Marine AIS | 161.975 / 162.025 MHz | GMSK 9600 bps | |
| ADS-B / Mode S | 1090 MHz | PPM, 1 Mbps; 2 MS/s capture | 05 |
| GPS L1 C/A | 1575.42 MHz | needs active antenna + bias-T; signals below noise floor | |
| SRD / ISM 433 | 433.05–434.79 MHz (433.92 centre) | OOK/FSK remotes, sensors; Flipper Zero TX | 09 |
| SRD 868 | 863–870 MHz (sub-bands) | LoRa, sensors, alarms; duty-cycle limited | 09 |

## Amateur bands (licence needed to transmit)

| Band | Frequency | Notes |
|---|---|---|
| HF | 3.5, 7, 14, 21, 28 MHz … | needs an upconverter/direct-sampling SDR or a USRP with LFRX/BasicRX |
| 6 m | 50–52 MHz | check national allocation |
| 2 m | 144–146 MHz | FM repeaters, SSB, **APRS 144.800 MHz** |
| 70 cm | 430–440 MHz | FM repeaters, digital voice |
| 23 cm | 1240–1300 MHz | |

## Cellular (receive only; see `legal.md`)

Cyprus MCC = **280**.

| Tech | Band | Downlink (BTS → phone) | Uplink |
|---|---|---|---|
| GSM | 900 (P-GSM / E-GSM) | 935–960 MHz | 890–915 MHz |
| GSM | 1800 (DCS) | 1805–1880 MHz | 1710–1785 MHz |
| UMTS | B1 (2100) | 2110–2170 MHz | 1920–1980 MHz |
| LTE | B20 (800) | 791–821 MHz | 832–862 MHz |
| LTE | B8 (900) | 925–960 MHz | 880–915 MHz |
| LTE | B3 (1800) | 1805–1880 MHz | 1710–1785 MHz |
| LTE | B7 (2600) | 2620–2690 MHz | 2500–2570 MHz |
| NR | n78 | 3300–3800 MHz (TDD) | same |
| NR | n28 (700) | 758–803 MHz | 703–748 MHz |

Which bands each operator actually uses changes over time. Scan
(`grgsm_scanner`, srsRAN `cell_search`) or check a phone's field-test mode.

EARFCN / NR-ARFCN ↔ frequency: TS 36.101 §5.7.3 and TS 38.104 §5.4.2, or
the ShareTechnote calculators.
