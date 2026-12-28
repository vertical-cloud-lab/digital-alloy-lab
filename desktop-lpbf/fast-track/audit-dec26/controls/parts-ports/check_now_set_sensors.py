#!/usr/bin/env python3
"""Does the supervisor run when the sensors that are not on the Jan 4 list are left unplugged?

This runs PR 510's own simulator (control/ftctl, read from the worktree by path; nothing is written there) as
"the machine under the cap" (Config().now_set()) for two layers, three times:
  1. every sensor present (the control case);
  2. the percent O2 transmitter on the exhaust absent (parts.csv G6, bom-full B0493: later list), so MCC 128
     channel 1 reads below 3.6 mA;
  3. the four MCC 134 thermocouples absent (window ring, beam tube and box air are parts.csv MON6, later list; the
     "stage" one has no part on any list), with the percent O2 transmitter present.
It prints the result of each run. Run it with:  python3 -B check_now_set_sensors.py   (needs numpy, as ftctl does)

Result on December 28, 2026 (PR 510 at bda5bdc4):
  1. every sensor present: result = complete; fault = None; sim time = 4972 s
  2. no percent O2 transmitter (G6): result = fault; fault = O2_HIGH; message = o2_pct signal lost (4-20 mA loop
     below 3.6 mA); sim time = 0 s
  3. no MCC 134 thermocouples (MON6 and 'stage'): result = fault; fault = TC_OPEN; message = thermocouple 'window'
     open; sim time = 0 s
"""
import pathlib
import sys
import tempfile

sys.dont_write_bytecode = True                      # leave no __pycache__ in the worktree
CONTROL = pathlib.Path("/tmp/wt/pr510/desktop-lpbf/fast-track/control")
sys.path.insert(0, str(CONTROL))

from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402


def run(label, loops=(), tcs=()):
    cfg = Config().now_set()
    clock = SimClock()
    prog = synthetic(80)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    m.world.loops_broken |= set(loops)              # 4-20 mA loops that read below 3.6 mA
    m.world.tc_open |= set(tcs)                     # thermocouples that read open
    with tempfile.TemporaryDirectory() as d:
        log = BuildLog(pathlib.Path(d), clock)
        sup = Supervisor(m, cfg, prog, log, clock)
        summ = sup.run([0, 1])
    fault = summ.get("fault") or {}
    print(f"{label}: result = {summ['result']}; fault = {fault.get('code')}; "
          f"message = {fault.get('message') or fault.get('detail')}; sim time = {clock.now():.0f} s")
    return summ


if __name__ == "__main__":
    run("1. every sensor present")
    run("2. no percent O2 transmitter (G6)", loops=["o2_pct"])
    run("3. no MCC 134 thermocouples (MON6 and 'stage')", tcs=["window", "beam_tube", "box_air", "stage"])
