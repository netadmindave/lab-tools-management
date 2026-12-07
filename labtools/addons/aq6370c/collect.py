"""Yokogawa AQ6370C in Data collection: peak wavelength, level and −3 dB width from one sweep per sample."""
from __future__ import annotations

from labtools.collect import Channel, cached


def _trace(d, c, o):
    def go():
        if o.get("sweep_each", 1.0):
            if not d.single_sweep():
                raise RuntimeError("sweep timed out")
        return d.fetch_trace()
    return cached(c, "trace", go)


def _peak(d, c, o):
    wl, p = _trace(d, c, o)
    i = int(p.argmax())
    return float(wl[i]), float(p[i])


def _width(d, c, o):
    wl, p = _trace(d, c, o)
    above = wl[p >= p.max() - 3.0]
    return float(above[-1] - above[0]) if len(above) > 1 else float("nan")


CHANNELS = [Channel("peak_nm", "Peak wavelength", "nm", lambda d, c, o: _peak(d, c, o)[0], "Peak", True),
            Channel("peak_dbm", "Peak level", "dBm", lambda d, c, o: _peak(d, c, o)[1], "Peak", True),
            Channel("width_nm", "−3 dB width", "nm", _width, "Peak")]
OPTIONS = [("sweep_each", "A new sweep for each sample", 1.0, "bool")]
HINT = "A sample is one sweep (seconds to minutes with high sensitivity) — use Test read for the fastest rate."
