"""O-1 by execution: run a branch's own supervisor in its own simulator as the machine was bought.

Unlike the other checks, this one runs the repo's code, because the claim is about what that code does:
"as bought, no supervisor branch can run a purge or a vent". The machine as bought has no percent-range oxygen
sensor (budget line G6 is `later`), so the Pi's 4-20 mA input for it carries no current. The Pi node turns any
input under 3.6 mA into NaN (PR 510 bda5bdc control/ftctl/hw/pinode.py:69-72), and the simulator has a switch for
exactly that (`world.loops_broken`). This script sets it for `o2_pct` and starts a 3-layer build.

Section 5 does the same for G-2. The simulator lets air into the box at `vent_flow_Lpm` (10 L/min, "estimate")
whenever the VENT valve is open (hw/sim.py, `q_air = ... g.vent_flow_Lpm if io.get("VENT")`). On the machine
that valve opens onto a breather with nothing behind it; gas_checks.py section 2 puts the most that can come in at
0.13 L/min. Here the simulated box is given that flow while the supervisor keeps its own setting.

Usage (numpy and h5py on the path; nothing is written into the checkout):
  python supervisor_as_bought.py <path to a branch's desktop-lpbf/fast-track/control> <label>

Run on 2026-12-28 against PR 510 bda5bdc and PR 562 85ab455; the output is in out/supervisor_as_bought.txt.
"""
import copy
import inspect
import json
import pathlib
import sys
import tempfile

ctl, label = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
sys.path.insert(0, str(ctl))

from ftctl.clock import SimClock            # noqa: E402
from ftctl.config import Config             # noqa: E402
from ftctl.hw.sim import make_sim_machine   # noqa: E402
from ftctl.logger import BuildLog           # noqa: E402
from ftctl.scanprog import synthetic        # noqa: E402
from ftctl.supervisor import Supervisor     # noqa: E402


def run(cfg, percent_sensor_fitted, tag, world_vent_Lpm=None):
    prog = synthetic(30)
    clock = SimClock(speed=0.0)
    kw = {"seed": 1}
    if "recorder" in inspect.signature(make_sim_machine).parameters:
        kw["recorder"] = False
    wcfg = cfg
    if world_vent_Lpm is not None:                  # the box gets this much air in the vent; the supervisor's own
        wcfg = copy.deepcopy(cfg)                   # configuration keeps its 10 L/min
        wcfg.gas.vent_flow_Lpm = world_vent_Lpm
    m = make_sim_machine(wcfg, clock, prog.timing(), **kw)
    if not percent_sensor_fitted:
        m.world.loops_broken.add("o2_pct")          # the input with nothing on it: under 3.6 mA, NaN
    out = pathlib.Path(tempfile.mkdtemp(prefix="o1-"))
    sup = Supervisor(m, cfg, prog, BuildLog(out, clock, tag), clock)
    summ = sup.run([0, 1, 2], startup=True, finish=True)
    w = m.world
    faults = summ.get("faults") or summ.get("fault") or []
    states = summ.get("states") or []
    print(f"  result: {summ.get('result')}")
    print(f"  faults: {json.dumps(faults, default=str)[:400]}")
    print(f"  states: {' > '.join(str(s) for s in states)[:600]}")
    print(f"  simulated time {clock.now() / 60.0:.1f} min; layers done {summ.get('layers_done')}; "
          f"laser on {summ.get('sim', {}).get('laser_on_s')} s")
    print(f"  box oxygen at the end {w.o2:.0f} ppm ({w.o2 / 1e4:.2f} %); argon used "
          f"{summ.get('sim', {}).get('argon_used_L')} L; trace cell in air "
          f"{summ.get('sim', {}).get('trace_cell_in_air_s')} s")
    t = getattr(sup, "times", {}) or {}
    if "vent_s" in t:
        print(f"  the vent took {t['vent_s'] / 60.0:.0f} min")
    parts = [f"{k[:-2]} {v / 60.0:.1f}" for k, v in t.items() if k.endswith("_s") and isinstance(v, (int, float))]
    if parts:
        print(f"  the supervisor's own phase times, min: {', '.join(parts)}")
    return summ


print(f"== {label}: control/ftctl, 3 layers of a synthetic scan program, Ø40 bed")
base = Config().for_state("FT-1", None)
has_now = hasattr(base, "now_set")
has_pct_flag = hasattr(base.gas, "pct_fitted") or hasattr(base, "pct_fitted")
print(f"Config.now_set() (the bought screw piston and X-LSM150A): {'present' if has_now else 'ABSENT'}")
print(f"a 'percent sensor fitted' switch in the configuration: {'present' if has_pct_flag else 'ABSENT'}")

print("\n1. The branch's default simulated machine (a percent sensor is simulated), its default stages:")
run(Config().for_state("FT-1", None), True, "default")

if has_now:
    print("\n2. now_set(), the simulator's percent sensor left in (what `simulate --now` runs):")
    run(Config().for_state("FT-1", None).now_set(), True, "now-with-sensor")
    print("\n3. now_set(), the percent input with nothing on it (the machine as bought):")
    run(Config().for_state("FT-1", None).now_set(), False, "now-as-bought")
else:
    print("\n2. This branch has no now_set(): it cannot be told to drive the bought stages. Skipped.")

if has_pct_flag:
    print("\n4. Default stages, the branch's own switch set to 'no percent sensor', the input with nothing on it:")
    cfg = Config().for_state("FT-1", None)
    if hasattr(cfg.gas, "pct_fitted"):
        cfg.gas.pct_fitted = False
    else:
        cfg.pct_fitted = False
    s = run(cfg, False, "timed")
else:
    print("\n4. This branch has no switch for 'no percent sensor'. Default stages, the input with nothing on it:")
    run(Config().for_state("FT-1", None), False, "default-no-sensor")

AIR = 0.13      # L/min: the most a 0.2 m argon column drives in through the feed tube (gas_checks.py section 2)
print(f"\n5. The vent, with the box given {AIR} L/min of air (what the breather can pass) and not the configured "
      f"{base.gas.vent_flow_Lpm:g}:")
if has_pct_flag:
    cfg = Config().for_state("FT-1", None)
    cfg.gas.pct_fitted = False
    print(f"  (no percent sensor: the supervisor's timed vent is {cfg.gas.timed_vent_s() / 60.0:.0f} min)")
    run(cfg, False, "timed-vent-real-air", world_vent_Lpm=AIR)
else:
    print("  (percent sensor simulated as fitted, default stages: the vent waits for 19.5 %)")
    run(Config().for_state("FT-1", None), True, "vent-real-air", world_vent_Lpm=AIR)

print("\n6. The fixed part of a build on the T3 bed (percent sensor simulated, default stages; section 1 has the Ø40's):")
try:
    run(Config().for_state("FT-1", "t3"), True, "t3-default")
except Exception as exc:                            # a branch with no T3 bed in its configuration
    print(f"  this branch cannot be configured for the T3 bed: {type(exc).__name__}: {str(exc)[:120]}")
