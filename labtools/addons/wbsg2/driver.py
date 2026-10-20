"""BG7TBL WB-SG2-20G signal generator (FTDI serial, 9600 baud, $X...* commands).

Cautions carried over from the notebook:
* never send ``$B`` (baud change) or ``$BP...`` — they hang the link
* contrast ``$C`` must be 00–63 (64+ turns the LCD white; recover with $C45*)
* frequency fields must be exact digit counts
* output on/off and modulation are front-panel only (key emulation)
* the 10 MHz reference switches to EXT by itself when a reference is present ($A* shows REF EXT/INT)
"""
from __future__ import annotations

import re
import time
from typing import Any, Dict, Optional

from labtools.core.base import Device, Identity, SafetyError

CH1_RANGE = (1, 250_000_000)
CH2_RANGE = (10_000_000, 20_000_000_000)
POWER_RANGE = (0, 31)


def _opts():
    from labtools.core.base import Opt

    def st(key):
        return lambda d: d.status().get(key)
    return (
        Opt("ch1_hz", "CH1 frequency", "Channels", "number", st("ch1_hz"), lambda d, v: d.set_ch1_hz(int(round(v))),
            unit="Hz", lo=CH1_RANGE[0], hi=CH1_RANGE[1]),
        Opt("ch1_out", "CH1 output", "Channels", "text", st("ch1_out")),
        Opt("ch2_hz", "CH2 frequency", "Channels", "number", st("ch2_hz"), lambda d, v: d.set_ch2_hz(int(round(v))),
            unit="Hz", lo=CH2_RANGE[0], hi=CH2_RANGE[1]),
        Opt("ch2_out", "CH2 output", "Channels", "text", st("ch2_out")),
        Opt("power", "CH2 power level", "Channels", "int", lambda d: d.last_power, lambda d, v: d.set_power(int(v)),
            lo=POWER_RANGE[0], hi=POWER_RANGE[1],
            tip="0–31; the generator has no power query, so this shows the last value sent"),
        Opt("ref", "10 MHz reference", "Reference & status", "text", st("ref"),
            tip="Switches to EXT by itself when a 10 MHz reference is connected"),
        Opt("pll", "PLL", "Reference & status", "text", st("pll")),
        Opt("mod", "Modulation", "Reference & status", "text", st("mod")),
        Opt("contrast", "LCD contrast", "System", "int", None, lambda d, v: d.set_contrast(int(v)), lo=0, hi=63),
        Opt("exit_sweep", "Exit sweep", "System", "action", set=lambda d, v: d.exit_sweep()),
        Opt("save_eeprom", "Save to EEPROM", "System", "action", set=lambda d, v: d.save_eeprom()),
        Opt("key_mode", "Key: MODE", "Front-panel keys", "action", set=lambda d, v: d.key("mode")),
        Opt("key_enter", "Key: ENTER", "Front-panel keys", "action", set=lambda d, v: d.key("enter")),
        Opt("key_up", "Key: ▲", "Front-panel keys", "action", set=lambda d, v: d.key("up")),
        Opt("key_down", "Key: ▼", "Front-panel keys", "action", set=lambda d, v: d.key("down")),
        Opt("key_left", "Key: ◀", "Front-panel keys", "action", set=lambda d, v: d.key("left")),
        Opt("key_right", "Key: ▶", "Front-panel keys", "action", set=lambda d, v: d.key("right")),
    )


