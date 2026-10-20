"""Thorlabs PM100USB optical power meter (USB-TMC, SCPI).

Standard PM100-series commands: MEAS:POW?, SENS:CORR:WAV, SENS:POW:RANG:AUTO, SENS:AVER:COUN,
SENS:CORR:COLL:ZERO:INIT, SENS:POW:UNIT, INP:PDI:FILT:LPAS:STAT, SYST:SENS:IDN?.
Power is always returned in watts here, whatever unit the console displays.
"""
from __future__ import annotations

import math
import time
from typing import Any, Dict, Optional

from labtools.core.base import Device, DeviceError, Identity, Opt
from labtools.core.visaio import VisaInstrument

OPTIONS = (
    Opt("wavelength_nm", "Wavelength correction", "Sensor", "number", "SENS:CORR:WAV?", "SENS:CORR:WAV {v}",
        unit="nm", lo=200, hi=1800, tip="The sensor's responsivity is corrected for this wavelength"),
    Opt("autorange", "Auto range", "Range", "bool", "SENS:POW:RANG:AUTO?", "SENS:POW:RANG:AUTO {v}"),
    Opt("range_w", "Range (upper)", "Range", "number", "SENS:POW:RANG:UPP?", "SENS:POW:RANG:UPP {v}", unit="W"),
    Opt("averages", "Averaging (≈ 3 ms each)", "Measurement", "int", "SENS:AVER:COUN?", "SENS:AVER:COUN {v}",
        lo=1, hi=10000),
    Opt("display_unit", "Display unit", "Measurement", "choice", "SENS:POW:UNIT?", "SENS:POW:UNIT {v}",
        choices=[("W", "W"), ("dBm", "DBM")]),
    Opt("bandwidth_low", "Photodiode bandwidth limit (low)", "Measurement", "bool", "INP:PDI:FILT:LPAS:STAT?",
        "INP:PDI:FILT:LPAS:STAT {v}", tip="On = 15 Hz low-pass (quieter), off = full bandwidth"),
    Opt("zero", "Zero (dark)", "Measurement", "action", set="SENS:CORR:COLL:ZERO:INIT",
        tip="Cover the sensor first"),
)


def _f(s) -> Optional[float]:
    try:
        return float(str(s).strip())
    except (TypeError, ValueError):
        return None


