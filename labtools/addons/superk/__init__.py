"""NKT SuperK COMPACT supercontinuum source (Interbus over CP210x)."""
from __future__ import annotations

from .driver import FREQ_MAX_HZ, Interbus, InterbusError, SuperKCompact, crc16_ccitt, stuff, unstuff


def _probe(info, opts):
    from labtools.discovery import Found, with_serial
    from .driver import REG_EMISSION, REG_SERIAL

    def talk(ser):
        bus = Interbus(dest=0x0F, ser=ser)
        bus.read(REG_EMISSION)                 # read-only: any datagram = present
        serial_no = ""
        try:
            serial_no = bus.read(REG_SERIAL).split(b"\x00", 1)[0].decode("ascii", "replace").strip()
        except InterbusError:
            pass
        return Found("superk", info.device, "USB CP210x", model="SuperK COMPACT",
                     serial=serial_no or info.serial_number, how="Interbus read 0x30 @ 0x0F",
                     extra={"usb_serial": info.serial_number})
    return with_serial(info.device, 115200, 0.4, talk)


def _restore_format(dev, settings):
    fmt = settings.get("ui.superk.format")
    if fmt:
        try:
            dev.confirm_register_format(*fmt)
        except Exception:
            pass


def _summary(d):
    return f"emission {'ON' if d.get('emission') else 'off'}"


def register(api):
    api.add_collect("superk", no_step=("emission", "reset_interlock", "format_confirmed"),
                    hint="Settings: mode, repetition rate, flux, burst (steppable), emission and interlock (recorded only — a step never turns emission on).")
    api.add_device("superk", SuperKCompact, "NKT SuperK COMPACT")
    api.add_role("superk", "Supercontinuum · SuperK COMPACT", ["superk"], capabilities=("light_source",),
                 bench_row=True, order=70)
    api.add_serial_probe("SuperK Interbus read", lambda i: i.usb_family == "cp210x", _probe, priority=30)
    api.add_opener("superk", api.serial_opener(SuperKCompact, 115200, 1.0))
    api.on_connect("superk", _restore_format)
    api.add_safe_standby("superk", "SuperK emission OFF")
    api.add_window("superk", "Supercontinuum ↗", "window:SuperKWindow", role="superk", order=50)
    api.add_summary("superk", _summary)
    api.add_sim("sim:install")
