# Installation

Lab Tools Management is a Windows desktop application (PySide6 / Qt) written in Python. It also runs on Linux and macOS
for development and with the simulator, but the instrument drivers are tested on Windows.

## Requirements

* Windows 10 or 11
* Python 3.11 or newer (developed on 3.14) — Anaconda or a plain python.org install both work
* A VISA library for GPIB / USB-TMC instruments: Keysight IO Libraries Suite (IVI VISA) or NI-VISA
* Bluetooth LE adapter (for the fiber splicer)

The Python dependencies (numpy, scipy, PySide6, pyqtgraph, pyserial, pyvisa, bleak) are installed
automatically.

## Install

```bat
git clone https://github.com/netadmindave/lab-tools-management.git
cd lab-tools-management
python -m pip install -e .
```

`-e` (editable) means updates you pull or unzip into the folder take effect without reinstalling.
For the test suite: `python -m pip install -e .[test]`.

## Portable program (Windows 10 / 11, 64-bit)

The whole application with Python and every library inside (numpy, PySide6, pyqtgraph, pyvisa, pyserial, bleak)
— nothing to install on the PC that runs it except the VISA library for GPIB / USB instruments. Settings are
shared with the installed app (same per-user settings file).

* **One file:** `build_exe.bat` → `dist\Lab Tools.exe`. It unpacks itself on every start (a "Starting…" window shows
  meanwhile), so it opens a few seconds slower, more where antivirus scans it.
* **One folder:** `build_exe.bat folder` → `dist\Lab Tools\`. Copy the whole folder; run `Lab Tools.exe` in it.
  Nothing is unpacked, so it starts almost instantly.
* `build_exe.bat` makes its own clean build environment: from a python.org Python 3.11–3.13 if there is one
  (`.build-venv` in the project folder), otherwise from Anaconda / Miniconda (a private environment in
  `%LOCALAPPDATA%\labtools-build\conda`; your own environments aren't touched). Either way numpy etc. come from pip
  wheels: Anaconda's numpy adds Intel MKL (hundreds of MB) and DLLs that exist only on the build PC, and the build
  refuses those.
* **Or let GitHub build both:** Actions → "Build portable exe" → Run workflow; download `LabTools-windows` (the exe
  and `Lab Tools-folder.zip`). A tag like `v0.1.2` attaches them to that release.
* Every built-in add-on is inside. Add-ons in `Documents\labtools addons` still load, but only with packages already
  in the exe: it can't pip-install (Settings → Add-ons shows the import error if one is missing).
* If it can't start, it says why in a message box and writes `LabTools-error.log` (next to the exe, or in
  `%LOCALAPPDATA%\labtools`).
* `"Lab Tools.exe" --sim` runs it without hardware; `"Lab Tools.exe" cli roles` is the command-line tool.

## Launch

```bat
lab-tools                 the application
lab-tools --sim           against the built-in simulator (no hardware)
lab-tools-cli -h              the command-line tool (see docs/cli.md)
```

`python -m labtools.gui.app` works too.

### Windows launcher (Anaconda)

`launch_apps.bat` (in the folder above the three application folders) activates your conda environment and
offers a menu for all three applications, without console windows. Set `CONDA_ENV` at the top of the file to the
environment you installed into. Its option **4** runs `pip install -e .` in each application folder; **D**
starts an application with a console window, to see why it won't start.

## Check the install

```bat
python -m pytest            (needs the [test] extra; everything runs against the simulator)
lab-tools --sim
```
