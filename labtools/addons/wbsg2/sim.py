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


class WBSG2Model:
    def __init__(self):
        self.ch1, self.ch2, self.power = 10_000_000, 1_000_000_000, 31

    def __call__(self, frame: bytes) -> bytes:
        c = frame.decode("ascii", "replace").strip()
        if c == "$A*":
            return (f"SYS STATE:CH1 {self.ch1:010d}Hz,OUT ON,CH2 {self.ch2:011d}Hz,OUT ON,"
                    f"MOD OFF,PLL LOCK,REF EXT,BAUARD 0000009600 BPS,AOK").encode()
        if c.startswith("$F1"):
            self.ch1 = int(c[3:-1]); return f"CH1 {self.ch1:010d}Hz FOK".encode()
        if c.startswith("$F2"):
            self.ch2 = int(c[3:-1]); return f"CH2 {self.ch2:011d}Hz FOK".encode()
        if c.startswith("$P"):
            self.power = int(c[2:-1]); return f"SET PWR {self.power:02d} POK".encode()
        if c.startswith("$C"):
            return b"SET LCD CONTCOK"
        if c == "$S*":
            return b"KEY ENT SOK"
        return b"KEY OK"



def install(world) -> None:
    world.add_serial(PortInfo("COM9", "USB Serial Port (COM9)", "USB VID:PID=0403:6001 SER=A10K2XYZ",
                              0x0403, 0x6001, "A10K2XYZ"), WBSG2Model(), b"*", expected_baud=9600, strip_lf=False)
