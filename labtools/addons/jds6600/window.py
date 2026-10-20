"""Koolertron GH-CJDS66 (JDS6600) two-channel function generator — separate window."""
from __future__ import annotations

from PySide6.QtWidgets import QGridLayout, QTabWidget, QVBoxLayout, QWidget

from labtools.core.units import eng
from .driver import AMPLITUDE_MAX_V, OFFSET_RANGE_V, WAVEFORMS
from labtools.gui import theme as T
from labtools.gui import widgets as W
from labtools.gui.windows.base import InstrumentWindow


class FGenWindow(InstrumentWindow):
    ROLE = "fgen"
    TITLE = "Low frequency function generator — Koolertron GH-CJDS66"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        k = "ui.fgen"
        self.make_toolbar([("Read", "", self.read), None,
                           ("Both outputs OFF", "danger", lambda: self.call(lambda d: d.set_outputs(False, False),
                                                                             lambda r: self.read(), log="outputs off"))])
        from PySide6.QtWidgets import QVBoxLayout as _V, QWidget as _Wd
        _body = _Wd()
        bv = _V(_body)
        bv.setContentsMargins(16, 14, 16, 16)
        bv.setSpacing(14)
        self.add_tabs(W.scroll(_body))
        bv.addWidget(W.label("Connecting changes nothing. Edits are sent with Apply; outputs only change with the "
                             "output buttons, and Restore never switches an output on.", "info"))
        g = QGridLayout()
        g.setSpacing(14)
        bv.addLayout(g)
        self.chw = {}
        for col, ch in enumerate((1, 2)):
            pill = W.Pill("—")
            p = W.Panel(f"Channel {ch}", pill)
            b_out = W.button(f"CH{ch} output ON", slot=lambda c=ch: self.toggle(c))
            p.add(W.hbox(b_out, None))
            tabs = QTabWidget()
            # waveform tab: built-in waveforms only (DC has its own tab; arbitrary slots left out)
            wt = QWidget()
            wv = QVBoxLayout(wt)
            wave = W.combo([(w.title(), w) for w in WAVEFORMS if w != "dc"], "sine")
            freq = W.bind(settings, f"{k}.ch{ch}.freq", W.EngEdit(1e3 * ch, "Hz"), 1e3 * ch)
            amp = W.bind(settings, f"{k}.ch{ch}.amp", W.dspin(1.0, 0, AMPLITUDE_MAX_V, 3, 0.1, "Vpp"), 1.0)
            off = W.bind(settings, f"{k}.ch{ch}.off", W.dspin(0.0, *OFFSET_RANGE_V, 2, 0.1, "V"), 0.0)
            duty = W.bind(settings, f"{k}.ch{ch}.duty", W.dspin(50, 0, 100, 1, 1, "%"), 50)
            wv.addLayout(W.grid([W.field("Waveform", wave), W.field("Frequency (60 MHz max)", freq),
                                 W.field("Amplitude", amp), W.field("Offset", off), W.field("Duty", duty)], 2))
            wv.addLayout(W.hbox(W.button(f"Apply waveform to CH{ch}", "primary", lambda c=ch: self.apply(c)), None))
            wv.addStretch(1)
            # DC tab: waveform DC, level set with the offset
            dt = QWidget()
            dv = QVBoxLayout(dt)
            dc = W.bind(settings, f"{k}.ch{ch}.dc_v", W.EngEdit(5.0, "V"), 5.0)
            dv.addLayout(W.hbox(W.field(f"DC level ({OFFSET_RANGE_V[0]:g} to {OFFSET_RANGE_V[1]:g} V)", dc),
                                W.button(f"Apply DC to CH{ch}", "primary", lambda c=ch: self.apply_dc(c)), None))
            dv.addWidget(W.label("Sets the channel's waveform to DC and its offset to this level.", "lbl", wrap=True))
            dv.addStretch(1)
            tabs.addTab(wt, "Waveform")
            tabs.addTab(dt, "DC")
            mode_key = f"{k}.ch{ch}.mode"
            tabs.setCurrentIndex(1 if (settings.get(mode_key, "dc") or "dc") == "dc" else 0)    # default: DC
            tabs.currentChanged.connect(lambda i, mk=mode_key: self.settings.set(mk, "dc" if i == 1 else "wave"))
            p.add(tabs)
            rd = W.label("", "mono")
            p.add(rd)
            g.addWidget(p, 0, col)
            self.chw[ch] = dict(pill=pill, out=b_out, wave=wave, freq=freq, amp=amp, off=off, duty=duty, rd=rd,
                                dc=dc, tabs=tabs)
        p = W.Panel("Phase & counter")
        self.e_ph = W.bind(settings, f"{k}.phase", W.dspin(0, 0, 359.9, 1, 1, "°"), 0)
        p.add(W.hbox(W.field("CH2 phase relative to CH1", self.e_ph),
                     W.button("Set phase", slot=lambda: self.call(lambda d: d.set_phase_deg(self.e_ph.value()),
                                                                  log=f"phase {self.e_ph.value():.1f}°")), None))
        self.r_cnt = W.Readout("EXT IN counter", big=True)
        p.add(W.hbox(self.r_cnt, W.button("Read counter", slot=self.read_counter), None))
        p.add(W.label("The counter reads the EXT IN BNC when the front panel is in MEASURE mode.", "lbl", wrap=True))
        g.addWidget(p, 1, 0, 1, 2)
        bv.addStretch(1)
        self.state = {}

    # ---------------------------------------------------------------------------------------------
    def on_devices_changed(self):
        if self.connected:
            self.read()

    def read(self):
        self.call(lambda d: d.snapshot(), self._fill)

    def _fill(self, s):
        self.on_poll(s)
        for ch, w in self.chw.items():
            wf = s.get(f"ch{ch}_waveform", "sine")
            if wf == "dc":                                     # the generator is in DC: show the DC tab
                w["tabs"].setCurrentIndex(1)
                w["dc"].setValue(s.get(f"ch{ch}_offset_v", 0.0))
            else:
                W.set_combo_data(w["wave"], wf)
            w["freq"].setValue(s.get(f"ch{ch}_freq_hz", 0.0))
            w["amp"].setValue(s.get(f"ch{ch}_amplitude_v", 0.0))
            w["off"].setValue(s.get(f"ch{ch}_offset_v", 0.0))
            w["duty"].setValue(s.get(f"ch{ch}_duty_pct", 50.0))
        if isinstance(s.get("phase_deg"), float):
            self.e_ph.setValue(s["phase_deg"])

    def on_poll(self, s):
        self.state = s
        for ch, w in self.chw.items():
            on = bool(s.get(f"ch{ch}_on"))
            w["pill"].set("output ON" if on else "output off", "warn" if on else "idle")
            w["out"].setText(f"CH{ch} output OFF" if on else f"CH{ch} output ON")
            w["out"].setProperty("kind", "danger" if on else "ok")
            w["out"].style().unpolish(w["out"]); w["out"].style().polish(w["out"])
            f = s.get(f"ch{ch}_freq_hz")
            if f is not None:
                w["rd"].setText(f"now: {s.get(f'ch{ch}_waveform')} · {eng(f, 'Hz', 7)} · "
                                f"{s.get(f'ch{ch}_amplitude_v', 0):.3f} Vpp · {s.get(f'ch{ch}_offset_v', 0):+.2f} V · "
                                f"{s.get(f'ch{ch}_duty_pct', 0):.1f} %")

    def toggle(self, ch):
        on = not bool(self.state.get(f"ch{ch}_on"))
        self.call(lambda d: d.set_output(ch, on), lambda r: self.read(), log=f"CH{ch} output {'ON' if on else 'off'}")

    def apply(self, ch):
        w = self.chw[ch]
        wave, f, a, o, du = (w["wave"].currentData(), w["freq"].value(), w["amp"].value(), w["off"].value(),
                             w["duty"].value())

        def work(d):
            d.set_waveform(ch, wave)
            d.set_frequency_hz(ch, f)
            d.set_amplitude_v(ch, a)
            d.set_offset_v(ch, o)
            d.set_duty_pct(ch, du)
            return d.snapshot()
        self.call(work, self._fill, log=f"CH{ch} {wave} {eng(f, 'Hz')} {a:.3f} Vpp")

    def apply_dc(self, ch):
        v = self.chw[ch]["dc"].value()
        if not OFFSET_RANGE_V[0] <= v <= OFFSET_RANGE_V[1]:
            self.chw[ch]["rd"].setText(f"DC level must be {OFFSET_RANGE_V[0]:g} to {OFFSET_RANGE_V[1]:g} V")
            return

        def work(d):
            d.set_waveform(ch, "dc")
            d.set_offset_v(ch, v)
            return d.snapshot()
        self.call(work, self._fill, log=f"CH{ch} DC {v:+.3f} V")

    def read_counter(self):
        self.call(lambda d: d.measure(), lambda m: self.r_cnt.set(eng(m.get("freq_hz") or 0.0, "Hz", 7)))
