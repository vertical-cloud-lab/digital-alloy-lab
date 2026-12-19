#!/usr/bin/env python3
"""Rubber-duck section 2 (PR 294): fold head-tilt cells from PR 564's br_cell.py (branch claude/ablation-20261217,
desktop-lpbf/fast-track/ablation/sims/optics_melt/br_cell.py, run unchanged) the way its br_aggregate.py does: the worst
core and cladding watts over the T3 blanks (keep-out on: t3_on; off: t3_off) and the O40 bed (keep-out on: points
r >= 16 mm from the lens axis; off: all), scored with ftctl's hatch rule ("rule") and with any scan direction ("any").

The cells behind out/tilt_cells.json (Dec 19, 02:23-02:39 UTC, about 16 min each on one core):
  BR_SIM=<repo>/desktop-lpbf/analysis/optics/back-reflection/sim \
    python br_cell.py --tilt T --slide 1 --wedge 0 --surface pool --out cell_tT.json      # T = 1.0, 1.5, 2.0
  python tilt_cells.py cell_t1.0.json cell_t1.5.json cell_t2.0.json
The 1.0 deg cell gives PR 564's 1.108 W (T3) and 1.217 W (bed) exactly.
"""
import json
import pathlib
import sys

import numpy as np


def sel(c, keepout, scan):
    r = np.array(c["r_axis"])
    if scan == "t3":
        return np.array(c["t3_on"]) if keepout else np.array(c["t3_off"])
    bed = np.array(c["bed"])
    return bed & (r >= 16.0) if keepout else bed


def fold(paths):
    rows = []
    for f in paths:
        c = json.load(open(f))
        a = c["args"]
        for scan in ("t3", "bed"):
            for ko in (1, 0):
                m = sel(c, ko, scan)
                row = dict(tilt_deg=a["tilt"], wedge_deg=a["wedge"], slide=a["slide"], surface=a["surface"], scan=scan,
                           keepout=ko)
                for basis in ("rule", "any"):
                    for metric in ("core", "cladding"):
                        v = np.array(c["worst"][basis][metric])
                        i = int(np.flatnonzero(m)[np.argmax(v[m])])
                        row[f"{metric}_W_{basis}"] = round(float(v[i]), 3)
                        if metric == "core":
                            row[f"core_at_{basis}"] = c["xy"][i]
                rows.append(row)
    return rows


if __name__ == "__main__":
    rows = fold(sys.argv[1:])
    out = pathlib.Path(__file__).resolve().parent / "out" / "tilt_cells.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(f"tilt {r['tilt_deg']} {r['scan']:3s} keep-out {r['keepout']}: core {r['core_W_rule']} W (rule), "
              f"{r['core_W_any']} W (any); cladding {r['cladding_W_rule']} W")
