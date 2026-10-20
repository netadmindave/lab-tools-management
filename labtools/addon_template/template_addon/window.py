"""__ADDON_NAME__ window. Follows the layout in the design guide: toolbar, panels, side settings."""
from __future__ import annotations

from PySide6.QtWidgets import QGridLayout, QLineEdit

from labtools.core.units import eng
from labtools.gui import theme as T
from labtools.gui import widgets as W
from labtools.gui.windows.base import InstrumentWindow

from .driver import FUNCTIONS, OUTPUT_MAX_V


class __CLASS__Window(InstrumentWindow):
    ROLE = "__ROLE__"
    TITLE = "__ADDON_NAME__"

    def __init__(self, hub, settings, main=None):
        super().__init__(hub, settings, main)
        k = f"ui.{self.ROLE}"                        # every saved field lives under ui.<role>.*
        self.make_toolbar([("Read", "", self.read), None, ("Save trend CSV", "", self.save)])
        from PySide6.QtWidgets import QVBoxLayout, QWidget
        body = QWidget()
        bv = QVBoxLayout(body)
        bv.setContentsMargins(16, 14, 16, 16)
        bv.setSpacing(14)
        self.add_tabs(W.scroll(body))            # "Control" + "Setup (all options)" built from OPTIONS
        g = QGridLayout()
        g.setSpacing(14)
        bv.addLayout(g)

        p = W.Panel("Reading")
        self.r_val = W.Readout("Value", big=True)
        p.add(self.r_val)
        self.c_fn = W.bind(settings, f"{k}.function", W.combo(list(FUNCTIONS)), "VDC")
        p.add(W.hbox(W.field("Function", self.c_fn), W.button("Set", "primary", self.set_function), None))
        g.addWidget(p, 0, 0)

        self.pill_out = W.Pill("output —")
        p = W.Panel("Output", self.pill_out)
        self.e_v = W.bind(settings, f"{k}.output_v", W.dspin(1.0, 0, OUTPUT_MAX_V, 3, 0.1, "V"), 1.0)
        p.add(W.hbox(W.field("Level", self.e_v), W.button("Set", slot=self.set_level), None))
        p.add(W.hbox(W.button("Output ON…", "ok", self.output_on), W.button("Output OFF", "danger", self.output_off), None))
        g.addWidget(p, 0, 1)

        p = W.Panel("Raw SCPI")
        self.e_raw = QLineEdit("*IDN?")
        self.l_raw = W.label("", "mono")
        p.add(W.hbox(self.e_raw, W.button("Send", slot=self.send_raw)))
        p.add(self.l_raw)
        g.addWidget(p, 1, 0, 1, 2)

        p = W.Panel("Trend")
        self.plot = W.plot(220, "", "minutes")
        self.curve = self.plot.plot(pen=W.pen(T.PLOT1))
        self.hist = W.History()
        p.add(self.plot)
        bv.addWidget(p)
        bv.addStretch(1)

    # the instrument was connected (or the window opened while it is connected)
    def on_devices_changed(self):
        if self.connected:
            self.read()

    def read(self):
        self.call(lambda d: d.snapshot(), lambda s: W.set_combo_data(self.c_fn, s.get("function")))

    # every poll (role's poll_s) — runs in the GUI thread with data read in the worker thread
    def on_poll(self, d):
        self.r_val.set(eng(d["value"], d.get("unit", ""), 6) if isinstance(d.get("value"), float) else None)
        on = d.get("output_on")
        self.pill_out.set("output ON" if on else "output off", "warn" if on else "idle")
        self.hist.add(v=d.get("value"))
        t, y = self.hist.series("v")
        self.curve.setData(t, y)

    def set_function(self):
        fn = self.c_fn.currentData()
        self.call(lambda d: d.set_function(fn), log=f"function {fn}")

    def set_level(self):
        v = self.e_v.value()
        self.call(lambda d: d.set_output_v(v), log=f"output level {v:.3f} V")

    def output_on(self):
        if W.confirm(self, "Output", "Turn the output ON?", "Output ON", danger=True):
            self.call(lambda d: d.set_output(True, confirm=True), log="output ON")

    def output_off(self):
        self.call(lambda d: d.set_output(False), log="output OFF")

    def send_raw(self):
        cmd = self.e_raw.text().strip()
        self.call(lambda d: d.io.try_query(cmd) if cmd.endswith("?") else d.io.write(cmd),
                  lambda r: self.l_raw.setText(f"{cmd} → {r}"))

    def save(self):
        t, y = self.hist.series("v")
        self.save_columns("__ADDON_ID___trend", ["minutes", "value"], [list(t), list(y)])
