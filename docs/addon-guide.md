# labtools add-on design guide

This guide is for adding a new instrument (or a whole process) to the bench software. You only write the instrument's code and its window. Discovery, settings, threading, logging, the simulator and the add-on manager are already handled by the shell.

**Fastest start:** go to Settings → Add-ons… → **New add-on from template…**. This creates a working SCPI instrument add-on in your add-on folder, with a driver, a window, a simulator and tests. Edit it, tick it, and restart.

---

## 1. How the app is put together

```
labtools (the shell)                     add-ons (folders with addon.toml)
───────────────────────────────          ─────────────────────────────────────────────
settings · discovery engine ·            comb_lock   module  FFC-100, comb OPL, FPGA, comb lock sequence
worker threads · GUI frame ·             laser_lock  module  laser, OPL #2, Rigol, Laser lock page
add-on manager · simulator world         hp8563e · aq6370c · hp8163a · wbsg2 ·
options tabs · data-file headers         jds6600 · superk                   tools (one instrument each)
        ▲
        │   register(api)                                   │
        └──────────── REGISTRY ◄────────────────────────────┘
```

* **Shell.** The shell knows no instruments. It reads everything from `labtools.addonkit.REGISTRY`.
* **Add-on.** An add-on is a folder that holds an `addon.toml` and a Python package. The loader imports it and calls `register(api)`.
  * A **module** bundles the instruments and pages of one process.
  * A **tool** is one instrument.
* **Role.** A role is a job on the bench (`opl1`, `laser`, `powermeter`, `dmm`). A role accepts one or more instrument **kinds** (driver types). Found instruments are matched to roles by serial number, so a moved COM port or GPIB address doesn't matter.
* **Capability.** A capability is a promise about a role's interface (`scope`, `spectrum`, `meter`, …). Other add-ons find instruments by capability, never by name. That is how the comb module's auto-tune can use any scope you install (see §5).

**Startup order:** settings → add-ons load (requirements are installed the first time; see §11) → simulator, if `--sim` → main window → device finder.

**Add-on folders**, scanned in this order. The first folder wins when two hold the same id, so a copy in your own folder overrides the built-in one:

1. the folders in Settings → Add-ons (default `Documents\labtools addons`)
2. the built-in folder `labtools/addons`

Every add-on is importable as `labtools_addons.<id>` after loading. In a script, `labtools.addon("<id>")` loads one add-on and returns its package.

---

## 2. Folder layout

```
my_instrument/                 ← folder name = add-on id
├── addon.toml                 manifest (read without importing code)
├── __init__.py                register(api); re-export the driver class for scripts
├── driver.py                  the instrument class — no Qt
├── window.py                  the GUI (imported only when the GUI runs)
├── sim.py                     simulated instrument (install(world))
└── tests/test_my_instrument.py
```

A module also has a `pages/` folder with one file per page, sequence files (`*_sequence.py`), and `overview.py` for its Overview cards.

### addon.toml

| key | meaning |
|---|---|
| `id` | lower-case letters, digits, `_`; must equal the folder name |
| `name` | shown everywhere in the GUI |
| `type` | `"tool"` (one instrument) or `"module"` (instruments plus pages for a process) |
| `version` | your version; a change is recorded in the settings the first time it loads |
| `category` | groups the manager list (Oscilloscopes, Analyzers, Generators, Meters, Light sources, Modules …) |
| `description` | one line; keep it on a single line |
| `requires` | pip requirement strings, installed automatically on first load, e.g. `["pyvisa>=1.11"]` |
| `depends` | add-on ids that must load first, e.g. `["comb_lock"]`. The manager ticks them for you |
| `optional` | add-ons you use when present (documentation only) |
| `labtools` | core version specifier, e.g. `">=0.4"` (options tables and `add_reference` need 0.4) |
| `default_enabled` | whether a newly found add-on starts ticked |

---

