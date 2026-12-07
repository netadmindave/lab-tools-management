"""BG7TBL WB-SG2-20G RF signal generator (FTDI serial)."""
from __future__ import annotations

import time

from .driver import CH1_RANGE, CH2_RANGE, POWER_RANGE, WBSG2


def _probe(info, opts):
    from labtools.discovery import Found, with_serial

    def talk(ser):
        ser.reset_input_buffer()
        ser.write(b"$A*")
        time.sleep(0.3)
        raw = ser.read(ser.in_waiting or 256).decode("ascii", "replace")
        if "SYS STATE" in raw or "CH1" in raw:
            return Found("wbsg2", info.device, "USB FTDI", model="WB-SG2-20G", serial=info.serial_number,
                         how="$A* status @ 9600", raw=raw.strip())
        return None
    return with_serial(info.device, 9600, 1.0, talk)


def _summary(d):
    if isinstance(d.get("ch2_hz"), int):
        return f"CH2 {d['ch2_hz'] / 1e9:.6f} GHz · {d.get('ch2_out', '')} · PLL {d.get('pll', '')}"
    return ""


def _contrast_on_connect(dev, settings):
    """LCD contrast to the saved value (default 63, the most readable) when the generator connects."""
    try:
        dev.set_contrast(int(settings.get("ui.rfgen.contrast", 63) if settings is not None else 63))
    except Exception:
        pass


def register(api):
    api.add_collect("wbsg2", hint="Settings only: CH1 / CH2 frequency and CH2 power level (steppable); the generator has no power query, so power is the last value sent.")
    api.add_device("wbsg2", WBSG2, "BG7TBL WB-SG2-20G")
    api.add_role("rfgen", "20 GHz function generator · WB-SG2-20G", ["wbsg2"], capabilities=("rf_generator",),
                 poll_s=3.0, bench_row=True, order=50)
    # exclusive: the WB-SG2 can hang on foreign commands, so no other probe talks to an FTDI port it claimed
    api.add_serial_probe("WB-SG2 $A*", lambda i: i.usb_family == "ftdi", _probe, exclusive=True, priority=20)
    api.add_opener("wbsg2", api.serial_opener(WBSG2, 9600, 1.0))
    api.add_window("rfgen", "20 GHz function generator ↗", "window:RFGenWindow", role="rfgen", order=30)
    api.add_summary("rfgen", _summary)
    api.add_reference("rfgen", "10 MHz REF IN", "auto",
                      status=lambda d: (d.get("ref") == "EXT") if d.get("ref") else None,
                      detail=lambda d: f"REF {d.get('ref', '?')}", note="switches by itself")
    api.on_connect("wbsg2", _contrast_on_connect)
    api.add_sim("sim:install")
