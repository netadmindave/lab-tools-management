"""Thorlabs PM100USB optical power meter (USB, VISA)."""
from __future__ import annotations

from .driver import PM100USB


def _classify(idn: str):
    u = idn.upper()
    return "pm100usb" if ("THORLABS" in u and "PM100" in u) else None


def _summary(d):
    p = d.get("power_w")
    from labtools.core.units import eng
    return eng(p, "W", 4) if isinstance(p, float) else ""


def register(api):
    from .collect import CHANNELS, HINT
    api.add_collect("pm100usb", CHANNELS, hint=HINT)
    api.add_device("pm100usb", PM100USB, "Thorlabs PM100USB")
    api.add_role("powermeter", "Power meter · Thorlabs PM100USB", ["pm100usb"], capabilities=("power_meter",),
                 poll_s=0.5, bench_row=True, order=45)
    api.add_visa_classifier(_classify)
    api.add_window("powermeter", "Power meter · PM100USB ↗", "window:PowerMeterWindow", role="powermeter",
                   order=25)
    api.add_summary("powermeter", _summary)
    api.add_sim("sim:install")
