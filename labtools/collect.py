"""Data collection: one linked collection from several instruments, with setting steps and loops.

The pieces, all Qt-free (the Data collection page drives them; scripts can too):

* What an instrument can record (:func:`quantities_for`): the measurements its add-on declares with
  ``api.add_collect(kind, channels=[Channel…])`` plus — unless the add-on says otherwise — every *readable*
  number / on-off setting in its driver's ``OPTIONS`` list ("Settings · <group>").
* What can be stepped (:func:`settable_for`): every *writable* setting in its ``OPTIONS`` list (number, int,
  choice, bool, text) — the generator frequency, the analyzer center frequency, a laser wavelength …
* :class:`Plan` — the instruments, sample rate, and either a sample period (how long) or a list of **steps**
  (each: the setting values to write, then how many samples to record), how many **loops** of the whole thing,
  the settle time after writing settings and the pause between loops.
* :class:`Collection` — runs a plan, linked: every instrument samples on one clock (slot k of a segment at
  t0 + k × interval), one CSV row per slot with every instrument's values and the time each was read, the loop
  and step and the stepped settings' values. All or none: if any instrument can't start, none start; if one fails
  while running (5 failed reads in a row, or a setting can't be written) the whole collection stops.

The phases a collection goes through: ``applying`` (writing a step's settings, each read back) → ``settling`` →
``sampling`` → (next step …) → ``pause`` between loops → … → done / stopped / error.
"""
from __future__ import annotations

import csv
import json
import math
import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

NAN = float("nan")


# ---- what an instrument offers ----------------------------------------------------------------------------------
@dataclass
class Channel:
    """One quantity a sample can record. ``read(device, cache, options)`` runs on the instrument's thread;
    ``cache`` is shared by the quantities of one sample (read a multi-value reply once)."""
    key: str
    label: str
    unit: str
    read: Callable[[Any, Dict[str, Any], Dict[str, Any]], Any]
    group: str = "Measurements"
    default: bool = False


@dataclass
class CollectSpec:
    channels: List[Channel] = field(default_factory=list)
    options: List[Tuple[str, str, Any, str]] = field(default_factory=list)    # (key, label, default, kind)
    settings: bool = True
    exclude: Tuple[str, ...] = ()
    hint: str = ""
    no_step: Tuple[str, ...] = ()      # settings that may be recorded but never stepped (emission, interlocks …)


def cached(cache: Dict[str, Any], name: str, fn: Callable[[], Any]) -> Any:
    """Read once per sample: ``cached(cache, "status", dev.status)``."""
    if name not in cache:
        cache[name] = fn()
    return cache[name]


def _spec(kind: str) -> CollectSpec:
    from .addonkit import REGISTRY
    return REGISTRY.collect.get(kind) or CollectSpec()


def _driver_options(kind: str) -> list:
    from .addonkit import REGISTRY
    d = REGISTRY.drivers.get(kind)
    if d is None:
        return []
    try:
        cls = d.get()
    except Exception:
        return []
    try:                                   # drivers that build their list in options() (it doesn't use the instrument)
        return list(cls.options(object.__new__(cls)))
    except Exception:
        return list(getattr(cls, "OPTIONS", []) or [])


def _opt_reader(key: str):
    return lambda dev, cache, opts: dev.read_option(key)


def quantities_for(kind: str) -> List[Channel]:
    """Declared measurements, then the readable number / on-off settings (prefixed ``set.``)."""
    spec = _spec(kind)
    out = [c for c in spec.channels if c.key not in spec.exclude]
    if spec.settings:
        for o in _driver_options(kind):
            if o.get is None or o.kind not in ("number", "int", "bool") or o.key in spec.exclude:
                continue
            out.append(Channel(f"set.{o.key}", o.label, o.unit or ("0/1" if o.kind == "bool" else ""),
                               _opt_reader(o.key), f"Settings · {o.group}"))
    return out


