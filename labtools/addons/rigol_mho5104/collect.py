"""Rigol MHO5104 in Data collection: the scope's own automatic measurements on CH1–CH4."""
from __future__ import annotations

from labtools.collect import Channel, cached

ITEMS = [("vpp", "VPP", "Peak-to-peak", "V"), ("vamp", "vamp", "Amplitude", "V"), ("vmax", "vmax", "Max", "V"),
         ("vmin", "vmin", "Min", "V"), ("vavg", "vavg", "Mean", "V"), ("vrms", "vrms", "RMS", "V"),
         ("freq", "frequency", "Frequency", "Hz"), ("period", "period", "Period", "s"),
         ("duty", "pos_duty", "Duty cycle", "%"), ("rise", "rise_time", "Rise time", "s")]


def _meas(item, ch):
    if item == "VPP":          # max − min (both bench-verified items; the scope's own VPP item is guide-only)
        return lambda d, c, o: (cached(c, f"vmax{ch}", lambda: d.measure("vmax", ch))
                                - cached(c, f"vmin{ch}", lambda: d.measure("vmin", ch)))
    return lambda d, c, o: cached(c, f"{item}{ch}", lambda: d.measure(item, ch))


CHANNELS = [Channel(f"ch{ch}_{key}", f"CH{ch} {label}", unit, _meas(item, ch), f"CH{ch}",
                    ch == 1 and key in ("vpp", "freq"))
            for ch in range(1, 5) for key, item, label, unit in ITEMS]
HINT = ("The scope's automatic measurements (:MEASure:ITEM?) on its current settings; a channel that is off or "
        "has no signal records blank. The scope's settings (hundreds) are listed under Settings — use the search.")
