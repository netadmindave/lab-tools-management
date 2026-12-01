def test_analysis_fields(bench):
    from labtools_addons.aq6370c.driver import ANALYSES
    osa = bench.osa
    r = osa.analyze("DFBLd")
    assert r["fields"] == ANALYSES["DFBLd"][1] and abs(r["values"][1] - osa.settings()["center_nm"]) < 1e-6
    w = osa.analyze("WDM")
    assert len(w["rows"]) == 2 and w["rows"][1][0] == 2.0 and w["fields"][-1] == "snr"
    assert osa.analyze("POWer")["values"] == [-7.0]


def test_auto_measurement(bench):
    osa = bench.osa
    r = osa.auto_measure(timeout_s=10)
    assert abs(r["settings"]["span_nm"] - 10.0) < 1e-6                # the span the (simulated) OSA chose
    wl, p = r["trace"]
    assert len(wl) > 10 and 1400 < wl[len(wl) // 2] < 1700             # trace wavelengths in nm
