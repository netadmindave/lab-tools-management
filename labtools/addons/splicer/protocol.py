"""Signal Fire / Zhuoshi fiber splicer: BLE frame protocol.

Everything here was traced in the OEM Android app (com.sczhuoshi.bluetooth.app); nothing is guessed.
Source references are given per command so each can be re-checked.

Frame (both directions)
    7E 7E | CMD | LEN_HI LEN_LO | DATA (LEN bytes) | CRC_HI CRC_LO | AA
    LEN is big-endian. CRC is CRC-16/MODBUS over everything before it (7E 7E included), sent high byte
    first. Verified against frames hard-coded in the app (e.g. 7E 7E 11 00 01 08 65 27 AA).
    Multi-byte fields inside DATA are big-endian too (the app concatenates the hex bytes in order).

Safety
    ``build`` refuses any command not in ALLOWED. The vendor lock / smart-lock module (4F 50 51 60 61
    67 68 69), firmware upgrade (F1) and every command whose meaning was not traced can't be sent.
"""
from __future__ import annotations

import struct
from typing import Any, Dict, List, Optional, Tuple

SERVICE_UUID = "0000ffe0-0000-1000-8000-00805f9b34fb"
CHAR_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb"
BLE_CHUNK = 20

# cmd -> (what it does, source in the app)
ALLOWED = {
    0x35: ("session handshake before reading data", "a4.OO0.f1655O0O, ReplaceElectrodeAct"),
    0x25: ("record summary: welds done, unread records", "BackgroundReadWeldData (common/ble/OOOO0)"),
    0x49: ("latest record number", "BackgroundReadWeldData.readRecordNumber"),
    0x4A: ("read record by number (reply 0x23, then 0x22 image chunks)", "BackgroundReadWeldData.readRecordByID"),
    0x11: ("read fiber program page (0-7 = program, 8 = current)", "FiberTypeAct.G / J"),
    0x10: ("write fiber program (16 bytes)", "FiberTypeAct save handler"),
    0x15: ("read heater settings", "HeatTimeAct.s / parser"),
    0x14: ("write heater settings (8 bytes)", "HeatTimeAct.t"),
    0x13: ("read machine language block", "LanguageSwitchAct (sends 7E 7E 13 00 01 55)"),
    0x12: ("write machine language block (14 bytes)", "LanguageSwitchAct.t"),
}
BLOCKED = {0x4F: "vendor lock config", 0x50: "lock module", 0x51: "set clock (used before lock writes)",
           0x60: "smart-lock module", 0x61: "smart-lock config flags", 0x67: "lock-module firmware",
           0x68: "lock-module firmware", 0x69: "lock-module command", 0xF1: "firmware upgrade"}


class NotAllowed(ValueError):
    pass


def crc16(data: bytes) -> int:
    """CRC-16/MODBUS."""
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc                                    # sent high byte first


def build(cmd: int, data: bytes = b"\x55") -> bytes:
    if cmd not in ALLOWED:
        raise NotAllowed(f"command 0x{cmd:02X} is not allowed"
                         + (f" ({BLOCKED[cmd]})" if cmd in BLOCKED else " (not traced in the app)"))
    body = bytes([0x7E, 0x7E, cmd, len(data) >> 8, len(data) & 0xFF]) + bytes(data)
    c = crc16(body)
    return body + bytes([c >> 8, c & 0xFF, 0xAA])


def _raw_frame(cmd: int, data: bytes) -> bytes:
    """Any frame (simulator replies only; never used to send)."""
    body = bytes([0x7E, 0x7E, cmd, len(data) >> 8, len(data) & 0xFF]) + bytes(data)
    c = crc16(body)
    return body + bytes([c >> 8, c & 0xFF, 0xAA])


