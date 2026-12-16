"""O2 at the pool from a finished rhoReactingBuoyantFoam case (make_case.py). Standard library only.

    python post.py <case dir>  > post.json

Reads the probes (postProcessing/pool/<time>/{O2,N2,Ar}), averages the rows from the second half of the run
(the same window as the fieldAverage), converts mass to mole fractions and reports O2 in ppm by volume at each
probe; "pool" is the mean of the substrate probes within r <= 1 mm (z = 0.1 mm). Compare with the runner model
(../../stream-gas/out/shield.json) and, for O08, with Keller et al. 2023 (6600 ppm).
"""
import glob
import json
import os
import sys

MW = dict(O2=31.9988, N2=28.0134, Ar=39.948)


def read_probe(case, field):
    rows = []
    for f in sorted(glob.glob(os.path.join(case, "postProcessing", "pool", "*", field)),
                    key=lambda p: float(p.split(os.sep)[-2])):
        for line in open(f):
            if line.startswith("#") or not line.strip():
                continue
            v = [float(x) for x in line.split()]
            rows.append(v)
    return rows


def main(case):
    info = json.load(open(os.path.join(case, "case_info.json")))
    Y = {s: read_probe(case, s) for s in MW}
    if not Y["O2"]:
        print(json.dumps(dict(id=info["id"], error="no probe data")))
        return
    t_end = Y["O2"][-1][0]
    win = lambda rows: [r for r in rows if r[0] >= 0.5 * t_end]  # noqa: E731
    mean = {s: [sum(c) / len(c) for c in zip(*[r[1:] for r in win(Y[s])])] for s in MW}
    xo2 = []
    for i in range(len(mean["O2"])):
        n = {s: mean[s][i] / MW[s] for s in MW}
        xo2.append(1e6 * n["O2"] / sum(n.values()))
    probes = [dict(xyz_mm=[c * 1e3 for c in p], O2_ppm=x) for p, x in zip(info["probes"], xo2)]
    pool = [q["O2_ppm"] for q in probes if q["xyz_mm"][2] < 0.2 and (q["xyz_mm"][0] ** 2 + q["xyz_mm"][1] ** 2) ** 0.5 <= 1.0]
    out = dict(id=info["id"], head=info["head"], ambient=info["ambient"], standoff_mm=info["standoff_m"] * 1e3,
               carrier_lpm=info["carrier_lpm_std"], shield_lpm=info["shield_lpm_std"], t_end=t_end,
               window=[0.5 * t_end, t_end], pool_O2_ppm=sum(pool) / len(pool) if pool else None, probes=probes)
    if info["head"] == "keller":
        out["keller_measured_ppm"] = 6600.0
        out["error_vs_keller"] = out["pool_O2_ppm"] / 6600.0 - 1 if out["pool_O2_ppm"] else None
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
