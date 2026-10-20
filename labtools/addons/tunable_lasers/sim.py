"""Simulated HP 8168E (GPIB2::2) and SWS17101 (GPIB2::10)."""
from __future__ import annotations

from labtools.sim.base import OptionStore, SCPIModel, num as _num


class HP8168Model(SCPIModel):
    def __init__(self, model="HP8168D", serial="3610G00108"):
        self.idn = f"HEWLETT-PACKARD,{model},{serial},5.00"
        self.wl, self.p, self.out = 1550.1e-9, 200e-6, False
        self.am_src, self.am_state, self.am_f = 2, False, 80000.0
        e = "8168E" in model
        self.wl_lim = (1475e-9, 1575e-9) if e else (1480e-9, 1570e-9)
        self.opt = OptionStore({":WAVELENGTH:REFERENCE": "1.540000000000E-06", ":WAVELENGTH:FREQUENCY": "0",
                                ":POWER:UNIT": "+0", ":POWER:ATTENUATION:AUTO": "+1", ":POWER:ATTENUATION": "0",
                                ":POWER:ATTENUATION:DARK": "+0", ":SOURCE:MODOUT": "+0",
                                ":STATUS:QUESTIONABLE:CONDITION": "+0", ":LOCK": "+0", ":DISPLAY:ENABLE": "+1",
                                ":SYSTEM:DATE": "26/10/14", ":SYSTEM:TIME": "09:30:00"})

    def handle(self, c):
        u = c.upper()
        if u == "*IDN?": return self.idn
        if u == "*OPT?": return "PASSIVE COMPONENT TEST,0,0,COHERENCE CONTROL"
        if u == ":SYSTEM:ERROR?": return '+0,"No error"'
        if u in ("*CLS", "*GTL", "*RST"): return None
        if u.startswith("*SAV "): self.saved = getattr(self, "saved", {}); self.saved[u.split()[1]] = (self.wl, self.p); return None
        if u.startswith("*RCL "):
            slot = getattr(self, "saved", {}).get(u.split()[1])
            if slot: self.wl, self.p = slot
            return None
        if u == ":WAVELENGTH?": return f"{self.wl:.12E}"
        if u == ":WAVELENGTH? MIN": return f"{self.wl_lim[0]:.12E}"
        if u == ":WAVELENGTH? MAX": return f"{self.wl_lim[1]:.12E}"
        if u.startswith(":WAVELENGTH "): self.wl = _num(u.split()[1]); return None
        if u == ":WAVELENGTH:REFERENCE:DISPLAY": self.opt.set(":WAVELENGTH:REFERENCE", f"{self.wl:.12E}"); return None
        if u == ":POWER?": return f"{self.p:.6E}"
        if u == ":POWER? MAX": return "1.6E-03"
        if u.startswith(":POWER "): self.p = _num(u.split()[1]); return None
        if u == ":OUTPUT?": return "+1" if self.out else "+0"
        if u.startswith(":OUTPUT "): self.out = u.endswith("ON"); return None
        if u == ":SOURCE:AM:SOURCE?": return f"+{self.am_src}"
        if u.startswith(":SOURCE:AM:SOURCE "): self.am_src = int(_num(u)); return None
        if u == ":SOURCE:AM:STATE?": return "+1" if self.am_state else "+0"
        if u.startswith(":SOURCE:AM:STATE "): self.am_state = u.endswith("ON"); return None
        if u == ":SOURCE:AM:INTERNAL:FREQUENCY?": return f"{self.am_f:.1f}"
        if u.startswith(":SOURCE:AM:INTERNAL:FREQUENCY "): self.am_f = _num(u.split()[1]); return None
        if u in ("*STB?", "*ESR?", ":STATUS:OPERATION:CONDITION?"): return "+0"
        return self.opt.handle(c)

class SWSModel(SCPIModel):
    def __init__(self):
        self.wl, self.p, self.on, self.speed = 1550.0, 0.0, False, 10

    def handle(self, c):
        u = c.upper()
        if u == "*IDN?": return "JDS_Uniphase,SWS17101,0,V4.02"
        if u == "L?": return f"L={self.wl:.3f}"
        if u.startswith("L="): self.wl = float(u[2:]); return None
        if u == "F?": return f"F={299792458.0 / (self.wl * 1e-9) / 1e9:.1f}"
        if u == "P?": return f"P={self.p:.2f}" if self.on else "P=DISABLED"
        if u.startswith("P="): self.p = float(u[2:]); return None
        if u == "ENABLE": self.on = True; return None
        if u == "DISABLE": self.on = False; return None
        if u == "SPEED?": return f"SPEED={self.speed}"
        if u.startswith("SPEED="): self.speed = int(u[6:]); return None
        if u in ("DBM", "MW", "COHCTL_ON", "COHCTL_OFF"): return None
        return None


def install(world) -> None:
    hp, sws = HP8168Model("HP8168E", "3610G00108"), SWSModel()
    world.models.update(laser_hp=hp, laser_sws=sws)
    world.add_visa("GPIB2::2::INSTR", hp)
    world.add_visa("GPIB2::10::INSTR", sws)
