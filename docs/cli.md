# Command-line tool: `lab-tools-cli`

Everything the application does with instruments, from a terminal or a script — no GUI needed.

* Instruments are opened from the roles the GUI saved (Devices… → "Remember these assignments"); nothing is
  scanned unless you run `scan`.
* An instrument another bench application has connected is refused (`in use by …`), never probed.
* Exiting leaves every instrument exactly as it is.
* `--sim` runs against the simulator; `--json` gives machine-readable output (exit code 0 = success,
  1 = error).

## Quick reference

| Command | What it does |
|---|---|
| `lab-tools-cli roles` | roles, saved instruments, and whether another app has them |
| `lab-tools-cli scan [--save]` | probe every port; `--save` remembers the assignments |
| `lab-tools-cli info ROLE` | identify the instrument and read it once |
| `lab-tools-cli options ROLE [--group TEXT]` | list the instrument's settings (keys, kinds, choices, units) |
| `lab-tools-cli get ROLE [KEY ...]` | read settings (all of them without keys) |
| `lab-tools-cli set ROLE KEY VALUE` | write a setting; prints the read-back |
| `lab-tools-cli do ROLE ACTION` | run an action setting |
| `lab-tools-cli poll ROLE [--every S] [--count N] [--csv FILE]` | log readings (`--count 0` = until Ctrl+C) |
| `lab-tools-cli addons` | add-ons and whether they are enabled |

Values: `on`/`off`/`true`/`false`, numbers with SI suffixes (`10M`, `1.5m`, `2e-6`, `50MHz`), or a choice
(short or long form, e.g. `HANN` or `HANNing`).

## Examples

```bat
lab-tools-cli roles
lab-tools-cli scan --save
lab-tools-cli info osa
lab-tools-cli options scope --group Trigger
lab-tools-cli set scope trigger_edge_level 0.5
lab-tools-cli set sa ext_ref on
lab-tools-cli set laser_hp wavelength_nm 1550
lab-tools-cli poll powermeter --every 0.5 --count 0 --csv power.csv
lab-tools-cli --json get osa > osa_settings.json
```

## Complete command reference (`lab-tools-cli -h`)

```text
usage: lab-tools-cli [-h] [--sim] [--settings SETTINGS] [--json]
                     {roles,scan,info,options,get,set,do,poll,addons} ...

Lab Tools Management (Lab Tools) — command line. Instruments come from the
roles the GUI saved; nothing is scanned unless you ask.

positional arguments:
  {roles,scan,info,options,get,set,do,poll,addons}
    roles               list roles, their saved instruments and whether
                        another app has them
    scan                probe every port and show what was found
    info                identify an instrument and read it once
    options             list an instrument's settings
    get                 read settings (all of them if no keys are given)
    set                 write one setting; prints the read-back
    do                  run an action setting (e.g. a preset)
    poll                read an instrument repeatedly
    addons              list add-ons and whether they are enabled

options:
  -h, --help            show this help message and exit
  --sim                 use the simulated bench (no hardware)
  --settings SETTINGS   settings file (default: the GUI's)
  --json                machine-readable output
```

### `lab-tools-cli roles`

```text
usage: lab-tools-cli roles [-h]

options:
  -h, --help  show this help message and exit
```

### `lab-tools-cli scan`

```text
usage: lab-tools-cli scan [-h] [--save]

options:
  -h, --help  show this help message and exit
  --save      remember the role assignments (like the GUI)
```

### `lab-tools-cli info`

```text
usage: lab-tools-cli info [-h] role

positional arguments:
  role

options:
  -h, --help  show this help message and exit
```

### `lab-tools-cli options`

```text
usage: lab-tools-cli options [-h] [--group GROUP] role

positional arguments:
  role

options:
  -h, --help     show this help message and exit
  --group GROUP  only groups containing this text
```

### `lab-tools-cli get`

```text
usage: lab-tools-cli get [-h] role [keys ...]

positional arguments:
  role
  keys

options:
  -h, --help  show this help message and exit
```

### `lab-tools-cli set`

```text
usage: lab-tools-cli set [-h] role key value

positional arguments:
  role
  key
  value       on/off, a number (SI suffixes: 10M, 1.5m …) or a choice

options:
  -h, --help  show this help message and exit
```

### `lab-tools-cli do`

```text
usage: lab-tools-cli do [-h] role action

positional arguments:
  role
  action

options:
  -h, --help  show this help message and exit
```

### `lab-tools-cli poll`

```text
usage: lab-tools-cli poll [-h] [--every EVERY] [--count COUNT] [--csv CSV]
                          role

positional arguments:
  role

options:
  -h, --help     show this help message and exit
  --every EVERY  seconds between readings (default 1)
  --count COUNT  number of readings, 0 = until Ctrl+C (default 1)
  --csv CSV      also write the readings to this CSV file
```

### `lab-tools-cli addons`

```text
usage: lab-tools-cli addons [-h]

options:
  -h, --help  show this help message and exit
```
