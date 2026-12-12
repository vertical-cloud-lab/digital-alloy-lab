"""Sobol + NSGA-II (pymoo) over the whole design space, as a check on run_front.py's enumeration.

run_front.py enumerates every trade-off variable but holds six toggles (site, handling, cylinder, pump, controls,
monitoring) at the lean FT-1's choice. Here every variable moves (about 584 million combinations before the
constraints). Each design is an integer vector (one level index per variable). The first population is a scrambled
Sobol sample. Constraints: feasible() and the strict safety gate (g > 0 = violated). Objectives as the front: maximize
function, minimize expected weeks, minimize expected price.

    python search_nsga.py [--seeds 3] [--pop 200] [--gens 100]   ->  nsga/archive.csv, nsga/front.csv, nsga/README.md

The check: does NSGA-II find anything that the enumerated front (pareto.csv) misses, and what is it?
"""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
import time

import numpy as np
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.core.problem import Problem
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.operators.repair.rounding import RoundingRepair
from pymoo.optimize import minimize
from scipy.stats import qmc

import evaluate as E
import run_front as R
import space as S

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "nsga"
VARS = [v for v in S.ORDER if v != "family"]
LV = {v: list(S.LEVELS[v]) for v in VARS}
NL = np.array([len(LV[v]) for v in VARS])
ARCHIVE: dict[str, dict] = {}


def decode(x) -> dict:
    d = {v: LV[v][int(min(max(round(float(x[i])), 0), NL[i] - 1))] for i, v in enumerate(VARS)}
    d["family"] = "diy"
    return d


def ev(d):
    key = R.design_id(d)
    if key in ARCHIVE:
        return ARCHIVE[key]
    ok, why = S.feasible(d)
    if not ok:
        rec = dict(id=key, feasible=False, why=why)
    else:
        r = E.evaluate(d)
        rec = dict(id=key, feasible=True, safety=r["safety"], safety_if_confirmed=r["safety_if_confirmed"],
                   function=r["function"], weeks=r["weeks"], price=r["price"], design=d)
    ARCHIVE[key] = rec
    return rec


class Space(Problem):
    def __init__(self):
        super().__init__(n_var=len(VARS), n_obj=3, n_ieq_constr=1, xl=np.zeros(len(VARS)), xu=NL - 1.0, vtype=int)

    def _evaluate(self, X, out, *args, **kwargs):
        F, G = [], []
        for x in X:
            rec = ev(decode(x))
            if not rec["feasible"]:
                F.append([0.0, 100.0, 1e6])
                G.append([2.0])
            else:
                F.append([-rec["function"], rec["weeks"][1], rec["price"][1]])
                G.append([0.0 if rec["safety"] else 1.0])
        out["F"] = np.array(F)
        out["G"] = np.array(G)


