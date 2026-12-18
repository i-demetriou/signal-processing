"""`python -m sdrlab ...` / `sdrlab ...` command line."""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="sdrlab", description="SDR lab helper")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("bindings", help="which hardware Python bindings and CLI tools are installed")
    sub.add_parser("probe", help="list attached radios")

    c = sub.add_parser("capture", help="record IQ to a SigMF file")
    c.add_argument("--backend", choices=["uhd", "soapy", "iio"], required=True)
    c.add_argument("--freq", type=float, required=True, help="centre frequency, Hz (e.g. 98.5e6)")
    c.add_argument("--rate", type=float, default=2.4e6, help="sample rate, Hz")
    c.add_argument("--seconds", type=float, default=1.0)
    c.add_argument("--gain", type=float, default=30.0, help="RX gain, dB")
    c.add_argument("--args", default="", help="device args (uhd: type=b200, iio: ip:...)")
    c.add_argument("--bandwidth", type=float, default=None, help="analog filter bandwidth, Hz")
    c.add_argument("-o", "--output", required=True, help="output stem, e.g. captures/fm")

    a = p.parse_args(argv)

    if a.cmd == "bindings":
        from sdrlab.radio import available_bindings, available_tools

        print("Python bindings:")
        for name, ver in available_bindings().items():
            print(f"  {name:9s} {ver or '-- not found'}")
        print("CLI tools:")
        for name, path in available_tools().items():
            print(f"  {name:20s} {path or '-- not found'}")
        print("Missing pieces? `make sys-deps` installs them (Arch or Debian/Ubuntu).")
        return 0

    if a.cmd == "probe":
        from sdrlab.radio import probe

        devices = probe()
        print("\n".join(devices) if devices else "No radios found (or no driver stack installed).")
        return 0

    if a.cmd == "capture":
        from sdrlab.iqfile import write_sigmf
        from sdrlab.radio import CaptureConfig, capture

        cfg = CaptureConfig(
            frequency=a.freq,
            sample_rate=a.rate,
            num_samples=int(a.seconds * a.rate),
            gain=a.gain,
            device_args=a.args,
            bandwidth=a.bandwidth,
        )
        x = capture(a.backend, cfg)
        path = write_sigmf(
            a.output, x, a.rate, a.freq, hw=f"{a.backend}:{a.args}", description="sdrlab capture"
        )
        peak = float(abs(x).max()) if len(x) else 0.0
        print(f"wrote {len(x)} samples to {path}  (peak |x| = {peak:.2f})")
        if peak > 0.95:
            print("warning: near full scale, likely clipping: lower --gain", file=sys.stderr)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
