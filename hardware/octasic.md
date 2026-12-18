# Octasic

Octasic builds DSP-based multi-standard base-station platforms (OCTBTS
boards built on its OCT2224-family SoCs). Unlike a USRP, this is **not a
general-purpose IQ streamer**: the PHY runs on the Octasic DSPs and you talk
to it at a higher level (bursts, logical channels) over Ethernet.

## Open-source path: Osmocom 2G

Osmocom has a dedicated BTS backend for Octasic hardware:

- **`osmo-bts-octphy`**: talks to Octasic's **OCTPHY-2G** firmware over raw Ethernet frames.
- It plugs into a normal Osmocom network: `osmo-bsc` ↔ `osmo-msc` / `osmo-hlr` / `osmo-mgw` / `osmo-stp`.

Outline:

1. Identify the board model and the firmware it runs (OCTPHY-2G version). Write it below.
2. Connect the board to a dedicated NIC (raw Ethernet: same L2 segment, no routing).
3. Build/install `osmo-bts` with Octasic support (`--enable-octphy`, needs Octasic's header files). See the OsmoBTS user manual, "osmo-bts-octphy".
4. Configure `osmo-bts.cfg` with the NIC name and the board's MAC; bring up osmo-bsc and the core per the Osmocom manuals.
5. **Cabled or shielded RF only**, test PLMN 001-01, test SIMs ([`docs/legal.md`](../docs/legal.md)).

This gives you a real 2G cell whose traffic you can follow in Wireshark
(Abis/IP, A-interface, GSMTAP), complementing lab 07.

## Vendor path

Octasic's own SDK and firmware images cover GSM/UMTS/LTE modes on some
platforms. These are under NDA/licence. Check what the lab has.

## Lab notes

- Board model: ______
- Firmware / OCTPHY version: ______
- MAC address / NIC used: ______
- SDK available? ______
