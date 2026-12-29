#!/usr/bin/env python3
"""Does the gate catch a part that moves in the next revision? Planted faults on round 2, with and without --baseline.

The rules file's levels are this review's ratings, so most rules are "later" and never fail the gate. That is right
for round 2 as it stands, and wrong for round 4: a later-rated capacitor moved 35 mm away would pass. This plants such
faults in copies of round 2 (`../oss/plant_fault.py`), runs the gate on each, routed and --unrouted, first on its own
and then against round 2's own report as the baseline (`out/round2.json`, `out/round2_unrouted.json`), and also
checks that the baseline raises nothing on round 2 itself, on round 2b, or on round 2 with the corrected placement.

    python3 scripts/test_ratchet.py        # out/ratchet_test.md, out/ratchet_test.json; copies go to a temporary folder
"""
from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent                                     # .../review/placement
R2 = ROOT.parents[1] / "round2" / "round2.kicad_pcb"
R2B = ROOT.parent / "layout" / "fixes" / "round2b" / "round2b.kicad_pcb"
RULES = ROOT / "rules" / "scan-controller.json"
OUT = ROOT / "out"
GATE = ("must", "should")

FAULTS = [  # (name, plant_fault arguments, what it stands for)
    ("C3 moved 35 mm", ["--move", "C3"], "the buck's input capacitor, rule U1-CIN, rated later today"),
    ("C22 moved 35 mm", ["--move", "C22"], "U31's logic-side bypass capacitor, a later rule"),
    ("D20 moved 35 mm", ["--move", "D20"], "the TVS on CLK at the DB-25, later rules"),
    ("C49 moved 35 mm", ["--move", "C49"], "U27's bypass capacitor (the gate driver)"),
    ("C18 moved 35 mm", ["--move", "C18"], "PS1's input capacitor"),
    ("U30 not fitted", ["--dnp", "U30"], "the head side's 3.3 V regulator dropped from the BOM"),
]


def gate(board, unrouted, baseline=None):
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        out = f.name
    cmd = [sys.executable, str(HERE / "placement_check.py"), str(board), str(RULES), "--json", out, "--quiet"]
    if unrouted:
        cmd.append("--unrouted")
    if baseline:
        cmd += ["--baseline", str(baseline)]
    subprocess.run(cmd, capture_output=True, text=True)
    d = json.load(open(out))
    pathlib.Path(out).unlink()
    fails = [r for r in d["results"] if r["status"] == "FAIL" and r["level"] in GATE]
    return dict(gate=d["gate"], findings=len(fails), raised=[r["id"] for r in d["results"] if r.get("level_rated")],
                new=sorted(r["id"] for r in fails))


def main():
    base = {False: OUT / "round2.json", True: OUT / "round2_unrouted.json"}
    if not base[True].exists():
        subprocess.run([sys.executable, str(HERE / "placement_check.py"), str(R2), str(RULES), "--unrouted",
                        "--json", str(base[True]), "--quiet"], check=True)
    no1 = set(gate(R2, False)["new"])
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        src = tmp / "round2.kicad_pcb"
        shutil.copy(R2, src)
        moved = tmp / "round2_no1.kicad_pcb"
        subprocess.run([sys.executable, str(HERE / "move_check.py"), "check", str(src), str(OUT / "fix_no1" / "moves.json"),
                        "--save", str(moved)], capture_output=True, check=True)
        clean = [("round 2", R2, (False, True)), ("round 2b", R2B, (False,)),
                 ("round 2 with the corrected placement for No. 1", moved, (True,))]
        for name, board, modes in clean:
            for unrouted in modes:
                rows.append(dict(case=name, kind="clean", mode="unrouted" if unrouted else "routed",
                                 without=gate(board, unrouted), with_=gate(board, unrouted, base[unrouted])))
        for name, args, what in FAULTS:
            dst = tmp / ("planted_" + name.split()[0] + ".kicad_pcb")
            subprocess.run([sys.executable, "-I", str(ROOT / "oss" / "plant_fault.py"), str(src), str(dst)] + args,
                           capture_output=True, check=True)
            for unrouted in (False, True):
                rows.append(dict(case=name, kind="planted", what=what, mode="unrouted" if unrouted else "routed",
                                 without=gate(dst, unrouted), with_=gate(dst, unrouted, base[unrouted])))
    for r in rows:
        for k in ("without", "with_"):
            r[k]["beyond_no1"] = sorted(set(r[k]["new"]) - no1)
        print(r["case"], r["mode"], "| without:", r["without"]["gate"], r["without"]["findings"],
              "| with:", r["with_"]["gate"], r["with_"]["findings"], "raised:", ",".join(r["with_"]["raised"]))
    json.dump(dict(rules=str(RULES.name), baselines={k: str(v.name) for k, v in (("routed", base[False]),
                                                                                  ("unrouted", base[True]))},
                   finding_no1=sorted(no1), rows=rows), open(OUT / "ratchet_test.json", "w"), indent=1)
    lines = ["# The gate against a baseline: planted faults on round 2", "",
             "Written by `scripts/test_ratchet.py`. Each fault is planted in a copy of round 2 by `oss/plant_fault.py` "
             "(moved parts keep no copper on a routed board, so each is also judged `--unrouted`). \"Without\": the "
             "gate as it stands. \"With\": `--baseline` round 2's own report (`out/round2.json`, or "
             "`out/round2_unrouted.json` for `--unrouted`), `--ratchet 2`. Round 2 itself fails on the 7 checks of "
             "finding No. 1 either way; the columns give what fails beyond them.", "",
             "| Case | Judged | Without the baseline: gate, beyond No. 1 | With the baseline: gate, beyond No. 1 |",
             "|---|---|---|---|"]
    for r in rows:
        def cell(x):
            extra = ", ".join(f"`{i}`" for i in x["beyond_no1"]) or "nothing"
            return f"{x['gate']}: {extra}"
        lab = r["case"] + (f": {r['what']}" if r.get("what") else "")
        lines.append(f"| {lab} | {r['mode']} | {cell(r['without'])} | {cell(r['with_'])} |")
    (OUT / "ratchet_test.md").write_text("\n".join(lines) + "\n")
    print("wrote", OUT / "ratchet_test.md")


if __name__ == "__main__":
    main()
