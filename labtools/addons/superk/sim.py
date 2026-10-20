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

from . import driver as sk

class SuperKModel:
    def __init__(self, serial: str = "SK-12345"):
        self.regs = {sk.REG_EMISSION: b"\x00", sk.REG_MODE: b"\x00",
                     sk.REG_INTERLOCK: struct.pack("<H", 0x0002),
                     sk.REG_FREQUENCY: struct.pack("<I", 10_000),
                     sk.REG_BURST: struct.pack("<H", 1), sk.REG_STATUS: b"\x00\x00",
                     sk.REG_POWER: struct.pack("<H", 450), sk.REG_MODULE_TYPE: b"\x74",
                     sk.REG_SERIAL: serial.encode() + b"\x00"}

    def __call__(self, frame: bytes) -> bytes:
        body = bytearray(frame)
        if body[:1] == b"\x0D":
            body = body[1:]
        if body[-1:] == b"\x0A":
            body = body[:-1]
        msg = sk.unstuff(body)
        if sk.crc16_ccitt(bytes(msg)) != 0:
            return self._reply(msg[1], msg[0], 1, msg[3] if len(msg) > 3 else 0, b"")
        dest, src, op, reg = msg[0], msg[1], msg[2], msg[3]
        data = bytes(msg[4:-2])
        if dest != 0x0F:
            return b""   # no module at this address
        if op == 0x04:
            if reg not in self.regs:
                return self._reply(src, dest, 0, reg, b"")
            return self._reply(src, dest, 8, reg, self.regs[reg])
        if op == 0x05:
            if reg == sk.REG_EMISSION:
                il = struct.unpack("<H", self.regs[sk.REG_INTERLOCK])[0]
                self.regs[reg] = data if il == 2 else b"\x00"
            elif reg == sk.REG_INTERLOCK:
                self.regs[reg] = struct.pack("<H", 0x0002)
            else:
                old = self.regs.get(reg, b"")
                self.regs[reg] = data.ljust(len(old), b"\x00") if old else data
            return self._reply(src, dest, 3, reg, b"")
        return self._reply(src, dest, 0, reg, b"")

    @staticmethod
    def _reply(dest, src, rtype, reg, data) -> bytes:
        msg = bytearray([dest, src, rtype, reg]) + bytearray(data)
        payload = msg + bytearray(struct.pack(">H", sk.crc16_ccitt(bytes(msg))))
        return b"\x0D" + bytes(sk.stuff(payload)) + b"\x0A"



def install(world) -> None:
    world.add_serial(PortInfo("COM12", "Silicon Labs CP210x (COM12)", "USB VID:PID=10C4:EA60 SER=0001",
                              0x10C4, 0xEA60, "0001"), SuperKModel(), b"\x0A", strip_lf=False)
