#!/usr/bin/env python3
"""PR 562's own supervisor and simulator (85ab455) with and without the exhaust's percent O2 sensor (its --no-pct
mode, Gas.pct_fitted False): what a vent valve that does not open does to the end of a build. Not the audit's rig:
PR 562 has no scan controller driver, so this runs its simulated scan card and a 3-layer synthetic program.

    /tmp/venv/bin/python no_pct_vent.py        (writes out/no-pct-vent.json; about 10 s)
"""
import sys, json, math, pathlib
from dataclasses import replace
sys.path.insert(0, "/tmp/wt/pr562/desktop-lpbf/fast-track/control")
from ftctl.config import Config
from ftctl.clock import SimClock
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.supervisor import Supervisor
from ftctl.scanprog import synthetic

class Stuck(dict):
    def __init__(self, d):
        super().__init__(d); self.stuck = {}
    def __getitem__(self, k):
        return self.stuck[k] if k in self.stuck else super().__getitem__(k)
    def get(self, k, default=None):
        return self.stuck[k] if k in self.stuck else super().get(k, default)

def run(name, pct_fitted, vent_stuck=False):
    cfg = Config().for_state("FT-1", "d40")
    cfg.gas = replace(cfg.gas, pct_fitted=pct_fitted)
    prog = synthetic(3)
    clock = SimClock(speed=0)
    m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    w = m.world
    if vent_stuck:
        m.io.out = Stuck(m.io.out)
        m.io.out.stuck["VENT"] = False
    log = BuildLog(pathlib.Path("/tmp/rigout/nopct") / name, clock, name)
    sup = Supervisor(m, cfg, prog, log, clock)
    s = sup.run([0, 1, 2])
    f = s.get("fault") or {}
    ev = [e for e in log.events if e.get("kind") in ("info", "state") and any(k in str(e) for k in ("TIMED_VENT", "TRACE_SAMPLE", "SAFE_TO_OPEN"))]
    return dict(case=name, result=s.get("result"), fault=f.get("code"), message=str(f.get("message"))[:160], t_end_s=round(clock.now(), 1),
                o2_true_ppm_at_end=round(w.o2, 0), plate_C=round(w.plate_C, 1) if hasattr(w, "plate_C") else None,
                states=s.get("states")[-4:], notes=[str(e.get("text", e))[:150] for e in ev][-4:])

rows = [run("pct_ok", True), run("pct_vent_stuck_shut", True, vent_stuck=True),
        run("nopct_ok", False), run("nopct_vent_stuck_shut", False, vent_stuck=True)]
for r in rows:
    print(json.dumps(r))
out = pathlib.Path(__file__).resolve().parent / "out"
out.mkdir(exist_ok=True)
(out / "no-pct-vent.json").write_text(json.dumps(rows, indent=1) + "\n")
