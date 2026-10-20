# Python API guide

Full list of modules, classes and methods: [api-reference.md](api-reference.md).

## Imports

```python
import labtools
from labtools import discovery                 # find, open and connect instruments
from labtools.settings import Settings
from labtools.addonkit import REGISTRY, load_enabled
rg = labtools.addon("rigol_mho5104")           # any add-on by id, after the loader has run
from labtools.datafile import write_csv, read_csv
from labtools import sim
```

Add-ons by id: `rigol_mho5104`, `hp8563e`, `aq6370c`, `tunable_lasers`, `pm100usb`, `wbsg2`, `jds6600`, `superk`,
`splicer` — e.g. `labtools.addon("pm100usb").PM100USB`, or `from labtools_addons.aq6370c.driver import AQ6370C, ANALYSES`.

## Connect

```python
with discovery.connect_all(roles=["osa", "powermeter"]) as bench:
    osa, pm = bench.devices["osa"], bench.devices["powermeter"]
```

## Settings (every driver)

```python
[o.key for o in osa.options()]
osa.read_option("center_nm")
osa.write_option("span_nm", 5.0)               # returns the read-back
```

## Instrument examples

```python
t, v = bench.devices["scope"].capture(1)                    # Rigol: one channel
f, p = bench.devices["sa"].sweep_and_fetch()                # HP 8563E: Hz, dBm
r = osa.analyze("DFBLd"); print(dict(zip(r["fields"], r["values"])))
pm.set_wavelength_nm(1550); print(pm.read_power_w(), pm.sensor()["name"])
bench.devices["laser_hp"].set_wavelength_nm(1550.0)
bad = bench.devices["scope"].check_support()                # Rigol: guide settings this scope rejects
```

## Fiber splicer (Bluetooth)

```python
from labtools_addons.splicer.driver import Splicer, scan
dev = Splicer(scan()[0]["address"])
print(dev.summary()); print(dev.record(dev.latest_record()))
```
