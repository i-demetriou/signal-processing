# Flipper Zero

A pocket multi-tool whose useful part for this course is its **sub-GHz
transceiver** (TI CC1101): a known, low-power, legal transmitter for the
433.92 / 868 MHz short-range-device (SRD) bands. It is the signal source
for [lab 09](../labs/09-subghz-flipper/).

| Feature | Use here |
|---|---|
| Sub-GHz TX/RX, CC1101 (hardware ranges ~300–348, 387–464, 779–928 MHz) | transmit lab-generated OOK/2-FSK `.sub` files; *Read RAW*; *Frequency Analyzer* |
| NFC 13.56 MHz, 125 kHz RFID | below the USRP B210's 70 MHz minimum. The FieldFox (from 5 kHz) can show the NFC carrier with a near-field probe |
| Infrared, GPIO, iButton | not radio / not used in this course |

## Firmware and region

- Keep the **stock firmware** and the correct **region** setting. Stock firmware only allows transmitting where the region permits, at legal power.
- Don't install custom firmware that removes the frequency or power restrictions.
- EU SRD bands used here: **433.05–434.79 MHz** and **863–870 MHz** sub-bands, with power and duty-cycle limits (ERC Recommendation 70-03). Transmit in short bursts.

## Files

- Sub-GHz files live on the SD card at `/ext/subghz/`. Copy them with **qFlipper** (desktop app) or by putting the SD card in a reader.
- RAW `.sub` format, as written by `sdrlab.ook.write_flipper_sub`:

  ```
  Filetype: Flipper SubGhz RAW File
  Version: 1
  Frequency: 433920000
  Preset: FuriHalSubGhzPresetOok650Async
  Protocol: RAW
  RAW_Data: 1050 -350 350 -1050 ...
  ```

  Durations are in µs: positive = carrier on (OOK) or mark frequency (FSK), negative = off / space frequency.
- Presets used: `Ook270Async`, `Ook650Async` (OOK, different receiver bandwidths), `2FSKDev238Async`, `2FSKDev476Async` (2-FSK with 2.38 / 47.6 kHz deviation).

## Ground rules

- Transmit only codes you generated, or ones that belong to your own devices.
- Never capture, replay or analyse other people's remotes, garage doors, alarms, access cards or car keys. This applies to the NFC/RFID side as well.
- See [`docs/legal.md`](../docs/legal.md).

## Lab notes

- Firmware version / region: ______
- Owner / where it's kept: ______
