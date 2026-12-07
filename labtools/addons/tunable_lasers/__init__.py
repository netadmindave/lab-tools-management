"""Tunable lasers: HP 8168D / 8168E and JDSU SWS17101 (GPIB). Each has its own role and window.

Scripting::

    import labtools
    tl = labtools.addon("tunable_lasers")
    with tl.HP8168.find() as laser:
        laser.set_wavelength_nm(1550.0)
"""
from __future__ import annotations

import time

from .hp8168 import HP8168
from .sws17101 import SWS17101

_SWS_WORDS = ("SWS", "JDS", "UNIPHASE", "TUNICS", "PHOTONETICS")


def _classify(idn: str):
    u = idn.upper()
    if "8168" in u:
        return "hp8168"
    if any(w in u for w in ("SWS1", "JDS_UNIPHASE", "JDS UNIPHASE", "TUNICS")):
        return "sws17101"
    return None


def _probe_sws(inst, res, bus, opts):
    """The SWS17101 answers *IDN? only through its status byte (MAV): ask, wait for the data-ready bit
    (up to 2 s), then one bounded read; strip the 'X=' prefix."""
    from labtools.discovery import Found
    old = getattr(inst, "timeout", None)
    try:
        inst.timeout = 2000
        inst.read_termination = "\n"
        inst.write_termination = "\n"
    except Exception:
        pass
    try:
        inst.write("*IDN?")
        time.sleep(0.3)
        t_end = time.time() + 2.0
        while time.time() < t_end:
            try:
                if inst.read_stb() & 0x01:
                    break
            except Exception:
                break
            time.sleep(0.05)
        raw = inst.read().strip()
    finally:
        if old is not None:
            try:
                inst.timeout = old
            except Exception:
                pass
    idn = raw.split("=", 1)[1] if "=" in raw else raw
    if not any(w in idn.upper() for w in _SWS_WORDS):
        return None
    p = [x.strip() for x in idn.split(",")]
    return Found("sws17101", res, bus, model=p[1] if len(p) > 1 else "SWS17101", serial=p[2] if len(p) > 2 else "",
                 how="*IDN? (status-byte read)", raw=idn)


def _summary(d):
    wl, pw, on = d.get("wavelength_nm"), d.get("power_w"), d.get("output_on")
    s = f"{wl:.3f} nm" if isinstance(wl, float) else ""
    if isinstance(pw, float):
        s += f" · {pw * 1e6:.0f} µW"
    return s + (" · ON" if on else " · off")


def register(api):
    api.add_collect("hp8168", hint="Settings only: wavelength, power, modulation … (steppable); about 0.1 s per setting on GPIB.")
    api.add_collect("sws17101", hint="Settings only: wavelength, power, coherence … (steppable).")
    api.add_device("hp8168", HP8168, "HP 8168D/E tunable laser")
    api.add_device("sws17101", SWS17101, "JDSU SWS17101 tunable laser")
    api.add_role("laser_hp", "Tunable laser · HP 8168D/E", ["hp8168"], capabilities=("tunable_laser",),
                 poll_s=2.0, bench_row=True, order=40)
    api.add_role("laser_sws", "Tunable laser · JDSU SWS17101", ["sws17101"], capabilities=("tunable_laser",),
                 poll_s=2.0, bench_row=True, order=41)
    api.add_visa_classifier(_classify)
    api.add_visa_probe("SWS17101 status-byte read", _probe_sws, priority=60)
    api.add_window("laser_hp", "Tunable laser · HP 8168D/E ↗", "window:HP8168Window", role="laser_hp", order=20)
    api.add_window("laser_sws", "Tunable laser · SWS17101 ↗", "window:SWSWindow", role="laser_sws", order=21)
    api.add_summary("laser_hp", _summary)
    api.add_summary("laser_sws", _summary)
    api.add_sim("sim:install")
