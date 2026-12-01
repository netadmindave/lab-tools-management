"""Signal Fire splicer window. Every splicer call runs on the worker thread; results come back by signal.

Implemented (traced in the app): splice records, fiber programs, heater, machine language.
Not implemented on purpose: vendor lock, smart-lock module, firmware, electrode registration (needs the
vendor's electrode QR code), arc calibration (start argument not traced), sensors / cleaver (replies not
traced). The "About" tab lists these.
"""
from __future__ import annotations

import csv
import os
import threading

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtWidgets import (QCheckBox, QComboBox, QGridLayout, QListWidget, QListWidgetItem, QProgressBar,
                               QSpinBox, QTextEdit, QVBoxLayout, QWidget)

from labtools.gui import widgets as W
from labtools.gui.windows.base import InstrumentWindow

from . import protocol as P


class _Bridge(QObject):
    done = Signal(str, object)          # (what, result or Exception)
    progress = Signal(int, int)


class SplicerWindow(InstrumentWindow):
    ROLE = "splicer"
    TITLE = "Fiber splicer — Signal Fire (Bluetooth, local only)"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        self.br = _Bridge()
        self.br.done.connect(self._done)
        self.br.progress.connect(lambda a, b: (self.prog.setMaximum(max(b, 1)), self.prog.setValue(a)))
        self.records = []
        self._stop = threading.Event()
        self._prog = None
        self._heat = None
        self.add_tabs(self._tab_records(), extra=[("Fiber programs", self._tab_programs()),
                                                  ("Heater", self._tab_heater()),
                                                  ("Language", self._tab_language()),
                                                  ("About", self._tab_about())], setup=False)

    # ---- plumbing ------------------------------------------------------------------------------------
    def run(self, what, fn):
        """fn(device) on the worker thread; the result is delivered to _done on the GUI thread."""
        if not self.hub.has(self.ROLE):
            self.status.setText("not connected — press Connect")
            return
        self.status.setText(f"{what}…")
        br = self.br
        self.hub.call(self.ROLE, fn, lambda r: br.done.emit(what, r), on_error=lambda e: br.done.emit(what, e))

    def _done(self, what, r):
        if isinstance(r, Exception):
            self.status.setText(f"{what}: {r}")
            return
        self.status.setText(f"{what}: done")
        getattr(self, "_got_" + what.split()[0], lambda r: None)(r)

    # ---- records -------------------------------------------------------------------------------------
    def _tab_records(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 14, 16, 16)
        p = W.Panel("Splice records")
        self.r_sum = W.Readout("Splices done", big=True)
        self.r_unread = W.Readout("Unread")
        self.r_latest = W.Readout("Latest record no.")
        self.r_machine = W.Readout("Machine no.")
        p.add(W.hbox(self.r_sum, self.r_unread, self.r_latest, self.r_machine, None))
        self.e_count = W.bind(self.settings, "ui.splicer.last_n", QSpinBox(), 50)
        self.e_count.setRange(1, 3499)
        self.ck_img = QCheckBox("Include image data (raw)")
        p.add(W.hbox(W.button("Read summary", slot=self.read_summary), W.field("Newest", self.e_count),
                     W.label("records", "lbl"), self.ck_img,
                     W.button("Download", "primary", self.download), W.button("Stop", slot=self._stop.set), None))
        self.prog = QProgressBar()
        p.add(self.prog)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(self._show_record)
        self.detail = QTextEdit(); self.detail.setReadOnly(True)
        p.add(W.hbox(self.list, self.detail))
        p.add(W.hbox(W.button("Save CSV (+ raw images)", slot=self.save), None))
        p.add(W.label("Images are saved as the splicer sends them. The app decodes them with a native library "
                      "this add-on doesn't have, so they aren't shown here.", "hint", wrap=True))
        self.status = W.label("", "mono")
        v.addWidget(p)
        v.addWidget(self.status)
        return w

    def read_summary(self):
        def work(d):
            r = d.summary()
            r["machine_no"] = d.machine_no
            try:
                r["latest"] = d.latest_record()
            except Exception as e:
                r["latest_error"] = str(e)
            return r
        self.run("summary", work)

    def _got_summary(self, r):
        self.r_sum.set(str(r.get("welds_done", "—")))
        self.r_unread.set(str(r.get("unread", "—")))
        self.r_latest.set(str(r.get("latest", "—")))
        self.r_machine.set(r.get("machine_no") or "—")
        if r.get("latest_error"):
            self.status.setText(r["latest_error"] + " — turn on the raw log (About tab) and send it")

    def download(self):
        n, img = self.e_count.value(), self.ck_img.isChecked()
        self._stop.clear()
        br, stop = self.br, self._stop
        self.run("records", lambda d: d.records_last(n, img, progress=lambda i, m: br.progress.emit(i, m), stop=stop))

    def _got_records(self, res):
        recs = res["records"]
        self.records = recs
        self.list.clear()
        for r in recs:
            text = (f"#{r['number']}  error: {r['error']}" if "error" in r else
                    f"#{r['number']}  unrecognised reply ({r['length']} bytes)" if r.get("unrecognised") else
                    f"#{r['number']}  {r['datetime']}  " + ("failed" if r["result"] == "failed" else
                                                              f"OK  {r['loss_db']:.2f} dB"))
            it = QListWidgetItem(text)
            it.setData(Qt.UserRole, r)
            self.list.addItem(it)
        good = len(recs) - res["unrecognised"] - res["errors"]
        self.status.setText(f"newest {self.e_count.value()} slots from record {res['latest']}: {good} records, "
                            f"{res['empty']} empty, {res['unrecognised']} unrecognised, {res['errors']} errors"
                            + (" — turn on the raw log (About tab) and send it" if res["unrecognised"] or
                               res["errors"] else ""))

    def _show_record(self, it, _prev=None):
        if it is None:
            return
        r = it.data(Qt.UserRole)
        self.detail.setPlainText("\n".join(f"{k}: {len(v)} bytes" if isinstance(v, bytes) else f"{k}: {v}"
                                           for k, v in r.items()))

    def save(self):
        if not self.records:
            self.status.setText("download records first")
            return
        path = self.data_path("splice_records")
        keys = sorted({k for r in self.records for k in r if not isinstance(r.get(k), bytes)})
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
            w.writeheader()
            w.writerows(self.records)
        n = 0
        for r in self.records:
            if r.get("image_raw"):
                with open(os.path.splitext(path)[0] + f"_img{r['number']}.bin", "wb") as fh:
                    fh.write(r["image_raw"])
                n += 1
        self.status.setText(f"saved {path}" + (f" and {n} raw image files" if n else ""))

    # ---- fiber programs ------------------------------------------------------------------------------
    def _tab_programs(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 14, 16, 16)
        p = W.Panel("Fiber program (read, change, write back)")
        self.c_page = QComboBox()
        for i, name in enumerate(P.PROGRAM_NAMES):
            self.c_page.addItem(name, i)
        self.c_page.addItem("Current program", 8)
        p.add(W.hbox(W.field("Program", self.c_page), W.button("Read", slot=self.read_program),
                     W.button("Write changes", "primary", self.write_program), None))
        g = QGridLayout()
        self.f_prog = {}
        for k, (key, label, _i, scale, lo, hi, unit) in enumerate(
                [("discharge_center", "Discharge center", 0, 1, 193, 447, "")] + P.PROGRAM_FIELDS):
            sb = W.dspin(lo, lo, hi, 1 if scale < 1 else 0, scale if scale >= 1 else 0.1, unit)
            self.f_prog[key] = sb
            g.addWidget(W.field(f"{label} ({lo}–{hi}{(' ' + unit) if unit else ''})", sb), k // 3, k % 3)
        p.add(g)
        self.l_modes = W.label("", "mono")
        p.add(self.l_modes)
        p.add(W.label("Only the fields shown are changed; every other byte is written back as the splicer sent "
                      "it. Ranges are the app's own limits.", "hint", wrap=True))
        v.addWidget(p)
        v.addStretch(1)
        return w

    def read_program(self):
        page = self.c_page.currentData()
        self.run("program", lambda d: d.program(page))

    def _got_program(self, r):
        self._prog = r
        for key, sb in self.f_prog.items():
            sb.setValue(r[key])
        self.l_modes.setText(f"Endface quality: {P.ENDFACE.get(r['mode_a'], '?')} ({r['mode_a']})  ·  Align mode: "
                             f"{P.ALIGN.get(r['mode_b'], '?')} ({r['mode_b']})  — shown as the app's screen orders "
                             "them; not changed by Write")

    def write_program(self):
        if self._prog is None:
            self.status.setText("read the program first")
            return
        changes = {k: sb.value() for k, sb in self.f_prog.items() if sb.value() != self._prog[k]}
        if not changes:
            self.status.setText("nothing changed")
            return
        page = self._prog["program"] if self.c_page.currentData() == 8 else self.c_page.currentData()
        self.run("program written", lambda d: d.write_program(page, changes))

    # ---- heater --------------------------------------------------------------------------------------
    def _tab_heater(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 14, 16, 16)
        p = W.Panel("Heater")
        self.c_sleeve = QComboBox()
        for i, s in enumerate(P.SLEEVES):
            self.c_sleeve.addItem(s, i)
        self.ck_heat = QCheckBox("Pre-heat mode")
        self.e_times = []
        boxes = []
        for s in P.SLEEVES:
            sb = QSpinBox(); sb.setRange(0, 255)
            self.e_times.append(sb)
            boxes.append(W.field(f"{s} time", sb))
        p.add(W.hbox(W.field("Selected sleeve", self.c_sleeve), self.ck_heat, None))
        p.add(W.grid(boxes, 5))
        p.add(W.hbox(W.button("Read", slot=lambda: self.run("heater", lambda d: d.heater())),
                     W.button("Write changes", "primary", self.write_heater), None))
        v.addWidget(p)
        v.addStretch(1)
        return w

    def _got_heater(self, r):
        self._heat = r
        self.c_sleeve.setCurrentIndex(r["selected"])
        self.ck_heat.setChecked(r["switch_on"])
        for sb, t in zip(self.e_times, r["times"]):
            sb.setValue(t)

    def write_heater(self):
        if self._heat is None:
            self.status.setText("read the heater first")
            return
        sel, times, on = self.c_sleeve.currentData(), [sb.value() for sb in self.e_times], self.ck_heat.isChecked()
        self.run("heater", lambda d: d.write_heater(selected=sel, times=times, switch_on=on))

    # ---- language ------------------------------------------------------------------------------------
    def _tab_language(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 14, 16, 16)
        p = W.Panel("Machine language")
        self.e_lang = QSpinBox(); self.e_lang.setRange(0, 31)
        self.r_lang = W.Readout("Current code")
        p.add(W.hbox(self.r_lang, W.button("Read", slot=lambda: self.run("language", lambda d: d.language())),
                     W.field("New code", self.e_lang), W.button("Set", "primary", self.set_language), None))
        p.add(W.label("The splicer's language list depends on the model, so it is shown as a number "
                      "(the app's list position). Read it first; the splicer shows the result on its screen.",
                      "hint", wrap=True))
        v.addWidget(p)
        v.addStretch(1)
        return w

    def _got_language(self, r):
        self.r_lang.set(str(r["code"]))
        self.e_lang.setValue(r["code"])

    def set_language(self):
        c = self.e_lang.value()
        self.run("language", lambda d: d.set_language(c))

    # ---- about ---------------------------------------------------------------------------------------
    def _tab_about(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 14, 16, 16)
        t = QTextEdit(); t.setReadOnly(True)
        lines = ["Commands this add-on can send (everything else is refused by the protocol layer):"]
        lines += [f"  0x{c:02X}  {what}" for c, (what, _src) in sorted(P.ALLOWED.items())]
        lines += ["", "Blocked on purpose:"] + [f"  0x{c:02X}  {why}" for c, why in sorted(P.BLOCKED.items())]
        lines += ["", "Not implemented (not traced well enough to send safely):",
                  "  arc calibration, electrode registration (vendor QR code), sensors, cleaver, alignment camera,",
                  "  splice image decoding (native library in the app).",
                  "", "No network code: the splicer is reached over Bluetooth only."]
        t.setPlainText("\n".join(lines))
        v.addWidget(t)
        self.ck_raw = QCheckBox("Raw log: write every byte sent and received to the log (for diagnosis)")
        self.ck_raw.toggled.connect(self._raw_toggled)
        self.t_raw = QTextEdit(); self.t_raw.setReadOnly(True)
        v.addWidget(self.ck_raw)
        v.addLayout(W.hbox(W.button("Show the last exchanges", slot=self.show_raw), None))
        v.addWidget(self.t_raw)
        return w

    def _raw_toggled(self, on):
        hub = self.hub

        def set_cb(d):
            d.raw_cb = (lambda line: hub.emit_log("SPLICER", "raw " + line)) if on else None
        self.run("raw log", set_cb)

    def show_raw(self):
        self.run("raw dump", lambda d: list(d.raw))

    def _got_raw(self, lines):
        if isinstance(lines, list):
            self.t_raw.setPlainText("\n".join(lines[-200:]))
