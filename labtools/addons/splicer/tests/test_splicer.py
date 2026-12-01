"""Splicer: frames match the OEM app byte for byte; unsafe commands can't be sent; end to end via the sim."""
import pytest


def P():
    from labtools_addons.splicer import protocol
    return protocol


def test_frames_match_the_app(all_addons):
    p = P()
    assert p.build(0x11, b"\x08").hex() == "7e7e110001086527aa"            # FiberTypeAct / SettingAct
    for body, crc in (("7e7ea6000155", 0x28C1), ("7e7ea1000100", 0x6300), ("7e7ea1000101", 0xA3C1)):
        assert p.crc16(bytes.fromhex(body)) == crc                          # FiberLightAct frames
    r = p.FrameReader()
    frame = bytes.fromhex("7e7e110001086527aa")
    assert r.feed(frame[:4]) == [] and r.feed(frame[4:]) == [(0x11, b"\x08")]
    assert r.feed(bytes.fromhex("7e7e110001086528aa")) == [] and r.bad == 1   # bad CRC dropped


def test_lock_and_untraced_commands_cannot_be_sent(all_addons):
    p = P()
    for cmd in (0x4F, 0x50, 0x51, 0x60, 0x61, 0x67, 0x68, 0x69, 0xF1, 0x28, 0xFC, 0x44):
        with pytest.raises(p.NotAllowed):
            p.build(cmd)


def test_end_to_end_through_the_simulator(world):
    from labtools_addons.splicer.driver import Splicer
    from labtools_addons.splicer.sim import SIM_ADDRESS, SimTransport
    d = Splicer(SIM_ADDRESS, transport=SimTransport(world.splicer))
    assert d.summary() == {"welds_done": 220, "unread": 0} and d.latest_record() == 219
    r = d.record(219)                                           # a real record captured from an AI-9
    assert r["datetime"] == "2026-10-18 15:17:26" and r["result"] == "OK" and r["loss_db"] == 0.0
    assert r["battery"] == 100 and r["has_image"] is False and r["record_id"] == 1
    assert r["weld_params"].startswith("00 00 5d 1e")              # the SM program the splice used
    f = d.record(218)
    assert f["datetime"] == "2026-10-18 15:16:50" and f["result"] == "failed" and f["loss_db"] is None
    assert d.record(99) is None
    prog = d.program(3)                                         # real SM values (the app's screen agrees)
    assert prog["program"] == 3 and prog["splice_voltage"] == 930 and prog["splice_time"] == 3000
    assert prog["discharge_center"] == 306 and prog["overlap"] == 8 and prog["cleave_angle_max"] == 3.0
    assert prog["mode_a"] == 1 and prog["mode_b"] == 1                          # Standard, Cladding align
    new = d.write_program(3, {"splice_voltage": 1200, "discharge_center": 300})     # (simulator only)
    assert new["splice_voltage"] == 1200 and new["discharge_center"] == 300
    assert bytes(world.splicer.programs[3])[15] == prog["_raw"][15]         # untouched bytes kept
    with pytest.raises(ValueError):
        d.write_program(3, {"overlap": 500})
    h0 = d.heater()
    assert h0["selected"] == 4 and h0["times"][4] == 15 and h0["switch_on"]        # real: Customize 15 s, pre-heat on
    h = d.write_heater(selected=2, times=[30, 25, 22, 15, 40])
    assert h["selected"] == 2 and h["times"][2] == 22 and h["switch_on"]
    assert d.set_language(3)["code"] == 3
    assert not set(world.splicer.sent) - set(P().ALLOWED)                   # only allowlisted commands went out


def test_likely_splicer_names(all_addons):
    from labtools_addons.splicer.driver import likely_splicer
    from labtools_addons.splicer.protocol import SERVICE_UUID
    for n in ("AI-9", "AI8", "AI10X", "AI-X2", "SignalFire-1234", "SF-200"):
        assert likely_splicer(n, []), n
    for n in ("Headphones", "JBL Flip", "", "Galaxy Watch"):
        assert not likely_splicer(n, []), n
    assert likely_splicer("", [SERVICE_UUID.upper()])            # advertises the serial service


