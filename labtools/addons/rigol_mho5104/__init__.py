"""Rigol MHO5104 oscilloscope (USB, VISA).

Scripting::

    import labtools
    rg = labtools.addon("rigol_mho5104")
    with rg.RigolMHO5104.find() as scope:
        t, v = scope.capture(1)
"""
from __future__ import annotations

from .driver import RigolMHO5104


def _classify(idn: str):
    u = idn.upper()
    return "rigol_mho5104" if ("MHO5" in u or ("RIGOL" in u and "MHO" in u)) else None


def _summary(d):
    return str(d.get("trigger_status") or "")


def register(api):
    from .collect import CHANNELS, HINT
    api.add_collect("rigol_mho5104", CHANNELS, hint=HINT)
    api.add_device("rigol_mho5104", RigolMHO5104, "Rigol MHO5104 oscilloscope")
    api.add_role("scope", "Oscilloscope · Rigol MHO5104", ["rigol_mho5104"], capabilities=("scope",),
                 poll_s=2.0, bench_row=True, order=30)
    api.add_visa_classifier(_classify)
    api.add_window("scope", "Oscilloscope · Rigol MHO5104 ↗", "window:ScopeWindow", role="scope", order=10)
    api.add_summary("scope", _summary)
    api.add_reference("scope", "rear 10 MHz REF IN", "switch", status=lambda d: d.get("ext_ref"), option="ext_ref",
                      note=":SYSTem:RCLock")
    api.add_sim("sim:install")
