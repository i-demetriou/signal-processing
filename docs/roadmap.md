# Study plan and resources

A self-paced path from "what is IQ?" to running your own LTE/5G network
with the lab's USRP, ANTSDR, Octasic and T2K hardware. Times assume
~6–8 hours a week. Each phase lists what to learn, which lab to do, and
what to read or watch.

---

## Phase 0: Foundations (weeks 1–3)

**Learn:** complex numbers and phasors, the Fourier transform and its
intuition, convolution, linear time-invariant systems, dB/dBm, noise.

- Lab: [00 IQ basics](../labs/00-iq-basics/)
- Watch: 3Blue1Brown *"But what is the Fourier Transform? A visual introduction"*; Steve Brunton's *Fourier Analysis* playlist
- Course: **MIT RES.6-007 *Signals and Systems*** (Alan Oppenheim's lectures), lectures 1–12
- Read: PySDR ch. 1–4; Smith, *The Scientist and Engineer's Guide to DSP* ch. 1–12 (free)

**Done when:** you can explain why an SDR outputs complex samples and predict
what a spectrum will look like before you plot it.

## Phase 1: Discrete-time DSP (weeks 4–6)

**Learn:** sampling theorem, aliasing, DFT/FFT and windowing, FIR/IIR filter
design, decimation/interpolation, polyphase resampling.

- Lab: [01 Sampling & filters](../labs/01-sampling-aliasing/)
- Course: **MIT RES.6-008 *Digital Signal Processing*** (Oppenheim) or **MIT 6.341 *Discrete-Time Signal Processing*** (OCW)
- Read: Lyons, *Understanding Digital Signal Processing* ch. 1–5 and 10; PySDR "Filters", "Sampling"
- Optional MOOC: EPFL *Digital Signal Processing* (Prandoni & Vetterli) + their free book *Signal Processing for Communications*

## Phase 2: Radio hardware and your first receptions (weeks 7–9)

**Learn:** superheterodyne vs direct-conversion receivers, LO, mixers, gain
staging, noise figure, dynamic range, antennas (λ/4, dipole), DC offset and
IQ imbalance, UHD / SoapySDR / libiio driver stacks.

- Labs: [02 AM/FM](../labs/02-analog-modulation/) (real broadcast FM → WAV), airband AM, [05 ADS-B](../labs/05-adsb/)
- Hardware: [`hardware/usrp.md`](../hardware/usrp.md), [`hardware/antsdr.md`](../hardware/antsdr.md)
- **FieldFox** ([`hardware/fieldfox.md`](../hardware/fieldfox.md)): learn the spectrum analyser (RBW, reference level, markers, channel power). Check what the SDR shows against it (R1) and calibrate SDR dBFS to dBm (R2)
- Tools: gqrx / SDR++, inspectrum, GNU Radio Companion, `uhd_fft`
- Watch: **Great Scott Gadgets *SDR with HackRF*** lessons (Michael Ossmann): the concepts apply to any SDR; W2AEW videos on RF measurement
- Read: *Software-Defined Radio for Engineers* (Collins, Getz, Pu, Wyglinski, Analog Devices, free PDF; written around the AD9361/Pluto, same chip as B210/ANTSDR) ch. 1–5; Ettus Knowledge Base "Getting started" app notes

## Phase 3: Digital communications (weeks 10–14)

**Learn:** baseband pulses, matched filters, Nyquist ISI criterion,
BPSK/QPSK/QAM/FSK/GMSK, BER vs Eb/N0, synchronisation (carrier, timing,
frame), channel coding basics (convolutional, CRC, LDPC/polar overview).

- Labs: [03 Digital modulation](../labs/03-digital-modulation/), cabled TX/RX loopback in GNU Radio
- FieldFox: measure cable/attenuator loss (R3), then your QPSK transmitter's power, occupied bandwidth, spurs and ACPR (R4)
- Lab: [09 Sub-GHz OOK/FSK with a Flipper Zero](../labs/09-subghz-flipper/): your first over-the-air decode of a transmitter you control. Python writes the code, the Flipper sends it at 433.92 MHz, the SDR decodes it, the FieldFox measures it ([`hardware/flipper.md`](../hardware/flipper.md))
- Course: **MIT 6.02 *Introduction to EECS II: Digital Communication Systems*** (OCW), then **MIT 6.450 *Principles of Digital Communications I*** (Gallager)
- Watch: **Iain Explains Signals, Systems, and Digital Comms** (YouTube): short, clear explanations of exactly these topics
- Read: PySDR "Synchronization", "Pulse Shaping"; Johnson, Sethares & Klein, *Software Receiver Design*; Proakis & Salehi, *Digital Communications* (reference)

## Phase 4: Ham radio and the licence (in parallel with phase 3)

**Learn:** band plans, propagation (HF/VHF/UHF), SSB/CW/FM, digital modes
(APRS, FT8, PSK31), regulations and operating practice.

- Exam: **CEPT HAREC** (in Cyprus, coordinated with the regulator; **CARS**, the Cyprus Amateur Radio Society, runs courses and exam guidance)
- Practice: APRS RX on 144.800 MHz with `direwolf`; listen to local 2 m / 70 cm repeaters; after licensing, TX from GNU Radio through a proper filter/amp chain
- FieldFox: build and tune 2 m / 70 cm antennas for low VSWR (R5); verify harmonics and spurious emissions of any TX chain before going on air (R4)
- Read: *ARRL Handbook*, *ARRL Antenna Book*; the CEPT T/R 61-02 HAREC syllabus
- Watch: *Ham Radio Crash Course* (YouTube)

## Phase 5: Wireless systems and OFDM (weeks 15–18)

**Learn:** multipath and fading, delay spread vs coherence bandwidth, OFDM
and the cyclic prefix, channel estimation, MIMO basics, link budgets.

- Lab: [04 OFDM](../labs/04-ofdm/)
- Read: **Tse & Viswanath, *Fundamentals of Wireless Communication*** (free PDF on David Tse's Stanford page) ch. 2–3; Goldsmith, *Wireless Communications*
- Course: Stanford EE359 (Goldsmith) lecture notes; **MIT 6.973 *Communication System Design*** (OCW)
- Watch: Iain Explains: OFDM, MIMO, fading playlists

## Phase 6: Cellular standards, receive only (weeks 19–24)

**Learn:** GSM (TDMA, GMSK, logical channels), UMTS (WCDMA, spreading codes,
mainly theory: open tooling is weak), LTE (frame structure, PSS/SSS, PBCH,
PDCCH, RRC/NAS), 5G NR (numerology, SSB, BWP, SA vs NSA).

- Labs: [06 LTE cell search](../labs/06-lte-cell-search/), [07 GSM broadcast](../labs/07-gsm-broadcast/)
- Websites: **ShareTechnote** (sharetechnote.com), the most practical LTE/NR reference; **3GPP specifications** (3gpp.org): TS 36.211/36.212/36.213/36.331 (LTE), TS 38.211/38.212/38.213/38.331 (NR); Osmocom wiki
- Books:
  - Mouly & Pautet, *The GSM System for Mobile Communications*
  - Holma & Toskala, *WCDMA for UMTS*
  - Sesia, Toufik & Baker, *LTE: The UMTS Long Term Evolution*
  - Dahlman, Parkvall & Sköld, *5G NR: The Next Generation Wireless Access Technology*
- Watch: GRCon talks on the GNU Radio YouTube channel (search: LTE, srsRAN, OpenAirInterface, gr-gsm)

## Phase 7: Build your own network (weeks 25+)

**Learn:** RAN/core split, S1/NG interfaces, SIM authentication (Milenage),
Open5GS components, scheduling, real-time constraints, timing (10 MHz/PPS, GPSDO).

- Lab: [08 Own 2G/LTE/5G network](../labs/08-own-lte-5g-network/): ZMQ first, then cabled USRPs, then shielded box + phone
- Hardware: [`hardware/octasic.md`](../hardware/octasic.md) (Osmocom 2G), [`hardware/t2k.md`](../hardware/t2k.md) (small-cell SoC against Open5GS)
- FieldFox: verify eNB/gNB and T2K output power and spectrum, and the loss of the RF path to the UE, before connecting a phone (R3, R4)
- Docs: srsRAN 4G & srsRAN Project docs (docs.srsran.com), OpenAirInterface (gitlab.eurecom.fr/oai), Open5GS (open5gs.org), Osmocom user manuals
- Watch: srsRAN and OAI tutorial sessions (GRCon, OAI workshops) on YouTube

---

## Resource index

### Free online books and sites

| Resource | Why |
|---|---|
| [PySDR](https://pysdr.org) (Marc Lichtman) | Best single starting point: SDR + DSP with Python. This repo follows its style |
| [The Scientist and Engineer's Guide to DSP](https://www.dspguide.com) (S. W. Smith) | Intuitive DSP, no heavy maths |
| [Software-Defined Radio for Engineers](https://www.analog.com/en/education/education-library/software-defined-radio-for-engineers.html) (Analog Devices) | Built around the AD9361, the chip in the B210 and ANTSDR |
| [Fundamentals of Wireless Communication](https://web.stanford.edu/~dntse/wireless_book.html) (Tse & Viswanath) | Wireless theory, rigorous but readable |
| [The 1090 Megahertz Riddle](https://mode-s.org/1090mhz/) (Junzi Sun) | Complete ADS-B / Mode S decoding guide |
| [GNU Radio tutorials](https://wiki.gnuradio.org/index.php/Tutorials) | Official GRC/Python block tutorials |
| Keysight *Spectrum Analysis Basics* (AN 150) and *Network Analyzer Basics* | How the FieldFox's SA and VNA modes work: RBW, detectors, S-parameters, calibration |
| [ShareTechnote](https://www.sharetechnote.com) | LTE/NR explained with diagrams and real logs |
| [Ettus Knowledge Base](https://kb.ettus.com) | USRP setup, app notes (LTE/OAI/srsRAN on USRP) |
| [Analog Devices Wiki](https://wiki.analog.com) | AD936x, libiio, Pluto firmware (ANTSDR) |
| [Signal Identification Wiki](https://www.sigidwiki.com) | "What is this signal in my waterfall?" |
| [RTL-SDR.com blog](https://www.rtl-sdr.com) | News, projects, tool releases across all SDRs |
| [Osmocom](https://osmocom.org) | Open-source GSM/GPRS/core network stack and docs |
| [3GPP specifications](https://www.3gpp.org/specifications-technologies) | The primary source for GSM → NR |
| [Signal Processing for Communications](https://www.sp4comm.org) (Prandoni & Vetterli) | Free textbook for the EPFL DSP course |

### MIT OpenCourseWare ([ocw.mit.edu](https://ocw.mit.edu)): search by course number

| Course | Topic | Phase |
|---|---|---|
| RES.6-007 | Signals and Systems (Oppenheim lecture videos) | 0 |
| 6.003 | Signals and Systems | 0 |
| RES.6-008 | Digital Signal Processing (Oppenheim lecture videos) | 1 |
| 6.341 | Discrete-Time Signal Processing | 1 |
| 6.02 | Intro to EECS II: Digital Communication Systems | 3 |
| 6.450 / 6.451 | Principles of Digital Communications I / II (Gallager / Forney) | 3 |
| 6.973 | Communication System Design | 5 |
| 6.776 | High Speed Communication Circuits (RF front ends) | optional |

### YouTube

- **3Blue1Brown**: Fourier transform intuition
- **Steve Brunton**: Fourier analysis, FFT series
- **Iain Explains Signals, Systems, and Digital Comms**: modulation, OFDM, MIMO, 5G concepts in 5–15 min videos
- **Great Scott Gadgets**: Michael Ossmann's *Software Defined Radio with HackRF* course
- **GNU Radio** channel: GRCon conference talks (SDR, LTE/NR, satellite, tooling)
- **w2aew**: RF and test-equipment fundamentals (oscilloscope, spectrum analyser, antennas)
- **Ham Radio Crash Course**: licensing, operating, antennas

### Books (buy or borrow from the university library)

| Book | Level / use |
|---|---|
| R. Lyons, *Understanding Digital Signal Processing* | The practical DSP book: read cover to cover |
| Oppenheim & Schafer, *Discrete-Time Signal Processing* | Rigorous DSP reference |
| Oppenheim & Willsky, *Signals and Systems* | Course companion to MIT 6.003 |
| Johnson, Sethares & Klein, *Software Receiver Design* | Build a digital receiver step by step |
| Proakis & Salehi, *Digital Communications* | Comms theory reference |
| A. Goldsmith, *Wireless Communications* | Fading, OFDM, MIMO |
| Mouly & Pautet, *The GSM System for Mobile Communications* | GSM bible |
| Holma & Toskala, *WCDMA for UMTS* | UMTS |
| Sesia, Toufik & Baker, *LTE: The UMTS Long Term Evolution* | LTE in depth |
| Dahlman, Parkvall & Sköld, *5G NR* | NR physical layer and protocols |
| *ARRL Handbook* / *ARRL Antenna Book* | Ham radio, RF practice, antennas |
