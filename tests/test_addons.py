"""The add-on system: manifests, enable/disable, dependencies, rollback, first-load installs, template."""
import sys
import textwrap

import pytest

from labtools import addonkit, discovery, sim
from labtools.addonkit import REGISTRY, installer
from labtools.addonkit.manifest import _mini_toml, read_manifest
from labtools.settings import Settings


@pytest.fixture
def fresh(all_addons, tmp_path):
    """Empty registry for the test; every built-in add-on is loaded again afterwards."""
    addonkit.reset()
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [str(tmp_path / "mine")])
    (tmp_path / "mine").mkdir()
    yield s, tmp_path / "mine"
    sim.uninstall()
    addonkit.reset()
    addonkit.load_enabled(all_addons, include_all=True, auto_install=False)


def _write_addon(folder, aid, body="def register(api):\n    pass\n", **manifest):
    d = folder / aid
    d.mkdir()
    lines = [f'id = "{aid}"', f'name = "{manifest.pop("name", aid)}"']
    for k, v in manifest.items():
        lines.append(f"{k} = " + (f'"{v}"' if isinstance(v, str) else repr(v).replace("'", '"').replace("True", "true").replace("False", "false")))
    (d / "addon.toml").write_text("\n".join(lines) + "\n")
    (d / "__init__.py").write_text(textwrap.dedent(body))
    return d


BUILTIN = {"rigol_mho5104", "wbsg2", "jds6600", "aq6370c", "tunable_lasers", "superk", "pm100usb", "splicer", "hp8563e"}


def test_builtin_addons_have_valid_manifests():
    infos = {i.id: i for i in (read_manifest(p, True) for p in sorted(addonkit.BUILTIN_DIR.iterdir()) if p.is_dir())
             if i is not None}
    assert BUILTIN == set(infos)
    assert all(i.state != "error" for i in infos.values())


def test_mini_toml_matches_tomllib():
    import tomllib
    text = (addonkit.BUILTIN_DIR / "aq6370c" / "addon.toml").read_text()
    assert _mini_toml(text) == tomllib.loads(text)


def test_only_enabled_addons_load_and_core_alone_works(fresh):
    s, _ = fresh
    for aid in addonkit.scan(s):
        s.set(f"addons.enabled.{aid}", aid == "pm100usb")
    infos = addonkit.load_enabled(s, auto_install=False)
    assert set(REGISTRY.addons) == {"pm100usb"}
    assert infos["rigol_mho5104"].state == "disabled"
    assert set(REGISTRY.roles) == {"powermeter"} and REGISTRY.roles_with("scope") == []
    sim.install(speed=60, settings=s)
    found = {f.kind for f in discovery.scan_all().found}
    assert found == {"pm100usb"}                                   # only the enabled add-on's instrument


def test_dependency_must_be_enabled(fresh):
    s, mine = fresh
    _write_addon(mine, "child", depends=["pm100usb"])
    for aid in addonkit.scan(s):
        s.set(f"addons.enabled.{aid}", aid == "child")
    infos = addonkit.load_enabled(s, auto_install=False)
    assert infos["child"].state == "missing dependency" and not REGISTRY.addons


def test_broken_addon_is_rolled_back_and_others_load(fresh):
    s, mine = fresh
    _write_addon(mine, "broken_one", "def register(api):\n    api.add_role('x', 'X', ['k'])\n    raise RuntimeError('boom')\n")
    _write_addon(mine, "good_one", "def register(api):\n    api.add_role('y', 'Y', ['k2'])\n")
    infos = addonkit.load_enabled(s, only=["broken_one", "good_one"], auto_install=False)
    assert infos["broken_one"].state == "error" and "boom" in infos["broken_one"].error
    assert "x" not in REGISTRY.roles and "y" in REGISTRY.roles


def test_bad_id_is_reported_not_loaded(fresh):
    s, mine = fresh
    d = _write_addon(mine, "okname")
    (d / "addon.toml").write_text('id = "Other-Name"\nname = "x"\n')
    info = addonkit.scan(s)["Other-Name"]
    assert info.state == "error"


def test_first_load_installs_missing_requirements(fresh):
    s, mine = fresh
    _write_addon(mine, "needs_pkg", requires=["definitely-not-installed-pkg-xyz>=1.0"])
    calls = []

    def fake_installer(reqs, info):
        calls.append((list(reqs), info.id))
        return False                                   # pretend pip failed
    infos = addonkit.load_enabled(s, only=["needs_pkg"], installer=fake_installer)
    assert calls == [(["definitely-not-installed-pkg-xyz>=1.0"], "needs_pkg")]
    assert infos["needs_pkg"].state == "needs install"
    # satisfied requirements never trigger an install
    _write_addon(mine, "has_pkg", requires=["numpy"])
    calls.clear()
    infos = addonkit.load_enabled(s, only=["has_pkg"], installer=fake_installer)
    assert calls == [] and infos["has_pkg"].state == "loaded"
    assert s.get("addons.installed.has_pkg.version") == "0.0.0"


def test_requirement_checks():
    assert installer.is_satisfied("numpy")
    assert not installer.is_satisfied("numpy>=999")
    assert not installer.is_satisfied("definitely-not-installed-pkg-xyz")
    assert installer.pip_command(["x"])[:4] == [sys.executable, "-m", "pip", "install"]


def test_user_folder_overrides_builtin(fresh):
    s, mine = fresh
    _write_addon(mine, "superk", "def register(api):\n    api.add_role('mine', 'Mine', ['k'])\n", name="My SuperK")
    infos = addonkit.scan(s)
    assert infos["superk"].name == "My SuperK" and infos["superk"].overrides_builtin
    addonkit.load_enabled(s, only=["superk"], auto_install=False)
    assert "mine" in REGISTRY.roles


def test_template_creates_a_working_addon(fresh):
    s, mine = fresh
    path = addonkit.create_from_template(mine, "keithley2000", "Keithley 2000 multimeter")
    assert (path / "tests" / "test_keithley2000.py").exists()
    info = addonkit.scan(s)["keithley2000"]
    assert info.name == "Keithley 2000 multimeter" and info.state != "error"
    mod = addonkit.load("keithley2000", s, auto_install=False)
    sim.install(speed=60, settings=s)
    f = next(f for f in discovery.scan_all().found if f.kind == "keithley2000")
    dev = discovery.open_found(f)
    assert dev.identify().model == mod.MODEL_MATCH
    dev.set_function("VDC")
    assert abs(dev.measure() - 1.23456) < 1e-3
    assert REGISTRY.windows[0].get().__name__ == "Keithley2000Window"
    dev.close()
    with pytest.raises(FileExistsError):
        addonkit.create_from_template(mine, "keithley2000", "again")