def settable_for(kind: str) -> list:
    """Writable settings (Opt) that a step can change."""
    spec = _spec(kind)
    return [o for o in _driver_options(kind)
            if o.set is not None and o.kind in ("number", "int", "choice", "bool", "text")
            and o.key not in spec.exclude and o.key not in spec.no_step]


def options_for(kind: str):
    return _spec(kind).options


def hint_for(kind: str) -> str:
    return _spec(kind).hint


def _num(v):
    if isinstance(v, bool):
        return 1.0 if v else 0.0
    if isinstance(v, (int, float)):
        return float(v)
    return NAN


def read_sample(dev, chans: Sequence[Channel], average_n: int = 1, options: Optional[Dict[str, Any]] = None,
                clock: Callable[[], float] = time.time) -> Dict[str, Any]:
    """Read the quantities (averaged over ``average_n`` readings); runs on the instrument's worker thread."""
    n = max(1, int(average_n))
    sums: Dict[str, List[float]] = {c.key: [] for c in chans}
    t0 = clock()
    for _ in range(n):
        cache: Dict[str, Any] = {}
        for c in chans:
            try:
                v = _num(c.read(dev, cache, options or {}))
            except Exception:                            # one quantity failing doesn't lose the others
                v = NAN
            sums[c.key].append(v)
    t1 = clock()
    vals = {}
    for k, xs in sums.items():
        fx = [x for x in xs if math.isfinite(x)]
        vals[k] = (sum(fx) / len(fx)) if fx else NAN
    if chans and not any(math.isfinite(v) for v in vals.values()):
        raise RuntimeError("no quantity could be read")
    return {"t": (t0 + t1) / 2, "read_s": t1 - t0, "values": vals}


# ---- the plan --------------------------------------------------------------------------------------------------
@dataclass
class CollectConfig:
    """One instrument in the collection."""
    role: str = ""
    kind: str = ""
    channels: List[str] = field(default_factory=list)
    average_n: int = 1
    options: Dict[str, Any] = field(default_factory=dict)
    label: str = ""


@dataclass
class Stepped:
    """A setting the steps change: ``role``'s Opt ``key``."""
    role: str
    key: str
    label: str = ""
    unit: str = ""

    @property
    def id(self) -> str:
        return f"{self.role}.{self.key}"


@dataclass
class Step:
    samples: int
    values: Dict[str, Any] = field(default_factory=dict)     # Stepped.id -> value to write


@dataclass
class Plan:
    items: List[CollectConfig]
    interval_s: float = 1.0
    duration_s: float = 600.0          # without steps: how long (0 = until stopped)
    stepped: List[Stepped] = field(default_factory=list)
    steps: List[Step] = field(default_factory=list)
    loops: int = 1                     # 0 = until stopped
    settle_s: float = 0.0              # after writing a step's settings
    loop_pause_s: float = 0.0          # between loops
    restore: bool = False              # afterwards, write back the stepped settings' values from before the start

    def segments(self) -> List[Optional[int]]:
        """Samples per segment of one loop: one per step, or one segment of the sample period."""
        if self.steps:
            return [max(1, int(s.samples)) for s in self.steps]
        return [int(math.floor(self.duration_s / self.interval_s + 1e-9)) + 1 if self.duration_s > 0 else None]

    def samples_per_loop(self) -> Optional[int]:
        seg = self.segments()
        return None if any(s is None for s in seg) else sum(seg)

    def estimated_s(self) -> Optional[float]:
        per = self.samples_per_loop()
        if per is None or self.loops == 0:
            return None
        one = per * self.interval_s + len(self.steps) * self.settle_s
        return self.loops * one + (self.loops - 1) * self.loop_pause_s


