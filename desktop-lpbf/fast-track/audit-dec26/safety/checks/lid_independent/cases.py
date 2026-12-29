"""Lid cases: 304 sheet, stationary Gaussian spot on the underside.  Sets of runs chosen by name."""
import json, sys, time
import numpy as np
from multiprocessing import Pool
from runner import run_case

PW = (360, 225)
AB = (0.35, 0.45, 0.60, 0.80)
TH = (1.52, 1.59, 1.90, 1.98)

def base(d, do_B=True, th=TH, **kw):
    return [dict(P=P, A=A, L_mm=L, d_mm=d, do_B=do_B, **kw) for P in PW for A in AB for L in th]

T2 = (1.52, 1.90)

SETS = {
    "base529": lambda: base(5.29, set="base529"),
    "base496": lambda: base(4.96, set="base496"),
    "eps03": lambda: base(5.29, do_B=False, th=T2, eps=0.3, set="eps03"),
    "eps08": lambda: base(5.29, do_B=False, th=T2, eps=0.8, set="eps08"),
    "h5": lambda: base(5.29, do_B=False, th=T2, h=5.0, set="h5"),
    "h20": lambda: base(5.29, do_B=False, th=T2, h=20.0, set="h20"),
    "h0eps0": lambda: base(5.29, do_B=False, th=T2, h=0.0, eps=0.0, set="h0eps0"),
    "kliq18": lambda: base(5.29, do_B=False, th=T2, matkw={"k_liq": 18.0}, set="kliq18"),
    "kliq56": lambda: base(5.29, do_B=False, th=T2, matkw={"k_liq": 56.0}, set="kliq56"),
    "kminus10": lambda: base(5.29, do_B=False, th=T2, matkw={"k_scale": 0.9}, set="kminus10"),
    "kplus10": lambda: base(5.29, do_B=False, th=T2, matkw={"k_scale": 1.1}, set="kplus10"),
    "R100": lambda: base(5.29, do_B=False, th=T2, R=0.10, set="R100"),
    "long529": lambda: base(5.29, do_B=False, t_end=3600.0, set="long529"),
    "long496": lambda: base(4.96, do_B=False, t_end=3600.0, set="long496"),
    "eps05_496": lambda: base(4.96, do_B=False, th=T2, eps=0.5, set="eps05_496"),
    "audit1like": lambda: base(4.96, do_B=False, th=T2, eps=0.5, R=0.08, set="audit1like"),
    "Bsolidus": lambda: base(5.29, do_B=True, f_remove=0.0, set="Bsolidus"),
}

if __name__ == "__main__":
    names = sys.argv[1:]
    jobs = []
    for n in names:
        jobs += SETS[n]()
    t0 = time.time()
    with Pool(4) as p:
        res = p.map(run_case, jobs, chunksize=1)
    tag = "_".join(names)
    json.dump(res, open("cases_%s.json" % tag, "w"), indent=1)
    for r in res:
        f = lambda v: ("%.2f" % v) if isinstance(v, float) else str(v)
        print(r["set"], r["P"], r["A"], r["L_mm"], r["d_mm"], "| front sol", f(r["t_front_sol"]), "liq", f(r["t_front_liq"]),
              "| back sol", f(r["t_back_sol"]), "A-through", f(r["t_through_A"]), "| B", f(r.get("t_through_B")), r.get("B_note", ""),
              "| Tf_last %.0f Tb_last %.0f at %.0f s" % (r["Tf_last"], r["Tb_last"], r["t_last"]),
              "| wall %.1f %.1f" % (r["wall_A"], r.get("wall_B", 0.0)))
    print("wall", time.time() - t0)
