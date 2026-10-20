"""Simulated PM100USB: reads 80 % of a simulated laser's power when its output is on, else ~10 nW dark."""
from __future__ import annotations

from labtools.sim.base import RNG, OptionStore, SCPIModel, num as _num


class PM100Model(SCPIModel):
    def __init__(self, world):
        self.w = world
        self.wl, self.auto, self.rng, self.n, self.unit = 1550.0, True, 1e-3, 10, "W"
        self.opt = OptionStore({"INP:PDI:FILT:LPAS:STAT": "0"})
        self.errs = []

    def _p(self):
        m = self.w.models
        hp, sws = m.get("laser_hp"), m.get("laser_sws")
        p = 10e-9
        if hp is not None and getattr(hp, "out", False):
            p = hp.p * 0.8
        elif sws is not None and getattr(sws, "on", False):
            p = 10 ** (sws.p / 10) * 1e-3 * 0.8
        return p * (1 + RNG.normal(0, 0.002))

    def handle(self, c):
        u = c.strip().upper()
        if u == "*IDN?": return "Thorlabs,PM100USB,P2000123,1.7.0"
        if u == "SYST:SENS:IDN?": return "S132C,19011234,01-Jan-2025,1,18,289"
        if u in ("MEAS:POW?", "READ?"):
            p = self._p()
            return f"{(10 * __import__('math').log10(p / 1e-3)) if self.unit == 'DBM' else p:.6E}"
        if u == "SENS:CORR:WAV? MIN": return "7.000000E+02"
        if u == "SENS:CORR:WAV? MAX": return "1.800000E+03"
        if u == "SENS:POW:RANG:UPP? MIN": return "5.000000E-08"
        if u == "SENS:POW:RANG:UPP? MAX": return "5.000000E-01"
        if u == "SYST:ERR?": return self.errs.pop(0) if self.errs else '0,"No error"'
        if u == "SENS:CORR:WAV?": return f"{self.wl:.3f}"
        if u.startswith("SENS:CORR:WAV "):
            v = _num(u.split()[1])
            if not 700 <= v <= 1800:
                self.errs.append('-222,"Data out of range"'); return None
            self.wl = v; return None
        if u == "SENS:POW:RANG:AUTO?": return "1" if self.auto else "0"
        if u.startswith("SENS:POW:RANG:AUTO "): self.auto = u.split()[1] in ("1", "ON"); return None
        if u == "SENS:POW:RANG:UPP?": return f"{self.rng:.6E}"
        if u.startswith("SENS:POW:RANG:UPP "): self.rng = _num(u.split()[1]); return None
        if u == "SENS:AVER:COUN?": return str(self.n)
        if u.startswith("SENS:AVER:COUN "): self.n = int(_num(u.split()[1])); return None
        if u == "SENS:POW:UNIT?": return self.unit
        if u.startswith("SENS:POW:UNIT "): self.unit = "DBM" if "DBM" in u else "W"; return None
        if u == "SENS:CORR:COLL:ZERO:INIT": return None
        if u == "SENS:CORR:COLL:ZERO:STAT?": return "0"
        if u in ("*CLS", "*RST"): return None
        return self.opt.handle(c)


def install(world) -> None:
    world.pm100 = PM100Model(world)
    world.add_visa("USB0::0x1313::0x8072::P2000123::INSTR", world.pm100)
