"""v0.4: options tables, data-file headers, SI helpers, PC FFT, auto-reconnect, 10 MHz references."""
import csv
import threading
import time

import numpy as np
import pytest

from labtools import datafile
from labtools.core.options import Opt, match_choice
from labtools.core.units import ceil_125, eng, seq_125, snap_to_grid
from labtools.dsp import amplitude_spectrum


def test_units_helpers():
    assert seq_125(1e-3, 1)[:4] == [1e-3, 2e-3, 5e-3, 1e-2] and seq_125(1e-3, 1)[-1] == 1
    assert ceil_125(0.031) == 0.05 and ceil_125(0.2) == 0.2
    assert snap_to_grid(1550.0149, 0.01) == 1550.01 and snap_to_grid(1550.0151, 0.01) == 1550.02
    assert eng(2.5e-9, "s") == "2.5 ns" and eng(340e-6, "W") == "340 µW" and eng(1.2e-12, "F") == "1.2 pF"


def test_option_conversion():
    assert match_choice("LOGarithmic", ["LOG", "LIN"]) == "LOG"
    assert match_choice("+1.000E+05", [1e4, 1e5]) == 1e5
    o = Opt("x", "x", kind="choice", choices=["NHLD", "NAUT", "MID"], indexed=True)
    assert o.convert("2") == "MID"
    b = Opt("r", "r", kind="bool", bools=("EXT", "INT"))
    assert b.convert("EXT") is True and b.encode(False) == "INT"
    n = Opt("c", "c", kind="number", scale=1e-9)
    assert abs(n.convert("1.55E-06") - 1550.0) < 1e-9 and n.encode(1550.0) == "1.55e-06"


def test_datafile_header_round_trip(tmp_path):
    datafile.set_provider(lambda: {"locks": {"frep": {"text": "locked", "state": "ok"}}, "reference_10MHz": {"sa": True}})
    try:
        p = datafile.write_csv(str(tmp_path / "t.csv"), ["f_hz", "p_dbm"], columns=[[1.0, 2.0], [-10.0, -20.5]],
                               kind="test", meta={"note": "hello"})
    finally:
        datafile.set_provider(None)
    meta = datafile.read_header(p)
    assert meta["file_type"] == "test" and meta["software"].startswith("labtools 0.1")
    assert meta["locks"]["frep"]["text"] == "locked" and meta["note"] == "hello"
    rows = [r for r in csv.reader(open(p)) if r and not r[0].startswith("#")]
    assert rows[0] == ["f_hz", "p_dbm"] and rows[2] == ["2", "-20.5"]


def test_pc_fft_scaling():
    dt = 1e-9
    t = np.arange(100_000) * dt
    v = 0.5 * np.sin(2 * np.pi * 12.3e6 * t)
    f, a = amplitude_spectrum(v, dt, "hann", "dBV")
    i = int(np.argmax(a))
    assert abs(f[i] - 12.3e6) < 20e3 and abs(a[i] - 20 * np.log10(0.5 / np.sqrt(2))) < 0.1
    f, a = amplitude_spectrum(v, dt, "flattop", "Vrms")
    assert abs(a.max() - 0.5 / np.sqrt(2)) < 0.005


class _Flaky:
    def __init__(self, n):
        self.n, self.calls, self.closed = n, 0, False

    def poll(self):
        self.calls += 1
        if self.n == 0:
            raise IOError("unplugged")
        return {"ok": self.n}

    def close(self):
        self.closed = True

    def safe_state(self):
        pass


def test_worker_reconnects(monkeypatch):
    pytest.importorskip("PySide6")
    from labtools.gui.worker import DeviceWorker
    monkeypatch.setattr(DeviceWorker, "RECONNECT_BACKOFF", (0.05,))
    dead, alive = _Flaky(0), _Flaky(1)
    tries = []

    def reopen():
        tries.append(1)
        if len(tries) < 2:
            raise IOError("still gone")
        return alive
    w = DeviceWorker("x", dead, poll_s=0.02, reopen=reopen)
    t_end = time.time() + 5
    while time.time() < t_end and w.device is not alive:
        time.sleep(0.02)
    w.stop(safe=False)
    assert w.device is alive and dead.closed and len(tries) >= 2 and not w.reconnecting


def test_instrument_scales_and_references(bench):
    from labtools.addonkit import REGISTRY
    osa = bench.osa; scope = bench.scope
    # sa not in Lab Tools
    osa.set_level_scale("lin")
    assert osa.get_level_scale() == "lin"
    assert scope.write_option("ext_ref", True) is True
    scope.write_option("ch1_scale", 0.05)
    assert scope.read_option("ch1_scale") == 0.05
    vdiv = scope.autorange_vertical(1)
    assert vdiv in (0.1, 0.2, 0.5)                           # a 1-2-5 step
    roles = {r.role: r.mode for r in REGISTRY.references}
    assert roles.get("scope") == "switch"


def test_every_driver_reads_all_its_options(bench):
    for role in ("osa", "scope", "powermeter", "sa"):
        dev = getattr(bench, role)
        vals = dev.read_options()
        errs = vals.pop("_errors", {})
        assert not errs, (role, errs)
        assert len(vals) >= 5, role
