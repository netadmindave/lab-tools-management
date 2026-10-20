"""Signal Fire fiber splicer over Bluetooth LE: local only, allowlisted commands (see protocol.py)."""
from __future__ import annotations

from .driver import Splicer
from . import protocol


def _open(found):
    """Opener used by the shell (claims and the background thread are handled there)."""
    from labtools.sim import world as _w
    w = _w.get_world()
    if w is not None and getattr(w, "splicer", None) is not None:
        from .sim import SIM_ADDRESS, SimTransport
        if found.address == SIM_ADDRESS:
            return Splicer(found.address, transport=SimTransport(w.splicer))
    return Splicer(found.address)


def _summary(d):
    if "welds_done" in d:
        return f"{d['welds_done']} splices · {d.get('unread', 0)} unread"
    return ""


def register(api):
    api.add_device("splicer", Splicer, "Signal Fire fiber splicer")
    api.add_role("splicer", "Fiber splicer · Signal Fire (Bluetooth)", ["splicer"],
                 capabilities=("fiber_splicer", "ble"), poll_s=10.0, bench_row=True, order=60)
    api.add_opener("splicer", _open)
    api.add_window("splicer", "Fiber splicer ↗", "window:SplicerWindow", role="splicer", order=5)
    api.add_summary("splicer", _summary)
    api.add_sim("sim:install")
