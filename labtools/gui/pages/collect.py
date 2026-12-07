"""Data collection — one linked collection from several instruments, with setting steps and loops.

* **Collection** — folder, name, sample rate, sample period (how long; or until stopped) — shared by every
  instrument: they start together, sample on one clock and stop together. One CSV, a row per sample.
* **Instruments** — one card per instrument (**Add instrument**); choosing it switches the card to what it can
  record: its measurements and, under *Settings*, every readable setting (search box). Averaging, Test read.
* **Steps** — change instrument settings after a number of samples: pick the settings to step (any writable
  setting of an instrument in the collection), then one row per step with each setting's value and the samples to
  record. **Fill…** makes the rows for a sweep (start, stop, points or step, linear or log). Between steps the
  values are written and read back, then the settle time passes, then sampling goes on.
* **Loops** — run the whole thing (all steps, or the sample period) N times or until stopped, with a pause between.
* All or none: if any instrument can't run, none start; if one fails while running (5 failed reads in a row or a
  setting can't be written), the whole collection stops.
* While running and afterwards the page shows the settings used and the status (loop, step, phase, progress,
  per-instrument counts, events); **New collection** brings the forms back with the same settings.
"""
from __future__ import annotations

import html
import os
import time
from typing import Any, Dict, List, Optional

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QFileDialog, QGridLayout, QHBoxLayout,
                               QLabel, QLineEdit, QListWidget, QListWidgetItem, QProgressBar, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from ...addonkit import REGISTRY
from ...collect import (Collection, CollectConfig, Plan, Step, Stepped, check_ready, fill_values, hint_for,
                        options_for, parse_value, quantities_for, read_sample, settable_for)
from ...core.units import eng
from .. import widgets as W
from ..page_base import Page

KEY = "ui.collect"


def _hms(s: float) -> str:
    s = int(round(s))
    return f"{s // 3600:d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def _clock(t: Optional[float]) -> str:
    return time.strftime("%H:%M:%S", time.localtime(t)) if t else "—"


def _clear_layout(lay):
    while lay.count():
        it = lay.takeAt(0)
        w = it.widget()
        if w is not None:
            w.hide()
            w.deleteLater()
        elif it.layout() is not None:
            _clear_layout(it.layout())


def _spin(value, lo, hi, decimals=3, step=1.0, suffix=""):
    from PySide6.QtWidgets import QDoubleSpinBox
    s = QDoubleSpinBox()
    s.setRange(lo, hi)
    s.setDecimals(decimals)
    s.setSingleStep(step)
    s.setValue(value)
    s.setKeyboardTracking(False)
    if suffix:
        s.setSuffix(" " + suffix)
    s.setMinimumWidth(120)
    return s


def _ispin(value, lo, hi, suffix=""):
    from PySide6.QtWidgets import QSpinBox
    s = QSpinBox()
    s.setRange(lo, hi)
    s.setValue(int(value))
    s.setKeyboardTracking(False)
    if suffix:
        s.setSuffix(" " + suffix)
    s.setMinimumWidth(90)
    return s


class _Bridge(QObject):
    sampled = Signal(int, object)
    failed = Signal(int, object)
    prepared = Signal(str, object, bool)      # role, {"snap": …, "before": {…}} or exception, ok
    written = Signal(str, str, object, bool)  # role, key, readback or exception, ok
    tested = Signal(object, object)


