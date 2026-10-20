import json
import time

from labtools.settings import Settings


def test_dotted_keys_and_autosave(tmp_path):
    p = tmp_path / "s.json"
    s = Settings(p, autosave_delay=0.05)
    s.set("ui.lock.window_hz", 8.0)
    s.set("ui.scope.depth", 1_000_000)
    time.sleep(0.3)
    data = json.loads(p.read_text())
    assert data["ui"]["lock"]["window_hz"] == 8.0
    assert Settings(p).get("ui.scope.depth") == 1_000_000


def test_backup_used_when_main_file_is_corrupt(tmp_path):
    p = tmp_path / "s.json"
    s = Settings(p, autosave=False)
    s.set("a", 1); s.save()
    s.set("a", 2); s.save()          # previous version -> s.json.bak
    p.write_text("{ not json")
    assert Settings(p).get("a") == 1


def test_device_state_round_trip(tmp_path):
    s = Settings(tmp_path / "s.json", autosave=False)
    s.save_device_state("opl1", {"pll_gain_db": -52.0})
    s.flush()
    assert Settings(tmp_path / "s.json").device_state("opl1") == {"pll_gain_db": -52.0}


def test_get_returns_copies(tmp_path):
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("ui.x", {"a": [1]})
    s.get("ui.x")["a"].append(2)
    assert s.get("ui.x") == {"a": [1]}