def check_ready(items: List[CollectConfig], connected: Callable[[str], bool], plan: Optional[Plan] = None) -> List[str]:
    """Why the linked collection can't start ([] = it can). Every instrument must be able to run."""
    why = []
    if not items:
        why.append("add at least one instrument")
    roles = [c.role for c in items]
    for i, c in enumerate(items, 1):
        name = f"Instrument {i}" + (f" ({c.label})" if c.label and c.role else "")
        if not c.role:
            why.append(f"{name}: choose an instrument")
            continue
        if roles.count(c.role) > 1:
            why.append(f"{name}: chosen twice — one card per instrument")
        if not connected(c.role):
            why.append(f"{name}: not connected")
        stepped_here = plan is not None and plan.steps and any(s.role == c.role for s in plan.stepped)
        if not c.channels and not stepped_here:        # an instrument that is only stepped needs no quantity
            why.append(f"{name}: no quantity chosen (or step one of its settings)")
    if plan is not None:
        if plan.interval_s <= 0:
            why.append("the sample rate must be above 0")
        if plan.steps:
            for s in plan.stepped:
                if s.role not in roles:
                    why.append(f"step setting {s.label or s.id}: its instrument isn't in the collection")
                elif not connected(s.role):
                    why.append(f"step setting {s.label or s.id}: instrument not connected")
            for n, st in enumerate(plan.steps, 1):
                missing = [s.label or s.id for s in plan.stepped if st.values.get(s.id) in (None, "")]
                if missing:
                    why.append(f"step {n}: no value for {', '.join(missing)}")
                if int(st.samples) < 1:
                    why.append(f"step {n}: at least 1 sample")
    return list(dict.fromkeys(why))


def fill_values(start: float, stop: float, count: int = 0, step: float = 0.0, log: bool = False) -> List[float]:
    """Values for a sweep of one setting: ``count`` points (linear or log) or every ``step`` from start to stop."""
    if log:
        if start <= 0 or stop <= 0:
            raise ValueError("a log sweep needs start and stop above 0")
        n = max(2, int(count or 2))
        return [start * (stop / start) ** (i / (n - 1)) for i in range(n)]
    if count and count > 0:
        n = int(count)
        return [start] if n == 1 else [start + (stop - start) * i / (n - 1) for i in range(n)]
    if step == 0:
        raise ValueError("give a number of points or a step")
    step = abs(step) if stop >= start else -abs(step)
    n = int(math.floor((stop - start) / step + 1e-9)) + 1
    return [start + i * step for i in range(n)]


_SI = {"T": 1e12, "G": 1e9, "M": 1e6, "k": 1e3, "K": 1e3, "m": 1e-3, "u": 1e-6, "µ": 1e-6, "n": 1e-9, "p": 1e-12}


def parse_value(text: Any, opt) -> Any:
    """A step value typed in the table → the value to write for ``opt`` (an Opt).

    Numbers take SI prefixes and an optional unit ("1.5k", "10 MHz", "200u", "-3 dBm" → -3); choices take the
    label or the value (any case); on/off settings take on/off, 1/0, true/false, yes/no. Raises ValueError."""
    if text is None or (isinstance(text, str) and not text.strip()):
        raise ValueError("no value")
    if opt.kind in ("number", "int"):
        if isinstance(text, (int, float)) and not isinstance(text, bool):
            v = float(text)
        else:
            t = str(text).strip().replace(" ", "")
            unit = (opt.unit or "").replace(" ", "")
            if unit and t.lower().endswith(unit.lower()):
                t = t[: -len(unit)]
            mult = 1.0
            if t and t[-1] in _SI and not (t[-1] in "mM" and unit.lower() == "dbm"):
                mult, t = _SI[t[-1]], t[:-1]
            try:
                v = float(t) * mult
            except ValueError:
                raise ValueError(f"{text!r} isn't a number") from None
        if opt.lo is not None and v < opt.lo or opt.hi is not None and v > opt.hi:
            raise ValueError(f"{text} is outside {opt.lo} … {opt.hi}")
        return int(round(v)) if opt.kind == "int" else v
    if opt.kind == "bool":
        t = str(text).strip().lower()
        if t in ("on", "1", "true", "yes", "ext"):
            return True
        if t in ("off", "0", "false", "no", "int"):
            return False
        raise ValueError(f"{text!r}: use on / off")
    if opt.kind == "choice":
        t = str(text).strip()
        for label, value in opt.pairs():
            if t.lower() in (str(label).lower(), str(value).lower()):
                return value
        raise ValueError(f"{text!r} isn't one of: {', '.join(str(lbl) for lbl, _ in opt.pairs())}")
    return str(text)


