"""__ADDON_NAME__ driver (SCPI over VISA). No Qt here — scripts import this directly."""
from __future__ import annotations

from typing import Any, Dict, Optional

from labtools.core.base import Device, DeviceError, Identity, Opt, SafetyError
from labtools.core.visaio import VisaInstrument

#: text in the *IDN? reply that identifies this model (used by the discovery classifier)
MODEL_MATCH = "MODEL123"

FUNCTIONS = {"VDC": ("VOLT:DC", "V"), "VAC": ("VOLT:AC", "V"), "IDC": ("CURR:DC", "A"), "RES": ("RES", "Ω")}
OUTPUT_MAX_V = 10.0          # hard limits live in the driver so scripts can't skip them


#: Every setting the instrument exposes. The window's "Setup (all options)" tab is built from this table:
#: choice → dropdown, bool → checkbox, number → SI-aware field, action → button, no ``set`` → read-only.
OPTIONS = (
    Opt("function", "Function", "Measurement", "choice", lambda d: d.function, lambda d, v: d.set_function(v),
        choices=[("DC volts", "VDC"), ("AC volts", "VAC"), ("DC current", "IDC"), ("Resistance", "RES")]),
    Opt("nplc", "Integration (NPLC)", "Measurement", "choice", "SENS:VOLT:DC:NPLC?", "SENS:VOLT:DC:NPLC {v}",
        choices=[("0.02", 0.02), ("0.2", 0.2), ("1", 1.0), ("10", 10.0), ("100", 100.0)]),
    Opt("output_v", "Output level", "Output", "number", "SOUR:VOLT?", "SOUR:VOLT {v}", unit="V", lo=0, hi=OUTPUT_MAX_V),
    Opt("output_on", "Output", "Output", "bool", "OUTP?", "OUTP {v}"),
    Opt("ext_ref", "External 10 MHz reference", "Reference", "bool", "ROSC:SOUR?", "ROSC:SOUR {v}",
        bools=("EXT", "INT")),
    Opt("error", "Error queue", "System", "text", "SYST:ERR?"),
    Opt("reset", "Reset (*RST)", "System", "action", set="*RST"),
)


class __CLASS__(Device):
    KIND = "__KIND__"
    LABEL = "__ADDON_NAME__"
    RESTORABLE = ("function", "output_v")        # never outputs ON/OFF — restore must not switch outputs on
    OPTIONS = OPTIONS
    #: 10 MHz reference: the key of a bool option above (the Overview list can then switch it), "auto", or None
    REFERENCE = "ext_ref"

    def __init__(self, resource: Optional[str] = None, inst=None, timeout_ms: int = 3000):
        super().__init__()
        self.io = VisaInstrument(resource, inst=inst, timeout_ms=timeout_ms)
        self.address = self.io.resource
        self.function = "VDC"

    def close(self) -> None:
        self.io.close()

    def safe_state(self) -> None:
        """Called on 'with' exit, Safe standby and quit."""
        try:
            self.set_output(False)
        except Exception:
            pass

    # ---- identity ------------------------------------------------------------------------------------
    def identify(self) -> Identity:
        raw = self.io.try_query("*IDN?", 2000) or ""
        p = [x.strip() for x in raw.split(",")]
        if len(p) < 2:
            raise DeviceError(f"no *IDN? reply ({raw!r})")
        return Identity(self.KIND, model=p[1], serial=p[2] if len(p) > 2 else "",
                        firmware=p[3] if len(p) > 3 else "", raw=raw)

    # ---- measurement ----------------------------------------------------------------------------------
    def set_function(self, fn: str) -> None:
        if fn not in FUNCTIONS:
            raise ValueError(f"function must be one of {list(FUNCTIONS)}")
        self.io.write(f"CONF:{FUNCTIONS[fn][0]}")
        self.function = fn

    def measure(self) -> Optional[float]:
        return self.io.query_float(f"MEAS:{FUNCTIONS[self.function][0]}?")

    # ---- an output, guarded -----------------------------------------------------------------------------
    def set_output_v(self, v: float) -> None:
        if not 0 <= v <= OUTPUT_MAX_V:
            raise SafetyError(f"{v} V outside 0–{OUTPUT_MAX_V} V")
        self.io.write(f"SOUR:VOLT {v:.4f}")

    def output_on(self) -> bool:
        return (self.io.try_query("OUTP?") or "0").strip() in ("1", "ON")

    def set_output(self, on: bool, confirm: bool = False) -> None:
        if on and not confirm:
            raise SafetyError("turning the output on needs confirm=True")
        self.io.write(f"OUTP {'ON' if on else 'OFF'}")

    # ---- snapshot / poll ------------------------------------------------------------------------------------
    def snapshot(self) -> Dict[str, Any]:
        return {"function": self.function, "output_v": self.io.query_float("SOUR:VOLT?"),
                "output_on": self.output_on()}

    def poll(self) -> Dict[str, Any]:
        return {"value": self.measure(), "unit": FUNCTIONS[self.function][1], "function": self.function,
                "output_on": self.output_on(), "ext_ref": self.read_option("ext_ref")}
