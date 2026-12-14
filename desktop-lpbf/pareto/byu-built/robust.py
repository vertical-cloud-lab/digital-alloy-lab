"""Which designs fit $35,000 with confidence, not just at their expected price (issue 435).

A capital budget can't be overrun, so the expected purchases are not the whole story: a design $200 under the line
fits about half the time. This runs report.mc() (each price drawn over its range with its mean on the expected
price; every price independent, or half of each price's draw shared) on every safe phase-2 design whose expected
purchases are under $36,000, and picks the highest-function design whose chance of coming in at or under $35,000
is at least 80 % in each case.

    python robust.py      # after run_byu.py: writes out/robust.csv and out/robust.json
"""
from __future__ import annotations

import csv
import json
import multiprocessing as mp
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_byu as R  # noqa: E402
import report as RP  # noqa: E402

B = R.B
OUT = HERE / "out"
CUT = 36000.0
LEVEL = 0.80


def one(d):
    o = B.evaluate(d, detail=True, schedule=False)
    m = RP.mc(o, n=20000)
    return dict(design=d, function=o["function"], purchases=o["purchases"], safety=o["safety"],
                p_ind=m["independent"]["p_under"], p_half=m["half shared"]["p_under"],
                p90_ind=m["independent"]["p90"], p90_half=m["half shared"]["p90"])


def main():
    rows = []
    with open(OUT / "phase2.csv") as f:
        for r in csv.DictReader(f):
            if r["safety"] == "True" and float(r["purchases_exp"]) <= CUT:
                d = {k: r[k] for k in R.P1}
                d["family"] = "diy"
                rows.append((d, float(r["weeks1"])))
    with mp.get_context("fork").Pool(R.WORKERS) as pool:
        res = pool.map(one, [d for d, _ in rows], chunksize=8)
    for x, (_, w) in zip(res, rows):
        x["weeks"] = w
    cols = ["laser", "cooling", "bed", "t3_route", "t3_gas", "d40_gas", "powder", "frame", "window", "recoater",
            "piston", "io", "route", "circuits"]
    with open(OUT / "robust.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols + ["function", "purchases_exp", "weeks_exp", "p_under_independent", "p_under_half_shared",
                           "p90_independent", "p90_half_shared"])
        for x in sorted(res, key=lambda x: (-x["function"], x["purchases"][1])):
            w.writerow([x["design"].get(c, "") for c in cols] + [round(x["function"], 4), round(x["purchases"][1]),
                                                                   round(x["weeks"], 1), round(x["p_ind"], 3),
                                                                   round(x["p_half"], 3), round(x["p90_ind"]),
                                                                   round(x["p90_half"])])
    out = {}
    for case, key in (("independent", "p_ind"), ("half shared", "p_half")):
        ok = [x for x in res if x["safety"] and x[key] >= LEVEL]
        if ok:
            b = max(ok, key=lambda x: (round(x["function"], 4), -x["weeks"], -x["purchases"][1]))
            out[case] = dict(design=b["design"], function=b["function"], purchases=b["purchases"], weeks=b["weeks"],
                             p_under=b[key])
            print(case, round(b["function"], 3), [round(v) for v in b["purchases"]], round(b["weeks"], 1),
                  round(b[key], 2), {c: b["design"][c] for c in cols})
    json.dump(out, open(OUT / "robust.json", "w"), indent=1)
    print(len(res), "designs")


if __name__ == "__main__":
    main()
