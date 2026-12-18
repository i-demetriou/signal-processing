import numpy as np

from sdrlab import adsb

# Reference frame from "The 1090 Megahertz Riddle": KLM1023, ICAO 4840D6
KLM = "8D4840D6202CC371C32CE0576098"


def test_crc_and_fields():
    assert adsb.crc24_remainder(KLM) == 0
    assert adsb.crc24_remainder(KLM[:-1] + "9") != 0
    assert adsb.downlink_format(KLM) == 17
    assert adsb.icao(KLM) == "4840D6"
    assert adsb.typecode(KLM) == 4
    assert adsb.callsign(KLM) == "KLM1023"


def test_modulate_detect_in_noise():
    rng = np.random.default_rng(3)
    burst = adsb.modulate(KLM)
    x = np.zeros(20_000, dtype=np.complex64)
    for start in (1_000, 9_000):
        x[start : start + len(burst)] += burst * np.exp(1j * rng.uniform(0, 2 * np.pi))
    x += 0.1 * (rng.standard_normal(len(x)) + 1j * rng.standard_normal(len(x)))
    frames = adsb.detect(np.abs(x))
    assert [m for _, m in frames] == [KLM, KLM]
    assert [i for i, _ in frames] == [1_000, 9_000]
