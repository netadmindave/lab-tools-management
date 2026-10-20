"""__ADDON_NAME__ — labtools add-on.

Files
  driver.py   the instrument class (no Qt; importable from scripts)
  window.py   the GUI window (imported only when the GUI runs)
  sim.py      simulated instrument for ``--sim`` and tests
  tests/      pytest checks against the simulator

Scripting::

    import labtools
    mod = labtools.addon("__ADDON_ID__")
    with mod.__CLASS__.find() as inst:
        print(inst.measure())
"""
from __future__ import annotations

from .driver import MODEL_MATCH, __CLASS__


def _classify(idn: str):
    """Return this add-on's kind if the *IDN? reply is our instrument, else None."""
    return "__KIND__" if MODEL_MATCH.upper() in idn.upper() else None


def _summary(d):
    """One line for the Overview 'Bench instruments' table."""
    v = d.get("value")
    return f"{v:.6g} {d.get('unit', '')}" if isinstance(v, float) else ""


def register(api):
    # 1. the driver and the role it fills ("dmm", "scope", "psu" …). Capabilities let other add-ons find it.
    api.add_device("__KIND__", __CLASS__, "__ADDON_NAME__")
    api.add_role("__ROLE__", "__ADDON_NAME__", ["__KIND__"], capabilities=("meter",), poll_s=1.0, bench_row=True)

    # 2. discovery: a VISA instrument that answers *IDN? only needs a classifier.
    #    (serial instruments: api.add_serial_probe + api.add_opener(kind, api.serial_opener(Class, baud)))
    api.add_visa_classifier(_classify)

    # 3. GUI: a separate window (or api.add_page for a main-window page)
    api.add_window("__ROLE__", "__ADDON_NAME__ ↗", "window:__CLASS__Window", role="__ROLE__")
    api.add_summary("__ROLE__", _summary)

    # 4. outputs that Safe standby / quit must switch off
    api.add_safe_standby("__ROLE__", "__ADDON_NAME__ output OFF")

    # 5. the 10 MHz reference list on the Overview (mode "switch" uses the bool option named here;
    #    "auto" = switches by itself; "always" = hard-wired; "status" = read-only). Poll must report it.
    api.add_reference("__ROLE__", "rear 10 MHz REF IN", "switch", status=lambda d: d.get("ext_ref"), option="ext_ref")

    # 6. simulator
    api.add_sim("sim:install")
