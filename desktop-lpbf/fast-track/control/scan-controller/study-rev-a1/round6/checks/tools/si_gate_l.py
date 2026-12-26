#!/usr/bin/env python3
"""The crosstalk model once more, with GATE_L's own drive.

    /usr/bin/python3 round6/checks/tools/si_gate_l.py     (from study-rev-a1/, after run_checks.sh has run for round6)

sim/si/crosstalk.py gives each net a swing, an edge time and, as a victim, a source resistance, from tables written for
rev A's nets. Round 6's new net GATE_L is in none of them, so the model treats it as any laser-side logic output:
5 V in 2.5 ns from 33 ohm. That is not what the net is. GATE_L is U20's output behind R31 (10 k) with R33 (4.7 k) to
GND_L: 0.32 x 12.2 V = 3.9 V, from 3.2 k, into about 10 pF (35 mm of track, U27's pin 3 and three pads; estimated),
so its 10-90 % edge is 2.2 x 3.2 k x 10 pF = 70 ns. Round 4's NGATE is in the model's table as 5 V in 10 ns.

This script copies the harness's scratch copy of sim/si (which run_checks.sh leaves in its scratch folder), adds GATE_L
to the model's two tables there, runs crosstalk.py again on the same extracted geometry, and writes both results side
by side to round6/checks/round6/raw/crosstalk_gate_l_drive.json. The table (TABLE.md) keeps the model's unpatched
number; ROUNDS.md gives both. Nothing in sim/si/ is changed.
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.join(os.environ.get("R6_SCRATCH", os.path.join(tempfile.gettempdir(), "r6checks")), "round6", "si")
OUT = os.path.normpath(os.path.join(HERE, "..", "round6", "raw", "crosstalk_gate_l_drive.json"))
SWING, EDGE, RS = 3.9, 70e-9, 3.2e3
src = os.path.join(SCRATCH, "scan-controller")
if not os.path.isdir(os.path.join(src, "sim", "si")):
    sys.exit(f"no scratch copy at {src}: run round6/checks/run_checks.sh first (ONLY=si is enough)")
work = os.path.join(SCRATCH, "gate_l")
shutil.rmtree(work, ignore_errors=True)
shutil.copytree(src, os.path.join(work, "scan-controller"))
si = os.path.join(work, "scan-controller", "sim", "si")
before = json.load(open(os.path.join(si, "out", "crosstalk.json")))
p = os.path.join(si, "crosstalk.py")
s = open(p).read()
a = '    if net in ("NGATE", "NARM", "ARM_L"):\n'
b = '    rs = {"NGATE": 1e3, "NARM": 1e3, "ARM_L": 10e3,'
assert s.count(a) == 1 and s.count(b) == 1, "crosstalk.py is not the file this script was written for"
s = s.replace(a, f'    if net == "GATE_L":\n        return {SWING}, {EDGE}, "U20 behind R31 10 k and R33 4.7 k: 3.9 V from 3.2 k into ~10 pF"\n' + a)
s = s.replace(b, f'    rs = {{"GATE_L": {RS}, "NGATE": 1e3, "NARM": 1e3, "ARM_L": 10e3,')
open(p, "w").write(s)
env = dict(os.environ, SCX_SI_SCRATCH=os.path.join(SCRATCH, "scratch"))
subprocess.run([sys.executable, "crosstalk.py"], cwd=si, env=env, check=True, stdout=subprocess.DEVNULL)
after = json.load(open(os.path.join(si, "out", "crosstalk.json")))


def rows(d):
    return {(q["aggressor"], q["victim"]): q for q in d["pairs"]}


A, B = rows(before), rows(after)
keep = ("ratio", "limit_V", "coupled_mm", "min_gap_mm")
res = {"what": "sim/si/crosstalk.py on round 6's board, as the model has it and with GATE_L's own drive entered",
       "gate_l_as_entered": {"swing_V": SWING, "edge_10_90_s": EDGE, "source_ohm_as_victim": RS,
                             "from": "R31 10 k and R33 4.7 k at U20's output: 0.32 x 12.2 V, 3.2 k into about 10 pF (estimated)"},
       "model_default_for_an_unknown_laser_side_net": {"swing_V": 5.0, "edge_10_90_s": 2.5e-9, "source_ohm_as_victim": 33.0},
       "worst_pair_unpatched": max(before["pairs"], key=lambda q: q["ratio"]) and
                               {k: max(before["pairs"], key=lambda q: q["ratio"])[k] for k in ("aggressor", "victim", "ratio")},
       "worst_pair_with_gate_l": {k: max(after["pairs"], key=lambda q: q["ratio"])[k] for k in ("aggressor", "victim", "ratio")},
       "pairs_with_gate_l": []}
for k in sorted(B):
    if "GATE_L" in k:
        res["pairs_with_gate_l"].append({"aggressor": k[0], "victim": k[1],
                                         "unpatched": {x: A[k].get(x) for x in keep} if k in A else None,
                                         "with_gate_l_drive": {x: B[k].get(x) for x in keep}})
changed = [k for k in B if "GATE_L" not in k and (k not in A or abs(A[k]["ratio"] - B[k]["ratio"]) > 1e-9)]
res["other_pairs_changed"] = len(changed)
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(res, indent=1))
