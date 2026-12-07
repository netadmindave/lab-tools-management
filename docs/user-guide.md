# User guide

## Main window and connecting

The left bar lists the instrument windows (↗). **Nothing connects at start-up**: press **Connect** in an
instrument's window (connects the instrument saved for that role) or use **Devices…**. Each window's toolbar
shows the connection; an instrument held by Tunable Laser Stabilization shows "in use by Laser Lock".

**Devices…** has three sections — serial, GPIB/VISA, Bluetooth LE — each with its roles on the left and the
scan results on the right. **Rescan** probes every port (instruments another app holds are never probed);
**Scan Bluetooth** finds the splicer. The dialog scrolls and can be maximised.

**Settings → Add-ons** enables, disables and installs add-ons (restart to apply).

All numeric fields with a unit are a number box plus a unit list (e.g. `1` + `mHz`); typing `1.5m` also works.
While you type in a field, live updates from the instrument leave it alone until you press Enter or leave it.

Each instrument window has **Reconnect** next to Connect / Disconnect: it closes the connection and opens it again at
the same address without changing the instrument. **Help → Diagnostics** shows memory, threads, window pauses and each
instrument's poll time (copy it into a report if the app gets sluggish). If the window ever stops responding for 10 s
or more, the thread stacks are saved as `freeze_<date>_<time>.txt` in the log folder.

## Data collection

**DATA → Data collection** records several instruments together. They are linked: they start together, sample on one
clock and stop together. If any of them can't run, none start; if one fails while running (5 failed reads in a row,
or a setting can't be written), the whole collection stops.

**Collection** — the folder, a name, the **sample rate** (all instruments) and the **sample period** (how long, or
until stopped). **Loops** repeats the whole collection N times or until stopped, with an optional **pause between
loops**. **Afterwards, put the stepped settings back** (off by default) writes the stepped settings' values from
before the start once the collection ends.

**Instruments** — **Add instrument** adds a card; choosing the instrument switches the card to what it can record:
its measurements (e.g. the HP 8563E's marker peak, marker counter and −3 dB width; the Rigol's automatic
measurements on CH1–CH4; the PM100USB's power; the AQ6370C's peak wavelength, level and width) and, under
**Settings**, every setting it can read (use the search box). **Readings averaged per sample** averages several
readings into one sample. **Test read** takes one sample and shows how long it took and the fastest rate it allows.

