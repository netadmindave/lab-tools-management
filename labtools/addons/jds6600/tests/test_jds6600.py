import pytest

from labtools import SafetyError


def test_function_generator_round_trip(bench):
    g = bench.fgen
    assert g.outputs() == (False, False)          # connecting changed nothing
    g.set_waveform(1, "square"); g.set_frequency_hz(1, 1.234567e6); g.set_amplitude_v(1, 2.5)
    g.set_offset_v(1, -0.25); g.set_duty_pct(1, 30)
    s = g.snapshot()
    assert s["ch1_waveform"] == "square" and s["ch1_freq_hz"] == 1.234567e6
    assert s["ch1_amplitude_v"] == 2.5 and s["ch1_offset_v"] == -0.25 and s["ch1_duty_pct"] == 30
    g.set_frequency_hz(2, 12.345)                 # sub-0.01 Hz path (mHz unit)
    assert abs(g.frequency_hz(2) - 12.345) < 1e-9
    with pytest.raises(SafetyError):
        g.set_frequency_hz(1, 70e6)
    g.restore(dict(s, ch1_on=True))
    assert g.outputs() == (False, False)          # restore never switches outputs on
