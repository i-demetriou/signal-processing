# USRP (Ettus Research / NI)

Driver: **UHD**. `./deps.sh` (or `make sys-deps`) installs it and fetches the FPGA/firmware images
(Arch: `libuhd python-uhd`; Debian/Ubuntu: `uhd-host python3-uhd`).
Python bindings are part of the system package; `make init` makes them
visible in the venv. Check with `make check-bindings`.

## Models you're likely to meet

| Model | RF chip | Range | Max BW | Link | Good for |
|---|---|---|---|---|---|
| B200 / B210 | AD9364 / AD9361 | 70 MHz–6 GHz | 56 MHz (B210: 2×2) | USB 3 | everything in labs 00–08, small LTE/NR cells |
| B200mini / B205mini | AD9364 | 70 MHz–6 GHz | 56 MHz | USB 3 | portable RX |
| N200 / N210 | daughterboard | per DB | 25–50 MHz | 1 GbE | legacy, still fine for GSM/ADS-B |
| X300 / X310 | daughterboards (UBX, TwinRX…) | per DB | up to 160 MHz/ch | 10 GbE / PCIe | 20 MHz LTE, 40–100 MHz NR, multi-channel |
| N310 / N320 | AD9371 / LMX2595 | up to 6 GHz | 100 / 200 MHz | 10 GbE | NR, MIMO |

Run `uhd_usrp_probe` to see exactly which model, daughterboards and
firmware you have, and note them here.

## First steps

```bash
uhd_find_devices                 # is it there?
uhd_usrp_probe                   # full tree: motherboard, daughterboards, ranges
uhd_fft -f 100e6 -s 4e6 -g 30    # live spectrum (GUI, from gnuradio)

# throughput check: can the host keep up?
/usr/lib/uhd/examples/benchmark_rate --rx_rate 20e6 --duration 10

# record raw samples (cf32) — sdrlab also writes SigMF:
/usr/lib/uhd/examples/rx_samples_to_file --freq 1090e6 --rate 2e6 --gain 40 \
    --duration 10 --type float --file captures/adsb.cf32
python -m sdrlab capture --backend uhd --freq 1090e6 --rate 2e6 --seconds 10 -o captures/adsb
```

Example paths differ by distribution: `pacman -Ql libuhd | grep examples` (Arch) or `dpkg -L uhd-host | grep examples` (Debian/Ubuntu).

## Networked models (N2xx / X3xx / N3xx)

- Default device IP is usually `192.168.10.2` (1 GbE). X310 10 GbE ports default to `192.168.30.2` / `192.168.40.2`. Check the Ettus KB for your model.
- Give the host NIC an address on the same /24 (e.g. `192.168.10.1`), and set **MTU 9000** for 10 GbE.
- Increase socket buffers: `sudo sysctl -w net.core.rmem_max=33554432 net.core.wmem_max=33554432`.

## Tips

- **USB 3 port, short cable.** A B210 on USB 2 is limited to ~8 MS/s.
- Overflows (`O` on the console) mean the host is too slow: lower the rate, use `--type short`, close the browser, or set the CPU governor to performance.
- The AD936x has a strong **DC spike/LO leakage** at the centre: tune a few hundred kHz off and shift in software.
- For LTE/NR, frequency accuracy matters: use a **GPSDO** or an external 10 MHz/PPS reference (`clock_source=external`).
- Permission errors on USB: check the UHD udev rules are installed (`pacman -Ql libuhd | grep udev` or `dpkg -L uhd-host | grep udev`) and re-plug.
- **Transmit only into a cabled, attenuated setup.** See [`docs/legal.md`](../docs/legal.md).
