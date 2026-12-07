"""Thorlabs PM100USB in Data collection: optical power."""
from __future__ import annotations

import math

from labtools.collect import Channel, cached


def _dbm(d, c, o):
    p = cached(c, "p", d.read_power_w)
    return 10 * math.log10(p / 1e-3) if p and p > 0 else math.nan


CHANNELS = [Channel("power_w", "Power", "W", lambda d, c, o: cached(c, "p", d.read_power_w), "Power", True),
            Channel("power_dbm", "Power", "dBm", _dbm, "Power")]
HINT = "One power reading per sample (the meter's own averaging is under Settings)."
