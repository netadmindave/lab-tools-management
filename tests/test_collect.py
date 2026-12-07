"""Data collection: linked instruments, setting steps, loops; the page against the simulated bench."""
import csv
import json
import os
import time

import pytest

from labtools.collect import (Collection, CollectConfig, Plan, Step, Stepped, check_ready, fill_values,
                              parse_value, quantities_for, settable_for)


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _drive(col, clock, until, writes=None, fail_write=None, dt=0.05):
    """Run the engine on a fake clock: reads answer at once, writes read back what was sent."""
    writes = [] if writes is None else writes
    while col.status == "running" and clock.t < until:
        col.tick(clock.t)
        while True:
            w = col.next_write()
            if w is None:
                break
            writes.append((clock.t, w))
            if fail_write and w[1] == fail_write:
                col.write_failed(w[0], w[1], RuntimeError("no reply"))
            else:
                col.write_done(w[0], w[1], w[2])
        for i, r in enumerate(col.runs):
            if col.status == "running" and col.due(i, clock.t):
                r.busy = True
                col.taken(i, {"t": clock.t, "values": {"x": clock.t}, "read_s": 0.001})
        clock.t += dt
    return writes


def _plan(**kw):
    items = [CollectConfig("fgen", "jds6600", ["set.ch1_freq_hz"], 1, {}, "Function generator"),
             CollectConfig("sa", "hp8563e", ["peak_hz"], 1, {}, "Spectrum analyzer")]
    base = dict(items=items, interval_s=0.2, duration_s=0, settle_s=0.5, loop_pause_s=0.0,
                stepped=[Stepped("fgen", "ch1_freq_hz", "CH1 frequency", "Hz"),
                         Stepped("sa", "center_hz", "Center", "Hz")],
                steps=[Step(3, {"fgen.ch1_freq_hz": 1e3, "sa.center_hz": 1e3}),
                       Step(2, {"fgen.ch1_freq_hz": 2e3, "sa.center_hz": 2e3})], loops=2)
    base.update(kw)
    return Plan(**base)


def test_steps_and_loops_write_settle_then_sample(tmp_path):
    clock = Clock()
    col = Collection(_plan(), str(tmp_path), "steps", clock)
    col.start({}, {"fgen.ch1_freq_hz": 10e3, "sa.center_hz": 50e6})
    writes = _drive(col, clock, clock.t + 60)
    assert col.status == "done", col.detail
    # 2 loops × 2 steps, two settings each → 8 writes, in step order
    assert [w[1][2] for w in writes] == [1e3, 1e3, 2e3, 2e3] * 2
    rows = list(csv.DictReader(open(col.path, encoding="utf-8")))
    assert len(rows) == 2 * (3 + 2)
    assert [(r["loop"], r["step"]) for r in rows] == [("1", "1")] * 3 + [("1", "2")] * 2 + \
        [("2", "1")] * 3 + [("2", "2")] * 2
    assert {r["fgen.ch1_freq_hz (Hz)"] for r in rows if r["step"] == "2"} == {"2000.0"}
    # sampling of a step starts only after its settle time
    first_write = writes[0][0]
    assert float(rows[0]["slot_t_unix"]) >= first_write + 0.5 - 1e-6
    meta = json.load(open(col.path.replace(".csv", "_settings.json"), encoding="utf-8"))
    assert meta["result"]["status"] == "done" and len(meta["settings_used"]["steps"]) == 2
    assert col.restore_writes() == []                           # restore is off by default


def test_restore_puts_the_stepped_settings_back(tmp_path):
    clock = Clock()
    col = Collection(_plan(loops=1, restore=True), str(tmp_path), "r", clock)
    col.start({}, {"fgen.ch1_freq_hz": 10e3, "sa.center_hz": 50e6})
    _drive(col, clock, clock.t + 60)
    assert sorted(col.restore_writes()) == [("fgen", "ch1_freq_hz", 10e3), ("sa", "center_hz", 50e6)]


def test_a_failed_setting_write_stops_everything(tmp_path):
    clock = Clock()
    col = Collection(_plan(), str(tmp_path), "f", clock)
    col.start({}, {})
    _drive(col, clock, clock.t + 60, fail_write="center_hz")
    assert col.status == "error" and "center_hz" in col.detail
    assert col.rows == 0


def test_loops_without_steps_repeat_the_sample_period(tmp_path):
    clock = Clock()
    col = Collection(_plan(stepped=[], steps=[], duration_s=1.0, loops=3, loop_pause_s=0.5), str(tmp_path), "p",
                     clock)
    col.start({}, {})
    _drive(col, clock, clock.t + 60)
    assert col.status == "done"
    rows = list(csv.DictReader(open(col.path, encoding="utf-8")))
    assert [r["loop"] for r in rows] == ["1"] * 6 + ["2"] * 6 + ["3"] * 6      # 0 … 1 s at 0.2 s: both ends


def test_loops_until_stopped(tmp_path):
    clock = Clock()
    col = Collection(_plan(loops=0), str(tmp_path), "u", clock)
    col.start({}, {})
    _drive(col, clock, clock.t + 12)
    assert col.status == "running" and col.loop >= 3
    col.finish("stopped", "stopped by you")
    assert col.status == "stopped"


def test_steps_are_checked_before_anything_starts():
    plan = _plan(steps=[Step(0, {"fgen.ch1_freq_hz": 1e3, "sa.center_hz": 1e3})])
    why = check_ready(plan.items, lambda r: True, plan)
    assert any("sample" in w for w in why)
    plan = _plan(stepped=[Stepped("rfgen", "ch1_hz", "f", "Hz")])
    assert any("isn't in the collection" in w for w in check_ready(plan.items, lambda r: True, plan))


