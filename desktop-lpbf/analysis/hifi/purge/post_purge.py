"""Purge time series from the issue 503 purge runs: box-average and exhaust O2 (ppm by volume) against time, the time
to 10,000 / 1000 / 500 / 100 ppm, and, while a run is still going, an exponential fit to its tail.

Reads each case's postProcessing/boxAvg/0/volFieldValue.dat and exhaust/0/surfaceFieldValue.dat (mass fractions of
O2, N2 and Ar) and converts them to O2 mole fraction. The box average uses the volume-averaged mass fractions (exact
for the mole fraction only at uniform composition; at ppm levels in argon the error is under 1 %).

    python post_purge.py RUNDIR/cases/purge --out out/      # purge_summary.csv, purge_timeseries.csv, purge.png
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib

M = dict(O2=31.9988, N2=28.0134, Ar=39.948)
THRESH = (10000.0, 1000.0, 500.0, 100.0)


def load(p):
    rows = []
    if not p.exists():
        return rows
    hdr = None
    for ln in p.read_text().splitlines():
        if ln.startswith("#"):
            f = ln[1:].split()
            if f and f[0] == "Time":
                hdr = f
            continue
        f = ln.split()
        if not f or hdr is None:
            continue
        try:
            v = [float(x) for x in f]
        except ValueError:
            continue
        d = dict(zip(hdr, v))
        y = {s: next((d[k] for k in d if s in k and ("(" in k or k == s or k.endswith(s))), None) for s in M}
        if None in y.values():
            continue
        n = {s: y[s] / M[s] for s in M}
        rows.append((d["Time"], 1e6 * n["O2"] / sum(n.values())))
    return rows


def crossing(rows, c):
    for (t0, c0), (t1, c1) in zip(rows[:-1], rows[1:]):
        if c0 > c >= c1:
            return t0 + (t1 - t0) * (math.log(c0) - math.log(c)) / (math.log(c0) - math.log(c1)) if c1 > 0 else t1
    return None


def tail_fit(rows, c_hi=20000.0):
    """ln C = a - k t over the part of the run below c_hi ppm (at least 10 s of it); returns k (1/s), a, span."""
    pts = [(t, math.log(c)) for t, c in rows if 0 < c < c_hi]
    if len(pts) < 20 or pts[-1][0] - pts[0][0] < 10:
        return None
    n = len(pts); st = sum(t for t, _ in pts) / n; sl = sum(l for _, l in pts) / n
    k = -sum((t - st) * (l - sl) for t, l in pts) / sum((t - st) ** 2 for t, _ in pts)
    return dict(k=k, a=sl + k * st, t0=pts[0][0], t1=pts[-1][0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    summ, ts = [], ["case,series,t_s,O2_ppm"]
    for c in sorted(pathlib.Path(a.cases).iterdir()):
        pp = c / "postProcessing"
        if not pp.exists():
            continue
        meta = json.loads((c / "case_meta.json").read_text())
        box = load(pp / "boxAvg/0/volFieldValue.dat")
        exh = load(pp / "exhaust/0/surfaceFieldValue.dat")
        if not box:
            continue
        for name, rows in (("box", box), ("exhaust", exh)):
            step = max(1, len(rows) // 400)
            ts += [f"{c.name},{name},{t:.4f},{v:.2f}" for t, v in rows[::step]]
        r = dict(case=c.name, mesh=meta["hifi"]["res"], vent=meta["hifi"]["vent"], lpm=meta["hifi"]["lpm"],
                 max_co=meta["hifi"]["max_co"], t_sim_s=box[-1][0], box_ppm_now=box[-1][1],
                 exhaust_ppm_now=exh[-1][1] if exh else None)
        for th in THRESH:
            r[f"box_t_{int(th)}_s"] = crossing(box, th)
            r[f"exh_t_{int(th)}_s"] = crossing(exh, th) if exh else None
        f = tail_fit(box)
        if f:
            r.update(tail_k_per_s=f["k"], tail_fit_from_s=f["t0"], tail_fit_to_s=f["t1"])
            for th in THRESH:
                if r[f"box_t_{int(th)}_s"] is None:
                    r[f"box_t_{int(th)}_s_extrap"] = (f["a"] - math.log(th)) / f["k"] if f["k"] > 0 else None
        summ.append(r)
    keys = list(dict.fromkeys(k for r in summ for k in r))
    fmt = lambda v: "" if v is None else (f"{v:.4g}" if isinstance(v, float) else str(v))
    (out / "purge_summary.csv").write_text(",".join(keys) + "\n" + "\n".join(",".join(fmt(r.get(k)) for k in keys) for r in summ) + "\n")
    (out / "purge_timeseries.csv").write_text("\n".join(ts) + "\n")
    for r in summ:
        print(" ".join(f"{k}={fmt(v)}" for k, v in r.items()))


if __name__ == "__main__":
    main()
