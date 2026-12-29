"""O-1, a second count, by execution: the four monitoring thermocouples the supervisor reads are not bought.

The Pi's MCC 134 reads four type K thermocouples: the window ring (ch 0), the beam tube (1), the box air (2) and the
recoater stage's body (3) (PR 294 499a3a4 control/io-list.csv, row P-02; PR 510 bda5bdc control/ftctl/hw/pinode.py:57).
Their probes are budget line MON6, with the extension cables C7: both `later`, "after first coupons"
(budget-35k/decisions.csv:8; parts.csv MON6 and C7), and the Jan 4 list has no row for them. The MCC 134 itself
(C3) is on the list. An input with no probe on it reads -9999, which the Pi node turns into NaN (pinode.py:65, 280),
and every copy of the supervisor raises TC_OPEN on a NaN in any of the six thermocouples it reads.

This script runs a branch's own supervisor in its own simulator with those four inputs open (the simulator's own
fault-injection set, `world.tc_open`), and with the oxygen side made to pass, so that the thermocouples are the only
thing missing: the simulated percent sensor is left in on PR 510, and PR 562 runs with its own `pct_fitted = False`.

Usage (numpy and h5py on the path; nothing is written into the checkout):
  python monitor_tcs_as_bought.py <path to a branch's desktop-lpbf/fast-track/control> <label>

Run on 2026-12-29 (UTC) against PR 510 bda5bdc and PR 562 85ab455; the output is in out/monitor_tcs_as_bought.txt.
"""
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

MONITOR = ("window", "beam_tube", "box_air", "stage")


def run(cfg, open_tcs, pct_broken, tag):
    prog = synthetic(30)
    clock = SimClock(speed=0.0)
    kw = {"seed": 1}
    if "recorder" in inspect.signature(make_sim_machine).parameters:
        kw["recorder"] = False
    m = make_sim_machine(cfg, clock, prog.timing(), **kw)
    for k in open_tcs:
        m.world.tc_open.add(k)                  # an MCC 134 input with no probe on it
    if pct_broken:
        m.world.loops_broken.add("o2_pct")      # the percent input with nothing on it
    out = pathlib.Path(tempfile.mkdtemp(prefix="tc-"))
    sup = Supervisor(m, cfg, prog, BuildLog(out, clock, tag), clock)
    summ = sup.run([0, 1, 2], startup=True, finish=True)
    faults = summ.get("faults") or summ.get("fault") or []
    print(f"  open inputs: {', '.join(open_tcs) if open_tcs else 'none'}")
    print(f"  result: {summ.get('result')}")
    print(f"  faults: {json.dumps(faults, default=str)[:300]}")
    print(f"  simulated time {clock.now() / 60.0:.1f} min; layers done {summ.get('layers_done')}; "
          f"argon used {summ.get('sim', {}).get('argon_used_L')} L")
    return summ


print(f"== {label}: control/ftctl, 3 layers of a synthetic scan program, Ø40 bed")
base = Config().for_state("FT-1", None)
has_now = hasattr(base, "now_set")
has_pct_flag = hasattr(base.gas, "pct_fitted")


def cfg_as_bought():
    c = Config().for_state("FT-1", None)
    if has_now:
        c = c.now_set()
    if has_pct_flag:
        c.gas.pct_fitted = False
    return c


how = []
if has_now:
    how.append("now_set()")
if has_pct_flag:
    how.append("pct_fitted = False")
else:
    how.append("the simulated percent sensor left in, so the oxygen checks pass")
print(f"configuration: {', '.join(how)}")

print("\n1. All six thermocouples present (the simulator's default):")
run(cfg_as_bought(), (), not has_pct_flag and False, "all-tcs")

print("\n2. The four MCC 134 inputs with no probe on them (MON6 and C7 are `later`):")
run(cfg_as_bought(), MONITOR, False if not has_pct_flag else True, "no-monitor-tcs")

print("\n3. One at a time: which of the four stops the supervisor:")
for k in MONITOR:
    run(cfg_as_bought(), (k,), False if not has_pct_flag else True, f"no-{k}")
