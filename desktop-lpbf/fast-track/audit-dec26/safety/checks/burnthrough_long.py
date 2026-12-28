"""The marginal cases of burnthrough.py, run for 300 s of beam time instead of 30 s.

The thin-plate steady state (plate_steady.py) says 14 gauge would end with a hole even at the cold absorptance, where
the 30 s run says "not yet". A thin plate takes on the order of a minute to settle, so this runs the direct 400 W beam
on the floor (1/e2 radius 0.52 mm) long enough to see which it is. Coarser grid than the main table (dr 0.15 mm, 8 layers).
"""
import json
import multiprocessing as mp
from pathlib import Path

import burnthrough as bt

JOBS = [(1.52, 0.35), (1.90, 0.30), (1.90, 0.35), (1.90, 0.45), (3.0, 0.35), (3.0, 0.60), (3.0, 0.45), (1.90, 0.25)]


def _one(job):
    th, a = job
    r = bt.run(400.0, 0.52, th, a, t_max=300.0, nz=8, dr0_mm=0.15)
    return r


if __name__ == "__main__":
    with mp.Pool(4) as pool:
        res = pool.map(_one, JOBS)
    out = Path(__file__).parent / "out"
    json.dump(res, open(out / "burnthrough-long.json", "w"), indent=1)
    f = lambda v: "not in 300 s" if v is None else f"{v:.3g}"
    md = ["| Sheet | Absorptance | Front melts, s | Back starts to melt, s | Melted through, s | Back center at the end, K |", "|---|---:|---:|---:|---:|---:|"]
    for r in sorted(res, key=lambda r: (r["thick_mm"], r["absorb"])):
        md.append(f"| {r['thick_mm']} mm | {r['absorb']} | {f(r['t_front_melt_s'])} | {f(r['t_back_solidus_s'])} | {f(r['t_through_s'])} | {r['T_back_center_end_K']:.0f} |")
    (out / "burnthrough-long.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
