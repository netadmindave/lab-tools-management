# Changelog

## 0.1.0 + patches 1–9
* Built from benchctl 0.4.0 with the add-on manager; nothing connects at start-up; shared instrument claims.
* Patch 1: fiber splicer protocol rebuilt from the vendor app (framing, allowlist, parsers), tests restored.
* 2: Devices dialog crash fix. 3: Rigol — all 889 programming-guide settings, "Check against this scope".
* 4: lasers (sweep, modulation, saved settings), AQ6370C analysis, HP 8563E add-on, generators reviewed.
* 5: Devices dialog by bus (serial / GPIB-VISA / Bluetooth), scrollable, sized to the screen.
* 6: number + unit fields everywhere; PM100USB head/ranges/error reporting; HP 8563E single/continuous, peak
  checkbox, stitched tab; WB-SG2 defaults; Koolertron Waveform / DC tabs; connect checks the instrument answers.
* 7: the chosen 10 MHz reference is remembered and applied on connect.
* 8: **Data collection** page (DATA): linked collection from several instruments (all or none, one CSV), settings
  steps after a number of samples (written with read-back, settle time, sweep fill), loops of the whole collection
  with a pause; every instrument's settings appear automatically, measurements declared with `api.add_collect`
  (HP 8563E, Rigol, PM100USB, AQ6370C); SuperK emission never stepped. From Vescent Lock Management: typing isn't
  overwritten by live updates, Reconnect on instrument windows, tabs pinned while a page scrolls, Help →
  Diagnostics and the freeze recorder, settings with no reply named in the log, HP 8563E frequencies sent with
  full resolution.
* 9: builds as a portable Windows program: `build_exe.bat` (one file `dist\Lab Tools.exe`, or `folder`), the GitHub
  workflow "Build portable exe", program icon and "Starting…" splash; the exe never tries to pip-install; the
  Rigol frequency estimate no longer needs scipy.
* Command-line tool `lab-tools-cli` (roles, scan, info, options, get, set, do, poll, addons).