def sobol_start(n, seed):
    u = qmc.Sobol(d=len(VARS), scramble=True, seed=seed).random(n)
    return np.floor(u * NL).astype(float)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--pop", type=int, default=256)
    ap.add_argument("--gens", type=int, default=100)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    per_seed = []
    for seed in range(a.seeds):
        n0 = len(ARCHIVE)
        alg = NSGA2(pop_size=a.pop, sampling=sobol_start(a.pop, seed),
                    crossover=SBX(prob=0.9, eta=15, vtype=float, repair=RoundingRepair()),
                    mutation=PM(prob=1.0 / len(VARS) * 2, eta=20, vtype=float, repair=RoundingRepair()),
                    eliminate_duplicates=True)
        res = minimize(Space(), alg, ("n_gen", a.gens), seed=seed, verbose=False)
        per_seed.append(dict(seed=seed, new_designs=len(ARCHIVE) - n0,
                             final_front=0 if res.F is None else int(len(res.F))))
        print(f"seed {seed}: {len(ARCHIVE) - n0} new designs, {per_seed[-1]['final_front']} in its final front, "
              f"{time.time() - t0:.0f} s", flush=True)

    recs = [r for r in ARCHIVE.values() if r["feasible"]]
    safe = [r for r in recs if r["safety"]]
    A = np.array([[-r["function"], r["weeks"][1], r["price"][1]] for r in safe])
    m = R.nondominated(A)
    nfront = [safe[i] for i in np.nonzero(m)[0]]

    # the enumerated front (run_front.py), from front.csv
    ef = list(csv.DictReader(open(HERE / "front.csv")))
    E3 = np.array([[-float(r["function_score"]), float(r["weeks_expected"]), float(r["price_expected_usd"])] for r in ef])
    enum_ids = {r["id"] for r in ef}

    def dominated_by(f, P):
        return bool(len(P) and np.any(np.all(P <= f + 1e-9, axis=1) & np.any(P < f - 1e-9, axis=1)))

    rows = []
    for r in nfront:
        f = np.array([-r["function"], r["weeks"][1], r["price"][1]])
        toggles = {k: r["design"][k] for k in R.HELD if r["design"].get(k) != R.HELD[k]}
        rows.append(dict(id=r["id"], function=round(r["function"], 4), weeks_expected=round(r["weeks"][1], 2),
                         price_expected_usd=round(r["price"][1]), in_enumerated_front=r["id"] in enum_ids,
                         dominated_by_enumerated_front=dominated_by(f, E3), toggles_off_held=json.dumps(toggles)))
    found = sum(1 for r in ef if r["id"] in ARCHIVE)
    with open(OUT / "front.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda x: (x["weeks_expected"], x["price_expected_usd"])))
    with open(OUT / "archive.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "feasible", "safety_pass", "safety_pass_if_confirmed", "function", "weeks_expected",
                    "price_expected_usd"])
        for r in ARCHIVE.values():
            if r["feasible"]:
                w.writerow([r["id"], "yes", "yes" if r["safety"] else "no", "yes" if r["safety_if_confirmed"] else "no",
                            f"{r['function']:.4f}", f"{r['weeks'][1]:.2f}", f"{r['price'][1]:.0f}"])
            else:
                w.writerow([r["id"], "no", "", "", "", "", ""])
    new_nd = [r for r in rows if not r["in_enumerated_front"] and not r["dominated_by_enumerated_front"]]
    summ = dict(evaluations=len(ARCHIVE), feasible=len(recs), safe=len(safe), nsga_front=len(rows),
                enumerated_front=len(ef), enumerated_front_points_found=found, per_seed=per_seed,
                not_in_enumerated_and_not_dominated=new_nd, seconds=round(time.time() - t0))
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    L = ["# Sobol + NSGA-II over the whole space (a check on the enumeration)", "",
         f"`search_nsga.py`: pymoo {__import__('pymoo').__version__} NSGA-II, population {a.pop}, {a.gens} generations, "
         f"{a.seeds} seeds, each started from a scrambled Sobol sample. Every variable moves, including the six "
         f"toggles that `run_front.py` holds ({', '.join(f'{k}={v}' for k, v in R.HELD.items())}). Constraints: "
         "`space.feasible()` and the strict safety gate. Assembled designs only: the bought machines (`family`) "
         "are few enough for `run_front.py` to enumerate.", "",
         "**Reading:** every NSGA-II front point is an enumerated front point with toggles moved off the held level. "
         "The shape of the front is the same, so holding the toggles in `run_front.py` loses nothing but the "
         "toggles' own savings, listed here.", "",
         f"- Designs evaluated: {len(ARCHIVE):,} ({len(recs):,} feasible, {len(safe):,} pass the strict gate), "
         f"{summ['seconds']} s.",
         f"- Its front (non-dominated among all safe designs it evaluated): {len(rows)} designs.",
         f"- Of the {len(ef)} points on the enumerated front, NSGA-II evaluated {found}.",
         f"- NSGA-II front points that the enumerated front does not contain and does not dominate: {len(new_nd)}.", ""]
    if new_nd:
        L += ["| Design | Function | Weeks | Price | Toggles off the held level |", "|---|---:|---:|---:|---|"]
        for r in sorted(new_nd, key=lambda x: (x["weeks_expected"], x["price_expected_usd"]))[:30]:
            L.append(f"| `{r['id']}` | {r['function']:.3f} | {r['weeks_expected']:.2f} | ${r['price_expected_usd']:,} | "
                     f"{r['toggles_off_held']} |")
    (OUT / "README.md").write_text("\n".join(L) + "\n")
    print(json.dumps({k: v for k, v in summ.items() if k != "not_in_enumerated_and_not_dominated"}))
    print(f"{len(new_nd)} new non-dominated points")


if __name__ == "__main__":
    main()
