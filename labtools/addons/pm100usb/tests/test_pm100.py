import pytest


def test_head_ranges_and_refused_writes(bench):
    from labtools.core.base import DeviceError
    pm = bench.powermeter
    s = pm.sensor()
    assert s["name"] == "S132C" and s["wl_min"] == 700 and s["wl_max"] == 1800
    assert pm.ranges(s)[0] == 0.5 and abs(pm.ranges(s)[-1] - 5e-8) < 1e-12
    pm.set_wavelength_nm(1310)
    assert pm.get_wavelength_nm() == 1310
    with pytest.raises(DeviceError, match="Data out of range"):     # outside the head's range: reported
        pm.set_wavelength_nm(400)
    pm.set_range_w(5e-3)
    d = pm.poll()
    assert d["autorange"] is False and d["power_w"] is not None and d["sensor"]["name"] == "S132C"
