"""Signal Fire splicer driver: local Bluetooth LE only (no network code anywhere in this add-on).

The driver is synchronous (it runs on the Lab Tools worker thread). It talks to a *transport* with
``send(bytes)`` and a receive callback: ``BleakTransport`` for the real splicer, or the simulator's
transport in tests. Only commands in ``protocol.ALLOWED`` can be sent.
"""
from __future__ import annotations

import collections
import threading
import time
from typing import Any, Callable, Dict, List, Optional

from labtools.core.base import Identity
from . import protocol as P


class SplicerError(RuntimeError):
    pass


class BleakTransport:
    """BLE serial bridge (FFE0 / FFE1) through bleak, on its own asyncio loop thread."""

    def __init__(self, address: str, timeout: float = 15.0):
        import asyncio
        from bleak import BleakClient
        self._asyncio = asyncio
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self.loop.run_forever, daemon=True, name="splicer-ble")
        self.thread.start()
        self.on_data: Callable[[bytes], None] = lambda b: None
        self.client = BleakClient(address, timeout=timeout)

        async def go():
            await self.client.connect()
            await self.client.start_notify(P.CHAR_UUID, lambda _c, d: self.on_data(bytes(d)))
        self._run(go(), timeout + 5)

    def _run(self, coro, timeout=10.0):
        return self._asyncio.run_coroutine_threadsafe(coro, self.loop).result(timeout)

    def send(self, frame: bytes) -> None:
        async def go():
            for i in range(0, len(frame), P.BLE_CHUNK):
                await self.client.write_gatt_char(P.CHAR_UUID, frame[i:i + P.BLE_CHUNK], response=False)
        self._run(go())

    def close(self) -> None:
        async def go():
            try:
                await self.client.disconnect()
            except Exception:
                pass
        try:
            self._run(go(), 5)
        finally:
            self.loop.call_soon_threadsafe(self.loop.stop)