# ---- running -------------------------------------------------------------------------------------------------------
class InstrumentRun:
    def __init__(self, cfg: CollectConfig):
        self.cfg, self.label = cfg, cfg.label or cfg.role
        want = set(cfg.channels)
        self.chans = [c for c in quantities_for(cfg.kind) if c.key in want]
        self.k = 0
        self.busy = False
        self.n = 0
        self.missed = 0
        self.errors = 0
        self.errors_in_row = 0
        self.last: Dict[str, Any] = {}
        self.last_read_s: Optional[float] = None
        self.detail = ""

    def sample(self, dev):
        return read_sample(dev, self.chans, self.cfg.average_n, self.cfg.options)


class Collection:
    ERRORS_IN_ROW_STOP = 5

    def __init__(self, plan: Plan, folder: str, name: str = "", clock: Callable[[], float] = time.time):
        self.plan, self.folder, self.name, self.clock = plan, folder, name, clock
        self.runs = [InstrumentRun(c) for c in plan.items]
        self.status, self.detail = "ready", ""
        self.phase = ""
        self.gen = 0                        # segment counter (a late read of an old segment is dropped)
        self.loop = 0                       # 1-based while running
        self.step = 0                       # 1-based index into the steps (0 = no steps)
        self.t_start: Optional[float] = None
        self.t_end: Optional[float] = None
        self.t_seg: Optional[float] = None  # start of the current sampling segment
        self.t_wait: Optional[float] = None # end of settling / pause
        self.rows = 0
        self.samples_done = 0               # slots finished over the whole collection
        self.path = self.settings_path = ""
        self.applied: Dict[str, Any] = {}   # Stepped.id -> value read back after writing
        self.before: Dict[str, Any] = {}    # Stepped.id -> value before the collection (for restore)
        self.writes: List[Tuple[str, str, Any]] = []      # (role, key, value) waiting to be sent
        self.writes_out: Dict[Tuple[str, str], Any] = {}  # sent, waiting for the reply
        self.log: List[str] = []
        self._fh = self._w = None
        self._pending: Dict[int, Dict[int, Dict[str, Any]]] = {}
        self._written_to = 0
        self._t_flush = 0.0
        self._snapshots: Dict[str, Any] = {}

    # ---- lifecycle ------------------------------------------------------------------------------------------
    def start(self, snapshots: Optional[Dict[str, Any]] = None, before: Optional[Dict[str, Any]] = None) -> None:
        why = check_ready(self.plan.items, lambda role: True, self.plan)
        if why:
            raise ValueError("; ".join(why))
        os.makedirs(self.folder, exist_ok=True)
        self.t_start = self.clock()
        stamp = time.strftime("%Y%m%d_%H%M%S", time.localtime(self.t_start))
        base = "_".join(x for x in (self.name.strip().replace(" ", "_"), stamp) if x)
        base = "".join(ch for ch in base if ch.isalnum() or ch in "._-") or "collection"
        self.path = os.path.join(self.folder, base + ".csv")
        self.settings_path = os.path.join(self.folder, base + "_settings.json")
        self._fh = open(self.path, "w", newline="", encoding="utf-8")
        self._w = csv.writer(self._fh)
        head = ["loop", "step", "slot", "slot_time", "slot_t_unix"]
        head += [f"{s.id} ({s.unit})" if s.unit else s.id for s in self.plan.stepped]
        for r in self.runs:
            head.append(f"{r.cfg.role}.t_read")
            head += [f"{r.cfg.role}.{c.key} ({c.unit})" if c.unit else f"{r.cfg.role}.{c.key}" for c in r.chans]
        self._w.writerow(head)
        self._snapshots = snapshots or {}
        self.before = dict(before or {})
        self.status, self.t_end = "running", None
        self.write_settings()
        self._begin_loop(1)

    def _note(self, msg: str):
        self.log.append(f"{time.strftime('%H:%M:%S', time.localtime(self.clock()))} {msg}")

    def _begin_loop(self, n: int):
        self.loop = n
        self._note(f"loop {n} starts")
        self._begin_segment(1 if self.plan.steps else 0)

    def _begin_segment(self, step: int):
        self.step = step
        self.gen += 1                       # reads still in flight from the last segment are dropped
        for r in self.runs:
            r.k, r.busy = 0, False
        self._pending.clear()
        self._written_to = 0
        if step and self.plan.steps:
            vals = self.plan.steps[step - 1].values
            self.writes = [(s.role, s.key, vals.get(s.id)) for s in self.plan.stepped]
            self.writes_out = {}
            self.phase = "applying"
            self._note(f"step {step}: writing " + ", ".join(f"{s.label or s.id} = {vals.get(s.id)}"
                                                           for s in self.plan.stepped))
            if not self.writes:
                self._settle()
        else:
            self._sampling()

    def _settle(self):
        if self.plan.settle_s > 0 and self.step:
            self.phase, self.t_wait = "settling", self.clock() + self.plan.settle_s
        else:
            self._sampling()

    def _sampling(self):
        self.phase, self.t_seg = "sampling", self.clock()

    def segment_samples(self) -> Optional[int]:
        seg = self.plan.segments()
        return seg[self.step - 1] if self.step else seg[0]

    # ---- writing step settings (the page sends them, one job each, and reports back) -----------------------------
    def next_write(self) -> Optional[Tuple[str, str, Any]]:
        if self.status != "running" or self.phase != "applying" or not self.writes:
            return None
        w = self.writes.pop(0)
        self.writes_out[(w[0], w[1])] = w[2]
        return w

    def write_done(self, role: str, key: str, readback: Any) -> None:
        if self.status != "running":
            return
        val = self.writes_out.pop((role, key), None)
        self.applied[f"{role}.{key}"] = readback if readback is not None else val
        if self.phase == "applying" and not self.writes and not self.writes_out:
            self._note(f"step {self.step}: settings written")
            self._settle()

    def write_failed(self, role: str, key: str, e: Exception) -> None:
        if self.status != "running":
            return
        self.writes_out.pop((role, key), None)
        self.finish("error", f"step {self.step}: can't set {role}.{key} ({e}) — the linked collection stopped")

    # ---- the clock ----------------------------------------------------------------------------------------------
    def tick(self, now: Optional[float] = None) -> None:
        """Phase changes driven by time: settled, pause over, segment period over."""
        if self.status != "running":
            return
        now = self.clock() if now is None else now
        if self.phase in ("settling", "pause") and now >= (self.t_wait or 0):
            if self.phase == "settling":
                self._sampling()
            else:
                self._begin_loop(self.loop + 1)
            return
        if self.phase == "sampling":
            planned = self.segment_samples()
            if planned is None:
                return
            end = self.t_seg + planned * self.plan.interval_s          # the end of the last slot
            if now < end:
                return
            # a read started inside its slot still counts: wait for reads in flight (but not for ever)
            hard = now > end + max(10.0, 5 * self.plan.interval_s)
            if any(r.busy and r.k < planned for r in self.runs) and not hard:
                for r in self.runs:
                    if not r.busy and r.k < planned:
                        r.missed += planned - r.k
                        r.k = planned
                return
            for r in self.runs:                           # the slots nobody read before the time ran out
                if r.k < planned:
                    r.missed += planned - r.k
                    r.k = planned
                    r.busy = False
            self._segment_done()

    def open_slot(self, now: float) -> int:
        return int(math.floor((now - self.t_seg) / self.plan.interval_s + 1e-9))

    def due(self, i: int, now: Optional[float] = None) -> bool:
        r = self.runs[i]
        if self.status != "running" or self.phase != "sampling" or r.busy:
            return False
        now = self.clock() if now is None else now
        planned = self.segment_samples()
        if planned is not None and r.k >= planned:
            return False
        if now >= self.t_seg + r.k * self.plan.interval_s:
            r.read_gen = self.gen           # the caller starts the read now
            return True
        return False

    def taken(self, i: int, res: Dict[str, Any]) -> None:
        r = self.runs[i]
        if getattr(r, "read_gen", self.gen) != self.gen:
            return                          # a read from a segment that already ended
        r.busy = False
        if self.status != "running" or self.phase != "sampling":
            return
        r.errors_in_row = 0
        self._pending.setdefault(r.k, {})[i] = res
        r.last, r.last_read_s = res["values"], res.get("read_s")
        r.n += 1
        self._advance(r)

    def failed(self, i: int, e: Exception) -> None:
        r = self.runs[i]
        if getattr(r, "read_gen", self.gen) != self.gen:
            return
        r.busy = False
        if self.status != "running" or self.phase != "sampling":
            return
        r.errors += 1
        r.errors_in_row += 1
        r.detail = f"read failed: {e}"
        r.missed += 1
        self._advance(r)
        if r.errors_in_row >= self.ERRORS_IN_ROW_STOP and self.status == "running":
            self.finish("error", f"{r.label}: {self.ERRORS_IN_ROW_STOP} failed reads in a row ({e}) — "
                                 "the linked collection stopped")

    def _advance(self, r: InstrumentRun) -> None:
        k_next = r.k + 1
        k_now = self.open_slot(self.clock())
        if k_now > k_next:                                 # only slots that passed unread are missed
            r.missed += k_now - k_next
            k_next = k_now
        planned = self.segment_samples()
        if planned is not None:
            k_next = min(k_next, planned)
        r.k = k_next
        self._write_rows()
        if planned is not None and all(x.k >= planned for x in self.runs) and self.status == "running":
            self._segment_done()

    def _segment_done(self):
        self._write_rows(final=True)
        planned = self.segment_samples() or 0
        self.samples_done += planned
        if self.plan.steps and self.step < len(self.plan.steps):
            self._begin_segment(self.step + 1)
            return
        if self.plan.loops == 0 or self.loop < self.plan.loops:
            if self.plan.loop_pause_s > 0:
                self.phase, self.t_wait = "pause", self.clock() + self.plan.loop_pause_s
                self._note(f"loop {self.loop} done; pause {self.plan.loop_pause_s:g} s")
            else:
                self._begin_loop(self.loop + 1)
            return
        self.finish("done")

    def _write_rows(self, final: bool = False) -> None:
        if self._w is None:
            return
        upto = max((r.k for r in self.runs), default=0) if final else min((r.k for r in self.runs), default=0)
        for k in range(self._written_to, upto):
            got = self._pending.pop(k, {})
            if not got:
                continue
            ts = self.t_seg + k * self.plan.interval_s
            row = [self.loop, self.step or "", k,
                   time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)) + f".{int((ts % 1) * 1000):03d}",
                   f"{ts:.3f}"]
            row += [self.applied.get(s.id, "") for s in self.plan.stepped]
            for i, r in enumerate(self.runs):
                res = got.get(i)
                if res is None:
                    row += [""] * (1 + len(r.chans))
                    continue
                row.append(f"{res['t']:.3f}")
                for c in r.chans:
                    v = res["values"].get(c.key, NAN)
                    row.append("" if not isinstance(v, float) or not math.isfinite(v) else f"{v:.10g}")
            try:
                self._w.writerow(row)
            except Exception as e:
                self.status, self.detail = "error", f"can't write the file: {e}"
                return
            self.rows += 1
        self._written_to = max(self._written_to, upto)
        now = self.clock()
        if now - self._t_flush > 2.0 and self._fh:
            self._t_flush = now
            try:
                self._fh.flush()
            except Exception:
                pass

    # ---- the end ------------------------------------------------------------------------------------------------
    def finish(self, status: str = "done", detail: str = "") -> None:
        if self.status != "running":
            return
        if self.phase == "sampling":
            self._write_rows(final=True)
        self.status, self.detail, self.t_end, self.phase = status, detail, self.clock(), ""
        self._note(f"{status}" + (f": {detail}" if detail else ""))
        try:
            if self._fh:
                self._fh.close()
        except OSError:
            pass
        self._fh = self._w = None
        self.write_settings()

    def restore_writes(self) -> List[Tuple[str, str, Any]]:
        """Afterwards (option): the stepped settings' values from before the start."""
        if not self.plan.restore:
            return []
        return [(s.role, s.key, self.before[s.id]) for s in self.plan.stepped if self.before.get(s.id) is not None]

    def settings_used(self) -> Dict[str, Any]:
        p = self.plan
        return {"collection": self.name, "linked": True, "sample_rate_hz": 1.0 / p.interval_s,
                "time_between_samples_s": p.interval_s,
                "sample_period_s": (p.duration_s or "until stopped") if not p.steps else None,
                "steps": [{"samples": s.samples, "settings": s.values} for s in p.steps],
                "stepped_settings": [{"id": s.id, "label": s.label, "unit": s.unit} for s in p.stepped],
                "loops": p.loops or "until stopped", "settle_s": p.settle_s, "pause_between_loops_s": p.loop_pause_s,
                "restore_afterwards": p.restore, "values_before": self.before,
                "started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.t_start)) if self.t_start else None,
                "file": os.path.basename(self.path),
                "instruments": [{"instrument": r.label, "role": r.cfg.role, "kind": r.cfg.kind,
                                 "quantities": [{"key": c.key, "label": c.label, "unit": c.unit} for c in r.chans],
                                 "average_n": r.cfg.average_n, "options": r.cfg.options} for r in self.runs]}

    def write_settings(self):
        doc = {"settings_used": self.settings_used(), "instrument_settings_at_start": self._snapshots,
               "result": {"status": self.status, "detail": self.detail, "rows": self.rows, "loops_done":
                          self.loop if self.status != "running" else self.loop - 1,
                          "finished": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.t_end))
                          if self.t_end else None,
                          "instruments": {r.cfg.role: {"samples": r.n, "missed": r.missed, "errors": r.errors}
                                          for r in self.runs}},
               "events": self.log}
        try:
            with open(self.settings_path, "w", encoding="utf-8") as fh:
                json.dump(doc, fh, indent=2, default=str)
        except OSError:
            pass

    # ---- status ---------------------------------------------------------------------------------------------------
    def progress(self) -> Optional[float]:
        """0…1 over the whole collection (all loops), or None when it runs until stopped."""
        per = self.plan.samples_per_loop()
        if per is None or self.plan.loops == 0 or self.t_start is None:
            return None
        if self.status == "done":
            return 1.0
        total = per * self.plan.loops
        cur = 0
        if self.phase == "sampling":
            cur = min((r.k for r in self.runs), default=0)
        return max(0.0, min(1.0, (self.samples_done + cur) / total))

    def actual_rate_hz(self, i: int) -> float:
        r = self.runs[i]
        if not self.t_start or r.n < 2:
            return NAN
        el = (self.t_end or self.clock()) - self.t_start
        return r.n / el if el > 0 else NAN
