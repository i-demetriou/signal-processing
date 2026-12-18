# T2K: S60Z device with Mindspeed Transcede T2200

The S60Z is built on the **Mindspeed Transcede T2200** ("T2K") small-cell
baseband SoC. Mindspeed's wireless business later went to Intel. The
Transcede family combines ARM application cores with **CEVA DSP cores**
that run the LTE/3G PHY.

Like the Octasic, this is a **small-cell / base-station platform**, not a
general-purpose SDR: the PHY runs on the CEVA DSPs with vendor firmware, and
the host (ARM Linux) runs the protocol stack.

> Detailed board notes (from the schematic) are kept in
> `hardware/t2k.local.md`, which is git-ignored and exists only on the lab
> machine. Don't copy them into tracked files.

## Hardware overview

- **RF transceiver: ADI AD9363 (2×2).** The same chip as the AD9363 variant of the ANTSDR, but here driven by the T2200's PHY firmware, not streamed to a PC.
- **RF ports:** separate **TX**, **RX** and **sniffer** ports. The sniffer is a second receiver used for "network listen", i.e. scanning neighbouring cells. Each port has a **low-band path (~0.7–2.7 GHz)** and a **high-band path**; within the AD9363's guaranteed range the high band is usable at **3.1–3.8 GHz**. That covers LTE bands 20/8/3/1/7 and 42/43, and NR n78.
- **TX has an on-board driver amplifier:** always measure through ≥ 30–40 dB of attenuation (FieldFox recipe R4) and never radiate.
- **Timing:** an **external 10 MHz reference input** and a **1PPS input**. Its oscillator can lock to a shared lab reference, the same one the USRP uses.
- **Console:** a **3.3 V** serial console header for the T2200 (small 1.25 mm-pitch connector; you'll need a matching cable and a 3.3 V USB-serial adapter).

## Getting to know the device

1. **Serial console.** Connect a 3.3 V USB-serial adapter to the T2200 console header (try 115200 8N1) and log the boot (U-Boot + Linux). Record the SoC, RAM, kernel and the PHY firmware it loads.
2. **Network.** Find the management IP, open services (`ss -tlnp` on the device, or `nmap` against it on an isolated lab network).
3. **Firmware stack.** Is it a full eNodeB (PHY + MAC/RLC/PDCP/RRC + S1)? Most small cells are.
4. **Shared reference.** Feed the lab's 10 MHz (e.g. from the USRP's GPSDO) into the 10 MHz input, so the cell, the USRP and your measurements share one frequency standard.

## Most useful lab use: a commercial small cell against an open core

If it is a working LTE small cell, connect its **S1 interface to Open5GS**
(MME on SCTP port 36412, SGW-U/UPF for GTP-U on 2152):

```
[ T2K small cell ] --S1-MME (SCTP 36412)--> [ Open5GS MME ]
                   --S1-U  (GTP-U 2152) --> [ Open5GS SGW-U/UPF ]
```

- Configure the cell's MME IP, PLMN (test 001-01), TAC, band/EARFCN, and **minimum TX power**.
- Program test SIMs (sysmoISIM) with IMSI/K/OPc, add them to Open5GS.
- RF: **shielded box** or cabled to a UE/SDR through attenuators ([`docs/legal.md`](../docs/legal.md)).
- Wireshark on the core side shows S1AP/NAS/GTP-U from a real commercial eNodeB. Compare its behaviour with srsRAN's eNB from lab 08.

## Lab notes

- Board / product name: S60Z
- SoC: Mindspeed Transcede T2200 — DSP cores: CEVA ______ (model/count from boot log)
- Boot log saved to: ______
- Management IP / credentials: ______ (do not commit secrets)
- RF transceiver: ADI AD9363 (2×2). Band paths: ~0.7–2.7 GHz and 3.1–3.8 GHz (as specified for the AD9363)
- Standards enabled in the firmware: ______
