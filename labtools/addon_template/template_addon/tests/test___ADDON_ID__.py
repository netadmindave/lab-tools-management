"""Run with:  python -m pytest <this folder>   (uses the simulator, no hardware)."""
from pathlib import Path

import pytest

import labtools
from labtools import discovery, sim
from labtools.settings import Settings


@pytest.fixture
def inst(tmp_path):
    from labtools import addonkit
    addonkit.reset()
    settings = Settings(tmp_path / "s.json", autosave=False)
    settings.set("addons.dirs", [str(Path(__file__).resolve().parents[2])])   # the folder holding this add-on
    mod = labtools.addon("__ADDON_ID__", settings)
    sim.install(settings=settings)
    f = next(f for f in discovery.scan_all().found if f.kind == "__KIND__")
    dev = discovery.open_found(f)
    yield mod, dev
    dev.close()
    sim.uninstall()
    addonkit.reset()


def test_identify_and_measure(inst):
    mod, dev = inst
    assert mod.MODEL_MATCH in dev.identify().model
    dev.set_function("VDC")
    assert abs(dev.measure() - 1.23456) < 1e-3


def test_output_needs_confirm_and_restore_never_turns_it_on(inst):
    from labtools import SafetyError
    _, dev = inst
    with pytest.raises(SafetyError):
        dev.set_output(True)
    dev.restore({"output_v": 2.0, "output_on": True})
    assert not dev.output_on()


def test_every_option_reads_back(inst):
    _, dev = inst
    vals = dev.read_options()
    assert not vals.pop("_errors", {}) and vals["function"] == "VDC"
    assert dev.write_option("nplc", 10.0) == 10.0 and dev.write_option("ext_ref", True) is True
