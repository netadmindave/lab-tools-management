"""NKT Photonics SuperK COMPACT — pure-Python Interbus (no NKT DLL).

450–2400 nm supercontinuum, mostly invisible. The key switch and interlock are
hardware and cannot be bypassed from here (the interlock-disable register is
deliberately not exposed). Emission is left as it is on connect and on exit.

Register map (see the notebook): 0x30 emission, 0x31 mode, 0x32 interlock,
0x33 rep rate, 0x34 burst, 0x66 status, 0x27 flux (EVO-style, may be absent),
0x65 serial number (standard NKT module register — confirm on your unit).

Rep-rate and flux writes stay locked until ``confirm_register_format()`` has
been called, because the encoding of 0x33 is firmware specific.
"""
from __future__ import annotations

import struct
import time
from typing import Any, Dict, Optional, Tuple

from labtools.core.base import Device, DeviceError, Identity, SafetyError

REG_EMISSION, REG_MODE, REG_INTERLOCK = 0x30, 0x31, 0x32
REG_FREQUENCY, REG_BURST, REG_STATUS, REG_POWER = 0x33, 0x34, 0x66, 0x27
REG_MODULE_TYPE, REG_SERIAL = 0x61, 0x65
DEFAULT_DEST, DEFAULT_SOURCE = 0x0F, 0xA1
FREQ_MAX_HZ = 20_000

INTERLOCK_STATUS = {
    0x0000: "OFF — interlock circuit open", 0x0001: "waiting for interlock reset",
    0x0002: "OK", 0x1000: "power failure", 0x2000: "internal interlock",
    0x3000: "external-bus interlock", 0x4000: "door interlock", 0x5000: "key switch off",
    0xFF00: "interlock circuit failure",
}
#: 0x31 operating mode. The COMPACT product manual names the modes internal trigger, external trigger and
#: software burst; the notebook (generic SuperK map) called code 2 "external feedback". Code 2 unverified.
MODE_NAMES = {0: "internal trigger", 1: "external trigger", 2: "software burst"}
_FMT = {"u8": "<B", "u16": "<H", "u32": "<I", "i16": "<h", "i32": "<i"}
_RESP = {0: "not understood / not allowed", 1: "CRC error in our message", 2: "module busy",
         3: "write acknowledged", 8: "read datagram (data)"}
START, END = b"\x0D", b"\x0A"
_SPECIAL = (0x0A, 0x0D, 0x5E)


class InterbusError(DeviceError):
    pass


class InterbusTimeout(InterbusError):
    pass


def crc16_ccitt(data: bytes, crc: int = 0x0000) -> int:
    for b in data:
        crc ^= (b << 8)
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else (crc << 1) & 0xFFFF
    return crc


def stuff(data: bytearray) -> bytearray:
    out = bytearray()
    for b in data:
        if b in _SPECIAL:
            out += bytes((0x5E, b + 0x40))
        else:
            out.append(b)
    return out


def unstuff(data: bytearray) -> bytearray:
    out, i = bytearray(), 0
    while i < len(data):
        if data[i] == 0x5E and i + 1 < len(data):
            out.append(data[i + 1] - 0x40)
            i += 2
        else:
            out.append(data[i])
            i += 1
    return out


def build_telegram(dest: int, source: int, body: bytes) -> bytes:
    msg = bytearray([dest, source]) + bytearray(body)
    payload = msg + bytearray(struct.pack(">H", crc16_ccitt(bytes(msg))))
    return START + bytes(stuff(payload)) + END


class Interbus:
    def __init__(self, port=None, dest=DEFAULT_DEST, source=DEFAULT_SOURCE, baud=115200,
                 timeout=1.0, ser=None):
        if not (160 < source < 256):
            raise ValueError("source address must be 161..255")
        if ser is None:
            import serial
            ser = serial.Serial(port=port, baudrate=baud, timeout=timeout)
        self.ser, self.dest, self.source = ser, dest, source

    def close(self):
        try:
            self.ser.close()
        except Exception:
            pass

    def exchange(self, body: bytes) -> Tuple[int, bytes]:
        self.ser.reset_input_buffer()
        self.ser.write(build_telegram(self.dest, self.source, body))
        self.ser.read_until(START)
        raw = bytearray(self.ser.read_until(END))
        if not raw.endswith(END):
            raise InterbusTimeout(f"no/short response from module 0x{self.dest:02X}")
        raw = unstuff(raw[:-1])
        if len(raw) < 6:
            raise InterbusTimeout("response too short")
        if crc16_ccitt(bytes(raw)) != 0:
            raise InterbusError("response CRC mismatch")
        return raw[2], bytes(raw[4:-2])

    def read(self, reg: int) -> bytes:
        t, data = self.exchange(bytes((0x04, reg)))
        if t != 8:
            raise InterbusError(f"read 0x{reg:02X}: {_RESP.get(t, t)}")
        return data

    def write(self, reg: int, payload: bytes) -> None:
        t, _ = self.exchange(bytes((0x05, reg)) + bytes(payload))
        if t != 3:
            raise InterbusError(f"write 0x{reg:02X}: {_RESP.get(t, t)}")