class Splicer:
    KIND = "splicer"
    LABEL = "Signal Fire fiber splicer"
    OPTIONS = ()

    def __init__(self, address: str, transport=None):
        self.address = address
        self._reader = P.FrameReader()
        self._q: Dict[int, collections.deque] = collections.defaultdict(collections.deque)
        self._cv = threading.Condition()
        self._io = threading.Lock()                # one exchange at a time
        self.t = transport or BleakTransport(address)
        self.t.on_data = self._on_data

    # ---- plumbing ------------------------------------------------------------------------------------
    def _on_data(self, chunk: bytes) -> None:
        frames = self._reader.feed(chunk)
        if frames:
            with self._cv:
                for cmd, data in frames:
                    self._q[cmd].append(data)
                self._cv.notify_all()

    def _wait(self, cmd: int, timeout: float) -> Optional[bytes]:
        end = time.time() + timeout
        with self._cv:
            while not self._q[cmd]:
                left = end - time.time()
                if left <= 0:
                    return None
                self._cv.wait(left)
            return self._q[cmd].popleft()

    def _clear(self, *cmds):
        with self._cv:
            for c in cmds:
                self._q[c].clear()

    def request(self, cmd: int, data: bytes = b"\x55", reply: Optional[int] = None, timeout: float = 3.0) -> bytes:
        reply = cmd if reply is None else reply
        frame = P.build(cmd, data)                 # raises NotAllowed for anything not traced
        with self._io:
            self._clear(reply)
            self.t.send(frame)
            r = self._wait(reply, timeout)
        if r is None:
            raise SplicerError(f"no 0x{reply:02X} reply to 0x{cmd:02X} within {timeout:g} s")
        return r

    def close(self) -> None:
        self.t.close()

    # ---- identity / poll -----------------------------------------------------------------------------
    def identify(self) -> Identity:
        return Identity(self.KIND, model="Signal Fire splicer", serial=self.address, raw=self.address)

    def poll(self) -> Dict[str, Any]:
        return self.summary()

    # ---- records -------------------------------------------------------------------------------------
    def handshake(self) -> bytes:
        """0x35 as the app sends it before reading; the reply is shown raw (its meaning wasn't traced)."""
        with self._io:
            self.t.send(P.build(0x35))
        time.sleep(0.3)
        return b""

    def summary(self) -> Dict[str, int]:
        return P.parse_summary(self.request(0x25))

    def latest_record(self) -> int:
        return P.parse_latest(self.request(0x49))

    def record(self, number: int, with_image: bool = True, timeout: float = 8.0) -> Optional[Dict[str, Any]]:
        """Read one record by number. Image chunks (0x22) that follow are collected as a raw blob: the app
        decodes them with native code (libJNI_CRC ImageDecompress2), which this add-on doesn't have."""
        frame = P.build(0x4A, bytes([(number >> 8) & 0xFF, number & 0xFF]))
        with self._io:
            self._clear(0x23, 0x22)
            self.t.send(frame)
            body = self._wait(0x23, timeout)
            if body is None:
                raise SplicerError(f"record {number}: no reply")
            rec = P.parse_record(body)
            if rec is None:
                return None
            rec["number"] = number
            if with_image and rec["has_image"]:
                parts, total = {}, None
                while total is None or len(parts) < total:
                    c = self._wait(0x22, timeout)
                    if c is None:
                        rec["image_note"] = f"image incomplete ({len(parts)}/{total or '?'} chunks)"
                        break
                    got = P.parse_image_chunk(c)
                    if got:
                        total, idx, data = got
                        parts[idx] = data
                rec["image_raw"] = b"".join(parts[k] for k in sorted(parts))
        return rec

    def records(self, first: int, last: int, with_images=False, progress=None, stop=None) -> List[Dict[str, Any]]:
        out = []
        for n in range(first, last + 1):
            if stop is not None and stop.is_set():
                break
            try:
                r = self.record(n, with_images)
                if r:
                    out.append(r)
            except SplicerError as e:
                out.append({"number": n, "error": str(e)})
            if progress:
                progress(n - first + 1, last - first + 1)
        return out

    # ---- fiber programs ------------------------------------------------------------------------------
    def program(self, page: int = 8) -> Dict[str, Any]:
        """page 0-7 = that program, 8 = the current one."""
        d = P.parse_program(self.request(0x11, bytes([page])))
        if d is None:
            raise SplicerError("short fiber-program reply")
        return d

    def write_program(self, page: int, changes: Dict[str, Any]) -> Dict[str, Any]:
        cur = self.program(page)
        self.request(0x10, P.program_payload(cur["_raw"], changes), reply=0x10)
        return self.program(page)

    # ---- heater --------------------------------------------------------------------------------------
    def heater(self) -> Dict[str, Any]:
        d = P.parse_heater(self.request(0x15))
        if d is None:
            raise SplicerError("short heater reply")
        return d

    def write_heater(self, **kw) -> Dict[str, Any]:
        cur = self.heater()
        self.request(0x14, P.heater_payload(cur["_raw"], **kw), reply=0x14)
        return self.heater()

    # ---- language ------------------------------------------------------------------------------------
    def language(self) -> Dict[str, Any]:
        d = P.parse_language(self.request(0x13))
        if d is None:
            raise SplicerError("short language reply")
        return d

    def set_language(self, code: int) -> Dict[str, Any]:
        cur = self.language()
        with self._io:                             # the app doesn't wait for a reply to 0x12
            self.t.send(P.build(0x12, P.language_payload(cur["_raw"], code)))
        time.sleep(0.5)
        return self.language()


def scan(timeout: float = 6.0) -> List[Dict[str, Any]]:
    """BLE scan for the splicer's serial-bridge service. Run it off the GUI thread."""
    import asyncio
    from bleak import BleakScanner

    async def go():
        found = await BleakScanner.discover(timeout=timeout, return_adv=True)
        out = []
        for addr, (dev, adv) in found.items():
            uuids = [u.lower() for u in (adv.service_uuids or [])]
            if P.SERVICE_UUID in uuids:
                out.append({"address": dev.address, "name": dev.name or adv.local_name or "", "rssi": adv.rssi})
        return out
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(go())
    finally:
        loop.close()
