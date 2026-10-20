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

Local only — no internet. Splice records (download a range, details, CSV + raw image data), fiber programs
(read, change, write back), heater, machine language. The vendor lock and firmware commands can't be sent.
Close the phone app before connecting.
