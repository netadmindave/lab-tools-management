from labtools import discovery
from labtools.addonkit import REGISTRY


def test_scan_finds_every_simulated_instrument(world):
    res = discovery.assign_roles(discovery.scan_all())
    kinds = {f.kind for f in res.found}
    assert {"wbsg2", "superk", "hp8168", "sws17101", "aq6370c", "rigol_mho5104", "jds6600", "pm100usb", "hp8563e"} <= kinds
    assert all(f.address not in ("COM5", "COM6") for f in res.found)      # Bluetooth serial ports skipped
    assert res.assignments["fgen"].serial == "1906130042" and res.assignments["scope"].serial == "MHO5C283M0017"


def test_roles_follow_serial_numbers_when_ports_move(world):
    saved = {"fgen": {"kind": "jds6600", "serial": "1906130042", "address": "COM99"}}
    res = discovery.assign_roles(discovery.scan_all(), saved)
    f = res.assignments["fgen"]
    assert f.address == "COM7" and f.status == "moved"


def test_connect_all_remembers_roles(bench, settings):
    assert not bench.errors
    roles = settings.get("roles")
    assert roles["osa"]["kind"] == "aq6370c" and roles["fgen"]["serial"] == "1906130042"


def test_rescan_skips_already_open_ports(bench):
    res = discovery.scan_all(already_open=list(bench.scan.assignments.values()))
    assert sum(f.address == "COM7" for f in res.found) == 1               # listed once, as already open


def test_exclusive_probe_protects_its_port(world):
    """An FTDI port the WB-SG2 probe claims but that stays silent is not offered to other probes."""
    from labtools.core.serialio import PortInfo
    world.add_serial(PortInfo("COM30", "USB Serial Port (COM30)", "USB VID:PID=0403:6001", 0x0403, 0x6001, "X"),
                     lambda frame: b"", b"*", expected_baud=9600)
    res = discovery.scan_all()
    u = next(f for f in res.unknown if f.address == "COM30")
    assert "left alone" in u.how


def test_roles_view_tracks_the_registry(world):
    assert "laser_hp" in discovery.ROLES and discovery.ROLES["laser_hp"][1] == tuple(REGISTRY.roles["laser_hp"].kinds)
    assert REGISTRY.roles_with("scope") == ["scope"] and REGISTRY.roles_with("ble") == ["splicer"]


def test_claims_block_an_instrument_another_app_holds(world, tmp_path):
    """A live claim from another process: open refused, scan doesn't probe it. A dead one is ignored."""
    import json, os, subprocess, sys
    from labtools.core import claims
    other = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        addr = "GPIB1::1::INSTR"
        p = claims._path(addr)
        p.write_text(json.dumps({"app": "Laser Lock", "pid": other.pid, "address": addr}))
        assert claims.holder(addr) == "Laser Lock"
        f = discovery.Found("aq6370c", addr, "GPIB")
        try:
            discovery.open_found(f)
            assert False, "should have been refused"
        except claims.InUse as e:
            assert e.app == "Laser Lock"
        assert all(x.address != addr for x in discovery.scan_all().found)
    finally:
        other.kill(); other.wait()
    assert claims.holder(addr) is None                                      # its app is gone: stale
    dev = discovery.open_found(f)                                           # and the stale claim is taken over
    assert json.loads(p.read_text())["pid"] == os.getpid()
    dev.close(); claims.release(addr)
    assert not p.exists()
