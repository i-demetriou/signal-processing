import numpy as np
import pytest

from sdrlab import lte, signals


def test_pss_is_constant_amplitude_and_distinct():
    for nid2 in range(3):
        assert np.allclose(np.abs(lte.pss_sequence(nid2)), 1.0)
    a, b = lte.pss_time(0), lte.pss_time(1)
    cross = abs(np.vdot(a, b)) / (np.linalg.norm(a) * np.linalg.norm(b))
    assert cross < 0.3


def test_numerology():
    assert lte.CP_FIRST + lte.NFFT + 6 * (lte.CP_OTHER + lte.NFFT) == lte.SLOT
    assert 10 * lte.SLOT == lte.HALF_FRAME


@pytest.mark.parametrize("nid2", [0, 1, 2])
def test_detect_pss_in_noise(nid2):
    rng = np.random.default_rng(nid2)
    x, starts = lte.synth_downlink(nid2, num_half_frames=2, rng=rng)
    x = signals.awgn(x, 0.0, rng)  # 0 dB SNR
    found, idx, peak = lte.detect_pss(x)
    assert found == nid2
    assert idx in starts
    assert peak > 0.5
