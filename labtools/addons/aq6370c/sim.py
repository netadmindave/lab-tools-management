"""Simulator for this add-on: models answer the same commands as the real instrument."""
from __future__ import annotations

import math
import re
import struct
import time
from typing import Any, Dict, Optional

import numpy as np

from labtools.core.serialio import PortInfo
from labtools.sim.base import RNG, OptionStore, SCPIModel, TextDevice, null_generator, num as _num


def _metres(arg: str) -> float:
    a = arg.strip().upper()
    for suf, k in (("NM", 1e-9), ("PM", 1e-12), ("UM", 1e-6), ("M", 1.0)):
        if a.endswith(suf):
            return _num(a[: -len(suf)]) * k
    return _num(a) * 1e-9 if _num(a) > 1 else _num(a)


class AQ6370Model(SCPIModel):
    def __init__(self):
        self.c, self.s, self.res, self.sens, self.n = 1550e-9, 20e-9, 0.02e-9, "NAUT", 2001
        self.opt = OptionStore({":UNIT:X": "0", ":SENS:CORR:RVEL:MED": "0", ":CALC:MARK:MAX:SCEN:AUTO": "0",
                                ":DISP:TRAC:Y1:SPAC": "0", ":DISP:TRAC:Y1:PDIV": "10", ":DISP:TRAC:Y1:RLEV": "-10",
                                ":DISP:TRAC:Y1:UNIT": "0", ":DISP:TRAC:Y1:BLEV": "0", ":DISP:TRAC:Y:DNUM": "10",
                                ":DISP:TRAC:Y1:RPOS": "8", ":CALC:MARK:MAX:SRL:AUTO": "0", ":SENS:SETT:CORR": "0",
                                ":SENS:CHOP": "0", ":SENS:AVER:COUN": "1", ":SENS:SWE:POIN:AUTO": "0",
                                ":SENS:SWE:STEP": "1E-11", ":SENS:SWE:SPE": "0", ":INIT:SMOD": "1",
                                ":SENS:SWE:TIME:INT": "0", ":SENS:SWE:TIME:0NM": "0", ":TRAC:ACT": "0",
                                ":TRAC:ATTR:TRA": "0", ":TRAC:ATTR:RAVG:TRA": "10", ":SENS:SWE:TLSS": "0",
                                ":DISP:TEXT:DATA": '""', ":DISP": "1", ":SYST:ERR": '0,"No error"'})

    def handle(self, c):
        u = c.upper()
        if u == "*IDN?": return "YOKOGAWA,AQ6370C,91MA25623,04.06"
        if u.startswith(":CALCULATE:CATEGORY "): self.cat = u.split()[1]; return None
        if u in (":CALCULATE:IMMEDIATE", ":CALCULATE", "*OPC?"): return "1" if u.endswith("?") else None
        if u == ":CALCULATE:DATA?":
            cat = getattr(self, "cat", "SWTHRESH")
            pk = self.c                                   # simulated peak sits at the center
            if cat.startswith("WDM"):
                return ",".join(f"{v:.8E}" for ch in range(2) for v in (ch + 1, pk + ch * 0.8e-9, -10.0, 0.8e-9,
                                                                            0.1, -45.0, 35.0))
            if cat == "DFBLD":
                return ",".join(f"{v:.8E}" for v in (0.02e-9, pk, -10.0, 0.6e-9, 42.0))
            if cat == "POWER":
                return "-7.00000000E+000"
            return ",".join(f"{v:.8E}" for v in (pk, 0.05e-9, 1))
        if u.startswith(":SENS:WAV:CENT "): self.c = _metres(u.split()[1]); return None
        if u.startswith(":SENS:WAV:SPAN "): self.s = _metres(u.split()[1]); return None
        if u.startswith(":SENS:WAV:STAR "):
            a = _metres(u.split()[1]); b = self.c + self.s / 2; self.c, self.s = (a + b) / 2, b - a; return None
        if u.startswith(":SENS:WAV:STOP "):
            b = _metres(u.split()[1]); a = self.c - self.s / 2; self.c, self.s = (a + b) / 2, b - a; return None
        if u.startswith(":SENS:BAND:RES "): self.res = _metres(u.split()[1]); return None
        if u.startswith(":SENS:SWE:POIN "): self.n = int(_num(u.split()[1])); return None
        if u.startswith(":SENS:SENS "): self.sens = u.split()[1]; return None
        q = {":SENS:WAV:CENT?": self.c, ":SENS:WAV:SPAN?": self.s, ":SENS:WAV:STAR?": self.c - self.s / 2,
             ":SENS:WAV:STOP?": self.c + self.s / 2, ":SENS:BAND:RES?": self.res}
        if u in q: return f"{q[u]:.6E}"
        if u == ":SENS:SENS?":
            return str({"NHLD": 0, "NAUT": 1, "MID": 2, "HIGH1": 3, "HIGH2": 4, "HIGH3": 5, "NORM": 6}.get(self.sens, 1))
        if u == ":SENS:SWE:POIN?": return str(self.n)
        if u == ":STAT:OPER:EVEN?":
            ev, self.auto_done = (17 if getattr(self, "auto_done", False) else 1), False   # bit 4: auto sweep done
            return str(ev)
        if u == ":INIT" and str(self.opt.get(":INIT:SMOD")).upper() in ("AUTO", "3"):
            self.s = 10e-9                                   # AUTO: the OSA picks a span around the signal
            self.auto_done = True
            return None
        wl = np.linspace(self.c - self.s / 2, self.c + self.s / 2, self.n)
        if u.startswith(":TRAC:DATA:X?"): return ",".join(f"{x:.6E}" for x in wl)
        if u.startswith(":TRAC:DATA:Y?"):
            lin = 10 ** ((-70 + RNG.normal(0, 0.5, self.n)) / 10) * 1e-3 + \
                10 ** (-5 / 10) * 1e-3 / (1 + ((wl - 1550.1e-9) / max(self.res, 0.01e-9)) ** 2)
            if str(self.opt.get(":DISP:TRAC:Y1:SPAC")).upper() in ("1", "LIN", "LINEAR"):
                return ",".join(f"{v:.4E}" for v in lin)
            return ",".join(f"{10 * math.log10(v / 1e-3):.3f}" for v in lin)
        return self.opt.handle(c)



def install(world) -> None:
    world.add_visa("GPIB1::1::INSTR", AQ6370Model())
