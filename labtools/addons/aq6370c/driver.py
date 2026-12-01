"""Yokogawa AQ6370C optical spectrum analyzer (GPIB, SCPI).

Connect to the GP-IB1 (left rear) port. Wavelengths are returned in metres.
"""
from __future__ import annotations

import time
from typing import Any, Dict, Optional, Tuple

import numpy as np

from labtools.core.base import Device, DeviceError, Identity, Opt
from labtools.core.visaio import VisaInstrument

SENSITIVITIES = ("NHLD", "NAUT", "MID", "HIGH1", "HIGH2", "HIGH3")
RESOLUTIONS_NM = (0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0)
_NM = 1e-9

OPTIONS = (
    # wavelength axis
    Opt("center_nm", "Center", "Wavelength", "number", ":SENS:WAV:CENT?", ":SENS:WAV:CENT {v}M", unit="nm",
        scale=_NM, lo=600, hi=1700),
    Opt("span_nm", "Span", "Wavelength", "number", ":SENS:WAV:SPAN?", ":SENS:WAV:SPAN {v}M", unit="nm",
        scale=_NM, lo=0, hi=1100),
    Opt("start_nm", "Start", "Wavelength", "number", ":SENS:WAV:STAR?", ":SENS:WAV:STAR {v}M", unit="nm",
        scale=_NM, lo=600, hi=1700),
    Opt("stop_nm", "Stop", "Wavelength", "number", ":SENS:WAV:STOP?", ":SENS:WAV:STOP {v}M", unit="nm",
        scale=_NM, lo=600, hi=1700),
    Opt("x_unit", "Horizontal scale", "Wavelength", "choice", ":UNIT:X?", ":UNIT:X {v}",
        choices=[("wavelength (nm)", "WAV"), ("frequency (THz)", "FREQ")], indexed=True),
    Opt("medium", "Wavelength in", "Wavelength", "choice", ":SENS:CORR:RVEL:MED?", ":SENS:CORR:RVEL:MED {v}",
        choices=[("air", "AIR"), ("vacuum", "VAC")], indexed=True),
    Opt("peak_to_center", "Peak → center", "Wavelength", "action", set=":CALC:MARK:SCEN"),
    Opt("auto_center", "Auto center", "Wavelength", "bool", ":CALC:MARK:MAX:SCEN:AUTO?",
        ":CALC:MARK:MAX:SCEN:AUTO {v}"),
    # level axis
    Opt("level_scale", "Level scale", "Level", "choice", ":DISP:TRAC:Y1:SPAC?", ":DISP:TRAC:Y1:SPAC {v}",
        choices=[("log (dBm)", "LOG"), ("linear (W)", "LIN")], indexed=True,
        tip="LOG/LIN on the instrument; linear traces come back as linear power"),
    Opt("db_per_div", "Log scale", "Level", "number", ":DISP:TRAC:Y1:PDIV?", ":DISP:TRAC:Y1:PDIV {v}DB",
        unit="dB/div", lo=0.1, hi=10),
    Opt("ref_level", "Reference level", "Level", "number", ":DISP:TRAC:Y1:RLEV?", ":DISP:TRAC:Y1:RLEV {v}",
        tip="dBm on log scale, W on linear scale"),
    Opt("level_unit", "Level unit", "Level", "choice", ":DISP:TRAC:Y1:UNIT?", ":DISP:TRAC:Y1:UNIT {v}",
        choices=[("dBm", "DBM"), ("W", "W"), ("dBm/nm", "DBM/NM"), ("W/nm", "W/NM")], indexed=True),
    Opt("lin_base_w", "Linear base level", "Level", "number", ":DISP:TRAC:Y1:BLEV?", ":DISP:TRAC:Y1:BLEV {v}",
        unit="W"),
    Opt("y_divisions", "Divisions", "Level", "choice", ":DISP:TRAC:Y:DNUM?", ":DISP:TRAC:Y:DNUM {v}",
        choices=[("8", 8.0), ("10", 10.0), ("12", 12.0)]),
    Opt("ref_position", "Ref level position (div)", "Level", "int", ":DISP:TRAC:Y1:RPOS?", ":DISP:TRAC:Y1:RPOS {v}DIV",
        lo=0, hi=12),
    Opt("auto_ref", "Auto reference level", "Level", "bool", ":CALC:MARK:MAX:SRL:AUTO?", ":CALC:MARK:MAX:SRL:AUTO {v}"),
    Opt("peak_to_ref", "Peak → reference level", "Level", "action", set=":CALC:MARK:MAX:SRL"),
    # measurement
    Opt("resolution_nm", "Resolution", "Measurement", "choice", ":SENS:BAND:RES?", ":SENS:BAND:RES {v}NM",
        choices=[(f"{r:g} nm", r) for r in RESOLUTIONS_NM], parse=lambda r: round(float(r) * 1e9, 3)),
    Opt("res_correction", "Resolution correction", "Measurement", "bool", ":SENS:SETT:CORR?", ":SENS:SETT:CORR {v}"),
    Opt("sensitivity", "Sensitivity", "Measurement", "choice", ":SENS:SENS?", ":SENS:SENS {v}",
        choices=[("NORM/HOLD", "NHLD"), ("NORM/AUTO", "NAUT"), ("MID", "MID"), ("HIGH1", "HIGH1"),
                 ("HIGH2", "HIGH2"), ("HIGH3", "HIGH3"), ("NORMAL", "NORM")], indexed=True),
    Opt("chopper", "Chopper", "Measurement", "choice", ":SENS:CHOP?", ":SENS:CHOP {v}",
        choices=[("off", "OFF"), ("(reserved)", "ON"), ("switch", "SWIT")], indexed=True),
    Opt("averages", "Averaging", "Measurement", "int", ":SENS:AVER:COUN?", ":SENS:AVER:COUN {v}", lo=1, hi=999),
    Opt("points_auto", "Sampling points auto", "Measurement", "bool", ":SENS:SWE:POIN:AUTO?", ":SENS:SWE:POIN:AUTO {v}"),
    Opt("points", "Sampling points", "Measurement", "int", ":SENS:SWE:POIN?", ":SENS:SWE:POIN {v}", lo=101, hi=50001),
    Opt("step_pm", "Sampling interval", "Measurement", "number", ":SENS:SWE:STEP?", ":SENS:SWE:STEP {v}M",
        unit="pm", scale=1e-12),
    Opt("sweep_speed", "Sweep speed", "Measurement", "choice", ":SENS:SWE:SPE?", ":SENS:SWE:SPE {v}",
        choices=[("1×", "1x"), ("2×", "2x")], indexed=True),
    # sweep & traces
    Opt("sweep_mode", "Sweep mode", "Sweep & traces", "choice", ":INIT:SMOD?", ":INIT:SMOD {v}",
        choices=[("(none)", "0"), ("single", "SING"), ("repeat", "REP"), ("auto", "AUTO"), ("segment", "SEGM")],
        indexed=True),
    Opt("sweep_interval_s", "Sweep interval", "Sweep & traces", "int", ":SENS:SWE:TIME:INT?",
        ":SENS:SWE:TIME:INT {v}", unit="s", lo=0, hi=99999),
    Opt("zero_span_time_s", "0 nm sweep time", "Sweep & traces", "int", ":SENS:SWE:TIME:0NM?",
        ":SENS:SWE:TIME:0NM {v}", unit="s", lo=0, hi=50),
    Opt("active_trace", "Active trace", "Sweep & traces", "choice", ":TRAC:ACT?", ":TRAC:ACT {v}",
        choices=["TRA", "TRB", "TRC", "TRD", "TRE", "TRF", "TRG"], indexed=True),
    Opt("trace_a_mode", "Trace A", "Sweep & traces", "choice", ":TRAC:ATTR:TRA?", ":TRAC:ATTR:TRA {v}",
        choices=[("write", "WRIT"), ("fix", "FIX"), ("max hold", "MAX"), ("min hold", "MIN"), ("roll avg", "RAVG"),
                 ("calculate", "CALC")], indexed=True),
    Opt("roll_avg", "Roll average count (trace A)", "Sweep & traces", "int", ":TRAC:ATTR:RAVG:TRA?",
        ":TRAC:ATTR:RAVG:TRA {v}", lo=2, hi=100),
    Opt("tls_sync", "TLS sync sweep", "Sweep & traces", "bool", ":SENS:SWE:TLSS?", ":SENS:SWE:TLSS {v}"),
    # system
    Opt("label", "Screen label", "System", "text", ":DISP:TEXT:DATA?", ':DISP:TEXT:DATA "{v}"'),
    Opt("display_on", "Display", "System", "bool", ":DISP?", ":DISP {v}"),
    Opt("error", "Error queue", "System", "text", ":SYST:ERR?"),
    Opt("reset", "Reset (*RST)", "System", "action", set="*RST"),
)


