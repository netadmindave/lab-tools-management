"""All settings — every setting in the MHO/DHO5000 Programming Guide, browsed by the scope's menus.

Left: menus (with a search box). Right: that menu's settings, read from the scope when you open it.
"Check against this scope" sends each setting's query (queries only, nothing changes) and hides what this
scope rejects; the result is remembered per serial number.
"""
from __future__ import annotations

import datetime
import threading

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QProgressBar, QVBoxLayout, QWidget

from labtools.gui import widgets as W
from labtools.gui.options_panel import OptionsPanel

from .driver import RigolMHO5104


class _Bridge(QObject):
    progress = Signal(int, int)
    checked = Signal(object)


class GuideTab(QWidget):
    ROLE = "scope"

    def __init__(self, win):
        super().__init__()
        self.win, self.hub, self.settings = win, win.hub, win.settings
        self.br = _Bridge()
        self.br.progress.connect(lambda a, b: (self.bar.setMaximum(b), self.bar.setValue(a)))
        self.br.checked.connect(self._checked)
        self._stop = threading.Event()
        self.panel = None
        self.guide_keys = [o.key for o in RigolMHO5104.GUIDE_OPTIONS]

        v = QVBoxLayout(self)
        v.setContentsMargins(0, 10, 0, 0)
        self.b_check = W.button("Check against this scope", "primary", self.check,
                                tip="Queries every setting once (nothing is changed) and hides the ones this scope "
                                    "rejects. Takes a few minutes.")
        self.b_stop = W.button("Stop", slot=self._stop.set)
        self.bar = QProgressBar()
        self.bar.setMaximumWidth(260)
        self.l_state = W.label("", "hint")
        top = W.hbox(self.b_check, self.b_stop, self.bar, self.l_state, None)
        v.addLayout(top)
        h = QHBoxLayout()
        left = QVBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search menus and settings…")
        self.search.textChanged.connect(self._fill)
        self.menus = QListWidget()
        self.menus.setMaximumWidth(300)
        self.menus.currentItemChanged.connect(self._open)
        left.addWidget(self.search)
        left.addWidget(self.menus, 1)
        h.addLayout(left)
        self.right = QVBoxLayout()
        h.addLayout(self.right, 1)
        v.addLayout(h, 1)
        v.addWidget(W.label("From the MHO/DHO5000 Programming Guide (each setting's tooltip gives the page). "
                            "Settings verified on your bench are on the Setup tab.", "hint", wrap=True))
        self._apply_saved()
        self._fill()

    # ---- remembered check result (per scope serial) --------------------------------------------------
    def _serial(self):
        f = self.hub.found.get(self.ROLE) if hasattr(self.hub, "found") else None
        return (f.serial if f and f.serial else "unknown") or "unknown"

    def _saved(self):
        return (self.settings.get("ui.scope.guide_check", {}) or {}).get(self._serial())

    def _apply_saved(self):
        s = self._saved()
        bad = set(s["unsupported"]) if s else set()
        if self.hub.has(self.ROLE):
            self.hub.call(self.ROLE, lambda d: setattr(d, "unsupported", frozenset(bad)))
        n = len(self.guide_keys)
        self.l_state.setText(f"{n - len(bad)} of {n} settings supported by this scope (checked {s['date']})"
                             if s else f"{n} settings from the guide; not yet checked against this scope")
        self._bad = bad
        awg = [k for k in self.guide_keys if k.startswith(("source1_", "source2_"))]
        if s and awg and all(k in bad for k in awg) and hasattr(self.win, "tabs"):
            for i in range(self.win.tabs.count()):          # no AWG on this scope: hide its tab
                if self.win.tabs.tabText(i) == "AWG":
                    self.win.tabs.setTabVisible(i, False)

    # ---- menu list -------------------------------------------------------------------------------------
    def _fill(self, *_):
        q = self.search.text().strip().lower()
        groups = {}
        for o in RigolMHO5104.GUIDE_OPTIONS:
            if o.key in self._bad:
                continue
            if q and q not in o.group.lower() and q not in o.label.lower() and q not in (o.tip or "").lower():
                continue
            groups[o.group] = groups.get(o.group, 0) + 1
        cur = self.menus.currentItem().data(Qt.UserRole) if self.menus.currentItem() else None
        self.menus.blockSignals(True)
        self.menus.clear()
        for g in sorted(groups):
            it = QListWidgetItem(f"{g}  ({groups[g]})")
            it.setData(Qt.UserRole, g)
            self.menus.addItem(it)
            if g == cur:
                self.menus.setCurrentItem(it)
        self.menus.blockSignals(False)

    def _open(self, it, _prev=None):
        if self.panel is not None:
            self.right.removeWidget(self.panel)
            self.panel.deleteLater()
            self.panel = None
        if it is None:
            return
        g = it.data(Qt.UserRole)
        keys = [k for k in self.guide_keys if k not in self._bad]
        self.panel = OptionsPanel(self.hub, self.ROLE, columns=2, groups=[g], keys=keys,
                                  intro=f"{g}: values are read from the scope when this menu opens.")
        self.right.addWidget(W.scroll(self.panel), 1)

    # ---- check -----------------------------------------------------------------------------------------
    def check(self):
        if not self.hub.has(self.ROLE):
            self.l_state.setText("connect the scope first")
            return
        self._stop.clear()
        self.b_check.setEnabled(False)
        self.l_state.setText("checking… (queries only)")
        br, stop = self.br, self._stop
        self.hub.call(self.ROLE, lambda d: d.check_support(progress=lambda a, b: br.progress.emit(a, b), stop=stop),
                      lambda bad: br.checked.emit(bad), on_error=lambda e: br.checked.emit(e))

    def _checked(self, bad):
        self.b_check.setEnabled(True)
        if isinstance(bad, Exception):
            self.l_state.setText(f"check failed: {bad}")
            return
        if self._stop.is_set():
            self.l_state.setText("check stopped: nothing saved")
            return
        allc = dict(self.settings.get("ui.scope.guide_check", {}) or {})
        allc[self._serial()] = {"date": datetime.date.today().isoformat(), "unsupported": sorted(bad)}
        self.settings.set("ui.scope.guide_check", allc)
        self._apply_saved()
        self._fill()

    def on_devices_changed(self):
        self._apply_saved()
        self._fill()
