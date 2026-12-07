import time
"""Headless GUI smoke test: build, connect to the simulator, restart, check state came back."""
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from labtools import discovery  # noqa: E402
from labtools.settings import Settings  # noqa: E402


@pytest.fixture(scope="module")
def app():
    from labtools.gui import theme
    a = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    a.setStyleSheet(theme.QSS)
    return a


def _pump(app, sec):
    from PySide6.QtCore import QEventLoop, QTimer
    loop = QEventLoop()
    QTimer.singleShot(int(sec * 1000), loop.quit)
    loop.exec()


def test_gui_builds_connects_and_restores(app, world, tmp_path, monkeypatch):
    from labtools.gui import widgets as W
    from labtools.gui.main_window import MainWindow
    monkeypatch.setattr(W, "confirm", lambda *a, **k: True)

    path = tmp_path / "settings.json"
    s = Settings(path, autosave_delay=0.05)
    win = MainWindow(s, simulated=True)
    win.show()
    res = discovery.assign_roles(discovery.scan_all(), s.get("roles", {}))
    win.connect_found(res.assignments, res)
    _pump(app, 2.0)
    from labtools.addonkit import REGISTRY
    assert "overview" in set(win.pages)
    for key in win.pages:
        win.show_page(key)
        _pump(app, 0.2)
    for spec in REGISTRY.windows:
        win.open_window(spec.key)
        _pump(app, 0.3)
    assert set(win.windows) == {w.key for w in REGISTRY.windows}
    win.show_page("overview")
    win.close()
    _pump(app, 0.3)

    s2 = Settings(path)
    assert s2.get("ui.main.page") == "overview"
    assert s2.get("ui.windows.scope.open") is True
    assert s2.get("roles.osa.kind") == "aq6370c"


def test_addon_manager_lists_and_saves(app, all_addons, tmp_path, monkeypatch):
    from labtools.gui import widgets as W
    from labtools.gui.addon_manager import AddonManagerDialog
    monkeypatch.setattr(W, "confirm", lambda *a, **k: True)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    mine = tmp_path / "mine" / "pm_logger"
    mine.mkdir(parents=True)
    (mine / "addon.toml").write_text('id = "pm_logger"\nname = "PM logger"\ndepends = ["pm100usb"]\n')
    (mine / "__init__.py").write_text("def register(api):\n    pass\n")
    s.set("addons.dirs", [str(tmp_path / "mine")])
    dlg = AddonManagerDialog(None, s)
    from labtools.addonkit import BUILTIN_DIR
    n_builtin = sum(1 for p in BUILTIN_DIR.iterdir() if p.is_dir() and (p / "addon.toml").exists())
    assert dlg.t.rowCount() == n_builtin + 1
    dlg.checks["pm100usb"].setChecked(False)            # pm_logger depends on it -> turned off too
    assert not dlg.checks["pm_logger"].isChecked()
    dlg.checks["pm_logger"].setChecked(True)            # turning it on turns pm100usb on again
    assert dlg.checks["pm100usb"].isChecked()
    dlg.checks["superk"].setChecked(False)
    dlg.apply_restart()
    assert dlg.restart_requested and s.get("addons.enabled.superk") is False


def test_shell_runs_with_no_addons(app, all_addons, tmp_path):
    from labtools import addonkit
    from labtools.gui.main_window import MainWindow
    addonkit.reset()
    try:
        s = Settings(tmp_path / "s.json", autosave=False)
        s.set("addons.dirs", [])
        for aid in addonkit.scan(s):
            s.set(f"addons.enabled.{aid}", False)
        addonkit.load_enabled(s)
        win = MainWindow(s)
        assert list(win.pages) == ["overview", "collect"] and not win.chain     # built-in pages only
        win._restarting = True
        win.close()
    finally:
        addonkit.reset()
        addonkit.load_enabled(all_addons, include_all=True, auto_install=False)