def _opts():
    from labtools.core.base import Opt
    return (
        Opt("emission", "Emission", "Emission", "bool", lambda d: d.get_emission(),
            lambda d, v: d.set_emission(bool(v), confirm=True)),
        Opt("interlock", "Interlock", "Emission", "text", lambda d: d.interlock_status()[1]),
        Opt("reset_interlock", "Reset interlock", "Emission", "action", set=lambda d, v: d.reset_interlock()),
        Opt("mode", "Operating mode · 0x31", "Pulsing", "choice", lambda d: d.get_mode()[0],
            lambda d, v: d.set_mode(int(v)), choices=[(n, k) for k, n in MODE_NAMES.items()]),
        Opt("frequency_hz", "Repetition rate · 0x33", "Pulsing", "number", lambda d: d.get_frequency_hz(),
            lambda d, v: d.set_frequency_hz(float(v)), unit="Hz", lo=1, hi=FREQ_MAX_HZ,
            tip="Writes stay locked until the register format is confirmed in the Control tab"),
        Opt("burst", "Burst pulses · 0x34", "Pulsing", "int", lambda d: d.get_burst(), lambda d, v: d.set_burst(int(v)),
            lo=1, hi=65535),
        Opt("flux", "Power level · 0x27", "Pulsing", "number", lambda d: d.get_flux(), lambda d, v: d.set_flux(float(v)),
            unit="%", lo=0, hi=100),
        Opt("format_confirmed", "Register format confirmed", "Pulsing", "bool", lambda d: d.format_confirmed),
        Opt("status_bits", "Status bits · 0x66", "Status", "text", lambda d: d.status_bits().hex(" ")),
    )


