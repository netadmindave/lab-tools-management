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
    assert d.summary() == {"welds_done": 5, "unread": 0} and d.latest_record() == 5
    r = d.record(2)
    assert r["datetime"] == "2026-10-17 09:30:02" and r["loss_db"] == 0.04 and r["success"] == 1
    assert r["x_left_x"] == 300 and r["y_right_bottom_y"] == 311 and r["image_raw"] == bytes(range(20))
    assert d.record(99) is None
    prog = d.program(3)
    assert prog["program"] == 3 and prog["splice_voltage"] == 1000 and prog["discharge_center"] == 325
    new = d.write_program(3, {"splice_voltage": 1200, "discharge_center": 300})
    assert new["splice_voltage"] == 1200 and new["discharge_center"] == 300
    assert bytes(world.splicer.programs[3])[15] == prog["_raw"][15]         # untouched bytes kept
    with pytest.raises(ValueError):
        d.write_program(3, {"overlap": 500})
    h = d.write_heater(selected=2, times=[30, 25, 22, 15, 40])
    assert h["selected"] == 2 and h["times"][2] == 22 and h["switch_on"]
    assert d.set_language(3)["code"] == 3
    assert not set(world.splicer.sent) - set(P().ALLOWED)                   # only allowlisted commands went out
