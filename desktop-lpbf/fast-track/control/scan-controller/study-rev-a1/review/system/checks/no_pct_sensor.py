"""Check of finding S8 with PR 556's own supervisor on its simulated machine: a build with no percent-range O2
transmitter on the exhaust (budget-35k/decisions.csv defers it, part G6).

    python no_pct_sensor.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

Case 1: the transmitter's 4-20 mA loop is open from the start, which is what an unfitted transmitter reads
(pinode.py turns a loop below 3.6 mA into NaN). Case 2: the same, with the supervisor's lost-signal check for that
one channel taken out, to see what the purge then does. Case 2 runs only the purge, with its time limit cut from
1 h to 10 min of simulated time. Nothing here is measured: it is the project's simulation.
"""
import json
import math
import pathlib
import sys
import tempfile

control = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(control))

from ftctl.clock import SimClock  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw.sim import make_sim_machine  # noqa: E402
from ftctl.logger import BuildLog  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402
from ftctl.supervisor import Supervisor  # noqa: E402


def world_of(m):
    for part in (m.io, m.scan, m.laser):
        w = getattr(part, "w", None)
        if w is not None:
            return w
    raise SystemExit("could not find the simulated world on the machine")


def run(tag, patch_check):
    cfg = Config()
    if patch_check:
        cfg.gas.purge_timeout_s = 600.0
    clock = SimClock()
    prog = synthetic(80)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    w = world_of(m)
    w.loops_broken.add("o2_pct")
    log = BuildLog(pathlib.Path(tempfile.mkdtemp(prefix="s8_")), clock)
    sup = Supervisor(m, cfg, prog, log, clock)
    if patch_check:
        check = sup._check

        def lenient(t, s):
            s2 = dict(s)
            if s2.get("o2_pct") is None or (isinstance(s2["o2_pct"], float) and math.isnan(s2["o2_pct"])):
                s2["o2_pct"] = 99.0          # a stand-in that passes the lost-signal test and nothing else
            return check(t, s2)
        sup._check = lenient
    summary = sup.run([0, 1])
    f = summary.get("fault") or {}
    return dict(case=tag, result=summary["result"], fault=f.get("code"), message=f.get("message"),
                layers_done=summary.get("layers_done", summary.get("layers")),
                sample_valve_ever_opened=bool(sup.outputs.get("TRACE_SAMPLE")) or sup._trace_t is not None,
                simulated_seconds=round(clock.now(), 1))


out = [run("no percent-O2 transmitter, supervisor as PR 556 ships", False),
       run("the same, lost-signal check for o2_pct taken out, purge limit 10 min", True)]
text = json.dumps(out, indent=1, default=str)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
