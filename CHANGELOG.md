# Changelog

## 0.1.0 + patches 1–7
* Built from benchctl 0.4.0 with the add-on manager; nothing connects at start-up; shared instrument claims.
* Patch 1: fiber splicer protocol rebuilt from the vendor app (framing, allowlist, parsers), tests restored.
* 2: Devices dialog crash fix. 3: Rigol — all 889 programming-guide settings, "Check against this scope".
* 4: lasers (sweep, modulation, saved settings), AQ6370C analysis, HP 8563E add-on, generators reviewed.
* 5: Devices dialog by bus (serial / GPIB-VISA / Bluetooth), scrollable, sized to the screen.
* 6: number + unit fields everywhere; PM100USB head/ranges/error reporting; HP 8563E single/continuous, peak
  checkbox, stitched tab; WB-SG2 defaults; Koolertron Waveform / DC tabs; connect checks the instrument answers.
* 7: the chosen 10 MHz reference is remembered and applied on connect.
* Command-line tool `lab-tools-cli` (roles, scan, info, options, get, set, do, poll, addons).
