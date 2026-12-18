import numpy as np
import pytest
from scipy.special import erfc

from sdrlab import dsp, signals


def test_tone_frequency_recovered_including_negative():
    fs = 1e6
    for f in (123_000.0, -250_000.0):
        x = signals.tone(f, fs, 4096)
        assert dsp.estimate_cfo_tone(x, fs) == pytest.approx(f, abs=fs / 4096)


def test_awgn_hits_requested_snr():
    rng = np.random.default_rng(0)
    x = signals.tone(1e3, 1e6, 200_000)
    y = signals.awgn(x, 10.0, rng)
    noise = y - x
    snr = 10 * np.log10(np.mean(abs(x) ** 2) / np.mean(abs(noise) ** 2))
    assert snr == pytest.approx(10.0, abs=0.1)


def test_fm_roundtrip():
    fs, dev = 240e3, 5e3
    t = np.arange(24_000) / fs
    msg = np.sin(2 * np.pi * 1e3 * t)
    y = dsp.fm_demod(signals.fm_modulate(msg, fs, dev), fs, dev)
    assert np.max(np.abs(y[10:] - msg[10:])) < 0.05


def test_qpsk_map_demap_roundtrip():
    bits = signals.random_bits(1000, np.random.default_rng(1))
    sym = signals.psk_map(bits, 4)
    assert np.allclose(np.abs(sym), 1.0)
    assert np.array_equal(signals.psk_demap(sym, 4), bits)


def test_rrc_pair_has_no_isi():
    sps, span = 8, 10
    h = signals.rrc_taps(sps, span, 0.35)
    rc = np.convolve(h, h)
    centre = len(rc) // 2
    assert rc[centre] == pytest.approx(1.0, rel=1e-3)
    others = rc[centre % sps :: sps]
    others = np.delete(others, centre // sps)
    assert np.max(np.abs(others)) < 0.01


def test_qpsk_ber_matches_theory():
    rng = np.random.default_rng(2)
    ebn0_db = 6.0
    bits = signals.random_bits(400_000, rng)
    sym = signals.psk_map(bits, 4)
    esn0 = 2 * 10 ** (ebn0_db / 10)  # 2 bits per symbol
    rx = signals.awgn(sym, 10 * np.log10(esn0), rng)
    measured = dsp.ber(bits, signals.psk_demap(rx, 4))
    theory = 0.5 * erfc(np.sqrt(10 ** (ebn0_db / 10)))
    assert measured == pytest.approx(theory, rel=0.1)


def test_power_dbfs_and_band_power():
    fs = 1e6
    rng = np.random.default_rng(4)
    t = signals.tone(100e3, fs, 1 << 16, amp=10 ** (-10 / 20))  # -10 dBFS tone
    assert dsp.power_dbfs(t) == pytest.approx(-10.0, abs=0.01)
    x = t + signals.tone(-300e3, fs, len(t), amp=10 ** (-20 / 20))  # -20 dBFS elsewhere
    x = signals.awgn(x, 40, rng)
    assert dsp.band_power_dbfs(x, fs, 90e3, 110e3) == pytest.approx(-10.0, abs=0.1)
    assert dsp.band_power_dbfs(x, fs, -310e3, -290e3) == pytest.approx(-20.0, abs=0.1)
