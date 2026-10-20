"""Step the tunable laser and read the HP 8163A optical power meter at each point; write a CSV.

    python examples/05_laser_power_meter.py [--sim]
"""
from _common import maybe_sim

import labtools
from labtools.core.units import eng, w_to_dbm

HP8163A = labtools.addon("hp8163a").HP8163A          # tool add-on
HP8168 = labtools.addon("laser_lock").HP8168          # part of the laser lock module

maybe_sim()
with HP8168.find() as laser, HP8163A.find() as pm:
    laser.set_power_dbm(-7.0)
    pm.set_averaging_s(0.1, slot=1)

    def measure(wl):
        pm.set_wavelength_nm(wl, slot=1)               # sensor calibration follows the laser
        w = pm.read()
        print(f"{wl:.3f} nm -> {eng(w, 'W')} ({w_to_dbm(w):.2f} dBm)")
        return w

    # output is switched on for the sweep and always off afterwards
    rows = laser.stepped_sweep(1545.0, 1555.0, 1.0, dwell_s=0.3, callback=measure)
    meta = {"laser": laser.snapshot(), "power_meter": pm.read_options()}

labtools.datafile.write_csv("laser_power_sweep.csv", ["wavelength_nm", "power_w"], rows=rows,
                            kind="laser power vs wavelength", meta=meta)
print("wrote laser_power_sweep.csv (pandas: pd.read_csv(path, comment='#'))")
