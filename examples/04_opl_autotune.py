"""Auto-tune OPL #1 (PLL gain x integrator corner) on residual phase from any scope add-on.

The servo must already be locked. Gain is ramped at most 2 dB per step and the starting
settings are restored if lock is lost. Uses whichever scope add-on is enabled (the Rigol in the
laser lock module).

    python examples/04_opl_autotune.py [--sim]
"""
from _common import maybe_sim

import labtools
from labtools import discovery
from labtools.addonkit import REGISTRY
from labtools.settings import Settings

settings = Settings()
labtools.load_addons(settings)                    # the add-ons ticked in the GUI
comb = labtools.addon("comb_lock", settings)
scopes = REGISTRY.roles_with("scope")
if not scopes:
    raise SystemExit("no scope add-on enabled (Settings → Add-ons)")

sim = maybe_sim()
with discovery.connect_all(settings, roles=("opl1", "ffc", *scopes)) as bench:
    role = next((r for r in scopes if r in bench), None)
    if role is None:
        raise SystemExit("no scope connected")
    opl, scope = bench.opl1, bench.devices[role]
    if sim:                                   # put the simulated cavity on the lock point
        from labtools.sim import get_world
        w = get_world()
        w.ffc.cav_set = w.ffc._cav = w.t_lock
        opl.set_servo(True)
        if role == "scope":
            scope.set_memory_depth(100000); scope.set_timebase_scale(50e-6)
    if not opl.servo_on():
        raise SystemExit("lock OPL #1 first")
    tuner = comb.AutoTuner(opl, comb.TuneConfig(metric="phase_scope", max_trials=40, dwell_s=0.0 if sim else 2.0),
                           scope=scope, on_log=print)
    print(f"scope: {REGISTRY.role_label(role)} · trials: {tuner.estimate_trials()}")
    best = tuner.run()
    print("best:", best)
    tuner.apply_best()