class FrameReader:
    """Reassembles notifications into (cmd, data). Bad CRC or trailer → dropped and counted."""

    def __init__(self):
        self.buf = bytearray()
        self.bad = 0

    def feed(self, chunk: bytes) -> List[Tuple[int, bytes]]:
        self.buf += chunk
        out = []
        while True:
            i = self.buf.find(b"\x7e\x7e")
            if i < 0:
                del self.buf[:-1]
                break
            del self.buf[:i]
            if len(self.buf) < 5:
                break
            n = (self.buf[3] << 8) | self.buf[4]
            total = 5 + n + 3
            if len(self.buf) < total:
                break
            f = bytes(self.buf[:total])
            del self.buf[:total]
            c = crc16(f[:-3])
            if f[-1] != 0xAA or f[-3] != c >> 8 or f[-2] != c & 0xFF:
                self.bad += 1
                continue
            out.append((f[2], f[5:5 + n]))
        return out


def _u16(p, i): return (p[i] << 8) | p[i + 1]
def _u32(p, i): return (p[i] << 24) | (p[i + 1] << 16) | (p[i + 2] << 8) | p[i + 3]


# ---- records (Record_Version7.parseData; payload index = app split index − 5) -------------------------
def parse_handshake(p: bytes) -> str:
    """0x35 reply: the machine number as ASCII, e.g. "AI-9:W33R25074611" (model:serial; bench-verified)."""
    return bytes(p).split(b"\x00")[0].decode("ascii", "replace").strip()


def split_machine_no(m: str):
    """"AI-9:W33R25074611" → ("AI-9", "W33R25074611")."""
    model, _, serial = (m or "").partition(":")
    return (model.strip(), serial.strip()) if serial else ("", model.strip())


def parse_summary(p: bytes) -> Dict[str, int]:
    return {"welds_done": _u32(p, 0), "unread": _u32(p, 4)} if len(p) >= 8 else {}


def parse_latest(p: bytes) -> int:
    return _u16(p, 0) if len(p) >= 2 else -1


def parse_record(p: bytes) -> Optional[Dict[str, Any]]:
    """0x23 reply: 71 bytes (bench-verified on an AI-9). A 1-byte reply (0x55) means an empty slot. The last two
    bytes are 'image follows' and the record id (ReadRecordAct 0x23); bytes 68-69 are the image length.
    Loss: raw ÷ 100 dB; raw 99 (0.99 dB) is the app's marker for a failed splice (RecordListAct shows "failed")."""
    if len(p) < 71:
        return None
    raw_loss = p[7]
    failed = raw_loss == 99
    rec = {
        "datetime": f"20{p[0]:02d}-{p[1]:02d}-{p[2]:02d} {p[3]:02d}:{p[4]:02d}:{p[5]:02d}",
        "result": "failed" if failed else "OK",
        "success": 0 if failed else 1,
        "status_byte": p[6],
        "loss_db": None if failed else raw_loss / 100.0,
        "left_angle": p[8], "right_angle": p[9], "included_angle": p[10],   # raw, as the app shows them
        "end_face_quality": p[11],
    }
    names = ["x_left_x", "x_left_top_y", "x_left_bottom_y", "x_right_x", "x_right_top_y", "x_right_bottom_y",
             "y_left_x", "y_left_top_y", "y_left_bottom_y", "y_right_x", "y_right_top_y", "y_right_bottom_y"]
    for k, n in enumerate(names):
        rec[n] = _u16(p, 12 + 2 * k)
    rec.update({
        "weld_params": p[36:52].hex(" "),
        "cleave_angle_detection": p[52], "cleave_face_detection": p[53], "auto_focus": p[54],
        "admin_params": p[55:67].hex(" "),
        "battery": p[67], "image_length": _u16(p, 68), "record_number": p[70],
        "has_image": p[len(p) - 2] != 0, "record_id": p[len(p) - 1],
    })
    return rec


def parse_image_chunk(p: bytes) -> Optional[Tuple[int, int, bytes]]:
    """0x22: payload[1] = chunk count, payload[2] = this chunk (1-based), data from payload[3]."""
    if len(p) < 3:
        return None
    return p[1], p[2], bytes(p[3:])


