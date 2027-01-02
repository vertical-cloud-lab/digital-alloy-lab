#!/usr/bin/env python3
"""Fusion-zone width and depth against time at laserbeamFoam's cross-section planes (issue 558, H1), for runs that have
not finished. Same definition as 503's post_meltpool.py (cells ever liquid with metal, width across the track, depth below
the substrate's top), but reported at every plane write, so the value can be read once it stops growing (the pool's widest
part has gone by). The reference case from 503 (200 C) is read the same way, as a check.
  python lbf_xsec_series.py out.csv case_dir [case_dir ...]
"""
import csv
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from post_meltpool import vtp  # noqa: E402


def series(c):
    c = pathlib.Path(c)
    meta = json.loads((c / "case_meta.json").read_text())
    ysub = -meta["h_sub_m"]
    x0, x1 = meta["track_m"]
    v = meta["speed_m_s"]
    xs = {"xsec1": x0 + 0.2e-3, "xsec": 0.5 * (x0 + x1), "xsec2": x1 - 0.2e-3}
    pdir = c / "postProcessing" / "planes"
    ever, coords, rows = {}, {}, []
    for t, d in sorted((float(d.name), d) for d in pdir.iterdir() if d.is_dir()):
        row = dict(case=c.name, T0_K=meta["T0_K"], t_ms=t * 1e3)
        for pl in xs:
            if (d / f"{pl}.vtp").exists():
                cx, f = vtp(d / f"{pl}.vtp")
                liq = (f.get("epsilon1", np.zeros(len(cx))) > 0.5) & (f["alpha.metal"] > 0.5)
                if pl in ever and len(ever[pl]) == len(liq):
                    ever[pl] |= liq
                else:
                    ever[pl], coords[pl] = liq.copy(), cx
            if pl in ever and ever[pl].any():
                y, z = coords[pl][ever[pl], 1], coords[pl][ever[pl], 2]
                row[f"width_{pl}_um"] = float(np.ptp(z)) * 1e6
                row[f"depth_{pl}_um"] = max(0.0, float(y.max() - ysub)) * 1e6
            row[f"beam_past_{pl}_um"] = (x0 + v * t - xs[pl]) * 1e6
        rows.append(row)
    return rows


def main():
    out = sys.argv[1]
    rows = []
    for c in sys.argv[2:]:
        rows += series(c)
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("case", "T0_K", "t_ms"), k))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
