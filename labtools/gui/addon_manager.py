"""Settings → Add-ons: scan the add-on folders, tick what this bench uses, install requirements."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import QProcess, Qt, QTimer
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QDialog, QFileDialog, QHBoxLayout, QInputDialog,
                               QLabel, QListWidget, QPlainTextEdit, QTableWidgetItem, QVBoxLayout)

from .. import addonkit
from ..addonkit import installer as inst
from . import theme as T
from . import widgets as W

STATE_TEXT = {"loaded": ("loaded", "ok"), "disabled": ("off", "idle"), "error": ("error", "bad"),
              "needs install": ("needs install", "warn"), "missing dependency": ("needs another add-on", "warn"),
              "not loaded": ("not loaded", "idle")}


class InstallDialog(QDialog):
    """Runs ``pip install`` with the same Python as labtools and shows its output live."""

    def __init__(self, parent, reqs, title: str):
        super().__init__(parent)
        self.setWindowTitle("Installing requirements")
        self.setMinimumSize(720, 380)
        v = QVBoxLayout(self)
        v.addWidget(W.label(title, "h1"))
        v.addWidget(W.label("pip install " + " ".join(reqs) + f"\nusing {sys.executable}", "mono"))
        self.out = QPlainTextEdit()
        self.out.setReadOnly(True)
        v.addWidget(self.out, 1)
        self.pill = W.Pill("installing…", "warn")
        self.b_close = W.button("Close", slot=self.accept)
        self.b_close.setEnabled(False)
        v.addLayout(W.hbox(self.pill, None, self.b_close))
        self.ok = False
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyReadStandardOutput.connect(
            lambda: self.out.appendPlainText(bytes(self.proc.readAllStandardOutput()).decode(errors="replace").rstrip()))
        self.proc.finished.connect(self._done)
        cmd = inst.pip_command(list(reqs))
        self.proc.start(cmd[0], cmd[1:])

    def _done(self, code, status):
        self.ok = code == 0
        self.pill.set("installed" if self.ok else f"pip failed (exit {code})", "ok" if self.ok else "bad")
        self.b_close.setEnabled(True)
        import importlib
        importlib.invalidate_caches()
        if self.ok:
            QTimer.singleShot(900, self.accept)


def gui_installer(parent=None):
    """Installer callback for the loader: show pip's progress, return True when it succeeded."""
    def install(reqs, info) -> bool:
        dlg = InstallDialog(parent, reqs, f"First load of “{info.name}”: installing what it needs")
        dlg.exec()
        return dlg.ok
    return install


