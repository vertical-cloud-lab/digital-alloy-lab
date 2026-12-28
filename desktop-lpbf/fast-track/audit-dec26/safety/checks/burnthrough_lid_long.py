"""The reflected beam on the lid, run for 300 s: 0.9 x 400 W off the bare aluminum deck, 253 mm of path (1/e2 radius 2.48 mm),
and the same at the recipe's 250 W. Absorptance from bright (0.35) to sooted (0.80). Coarser grid (dr 0.3 mm, 8 layers)."""
import json
import multiprocessing as mp
from pathlib import Path

import burnthrough as bt

JOBS = [(p, th, a) for p in (360.0, 225.0) for th in (1.52, 1.90) for a in (0.35, 0.45, 0.60, 0.80)]


def _one(job):
    p, th, a = job
    return bt.run(p, 2.48, th, a, t_max=300.0, nz=8, dr0_mm=0.3)


if __name__ == "__main__":
    with mp.Pool(4) as pool:
        res = pool.map(_one, JOBS)
    out = Path(__file__).parent / "out"
    json.dump(res, open(out / "burnthrough-lid-long.json", "w"), indent=1)
    f = lambda v: "not in 300 s" if v is None else f"{v:.3g}"
    md = ["| Power on the lid | Sheet | Absorptance | Front melts, s | Back starts to melt, s | Melted through, s | Back center at the end, K |",
          "|---:|---|---:|---:|---:|---:|---:|"]
    for r in sorted(res, key=lambda r: (-r["power_w"], r["thick_mm"], r["absorb"])):
        md.append(f"| {r['power_w']:.0f} W | {r['thick_mm']} mm | {r['absorb']} | {f(r['t_front_melt_s'])} | {f(r['t_back_solidus_s'])} | {f(r['t_through_s'])} | {r['T_back_center_end_K']:.0f} |")
    (out / "burnthrough-lid-long.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
