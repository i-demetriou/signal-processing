# Labs

Each lab has a `README.md` (goals, reading, exercises, hardware step) and,
where it can run without a radio, a `lab.py` built from `# %%` cells. Run
it top to bottom with `make lab L=NN`, or cell by cell in VS Code / Jupyter
(jupytext). Figures go to `labs/NN-*/out/`.

| # | Lab | Runs without HW | Hardware step | FieldFox |
|---|---|---|---|---|
| 00 | [IQ basics](00-iq-basics/) | ✅ | live FFT, DC spike | SDR vs analyser view |
| 01 | [Sampling, aliasing, filters](01-sampling-aliasing/) | ✅ | analog bandwidth vs aliasing | find out-of-band signals |
| 02 | [AM / FM](02-analog-modulation/) | ✅ | broadcast FM → WAV, airband AM | dBFS→dBm calibration |
| 03 | [Digital modulation](03-digital-modulation/) | ✅ | cabled QPSK loopback (TX!) | TX power, OBW, spurs |
| 04 | [OFDM](04-ofdm/) | ✅ | (theory for LTE/NR) |  |
| 05 | [ADS-B 1090 MHz](05-adsb/) | ✅ | decode real aircraft | antenna VSWR |
| 06 | [LTE cell search (PSS)](06-lte-cell-search/) | ✅ | find real eNodeBs | carrier power, PCI |
| 07 | [GSM broadcast](07-gsm-broadcast/) | (guide) | gr-gsm + Wireshark | find BCCH carriers |
| 08 | [Own 2G/LTE/5G network](08-own-lte-5g-network/) | (guide, ZMQ) | srsRAN / OAI / Osmocom + Open5GS | cell output, path loss |
| 09 | [Sub-GHz OOK/FSK with a Flipper Zero](09-subghz-flipper/) (after 03) | ✅ | Flipper TX → SDR decode | spectrogram, FSK tones, time gating |

FieldFox recipes (R1–R6) are in [`hardware/fieldfox.md`](../hardware/fieldfox.md).

Ham radio work (2 m / 70 cm FM, APRS, SSB, digital modes) builds on labs
02–03; see `docs/roadmap.md`.