class AddonManagerDialog(QDialog):
    def __init__(self, parent, settings):
        super().__init__(parent)
        self.settings = settings
        self.restart_requested = False
        self.setWindowTitle("Add-ons")
        self.setMinimumSize(1180, 760)
        v = QVBoxLayout(self)
        v.setContentsMargins(18, 16, 18, 16)
        v.setSpacing(12)
        v.addWidget(W.label("Add-ons", "h1"))
        v.addWidget(W.label("Modules bundle the instruments and pages of one process (comb lock, laser lock); tools are "
                            "single instruments. Tick what this bench uses. Changes take effect after a restart — "
                            "outputs are switched off as on quit, the comb and its loops keep running.", "lbl", wrap=True))

        # folders ---------------------------------------------------------------------------------
        p = W.Panel("Add-on folders (scanned in this order; the first folder wins when two hold the same add-on)")
        self.l_dirs = QListWidget()
        self.l_dirs.setMaximumHeight(92)
        p.add(self.l_dirs)
        self.ck_auto = W.bind(settings, "addons.auto_install",
                              QCheckBox("Install missing Python packages automatically the first time an add-on loads"), True)
        p.add(W.hbox(W.button("Add folder…", slot=self.add_folder), W.button("Remove folder", slot=self.remove_folder),
                     W.button("Open folder", slot=self.open_folder), W.button("Rescan", "primary", self.rescan),
                     None, self.ck_auto))
        v.addWidget(p)

        # table ----------------------------------------------------------------------------------------
        p = W.Panel("Found")
        self.t = W.table(["Use", "Add-on", "Type", "Category", "Version", "Requirements", "Status", "Folder"], 0,
                         stretch_last=False)
        self.t.horizontalHeader().setStretchLastSection(True)
        self.t.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.t.setSelectionMode(QAbstractItemView.SingleSelection)
        self.t.itemSelectionChanged.connect(self._show_selected)
        self.t.setMinimumHeight(300)
        p.add(self.t)
        self.l_desc = W.label("", "info")
        self.l_desc.setWordWrap(True)
        self.l_desc.setTextInteractionFlags(Qt.TextSelectableByMouse)
        p.add(self.l_desc)
        p.add(W.hbox(W.button("Install requirements now", slot=self.install_selected),
                     W.button("New add-on from template…", slot=self.new_from_template),
                     W.button("Open add-on folder", slot=self.open_selected),
                     W.button("Design guide", slot=self.open_guide), None))
        v.addWidget(p, 1)

        self.l_changes = W.label("", "hint")
        self.l_changes.setVisible(False)
        self.b_apply = W.button("Apply and restart", "primary", self.apply_restart)
        self.b_apply.setEnabled(False)
        v.addLayout(W.hbox(self.l_changes, None, W.button("Close", slot=self.close_dialog), self.b_apply))
        self.infos = {}
        self.checks = {}
        self.initial = {}
        self.rescan()

    # ---- folders -------------------------------------------------------------------------------------
    def _user_dirs(self):
        return [str(d) for d in addonkit.user_dirs(self.settings)]

    def _fill_dirs(self):
        self.l_dirs.clear()
        for d in self._user_dirs():
            self.l_dirs.addItem(d + ("" if Path(d).is_dir() else "   (doesn't exist yet — created when you add an add-on)"))
        self.l_dirs.addItem(f"{addonkit.BUILTIN_DIR}   (built-in)")

    def add_folder(self):
        d = QFileDialog.getExistingDirectory(self, "Add-on folder", str(Path.home()))
        if d:
            dirs = self._user_dirs()
            if d not in dirs:
                dirs.append(d)
                self.settings.set("addons.dirs", dirs)
            self.rescan()

    def remove_folder(self):
        row = self.l_dirs.currentRow()
        dirs = self._user_dirs()
        if 0 <= row < len(dirs):
            del dirs[row]
            self.settings.set("addons.dirs", dirs)
            self.rescan()

    def open_folder(self):
        row = self.l_dirs.currentRow()
        dirs = self._user_dirs() + [str(addonkit.BUILTIN_DIR)]
        path = dirs[row] if 0 <= row < len(dirs) else dirs[0]
        os.makedirs(path, exist_ok=True)
        _open(path)

    # ---- table ------------------------------------------------------------------------------------------
    def rescan(self):
        self._fill_dirs()
        keep = {k: c.isChecked() for k, c in self.checks.items()}
        self.infos = addonkit.scan(self.settings)
        self.t.setRowCount(0)
        self.checks = {}
        order = sorted(self.infos.values(), key=lambda a: (a.type != "module", a.category, a.name))
        for r, a in enumerate(order):
            reqs = ("all installed" if not a.missing else "missing: " + ", ".join(a.missing)) if a.requires else "—"
            loaded = a.id in addonkit.REGISTRY.addons
            st = a.state if a.state != "disabled" or loaded else "disabled"
            text, kind = STATE_TEXT.get(st, (st, "idle"))
            folder = "built-in" if a.builtin else str(a.path.parent)
            if a.overrides_builtin:
                folder += " (overrides built-in)"
            W.set_row(self.t, r, ["", a.name, a.type, a.category, a.version, reqs, text, folder],
                      {5: T.WARN if a.missing else T.MUTED, 6: {"ok": T.OK, "bad": T.BAD, "warn": T.WARN}.get(kind, T.MUTED)})
            self.t.item(r, 1).setData(Qt.UserRole, a.id)
            cb = QCheckBox()
            cb.setChecked(keep.get(a.id, a.enabled))
            cb.setEnabled(a.state != "error" or not a.error.startswith(("addon.toml", "id ")))
            cb.toggled.connect(lambda on, aid=a.id: self._toggled(aid, on))
            self.t.setCellWidget(r, 0, cb)
            self.checks[a.id] = cb
            if a.id not in self.initial:
                self.initial[a.id] = a.enabled
        self.t.resizeColumnsToContents()
        self._update_changes()
        if self.t.rowCount():
            self.t.selectRow(0)

    def _selected(self):
        rows = self.t.selectionModel().selectedRows()
        if not rows:
            return None
        aid = self.t.item(rows[0].row(), 1).data(Qt.UserRole)
        return self.infos.get(aid)

    def _show_selected(self):
        a = self._selected()
        if a is None:
            self.l_desc.setText("")
            return
        lines = [f"<b>{a.name}</b> · {a.id} {a.version}" + (f" · by {a.author}" if a.author else ""), a.description]
        if a.depends:
            lines.append("Needs: " + ", ".join(self.infos[d].name if d in self.infos else f"{d} (not found)" for d in a.depends))
        if a.optional:
            lines.append("Uses when installed: " + ", ".join(self.infos[d].name if d in self.infos else d for d in a.optional))
        if a.requires:
            lines.append("Python packages: " + ", ".join(a.requires))
        lines.append(f"Folder: {a.path}")
        if a.error:
            lines.append(f"<span style='color:{T.BAD}'>{a.error.splitlines()[-1] if a.error else ''}</span>")
        self.l_desc.setText("<br>".join(x for x in lines if x))

    def _toggled(self, aid, on):
        a = self.infos[aid]
        if on:
            for d in a.depends:
                if d in self.checks and not self.checks[d].isChecked():
                    self.checks[d].setChecked(True)
                    self.hub_note(f"“{self.infos[d].name}” turned on too — “{a.name}” needs it.")
        else:
            dependents = [x for x in self.infos.values() if aid in x.depends and self.checks.get(x.id) and
                          self.checks[x.id].isChecked()]
            if dependents:
                names = ", ".join(x.name for x in dependents)
                if W.confirm(self, "Add-on needed", f"{names} need “{a.name}”. Turn them off too?", "Turn off"):
                    for x in dependents:
                        self.checks[x.id].setChecked(False)
                else:
                    self.checks[aid].blockSignals(True)
                    self.checks[aid].setChecked(True)
                    self.checks[aid].blockSignals(False)
        self._update_changes()

    def hub_note(self, text):
        self.l_changes.setText(text)
        self.l_changes.setVisible(True)

    def _changes(self):
        return {aid: cb.isChecked() for aid, cb in self.checks.items() if cb.isChecked() != self.initial.get(aid)}

    def _update_changes(self):
        ch = self._changes()
        self.b_apply.setEnabled(bool(ch))
        if ch:
            on = [self.infos[a].name for a, v in ch.items() if v]
            off = [self.infos[a].name for a, v in ch.items() if not v]
            parts = ([f"turn on: {', '.join(on)}"] if on else []) + ([f"turn off: {', '.join(off)}"] if off else [])
            self.l_changes.setText("After restart — " + " · ".join(parts))
        self.l_changes.setVisible(bool(ch) or self.l_changes.isVisible())

    def _save(self):
        for aid, cb in self.checks.items():
            self.settings.set(f"addons.enabled.{aid}", cb.isChecked())
        self.settings.flush()

    def apply_restart(self):
        self._save()
        self.restart_requested = True
        self.accept()

    def close_dialog(self):
        if self._changes():
            if W.confirm(self, "Add-ons", "Save these changes for the next start (without restarting now)?", "Save"):
                self._save()
        self.reject()

    # ---- actions --------------------------------------------------------------------------------------
    def install_selected(self):
        a = self._selected()
        if a is None:
            return
        miss = inst.missing(a.requires)
        if not miss:
            W.notice(self, "Requirements", f"Everything “{a.name}” needs is already installed.")
            return
        dlg = InstallDialog(self, miss, f"Installing what “{a.name}” needs")
        dlg.exec()
        self.rescan()

    def new_from_template(self):
        aid, ok = QInputDialog.getText(self, "New add-on", "Add-on id (lower-case letters, digits, _), e.g. keithley2000:")
        if not ok or not aid.strip():
            return
        aid = aid.strip().lower()
        name, ok = QInputDialog.getText(self, "New add-on", "Display name, e.g. Keithley 2000 multimeter:")
        if not ok:
            return
        dest = Path(self._user_dirs()[0]) if self._user_dirs() else addonkit.default_user_dir()
        dest.mkdir(parents=True, exist_ok=True)
        try:
            path = addonkit.create_from_template(dest, aid, name.strip() or aid)
        except Exception as e:
            W.notice(self, "New add-on", str(e))
            return
        if str(dest) not in self._user_dirs():
            self.settings.set("addons.dirs", self._user_dirs() + [str(dest)])
        self.rescan()
        if W.confirm(self, "New add-on", f"Created {path}\n\nIt is a working SCPI-instrument add-on with a simulator. "
                     "Edit driver.py and window.py (the design guide walks through it), then tick it and restart.\n\n"
                     "Open the folder now?", "Open folder"):
            _open(str(path))

    def open_selected(self):
        a = self._selected()
        if a is not None:
            _open(str(a.path))

    def open_guide(self):
        _open(str(addonkit.GUIDE_PATH))


def _open(path):
    import subprocess
    if sys.platform.startswith("win"):
        os.startfile(path)  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        try:
            subprocess.Popen(["xdg-open", path])
        except OSError:
            pass