# ---- fiber program (FiberTypeAct.J / save) -----------------------------------------------------------
PROGRAM_FIELDS = [   # (key, label, payload index, scale, lo, hi, unit)  value = byte × scale
    # units and scaling confirmed against the app's Parameter Settings screen (SM: 930 mV, 3000 ms, 8 µm, 3°)
    ("splice_voltage", "Splicing voltage", 2, 10, 10, 2250, "mV"),
    ("splice_time", "Splicing time", 3, 100, 100, 10000, "ms"),
    ("pre_voltage", "Pre-splice voltage", 4, 10, 10, 700, "mV"),
    ("pre_time", "Pre-splice time", 5, 10, 10, 1000, "ms"),
    ("clean_voltage", "Dust clean voltage", 6, 10, 10, 700, "mV"),
    ("clean_time", "Dust clean time", 7, 10, 10, 1000, "ms"),
    ("overlap", "Splicing overlap", 8, 1, 0, 100, "µm"),
    ("cleave_angle_max", "Cleave angle upper limit", 9, 0.1, 0, 10, "°"),
    ("focus_target", "Focus target value", 12, 1, 20, 70, ""),
    ("arc_cal_target", "ARC calibration target", 13, 1, 50, 200, ""),
]
# programs 0-7 in the order of the app's Fiber Type screen
PROGRAM_NAMES = ["SM", "MM", "DS", "NZ", "BIF", "CZ1", "G654E", "Auto"]
ENDFACE = {0: "Normal", 1: "Standard", 2: "Precise"}         # byte 10 (1 = Standard bench-verified; read only)
ALIGN = {0: "Core align", 1: "Cladding align"}                # byte 11 (1 = Cladding bench-verified; read only)
RING = 3499                                                   # record slots; the app wraps negative numbers


def parse_program(p: bytes) -> Optional[Dict[str, Any]]:
    if len(p) < 16:
        return None
    d = {"program": p[0], "mode_a": p[10], "mode_b": p[11], "byte15": p[15], "_raw": bytes(p[:16])}
    for key, _l, i, scale, _lo, _hi, _u in PROGRAM_FIELDS:
        d[key] = round(p[i] * scale, 1) if scale < 1 else p[i] * scale
    b = p[14]                                     # discharge center: bit 7 = sign, ±320
    d["discharge_center"] = 320 + (b & 0x7F) if not b & 0x80 else 320 - (b & 0x7F)
    return d


def program_payload(raw: bytes, changes: Dict[str, Any]) -> bytes:
    """16-byte write = the read block with ``changes`` applied (range-checked like the app)."""
    out = bytearray(raw[:16])
    for key, label, i, scale, lo, hi, _u in PROGRAM_FIELDS:
        if key in changes:
            v = float(changes[key])
            if not lo <= v <= hi:
                raise ValueError(f"{label} must be {lo}–{hi}")
            out[i] = int(round(v / scale)) & 0xFF
    if "discharge_center" in changes:
        c = int(changes["discharge_center"])
        if not 193 <= c <= 447:
            raise ValueError("Discharge center must be 193–447")
        out[14] = (c - 320) if c >= 320 else (0x80 | (320 - c))
    out[1] = 0                                     # the app always writes 0 here
    return bytes(out)


# ---- heater (HeatTimeAct) ----------------------------------------------------------------------------
SLEEVES = ["60 mm", "40 mm", "34 mm", "15 mm", "Customize"]


def parse_heater(p: bytes) -> Optional[Dict[str, Any]]:
    if len(p) < 8:
        return None
    return {"selected": p[0], "times": list(p[1:6]), "switch_on": p[6] == 0, "extra": p[7],
            "_raw": bytes(p[:8])}


def heater_payload(raw: bytes, selected=None, times=None, switch_on=None) -> bytes:
    out = bytearray(raw[:8])
    if selected is not None:
        out[0] = int(selected)
    if times is not None:
        for k, t in enumerate(times[:5]):
            if not 0 <= int(t) <= 255:
                raise ValueError("heat time must be 0–255")
            out[1 + k] = int(t)
    if switch_on is not None:
        out[6] = 0 if switch_on else 1
    return bytes(out)


# ---- language (LanguageSwitchAct) --------------------------------------------------------------------
def parse_language(p: bytes) -> Optional[Dict[str, Any]]:
    return {"code": p[7], "_raw": bytes(p[:14])} if len(p) >= 14 else None


def language_payload(raw: bytes, code: int) -> bytes:
    out = bytearray(raw[:14])
    out[7] = int(code) & 0xFF
    return bytes(out)
