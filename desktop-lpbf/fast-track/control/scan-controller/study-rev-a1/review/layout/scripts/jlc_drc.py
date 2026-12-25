#!/usr/bin/env python3
"""Run KiCad's rule engine on a board with a rule file of your choosing, and count the hits per rule.

    python3 jlc_drc.py <rules.kicad_dru> name=<board.kicad_pcb> [name=<board.kicad_pcb> ...] <out.json>

Each board is copied with its .kicad_pro into a scratch folder next to a copy of the rule file, so the board's own
folder is not touched and the board's own .kicad_dru is not used. Two rule files live beside this script:

  jlc_limits.kicad_dru        JLCPCB's published limits (multilayer, 1 oz). Expect no copper or drill hits.
  jlc_limits_teeth.kicad_dru  each limit set just above the smallest value measured on round 2, so every rule must
                              fire; the 'actual' values it reports are KiCad's own measurements of those minimums.

KiCad stops listing a kind of violation at 199, so a count of 199 means "199 or more".
"""
import collections
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

rules, *pairs, outpath = sys.argv[1:]
res = {}
for pr in pairs:
    name, board = pr.split("=", 1)
    board = pathlib.Path(board)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        shutil.copy(board, tmp / "b.kicad_pcb")
        pro = board.with_suffix(".kicad_pro")
        if pro.exists():
            shutil.copy(pro, tmp / "b.kicad_pro")
        shutil.copy(rules, tmp / "b.kicad_dru")
        subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm", "-o", str(tmp / "drc.json"), str(tmp / "b.kicad_pcb")],
                       check=True, stdout=subprocess.DEVNULL)
        d = json.load(open(tmp / "drc.json"))
    by = collections.defaultdict(lambda: {"count": 0, "smallest_actual_mm": None, "example": None})
    for x in d.get("violations", []):
        desc = x.get("description", "")
        m = re.search(r"rule '([^']*)'", desc)
        key = f"{x['type']} | {m.group(1) if m else 'board setup or built-in check'}"
        row = by[key]
        row["count"] += 1
        row["severity"] = x["severity"]
        a = re.search(r"actual ([0-9.]+) mm", desc)
        if a and (row["smallest_actual_mm"] is None or float(a.group(1)) < row["smallest_actual_mm"]):
            row["smallest_actual_mm"] = float(a.group(1))
            row["example"] = [[i.get("description", ""), i.get("pos")] for i in x.get("items", [])]
    res[name] = {"violations": len(d.get("violations", [])), "unconnected": len(d.get("unconnected_items", [])),
                 "by_rule": dict(sorted(by.items()))}
    print(name, "violations", res[name]["violations"], "unconnected", res[name]["unconnected"])
    for k, v in sorted(by.items()):
        print(f"   {v['count']:4d}  {k}" + (f"  (smallest {v['smallest_actual_mm']} mm)" if v["smallest_actual_mm"] is not None else ""))
json.dump({"rules": pathlib.Path(rules).name, "kicad": subprocess.run(["kicad-cli", "version"], capture_output=True, text=True).stdout.strip(), "boards": res},
          open(outpath, "w"), indent=1)
