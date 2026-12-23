#!/usr/bin/env python3
"""Fold the 40 br_cell.py outputs into the 2^5 factorial (issue 558): head tilt 0/1 deg x cover slide present/absent x
window wedge 0/2 deg x return ring absent/present x keep-out (r >= 16 mm about the lens axis) on/off, for each plate
surface. Also the two sign-error cells (tilt -1 deg, wedge -2 deg). Writes br_factorial.csv and br_summary.json.

  python br_aggregate.py <dir with t*_s*_w*_<surface>/cell.json or *.json> --out <dir>

Worst case = the maximum over scan points of the point's worst over k (0.58, 0.86) and surface realizations. The melt
pool is scored with ftctl's hatch rule (scan at 90 deg or more from outward: the controller's default) as the main number
and with any direction as the bound. Keep-out on: the T3 blanks (front edge r = 16 mm) / O40 bed points with r >= 16;
off: the strip out to the plate's front edge (r 13-16 mm) and every O40 bed point (r >= 10 mm). Limits: core 1 W
(fiber-fuse threshold; back-reflection README section 1 Thresholds), 0.1 W as the strict line; cladding has no
published limit (data gap): reported against the design baseline only.
"""
import csv
import glob
import itertools
import json
import os
import pathlib
import sys

import numpy as np

SURF = ("polished", "blasted", "pool", "powder")
CORE_LIM, CORE_STRICT = 1.0, 0.1


def load(d):
    cells = {}
    for f in glob.glob(os.path.join(d, "**", "*.json"), recursive=True):
        if os.path.basename(f) in ("PROVENANCE.json",) or "br_" in os.path.basename(f):
            continue
        c = json.load(open(f))
        if "worst" not in c:
            continue
        a = c["args"]
        cells[(a["tilt"], a["slide"], a["wedge"], a["surface"])] = c
    return cells


def worst(c, basis, metric, m):
    v = np.array(c["worst"][basis][metric])
    return float(v[m].max()), c["xy"][int(np.flatnonzero(m)[np.argmax(v[m])])]


def sel(c, keepout, scan):
    """Mask of the points that count: scan = 't3' (plate) or 'bed' (O40 bed)."""
    r = np.array(c["r_axis"])
    if scan == "t3":
        return np.array(c["t3_on"]) if keepout else np.array(c["t3_off"])
    bed = np.array(c["bed"])
    return bed & (r >= 16.0) if keepout else bed


def main():
    d = sys.argv[1]
    out = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
    cells = load(d)
    rows = []
    geoms = [(t, s, w) for t in (0, 1) for s in (1, 0) for w in (0, 2)] + [(-1, 1, 0), (0, 1, -2)]
    for (t, s, w) in geoms:
        for ring in (0, 1):
            for ko in (1, 0):
                for scan in ("t3", "bed"):
                    for surf in SURF:
                        c = cells.get((float(t), s, float(w), surf)) or cells.get((t, s, w, surf))
                        if c is None:
                            continue
                        m = sel(c, ko, scan)
                        r = dict(tilt_deg=t, slide=s, wedge_deg=w, ring=ring, keepout=ko, scan=scan, surface=surf,
                                 min_r_mm=float(np.array(c["r_axis"])[m].min()))
                        for basis in ("rule", "any"):
                            for metric, key in (("core", "core"), ("cladding", "cladding_ring" if ring else "cladding"),
                                                ("housing", "housing_ring" if ring else "housing"),
                                                ("mirrors", "mirrors")):
                                v, at = worst(c, basis, key, m)
                                r[f"{metric}_W_{basis}"] = v
                                if metric == "core":
                                    r[f"core_at_{basis}"] = at
                        rows.append(r)
    out.mkdir(parents=True, exist_ok=True)
    flat = [{k: (json.dumps(v) if isinstance(v, list) else v) for k, v in r.items()} for r in rows]
    with open(out / "br_factorial.csv", "w", newline="") as f:
        w_ = csv.DictWriter(f, fieldnames=list(flat[0]))
        w_.writeheader()
        w_.writerows(flat)
    print(f"{len(rows)} rows from {len(cells)} cells")


if __name__ == "__main__":
    main()