**Steps — change settings after a number of samples.** Pick an instrument in the collection and one of its settings,
**Add setting** (several settings can step together — e.g. the function generator's CH1 frequency and the spectrum
analyzer's center frequency). Each row of the table is a step: the value for each stepped setting and the number of
samples to record. At each step the values are written and read back, the **settle time** passes, then the step's
samples are recorded; then the next row. Values take SI prefixes and units (`1.5k`, `10 MHz`, `200u`), choices their
name, on/off settings `on` / `off`. **Fill** makes the rows of a sweep for one setting (from, to, a number of points
or a step, linear or log); the other stepped settings keep the first row's values. With steps, the sample period
isn't used: one loop is all the steps. An instrument that is only stepped (a generator) needs no quantity ticked.
Settings that turn something on — SuperK emission and interlock reset — are recorded but never offered for stepping.

**Start** checks everything first (every instrument connected, every step value valid) and reads every instrument's
settings for the record. While running and afterwards the page shows the settings used, the steps (the current one
marked) and the status: loop, step, phase (writing settings · settling · sampling · pause between loops), progress,
start and finish, and per instrument samples, missed slots, actual rate and read time. **Stop** ends it at once;
**New collection** brings the forms back with the same settings.

Files: `<name>_<start>.csv` — a row per sample: loop, step, slot and its time, the stepped settings' values as read
back, then for each instrument the time it was read and its quantities (blank = missed) — and
`<name>_<start>_settings.json`: the settings used, the steps, every instrument's settings at the start, the values
before the start, the result and the events (each step's writes).

## Oscilloscope · Rigol MHO5104

Control (timebase, channels, trigger, acquisition), capture and PC FFT, screen mirror, two-way settings sync,
Measurements (34 types with statistics), Math & FFT, Cursors, Data and Probe tabs, frequency monitor.
**Setup** holds the bench-verified settings; **All settings** holds every setting in the programming guide by
menu, with search. Press **Check against this scope** once: it only queries, and hides what your firmware
doesn't support (remembered per serial number).

## Spectrum analyzer · HP 8563E

**Single | Continuous** (continuous: the analyzer free-runs and the app reads the trace at the update interval),
**Sweep / update**, **Peak search after each update**, Next peak, dBm / linear, **External 10 MHz reference**
(re-applied after a preset). Frequency, amplitude, RBW/VBW, detector, averaging, marker. **Stitched sweep** tab:
spans wider than 601 points, with its own plot.

## Optical spectrum analyzer · AQ6370C

**Auto** runs the OSA's AUTO measurement: it finds the signal and sets center, span, reference level and resolution
itself; the fields are updated from what it chose and the plot is auto-scaled. Wavelengths are always shown in nm.
Sweeps and traces; **Analysis** tab: spectral width (threshold, envelope, RMS, peak RMS), notch, DFB-LD, FP-LD, LED,
SMSR, power, PMD, WDM (OSNR), EDFA-NF, filter peak/bottom, WDM filter peak/bottom, colour — results in a named
table (per channel for the WDM types), CSV export.

## Tunable lasers · HP 8168D/E, SWS17101

Wavelength / frequency and power (fields follow the laser), output on/off. HP: modulation, reference/relative
frequency, attenuator (option 003), five saved setting slots. SWS: tuning speed, power unit, coherence control.
**Wavelength sweep** tab: start / stop / step / dwell, records the read-back wavelength and the PM100USB power,
live plot, CSV.

## Power meter · Thorlabs PM100USB

Power in W and dBm, head (model, serial, calibration, wavelength range), wavelength correction (limited to the
head), auto range or a **range list** from the head, zero, trend with statistics, CSV recording.

## 20 GHz function generator · WB-SG2-20G

Frequency per channel, power level 0–31 (number box; default 31, sent with Set), LCD contrast (63, applied on
connect), sweeps.

## Low frequency function generator · Koolertron

Per channel: **Waveform** tab (built-in waveforms, frequency, amplitude, offset, duty) and **DC** tab (level,
default 5 V: sets waveform DC and the offset). Phase between channels, frequency counter.

## Supercontinuum · NKT SuperK COMPACT

Emission, power, repetition rate, interlock (read-only Interbus probe on CP210x ports). Emission is never forced
off on connect; the "Force emission OFF when this window closes" option is off by default.

## Fiber splicer · Signal Fire (Bluetooth)

Local only — no internet. Close the phone app before connecting (one connection at a time); find the splicer in
Devices → Bluetooth LE (★ = likely splicer) or type its address.

* **Records** — Read summary (splices done, unread, latest record number, machine number), then **Download the
  newest N records**: the app reads backwards from the latest record through the splicer's 3499-slot ring. The
  result line counts records, empty slots, unrecognised replies and errors; CSV plus raw image data. Each record
shows date/time and the estimated loss; loss 0.99 dB is the splicer's marker for a failed splice and is shown as
"failed", as in the vendor app. The machine number (e.g. `AI-9:W33R25074611`) gives the model and serial number.
* **Fiber programs** — SM, MM, DS, NZ, BIF, CZ1, G654E, Auto: discharge center, splicing / pre-splice / dust-clean
  voltage (mV) and time (ms), overlap (µm), cleave angle limit (°), focus and ARC calibration targets. Read,
  change, write back (only the fields you change). Endface quality and align mode are shown, not written.
* **Heater** and **machine language**.
* **About** — what can and can't be sent, and a **raw log** of every byte exchanged (for diagnosis).

The vendor lock and firmware commands can't be sent.