# ---- analysis functions (manual: :CALCulate:CATegory codes, output formats in section 7.7) --------------
#: code -> (label, fields of one result, fields repeat per channel)
ANALYSES = {
    "SWTHresh": ("Spectral width · THRESH", ["center wl", "spec wd", "mode num"], False),
    "SWENvelope": ("Spectral width · ENVELOPE", ["center wl", "spec wd", "mode num"], False),
    "SWRMs": ("Spectral width · RMS", ["center wl", "spec wd"], False),
    "SWPKrms": ("Spectral width · PEAK RMS", ["center wl", "spec wd", "mode num"], False),
    "NOTCh": ("Notch width", ["center wl", "notch wd"], False),
    "DFBLd": ("DFB-LD", ["spec wd", "peak wl", "peak lvl", "mode ofst", "smsr"], False),
    "FPLD": ("FP-LD", ["spec wd", "peak wl", "peak lvl", "center wl", "total pow", "mode num"], False),
    "LED": ("LED", ["spec wd", "peak wl", "peak lvl", "center wl", "total pow"], False),
    "SMSR": ("SMSR", ["peak wl", "peak lvl", "2nd peak wl", "2nd peak lvl", "delta wl", "delta lvl"], False),
    "POWer": ("Total power", ["total pow"], False),
    "PMD": ("PMD", ["left mode peak", "right mode peak", "pmd"], False),
    "WDM": ("WDM (OSNR)", ["ch num", "center wl", "peak lvl", "offset/spacing", "offset/diff lvl", "noise", "snr"], True),
    "NF": ("EDFA-NF", ["ch num", "center wl", "input lvl", "output lvl", "ase lvl", "resoln", "gain", "nf"], True),
    "FILPk": ("Filter peak", ["peak wl", "peak lvl", "center wl", "spec wd", "l-xtalk", "r-xtalk", "ripple"], False),
    "FILBtm": ("Filter bottom", ["btm wl", "btm lvl", "center wl", "notch wd", "l-xtalk", "r-xtalk"], False),
    "WFPeak": ("WDM filter peak", ["ch num", "nominal wl", "peak wl", "peak lvl", "xdb wd", "center wl", "xdb sb",
                                   "xdb pb", "ripple", "l-xtalk", "r-xtalk"], True),
    "WFBtm": ("WDM filter bottom", ["ch num", "nominal wl", "btm wl", "btm lvl", "xdb ntwd", "center wl", "xdb sb",
                                    "xdb eb", "ripple", "l-xtalk", "r-xtalk"], True),
    "COLor": ("Color", ["dominant wl", "x col", "y col", "z col"], False),
}
SMSR34 = ["peak wl", "peak lvl", "2nd peak wl(L)", "2nd peak lvl(L)", "delta wl(L)", "delta lvl(L)",
          "2nd peak wl(R)", "2nd peak lvl(R)", "delta wl(R)", "delta lvl(R)"]


