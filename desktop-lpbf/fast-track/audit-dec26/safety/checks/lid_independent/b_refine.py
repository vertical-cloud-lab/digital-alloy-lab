import json
from multiprocessing import Pool
from runner import run_case
jobs = []
for (P, A, L) in [(360, 0.60, 1.52), (360, 0.45, 1.90)]:
    for (nz, npw, g) in [(6, 8, 1.1664), (12, 16, 1.08), (24, 32, 1.0392)]:
        jobs.append(dict(P=P, A=A, L_mm=L, d_mm=5.29, do_B=True, nz=nz, n_per_w=npw, growth=g, t_end=120.0, set="brefine"))
if __name__ == "__main__":
    with Pool(3) as p:
        res = p.map(run_case, jobs, chunksize=1)
    json.dump(res, open("b_refine.json", "w"), indent=1)
    for r in res:
        print(r["P"], r["A"], r["L_mm"], r["nz"], r["n_per_w"], "A through", r["t_through_A"], "B through", r["t_through_B"], "walls", round(r["wall_A"], 1), round(r.get("wall_B", 0), 1))
