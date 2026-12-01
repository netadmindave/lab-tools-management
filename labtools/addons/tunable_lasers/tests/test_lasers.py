import time


def _gui(world, tmp_path, roles):
    from PySide6.QtWidgets import QApplication
    from labtools import discovery
    from labtools.gui.main_window import MainWindow
    from labtools.settings import Settings
    app = QApplication.instance() or QApplication([])
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    discovery.connect_all(s).close()
    win = MainWindow(s, simulated=True)
    for r in roles:
        win.connect_saved(r)

    def pump(sec, until=lambda: False):
        t = time.time()
        while time.time() - t < sec and not until():
            app.processEvents()
            time.sleep(0.01)
    pump(5, lambda: all(win.hub.has(r) for r in roles))
    return app, win, pump


def test_hp_save_recall(bench):
    d = bench.laser_hp
    d.set_wavelength_nm(1530.0); d.save_setting(2)
    d.set_wavelength_nm(1560.0); d.recall_setting(2)
    assert abs(d.get_wavelength_nm() - 1530.0) < 1e-6


def test_sweep_records_the_power_meter(world, tmp_path):
    app, win, pump = _gui(world, tmp_path, ["laser_hp", "powermeter"])
    win.open_window("laser_hp")
    pump(0.3)
    w = win.windows["laser_hp"]
    w.s_start.setValue(1540.0); w.s_stop.setValue(1541.0); w.s_step.setValue(0.5); w.s_dwell.setValue(0.0)
    w.s_on.setChecked(True)
    w.start_sweep()
    pump(10, lambda: w.b_sweep.isEnabled() and w.sweep_rows)
    assert [round(r[1], 1) for r in w.sweep_rows] == [1540.0, 1540.5, 1541.0]
    assert all(r[3] is not None and r[3] > 1e-6 for r in w.sweep_rows)        # laser on → the meter sees it
    w.save_sweep()
    assert "saved" in w.s_status.text()
    win.close()
    pump(0.3)


def test_sws_stale_reply_is_drained_not_read(bench):
    las = bench.laser_sws
    wl = las.get_wavelength_nm()
    las.io.inst._pending.append("P=DISABLED")          # a late answer left in the buffer
    got = las.query("L?")
    assert las.drained == ["P=DISABLED"] and abs(float(got) - wl) < 1e-6
