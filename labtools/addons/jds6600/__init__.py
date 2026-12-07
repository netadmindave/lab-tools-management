"""Koolertron GH-CJDS66 (JDS6600 family) function generator."""
from __future__ import annotations

from .driver import AMPLITUDE_MAX_V, OFFSET_RANGE_V, WAVEFORMS, JDS6600


def _probe(info, opts):
    from labtools.discovery import Found, with_serial

    def talk(ser):
        ident = JDS6600(info.device, ser=ser).identify()
        return Found("jds6600", info.device, "USB CH340", model=ident.model, serial=ident.serial,
                     how=":r00=0. register read", raw=ident.raw, extra={"usb_serial": info.serial_number})
    return with_serial(info.device, 115200, 0.5, talk)


def _summary(d):
    from labtools.core.units import eng
    return " · ".join(f"CH{c} {'ON' if d.get(f'ch{c}_on') else 'off'} {eng(d.get(f'ch{c}_freq_hz', 0), 'Hz')}"
                      for c in (1, 2))


def register(api):
    api.add_collect("jds6600", hint="Settings only: both channels' frequency, amplitude, offset, duty, waveform, output (all steppable) and the built-in counter (front panel in MEASURE mode).")
    api.add_device("jds6600", JDS6600, "Koolertron GH-CJDS66")
    api.add_role("fgen", "Low frequency function generator · Koolertron", ["jds6600"], capabilities=("function_generator",),
                 poll_s=2.0, bench_row=True, order=51)
    api.add_serial_probe("JDS6600 register read", lambda i: i.usb_family == "ch34x", _probe, priority=30)
    api.add_opener("jds6600", api.serial_opener(JDS6600, 115200, 1.0))
    api.add_window("fgen", "Low frequency function generator ↗", "window:FGenWindow", role="fgen", order=31)
    api.add_summary("fgen", _summary)
    api.add_sim("sim:install")
