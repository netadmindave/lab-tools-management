"""BG7TBL WB-SG2-20G RF signal generator — separate window."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QSlider

from .driver import CH1_RANGE, CH2_RANGE, POWER_RANGE
from labtools.gui import theme as T
from labtools.gui import widgets as W
from labtools.gui.windows.base import InstrumentWindow


class RFGenWindow(InstrumentWindow):
    ROLE = "rfgen"
    TITLE = "20 GHz function generator — BG7TBL WB-SG2-20G"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        k = "ui.rfgen"
        self.make_toolbar([("Read status", "", self.read_status), None,
                           ("Save to EEPROM", "", lambda: self.call(lambda d: d.save_eeprom(), log="EEPROM save"))])
        from PySide6.QtWidgets import QVBoxLayout as _V, QWidget as _Wd
        _body = _Wd()
        bv = _V(_body)
        bv.setContentsMargins(16, 14, 16, 16)
        bv.setSpacing(14)
        self.add_tabs(W.scroll(_body))
        bv.addWidget(W.label("Output on/off and modulation are front-panel only on this generator (key buttons "
                             "below); the 10 MHz reference switches to EXT by itself when a reference is connected. "
                             "$B / $BP (baud change) are refused because they hang the link until a power cycle.",
                             "info"))
        g = QGridLayout()
        g.setSpacing(14)
        bv.addLayout(g)

        # status ---------------------------------------------------------------------------------
        self.pill_pll = W.Pill("—")
        p = W.Panel("Status · $A*", self.pill_pll)
        self.r_ch1 = W.Readout("CH1", big=True)
        self.r_ch1o = W.Readout("CH1 output")
        self.r_ch2 = W.Readout("CH2", big=True)
        self.r_ch2o = W.Readout("CH2 output")
        self.r_ref = W.Readout("Reference")
        self.r_mod = W.Readout("Modulation")
        p.add(W.grid([self.r_ch1, self.r_ch1o, self.r_ref, self.r_ch2, self.r_ch2o, self.r_mod], 3))
        self.l_raw = W.label("", "mono")
        self.l_raw.setWordWrap(True)
        p.add(self.l_raw)
        g.addWidget(p, 0, 0, 1, 2)

        # frequencies ------------------------------------------------------------------------------
        p = W.Panel("Frequency")
        self.e_ch1 = W.bind(settings, f"{k}.ch1_hz", W.EngEdit(100e6, "Hz"), 100e6)
        self.e_ch2 = W.bind(settings, f"{k}.ch2_hz", W.EngEdit(10e9, "Hz"), 10e9)
        p.add(W.hbox(W.field(f"CH1 ({CH1_RANGE[0]:g} Hz – 250 MHz)", self.e_ch1),
                     W.button("Set CH1", "primary", self.set_ch1), None))
        p.add(W.hbox(W.field("CH2 (10 MHz – 20 GHz)", self.e_ch2),
                     W.button("Set CH2", "primary", self.set_ch2), None))
        p.add(W.label("Frequencies are sent as whole hertz with the exact digit count the firmware needs.",
                      "lbl", wrap=True))
        g.addWidget(p, 1, 0)

        # power -------------------------------------------------------------------------------------
        p = W.Panel("CH2 power level")
        self.r_pwr = W.Readout("Level sent", big=True, unit=f"of {POWER_RANGE[1]}")
        p.add(self.r_pwr)
        self.s_pwr = W.ispin(31, *POWER_RANGE)
        self.s_pwr.setValue(int(settings.get(f"{k}.power", 31)))
        self.s_pwr.editingFinished.connect(lambda: self.settings.set(f"{k}.power", self.s_pwr.value()))
        p.add(W.hbox(W.field(f"Level ({POWER_RANGE[0]}–{POWER_RANGE[1]})", self.s_pwr),
                     W.button("Set", "primary", self.send_power), None))
        p.add(W.label("0–31 device steps (no dBm calibration in firmware); 31 is full output. Sent when you press "
                      "Set; the generator answers SET PWR nn POK.", "lbl", wrap=True))
        g.addWidget(p, 1, 1)

        # sweep -------------------------------------------------------------------------------------
        p = W.Panel("Sweep")
        self.seg_sw = W.bind(settings, f"{k}.sweep_ch", W.Seg(["CH1", "CH2"]), 1)
        self.e_sw_a = W.bind(settings, f"{k}.sweep_start", W.EngEdit(9.9e9, "Hz"), 9.9e9)
        self.e_sw_b = W.bind(settings, f"{k}.sweep_stop", W.EngEdit(10.1e9, "Hz"), 10.1e9)
        self.e_sw_n = W.bind(settings, f"{k}.sweep_step", W.EngEdit(1e6, "Hz"), 1e6)
        p.add(W.hbox(self.seg_sw, None))
        p.add(W.grid([W.field("Start", self.e_sw_a), W.field("Stop", self.e_sw_b), W.field("Step", self.e_sw_n)], 3))
        p.add(W.hbox(W.button("Start sweep", "primary", self.start_sweep),
                     W.button("Exit sweep", slot=lambda: self.call(lambda d: d.exit_sweep(), log="exit sweep")), None))
        g.addWidget(p, 2, 0)

        # keys ----------------------------------------------------------------------------------------
        p = W.Panel("Front-panel keys")
        keys = [("◀", "left"), ("▲", "up"), ("▼", "down"), ("▶", "right"), ("Mode", "mode"), ("Enter", "enter")]
        p.add(W.hbox(*[W.button(t, slot=lambda n=n: self.call(lambda d: d.key(n), lambda r: self.read_status(),
                                                                log=f"key {n}")) for t, n in keys], None))
        self.e_contrast = W.bind(settings, f"{k}.contrast", W.ispin(63, 0, 63), 63)
        p.add(W.hbox(W.field("LCD contrast (0–63)", self.e_contrast),
                     W.button("Set", slot=lambda: self.call(lambda d: d.set_contrast(self.e_contrast.value()))),
                     None))
        g.addWidget(p, 2, 1)
        bv.addStretch(1)

    # ---------------------------------------------------------------------------------------------
    def on_devices_changed(self):
        if self.connected:
            self.read_status()

    def read_status(self):
        self.call(lambda d: d.status(), self.on_poll)

    def on_poll(self, d):
        def mhz(v):
            from labtools.core.units import eng
            return eng(v, "Hz", 10) if isinstance(v, int) else "—"
        self.r_ch1.set(mhz(d.get("ch1_hz")))
        self.r_ch2.set(mhz(d.get("ch2_hz")))
        for r, key in ((self.r_ch1o, "ch1_out"), (self.r_ch2o, "ch2_out")):
            v = d.get(key)
            r.set(v, "{}", T.OK if v == "ON" else T.MUTED)
        self.r_ref.set(d.get("ref"))
        self.r_mod.set(d.get("mod"))
        pll = d.get("pll")
        self.pill_pll.set(f"PLL {pll.lower()}" if pll else "PLL —", "ok" if pll == "LOCK" else ("bad" if pll else "idle"))
        self.r_pwr.set(d.get("power_level_sent"))
        self.l_raw.setText(d.get("raw", ""))

    def set_ch1(self):
        hz = int(round(self.e_ch1.value()))
        self.call(lambda d: d.set_ch1_hz(hz), lambda r: self.read_status(), log=f"CH1 {hz} Hz")

    def set_ch2(self):
        hz = int(round(self.e_ch2.value()))
        self.call(lambda d: d.set_ch2_hz(hz), lambda r: self.read_status(), log=f"CH2 {hz} Hz")

    def send_power(self):
        lvl = self.s_pwr.value()
        self.settings.set("ui.rfgen.power", lvl)
        self.call(lambda d: d.set_power(lvl), lambda r: self.r_pwr.set(r), log=f"power level {lvl}")

    def start_sweep(self):
        a, b, n = self.e_sw_a.value(), self.e_sw_b.value(), self.e_sw_n.value()
        if self.seg_sw.index() == 0:
            self.call(lambda d: d.set_ch1_sweep(a, b, n), log="CH1 sweep")
        else:
            self.call(lambda d: d.set_ch2_sweep(a, b, n), log="CH2 sweep")
