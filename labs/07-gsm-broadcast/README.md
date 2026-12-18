# Lab 07: GSM broadcast channels (receive only)

**Goal:** see a real cellular protocol stack layer by layer: GMSK
physical layer → TDMA frames → logical channels (FCCH, SCH, BCCH, CCCH) →
Layer 3 System Information messages in Wireshark.

Read first: Mouly & Pautet, *The GSM System for Mobile Communications*;
ShareTechnote "GSM"; Osmocom wiki (`osmocom.org`), gr-gsm README.

> Only the broadcast control channels are decoded here (cell identity,
> neighbour lists, network codes: what every phone hears). Do not attempt to
> decode traffic or paging for specific subscribers. See `docs/legal.md`.

## Is 2G still on air?

European operators are switching off 2G/3G progressively. Scan first. If
nothing is found, use your own Osmocom network (lab 08) as the signal source.

## Tools

```bash
yay -S gr-gsm-git            # AUR; built against your system GNU Radio
sudo pacman -S wireshark-qt
```

## Steps

```bash
# 1. Scan the GSM900 downlink (935–960 MHz) for broadcast carriers
grgsm_scanner --help                       # band names / device args differ by version
grgsm_scanner -b P-GSM --args="uhd" -g 40  # USRP via gr-osmosdr

# 2. Live-decode one ARFCN's BCCH and forward bursts as GSMTAP over UDP 4729
grgsm_livemon --args="uhd" -f 935.2M -g 40

# 3. Watch the messages
wireshark -k -i lo -f "udp port 4729"      # display filter: gsmtap && !icmp
```

Look for *System Information Type 3*: MCC/MNC (Cyprus is 280), LAC, Cell ID.

## Exercises

- [ ] Record 1 s of IQ at 1 MS/s on a carrier (`sdrlab capture`) and find the FCCH in Python: it's a pure tone at +67.7 kHz (1625/24 kHz) that repeats every 10 TDMA frames (≈ 46 ms).
- [ ] Use the FCCH tone to estimate your SDR's frequency error in ppm. A USRP B210 without GPSDO is typically within a few ppm.
- [ ] Map every logical channel you see in Wireshark onto the 51-multiframe.

## With the FieldFox

In SA mode, scan 935–960 MHz. BCCH carriers transmit continuously at
constant power, so they stand out from traffic carriers. Switch to zero
span on one carrier to see the TDMA bursts (577 µs timeslots). Cross-check
the carriers you find with `grgsm_scanner` ([R6](../../hardware/fieldfox.md#r6-look-at-real-cellular-carriers-sa-mode-ltenr-option-if-installed-labs-0607)).
