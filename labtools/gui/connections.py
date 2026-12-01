"""Startup dialog: scan, show what was found, assign roles (by serial), connect."""
from __future__ import annotations

import threading
import time

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QFrame, QScrollArea, QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout,
                               QWidget)

from .. import discovery
from ..discovery import ROLES, ScanOptions
from ..addonkit import REGISTRY
from . import theme as T
from . import widgets as W

STATUS = {"matched": ("Matched", "ok"), "moved": ("Moved", "warn"), "new": ("New", "ok"),
          "available": ("Available", "idle"), "unknown": ("Unknown", "warn"), "skipped": ("Skipped", "idle"),
          "missing": ("Missing", "bad")}


class _Bridge(QObject):
    done = Signal(object)
    progress = Signal(str)
    visa = Signal(object)
    ble = Signal(object)


class ConnectionsDialog(QDialog):
    def __init__(self, parent, settings, simulated: bool = False, already_open=None, identify_hook=None,
                 failed=None, connected=None):
        super().__init__(parent)
        self.failed = dict(failed or {})            # role -> error text (saved device did not answer)
        self.connected = dict(connected or {})      # role -> Found already open in the app
        self.already_open = list(already_open or [])
        self.identify_hook = identify_hook
        self.settings = settings
        self.simulated = simulated
        self.setWindowTitle("Find and assign devices")
        # resizable and maximizable; opens sized to the screen it's on, content scrolls
        self.setWindowFlags(self.windowFlags() | Qt.WindowMaximizeButtonHint | Qt.WindowMinimizeButtonHint)
        self.setMinimumSize(760, 480)
        scr = (parent.screen() if parent is not None else None) or QApplication.primaryScreen()
        if scr is not None:
            g = scr.availableGeometry()
            self.resize(min(1600, int(g.width() * 0.92)), min(1050, int(g.height() * 0.88)))
        self.result_scan = None
        self.want_sim = False
        v = QVBoxLayout(self)
        v.setContentsMargins(18, 16, 18, 16)
        v.setSpacing(12)
        head = QHBoxLayout()
        col = QVBoxLayout()
        col.addWidget(W.label("Find and assign devices", "h1"))
        col.addWidget(W.label("Nothing connects until you press Connect. Press Rescan to probe every port; or pick a "
                              "free port for a role from its list (\u201cport → as model\u201d)."
                              + ("  ·  SIMULATED BENCH" if simulated else ""), "lbl", wrap=True))
        head.addLayout(col, 1)
        self.pill = W.Pill("not scanned · saved settings")
        head.addWidget(self.pill)
        head.addWidget(W.button("Rescan", slot=self.rescan))
        v.addLayout(head)

        k = "ui.scan"
        self.o_bt = W.bind(settings, f"{k}.skip_bt", QCheckBox("Skip Bluetooth serial ports"), True)
        self.o_visa = W.bind(settings, f"{k}.visa", QCheckBox("Re-probe every GPIB board and address"), True)
        self.o_scan = {sc.name: W.bind(settings, f"{k}.scanner.{sc.name}", QCheckBox(sc.label), True)
                       for sc in REGISTRY.scanners}
        self.o_ftdi = W.bind(settings, f"{k}.probe_exclusive", QCheckBox("Let every probe try ports an exclusive probe "
                                                                      "claimed"), False)
        self.o_quiet = W.bind(settings, f"{k}.only_on_change", QCheckBox("Show this dialog only when something changed"), False)
        self.l_count = W.label("", "lbl")
        opts = [self.o_bt, self.o_visa, *self.o_scan.values(), self.o_ftdi, self.o_quiet]
        v.addLayout(W.grid(opts, 3))                       # wraps instead of being cut off on small screens
        v.addWidget(self.l_count)
        if not REGISTRY.roles:
            v.addWidget(W.label("No add-ons are enabled, so there is nothing to look for. Settings → Add-ons… to "
                                "turn modules and tools on.", "hint"))

        self.role_combo = {}
        self.role_btn, self.role_status, self.role_rbtn, self.role_dbtn = {}, {}, {}, {}
        rows_by_group = {"serial": [], "visa": [], "ble": []}
        for role, (label, kinds) in ROLES.items():
            c = QComboBox()
            c.setMinimumWidth(260)
            c.setMinimumContentsLength(30)
            c.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            c.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            self.role_combo[role] = c
            row = QWidget()                                # dropdown on its own line, buttons underneath:
            rv = QVBoxLayout(row)                          # nothing can overlap at any window width
            rv.setContentsMargins(0, 0, 0, 0)
            rv.setSpacing(6)
            rv.addWidget(c)
            h = QHBoxLayout()
            h.setContentsMargins(0, 0, 0, 0)
            rv.addLayout(h)
            if "opl" in REGISTRY.roles[role].capabilities:
                ib = W.button("Identify", slot=lambda r=role: self.identify(r), tip="Flash this OPL's backlight")
                ib.setMinimumWidth(ib.sizeHint().width())
                h.addWidget(ib)
            b = W.button("Connect", "primary", slot=lambda r=role: self.connect_one(r),
                         tip="Connect this device now, using the entry selected on the left")
            rb = W.button("Reconnect", slot=lambda r=role: self.reconnect_one(r),
                          tip="Close and reopen this device (the instrument itself is not changed)")
            db = W.button("Disconnect", slot=lambda r=role: self.disconnect_one(r),
                          tip="Stop talking to this device; it keeps running as it is")
            self.role_btn[role] = b
            self.role_rbtn[role], self.role_dbtn[role] = rb, db
            for x in (b, rb, db):
                x.setMinimumWidth(x.sizeHint().width())       # buttons never shrink under the list
                h.addWidget(x)
            st = W.label("", "lbl")
            self.role_status[role] = st
            h.addWidget(st, 1)
            rows_by_group[self._group_of(role)].append(W.field(label, row))

        # ---- one section per bus: its roles on the left, that bus's scan results on the right ---------------
        content = QWidget()
        cv = QVBoxLayout(content)
        cv.setContentsMargins(0, 0, 8, 0)
        cv.setSpacing(12)
        self.tables, self._ble_host = {}, None
        for g, title in (("serial", "Serial · USB-serial and COM ports"),
                         ("visa", "GPIB / VISA · GPIB, USB-TMC and LAN instruments"),
                         ("ble", "Bluetooth LE")):
            if not rows_by_group[g]:
                continue
            p = W.Panel(title)
            h = QHBoxLayout()
            h.setSpacing(18)
            left = QWidget()
            lv = QVBoxLayout(left)
            lv.setContentsMargins(0, 0, 0, 0)
            lv.addWidget(W.label("ROLES · SAVED BY SERIAL NUMBER", "lbl"))
            lv.addLayout(W.grid(rows_by_group[g], 1))
            lv.addStretch(1)
            left.setMinimumWidth(460)
            right = QWidget()
            rv = QVBoxLayout(right)
            rv.setContentsMargins(0, 0, 0, 0)
            if g == "ble":
                self._ble_host = rv
            else:
                scan_b = W.button("Scan COM ports" if g == "serial" else "Scan GPIB / VISA / LAN",
                                  slot=lambda only=g: self.rescan(only))
                rv.addLayout(W.hbox(W.label("WHAT THE SCAN FOUND", "lbl"), None, scan_b))
                t = W.table(["Port", "Bus", "Identified as", "How", "Serial", "Role", "Status"], 0)
                t.setMinimumHeight(200)
                self.tables[g] = t
                rv.addWidget(t, 1)
                if g == "visa":
                    rv.addLayout(self._lan_row())
            h.addWidget(left, 5)
            h.addWidget(right, 7)
            p.add(h)
            cv.addWidget(p)
        if "opl1" in self.role_combo and "opl2" in self.role_combo:
            cv.addLayout(W.hbox(W.button("⇄ Swap OPL #1 and #2", slot=self.swap_opls),
                                W.label("Identify flashes the OPL's front-panel backlight so you can see which box is "
                                        "which.", "lbl"), None))
        cv.addWidget(W.label("Serial: USB ID and serial number first (no bytes sent); CP210x → read-only Interbus "
                             "(SuperK); FTDI → only the WB-SG2's $A*; CH340 → the JDS6600 register read. GPIB: *IDN? "
                             "(300 ms), then ID?/SER? (HP 85xx), then the SWS status-byte read; device clear after any "
                             "timeout. Instruments another app has connected are never probed.", "hint", wrap=True))
        cv.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(content)
        v.addWidget(scroll, 1)

        foot = QHBoxLayout()
        self.ck_remember = QCheckBox("Remember these assignments")
        self.ck_remember.setChecked(True)
        foot.addWidget(self.ck_remember)
        foot.addStretch(1)
        if not simulated:
            foot.addWidget(W.button("Open offline (simulator)", slot=self.offline))
        foot.addWidget(W.button("Skip (connect nothing)", slot=self.reject))
        self.b_connect = W.button("Connect all", "primary", self.accept)
        foot.addWidget(self.b_connect)
        v.addLayout(foot)
        self.bridge = _Bridge()
        self.bridge.done.connect(self._scanned)
        self.bridge.progress.connect(lambda m: self.pill.set(m, "idle"))
        self.bridge.visa.connect(self._visa_listed)
        self._claim_timer = QTimer(self)
        self._claim_timer.timeout.connect(self._check_claims)
        self._claim_timer.start(1500)
        for c in self.role_combo.values():
            c.currentIndexChanged.connect(lambda *_: self._check_claims())
        # BLE scanner row (only shown when a BLE role like "splicer" is present)
        if REGISTRY.roles_with("ble"):
            self._add_ble_row()
        self._fill_saved()
        for role in self.role_combo:
            self._show_state(role, role in self.connected)
        if self.failed:
            self.pill.set(f"{len(self.failed)} saved device(s) not answering — pick a port or Rescan", "warn")

    # --------------------------------------------------------------------------------------------
    def options(self) -> ScanOptions:
        return ScanOptions(skip_bluetooth=self.o_bt.isChecked(), visa=self.o_visa.isChecked(),
                           scanners={n: c.isChecked() for n, c in self.o_scan.items()},
                           probe_exclusive_ports=self.o_ftdi.isChecked(),
                           extra_visa=tuple(discovery.lan_addresses(self.settings)))

    # ---- LAN addresses (VISA doesn't list LAN instruments by itself) ------------------------------
    def _lan_row(self):
        from PySide6.QtWidgets import QComboBox, QLineEdit
        self.e_lan = QLineEdit()
        self.e_lan.setPlaceholderText("IP address, e.g. 192.168.1.10  ·  LAN–GPIB gateway: 192.168.1.20,gpib0,5")
        self.e_lan.returnPressed.connect(self._lan_add)
        self.c_lan = QComboBox()
        self._lan_fill()
        return W.hbox(W.label("LAN", "lbl"), self.e_lan, W.button("Add + scan", slot=self._lan_add),
                      self.c_lan, W.button("Remove", slot=self._lan_remove))

    def _lan_fill(self):
        self.c_lan.clear()
        for a in discovery.lan_addresses(self.settings):
            self.c_lan.addItem(a)
        self.c_lan.setToolTip("Probed on every GPIB / VISA scan")

    def _lan_add(self):
        res = discovery.lan_resource(self.e_lan.text())
        if res is None:
            self.pill.set("not an IP address (e.g. 192.168.1.10) or a VISA resource", "warn")
            return
        cur = discovery.lan_addresses(self.settings)
        if res not in cur:
            self.settings.set("visa.lan_addresses", cur + [res])
        self.e_lan.clear()
        self._lan_fill()
        self.rescan("visa")

    def _lan_remove(self):
        a = self.c_lan.currentText()
        self.settings.set("visa.lan_addresses", [x for x in discovery.lan_addresses(self.settings) if x != a])
        self._lan_fill()

    def rescan(self, only=None):
        """only = "serial" / "visa": scan that bus alone and keep the other section's results."""
        self.pill.set("scanning…" if only is None else f"scanning {'COM ports' if only == 'serial' else 'GPIB / VISA / LAN'}…",
                      "warn")
        self.b_connect.setEnabled(False)
        opts = self.options()
        if only is not None:
            opts.serial, opts.visa = only == "serial", only == "visa"
            if only == "visa":
                opts.scanners = {n: False for n in opts.scanners}
        prev = self.result_scan

        def run():
            try:
                res = discovery.scan_all(opts, progress=self.bridge.progress.emit,
                                         already_open=self.already_open)
                if only is not None and prev is not None and not isinstance(prev, Exception):
                    keep = lambda lst: [f for f in lst if self._bus_group(f.address) != only]
                    res.found = keep(prev.found) + res.found
                    res.unknown = keep(prev.unknown) + res.unknown
                    res.skipped = keep(prev.skipped) + res.skipped
                discovery.assign_roles(res, self.settings.get("roles", {}))
            except Exception as e:
                res = e
            self.bridge.done.emit(res)
        threading.Thread(target=run, daemon=True).start()

    def _scanned(self, res):
        self.b_connect.setEnabled(True)
        if isinstance(res, Exception):
            self.pill.set(f"scan failed: {res}", "bad")
            return
        self.result_scan = res
        self.pill.set(f"scan done · {res.duration_s:.1f} s", "ok")
        self._fill()

    # ---- role lists without a scan --------------------------------------------------------------
    def _serial_ports(self):
        if not hasattr(self, "_ports"):
            try:
                self._ports = [p for p in discovery.HOOKS.port_lister() if not p.is_bluetooth]
            except Exception:
                self._ports = []
        return self._ports

    def _visa_resources(self):
        """VISA addresses for the dropdowns. Listed in the background: a hung USB instrument can make
        list_resources() block until it is unplugged, and that must never freeze the window."""
        if hasattr(self, "_visa"):
            return self._visa
        if not getattr(self, "_visa_started", False):
            self._visa_started = True
            br = self.bridge

            def run():
                try:
                    rm = discovery.HOOKS.resource_manager()
                    out = [r for r in rm.list_resources() if not r.upper().startswith("ASRL")]
                except Exception:
                    out = []
                try:
                    br.visa.emit(out)
                except RuntimeError:                  # dialog already closed
                    pass
            threading.Thread(target=run, daemon=True, name="visa-list").start()
            self._visa_t0 = time.time()
            QTimer.singleShot(5000, self._visa_slow)
        return []

    def _visa_slow(self):
        if not hasattr(self, "_visa"):
            self.pill.set("VISA is not answering — a USB instrument may be hung: power-cycle or unplug it", "warn")

    def _visa_listed(self, res):
        self._visa = res
        if self.result_scan is None:                  # refill the saved/manual lists, keeping the choices
            keep = {r: c.currentData() for r, c in self.role_combo.items()}
            self._fill_saved()
            for r, d in keep.items():
                if d is not None:
                    W.set_combo_data(self.role_combo[r], d)
        if time.time() - getattr(self, "_visa_t0", 0) > 5:
            self.pill.set("VISA answered again", "ok")

    def _used_addresses(self, except_role):
        used = {f.address for r, f in self.connected.items() if r != except_role}
        for r, s in (self.settings.get("roles", {}) or {}).items():
            if r != except_role and r not in self.failed and isinstance(s, dict) and s.get("address"):
                used.add(s["address"])
        return used

    def _manual_items(self, role):
        """('COM7 · USB Serial Device → as Vescent SLICE-OPL', ('manual', kind, address, bus)) for every free
        port that could hold this role's instrument; matching ports first."""
        used = self._used_addresses(role)
        out, others = [], []
        for kind in REGISTRY.roles[role].kinds:
            spec = REGISTRY.drivers.get(kind)
            if spec is None:
                continue
            if kind in REGISTRY.openers:                  # serial (or network) instrument
                probes = [pr for pr in REGISTRY.serial_probes if pr.addon == spec.addon]
                if not probes:
                    continue                              # network instrument: only a scan finds it
                for info in self._serial_ports():
                    if info.device in used:
                        continue
                    try:
                        hit = any(pr.match(info) for pr in probes)
                    except Exception:
                        hit = False
                    item = (f"{info.device} · {info.description or info.usb_family} → as {spec.label}",
                            ("manual", kind, info.device, "USB serial"))
                    (out if hit else others).append(item)
            else:                                         # VISA instrument
                for res in self._visa_resources():
                    if res not in used:
                        out.append((f"{res} → as {spec.label}", ("manual", kind, res, res.split("::")[0])))
        return out + others

    def _add_manual(self, c, role):
        items = self._manual_items(role)
        if items:
            c.insertSeparator(c.count())
            for text, data in items:
                c.addItem(text, data)

    def _fill_saved(self):
        saved = self.settings.get("roles", {}) or {}
        for role, c in self.role_combo.items():
            c.blockSignals(True)
            c.clear()
            c.addItem("— not assigned —", None)
            cur = self.connected.get(role)
            s = saved.get(role)
            if cur is not None:
                c.addItem(f"connected: {cur.label}", ("found", cur))
                c.setCurrentIndex(c.count() - 1)
            elif isinstance(s, dict) and s.get("address") and s.get("kind") in REGISTRY.drivers:
                tag = "NOT ANSWERING" if role in self.failed else "saved"
                c.addItem(f"{tag}: {s.get('model') or s['kind']} · SN {s.get('serial') or '—'} · {s['address']}",
                          ("saved", role))
                if role not in self.failed:
                    c.setCurrentIndex(c.count() - 1)
                else:
                    c.setToolTip(self.failed[role])
            self._add_manual(c, role)
            c.blockSignals(False)

    @staticmethod
    def _group_of(role):
        """Which section a role belongs to: Bluetooth, serial (its add-on probes COM ports) or GPIB / VISA."""
        spec = REGISTRY.roles[role]
        if "ble" in spec.capabilities:
            return "ble"
        return "serial" if spec.addon in {p.addon for p in REGISTRY.serial_probes} else "visa"

    @staticmethod
    def _bus_group(address):
        a = (address or "").upper()
        if a.startswith(("COM", "/DEV/", "ASRL")):
            return "serial"
        return "visa"

    def _fill(self):
        res = self.result_scan
        for role, (label, kinds) in ROLES.items():
            c = self.role_combo[role]
            c.blockSignals(True)
            c.clear()
            c.addItem("— not assigned —", None)
            for i, f in enumerate(res.found):
                if f.kind in kinds:
                    c.addItem(f.label, i)
            a = res.assignments.get(role)
            if a is not None:
                W.set_combo_data(c, res.found.index(a))
            elif role in res.missing:
                m = res.missing[role]
                c.addItem(f"MISSING: {m.get('model')} · SN {m.get('serial')}", None)
            if a is None:                                 # not found by the scan: offer the free ports
                found_addr = {f.address for f in res.found}
                for text, data in self._manual_items(role):
                    if data[2] not in found_addr:
                        if c.findData(data) < 0:
                            c.addItem(text, data)
            c.blockSignals(False)
        rows = res.found + res.unknown + res.skipped
        by = {g: [] for g in self.tables}
        for f in rows:
            g = self._bus_group(f.address)
            if g in by:
                by[g].append(f)
        for g, t in self.tables.items():
            t.setRowCount(0)
            for r, f in enumerate(by[g]):
                st, kind = STATUS.get(f.status, (f.status, "idle"))
                if f.status == "moved":
                    st = f"Moved · was {f.previous_address}"
                label = ROLES.get(f.role, ("",))[0] if f.role else "—"
                W.set_row(t, r, [f.address, f.bus, f.model or ("skipped" if f.status == "skipped" else "no reply"),
                                 f.how, f.serial or "—", label, st],
                          {6: {"ok": T.OK, "warn": T.WARN, "bad": T.BAD, "idle": T.MUTED}[kind]})
        ok = sum(1 for f in res.found)
        self.l_count.setText(f"{len(rows)} ports / addresses / drives checked · {ok} identified")

    def chosen(self):
        """role -> Found from the combo boxes (scanned, saved, already connected, or a port picked by hand)."""
        from .main_window import saved_found
        res = self.result_scan
        out = {}
        used = set()
        saved = self.settings.get("roles", {}) or {}
        for role, c in self.role_combo.items():
            d = c.currentData()
            if d is None:
                continue
            if isinstance(d, int):
                if res is None:
                    continue
                f = res.found[d]
            elif d[0] == "found":
                f = d[1]
            elif d[0] == "saved":
                f = saved_found(role, saved[role])
            else:                                         # ("manual", kind, address, bus)
                _, kind, addr, bus = d
                f = discovery.Found(kind, addr, bus, model=REGISTRY.drivers[kind].label, how="manual",
                                    status="new")
            if f.address in used:
                continue
            used.add(f.address)
            f.role = role
            out[role] = f
        return out

    def _show_state(self, role, connected: bool, text: str = ""):
        self.role_btn[role].setVisible(not connected)
        self.role_btn[role].setEnabled(True)
        self.role_rbtn[role].setVisible(connected)
        self.role_dbtn[role].setVisible(connected)
        self.role_rbtn[role].setEnabled(True)
        self.role_dbtn[role].setEnabled(True)
        self.role_status[role].setText(text)

    def disconnect_one(self, role):
        main = self.parent()
        if main is None or not hasattr(main, "disconnect_role"):
            return
        main.disconnect_role(role)
        self.connected.pop(role, None)
        self._show_state(role, False, "disconnected")

    def reconnect_one(self, role):
        main = self.parent()
        f = self.connected.get(role) or self.chosen().get(role)
        if main is None or f is None or not hasattr(main, "disconnect_role"):
            return
        ev = main.disconnect_role(role)
        self.connected.pop(role, None)
        for x in (self.role_rbtn[role], self.role_dbtn[role]):
            x.setEnabled(False)
        self.role_status[role].setText("reconnecting…")

        def done(res, role=role):
            try:
                self._done_one(role, f, res)
            except RuntimeError:
                pass
        main.connect_role(role, f, on_done=done, after=ev)

    def _check_claims(self):
        """Disable Connect / Reconnect for a role whose chosen instrument another app has connected."""
        from ..core import claims
        try:
            ch = self.chosen()
        except Exception:
            return
        main = self.parent()
        for role in self.role_combo:
            f = ch.get(role)
            connected_here = bool(main is not None and getattr(main, "hub", None) is not None and main.hub.has(role))
            who = claims.holder(f.address) if (f is not None and not connected_here) else None
            self.role_btn[role].setEnabled(not who)
            self.role_rbtn[role].setEnabled(not who)
            if who:
                self.role_status[role].setText(f"in use by {who}")
                self.role_status[role].setToolTip(f"{f.address} is connected in {who}: disconnect it there first")
            elif self.role_status[role].text().startswith("in use by"):
                self.role_status[role].setText("")
                self.role_status[role].setToolTip("")

    def _add_ble_row(self):
        """Bluetooth LE devices (the splicer). Scanning runs in the background; results come back by signal."""
        from PySide6.QtWidgets import QGroupBox, QListWidget, QVBoxLayout
        self.ble_list = QListWidget()
        self.ble_list.setMinimumHeight(120)
        self.b_ble_scan = W.button("Scan Bluetooth", "primary", self._ble_scan)
        self.b_ble_conn = W.button("Connect selected", slot=self._ble_connect)
        self.b_ble_conn.setEnabled(False)
        self.ble_list.currentRowChanged.connect(lambda i: self.b_ble_conn.setEnabled(i >= 0))
        box = QWidget()
        bv = QVBoxLayout(box)
        bv.setContentsMargins(0, 0, 0, 0)
        bv.addWidget(W.label("BLUETOOTH DEVICES IN RANGE  ·  ★ = likely the splicer", "lbl"))
        bv.addWidget(self.ble_list)
        bv.addLayout(W.hbox(self.b_ble_scan, self.b_ble_conn, None))
        from PySide6.QtWidgets import QLineEdit
        self.e_ble_mac = QLineEdit()
        self.e_ble_mac.setPlaceholderText("or type its address, e.g. A4:C1:38:12:34:56")
        self.e_ble_mac.setText((self.settings.get("roles", {}) or {}).get("splicer", {}).get("address", "")
                               if isinstance((self.settings.get("roles", {}) or {}).get("splicer"), dict) else "")
        bv.addLayout(W.hbox(self.e_ble_mac, W.button("Connect address", slot=self._ble_connect_mac)))
        bv.addWidget(W.label("The splicer often doesn't advertise its serial service, so every device is listed; "
                             "names like AI-9 / AI8 are the vendor's. Close the phone app first (one connection "
                             "at a time).", "hint", wrap=True))
        (self._ble_host.addWidget(box) if self._ble_host is not None else self.layout().addWidget(box))
        self._ble_devices = []
        self.bridge.ble.connect(self._ble_listed)

    def _ble_scan(self):
        self.b_ble_scan.setEnabled(False)
        self.b_ble_scan.setText("Scanning…")
        br = self.bridge

        def run():
            try:
                from labtools.sim import world as _w
                w = _w.get_world()
                if w is not None and getattr(w, "splicer", None) is not None:
                    from labtools_addons.splicer.sim import SIM_ADDRESS
                    devs = [{"address": SIM_ADDRESS, "name": "AI-9 (simulated)", "rssi": -50, "ffe0": False,
                             "likely": True},
                            {"address": "11:22:33:44:55:66", "name": "Headphones", "rssi": -70, "ffe0": False,
                             "likely": False}]
                else:
                    from labtools_addons.splicer.driver import scan
                    devs = scan(6.0)
            except Exception as e:
                devs = {"error": str(e)}
            try:
                br.ble.emit(devs)
            except RuntimeError:
                pass
        threading.Thread(target=run, daemon=True, name="ble-scan").start()

    def _ble_listed(self, devs):
        self.b_ble_scan.setEnabled(True)
        self.b_ble_scan.setText("Scan Bluetooth")
        self.ble_list.clear()
        if isinstance(devs, dict):
            self.pill.set(f"Bluetooth scan failed: {devs['error']}", "warn")
            devs = []
        self._ble_devices = devs
        for d in devs:
            mark = "★ " if d.get("likely") else "   "
            svc = "  · serial service" if d.get("ffe0") else ""
            self.ble_list.addItem(f"{mark}{d['name'] or '(no name)'}   {d['address']}   {d.get('rssi', '?')} dBm{svc}")
        if devs and devs[0].get("likely"):
            self.ble_list.setCurrentRow(0)
        if not devs:
            self.pill.set("No Bluetooth devices found: is Bluetooth on, and the splicer on and in range?", "warn")
        elif not any(d.get("likely") for d in devs):
            self.pill.set(f"{len(devs)} Bluetooth devices, none looks like the splicer: pick it by name or "
                          "type its address", "warn")

    def _ble_connect_mac(self):
        a = self.e_ble_mac.text().strip().upper()
        import re
        if not (re.fullmatch(r"([0-9A-F]{2}:){5}[0-9A-F]{2}", a) or a.startswith("SIM:")):
            self.pill.set("address format: six pairs of hex digits, e.g. A4:C1:38:12:34:56", "warn")
            return
        self._ble_devices = [{"address": a, "name": "", "rssi": None}]
        self.ble_list.clear()
        self.ble_list.addItem(f"   {a}")
        self.ble_list.setCurrentRow(0)
        self._ble_connect()

    def _ble_connect(self):
        row = self.ble_list.currentRow()
        main = self.parent()
        if not (0 <= row < len(self._ble_devices)) or main is None or not hasattr(main, "connect_role"):
            return
        d = self._ble_devices[row]
        f = discovery.Found("splicer", d["address"], "BLE", model="Signal Fire splicer", serial=d["address"],
                            how="Bluetooth scan", status="new")
        self.pill.set(f"connecting {d['address']}…", "idle")
        main.connect_role("splicer", f)       # opened in the background; claimed like any instrument

    def connect_one(self, role):
        f = self.chosen().get(role)
        main = self.parent()
        if f is None or main is None or not hasattr(main, "connect_role"):
            self.role_status[role].setText("pick a device first")
            return
        self.role_btn[role].setEnabled(False)
        self.role_status[role].setText("connecting…")

        def done(res, role=role):
            try:
                self._done_one(role, f, res)
            except RuntimeError:            # dialog already closed
                pass
        main.connect_role(role, f, on_done=done)

    def _done_one(self, role, f, res):
            f2, dev, err = res.get(role, (f, None, "not attempted"))
            if err:
                self._show_state(role, False, "failed")
                self.role_status[role].setToolTip(err)
            else:
                self.connected[role] = f2
                self._show_state(role, True, "")

    def swap_opls(self):
        a, b = self.role_combo["opl1"], self.role_combo["opl2"]
        ia, ib = a.currentIndex(), b.currentIndex()
        da, db = a.itemData(ia), b.itemData(ib)
        if self.result_scan is None:                      # saved/manual lists: swap the saved entries
            s = self.settings.get("roles", {}) or {}
            r1, r2 = s.get("opl1"), s.get("opl2")
            if r1 is not None:
                self.settings.set("roles.opl2", r1)
            if r2 is not None:
                self.settings.set("roles.opl1", r2)
            self.connected = {({"opl1": "opl2", "opl2": "opl1"}.get(r, r)): f for r, f in self.connected.items()}
            self._fill_saved()
            return
        W.set_combo_data(a, db)
        W.set_combo_data(b, da)

    def identify(self, role):
        f = self.chosen().get(role)
        if f is None:
            return
        if self.identify_hook and self.identify_hook(f):
            return

        def run():
            try:
                dev = discovery.open_found(f)
                dev.flash_identify()
                dev.close()
            except Exception as e:
                print("identify failed", e)
        threading.Thread(target=run, daemon=True).start()

    def offline(self):
        self.want_sim = True
        self.reject()