def test_handshake_then_last_records(world):
    """The app sends 0x35 first (machine number), then reads backwards from the latest record."""
    from labtools_addons.splicer.driver import Splicer
    from labtools_addons.splicer.sim import SIM_ADDRESS, SimTransport
    d = Splicer(SIM_ADDRESS, transport=SimTransport(world.splicer))
    ident = d.identify()
    assert ident.serial == "W33R25074611" and ident.model == "Signal Fire AI-9"
    r = d.records_last(8)
    assert r["latest"] == 219 and [x["number"] for x in r["records"]] == [219, 218, 217, 216, 215]
    assert r["empty"] == 3 and r["errors"] == 0 and r["unrecognised"] == 0
    assert any("→ 7e 7e 35" in line for line in d.raw) and d.options() == []


def test_splicer_window_records_flow(world, tmp_path):
    import time
    from PySide6.QtWidgets import QApplication
    from labtools import discovery
    from labtools.gui.main_window import MainWindow
    from labtools.settings import Settings
    from labtools_addons.splicer.sim import SIM_ADDRESS
    app = QApplication.instance() or QApplication([])

    def pump(sec, until=lambda: False):
        t = time.time()
        while time.time() - t < sec and not until():
            app.processEvents()
            time.sleep(0.01)
    s = Settings(tmp_path / "s.json", autosave=False)
    s.set("addons.dirs", [])
    win = MainWindow(s, simulated=True)
    win.connect_role("splicer", discovery.Found("splicer", SIM_ADDRESS, "BLE", how="test", status="new"))
    pump(5, lambda: win.hub.has("splicer"))
    win.open_window("splicer")
    w = win.windows["splicer"]
    assert [w.tabs.tabText(i) for i in range(w.tabs.count())] == ["Control", "Fiber programs", "Heater", "Language",
                                                                  "About"]                 # no Setup tab
    w.read_summary()
    pump(4, lambda: "done" in w.status.text())
    assert w.r_machine.findChildren(type(w.status))[-1].text() == "AI-9:W33R25074611"
    w.e_count.setValue(8)
    w.download()
    pump(6, lambda: "records," in w.status.text())
    assert "5 records, 3 empty, 0 unrecognised, 0 errors" in w.status.text(), w.status.text()
    assert w.list.count() == 5
    win.close()
    pump(0.3)


def test_real_frames_from_an_ai9(all_addons):
    """Complete frames captured from a Signal Fire AI-9 (raw log): CRC, length and parsing all agree."""
    from labtools_addons.splicer import protocol as P
    frames = [
        "7e 7e 35 00 11 41 49 2d 39 3a 57 33 33 52 32 35 30 37 34 36 31 31 45 ec aa",
        "7e 7e 25 00 08 00 00 00 dc 00 00 00 00 e2 0e aa",
        "7e 7e 49 00 02 00 db 4c b3 aa",
        "7e 7e 11 00 10 00 00 5d 1e 01 14 0c 14 08 1e 01 01 32 82 8e 00 e5 a6 aa",
        "7e 7e 15 00 08 04 14 12 11 10 0f 00 00 71 be aa",
        "7e 7e 23 00 47 1a 0a 12 0f 10 32 01 63 00 00 00 01 " + "00 " * 26 + "5d 1e 01 14 0c 14 08 1e 01 01 32 82 8e 00 "
        "01 01 01 05 04 04 04 09 08 06 06 12 00 00 00 64 00 00 03 f3 59 aa",
    ]
    r = P.FrameReader()
    got = dict(r.feed(bytes.fromhex(" ".join(frames).replace(" ", ""))))
    assert r.bad == 0 and set(got) == {0x35, 0x25, 0x49, 0x11, 0x15, 0x23}
    assert P.parse_handshake(got[0x35]) == "AI-9:W33R25074611"
    assert P.parse_summary(got[0x25]) == {"welds_done": 220, "unread": 0} and P.parse_latest(got[0x49]) == 219
    prog = P.parse_program(got[0x11])
    assert (prog["splice_voltage"], prog["splice_time"], prog["discharge_center"]) == (930, 3000, 306)
    assert P.parse_heater(got[0x15])["selected"] == 4
    rec = P.parse_record(got[0x23])
    assert rec["datetime"] == "2026-10-18 15:16:50" and rec["result"] == "failed" and rec["record_id"] == 3
    # and our own request frames are byte-identical to what went out on the bench
    assert P.build(0x4A, bytes([0, 0xDB])).hex(" ") == "7e 7e 4a 00 02 00 db 4c f7 aa"
    assert P.build(0x35).hex(" ") == "7e 7e 35 00 01 55 6c ec aa"
