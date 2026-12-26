#!/usr/bin/env python3
"""Compare thermal.json results of several boards (the repo's sim/thermal model, run in scratch copies).

    python3 thermal_compare.py <committed thermal.json> <name>=<thermal.json> [...] <out.json>

How the scratch copies were made (nothing under sim/ is written): for each board, copy sim/thermal, sim/si,
kicad/*.py, kicad/*.json, kicad/out/placement.json, design/ and enclosure/out/enclosure.json into
<scratch>/scan-controller/, put the board there as kicad/scan-controller.kicad_pcb, then in sim/thermal run
copper_raster.py, power_model.py and board_thermal.py (about 5 minutes per board; the three ran side by side).
The first named board is the reference: its rerun is compared with the committed result.
"""
import json
import sys

committed, *named, outpath = sys.argv[1:]


def cases(d):
    """{(load, enclosure, ambient): board max in C} from a thermal.json, whatever its nesting."""
    out, margin = {}, {}

    def walk(x, path):
        if isinstance(x, dict):
            if "T_board_max_C" in x:
                out[tuple(path)] = x["T_board_max_C"]
                margin[tuple(path)] = (x.get("worst_part"), x.get("worst_margin_K"))
                return
            for k, v in x.items():
                walk(v, path + [str(k)])
    walk(d["results"], [])
    cases.margin = margin
    return out


ref = cases(json.load(open(committed)))
res, margins = {}, {}
for item in named:
    name, path = item.split("=", 1)
    res[name] = cases(json.load(open(path)))
    k = min(cases.margin, key=lambda q: cases.margin[q][1])
    margins[name] = {"case": " / ".join(k), "part": cases.margin[k][0], "margin_K": round(cases.margin[k][1], 1)}
first = next(iter(res))
out = {"cases": len(ref), "boards": {}}
out["rerun_of_first_board_against_committed_max_difference_C"] = round(max(abs(ref[k] - res[first][k]) for k in ref if k in res[first]), 3)
for name, r in res.items():
    hot = max(r, key=r.get)
    out["boards"][name] = {"hottest_case": " / ".join(hot), "hottest_board_C": round(r[hot], 1),
                           "smallest_part_margin": margins[name],
                           "largest_difference_from_" + first + "_C": round(max(abs(r[k] - res[first][k]) for k in r if k in res[first]), 3),
                           "cases": {" / ".join(k): round(v, 1) for k, v in sorted(r.items())}}
json.dump(out, open(outpath, "w"), indent=1)
print("cases:", len(ref), "| rerun of", first, "against committed: largest difference", out["rerun_of_first_board_against_committed_max_difference_C"], "C")
for name, v in out["boards"].items():
    print(f"{name}: hottest {v['hottest_board_C']} C in {v['hottest_case']}; largest difference from {first} {v['largest_difference_from_' + first + '_C']} C; "
          f"smallest part margin {v['smallest_part_margin']}")
