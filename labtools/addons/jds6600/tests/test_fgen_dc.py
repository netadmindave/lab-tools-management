def test_dc_mode(bench):
    g = bench.fgen
    g.set_waveform(1, "dc")
    g.set_offset_v(1, 5.0)
    s = g.snapshot()
    assert s["ch1_waveform"] == "dc" and abs(s["ch1_offset_v"] - 5.0) < 0.01
