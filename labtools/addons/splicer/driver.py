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
            if self.client.services.get_characteristic(P.CHAR_UUID) is None:
                found = sorted(str(sv.uuid) for sv in self.client.services)
                await self.client.disconnect()
                raise SplicerError(f"connected to {address}, but it has no FFE0/FFE1 serial service, so it isn't "
                                   f"the splicer (services: {', '.join(found) or 'none'})")
            await self.client.start_notify(P.CHAR_UUID, lambda _c, d: self.on_data(bytes(d)))
        try:
            self._run(go(), timeout + 5)
        except SplicerError:
            self.loop.call_soon_threadsafe(self.loop.stop)
            raise
        except Exception as e:
            self.loop.call_soon_threadsafe(self.loop.stop)
            raise SplicerError(f"couldn't connect to {address}: {e or type(e).__name__} — is the splicer on, in "
                               f"range, and not connected to the phone app?") from e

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
        self.raw = collections.deque(maxlen=600)      # every frame sent / received (hex), for diagnosis
        self.raw_cb: Optional[Callable[[str], None]] = None
        self.machine_no = ""
        self._hs = False
        self.t = transport or BleakTransport(address)
        self.t.on_data = self._on_data

    # ---- plumbing ------------------------------------------------------------------------------------
    def _raw(self, text: str) -> None:
        line = f"{time.strftime('%H:%M:%S')} {text}"
        self.raw.append(line)
        if self.raw_cb is not None:
            try:
                self.raw_cb(line)
            except Exception:
                pass

    def _send(self, frame: bytes) -> None:
        self._raw("→ " + frame.hex(" "))
        self.t.send(frame)

    def _on_data(self, chunk: bytes) -> None:
        self._raw("← " + bytes(chunk).hex(" "))
        bad = self._reader.bad
        frames = self._reader.feed(chunk)
        if self._reader.bad != bad:
            self._raw(f"(dropped {self._reader.bad - bad} frame(s) with a bad CRC or trailer)")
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
            self._send(frame)
            r = self._wait(reply, timeout)
        if r is None:
            raise SplicerError(f"no 0x{reply:02X} reply to 0x{cmd:02X} within {timeout:g} s")
        return r

    def close(self) -> None:
        self.t.close()

    # ---- settings live on the window's own tabs: no generic option list --------------------------------
    def options(self):
        return []

    def read_options(self, opts=None):
        return {}

    # ---- identity / poll -----------------------------------------------------------------------------
    def identify(self) -> Identity:
        try:
            self.handshake()
        except SplicerError:
            pass
        model, serial = P.split_machine_no(self.machine_no)
        return Identity(self.KIND, model=f"Signal Fire {model}".strip() if model else "Signal Fire splicer",
                        serial=serial or self.address, raw=self.machine_no or self.address)

    def poll(self) -> Dict[str, Any]:
        return self.summary()

    # ---- records -------------------------------------------------------------------------------------
    def handshake(self) -> str:
        """0x35, as the app sends it before reading anything (ReadRecordAct). The reply is the machine number."""
        r = self.request(0x35, reply=0x35, timeout=3.0)
        self.machine_no = P.parse_handshake(r)
        self._hs = True
        return self.machine_no

    def _session(self):
        if not self._hs:
            try:
                self.handshake()
            except SplicerError:
                self._hs = True                          # no reply: carry on, the reads report what happens

    def summary(self) -> Dict[str, int]:
        self._session()
        return P.parse_summary(self.request(0x25))

    def latest_record(self) -> int:
        self._session()
        r = self.request(0x49)
        n = P.parse_latest(r)
        if n < 0:
            raise SplicerError(f"latest-record reply unusable: {bytes(r).hex(' ') or 'empty'}")
        return n

    def record(self, number: int, with_image: bool = True, timeout: float = 8.0) -> Optional[Dict[str, Any]]:
        """Read one record by number. Image chunks (0x22) that follow are collected as a raw blob: the app
        decodes them with native code (libJNI_CRC ImageDecompress2), which this add-on doesn't have."""
        frame = P.build(0x4A, bytes([(number >> 8) & 0xFF, number & 0xFF]))
        with self._io:
            self._clear(0x23, 0x22)
            self._send(frame)
            body = self._wait(0x23, timeout)
            if body is None:
                raise SplicerError(f"record {number}: no reply")
            rec = P.parse_record(body)
            if rec is None:
                if len(body) <= 1:
                    return None                          # empty slot (the splicer answers 55)
                return {"number": number, "unrecognised": True, "length": len(body), "raw": bytes(body).hex(" ")}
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

    def records_last(self, count: int, with_images=False, progress=None, stop=None) -> Dict[str, Any]:
        """The newest ``count`` records, walking back from the latest record number through the ring of
        RING slots (as the app does). Returns {"records", "empty", "unrecognised", "errors", "latest"}."""
        self._session()
        latest = self.latest_record()
        out = {"latest": latest, "records": [], "empty": 0, "unrecognised": 0, "errors": 0}
        for k in range(max(0, int(count))):
            if stop is not None and stop.is_set():
                break
            n = latest - k
            if n < 0:
                n += P.RING
            try:
                r = self.record(n, with_images)
            except SplicerError as e:
                r = {"number": n, "error": str(e)}
            if r is None:
                out["empty"] += 1
            else:
                out["unrecognised"] += 1 if r.get("unrecognised") else 0
                out["errors"] += 1 if r.get("error") else 0
                out["records"].append(r)
            if progress:
                progress(k + 1, count)
        return out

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
            self._send(P.build(0x12, P.language_payload(cur["_raw"], code)))
        time.sleep(0.5)
        return self.language()


# Names the vendor app's firmware uses (AI8 / AI9 / AI10X / AI-X2 …) and other likely ones
import re as _re
LIKELY_NAME = _re.compile(r"^(AI[-_ ]?\w*|SIGNAL ?FIRE.*|SF[-_ ]?\w*|ZS[-_ ]?\w*|SPLIC.*|FUSION.*)$", _re.I)


def likely_splicer(name: str, service_uuids) -> bool:
    """The vendor app finds the splicer by MAC or name, not by an advertised service (the BLE serial bridge
    often doesn't advertise FFE0), so both count."""
    return P.SERVICE_UUID in [u.lower() for u in (service_uuids or [])] or bool(LIKELY_NAME.match(name or ""))


def scan(timeout: float = 8.0) -> List[Dict[str, Any]]:
    """Every BLE device in range (named ones), likely splicers first. Run it off the GUI thread."""
    import asyncio
    from bleak import BleakScanner

    async def go():
        found = await BleakScanner.discover(timeout=timeout, return_adv=True)
        out = []
        for addr, (dev, adv) in found.items():
            name = dev.name or adv.local_name or ""
            uuids = adv.service_uuids or []
            out.append({"address": dev.address, "name": name, "rssi": adv.rssi,
                        "ffe0": P.SERVICE_UUID in [u.lower() for u in uuids],
                        "likely": likely_splicer(name, uuids)})
        out.sort(key=lambda d: (not d["likely"], not d["name"], -(d["rssi"] or -999)))
        return out
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(go())
    finally:
        loop.close()
