"""Byte-level splicer simulator: parses real frames and answers with real frames."""
from __future__ import annotations

import threading
from typing import Dict, List

from . import protocol as P

SIM_ADDRESS = "SIM:SP:LI:CE:R0:01"


class SplicerModel:
    def __init__(self):
        self.records: Dict[int, bytes] = {}
        for n in range(1, 6):
            body = bytearray(71)
            body[0:6] = bytes([26, 10, 17, 9, 30, n])          # 2026-10-17 09:30:0n
            body[6], body[7] = 1, 2 + n                         # success, loss 0.0n dB
            body[8], body[9], body[10], body[11] = 3, 4, 7, 1
            for k in range(12):
                body[12 + 2 * k:14 + 2 * k] = (300 + k).to_bytes(2, "big")
            body[67] = 80
            body[68:70] = (20).to_bytes(2, "big")
            body[70] = n
            self.records[n] = bytes(body) + bytes([1 if n == 2 else 0, n])
        self.programs = {i: bytearray([i, 0, 100, 20, 30, 20, 30, 20, 15, 30, 0, 1, 50, 120, 5, 0]) for i in range(8)}
        self.current = 0
        self.heater = bytearray([1, 30, 25, 20, 15, 40, 0, 0])
        self.lang = bytearray([0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0])
        self.sent: List[int] = []

    def handle(self, cmd: int, data: bytes) -> List[bytes]:
        self.sent.append(cmd)
        f = P._raw_frame
        if cmd == 0x25:
            return [f(0x25, (len(self.records)).to_bytes(4, "big") + (0).to_bytes(4, "big"))]
        if cmd == 0x49:
            return [f(0x49, max(self.records).to_bytes(2, "big"))]
        if cmd == 0x4A:
            n = (data[0] << 8) | data[1]
            if n not in self.records:
                return [f(0x23, b"\x55")]
            out = [f(0x23, self.records[n])]
            if self.records[n][-2]:
                blob = bytes(range(20))
                out += [f(0x22, bytes([0, 2, 1]) + blob[:10]), f(0x22, bytes([0, 2, 2]) + blob[10:])]
            return out
        if cmd == 0x11:
            page = self.current if data[0] == 8 else data[0]
            return [f(0x11, bytes(self.programs[page]))]
        if cmd == 0x10:
            self.programs[data[0]] = bytearray(data[:16])
            return [f(0x10, b"\x55")]
        if cmd == 0x15:
            return [f(0x15, bytes(self.heater))]
        if cmd == 0x14:
            self.heater = bytearray(data[:8])
            return [f(0x14, b"\x55")]
        if cmd == 0x13:
            return [f(0x13, bytes(self.lang))]
        if cmd == 0x12:
            self.lang = bytearray(data[:14])
            return []
        return []


class SimTransport:
    """Splits replies into 20-byte notifications, delivered from another thread like BLE does."""

    def __init__(self, model: SplicerModel):
        self.m, self.on_data, self.reader = model, (lambda b: None), P.FrameReader()

    def send(self, frame: bytes) -> None:
        for cmd, data in self.reader.feed(frame):
            replies = self.m.handle(cmd, data)

            def deliver(rs=replies):
                for r in rs:
                    for i in range(0, len(r), 20):
                        self.on_data(r[i:i + 20])
            threading.Timer(0.01, deliver).start()

    def close(self) -> None:
        pass


def install(world) -> None:
    world.splicer = SplicerModel()
    world.models["splicer"] = world.splicer