class AQ6370C(Device):
    KIND = "aq6370c"
    LABEL = "Yokogawa AQ6370C OSA"
    RESTORABLE = ("center_nm", "span_nm", "resolution_nm", "sensitivity", "points")
    OPTIONS = OPTIONS

    def __init__(self, resource: Optional[str] = None, inst=None, timeout_ms: int = 60000,
                 sweep_timeout_s: float = 1800):
        super().__init__()
        self.io = VisaInstrument(resource, inst=inst, timeout_ms=timeout_ms)
        self.address = self.io.resource
        self.sweep_timeout_s = sweep_timeout_s

    def close(self) -> None:
        try:
            self.io.write("*GTL")
        except Exception:
            pass
        self.io.close()

    def w(self, c): self.io.write(c)

    def identify(self) -> Identity:
        raw = self.io.try_query("*IDN?", 3000) or ""
        p = [x.strip() for x in raw.split(",")]
        return Identity(self.KIND, model=p[1] if len(p) > 1 else "AQ6370C",
                        serial=p[2] if len(p) > 2 else "", firmware=p[3] if len(p) > 3 else "",
                        raw=raw)

    def reset(self): self.w("*RST"); self.w("*CLS"); time.sleep(3)

    # ---- configuration ----------------------------------------------------------------------
    def configure(self, center_nm=None, span_nm=None, resolution_nm=None, sensitivity=None,
                  points=None, ref_dbm=None, level_scale=None) -> None:
        if center_nm is not None: self.set_center_nm(center_nm)
        if span_nm is not None: self.set_span_nm(span_nm)
        if resolution_nm is not None: self.set_resolution_nm(resolution_nm)
        if sensitivity is not None: self.set_sensitivity(sensitivity)
        if points is not None: self.set_points(points)
        if ref_dbm is not None: self.w(f":DISP:TRAC:Y:RLEV {ref_dbm:.1f}DBM")
        if level_scale is not None: self.w(f":DISP:TRAC:Y:PDIV {level_scale:.1f}")

    def set_center_nm(self, nm): self.w(f":SENS:WAV:CENT {float(nm):.3f}NM")
    def set_span_nm(self, nm): self.w(f":SENS:WAV:SPAN {float(nm):.3f}NM")
    def set_range_nm(self, a, b): self.w(f":SENS:WAV:STAR {a:.3f}NM"); self.w(f":SENS:WAV:STOP {b:.3f}NM")
    def set_resolution_nm(self, nm): self.w(f":SENS:BAND:RES {float(nm):.3f}NM")

    def set_sensitivity(self, mode):
        if mode not in SENSITIVITIES:
            raise ValueError(f"sensitivity must be one of {SENSITIVITIES}")
        self.w(f":SENS:SENS {mode}")

    def set_points(self, n): self.w(f":SENS:SWE:POIN {int(n)}")

    def settings(self) -> Dict[str, Any]:
        def nm(cmd):
            v = self.io.query_float(cmd)
            return None if v is None else v * 1e9
        pts = self.io.try_query(":SENS:SWE:POIN?")
        return {"center_nm": nm(":SENS:WAV:CENT?"), "span_nm": nm(":SENS:WAV:SPAN?"),
                "start_nm": nm(":SENS:WAV:STAR?"), "stop_nm": nm(":SENS:WAV:STOP?"),
                "resolution_nm": nm(":SENS:BAND:RES?"),
                "sensitivity": self.io.try_query(":SENS:SENS?"),
                "points": int(float(pts)) if pts else None}

    # ---- sweeps ----------------------------------------------------------------------------------
    def single_sweep(self, trace: str = "TRA") -> bool:
        self.w(f":TRAC:ACT {trace}")
        self.w(":INIT:SMOD SING")
        self.w(":INIT")
        t_end = time.time() + self.sweep_timeout_s
        while time.time() < t_end:
            r = self.io.try_query(":STAT:OPER:EVEN?", 5000)
            try:
                if r is not None and int(r) & 1:
                    return True
            except ValueError:
                pass
            time.sleep(0.5)
        return False

    def auto_measure(self, timeout_s: float = 180.0) -> Dict[str, Any]:
        """AUTO measurement (manual: :INITiate:SMODe AUTO;:INITiate): the OSA sets its own center wavelength,
        span, reference level and resolution for the signal at its input, then sweeps. Completion is bit 4 of
        the operation event register (:STATus:OPERation:EVENt?, cleared by reading). Returns the settings it
        chose and the trace."""
        self.io.try_query(":STAT:OPER:EVEN?", 2000)              # clear old events
        self.w(":INIT:SMOD AUTO")
        self.w(":INIT")
        t_end = time.time() + timeout_s
        while True:
            r = self.io.try_query(":STAT:OPER:EVEN?", 2000)
            try:
                if int(float(r)) & 16:
                    break
            except (TypeError, ValueError):
                pass
            if time.time() > t_end:
                raise DeviceError(f"AQ6370C auto measurement didn't finish in {timeout_s:g} s")
            time.sleep(0.5)
        return {"settings": self.settings(), "trace": self.fetch_trace()}

    def repeat_sweep(self, trace="TRA"):
        self.w(f":TRAC:ACT {trace}"); self.w(":INIT:SMOD REP"); self.w(":INIT")

    def abort(self): self.w(":ABOR")

    def fetch_trace(self, trace: str = "TRA") -> Tuple[np.ndarray, np.ndarray]:
        self.w("FORMAT:DATA ASCII")
        x = self.io.query(f":TRAC:DATA:X? {trace}")
        y = self.io.query(f":TRAC:DATA:Y? {trace}")
        wl = np.array([float(v) for v in x.split(",")]) * 1e9
        p = np.array([float(v) for v in y.split(",")])
        return wl, p

    def sweep_and_fetch(self, trace="TRA"):
        if not self.single_sweep(trace):
            raise DeviceError("AQ6370C sweep timed out")
        return self.fetch_trace(trace)

    def peak(self, trace: str = "TRA") -> Tuple[float, float]:
        wl, p = self.fetch_trace(trace)
        i = int(np.argmax(p))
        return float(wl[i]), float(p[i])

    def width_at(self, thresh_db: float = 3.0, trace: str = "TRA") -> float:
        wl, p = self.fetch_trace(trace)
        above = wl[p >= p.max() - thresh_db]
        return float(above[-1] - above[0]) if len(above) > 1 else float("nan")

    # ---- level scale ---------------------------------------------------------------------------
    def set_level_scale(self, scale: str = "log") -> None:
        """'log' (dBm) or 'lin' (linear power) on the instrument; traces follow the scale."""
        self.w(":DISP:TRAC:Y1:SPAC " + ("LIN" if str(scale).lower().startswith("lin") else "LOG"))

    def get_level_scale(self) -> Optional[str]:
        v = self.read_option("level_scale")
        return None if v is None else ("lin" if v == "LIN" else "log")

    def analyze(self, category: str, timeout_s: float = 60.0) -> Dict[str, Any]:
        """Run one analysis on the active trace (manual: :CALCulate:CATegory, :CALCulate[:IMMediate],
        :CALCulate:DATA?). Returns {"label", "fields", "values"} or, per channel, {"rows": [...]}.
        Wavelengths come back in metres and are converted to nm here."""
        if category not in ANALYSES:
            raise ValueError(f"unknown analysis {category!r}")
        label, fields, per_ch = ANALYSES[category]
        self.w(f":CALCulate:CATegory {category}")
        self.w(":CALCulate:IMMediate")
        old = self.io.inst.timeout if hasattr(self.io, "inst") else None
        try:
            self.io.try_query("*OPC?", int(timeout_s * 1000))
        finally:
            if old is not None:
                self.io.inst.timeout = old
        raw = self.io.try_query(":CALCulate:DATA?", 10000) or ""
        vals = []
        for x in raw.split(","):
            try:
                vals.append(float(x))
            except ValueError:
                pass
        if category == "SMSR" and len(vals) == 10:
            fields = SMSR34
        conv = [(v * 1e9 if (" wl" in f or f.endswith("wd") or "spacing" in f) and abs(v) < 1e-3 else v)
                for f, v in zip(fields * (len(vals) // max(len(fields), 1) + 1), vals)]
        out = {"category": category, "label": label, "fields": fields, "raw": raw}
        if per_ch:
            n = len(fields)
            out["rows"] = [conv[i:i + n] for i in range(0, len(conv) - n + 1, n)]
        else:
            out["values"] = conv[:len(fields)]
        return out

    def poll(self) -> Dict[str, Any]:
        d = self.settings()
        d["scale"] = self.get_level_scale()
        return d

    def snapshot(self) -> Dict[str, Any]:
        d = self.poll()
        d.update({k: v for k, v in self.read_options().items() if k not in d and not k.startswith("_")})
        return d

    def _setter_for(self, key):
        return {"center_nm": self.set_center_nm, "span_nm": self.set_span_nm,
                "resolution_nm": self.set_resolution_nm, "sensitivity": self.set_sensitivity,
                "points": self.set_points}.get(key)
