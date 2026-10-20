"""Rigol: the programming-guide settings load cleanly, merge with the verified ones, and the on-scope check
hides what the scope rejects (in the sim, like the real MHO5104: no AWG / outputs / Bode plot)."""
import time


def test_guide_options_are_well_formed(all_addons):
    from labtools_addons.rigol_mho5104 import RigolMHO5104
    g = RigolMHO5104.GUIDE_OPTIONS
    assert len(g) > 800 and len({o.key for o in g}) == len(g)
    assert all(len(o.choices) >= 2 for o in g if o.kind == "choice")
    assert not any("CHANnel5" in str(c) for o in g for c in o.choices)          # 4-channel model
    win = next(o for o in g if o.key == "math1_fft_window")
    assert "FLATtop" in win.choices and "p." in win.tip                           # guide page in the tooltip
    assert all(o.kind != "action" or o.group == "Actions" for o in g)


def test_check_support_hides_what_the_scope_rejects(bench):
    d = bench.scope
    n_all = len(d.options())
    verified = {str(o.get).upper() for o in d.OPTIONS if isinstance(o.get, str)}
    assert not any(str(o.get).upper() in verified for o in d.options()[len(d.OPTIONS):])   # no duplicates
    bad = d.check_support()
    assert bad and all(k.startswith(("source", "output", "bodeplot")) for k in bad)
    assert d.check_errors() == []                                                # error queue left clean
    d.unsupported = frozenset(bad)
    assert len(d.options()) == n_all - len(bad)
    d.write_option("math1_fft_window", "FLATtop")
    assert d.read_option("math1_fft_window") == "FLATtop"


def test_all_settings_tab(world, tmp_path):
    from PySide6.QtWidgets import QApplication
    from labtools import discovery
    from labtools.gui.main_window import MainWindow
    from labtools.settings import Settings
    app = QApplication.instance() or QApplication([])

    def pump(sec):
        t = time.time()
        while time.time() - t < sec:
            app.processEvents()
            time.sleep(0.01)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    discovery.connect_all(s).close()
    win = MainWindow(s, simulated=True)
    win.connect_saved("scope")
    t = time.time()
    while not win.hub.has("scope") and time.time() - t < 5:
        pump(0.1)
    win.open_window("scope")
    pump(0.5)
    sw = win.windows["scope"]
    tab = sw.guide_tab
    tab.search.setText("fft")
    assert tab.menus.count() >= 4 and all("FFT" in tab.menus.item(i).text() for i in range(tab.menus.count()))
    tab.menus.setCurrentRow(0)
    pump(0.5)
    assert tab.panel is not None
    tab.search.setText("")
    tab.check()
    t = time.time()
    while not s.get("ui.scope.guide_check") and time.time() - t < 20:
        pump(0.2)
    saved = s.get("ui.scope.guide_check")["MHO5C283M0017"]
    assert saved["unsupported"] and not any(tab.menus.item(i).text().startswith("Source")
                                            for i in range(tab.menus.count()))
    awg = [i for i in range(sw.tabs.count()) if sw.tabs.tabText(i) == "AWG"]
    assert awg and not sw.tabs.isTabVisible(awg[0])
    win.close()
    pump(0.3)
