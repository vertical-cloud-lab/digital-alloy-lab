#!/usr/bin/env python3
"""Chapter 6 (v2): ftctl's simulated commissioning runs, from two open PRs at their pinned heads (es.OPEN_PRS).

- Open PR 510 (issue 490): hold and resume, the screw piston's stroke-load check and the recoater's drift check, on
  FT-1 as bought (`--now`). Three short runs of 8 synthetic layers: the lid opened at layer 3 (a hold, resumed after
  5 min), the screw piston binding at layer 4, and the recoater slipping at layer 4.
- Open PR 562 (issue 544): the build-module registry. Each module's ID resistor and the voltage ftctl reads, and the
  checks before the purge: the wrong module in, nothing plugged in, a recipe taller than the module, and the tall
  module's seal limit.

Each PR's control folder is extracted with `git archive` into /tmp/es/ch6/pr<N> (never into the repo, never into
/tmp/pr), the runs are made there, and the trimmed results go to sim-v2.json next to this script, which
build_storyboard.py reads.

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch6/sim_v2.py     # under a minute, in a heavy slot
"""
from __future__ import annotations

import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402

TMP = Path("/tmp/es/ch6")
OUT = HERE / "sim-v2.json"
PY = sys.executable


def extract(pr: int) -> Path:
    sha = es.OPEN_PRS[pr]
    dst = TMP / f"pr{pr}"
    stamp = dst / ".sha"
    if not (stamp.exists() and stamp.read_text() == sha):
        dst.mkdir(parents=True, exist_ok=True)
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", sha, "desktop-lpbf/fast-track/control"],
                             capture_output=True, check=True).stdout
        tarfile.open(fileobj=io.BytesIO(tar)).extractall(dst, filter="data")
        stamp.write_text(sha)
    return dst / "desktop-lpbf/fast-track/control"


RUNS_510 = {  # name: fault spec (simulate --now --hold --resume-after 300)
    "hold": "lid_open@layer3",
    "bind": "piston_bind@layer4",
    "slip": "recoater_slip@layer4",
}


def run_510() -> dict:
    ctl = extract(510)
    out = TMP / "sim510"
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for name, fault in RUNS_510.items():
        cmd = [PY, "-B", "-m", "ftctl", "simulate", "--now", "--hold", "--resume-after", "300", "--program",
               "synthetic", "--layers", "8", "--fault", fault, "--out", str(out), "--name", name]
        subprocess.run(cmd, cwd=ctl, capture_output=True, text=True, check=True)
        s = json.load(open(out / f"{name}-summary.json"))
        ev = [json.loads(ln) for ln in open(out / f"{name}-events.jsonl")]
        keep = ("state", "fault", "hold", "resume", "prompt", "warning")
        res[name] = {"fault_spec": fault, "result": s["result"], "fault": s.get("fault"), "holds": s.get("holds"),
                     "times_s": s["times_s"], "warnings": s.get("warnings"), "layers_done": s["layers_done"],
                     "recoater_drift_um": s.get("recoater_drift_um"), "strokes": s.get("strokes"),
                     "events": [{"t": round(e["t"], 1), "kind": e["kind"], "code": e["code"],
                                 "text": e.get("text", "")[:240]} for e in ev if e["kind"] in keep]}
    return res


