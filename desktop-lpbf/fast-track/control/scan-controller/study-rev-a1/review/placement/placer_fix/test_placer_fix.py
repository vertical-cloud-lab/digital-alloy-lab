#!/usr/bin/env python3
"""Test the placer fix: run gen_pcb.py's placement before and after the patches, and judge both with the gate.

    python3 test_placer_fix.py [--keep DIR]

Nothing in kicad/ is touched: the folder is copied to a temporary directory twice, the patches in this folder are
applied to one copy, and `gen_pcb.py place` runs in each. If KiCad's stock footprint libraries are not installed (as
on the CI runners), the footprints are taken from the ordered unrouted board instead, which holds every one of them.
Each unrouted placement then goes through placement_check.py --unrouted with this board's rules file. Each copy is
placed twice, with PYTHONHASHSEED 2 and 1, to see whether the placement repeats; the tables use seed 1.

Writes out/placer_fix.md and out/placer_fix.json next to this script.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PLACEMENT = HERE.parent
SC = PLACEMENT.parents[2]                       # .../control/scan-controller
KICAD = SC / "kicad"
CHECK = PLACEMENT / "scripts" / "placement_check.py"
RULES = PLACEMENT / "rules" / "scan-controller.json"
PATCHES = [HERE / "gen_pcb.patch", HERE / "design.patch"]
ROOT = next(p for p in SC.parents if (p / ".git").exists())
STRIP = len(pathlib.Path("a", KICAD.relative_to(ROOT)).parts)    # the patches name a/desktop-lpbf/.../kicad/<file>
WATCH = ["C4", "C5", "TP2", "TP3", "D3", "C10", "R16", "R17", "C30", "C18"]

MKLIB = r'''
import os, sys, pcbnew
board = pcbnew.LoadBoard(sys.argv[1]); out = sys.argv[2]
io = pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXP); done = set()
for fp in board.GetFootprints():
    lid = fp.GetFPID(); lib, name = str(lid.GetLibNickname()), str(lid.GetLibItemName())
    if lib == "scan_controller" or (lib, name) in done:
        continue
    f = pcbnew.FOOTPRINT(fp)
    if f.IsFlipped():
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(0); f.SetPosition(pcbnew.VECTOR2I(0, 0))
    for p in f.Pads():
        p.SetNetCode(0)
    path = os.path.join(out, lib + ".pretty"); os.makedirs(path, exist_ok=True)
    io.FootprintSave(path, f); done.add((lib, name))
print(len(done), "footprints")
'''

PLACE = r'''
import pathlib, sys
sys.path.insert(0, sys.argv[1])
import gen_pcb as G
if sys.argv[2]:
    G.STOCK = pathlib.Path(sys.argv[2])
G.place()
'''


def run(cmd, cwd=None, seed=None):
    env = dict(os.environ, PYTHONHASHSEED=str(seed)) if seed is not None else None
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    out = "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "Debug:" not in l)
    return r.returncode, out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--keep", help="work in this directory and keep it")
    a = ap.parse_args()
    work = pathlib.Path(a.keep or tempfile.mkdtemp(prefix="placer_fix_"))
    work.mkdir(parents=True, exist_ok=True)
    stock = ""
    if not pathlib.Path("/usr/share/kicad/footprints").is_dir():
        stock = str(work / "stock")
        code, out = run([sys.executable, "-c", MKLIB, str(KICAD / "scan-controller-unrouted.kicad_pcb"), stock])
        if code:
            raise SystemExit(out)
    res = {}
    for name in ("before", "after"):
        d = work / name
        if d.exists():
            shutil.rmtree(d)
        shutil.copytree(KICAD, d, ignore=shutil.ignore_patterns("out", "renders", "__pycache__"))
        (d / "out").mkdir()
        if name == "after":
            for p in PATCHES:
                code, out = run(["patch", f"-p{STRIP}", "-d", str(d), "-i", str(p)])
                if code:
                    raise SystemExit(f"{p.name} does not apply: {out}")
        # Python orders a set of strings differently in every process (PYTHONHASHSEED), and the unpatched placer
        # breaks ties in that order: place twice with different seeds to see whether the result repeats
        code, out = run([sys.executable, "-c", PLACE, str(d), stock], cwd=d, seed=2)
        if code:
            raise SystemExit(f"placement failed ({name}): {out[-2000:]}")
        other = {p["ref"]: (p["x"], p["y"], p["rot"]) for p in json.load(open(d / "out" / "placement.json"))["parts"]}
        code, out = run([sys.executable, "-c", PLACE, str(d), stock], cwd=d, seed=1)
        if code:
            raise SystemExit(f"placement failed ({name}): {out[-2000:]}")
        far = next((l for l in out.splitlines() if l.startswith("PLACED FAR")), "")
        rep = d / "out" / "gate.json"
        run([sys.executable, str(CHECK), str(d / "scan-controller-unrouted.kicad_pcb"), str(RULES), "--unrouted",
             "--quiet", "--json", str(rep)])
        g = json.load(open(rep))
        parts = {p["ref"]: p for p in json.load(open(d / "out" / "placement.json"))["parts"]}
        unstable = sorted((r for r in parts if other.get(r) != (parts[r]["x"], parts[r]["y"], parts[r]["rot"])), key=str)
        res[name] = dict(gate=g["gate"], results={r["id"]: r for r in g["results"]}, far=far, unstable=unstable,
                         xy={r: (parts[r]["x"], parts[r]["y"], parts[r]["rot"]) for r in WATCH})
    b, f = res["before"], res["after"]
    changed = []
    for k, r in sorted(f["results"].items()):
        o = b["results"].get(k)
        if o and o["status"] != r["status"]:
            changed.append(dict(id=k, level=r["level"], before=o["status"], after=r["status"], ratio_before=o["ratio"],
                                ratio_after=r["ratio"], text=r["text"]))
    count = lambda x: {s: sum(1 for r in x["results"].values() if r["status"] == s) for s in ("PASS", "FAIL", "INFO", "SKIP")}
    md = ["# The placer fix, tested", "",
          "Written by `placer_fix/test_placer_fix.py`: `gen_pcb.py place` run on copies of `kicad/` before and after "
          "`gen_pcb.patch` and `design.patch`, each placement judged by `placement_check.py --unrouted` with "
          "`rules/scan-controller.json`. Copper lengths are estimates (1.25 x the straight line): nothing is routed.", "",
          f"| | Gate | Checks failing (any level) |", "|---|---|---|",
          f"| before | {b['gate']} | {count(b)['FAIL']} |", f"| after | {f['gate']} | {count(f)['FAIL']} |", "",
          "Where the parts went (x, y in mm, rotation in degrees):", "",
          "| Part | Before | After |", "|---|---|---|"]
    for r in WATCH:
        md.append(f"| {r} | {b['xy'][r][0]:.2f}, {b['xy'][r][1]:.2f}, {b['xy'][r][2]:g} | "
                  f"{f['xy'][r][0]:.2f}, {f['xy'][r][1]:.2f}, {f['xy'][r][2]:g} |")
    md += ["", "Checks whose result changed:", "", "| Check | Level | Before | After | x limit before -> after |",
           "|---|---|---|---|---|"]
    for c in changed:
        md.append(f"| `{c['id']}` | {c['level']} | {c['before']} | {c['after']} | {c['ratio_before']} -> {c['ratio_after']} |")
    md += ["", f"The patched placer's own report: {f['far'] or '(nothing placed far from its anchor)'}", "",
           f"Repeatability (placed with PYTHONHASHSEED 1 and 2): before, {len(b['unstable'])} parts land elsewhere on the "
           f"second run ({', '.join(b['unstable']) or 'none'}); after, {len(f['unstable'])}"
           f"{' (' + ', '.join(f['unstable']) + ')' if f['unstable'] else ''}. The tables above use seed 1.", ""]
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "placer_fix.md").write_text("\n".join(md))
    json.dump(dict(before=dict(gate=b["gate"], xy=b["xy"], counts=count(b), unstable=b["unstable"]),
                   after=dict(gate=f["gate"], xy=f["xy"], counts=count(f), far=f["far"], unstable=f["unstable"]),
                   changed=changed), open(HERE / "out" / "placer_fix.json", "w"), indent=1)
    print("\n".join(md))
    if not a.keep:
        shutil.rmtree(work, ignore_errors=True)
    return 0 if (b["gate"] == "failed" and f["gate"] == "passed") else 1


if __name__ == "__main__":
    sys.exit(main())
