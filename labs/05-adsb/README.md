# Lab 05: ADS-B (aircraft at 1090 MHz)

**Goal:** decode real aircraft broadcasts end to end. ADS-B is ideal as a
first digital protocol: strong signals, simple modulation (pulse-position),
a CRC to tell you when you got it right, and a free reference book.

Read first: Junzi Sun, [*The 1090 Megahertz Riddle*](https://mode-s.org/1090mhz/)
(free). Chapters on Mode S basics, CRC and identification.

## Run

```bash
make lab L=05                       # synthetic KLM1023 / EZY85MH frames
python -m sdrlab capture --backend uhd --freq 1090e6 --rate 2e6 --seconds 10 --gain 40 -o captures/adsb
make lab L=05 ARGS="--file captures/adsb.sigmf-data"
```

Compare with the reference decoder `readsb`. `./deps.sh` installs it on
Debian/Ubuntu; it isn't in Arch's official repos. It drives an RTL-SDR, not
the USRP, so run it on a second dongle alongside your own decoder:

```bash
readsb --device-type rtlsdr --interactive
```

## Antenna

A 1090 MHz quarter-wave ground-plane is about 69 mm long. Cyprus has busy
overflights (Nicosia FIR) and Larnaca/Paphos traffic, so even a rough antenna
on a window sill should show aircraft.

## Exercises

- [ ] Decode airborne velocity (TC 19) and altitude (TC 9–18) messages ([mode-s.org](https://mode-s.org/1090mhz/)).
- [ ] Implement CPR position decoding from an even/odd frame pair and plot positions on a map.
- [ ] Use the CRC to correct single-bit errors. How many more frames do you recover?
- [ ] Measure how the decode rate changes with RX gain. Find where the front end starts to saturate.

## With the FieldFox

Tune the 1090 MHz antenna for low VSWR in cable & antenna or VNA mode
([R5](../../hardware/fieldfox.md#r5-tune-and-verify-an-antenna-cat-or-na-mode-lab-05-and-ham-bands)).
Count decoded frames per minute before and after. With the R2 calibration
offset, report burst levels in dBm.
