def test_analysis_fields(bench):
    from labtools_addons.aq6370c.driver import ANALYSES
    osa = bench.osa
    r = osa.analyze("DFBLd")
    assert r["fields"] == ANALYSES["DFBLd"][1] and abs(r["values"][1] - osa.settings()["center_nm"]) < 1e-6
    w = osa.analyze("WDM")
    assert len(w["rows"]) == 2 and w["rows"][1][0] == 2.0 and w["fields"][-1] == "snr"
    assert osa.analyze("POWer")["values"] == [-7.0]