class WBSG2(Device):
    KIND = "wbsg2"
    LABEL = "BG7TBL WB-SG2-20G"
    RESTORABLE = ("ch1_hz", "ch2_hz")
    REFERENCE = "auto"

    def options(self):
        return list(_opts())

    def __init__(self, port: Optional[str] = None, baudrate: int = 9600, timeout: float = 1.0,
                 ser=None, cmd_delay: float = 0.3):
        super().__init__()
        if ser is None:
            import serial
            ser = serial.Serial(port=port, baudrate=baudrate, timeout=timeout)
            ser.reset_input_buffer()
            ser.reset_output_buffer()
            time.sleep(0.2)
        self.ser = ser
        self.address = port or getattr(ser, "port", "")
        self.cmd_delay = cmd_delay
        self.last_power: Optional[int] = None

    def close(self) -> None:
        try:
            self.ser.close()
        except Exception:
            pass

    _FORBIDDEN = re.compile(r"^\$(B|BP)", re.I)

    def send(self, cmd: str, delay: Optional[float] = None) -> str:
        if not cmd.startswith("$"):
            cmd = "$" + cmd
        if not cmd.endswith("*"):
            cmd += "*"
        if self._FORBIDDEN.match(cmd):
            raise SafetyError("$B / $BP can hang the link until power-cycle; refused")
        with self._lock:
            self.ser.reset_input_buffer()
            self.ser.write(cmd.encode("ascii"))
            time.sleep(self.cmd_delay if delay is None else delay)
            raw = self.ser.read(self.ser.in_waiting or 256)
            return raw.decode("ascii", errors="replace").strip()

    # ---- status ---------------------------------------------------------------------------
    def status(self) -> Dict[str, Any]:
        raw = self.send("$A*")
        s: Dict[str, Any] = {"raw": raw}
        m = re.search(r"CH1 (\d+)Hz,OUT (ON|OFF)", raw)
        if m: s["ch1_hz"], s["ch1_out"] = int(m.group(1)), m.group(2)
        m = re.search(r"CH2 (\d+)\*?Hz,OUT (ON|OFF)", raw)
        if m: s["ch2_hz"], s["ch2_out"] = int(m.group(1)), m.group(2)
        for key, pat in (("mod", r"MOD (ON|OFF)"), ("pll", r"PLL (LOCK|UNLOCK)"),
                         ("ref", r"REF (EXT|INT)")):
            m = re.search(pat, raw)
            if m: s[key] = m.group(1)
        return s

    def identify(self) -> Identity:
        s = self.status()
        ok = "ch1_hz" in s
        return Identity(self.KIND, model="WB-SG2-20G" if ok else "",
                        serial=getattr(self.ser, "serial_number", "") or "", raw=s.get("raw", ""))

    # ---- frequency -----------------------------------------------------------------------------
    def set_ch1_hz(self, hz: int) -> Optional[int]:
        hz = int(hz)
        if not (CH1_RANGE[0] <= hz <= CH1_RANGE[1]):
            raise SafetyError(f"CH1 {hz} Hz outside {CH1_RANGE}")
        r = self.send(f"$F1{hz:010d}*")
        m = re.search(r"CH1 (\d+)Hz", r)
        return int(m.group(1)) if m else None

    def set_ch2_hz(self, hz: int) -> Optional[int]:
        hz = int(hz)
        if not (CH2_RANGE[0] <= hz <= CH2_RANGE[1]):
            raise SafetyError(f"CH2 {hz} Hz outside {CH2_RANGE}")
        r = self.send(f"$F2{hz:011d}*")
        m = re.search(r"CH2 (\d+)Hz", r)
        return int(m.group(1)) if m else None

    def set_power(self, level: int) -> Optional[int]:
        level = int(level)
        if not (POWER_RANGE[0] <= level <= POWER_RANGE[1]):
            raise SafetyError(f"power level {level} outside {POWER_RANGE}")
        r = self.send(f"$P{level:02d}*")
        m = re.search(r"SET PWR (\d+) POK", r)
        if m:
            self.last_power = int(m.group(1))
        return self.last_power

    def set_ch1_sweep(self, start_hz, stop_hz, point):
        return self.send(f"$W3{int(start_hz):010d}{int(stop_hz):010d}{int(point):010d}*", 0.5)

    def set_ch2_sweep(self, start_hz, stop_hz, point):
        return self.send(f"$W4{int(start_hz):011d}{int(stop_hz):011d}{int(point):011d}*", 0.5)

    def exit_sweep(self): return self.send("$N*")

    # ---- keys / system -------------------------------------------------------------------------
    def key(self, name: str) -> str:
        code = {"up": "U", "down": "D", "left": "L", "right": "R", "mode": "N", "enter": "S"}[name]
        return self.send(f"${code}*")

    def save_eeprom(self): return self.send("$S*")

    def set_contrast(self, level: int = 45):
        if not (0 <= int(level) <= 63):
            raise SafetyError("contrast must be 0–63 (64+ turns the LCD white)")
        return self.send(f"$C{int(level):02d}*")

    # ---- snapshot -----------------------------------------------------------------------------
    def snapshot(self) -> Dict[str, Any]:
        s = self.status()
        s["power_level_sent"] = self.last_power
        return s

    poll = snapshot

    def _setter_for(self, key):
        return {"ch1_hz": self.set_ch1_hz, "ch2_hz": self.set_ch2_hz}.get(key)
