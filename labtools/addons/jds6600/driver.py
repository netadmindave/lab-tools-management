"""Koolertron GH-CJDS66 (JDS6600-family) two-channel DDS function generator.

USB CH340 serial, 115200 8N1, ASCII register protocol (terminator LF):

    read   :r<reg>=0.          reply  :r<reg>=<data>.
    write  :w<reg>=<data>.     reply  :ok

Register map and encodings follow on1arf/jds6600_python (the protocol is not
officially documented). Verify the phase register on your unit before relying on it.

Safety: connecting changes nothing. ``restore()`` never switches outputs on.
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Tuple

from labtools.core.base import Device, DeviceError, Identity, SafetyError

WAVEFORMS = ("sine", "square", "pulse", "triangle", "partial sine", "cmos", "dc", "half-wave",
             "full-wave", "pos-ladder", "neg-ladder", "noise", "exp-rise", "exp-decay",
             "multi-tone", "sinc", "lorenz")
#: frequency unit index -> Hz per unit (register value is freq/unit*100)
FREQ_UNITS = {0: 1.0, 1: 1.0, 2: 1.0, 3: 1e-3, 4: 1e-6}   # index 1/2 (kHz/MHz) only change the display
AMPLITUDE_MAX_V = 20.0
OFFSET_RANGE_V = (-9.99, 9.99)

REG = {"type": 0, "serial": 1, "enable": 20, "wave1": 21, "wave2": 22, "freq1": 23, "freq2": 24,
       "amp1": 25, "amp2": 26, "off1": 27, "off2": 28, "duty1": 29, "duty2": 30, "phase": 31,
       "mode": 33, "meas_coupling": 36, "meas_gate": 37, "meas_mode": 38,
       "meas_freq_lo": 81, "meas_freq_hi": 82, "meas_period": 85, "meas_duty": 86}


def _ch_opts(ch):
    from labtools.core.base import Opt
    g = f"CH{ch}"
    return [
        Opt(f"ch{ch}_on", "Output", g, "bool", lambda d: d.outputs()[ch - 1], lambda d, v: d.set_output(ch, bool(v))),
        Opt(f"ch{ch}_waveform", "Waveform", g, "choice", lambda d: d.waveform(ch), lambda d, v: d.set_waveform(ch, v),
            choices=list(WAVEFORMS)),
        Opt(f"ch{ch}_freq_hz", "Frequency", g, "number", lambda d: d.frequency_hz(ch),
            lambda d, v: d.set_frequency_hz(ch, float(v)), unit="Hz", lo=0, hi=60e6),
        Opt(f"ch{ch}_amplitude_v", "Amplitude (pk-pk)", g, "number", lambda d: d.amplitude_v(ch),
            lambda d, v: d.set_amplitude_v(ch, float(v)), unit="V", lo=0, hi=AMPLITUDE_MAX_V),
        Opt(f"ch{ch}_offset_v", "Offset", g, "number", lambda d: d.offset_v(ch), lambda d, v: d.set_offset_v(ch, float(v)),
            unit="V", lo=OFFSET_RANGE_V[0], hi=OFFSET_RANGE_V[1]),
        Opt(f"ch{ch}_duty_pct", "Duty cycle", g, "number", lambda d: d.duty_pct(ch),
            lambda d, v: d.set_duty_pct(ch, float(v)), unit="%", lo=0, hi=99.9),
    ]


def _opts():
    from labtools.core.base import Opt
    return _ch_opts(1) + _ch_opts(2) + [
        Opt("phase_deg", "CH2 phase vs CH1", "Both channels", "number", lambda d: d.phase_deg(),
            lambda d, v: d.set_phase_deg(float(v)), unit="°", lo=0, hi=360),
        Opt("meas_freq", "Counter frequency (MEASURE mode)", "Counter", "number",
            lambda d: d.measure().get("freq_hz"), unit="Hz"),
        Opt("meas_period", "Counter period", "Counter", "number", lambda d: d.measure().get("period_s"), unit="s"),
        Opt("meas_duty", "Counter duty", "Counter", "number", lambda d: d.measure().get("duty_pct"), unit="%"),
    ]


class JDS6600(Device):
    KIND = "jds6600"
    LABEL = "Koolertron GH-CJDS66 function generator"
    RESTORABLE = ("ch1_waveform", "ch2_waveform", "ch1_freq_hz", "ch2_freq_hz", "ch1_amplitude_v",
                  "ch2_amplitude_v", "ch1_offset_v", "ch2_offset_v", "ch1_duty_pct", "ch2_duty_pct",
                  "phase_deg")

    def options(self):
        return _opts()

    def __init__(self, port: Optional[str] = None, ser=None, timeout: float = 1.0):
        super().__init__()
        if ser is None:
            import serial
            ser = serial.Serial(port=port, baudrate=115200, timeout=timeout)
            time.sleep(0.1)
        self.ser = ser
        self.address = port or getattr(ser, "port", "")
        self.max_freq_hz = 60e6

    def close(self) -> None:
        try:
            self.ser.close()
        except Exception:
            pass

    # ---- protocol ---------------------------------------------------------------------------
    def _readline(self, timeout: float = 1.0) -> str:
        end = time.time() + timeout
        buf = b""
        while time.time() < end:
            n = self.ser.in_waiting
            if n:
                buf += self.ser.read(n)
                if buf.endswith(b"\n"):
                    break
            else:
                time.sleep(0.003)
        return buf.decode("ascii", "replace").strip()

    def read_reg(self, reg: int) -> str:
        with self._lock:
            self.ser.reset_input_buffer()
            self.ser.write(f":r{reg:02d}=0.\n".encode("ascii"))
            r = self._readline()
        head = f":r{reg:02d}="
        if not r.startswith(head):
            raise DeviceError(f"JDS6600 reg {reg}: unexpected reply {r!r}")
        return r[len(head):].rstrip(".")

    def write_reg(self, reg: int, value: str) -> None:
        with self._lock:
            self.ser.reset_input_buffer()
            self.ser.write(f":w{reg:02d}={value}.\n".encode("ascii"))
            r = self._readline()
        if r != ":ok":
            raise DeviceError(f"JDS6600 write reg {reg}={value}: reply {r!r}")

    def _ints(self, reg: int) -> List[int]:
        return [int(x) for x in self.read_reg(reg).split(",") if x.strip() != ""]

    # ---- identity -----------------------------------------------------------------------------
    def identify(self) -> Identity:
        t = self._ints(REG["type"])[0]
        sn = self.read_reg(REG["serial"])
        self.max_freq_hz = t * 1e6 if t else 60e6
        return Identity(self.KIND, model=f"JDS6600-{t}M (GH-CJDS66)", serial=sn, raw=f"type {t} sn {sn}")

    # ---- outputs ------------------------------------------------------------------------------
    def outputs(self) -> Tuple[bool, bool]:
        v = self._ints(REG["enable"])
        return bool(v[0]), bool(v[1] if len(v) > 1 else 0)

    def set_outputs(self, ch1: bool, ch2: bool) -> None:
        self.write_reg(REG["enable"], f"{int(bool(ch1))},{int(bool(ch2))}")

    def set_output(self, ch: int, on: bool) -> None:
        a, b = self.outputs()
        if ch == 1:
            a = on
        else:
            b = on
        self.set_outputs(a, b)

    # ---- per-channel settings --------------------------------------------------------------------
    @staticmethod
    def _ch(ch: int) -> int:
        if ch not in (1, 2):
            raise ValueError("channel must be 1 or 2")
        return ch - 1

    def waveform(self, ch: int) -> str:
        i = self._ints(REG["wave1"] + self._ch(ch))[0]
        return WAVEFORMS[i] if i < len(WAVEFORMS) else f"arb{i - 100:02d}"

    def set_waveform(self, ch: int, name) -> None:
        if isinstance(name, int):
            i = name
        else:
            n = str(name).lower()
            if n.startswith("arb"):
                i = 100 + int(n[3:])
            else:
                i = WAVEFORMS.index(n)
        self.write_reg(REG["wave1"] + self._ch(ch), str(i))

    def frequency_hz(self, ch: int) -> float:
        v = self._ints(REG["freq1"] + self._ch(ch))
        return v[0] / 100.0 * FREQ_UNITS.get(v[1] if len(v) > 1 else 0, 1.0)

    def set_frequency_hz(self, ch: int, hz: float) -> None:
        hz = float(hz)
        if not (0 <= hz <= self.max_freq_hz):
            raise SafetyError(f"frequency {hz} Hz outside 0–{self.max_freq_hz/1e6:g} MHz")
        unit = 0
        if hz < 80e3 and abs(round(hz * 100) - hz * 100) > 1e-6:
            unit = 3                                   # mHz unit keeps sub-0.01 Hz resolution
        self.write_reg(REG["freq1"] + self._ch(ch), f"{int(round(hz * 100 / FREQ_UNITS[unit]))},{unit}")

    def amplitude_v(self, ch: int) -> float:
        return self._ints(REG["amp1"] + self._ch(ch))[0] / 1000.0

    def set_amplitude_v(self, ch: int, vpp: float) -> None:
        if not (0 <= vpp <= AMPLITUDE_MAX_V):
            raise SafetyError(f"amplitude {vpp} Vpp outside 0–{AMPLITUDE_MAX_V} V")
        self.write_reg(REG["amp1"] + self._ch(ch), str(int(round(vpp * 1000))))

    def offset_v(self, ch: int) -> float:
        return (self._ints(REG["off1"] + self._ch(ch))[0] - 1000) / 100.0

    def set_offset_v(self, ch: int, v: float) -> None:
        if not (OFFSET_RANGE_V[0] <= v <= OFFSET_RANGE_V[1]):
            raise SafetyError(f"offset {v} V outside {OFFSET_RANGE_V}")
        self.write_reg(REG["off1"] + self._ch(ch), str(int(round(v * 100)) + 1000))

    def duty_pct(self, ch: int) -> float:
        return self._ints(REG["duty1"] + self._ch(ch))[0] / 10.0

    def set_duty_pct(self, ch: int, pct: float) -> None:
        if not (0 <= pct <= 100):
            raise ValueError("duty must be 0–100 %")
        self.write_reg(REG["duty1"] + self._ch(ch), str(int(round(pct * 10))))

    def phase_deg(self) -> float:
        return self._ints(REG["phase"])[0] / 10.0

    def set_phase_deg(self, deg: float) -> None:
        """CH2 phase relative to CH1, 0–360°."""
        self.write_reg(REG["phase"], str(int(round((float(deg) % 360.0) * 10))))

    # ---- frequency counter (EXT IN) ----------------------------------------------------------------
    def measure(self) -> Dict[str, Optional[float]]:
        """Read the built-in counter (only meaningful in MEASURE mode on the front panel)."""
        out: Dict[str, Optional[float]] = {}
        try:
            out["freq_hz"] = self._ints(REG["meas_freq_hi"])[0] / 1000.0
            out["period_s"] = self._ints(REG["meas_period"])[0] * 1e-8
            out["duty_pct"] = self._ints(REG["meas_duty"])[0] / 10.0
        except DeviceError:
            pass
        return out

    # ---- snapshot / restore -------------------------------------------------------------------------
    def snapshot(self) -> Dict[str, Any]:
        o1, o2 = self.outputs()
        s: Dict[str, Any] = {"ch1_on": o1, "ch2_on": o2, "phase_deg": self.phase_deg()}
        for ch in (1, 2):
            s[f"ch{ch}_waveform"] = self.waveform(ch)
            s[f"ch{ch}_freq_hz"] = self.frequency_hz(ch)
            s[f"ch{ch}_amplitude_v"] = self.amplitude_v(ch)
            s[f"ch{ch}_offset_v"] = self.offset_v(ch)
            s[f"ch{ch}_duty_pct"] = self.duty_pct(ch)
        return s

    poll = snapshot

    def _setter_for(self, key):
        if key == "phase_deg":
            return self.set_phase_deg
        ch = int(key[2])
        name = key[4:]
        fn = {"waveform": self.set_waveform, "freq_hz": self.set_frequency_hz,
              "amplitude_v": self.set_amplitude_v, "offset_v": self.set_offset_v,
              "duty_pct": self.set_duty_pct}.get(name)
        return (lambda v: fn(ch, v)) if fn else None
