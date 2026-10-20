"""Simulated __ADDON_NAME__: answers the same SCPI as the driver sends."""
from __future__ import annotations

from labtools.sim.base import RNG, OptionStore, SCPIModel, num


class Model(SCPIModel):
    def __init__(self):
        self.fn, self.v, self.out = "VOLT:DC", 1.0, False
        # every other option: remembered and read back (see labtools.sim.base.OptionStore)
        self.opt = OptionStore({"SENS:VOLT:DC:NPLC": "1", "ROSC:SOUR": "INT", "SYST:ERR": '0,"No error"'})

    def handle(self, c):
        u = c.strip().upper()
        if u == "*IDN?":
            return "ACME,MODEL123,SN0001,1.0"
        if u.startswith("CONF:"):
            self.fn = u[5:]
            return None
        if u.startswith("MEAS:"):
            base = {"VOLT:DC": 1.23456, "VOLT:AC": 0.70711, "CURR:DC": 0.0123, "RES": 1000.0}.get(u[5:-1], 0.0)
            return f"{base + RNG.normal(0, base * 1e-5 + 1e-7):.7E}"
        if u == "SOUR:VOLT?":
            return f"{self.v:.4f}"
        if u.startswith("SOUR:VOLT "):
            self.v = num(u.split()[1])
            return None
        if u == "OUTP?":
            return "1" if self.out else "0"
        if u.startswith("OUTP "):
            self.out = u.endswith("ON")
            return None
        return self.opt.handle(c)


def install(world) -> None:
    world.add_visa("USB0::0x1234::0x5678::SN0001::INSTR", Model())