MOD562 = r'''
import json, math, sys, tempfile
from dataclasses import replace
sys.path.insert(0, sys.argv[1])
from ftctl.clock import SimClock
from ftctl.config import Config
from ftctl.hw.sim import make_sim_machine
from ftctl.logger import BuildLog
from ftctl.scanprog import synthetic
from ftctl.supervisor import Supervisor
from ftctl import modules as M

def rig(cfg, prog):
    clock = SimClock(); m = make_sim_machine(cfg, clock, prog.timing(), seed=1)
    log = BuildLog(tempfile.mkdtemp(dir=sys.argv[2]), clock)
    return m, log, Supervisor(m, cfg, prog, log, clock)

def first_fault(log):
    for e in log.events:
        if e["kind"] == "fault":
            return {"t": round(e["t"], 1), "code": e["code"], "text": e.get("text", "")}

out = {"modules": {k: dict(id_ohm=v.id_ohm, id_volts=round(v.id_volts(), 3), build_mm=v.build_mm, stroke_mm=v.stroke_mm,
                           max_setpoint_C=(None if math.isinf(v.max_setpoint_C) else v.max_setpoint_C),
                           deadleg_strokes=v.deadleg_strokes, hopper_g=getattr(v, "hopper_g", None))
                   for k, v in M.MODULES.items()},
       "id_tolerance": M.ID_TOLERANCE, "drives": dict(M.DRIVES)}
runs = {}
m, log, sup = rig(Config().for_bed("t3"), synthetic(3, size=10.0)); m.world.module_ohm = M.MODULES["d40"].id_ohm
s = sup.run(list(range(3))); runs["wrong_module"] = dict(fault=s.get("fault"), first=first_fault(log))
m, log, sup = rig(Config().for_bed("d40"), synthetic(2, size=10.0)); m.world.module_ohm = math.inf
s = sup.run(list(range(2)), finish=False); runs["unplugged"] = dict(fault=s.get("fault"), first=first_fault(log))
m, log, sup = rig(Config().for_bed("d40"), synthetic(510, size=4.0))
s = sup.run(list(range(510))); runs["too_tall"] = dict(fault=s.get("fault"), first=first_fault(log))
cfg = Config().for_bed("v40"); cfg.thermal = replace(cfg.thermal, setpoint_C=250.0)
m, log, sup = rig(cfg, synthetic(20, size=4.0))
s = sup.run(list(range(20))); runs["seal_limit"] = dict(fault=s.get("fault"), first=first_fault(log))
cfg = Config().for_bed("v40")
m, log, sup = rig(cfg, synthetic(3, size=10.0))
s = sup.run(list(range(3)), finish=False)
runs["v40_start"] = dict(result=s["result"], times_s=s.get("times_s"),
                         deadleg_below_pct=cfg.gas.deadleg_below_pct,
                         events=[dict(t=round(e["t"], 1), kind=e["kind"], code=e["code"], text=e.get("text", "")[:200])
                                 for e in log.events if e["code"] in ("MODULE_ID", "DEADLEG", "PURGE", "HEAT", "HOME", "READY")])
out["runs"] = runs
print(json.dumps(out, default=str))
'''


def run_562() -> dict:
    ctl = extract(562)
    tmp = TMP / "sim562"
    tmp.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([PY, "-B", "-c", MOD562, str(ctl), str(tmp)], capture_output=True, text=True, check=True,
                       cwd=ctl)
    return json.loads(r.stdout.strip().splitlines()[-1])


FACTS = r'''
import dataclasses, inspect, json, sys
sys.path.insert(0, sys.argv[1])
from ftctl import commission, config
out = {}
if hasattr(commission, "Marks"):                       # PR 508: every commissioning pass mark in one place
    out["marks"] = dataclasses.asdict(commission.Marks())
cfg = config.Config()
for grp in ("hold", "stroke", "screw", "rehome", "spread", "cooling", "contacts"):
    if hasattr(cfg, grp):
        out[grp] = dataclasses.asdict(getattr(cfg, grp))
for name in ("MONTHLY_POWER_TOL", "MONTHLY_POWER_DRIFT", "LEAK_MAX_DECAY_MBAR", "LEAK_TREND", "TC_REF_UNCERTAINTY_C"):
    if hasattr(commission, name):
        out[name] = getattr(commission, name)
sig = {}
for fn in ("leak_test", "laser_power_check", "room_o2_bump_test", "interlock_monitor_check", "thermocouple_check",
           "chain_proof_test", "hot_piston_test", "dose_calibration", "dose_spread_test", "focus_ladder"):
    f = getattr(commission, fn, None)
    if f:
        sig[fn] = {k: v.default for k, v in inspect.signature(f).parameters.items() if v.default is not inspect._empty
                   and not callable(v.default)}
out["signatures"] = sig
print(json.dumps(out, default=str))
'''


def facts(pr: int) -> dict:
    ctl = extract(pr)
    r = subprocess.run([PY, "-B", "-c", FACTS, str(ctl)], capture_output=True, text=True, check=True, cwd=ctl)
    return json.loads(r.stdout.strip().splitlines()[-1])


def main():
    with es.heavy_slot("ch6 ftctl sims"):
        res = {"prs": {str(p): es.OPEN_PRS[p] for p in (508, 510, 562)}, "pr510": run_510(), "pr562": run_562(),
               "facts508": facts(508), "facts510": facts(510)}
    OUT.write_text(json.dumps(res, indent=1, default=str) + "\n")
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} kB)")


if __name__ == "__main__":
    main()
