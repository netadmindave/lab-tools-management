"""NKT SuperK COMPACT — separate window. Sliders send on release, then read back."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QCheckBox, QGridLayout, QHBoxLayout, QLabel, QSlider, QVBoxLayout, QWidget

from .driver import FREQ_MAX_HZ
from labtools.gui import theme as T
from labtools.gui import widgets as W
from labtools.gui.windows.base import InstrumentWindow


class SuperKWindow(InstrumentWindow):
    ROLE = "superk"
    TITLE = "Supercontinuum — NKT SuperK COMPACT"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        body = QWidget()
        bv = QVBoxLayout(body)
        bv.setContentsMargins(16, 14, 16, 16)
        bv.setSpacing(14)
        self.add_tabs(W.scroll(body))
        g = QGridLayout()
        g.setSpacing(14)
        bv.addLayout(g)

        self.pill_em = W.Pill("—")
        p = W.Panel("Emission · reg 0x30", self.pill_em)
        self.r_em = W.Readout("Emission", big=True)
        self.r_il = W.Readout("Interlock · reg 0x32", big=True)
        p.add(W.hbox(self.r_em, self.r_il, None))
        self.b_off = W.button("Emission OFF", "danger", self.emission_off)
        self.b_on = W.button("Emission ON", slot=self.emission_on)
        self.b_reset = W.button("Reset interlock", slot=lambda: self.call(lambda d: d.reset_interlock(), log="interlock reset"))
        p.add(W.hbox(self.b_off, self.b_on, self.b_reset, None))
        self.ck_force = W.bind(settings, "ui.superk.force_off", QCheckBox("Force emission OFF when this window closes"), False)
        p.add(self.ck_force)
        p.add(W.label("Emission ON refuses unless the interlock reads OK, then "
                      "reads back. If it doesn't engage it stays off and tells you to try ON byte 0x02 instead of 0x03.",
                      "lbl", wrap=True))
        g.addWidget(p, 0, 0)

        p = W.Panel("Operating mode · reg 0x31")
        self.seg_mode = W.Seg(["Internal", "External trigger", "External feedback"])
        self.seg_mode.changed.connect(lambda i: self.call(lambda d: d.set_mode(i), log=f"mode {i}"))
        p.add(W.hbox(self.seg_mode, None))
        # rep rate slider
        self.r_rate = W.Readout("Repetition rate · 0x33 (device value)", big=True, unit="kHz")
        p.add(self.r_rate)
        self.s_rate = QSlider(Qt.Horizontal)
        self.s_rate.setRange(0, FREQ_MAX_HZ // 10)
        self.e_rate = W.ispin(10000, 1, FREQ_MAX_HZ, "Hz")
        self.s_rate.valueChanged.connect(lambda v: self.e_rate.blockSignals(True) or self.e_rate.setValue(v * 10) or self.e_rate.blockSignals(False))
        self.s_rate.sliderReleased.connect(self.send_rate)
        self.e_rate.editingFinished.connect(self.send_rate_box)
        p.add(W.hbox(self.s_rate, self.e_rate))
        p.add(W.hbox(W.label("0"), None, W.label("10 k"), None, W.label(f"{FREQ_MAX_HZ/1e3:g} kHz max")))
        # flux slider
        self.r_flux = W.Readout("Power / flux · 0x27 (device value)", big=True, unit="%")
        p.add(self.r_flux)
        self.s_flux = QSlider(Qt.Horizontal)
        self.s_flux.setRange(0, 1000)
        self.e_flux = W.dspin(45, 0, 100, 1, 0.5, "%")
        self.s_flux.valueChanged.connect(lambda v: self.e_flux.blockSignals(True) or self.e_flux.setValue(v / 10) or self.e_flux.blockSignals(False))
        self.s_flux.sliderReleased.connect(self.send_flux)
        self.e_flux.editingFinished.connect(self.send_flux_box)
        p.add(W.hbox(self.s_flux, self.e_flux))
        self.e_burst = W.ispin(1, 0, 65535)
        p.add(W.hbox(W.field("Burst count · 0x34", self.e_burst), W.button("Apply burst", slot=self.send_burst), None))
        self.l_lock = W.label("Sliders stay locked until 0x33's encoding is confirmed and the unit is known to support 0x27.", "hint")
        p.add(self.l_lock)
        p.add(W.hbox(W.button("Confirm register format…", slot=self.confirm_format), None))
        g.addWidget(p, 0, 1)
        g.setColumnStretch(0, 1)
        g.setColumnStretch(1, 1)

        p = W.Panel("Register check · read only")
        p.add_right(W.button("Dump 0x30–0x3A", slot=self.dump))
        p.add_right(W.button("Read status 0x66", slot=lambda: self.call(lambda d: d.status_bits(), lambda b: self.l_st.setText(f"0x66 → {b.hex(' ')}"))))
        self.t_regs = W.table(["Reg", "Bytes", "u8", "u16", "u32"], 0)
        self.t_regs.setMinimumHeight(220)
        p.add(self.t_regs)
        self.l_st = W.label("", "mono")
        p.add(self.l_st)
        p.add(W.label("Reads never change laser state. Check against the SDK register file (device type S024) before "
                      "trusting 0x33 / 0x34 / 0x27.", "lbl", wrap=True))
        bv.addWidget(p)
        bv.addStretch(1)
        self._set_locked(True)

    def _set_locked(self, locked: bool):
        for w in (self.s_rate, self.e_rate, self.s_flux, self.e_flux, self.e_burst):
            w.setEnabled(not locked)
        self.l_lock.setVisible(locked)

    def on_devices_changed(self):
        if self.hub.has(self.ROLE):
            dev = self.hub.device(self.ROLE)
            self._set_locked(not getattr(dev, "format_confirmed", False))

    def on_poll(self, d):
        em = d.get("emission")
        self.pill_em.set("EMITTING" if em else "off", "bad" if em else "idle")
        self.r_em.set("ON" if em else "OFF", "{}", T.BAD if em else None)
        self.r_il.set(d.get("interlock"), "{}", T.OK if d.get("interlock_ok") else T.WARN)
        self.b_on.setEnabled(not em and bool(d.get("interlock_ok")))
        self.b_reset.setEnabled("waiting" in str(d.get("interlock", "")))
        f = d.get("frequency_hz")
        self.r_rate.set(f / 1e3 if isinstance(f, (int, float)) else None, "{:.2f}")
        self.r_flux.set(d.get("flux_percent"), "{:.1f}")
        if not self.s_rate.isSliderDown() and isinstance(f, (int, float)):
            self.s_rate.blockSignals(True); self.s_rate.setValue(int(f / 10)); self.s_rate.blockSignals(False)
            self.e_rate.blockSignals(True); self.e_rate.setValue(int(f)); self.e_rate.blockSignals(False)
        fl = d.get("flux_percent")
        if not self.s_flux.isSliderDown() and isinstance(fl, (int, float)):
            self.s_flux.blockSignals(True); self.s_flux.setValue(int(fl * 10)); self.s_flux.blockSignals(False)
            self.e_flux.blockSignals(True); self.e_flux.setValue(fl); self.e_flux.blockSignals(False)
        self._set_locked(not d.get("format_confirmed"))

    def emission_on(self):
        if W.confirm_checks(self, "SuperK emission ON", "This turns on 450–2400 nm supercontinuum emission.",
                            ["Everyone in the room wears goggles rated for 450–2400 nm",
                             "The beam path is enclosed / terminated"], "Emission ON"):
            self.call(lambda d: d.set_emission(True, confirm=True), log="EMISSION ON")

    def emission_off(self):
        self.call(lambda d: d.set_emission(False), log="emission off")

    def send_rate(self):
        self.send_rate_value(self.s_rate.value() * 10)

    def send_rate_box(self):
        self.send_rate_value(self.e_rate.value())

    def send_rate_value(self, hz):
        self.call(lambda d: d.set_frequency_hz(hz), log=f"rep rate {hz} Hz")

    def send_flux(self):
        self.call(lambda d: d.set_flux(self.s_flux.value() / 10), log=f"flux {self.s_flux.value()/10:.1f} %")

    def send_flux_box(self):
        v = self.e_flux.value()
        self.call(lambda d: d.set_flux(v), log=f"flux {v:.1f} %")

    def send_burst(self):
        n = self.e_burst.value()
        self.call(lambda d: d.set_burst(n), log=f"burst {n}")

    def confirm_format(self):
        from PySide6.QtWidgets import QDialog, QDialogButtonBox, QVBoxLayout
        d = QDialog(self)
        d.setWindowTitle("Confirm SuperK register format")
        v = QVBoxLayout(d)
        v.addWidget(W.label("Only confirm after checking the dump below against the SDK register file "
                            "(device type S024).", "info"))
        dt = W.combo(["u32", "u16"])
        sc = W.dspin(1.0, 1e-6, 1e6, 6, 1)
        fl = QCheckBox("This unit supports flux register 0x27")
        v.addLayout(W.hbox(W.field("0x33 data type", dt), W.field("raw = Hz × scale", sc)))
        v.addWidget(fl)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        v.addWidget(bb)
        if d.exec():
            a = (dt.currentText(), sc.value(), fl.isChecked())
            self.settings.set("ui.superk.format", list(a))
            self.call(lambda dev: dev.confirm_register_format(*a), log=f"register format confirmed {a}")

    def dump(self):
        def done(rows):
            self.t_regs.setRowCount(0)
            for i, r in enumerate(rows):
                if "error" in r:
                    W.set_row(self.t_regs, i, [f"0x{r['reg']:02X}", r["error"], "", "", ""])
                else:
                    W.set_row(self.t_regs, i, [f"0x{r['reg']:02X}", r["bytes"], r["u8"], r["u16"], r["u32"]])
        self.call(lambda d: d.dump_registers(), done)

    def closeEvent(self, e):
        if self.ck_force.isChecked() and self.hub.has(self.ROLE):
            self.call(lambda d: d.set_emission(False), log="emission forced off (window closed)")
        super().closeEvent(e)
