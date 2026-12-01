"""Byte-level splicer simulator: parses real frames and answers with real frames."""
from __future__ import annotations

import threading
from typing import Dict, List

from . import protocol as P

SIM_ADDRESS = "SIM:SP:LI:CE:R0:01"


# Replies captured from a real Signal Fire AI-9 (raw log, 2026-10-20): payloads only
REAL_RECORDS = {
    219: "1a 0a 12 0f 11 1a 00 00 00 00 00 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5d 1e 01 14 0c 14 08 1e 01 01 32 82 8e 00 01 01 01 05 04 04 04 09 08 06 06 12 00 00 00 64 00 00 01",
    218: "1a 0a 12 0f 10 32 01 63 00 00 00 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5d 1e 01 14 0c 14 08 1e 01 01 32 82 8e 00 01 01 01 05 04 04 04 09 08 06 06 12 00 00 00 64 00 00 03",
    217: "1a 0a 12 0f 0c 13 01 63 00 00 00 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5d 1e 01 14 0c 14 08 1e 01 01 32 82 8e 00 01 01 01 05 04 04 04 09 08 06 06 12 00 00 00 64 00 00 05",
    216: "1a 0a 12 0f 01 26 01 63 00 00 00 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5f 1e 01 14 0c 14 08 1e 01 01 32 82 8e 00 01 01 01 05 04 04 04 09 08 06 06 12 00 00 00 64 00 00 07",
    215: "1a 0a 12 0e 3a 09 01 63 00 00 00 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 5e 1e 01 14 0c 14 08 1e 01 01 32 82 93 00 01 01 01 05 04 04 04 09 08 06 06 12 00 00 00 64 00 00 09",
}
REAL_PROGRAM_SM = "00005d1e01140c14081e010132828e00"
REAL_HEATER = "0414121110 0f0000".replace(" ", "")
REAL_LANGUAGE = "0200000100010001 0a0109000000".replace(" ", "")


class SplicerModel:
    def __init__(self):
        self.records: Dict[int, bytes] = {n: bytes.fromhex(h.replace(" ", "")) for n, h in REAL_RECORDS.items()}
        self.welds_done = 220
        self.programs = {i: bytearray(bytes.fromhex(REAL_PROGRAM_SM)) for i in range(8)}
        for i in range(8):
            self.programs[i][0] = i
        self.current = 0
        self.heater = bytearray(bytes.fromhex(REAL_HEATER))
        self.lang = bytearray(bytes.fromhex(REAL_LANGUAGE))
        self.sent: List[int] = []
        self.machine_no = "AI-9:W33R25074611"
        self.need_handshake = True        # suspected bench behaviour: 0x49 is only answered after 0x35
        self._hs = False

    def handle(self, cmd: int, data: bytes) -> List[bytes]:
        self.sent.append(cmd)
        f = P._raw_frame
        if cmd == 0x35:
            self._hs = True
            return [f(0x35, self.machine_no.encode())]
        if cmd == 0x25:
            return [f(0x25, self.welds_done.to_bytes(4, "big") + (0).to_bytes(4, "big"))]
        if cmd == 0x49:
            if self.need_handshake and not self._hs:
                return [f(0x49, b"\x55")]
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
