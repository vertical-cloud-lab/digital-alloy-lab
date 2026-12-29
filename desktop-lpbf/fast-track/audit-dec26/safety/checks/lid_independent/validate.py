"""Validation against Braunreuther 2014, Table 11 (steel 1.0332, 1-3 mm, 1-8 kW, stationary 1070 nm beam).
For each test: the constant absorptance my model needs to reproduce the mean burn-through time.
Model A: back face reaches the liquidus on the axis.  Model B: melt removed as it forms."""
import json, sys, time
import numpy as np
from multiprocessing import Pool
from runner import run_case

TESTS = [  # thickness mm, power W, distance mm, mean time s
    (1, 1000, 380, 13.15), (1, 4500, 590, 2.94), (1, 4500, 800, 3.64),
    (2, 1000, 590, 37.19), (2, 4500, 380, 3.45), (2, 4500, 590, 3.67), (2, 8000, 590, 2.37),
    (3, 1000, 380, 71.98), (3, 4500, 590, 5.05), (3, 4500, 800, 7.02), (3, 8000, 590, 2.72), (3, 8000, 800, 3.49)]
DIAM = {380: (16.8, 18.9), 590: (26.1, 29.3), 800: (35.3, 39.7)}   # mm, the two estimates in literature.md

def fit(job):
    L, P, z, tm, d, profile, model = job
    lo, hi = 0.05, 1.0
    def tt(A):
        p = {"mat": "mild", "L_mm": L, "P": P, "A": A, "d_mm": d, "profile": profile, "R": 0.15,
             "t_end": 1.6 * tm, "do_B": model == "B"}
        r = run_case(p)
        return r["t_through_A"] if model == "A" else r["t_through_B"], r
    t_hi, r_hi = tt(hi)
    if t_hi is None or t_hi > tm:
        return {"L_mm": L, "P": P, "z": z, "t_meas": tm, "d_mm": d, "profile": profile, "model": model, "A_fit": None, "note": "A=1 gives %s" % t_hi}
    for it in range(8):
        mid = 0.5 * (lo + hi)
        t_mid, r_mid = tt(mid)
        if t_mid is None or t_mid > tm:
            lo = mid
        else:
            hi = mid
    A = 0.5 * (lo + hi)
    t_fit, r = tt(A)
    return {"L_mm": L, "P": P, "z": z, "t_meas": tm, "d_mm": d, "profile": profile, "model": model, "A_fit": A,
            "t_model": t_fit, "t_front_sol": r["t_front_sol"], "t_front_liq": r["t_front_liq"], "t_back_sol": r["t_back_sol"],
            "Tf_last": r["Tf_last"], "t_through_A": r["t_through_A"], "t_through_B": r.get("t_through_B")}

def predict(job):
    """time predicted at fixed absorptance"""
    L, P, z, tm, d, A = job
    r = run_case({"mat": "mild", "L_mm": L, "P": P, "A": A, "d_mm": d, "R": 0.15, "t_end": 300.0, "do_B": True})
    return {"L_mm": L, "P": P, "z": z, "t_meas": tm, "d_mm": d, "A": A, "t_through_A": r["t_through_A"], "t_through_B": r["t_through_B"],
            "t_front_sol": r["t_front_sol"], "Tf_last": r["Tf_last"]}

if __name__ == "__main__":
    SEL = {(1, 1000, 380), (2, 1000, 590), (3, 1000, 380), (2, 4500, 380), (3, 4500, 800), (2, 8000, 590)}
    jobs2 = []
    for (L, P, z, tm) in TESTS:
        dlo, dhi = DIAM[z]
        jobs2.append((L, P, z, tm, dlo, "gauss", "A"))
        if (L, P, z) in SEL:
            jobs2.append((L, P, z, tm, dhi, "gauss", "A"))
            jobs2.append((L, P, z, tm, dlo, "tophat", "A"))
            jobs2.append((L, P, z, tm, dlo, "gauss", "B"))
    pj = [(L, P, z, tm, DIAM[z][0], A) for (L, P, z, tm) in TESTS for A in (0.5,)]
    t0 = time.time()
    with Pool(4) as p:
        a = p.map_async(fit, jobs2, chunksize=1)
        b = p.map_async(predict, pj, chunksize=1)
        res = {"fit": a.get(), "predict": b.get()}
    json.dump(res, open("validate_out.json", "w"), indent=1)
    for r in res["fit"]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    for r in res["predict"]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print("wall", time.time() - t0)
