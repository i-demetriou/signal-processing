"""Read and write IQ recordings.

Formats you will meet:
  cf32  interleaved float32 I/Q   GNU Radio file sink, `rx_samples_to_file --type float`
  cs16  interleaved int16 I/Q     `rx_samples_to_file --type short`, most USRP/AD9361 raw
  cu8   interleaved uint8 I/Q     rtl_sdr

`write_sigmf` stores cf32 plus a small SigMF JSON sidecar (https://sigmf.org)
so the sample rate and centre frequency travel with the data. Tools such as
inspectrum and IQEngine understand SigMF.
"""

from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

import numpy as np

Array = np.ndarray

_DTYPES = {"cf32": np.float32, "cs16": np.int16, "cu8": np.uint8}


def read_iq(path: str | Path, fmt: str | None = None, count: int = -1) -> Array:
    """Read IQ samples as complex64. `fmt` is inferred from a SigMF sidecar or extension."""
    path = Path(path)
    meta = _sidecar(path)
    if fmt is None:
        if meta is not None:
            fmt = meta["global"]["core:datatype"].removesuffix("_le")
        else:
            fmt = {".cu8": "cu8", ".cs16": "cs16"}.get(path.suffix, "cf32")
    if fmt not in _DTYPES:
        raise ValueError(f"unsupported format {fmt!r}")
    raw = np.fromfile(path, dtype=_DTYPES[fmt], count=-1 if count < 0 else 2 * count)
    raw = raw[: len(raw) // 2 * 2].astype(np.float32)
    if fmt == "cs16":
        raw /= 32768.0
    elif fmt == "cu8":
        raw = (raw - 127.5) / 127.5
    return (raw[0::2] + 1j * raw[1::2]).astype(np.complex64)


def read_meta(path: str | Path) -> dict:
    """Return {'sample_rate', 'frequency', ...} from a SigMF sidecar ({} if absent)."""
    meta = _sidecar(Path(path))
    if meta is None:
        return {}
    g = meta["global"]
    caps = meta.get("captures") or [{}]
    return {
        "sample_rate": g.get("core:sample_rate"),
        "frequency": caps[0].get("core:frequency"),
        "hw": g.get("core:hw"),
        "description": g.get("core:description"),
    }


def write_sigmf(
    stem: str | Path,
    x: Array,
    sample_rate: float,
    frequency: float | None = None,
    hw: str = "",
    description: str = "",
) -> Path:
    """Write `<stem>.sigmf-data` (cf32_le) and `<stem>.sigmf-meta`. Returns the data path."""
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    data = stem.with_suffix(".sigmf-data")
    np.asarray(x, dtype=np.complex64).tofile(data)
    capture = {"core:sample_start": 0}
    if frequency is not None:
        capture["core:frequency"] = float(frequency)
    capture["core:datetime"] = _dt.datetime.now(_dt.UTC).isoformat().replace("+00:00", "Z")
    meta = {
        "global": {
            "core:datatype": "cf32_le",
            "core:sample_rate": float(sample_rate),
            "core:version": "1.0.0",
            "core:hw": hw,
            "core:description": description,
            "core:recorder": "sdrlab",
        },
        "captures": [capture],
        "annotations": [],
    }
    stem.with_suffix(".sigmf-meta").write_text(json.dumps(meta, indent=2))
    return data


def _sidecar(path: Path) -> dict | None:
    if path.suffix != ".sigmf-data":
        return None
    meta = path.with_suffix(".sigmf-meta")
    return json.loads(meta.read_text()) if meta.exists() else None