## 3. register(api) — what an add-on can contribute

```python
def register(api):
    api.add_device("hp8163a", HP8163A, "HP 8163A lightwave multimeter")
    api.add_role("powermeter", "Optical power meter · HP 8163A", ["hp8163a"],
                 capabilities=("meter",), poll_s=2.0, bench_row=True, order=42)
    api.add_visa_classifier(lambda idn: "hp8163a" if "8163" in idn else None)
    api.add_window("powermeter", "Optical power meter ↗", "window:PowerMeterWindow", role="powermeter")
    api.add_summary("powermeter", _summary)
    api.add_sim("sim:install")
```

GUI classes are given as `"module:Class"` strings relative to your package. That way a script that never opens the GUI never imports Qt.

| method | use it for |
|---|---|
| `add_device(kind, cls, label)` | your driver class |
| `add_role(role, label, kinds, capabilities=(), poll_s=1.0, bench_row=False, order=100)` | the job it does. Calling it for an existing role **adds** your kind (plugging a new model into another add-on's role). `poll_s` may be a callable `settings -> seconds` |
| `add_visa_classifier(fn)` | VISA instrument that answers `*IDN?`: `fn(idn) -> kind or None` |
| `add_visa_probe(name, fn, priority)` | GPIB instrument that does **not** answer `*IDN?`: `fn(inst, resource, bus, opts) -> Found or None` |
| `add_serial_probe(name, match, probe, exclusive=False, priority=50)` | USB-serial instrument (see §6) |
| `add_scanner(name, label, fn)` | anything else (Ethernet discovery, a drive …): `fn(opts) -> [Found]` |
| `add_opener(kind, fn)` | how to open a found serial or network instrument. VISA instruments need none |
| `api.serial_opener(Cls, baud, timeout, **kw)` | ready-made opener for `Cls(port, ser=…)`; a keyword can be a callable of the `Found` |
| `on_connect(kind, fn)` | `fn(device, settings)` right after the GUI opens it |
| `add_safe_standby(role, text)` | Safe standby and quit call `safe_state()` on this role |
| `add_page(key, label, cls, role=None, section="", order=100)` | a main-window page; `section` groups the navigation (defaults to your add-on name) |
| `add_window(key, label, cls, role=None, order=100)` | a separate instrument window, listed under INSTRUMENT WINDOWS |
| `add_overview_panel(key, cls, span="card"/"wide", order)` | a panel on the Overview page |
| `add_chain_pill(key, caption, role, fn, order)` | a pill in the top lock-chain bar; `fn(poll, settings) -> (text, state)` |
| `add_summary(role, fn)` | one-line live text in the Overview "Bench instruments" table |
| `add_menu_action(menu, label, fn)` | a menu entry; `fn(main_window)` |
| `add_reference(role, input, mode, status=fn, option=key, detail=fn, note="")` | a row in the Overview **10 MHz reference · GPS** list. `mode`: `"switch"` (the list's Enable box writes bool option `option`), `"auto"` (switches by itself), `"always"` (hard-wired), `"status"` (read-only). `status(poll) -> True/False/None` says whether it is on the reference now, so put that value in `poll()` |
| `add_sim(fn)` | `fn(world)` builds your simulated instrument (`"sim:install"` works) |
| `add_collect(kind, channels=(), options=(), settings=True, exclude_settings=(), hint="", no_step=())` | how the instrument shows up in **Data collection**: measurements it can record, collection options, settings never to step (§8a) |

If `register` raises an exception, everything that add-on registered is rolled back and the manager shows the traceback. The rest of the app keeps running.

---

## 4. The driver (driver.py)

Subclass `labtools.Device` (from `labtools.core.base`). These rules are what make the GUI, scripts, restore and Safe standby behave the same for every instrument:

1. **Constructor.**
   * VISA: `Cls(resource=None, inst=None, …)`. Wrap the connection in `VisaInstrument(resource, inst=inst)`.
   * Serial: `Cls(port=None, ser=None, …)`. Use `SerialLine` for line protocols.
   * Accept an already-open `inst`/`ser`, because discovery and the simulator hand you one.
2. **`KIND`, `LABEL`**, and `identify() -> Identity(kind, model, serial, firmware, raw)`. The serial number is what roles are matched on.
3. **`snapshot()`** reads settings and **never changes anything**. It must be JSON-friendly.
4. **`poll()`** is fast (aim for under 200 ms). It runs in the worker thread every `poll_s` and returns a flat dict of plain values. The GUI's `on_poll` and the REC logger use it.
5. **`RESTORABLE`** lists the snapshot keys that `restore()` may write back. Never put outputs, emission or servo enables in it, because restore must never switch anything on.
6. **`safe_state()`** puts the instrument in a walk-away-safe state (outputs off). It is called on `with` exit, on Safe standby (if registered) and on quit.
7. **Hard limits live in the driver.** Out-of-range values raise `SafetyError`, so scripts can't skip them. The GUI no longer asks before outputs go on (Settings → "Ask before actions" brings the dialogs back); a driver may still want `confirm=True` for things that are dangerous from a script (the SuperK keeps it for emission).
8. **Thread safety.** `VisaInstrument` and `SerialLine` each hold a lock. If one operation needs several commands to stay together, wrap them in `with self._lock:`.
9. **No Qt, no GUI, no prints.** Raise `DeviceError` with a useful message.
10. `Cls.find(serial=None)` already works: it scans and opens the first matching unit.
11. **`OPTIONS`: every setting the instrument has**, even ones you don't use yet. The window's "Setup (all options)" tab is built from it, scripts get `read_options()` / `write_option(key, value)`, and data-file headers can include it.
12. **`REFERENCE`**: the key of the bool option that switches the 10 MHz reference input, `"auto"`, or `None`.

### The options table

```python
from labtools.core.base import Opt

OPTIONS = (
    #    key          label                  group        kind      get (query)  set (format, {v} = value)
    Opt("ext_ref",   "External 10 MHz ref", "Reference", "bool",   "FREF?",     "FREF {v}", bools=("EXT", "INT")),
    Opt("rbw_hz",    "Resolution BW",       "Bandwidth", "choice", "RB?",       "RB {v}",
        choices=[("auto", "AUTO"), ("1 kHz", 1e3), ("10 kHz", 1e4)]),
    Opt("center_nm", "Center",              "Wavelength", "number", ":SENS:WAV:CENT?", ":SENS:WAV:CENT {v}M",
        unit="nm", scale=1e-9, lo=600, hi=1700),          # GUI in nm, bus in metres
    Opt("level",     "Level scale",         "Level",     "choice", ":DISP:TRAC:Y1:SPAC?", ":DISP:TRAC:Y1:SPAC {v}",
        choices=[("log", "LOG"), ("linear", "LIN")], indexed=True),   # instrument replies 0 / 1
    Opt("error",     "Error queue",         "System",    "text",   ":SYST:ERR?"),          # no set → read-only
    Opt("preset",    "Preset",              "System",    "action", set="IP"),              # a button
)
```

* **kinds:** `choice` → dropdown (use it for every discrete setting: V/div, RBW, memory depth …), `bool` → checkbox, `number`/`int` → SI-aware entry (`unit` in Hz, s, V, W, m gets prefixes), `text`, `action` → button.
* **get/set** are SCPI strings sent through `option_query`/`option_write` (default: `self.io`), or callables `get(dev)` / `set(dev, value)` for anything else (serial protocols, registers).
* Replies are matched to choices exactly, numerically, by SCPI short form (`LOGarithmic` → `LOG`), or by index with `indexed=True`; `parse=fn` handles anything odd.
* Override `options(self)` instead of `OPTIONS` when the table depends on the unit (channels, installed modules).
* Keep `poll()` small; the Setup tab reads options on demand.

The comb lock module (`comb_lock/ffc100.py`, `sliceopl.py`, `slicefpga.py`) and the tools (`*/driver.py`) are worked examples.

---

## 5. Capabilities — using other add-ons' instruments

When your code needs "a scope" or "an analyzer", ask the registry instead of hard-coding a role:

```python
from labtools.addonkit import REGISTRY
roles = [r for r in REGISTRY.roles_with("scope") if hub.has(r)]
scope = hub.device(roles[0]) if roles else None
t, v = scope.capture(2)
```

Offer the choice in a combo box (the OPL auto-tune tab and the Laser lock page do this). If you declare a capability, implement its contract:

| capability | contract | provided by |
|---|---|---|
| `scope` | `capture(ch) -> (t_s, v_V)` numpy arrays; leaves the scope running | laser_lock (Rigol) |
| `spectrum` | `configure(center_hz=, span_hz=, rbw_hz=, vbw_hz=)`, `sweep_and_fetch() -> (f_Hz, dBm)` | hp8563e |
| `optical_spectrum` | `sweep_and_fetch() -> (wavelength_nm, level)` (dBm, or W on a linear scale) | aq6370c |
| `meter` | `read() -> float`, `configure(function, range=None)` | hp8163a (optical power in W) |
| `tunable_laser` | `set_wavelength_nm` (rounded to `grid_nm`), `get_wavelength_nm`, `set_power_w`, `set_power_dbm`, `output_on()`, `output_off`, `safe_state`, `stepped_sweep(...)`; `poll()` gives `wavelength_nm`, `output_on`, `power_w`, `power_dbm`, `grid_nm` | laser_lock (HP 8168D/E, SWS17101) |
| `function_generator` | `set_frequency_hz(ch, f)`, `set_amplitude_v(ch, v)`, `set_offset_v(ch, v)`, `set_output(ch, on)` | jds6600 |
| `rf_generator` | `set_ch1_hz`, `set_ch2_hz`, `set_power(level)` | wbsg2 |
| `opl` | the `SliceOPL` API | comb_lock (OPL #1), laser_lock (OPL #2) |
| `light_source` | `get_emission`, `set_emission(on, confirm=True)` | superk |

**A new model for an existing role** works the same way. For example, a new tunable laser:

```python
# addon.toml:  depends = ["laser_lock"]
def register(api):
    api.add_device("santec_tsl", SantecTSL, "Santec TSL-570")
    api.add_role("laser", "Tunable laser", ["santec_tsl"])     # adds the kind to laser_lock's role
    api.add_visa_classifier(lambda idn: "santec_tsl" if "TSL-570" in idn else None)
```

The Laser page and the Laser lock sequence then work with it, as long as it meets the `tunable_laser` contract.

---

## 6. Discovery — being found without upsetting anything

Pick the lightest mechanism that identifies your instrument:

1. **VISA, answers `*IDN?`.** Use a classifier only. Match on the model string.
2. **VISA (GPIB), silent to `*IDN?`.** Use a VISA probe. It runs after `*IDN?` times out and a device clear. Examples: `hp8563e` (`ID?`/`SER?`) and the SWS17101 status-byte read in `laser_lock`.
3. **USB-serial.** Use a serial probe.
   * `match(PortInfo)` decides from VID/PID only, without sending bytes. `info.usb_family` is one of `ftdi`, `cp210x`, `ch34x`, `stm32`, `prolific` or `cdc`. You also have `info.vid`, `info.pid` and `info.serial_number`.
   * Then `probe(info, opts)` sends the **one** read-only command that identifies the instrument and returns a `Found`.
   * Use the helpers: `with_serial(port, baud, timeout, fn)` (always closes the port), `idn_query(port, eol, timeout)` and `split_idn(reply)`.
   * Set `exclusive=True` if the instrument misbehaves on foreign commands (the WB-SG2 on FTDI). Once your probe claims a port, no other probe will talk to it.
4. **Ethernet or other.** Use a scanner. Read your test hooks with `HOOKS.get("myaddon.discover", real_fn)` so the simulator can replace them.

```python
Found(kind, address, bus, model="", serial="", firmware="", how="what you sent", raw=reply, extra={...})
```

`extra` is passed to your opener (e.g. a line ending found while probing). Serial finds get `extra["usb_serial"]` automatically; auto-reconnect uses it to find the instrument again if its COM port number changes.

**Rules.**
* Never send a command that changes state while probing.
* Keep timeouts short (`opts.serial_timeout`, default 0.5 s).
* Always close what you open.
* Bluetooth ports are skipped for you.

---

## 7. The GUI

### Window, page, or Overview panel?

* **Instrument window** (`InstrumentWindow`, from `labtools.gui.windows.base`): one instrument with its own controls. This is the default for tools.
* **Page** (`Page`, from `labtools.gui.page_base`): part of a process in the main window. Modules use pages.
* **Overview panel**: a compact status card. Subclass `RoleCard` from `labtools.gui.cards` and set `ROLE`, `TITLE` and `FIELDS`. Override `transform(d) -> (d, pill_text, pill_state)` if you need derived values.

### Layout conventions (match the existing windows)

```
┌ toolbar: action buttons, dBm|Linear, Ext 10 MHz ref …  ● CONNECTED  model · address · SN ┐   make_toolbar([...])
├ Control │ Setup (all options) ────────────────────────────────────────────────┤   self.add_tabs(body)
│ ┌ PANEL (main readouts, plots) ───────┐  ┌ PANEL (settings) ──────────┐       │
│ │ big Readouts, then controls, then   │  │ fields in W.grid(..., 2–3)  │       │   side column ≤ 420 px
│ │ a plot                              │  │ [Apply]                     │       │
│ └─────────────────────────────────────┘  └─────────────────────────────┘       │
└────────────────────────────────────────────────────────────────────────────┘
```

* **Panels.** Each `W.Panel(title, right_widget)` holds one subject. Put the most important number first, as `W.Readout(..., big=True)`.
* **Pills** (`W.Pill(text, state)`):
  * `ok` — good, locked or present
  * `warn` — needs attention, or an output is on
  * `bad` — fault
  * `idle` — off or unknown
* **Buttons.**
  * `"primary"` for the main action of a panel
  * `"danger"` for anything that turns something off abruptly or resets
  * `"ok"` for turning an output on
  * Don't add warnings. `W.confirm(...)` returns True at once unless the user ticked Settings → "Ask before
    actions"; use `W.notice(...)` only for information the user asked for.
* **Colours** come from `labtools.gui.theme` (`T.OK`, `T.WARN`, `T.BAD`, `T.MUTED`, `T.PLOT1-3`, `T.TRACE[0-3]` for scope channels). Never hard-code new colours.
* **Numbers in SI notation** (milli, micro, nano, pico …) everywhere:
  * keep values in base units (Hz, s, V, W, m) and let the widgets add the prefix
  * `W.EngEdit(value, "Hz")` accepts `20n` or `1.5M`; `W.NumEdit` for dB, ratios and counts
  * discrete settings are dropdowns (`W.combo`), never free number fields
  * `eng(value, unit)` (from `labtools.core.units`) for display; `Readout.set_si(value, "W")`, or
    `RoleCard` FIELDS format `"si:Hz:1e6"` (value given in MHz, shown with a prefix)
* **Plots:** `W.plot(height, "Power (W)", "Frequency (Hz)", title="…")`. Plots always auto-range; the mouse
  wheel scrolls the page and **Ctrl + wheel** zooms (Ctrl + drag pans, double-click returns to auto).
  An SI unit in the label gives prefixed ticks (feed Hz, the axis shows MHz). Right-click saves PNG or CSV.

### Threading — the one rule

**Never call the instrument from GUI code.** Every device call goes through the role's worker thread:

```python
self.call(lambda d: d.set_frequency_hz(1, f), on_done=lambda r: self.read(), log=f"CH1 {f} Hz")
```

* `on_done` runs back in the GUI thread with the return value. Errors are logged and shown in the status bar.
* `on_poll(d)` receives each poll dict in the GUI thread.
* `on_devices_changed()` runs when instruments connect or disconnect, and once when your window opens.
* Long jobs (sweeps, sequences) run in a `threading.Thread` and report back with Qt signals. Copy the `_Bridge(QObject)` pattern from `hp8563e/window.py` or `laser_lock/pages/process.py`.

### Settings and files

* `W.bind(settings, "ui.<role>.<field>", widget, default)` restores a field at start and saves every change. Keep all your keys under `ui.<role>.`.
* `self.save_columns(stem, header, columns)` writes a CSV to the data folder (`data_path()` gives a path).
* **Every data file carries the bench state in a header**: write CSVs with `labtools.datafile.write_csv(path,
  header, columns=…|rows=…, kind=…, meta={…})` (or `CSVLog` for append-mode logs). The `#` lines record time,
  software version, lock states, the 10 MHz reference list and every connected instrument's last poll;
  `pandas.read_csv(path, comment="#")` reads the data, `datafile.read_header(path)` the header.

### Widgets you get (`labtools.gui.widgets as W`)

* **Layout and containers:** `Panel`, `field`, `grid`, `hbox`, `vbox`, `scroll`
* **Readouts and status:** `Readout`, `Pill`, `StepRow` (sequence step lists), `LogView`
* **Inputs:** `Seg` (segmented buttons), `dspin`, `ispin`, `combo`, `set_combo_data`, `EngEdit`, `NumEdit`
* **Plots:** `plot`, `pen`, `History` (time series for trends)
* **Tables:** `table`, `set_row`
* **Dialogs:** `confirm`, `confirm_checks` (both silent unless confirmations are on), `notice`, `DiffDialog`
* **Setup tab:** `InstrumentWindow.add_tabs(body)`, or `OptionsPanel(hub, role)` from `labtools.gui.options_panel` on a page

### Auto-reconnect

You get it for free: after three failed polls the worker closes the instrument and reopens it with backoff
(2, 5, 10, 20, 30, 60 s), running your `on_connect` hooks again. Jobs sent meanwhile fail fast with "reconnecting".
Settings → "Reconnect instruments automatically" turns it off.

---

## 8. Modules: pages, sequences, chain pills

A module (see `comb_lock/` and `laser_lock/`) registers:

* its roles and drivers
* pages with a shared `section` (the navigation heading)
* Overview cards
* lock-chain pills
* its own process page

**Sequences** are plain Python classes (no Qt), following `comb_lock/gps_lock.py` and `laser_lock/laser_sequence.py`:

* `STEP_IDS` and `STEP_TITLES`; a `StepState(id, title, status, detail)` per step
* `run()` blocks; `start()` runs it in a thread
* `stop()` and `pause()` are honoured at `_checkpoint()`, and every wait has a timeout
* callbacks: `on_step`, `on_log`, `on_sample`, `ask(question, rows) -> bool`
* a `dry_run` parameter that reads everything and writes nothing

The page bridges the callbacks into the GUI with signals. `ask` blocks the sequence thread until the user answers a dialog.

**Reusing another module's code:** declare it in `depends` and import from `labtools_addons.<id>`. For example, `laser_lock` subclasses `comb_lock`'s `OPLPage` and reuses its simulator model.

---

## 8a. How an instrument shows up in Data collection

The **Data collection** page (DATA in the navigation) records several instruments together on one clock, can change
instrument settings after a number of samples (steps) and repeat the whole thing (loops). Every add-on's instrument
takes part. What it offers there comes from two places:

**1. Its settings — automatic.** Every `Opt` in the driver's options table appears by itself:

* each readable `number`, `int` or `bool` setting is a quantity the user can tick under *Settings* on the
  instrument's card (searchable — the Rigol has hundreds); its column is `<role>.set.<key> (<unit>)`;
* each writable `number`, `int`, `choice`, `bool` or `text` setting can be **stepped**: picked in the Steps panel,
  given a value per step, written with read-back before the step's samples (a write that fails stops the whole
  collection). Choice values are typed by name, numbers with SI prefixes and units, bools as on / off.

So a new add-on with a good `OPTIONS` table already works in Data collection without any extra code. Read-only
settings (`set=None`) are recorded but never offered for stepping. `action` options are never used.

**2. Its measurements — declared** with `api.add_collect` in `register(api)`:

```python
from labtools.collect import Channel, cached

def _peak(dev, cache, opts):                 # runs on the instrument's worker thread
    return cached(cache, "peak", dev.peak_search)        # one sweep shared by every quantity of the sample

CHANNELS = [
    Channel("peak_hz",  "Peak frequency", "Hz",  lambda d, c, o: _peak(d, c, o)[0], group="Peak", default=True),
    Channel("peak_dbm", "Peak level",     "dBm", lambda d, c, o: _peak(d, c, o)[1], group="Peak", default=True),
]
OPTIONS = [("sweep_each", "A new sweep for each sample", 1.0, "bool"),   # (key, label, default, "bool"/"hz"/"num")
           ("counter_res_hz", "Counter resolution", 10.0, "hz")]

def register(api):
    ...
    api.add_collect("hp8563e", CHANNELS, OPTIONS,
                    hint="A sample is one single sweep — sweep time sets the fastest rate.",
                    no_step=("emission",), exclude_settings=("trace_data",))
```

| argument | what it does |
|---|---|
| `kind` | the driver kind (as in `add_device`) |
| `channels` | `Channel(key, label, unit, read, group="Measurements", default=False)`. `read(dev, cache, opts)` returns a number (or `None` / NaN = blank). `cache` is one dict per sample: use `cached(cache, name, fn)` so a sweep or trace is fetched once for all quantities. `opts` holds the collection options. `group` makes a column of check boxes on the card; `default=True` is ticked for a new card |
| `options` | per-instrument collection options shown on the card: `(key, label, default, type)` with type `"bool"`, `"hz"` or `"num"`; passed to `read` as `opts` |
| `settings` | `False` hides the automatic settings (quantities and stepping) |
| `exclude_settings` | option keys to leave out of both lists (big arrays, settings that make no sense to record) |
| `no_step` | option keys that are recorded but **never stepped** — anything that turns an output, emission or interlock on (the SuperK uses `("emission", "reset_interlock", "format_confirmed")`) |
| `hint` | one line on the card: what a sample is, how long it takes, anything to set first |

Rules for `read`:

* It runs on the worker thread between polls — no Qt, no `self.call`.
* Keep it as fast as the instrument allows; the user sees the time per sample with **Test read** and the page
  warns when the chosen rate is faster than the slowest instrument.
* Raise only when nothing could be read; one quantity failing should return NaN (it is recorded blank). Five failed
  samples in a row stop the whole linked collection.
* Don't change settings the user didn't ask for. If a sample has to (e.g. single-sweep mode), say so in `hint`.

Without `add_collect` an instrument with options still appears (settings only). An instrument with neither
(the fiber splicer) is not listed. Check what yours offers:

```python
from labtools.collect import quantities_for, settable_for
[c.key for c in quantities_for("hp8563e")]       # what can be recorded
[o.key for o in settable_for("hp8563e")]         # what can be stepped
```

and add a test that runs `read_sample(dev, quantities_for(kind), 1, {})` against your simulator (see
`tests/test_collect.py`).

---

## 9. The simulator (sim.py)

```python
from labtools.core.serialio import PortInfo
from labtools.sim.base import RNG, OptionStore, SCPIModel, TextDevice, num

class Model(SCPIModel):                 # VISA: handle(cmd) -> reply str, bytes, or None
    def __init__(self):
        self.opt = OptionStore({"FREF": "INT"})     # defaults for options you don't model
    def handle(self, c):
        ...                                         # the commands that matter for the physics
        return self.opt.handle(c)                   # everything else: remembered and read back

def install(world):
    world.add_visa("USB0::0x1234::0x5678::SN0001::INSTR", Model())
    # serial: world.add_serial(PortInfo("COM20", "…", "USB VID:PID=…", vid, pid, "SN"), handler, b"\n")
```

* `TextDevice` is for line protocols: implement `handle(cmd) -> reply`. Binary protocols get a plain `handler(frame_bytes) -> bytes` (see `superk/sim.py`).
* The simulated port's VID/PID must satisfy your probe's `match`.
* Share state between add-ons through `world.models[...]`. For example, the HP 8163A sim reads the laser models `world.models["laser_hp"]` / `["laser_sws"]` to show the laser's power. Check that a model exists before you use it, so any subset of add-ons can be simulated.
* Physics couplings are overridable world methods: `beat_offset_hz`, `beat_phase_rms`, `pzt_out` and `add_rf_line` (what the simulated spectrum analyzer sees).
* Use `world.on_uninstall(fn)` to clean up threads or sockets.

Run the whole bench simulated with `lab-tools --sim`.

---

## 10. Tests

Each add-on keeps its own tests under `tests/` and runs them against the simulator. The template's test shows the pattern: load the add-on into fresh settings, `sim.install`, scan, open, exercise.

```
python -m pytest                               # everything in the repo (shell + built-in add-ons)
python -m pytest "Documents/labtools addons/my_instrument"
```

For built-in add-ons, the repo's `conftest.py` provides the fixtures `world`, `settings` and `bench` (all add-ons loaded, simulated bench connected).

---

## 11. Requirements and first load

* List pip requirements in `requires`. The first time an add-on loads with something missing, labtools runs `python -m pip install …` with the same Python that runs the GUI, and shows pip's output. It remembers the version in the settings file.
* You can turn automatic installs off in Settings → Add-ons. The manager's **Install requirements now** button installs them on demand.
* The shell itself needs only numpy, PySide6 and pyqtgraph. pyserial, pyvisa and scipy come in with the add-ons that use them.
* Import heavy or optional packages inside functions where you can, so a missing package gives a clear error instead of a failed import.

---

## 12. Checklist before using a new add-on on the real bench

- [ ] `id` matches the folder; `requires` lists every package you import
- [ ] the probe sends only read-only commands, uses short timeouts and closes the port
- [ ] `identify()` returns the unit's real serial number (role matching depends on it)
- [ ] `snapshot()` changes nothing; `RESTORABLE` contains no output or enable keys
- [ ] limits raise `SafetyError`; `safe_state()` turns outputs off
- [ ] `OPTIONS` lists every setting from the programming manual; discrete values are `choice`; the sim answers them all (`read_options()` returns no `_errors`)
- [ ] the 10 MHz reference (if any) is in `poll()` and registered with `add_reference`
- [ ] data files go through `labtools.datafile` so they carry the header
- [ ] `add_safe_standby` is registered if the instrument emits anything
- [ ] the GUI only talks to the device through `self.call`; fields use `W.bind` with `ui.<role>.*` keys
- [ ] the simulator answers every command the driver and window send; the tests pass with `--sim`
- [ ] it works with the other add-ons switched off (check for `None` before using a capability)
- [ ] Data collection: its measurements declared with `add_collect`; settings that turn anything on are in `no_step`; `read_sample` works against the sim