class PM100USB(Device):
    KIND = "pm100usb"
    LABEL = "Thorlabs PM100USB"
    RESTORABLE = ("wavelength_nm", "autorange", "averages")
    OPTIONS = OPTIONS

    def __init__(self, resource: Optional[str] = None, inst=None, timeout_ms: int = 3000):
        super().__init__()
        self.io = VisaInstrument(resource, inst=inst, timeout_ms=timeout_ms)
        self.address = self.io.resource

    def close(self) -> None:
        self.io.close()

    def q(self, c, timeout_ms=None):
        return self.io.query(c) if timeout_ms is None else self.io.try_query(c, timeout_ms)

    def w(self, c):
        """Write, then read the error queue: the meter ignores a refused setting silently otherwise
        (e.g. a wavelength outside the head's range)."""
        self.io.write(c)
        err = (self.io.try_query("SYST:ERR?", 1500) or "").strip()
        if err and not err.startswith(("0", "+0")):
            raise DeviceError(f"PM100USB refused '{c}': {err}")

    def identify(self) -> Identity:
        raw = self.io.try_query("*IDN?", 3000) or ""
        p = [x.strip() for x in raw.split(",")]
        sensor = self.io.try_query("SYST:SENS:IDN?", 2000) or ""
        return Identity(self.KIND, model=p[1] if len(p) > 1 else "PM100USB", serial=p[2] if len(p) > 2 else "",
                        firmware=p[3] if len(p) > 3 else "", raw=raw, extra={"sensor": sensor.strip()})

    # ---- measurement ----------------------------------------------------------------------------------
    def read_power_w(self) -> Optional[float]:
        v = _f(self.q("MEAS:POW?"))
        if v is None:
            return None
        unit = (self.io.try_query("SENS:POW:UNIT?", 1000) or "W").strip().upper()
        return 10 ** (v / 10) * 1e-3 if unit.startswith("DBM") else v

    def get_wavelength_nm(self) -> Optional[float]: return _f(self.q("SENS:CORR:WAV?"))
    def set_wavelength_nm(self, nm: float): self.w(f"SENS:CORR:WAV {float(nm):.3f}")
    def get_autorange(self) -> Optional[bool]:
        r = self.io.try_query("SENS:POW:RANG:AUTO?", 1500)
        return None if r is None else r.strip() in ("1", "ON")
    def set_autorange(self, on: bool): self.w(f"SENS:POW:RANG:AUTO {'ON' if on else 'OFF'}")
    def get_range_w(self) -> Optional[float]: return _f(self.q("SENS:POW:RANG:UPP?"))
    def get_averages(self) -> Optional[int]:
        v = _f(self.q("SENS:AVER:COUN?"))
        return int(v) if v is not None else None
    def set_averages(self, n: int): self.w(f"SENS:AVER:COUN {int(n)}")

    def zero(self, wait_s: float = 10.0) -> bool:
        """Dark zero: cover the sensor first. Returns True when the console reports it finished."""
        self.w("SENS:CORR:COLL:ZERO:INIT")
        t_end = time.time() + wait_s
        while time.time() < t_end:
            st = self.io.try_query("SENS:CORR:COLL:ZERO:STAT?", 1000)
            if st is not None and st.strip() in ("0", "OFF"):
                return True
            time.sleep(0.2)
        return False

    # ---- head (sensor) ---------------------------------------------------------------------------------
    def sensor(self) -> Dict[str, Any]:
        """SYST:SENS:IDN? → name, serial, calibration date, type, subtype, flags; plus the head's wavelength
        and power-range limits (queried with MIN / MAX, standard SCPI)."""
        raw = (self.io.try_query("SYST:SENS:IDN?", 2000) or "").strip()
        p = [x.strip() for x in raw.split(",")]
        d = {"raw": raw, "name": p[0] if p else "", "serial": p[1] if len(p) > 1 else "",
             "cal_date": p[2] if len(p) > 2 else "", "type": p[3] if len(p) > 3 else "",
             "subtype": p[4] if len(p) > 4 else "", "flags": p[5] if len(p) > 5 else ""}
        for key, cmd in (("wl_min", "SENS:CORR:WAV? MIN"), ("wl_max", "SENS:CORR:WAV? MAX"),
                         ("range_min", "SENS:POW:RANG:UPP? MIN"), ("range_max", "SENS:POW:RANG:UPP? MAX")):
            d[key] = _f(self.io.try_query(cmd, 1500))
        return d

    def ranges(self, sensor: Optional[Dict[str, Any]] = None):
        """The head's power ranges, largest first: decades from its maximum range down to its minimum."""
        s = sensor or self.sensor()
        hi, lo = s.get("range_max"), s.get("range_min")
        if not hi or not lo or hi <= 0 or lo <= 0:
            return []
        out, r = [], hi
        while r >= lo * 0.999 and len(out) < 14:
            out.append(r)
            r /= 10
        return out

    def set_range_w(self, upper_w: float):
        self.set_autorange(False)
        self.w(f"SENS:POW:RANG:UPP {float(upper_w):.6E}")

    _sensor_cache: Optional[Dict[str, Any]] = None
    _sensor_t = 0.0

    def poll(self) -> Dict[str, Any]:
        """Each value read on its own: a query one head doesn't support must not hide the power reading."""
        d: Dict[str, Any] = {}
        for key, fn in (("power_w", self.read_power_w), ("wavelength_nm", self.get_wavelength_nm),
                        ("autorange", self.get_autorange), ("range_w", self.get_range_w)):
            try:
                d[key] = fn()
            except Exception:
                d[key] = None
        p = d["power_w"]
        d["power_dbm"] = 10 * math.log10(p / 1e-3) if p and p > 0 else None
        if self._sensor_cache is None or time.time() - self._sensor_t > 5:      # notices a head swap
            try:
                self._sensor_cache, self._sensor_t = self.sensor(), time.time()
            except Exception:
                pass
        d["sensor"] = self._sensor_cache
        return d

    def snapshot(self) -> Dict[str, Any]:
        d = self.poll()
        d["averages"] = self.get_averages()
        return d