# =====================================================================================================================
class InstrumentCard(W.Panel):
    def __init__(self, page: "CollectPage", n: int, saved: Optional[Dict[str, Any]] = None):
        self.pill = W.Pill("—", "idle")
        super().__init__(f"INSTRUMENT {n}", self.pill)
        self.page, self.hub = page, page.hub
        self.saved = dict(saved or {})
        self.read_s: Optional[float] = None
        self._checks: Dict[str, QCheckBox] = {}
        self._set_list: Optional[QListWidget] = None
        self._opts: Dict[str, Any] = {}

        self.form = QWidget()
        f = QVBoxLayout(self.form)
        f.setContentsMargins(0, 0, 0, 0)
        f.setSpacing(10)
        self.c_inst = QComboBox()
        self.c_inst.setMinimumWidth(340)
        self.c_inst.currentIndexChanged.connect(lambda *_: self._instrument_changed())
        self.e_avg = _ispin(int(self.saved.get("average_n", 1)), 1, 1000)
        self.e_avg.valueChanged.connect(lambda *_: self._changed())
        self.b_test = W.button("Test read", slot=self.test_read,
                               tip="Read one sample now and time it (gives the fastest rate the collection can use)")
        self.b_remove = W.button("Remove", slot=lambda: page.remove_card(self))
        f.addLayout(W.hbox(W.field("Instrument", self.c_inst), W.field("Readings averaged per sample", self.e_avg),
                           None, self.b_test, self.b_remove))
        self.l_test = W.label("", "lbl")
        self.l_test.setWordWrap(True)
        f.addWidget(self.l_test)
        self.dyn = QWidget()
        self.dyn_l = QVBoxLayout(self.dyn)
        self.dyn_l.setContentsMargins(0, 0, 0, 0)
        f.addWidget(self.dyn)
        self.add(self.form)

        self.l_used = QLabel()
        self.l_used.setWordWrap(True)
        self.l_used.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.l_status = W.label("", "lbl")
        self.l_status.setWordWrap(True)
        self.l_last = W.label("", "mono")
        self.l_last.setWordWrap(True)
        self.run = QWidget()
        r = QVBoxLayout(self.run)
        r.setContentsMargins(0, 0, 0, 0)
        for w_ in (self.l_used, self.l_status, self.l_last):
            r.addWidget(w_)
        self.add(self.run)
        self.run.hide()
        self.fill_instruments()

    # ---- instrument and what it offers ----------------------------------------------------------------------
    def fill_instruments(self):
        cur = self.c_inst.currentData() or self.saved.get("role")
        self.c_inst.blockSignals(True)
        self.c_inst.clear()
        self.c_inst.addItem("— choose an instrument —", None)
        for role in self.page.collectable_roles():
            f = self.hub.found.get(role)
            tag = "" if self.hub.has(role) else " — not connected"
            self.c_inst.addItem(f"{REGISTRY.role_label(role)}{(' · ' + f.address) if f else ''}{tag}", role)
        W.set_combo_data(self.c_inst, cur)
        self.c_inst.blockSignals(False)
        if self.c_inst.currentData() != getattr(self, "_built_for", object()):
            self._instrument_changed()
        self.show_state()

    def role(self) -> Optional[str]:
        return self.c_inst.currentData()

    def kind(self) -> str:
        return self.page.kind_of(self.role()) if self.role() else ""

    def label(self) -> str:
        return self.c_inst.currentText().split(" — ")[0].split(" · ")[0] if self.role() else ""

    def _instrument_changed(self):
        role, kind = self.role(), self.kind()
        self._built_for = role
        _clear_layout(self.dyn_l)
        self._checks, self._opts, self._set_list = {}, {}, None
        self.read_s = None
        self.l_test.setText("")
        if not role:
            self.dyn_l.addWidget(W.label("Choose an instrument to see what it can record.", "hint"))
            self._changed()
            return
        same = self.saved.get("role") == role
        chosen = set(self.saved.get("channels") or []) if same else None
        quantities = quantities_for(kind)
        measured = [c for c in quantities if not c.key.startswith("set.")]
        settings = [c for c in quantities if c.key.startswith("set.")]
        if measured:
            groups: Dict[str, List] = {}
            for ch in measured:
                groups.setdefault(ch.group, []).append(ch)
            box = QWidget()
            g = QGridLayout(box)
            g.setContentsMargins(0, 0, 0, 0)
            g.setHorizontalSpacing(24)
            g.setVerticalSpacing(4)
            for col, (gname, chans) in enumerate(groups.items()):
                v = QVBoxLayout()
                v.setSpacing(4)
                v.addWidget(W.label(gname, "lbl"))
                for ch in chans:
                    cb = QCheckBox(f"{ch.label}" + (f" ({ch.unit})" if ch.unit else ""))
                    cb.setChecked(ch.key in chosen if chosen is not None else ch.default)
                    cb.toggled.connect(lambda *_: self._changed())
                    self._checks[ch.key] = cb
                    v.addWidget(cb)
                v.addStretch(1)
                g.addLayout(v, 0, col % 6) if col < 6 else g.addLayout(v, 1, col % 6)
            self.dyn_l.addWidget(W.label("MEASUREMENTS", "panelTitle"))
            self.dyn_l.addWidget(box)
        if settings:
            self.dyn_l.addWidget(W.label(f"SETTINGS ({len(settings)}) — record a setting's value with each sample",
                                         "panelTitle"))
            search = QLineEdit()
            search.setPlaceholderText("search the settings…")
            lst = QListWidget()
            lst.setMinimumHeight(140)
            lst.setMaximumHeight(220)
            for ch in settings:
                it = QListWidgetItem(f"{ch.group.replace('Settings · ', '')} · {ch.label}"
                                     + (f" ({ch.unit})" if ch.unit else ""))
                it.setData(Qt.UserRole, ch.key)
                it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
                it.setCheckState(Qt.Checked if chosen is not None and ch.key in chosen else Qt.Unchecked)
                lst.addItem(it)
            lst.itemChanged.connect(lambda *_: self._changed())

            def filt(text, lst=lst):
                t = text.lower()
                for i in range(lst.count()):
                    it = lst.item(i)
                    it.setHidden(bool(t) and t not in it.text().lower())
            search.textChanged.connect(filt)
            self._set_list = lst
            self.dyn_l.addWidget(search)
            self.dyn_l.addWidget(lst)
        sel = QHBoxLayout()
        sel.addWidget(W.button("All measurements", slot=lambda: [c.setChecked(True) for c in self._checks.values()]))
        sel.addWidget(W.button("None", slot=self._none))
        sel.addStretch(1)
        self.dyn_l.addLayout(sel)
        opts = options_for(kind)
        if opts:
            items = []
            for key, label, default, typ in opts:
                val = (self.saved.get("options") or {}).get(key, default) if same else default
                if typ == "bool":
                    w = QCheckBox(label)
                    w.setChecked(bool(val))
                    w.value = (lambda cb=w: 1.0 if cb.isChecked() else 0.0)
                    w.toggled.connect(lambda *_: self._changed())
                    items.append(w)
                else:
                    w = _spin(float(val), -1e15, 1e15, 3, 1.0, "Hz" if typ == "hz" else "")
                    w.valueChanged.connect(lambda *_: self._changed())
                    items.append(W.field(label, w))
                self._opts[key] = w
            self.dyn_l.addWidget(W.label("INSTRUMENT OPTIONS", "panelTitle"))
            self.dyn_l.addLayout(W.grid(items, 3))
        hint = hint_for(kind)
        if hint:
            h = W.label(hint, "hint")
            h.setWordWrap(True)
            self.dyn_l.addWidget(h)
        self._changed()
        self.page.refresh_step_choices()

    def _none(self):
        for c in self._checks.values():
            c.setChecked(False)
        if self._set_list is not None:
            for i in range(self._set_list.count()):
                self._set_list.item(i).setCheckState(Qt.Unchecked)

    def config(self) -> CollectConfig:
        chans = [k for k, c in self._checks.items() if c.isChecked()]
        if self._set_list is not None:
            chans += [self._set_list.item(i).data(Qt.UserRole) for i in range(self._set_list.count())
                      if self._set_list.item(i).checkState() == Qt.Checked]
        return CollectConfig(role=self.role() or "", kind=self.kind(), channels=chans,
                             average_n=int(self.e_avg.value()),
                             options={k: float(w.value()) for k, w in self._opts.items()}, label=self.label())

    def _changed(self):
        c = self.config()
        self.saved = {"role": c.role, "channels": c.channels, "average_n": c.average_n, "options": c.options}
        self.page.save_cards()
        self.page.update_plan()

    def fastest_hz(self) -> Optional[float]:
        if not self.read_s:
            return None
        w = self.hub.workers.get(self.role() or "")
        load = 0.0
        if w is not None and getattr(w, "poll_ms", 0) and getattr(w, "poll_s", 0):
            load = max(0.0, min(0.9, (w.poll_ms / 1e3) / (w.poll_s + w.poll_ms / 1e3)))
        return (1.0 - load) / (self.read_s * self.config().average_n)

    def test_read(self):
        role = self.role()
        if not role or not self.hub.has(role):
            self.l_test.setText("connect the instrument first (Devices…)")
            return
        c = self.config()
        want = set(c.channels)
        chans = [ch for ch in quantities_for(c.kind) if ch.key in want]
        if not chans:
            self.l_test.setText("choose at least one quantity")
            return
        self.l_test.setText("reading…")
        br = self.page.br
        self.hub.call(role, lambda dev: read_sample(dev, chans, c.average_n, c.options),
                      lambda r, s=self: br.tested.emit(s, r), on_error=lambda e, s=self: br.tested.emit(s, e))

    def tested(self, r):
        if isinstance(r, Exception):
            self.l_test.setText(f"read failed: {r}")
            return
        self.read_s = r["read_s"] / max(1, self.config().average_n)
        vals = ", ".join(f"{k} {W.fmt_num(v, '{:.6g}')}" for k, v in list(r["values"].items())[:6])
        self.l_test.setText(f"one sample: {r['read_s'] * 1e3:.0f} ms → fastest ≈ {self.fastest_hz():.3g} Hz · {vals}")
        self.page.update_plan()

    def show_state(self, i: Optional[int] = None):
        col = self.page.coll
        if col is None or col.status == "ready" or i is None:
            self.form.show()
            self.run.hide()
            ok = bool(self.role() and self.hub.has(self.role()))
            self.pill.set("connected" if ok else ("not connected" if self.role() else "—"), "ok" if ok else "idle")
            return
        r = col.runs[i]
        self.form.hide()
        self.run.show()
        names = html.escape(", ".join(c.label + (f" ({c.unit})" if c.unit else "") for c in r.chans)
                            or "nothing measured — its stepped settings are in the step columns")
        self.l_used.setText(f"<b>Settings used</b> — {html.escape(r.label)}<br>Recording: {names}"
                            + (f"<br>{r.cfg.average_n} readings averaged per sample" if r.cfg.average_n > 1 else ""))
        rate = col.actual_rate_hz(i)
        self.l_status.setText(f"{r.n:,} samples · {r.missed} missed" + (f" · {rate:.3g} Hz" if rate == rate else "")
                              + (f" · one sample {r.last_read_s * 1e3:.0f} ms" if r.last_read_s else "")
                              + (f" · {r.detail}" if r.detail and r.errors_in_row else ""))
        if r.last:
            self.l_last.setText("last: " + " · ".join(f"{k} {W.fmt_num(v, '{:.6g}')}" for k, v in
                                                      list(r.last.items())[:10]))
        st = "failed" if (col.status == "error" and r.errors_in_row >= col.ERRORS_IN_ROW_STOP) else col.status
        self.pill.set(st, {"running": "ok", "done": "ok", "stopped": "idle"}.get(st, "bad"))


