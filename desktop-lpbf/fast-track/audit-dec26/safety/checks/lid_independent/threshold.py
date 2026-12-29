"""Smallest constant absorptance at which model A goes through within 300 s (emissivity = absorptance, h = 10)."""
import json
from multiprocessing import Pool
from runner import run_case

def thr(job):
    P, L, d = job
    lo, hi = 0.30, 0.95
    r = run_case(dict(P=P, A=hi, L_mm=L, d_mm=d))
    if r["t_through_A"] is None:
        return {"P": P, "L_mm": L, "d_mm": d, "A_thr": None, "note": "holds even at 0.95"}
    r = run_case(dict(P=P, A=lo, L_mm=L, d_mm=d))
    if r["t_through_A"] is not None:
        return {"P": P, "L_mm": L, "d_mm": d, "A_thr": None, "note": "through even at 0.30"}
    for i in range(6):
        mid = 0.5 * (lo + hi)
        r = run_case(dict(P=P, A=mid, L_mm=L, d_mm=d))
        if r["t_through_A"] is None:
            lo = mid
        else:
            hi = mid
    return {"P": P, "L_mm": L, "d_mm": d, "A_thr": 0.5 * (lo + hi), "lo": lo, "hi": hi}

if __name__ == "__main__":
    jobs = [(P, L, 5.29) for P in (360, 225) for L in (1.52, 1.59, 1.90, 1.98)]
    with Pool(2) as p:
        res = p.map(thr, jobs, chunksize=1)
    json.dump(res, open("threshold.json", "w"), indent=1)
    for r in res:
        print(r)
