"""HP 8563E spectrum analyzer over GPIB."""
from __future__ import annotations

from .driver import HP8563E, POINTS


def _classify(idn: str):
    return "hp8563e" if "8563" in idn else None


def _probe(inst, res, bus, opts):
    """The 8563E doesn't answer *IDN?; it answers ID? and SER?."""
    from labtools.discovery import Found
    ident = inst.query("ID?").strip()
    if "85" not in ident:
        return None
    serial = ""
    try:
        serial = inst.query("SER?").strip()
    except Exception:
        try:
            inst.clear()
        except Exception:
            pass
    return Found("hp8563e", res, bus, model=ident, serial=serial, how="*IDN? timeout → ID?, SER?", raw=ident)


def _summary(d):
    from labtools.core.units import eng
    if isinstance(d.get("center_hz"), float):
        return f"CF {eng(d['center_hz'], 'Hz')} · SP {eng(d.get('span_hz') or 0, 'Hz')}"
    return ""


def register(api):
    from .collect import CHANNELS, OPTIONS, HINT
    api.add_collect("hp8563e", CHANNELS, OPTIONS, hint=HINT)
    api.add_device("hp8563e", HP8563E, "HP 8563E")
    api.add_role("sa", "Spectrum analyzer · HP 8563E", ["hp8563e"], capabilities=("spectrum",),
                 poll_s=3.0, bench_row=True, order=40)
    api.add_visa_classifier(_classify)
    api.add_visa_probe("HP 85xx ID?/SER?", _probe, priority=40)
    api.add_window("sa", "Spectrum analyzer ↗", "window:SAWindow", role="sa", order=20)
    api.add_summary("sa", _summary)
    api.add_reference("sa", "rear J9 10 MHz REF IN", "switch", status=lambda d: d.get("ext_ref"), option="ext_ref",
                      note="FREF EXT/INT")
    api.add_sim("sim:install")
