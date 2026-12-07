"""Simulated Rigol MHO5104: CH1 a 25 MHz test tone, CH2 a beat if a laser add-on provides one."""
from __future__ import annotations

import math
import re
import struct
import time

import numpy as np

from labtools.sim.base import RNG, OptionStore, SCPIModel, num as _num


class RigolModel(SCPIModel):
    def __init__(self, world):
        self.w = world
        self.errors = []
        self.tb, self.tbo, self.mdepth, self.acq = 20e-9, 0.0, 10_000, "NORM"
        self.ch = {n: {"DISP": "1" if n <= 2 else "0", "SCAL": 0.2, "OFFS": 0.0, "COUP": "DC",
                       "BWL": "OFF", "PROB": 1.0, "IMP": "FIFT", "UNIT": "VOLT", "INV": "OFF"}
                   for n in range(1, 5)}
        self.trig = {"MODE": "EDGE", "SWE": "AUTO", "COUP": "DC", "SRC": "CHAN1", "SLOP": "POS",
                     "LEV": 0.0, "HOLD": 8e-9}
        self.wav = {"SRC": 1, "MODE": "MAX", "FMT": "WORD", "PTS": 1000, "START": 1, "STOP": 1000}
        self.status_seq = []
        self.awg = ("SIN", 1000.0)
        self.opt = OptionStore({":SYSTEM:RCLOCK": "COUT", ":TIMEBASE:VERNIER": "0", ":TIMEBASE:DELAY:ENABLE": "0",
                                ":TIMEBASE:DELAY:SCALE": "1.0E-08", ":TRIGGER:NREJECT": "0", ":DISPLAY:GRID": "FULL",
                                ":DISPLAY:WBRIGHTNESS": "50", ":DISPLAY:GRADING:TIME": "MIN",
                                ":SOURCE1:OUTPUT:STATE": "0", ":SOURCE1:VOLTAGE": "1.0", ":SOURCE1:VOLTAGE:OFFSET": "0",
                                ":SYSTEM:BEEPER": "0"})
        for n in range(1, 5):
            self.opt.set(f":CHANNEL{n}:VERNIER", "0")
            self.opt.set(f":CHANNEL{n}:LABEL:CONTENT", f'"CH{n}"')

    def srate(self):
        return min(4e9, self.mdepth / (self.tb * 10))

    # the guide's settings answer with their documented default; no AWG on this model, like the real MHO5104
    _REJECT = (":SOURCE", ":OUTPUT", ":BODEPLOT")
    _guide = None

    def _guide_reply(self, c):
        cmd = c.strip()
        if RigolModel._guide is None:
            import json, os
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guide_options.json")
            RigolModel._guide = {}
            for d in json.load(open(path, encoding="utf-8")):
                if d.get("get"):
                    dv = d.get("default") or ""
                    if d["kind"] == "choice":
                        dv = next((x for x in d["choices"] if x.upper().startswith(dv.upper()[:4])), d["choices"][0]) \
                            if dv not in ("", "-") else d["choices"][0]
                    elif d["kind"] == "bool":
                        dv = "1" if dv.upper() in ("ON", "1") else "0"
                    elif d["kind"] in ("number", "int"):
                        try:
                            dv = str(float(dv.split()[0]))
                        except (ValueError, IndexError):
                            dv = "0"
                    RigolModel._guide[d["get"].upper()] = dv
        u = cmd.upper()
        if u.startswith(self._REJECT):
            if u.endswith("?"):
                self.errors.append('-113,"Undefined header; keyword cannot be found"')
                return ""
            return None
        if u.endswith("?") and u in RigolModel._guide:
            stored = self.opt.get(u[:-1])
            return stored if stored is not None else RigolModel._guide[u]
        if not u.endswith("?") and " " in u and (u.split()[0] + "?") in RigolModel._guide:
            self.opt.set(u.split()[0], cmd.split(None, 1)[1])
            return None
        return None

    def handle(self, c):
        """The model's own handling first; the guide's defaults only for queries it doesn't know."""
        u = c.strip().upper()
        if u.startswith(self._REJECT):
            return self._guide_reply(c)
        r = self._handle_model(c)
        if r is None and u.endswith("?"):
            return self._guide_reply(c)
        return r

    def _handle_model(self, c):
        u = c.upper()
        if u == "*IDN?": return "RIGOL TECHNOLOGIES,MHO5104,MHO5C283M0017,00.01.02"
        if u in ("*CLS", ":RUN", ":STOP", ":CLEAR", ":TRIGGER:FORCE", ":AUTOSCALE", ":AUTOSET"):
            if u == ":STOP": self.status_seq = []
            return None
        if u == ":SINGLE":
            self.status_seq = ["WAIT", "TD", "STOP"]; return None
        if u == ":TRIGGER:STATUS?":
            return self.status_seq.pop(0) if self.status_seq else "STOP"
        if u == ":SYSTEM:ERROR?":
            return self.errors.pop(0) if self.errors else '0,"No error"'

        if u.startswith(":SYSTEM:RCLOCK "):
            self.opt.set(":SYSTEM:RCLOCK", u.split()[1]); return None
        m = re.match(r":TIMEBASE:MAIN:SCALE\s+(\S+)", u)
        if m: self.tb = float(m.group(1)); return None
        m = re.match(r":TIMEBASE:MAIN:OFFSET\s+(\S+)", u)
        if m: self.tbo = float(m.group(1)); return None
        if u.startswith(":TIMEBASE:MODE "): return None
        if u == ":TIMEBASE:MAIN:SCALE?": return f"{self.tb:.6E}"
        if u == ":TIMEBASE:MAIN:OFFSET?": return f"{self.tbo:.6E}"
        if u == ":TIMEBASE:MODE?": return "MAIN"
        m = re.match(r":CHANNEL(\d):(\w+)(\?|\s+(\S+))", u)
        if m:
            n, k = int(m.group(1)), m.group(2)[:4]
            key = {"DISP": "DISP", "SCAL": "SCAL", "OFFS": "OFFS", "COUP": "COUP", "BWLI": "BWL",
                   "PROB": "PROB", "IMPE": "IMP", "UNIT": "UNIT", "INVE": "INV"}.get(k)
            if key is None: return self.opt.handle(c)
            if m.group(3) == "?":
                v = self.ch[n][key]
                return f"{v:.6E}" if isinstance(v, float) else str(v)
            val = m.group(4)
            if key == "DISP": val = "1" if val in ("ON", "1") else "0"
            elif isinstance(self.ch[n][key], float): val = float(val)
            self.ch[n][key] = val
            return None
        if u.startswith(":ACQUIRE:MDEPTH "):
            a = u.split()[1]
            self.mdepth = 10_000 if a == "AUTO" else int(float(a)); return None
        if u.startswith(":ACQUIRE:TYPE "): self.acq = u.split()[1]; return None
        if u.startswith(":ACQUIRE:AVERAGES "): return None
        if u == ":ACQUIRE:MDEPTH?": return str(self.mdepth)
        if u == ":ACQUIRE:TYPE?": return self.acq
        if u == ":ACQUIRE:AVERAGES?": return "4"
        if u == ":ACQUIRE:SRATE?": return f"{self.srate():.6E}"
        m = re.match(r":TRIGGER:(?:EDGE:)?(\w+)(\?|\s+(\S+))", u)
        if m:
            k = m.group(1)[:4]
            mp = {"MODE": "MODE", "SWEE": "SWE", "COUP": "COUP", "SOUR": "SRC", "SLOP": "SLOP",
                  "LEVE": "LEV", "HOLD": "HOLD"}.get(k)
            if mp is None: return self.opt.handle(c)
            if m.group(2) == "?": return str(self.trig[mp])
            self.trig[mp] = m.group(3); return None
        if u.startswith(":TRIGGER:"): return self.opt.handle(c)
        m = re.match(r":MEASURE:ITEM\? (\w+),CHANNEL(\d)", u)
        if m:
            item = m.group(1)
            vals = {"FREQUENCY": 25e6, "PERIOD": 40e-9, "VAMP": 0.612, "VMAX": 0.306, "VMIN": -0.306,
                    "VRMS": 0.216, "VAVG": -0.0012, "RTIME": 13.4e-9, "PDUT": 50.0,
                    "VTOP": 0.3, "VBASE": -0.3}
            return f"{vals.get(item, 9.9e37):.6E}"
        m = re.match(r":WAVEFORM:(\w+)(\?|\s+(\S+))", u)
        if m:
            k, q, v = m.group(1), m.group(2) == "?", m.group(3)
            if k == "SOURCE":
                if q: return f"CHAN{self.wav['SRC']}"
                self.wav["SRC"] = int(v[-1]); return None
            if k == "MODE": return "MAX" if q else None
            if k == "FORMAT":
                if not q: self.wav["FMT"] = v
                return None if not q else self.wav["FMT"]
            if k == "POINTS":
                if q: return str(self.wav["PTS"])
                self.wav["PTS"] = min(int(v), self.wav["STOP"] - self.wav["START"] + 1, self.mdepth)
                return None
            if k in ("START", "STOP"):
                if q: return str(self.wav[k])
                self.wav[k] = int(v); return None
            if k == "PREAMBLE":
                dt = 1 / self.srate()
                yinc = self.ch[self.wav["SRC"]]["SCAL"] * 8 / 65536 if self.wav["FMT"] == "WORD" \
                    else self.ch[self.wav["SRC"]]["SCAL"] * 8 / 256
                yref = 32768 if self.wav["FMT"] == "WORD" else 128
                return (f"{1 if self.wav['FMT']=='WORD' else 0},0,{self.wav['PTS']},1,"
                        f"{dt:.6E},{-self.tb * 5:.6E},0,{yinc:.6E},0,{yref}")
        if u == ":SOURCE1:FUNCTION?": return self.awg[0]
        if u == ":SOURCE1:FREQUENCY?": return f"{self.awg[1]:.6E}"
        if u.startswith(":SOURCE1:FUNCTION "): self.awg = (u.split()[1], self.awg[1]); return None
        if u.startswith(":SOURCE1:FREQUENCY "): self.awg = (self.awg[0], _num(u.split()[1])); return None
        if u.startswith(":CURSOR"): return None if "?" not in u else "[]"
        if u in ("*STB?", "*ESR?"): return "0"
        return self.opt.handle(c)

    def binary(self, cmd):
        u = cmd.upper()
        if u == ":WAVEFORM:DATA?":
            n = self.wav["STOP"] - self.wav["START"] + 1
            dt = 1 / self.srate()
            t = (self.wav["START"] - 1 + np.arange(n)) * dt
            ch = self.wav["SRC"]
            f0, amp = 25e6, 0.306
            rms = self.w.beat_phase_rms() if ch == 1 else 0.05
            if ch == 2:                                    # CH2: the laser–comb beat (OPL #2 input)
                lb = getattr(self.w, "laser_beat_hz", lambda: None)()
                opl2 = self.w.models.get("opl2")
                locked = bool(opl2 is not None and getattr(opl2, "locked", False))
                if locked:
                    lb = opl2.p["BNTGT"] * 1e6
                f0, amp, rms = (lb or 1e6), (0.1 if lb else 0.0), (0.3 if locked else 0.8)
            # phase noise band-limited to 500 kHz with the requested rms
            Ph = np.fft.rfft(RNG.normal(0, 1, n))
            fr = np.fft.rfftfreq(n, dt)
            Ph[(fr > 5e5) | (fr == 0)] = 0
            ph = np.fft.irfft(Ph, n)
            ph = ph / (ph.std() + 1e-12) * rms
            v = amp * np.sin(2 * np.pi * f0 * t + ph + (0 if ch == 1 else np.pi / 2))
            v += RNG.normal(0, 0.002, n)
            scal = self.ch[ch]["SCAL"]
            if self.wav["FMT"] == "WORD":
                code = np.clip(np.round(v / (scal * 8 / 65536) + 32768), 0, 65535).astype(np.uint16)
            else:
                code = np.clip(np.round(v / (scal * 8 / 256) + 128), 0, 255).astype(np.uint8)
            return code
        if u == ":DISPLAY:DATA?":
            return bytearray(b"BM" + bytes(60))
        return None





def install(world) -> None:
    world.rigol = RigolModel(world)
    world.add_visa("USB0::0x1AB1::0x0450::MHO5C283M0017::INSTR", world.rigol)