def test_fill_and_parse_values(all_addons):
    assert fill_values(1, 5, 5) == [1, 2, 3, 4, 5]
    assert fill_values(1e3, 1e5, 3, log=True) == pytest.approx([1e3, 1e4, 1e5])
    assert fill_values(0, 1, step=0.25) == pytest.approx([0, 0.25, 0.5, 0.75, 1])
    f = next(o for o in settable_for("jds6600") if o.key == "ch1_freq_hz")
    assert parse_value("1.5k", f) == 1500 and parse_value("10 kHz", f) == 10e3 and parse_value(250, f) == 250
    with pytest.raises(ValueError):
        parse_value("fast", f)
    on = next(o for o in settable_for("jds6600") if o.key == "ch1_on")
    assert parse_value("on", on) is True and parse_value("0", on) is False


def test_every_instrument_shows_up_and_superk_emission_is_never_stepped(all_addons):
    from labtools.addonkit import REGISTRY
    for kind in REGISTRY.drivers:
        assert quantities_for(kind) or kind == "splicer", kind     # the splicer has nothing to record
    keys = {o.key for o in settable_for("superk")}
    assert "emission" not in keys and "reset_interlock" not in keys and "frequency_hz" in keys
    assert {"peak_hz", "peak_dbm", "counter_hz", "fwhm_hz"} <= {c.key for c in quantities_for("hp8563e")}
    assert {"set.center_hz", "set.span_hz"} <= {c.key for c in quantities_for("hp8563e")}
    assert "center_hz" in {o.key for o in settable_for("hp8563e")}
    assert len([c for c in quantities_for("rigol_mho5104") if not c.key.startswith("set.")]) == 40


# ---- the page, against the simulated bench --------------------------------------------------------------------------
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _pump(sec):
    from PySide6.QtCore import QEventLoop, QTimer
    loop = QEventLoop()
    QTimer.singleShot(int(sec * 1000), loop.quit)
    loop.exec()


@pytest.fixture(scope="module")
def app():
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def _win(tmp_path, world, settings):
    from labtools import discovery
    from labtools.gui.main_window import MainWindow
    settings.set("ui.collect.folder", str(tmp_path / "data"))
    win = MainWindow(settings, simulated=True)
    res = discovery.assign_roles(discovery.scan_all(), settings.get("roles", {}))
    win.connect_found(res.assignments, res)
    t = time.time()
    while not (win.hub.has("fgen") and win.hub.has("sa")) and time.time() - t < 10:
        _pump(0.1)
    return win


def test_page_steps_generator_and_analyzer_together_in_loops(app, world, settings, tmp_path, monkeypatch):
    from labtools.gui import widgets as W
    monkeypatch.setattr(W, "confirm", lambda *a, **k: True)
    win = _win(tmp_path, world, settings)
    page = win.pages["collect"]
    win.show_page("collect")
    c1 = page.cards[0]
    W.set_combo_data(c1.c_inst, "fgen")
    c2 = page.add_card()
    W.set_combo_data(c2.c_inst, "sa")
    _pump(0.2)
    for k, cb in c2._checks.items():
        cb.setChecked(k in ("peak_hz", "peak_dbm"))
    page.e_rate.setValue(5.0)
    page.e_settle.setValue(0.2)
    page.e_loops.setValue(2)
    page.e_step_samples.setValue(3)
    page.add_stepped("fgen", "ch1_freq_hz")
    page.add_stepped("sa", "center_hz")
    page.add_step_row()
    page.c_fill_set.setCurrentIndex(0)
    page.e_fill_a.setText("1 k")
    page.e_fill_b.setText("3 k")
    page.e_fill_n.setValue(3)
    page.fill_sweep()
    page.c_fill_set.setCurrentIndex(1)
    page.e_fill_a.setText("40 M")
    page.e_fill_b.setText("60 M")
    page.fill_sweep()
    assert page.tbl.rowCount() == 3 and not page.l_why.text().startswith("Fill")
    page.start()
    t = time.time()
    while (page.coll is None or page.coll.status == "running" or page._starting) and time.time() - t < 60:
        _pump(0.1)
    c = page.coll
    assert c is not None and c.status == "done", (c and c.detail, page.l_why.text())
    rows = list(csv.DictReader(open(c.path, encoding="utf-8")))
    assert len(rows) == 2 * 3 * 3
    assert [float(r["fgen.ch1_freq_hz (Hz)"]) for r in rows[:9:3]] == [1e3, 2e3, 3e3]
    assert [float(r["sa.center_hz (Hz)"]) for r in rows[:9:3]] == [40e6, 50e6, 60e6]
    assert all(r["sa.peak_hz (Hz)"] for r in rows)
    assert not page.b_new.isHidden() and page.form.isHidden()       # settings used + status shown
    assert "Steps used" in page.l_steps_used.text()
    page.new_collection()
    assert not page.form.isHidden()
    win.close()
    _pump(0.3)


def test_page_starts_nothing_if_one_instrument_is_missing(app, world, settings, tmp_path, monkeypatch):
    from labtools.gui import widgets as W
    monkeypatch.setattr(W, "confirm", lambda *a, **k: True)
    win = _win(tmp_path, world, settings)
    page = win.pages["collect"]
    W.set_combo_data(page.cards[0].c_inst, "fgen")
    c2 = page.add_card()
    W.set_combo_data(c2.c_inst, "sa")
    win.hub.close_role("sa") if hasattr(win.hub, "close_role") else win.hub.workers.pop("sa").stop(wait=True)
    _pump(0.3)
    page.start()
    _pump(0.5)
    assert page.coll is None and "None of the instruments started" in page.l_why.text()
    win.close()
    _pump(0.3)
