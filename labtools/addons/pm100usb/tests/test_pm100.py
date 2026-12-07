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


def test_common_wavelength_dropdown(world, tmp_path):
    import time
    from PySide6.QtWidgets import QApplication
    from labtools import discovery
    from labtools.gui.main_window import MainWindow
    from labtools.settings import Settings
    app = QApplication.instance() or QApplication([])

    def pump(sec, until=lambda: False):
        t = time.time()
        while time.time() - t < sec and not until():
            app.processEvents()
            time.sleep(0.01)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    discovery.connect_all(s).close()
    win = MainWindow(s, simulated=True)
    win.connect_saved("powermeter")
    pump(5, lambda: win.hub.has("powermeter"))
    win.open_window("powermeter")
    w = win.windows["powermeter"]
    pump(7, lambda: w.e_wl.minimum() == 700)                   # head range (S132C: 700–1800 nm) arrived (1800 is also the default maximum)
    i = w.c_wl.findData(1310)
    w._pick_wl(i)
    pump(3, lambda: abs(win.hub.device("powermeter").get_wavelength_nm() - 1310) < 1e-6)
    assert abs(win.hub.device("powermeter").get_wavelength_nm() - 1310) < 1e-6
    w._pick_wl(w.c_wl.findData(405))                            # outside the head's range: not sent
    assert "outside" in w.l_head.text()
    win.close()
    pump(0.3)