class SuperKCompact(Device):
    KIND = "superk"
    LABEL = "NKT SuperK COMPACT"
    RESTORABLE = ("mode",)

    def options(self):
        return list(_opts())

    def __init__(self, port: Optional[str] = None, dest: int = DEFAULT_DEST,
                 source: int = DEFAULT_SOURCE, timeout: float = 1.0, ser=None,
                 emission_on_byte: int = 0x03, freq_dtype: str = "u32", freq_scale: float = 1.0,
                 force_off_on_connect: bool = False):
        super().__init__()
        self.bus = Interbus(port, dest, source, timeout=timeout, ser=ser)
        self.address = port or getattr(ser, "port", "")
        self.emission_on_byte = emission_on_byte
        self.freq_dtype = freq_dtype
        self.freq_scale = freq_scale
        self.format_confirmed = False      # rep-rate / flux writes unlocked?
        self.flux_supported: Optional[bool] = None
        if force_off_on_connect:
            try:
                self.set_emission(False)
            except InterbusError:
                pass

    def close(self) -> None:
        self.bus.close()

    def safe_state(self) -> None:
        try:
            self.set_emission(False)
        except Exception:
            pass

    # ---- typed register access (reads never change laser state) -----------------------
    def read_register(self, reg: int, dtype: str = "u8"):
        raw = self.bus.read(reg)
        if dtype == "raw":
            return raw
        if dtype == "str":
            return raw.split(b"\x00", 1)[0].decode("ascii", "replace")
        size = struct.calcsize(_FMT[dtype])
        return struct.unpack(_FMT[dtype], raw[:size])[0]

    def write_register(self, reg: int, value, dtype: str = "u8") -> None:
        self.bus.write(reg, struct.pack(_FMT[dtype], value))

    def identify(self) -> Identity:
        serial = ""
        try:
            serial = self.read_register(REG_SERIAL, "str").strip()
        except InterbusError:
            pass
        mtype = ""
        try:
            mtype = f"0x{self.read_register(REG_MODULE_TYPE, 'u8'):02X}"
        except InterbusError:
            pass
        return Identity(self.KIND, model="SuperK COMPACT", serial=serial,
                        raw=f"module type {mtype}", extra={"module_type": mtype})

    # ---- emission ---------------------------------------------------------------------------
    def get_emission(self) -> bool:
        return self.read_register(REG_EMISSION, "u8") != 0

    def set_emission(self, on: bool, confirm: bool = False) -> bool:
        if not on:
            self.write_register(REG_EMISSION, 0x00, "u8")
            return False
        if not confirm:
            raise SafetyError("set_emission(True) requires confirm=True (goggles, beam path)")
        ok, msg = self.interlock_status()
        if not ok:
            raise SafetyError(f"interlock not satisfied: {msg}")
        self.write_register(REG_EMISSION, self.emission_on_byte, "u8")
        time.sleep(0.2)
        if not self.get_emission():
            self.write_register(REG_EMISSION, 0x00, "u8")
            other = 0x02 if self.emission_on_byte == 0x03 else 0x03
            raise DeviceError(f"emission did not engage with ON byte 0x{self.emission_on_byte:02X}; "
                              f"left OFF — try emission_on_byte=0x{other:02X}")
        return True

    # ---- interlock / mode ---------------------------------------------------------------------
    def interlock_status(self) -> Tuple[bool, str]:
        v = self.read_register(REG_INTERLOCK, "u16")
        return v == 0x0002, INTERLOCK_STATUS.get(v, f"unknown (0x{v:04X})")

    def reset_interlock(self) -> Tuple[bool, str]:
        self.write_register(REG_INTERLOCK, 0x01, "u8")
        time.sleep(0.2)
        return self.interlock_status()

    def get_mode(self) -> Tuple[int, str]:
        v = self.read_register(REG_MODE, "u8")
        return v, MODE_NAMES.get(v, f"unknown ({v})")

    def set_mode(self, mode) -> Tuple[int, str]:
        if isinstance(mode, (list, tuple)):
            mode = mode[0]
        if int(mode) not in MODE_NAMES:
            raise ValueError("mode must be 0, 1 or 2")
        self.write_register(REG_MODE, int(mode), "u8")
        return self.get_mode()

    # ---- rep rate / burst / flux (writes locked until format confirmed) -------------------------
    def confirm_register_format(self, freq_dtype: str = "u32", freq_scale: float = 1.0,
                                flux_supported: bool = True) -> None:
        """Call after checking 0x33/0x27 against the SDK register file (device S024)."""
        self.freq_dtype, self.freq_scale = freq_dtype, freq_scale
        self.flux_supported = flux_supported
        self.format_confirmed = True

    def get_frequency_hz(self) -> float:
        return self.read_register(REG_FREQUENCY, self.freq_dtype) / self.freq_scale

    def set_frequency_hz(self, hz: float) -> float:
        if not self.format_confirmed:
            raise SafetyError("rep-rate writes are locked until confirm_register_format()")
        if not (0 < hz <= FREQ_MAX_HZ):
            raise SafetyError(f"rep rate must be in (0, {FREQ_MAX_HZ}] Hz")
        self.write_register(REG_FREQUENCY, int(round(hz * self.freq_scale)), self.freq_dtype)
        return self.get_frequency_hz()

    def get_burst(self) -> int:
        return self.read_register(REG_BURST, "u16")

    def set_burst(self, n: int) -> int:
        if not self.format_confirmed:
            raise SafetyError("burst writes are locked until confirm_register_format()")
        self.write_register(REG_BURST, int(n), "u16")
        return self.get_burst()

    def get_flux(self) -> float:
        return self.read_register(REG_POWER, "u16") / 10.0

    def set_flux(self, percent: float) -> float:
        if not self.format_confirmed or self.flux_supported is False:
            raise SafetyError("flux writes are locked (format unconfirmed or 0x27 unsupported)")
        if not (0 <= percent <= 100):
            raise SafetyError("flux must be 0–100 %")
        self.write_register(REG_POWER, int(round(percent * 10)), "u16")
        return self.get_flux()

    def status_bits(self) -> bytes:
        return self.bus.read(REG_STATUS)

    def dump_registers(self, start: int = 0x30, end: int = 0x3A):
        rows = []
        for reg in range(start, end + 1):
            try:
                raw = self.bus.read(reg)
            except InterbusError as e:
                rows.append({"reg": reg, "error": str(e)})
                continue
            rows.append({"reg": reg, "bytes": raw.hex(" "),
                         "u8": raw[0] if raw else None,
                         "u16": struct.unpack("<H", raw[:2])[0] if len(raw) >= 2 else None,
                         "u32": struct.unpack("<I", raw[:4])[0] if len(raw) >= 4 else None})
        return rows

    # ---- status --------------------------------------------------------------------------------
    def status(self) -> Dict[str, Any]:
        ok, msg = self.interlock_status()
        out: Dict[str, Any] = {"emission": self.get_emission(), "interlock_ok": ok,
                               "interlock": msg, "mode": self.get_mode()[1]}
        for key, fn in (("frequency_hz", self.get_frequency_hz), ("burst", self.get_burst),
                        ("flux_percent", self.get_flux)):
            try:
                out[key] = fn()
            except InterbusError:
                out[key] = None
        out["format_confirmed"] = self.format_confirmed
        return out

    poll = status

    def snapshot(self) -> Dict[str, Any]:
        s = self.status()
        s["mode"] = self.get_mode()[0]
        return s


def scan_modules(port=None, ser=None, candidates=(0x01, 0x0F, 0x10, 0x60, 0x61),
                 timeout: float = 0.4):
    """Read-only Interbus scan: which addresses answer a read of 0x30."""
    found = []
    for addr in candidates:
        bus = Interbus(port, addr, timeout=timeout, ser=ser)
        try:
            bus.read(REG_EMISSION)
            found.append(addr)
        except InterbusError:
            pass
        finally:
            if ser is None:
                bus.close()
    return found
