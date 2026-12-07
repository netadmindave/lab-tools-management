# Lab Tools Management

One application for the bench instruments around a comb-referenced measurement: oscilloscope, spectrum and
optical-spectrum analyzers, tunable lasers, power meter, function generators, supercontinuum source and a
Bluetooth fiber splicer — each in its own window, with an add-on system for more.

Part of a three-application bench (CREOL, UCF): **Vescent FFC-100 GPS locking** · **Tunable Laser Stabilization** ·
**Lab Tools Management** (this).

## Instruments (built-in add-ons)

| Add-on | Instrument | Window highlights |
|---|---|---|
| `rigol_mho5104` | Rigol MHO5104 oscilloscope | capture, PC FFT, screen mirror, **All settings** (889 from the programming guide, checked against your scope) |
| `hp8563e` | HP 8563E spectrum analyzer | single/continuous, peak search, stitched sweeps, external 10 MHz |
| `aq6370c` | Yokogawa AQ6370C OSA | sweeps, traces, **18 analysis functions** with named results |
| `tunable_lasers` | HP 8168D/E, JDSU SWS17101 | wavelength/power, modulation, saved settings, **wavelength sweep** with the power meter |
| `pm100usb` | Thorlabs PM100USB | power W/dBm, head info, ranges, trend, CSV recording |
| `wbsg2` | BG7TBL WB-SG2-20G | 20 GHz function generator: frequency, power, sweeps |
| `jds6600` | Koolertron GH-CJDS66 | low frequency function generator: per-channel Waveform / DC |
| `superk` | NKT SuperK COMPACT | emission, power, repetition rate (read-only probe) |
| `splicer` | Signal Fire fiber splicer | Bluetooth LE, **local only**: records, fiber programs, heater, language |

## Quick start

```bat
python -m pip install -e .
lab-tools               (or: lab-tools --sim)
lab-tools-cli roles
```

**Portable Windows program** (no Python on the PC): run `build_exe.bat` → `dist\Lab Tools.exe`
(`build_exe.bat folder` for a faster-starting folder), or the GitHub workflow "Build portable exe" — see
[Installation](docs/installation.md#portable-program-windows-10--11-64-bit).

## Documentation

* [Installation](docs/installation.md) · [User guide](docs/user-guide.md) · [Configuration](docs/configuration.md)
* [Command-line tool](docs/cli.md) · [Python API guide](docs/api.md) · [API reference](docs/api-reference.md)
* [Instruments](docs/instruments.md) · [Add-on guide](docs/addon-guide.md) · [Architecture](docs/architecture.md)
* [Troubleshooting](docs/troubleshooting.md) · [Development](docs/development.md) · [Changelog](CHANGELOG.md)

## License

BSD 3-Clause — see [LICENSE](LICENSE) and [NOTICE](NOTICE.md).
