# Lab 09: Sub-GHz OOK / FSK with a Flipper Zero

**Do this after lab 03.** It's the first lab where you control a real
transmitter over the air without cables. The Flipper Zero's sub-GHz radio
(TI CC1101) sends simple pulse-timed signals at **legal short-range-device
power** in the 433.92 MHz and 868 MHz bands. Python writes the code, the
Flipper transmits it, the SDR captures it, your decoder recovers the bits,
and the FieldFox measures the transmission.

```
Python (.sub file) ──► Flipper Zero ~~433.92 MHz~~► USRP / ANTSDR ──► Python decoder
                                         └────────► FieldFox (power, bandwidth, waterfall)
```

Read first: lab 03 (bits, symbols, timing); PySDR "Digital Modulation"
(OOK, FSK); [`hardware/flipper.md`](../../hardware/flipper.md).

> **Ground rules.** Only transmit codes you made up (this lab generates
> them) or that belong to your own devices. Never capture, replay or
> analyse other people's remotes, garage doors, alarms or car keys. Use the
> **stock firmware**: it keeps transmissions inside the EU short-range-device
> bands and power limits. Short bursts only: these bands have duty-cycle
> limits. See [`docs/legal.md`](../../docs/legal.md).

## The signal

Fixed-code remotes and sensors typically send ~24 bits as a **PWM line
code**, repeated several times:

| Symbol | Carrier on (mark) | Carrier off (space) |
|---|---|---|
| bit 0 | 1·te | 3·te |
| bit 1 | 3·te | 1·te |
| end of frame | 1·te | ~31·te (sync/guard gap) |

`te` is the short pulse, often 300–500 µs. With **OOK** the carrier is
keyed on and off. With **2-FSK** the carrier stays on and switches between
fc+Δf (mark) and fc−Δf (space). The Flipper's `2FSKDev476` preset uses
Δf = 47.6 kHz.

A Flipper RAW `.sub` file is just that list of durations in µs: positive
for marks, negative for spaces.

## Run

```bash
make lab L=09               # synthetic OOK; writes out/sdrlab_ook.sub and out/sdrlab_fsk.sub
make lab L=09 ARGS="--mod fsk"
make lab L=09 ARGS="--code 1234AB --te 420"   # your own code and pulse width
```

## With the Flipper and an SDR

1. **Copy the files.** Put `labs/09-subghz-flipper/out/sdrlab_ook.sub` and `sdrlab_fsk.sub` on the Flipper's SD card under `/ext/subghz/`, using qFlipper or the SD card in a reader.
2. **Tune the SDR 200 kHz away** from 433.92 MHz, so the SDR's DC spike doesn't sit on the signal, and start a capture:

   ```bash
   python -m sdrlab capture --backend uhd --freq 433.72e6 --rate 1e6 --seconds 3 --gain 30 -o captures/flipper_ook
   ```

   ANTSDR (Pluto mode): `--backend iio --args ip:<board-ip>`. Its AD9363 covers 433 MHz.
3. **Transmit** during the capture: on the Flipper, *Sub-GHz → Saved → sdrlab_ook → Send*. A short press is enough.
4. **Decode:**

   ```bash
   make lab L=09 ARGS="--file captures/flipper_ook.sigmf-data --mod ook"
   ```

   You should see your hex code once per repeated frame. The printed burst frequency also tells you the frequency error between the Flipper and SDR crystals.
5. Repeat with `sdrlab_fsk.sub` and `--mod fsk`.

Keep the Flipper a metre or two from the SDR antenna, and lower `--gain` if
the envelope looks flat-topped (clipping).

## With the FieldFox

SA mode, centre 433.92 MHz, span 500 kHz, Flipper on the bench near the
FieldFox's antenna:

- **Spectrogram** (option 236) and **real-time SA** (350): watch the repeated frames; the 2-FSK tones should be 95.2 kHz apart (2 × 47.6 kHz).
- **Time gating** (238): spectrum of the bursts only. Compare the OOK spectrum's width with the `te` you chose.
- Read the burst frequency with a marker and compare it with what the lab printed. Which crystal is off, the Flipper's or the SDR's?
- Over the air you get **relative** levels only, because the Flipper has no RF connector. Use them to compare presets and distances, not as absolute TX power.

## Exercises

- [ ] Measure the decode rate versus distance and SDR gain. Where does it fail first, OOK or FSK? Lab 03's BER curves explain why.
- [ ] Generate a `.sub` with the `2FSKDev238` preset (Δf = 2.38 kHz: edit `preset=` in `lab.py`). Is a 2.5 kHz crystal error now a problem? Fix it with the `--offset` measured on the OOK capture.
- [ ] Change `te` from 350 µs to 100 µs. What happens to the occupied bandwidth (FieldFox) and to the decoder's glitch filter (`clean_timings(min_us=…)`)?
- [ ] Use the Flipper's *Read RAW* on 433.92 MHz while a lab partner's Flipper sends your file. Compare its saved timings with the ones you generated: how much jitter does a real receiver add?
- [ ] Replace PWM with Manchester coding in `ook.py` (encode and decode), generate a `.sub`, and verify end to end.
- [ ] Extension: the Flipper's *Frequency Analyzer* shows the strongest nearby signal. Compare its reading with the FieldFox and your SDR for the same burst.
