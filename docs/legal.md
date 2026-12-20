# Legal and safety notes

Not legal advice. Check the current rules with the regulator: in Cyprus,
the **Office of the Commissioner of Electronic Communications and Postal
Regulation (OCECPR)** manages spectrum licensing.

## Receiving

- Broadcast radio, aircraft (ADS-B, ACARS, airband voice), ham bands, weather satellites: generally fine to receive for study.
- Cellular: decoding **broadcast** synchronisation and system information (PSS/SSS, MIB/SIB, GSM BCCH) is what every phone does and is the scope of these labs.
- **Do not** decode, record or store other people's communications (calls, SMS, data, paging aimed at a subscriber, IMSIs), and do not act on or share content you happen to receive.
- **Do not** capture, replay or analyse other people's remotes, garage doors, alarms, car keys or access cards (sub-GHz, NFC or RFID), even "just to see". Interception of communications is a criminal offence in Cyprus and across the EU.

## Transmitting

| What | Allowed how |
|---|---|
| Ham bands | Only with an amateur licence (CEPT HAREC), within band plan and power limits |
| Cellular bands (GSM/UMTS/LTE/NR) | **Never over the air** without a test licence. Use cables + attenuators or an RF-shielded enclosure |
| ISM bands (433/868 MHz, 2.4 GHz) | Only within the short-range-device rules (power, duty cycle). Flipper Zero: stock firmware, codes you generated yourself |
| Anything near 1090/1030 MHz, GNSS, aviation | **Never.** Safety-of-life services |

## Bench safety for TX experiments

- Always cable TX → **≥ 30 dB attenuator** → RX. Most SDR receivers are damaged above about 0 dBm input (check each device's absolute maximum).
- Start with the lowest TX gain and raise it gradually while watching the RX level.
- Terminate unused TX ports with 50 Ω loads, or keep TX disabled.
- Running a cellular network with a real phone? The phone *will* try to transmit at full power. Use a shielded box, a test PLMN (MCC 001 / MNC 01), and test SIMs.
- Use an ESD wrist strap: SDR front ends are static-sensitive.
