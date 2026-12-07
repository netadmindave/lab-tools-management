# PyInstaller spec: Lab Tools as a portable Windows program (all libraries inside, no Python needed on the PC).
#
#   build_exe.bat                → dist\Lab Tools.exe       one file (unpacks itself at each start)
#   build_exe.bat folder         → dist\Lab Tools\          one folder (copy the whole folder; starts much faster)
#   pyinstaller --clean --noconfirm packaging/lab_tools.spec            (the same, by hand; LT_ONEDIR=1 for a folder)
#
# Every built-in add-on goes in (as code and as files, because the add-on manager loads them from
# labtools/addons at run time), with what they import: pyvisa (GPIB / USB through the PC's VISA driver),
# pyserial, bleak (the splicer over Bluetooth). Add-ons in Documents\labtools addons still load, but can only use
# packages that are already inside the exe (it can't pip-install). Build with numpy from pip wheels, never
# Anaconda's numpy/scipy (Intel MKL: hundreds of MB, DLLs found only on the build PC).
import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

sys.path.insert(0, SPECPATH)
import build_check  # noqa: E402

_why = build_check.problem()
if _why and not os.environ.get("LT_ALLOW_CONDA"):
    raise SystemExit("Not building: " + _why)

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
PKG = os.path.join(ROOT, "labtools")
ONEDIR = bool(os.environ.get("LT_ONEDIR"))


def _files(sub):
    out = []
    for d, dirs, files in os.walk(os.path.join(PKG, sub)):
        dirs[:] = [x for x in dirs if x not in ("tests", "__pycache__")]
        for f in files:
            if not f.endswith((".pyc", ".pyo")):
                out.append((os.path.join(d, f), os.path.relpath(d, ROOT)))
    return out


datas = _files("addons") + _files("addon_template") + _files("docs")   # add-ons, the "new add-on" template + guide
datas.append((os.path.join(PKG, "gui", "icons"), "labtools/gui/icons"))   # window / taskbar icon
datas += collect_data_files("pyqtgraph", excludes=["**/examples/**", "**/opengl/**"])
for _f in os.listdir(os.path.join(ROOT, "docs")):                         # the guides, next to the program
    if _f.endswith(".md"):
        datas.append((os.path.join(ROOT, "docs", _f), "docs"))
ICON = os.path.join(SPECPATH, "labtools.ico")                             # the exe file's icon
EXE_NAME = "Lab Tools"                                                    # → "Lab Tools.exe"


def _mods(pkg, **kw):
    try:
        return collect_submodules(pkg, **kw)
    except Exception:                       # optional package not installed in the build Python
        return []


PG_SKIP = ("examples", "opengl", "jupyter", "canvas", "flowchart", "console", "multiprocess", "exporters.Matplotlib")
hidden = (_mods("labtools", filter=lambda m: ".tests" not in m and "addon_template" not in m)
          + _mods("pyqtgraph", filter=lambda m: not any(x in m for x in PG_SKIP))
          + _mods("pyvisa") + _mods("serial", filter=lambda m: "java" not in m and "posix" not in m)
          + _mods("bleak", filter=lambda m: "backends.bluezdbus" not in m and "corebluetooth" not in m
                  and "p4android" not in m)
          + _mods("winrt") + ["serial.tools.list_ports", "tomli"])
hidden = [h for h in hidden if h]

# not used by the app (scipy: labtools.dsp has its own root finder when scipy is missing)
EXCLUDE = ["scipy", "tkinter", "matplotlib", "IPython", "pytest", "PyQt5", "PyQt6", "PySide2", "pandas", "PIL",
           "lxml", "yaml", "chardet", "charset_normalizer", "sqlite3", "pyqtgraph.examples", "pyqtgraph.opengl",
           "OpenGL"]
EXCLUDE += ["PySide6." + m for m in (
    "QtQuick", "QtQuickWidgets", "QtQuick3D", "QtQml", "QtQmlModels", "QtPdf", "QtPdfWidgets", "QtWebEngineCore",
    "QtWebEngineWidgets", "QtWebChannel", "QtWebSockets", "Qt3DCore", "Qt3DRender", "QtMultimedia",
    "QtMultimediaWidgets", "QtCharts", "QtDataVisualization", "QtGraphs", "QtBluetooth", "QtPositioning",
    "QtSensors", "QtSql", "QtTest", "QtDesigner", "QtUiTools", "QtHelp", "QtRemoteObjects", "QtScxml",
    "QtSerialBus", "QtSerialPort", "QtSpatialAudio", "QtTextToSpeech", "QtLocation", "QtNfc", "QtHttpServer",
    "QtStateMachine", "QtConcurrent", "QtDBus")]

a = Analysis([os.path.join(SPECPATH, "entry.py")], pathex=[ROOT], datas=datas, hiddenimports=hidden,
             excludes=EXCLUDE, noarchive=False)

# Qt files the widgets app never loads: translations, Qt Quick / QML / PDF / Wayland libraries, and on Windows
# the software OpenGL renderer and the Direct3D shader compiler (both only for Qt Quick)
DROP = ("translations", "opengl32sw", "d3dcompiler", "Qt6Quick", "Qt6Qml", "Qt6Pdf", "Qt6VirtualKeyboard",
        "libQt6Quick", "libQt6Qml", "libQt6Pdf", "libQt6Wayland", "wayland", "egldeviceintegrations",
        "qml/", "qml\\")             # (QtOpenGL stays: pyqtgraph's plot code always imports it)
keep = lambda entry: not any(x in entry[0].replace("\\", "/") or x in str(entry[1]) for x in DROP)
a.binaries = [b for b in a.binaries if keep(b)]
a.datas = [d for d in a.datas if keep(d)]

pyz = PYZ(a.pure)

# a "Starting…" splash while the one-file exe unpacks (needs Tcl/Tk in the build Python; python.org has it)
splash = None
if not ONEDIR:
    try:
        import tkinter  # noqa: F401
        splash = Splash(os.path.join(SPECPATH, "splash.png"), binaries=a.binaries, datas=a.datas,
                        text_pos=(18, 122), text_size=10, text_color="#9AA4B2", minify_script=True)
    except Exception:
        splash = None

if ONEDIR:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name=EXE_NAME, console=False, upx=False, icon=ICON)
    coll = COLLECT(exe, a.binaries, a.datas, name=EXE_NAME, upx=False)
else:
    extra = [splash, splash.binaries] if splash else []
    exe = EXE(pyz, a.scripts, *extra, a.binaries, a.datas, [], name=EXE_NAME, console=False, upx=False,
              runtime_tmpdir=None, debug=False, strip=False, icon=ICON)
