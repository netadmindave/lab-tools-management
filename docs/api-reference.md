# API reference — `labtools`

Generated from the source by `tools/gen_api_reference.py`: each public class, function and method with its signature and the first paragraph of its docstring. Built-in add-ons are listed under `labtools_addons.<id>`, the name scripts import them by (after the add-on loader has run, e.g. via `labtools.discovery.connect_all()` or `labtools.addonkit.load_enabled()`).

## Modules

- [`labtools.addonkit`](#labtoolsaddonkit)
- [`labtools.addonkit.api`](#labtoolsaddonkitapi)
- [`labtools.addonkit.installer`](#labtoolsaddonkitinstaller)
- [`labtools.addonkit.loader`](#labtoolsaddonkitloader)
- [`labtools.addonkit.manifest`](#labtoolsaddonkitmanifest)
- [`labtools.addonkit.registry`](#labtoolsaddonkitregistry)
- [`labtools.cli`](#labtoolscli)
- [`labtools.collect`](#labtoolscollect)
- [`labtools.core`](#labtoolscore)
- [`labtools.core.base`](#labtoolscorebase)
- [`labtools.core.claims`](#labtoolscoreclaims)
- [`labtools.core.options`](#labtoolscoreoptions)
- [`labtools.core.serialio`](#labtoolscoreserialio)
- [`labtools.core.units`](#labtoolscoreunits)
- [`labtools.core.visaio`](#labtoolscorevisaio)
- [`labtools.datafile`](#labtoolsdatafile)
- [`labtools.discovery`](#labtoolsdiscovery)
- [`labtools.dsp`](#labtoolsdsp)
- [`labtools.gui`](#labtoolsgui)
- [`labtools.gui.addon_manager`](#labtoolsguiaddon_manager)
- [`labtools.gui.app`](#labtoolsguiapp)
- [`labtools.gui.cards`](#labtoolsguicards)
- [`labtools.gui.connections`](#labtoolsguiconnections)
- [`labtools.gui.help`](#labtoolsguihelp)
- [`labtools.gui.log_window`](#labtoolsguilog_window)
- [`labtools.gui.main_window`](#labtoolsguimain_window)
- [`labtools.gui.options_panel`](#labtoolsguioptions_panel)
- [`labtools.gui.page_base`](#labtoolsguipage_base)
- [`labtools.gui.pages`](#labtoolsguipages)
- [`labtools.gui.pages.collect`](#labtoolsguipagescollect)
- [`labtools.gui.pages.overview`](#labtoolsguipagesoverview)
- [`labtools.gui.plots`](#labtoolsguiplots)
- [`labtools.gui.reference_panel`](#labtoolsguireference_panel)
- [`labtools.gui.stall_monitor`](#labtoolsguistall_monitor)
- [`labtools.gui.theme`](#labtoolsguitheme)
- [`labtools.gui.widgets`](#labtoolsguiwidgets)
- [`labtools.gui.windows`](#labtoolsguiwindows)
- [`labtools.gui.windows.base`](#labtoolsguiwindowsbase)
- [`labtools.gui.worker`](#labtoolsguiworker)
- [`labtools.settings`](#labtoolssettings)
- [`labtools_addons.aq6370c`](#labtools_addonsaq6370c)
- [`labtools_addons.aq6370c.collect`](#labtools_addonsaq6370ccollect)
- [`labtools_addons.aq6370c.driver`](#labtools_addonsaq6370cdriver)
- [`labtools_addons.aq6370c.sim`](#labtools_addonsaq6370csim)
- [`labtools_addons.aq6370c.window`](#labtools_addonsaq6370cwindow)
- [`labtools_addons.hp8563e`](#labtools_addonshp8563e)
- [`labtools_addons.hp8563e.collect`](#labtools_addonshp8563ecollect)
- [`labtools_addons.hp8563e.driver`](#labtools_addonshp8563edriver)
- [`labtools_addons.hp8563e.sim`](#labtools_addonshp8563esim)
- [`labtools_addons.hp8563e.window`](#labtools_addonshp8563ewindow)
- [`labtools_addons.jds6600`](#labtools_addonsjds6600)
- [`labtools_addons.jds6600.driver`](#labtools_addonsjds6600driver)
- [`labtools_addons.jds6600.sim`](#labtools_addonsjds6600sim)
- [`labtools_addons.jds6600.window`](#labtools_addonsjds6600window)
- [`labtools_addons.pm100usb`](#labtools_addonspm100usb)
- [`labtools_addons.pm100usb.collect`](#labtools_addonspm100usbcollect)
- [`labtools_addons.pm100usb.driver`](#labtools_addonspm100usbdriver)
- [`labtools_addons.pm100usb.sim`](#labtools_addonspm100usbsim)
- [`labtools_addons.pm100usb.window`](#labtools_addonspm100usbwindow)
- [`labtools_addons.rigol_mho5104`](#labtools_addonsrigol_mho5104)
- [`labtools_addons.rigol_mho5104.collect`](#labtools_addonsrigol_mho5104collect)
- [`labtools_addons.rigol_mho5104.driver`](#labtools_addonsrigol_mho5104driver)
- [`labtools_addons.rigol_mho5104.freqmon`](#labtools_addonsrigol_mho5104freqmon)
- [`labtools_addons.rigol_mho5104.guide_tab`](#labtools_addonsrigol_mho5104guide_tab)
- [`labtools_addons.rigol_mho5104.rigol_tabs`](#labtools_addonsrigol_mho5104rigol_tabs)
- [`labtools_addons.rigol_mho5104.scope_owner`](#labtools_addonsrigol_mho5104scope_owner)
- [`labtools_addons.rigol_mho5104.sim`](#labtools_addonsrigol_mho5104sim)
- [`labtools_addons.rigol_mho5104.window`](#labtools_addonsrigol_mho5104window)
- [`labtools_addons.splicer`](#labtools_addonssplicer)
- [`labtools_addons.splicer.driver`](#labtools_addonssplicerdriver)
- [`labtools_addons.splicer.protocol`](#labtools_addonssplicerprotocol)
- [`labtools_addons.splicer.sim`](#labtools_addonssplicersim)
- [`labtools_addons.splicer.window`](#labtools_addonssplicerwindow)
- [`labtools_addons.superk`](#labtools_addonssuperk)
- [`labtools_addons.superk.driver`](#labtools_addonssuperkdriver)
- [`labtools_addons.superk.sim`](#labtools_addonssuperksim)
- [`labtools_addons.superk.window`](#labtools_addonssuperkwindow)
- [`labtools_addons.tunable_lasers`](#labtools_addonstunable_lasers)
- [`labtools_addons.tunable_lasers.hp8168`](#labtools_addonstunable_lasershp8168)
- [`labtools_addons.tunable_lasers.sim`](#labtools_addonstunable_laserssim)
- [`labtools_addons.tunable_lasers.sws17101`](#labtools_addonstunable_laserssws17101)
- [`labtools_addons.tunable_lasers.window`](#labtools_addonstunable_laserswindow)
- [`labtools_addons.wbsg2`](#labtools_addonswbsg2)
- [`labtools_addons.wbsg2.driver`](#labtools_addonswbsg2driver)
- [`labtools_addons.wbsg2.sim`](#labtools_addonswbsg2sim)
- [`labtools_addons.wbsg2.window`](#labtools_addonswbsg2window)

## `labtools.addonkit`

labtools add-on system.


## `labtools.addonkit.api`

The object every add-on's ``register(api)`` receives.

### class `AddonAPI(info, registry=…)`

- `add_chain_pill(self, key, caption, role, update, order=100)` — A status pill in the top lock-chain bar, updated from ``role``'s polls.
- `add_collect(self, kind, channels=(), options=(), settings=True, exclude_settings=(), hint='', no_step=())` — How instruments of ``kind`` show up in **Data collection** (see docs/addon-guide.md).
- `add_device(self, kind, cls, label='')` — An instrument driver class (subclass of labtools.Device).
- `add_menu_action(self, menu, label, fn)` — An entry in the main menu bar; ``fn(main_window)``.
- `add_opener(self, kind, fn)` — How to open a found instrument. Serial instruments use ``serial_opener``; VISA ones need none.
- `add_overview_panel(self, key, cls, span='card', order=100)` — A panel on the Overview page. ``span`` is "card" (one grid cell) or "wide" (full row).
- `add_page(self, key, label, cls, role=None, section='', order=100)` — A page in the main window's navigation (``cls`` subclasses labtools.gui.page_base.Page).
- `add_reference(self, role, input, mode='switch', status=None, option=None, detail=None, note='')` — Declare how ``role`` uses the 10 MHz (GPS) reference, for the Overview reference list.
- `add_role(self, role, label, kinds, capabilities=(), poll_s=1.0, bench_row=False, order=100)` — A job on the bench ("opl2", "scope", "sa"…). Calling it again for an existing role adds kinds, so a second add-on can plug a new instrument model into a role another add-on owns.
- `add_safe_standby(self, role, description)` — Safe standby / quit call ``safe_state()`` on this role (laser output off, emission off …).
- `add_scanner(self, name, label, scan)` — Anything that isn't serial or VISA (Ethernet discovery, a drive, …).
- `add_serial_probe(self, name, match, probe, exclusive=False, priority=50)` — Identify a USB-serial port. ``match(PortInfo)`` decides from VID/PID only (no bytes sent).
- `add_sim(self, fn)` — ``fn(world)`` adds this add-on's simulated instruments (``"sim:install"`` string is fine).
- `add_summary(self, role, fn)` — One-line live summary for the Overview "Bench instruments" table.
- `add_visa_classifier(self, fn)` — ``fn(idn_string) -> kind | None`` for instruments that answer *IDN?.
- `add_visa_probe(self, name, probe, priority=50)` — For GPIB instruments that do NOT answer *IDN? (``probe(inst, resource, bus, opts)``).
- `add_window(self, key, label, cls, role=None, order=100)` — A separate instrument window (``cls`` subclasses labtools.gui.windows.base.InstrumentWindow).
- `on_connect(self, kind, fn)` — Called with (device, settings) right after the GUI opens an instrument of this kind.
- `resolve(self, spec)`
- `serial_opener(cls, baudrate=115200, timeout=1.0, **kw)` — Opener for drivers whose constructor takes ``(port, ser=...)``.


## `labtools.addonkit.installer`

Requirement checks and pip installs for add-ons.

### `is_satisfied(req)`

True when the distribution is installed (and the version matches, when packaging is available).

### `missing(reqs)`

### `pip_command(reqs)`

### `pip_install(reqs, log=None, timeout=900)`

Install with the same Python that runs labtools. Returns (ok, combined output).


## `labtools.addonkit.loader`

Find add-on folders, check/install their requirements, import them and call ``register(api)``.

### `addon_dirs(settings=None)`

### `create_from_template(dest_dir, addon_id, name, cls_name='', role='', kind='')`

Copy the template add-on to ``dest_dir/addon_id`` with names filled in.

### `default_user_dir()`

### `ensure_loaded(settings=None, **kw)`

Load the enabled add-ons once per process (scripts get this through discovery). Without ``settings`` the user's settings file decides which add-ons are on, as in the GUI.

### `last_scan()`

### `load(addon_id, settings=None, auto_install=True, log=…)`

Load one add-on (and what it depends on) even if it is unchecked; return its package.

### `load_enabled(settings=None, auto_install=None, installer=None, log=None, include_all=False, only=None)`

Load every enabled add-on (dependencies first). ``include_all`` ignores the checkboxes.

### `load_one(info, settings=None, auto_install=True, installer=None, log=None)`

### `reset()`

Forget every loaded add-on (tests, or before a reload).

### `scan(settings=None)`

Read every manifest (no add-on code is imported). Returns {id: AddonInfo} in display order.

### `user_dirs(settings=None)`


## `labtools.addonkit.manifest`

Add-on manifests (``addon.toml``) — read without importing any add-on code.

### class `AddonInfo(id, name, path, version='0.0.0', type='tool', category='Instruments', description='', author='', requires=…, depends=…, optional=…, labtools='', entry='register', default_enabled=True, builtin=False, enabled=False, state='not loaded', error='', missing=…, overrides_builtin=False)`

Everything the manager shows about one add-on folder.

- `label`
- `module_name`

### `load_toml(path)`

### `read_manifest(folder, builtin=False)`


## `labtools.addonkit.registry`

What the loaded add-ons contribute. The shell (discovery, GUI, simulator) reads only this.

### class `ChainSpec(key, caption, role, update, order=100, addon='')`


### class `DriverSpec(kind, cls, label, addon='', package='')`

- `get(self)`

### class `RefSpec(role, input, mode='switch', status=None, option=None, detail=None, note='', addon='')`

How one instrument uses the shared 10 MHz (GPS) reference — shown in the Overview list.


### class `Registry(addons=…, roles=…, drivers=…, serial_probes=…, visa_classifiers=…, visa_probes=…, scanners=…, openers=…, on_connect=…, pages=…, windows=…, overview=…, chain=…, safe_standby=…, summaries=…, sim_hooks=…, menu_actions=…, references=…, collect=…)`

- `clear(self)`
- `driver(self, kind)`
- `role_label(self, role)`
- `roles_for_kind(self, kind)`
- `roles_with(self, capability)`

### class `RoleSpec(role, label, kinds, addon='', capabilities=(), poll_s=1.0, bench_row=False, order=100)`

- `poll_interval(self, settings)`

### class `Scanner(name, label, scan, addon='')`


### class `SerialProbe(name, match, probe, exclusive=False, priority=50, addon='')`


### class `UISpec(key, label, cls, role=None, section='', order=100, addon='', package='')`

- `get(self)`

### class `VisaSilentProbe(name, probe, priority=50, addon='')`


### `resolve(spec, package)`

'module:Name' relative to an add-on package -> object (or pass objects through).


## `labtools.cli`

Lab Tools Management (Lab Tools) — command-line tool.

### class `Ctx(args)`

- `close(self)`
- `found_for(self, role)` — The saved instrument for ``role`` (no scan); in --sim mode, or if nothing is saved, a scan.
- `open(self, role)`
- `out(self, obj, text=None)`

### `build_parser(extra=None)`

### `cmd_addons(ctx, a)`

### `cmd_do(ctx, a)`

### `cmd_get(ctx, a)`

### `cmd_info(ctx, a)`

### `cmd_options(ctx, a)`

### `cmd_poll(ctx, a)`

### `cmd_roles(ctx, a)`

### `cmd_scan(ctx, a)`

### `cmd_set(ctx, a)`

### `main(argv=None)`

### `run(argv=None, extra_parsers=None, extra_commands=None)`


## `labtools.collect`

Data collection: one linked collection from several instruments, with setting steps and loops.

### class `Channel(key, label, unit, read, group='Measurements', default=False)`

One quantity a sample can record. ``read(device, cache, options)`` runs on the instrument's thread; ``cache`` is shared by the quantities of one sample (read a multi-value reply once).


### class `CollectConfig(role='', kind='', channels=…, average_n=1, options=…, label='')`

One instrument in the collection.


### class `CollectSpec(channels=…, options=…, settings=True, exclude=(), hint='', no_step=())`


### class `Collection(plan, folder, name='', clock=…)`

- `actual_rate_hz(self, i)`
- `due(self, i, now=None)`
- `failed(self, i, e)`
- `finish(self, status='done', detail='')`
- `next_write(self)`
- `open_slot(self, now)`
- `progress(self)` — 0…1 over the whole collection (all loops), or None when it runs until stopped.
- `restore_writes(self)` — Afterwards (option): the stepped settings' values from before the start.
- `segment_samples(self)`
- `settings_used(self)`
- `start(self, snapshots=None, before=None)`
- `taken(self, i, res)`
- `tick(self, now=None)` — Phase changes driven by time: settled, pause over, segment period over.
- `write_done(self, role, key, readback)`
- `write_failed(self, role, key, e)`
- `write_settings(self)`

### class `InstrumentRun(cfg)`

- `sample(self, dev)`

### class `Plan(items, interval_s=1.0, duration_s=600.0, stepped=…, steps=…, loops=1, settle_s=0.0, loop_pause_s=0.0, restore=False)`

- `estimated_s(self)`
- `samples_per_loop(self)`
- `segments(self)` — Samples per segment of one loop: one per step, or one segment of the sample period.

### class `Step(samples, values=…)`


### class `Stepped(role, key, label='', unit='')`

A setting the steps change: ``role``'s Opt ``key``.

- `id`

### `cached(cache, name, fn)`

Read once per sample: ``cached(cache, "status", dev.status)``.

### `check_ready(items, connected, plan=None)`

Why the linked collection can't start ([] = it can). Every instrument must be able to run.

### `fill_values(start, stop, count=0, step=0.0, log=False)`

Values for a sweep of one setting: ``count`` points (linear or log) or every ``step`` from start to stop.

### `hint_for(kind)`

### `options_for(kind)`

### `parse_value(text, opt)`

A step value typed in the table → the value to write for ``opt`` (an Opt).

### `quantities_for(kind)`

Declared measurements, then the readable number / on-off settings (prefixed ``set.``).

### `read_sample(dev, chans, average_n=1, options=None, clock=…)`

Read the quantities (averaged over ``average_n`` readings); runs on the instrument's worker thread.

### `settable_for(kind)`

Writable settings (Opt) that a step can change.


## `labtools.core`


## `labtools.core.base`

Common base for every instrument driver.

### class `Device()`

Base class. Subclasses set ``KIND`` and implement the hooks below.

- `close(self)`
- `diff(self, saved, keys=None, rel_tol=1e-09)` — Compare live settings against a saved snapshot -> {key: (live, saved)}.
- `find(cls, serial=None, **kw)` — Locate this instrument (by USB ID / *IDN? / serial) and open it.
- `identify(self)`
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `restore(self, snap, keys=None)` — Write back restorable settings from a snapshot.
- `safe_state(self)` — Put the instrument in a state that is safe to walk away from.
- `snapshot(self)`

### class `DeviceError(…)`

Instrument did not respond, rejected a command, or returned garbage.


### class `Identity(kind, model='', serial='', firmware='', raw='', extra=…)`

- `as_dict(self)`
- `key` — Stable key used to match a physical unit to a role.

### class `SafetyError(…)`

A request was refused because it would violate a hard safety rule.



## `labtools.core.claims`

Cross-app instrument claims: an instrument connected in one app can't be connected in another.

### class `InUse(address, app)`


### `claim(address)`

Claim the instrument for this app. Returns None on success, or the name of the app holding it.

### `folder()`

### `holder(address)`

Name of another running app that holds this instrument, else None.

### `key(address)`

One key per physical instrument: USB VISA resources by vendor/product/serial (the '::0::' interface number and suffix are dropped), everything else by its normalised address.

### `release(address)`

### `release_all()`


## `labtools.core.options`

Declarative instrument options.

### class `Opt(key, label, group='General', kind='number', get=None, set=None, choices=(), unit='', lo=None, hi=None, tip='', bools=('ON', 'OFF'), parse=None, scale=1.0, indexed=False)`

- `convert(self, raw)` — Instrument reply → Python value of this option's kind.
- `encode(self, value)` — Python value → text substituted for ``{v}`` in a SCPI ``set`` string.
- `pairs(self)`
- `readonly`

### class `OptionsMixin()`

Mixed into :class:`labtools.core.base.Device`. Override ``options()`` for dynamic tables.

- `option(self, key)`
- `option_query(self, cmd)`
- `option_write(self, cmd)`
- `options(self)`
- `read_option(self, key)`
- `read_options(self, keys=None, group=None)`
- `write_option(self, key, value=None, readback=True)`

### `match_choice(raw, values)`

Map an instrument reply onto one of ``values`` (exact, numeric, or SCPI short/long form).


## `labtools.core.serialio`

Serial helpers: an ASCII line transport and a port lister.

### class `PortInfo(device, description='', hwid='', vid=None, pid=None, serial_number='', manufacturer='')`

- `is_bluetooth`
- `usb_family` — Rough chip family from the USB vendor ID.

### class `SerialLine(port=None, baudrate=115200, timeout=1.0, eol='\r', quiet=0.05, ser=None)`

Thread-safe ASCII command/response transport.

- `close(self)`
- `is_open`
- `query(self, cmd, timeout=None)`
- `read(self, timeout=None)` — Wait for the reply to begin, then drain until the line goes quiet.
- `timeout`
- `write(self, cmd)`

### `list_serial_ports()`


## `labtools.core.units`

Small unit helpers shared by drivers and the GUI.

### `ceil_125(val)`

Smallest 1-2-5 value ≥ val.

### `dbm_to_w(dbm)`

### `eng(value, unit='', digits=4)`

Engineering notation in powers of three: eng(2.5e7,'Hz') -> '25 MHz'.

### `first_125_below(val)`

Largest 1-2-5 step strictly below val.

### `nm_to_thz(nm)`

### `seq_125(lo, hi)`

Every 1-2-5 value from lo to hi inclusive (scope V/div and s/div steps).

### `snap_125(val)`

Nearest value on the 1-2-5 sequence.

### `snap_to_grid(value, step, origin=0.0)`

Nearest multiple of ``step`` (rounding up or down, whichever is closer).

### `thz_to_nm(thz)`

### `w_to_dbm(w)`


## `labtools.core.visaio`

VISA helpers: a shared resource manager and a thread-safe instrument wrapper.

### class `VisaInstrument(resource=None, inst=None, timeout_ms=5000, read_termination='\n', write_termination='\n')`

Thin wrapper adding a lock, safe queries and timeout scoping.

- `clear(self)`
- `close(self)`
- `query(self, cmd, timeout_ms=None)`
- `query_binary_values(self, cmd, **kw)`
- `query_float(self, cmd, timeout_ms=None)`
- `read(self)`
- `read_raw(self)`
- `read_stb(self)`
- `set_timeout(self, ms)`
- `sleep(self, s)`
- `try_query(self, cmd, timeout_ms=None)` — Query that returns None on timeout instead of raising.
- `write(self, cmd)`

### `resource_manager(backend=None)`

One ResourceManager per process (opening several confuses NI-VISA).

### `set_resource_manager(rm)`

Inject a resource manager (used by the simulator).


## `labtools.datafile`

Data files with the bench state in a header.

### class `CSVLog(path, kind='log', meta=None)`

Append-mode CSV (REC logs, scans): header written once when the file is created.

- `close(self)`
- `write(self, row)`

### `base_metadata(kind='')`

### `bench_metadata(bench)`

Metadata for scripts: every open device's snapshot (read-only) under ``instruments``.

### `current_metadata(kind='', extra=None)`

### `header_lines(meta)`

``# key: value`` lines; nested values are JSON on one line.

### `read_header(path)`

The ``# key: value`` header of a labtools CSV back as a dict.

### `set_provider(fn)`

Register a function returning the current bench state (the GUI does this).

### `write_csv(path, header, columns=None, rows=None, kind='', meta=None, fmt='{:.10g}')`

Write a CSV with the metadata header. Give ``columns`` (one iterable per column) or ``rows``.


## `labtools.discovery`

Find every instrument, identify it, and match it to its role by serial number.

### class `Bench(devices, scan, errors)`

Connected devices by role. ``bench.opl1``, ``bench.laser`` …

- `close(self)` — Safe state + close for every device.

### class `Found(kind, address, bus, model='', serial='', firmware='', how='', raw='', extra=…, role='', status='new', previous_address='')`

- `as_dict(self)`
- `label`

### class `Hooks()`

Indirection points so the simulator (or tests) can stand in for hardware.

- `get(self, name, default=None)`
- `reset(self)`
- `set(self, name, value)`

### class `ScanOptions(skip_bluetooth=True, serial=True, visa=True, serial_timeout=0.5, visa_timeout_ms=300, probe_exclusive_ports=False, exclude=(), scanners=…, extra_visa=())`


### class `ScanResult(found=…, skipped=…, unknown=…, duration_s=0.0, assignments=…, missing=…)`

- `by_kind(self, kind)`

### `assign_roles(result, saved_roles=None)`

Match found devices to roles: by (kind, serial) first, then by kind.

### `classify_idn(idn)`

### `connect_all(settings=None, opts=None, roles=None, remember=True, progress=None)`

Scan, match roles (by serial, from the settings file), open everything.

### `idn_query(port, eol, timeout, baudrate=115200, quiet=0.05)`

``*IDN?`` on a serial port with the given line ending ('' on no reply).

### `lan_addresses(settings)`

### `lan_resource(text)`

What you type → a VISA resource: "192.168.1.10" → TCPIP::192.168.1.10::INSTR; "192.168.1.20,gpib0,5" (LAN–GPIB gateway) → TCPIP::192.168.1.20::gpib0,5::INSTR; full resources as given.

### `open_found(f)`

Open a found instrument with its add-on's opener (VISA instruments need none). Claims it first: if another app has it connected, raises ``claims.InUse`` without touching it.

### `open_one(kind, serial=None, opts=None)`

Scan and open the first instrument of ``kind`` (optionally with ``serial``).

### `probe_visa_resource(rm, res, opts)`

### `remember_roles(result, settings)`

### `reopen(f)`

Open ``f`` again after it dropped off the bus (auto-reconnect).

### `scan_all(opts=None, progress=None, already_open=None)`

``already_open``: Found records of devices this session has open; they are listed without being probed again (an open COM port cannot be re-opened).

### `scan_serial(opts)`

### `scan_visa(opts)`

### `split_idn(idn)`

### `with_serial(port, baudrate, timeout, fn)`

Open ``port`` through the hook, run ``fn(ser)``, always close. Exceptions -> None.


## `labtools.dsp`

Signal metrics shared by the beat check, auto-tune and frequency monitor.

### `amplitude_spectrum(v, dt, window='hann', unit='dBV', impedance=50.0)`

Single-sided amplitude spectrum of a real record.

### `carrier_to_pedestal_db(f, p_dbm, f0, exclude_hz, pedestal_hz)`

Carrier minus median pedestal level within ±pedestal_hz (higher is better).

### `integrated_phase_rms(v, dt, f0=None, band=(10.0, 1000000.0))`

RMS residual phase (rad) integrated over ``band`` (lower is better).

### `overlapping_adev(y_frac, tau0, ms=(1, 2, 4, 8, 16))`

Overlapping Allan deviation of fractional-frequency samples.

### `peak_frequency_fft(v, dt, fmin=0.0, fmax=None)`

Dominant frequency: Hann window + parabolic interpolation (from the notebook).

### `quicklook(v, dt, expected_hz, search_hz=1000000.0)`

Sub-bin frequency estimate. Returns (f_hz, sigma_f_hz, snr_db).

### `residual_phase(v, dt, f0=None, lp_hz=None)`

Demodulate at f0 and return the detrended, unwrapped phase (rad).

### `servo_bump_db(f, p_dbm, f0, inner_hz=10000.0, outer_hz=1000000.0)`

Highest point in the servo-bump annulus relative to the carrier (lower is better).


## `labtools.gui`

PySide6 GUI. Launch with ``python -m labtools.gui`` (add ``--sim`` for no hardware).


## `labtools.gui.addon_manager`

Settings → Add-ons: scan the add-on folders, tick what this bench uses, install requirements.

### class `AddonManagerDialog(parent, settings)`

- `add_folder(self)`
- `apply_restart(self)`
- `close_dialog(self)`
- `hub_note(self, text)`
- `install_selected(self)`
- `new_from_template(self)`
- `open_folder(self)`
- `open_guide(self)`
- `open_selected(self)`
- `remove_folder(self)`
- `rescan(self)`

### class `InstallDialog(parent, reqs, title)`

Runs ``pip install`` with the same Python as labtools and shows its output live.


### `gui_installer(parent=None)`

Installer callback for the loader: show pip's progress, return True when it succeeded.


## `labtools.gui.app`

Entry point: ``python -m labtools.gui [--sim] [--settings PATH] [--no-scan]``.

### `install_wheel_guard(app)`

Number fields and dropdowns never change with the mouse wheel; the wheel scrolls the page instead.

### `main(argv=None)`


## `labtools.gui.cards`

Reusable Overview building blocks for add-ons.

### class `OverviewPanel(hub, settings, main=None, title='', right=None)`

Base for anything placed on the Overview page by an add-on.

- `on_devices_changed(self)`
- `on_poll(self, role, d)`

### class `RoleCard(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, role, d)`
- `transform(self, d)`


## `labtools.gui.connections`

Startup dialog: scan, show what was found, assign roles (by serial), connect.

### class `ConnectionsDialog(parent, settings, simulated=False, already_open=None, identify_hook=None, failed=None, connected=None)`

- `chosen(self)` — role -> Found from the combo boxes (scanned, saved, already connected, or a port picked by hand).
- `connect_one(self, role)`
- `disconnect_one(self, role)`
- `identify(self, role)`
- `offline(self)`
- `options(self)`
- `reconnect_one(self, role)`
- `rescan(self, only=None)` — only = "serial" / "visa": scan that bus alone and keep the other section's results.
- `swap_opls(self)`


## `labtools.gui.help`

Help → Diagnostics: what the app is doing now (memory, threads, window pauses, each instrument's polling).

### class `DiagnosticsDialog(hub, parent=None)`

- `refresh(self)`
- `text(self)`

### `diagnostics(hub)`

[(label, value)] — the app as a whole, then one row per instrument.


## `labtools.gui.log_window`

Logs window: everything the app logs, for troubleshooting.

### class `LogBuffer(maxlen=20000)`

Process-wide log store (thread-safe enough: deque appends are atomic; Qt signal is queued).

- `add(self, level, source, text)`
- `open_file(self, folder)`

### class `LogWindow(settings=None)`

- `copy(self)`
- `refill(self)`
- `save(self)`

### `attach_hub(hub)`

Event log and device states from the GUI hub.

### `install(log_folder='')`

Start capturing (call once, early).


## `labtools.gui.main_window`

Main window shell: lock-chain bar, navigation, pages, status bar, instrument windows.

### class `ChainPill(caption)`

- `set(self, text, state)`

### class `MainWindow(settings, simulated=False)`

- `after_lock_sequence(self)` — Pages re-read their instruments after a sequence changed them.
- `assign_unit(self, role, kind, serial)` — Point ``role`` at the unit with ``serial`` (OPL / laser dropdowns).
- `change_data_folder(self)`
- `closeEvent(self, e)` — Close and leave every instrument exactly as it is (outputs, locks, servos). The next start reconnects to the saved devices without changing them.
- `connect_found(self, chosen, scan, remember=True, opened=None, only=False, on_done=None, after=None)` — Connect ``chosen`` roles. Opening instruments (and their on-connect hooks) runs in a background thread, so a slow or hung port never freezes the window. ``only=True`` leaves other roles alone.
- `connect_role(self, role, f, on_done=None, after=None)` — Connect one role now (the device finder's per-device Connect button). ``after``: an Event to wait for first (the previous connection closing), waited for in the background.
- `connect_saved(self, role)` — Connect the instrument saved for ``role`` (a window's Connect button). Not saved → Devices…
- `disconnect_role(self, role)` — Close one role without touching the instrument; returns an Event set when it's closed.
- `metadata(self)` — Bench state written into the header of every data file (labtools.datafile).
- `open_addon_folder(self)`
- `open_addons(self)`
- `open_data_folder(self)`
- `open_finder(self, failed=None)` — Device finder. It does not scan by itself: it shows the saved assignments and the free ports for each role; press Rescan to probe.
- `open_guide(self)`
- `open_logs(self)`
- `open_window(self, key)`
- `page_specs`
- `reconnect_role(self, role)` — The Reconnect button on a device's page or window: close the connection and open it again at the same address (the one in use, else the saved one). The instrument itself is not changed. Nothing known → the device finder opens. Returns False if there was nothing to reconnect to.
- `restart(self)` — Close (instruments left exactly as they are) and start again.
- `safe_standby(self)`
- `show_diagnostics(self)` — Help → Diagnostics: memory, threads, window pauses / recorded freezes, each instrument's polling.
- `show_page(self, key)`
- `startup(self)` — Lab Tools never connects by itself: instruments connect only when you press Connect (in an instrument window or in Devices…). An instrument another app has connected can't be connected here.
- `switch_to_sim(self)`
- `toggle_rec(self, on)`
- `window_specs`

### `saved_found(role, s)`

A discovery.Found rebuilt from a saved role entry (no scan).


## `labtools.gui.options_panel`

Setup tab built from a driver's ``OPTIONS`` table (see labtools.core.options).

### class `OptionsPanel(hub, role, columns=2, intro='', groups=None, exclude_groups=None, keys=None)`

- `read_all(self)`
- `read_one(self, key)`
- `refresh(self)`
- `showEvent(self, e)` — Options are read the first time the tab is actually shown, not when the window opens (some instruments flag an error for every setting they don't support).
- `write(self, key, value)`


## `labtools.gui.page_base`

Base class for main-window pages.

### class `Page(hub, settings, main=None)`

A scrollable page bound to one or more roles. Subclasses build ``self.content``.

- `call(self, fn, on_done=None, log=None, role=None)`
- `connected`
- `header(self, title, sub='', pills=(), buttons=())`
- `on_devices_changed(self)`
- `on_poll(self, role, data)`
- `reconnect_button(self, role)` — Close this device's connection and open it again (the instrument's settings aren't changed).
- `remember_state(self, role=None)` — Read the device snapshot and store it as 'last session' in the settings file.
- `resizeEvent(self, e)`
- `restore_last_session(self, role=None)`
- `save_snapshot_csv(self, role=None)`
- `showEvent(self, e)`


## `labtools.gui.pages`


## `labtools.gui.pages.collect`

Data collection — one linked collection from several instruments, with setting steps and loops.

### class `CollectPage(hub, settings, main=None)`

- `add_card(self, saved=None)`
- `add_step_row(self)`
- `add_stepped(self, role=None, key=None)`
- `browse(self)`
- `build_steps(self)` — The table → steps with typed values (raises ValueError naming the cell).
- `clear_steps(self)`
- `collectable_roles(self)`
- `fill_sweep(self)`
- `kind_of(self, role)`
- `new_collection(self)`
- `on_app_close(self)`
- `on_devices_changed(self)`
- `open_folder(self)`
- `plan(self, steps=None)`
- `refresh_status(self)`
- `refresh_step_choices(self)`
- `remove_card(self, card)`
- `remove_step_row(self)`
- `remove_stepped(self)`
- `running(self)`
- `save_cards(self)`
- `start(self)` — All or none: every instrument ready, every step value valid, every instrument's settings readable.
- `stop(self)`
- `update_plan(self)`

### class `InstrumentCard(page, n, saved=None)`

- `config(self)`
- `fastest_hz(self)`
- `fill_instruments(self)`
- `kind(self)`
- `label(self)`
- `role(self)`
- `show_state(self, i=None)`
- `test_read(self)`
- `tested(self, r)`


## `labtools.gui.pages.overview`

Overview: panels contributed by the add-ons, the bench-instrument table and the event log.

### class `OverviewPage(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, role, d)`


## `labtools.gui.plots`

Plot widget used everywhere in the GUI.

### class `BenchPlot(height=170, ylabel='', xlabel='', title='')`

- `save_csv(self, path=None)`
- `save_png(self, path=None)`
- `set_labels(self, ylabel='', xlabel='')`
- `wheelEvent(self, ev)`

### class `BenchViewBox(parent=None, border=None, lockAspect=False, enableMouse=True, invertY=False, enableMenu=True, name=None, invertX=False, defaultPadding=0.02)`

Wheel and drag only act with Ctrl held; double-click re-enables auto-range.

- `mouseDoubleClickEvent(self, ev)`
- `mouseDragEvent(self, ev, axis=None)`
- `raiseContextMenu(self, ev)`
- `wheelEvent(self, ev, axis=None)`


## `labtools.gui.reference_panel`

Overview panel: which instruments use the 10 MHz (GPS) reference, and whether it is on.

### class `ReferencePanel(hub, settings, main=None)`

- `apply_saved(self, role, opt)` — On connect: select the chosen reference the way unticking and re-ticking does (internal, then external), because some instruments report external after power-up but only lock once it is re-selected.
- `on_poll(self, role, d)`
- `rebuild(self)`
- `saved(self, role)` — The reference you chose for this role (True / False), or None if you never set it here.
- `set_ref(self, role, opt, on)`

### `reference_state(hub)`

{role: {input, mode, in_use}} for every declared reference user (used in data-file headers).


## `labtools.gui.stall_monitor`

Freeze recorder: when the window stops responding, save what every thread is doing.

### class `StallMonitor(folder, stall_s=10.0, repeat_s=60.0, max_files=5, parent=None)`

- `dump(self, gap)` — Write every thread's stack to a file; returns its path.
- `stop(self)`

### `start(folder)`


## `labtools.gui.theme`

Dark instrument theme (matches the mockups).


## `labtools.gui.widgets`

Small reusable widgets + helpers that persist field values to the settings file.

### class `DiffDialog(parent, title, intro, rows, ok_text='Write checked')`

Rows (key, live, saved [, note]) with a checkbox each. ``selected()`` → keys.

- `selected(self)`

### class `EngEdit(value=0.0, unit='')`

Number field + unit dropdown (e.g. 1 | mHz). value() / setValue() are in base units (Hz, s, V …). Typing an SI suffix in the number ("1.5m", "2e-6") still works and moves the dropdown to match. Signals: editingFinished (number entered or unit picked), valueChanged(float), textEdited(str).

- `hasFocus(self)`
- `setToolTip(self, tip)`
- `setValue(self, v)`
- `text(self)`
- `value(self)`

### class `History(maxlen=3600)`

Rolling time series for trend plots.

- `add(self, **vals)`
- `series(self, key)`

### class `LiveDoubleSpinBox(*a, **k)`


### class `LiveSpinBox(*a, **k)`


### class `LogView(max_lines=2000)`

- `add(self, tag, msg)`

### class `NumEdit(value=0.0, unit='')`

Plain number field (dB, ratios, counts …) with a fixed unit label; up to 7 significant digits.


### class `Panel(title='', right=None)`

Rounded card with a title row; add widgets to ``.body``.

- `add(self, w, stretch=0)` — Add a widget or layout. stretch > 0 lets it take the panel's spare height (e.g. a plot that should fill the window) instead of the spacer that normally keeps content at the top.
- `add_right(self, w)`
- `set_title(self, text)`

### class `Pill(text='', state='idle')`

- `set(self, text, state='idle')`

### class `Readout(caption, value='—', big=False, unit='')`

Caption over a monospaced value.

- `set(self, value, fmt='{}', color=None)` — ``fmt`` is a format string, or ``"si:<unit>[:<scale>[:<digits>]]"`` for SI notation (value × scale shown with a prefix, e.g. "si:Hz:1e6" for a value given in MHz).
- `set_si(self, value, unit=None, digits=6, color=None)` — Value in SI notation with a prefix (12.5 MHz, 340 µW, 2.1 ns).

### class `Seg(options, current=0)`

Segmented button group. ``changed`` emits the selected index.

- `index(self)`
- `set_index(self, i, emit=False)`

### class `StepRow(num, title)`

- `set(self, status, detail='')`

### `bind(settings, key, w, default=None)`

Load the saved value into ``w`` and save every change (autosaved settings file).

### `button(text, kind='', slot=None, tip='')`

### `combo(items, current=None)`

### `confirm(parent, title, text, ok_text='Continue', danger=False)`

Yes/no question. Returns True straight away when confirmations are switched off.

### `confirm_checks(parent, title, text, checks, ok_text='Turn on')`

Confirmation that needs every checkbox ticked. Skipped when confirmations are off.

### `dspin(value=0.0, lo=-1000000000000.0, hi=1000000000000.0, decimals=4, step=0.1, suffix='')`

### `field(caption, widget)`

### `fmt_num(v, f='{:.4f}')`

### `grid(items, cols=3, spacing=10)`

### `hbox(*items, stretch_end=False, spacing=8)`

### `ispin(value=0, lo=0, hi=1000000000, suffix='')`

### `label(text='', kind='lbl', wrap=False)`

### `mark_changed(w, changed)`

### `notice(parent, title, text)`

Information the user asked for (always shown).

### `pen(color, width=1.5, dash=False)`

### `plot(height=170, ylabel='', xlabel='', title='')`

Bench plot: auto-range, Ctrl+wheel zoom, SI-prefixed axes for SI units, right-click export.

### `scroll(widget)`

### `set_combo_data(c, value)`

### `set_row(t, r, values, colors=None)`

### `table(headers, rows=0, stretch_last=True)`

### `user_editing(w)`

True while the user is typing in ``w``: it has the keyboard focus and holds typed, not yet entered text. Live updates from the instruments skip such a box until Enter is pressed or focus leaves, so what is being typed isn't overwritten by the next poll.

### `vbox(*items, spacing=10, margins=(0, 0, 0, 0))`


## `labtools.gui.windows`


## `labtools.gui.windows.base`

Base for separate instrument windows (scopes, analyzers, generators, meter, SuperK).

### class `InstrumentWindow(hub, settings, main=None)`

- `add_tabs(self, main, setup_intro='', extra=(), setup=True)` — Main controls in a "Control" tab and every driver option in a "Setup" tab (setup=False: no Setup tab, for instruments whose settings live on their own tabs).
- `call(self, fn, on_done=None, log=None)`
- `closeEvent(self, e)`
- `connected`
- `data_path(self, stem, ext='csv')`
- `make_body(self, margins=(16, 14, 16, 16))`
- `make_toolbar(self, items=())` — Top bar: buttons (text, kind, slot) or widgets, then a connection pill + address.
- `on_devices_changed(self)`
- `on_poll(self, d)`
- `save_columns(self, stem, header, columns, ask=True, meta=None)` — CSV with the bench-state header (see labtools.datafile).
- `showEvent(self, e)`


## `labtools.gui.worker`

One worker thread per device: a job queue plus a ~1 Hz poll.

### class `DeviceWorker(role, device, poll_s=1.0, reopen=None, on_reopen=None)`

- `call(self, fn, on_done=None, on_error=None)`
- `stop(self, safe=True, timeout=5.0, wait=True)` — Close the device in its own thread. Pending jobs are dropped first, so a backlog (or one slow call) doesn't hold up closing. ``wait=False`` returns at once with an Event set when it's closed.

### class `Hub(settings)`

All workers, the event log and the poll logger.

- `attach(self, role, device, found=None, poll_s=1.0, reopen=None, on_reopen=None)`
- `call(self, role, fn, on_done=None, on_error=None, log=None)`
- `close_all(self, safe=True, timeout=2.0)` — Close every instrument in parallel and wait at most ``timeout`` seconds in total (worker threads are daemons, so one stuck on a slow port can't stop the app from exiting).
- `detach(self, role, safe=True, wait=True)` — Stop the role's worker. With ``wait=False`` the window never blocks: the returned Event is set once the instrument is closed.
- `device(self, role)`
- `emit_log(self, tag, msg)`
- `has(self, role)`
- `last(self, role)`
- `start_logging(self, folder)`
- `stop_logging(self)`


## `labtools.settings`

Auto-saved settings file.

### class `Settings(path=None, autosave_delay=1.0, autosave=True)`

Dotted-key settings store with debounced atomic autosave.

- `delete(self, key)`
- `device_state(self, role)`
- `flush(self)` — Save if anything changed since the last write.
- `get(self, key, default=None)`
- `load(self)`
- `on_change(self, cb)`
- `role(self, role)`
- `save(self)` — Write now (atomic). Returns the path written.
- `save_device_state(self, role, snapshot)`
- `set(self, key, value)`
- `set_role(self, role, kind, serial, model='', address='')`
- `update(self, key, values)`

### `default_data_dir()`

Where recordings, scans and captures go unless the user picks a folder.

### `default_settings_path()`


## `labtools_addons.aq6370c`

Yokogawa AQ6370C optical spectrum analyzer over GPIB.

### `register(api)`


## `labtools_addons.aq6370c.collect`

Yokogawa AQ6370C in Data collection: peak wavelength, level and −3 dB width from one sweep per sample.


## `labtools_addons.aq6370c.driver`

Yokogawa AQ6370C optical spectrum analyzer (GPIB, SCPI).

### class `AQ6370C(resource=None, inst=None, timeout_ms=60000, sweep_timeout_s=1800)`

- `abort(self)`
- `analyze(self, category, timeout_s=60.0)` — Run one analysis on the active trace (manual: :CALCulate:CATegory, :CALCulate[:IMMediate], :CALCulate:DATA?). Returns {"label", "fields", "values"} or, per channel, {"rows": [...]}. Wavelengths come back in metres and are converted to nm here.
- `auto_measure(self, timeout_s=180.0)` — AUTO measurement (manual: :INITiate:SMODe AUTO;:INITiate): the OSA sets its own center wavelength, span, reference level and resolution for the signal at its input, then sweeps. Completion is bit 4 of the operation event register (:STATus:OPERation:EVENt?, cleared by reading). Returns the settings it chose and the trace.
- `close(self)`
- `configure(self, center_nm=None, span_nm=None, resolution_nm=None, sensitivity=None, points=None, ref_dbm=None, level_scale=None)`
- `fetch_trace(self, trace='TRA')`
- `get_level_scale(self)`
- `identify(self)`
- `peak(self, trace='TRA')`
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `repeat_sweep(self, trace='TRA')`
- `reset(self)`
- `set_center_nm(self, nm)`
- `set_level_scale(self, scale='log')` — 'log' (dBm) or 'lin' (linear power) on the instrument; traces follow the scale.
- `set_points(self, n)`
- `set_range_nm(self, a, b)`
- `set_resolution_nm(self, nm)`
- `set_sensitivity(self, mode)`
- `set_span_nm(self, nm)`
- `settings(self)`
- `single_sweep(self, trace='TRA')`
- `snapshot(self)`
- `sweep_and_fetch(self, trace='TRA')`
- `w(self, c)`
- `width_at(self, thresh_db=3.0, trace='TRA')`


## `labtools_addons.aq6370c.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

### class `AQ6370Model()`

- `handle(self, c)`

### `install(world)`


## `labtools_addons.aq6370c.window`

Yokogawa AQ6370C optical spectrum analyzer — separate window.

### class `OSAWindow(hub, settings, main=None)`

- `apply(self)`
- `auto(self)` — AUTO measurement: the OSA finds the signal and sets center, span, reference level and resolution; the fields are updated from what it chose and the plot is auto-scaled.
- `fetch(self)`
- `on_devices_changed(self)`
- `on_poll(self, d)`
- `read(self)`
- `repeat(self)`
- `run_analysis(self)`
- `save(self)`
- `save_analysis(self)`
- `set_scale(self, i)`
- `sweep(self)`


## `labtools_addons.hp8563e`

HP 8563E spectrum analyzer over GPIB.

### `register(api)`


## `labtools_addons.hp8563e.collect`

HP 8563E in Data collection: marker peak, marker counter and the peak's −3 dB width (its settings — center, span, RBW, reference … — appear by themselves from the driver's options and can be stepped).


## `labtools_addons.hp8563e.driver`

HP / Agilent 8563E spectrum analyzer (GPIB, HP proprietary commands).

### class `HP8563E(resource=None, inst=None, timeout_ms=30000, sweep_timeout_s=120)`

- `amplitude_unit(self)`
- `clear(self)`
- `close(self)`
- `configure(self, center_hz=None, span_hz=None, ref_dbm=None, rbw_hz=None, vbw_hz=None, atten_db=None, sweep_time_s=None)`
- `continuous(self)`
- `ext_ref(self)`
- `fetch_trace(self, trace='TRA')`
- `get_scale(self)`
- `identify(self)`
- `marker_at(self, f_hz)`
- `markers_off(self)`
- `next_peak(self)`
- `peak_search(self)`
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `qf(self, cmd)`
- `reset(self)`
- `set_averaging(self, count=10, enable=True)`
- `set_center_hz(self, f)`
- `set_detector(self, mode='POS')`
- `set_ext_ref(self, on)`
- `set_rbw_hz(self, f)`
- `set_ref_dbm(self, d)`
- `set_scale(self, scale='log', db_per_div=10)` — 'log' → LG n dB/div with dBm; 'lin' → LN with watts (traces then come back in W).
- `set_span_hz(self, f)`
- `set_start_stop(self, a, b)`
- `set_trace_mode(self, mode='CLRW', trace='TRA')`
- `set_vbw_hz(self, f)`
- `settings(self)`
- `single_sweep(self)`
- `snapshot(self)`
- `stitched_sweep(self, start_hz, stop_hz, resolution_hz=None, total_points=None, rbw_hz=None, vbw_hz=None, stop_event=None, progress=None)`
- `sweep_and_fetch(self, trace='TRA')`
- `w(self, cmd)`
- `write_option(self, key, value=None, readback=True)`


## `labtools_addons.hp8563e.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

### class `HP8563EModel(world)`

- `handle(self, c)`

### `install(world)`


## `labtools_addons.hp8563e.window`

HP 8563E spectrum analyzer — separate window.

### class `SAWindow(hub, settings, main=None)`

- `apply(self)`
- `marker_at(self)`
- `next_peak(self)`
- `on_devices_changed(self)`
- `on_poll(self, d)`
- `peak(self)`
- `preset(self)`
- `read(self)`
- `save(self)`
- `set_avg(self)`
- `set_mode(self, i)`
- `set_ref(self, on)`
- `set_scale(self, i)`
- `stitched(self)`
- `stop_stitched(self)`
- `sweep(self)` — Single: take one sweep and read it. Continuous: the analyzer is free-running, just read the trace.


## `labtools_addons.jds6600`

Koolertron GH-CJDS66 (JDS6600 family) function generator.

### `register(api)`


## `labtools_addons.jds6600.driver`

Koolertron GH-CJDS66 (JDS6600-family) two-channel DDS function generator.

### class `JDS6600(port=None, ser=None, timeout=1.0)`

- `amplitude_v(self, ch)`
- `close(self)`
- `duty_pct(self, ch)`
- `frequency_hz(self, ch)`
- `identify(self)`
- `measure(self)` — Read the built-in counter (only meaningful in MEASURE mode on the front panel).
- `offset_v(self, ch)`
- `options(self)`
- `outputs(self)`
- `phase_deg(self)`
- `poll(self)`
- `read_reg(self, reg)`
- `set_amplitude_v(self, ch, vpp)`
- `set_duty_pct(self, ch, pct)`
- `set_frequency_hz(self, ch, hz)`
- `set_offset_v(self, ch, v)`
- `set_output(self, ch, on)`
- `set_outputs(self, ch1, ch2)`
- `set_phase_deg(self, deg)` — CH2 phase relative to CH1, 0–360°.
- `set_waveform(self, ch, name)`
- `snapshot(self)`
- `waveform(self, ch)`
- `write_reg(self, reg, value)`


## `labtools_addons.jds6600.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

### class `JDS6600Model()`

Koolertron GH-CJDS66 register protocol (':r21=0.' / ':w21=0.').

- `amp(self, ch)`
- `freq(self, ch)`
- `off(self, ch)`
- `on(self, ch)`
- `signal(self, ch, t)`
- `wave(self, ch)`

### `install(world)`


## `labtools_addons.jds6600.window`

Koolertron GH-CJDS66 (JDS6600) two-channel function generator — separate window.

### class `FGenWindow(hub, settings, main=None)`

- `apply(self, ch)`
- `apply_dc(self, ch)`
- `on_devices_changed(self)`
- `on_poll(self, s)`
- `read(self)`
- `read_counter(self)`
- `toggle(self, ch)`


## `labtools_addons.pm100usb`

Thorlabs PM100USB optical power meter (USB, VISA).

### `register(api)`


## `labtools_addons.pm100usb.collect`

Thorlabs PM100USB in Data collection: optical power.


## `labtools_addons.pm100usb.driver`

Thorlabs PM100USB optical power meter (USB-TMC, SCPI).

### class `PM100USB(resource=None, inst=None, timeout_ms=3000)`

- `close(self)`
- `get_autorange(self)`
- `get_averages(self)`
- `get_range_w(self)`
- `get_wavelength_nm(self)`
- `identify(self)`
- `poll(self)` — Each value read on its own: a query one head doesn't support must not hide the power reading.
- `q(self, c, timeout_ms=None)`
- `ranges(self, sensor=None)` — The head's power ranges, largest first: decades from its maximum range down to its minimum.
- `read_power_w(self)`
- `sensor(self)` — SYST:SENS:IDN? → name, serial, calibration date, type, subtype, flags; plus the head's wavelength and power-range limits (queried with MIN / MAX, standard SCPI).
- `set_autorange(self, on)`
- `set_averages(self, n)`
- `set_range_w(self, upper_w)`
- `set_wavelength_nm(self, nm)`
- `snapshot(self)`
- `w(self, c)` — Write, then read the error queue: the meter ignores a refused setting silently otherwise (e.g. a wavelength outside the head's range).
- `zero(self, wait_s=10.0)` — Dark zero: cover the sensor first. Returns True when the console reports it finished.


## `labtools_addons.pm100usb.sim`

Simulated PM100USB: reads 80 % of a simulated laser's power when its output is on, else ~10 nW dark.

### class `PM100Model(world)`

- `handle(self, c)`

### `install(world)`


## `labtools_addons.pm100usb.window`

Thorlabs PM100USB window: live power (W and dBm), wavelength, range, zero, trend and CSV recording.

### class `PowerMeterWindow(hub, settings, main=None)`

- `clear(self)`
- `on_poll(self, d)`
- `set_range(self)`
- `set_wl(self)`
- `toggle_rec(self)`
- `zero(self)`


## `labtools_addons.rigol_mho5104`

Rigol MHO5104 oscilloscope (USB, VISA).

### `register(api)`


## `labtools_addons.rigol_mho5104.collect`

Rigol MHO5104 in Data collection: the scope's own automatic measurements on CH1–CH4.


## `labtools_addons.rigol_mho5104.driver`

Rigol MHO5104 oscilloscope (USB-TMC, SCPI).

### class `RigolMHO5104(resource=None, inst=None, timeout_ms=5000)`

- `arm_and_wait(self, timeout_s=20)` — :SINGle, then require the status to LEAVE stop before waiting for it.
- `autorange_displayed(self, fill_divisions=6.0)` — Auto V/div on every displayed channel; returns {channel: V/div}.
- `autorange_vertical(self, channel=1, fill_divisions=6.0, passes=4, coarse=True)` — Adjust V/div so Vpp fills ~6 of 8 divisions (from the monitor notebook).
- `autoscale(self)` — MHO5000: :AUToset (:AUToscale is not defined on this series).
- `capture(self, channel=1, max_points=None)` — Generic "scope" capability: CH<n> -> (t_s, v_V); leaves the scope running. At most ``max_points`` (1 M by default) so a deep memory setting can't stall the link.
- `capture_channels(self, channels, points=None, fmt='WORD')` — Capture several channels from ONE stopped acquisition (shared time axis).
- `capture_waveform(self, channel=1, points=None, fmt='WORD', chunk_points=1000000, resume=False)` — Read CH<n> from deep memory. Returns (t_s, v_V, preamble).
- `channel_display(self, n, on)`
- `check_errors(self)`
- `check_support(self, progress=None, stop=None)` — Send every guide setting's query (queries only: nothing is changed). The MHO answers a command it doesn't know with an empty line and an error-queue entry; those settings are returned as unsupported. The error queue is cleared as it goes so the scope doesn't keep showing "remote ctrl error".
- `clear_display(self)`
- `close(self)`
- `cursor_item(self)`
- `cursor_mode(self, mode='MAN')`
- `ext_ref(self)`
- `force_trigger(self)`
- `get_acquire(self)`
- `get_all_channels(self)`
- `get_awg(self)`
- `get_channel(self, n)`
- `get_math(self, math_n)`
- `get_timebase(self)`
- `get_trigger(self)`
- `identify(self)`
- `math_display(self, math_n, on)`
- `measure(self, item, channel=1)`
- `measure_all(self, channel=1, items=None)`
- `option_query(self, cmd)`
- `option_write(self, cmd)`
- `options(self)` — Verified options first; then the guide's settings that cover other commands and weren't rejected.
- `plan_nyquist(freq_hz, mdepth=100000)` — Same arithmetic as scope_setup_for_nyquist() in the notebook.
- `poll(self)` — Kept to one query: anything more is read when a window asks for it.
- `q(self, cmd, timeout_ms=None)`
- `qf(self, cmd, timeout_ms=None)`
- `read_preamble(self)`
- `recover(self)`
- `reset(self)`
- `run(self)`
- `save_waveform(self, path, channels=(1,), points=None, fmt='WORD')`
- `screen_capture(self, channels)` — What the screen shows right now (:WAVeform:MODE NORMal, BYTE): small, quick, and the scope keeps running. Returns {channel: (t_s, v_V)}.
- `screenshot(self, path)`
- `screenshot_bytes(self)` — Returns PNG bytes (BMP if Pillow is missing).
- `set_acquire(self, acq_type='NORM', averages=4, mdepth=None)`
- `set_acquire_type(self, t)`
- `set_awg_frequency(self, hz)`
- `set_awg_function(self, func='SIN')`
- `set_channel(self, n, scale_v=None, offset_v=None, coupling=None, bwlimit=None, probe=None, impedance=None, unit=None, invert=None, display=None)`
- `set_ext_ref(self, on)` — Rear 10 MHz REF IN on/off (Utility → EXT 10M IN).
- `set_math(self, math_n=1, operator='ADD', source1='CHAN1', source2='CHAN2', scale=1.0, offset=0.0, display=True, fft_center_hz=None, fft_window='HANN', fft_unit='DB')`
- `set_math_fft_center(self, math_n, center_hz)`
- `set_math_fft_span(self, span_hz, mdepth=None)` — FFT span = MDEPth / (timebase × 20); sets the timebase to get it.
- `set_memory_depth(self, n)`
- `set_ref_clock(self, mode)` — CINP (use the external 10 MHz), COUT (output the internal one) or OFF.
- `set_timebase(self, scale_s, offset_s=0.0, mode='MAIN')`
- `set_timebase_offset(self, off_s)`
- `set_timebase_scale(self, scale_s)`
- `set_trigger_edge(self, source='CHAN1', slope='POS', level_v=0.0, sweep='AUTO', coupling='DC', holdoff_s=8e-09)`
- `set_trigger_pulse(self, source='CHAN1', when='GRE', width_s=1e-06, level_v=0.0, sweep='AUTO')`
- `setup_for_nyquist(self, freq_hz, channel=1, mdepth=100000, coupling='DC', probe=1, trigger_level_v=0.0, trigger_slope='POS')`
- `single(self)`
- `snapshot(self)`
- `status(self)`
- `stop(self)`
- `trigger_status(self)`
- `w(self, cmd, quiet=False)`
- `wait_trigger(self, timeout_s=10)`

### `build_options()`

### `load_guide_options()`

Options generated from the MHO/DHO5000 Programming Guide (guide_options.json, built by tools/gen.py). Each tooltip gives the guide page. Ranges with formulas (e.g. "8 × scale") are left open; the scope clamps them and the panel reads the value back after every write.


## `labtools_addons.rigol_mho5104.freqmon`

Long-term frequency monitor on the Rigol (from the 'long term test 2' notebook cell).

### class `FrequencyMonitor(scope, cfg, aux_reader=None, on_capture=None, on_log=None)`

- `run(self)`
- `start_thread(self)`
- `stop(self)`

### class `MonitorConfig(channel=1, expected_hz=100000000.0, preset='standard', interval_s=30.0, min_gap_s=3.0, duration_s=3600.0, impedance='FIFT', coupling='AC', fmt='WORD', out_dir='./data_scope', save_raw=True)`



## `labtools_addons.rigol_mho5104.guide_tab`

All settings — every setting in the MHO/DHO5000 Programming Guide, browsed by the scope's menus.

### class `GuideTab(win)`

- `check(self)`
- `on_devices_changed(self)`


## `labtools_addons.rigol_mho5104.rigol_tabs`

Extra tabs for the Rigol window: Data collection and Probe (diagnostics to paste back).

### class `DataTab(win)`

Captures only while you run it: N captures every T seconds, each saved as a CSV with the bench header, plus a summary CSV (Vpp, Vrms, mean, dominant frequency — computed on the PC, so no extra scope queries).

- `start(self)`
- `stop(self)`

### class `ProbeTab(win)`

Sends each query once, times it and reads the error queue after it. Copy the text and paste it back to Claude: it shows exactly which commands this scope accepts.

- `copy(self)`
- `run(self)`
- `run_writes(self)`


## `labtools_addons.rigol_mho5104.scope_owner`

Who may use the Rigol right now: the Rigol window, or one OPL #2 / Laser lock feature — never both.

### `acquire(name, wait_s=0.0)`

Take the scope for a feature. False while the Rigol window is open (or another feature holds it longer than ``wait_s``). The same name may acquire again (counted).

### `blocked_reason(name='')`

'' when ``name`` could take the scope now, otherwise why not.

### `owner()`

### `release(name)`

### `reset()`

Tests only.

### `set_window_open(on)`

### `subscribe(cb)`

### `unsubscribe(cb)`

### `window_has_scope()`

The Rigol window is open and no feature is still holding the scope.

### `window_open()`


## `labtools_addons.rigol_mho5104.sim`

Simulated Rigol MHO5104: CH1 a 25 MHz test tone, CH2 a beat if a laser add-on provides one.

### class `RigolModel(world)`

- `binary(self, cmd)`
- `handle(self, c)` — The model's own handling first; the guide's defaults only for queries it doesn't know.
- `srate(self)`

### `install(world)`


## `labtools_addons.rigol_mho5104.window`

Rigol MHO5104 — separate window with every notebook function.

### class `ScopeWindow(hub, settings, main=None)`

- `apply_acq(self)`
- `apply_awg(self)`
- `apply_channels(self)`
- `apply_math(self)`
- `apply_span(self)`
- `apply_tb(self)`
- `apply_trig(self)`
- `auto_vdiv(self)`
- `capture(self)`
- `closeEvent(self, e)`
- `measure_all(self)`
- `measure_csv(self)`
- `nyquist(self, ch)`
- `on_devices_changed(self)`
- `on_poll(self, d)`
- `pull(self)` — Read the settings shown on this window from the scope (only while the window is visible).
- `push(self, key, value)`
- `read_all(self)`
- `reset(self)`
- `save_csv(self)`
- `screenshot(self)`
- `set_ref(self, on)`
- `showEvent(self, e)`
- `start_ltm(self)`


## `labtools_addons.splicer`

Signal Fire fiber splicer over Bluetooth LE: local only, allowlisted commands (see protocol.py).

### `register(api)`


## `labtools_addons.splicer.driver`

Signal Fire splicer driver: local Bluetooth LE only (no network code anywhere in this add-on).

### class `BleakTransport(address, timeout=15.0)`

BLE serial bridge (FFE0 / FFE1) through bleak, on its own asyncio loop thread.

- `close(self)`
- `send(self, frame)`

### class `Splicer(address, transport=None)`

- `close(self)`
- `handshake(self)` — 0x35, as the app sends it before reading anything (ReadRecordAct). The reply is the machine number.
- `heater(self)`
- `identify(self)`
- `language(self)`
- `latest_record(self)`
- `options(self)`
- `poll(self)`
- `program(self, page=8)` — page 0-7 = that program, 8 = the current one.
- `read_options(self, opts=None)`
- `record(self, number, with_image=True, timeout=8.0)` — Read one record by number. Image chunks (0x22) that follow are collected as a raw blob: the app decodes them with native code (libJNI_CRC ImageDecompress2), which this add-on doesn't have.
- `records(self, first, last, with_images=False, progress=None, stop=None)`
- `records_last(self, count, with_images=False, progress=None, stop=None)` — The newest ``count`` records, walking back from the latest record number through the ring of RING slots (as the app does). Returns {"records", "empty", "unrecognised", "errors", "latest"}.
- `request(self, cmd, data=b'U', reply=None, timeout=3.0)`
- `set_language(self, code)`
- `summary(self)`
- `write_heater(self, **kw)`
- `write_program(self, page, changes)`

### class `SplicerError(…)`


### `likely_splicer(name, service_uuids)`

The vendor app finds the splicer by MAC or name, not by an advertised service (the BLE serial bridge often doesn't advertise FFE0), so both count.

### `scan(timeout=8.0)`

Every BLE device in range (named ones), likely splicers first. Run it off the GUI thread.


## `labtools_addons.splicer.protocol`

Signal Fire / Zhuoshi fiber splicer: BLE frame protocol.

### class `FrameReader()`

Reassembles notifications into (cmd, data). Bad CRC or trailer → dropped and counted.

- `feed(self, chunk)`

### class `NotAllowed(…)`


### `build(cmd, data=b'U')`

### `crc16(data)`

CRC-16/MODBUS.

### `heater_payload(raw, selected=None, times=None, switch_on=None)`

### `language_payload(raw, code)`

### `parse_handshake(p)`

0x35 reply: the machine number as ASCII, e.g. "AI-9:W33R25074611" (model:serial; bench-verified).

### `parse_heater(p)`

### `parse_image_chunk(p)`

0x22: payload[1] = chunk count, payload[2] = this chunk (1-based), data from payload[3].

### `parse_language(p)`

### `parse_latest(p)`

### `parse_program(p)`

### `parse_record(p)`

0x23 reply: 71 bytes (bench-verified on an AI-9). A 1-byte reply (0x55) means an empty slot. The last two bytes are 'image follows' and the record id (ReadRecordAct 0x23); bytes 68-69 are the image length. Loss: raw ÷ 100 dB; raw 99 (0.99 dB) is the app's marker for a failed splice (RecordListAct shows "failed").

### `parse_summary(p)`

### `program_payload(raw, changes)`

16-byte write = the read block with ``changes`` applied (range-checked like the app).

### `split_machine_no(m)`

"AI-9:W33R25074611" → ("AI-9", "W33R25074611").


## `labtools_addons.splicer.sim`

Byte-level splicer simulator: parses real frames and answers with real frames.

### class `SimTransport(model)`

Splits replies into 20-byte notifications, delivered from another thread like BLE does.

- `close(self)`
- `send(self, frame)`

### class `SplicerModel()`

- `handle(self, cmd, data)`

### `install(world)`


## `labtools_addons.splicer.window`

Signal Fire splicer window. Every splicer call runs on the worker thread; results come back by signal.

### class `SplicerWindow(hub, settings, main=None)`

- `download(self)`
- `read_program(self)`
- `read_summary(self)`
- `run(self, what, fn)` — fn(device) on the worker thread; the result is delivered to _done on the GUI thread.
- `save(self)`
- `set_language(self)`
- `show_raw(self)`
- `write_heater(self)`
- `write_program(self)`


## `labtools_addons.superk`

NKT SuperK COMPACT supercontinuum source (Interbus over CP210x).

### `register(api)`


## `labtools_addons.superk.driver`

NKT Photonics SuperK COMPACT — pure-Python Interbus (no NKT DLL).

### class `Interbus(port=None, dest=15, source=161, baud=115200, timeout=1.0, ser=None)`

- `close(self)`
- `exchange(self, body)`
- `read(self, reg)`
- `write(self, reg, payload)`

### class `InterbusError(…)`


### class `InterbusTimeout(…)`


### class `SuperKCompact(port=None, dest=15, source=161, timeout=1.0, ser=None, emission_on_byte=3, freq_dtype='u32', freq_scale=1.0, force_off_on_connect=False)`

- `close(self)`
- `confirm_register_format(self, freq_dtype='u32', freq_scale=1.0, flux_supported=True)` — Call after checking 0x33/0x27 against the SDK register file (device S024).
- `dump_registers(self, start=48, end=58)`
- `get_burst(self)`
- `get_emission(self)`
- `get_flux(self)`
- `get_frequency_hz(self)`
- `get_mode(self)`
- `identify(self)`
- `interlock_status(self)`
- `options(self)`
- `poll(self)`
- `read_register(self, reg, dtype='u8')`
- `reset_interlock(self)`
- `safe_state(self)` — Put the instrument in a state that is safe to walk away from.
- `set_burst(self, n)`
- `set_emission(self, on, confirm=False)`
- `set_flux(self, percent)`
- `set_frequency_hz(self, hz)`
- `set_mode(self, mode)`
- `snapshot(self)`
- `status(self)`
- `status_bits(self)`
- `write_register(self, reg, value, dtype='u8')`

### `build_telegram(dest, source, body)`

### `crc16_ccitt(data, crc=0)`

### `scan_modules(port=None, ser=None, candidates=(1, 15, 16, 96, 97), timeout=0.4)`

Read-only Interbus scan: which addresses answer a read of 0x30.

### `stuff(data)`

### `unstuff(data)`


## `labtools_addons.superk.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

### class `SuperKModel(serial='SK-12345')`


### `install(world)`


## `labtools_addons.superk.window`

NKT SuperK COMPACT — separate window. Sliders send on release, then read back.

### class `SuperKWindow(hub, settings, main=None)`

- `closeEvent(self, e)`
- `confirm_format(self)`
- `dump(self)`
- `emission_off(self)`
- `emission_on(self)`
- `on_devices_changed(self)`
- `on_poll(self, d)`
- `send_burst(self)`
- `send_flux(self)`
- `send_flux_box(self)`
- `send_rate(self)`
- `send_rate_box(self)`
- `send_rate_value(self, hz)`


## `labtools_addons.tunable_lasers`

Tunable lasers: HP 8168D / 8168E and JDSU SWS17101 (GPIB). Each has its own role and window.

### `register(api)`


## `labtools_addons.tunable_lasers.hp8168`

HP / Agilent 8168D and 8168E tunable laser sources (GPIB, SCPI-like).

### class `HP8168(resource=None, model=None, inst=None, timeout_ms=15000)`

- `check_errors(self)`
- `clear(self)`
- `close(self)`
- `get_am_frequency(self)`
- `get_am_source(self)`
- `get_am_state(self)`
- `get_power_w(self)`
- `get_wavelength_nm(self)`
- `identify(self)`
- `output_is_on(self)`
- `output_off(self)`
- `output_on(self, confirm=True)` — Laser current on. (``confirm`` is accepted for older scripts and ignored.)
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `recall_setting(self, slot)`
- `reset(self)`
- `safe_state(self)` — Put the instrument in a state that is safe to walk away from.
- `save_setting(self, slot)`
- `self_test(self)`
- `set_am_frequency(self, hz)`
- `set_am_source(self, code)`
- `set_am_state(self, on)`
- `set_coherence_control(self, on)`
- `set_frequency_thz(self, thz)`
- `set_power_dbm(self, dbm)`
- `set_power_uw(self, uw)`
- `set_power_w(self, watts)`
- `set_wavelength(self, wl_nm)`
- `set_wavelength_nm(self, wl_nm)`
- `snap(self, wl_nm)`
- `snapshot(self)`
- `status(self)`
- `step(self, n_steps=1)`
- `stepped_sweep(self, start_nm, stop_nm, step_nm, dwell_s=0.5, callback=None, stop_event=None, confirm=True)` — Software step + dwell. Output on at start, always off at the end.


## `labtools_addons.tunable_lasers.sim`

Simulated HP 8168E (GPIB2::2) and SWS17101 (GPIB2::10).

### class `HP8168Model(model='HP8168D', serial='3610G00108')`

- `handle(self, c)`

### class `SWSModel()`

- `handle(self, c)`

### `install(world)`


## `labtools_addons.tunable_lasers.sws17101`

JDSU SWS17101 (TUNICS) tunable laser — native ASCII over GPIB (not SCPI).

### class `SWS17101(resource=None, inst=None, wl_min=1500.0, wl_max=1640.0)`

- `close(self)`
- `disable(self)`
- `enable(self, confirm=True)` — Output on. (``confirm`` is accepted for older scripts and ignored.)
- `get_frequency_ghz(self)`
- `get_power(self)`
- `get_power_w(self)`
- `get_speed(self)`
- `get_wavelength_nm(self)`
- `identify(self)`
- `is_on(self)`
- `output_is_on(self)`
- `output_off(self)`
- `output_on(self, confirm=True)`
- `poll(self)` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `query(self, cmd, settle=0.3, ready_timeout=3.0)`
- `query_float(self, cmd)`
- `safe_state(self)` — Put the instrument in a state that is safe to walk away from.
- `set_coherence_control(self, on)` — Write-only on V4.02; the last value sent is remembered (unverified).
- `set_frequency_thz(self, thz)`
- `set_power(self, value, unit='dBm')`
- `set_power_dbm(self, dbm)`
- `set_power_uw(self, uw)`
- `set_power_w(self, watts)`
- `set_speed(self, speed)`
- `set_unit(self, unit)`
- `set_units_dbm(self)`
- `set_units_mw(self)`
- `set_wavelength(self, wl_nm)`
- `set_wavelength_nm(self, wl_nm)`
- `snapshot(self)`
- `step(self, n_steps=1)`
- `stepped_sweep(self, start_nm, stop_nm, step_nm, dwell_s=0.5, callback=None, stop_event=None, confirm=True)`
- `write(self, cmd)`


## `labtools_addons.tunable_lasers.window`

Tunable laser windows: wavelength / frequency, power, output. One per laser (HP 8168D/E, SWS17101).

### class `HP8168Window(hub, settings, main=None)`


### class `SWSWindow(hub, settings, main=None)`



## `labtools_addons.wbsg2`

BG7TBL WB-SG2-20G RF signal generator (FTDI serial).

### `register(api)`


## `labtools_addons.wbsg2.driver`

BG7TBL WB-SG2-20G signal generator (FTDI serial, 9600 baud, $X...* commands).

### class `WBSG2(port=None, baudrate=9600, timeout=1.0, ser=None, cmd_delay=0.3)`

- `close(self)`
- `exit_sweep(self)`
- `identify(self)`
- `key(self, name)`
- `options(self)`
- `poll(self)`
- `save_eeprom(self)`
- `send(self, cmd, delay=None)`
- `set_ch1_hz(self, hz)`
- `set_ch1_sweep(self, start_hz, stop_hz, point)`
- `set_ch2_hz(self, hz)`
- `set_ch2_sweep(self, start_hz, stop_hz, point)`
- `set_contrast(self, level=45)`
- `set_power(self, level)`
- `snapshot(self)`
- `status(self)`


## `labtools_addons.wbsg2.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

### class `WBSG2Model()`


### `install(world)`


## `labtools_addons.wbsg2.window`

BG7TBL WB-SG2-20G RF signal generator — separate window.

### class `RFGenWindow(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, d)`
- `read_status(self)`
- `send_power(self)`
- `set_ch1(self)`
- `set_ch2(self)`
- `start_sweep(self)`
