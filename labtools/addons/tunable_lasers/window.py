"""Tunable laser windows: wavelength / frequency, power, output. One per laser (HP 8168D/E, SWS17101).

The entry fields show what the laser reports; they stop following it while you type (and 20 s after an
edit), so a poll never overwrites a value you are about to Set.
"""
from __future__ import annotations

import threading
import time

import numpy as np
from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QCheckBox, QGridLayout, QProgressBar, QSpinBox, QVBoxLayout, QWidget

from labtools.core.units import dbm_to_w, eng, nm_to_thz, thz_to_nm, w_to_dbm
from labtools.datafile import write_csv
from labtools.gui import theme as T
from labtools.gui import widgets as W
from labtools.gui.options_panel import OptionsPanel
from labtools.gui.windows.base import InstrumentWindow


class _Bridge(QObject):
    point = Signal(object)
    done = Signal(object)

HOLD_S = 20.0


class _LaserWindow(InstrumentWindow):
    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        self._edit_t = 0.0
        body = QWidget()
        bv = QVBoxLayout(body)
        bv.setContentsMargins(16, 14, 16, 16)
        bv.setSpacing(14)
        self.br = _Bridge()
        self.br.point.connect(self._sweep_point)
        self.br.done.connect(self._sweep_done)
        self._stop = threading.Event()
        self.sweep_rows = []
        self.add_tabs(W.scroll(body))
        g = QGridLayout()
        g.setSpacing(14)
        bv.addLayout(g)

        self.pill_out = W.Pill("—")
        p = W.Panel("Output", self.pill_out)
        self.r_wl = W.Readout("Wavelength", big=True)
        self.r_nu = W.Readout("Frequency", big=True)
        self.r_p = W.Readout("Power", big=True)
        p.add(W.hbox(self.r_wl, self.r_nu, self.r_p, None))
        p.add(W.hbox(W.button("Output ON", "ok", lambda: self.call(lambda d: d.output_on(confirm=False),
                                                                    log="output ON")),
                     W.button("Output OFF", "danger", lambda: self.call(lambda d: d.output_off(), log="output OFF")),
                     None))
        g.addWidget(p, 0, 0)

        p = W.Panel("Set")
        self.e_wl = W.dspin(1550.0, 1400, 1700, 4, 0.01, "nm")
        self.e_nu = W.dspin(nm_to_thz(1550.0), 170, 215, 6, 0.001, "THz")
        self.e_dbm = W.dspin(0.0, -60, 13, 2, 0.1, "dBm")
        self.e_w = W.EngEdit(1e-3, "W")
        for w in (self.e_wl, self.e_nu, self.e_dbm):
            w.valueChanged.connect(lambda *_a, w=w: self._touched(w))
        self.e_w.textEdited.connect(lambda *_a: self._touched(self.e_w))
        self.e_wl.valueChanged.connect(lambda v: self._sync(self.e_nu, nm_to_thz(v)) if self.e_wl.hasFocus() else None)
        self.e_nu.valueChanged.connect(lambda v: self._sync(self.e_wl, thz_to_nm(v)) if self.e_nu.hasFocus() else None)
        self.e_dbm.valueChanged.connect(lambda v: self.e_w.setValue(dbm_to_w(v)) if self.e_dbm.hasFocus() else None)
        self.e_w.editingFinished.connect(lambda: self._sync(self.e_dbm, round(w_to_dbm(max(self.e_w.value(), 1e-12)), 2)))
        p.add(W.hbox(W.field("Wavelength", self.e_wl), W.field("or frequency", self.e_nu),
                     W.button("Set wavelength", "primary", self.set_wl), None))
        p.add(W.hbox(W.field("Power", self.e_dbm), W.field("or", self.e_w),
                     W.button("Set power", "primary", self.set_pw), None))
        self.l_grid = W.label("", "hint")
        p.add(self.l_grid)
        g.addWidget(p, 1, 0)
        if self.EXTRA_KEYS:
            g.addWidget(OptionsPanel(hub, self.ROLE, columns=2, keys=self.EXTRA_KEYS, intro=self.EXTRA_INTRO), 2, 0)
        extra = self._extra_panel()
        if extra is not None:
            g.addWidget(extra, 3, 0)
        bv.addStretch(1)
        self.tabs.insertTab(1, self._sweep_tab(), "Wavelength sweep")

    # ---- fields follow the laser unless you are editing ---------------------------------------------
    def _touched(self, w):
        if w.hasFocus():
            self._edit_t = time.time()

    def _free(self) -> bool:
        fields = (self.e_wl, self.e_nu, self.e_dbm, self.e_w)
        return not any(w.hasFocus() for w in fields) and time.time() - self._edit_t > HOLD_S

    @staticmethod
    def _sync(w, v):
        w.blockSignals(True)
        w.setValue(v)
        w.blockSignals(False)

    def on_poll(self, d):
        wl, pw, on = d.get("wavelength_nm"), d.get("power_w"), d.get("output_on")
        self.r_wl.set(f"{wl:.4f} nm" if isinstance(wl, float) else None)
        self.r_nu.set(f"{nm_to_thz(wl):.6f} THz" if isinstance(wl, float) and wl > 0 else None)
        self.r_p.set(f"{eng(pw, 'W', 4)} · {w_to_dbm(pw):.2f} dBm" if isinstance(pw, float) and pw > 0 else None)
        self.pill_out.set("output ON" if on else ("output off" if on is not None else "—"), "ok" if on else "idle")
        grid = d.get("grid_nm")
        if isinstance(grid, float):
            self.l_grid.setText(f"Wavelength step {grid * 1e3:g} pm (≈ {grid * 1e-9 * 299792458 / (1550e-9) ** 2 / 1e6:.0f} MHz)")
        if self._free():
            if isinstance(wl, float) and wl > 0:
                self._sync(self.e_wl, wl)
                self._sync(self.e_nu, nm_to_thz(wl))
            if isinstance(pw, float) and pw > 0:
                self._sync(self.e_dbm, round(w_to_dbm(pw), 2))
                self.e_w.setValue(pw)

    def set_wl(self):
        self._edit_t = 0.0
        v = self.e_wl.value()
        self.call(lambda d: d.set_wavelength_nm(v), log=f"wavelength {v:.4f} nm")

    # ---- model-specific extras (overridden below) -----------------------------------------------------
    EXTRA_KEYS = ()
    EXTRA_INTRO = ""

    def _extra_panel(self):
        return None

    # ---- wavelength sweep ----------------------------------------------------------------------------
    def _sweep_tab(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(16, 14, 16, 16)
        p = W.Panel("Stepped wavelength sweep")
        k = f"ui.{self.ROLE}.sweep"
        self.s_start = W.bind(self.settings, f"{k}.start", W.dspin(1545.0, 1400, 1700, 3, 0.1, "nm"), 1545.0)
        self.s_stop = W.bind(self.settings, f"{k}.stop", W.dspin(1555.0, 1400, 1700, 3, 0.1, "nm"), 1555.0)
        self.s_step = W.bind(self.settings, f"{k}.step", W.dspin(0.5, 0.001, 100, 3, 0.1, "nm"), 0.5)
        self.s_dwell = W.bind(self.settings, f"{k}.dwell", W.dspin(0.5, 0.0, 600, 2, 0.1, "s"), 0.5)
        self.s_pm = W.bind(self.settings, f"{k}.pm", QCheckBox("Record the power meter (PM100USB) at each point"), True)
        self.s_on = W.bind(self.settings, f"{k}.output_on", QCheckBox("Turn the output on for the sweep"), False)
        p.add(W.grid([W.field("Start", self.s_start), W.field("Stop", self.s_stop), W.field("Step", self.s_step),
                      W.field("Dwell at each point", self.s_dwell)], 4))
        p.add(W.hbox(self.s_pm, self.s_on, None))
        self.b_sweep = W.button("Start sweep", "primary", self.start_sweep)
        p.add(W.hbox(self.b_sweep, W.button("Stop", slot=self._stop.set),
                     W.button("Save CSV", slot=self.save_sweep), None))
        self.s_prog = QProgressBar()
        p.add(self.s_prog)
        self.s_plot = W.plot(260, "Power (W)", "Wavelength (nm)", title="laser_sweep")
        self.s_curve = self.s_plot.plot(pen=W.pen(T.PLOT2, 1.4), symbol="o", symbolSize=4)
        p.add(self.s_plot)
        self.s_status = W.label("The step is rounded to the laser's own grid; the read-back wavelength is recorded.",
                                "hint", wrap=True)
        p.add(self.s_status)
        v.addWidget(p)
        return w

    def start_sweep(self):
        if not self.hub.has(self.ROLE):
            self.s_status.setText("connect the laser first")
            return
        a, b, st = self.s_start.value(), self.s_stop.value(), self.s_step.value()
        pts = np.arange(a, b + st / 2, st) if b >= a else np.arange(a, b - st / 2, -st)
        dwell, use_pm, turn_on = self.s_dwell.value(), self.s_pm.isChecked(), self.s_on.isChecked()
        pm = self.hub.device("powermeter") if (use_pm and self.hub.has("powermeter")) else None
        self.sweep_rows = []
        self.s_curve.setData([], [])
        self.s_prog.setMaximum(len(pts))
        self.s_prog.setValue(0)
        self._stop.clear()
        self.b_sweep.setEnabled(False)
        self.s_status.setText(f"sweeping {len(pts)} points" + (" with the power meter" if pm else ""))
        br, stop = self.br, self._stop

        def run(d):
            if turn_on:
                d.output_on(confirm=False)
            for i, wl in enumerate(pts):
                if stop.is_set():
                    break
                d.set_wavelength_nm(float(wl))
                time.sleep(dwell)
                got = d.get_wavelength_nm()
                pw = pm.read_power_w() if pm is not None else None
                br.point.emit((i + 1, float(wl), got, pw, time.time()))
            return "stopped" if stop.is_set() else "done"
        self.hub.call(self.ROLE, run, lambda r: br.done.emit(r), on_error=lambda e: br.done.emit(e))

    def _sweep_point(self, row):
        self.sweep_rows.append(row)
        self.s_prog.setValue(row[0])
        xs = [r[2] if r[2] is not None else r[1] for r in self.sweep_rows if r[3] is not None]
        ys = [r[3] for r in self.sweep_rows if r[3] is not None]
        if ys:
            self.s_curve.setData(xs, ys)

    def _sweep_done(self, r):
        self.b_sweep.setEnabled(True)
        self.s_status.setText(f"sweep {r}" if not isinstance(r, Exception) else f"sweep failed: {r}")

    def save_sweep(self):
        if not self.sweep_rows:
            self.s_status.setText("nothing to save yet")
            return
        rows = self.sweep_rows
        path = self.data_path("wavelength_sweep")
        write_csv(path, ["set_nm", "read_nm", "power_w", "t_s"],
                  columns=[[r[1] for r in rows], [r[2] for r in rows], [r[3] for r in rows],
                           [r[4] - rows[0][4] for r in rows]],
                  kind=f"{self.TITLE} · wavelength sweep")
        self.s_status.setText(f"saved {path}")

    def set_pw(self):
        self._edit_t = 0.0
        v = self.e_dbm.value()
        self.call(lambda d: d.set_power_dbm(v), log=f"power {v:.2f} dBm")


class HP8168Window(_LaserWindow):
    ROLE = "laser_hp"
    TITLE = "Tunable laser — HP 8168D/E"
    EXTRA_KEYS = ["am_state", "am_source", "am_freq_hz", "modout", "wl_ref_nm", "rel_freq_hz",
                  "att_mode", "att_db", "att_dark"]
    EXTRA_INTRO = ("Modulation, reference and attenuator. The attenuator settings need option 003; your *OPT? "
                   "doesn't list it, so expect those to stay empty. Coherence control has no GPIB command on "
                   "this unit (front panel only).")

    def _extra_panel(self):
        p = W.Panel("Saved settings (instrument memory)")
        self.slot = QSpinBox()
        self.slot.setRange(1, 5)
        p.add(W.hbox(W.field("Slot", self.slot),
                     W.button("Save current settings", slot=lambda: self.call(
                         lambda d: d.save_setting(self.slot.value()), log=f"saved to slot {self.slot.value()}")),
                     W.button("Recall", slot=lambda: self.call(
                         lambda d: d.recall_setting(self.slot.value()), log=f"recalled slot {self.slot.value()}")),
                     W.button("Recall defaults", slot=lambda: self.call(lambda d: d.recall_setting(0),
                                                                         log="recalled defaults")), None))
        return p


class SWSWindow(_LaserWindow):
    ROLE = "laser_sws"
    TITLE = "Tunable laser — JDSU SWS17101"
    EXTRA_KEYS = ["speed", "power_unit", "coherence"]
    EXTRA_INTRO = ("Tuning speed, power unit and coherence control (write-only on firmware V4.02, so it can't be "
                   "read back). Commands are the ones your notebook confirmed; the laser's manual isn't available.")