def test_plot_wheel_needs_ctrl_and_exports(app, tmp_path):
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent
    from labtools import datafile
    from labtools.gui import widgets as W
    p = W.plot(200, "Power (W)", "Frequency (Hz)", title="t")
    p.resize(400, 300)
    p.show()
    p.plot([1e6, 2e6, 3e6], [1e-6, 3e-6, 2e-6], name="a")
    _pump(app, 0.2)
    vb = p.getPlotItem().getViewBox()
    before = vb.viewRange()
    ev = QWheelEvent(QPointF(200, 150), QPointF(200, 150), QPoint(0, 0), QPoint(0, 120), Qt.NoButton,
                     Qt.NoModifier, Qt.NoScrollPhase, False)
    p.wheelEvent(ev)
    assert not ev.isAccepted() and vb.viewRange() == before and vb.autoRangeEnabled()[0]
    assert p.getPlotItem().getAxis("bottom").labelUnits == "Hz"          # SI prefixes come from the unit
    path = p.save_csv(str(tmp_path / "plot.csv"))
    meta = datafile.read_header(path)
    assert meta["plot_curves"] == ["a"] and meta["columns"] == ["Frequency (Hz)", "Power (W)"]
    assert p.save_png(str(tmp_path / "plot.png")) and (tmp_path / "plot.png").stat().st_size > 1000


def test_nothing_connects_at_startup(app, world, tmp_path):
    """Saved instruments stay disconnected until Connect is pressed; Connect then claims and opens one."""
    from labtools import discovery
    from labtools.gui.main_window import MainWindow
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    discovery.connect_all(s).close()                     # saves roles for every simulated instrument
    win = MainWindow(s, simulated=True)
    win.startup()
    _pump(app, 1.0)
    assert not win.hub.workers                           # nothing connected by itself
    win.connect_saved("osa")
    t = time.time()
    while not win.hub.has("osa") and time.time() - t < 5:
        _pump(app, 0.1)
    assert win.hub.has("osa") and set(win.hub.workers) == {"osa"}
    win.close()
    _pump(app, 0.3)


def test_devices_dialog_opens_and_finds_the_simulated_splicer(app, world, tmp_path):
    """The Devices dialog builds (incl. the Bluetooth panel) and a Bluetooth scan lists the splicer."""
    from labtools.gui.connections import ConnectionsDialog
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    dlg = ConnectionsDialog(None, s, simulated=True)
    dlg.show()
    dlg._ble_scan()
    t = time.time()
    while dlg.ble_list.count() == 0 and time.time() - t < 5:
        _pump(app, 0.1)
    first = dlg.ble_list.item(0).text()
    assert dlg.ble_list.count() == 2 and first.startswith("★") and "AI-9" in first      # likely splicer first
    assert not dlg.ble_list.item(1).text().startswith("★")
    dlg.close()


def test_chosen_10mhz_reference_is_applied_on_connect(app, world, tmp_path):
    """You ticked external 10 MHz earlier → it is selected again when the analyzer connects."""
    from labtools import discovery
    from labtools.gui.main_window import MainWindow
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    discovery.connect_all(s).close()
    s.set("refs.external", {"sa": True})
    win = MainWindow(s, simulated=True)
    win.connect_saved("sa")
    t = time.time()
    while time.time() - t < 8 and not (win.hub.has("sa") and win.hub.last("sa").get("ext_ref")):
        _pump(app, 0.1)
    assert win.hub.has("sa") and win.hub.device("sa").ext_ref() is True
    win.close()
    _pump(app, 0.3)


def test_lan_addresses_and_section_scans(app, world, tmp_path):
    """The Rigol on the LAN (not in VISA's own list) is found; each section scans alone and keeps the other."""
    from labtools.gui.connections import ConnectionsDialog
    rigol = world.visa_models["USB0::0x1AB1::0x0450::MHO5C283M0017::INSTR"]
    world.add_visa("TCPIP::192.168.1.10::INSTR", rigol, listed=False)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    dlg = ConnectionsDialog(None, s, simulated=True)
    dlg.show()

    def scan(only):
        dlg.result_scan = dlg.result_scan if only else None
        before = dlg.result_scan
        dlg.rescan(only)
        t = time.time()
        while (dlg.result_scan is before) and time.time() - t < 20:
            _pump(app, 0.1)

    def col0(g):
        t = dlg.tables[g]
        return [t.item(r, 0).text() for r in range(t.rowCount())]
    scan(None)
    serial_before = col0("serial")
    assert "TCPIP::192.168.1.10::INSTR" in col0("visa") and serial_before
    scan("visa")                                               # VISA/LAN only: serial results kept
    assert col0("serial") == serial_before and "TCPIP::192.168.1.10::INSTR" in col0("visa")
    dlg.e_lan.setText("192.168.1.77")
    dlg._lan_add()
    assert "TCPIP::192.168.1.77::INSTR" in s.get("visa.lan_addresses")
    dlg.e_lan.setText("not-an-ip")
    dlg._lan_add()
    assert "not an ip" in dlg.pill.text().lower()
    dlg.close()
