"""Step the tunable laser and read the OSA peak at each point; write a CSV.

    python examples/03_laser_sweep_osa.py [--sim]
"""
from _common import maybe_sim

import labtools

AQ6370C = labtools.addon("aq6370c").AQ6370C          # tool add-on
HP8168 = labtools.addon("laser_lock").HP8168          # part of the laser lock module

maybe_sim()
with HP8168.find() as laser, AQ6370C.find() as osa:
    laser.set_power_uw(500)
    osa.configure(span_nm=2.0, resolution_nm=0.02)

    def measure(wl):
        osa.configure(center_nm=wl)
        osa.single_sweep()
        pk_nm, pk_dbm = osa.peak()
        print(f"set {wl:.3f} nm -> OSA peak {pk_nm:.3f} nm, {pk_dbm:.1f} dBm")
        return pk_nm, pk_dbm

    # output is switched on for the sweep and always off afterwards
    rows = laser.stepped_sweep(1549.0, 1551.0, 0.5, dwell_s=0.2, callback=measure)
    meta = {"laser": laser.snapshot(), "osa": osa.settings()}

# the CSV starts with a "#" header recording time, software version and both instruments' settings
labtools.datafile.write_csv("laser_osa_sweep.csv", ["set_nm", "osa_peak_nm", "osa_peak_dbm"],
                            rows=[(wl, pk, dbm) for wl, (pk, dbm) in rows], kind="laser sweep vs OSA", meta=meta)
print("wrote laser_osa_sweep.csv")
