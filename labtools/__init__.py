"""labtools — a modular control shell for the lab bench.

The core is a shell: settings, device discovery, worker threads, the GUI frame and the
simulator. Every instrument, page and process comes from an add-on folder:

* modules — ``comb_lock`` (FFC-100, comb OPL, SLICE-FPGA-II, GPS lock) and
  ``laser_lock`` (tunable laser, OPL #2, Rigol, Laser lock page)
* tools   — one add-on per instrument (HP 8563E, AQ6370C, HP 8163A, WB-SG2, GH-CJDS66, SuperK)

Scripting::

    import labtools
    from labtools import discovery

    with discovery.connect_all() as bench:   # loads the enabled add-ons, finds instruments by serial
        print(bench.opl1.servo_on())

    jds = labtools.addon("jds6600")          # one add-on's package (requirements installed on first use)
    with jds.JDS6600.find() as gen:
        gen.set_frequency_hz(1, 1e6)

Writing an add-on: ``labtools/docs/ADDON_GUIDE.md``.
"""

__version__ = "0.1.0"

from .core.base import Device, DeviceError, Identity, SafetyError  # noqa: F401
from .settings import Settings, default_settings_path              # noqa: F401
from . import datafile                                               # noqa: F401  (CSV with bench-state header)


def load_addons(settings=None, **kw):
    """Load the add-ons enabled in the settings file (installing requirements on first use)."""
    from .addonkit import load_enabled
    return load_enabled(settings if settings is not None else Settings(), **kw)


def addon(addon_id: str, settings=None):
    """Load one add-on (and its dependencies), even if it is unchecked, and return its package."""
    from .addonkit import load
    return load(addon_id, settings if settings is not None else Settings())
