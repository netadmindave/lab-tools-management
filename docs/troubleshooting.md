# Troubleshooting

**An instrument shows "opened …, but the instrument didn't answer".** The VISA address or COM port opened but
nothing replied: check power, the cable and the address (GPIB address on the front panel). Opening an address
always succeeds in VISA, so only an answer counts as connected.

**"in use by …".** Another of the bench applications has that instrument connected. Disconnect it there
(or close that application). A claim left by a crashed application is ignored automatically.

**A VISA instrument hangs the bus (e.g. the Rigol after an interrupted transfer).** Power-cycle the instrument.
The application keeps working: scans run in the background and report "VISA is not answering".

**Nothing found in Devices → Rescan.** Check the instrument is on and that Keysight Connection Expert / NI MAX
sees it. Serial instruments: check Device Manager for the COM port.

**The app won't start from the launcher.** Use option **D** in `launch_apps.bat` to see the error in a console.
"No module named …" → run option **4** (install), or set `CONDA_ENV` to the environment you installed into.

**Where is the log?** Devices → Logs…, or `labtools.log` next to the settings file.

**PM100USB not found.** It's a USB-TMC instrument and should appear in VISA as `USB0::0x1313::0x8072::…`. If
Thorlabs' software has bound it to its own driver, VISA can't see it; switch it to the VISA-compatible driver
with Thorlabs' driver switcher.

**PM100USB ignores a wavelength.** Outside the head's range the meter refuses it; the log shows the meter's
message and the head panel shows the head's range.

**Splicer not found over Bluetooth.** Close the phone app (one connection at a time) and scan again. The splicer
often doesn't advertise its serial service, so the list shows every device in range; ★ marks likely splicers
(names like AI-9 / AI8 / AI10X, or the FFE0 service). If it has an unexpected name, pick it from the list or type
its Bluetooth address (from the QR code on the machine, or its Bluetooth screen) and press "Connect address".
A device without the FFE0/FFE1 serial service is reported as "isn't the splicer".

**HP 8563E "External 10 MHz" doesn't stick.** A preset sets it back to internal; "Re-apply after a preset" (on by
default) re-selects it, and the reference you chose is applied whenever the analyzer connects.
