# ANTSDR (MicroPhase)

Low-cost Zynq + AD936x boards. Depending on the firmware loaded, an ANTSDR
looks like **a USRP (UHD)** or **an ADALM-PLUTO (libiio)** to the host. So
everything in this repo works with either backend.

## Our board: ANTSDR E200

| | |
|---|---|
| FPGA / SoC | **Xilinx Zynq-7000 XC7Z020**, same in both RF variants |
| Processor | 2× ARM Cortex-A9, up to 866 MHz |
| Programmable logic | 85K logic cells, 53,200 LUTs, 106,400 flip-flops, 220 DSP slices, 4.9 Mb block RAM |
| Memory | 512 MB DDR3, 256 Mb QSPI flash, microSD slot |
| RF transceiver | **AD9363** or **AD9361** (2×2), depending on variant. Ours: ______ |
| Host link | Gigabit Ethernet |
| Firmware modes | **Pluto mode** (libiio) or **UHD mode** (looks like a USRP) |

Other ANTSDR models (E310, E316) exist but aren't in our lab.

### RF variant: AD9363 vs AD9361

| | AD9363 | AD9361 |
|---|---|---|
| Guaranteed RF range | 325 MHz – 3.8 GHz | 70 MHz – 6 GHz |
| Channel bandwidth | up to 20 MHz | up to 56 MHz |

The AD9363 is widely believed to share its silicon with the AD9361 but is
only guaranteed to the narrower spec. Like the Pluto, its firmware can often
be set to treat it as an AD9364 (70 MHz – 6 GHz, 56 MHz), at your own risk:
performance outside the guaranteed range isn't specified. Read the part
number on the transceiver, or the firmware's boot log, and fill in "Ours"
above.

Within its guaranteed range, the AD9363 covers lab 05 (1090 MHz), 06 (LTE
bands 20, 3, 7), 07 (GSM 900/1800) and 09 (433/868 MHz). Lab 02's broadcast
FM and airband (below 325 MHz), and 5G n78 (above 3.8 GHz), need the AD9364
setting or the USRP.

### Why the Zynq-7020 matters

The PlutoSDR uses the smaller Zynq-7010:

| | XC7Z010 (PlutoSDR) | XC7Z020 (our E200) |
|---|---|---|
| Logic cells | 28K | 85K |
| LUTs | 17,600 | 53,200 |
| DSP slices | 80 | 220 |
| Block RAM | 2.1 Mb | 4.9 Mb |

On the Pluto, the transceiver interface and sample DMA take much of the
7010. The 7020 has about three times the logic and multipliers, which leaves
room for your own DSP *inside the FPGA* (filters, decimation, correlators),
not just sample streaming. One example is the **openwifi** project, a full
Wi-Fi radio in the FPGA that supports the E200 but can't fit on a 7010.
Moving lab 06's PSS correlator into hardware is a natural follow-on project.

## Mode A: Pluto / libiio

```bash
./deps.sh                            # installs libiio (+ tools) on Arch or Debian/Ubuntu
uv sync --extra iio                  # pyadi-iio into the venv
iio_info -s                          # find the board (usb: or ip:)
iio_attr -u ip:<board-ip> -d         # list devices
python -m sdrlab capture --backend iio --args ip:<board-ip> --freq 100e6 --rate 2.4e6 -o captures/fm
```

Default IP depends on the firmware (Pluto firmware uses `192.168.2.1` over
USB-Ethernet; MicroPhase Ethernet images often use `192.168.1.10`). Check the
board's docs and write the actual value here: `ip: __________`.

SoapySDR route: `soapyplutosdr` (Arch) / `soapysdr-module-plutosdr` (Debian), installed by `./deps.sh`, then `--backend soapy --args driver=plutosdr,uri=ip:<board-ip>`.

## Mode B: UHD

MicroPhase publishes UHD-mode firmware for the E200, plus a matching UHD
build. Follow their GitHub (`MicroPhase/antsdr_uhd` and the E200 docs) for
the image and which UHD version it works with. Once it works:

```bash
uhd_find_devices --args addr=<board-ip>
python -m sdrlab capture --backend uhd --args addr=<board-ip> --freq 1090e6 --rate 2e6 -o captures/adsb
```

This lets the ANTSDR run srsRAN/OAI like a B210 (lab 08).

## Lab notes

- Model: E200 (Zynq XC7Z020). RF transceiver: AD9363 / AD9361 (circle one)
- Firmware currently on the board (Pluto or UHD mode, version): ______
- Serial / IP: ______
