# API reference — `labtools`

Generated from the source by importing every module: each public class, function and method with its signature and the first paragraph of its docstring. Built-in add-ons are listed under `labtools_addons.<id>`, the name scripts import them by (after the add-on loader has run, e.g. via `labtools.discovery.connect_all()` or `labtools.addonkit.load_enabled()`).

## Modules

- [`labtools.addonkit.api`](#labtools-addonkit-api)
- [`labtools.addonkit.installer`](#labtools-addonkit-installer)
- [`labtools.addonkit.loader`](#labtools-addonkit-loader)
- [`labtools.addonkit.manifest`](#labtools-addonkit-manifest)
- [`labtools.addonkit.registry`](#labtools-addonkit-registry)
- [`labtools.cli`](#labtools-cli)
- [`labtools.core.base`](#labtools-core-base)
- [`labtools.core.claims`](#labtools-core-claims)
- [`labtools.core.options`](#labtools-core-options)
- [`labtools.core.serialio`](#labtools-core-serialio)
- [`labtools.core.units`](#labtools-core-units)
- [`labtools.core.visaio`](#labtools-core-visaio)
- [`labtools.datafile`](#labtools-datafile)
- [`labtools.discovery`](#labtools-discovery)
- [`labtools.dsp`](#labtools-dsp)
- [`labtools.gui.addon_manager`](#labtools-gui-addon-manager)
- [`labtools.gui.app`](#labtools-gui-app)
- [`labtools.gui.cards`](#labtools-gui-cards)
- [`labtools.gui.connections`](#labtools-gui-connections)
- [`labtools.gui.log_window`](#labtools-gui-log-window)
- [`labtools.gui.main_window`](#labtools-gui-main-window)
- [`labtools.gui.options_panel`](#labtools-gui-options-panel)
- [`labtools.gui.page_base`](#labtools-gui-page-base)
- [`labtools.gui.pages.overview`](#labtools-gui-pages-overview)
- [`labtools.gui.plots`](#labtools-gui-plots)
- [`labtools.gui.reference_panel`](#labtools-gui-reference-panel)
- [`labtools.gui.theme`](#labtools-gui-theme)
- [`labtools.gui.widgets`](#labtools-gui-widgets)
- [`labtools.gui.windows.base`](#labtools-gui-windows-base)
- [`labtools.gui.worker`](#labtools-gui-worker)
- [`labtools.settings`](#labtools-settings)
- [`labtools.sim.base`](#labtools-sim-base)
- [`labtools.sim.fakeio`](#labtools-sim-fakeio)
- [`labtools.sim.world`](#labtools-sim-world)
- [`labtools_addons.aq6370c`](#labtools-addons-aq6370c)
- [`labtools_addons.aq6370c.driver`](#labtools-addons-aq6370c-driver)
- [`labtools_addons.aq6370c.sim`](#labtools-addons-aq6370c-sim)
- [`labtools_addons.aq6370c.window`](#labtools-addons-aq6370c-window)
- [`labtools_addons.hp8563e`](#labtools-addons-hp8563e)
- [`labtools_addons.hp8563e.driver`](#labtools-addons-hp8563e-driver)
- [`labtools_addons.hp8563e.sim`](#labtools-addons-hp8563e-sim)
- [`labtools_addons.hp8563e.window`](#labtools-addons-hp8563e-window)
- [`labtools_addons.jds6600`](#labtools-addons-jds6600)
- [`labtools_addons.jds6600.driver`](#labtools-addons-jds6600-driver)
- [`labtools_addons.jds6600.sim`](#labtools-addons-jds6600-sim)
- [`labtools_addons.jds6600.window`](#labtools-addons-jds6600-window)
- [`labtools_addons.pm100usb`](#labtools-addons-pm100usb)
- [`labtools_addons.pm100usb.driver`](#labtools-addons-pm100usb-driver)
- [`labtools_addons.pm100usb.sim`](#labtools-addons-pm100usb-sim)
- [`labtools_addons.pm100usb.window`](#labtools-addons-pm100usb-window)
- [`labtools_addons.rigol_mho5104`](#labtools-addons-rigol-mho5104)
- [`labtools_addons.rigol_mho5104.driver`](#labtools-addons-rigol-mho5104-driver)
- [`labtools_addons.rigol_mho5104.freqmon`](#labtools-addons-rigol-mho5104-freqmon)
- [`labtools_addons.rigol_mho5104.guide_tab`](#labtools-addons-rigol-mho5104-guide-tab)
- [`labtools_addons.rigol_mho5104.rigol_tabs`](#labtools-addons-rigol-mho5104-rigol-tabs)
- [`labtools_addons.rigol_mho5104.scope_owner`](#labtools-addons-rigol-mho5104-scope-owner)
- [`labtools_addons.rigol_mho5104.sim`](#labtools-addons-rigol-mho5104-sim)
- [`labtools_addons.rigol_mho5104.window`](#labtools-addons-rigol-mho5104-window)
- [`labtools_addons.splicer`](#labtools-addons-splicer)
- [`labtools_addons.splicer.driver`](#labtools-addons-splicer-driver)
- [`labtools_addons.splicer.protocol`](#labtools-addons-splicer-protocol)
- [`labtools_addons.splicer.sim`](#labtools-addons-splicer-sim)
- [`labtools_addons.splicer.window`](#labtools-addons-splicer-window)
- [`labtools_addons.superk`](#labtools-addons-superk)
- [`labtools_addons.superk.driver`](#labtools-addons-superk-driver)
- [`labtools_addons.superk.sim`](#labtools-addons-superk-sim)
- [`labtools_addons.superk.window`](#labtools-addons-superk-window)
- [`labtools_addons.tunable_lasers`](#labtools-addons-tunable-lasers)
- [`labtools_addons.tunable_lasers.hp8168`](#labtools-addons-tunable-lasers-hp8168)
- [`labtools_addons.tunable_lasers.sim`](#labtools-addons-tunable-lasers-sim)
- [`labtools_addons.tunable_lasers.sws17101`](#labtools-addons-tunable-lasers-sws17101)
- [`labtools_addons.tunable_lasers.window`](#labtools-addons-tunable-lasers-window)
- [`labtools_addons.wbsg2`](#labtools-addons-wbsg2)
- [`labtools_addons.wbsg2.driver`](#labtools-addons-wbsg2-driver)
- [`labtools_addons.wbsg2.sim`](#labtools-addons-wbsg2-sim)
- [`labtools_addons.wbsg2.window`](#labtools-addons-wbsg2-window)

## `labtools.addonkit.api`

The object every add-on's ``register(api)`` receives.

```python
from labtools.addonkit import api
```

### class `AddonAPI(info, registry=Registry(addons={aq6370c: AddonInfo(id=aq6370c, name=Yokogawa AQ6370C OSA, path=PosixPath('/home/claude/w/labtools/labtools/addons/aq6370c'), version='1.1.0', type=tool, category=Analyzers, description='Optical spectrum analyzer over GPIB. Registers the "optical_spectrum" capability (the laser scan can record its peak).', author=Dave Smith, requires=['pyvisa>=1.11'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False), hp8563e: AddonInfo(id=hp8563e, name=HP 8563E spectrum analyzer, path=PosixPath('/home/claude/w/labtools/labtools/addons/hp8563e'), version='1.1.0', type=tool, category=Analyzers, description='9 kHz – 26.5 GHz analyzer over GPIB (HP-IB language, found with ID?/SER?). Registers the "spectrum" capability for the beat check and auto-tune.', author=Dave Smith, requires=['pyvisa>=1.11'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False), jds6600: AddonInfo(id=jds6600, name='Low frequency function generator (Koolertron GH-CJDS66)', path=PosixPath('/home/claude/w/labtools/labtools/addons/jds6600'), version='1.1.0', type=tool, category=Generators, description='Two-channel 60 MHz DDS generator (JDS6600 register protocol over CH340). Registers the "function_generator" capability.', author=Dave Smith, requires=['pyserial>=3.5'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False), pm100usb: AddonInfo(id=pm100usb, name=Thorlabs PM100USB optical power meter, path=PosixPath('/home/claude/w/labtools/labtools/addons/pm100usb'), version='1.0.0', type=tool, category=Meters, description='Thorlabs PM100USB power meter console (USB, VISA SCPI): power in W and dBm, wavelength correction, auto range, averaging, zero, trend plot and CSV recording. Registers the "power_meter" capability.', author=Dave Smith, requires=['pyvisa>=1.11'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False), rigol_mho5104: AddonInfo(id=rigol_mho5104, name=Rigol MHO5104 oscilloscope, path=PosixPath('/home/claude/w/labtools/labtools/addons/rigol_mho5104'), version='1.0.0', type=tool, category=Oscilloscopes, description='Rigol MHO5104 over USB (VISA): scope window with capture, PC FFT, screen mirror, two-way settings sync, data and probe tabs, frequency monitor. Registers the "scope" capability.', author=Dave Smith, requires=['pyvisa>=1.11'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False), splicer: AddonInfo(id=splicer, name=Signal Fire fiber splicer, path=PosixPath('/home/claude/w/labtools/labtools/addons/splicer'), version='1.0.0', type=tool, category=Splicers, description='Signal Fire / Zhuoshi fiber splicer over Bluetooth LE (BLE serial bridge FFE0/FFE1). Fully local — no internet, no vendor cloud. Reads splice records and images, device info, fiber types, heater times, arc correction, sensors, electrodes, cleaver settings, alignment camera, and manages the device lock. CRC-16/MODBUS protocol reversed from the OEM Android app.', author=Dave Smith, requires=['bleak>=0.22'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False), superk: AddonInfo(id=superk, name=NKT SuperK COMPACT, path=PosixPath('/home/claude/w/labtools/labtools/addons/superk'), version='1.1.0', type=tool, category=Light sources, description='Supercontinuum source on a CP210x port (NKT Interbus, read-only probe). Emission is forced off on connect and close; Safe standby turns it off.', author=Dave Smith, requires=['pyserial>=3.5'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False), tunable_lasers: AddonInfo(id=tunable_lasers, name='Tunable lasers · HP 8168D/E, JDSU SWS17101', path=PosixPath('/home/claude/w/labtools/labtools/addons/tunable_lasers'), version='1.0.0', type=tool, category=Lasers, description='HP 8168D and 8168E (GPIB) and JDSU SWS17101 (GPIB) tunable lasers: wavelength / frequency, power, output. One window per laser. Registers the "tunable_laser" capability.', author=Dave Smith, requires=['pyvisa>=1.11'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False), wbsg2: AddonInfo(id=wbsg2, name='20 GHz function generator (BG7TBL WB-SG2-20G)', path=PosixPath('/home/claude/w/labtools/labtools/addons/wbsg2'), version='1.1.0', type=tool, category=Generators, description='10 MHz – 20 GHz two-channel RF generator on an FTDI port (9600 baud $X* commands). Its probe is exclusive: other add-ons never talk to an FTDI port it claimed.', author=Dave Smith, requires=['pyserial>=3.5'], depends=[], optional=[], labtools='>=0.1', entry=register, default_enabled=True, builtin=True, enabled=True, state=loaded, error='', missing=[], overrides_builtin=False)}, roles={osa: RoleSpec(role=osa, label='Optical spectrum analyzer · AQ6370C', kinds=[aq6370c], addon=aq6370c, capabilities=(optical_spectrum,), poll_s=5.0, bench_row=True, order=41), sa: RoleSpec(role=sa, label='Spectrum analyzer · HP 8563E', kinds=[hp8563e], addon=hp8563e, capabilities=(spectrum,), poll_s=3.0, bench_row=True, order=40), fgen: RoleSpec(role=fgen, label='Low frequency function generator · Koolertron', kinds=[jds6600], addon=jds6600, capabilities=(function_generator,), poll_s=2.0, bench_row=True, order=51), powermeter: RoleSpec(role=powermeter, label='Power meter · Thorlabs PM100USB', kinds=[pm100usb], addon=pm100usb, capabilities=(power_meter,), poll_s=0.5, bench_row=True, order=45), scope: RoleSpec(role=scope, label='Oscilloscope · Rigol MHO5104', kinds=[rigol_mho5104], addon=rigol_mho5104, capabilities=(scope,), poll_s=2.0, bench_row=True, order=30), splicer: RoleSpec(role=splicer, label='Fiber splicer · Signal Fire (Bluetooth)', kinds=[splicer], addon=splicer, capabilities=(fiber_splicer, ble), poll_s=10.0, bench_row=True, order=60), superk: RoleSpec(role=superk, label='Supercontinuum · SuperK COMPACT', kinds=[superk], addon=superk, capabilities=(light_source,), poll_s=1.0, bench_row=True, order=70), laser_hp: RoleSpec(role=laser_hp, label='Tunable laser · HP 8168D/E', kinds=[hp8168], addon=tunable_lasers, capabilities=(tunable_laser,), poll_s=2.0, bench_row=True, order=40), laser_sws: RoleSpec(role=laser_sws, label='Tunable laser · JDSU SWS17101', kinds=[sws17101], addon=tunable_lasers, capabilities=(tunable_laser,), poll_s=2.0, bench_row=True, order=41), rfgen: RoleSpec(role=rfgen, label='20 GHz function generator · WB-SG2-20G', kinds=[wbsg2], addon=wbsg2, capabilities=(rf_generator,), poll_s=3.0, bench_row=True, order=50)}, drivers={aq6370c: DriverSpec(kind=aq6370c, cls=<class labtools_addons.aq6370c.driver.AQ6370C>, label=Yokogawa AQ6370C, addon=aq6370c, package=labtools_addons.aq6370c), hp8563e: DriverSpec(kind=hp8563e, cls=<class labtools_addons.hp8563e.driver.HP8563E>, label=HP 8563E, addon=hp8563e, package=labtools_addons.hp8563e), jds6600: DriverSpec(kind=jds6600, cls=<class labtools_addons.jds6600.driver.JDS6600>, label='Koolertron GH-CJDS66', addon=jds6600, package=labtools_addons.jds6600), pm100usb: DriverSpec(kind=pm100usb, cls=<class labtools_addons.pm100usb.driver.PM100USB>, label=Thorlabs PM100USB, addon=pm100usb, package=labtools_addons.pm100usb), rigol_mho5104: DriverSpec(kind=rigol_mho5104, cls=<class labtools_addons.rigol_mho5104.driver.RigolMHO5104>, label=Rigol MHO5104 oscilloscope, addon=rigol_mho5104, package=labtools_addons.rigol_mho5104), splicer: DriverSpec(kind=splicer, cls=<class labtools_addons.splicer.driver.Splicer>, label=Signal Fire fiber splicer, addon=splicer, package=labtools_addons.splicer), superk: DriverSpec(kind=superk, cls=<class labtools_addons.superk.driver.SuperKCompact>, label=NKT SuperK COMPACT, addon=superk, package=labtools_addons.superk), hp8168: DriverSpec(kind=hp8168, cls=<class labtools_addons.tunable_lasers.hp8168.HP8168>, label='HP 8168D/E tunable laser', addon=tunable_lasers, package=labtools_addons.tunable_lasers), sws17101: DriverSpec(kind=sws17101, cls=<class labtools_addons.tunable_lasers.sws17101.SWS17101>, label=JDSU SWS17101 tunable laser, addon=tunable_lasers, package=labtools_addons.tunable_lasers), wbsg2: DriverSpec(kind=wbsg2, cls=<class labtools_addons.wbsg2.driver.WBSG2>, label='BG7TBL WB-SG2-20G', addon=wbsg2, package=labtools_addons.wbsg2)}, serial_probes=[SerialProbe(name='WB-SG2 $A*', match=<function register.<locals>.<lambda> at 0x7f5e9257e3e0>, probe=<function _probe>, exclusive=True, priority=20, addon=wbsg2), SerialProbe(name=JDS6600 register read, match=<function register.<locals>.<lambda> at 0x7f5e92cfcae0>, probe=<function _probe>, exclusive=False, priority=30, addon=jds6600), SerialProbe(name=SuperK Interbus read, match=<function register.<locals>.<lambda> at 0x7f5e9254a3e0>, probe=<function _probe>, exclusive=False, priority=30, addon=superk)], visa_classifiers=[(<function _classify>, aq6370c), (<function _classify>, hp8563e), (<function _classify>, pm100usb), (<function _classify>, rigol_mho5104), (<function _classify>, tunable_lasers)], visa_probes=[VisaSilentProbe(name='HP 85xx ID?/SER?', probe=<function _probe>, priority=40, addon=hp8563e), VisaSilentProbe(name='SWS17101 status-byte read', probe=<function _probe_sws>, priority=60, addon=tunable_lasers)], scanners=[], openers={jds6600: <function AddonAPI.serial_opener.<locals>.open_ at 0x7f5e92cfc720>, splicer: <function _open>, superk: <function AddonAPI.serial_opener.<locals>.open_ at 0x7f5e9257c720>, wbsg2: <function AddonAPI.serial_opener.<locals>.open_ at 0x7f5e925c7560>}, on_connect={superk: [<function _restore_format>], wbsg2: [<function _contrast_on_connect>]}, pages=[], windows=[UISpec(key=osa, label='Optical spectrum analyzer ↗', cls='window:OSAWindow', role=osa, section=INSTRUMENTS, order=21, addon=aq6370c, package=labtools_addons.aq6370c), UISpec(key=sa, label='Spectrum analyzer ↗', cls='window:SAWindow', role=sa, section=INSTRUMENTS, order=20, addon=hp8563e, package=labtools_addons.hp8563e), UISpec(key=fgen, label='Low frequency function generator ↗', cls='window:FGenWindow', role=fgen, section=INSTRUMENTS, order=31, addon=jds6600, package=labtools_addons.jds6600), UISpec(key=powermeter, label='Power meter · PM100USB ↗', cls='window:PowerMeterWindow', role=powermeter, section=INSTRUMENTS, order=25, addon=pm100usb, package=labtools_addons.pm100usb), UISpec(key=scope, label='Oscilloscope · Rigol MHO5104 ↗', cls='window:ScopeWindow', role=scope, section=INSTRUMENTS, order=10, addon=rigol_mho5104, package=labtools_addons.rigol_mho5104), UISpec(key=splicer, label='Fiber splicer ↗', cls='window:SplicerWindow', role=splicer, section=INSTRUMENTS, order=5, addon=splicer, package=labtools_addons.splicer), UISpec(key=superk, label='Supercontinuum ↗', cls='window:SuperKWindow', role=superk, section=INSTRUMENTS, order=50, addon=superk, package=labtools_addons.superk), UISpec(key=laser_hp, label='Tunable laser · HP 8168D/E ↗', cls='window:HP8168Window', role=laser_hp, section=INSTRUMENTS, order=20, addon=tunable_lasers, package=labtools_addons.tunable_lasers), UISpec(key=laser_sws, label='Tunable laser · SWS17101 ↗', cls='window:SWSWindow', role=laser_sws, section=INSTRUMENTS, order=21, addon=tunable_lasers, package=labtools_addons.tunable_lasers), UISpec(key=rfgen, label='20 GHz function generator ↗', cls='window:RFGenWindow', role=rfgen, section=INSTRUMENTS, order=30, addon=wbsg2, package=labtools_addons.wbsg2)], overview=[], chain=[], safe_standby=[(superk, SuperK emission OFF)], summaries={osa: <function _summary>, sa: <function _summary>, fgen: <function _summary>, powermeter: <function _summary>, scope: <function _summary>, splicer: <function _summary>, superk: <function _summary>, laser_hp: <function _summary>, laser_sws: <function _summary>, rfgen: <function _summary>}, sim_hooks=[(<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e92c96f20>, aq6370c), (<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e92ce0900>, hp8563e), (<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e92cfdf80>, jds6600), (<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e92ce0a40>, pm100usb), (<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e92ce1300>, rigol_mho5104), (<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e9254a0c0>, splicer), (<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e9257e340>, superk), (<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e92cff7e0>, tunable_lasers), (<function AddonAPI.add_sim.<locals>.<lambda> at 0x7f5e925e8860>, wbsg2)], menu_actions=[], references=[RefSpec(role=sa, input=rear J9 10 MHz REF IN, mode=switch, status=<function register.<locals>.<lambda> at 0x7f5e92c965c0>, option=ext_ref, detail=None, note='FREF EXT/INT', addon=hp8563e), RefSpec(role=scope, input=rear 10 MHz REF IN, mode=switch, status=<function register.<locals>.<lambda> at 0x7f5e92cfe340>, option=ext_ref, detail=None, note=':SYSTem:RCLock', addon=rigol_mho5104), RefSpec(role=rfgen, input='10 MHz REF IN', mode=auto, status=<function register.<locals>.<lambda> at 0x7f5e925e8720>, option=None, detail=<function register.<locals>.<lambda> at 0x7f5e925e87c0>, note=switches by itself, addon=wbsg2)]))`

- `add_device(self, kind: str, cls, label: str = '') -> None` — An instrument driver class (subclass of labtools.Device).
- `add_role(self, role: str, label: str, kinds: Iterable[str], capabilities: Iterable[str] = (), poll_s: Any = 1.0, bench_row: bool = False, order: int = 100) -> None` — A job on the bench ("opl2", "scope", "sa"…). Calling it again for an existing role adds kinds, so a second add-on can plug a new instrument model into a role another add-on owns.
- `add_serial_probe(self, name: str, match: Callable, probe: Callable, exclusive: bool = False, priority: int = 50) -> None` — Identify a USB-serial port. ``match(PortInfo)`` decides from VID/PID only (no bytes sent).
- `add_visa_classifier(self, fn: Callable[[str], Optional[str]]) -> None` — ``fn(idn_string) -> kind | None`` for instruments that answer *IDN?.
- `add_visa_probe(self, name: str, probe: Callable, priority: int = 50) -> None` — For GPIB instruments that do NOT answer *IDN? (``probe(inst, resource, bus, opts)``).
- `add_scanner(self, name: str, label: str, scan: Callable) -> None` — Anything that isn't serial or VISA (Ethernet discovery, a drive, …).
- `add_opener(self, kind: str, fn: Callable) -> None` — How to open a found instrument. Serial instruments use ``serial_opener``; VISA ones need none.
- `on_connect(self, kind: str, fn: Callable[[Any, Any], None]) -> None` — Called with (device, settings) right after the GUI opens an instrument of this kind.
- `add_safe_standby(self, role: str, description: str) -> None` — Safe standby / quit call ``safe_state()`` on this role (laser output off, emission off …).
- `add_page(self, key: str, label: str, cls, role: Optional[str] = None, section: str = '', order: int = 100) -> None` — A page in the main window's navigation (``cls`` subclasses labtools.gui.page_base.Page).
- `add_window(self, key: str, label: str, cls, role: Optional[str] = None, order: int = 100) -> None` — A separate instrument window (``cls`` subclasses labtools.gui.windows.base.InstrumentWindow).
- `add_overview_panel(self, key: str, cls, span: str = card, order: int = 100) -> None` — A panel on the Overview page. ``span`` is "card" (one grid cell) or "wide" (full row).
- `add_chain_pill(self, key: str, caption: str, role: str, update: Callable, order: int = 100) -> None` — A status pill in the top lock-chain bar, updated from ``role``'s polls.
- `add_summary(self, role: str, fn: Callable[[Dict[str, Any]], str]) -> None` — One-line live summary for the Overview "Bench instruments" table.
- `add_reference(self, role: str, input: str, mode: str = switch, status=None, option: Optional[str] = None, detail=None, note: str = '') -> None` — Declare how ``role`` uses the 10 MHz (GPS) reference, for the Overview reference list.
- `add_menu_action(self, menu: str, label: str, fn: Callable[[Any], None]) -> None` — An entry in the main menu bar; ``fn(main_window)``.
- `add_sim(self, fn) -> None` — ``fn(world)`` adds this add-on's simulated instruments (``"sim:install"`` string is fine).
- `resolve(self, spec)`
- static `serial_opener(cls, baudrate: int = 115200, timeout: float = 1.0, **kw) -> Callable` — Opener for drivers whose constructor takes ``(port, ser=...)``.

## `labtools.addonkit.installer`

Requirement checks and pip installs for add-ons.

```python
from labtools.addonkit import installer
```

### `is_satisfied(req: str) -> bool`

True when the distribution is installed (and the version matches, when packaging is available).

### `missing(reqs: List[str]) -> List[str]`

### `pip_command(reqs: List[str]) -> List[str]`

### `pip_install(reqs: List[str], log: Optional[Callable[[str], None]] = None, timeout: float = 900) -> Tuple[bool, str]`

Install with the same Python that runs labtools. Returns (ok, combined output).

## `labtools.addonkit.loader`

Find add-on folders, check/install their requirements, import them and call ``register(api)``.

```python
from labtools.addonkit import loader
```

**Constants:** `NAMESPACE`

### `addon_dirs(settings=None) -> List[Path]`

### `create_from_template(dest_dir: Path, addon_id: str, name: str, cls_name: str = '', role: str = '', kind: str = '') -> Path`

Copy the template add-on to ``dest_dir/addon_id`` with names filled in.

### `default_user_dir() -> Path`

### `ensure_loaded(settings=None, **kw) -> None`

Load the enabled add-ons once per process (scripts get this through discovery). Without ``settings`` the user's settings file decides which add-ons are on, as in the GUI.

### `last_scan() -> Dict[str, AddonInfo]`

### `load(addon_id: str, settings=None, auto_install: bool = True, log=<built-in function print>)`

Load one add-on (and what it depends on) even if it is unchecked; return its package.

### `load_enabled(settings=None, auto_install: Optional[bool] = None, installer=None, log=None, include_all: bool = False, only: Optional[Iterable[str]] = None) -> Dict[str, AddonInfo]`

Load every enabled add-on (dependencies first). ``include_all`` ignores the checkboxes.

### `load_one(info: AddonInfo, settings=None, auto_install: bool = True, installer=None, log: Optional[Callable[[str], None]] = None) -> AddonInfo`

### `reset() -> None`

Forget every loaded add-on (tests, or before a reload).

### `scan(settings=None) -> Dict[str, AddonInfo]`

Read every manifest (no add-on code is imported). Returns {id: AddonInfo} in display order.

### `user_dirs(settings=None) -> List[Path]`

## `labtools.addonkit.manifest`

Add-on manifests (``addon.toml``) — read without importing any add-on code.

```python
from labtools.addonkit import manifest
```

**Constants:** `MANIFEST`

### class `AddonInfo(id: str, name: str, path: Path, version: str = '0.0.0', type: str = tool, category: str = Instruments, description: str = '', author: str = '', requires: List[str] = <factory>, depends: List[str] = <factory>, optional: List[str] = <factory>, labtools: str = '', entry: str = register, default_enabled: bool = True, builtin: bool = False, enabled: bool = False, state: str = not loaded, error: str = '', missing: List[str] = <factory>, overrides_builtin: bool = False) -> None`

Everything the manager shows about one add-on folder.

- `module_name` *(property)*
- `label` *(property)*

### `load_toml(path: Path) -> Dict[str, Any]`

### `read_manifest(folder: Path, builtin: bool = False) -> Optional[AddonInfo]`

## `labtools.addonkit.registry`

What the loaded add-ons contribute. The shell (discovery, GUI, simulator) reads only this.

```python
from labtools.addonkit import registry
```

### class `ChainSpec(key: str, caption: str, role: str, update: Callable[[Dict[str, Any], Any], Optional[Tuple[str, str]]], order: int = 100, addon: str = '') -> None`


### class `DriverSpec(kind: str, cls: Any, label: str, addon: str = '', package: str = '') -> None`

- `get(self)`

### class `RefSpec(role: str, input: str, mode: str = switch, status: Optional[Callable[[Dict[str, Any]], Optional[bool]]] = None, option: Optional[str] = None, detail: Optional[Callable[[Dict[str, Any]], str]] = None, note: str = '', addon: str = '') -> None`

How one instrument uses the shared 10 MHz (GPS) reference — shown in the Overview list.


### class `Registry(addons: Dict[str, Any] = <factory>, roles: Dict[str, RoleSpec] = <factory>, drivers: Dict[str, DriverSpec] = <factory>, serial_probes: List[SerialProbe] = <factory>, visa_classifiers: List[Tuple[Callable[[str], Optional[str]], str]] = <factory>, visa_probes: List[VisaSilentProbe] = <factory>, scanners: List[Scanner] = <factory>, openers: Dict[str, Callable[[Any], Any]] = <factory>, on_connect: Dict[str, List[Callable[[Any, Any], None]]] = <factory>, pages: List[UISpec] = <factory>, windows: List[UISpec] = <factory>, overview: List[UISpec] = <factory>, chain: List[ChainSpec] = <factory>, safe_standby: List[Tuple[str, str]] = <factory>, summaries: Dict[str, Callable[[Dict[str, Any]], str]] = <factory>, sim_hooks: List[Tuple[Callable[[Any], None], str]] = <factory>, menu_actions: List[Tuple[str, str, Callable[[Any], None], str]] = <factory>, references: List[RefSpec] = <factory>) -> None`

- `clear(self)`
- `roles_for_kind(self, kind: str) -> List[str]`
- `roles_with(self, capability: str) -> List[str]`
- `driver(self, kind: str)`
- `role_label(self, role: str) -> str`

### class `RoleSpec(role: str, label: str, kinds: List[str], addon: str = '', capabilities: Tuple[str, ...] = (), poll_s: Any = 1.0, bench_row: bool = False, order: int = 100) -> None`

- `poll_interval(self, settings) -> float`

### class `Scanner(name: str, label: str, scan: Callable[[Any], List[Any]], addon: str = '') -> None`


### class `SerialProbe(name: str, match: Callable[[Any], bool], probe: Callable[[Any, Any], Any], exclusive: bool = False, priority: int = 50, addon: str = '') -> None`


### class `UISpec(key: str, label: str, cls: Any, role: Optional[str] = None, section: str = '', order: int = 100, addon: str = '', package: str = '') -> None`

- `get(self)`

### class `VisaSilentProbe(name: str, probe: Callable[..., Any], priority: int = 50, addon: str = '') -> None`


### `resolve(spec, package: str)`

'module:Name' relative to an add-on package -> object (or pass objects through).

## `labtools.cli`

Lab Tools Management (Lab Tools) — command-line tool.

```python
from labtools import cli
```

**Constants:** `COMMANDS`, `EXIT_ERROR`, `EXIT_FAILED`, `EXIT_OK`

### class `Ctx(args)`

- `out(self, obj, text: Optional[str] = None)`
- `found_for(self, role: str)` — The saved instrument for ``role`` (no scan); in --sim mode, or if nothing is saved, a scan.
- `open(self, role: str)`
- `close(self)`

### `build_parser(extra=None) -> argparse.ArgumentParser`

### `cmd_addons(ctx, a)`

### `cmd_do(ctx, a)`

### `cmd_get(ctx, a)`

### `cmd_info(ctx, a)`

### `cmd_options(ctx, a)`

### `cmd_poll(ctx, a)`

### `cmd_roles(ctx, a)`

### `cmd_scan(ctx, a)`

### `cmd_set(ctx, a)`

### `main(argv=None) -> int`

### `run(argv=None, extra_parsers=None, extra_commands=None) -> int`

## `labtools.core.base`

Common base for every instrument driver.

```python
from labtools.core import base
```

### class `Device() -> None`

Base class. Subclasses set ``KIND`` and implement the hooks below.

- `close(self) -> None`
- `safe_state(self) -> None` — Put the instrument in a state that is safe to walk away from.
- `identify(self) -> Identity`
- `snapshot(self) -> Dict[str, Any]`
- `poll(self) -> Dict[str, Any]` — Fast status read used by the GUI at ~1 Hz. Defaults to snapshot().
- `restore(self, snap: Dict[str, Any], keys: Optional[Iterable[str]] = None) -> Dict[str, str]` — Write back restorable settings from a snapshot.
- `diff(self, saved: Dict[str, Any], keys: Optional[Iterable[str]] = None, rel_tol: float = 1e-09) -> Dict[str, tuple]` — Compare live settings against a saved snapshot -> {key: (live, saved)}.
- class `find(cls, serial: Optional[str] = None, **kw)` — Locate this instrument (by USB ID / *IDN? / serial) and open it.

### class `DeviceError(…)`

Instrument did not respond, rejected a command, or returned garbage.

### class `Identity(kind: str, model: str = '', serial: str = '', firmware: str = '', raw: str = '', extra: Dict[str, Any] = <factory>) -> None`

- `as_dict(self) -> Dict[str, Any]`
- `key` *(property)* — Stable key used to match a physical unit to a role.

### class `SafetyError(…)`

A request was refused because it would violate a hard safety rule.

## `labtools.core.claims`

Cross-app instrument claims: an instrument connected in one app can't be connected in another.

```python
from labtools.core import claims
```

**Constants:** `APP`

### class `InUse(address: str, app: str)`


### `claim(address: str) -> Optional[str]`

Claim the instrument for this app. Returns None on success, or the name of the app holding it.

### `folder() -> Path`

### `holder(address: str) -> Optional[str]`

Name of another running app that holds this instrument, else None.

### `key(address: str) -> str`

One key per physical instrument: USB VISA resources by vendor/product/serial (the '::0::' interface number and suffix are dropped), everything else by its normalised address.

### `release(address: str) -> None`

### `release_all() -> None`

## `labtools.core.options`

Declarative instrument options.

```python
from labtools.core import options
```

### class `Opt(key: str, label: str, group: str = General, kind: str = number, get: Getter = None, set: Setter = None, choices: Sequence = (), unit: str = '', lo: Optional[float] = None, hi: Optional[float] = None, tip: str = '', bools: Tuple[str, str] = (ON, OFF), parse: Optional[Callable[[str], Any]] = None, scale: float = 1.0, indexed: bool = False) -> None`

- `readonly` *(property)*
- `pairs(self) -> List[Tuple[str, Any]]`
- `convert(self, raw: Any) -> Any` — Instrument reply → Python value of this option's kind.
- `encode(self, value: Any) -> str` — Python value → text substituted for ``{v}`` in a SCPI ``set`` string.

### class `OptionsMixin()`

Mixed into :class:`labtools.core.base.Device`. Override ``options()`` for dynamic tables.

- `options(self) -> List[Opt]`
- `option(self, key: str) -> Opt`
- `option_query(self, cmd: str) -> Optional[str]`
- `option_write(self, cmd: str) -> None`
- `read_option(self, key: str) -> Any`
- `write_option(self, key: str, value: Any = None, readback: bool = True) -> Any`
- `read_options(self, keys: Optional[Iterable[str]] = None, group: Optional[str] = None) -> Dict[str, Any]`

### `match_choice(raw: Any, values: Iterable[Any]) -> Any`

Map an instrument reply onto one of ``values`` (exact, numeric, or SCPI short/long form).

## `labtools.core.serialio`

Serial helpers: an ASCII line transport and a port lister.

```python
from labtools.core import serialio
```

### class `PortInfo(device: str, description: str = '', hwid: str = '', vid: Optional[int] = None, pid: Optional[int] = None, serial_number: str = '', manufacturer: str = '') -> None`

- `is_bluetooth` *(property)*
- `usb_family` *(property)* — Rough chip family from the USB vendor ID.

### class `SerialLine(port: Optional[str] = None, baudrate: int = 115200, timeout: float = 1.0, eol: str = '\r', quiet: float = 0.05, ser=None)`

Thread-safe ASCII command/response transport.

- `timeout` *(property)*
- `write(self, cmd: str) -> None`
- `read(self, timeout: Optional[float] = None) -> str` — Wait for the reply to begin, then drain until the line goes quiet.
- `query(self, cmd: str, timeout: Optional[float] = None) -> str`
- `close(self) -> None`
- `is_open` *(property)*

### `list_serial_ports() -> List[PortInfo]`

## `labtools.core.units`

Small unit helpers shared by drivers and the GUI.

```python
from labtools.core import units
```

**Constants:** `C_LIGHT`

### `ceil_125(val: float) -> float`

Smallest 1-2-5 value ≥ val.

### `dbm_to_w(dbm: float) -> float`

### `eng(value: float, unit: str = '', digits: int = 4) -> str`

Engineering notation in powers of three: eng(2.5e7,'Hz') -> '25 MHz'.

### `first_125_below(val: float) -> float`

Largest 1-2-5 step strictly below val.

### `nm_to_thz(nm: float) -> float`

### `seq_125(lo: float, hi: float)`

Every 1-2-5 value from lo to hi inclusive (scope V/div and s/div steps).

### `snap_125(val: float) -> float`

Nearest value on the 1-2-5 sequence.

### `snap_to_grid(value: float, step: float, origin: float = 0.0) -> float`

Nearest multiple of ``step`` (rounding up or down, whichever is closer).

### `thz_to_nm(thz: float) -> float`

### `w_to_dbm(w: float) -> float`

## `labtools.core.visaio`

VISA helpers: a shared resource manager and a thread-safe instrument wrapper.

```python
from labtools.core import visaio
```

### class `VisaInstrument(resource: Optional[str] = None, inst=None, timeout_ms: int = 5000, read_termination: Optional[str] = '\n', write_termination: str = '\n')`

Thin wrapper adding a lock, safe queries and timeout scoping.

- `write(self, cmd: str) -> None`
- `read(self) -> str`
- `query(self, cmd: str, timeout_ms: Optional[int] = None) -> str`
- `try_query(self, cmd: str, timeout_ms: Optional[int] = None) -> Optional[str]` — Query that returns None on timeout instead of raising.
- `query_float(self, cmd: str, timeout_ms: Optional[int] = None) -> Optional[float]`
- `read_raw(self) -> bytes`
- `query_binary_values(self, cmd: str, **kw)`
- `read_stb(self) -> int`
- `clear(self) -> None`
- `set_timeout(self, ms: int) -> None`
- `close(self) -> None`
- `sleep(self, s: float) -> None`

### `resource_manager(backend: Optional[str] = None)`

One ResourceManager per process (opening several confuses NI-VISA).

### `set_resource_manager(rm) -> None`

Inject a resource manager (used by the simulator).

## `labtools.datafile`

Data files with the bench state in a header.

```python
from labtools import datafile
```

### class `CSVLog(path: str, kind: str = log, meta: Optional[Dict[str, Any]] = None)`

Append-mode CSV (REC logs, scans): header written once when the file is created.

- `write(self, row: Dict[str, Any]) -> None`
- `close(self) -> None`

### `base_metadata(kind: str = '') -> Dict[str, Any]`

### `bench_metadata(bench) -> Dict[str, Any]`

Metadata for scripts: every open device's snapshot (read-only) under ``instruments``.

### `current_metadata(kind: str = '', extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]`

### `header_lines(meta: Dict[str, Any]) -> List[str]`

``# key: value`` lines; nested values are JSON on one line.

### `read_header(path: str) -> Dict[str, Any]`

The ``# key: value`` header of a labtools CSV back as a dict.

### `set_provider(fn: Optional[Callable[[], Dict[str, Any]]]) -> None`

Register a function returning the current bench state (the GUI does this).

### `write_csv(path: str, header: Sequence[str], columns: Optional[Sequence[Iterable]] = None, rows: Optional[Iterable[Sequence]] = None, kind: str = '', meta: Optional[Dict[str, Any]] = None, fmt: str = '{:.10g}') -> str`

Write a CSV with the metadata header. Give ``columns`` (one iterable per column) or ``rows``.

## `labtools.discovery`

Find every instrument, identify it, and match it to its role by serial number.

```python
from labtools import discovery
```

### class `Bench(devices: Dict[str, Any], scan: ScanResult, errors: Dict[str, str])`

Connected devices by role. ``bench.opl1``, ``bench.laser`` …

- `close(self) -> None` — Safe state + close for every device.

### class `Found(kind: str, address: str, bus: str, model: str = '', serial: str = '', firmware: str = '', how: str = '', raw: str = '', extra: Dict[str, Any] = <factory>, role: str = '', status: str = new, previous_address: str = '') -> None`

- `label` *(property)*
- `as_dict(self) -> Dict[str, Any]`

### class `Hooks()`

Indirection points so the simulator (or tests) can stand in for hardware.

- `reset(self)`
- `get(self, name: str, default=None)`
- `set(self, name: str, value) -> None`

### class `ScanOptions(skip_bluetooth: bool = True, serial: bool = True, visa: bool = True, serial_timeout: float = 0.5, visa_timeout_ms: int = 300, probe_exclusive_ports: bool = False, exclude: tuple = (), scanners: Dict[str, bool] = <factory>) -> None`


### class `ScanResult(found: List[Found] = <factory>, skipped: List[Found] = <factory>, unknown: List[Found] = <factory>, duration_s: float = 0.0, assignments: Dict[str, Found] = <factory>, missing: Dict[str, Dict[str, Any]] = <factory>) -> None`

- `by_kind(self, kind: str) -> List[Found]`

### `assign_roles(result: ScanResult, saved_roles: Optional[Dict[str, Dict[str, Any]]] = None) -> ScanResult`

Match found devices to roles: by (kind, serial) first, then by kind.

### `classify_idn(idn: str) -> Optional[str]`

### `connect_all(settings=None, opts: Optional[ScanOptions] = None, roles=None, remember: bool = True, progress=None) -> Bench`

Scan, match roles (by serial, from the settings file), open everything.

### `idn_query(port: str, eol: str, timeout: float, baudrate: int = 115200, quiet: float = 0.05) -> str`

``*IDN?`` on a serial port with the given line ending ('' on no reply).

### `open_found(f: Found) -> Any`

Open a found instrument with its add-on's opener (VISA instruments need none). Claims it first: if another app has it connected, raises ``claims.InUse`` without touching it.

### `open_one(kind: str, serial: Optional[str] = None, opts: Optional[ScanOptions] = None)`

Scan and open the first instrument of ``kind`` (optionally with ``serial``).

### `probe_visa_resource(rm, res: str, opts: ScanOptions) -> Found`

### `remember_roles(result: ScanResult, settings) -> None`

### `reopen(f: Found) -> Any`

Open ``f`` again after it dropped off the bus (auto-reconnect).

### `scan_all(opts: Optional[ScanOptions] = None, progress: Optional[Callable[[str], None]] = None, already_open: Optional[List[Found]] = None) -> ScanResult`

``already_open``: Found records of devices this session has open; they are listed without being probed again (an open COM port cannot be re-opened).

### `scan_serial(opts: ScanOptions) -> Tuple[List[Found], List[Found], List[Found]]`

### `scan_visa(opts: ScanOptions) -> Tuple[List[Found], List[Found]]`

### `split_idn(idn: str) -> List[str]`

### `with_serial(port: str, baudrate: int, timeout: float, fn)`

Open ``port`` through the hook, run ``fn(ser)``, always close. Exceptions -> None.

## `labtools.dsp`

Signal metrics shared by the beat check, auto-tune and frequency monitor.

```python
from labtools import dsp
```

**Constants:** `FFT_UNITS`, `FFT_WINDOWS`

### `amplitude_spectrum(v: np.ndarray, dt: float, window: str = hann, unit: str = dBV, impedance: float = 50.0)`

Single-sided amplitude spectrum of a real record.

### `carrier_to_pedestal_db(f: np.ndarray, p_dbm: np.ndarray, f0: float, exclude_hz: float, pedestal_hz: float) -> float`

Carrier minus median pedestal level within ±pedestal_hz (higher is better).

### `integrated_phase_rms(v: np.ndarray, dt: float, f0: Optional[float] = None, band: Tuple[float, float] = (10.0, 1000000.0)) -> float`

RMS residual phase (rad) integrated over ``band`` (lower is better).

### `overlapping_adev(y_frac: Sequence[float], tau0: float, ms: Iterable[int] = (1, 2, 4, 8, 16))`

Overlapping Allan deviation of fractional-frequency samples.

### `peak_frequency_fft(v: np.ndarray, dt: float, fmin: float = 0.0, fmax: Optional[float] = None) -> float`

Dominant frequency: Hann window + parabolic interpolation (from the notebook).

### `quicklook(v: np.ndarray, dt: float, expected_hz: float, search_hz: float = 1000000.0)`

Sub-bin frequency estimate. Returns (f_hz, sigma_f_hz, snr_db).

### `residual_phase(v: np.ndarray, dt: float, f0: Optional[float] = None, lp_hz: Optional[float] = None) -> np.ndarray`

Demodulate at f0 and return the detrended, unwrapped phase (rad).

### `servo_bump_db(f: np.ndarray, p_dbm: np.ndarray, f0: float, inner_hz: float = 10000.0, outer_hz: float = 1000000.0) -> float`

Highest point in the servo-bump annulus relative to the carrier (lower is better).

## `labtools.gui.addon_manager`

Settings → Add-ons: scan the add-on folders, tick what this bench uses, install requirements.

```python
from labtools.gui import addon_manager
```

**Constants:** `STATE_TEXT`

### class `AddonManagerDialog(parent, settings)`

- `add_folder(self)`
- `remove_folder(self)`
- `open_folder(self)`
- `rescan(self)`
- `hub_note(self, text)`
- `apply_restart(self)`
- `close_dialog(self)`
- `install_selected(self)`
- `new_from_template(self)`
- `open_selected(self)`
- `open_guide(self)`

### class `InstallDialog(parent, reqs, title: str)`

Runs ``pip install`` with the same Python as labtools and shows its output live.


### `gui_installer(parent=None)`

Installer callback for the loader: show pip's progress, return True when it succeeded.

## `labtools.gui.app`

Entry point: ``python -m labtools.gui [--sim] [--settings PATH] [--no-scan]``.

```python
from labtools.gui import app
```

### `install_wheel_guard(app)`

Number fields and dropdowns never change with the mouse wheel; the wheel scrolls the page instead.

### `main(argv=None) -> int`

## `labtools.gui.cards`

Reusable Overview building blocks for add-ons.

```python
from labtools.gui import cards
```

### class `OverviewPanel(hub, settings, main=None, title: str = '', right=None)`

Base for anything placed on the Overview page by an add-on.

- `on_poll(self, role: str, d: Dict[str, Any]) -> None`
- `on_devices_changed(self) -> None`

### class `RoleCard(hub, settings, main=None)`

- `transform(self, d: Dict[str, Any]) -> Tuple[Dict[str, Any], str, str]`
- `on_devices_changed(self)`
- `on_poll(self, role, d)`

## `labtools.gui.connections`

Startup dialog: scan, show what was found, assign roles (by serial), connect.

```python
from labtools.gui import connections
```

**Constants:** `STATUS`

### class `ConnectionsDialog(parent, settings, simulated: bool = False, already_open=None, identify_hook=None, failed=None, connected=None)`

- `options(self) -> ScanOptions`
- `rescan(self)`
- `chosen(self)` — role -> Found from the combo boxes (scanned, saved, already connected, or a port picked by hand).
- `disconnect_one(self, role)`
- `reconnect_one(self, role)`
- `connect_one(self, role)`
- `swap_opls(self)`
- `identify(self, role)`
- `offline(self)`

## `labtools.gui.log_window`

Logs window: everything the app logs, for troubleshooting.

```python
from labtools.gui import log_window
```

**Constants:** `COLORS`, `LEVELS`

### class `LogBuffer(maxlen: int = 20000)`

Process-wide log store (thread-safe enough: deque appends are atomic; Qt signal is queued).

- `open_file(self, folder: str)`
- `add(self, level: str, source: str, text: str)`

### class `LogWindow(settings=None)`

- `refill(self)`
- `copy(self)`
- `save(self)`

### `attach_hub(hub)`

Event log and device states from the GUI hub.

### `install(log_folder: str = '')`

Start capturing (call once, early).

## `labtools.gui.main_window`

Main window shell: lock-chain bar, navigation, pages, status bar, instrument windows.

```python
from labtools.gui import main_window
```

### class `ChainPill(caption: str)`

- `set(self, text: str, state: str)`

### class `MainWindow(settings, simulated: bool = False)`

- `page_specs` *(property)*
- `window_specs` *(property)*
- `show_page(self, key)`
- `open_window(self, key)`
- `startup(self)` — Lab Tools never connects by itself: instruments connect only when you press Connect (in an instrument window or in Devices…). An instrument another app has connected can't be connected here.
- `connect_saved(self, role)` — Connect the instrument saved for ``role`` (a window's Connect button). Not saved → Devices…
- `open_finder(self, failed=None)` — Device finder. It does not scan by itself: it shows the saved assignments and the free ports for each role; press Rescan to probe.
- `connect_found(self, chosen, scan, remember=True, opened=None, only=False, on_done=None, after=None)` — Connect ``chosen`` roles. Opening instruments (and their on-connect hooks) runs in a background thread, so a slow or hung port never freezes the window. ``only=True`` leaves other roles alone.
- `connect_role(self, role, f, on_done=None, after=None)` — Connect one role now (the device finder's per-device Connect button). ``after``: an Event to wait for first (the previous connection closing), waited for in the background.
- `disconnect_role(self, role)` — Close one role without touching the instrument; returns an Event set when it's closed.
- `assign_unit(self, role, kind, serial)` — Point ``role`` at the unit with ``serial`` (OPL / laser dropdowns).
- `open_logs(self)`
- `switch_to_sim(self)`
- `metadata(self)` — Bench state written into the header of every data file (labtools.datafile).
- `after_lock_sequence(self)` — Pages re-read their instruments after a sequence changed them.
- `toggle_rec(self, on)`
- `safe_standby(self)`
- `open_data_folder(self)`
- `change_data_folder(self)`
- `open_addons(self)`
- `open_addon_folder(self)`
- `open_guide(self)`
- `restart(self)` — Close (instruments left exactly as they are) and start again.
- `closeEvent(self, e)` — Close and leave every instrument exactly as it is (outputs, locks, servos). The next start reconnects to the saved devices without changing them.

### `saved_found(role: str, s: dict)`

A discovery.Found rebuilt from a saved role entry (no scan).

## `labtools.gui.options_panel`

Setup tab built from a driver's ``OPTIONS`` table (see labtools.core.options).

```python
from labtools.gui import options_panel
```

### class `OptionsPanel(hub, role: str, columns: int = 2, intro: str = '', groups: Optional[List[str]] = None, exclude_groups: Optional[List[str]] = None, keys: Optional[List[str]] = None)`

- `refresh(self)`
- `showEvent(self, e)` — Options are read the first time the tab is actually shown, not when the window opens (some instruments flag an error for every setting they don't support).
- `write(self, key: str, value: Any)`
- `read_one(self, key: str)`
- `read_all(self)`

## `labtools.gui.page_base`

Base class for main-window pages.

```python
from labtools.gui import page_base
```

### class `Page(hub, settings, main=None)`

A scrollable page bound to one or more roles. Subclasses build ``self.content``.

- `header(self, title: str, sub: str = '', pills=(), buttons=())`
- `on_poll(self, role: str, data: dict)`
- `on_devices_changed(self)`
- `call(self, fn, on_done=None, log=None, role=None)`
- `connected` *(property)*
- `save_snapshot_csv(self, role: Optional[str] = None)`
- `remember_state(self, role: Optional[str] = None)` — Read the device snapshot and store it as 'last session' in the settings file.
- `restore_last_session(self, role: Optional[str] = None)`

## `labtools.gui.pages.overview`

Overview: panels contributed by the add-ons, the bench-instrument table and the event log.

```python
from labtools.gui.pages import overview
```

### class `OverviewPage(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, role, d)`

## `labtools.gui.plots`

Plot widget used everywhere in the GUI.

```python
from labtools.gui import plots
```

### class `BenchPlot(height: int = 170, ylabel: str = '', xlabel: str = '', title: str = '')`

- `set_labels(self, ylabel: str = '', xlabel: str = '') -> None`
- `wheelEvent(self, ev)`
- `save_png(self, path: Optional[str] = None) -> Optional[str]`
- `save_csv(self, path: Optional[str] = None) -> Optional[str]`

### class `BenchViewBox(parent=None, border=None, lockAspect=False, enableMouse=True, invertY=False, enableMenu=True, name=None, invertX=False, defaultPadding=0.02)`

Wheel and drag only act with Ctrl held; double-click re-enables auto-range.

- `wheelEvent(self, ev, axis=None)`
- `mouseDragEvent(self, ev, axis=None)`
- `mouseDoubleClickEvent(self, ev)`
- `raiseContextMenu(self, ev)`

## `labtools.gui.reference_panel`

Overview panel: which instruments use the 10 MHz (GPS) reference, and whether it is on.

```python
from labtools.gui import reference_panel
```

**Constants:** `MODE_TEXT`

### class `ReferencePanel(hub, settings, main=None)`

- `rebuild(self)`
- `saved(self, role)` — The reference you chose for this role (True / False), or None if you never set it here.
- `apply_saved(self, role, opt)` — On connect: select the chosen reference the way unticking and re-ticking does (internal, then external), because some instruments report external after power-up but only lock once it is re-selected.
- `set_ref(self, role, opt, on)`
- `on_poll(self, role, d)`

### `reference_state(hub) -> Dict[str, Any]`

{role: {input, mode, in_use}} for every declared reference user (used in data-file headers).

## `labtools.gui.theme`

Dark instrument theme (matches the mockups).

```python
from labtools.gui import theme
```

**Constants:** `BAD`, `BAD_BG`, `BG`, `BLUE`, `BLUE_BTN`, `CHROME`, `DIM`, `FONT_MONO`, `FONT_SANS`, `IDLE`, `IDLE_BG`, `INPUT`, `LINE`, `LINE2`, `MUTED`, `OK`, `OK_BG`, `PANEL`, `PILL`, `PLOT1`, `PLOT2`, `PLOT3`, `TEXT`, `WARN`, `WARN_BG`

## `labtools.gui.widgets`

Small reusable widgets + helpers that persist field values to the settings file.

```python
from labtools.gui import widgets
```

**Constants:** `CONFIRM`

### class `DiffDialog(parent, title: str, intro: str, rows: List[Tuple], ok_text: str = Write checked)`

Rows (key, live, saved [, note]) with a checkbox each. ``selected()`` → keys.

- `selected(self) -> List[str]`

### class `EngEdit(value: float = 0.0, unit: str = '')`

Number field + unit dropdown (e.g. 1 | mHz). value() / setValue() are in base units (Hz, s, V …). Typing an SI suffix in the number ("1.5m", "2e-6") still works and moves the dropdown to match. Signals: editingFinished (number entered or unit picked), valueChanged(float), textEdited(str).

- `value(self) -> float`
- `setValue(self, v: float)`
- `hasFocus(self) -> bool`
- `setToolTip(self, tip: str)`
- `text(self) -> str`

### class `History(maxlen: int = 3600)`

Rolling time series for trend plots.

- `add(self, **vals)`
- `series(self, key: str)`

### class `LogView(max_lines: int = 2000)`

- `add(self, tag: str, msg: str)`

### class `NumEdit(value: float = 0.0, unit: str = '')`

Plain number field (dB, ratios, counts …) with a fixed unit label; up to 7 significant digits.

### class `Panel(title: str = '', right: Optional[QWidget] = None)`

Rounded card with a title row; add widgets to ``.body``.

- `add(self, w, stretch: int = 0)` — Add a widget or layout. stretch > 0 lets it take the panel's spare height (e.g. a plot that should fill the window) instead of the spacer that normally keeps content at the top.
- `set_title(self, text: str)`
- `add_right(self, w: QWidget)`

### class `Pill(text: str = '', state: str = idle)`

- `set(self, text: str, state: str = idle)`

### class `Readout(caption: str, value: str = '—', big: bool = False, unit: str = '')`

Caption over a monospaced value.

- `set_si(self, value: Any, unit: Optional[str] = None, digits: int = 6, color: Optional[str] = None)` — Value in SI notation with a prefix (12.5 MHz, 340 µW, 2.1 ns).
- `set(self, value: Any, fmt: str = '{}', color: Optional[str] = None)` — ``fmt`` is a format string, or ``"si:<unit>[:<scale>[:<digits>]]"`` for SI notation (value × scale shown with a prefix, e.g. "si:Hz:1e6" for a value given in MHz).

### class `Seg(options: Sequence[str], current: int = 0)`

Segmented button group. ``changed`` emits the selected index.

- `index(self) -> int`
- `set_index(self, i: int, emit: bool = False)`

### class `StepRow(num: int, title: str)`

- `set(self, status: str, detail: str = '')`

### `bind(settings, key: str, w: QWidget, default: Any = None) -> QWidget`

Load the saved value into ``w`` and save every change (autosaved settings file).

### `button(text: str, kind: str = '', slot: Optional[Callable] = None, tip: str = '') -> QPushButton`

### `combo(items: Iterable, current: Any = None) -> QComboBox`

### `confirm(parent, title: str, text: str, ok_text: str = Continue, danger: bool = False) -> bool`

Yes/no question. Returns True straight away when confirmations are switched off.

### `confirm_checks(parent, title: str, text: str, checks: Sequence[str], ok_text: str = Turn on) -> bool`

Confirmation that needs every checkbox ticked. Skipped when confirmations are off.

### `dspin(value: float = 0.0, lo: float = -1000000000000.0, hi: float = 1000000000000.0, decimals: int = 4, step: float = 0.1, suffix: str = '') -> QDoubleSpinBox`

### `field(caption: str, widget: QWidget) -> QWidget`

### `fmt_num(v, f: str = '{:.4f}') -> str`

### `grid(items: Sequence[QWidget], cols: int = 3, spacing: int = 10) -> QGridLayout`

### `hbox(*items, stretch_end: bool = False, spacing: int = 8) -> QHBoxLayout`

### `ispin(value: int = 0, lo: int = 0, hi: int = 1000000000, suffix: str = '') -> QSpinBox`

### `label(text: str = '', kind: str = lbl, wrap: bool = False) -> QLabel`

### `mark_changed(w: QWidget, changed: bool) -> None`

### `notice(parent, title: str, text: str) -> None`

Information the user asked for (always shown).

### `pen(color: str, width: float = 1.5, dash: bool = False)`

### `plot(height: int = 170, ylabel: str = '', xlabel: str = '', title: str = '')`

Bench plot: auto-range, Ctrl+wheel zoom, SI-prefixed axes for SI units, right-click export.

### `scroll(widget: QWidget) -> QScrollArea`

### `set_combo_data(c: QComboBox, value: Any) -> None`

### `set_row(t: QTableWidget, r: int, values: Sequence[Any], colors: Optional[Dict[int, str]] = None)`

### `table(headers: Sequence[str], rows: int = 0, stretch_last: bool = True) -> QTableWidget`

### `vbox(*items, spacing: int = 10, margins=(0, 0, 0, 0)) -> QVBoxLayout`

## `labtools.gui.windows.base`

Base for separate instrument windows (scopes, analyzers, generators, meter, SuperK).

```python
from labtools.gui.windows import base
```

### class `InstrumentWindow(hub, settings, main=None)`

- `make_toolbar(self, items=())` — Top bar: buttons (text, kind, slot) or widgets, then a connection pill + address.
- `make_body(self, margins=(16, 14, 16, 16))`
- `add_tabs(self, main, setup_intro: str = '', extra=())` — Main controls in a "Control" tab and every driver option in a "Setup" tab.
- `connected` *(property)*
- `data_path(self, stem: str, ext: str = csv) -> str`
- `save_columns(self, stem: str, header, columns, ask: bool = True, meta=None)` — CSV with the bench-state header (see labtools.datafile).
- `on_poll(self, d)`
- `on_devices_changed(self)`
- `call(self, fn, on_done=None, log=None)`
- `closeEvent(self, e)`
- `showEvent(self, e)`

## `labtools.gui.worker`

One worker thread per device: a job queue plus a ~1 Hz poll.

```python
from labtools.gui import worker
```

### class `DeviceWorker(role: str, device: Any, poll_s: float = 1.0, reopen: Optional[Callable[[], Any]] = None, on_reopen: Optional[Callable[[Any], None]] = None)`

- `call(self, fn: Callable[[Any], Any], on_done: Optional[Callable[[Any], None]] = None, on_error: Optional[Callable[[Exception], None]] = None) -> None`
- `stop(self, safe: bool = True, timeout: float = 5.0, wait: bool = True) -> threading.Event` — Close the device in its own thread. Pending jobs are dropped first, so a backlog (or one slow call) doesn't hold up closing. ``wait=False`` returns at once with an Event set when it's closed.

### class `Hub(settings)`

All workers, the event log and the poll logger.

- `attach(self, role: str, device: Any, found=None, poll_s: float = 1.0, reopen=None, on_reopen=None) -> DeviceWorker`
- `detach(self, role: str, safe: bool = True, wait: bool = True)` — Stop the role's worker. With ``wait=False`` the window never blocks: the returned Event is set once the instrument is closed.
- `close_all(self, safe: bool = True, timeout: float = 2.0)` — Close every instrument in parallel and wait at most ``timeout`` seconds in total (worker threads are daemons, so one stuck on a slow port can't stop the app from exiting).
- `has(self, role: str) -> bool`
- `device(self, role: str)`
- `call(self, role: str, fn, on_done=None, on_error=None, log: Optional[str] = None)`
- `last(self, role: str) -> Dict[str, Any]`
- `emit_log(self, tag: str, msg: str)`
- `start_logging(self, folder: str)`
- `stop_logging(self)`

## `labtools.settings`

Auto-saved settings file.

```python
from labtools import settings
```

**Constants:** `APP_NAME`, `SCHEMA_VERSION`

### class `Settings(path: Optional[os.PathLike] = None, autosave_delay: float = 1.0, autosave: bool = True)`

Dotted-key settings store with debounced atomic autosave.

- `load(self) -> None`
- `save(self) -> Path` — Write now (atomic). Returns the path written.
- `flush(self) -> None` — Save if anything changed since the last write.
- `get(self, key: str, default: Any = None) -> Any`
- `set(self, key: str, value: Any) -> None`
- `update(self, key: str, values: Dict[str, Any]) -> None`
- `delete(self, key: str) -> None`
- `on_change(self, cb: Callable[[str, Any], None]) -> None`
- `role(self, role: str) -> Dict[str, Any]`
- `set_role(self, role: str, kind: str, serial: str, model: str = '', address: str = '') -> None`
- `save_device_state(self, role: str, snapshot: Dict[str, Any]) -> None`
- `device_state(self, role: str) -> Dict[str, Any]`

### `default_data_dir() -> Path`

Where recordings, scans and captures go unless the user picks a folder.

### `default_settings_path() -> Path`

## `labtools.sim.base`

Building blocks for simulated instruments (used by every add-on's ``sim.py``).

```python
from labtools.sim import base
```

### class `OptionStore(defaults=None)`

Remembers ``HEADER value`` writes and answers ``HEADER?`` with them.

- static `key(header: str) -> str`
- `get(self, header, default=None)`
- `set(self, header, value)`
- `handle(self, cmd: str)`

### class `SCPIModel()`

Base for VISA models: ``handle(cmd) -> reply | None`` (bytes for binary blocks).

- `handle(self, cmd: str)`
- `binary(self, cmd)`

### class `SilentModel()`

A GPIB address that never answers (exercises the 'unknown' path).

### `null_generator()`

### `num(s: str) -> float`

First number in a command argument ('500MV' -> 500.0, '2.5E-6S' -> 2.5e-06).

## `labtools.sim.fakeio`

Byte-level fake serial port and fake VISA resource manager.

```python
from labtools.sim import fakeio
```

### class `FakeResource(name: str, model)`

- `write(self, cmd: str)`
- `read(self) -> str`
- `query(self, cmd: str) -> str`
- `read_raw(self) -> bytes`
- `read_stb(self) -> int`
- `query_binary_values(self, cmd, datatype=B, is_big_endian=False, container=<class list>, **kw)`
- `clear(self)`
- `close(self)`

### class `FakeResourceManager(models: Dict[str, object])`

- `list_resources(self, query: str = '?*::INSTR')`
- `open_resource(self, name: str, **kw)`
- `close(self)`

### class `FakeSerial(port: str, handler: Callable[[bytes], bytes], terminator: bytes = b'\r', baudrate: int = 115200, timeout: float = 1.0, expected_baud: Optional[int] = None, serial_number: str = '', strip_lf: bool = True)`

Implements the subset of pyserial the drivers use.

- `in_waiting` *(property)*
- `write(self, data: bytes) -> int`
- `read(self, n: int = 1) -> bytes`
- `read_until(self, expected: bytes = b'\n', size: Optional[int] = None) -> bytes`
- `flush(self)`
- `reset_input_buffer(self)`
- `reset_output_buffer(self)`
- `close(self)`

### class `TextDevice()`

Base for ASCII command/response simulators.

- `handle(self, cmd: str) -> Optional[str]`

### `visa_timeout()`

## `labtools.sim.world`

The simulated bench. The shell provides an empty world; each add-on's ``sim.py`` fills it.

```python
from labtools.sim import world
```

### class `World(speed: float = 1.0, cavity_tau_s: float = 3.0)`

- `add_serial(self, info: PortInfo, handler, terminator: bytes = b'\r', expected_baud: int = 115200, strip_lf: bool = True) -> None`
- `add_visa(self, resource: str, model) -> None`
- `add_rf_line(self, fn: Callable[[], List[Tuple[float, float]]]) -> None`
- `on_uninstall(self, fn: Callable[[], None]) -> None`
- `rf_lines(self) -> List[Tuple[float, float]]`
- `beat_offset_hz(self, opl) -> float`
- `beat_phase_rms(self) -> float`
- `pzt_out(self) -> float`
- `ports(self) -> List[PortInfo]`
- `serial_factory(self, port: str, baudrate: int = 115200, timeout: float = 1.0)`

### `get_world() -> Optional[World]`

### `install(speed: float = 1.0, cavity_tau_s: float = 3.0, settings=None) -> World`

Route discovery and drivers to a simulated bench built by the loaded add-ons.

### `uninstall() -> None`

## `labtools_addons.aq6370c`

Yokogawa AQ6370C optical spectrum analyzer over GPIB.

```python
from labtools_addons import aq6370c
```

**Constants:** `SENSITIVITIES`

### `register(api)`

## `labtools_addons.aq6370c.driver`

Yokogawa AQ6370C optical spectrum analyzer (GPIB, SCPI).

```python
from labtools_addons.aq6370c import driver
```

**Constants:** `ANALYSES`, `RESOLUTIONS_NM`, `SENSITIVITIES`

### class `AQ6370C(resource: Optional[str] = None, inst=None, timeout_ms: int = 60000, sweep_timeout_s: float = 1800)`

- `close(self) -> None`
- `w(self, c)`
- `identify(self) -> Identity`
- `reset(self)`
- `configure(self, center_nm=None, span_nm=None, resolution_nm=None, sensitivity=None, points=None, ref_dbm=None, level_scale=None) -> None`
- `set_center_nm(self, nm)`
- `set_span_nm(self, nm)`
- `set_range_nm(self, a, b)`
- `set_resolution_nm(self, nm)`
- `set_sensitivity(self, mode)`
- `set_points(self, n)`
- `settings(self) -> Dict[str, Any]`
- `single_sweep(self, trace: str = TRA) -> bool`
- `repeat_sweep(self, trace=TRA)`
- `abort(self)`
- `fetch_trace(self, trace: str = TRA) -> Tuple[np.ndarray, np.ndarray]`
- `sweep_and_fetch(self, trace=TRA)`
- `peak(self, trace: str = TRA) -> Tuple[float, float]`
- `width_at(self, thresh_db: float = 3.0, trace: str = TRA) -> float`
- `set_level_scale(self, scale: str = log) -> None` — 'log' (dBm) or 'lin' (linear power) on the instrument; traces follow the scale.
- `get_level_scale(self) -> Optional[str]`
- `analyze(self, category: str, timeout_s: float = 60.0) -> Dict[str, Any]` — Run one analysis on the active trace (manual: :CALCulate:CATegory, :CALCulate[:IMMediate], :CALCulate:DATA?). Returns {"label", "fields", "values"} or, per channel, {"rows": [...]}. Wavelengths come back in metres and are converted to nm here.
- `poll(self) -> Dict[str, Any]`
- `snapshot(self) -> Dict[str, Any]`

## `labtools_addons.aq6370c.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

```python
from labtools_addons.aq6370c import sim
```

### class `AQ6370Model()`

- `handle(self, c)`

### `install(world) -> None`

## `labtools_addons.aq6370c.window`

Yokogawa AQ6370C optical spectrum analyzer — separate window.

```python
from labtools_addons.aq6370c import window
```

**Constants:** `SENSITIVITIES`

### class `OSAWindow(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, d)`
- `set_scale(self, i)`
- `read(self)`
- `apply(self)`
- `sweep(self)`
- `repeat(self)`
- `fetch(self)`
- `save(self)`
- `run_analysis(self)`
- `save_analysis(self)`

## `labtools_addons.hp8563e`

HP 8563E spectrum analyzer over GPIB.

```python
from labtools_addons import hp8563e
```

**Constants:** `POINTS`

### `register(api)`

## `labtools_addons.hp8563e.driver`

HP / Agilent 8563E spectrum analyzer (GPIB, HP proprietary commands).

```python
from labtools_addons.hp8563e import driver
```

**Constants:** `POINTS`

### class `HP8563E(resource: Optional[str] = None, inst=None, timeout_ms: int = 30000, sweep_timeout_s: float = 120)`

- `close(self) -> None`
- `w(self, cmd)`
- `qf(self, cmd) -> Optional[float]`
- `identify(self) -> Identity`
- `reset(self)`
- `write_option(self, key, value=None, readback=True)`
- `clear(self)`
- `configure(self, center_hz=None, span_hz=None, ref_dbm=None, rbw_hz=None, vbw_hz=None, atten_db=None, sweep_time_s=None) -> None`
- `set_center_hz(self, f)`
- `set_span_hz(self, f)`
- `set_start_stop(self, a, b)`
- `set_ref_dbm(self, d)`
- `set_rbw_hz(self, f)`
- `set_vbw_hz(self, f)`
- `set_detector(self, mode=POS)`
- `set_trace_mode(self, mode=CLRW, trace=TRA)`
- `set_averaging(self, count=10, enable=True)`
- `set_scale(self, scale: str = log, db_per_div: float = 10) -> None` — 'log' → LG n dB/div with dBm; 'lin' → LN with watts (traces then come back in W).
- `get_scale(self) -> Optional[str]`
- `amplitude_unit(self) -> str`
- `set_ext_ref(self, on: bool) -> None`
- `ext_ref(self) -> Optional[bool]`
- `settings(self) -> Dict[str, Optional[float]]`
- `single_sweep(self) -> bool`
- `continuous(self)`
- `fetch_trace(self, trace: str = TRA) -> Tuple[np.ndarray, np.ndarray]`
- `sweep_and_fetch(self, trace: str = TRA)`
- `peak_search(self) -> Tuple[Optional[float], Optional[float]]`
- `next_peak(self)`
- `marker_at(self, f_hz: float) -> Optional[float]`
- `markers_off(self)`
- `stitched_sweep(self, start_hz: float, stop_hz: float, resolution_hz: Optional[float] = None, total_points: Optional[int] = None, rbw_hz=None, vbw_hz=None, stop_event=None, progress=None) -> Dict[str, np.ndarray]`
- `poll(self) -> Dict[str, Any]`
- `snapshot(self) -> Dict[str, Any]`

## `labtools_addons.hp8563e.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

```python
from labtools_addons.hp8563e import sim
```

### class `HP8563EModel(world)`

- `handle(self, c)`

### `install(world) -> None`

## `labtools_addons.hp8563e.window`

HP 8563E spectrum analyzer — separate window.

```python
from labtools_addons.hp8563e import window
```

### class `SAWindow(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, d)`
- `set_scale(self, i)`
- `set_ref(self, on)`
- `read(self)`
- `apply(self)`
- `set_avg(self)`
- `set_mode(self, i)`
- `sweep(self)` — Single: take one sweep and read it. Continuous: the analyzer is free-running, just read the trace.
- `peak(self)`
- `next_peak(self)`
- `marker_at(self)`
- `save(self)`
- `preset(self)`
- `stitched(self)`
- `stop_stitched(self)`

## `labtools_addons.jds6600`

Koolertron GH-CJDS66 (JDS6600 family) function generator.

```python
from labtools_addons import jds6600
```

**Constants:** `AMPLITUDE_MAX_V`, `OFFSET_RANGE_V`, `WAVEFORMS`

### `register(api)`

## `labtools_addons.jds6600.driver`

Koolertron GH-CJDS66 (JDS6600-family) two-channel DDS function generator.

```python
from labtools_addons.jds6600 import driver
```

**Constants:** `AMPLITUDE_MAX_V`, `FREQ_UNITS`, `OFFSET_RANGE_V`, `REG`, `WAVEFORMS`

### class `JDS6600(port: Optional[str] = None, ser=None, timeout: float = 1.0)`

- `options(self)`
- `close(self) -> None`
- `read_reg(self, reg: int) -> str`
- `write_reg(self, reg: int, value: str) -> None`
- `identify(self) -> Identity`
- `outputs(self) -> Tuple[bool, bool]`
- `set_outputs(self, ch1: bool, ch2: bool) -> None`
- `set_output(self, ch: int, on: bool) -> None`
- `waveform(self, ch: int) -> str`
- `set_waveform(self, ch: int, name) -> None`
- `frequency_hz(self, ch: int) -> float`
- `set_frequency_hz(self, ch: int, hz: float) -> None`
- `amplitude_v(self, ch: int) -> float`
- `set_amplitude_v(self, ch: int, vpp: float) -> None`
- `offset_v(self, ch: int) -> float`
- `set_offset_v(self, ch: int, v: float) -> None`
- `duty_pct(self, ch: int) -> float`
- `set_duty_pct(self, ch: int, pct: float) -> None`
- `phase_deg(self) -> float`
- `set_phase_deg(self, deg: float) -> None` — CH2 phase relative to CH1, 0–360°.
- `measure(self) -> Dict[str, Optional[float]]` — Read the built-in counter (only meaningful in MEASURE mode on the front panel).
- `snapshot(self) -> Dict[str, Any]`
- `poll(self) -> Dict[str, Any]`

## `labtools_addons.jds6600.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

```python
from labtools_addons.jds6600 import sim
```

### class `JDS6600Model()`

Koolertron GH-CJDS66 register protocol (':r21=0.' / ':w21=0.').

- `on(self, ch)`
- `freq(self, ch)`
- `amp(self, ch)`
- `off(self, ch)`
- `wave(self, ch)`
- `signal(self, ch, t)`

### `install(world) -> None`

## `labtools_addons.jds6600.window`

Koolertron GH-CJDS66 (JDS6600) two-channel function generator — separate window.

```python
from labtools_addons.jds6600 import window
```

**Constants:** `AMPLITUDE_MAX_V`, `OFFSET_RANGE_V`, `WAVEFORMS`

### class `FGenWindow(hub, settings, main=None)`

- `on_devices_changed(self)`
- `read(self)`
- `on_poll(self, s)`
- `toggle(self, ch)`
- `apply(self, ch)`
- `apply_dc(self, ch)`
- `read_counter(self)`

## `labtools_addons.pm100usb`

Thorlabs PM100USB optical power meter (USB, VISA).

```python
from labtools_addons import pm100usb
```

### `register(api)`

## `labtools_addons.pm100usb.driver`

Thorlabs PM100USB optical power meter (USB-TMC, SCPI).

```python
from labtools_addons.pm100usb import driver
```

**Constants:** `OPTIONS`

### class `PM100USB(resource: Optional[str] = None, inst=None, timeout_ms: int = 3000)`

- `close(self) -> None`
- `q(self, c, timeout_ms=None)`
- `w(self, c)` — Write, then read the error queue: the meter ignores a refused setting silently otherwise (e.g. a wavelength outside the head's range).
- `identify(self) -> Identity`
- `read_power_w(self) -> Optional[float]`
- `get_wavelength_nm(self) -> Optional[float]`
- `set_wavelength_nm(self, nm: float)`
- `get_autorange(self) -> Optional[bool]`
- `set_autorange(self, on: bool)`
- `get_range_w(self) -> Optional[float]`
- `get_averages(self) -> Optional[int]`
- `set_averages(self, n: int)`
- `zero(self, wait_s: float = 10.0) -> bool` — Dark zero: cover the sensor first. Returns True when the console reports it finished.
- `sensor(self) -> Dict[str, Any]` — SYST:SENS:IDN? → name, serial, calibration date, type, subtype, flags; plus the head's wavelength and power-range limits (queried with MIN / MAX, standard SCPI).
- `ranges(self, sensor: Optional[Dict[str, Any]] = None)` — The head's power ranges, largest first: decades from its maximum range down to its minimum.
- `set_range_w(self, upper_w: float)`
- `poll(self) -> Dict[str, Any]` — Each value read on its own: a query one head doesn't support must not hide the power reading.
- `snapshot(self) -> Dict[str, Any]`

## `labtools_addons.pm100usb.sim`

Simulated PM100USB: reads 80 % of a simulated laser's power when its output is on, else ~10 nW dark.

```python
from labtools_addons.pm100usb import sim
```

### class `PM100Model(world)`

- `handle(self, c)`

### `install(world) -> None`

## `labtools_addons.pm100usb.window`

Thorlabs PM100USB window: live power (W and dBm), wavelength, range, zero, trend and CSV recording.

```python
from labtools_addons.pm100usb import window
```

### class `PowerMeterWindow(hub, settings, main=None)`

- `on_poll(self, d)`
- `set_range(self)`
- `set_wl(self)`
- `zero(self)`
- `clear(self)`
- `toggle_rec(self)`

## `labtools_addons.rigol_mho5104`

Rigol MHO5104 oscilloscope (USB, VISA).

```python
from labtools_addons import rigol_mho5104
```

### `register(api)`

## `labtools_addons.rigol_mho5104.driver`

Rigol MHO5104 oscilloscope (USB-TMC, SCPI).

```python
from labtools_addons.rigol_mho5104 import driver
```

**Constants:** `AVERAGES`, `MAX_SAMPLE_RATE`, `MEAS_INVALID`, `MEAS_ITEMS`, `MEMORY_DEPTHS`, `SCREEN_DIVISIONS`, `SECONDS_PER_DIV`, `VISA_CHUNK`, `VOLTS_PER_DIV`

### class `RigolMHO5104(resource: Optional[str] = None, inst=None, timeout_ms: int = 5000)`

- `close(self) -> None`
- `recover(self) -> None`
- `w(self, cmd: str, quiet: bool = False) -> Optional[str]`
- `q(self, cmd: str, timeout_ms: Optional[int] = None) -> Optional[str]`
- `option_write(self, cmd: str) -> None`
- `qf(self, cmd: str, timeout_ms: Optional[int] = None) -> Optional[float]`
- `option_query(self, cmd: str) -> Optional[str]`
- `options(self) -> List[Opt]` — Verified options first; then the guide's settings that cover other commands and weren't rejected.
- `check_support(self, progress=None, stop=None) -> set` — Send every guide setting's query (queries only: nothing is changed). The MHO answers a command it doesn't know with an empty line and an error-queue entry; those settings are returned as unsupported. The error queue is cleared as it goes so the scope doesn't keep showing "remote ctrl error".
- `check_errors(self) -> List[str]`
- `identify(self) -> Identity`
- `reset(self)`
- `run(self)`
- `stop(self)`
- `single(self)`
- `autoscale(self)` — MHO5000: :AUToset (:AUToscale is not defined on this series).
- `clear_display(self)`
- `force_trigger(self)`
- `trigger_status(self) -> Optional[str]`
- `status(self) -> Dict[str, Any]`
- `wait_trigger(self, timeout_s: float = 10) -> Optional[str]`
- `arm_and_wait(self, timeout_s: float = 20) -> bool` — :SINGle, then require the status to LEAVE stop before waiting for it.
- `set_timebase(self, scale_s: float, offset_s: float = 0.0, mode: str = MAIN) -> None`
- `set_timebase_scale(self, scale_s)`
- `set_timebase_offset(self, off_s)`
- `get_timebase(self) -> Dict[str, Any]`
- `channel_display(self, n: int, on: bool) -> None`
- `set_channel(self, n: int, scale_v: Optional[float] = None, offset_v: Optional[float] = None, coupling: Optional[str] = None, bwlimit: Optional[str] = None, probe: Optional[float] = None, impedance: Optional[str] = None, unit: Optional[str] = None, invert: Optional[bool] = None, display: Optional[bool] = None) -> None`
- `get_channel(self, n: int) -> Dict[str, Any]`
- `get_all_channels(self) -> Dict[int, Dict[str, Any]]`
- `set_acquire(self, acq_type: str = NORM, averages: int = 4, mdepth: Optional[int] = None) -> None`
- `set_acquire_type(self, t)`
- `set_memory_depth(self, n)`
- `get_acquire(self) -> Dict[str, Any]`
- `set_trigger_edge(self, source=CHAN1, slope=POS, level_v=0.0, sweep=AUTO, coupling=DC, holdoff_s=8e-09) -> None`
- `set_trigger_pulse(self, source=CHAN1, when=GRE, width_s=1e-06, level_v=0.0, sweep=AUTO)`
- `get_trigger(self) -> Dict[str, Any]`
- `measure(self, item: str, channel: int = 1) -> float`
- `measure_all(self, channel: int = 1, items: Optional[Iterable[str]] = None) -> Dict[str, float]`
- `read_preamble(self) -> Dict[str, Any]`
- `screen_capture(self, channels: Iterable[int]) -> Dict[int, Tuple[np.ndarray, np.ndarray]]` — What the screen shows right now (:WAVeform:MODE NORMal, BYTE): small, quick, and the scope keeps running. Returns {channel: (t_s, v_V)}.
- `capture(self, channel: int = 1, max_points: Optional[int] = None)` — Generic "scope" capability: CH<n> -> (t_s, v_V); leaves the scope running. At most ``max_points`` (1 M by default) so a deep memory setting can't stall the link.
- `capture_waveform(self, channel: int = 1, points: Optional[int] = None, fmt: str = WORD, chunk_points: int = 1000000, resume: bool = False) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]` — Read CH<n> from deep memory. Returns (t_s, v_V, preamble).
- `capture_channels(self, channels: Iterable[int], points: Optional[int] = None, fmt: str = WORD) -> Dict[str, np.ndarray]` — Capture several channels from ONE stopped acquisition (shared time axis).
- `save_waveform(self, path: str, channels: Iterable[int] = (1,), points: Optional[int] = None, fmt: str = WORD) -> str`
- `screenshot_bytes(self) -> bytes` — Returns PNG bytes (BMP if Pillow is missing).
- `screenshot(self, path: str) -> str`
- `set_math(self, math_n=1, operator=ADD, source1=CHAN1, source2=CHAN2, scale=1.0, offset=0.0, display=True, fft_center_hz=None, fft_window=HANN, fft_unit=DB)`
- `set_math_fft_center(self, math_n: int, center_hz: float)`
- `set_math_fft_span(self, span_hz: float, mdepth: Optional[int] = None) -> Dict[str, float]` — FFT span = MDEPth / (timebase × 20); sets the timebase to get it.
- `math_display(self, math_n: int, on: bool)`
- `get_math(self, math_n: int) -> Dict[str, Any]`
- `cursor_mode(self, mode: str = MAN)`
- `cursor_item(self)`
- `set_awg_function(self, func: str = SIN)`
- `set_awg_frequency(self, hz: float)`
- `get_awg(self) -> Dict[str, Any]`
- static `plan_nyquist(freq_hz: float, mdepth: int = 100000) -> Dict[str, Any]` — Same arithmetic as scope_setup_for_nyquist() in the notebook.
- `setup_for_nyquist(self, freq_hz: float, channel: int = 1, mdepth: int = 100000, coupling: str = DC, probe: float = 1, trigger_level_v: float = 0.0, trigger_slope: str = POS) -> Dict[str, Any]`
- `set_ext_ref(self, on: bool) -> None` — Rear 10 MHz REF IN on/off (Utility → EXT 10M IN).
- `set_ref_clock(self, mode: str) -> None` — CINP (use the external 10 MHz), COUT (output the internal one) or OFF.
- `ext_ref(self) -> Optional[bool]`
- `autorange_vertical(self, channel: int = 1, fill_divisions: float = 6.0, passes: int = 4, coarse: bool = True) -> Optional[float]` — Adjust V/div so Vpp fills ~6 of 8 divisions (from the monitor notebook).
- `autorange_displayed(self, fill_divisions: float = 6.0) -> Dict[int, Optional[float]]` — Auto V/div on every displayed channel; returns {channel: V/div}.
- `poll(self) -> Dict[str, Any]` — Kept to one query: anything more is read when a window asks for it.
- `snapshot(self) -> Dict[str, Any]`

### `build_options()`

### `load_guide_options()`

Options generated from the MHO/DHO5000 Programming Guide (guide_options.json, built by tools/gen.py). Each tooltip gives the guide page. Ranges with formulas (e.g. "8 × scale") are left open; the scope clamps them and the panel reads the value back after every write.

## `labtools_addons.rigol_mho5104.freqmon`

Long-term frequency monitor on the Rigol (from the 'long term test 2' notebook cell).

```python
from labtools_addons.rigol_mho5104 import freqmon
```

**Constants:** `PRESETS`

### class `FrequencyMonitor(scope, cfg: MonitorConfig, aux_reader: Optional[Callable[[], dict]] = None, on_capture: Optional[Callable[[dict], None]] = None, on_log: Optional[Callable[[str], None]] = None)`

- `stop(self)`
- `start_thread(self)`
- `run(self)`

### class `MonitorConfig(channel: int = 1, expected_hz: float = 100000000.0, preset: str = standard, interval_s: float = 30.0, min_gap_s: float = 3.0, duration_s: float = 3600.0, impedance: str = FIFT, coupling: str = AC, fmt: str = WORD, out_dir: str = './data_scope', save_raw: bool = True) -> None`


## `labtools_addons.rigol_mho5104.guide_tab`

All settings — every setting in the MHO/DHO5000 Programming Guide, browsed by the scope's menus.

```python
from labtools_addons.rigol_mho5104 import guide_tab
```

### class `GuideTab(win)`

- `check(self)`
- `on_devices_changed(self)`

## `labtools_addons.rigol_mho5104.rigol_tabs`

Extra tabs for the Rigol window: Data collection and Probe (diagnostics to paste back).

```python
from labtools_addons.rigol_mho5104 import rigol_tabs
```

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

```python
from labtools_addons.rigol_mho5104 import scope_owner
```

**Constants:** `BLOCKED_TEXT`

### `acquire(name: str, wait_s: float = 0.0) -> bool`

Take the scope for a feature. False while the Rigol window is open (or another feature holds it longer than ``wait_s``). The same name may acquire again (counted).

### `blocked_reason(name: str = '') -> str`

'' when ``name`` could take the scope now, otherwise why not.

### `owner() -> Optional[str]`

### `release(name: str) -> None`

### `reset() -> None`

Tests only.

### `set_window_open(on: bool) -> None`

### `subscribe(cb: Callable[[], None]) -> None`

### `unsubscribe(cb: Callable[[], None]) -> None`

### `window_has_scope() -> bool`

The Rigol window is open and no feature is still holding the scope.

### `window_open() -> bool`

## `labtools_addons.rigol_mho5104.sim`

Simulated Rigol MHO5104: CH1 a 25 MHz test tone, CH2 a beat if a laser add-on provides one.

```python
from labtools_addons.rigol_mho5104 import sim
```

### class `RigolModel(world)`

- `srate(self)`
- `handle(self, c)` — The model's own handling first; the guide's defaults only for queries it doesn't know.
- `binary(self, cmd)`

### `install(world) -> None`

## `labtools_addons.rigol_mho5104.window`

Rigol MHO5104 — separate window with every notebook function.

```python
from labtools_addons.rigol_mho5104 import window
```

**Constants:** `AVERAGES`, `FFT_UNITS`, `FFT_WINDOWS`, `MEAS_ITEMS`, `MEMORY_DEPTHS`, `PRESETS`, `SECONDS_PER_DIV`, `VOLTS_PER_DIV`

### class `ScopeWindow(hub, settings, main=None)`

- `showEvent(self, e)`
- `closeEvent(self, e)`
- `on_devices_changed(self)`
- `read_all(self)`
- `push(self, key, value)`
- `pull(self)` — Read the settings shown on this window from the scope (only while the window is visible).
- `on_poll(self, d)`
- `set_ref(self, on)`
- `auto_vdiv(self)`
- `apply_tb(self)`
- `apply_channels(self)`
- `apply_trig(self)`
- `apply_acq(self)`
- `nyquist(self, ch)`
- `capture(self)`
- `save_csv(self)`
- `screenshot(self)`
- `reset(self)`
- `apply_math(self)`
- `apply_span(self)`
- `measure_all(self)`
- `measure_csv(self)`
- `apply_awg(self)`
- `start_ltm(self)`

## `labtools_addons.splicer`

Signal Fire fiber splicer over Bluetooth LE: local only, allowlisted commands (see protocol.py).

```python
from labtools_addons import splicer
```

### `register(api)`

## `labtools_addons.splicer.driver`

Signal Fire splicer driver: local Bluetooth LE only (no network code anywhere in this add-on).

```python
from labtools_addons.splicer import driver
```

### class `BleakTransport(address: str, timeout: float = 15.0)`

BLE serial bridge (FFE0 / FFE1) through bleak, on its own asyncio loop thread.

- `send(self, frame: bytes) -> None`
- `close(self) -> None`

### class `Splicer(address: str, transport=None)`

- `request(self, cmd: int, data: bytes = bU, reply: Optional[int] = None, timeout: float = 3.0) -> bytes`
- `close(self) -> None`
- `identify(self) -> Identity`
- `poll(self) -> Dict[str, Any]`
- `handshake(self) -> bytes` — 0x35 as the app sends it before reading; the reply is shown raw (its meaning wasn't traced).
- `summary(self) -> Dict[str, int]`
- `latest_record(self) -> int`
- `record(self, number: int, with_image: bool = True, timeout: float = 8.0) -> Optional[Dict[str, Any]]` — Read one record by number. Image chunks (0x22) that follow are collected as a raw blob: the app decodes them with native code (libJNI_CRC ImageDecompress2), which this add-on doesn't have.
- `records(self, first: int, last: int, with_images=False, progress=None, stop=None) -> List[Dict[str, Any]]`
- `program(self, page: int = 8) -> Dict[str, Any]` — page 0-7 = that program, 8 = the current one.
- `write_program(self, page: int, changes: Dict[str, Any]) -> Dict[str, Any]`
- `heater(self) -> Dict[str, Any]`
- `write_heater(self, **kw) -> Dict[str, Any]`
- `language(self) -> Dict[str, Any]`
- `set_language(self, code: int) -> Dict[str, Any]`

### class `SplicerError(…)`

### `scan(timeout: float = 6.0) -> List[Dict[str, Any]]`

BLE scan for the splicer's serial-bridge service. Run it off the GUI thread.

## `labtools_addons.splicer.protocol`

Signal Fire / Zhuoshi fiber splicer: BLE frame protocol.

```python
from labtools_addons.splicer import protocol
```

**Constants:** `ALLOWED`, `BLE_CHUNK`, `BLOCKED`, `CHAR_UUID`, `SERVICE_UUID`

### class `FrameReader()`

Reassembles notifications into (cmd, data). Bad CRC or trailer → dropped and counted.

- `feed(self, chunk: bytes) -> List[Tuple[int, bytes]]`

### class `NotAllowed(…)`

### `build(cmd: int, data: bytes = bU) -> bytes`

### `crc16(data: bytes) -> int`

CRC-16/MODBUS.

### `heater_payload(raw: bytes, selected=None, times=None, switch_on=None) -> bytes`

### `language_payload(raw: bytes, code: int) -> bytes`

### `parse_heater(p: bytes) -> Optional[Dict[str, Any]]`

### `parse_image_chunk(p: bytes) -> Optional[Tuple[int, int, bytes]]`

0x22: payload[1] = chunk count, payload[2] = this chunk (1-based), data from payload[3].

### `parse_language(p: bytes) -> Optional[Dict[str, Any]]`

### `parse_latest(p: bytes) -> int`

### `parse_program(p: bytes) -> Optional[Dict[str, Any]]`

### `parse_record(p: bytes) -> Optional[Dict[str, Any]]`

0x23 reply. A 1-byte reply (0x55) means no record. The last two bytes are 'image follows' and the record's id (BackgroundReadWeldData.receivedMsg 0x23).

### `parse_summary(p: bytes) -> Dict[str, int]`

### `program_payload(raw: bytes, changes: Dict[str, Any]) -> bytes`

16-byte write = the read block with ``changes`` applied (range-checked like the app).

## `labtools_addons.splicer.sim`

Byte-level splicer simulator: parses real frames and answers with real frames.

```python
from labtools_addons.splicer import sim
```

**Constants:** `SIM_ADDRESS`

### class `SimTransport(model: SplicerModel)`

Splits replies into 20-byte notifications, delivered from another thread like BLE does.

- `send(self, frame: bytes) -> None`
- `close(self) -> None`

### class `SplicerModel()`

- `handle(self, cmd: int, data: bytes) -> List[bytes]`

### `install(world) -> None`

## `labtools_addons.splicer.window`

Signal Fire splicer window. Every splicer call runs on the worker thread; results come back by signal.

```python
from labtools_addons.splicer import window
```

### class `SplicerWindow(hub, settings, main=None)`

- `run(self, what, fn)` — fn(device) on the worker thread; the result is delivered to _done on the GUI thread.
- `read_summary(self)`
- `download(self)`
- `save(self)`
- `read_program(self)`
- `write_program(self)`
- `write_heater(self)`
- `set_language(self)`

## `labtools_addons.superk`

NKT SuperK COMPACT supercontinuum source (Interbus over CP210x).

```python
from labtools_addons import superk
```

**Constants:** `FREQ_MAX_HZ`

### `register(api)`

## `labtools_addons.superk.driver`

NKT Photonics SuperK COMPACT — pure-Python Interbus (no NKT DLL).

```python
from labtools_addons.superk import driver
```

**Constants:** `DEFAULT_DEST`, `DEFAULT_SOURCE`, `FREQ_MAX_HZ`, `INTERLOCK_STATUS`, `MODE_NAMES`, `REG_BURST`, `REG_EMISSION`, `REG_FREQUENCY`, `REG_INTERLOCK`, `REG_MODE`, `REG_MODULE_TYPE`, `REG_POWER`, `REG_SERIAL`, `REG_STATUS`

### class `Interbus(port=None, dest=15, source=161, baud=115200, timeout=1.0, ser=None)`

- `close(self)`
- `exchange(self, body: bytes) -> Tuple[int, bytes]`
- `read(self, reg: int) -> bytes`
- `write(self, reg: int, payload: bytes) -> None`

### class `InterbusError(…)`

### class `InterbusTimeout(…)`

### class `SuperKCompact(port: Optional[str] = None, dest: int = 15, source: int = 161, timeout: float = 1.0, ser=None, emission_on_byte: int = 3, freq_dtype: str = u32, freq_scale: float = 1.0, force_off_on_connect: bool = False)`

- `options(self)`
- `close(self) -> None`
- `safe_state(self) -> None`
- `read_register(self, reg: int, dtype: str = u8)`
- `write_register(self, reg: int, value, dtype: str = u8) -> None`
- `identify(self) -> Identity`
- `get_emission(self) -> bool`
- `set_emission(self, on: bool, confirm: bool = False) -> bool`
- `interlock_status(self) -> Tuple[bool, str]`
- `reset_interlock(self) -> Tuple[bool, str]`
- `get_mode(self) -> Tuple[int, str]`
- `set_mode(self, mode) -> Tuple[int, str]`
- `confirm_register_format(self, freq_dtype: str = u32, freq_scale: float = 1.0, flux_supported: bool = True) -> None` — Call after checking 0x33/0x27 against the SDK register file (device S024).
- `get_frequency_hz(self) -> float`
- `set_frequency_hz(self, hz: float) -> float`
- `get_burst(self) -> int`
- `set_burst(self, n: int) -> int`
- `get_flux(self) -> float`
- `set_flux(self, percent: float) -> float`
- `status_bits(self) -> bytes`
- `dump_registers(self, start: int = 48, end: int = 58)`
- `status(self) -> Dict[str, Any]`
- `poll(self) -> Dict[str, Any]`
- `snapshot(self) -> Dict[str, Any]`

### `build_telegram(dest: int, source: int, body: bytes) -> bytes`

### `crc16_ccitt(data: bytes, crc: int = 0) -> int`

### `scan_modules(port=None, ser=None, candidates=(1, 15, 16, 96, 97), timeout: float = 0.4)`

Read-only Interbus scan: which addresses answer a read of 0x30.

### `stuff(data: bytearray) -> bytearray`

### `unstuff(data: bytearray) -> bytearray`

## `labtools_addons.superk.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

```python
from labtools_addons.superk import sim
```

### class `SuperKModel(serial: str = 'SK-12345')`


### `install(world) -> None`

## `labtools_addons.superk.window`

NKT SuperK COMPACT — separate window. Sliders send on release, then read back.

```python
from labtools_addons.superk import window
```

**Constants:** `FREQ_MAX_HZ`

### class `SuperKWindow(hub, settings, main=None)`

- `on_devices_changed(self)`
- `on_poll(self, d)`
- `emission_on(self)`
- `emission_off(self)`
- `send_rate(self)`
- `send_rate_box(self)`
- `send_rate_value(self, hz)`
- `send_flux(self)`
- `send_flux_box(self)`
- `send_burst(self)`
- `confirm_format(self)`
- `dump(self)`
- `closeEvent(self, e)`

## `labtools_addons.tunable_lasers`

Tunable lasers: HP 8168D / 8168E and JDSU SWS17101 (GPIB). Each has its own role and window.

```python
from labtools_addons import tunable_lasers
```

### `register(api)`

## `labtools_addons.tunable_lasers.hp8168`

HP / Agilent 8168D and 8168E tunable laser sources (GPIB, SCPI-like).

```python
from labtools_addons.tunable_lasers import hp8168
```

**Constants:** `GRID_CHOICES_NM`, `MAX_POWER_W`, `MODEL_SPECS`

### class `HP8168(resource: Optional[str] = None, model: Optional[str] = None, inst=None, timeout_ms: int = 15000)`

- `close(self) -> None`
- `safe_state(self) -> None`
- `check_errors(self)`
- `identify(self) -> Identity`
- `reset(self)`
- `clear(self)`
- `self_test(self)`
- `status(self) -> Dict[str, Any]`
- `snap(self, wl_nm: float) -> float`
- `set_wavelength_nm(self, wl_nm: float) -> Optional[float]`
- `set_wavelength(self, wl_nm: float) -> Optional[float]`
- `get_wavelength_nm(self) -> Optional[float]`
- `set_frequency_thz(self, thz: float)`
- `step(self, n_steps: int = 1)`
- `set_power_w(self, watts: float) -> Optional[float]`
- `set_power_dbm(self, dbm: float)`
- `set_power_uw(self, uw: float)`
- `get_power_w(self) -> Optional[float]`
- `output_on(self, confirm: bool = True) -> None` — Laser current on. (``confirm`` is accepted for older scripts and ignored.)
- `output_off(self) -> None`
- `save_setting(self, slot: int) -> None`
- `recall_setting(self, slot: int) -> None`
- `output_is_on(self) -> Optional[bool]`
- `set_am_source(self, code: int)`
- `get_am_source(self)`
- `set_am_state(self, on: bool)`
- `get_am_state(self) -> Optional[bool]`
- `set_am_frequency(self, hz: float)`
- `get_am_frequency(self)`
- `set_coherence_control(self, on: bool)`
- `stepped_sweep(self, start_nm, stop_nm, step_nm, dwell_s=0.5, callback=None, stop_event=None, confirm: bool = True)` — Software step + dwell. Output on at start, always off at the end.
- `poll(self) -> Dict[str, Any]`
- `snapshot(self) -> Dict[str, Any]`

## `labtools_addons.tunable_lasers.sim`

Simulated HP 8168E (GPIB2::2) and SWS17101 (GPIB2::10).

```python
from labtools_addons.tunable_lasers import sim
```

### class `HP8168Model(model=HP8168D, serial='3610G00108')`

- `handle(self, c)`

### class `SWSModel()`

- `handle(self, c)`

### `install(world) -> None`

## `labtools_addons.tunable_lasers.sws17101`

JDSU SWS17101 (TUNICS) tunable laser — native ASCII over GPIB (not SCPI).

```python
from labtools_addons.tunable_lasers import sws17101
```

**Constants:** `MAX_POWER_DBM`, `OPTIONS`, `SETTLE_ENABLE_S`, `SETTLE_MOTOR_S`, `SETTLE_QUERY_S`

### class `SWS17101(resource: Optional[str] = None, inst=None, wl_min: float = 1500.0, wl_max: float = 1640.0)`

- `close(self) -> None`
- `safe_state(self) -> None`
- `query(self, cmd: str, settle: float = 0.3, ready_timeout: float = 2.0) -> Optional[str]`
- `query_float(self, cmd: str) -> Optional[float]`
- `write(self, cmd: str) -> None`
- `identify(self) -> Identity`
- `enable(self, confirm: bool = True) -> None` — Output on. (``confirm`` is accepted for older scripts and ignored.)
- `output_on(self, confirm: bool = True) -> None`
- `disable(self) -> None`
- `output_off(self) -> None`
- `set_power_uw(self, uw: float)`
- `is_on(self) -> Optional[bool]`
- `output_is_on(self) -> Optional[bool]`
- `set_wavelength_nm(self, wl_nm: float) -> Optional[float]`
- `set_wavelength(self, wl_nm: float) -> Optional[float]`
- `get_wavelength_nm(self) -> Optional[float]`
- `get_frequency_ghz(self) -> Optional[float]`
- `set_frequency_thz(self, thz: float)`
- `step(self, n_steps: int = 1)`
- `set_units_dbm(self)`
- `set_units_mw(self)`
- `set_unit(self, unit: str)`
- `set_power_dbm(self, dbm: float)`
- `set_power_w(self, watts: float)`
- `get_power_w(self) -> Optional[float]`
- `set_power(self, value: float, unit: str = dBm) -> Optional[float]`
- `get_power(self) -> Optional[float]`
- `set_speed(self, speed: int)`
- `get_speed(self)`
- `set_coherence_control(self, on: bool)` — Write-only on V4.02; the last value sent is remembered (unverified).
- `stepped_sweep(self, start_nm, stop_nm, step_nm, dwell_s=0.5, callback=None, stop_event=None, confirm: bool = True)`
- `poll(self) -> Dict[str, Any]`
- `snapshot(self) -> Dict[str, Any]`

## `labtools_addons.tunable_lasers.window`

Tunable laser windows: wavelength / frequency, power, output. One per laser (HP 8168D/E, SWS17101).

```python
from labtools_addons.tunable_lasers import window
```

**Constants:** `HOLD_S`

### class `HP8168Window(hub, settings, main=None)`

### class `SWSWindow(hub, settings, main=None)`

## `labtools_addons.wbsg2`

BG7TBL WB-SG2-20G RF signal generator (FTDI serial).

```python
from labtools_addons import wbsg2
```

**Constants:** `CH1_RANGE`, `CH2_RANGE`, `POWER_RANGE`

### `register(api)`

## `labtools_addons.wbsg2.driver`

BG7TBL WB-SG2-20G signal generator (FTDI serial, 9600 baud, $X...* commands).

```python
from labtools_addons.wbsg2 import driver
```

**Constants:** `CH1_RANGE`, `CH2_RANGE`, `POWER_RANGE`

### class `WBSG2(port: Optional[str] = None, baudrate: int = 9600, timeout: float = 1.0, ser=None, cmd_delay: float = 0.3)`

- `options(self)`
- `close(self) -> None`
- `send(self, cmd: str, delay: Optional[float] = None) -> str`
- `status(self) -> Dict[str, Any]`
- `identify(self) -> Identity`
- `set_ch1_hz(self, hz: int) -> Optional[int]`
- `set_ch2_hz(self, hz: int) -> Optional[int]`
- `set_power(self, level: int) -> Optional[int]`
- `set_ch1_sweep(self, start_hz, stop_hz, point)`
- `set_ch2_sweep(self, start_hz, stop_hz, point)`
- `exit_sweep(self)`
- `key(self, name: str) -> str`
- `save_eeprom(self)`
- `set_contrast(self, level: int = 45)`
- `snapshot(self) -> Dict[str, Any]`
- `poll(self) -> Dict[str, Any]`

## `labtools_addons.wbsg2.sim`

Simulator for this add-on: models answer the same commands as the real instrument.

```python
from labtools_addons.wbsg2 import sim
```

### class `WBSG2Model()`


### `install(world) -> None`

## `labtools_addons.wbsg2.window`

BG7TBL WB-SG2-20G RF signal generator — separate window.

```python
from labtools_addons.wbsg2 import window
```

**Constants:** `CH1_RANGE`, `CH2_RANGE`, `POWER_RANGE`

### class `RFGenWindow(hub, settings, main=None)`

- `on_devices_changed(self)`
- `read_status(self)`
- `on_poll(self, d)`
- `set_ch1(self)`
- `set_ch2(self)`
- `send_power(self)`
- `start_sweep(self)`

