# Lab 08: Run your own 2G / LTE / 5G network

**Goal:** the most effective way to learn a cellular system is to *run*
one and watch every interface in Wireshark. Work in this order, adding
hardware only when the previous step works:

1. **No radio (ZMQ).** eNB/gNB + UE + core, all software on one machine, IQ samples passed over ZeroMQ sockets. No RF, no licence issue.
2. **Cabled SDRs.** USRP ↔ attenuators ↔ USRP/ANTSDR running the UE.
3. **Shielded box + COTS phone.** Programmable test SIM (e.g. sysmoISIM), phone and SDR antennas inside an RF-shielded enclosure.

> Never radiate on operator spectrum. Steps 2–3 use **cables with ≥ 30–60 dB
> attenuation** or a **shielded enclosure**. A test licence from the regulator
> (OCECPR in Cyprus) is required for anything over the air. See `docs/legal.md`.

Docs: [srsRAN 4G](https://docs.srsran.com/projects/4g/) ·
[srsRAN Project (5G)](https://docs.srsran.com/projects/project/) ·
[Open5GS](https://open5gs.org/open5gs/docs/) ·
[OpenAirInterface](https://gitlab.eurecom.fr/oai/openairinterface5g) ·
[Osmocom](https://osmocom.org).

## Step 1: LTE over ZMQ (srsRAN 4G + Open5GS or srsEPC)

Follow the official srsRAN 4G *"ZeroMQ application note"*. In outline:

```ini
# enb.conf  [rf]
device_name = zmq
device_args = fail_on_disconnect=true,tx_port=tcp://*:2000,rx_port=tcp://localhost:2001,id=enb,base_srate=23.04e6

# ue.conf   [rf]
device_name = zmq
device_args = tx_port=tcp://*:2001,rx_port=tcp://localhost:2000,id=ue,base_srate=23.04e6
```

```bash
sudo ip netns add ue1          # UE data plane lives in its own namespace
sudo srsepc                    # or Open5GS (add the UE IMSI/K/OPc to its subscriber DB)
sudo srsenb enb.conf
sudo srsue ue.conf
sudo ip netns exec ue1 ping 172.16.0.1
```

Capture: enable `pcap` in enb.conf/ue.conf (MAC/NAS pcaps) and open them in
Wireshark. Trace RRC Connection Setup → Attach → default bearer.

## Step 2: 5G SA over ZMQ (srsRAN Project gNB + Open5GS + srsUE)

Follow the srsRAN Project tutorial *"srsRAN gNB with srsUE"* (ZMQ). Same idea:
gNB and UE exchange IQ over TCP, Open5GS provides the 5G core (AMF/SMF/UPF).
Watch NGAP between gNB and AMF in Wireshark (SCTP port 38412).

## Step 3: Real RF with the lab's USRPs

- Replace `device_name = zmq` with `uhd` and set `device_args` (e.g. `type=b200`, `type=x300,addr=...`).
- LTE band 7 or n78 within a shielded setup. Clock accuracy matters: use a GPSDO or a shared 10 MHz reference / external clock.
- X310/N310 for 20 MHz LTE / 40–100 MHz NR. A B210 is enough for 5–10 MHz LTE and small n78 cells.

## 2G with Osmocom (and the Octasic hardware)

Osmocom provides a full open-source GSM network: `osmo-bts`, `osmo-bsc`,
`osmo-msc`, `osmo-hlr`, `osmo-mgw`, `osmo-stp`. The radio side can be:

- **USRP** via `osmo-trx-uhd` + `osmo-bts-trx`
- **Octasic OCTBTS** via `osmo-bts-octphy` (see `hardware/octasic.md`)

Start with the Osmocom wiki's *"Osmocom Network In The Box"* page and the
per-component user manuals (OsmoBSC, OsmoMSC, OsmoHLR) on `downloads.osmocom.org/docs`.

## Exercises

- [ ] Draw the LTE attach ladder diagram from your own pcaps (UE ↔ eNB ↔ MME ↔ HSS).
- [ ] Change the cell bandwidth (6 → 25 → 50 PRB) and observe CPU load and throughput (`iperf3` through the UE namespace).
- [ ] Point lab 06's PSS detector at your own eNB's ZMQ IQ stream and verify the configured PCI.

## With the FieldFox

Before connecting a UE to a cabled or shielded setup, measure your eNB/gNB
(or the T2K small cell) output through an attenuator: channel power,
occupied bandwidth, spurs ([R4](../../hardware/fieldfox.md#r4-check-what-your-sdr-transmits-sa-mode-labs-03-and-08-before-any-real-use)).
Check the loss of every cable and attenuator in the RF path ([R3](../../hardware/fieldfox.md#r3-measure-the-loss-of-cables-and-attenuators-source--sa-or-na-s21)),
so you know the power that actually reaches the UE.
