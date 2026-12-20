# Signal Processing

Hands-on SDR and radio signal processing labs: from complex IQ samples to
decoding aircraft and finding LTE cells, and on to running your own
cellular network. Built for the lab's **USRP**, **ANTSDR**, **Octasic** and
**T2K** hardware on Linux, with a **Keysight FieldFox** as the reference instrument.

## Quick start

```bash
make init        # uv venv on system Python (+ system site-packages) and uv sync
make test        # library tests
make labs        # run every lab that needs no hardware; figures in labs/*/out/
make lab L=05    # one lab (ADS-B); add ARGS=--show to open figures
make help        # all targets
```

Requires [uv](https://docs.astral.sh/uv/). Python deps are declared in
`pyproject.toml` and pinned in `uv.lock`.

### Hardware stack

The UHD, SoapySDR and GNU Radio Python bindings are not on PyPI. They come
from system packages, which is why `make init` builds the venv on
`/usr/bin/python3` with `--system-site-packages`:

```bash
make sys-deps-check    # show the system packages deps.sh would install
make sys-deps          # install them (./deps.sh: Arch official repos or Debian/Ubuntu)
make init              # re-run after installing them
make check-bindings    # what's importable / on PATH
make probe             # list attached radios
uv sync --extra iio    # pyadi-iio for Pluto-mode ANTSDR
```

## Layout

| Path | What |
|---|---|
| [`docs/roadmap.md`](docs/roadmap.md) | **Study plan** (phases, weeks) and resources: books, sites, YouTube, MIT OCW |
| [`labs/`](labs/) | Numbered labs 00–09: IQ → filters → AM/FM → QPSK → OFDM → ADS-B → LTE → GSM → own network, plus sub-GHz OOK/FSK with a Flipper Zero |
| [`src/sdrlab/`](src/sdrlab/) | Small DSP library used by the labs (signals, dsp, iqfile/SigMF, adsb, lte, ook/Flipper .sub, radio backends) |
| [`hardware/`](hardware/) | Per-device notes: USRP, ANTSDR, Octasic, T2K, the Flipper Zero (sub-GHz test transmitter), and the FieldFox analyser used to check and calibrate them |
| [`docs/frequencies.md`](docs/frequencies.md) | Europe/Cyprus frequency cheat sheet |
| [`docs/legal.md`](docs/legal.md) | **Read before transmitting** |
| `captures/` | IQ recordings (git-ignored) |

## Recording IQ

```bash
python -m sdrlab capture --backend uhd   --freq 1090e6 --rate 2e6 --seconds 10 -o captures/adsb
python -m sdrlab capture --backend iio   --args ip:<antsdr-ip> --freq 98.5e6 --rate 2.4e6 -o captures/fm
python -m sdrlab capture --backend soapy --args driver=uhd --freq 1815e6 --rate 1.92e6 --seconds 0.05 -o captures/lte
```

Recordings are SigMF (`.sigmf-data` + `.sigmf-meta`) and open directly in
inspectrum and in the labs via `--file`.
