"""Help → Diagnostics: what the app is doing now (memory, threads, window pauses, each instrument's polling)."""
from __future__ import annotations

import os
import sys

from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QVBoxLayout

STARTED = __import__("time").time()


def _memory_mb():
    try:
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes

            class PMC(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                            ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                            ("PeakPagefileUsage", ctypes.c_size_t)]
            c = PMC()
            c.cb = ctypes.sizeof(PMC)
            if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(),
                                                        ctypes.byref(c), c.cb):
                return c.WorkingSetSize / 1048576
            return None
        with open("/proc/self/status") as fh:
            for line in fh:
                if line.startswith("VmRSS"):
                    return int(line.split()[1]) / 1024
    except Exception:
        return None


def _gui_handles():
    """Windows GDI and USER objects held by this process (Qt slows badly as these climb; the limit is 10 000)."""
    if sys.platform != "win32":
        return None, None
    try:
        import ctypes
        h = ctypes.windll.kernel32.GetCurrentProcess()
        return ctypes.windll.user32.GetGuiResources(h, 0), ctypes.windll.user32.GetGuiResources(h, 1)
    except Exception:
        return None, None


def diagnostics(hub) -> list:
    """[(label, value)] — the app as a whole, then one row per instrument."""
    import threading
    import time as _t
    from PySide6.QtWidgets import QApplication
    up = _t.time() - STARTED
    mb = _memory_mb()
    gdi, user = _gui_handles()
    rows = [("Running for", f"{up / 86400:.2f} days" if up > 86400 else f"{up / 3600:.1f} h"),
            ("Memory", f"{mb:.0f} MB" if mb else "—"),
            ("Threads", str(threading.active_count())),
            ("Windows GDI / USER objects", f"{gdi} / {user}" if gdi is not None else "— (Windows only)"),
            ("Qt widgets", str(len(QApplication.allWidgets())))]
    from . import stall_monitor
    m = stall_monitor.MONITOR
    if m is not None:
        rows.append(("Window pauses ≥ 1 s · longest", f"{m.hiccups} · {m.longest_s:.1f} s"))
        rows.append(("Freezes recorded (≥ 10 s)", ", ".join(os.path.basename(f) for f in m.freezes[-3:]) or "none"))
    for role, w in sorted(getattr(hub, "workers", {}).items()):
        age = _t.time() - w.last_ok if w.last_ok else None
        state = "reconnecting" if w.reconnecting else ("failing" if w.fails else "ok")
        rows.append((f"{role}", f"poll {w.poll_ms:.0f} ms avg · last {age:.1f} s ago · {w.poll_n} polls · "
                                f"{w._q.qsize()} queued · {state}" if age is not None else f"{state} · no poll yet"))
    return rows


class DiagnosticsDialog(QDialog):
    def __init__(self, hub, parent=None):
        super().__init__(parent)
        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QApplication, QPushButton, QTableWidget, QTableWidgetItem
        self.hub = hub
        self.setWindowTitle("Diagnostics — Lab Tools")
        self.resize(760, 420)
        v = QVBoxLayout(self)
        v.addWidget(QLabel("What the app is doing now (updated every 2 s, nothing is logged). If it becomes "
                           "sluggish, open this and copy it into your report."))
        self.t = QTableWidget(0, 2)
        self.t.setHorizontalHeaderLabels(["", "Now"])
        self.t.horizontalHeader().setStretchLastSection(True)
        self.t.setColumnWidth(0, 220)
        v.addWidget(self.t)
        self._cpu = (__import__("time").time(), __import__("time").process_time())
        self.l_cpu = QLabel("")
        v.addWidget(self.l_cpu)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        b = QPushButton("Copy")
        b.clicked.connect(lambda: QApplication.clipboard().setText(self.text()))
        bb.addButton(b, QDialogButtonBox.ActionRole)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)
        self._item = QTableWidgetItem
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(2000)
        self.refresh()

    def refresh(self):
        import time as _t
        rows = diagnostics(self.hub)
        now, cpu = _t.time(), _t.process_time()
        pct = 100.0 * (cpu - self._cpu[1]) / max(1e-6, now - self._cpu[0])
        self._cpu = (now, cpu)
        rows.insert(2, ("CPU (one core = 100 %)", f"{pct:.1f} %"))
        self.t.setRowCount(len(rows))
        for r, (k, val) in enumerate(rows):
            self.t.setItem(r, 0, self._item(k))
            self.t.setItem(r, 1, self._item(val))

    def text(self) -> str:
        return "\n".join(f"{self.t.item(r, 0).text()}: {self.t.item(r, 1).text()}" for r in range(self.t.rowCount()))
