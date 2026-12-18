"""Thin, uniform receive layer over the three Linux SDR driver stacks.

  backend "uhd"    Ettus/NI USRP (B2xx, N3xx, X3xx) and ANTSDR E200 in UHD mode
  backend "soapy"  anything with a SoapySDR module (soapyuhd, soapyplutosdr, rtlsdr...)
  backend "iio"    Analog Devices IIO: PlutoSDR and ANTSDR E200/E310 in Pluto mode

Driver bindings are imported lazily so the DSP labs work without any of them.
The UHD and SoapySDR bindings come from distro packages (see `make sys-deps`);
pyadi-iio comes from `uv sync --extra iio`.

Only receive is wrapped here on purpose: transmitting is a deliberate act.
See docs/legal.md before using GNU Radio or the UHD examples to transmit.
"""

from __future__ import annotations

import importlib
import shutil
import subprocess
from dataclasses import dataclass

import numpy as np

BINDINGS = {
    "uhd": "uhd",
    "soapy": "SoapySDR",
    "iio": "adi",
    "gnuradio": "gnuradio",
}

CLI_TOOLS = [
    "uhd_find_devices",
    "uhd_usrp_probe",
    "SoapySDRUtil",
    "iio_info",
    "gnuradio-companion",
    "gqrx",
    "inspectrum",
    "dump1090-fa",
    "grgsm_livemon",
    "srsenb",
    "gnb",
]


@dataclass
class CaptureConfig:
    frequency: float
    sample_rate: float
    num_samples: int
    gain: float = 30.0
    device_args: str = ""  # UHD: "type=b200", Soapy: "driver=uhd", IIO: "ip:192.168.2.1"
    channel: int = 0
    bandwidth: float | None = None


def available_bindings() -> dict[str, str | None]:
    """{backend: version string or None if not importable}."""
    out: dict[str, str | None] = {}
    for name, module in BINDINGS.items():
        try:
            mod = importlib.import_module(module)
        except Exception:
            out[name] = None
            continue
        version = getattr(mod, "__version__", None)
        if name == "soapy":
            try:
                version = mod.getAPIVersion()
            except Exception:
                pass
        out[name] = str(version) if version else "available"
    return out


def available_tools() -> dict[str, str | None]:
    return {t: shutil.which(t) for t in CLI_TOOLS}


def probe() -> list[str]:
    """Human-readable list of devices that the installed stacks can see."""
    found: list[str] = []
    b = available_bindings()
    if b["soapy"]:
        import SoapySDR

        for d in SoapySDR.Device.enumerate():
            found.append("soapy: " + ", ".join(f"{k}={d[k]}" for k in d.keys()))
    if shutil.which("uhd_find_devices"):
        r = subprocess.run(["uhd_find_devices"], capture_output=True, text=True, timeout=30)
        for line in r.stdout.splitlines():
            line = line.strip()
            if line.startswith(("serial:", "name:", "product:", "type:", "addr:")):
                found.append("uhd:   " + line)
    if shutil.which("iio_info"):
        r = subprocess.run(["iio_info", "-s"], capture_output=True, text=True, timeout=30)
        for line in r.stdout.splitlines():
            if "[" in line and ("usb:" in line or "ip:" in line):
                found.append("iio:   " + line.strip())
    return found


def capture(backend: str, cfg: CaptureConfig) -> np.ndarray:
    """Receive `cfg.num_samples` complex64 samples, roughly normalised to |x| <= 1."""
    if backend == "uhd":
        return _capture_uhd(cfg)
    if backend == "soapy":
        return _capture_soapy(cfg)
    if backend == "iio":
        return _capture_iio(cfg)
    raise ValueError(f"unknown backend {backend!r} (uhd, soapy, iio)")


def _capture_uhd(cfg: CaptureConfig) -> np.ndarray:
    import uhd

    usrp = uhd.usrp.MultiUSRP(cfg.device_args)
    if cfg.bandwidth:
        usrp.set_rx_bandwidth(cfg.bandwidth, cfg.channel)
    samples = usrp.recv_num_samps(
        cfg.num_samples, cfg.frequency, cfg.sample_rate, [cfg.channel], cfg.gain
    )
    return samples[0].astype(np.complex64)


def _capture_soapy(cfg: CaptureConfig) -> np.ndarray:
    import SoapySDR
    from SoapySDR import SOAPY_SDR_CF32, SOAPY_SDR_RX

    sdr = SoapySDR.Device(cfg.device_args)
    sdr.setSampleRate(SOAPY_SDR_RX, cfg.channel, cfg.sample_rate)
    sdr.setFrequency(SOAPY_SDR_RX, cfg.channel, cfg.frequency)
    sdr.setGain(SOAPY_SDR_RX, cfg.channel, cfg.gain)
    if cfg.bandwidth:
        sdr.setBandwidth(SOAPY_SDR_RX, cfg.channel, cfg.bandwidth)
    stream = sdr.setupStream(SOAPY_SDR_RX, SOAPY_SDR_CF32, [cfg.channel])
    out = np.empty(cfg.num_samples, dtype=np.complex64)
    chunk = np.empty(min(65536, cfg.num_samples), dtype=np.complex64)
    sdr.activateStream(stream)
    try:
        got = 0
        while got < cfg.num_samples:
            sr = sdr.readStream(stream, [chunk], min(len(chunk), cfg.num_samples - got))
            if sr.ret < 0:
                raise RuntimeError(f"readStream error {sr.ret}")
            out[got : got + sr.ret] = chunk[: sr.ret]
            got += sr.ret
    finally:
        sdr.deactivateStream(stream)
        sdr.closeStream(stream)
    return out


def _capture_iio(cfg: CaptureConfig) -> np.ndarray:
    import adi

    sdr = adi.Pluto(cfg.device_args or "ip:192.168.2.1")
    sdr.sample_rate = int(cfg.sample_rate)
    sdr.rx_lo = int(cfg.frequency)
    sdr.rx_rf_bandwidth = int(cfg.bandwidth or cfg.sample_rate)
    sdr.gain_control_mode_chan0 = "manual"
    sdr.rx_hardwaregain_chan0 = cfg.gain
    sdr.rx_buffer_size = cfg.num_samples
    # AD9361 is a 12-bit converter; pyadi-iio returns raw integer-valued samples.
    return (sdr.rx() / 2**11).astype(np.complex64)
