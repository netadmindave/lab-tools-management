import pytest

from labtools import SafetyError


def test_emission_off_on_connect_and_format_lock(bench):
    sk = bench.superk
    assert not sk.get_emission()
    with pytest.raises(SafetyError):
        sk.set_frequency_hz(15000)               # register format not confirmed yet


def test_interbus_crc_and_stuffing():
    from labtools_addons.superk import crc16_ccitt, stuff, unstuff
    assert crc16_ccitt(b"123456789") == 0x31C3
    raw = bytes([0x0A, 0x0D, 0x5E, 0x41])
    assert bytes(unstuff(stuff(bytearray(raw)))) == raw