# =====================================================================================================================
class CollectPage(Page):
    TITLE = "Data collection"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        self.coll: Optional[Collection] = None
        self._starting: Optional[Dict[str, Any]] = None
        self._restoring = True
        self.br = _Bridge()
        self.br.sampled.connect(self._sampled)
        self.br.failed.connect(self._failed)
        self.br.prepared.connect(self._prepared)
        self.br.written.connect(self._written)
        self.br.tested.connect(lambda card, r: card.tested(r))
        self.pill = W.Pill("idle", "idle")
        self.b_add = W.button("Add instrument", slot=lambda: self.add_card())
        self.b_start = W.button("Start", "primary", self.start)
        self.b_stop = W.button("Stop", "danger", self.stop)
        self.b_new = W.button("New collection", slot=self.new_collection)
        self.header("Data collection", "one linked collection: every instrument starts, samples and stops together",
                    [self.pill], [self.b_add, self.b_start, self.b_stop, self.b_new])

        # ---- collection ----------------------------------------------------------------------------------------
        from ...settings import default_data_dir
        p = W.Panel("Collection")
        self.form = QWidget()
        f = QVBoxLayout(self.form)
        f.setContentsMargins(0, 0, 0, 0)
        f.setSpacing(10)
        self.e_folder = QLineEdit(self.settings.get(f"{KEY}.folder") or
                                  os.path.join(self.settings.get("ui.data_dir") or str(default_data_dir()),
                                               "collections"))
        self.e_folder.setMinimumWidth(460)
        self.e_folder.editingFinished.connect(lambda: self.settings.set(f"{KEY}.folder", self.e_folder.text()))
        self.e_name = W.bind(self.settings, f"{KEY}.name", QLineEdit(), "run")
        f.addLayout(W.hbox(W.field("Save to folder", self.e_folder), W.button("Browse…", slot=self.browse),
                           W.button("Open", slot=self.open_folder), W.field("Collection name", self.e_name), None))
        self.e_rate = W.bind(self.settings, f"{KEY}.rate_hz", _spin(1.0, 0.0001, 1000, 4, 0.5, "Hz"), 1.0)
        self.l_interval = W.label("", "lbl")
        self.e_h = W.bind(self.settings, f"{KEY}.h", _ispin(0, 0, 9999, "h"), 0)
        self.e_m = W.bind(self.settings, f"{KEY}.m", _ispin(10, 0, 59, "min"), 10)
        self.e_s = W.bind(self.settings, f"{KEY}.s", _ispin(0, 0, 59, "s"), 0)
        self.ck_until = W.bind(self.settings, f"{KEY}.until_stopped", QCheckBox("until stopped"), False)
        dur = QWidget()
        dur.setLayout(W.hbox(self.e_h, self.e_m, self.e_s, self.ck_until))
        self.f_dur = W.field("Sample period (how long; not used with steps)", dur)
        f.addLayout(W.hbox(W.field("Sample rate (all instruments)", self.e_rate), self.l_interval, self.f_dur, None))
        self.e_loops = W.bind(self.settings, f"{KEY}.loops", _ispin(1, 1, 100000, "×"), 1)
        self.ck_loop_forever = W.bind(self.settings, f"{KEY}.loop_forever", QCheckBox("until stopped"), False)
        self.e_pause = W.bind(self.settings, f"{KEY}.loop_pause_s", _spin(0, 0, 86400, 1, 1, "s"), 0.0)
        loops = QWidget()
        loops.setLayout(W.hbox(self.e_loops, self.ck_loop_forever))
        self.ck_restore = W.bind(self.settings, f"{KEY}.restore", QCheckBox(
            "Afterwards, put the stepped settings back as they were"), False)
        f.addLayout(W.hbox(W.field("Loops of the whole collection", loops),
                           W.field("Pause between loops", self.e_pause), self.ck_restore, None))
        self.l_plan = W.label("", "lbl")
        self.l_plan.setWordWrap(True)
        f.addWidget(self.l_plan)
        for w_ in (self.e_rate, self.e_h, self.e_m, self.e_s, self.e_loops, self.e_pause):
            w_.valueChanged.connect(lambda *_: self.update_plan())
        for c in (self.ck_until, self.ck_loop_forever):
            c.toggled.connect(lambda *_: self.update_plan())
        p.add(self.form)
        self.l_used = QLabel()
        self.l_used.setWordWrap(True)
        self.l_used.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.l_used.hide()
        p.add(self.l_used)
        self.l_why = W.label("", "lbl")
        self.l_why.setWordWrap(True)
        self.l_why.setStyleSheet("color: #FF8F94;")
        p.add(self.l_why)
        hint = W.label("One file: <name>_<start>.csv — a row per sample: loop, step, slot and its time, the stepped "
                       "settings' values (as read back), then for each instrument the time it was read and its "
                       "quantities (blank = missed) — and <name>_<start>_settings.json (the settings used, every "
                       "instrument's settings at the start, the result and the events).", "hint")
        hint.setWordWrap(True)
        p.add(hint)
        self.v.addWidget(p)

        # ---- steps -----------------------------------------------------------------------------------------------
        self.v.addWidget(self._steps_panel())

        # ---- status --------------------------------------------------------------------------------------------
        p = W.Panel("Status")
        self.bar = QProgressBar()
        self.bar.setRange(0, 1000)
        self.bar.setTextVisible(False)
        self.l_status = W.label("ready", "lbl")
        self.l_status.setWordWrap(True)
        self.t = W.table(["Instrument", "Samples", "Missed", "Rate", "Last read", "State"], 0)
        self.t.setMaximumHeight(64)
        from PySide6.QtWidgets import QPlainTextEdit
        self.l_events = QPlainTextEdit()
        self.l_events.setReadOnly(True)
        self.l_events.setFixedHeight(96)
        self.l_events.setPlaceholderText("events (each step's writes, loops, errors)")
        p.add(W.hbox(W.label("Progress", "lbl"), self.bar))
        p.add(self.l_status)
        p.add(self.t)
        p.add(self.l_events)
        self.v.addWidget(p)

        # ---- instruments ---------------------------------------------------------------------------------------
        self.cards_box = QVBoxLayout()
        self.cards_box.setSpacing(14)
        self.v.addLayout(self.cards_box)
        self.cards: List[InstrumentCard] = []
        for saved in (self.settings.get(f"{KEY}.items") or [{}]):
            self.add_card(saved)
        self._restoring = False
        self._load_steps()
        self.v.addStretch(1)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(20)
        self._status_timer = QTimer(self)
        self._status_timer.timeout.connect(self.refresh_status)
        self._status_timer.start(500)
        self.update_plan()
        self.refresh_status()

    # ---- steps panel ------------------------------------------------------------------------------------------------
    def _steps_panel(self):
        p = W.Panel("Steps — change settings after a number of samples")
        self.steps_form = QWidget()
        v = QVBoxLayout(self.steps_form)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)
        self.c_step_inst = QComboBox()
        self.c_step_inst.setMinimumWidth(260)
        self.c_step_inst.currentIndexChanged.connect(lambda *_: self._fill_step_settings())
        self.c_step_set = QComboBox()
        self.c_step_set.setMinimumWidth(320)
        v.addLayout(W.hbox(W.field("Instrument", self.c_step_inst), W.field("Setting to step", self.c_step_set),
                           W.button("Add setting", slot=self.add_stepped), W.button("Remove setting",
                                                                                    slot=self.remove_stepped), None))
        self.e_step_samples = W.bind(self.settings, f"{KEY}.step_samples", _ispin(10, 1, 10 ** 7, "samples"), 10)
        self.e_settle = W.bind(self.settings, f"{KEY}.settle_s", _spin(1.0, 0, 3600, 2, 0.5, "s"), 1.0)
        v.addLayout(W.hbox(W.field("Samples per step (new rows)", self.e_step_samples),
                           W.field("Settle time after writing", self.e_settle),
                           W.button("Add step", slot=self.add_step_row), W.button("Remove step",
                                                                                 slot=self.remove_step_row),
                           W.button("Clear steps", slot=self.clear_steps), None))
        self.e_fill_a = QLineEdit("1 k")
        self.e_fill_b = QLineEdit("10 k")
        self.e_fill_n = _ispin(10, 0, 100000, "points")
        self.e_fill_step = QLineEdit("")
        self.e_fill_step.setPlaceholderText("or a step, e.g. 500")
        self.ck_fill_log = QCheckBox("log")
        self.c_fill_set = QComboBox()
        self.c_fill_set.setMinimumWidth(240)
        v.addLayout(W.hbox(W.field("Fill a sweep of", self.c_fill_set), W.field("from", self.e_fill_a),
                           W.field("to", self.e_fill_b), W.field("in", self.e_fill_n), self.e_fill_step,
                           self.ck_fill_log, W.button("Fill", slot=self.fill_sweep), None))
        self.tbl = QTableWidget(0, 1)
        self.tbl.setHorizontalHeaderLabels(["Samples"])
        self.tbl.setMinimumHeight(150)
        self.tbl.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tbl.itemChanged.connect(lambda *_: (self._save_steps(), self.update_plan()))
        v.addWidget(self.tbl)
        hint = W.label("Pick a setting of an instrument in the collection and Add setting (several can step "
                       "together, e.g. the generator frequency and the analyzer center frequency). Each row is a "
                       "step: its values are written to the instruments and read back, the settle time passes, then "
                       "the row's samples are recorded; then the next row. Values take SI prefixes and units "
                       "(1.5k, 10 MHz, 200u), choices their name, on/off settings on / off. Fill makes the rows of a "
                       "sweep for one setting (other stepped settings keep the first row's value). With steps, the "
                       "sample period isn't used: a loop is all the steps.", "hint")
        hint.setWordWrap(True)
        v.addWidget(hint)
        p.add(self.steps_form)
        self.l_steps_used = QLabel()
        self.l_steps_used.setWordWrap(True)
        self.l_steps_used.hide()
        p.add(self.l_steps_used)
        self.stepped: List[Stepped] = []
        return p

    def refresh_step_choices(self):
        if not hasattr(self, "c_step_inst") or not hasattr(self, "cards"):
            return
        cur = self.c_step_inst.currentData()
        self.c_step_inst.blockSignals(True)
        self.c_step_inst.clear()
        for c in self.cards:
            if c.role():
                self.c_step_inst.addItem(c.label() or c.role(), c.role())
        W.set_combo_data(self.c_step_inst, cur)
        self.c_step_inst.blockSignals(False)
        self._fill_step_settings()

    def _opt(self, role: str, key: str):
        for o in settable_for(self.kind_of(role)):
            if o.key == key:
                return o
        return None

    def _fill_step_settings(self):
        role = self.c_step_inst.currentData()
        self.c_step_set.clear()
        if not role:
            return
        for o in settable_for(self.kind_of(role)):
            self.c_step_set.addItem(f"{o.group} · {o.label}" + (f" ({o.unit})" if o.unit else ""), o.key)

    def _stepped_label(self, s: Stepped) -> str:
        card = next((c for c in self.cards if c.role() == s.role), None)
        return f"{card.label() if card else s.role}: {s.label}" + (f" ({s.unit})" if s.unit else "")

    def add_stepped(self, role: Optional[str] = None, key: Optional[str] = None):
        role = role or self.c_step_inst.currentData()
        key = key or self.c_step_set.currentData()
        if not role or not key or any(s.role == role and s.key == key for s in self.stepped):
            return
        o = self._opt(role, key)
        if o is None:
            return
        self.stepped.append(Stepped(role, key, f"{o.group} · {o.label}", o.unit or ""))
        self._rebuild_table()

    def remove_stepped(self):
        col = self.tbl.currentColumn()
        if col >= 1 and col - 1 < len(self.stepped):
            del self.stepped[col - 1]
        elif self.stepped:
            self.stepped.pop()
        self._rebuild_table()

    def _table_rows(self) -> List[Dict[str, Any]]:
        rows = []
        for r in range(self.tbl.rowCount()):
            it = self.tbl.item(r, 0)
            row = {"samples": it.text() if it else ""}
            for j, s in enumerate(self.stepped, 1):
                c = self.tbl.item(r, j)
                row[s.id] = c.text() if c else ""
            rows.append(row)
        return rows

    def _rebuild_table(self, rows: Optional[List[Dict[str, Any]]] = None):
        rows = self._table_rows() if rows is None else rows
        self.tbl.blockSignals(True)
        self.tbl.setColumnCount(1 + len(self.stepped))
        self.tbl.setHorizontalHeaderLabels(["Samples"] + [self._stepped_label(s) for s in self.stepped])
        self.tbl.setRowCount(len(rows))
        for r, row in enumerate(rows):
            self.tbl.setItem(r, 0, QTableWidgetItem(str(row.get("samples", ""))))
            for j, s in enumerate(self.stepped, 1):
                self.tbl.setItem(r, j, QTableWidgetItem(str(row.get(s.id, ""))))
        self.tbl.resizeColumnsToContents()
        self.tbl.blockSignals(False)
        self.c_fill_set.clear()
        for s in self.stepped:
            self.c_fill_set.addItem(self._stepped_label(s), s.id)
        self._save_steps()
        self.update_plan()

    def add_step_row(self):
        rows = self._table_rows()
        last = dict(rows[-1]) if rows else {}
        last["samples"] = str(int(self.e_step_samples.value()))
        rows.append(last)
        self._rebuild_table(rows)

    def remove_step_row(self):
        rows = self._table_rows()
        r = self.tbl.currentRow()
        if rows:
            del rows[r if 0 <= r < len(rows) else -1]
        self._rebuild_table(rows)

    def clear_steps(self):
        self._rebuild_table([])

    def fill_sweep(self):
        sid = self.c_fill_set.currentData()
        s = next((x for x in self.stepped if x.id == sid), None)
        if s is None:
            self.l_why.setText("Add a setting to step first.")
            return
        o = self._opt(s.role, s.key)
        try:
            a, b = float(parse_value(self.e_fill_a.text(), o)), float(parse_value(self.e_fill_b.text(), o))
            step = float(parse_value(self.e_fill_step.text(), o)) if self.e_fill_step.text().strip() else 0.0
            vals = fill_values(a, b, 0 if step else int(self.e_fill_n.value()), step, self.ck_fill_log.isChecked())
        except Exception as e:
            self.l_why.setText(f"Fill: {e}")
            return
        old = self._table_rows()
        base = dict(old[0]) if old else {}
        rows = []
        for i, val in enumerate(vals):
            row = dict(old[i]) if i < len(old) else dict(base)
            row[s.id] = f"{val:.9g}"
            row.setdefault("samples", str(int(self.e_step_samples.value())))
            if not row.get("samples"):
                row["samples"] = str(int(self.e_step_samples.value()))
            rows.append(row)
        self.l_why.setText("")
        self._rebuild_table(rows)

    def _save_steps(self):
        if self._restoring:
            return
        self.settings.set(f"{KEY}.stepped", [{"role": s.role, "key": s.key} for s in self.stepped])
        self.settings.set(f"{KEY}.steps", self._table_rows())

    def _load_steps(self):
        self.stepped = []
        for d in self.settings.get(f"{KEY}.stepped") or []:
            o = self._opt(d.get("role", ""), d.get("key", ""))
            if o is not None:
                self.stepped.append(Stepped(d["role"], d["key"], f"{o.group} · {o.label}", o.unit or ""))
        self._rebuild_table(self.settings.get(f"{KEY}.steps") or [])
        self.refresh_step_choices()

    def build_steps(self) -> List[Step]:
        """The table → steps with typed values (raises ValueError naming the cell)."""
        steps = []
        for n, row in enumerate(self._table_rows(), 1):
            try:
                samples = int(float(row.get("samples") or 0))
            except ValueError:
                raise ValueError(f"step {n}: samples must be a number") from None
            vals = {}
            for s in self.stepped:
                o = self._opt(s.role, s.key)
                if o is None:
                    raise ValueError(f"step {n}: {s.label} isn't a setting of that instrument")
                try:
                    vals[s.id] = parse_value(row.get(s.id), o)
                except ValueError as e:
                    raise ValueError(f"step {n}, {self._stepped_label(s)}: {e}") from None
            steps.append(Step(samples, vals))
        return steps

    # ---- instruments -------------------------------------------------------------------------------------------
    def collectable_roles(self) -> List[str]:
        from ...collect import quantities_for as q
        out = []
        for r, s in sorted(REGISTRY.roles.items(), key=lambda x: x[1].order):
            if any(q(k) for k in s.kinds):
                out.append(r)
        return out

    def kind_of(self, role: str) -> str:
        f = self.hub.found.get(role)
        if f is not None:
            return f.kind
        spec = REGISTRY.roles.get(role)
        return spec.kinds[0] if spec and spec.kinds else ""

    def running(self) -> bool:
        return self._starting is not None or (self.coll is not None and self.coll.status == "running")

    def add_card(self, saved: Optional[Dict[str, Any]] = None):
        if self.running():
            return None
        card = InstrumentCard(self, len(self.cards) + 1, saved)
        self.cards.append(card)
        self.cards_box.addWidget(card)
        self._renumber()
        self.save_cards()
        self.refresh_step_choices()
        self.update_plan()
        return card

    def remove_card(self, card):
        if self.running():
            return
        self.cards.remove(card)
        card.setParent(None)
        card.deleteLater()
        if not self.cards:
            self.add_card()
        self._renumber()
        self.save_cards()
        self.refresh_step_choices()
        self.update_plan()

    def _renumber(self):
        for i, c in enumerate(self.cards, 1):
            c.set_title(f"INSTRUMENT {i}")
            c.b_remove.setEnabled(len(self.cards) > 1)

    def save_cards(self):
        if self._restoring or not hasattr(self, "cards"):
            return
        self.settings.set(f"{KEY}.items", [c.saved for c in self.cards])

    def on_devices_changed(self):
        for c in getattr(self, "cards", []):
            c.fill_instruments()
        self.refresh_step_choices()
        self.update_plan()

    # ---- plan --------------------------------------------------------------------------------------------------
    def plan(self, steps: Optional[List[Step]] = None) -> Plan:
        return Plan(items=[c.config() for c in self.cards], interval_s=1.0 / max(self.e_rate.value(), 1e-6),
                    duration_s=0.0 if self.ck_until.isChecked() else
                    self.e_h.value() * 3600 + self.e_m.value() * 60 + self.e_s.value(),
                    stepped=list(self.stepped), steps=steps or [],
                    loops=0 if self.ck_loop_forever.isChecked() else int(self.e_loops.value()),
                    settle_s=float(self.e_settle.value()), loop_pause_s=float(self.e_pause.value()),
                    restore=self.ck_restore.isChecked())

    def update_plan(self):
        if not hasattr(self, "l_plan") or not hasattr(self, "cards") or not hasattr(self, "tbl"):
            return
        has_steps = self.tbl.rowCount() > 0
        for w_ in (self.e_h, self.e_m, self.e_s, self.ck_until):
            w_.setEnabled(not has_steps)
        for w_ in (self.e_h, self.e_m, self.e_s):
            w_.setEnabled(not has_steps and not self.ck_until.isChecked())
        self.e_loops.setEnabled(not self.ck_loop_forever.isChecked())
        try:
            steps = self.build_steps() if has_steps else []
            err = ""
        except ValueError as e:
            steps, err = [], str(e)
        p = self.plan(steps)
        self.l_interval.setText(f"one sample every {eng(p.interval_s, 's', 4)}")
        n = sum(1 for c in self.cards if c.role())
        per = p.samples_per_loop()
        bits = [f"{n} instrument{'s' if n != 1 else ''}"]
        if steps:
            bits.append(f"{len(steps)} steps · {per:,} samples per loop")
        elif has_steps:
            bits.append("steps not valid yet")
        else:
            bits.append(f"{per:,} samples over {_hms(p.duration_s)}" if per else "until stopped")
        bits.append("loops until stopped" if p.loops == 0 else f"{p.loops} loop{'s' if p.loops != 1 else ''}")
        est = p.estimated_s()
        if est:
            bits.append(f"about {_hms(est)} in all")
        fast = [(c.fastest_hz(), c.label()) for c in self.cards if c.fastest_hz()]
        if fast:
            f, who = min(fast)
            bits.append(f"fastest common rate ≈ {f:.3g} Hz (set by {who})")
            if 1.0 / p.interval_s > f:
                bits.append(f"⚠ faster than {who} can read: it will miss samples")
        self.l_plan.setText(" · ".join(bits))
        if not self.running():
            why = check_ready(p.items, self.hub.has, p if steps else None)
            if err:
                why.append(err)
            self.l_why.setText("" if not why else "Can't start yet — " + "; ".join(why))

    # ---- folder ----------------------------------------------------------------------------------------------------
    def browse(self):
        d = QFileDialog.getExistingDirectory(self, "Save collections to", self.e_folder.text())
        if d:
            self.e_folder.setText(d)
            self.settings.set(f"{KEY}.folder", d)

    def open_folder(self):
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        d = self.e_folder.text()
        os.makedirs(d, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(d))

    # ---- run ----------------------------------------------------------------------------------------------------------
    def start(self):
        """All or none: every instrument ready, every step value valid, every instrument's settings readable."""
        if self.running():
            return
        try:
            steps = self.build_steps() if self.tbl.rowCount() else []
        except ValueError as e:
            self.l_why.setText(f"Not started — {e}. None of the instruments started.")
            return
        plan = self.plan(steps)
        why = check_ready(plan.items, self.hub.has, plan)
        if why:
            self.l_why.setText("Not started — " + "; ".join(why) + ". None of the instruments started.")
            self.hub.emit_log("COLLECT", "not started: " + "; ".join(why))
            return
        folder = self.e_folder.text().strip()
        self.settings.set(f"{KEY}.folder", folder)
        self.coll = Collection(plan, folder, self.e_name.text())
        self._starting = {"snaps": {}, "before": {}, "failed": [], "waiting": {c.role for c in plan.items}}
        self.l_why.setText("")
        keys_by_role: Dict[str, List[str]] = {}
        for s in plan.stepped:
            keys_by_role.setdefault(s.role, []).append(s.key)
        for c in plan.items:
            def prep(dev, keys=tuple(keys_by_role.get(c.role, ()))):
                fn = getattr(dev, "snapshot", None) or getattr(dev, "poll", None)
                snap = fn() if fn else {}
                before = {}
                for k in keys:                     # the value now, for "put back afterwards" and the settings file
                    try:
                        before[k] = dev.read_option(k)
                    except Exception:
                        before[k] = None
                return {"snap": snap, "before": before}
            self.hub.call(c.role, prep, lambda r, role=c.role: self.br.prepared.emit(role, r, True),
                          on_error=lambda e, role=c.role: self.br.prepared.emit(role, e, False))
        self.refresh_status()

    def _prepared(self, role, r, ok):
        st = self._starting
        if st is None:
            return
        st["waiting"].discard(role)
        if ok:
            st["snaps"][role] = r["snap"]
            for k, v in r["before"].items():
                st["before"][f"{role}.{k}"] = v
        else:
            st["failed"].append(f"{REGISTRY.role_label(role)}: can't read its settings ({r})")
        if st["waiting"]:
            return
        self._starting = None
        if st["failed"] or st.get("cancelled"):
            why = st["failed"] or ["stopped before it started"]
            self.coll = None
            self.l_why.setText("Not started — " + "; ".join(why) + ". None of the instruments started.")
            self.hub.emit_log("COLLECT", "not started: " + "; ".join(why))
            self.refresh_status()
            return
        try:
            self.coll.start(st["snaps"], st["before"])
        except Exception as e:
            self.l_why.setText(f"Not started — {e}. None of the instruments started.")
            self.coll = None
            self.refresh_status()
            return
        c = self.coll
        self.hub.emit_log("COLLECT", f"collection '{c.name}' started: {len(c.runs)} instruments linked, "
                                     f"{1 / c.plan.interval_s:.4g} Hz, {len(c.plan.steps)} steps, "
                                     f"{c.plan.loops or '∞'} loops → {c.path}")
        self.refresh_status()

    def stop(self):
        if self._starting is not None:
            self._starting["cancelled"] = True
        if self.coll is not None and self.coll.status == "running":
            self.coll.finish("stopped", "stopped by you")
            self._ended()
        self.refresh_status()

    def new_collection(self):
        if self.running():
            return
        self.coll = None
        self.refresh_status()

    def on_app_close(self):
        self.stop()

    def _tick(self):
        c = self.coll
        if c is None or c.status != "running":
            return
        now = time.time()
        c.tick(now)
        while c.status == "running":                     # a step's settings: one job per setting
            w = c.next_write()
            if w is None:
                break
            role, key, value = w
            if not self.hub.has(role):
                c.write_failed(role, key, RuntimeError("instrument disconnected"))
                break
            self.hub.call(role, lambda dev, k=key, v=value: dev.write_option(k, v, readback=True),
                          lambda rb, r=role, k=key: self.br.written.emit(r, k, rb, True),
                          on_error=lambda e, r=role, k=key: self.br.written.emit(r, k, e, False),
                          log=f"collection step: {key} = {value}")
        for i, r in enumerate(c.runs):
            if c.status != "running":
                break
            if not c.due(i, now):
                continue
            if not self.hub.has(r.cfg.role):
                r.busy = True
                self._failed(i, RuntimeError("instrument disconnected"))
                continue
            r.busy = True
            self.hub.call(r.cfg.role, r.sample, lambda res, i=i: self.br.sampled.emit(i, res),
                          on_error=lambda e, i=i: self.br.failed.emit(i, e))
        if c.status != "running":
            self._ended()

    def _written(self, role, key, r, ok):
        c = self.coll
        if c is None:
            return
        (c.write_done(role, key, r) if ok else c.write_failed(role, key, r))
        if c.status != "running":
            self._ended()

    def _sampled(self, i, res):
        c = self.coll
        if c is None:
            return
        c.taken(i, res)
        if c.status != "running":
            self._ended()

    def _failed(self, i, e):
        c = self.coll
        if c is None:
            return
        c.failed(i, e)
        if c.status != "running":
            self._ended()

    def _ended(self):
        c = self.coll
        if c is None or getattr(c, "_logged", False):
            return
        c._logged = True
        self.hub.emit_log("COLLECT", f"collection '{c.name}' {c.status}" + (f": {c.detail}" if c.detail else "")
                          + f" · {c.rows} rows · {c.path}")
        for role, key, value in c.restore_writes():       # option: the stepped settings back as they were
            if self.hub.has(role):
                self.hub.call(role, lambda dev, k=key, v=value: dev.write_option(k, v, readback=False),
                              log=f"collection: {key} back to {value}")
        self.refresh_status()

    @staticmethod
    def _fmt_val(s: Stepped, v) -> str:
        if isinstance(v, bool):
            return "on" if v else "off"
        if isinstance(v, (int, float)) and s.unit and s.unit not in ("dBm", "dB", "%", "°"):
            return eng(float(v), s.unit, 7)
        if isinstance(v, (int, float)):
            return f"{v:.9g}" + (f" {s.unit}" if s.unit else "")
        return str(v)

    def refresh_status(self):
        c = self.coll
        running = self.running()
        editing = c is None
        self.form.setVisible(editing)
        self.steps_form.setVisible(editing)
        self.l_used.setVisible(not editing)
        self.l_steps_used.setVisible(not editing)
        self.b_add.setEnabled(editing)
        self.b_start.setEnabled(editing)
        self.b_stop.setEnabled(running)
        self.b_new.setVisible(not editing and not running)
        for i, card in enumerate(self.cards):
            card.b_remove.setEnabled(editing and len(self.cards) > 1)
            card.show_state(None if editing or c.status == "ready" else i)
        if self._starting is not None:
            self.pill.set("starting", "warn")
            self.l_status.setText("reading every instrument's settings before the start…")
            return
        if c is None or c.status == "ready":
            self.pill.set("idle", "idle")
            self.bar.setValue(0)
            self.l_status.setText("ready — Start begins every instrument together")
            self.t.setRowCount(0)
            self.l_events.setPlainText("")
            return
        p = c.plan
        what = (f"{len(p.steps)} steps" if p.steps else
                (f"sample period {_hms(p.duration_s)}" if p.duration_s else "until stopped"))
        self.l_used.setText(f"<b>Settings used</b> — {html.escape(c.name or '(no name)')}: {len(c.runs)} instruments "
                            f"linked · {1 / p.interval_s:.4g} Hz (every {eng(p.interval_s, 's', 4)}) · {what} · "
                            f"{p.loops or 'until stopped'} loop(s)"
                            + (f", {p.loop_pause_s:g} s between" if p.loop_pause_s else "")
                            + f"<br>File: {html.escape(c.path)}")
        if p.steps:
            rows = []
            for n, st in enumerate(p.steps, 1):
                vals = ", ".join(f"{html.escape(self._stepped_label(s))} = {html.escape(self._fmt_val(s, st.values.get(s.id)))}"
                                 for s in p.stepped)
                mark = "▶ " if n == c.step and c.status == "running" else ""
                rows.append(f"{mark}step {n}: {vals} · {st.samples} samples")
            self.l_steps_used.setText("<b>Steps used</b> (settle " + f"{p.settle_s:g} s)<br>" + "<br>".join(rows[:40])
                                      + ("<br>…" if len(rows) > 40 else ""))
        else:
            self.l_steps_used.setText("No steps: the settings stay as they are.")
        kind = {"running": "ok", "done": "ok", "stopped": "idle", "error": "bad"}.get(c.status, "idle")
        self.pill.set(c.status if c.status != "running" else f"recording · {len(c.runs)} linked", kind)
        prog = c.progress()
        if prog is None:
            self.bar.setRange(0, 0 if c.status == "running" else 1000)
            self.bar.setValue(1000)
        else:
            self.bar.setRange(0, 1000)
            self.bar.setValue(int(prog * 1000))
        loop_txt = f"loop {c.loop}" + (f" / {p.loops}" if p.loops else "")
        step_txt = f" · step {c.step} / {len(p.steps)}" if p.steps and c.step else ""
        phase = {"applying": "writing settings", "settling": "settling", "sampling": "sampling",
                 "pause": "pause between loops"}.get(c.phase, c.phase)
        self.l_status.setText(f"{c.status}" + (f" · {loop_txt}{step_txt} · {phase}" if c.status == "running" else "")
                              + f" · started {_clock(c.t_start)}" + (f" · finished {_clock(c.t_end)}" if c.t_end else "")
                              + f" · {c.rows:,} rows written" + (f" · {prog * 100:.0f} %" if prog is not None else "")
                              + (f" · {c.detail}" if c.detail else ""))
        self.t.setRowCount(len(c.runs))
        h = 34 + 30 * max(1, len(c.runs))
        self.t.setMinimumHeight(h)
        self.t.setMaximumHeight(h)
        for i, r in enumerate(c.runs):
            rate = c.actual_rate_hz(i)
            state = ("failed" if r.errors_in_row >= c.ERRORS_IN_ROW_STOP else
                     ("read error" if r.errors_in_row else c.status))
            W.set_row(self.t, i, [r.label, f"{r.n:,}", str(r.missed), f"{rate:.3g} Hz" if rate == rate else "—",
                                  f"{r.last_read_s * 1e3:.0f} ms" if r.last_read_s else "—", state])
        text = "\n".join(c.log[-200:])
        if text != self.l_events.toPlainText():
            self.l_events.setPlainText(text)
            sb = self.l_events.verticalScrollBar()
            sb.setValue(sb.maximum())
