"""HP 8563E spectrum analyzer — separate window."""
from __future__ import annotations

import threading

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtWidgets import QSizePolicy, QCheckBox, QHBoxLayout, QVBoxLayout, QWidget

from labtools.gui import theme as T
from labtools.gui import widgets as W
from labtools.gui.windows.base import InstrumentWindow


class _Bridge(QObject):
    progress = Signal(int, int)


class SAWindow(InstrumentWindow):
    ROLE = "sa"
    TITLE = "Spectrum analyzer — HP 8563E"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        k = "ui.sa"
        self.seg_scale = W.Seg(["dBm", "Linear (W)"])
        self.seg_scale.setToolTip("Instrument scale: LG 10 dB/div in dBm, or LN in watts (set on the analyzer)")
        self.seg_scale.changed.connect(self.set_scale)
        self.ck_ref = QCheckBox("External 10 MHz reference")
        self.ck_ref.setToolTip("FREF EXT/INT — rear J9 10 MHz REF IN")
        self.ck_ref.clicked.connect(self.set_ref)
        self.seg_mode = W.Seg(["Single", "Continuous"], int(settings.get(f"{k}.mode", 0) or 0))
        self.seg_mode.setToolTip("Single: the analyzer sweeps once per Sweep (SNGLS + TS). Continuous: it free-runs "
                                 "(CONTS) and the app reads the trace at the refresh interval.")
        self.seg_mode.changed.connect(self.set_mode)
        self.ck_peak = W.bind(settings, f"{k}.peak_each", QCheckBox("Peak search after each update"), True)
        self.make_toolbar([self.seg_mode, ("Sweep / update", "primary", self.sweep), self.ck_peak,
                           ("Next peak", "", self.next_peak), None,
                           self.seg_scale, self.ck_ref, None,
                           ("Save trace CSV", "", self.save), ("Preset (IP)", "danger", self.preset)])
        body = QHBoxLayout()
        body.setContentsMargins(14, 12, 14, 14)
        body.setSpacing(14)
        self.add_tabs(body)
        self.unit = "dBm"

        left = QVBoxLayout()
        left.setSpacing(12)
        body.addLayout(left, 1)                    # the trace takes all spare width
        self.pill_mk = W.Pill("marker —")
        p = W.Panel("Trace A", self.pill_mk)
        self.ck_auto = W.bind(settings, f"{k}.auto", QCheckBox("Update every"), False)
        self.e_every = W.bind(settings, f"{k}.every_s", W.dspin(2, 0.5, 600, 1, 0.5, "s"), 2)
        p.add_right(self.ck_auto)
        p.add_right(self.e_every)
        self.plot = W.plot(220, "Amplitude (dBm)", "Frequency (Hz)", title="sa_trace")
        self.plot.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)      # fills the window
        self.c_tr = self.plot.plot(pen=W.pen(T.PLOT1, 1.2))
        self.mk = pg.ScatterPlotItem(size=10, brush=pg.mkBrush(T.WARN), pen=pg.mkPen(None))
        self.plot.addItem(self.mk)
        p.add(self.plot, 1)
        self.l_info = W.label("", "mono")
        p.add(self.l_info)
        left.addWidget(p, 1)

        st_tab = QWidget()
        stv = QVBoxLayout(st_tab)
        stv.setContentsMargins(14, 12, 14, 14)
        p = W.Panel("Stitched sweep (601 points per sub-span)")
        self.e_st_a = W.bind(settings, f"{k}.st_start", W.EngEdit(1e6, "Hz"), 1e6)
        self.e_st_b = W.bind(settings, f"{k}.st_stop", W.EngEdit(200e6, "Hz"), 200e6)
        self.e_st_r = W.bind(settings, f"{k}.st_res", W.EngEdit(50e3, "Hz"), 50e3)
        from .driver import _RBW, _hz_choices as _hc
        self.e_st_rbw = W.bind(settings, f"{k}.st_rbw_c", W.combo(_hc(_RBW)[1:]), 30e3)
        p.add(W.grid([W.field("Start", self.e_st_a), W.field("Stop", self.e_st_b),
                      W.field("Point spacing", self.e_st_r), W.field("RBW", self.e_st_rbw)], 4))
        self.prog = W.label("", "mono")
        self.b_st = W.button("Run stitched sweep", "primary", self.stitched)
        p.add(W.hbox(self.b_st, W.button("Stop", slot=self.stop_stitched), self.prog, None))
        self.st_plot = W.plot(220, "Amplitude (dBm)", "Frequency (Hz)", title="sa_stitched")
        self.st_plot.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.c_st = self.st_plot.plot(pen=W.pen(T.PLOT2, 1.2))
        p.add(self.st_plot, 1)
        stv.addWidget(p, 1)
        self.tabs.insertTab(1, st_tab, "Stitched sweep")

        side = QWidget()
        side.setMaximumWidth(400)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(0, 0, 0, 0)
        sv.setSpacing(12)
        body.addWidget(W.scroll(side), 0)
        p = W.Panel("Frequency & amplitude")
        self.e_cf = W.bind(settings, f"{k}.cf", W.EngEdit(50e6, "Hz"), 50e6)
        self.e_sp = W.bind(settings, f"{k}.sp", W.EngEdit(20e6, "Hz"), 20e6)
        self.e_rl = W.bind(settings, f"{k}.rl", W.dspin(0, -120, 30, 1, 1, "dBm"), 0)
        from .driver import _RBW, _VBW, _hz_choices
        self.e_rbw = W.bind(settings, f"{k}.rbw_c", W.combo(_hz_choices(_RBW)), 100e3)
        self.e_vbw = W.bind(settings, f"{k}.vbw_c", W.combo(_hz_choices(_VBW)), 100e3)
        self.c_det = W.bind(settings, f"{k}.det", W.combo([("positive peak", "POS"), ("negative peak", "NEG"),
                                                          ("sample", "SMP"), ("normal", "NRM")]), "POS")
        p.add(W.grid([W.field("Center", self.e_cf), W.field("Span", self.e_sp), W.field("Ref level", self.e_rl),
                      W.field("RBW", self.e_rbw), W.field("VBW", self.e_vbw), W.field("Detector", self.c_det)], 2))
        p.add(W.hbox(W.button("Apply", "primary", self.apply), W.button("Read", slot=self.read), None))
        sv.addWidget(p)
        p = W.Panel("10 MHz frequency reference (rear J9)")
        self.ck_fref_keep = W.bind(settings, f"{k}.fref_keep", QCheckBox("Re-apply after a preset (IP resets it to internal)"),
                                   True)
        p.add(W.label("Switch it with \"External 10 MHz reference\" in the toolbar.", "lbl"))
        p.add(self.ck_fref_keep)
        self.ck_fref_keep.toggled.connect(lambda on: self.call(lambda d: setattr(d, "fref_keep", on)))
        p.add(W.label("Connect a 10 MHz, 0 dBm (−2 to +10 dBm) reference to J9 first; with EXT selected and no "
                      "reference present the analyzer shows hardware errors. An X on the left of its screen means "
                      "external.", "hint", wrap=True))
        sv.addWidget(p)
        p = W.Panel("Averaging")
        self.ck_avg = W.bind(settings, f"{k}.avg_on", QCheckBox("Video averaging"), False)
        self.e_avg = W.bind(settings, f"{k}.avg_n", W.ispin(10, 1, 999), 10)
        p.add(W.hbox(self.ck_avg, W.field("Count", self.e_avg), W.button("Set", slot=self.set_avg), None))
        sv.addWidget(p)
        p = W.Panel("Marker")
        self.e_mkf = W.EngEdit(50e6, "Hz")
        self.r_mka = W.Readout("Amplitude at marker", big=True, unit="dBm")
        p.add(W.hbox(W.field("Frequency", self.e_mkf), W.button("Marker to", slot=self.marker_at), None))
        p.add(self.r_mka)
        sv.addWidget(p)
        sv.addStretch(1)

        self.trace = None
        self._stop = threading.Event()
        self.br = _Bridge()
        self.br.progress.connect(lambda i, n: self.prog.setText(f"sub-span {i} / {n}"))
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(500)
        self._next = 0.0

    # ---------------------------------------------------------------------------------------------
    def on_devices_changed(self):
        if self.connected:
            self.read()

    def on_poll(self, d):
        for w, key, conv in ((self.ck_ref, "ext_ref", bool), (self.seg_scale, "scale", None)):
            v = d.get(key)
            if v is None:
                continue
            w.blockSignals(True)
            if w is self.ck_ref:
                w.setChecked(bool(v))
            else:
                w.set_index(1 if v == "lin" else 0)
            w.blockSignals(False)

    def set_scale(self, i):
        lin = i == 1

        def work(d):
            d.set_scale("lin" if lin else "log")
            return d.amplitude_unit()
        self.call(work, self._unit_changed, log=f"scale {'linear (W)' if lin else 'log (dBm)'}")

    def _unit_changed(self, unit):
        self.unit = unit
        self.plot.set_labels("Power (W)" if unit == "W" else ("Voltage (V)" if unit == "V" else f"Amplitude ({unit})"),
                             "Frequency (Hz)")
        self.r_mka.unit = unit
        self.sweep()

    def set_ref(self, on):
        refs = dict(self.settings.get("refs.external", {}) or {})
        refs["sa"] = bool(on)                           # remembered: re-applied when the analyzer connects
        self.settings.set("refs.external", refs)
        self.call(lambda d: d.write_option("ext_ref", bool(on)),
                  lambda v: self.ck_ref.setChecked(bool(v)), log=f"10 MHz reference {'EXT' if on else 'INT'}")

    def read(self):
        def done(s):
            for e, key in ((self.e_cf, "center_hz"), (self.e_sp, "span_hz")):
                if isinstance(s.get(key), float):
                    e.setValue(s[key])
            for c, key in ((self.e_rbw, "rbw_hz"), (self.e_vbw, "vbw_hz")):
                if isinstance(s.get(key), float):
                    W.set_combo_data(c, s[key])
            if isinstance(s.get("ref_dbm"), float):
                self.e_rl.setValue(s["ref_dbm"])
        self.call(lambda d: d.settings(), done)

    def apply(self):
        cf, sp, rl, rb, vb, det = (self.e_cf.value(), self.e_sp.value(), self.e_rl.value(), self.e_rbw.currentData(),
                                   self.e_vbw.currentData(), self.c_det.currentData())

        def work(d):
            d.configure(center_hz=cf, span_hz=sp, ref_dbm=rl)
            d.write_option("rbw_hz", rb, readback=False)
            d.write_option("vbw_hz", vb, readback=False)
            d.set_detector(det)
            return d.settings()
        self.call(work, lambda s: self.hub.emit_log("SA", f"set {s}"))

    def set_avg(self):
        on, n = self.ck_avg.isChecked(), self.e_avg.value()
        self.call(lambda d: d.set_averaging(n, on), log=f"averaging {'on' if on else 'off'} {n}")

    def set_mode(self, i):
        self.settings.set("ui.sa.mode", i)
        if i == 1:
            self.call(lambda d: d.continuous(), log="continuous sweep (CONTS)")
        else:
            self.call(lambda d: d.w("SNGLS"), log="single sweep mode (SNGLS)")

    def sweep(self):
        """Single: take one sweep and read it. Continuous: the analyzer is free-running, just read the trace."""
        peak = self.ck_peak.isChecked()
        single = self.seg_mode.index() == 0

        def work(d):
            f, p = d.sweep_and_fetch() if single else d.fetch_trace()
            mk = d.peak_search() if peak else None
            return f, p, mk
        self.call(work, self._show_update)

    def _show_update(self, r):
        f, p, mk = r
        self._show((f, p))
        if mk is not None:
            self._marker(mk)

    def _show(self, r):
        f, p = r
        self.trace = (np.asarray(f), np.asarray(p))
        self.c_tr.setData(self.trace[0], self.trace[1])
        i = int(np.argmax(p))
        from labtools.core.units import eng
        top = eng(p[i], self.unit) if self.unit in ("W", "V") else f"{p[i]:.2f} {self.unit}"
        self.l_info.setText(f"{len(p)} points · {eng(f[0], 'Hz', 7)} – {eng(f[-1], 'Hz', 7)} · max {top} "
                            f"at {eng(f[i], 'Hz', 9)}")

    def peak(self):
        self.call(lambda d: d.peak_search(), self._marker)

    def next_peak(self):
        self.call(lambda d: d.next_peak(), self._marker)

    def _marker(self, r):
        f, a = r
        if f is None or a is None:
            return
        from labtools.core.units import eng
        self.mk.setData([f], [a])
        amp = eng(a, self.unit) if self.unit in ("W", "V") else f"{a:.2f} {self.unit}"
        self.pill_mk.set(f"marker {eng(f, 'Hz', 9)} · {amp}", "ok")
        self.e_mkf.setValue(f)
        if self.unit in ("W", "V"):
            self.r_mka.set_si(a, self.unit)
        else:
            self.r_mka.set(a, "{:.2f}")

    def marker_at(self):
        f = self.e_mkf.value()
        self.call(lambda d: (f, d.marker_at(f)), self._marker)

    def save(self):
        if self.trace is None:
            return
        unit = {"dBm": "dbm", "W": "w", "V": "v"}.get(self.unit, self.unit.lower())
        self.save_columns("sa_trace", ["frequency_hz", f"amplitude_{unit}"], [self.trace[0], self.trace[1]])

    def preset(self):
        if W.confirm(self, "Preset", "Instrument preset (IP) resets every analyzer setting. Continue?", "Preset", True):
            self.call(lambda d: d.reset(), lambda r: (self.read(), self.options_panel.read_all()), log="preset")

    def stitched(self):
        a, b, res, rbw = self.e_st_a.value(), self.e_st_b.value(), self.e_st_r.value(), self.e_st_rbw.currentData()
        self._stop.clear()
        self.b_st.setEnabled(False)

        def work(d):
            return d.stitched_sweep(a, b, resolution_hz=res, rbw_hz=rbw, stop_event=self._stop,
                                    progress=lambda i, n: self.br.progress.emit(i, n))

        def done(r):
            self.b_st.setEnabled(True)
            self.c_st.setData(np.asarray(r["frequency_hz"]), np.asarray(r["amplitude_dbm"]))
            self.prog.setText(f"done · {len(r['frequency_hz'])} points")
        self.call(work, done, log="stitched sweep")

    def stop_stitched(self):
        self._stop.set()

    def _tick(self):
        import time
        if self.connected and self.isVisible() and self.ck_auto.isChecked() and time.time() >= self._next:
            self._next = time.time() + self.e_every.value()
            self.sweep()
