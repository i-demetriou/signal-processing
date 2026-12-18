import numpy as np

from sdrlab import iqfile


def test_sigmf_roundtrip(tmp_path):
    x = (np.arange(10) + 1j * -np.arange(10)).astype(np.complex64) / 10
    data = iqfile.write_sigmf(tmp_path / "cap", x, 2.4e6, 98.5e6, hw="test")
    assert np.array_equal(iqfile.read_iq(data), x)
    meta = iqfile.read_meta(data)
    assert meta["sample_rate"] == 2.4e6
    assert meta["frequency"] == 98.5e6


def test_cs16_and_cu8(tmp_path):
    raw16 = np.array([16384, -16384, 0, 32767], dtype=np.int16)
    p = tmp_path / "a.cs16"
    raw16.tofile(p)
    x = iqfile.read_iq(p)
    assert np.allclose(x, [0.5 - 0.5j, 0 + 32767 / 32768 * 1j])

    raw8 = np.array([255, 0], dtype=np.uint8)
    p = tmp_path / "b.cu8"
    raw8.tofile(p)
    assert np.allclose(iqfile.read_iq(p), [1 - 1j])
