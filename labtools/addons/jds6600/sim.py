"""Simulator for this add-on: models answer the same commands as the real instrument."""
from __future__ import annotations

import math
import re
import struct
import time
from typing import Any, Dict, Optional

import numpy as np

from labtools.core.serialio import PortInfo
from labtools.sim.base import RNG, SCPIModel, TextDevice, null_generator, num as _num


class JDS6600Model:
    """Koolertron GH-CJDS66 register protocol (':r21=0.' / ':w21=0.')."""

    def __init__(self):
        self.r = {0: "60", 1: "1906130042", 20: "0,0", 21: "0", 22: "1", 23: "1000000,0", 24: "100000000,0",
                  25: "2000", 26: "1000", 27: "1000", 28: "1000", 29: "500", 30: "500", 31: "0", 33: "0",
                  82: "0", 85: "0", 86: "0"}

    def __call__(self, frame: bytes) -> bytes:
        t = frame.decode("ascii", "replace").strip()
        m = re.match(r":([rw])(\d\d)=(.*)\.$", t)
        if not m:
            return b""
        op, reg, val = m.group(1), int(m.group(2)), m.group(3)
        if op == "w":
            self.r[reg] = val
            return b":ok\r\n"
        if reg == 82:                        # counter: measures CH2 if looped back
            return f":r82={int(self.freq(2) * 1000)}.\r\n".encode()
        return f":r{reg:02d}={self.r.get(reg, '0')}.\r\n".encode()

    # helpers used by the scope / meter models
    def on(self, ch):
        return self.r[20].split(",")[ch - 1] == "1"

    def freq(self, ch):
        v, u = (self.r[22 + ch].split(",") + ["0"])[:2]
        return int(v) / 100.0 * {3: 1e-3, 4: 1e-6}.get(int(u), 1.0)

    def amp(self, ch):
        return int(self.r[24 + ch]) / 1000.0

    def off(self, ch):
        return (int(self.r[26 + ch]) - 1000) / 100.0

    def wave(self, ch):
        return int(self.r[20 + ch])

    def signal(self, ch, t):
        if not self.on(ch):
            return np.zeros_like(t)
        ph = 2 * np.pi * self.freq(ch) * t + (np.deg2rad(int(self.r[31]) / 10) if ch == 2 else 0)
        w = self.wave(ch)
        if w == 1:
            y = np.sign(np.sin(ph))
        elif w == 3:
            y = 2 / np.pi * np.arcsin(np.sin(ph))
        elif w == 6:
            y = np.ones_like(t)
        else:
            y = np.sin(ph)
        return self.amp(ch) / 2 * y + self.off(ch)



def install(world) -> None:
    gen = JDS6600Model()
    world.models["fgen"] = gen                     # other sims may read this
    world.add_serial(PortInfo("COM7", "USB-SERIAL CH340 (COM7)", "USB VID:PID=1A86:7523", 0x1A86, 0x7523, ""),
                     gen, b"\n", strip_lf=False)
