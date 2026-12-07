"""HP 8563E in Data collection: marker peak, marker counter and the peak's −3 dB width (its settings — center,
span, RBW, reference … — appear by themselves from the driver's options and can be stepped)."""
from __future__ import annotations

import math

import numpy as np

from labtools.collect import Channel, cached

NAN = float("nan")


def _sweep(d, c, o):
    def go():
        if o.get("sweep_each", 1.0):
            if not d.single_sweep():
                raise RuntimeError("sweep timed out")
        return True
    return cached(c, "sweep", go)


def _peak(d, c, o):
    _sweep(d, c, o)
    return cached(c, "peak", d.peak_search)


def _counter(d, c, o):
    """Marker counter at the peak: MKFC on with the chosen resolution, one more sweep, then MKF?."""
    _peak(d, c, o)
    d.write_option("counter_on", True, readback=False)
    d.write_option("counter_res_hz", float(o.get("counter_res_hz") or 10.0), readback=False)
    if not d.single_sweep():
        raise RuntimeError("counter sweep timed out")
    return d.qf("MKF?")


def _fwhm(d, c, o):
    _sweep(d, c, o)
    f, a = cached(c, "trace", d.fetch_trace)
    if not len(a):
        return NAN
    if d.amplitude_unit().upper() != "DBM" and (a > 0).all():       # linear volts → dBm (50 Ω)
        a = 10 * np.log10(a ** 2 / 50 / 1e-3)
    i = int(a.argmax())
    half = a[i] - 3.0

    def edge(rng):
        prev = i
        for j in rng:
            if a[j] < half:
                return f[prev] + (f[j] - f[prev]) * (a[prev] - half) / (a[prev] - a[j])
            prev = j
        return None
    lo, hi = edge(range(i - 1, -1, -1)), edge(range(i + 1, len(a)))
    return (hi - lo) if lo is not None and hi is not None else math.nan


CHANNELS = [
    Channel("peak_hz", "Peak frequency (marker)", "Hz", lambda d, c, o: _peak(d, c, o)[0], "Peak", True),
    Channel("peak_dbm", "Peak level (marker)", "dBm", lambda d, c, o: _peak(d, c, o)[1], "Peak", True),
    Channel("counter_hz", "Peak frequency (marker counter, MKFC)", "Hz", _counter, "Peak"),
    Channel("fwhm_hz", "Peak −3 dB width (from the trace)", "Hz", _fwhm, "Peak"),
]
OPTIONS = [("sweep_each", "A new sweep for each sample", 1.0, "bool"),
           ("counter_res_hz", "Counter resolution", 10.0, "hz")]
HINT = ("Uses the analyzer as set (front panel or steps); a sample is one single sweep with the option on (it "
        "stays in single-sweep mode afterwards), the marker counter takes one more sweep. Sweep time sets the "
        "fastest rate — use Test read.")
