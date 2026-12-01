"""Yokogawa AQ6370C optical spectrum analyzer — separate window."""
from __future__ import annotations

import time

import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QSizePolicy, QCheckBox, QHBoxLayout, QVBoxLayout, QWidget

from labtools.core.units import nm_to_thz
from .driver import SENSITIVITIES
from labtools.gui import theme as T
from labtools.datafile import write_csv
from labtools.gui import widgets as W
from labtools.gui.windows.base import InstrumentWindow


class OSAWindow(InstrumentWindow):
    ROLE = "osa"
    TITLE = "Optical spectrum analyzer — Yokogawa AQ6370C"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        k = "ui.osa"
        self.seg_scale = W.Seg(["dBm", "Linear (W)"])
        self.seg_scale.setToolTip("Level scale on the OSA (:DISP:TRAC:Y1:SPAC LOG/LIN)")
        self.seg_scale.changed.connect(self.set_scale)
        self.make_toolbar([("Auto", "primary", self.auto), ("Single sweep + fetch", "", self.sweep),
                           ("Repeat", "", self.repeat),
                           ("Abort", "danger", lambda: self.call(lambda d: d.abort(), log="abort")),
                           ("Fetch trace", "", self.fetch), None, self.seg_scale, None,
                           ("Save trace CSV", "", self.save)])
        body = QHBoxLayout()
        body.setContentsMargins(14, 12, 14, 14)
        body.setSpacing(14)
        self.add_tabs(body)
        self.tabs.insertTab(1, self._analysis_tab(), "Analysis")
        self.lin = False

        left = QVBoxLayout()
        body.addLayout(left, 1)                    # the trace takes the spare width
        self.pill_pk = W.Pill("peak —")
        self.seg_x = W.bind(settings, f"{k}.xaxis", W.Seg(["nm", "THz"]), 0)
        p = W.Panel("Trace A", self.pill_pk)
        p.add_right(self.seg_x)
        self.ck_auto = W.bind(settings, f"{k}.auto_fetch", QCheckBox("Fetch every 3 s (while repeating)"), False)
        p.add_right(self.ck_auto)
        self.plot = W.plot(460, "Power (dBm)", "Wavelength (m)", title="osa_trace")
        self.c_tr = self.plot.plot(pen=W.pen(T.PLOT3, 1.2))
        self.band = pg.LinearRegionItem(values=(1549.9, 1550.1), movable=False, brush=pg.mkBrush(80, 160, 120, 50),
                                        pen=pg.mkPen(T.OK))
        self.band.setVisible(False)
        self.plot.addItem(self.band, ignoreBounds=True)
        self.plot.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)   # fills the window
        p.add(self.plot, 1)
        self.l_info = W.label("", "mono")
        p.add(self.l_info)
        left.addWidget(p, 1)
        self.seg_x.changed.connect(lambda i: self._redraw())

        side = QWidget()
        side.setMaximumWidth(400)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(0, 0, 0, 0)
        sv.setSpacing(12)
        body.addWidget(W.scroll(side), 0)
        p = W.Panel("Sweep settings")
        self.e_c = W.bind(settings, f"{k}.center_nm", W.dspin(1550, 600, 1700, 3, 0.1, "nm"), 1550)
        self.e_s = W.bind(settings, f"{k}.span_nm", W.dspin(20, 0, 1100, 3, 1, "nm"), 20)
        self.e_r = W.bind(settings, f"{k}.res_nm", W.combo([("0.02 nm", 0.02), ("0.05 nm", 0.05), ("0.1 nm", 0.1),
                                                          ("0.2 nm", 0.2), ("0.5 nm", 0.5), ("1 nm", 1.0),
                                                          ("2 nm", 2.0)], 0.02), 0.02)
        self.e_sens = W.bind(settings, f"{k}.sens", W.combo(list(SENSITIVITIES), "MID"), "MID")
        self.e_n = W.bind(settings, f"{k}.points_c", W.combo([(str(n), n) for n in
                                                             (101, 201, 501, 1001, 2001, 5001, 10001, 20001, 50001)],
                                                            2001), 2001)
        p.add(W.grid([W.field("Center", self.e_c), W.field("Span", self.e_s), W.field("Resolution", self.e_r),
                      W.field("Sensitivity", self.e_sens), W.field("Points", self.e_n)], 2))
        p.add(W.hbox(W.button("Apply", "primary", self.apply), W.button("Read", slot=self.read), None))
        p.add(W.label("HIGH2/HIGH3 sweeps can take minutes; the window stays usable while it runs.", "lbl", wrap=True))
        sv.addWidget(p)
        p = W.Panel("Analysis")
        self.e_th = W.bind(settings, f"{k}.thresh_db", W.dspin(3, 0.1, 60, 1, 1, "dB"), 3)
        self.r_pk = W.Readout("Peak", big=True)
        self.r_pkf = W.Readout("Peak frequency")
        self.r_w = W.Readout("Width at −N dB")
        p.add(W.hbox(W.field("N", self.e_th), None))
        p.add(W.grid([self.r_pk, self.r_pkf, self.r_w], 1))
        sv.addWidget(p)
        sv.addStretch(1)

        self.trace = None
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(3000)

    def on_devices_changed(self):
        if self.connected:
            self.read()

    def on_poll(self, d):
        s = d.get("scale")
        if s in ("lin", "log") and (s == "lin") != self.lin:
            self.lin = s == "lin"
            self.seg_scale.blockSignals(True)
            self.seg_scale.set_index(1 if self.lin else 0)
            self.seg_scale.blockSignals(False)
            self._labels()

    def set_scale(self, i):
        lin = i == 1

        def done(_):
            self.lin = lin
            self._labels()
            self.fetch()
        self.call(lambda d: d.set_level_scale("lin" if lin else "log"), done,
                  log=f"level scale {'linear' if lin else 'log (dBm)'}")

    def _labels(self):
        self.plot.set_labels("Power (W)" if self.lin else "Power (dBm)",
                             "Frequency (THz)" if self.seg_x.index() == 1 else "Wavelength (nm)")
        ax = self.plot.getAxis("bottom")
        ax.enableAutoSIPrefix(False)                     # always nm (or THz), never µm

    def read(self):
        def done(s):
            if isinstance(s.get("center_nm"), float): self.e_c.setValue(s["center_nm"])
            if isinstance(s.get("span_nm"), float): self.e_s.setValue(s["span_nm"])
            if isinstance(s.get("resolution_nm"), float): W.set_combo_data(self.e_r, round(s["resolution_nm"], 3))
            if s.get("points"): W.set_combo_data(self.e_n, int(s["points"]))
        self.call(lambda d: d.settings(), done)

    def apply(self):
        c, s, r, sens, n = (self.e_c.value(), self.e_s.value(), self.e_r.currentData(),
                            self.e_sens.currentData(), self.e_n.currentData())
        self.call(lambda d: d.configure(center_nm=c, span_nm=s, resolution_nm=r, sensitivity=sens, points=n),
                  log=f"OSA {c:.3f} nm ± {s/2:g} nm, res {r} nm, {sens}, {n} pts")

    def sweep(self):
        self.l_info.setText("sweeping…")
        self.call(lambda d: d.sweep_and_fetch(), self._show, log="single sweep")

    def auto(self):
        """AUTO measurement: the OSA finds the signal and sets center, span, reference level and resolution;
        the fields are updated from what it chose and the plot is auto-scaled."""
        self.l_info.setText("auto measurement… (the OSA is choosing its settings)")

        def done(r):
            s = r["settings"]
            if isinstance(s.get("center_nm"), float):
                self.e_c.setValue(s["center_nm"])
            if isinstance(s.get("span_nm"), float):
                self.e_s.setValue(s["span_nm"])
            if isinstance(s.get("resolution_nm"), float):
                W.set_combo_data(self.e_r, round(s["resolution_nm"], 3))
            self._show(r["trace"])
            self.plot.enableAutoRange()
        self.call(lambda d: d.auto_measure(), done, log="auto measurement")

    def repeat(self):
        self.call(lambda d: d.repeat_sweep(), log="repeat sweep")

    def fetch(self):
        self.call(lambda d: d.fetch_trace(), self._show)

    def _show(self, r):
        wl, p = np.asarray(r[0]), np.asarray(r[1])
        self.trace = (wl, p)
        self._redraw()
        i = int(np.argmax(p))
        th = self.e_th.value()
        level = p[i] * 10 ** (-th / 10) if self.lin else p[i] - th
        above = wl[p >= level]
        width = above[-1] - above[0] if len(above) > 1 else float("nan")
        from labtools.core.units import eng
        amp = eng(p[i], "W") if self.lin else f"{p[i]:.2f} dBm"
        self.r_pk.set(f"{wl[i]:.4f} nm · {amp}")
        self.r_pkf.set(eng(nm_to_thz(wl[i]) * 1e12, "Hz", 8))
        self.r_w.set(f"{width:.4f} nm" if np.isfinite(width) else "—")
        self.pill_pk.set(f"peak {wl[i]:.3f} nm", "ok")
        self.l_info.setText(f"{len(p)} points · {wl[0]:.3f}–{wl[-1]:.3f} nm")
        self.band.setVisible(len(above) > 1)
        if len(above) > 1:
            self.band.setRegion(tuple(self._x(np.array([above[0], above[-1]]))))

    def _x(self, wl):
        """Plot x in nm (or THz in THz mode); no automatic prefixes."""
        return nm_to_thz(wl) if self.seg_x.index() == 1 else wl

    def _redraw(self):
        if self.trace is None:
            return
        self._labels()
        self.c_tr.setData(self._x(self.trace[0]), self.trace[1])

    def save(self):
        if self.trace is not None:
            self.save_columns("osa_trace", ["wavelength_nm", "power_w" if self.lin else "power_dbm"],
                              [self.trace[0], self.trace[1]])

    def _tick(self):
        if self.connected and self.isVisible() and self.ck_auto.isChecked():
            self.fetch()

    # ---- analysis functions (manual section 7.7) -----------------------------------------------------
    def _analysis_tab(self):
        from PySide6.QtWidgets import QComboBox, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
        from .driver import ANALYSES
        self._QTI = QTableWidgetItem
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 14, 16, 16)
        p = W.Panel("Analysis on the active trace")
        self.c_ana = QComboBox()
        for code, (label, _f, _pc) in ANALYSES.items():
            self.c_ana.addItem(label, code)
        k = "ui.osa.analysis"
        i = self.c_ana.findData(self.settings.get(k, "DFBLd"))
        self.c_ana.setCurrentIndex(max(i, 0))
        self.c_ana.currentIndexChanged.connect(lambda _i: self.settings.set(k, self.c_ana.currentData()))
        self.b_ana = W.button("Run analysis", "primary", self.run_analysis)
        p.add(W.hbox(W.field("Analysis", self.c_ana), self.b_ana,
                     W.button("Save CSV", slot=self.save_analysis), None))
        self.t_ana = QTableWidget(0, 0)
        p.add(self.t_ana)
        self.l_ana = W.label("Runs on the last sweep. Analysis parameters (threshold, K, SMSR mode, WDM settings) "
                             "are on the Setup tab. Wavelengths and widths are shown in nm, levels in dBm/dB.",
                             "hint", wrap=True)
        p.add(self.l_ana)
        v.addWidget(p)
        self._ana = None
        return w

    def run_analysis(self):
        code = self.c_ana.currentData()
        self.b_ana.setEnabled(False)
        self.l_ana.setText("analysing…")
        self.hub.call(self.ROLE, lambda d: d.analyze(code), self._ana_done,
                      on_error=lambda e: self._ana_done(e))

    def _ana_done(self, r):
        self.b_ana.setEnabled(True)
        if isinstance(r, Exception):
            self.l_ana.setText(f"analysis failed: {r}")
            return
        self._ana = r
        rows = r.get("rows") or [r.get("values", [])]
        self.t_ana.setColumnCount(len(r["fields"]))
        self.t_ana.setHorizontalHeaderLabels(r["fields"])
        self.t_ana.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                self.t_ana.setItem(i, j, self._QTI(f"{val:.6g}"))
        self.l_ana.setText(f"{r['label']}: {len(rows)} result row(s)" + ("" if rows and rows[0] else
                                                                           f" · raw reply: {r['raw'][:120]}"))

    def save_analysis(self):
        r = self._ana
        if not r:
            self.l_ana.setText("run an analysis first")
            return
        rows = r.get("rows") or [r.get("values", [])]
        path = self.data_path(f"analysis_{r['category']}")
        write_csv(path, r["fields"], columns=[[row[j] for row in rows] for j in range(len(r["fields"]))],
                  kind=f"AQ6370C · {r['label']}")
        self.l_ana.setText(f"saved {path}")
