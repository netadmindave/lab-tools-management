"""Yokogawa AQ6370C optical spectrum analyzer over GPIB."""
from __future__ import annotations

from .driver import AQ6370C, SENSITIVITIES


def _classify(idn: str):
    return "aq6370c" if "AQ637" in idn.upper() else None


def _summary(d):
    if isinstance(d.get("center_nm"), float):
        return f"{d['center_nm']:.3f} nm ± {(d.get('span_nm') or 0) / 2:g} nm"
    return ""


def register(api):
    from .collect import CHANNELS, OPTIONS, HINT
    api.add_collect("aq6370c", CHANNELS, OPTIONS, hint=HINT)
    api.add_device("aq6370c", AQ6370C, "Yokogawa AQ6370C")
    api.add_role("osa", "Optical spectrum analyzer · AQ6370C", ["aq6370c"], capabilities=("optical_spectrum",),
                 poll_s=5.0, bench_row=True, order=41)
    api.add_visa_classifier(_classify)
    api.add_window("osa", "Optical spectrum analyzer ↗", "window:OSAWindow", role="osa", order=21)
    api.add_summary("osa", _summary)
    api.add_sim("sim:install")
