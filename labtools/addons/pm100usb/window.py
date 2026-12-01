"""Thorlabs PM100USB window: live power (W and dBm), wavelength, range, zero, trend and CSV recording."""
from __future__ import annotations

import math
import time

import numpy as np
from PySide6.QtWidgets import QCheckBox, QComboBox, QGridLayout, QVBoxLayout, QWidget

from labtools.core.units import eng
from labtools.datafile import write_csv
from labtools.gui import theme as T
from labtools.gui import widgets as W
from labtools.gui.windows.base import InstrumentWindow


# common laser / telecom wavelengths for the wavelength-correction dropdown (nm)
COMMON_WL_NM = (405, 450, 488, 515, 532, 633, 650, 780, 808, 850, 905, 980, 1030, 1064, 1310, 1480, 1490,
                1550, 1577, 1625, 1650)


class PowerMeterWindow(InstrumentWindow):
    ROLE = "powermeter"
    TITLE = "Optical power meter — Thorlabs PM100USB"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        self.hist = W.History(maxlen=20000)
        self.rec = None                                   # [(t, W)] while recording
        body = QWidget()
        bv = QVBoxLayout(body)
        bv.setContentsMargins(16, 14, 16, 16)
        bv.setSpacing(14)
        self.add_tabs(W.scroll(body))
        g = QGridLayout()
        g.setSpacing(14)
        bv.addLayout(g)

        self.pill = W.Pill("—")
        p = W.Panel("Power", self.pill)
        self.r_w = W.Readout("Power", big=True)
        self.r_dbm = W.Readout("Power", big=True)
        self.r_rng = W.Readout("Range")
        p.add(W.hbox(self.r_w, self.r_dbm, self.r_rng, None))
        g.addWidget(p, 0, 0)

        p = W.Panel("Sensor")
        self.e_wl = W.dspin(1550.0, 200, 1800, 1, 1.0, "nm")
        self.ck_auto = QCheckBox("Auto range")
        self.ck_auto.toggled.connect(lambda on: self.call(lambda d: d.set_autorange(on),
                                                          log=f"auto range {'ON' if on else 'OFF'}"))
        self.c_wl = QComboBox()                         # common wavelengths; picking one sets it at once
        self.c_wl.addItem("Common…", None)
        for nm in COMMON_WL_NM:
            self.c_wl.addItem(f"{nm:g} nm", nm)
        self.c_wl.activated.connect(self._pick_wl)
        p.add(W.hbox(W.field("Wavelength correction", self.e_wl), W.field("Common", self.c_wl),
                     W.button("Set", "primary", self.set_wl), self.ck_auto, None))
        self.c_range = QComboBox()
        self.c_range.activated.connect(lambda _i: self.set_range())
        self.l_range = W.label("Range", "lbl")
        p.add(W.hbox(self.l_range, self.c_range, None))
        p.add(W.hbox(W.button("Zero (cover the sensor first)", slot=self.zero), None))
        self.r_head = W.Readout("Head")
        self.l_head = W.label("", "hint", wrap=True)
        p.add(self.r_head)
        p.add(self.l_head)
        self._ranges_for = None
        g.addWidget(p, 0, 1)

        p = W.Panel("Trend")
        self.ck_dbm = W.bind(settings, "ui.powermeter.trend_dbm", QCheckBox("Plot in dBm"), False)
        self.e_win = W.bind(settings, "ui.powermeter.window_min", W.dspin(5, 0.1, 600, 1, 1, "min"), 5)
        self.b_rec = W.button("Start recording", "primary", self.toggle_rec)
        p.add(W.hbox(self.ck_dbm, W.field("Show last", self.e_win),
                     W.button("Clear", slot=self.clear), self.b_rec, None))
        self.plot = W.plot(260, "Power", "minutes", title="power_trend")
        self.curve = self.plot.plot(pen=W.pen(T.PLOT2, 1.4))
        p.add(self.plot)
        self.l_stats = W.label("", "mono")
        p.add(self.l_stats)
        g.addWidget(p, 1, 0, 1, 2)
        bv.addStretch(1)

    # ---- poll ---------------------------------------------------------------------------------------
    def on_poll(self, d):
        pw, wl, auto, rng = d.get("power_w"), d.get("wavelength_nm"), d.get("autorange"), d.get("range_w")
        ok = isinstance(pw, float)
        self.r_w.set(eng(pw, "W", 4) if ok else None)
        self.r_dbm.set(f"{10 * math.log10(pw / 1e-3):.3f} dBm" if ok and pw > 0 else None)
        self.r_rng.set(("auto · " if auto else "") + eng(rng, "W", 3) if isinstance(rng, float) else None)
        self.pill.set("reading" if ok else "no reading", "ok" if ok else "warn")
        if isinstance(wl, float) and not self.e_wl.hasFocus():
            self.e_wl.blockSignals(True)
            self.e_wl.setValue(wl)
            self.e_wl.blockSignals(False)
        if isinstance(auto, bool):
            self.ck_auto.blockSignals(True)
            self.ck_auto.setChecked(auto)
            self.ck_auto.blockSignals(False)
        self._show_head(d.get("sensor") or {}, auto, rng)
        if not ok:
            return
        self.hist.add(p=pw)
        if self.rec is not None:
            self.rec.append((time.time(), pw))
            self.b_rec.setText(f"Stop recording ({len(self.rec)})")
        self._draw()

    def _draw(self):
        t, y = self.hist.series("p")
        if len(t) == 0:
            return
        t, y = np.asarray(t), np.asarray(y)
        keep = t >= t[-1] - self.e_win.value()
        t, y = t[keep], y[keep]
        good = np.isfinite(y) & (y > 0)
        yy = 10 * np.log10(np.where(good, y, np.nan) / 1e-3) if self.ck_dbm.isChecked() else y
        self.curve.setData(t, yy)
        self.plot.setLabel("left", "dBm" if self.ck_dbm.isChecked() else "W")
        if good.any():
            v = y[good]
            self.l_stats.setText(f"mean {eng(v.mean(), 'W', 4)} · std {eng(v.std(), 'W', 2)} "
                                 f"({100 * v.std() / v.mean():.2f} %) · min {eng(v.min(), 'W', 4)} · "
                                 f"max {eng(v.max(), 'W', 4)} · n {v.size}")

    def _show_head(self, sn, auto, rng):
        if sn:
            self.r_head.set(f"{sn.get('name') or '?'} · SN {sn.get('serial') or '?'}")
            lo, hi = sn.get("wl_min"), sn.get("wl_max")
            self.l_head.setText(("Wavelength range " + (f"{lo:g}–{hi:g} nm" if lo and hi else "unknown")) +
                                (f" · calibrated {sn['cal_date']}" if sn.get("cal_date") else ""))
            if lo and hi:
                self.e_wl.setRange(lo, hi)
            key = (sn.get("name"), sn.get("serial"))
            if key != self._ranges_for:                        # a new head: rebuild its range list
                self._ranges_for = key
                self.c_range.clear()
                hi_r, lo_r = sn.get("range_max"), sn.get("range_min")
                r = hi_r
                while r and lo_r and r >= lo_r * 0.999 and self.c_range.count() < 14:
                    self.c_range.addItem(eng(r, "W", 3), r)
                    r /= 10
        manual = auto is False
        self.c_range.setVisible(manual)
        self.l_range.setVisible(manual)
        if manual and isinstance(rng, float) and not self.c_range.hasFocus():
            best = min(range(self.c_range.count()), key=lambda i: abs(math.log10(self.c_range.itemData(i) / rng)),
                       default=-1) if rng > 0 else -1
            if best >= 0:
                self.c_range.blockSignals(True)
                self.c_range.setCurrentIndex(best)
                self.c_range.blockSignals(False)

    def set_range(self):
        r = self.c_range.currentData()
        if r:
            self.call(lambda d: d.set_range_w(r), log=f"range {eng(r, 'W', 3)}")

    # ---- actions ------------------------------------------------------------------------------------
    def _pick_wl(self, i):
        nm = self.c_wl.itemData(i)
        self.c_wl.setCurrentIndex(0)
        if nm is None:
            return
        lo, hi = self.e_wl.minimum(), self.e_wl.maximum()
        if not lo <= nm <= hi:
            self.l_head.setText(f"{nm:g} nm is outside this head's range ({lo:g}–{hi:g} nm)")
            return
        self.e_wl.setValue(float(nm))
        self.set_wl()

    def set_wl(self):
        v = self.e_wl.value()
        self.call(lambda d: d.set_wavelength_nm(v), log=f"wavelength correction {v:g} nm")

    def zero(self):
        self.call(lambda d: d.zero(), lambda ok: self.hub.emit_log("POWERMETER", "zero done" if ok else
                                                                    "zero: no completion reported"), log="zero")

    def clear(self):
        self.hist = W.History(maxlen=20000)
        self.curve.setData([], [])
        self.l_stats.setText("")

    def toggle_rec(self):
        if self.rec is None:
            self.rec = []
            self.b_rec.setText("Stop recording (0)")
            return
        rows, self.rec = self.rec, None
        self.b_rec.setText("Start recording")
        if rows:
            t0 = rows[0][0]
            path = self.data_path("power")
            write_csv(path, ["t_s", "power_w"], columns=[[r[0] - t0 for r in rows], [r[1] for r in rows]],
                      kind=f"{self.TITLE} · power", meta={"start_unix": t0, "wavelength_nm": self.e_wl.value()})
            self.hub.emit_log("POWERMETER", f"saved {len(rows)} readings to {path}")
