import numpy as np
import pytest

from sdrlab import ook, signals

FS = 1e6
BITS = np.array([1, 0, 1, 1, 0, 0, 1, 0] * 3, dtype=np.uint8)  # 24-bit code


def _burst(mod, rng, cfo=0.0, snr=15.0):
    t = ook.pwm_encode(BITS, te_us=350, repeats=3)
    off = np.zeros(5000, dtype=np.complex64)  # 5 ms with the transmitter off
    x = np.concatenate([off, ook.modulate(ook.timings_to_levels(t, FS), FS, mod), off])
    x = signals.freq_shift(x, cfo, FS) * np.exp(1j * rng.uniform(0, 2 * np.pi))
    return signals.awgn(x.astype(np.complex64), snr, rng)


def test_pwm_roundtrip_on_timings():
    frames = ook.pwm_decode(ook.pwm_encode(BITS, te_us=400, repeats=2))
    assert len(frames) == 2
    for f in frames:
        assert np.array_equal(f.bits, BITS)
        assert f.te_us == pytest.approx(400)


def test_levels_timings_roundtrip():
    t = ook.pwm_encode(BITS, te_us=350, repeats=1)
    assert ook.levels_to_timings(ook.timings_to_levels(t, FS), FS) == t


@pytest.mark.parametrize("mod", ["ook", "fsk"])
def test_decode_through_noise_and_cfo(mod):
    rng = np.random.default_rng(5)
    x = _burst(mod, rng, cfo=3e3 if mod == "fsk" else 20e3)
    if mod == "ook":
        levels, _, _ = ook.ook_levels(x, FS)
    else:
        levels, _ = ook.fsk_levels(x, FS)
    frames = ook.pwm_decode(ook.clean_timings(ook.levels_to_timings(levels, FS)))
    assert len(frames) == 3
    for f in frames:
        assert np.array_equal(f.bits, BITS)
        assert f.te_us == pytest.approx(350, rel=0.1)


def test_clean_timings_merges_glitches():
    assert ook.clean_timings([1000, -20, 1000, -3000]) == [2020, -3000]


def test_flipper_sub_roundtrip(tmp_path):
    t = ook.pwm_encode(BITS, repeats=30)  # > 512 values: spans several RAW_Data lines
    p = ook.write_flipper_sub(tmp_path / "code.sub", t, 433_920_000, "ook650")
    text = p.read_text()
    assert text.startswith("Filetype: Flipper SubGhz RAW File\nVersion: 1\n")
    assert "Preset: FuriHalSubGhzPresetOok650Async" in text
    assert text.count("RAW_Data:") > 1
    back, header = ook.read_flipper_sub(p)
    assert back == t
    assert header["Frequency"] == "433920000"
    assert header["Protocol"] == "RAW"
