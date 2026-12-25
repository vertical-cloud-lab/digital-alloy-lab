"""Audit check: do the regrets, and pKGFN's lead, depend on the recommendation rule?

At the full budget most recommendations of both arms violate the true process window, and that
violation is most of the regret (``decompose_regret.py``). Both arms recommend the maximizer of
the PLUG-IN objective: posterior means pushed through the network, then the window applied to
the mean width and depth. That maximizer sits on the predicted window edge, where an error of
either sign in the edge's position is punished 6.5 times harder on the violating side.

pKGFN's own knowledge gradient does not use that value. Its inner value is the window objective
in expectation over the melt-pool posterior (``pkgfn_lpbf.expected_objective``), which backs off
from an uncertain edge. This script applies both rules to the same final-state models:

1. rebuild each run's data at the full budget (EIFN: the design and the 24 evaluated points,
   whose noisy outputs are a fixed function of the inputs; pKGFN: its stored records);
2. refit the ten SAAS node GPs with the runs' NUTS settings (the runs' own final models are not
   stored, so this is a fresh fit and the plug-in regret is a replicate of the recorded one);
3. recommend by the plug-in rule as the runs do (``refine_recommendation_obj``), and by the
   expected-objective rule: the same search (the 1024-point grid and the complete points, then
   L-BFGS-B from the best 3) on the configuration-averaged ``expected_objective``.

Run from the repo root (one process per arm; a seed takes a few minutes):
    python -m benchmarks.partial_kgfn.audit.rec_rule_check pkgfn_a 0 23
    python -m benchmarks.partial_kgfn.audit.rec_rule_check eifn_sab 0 23
    python -m benchmarks.partial_kgfn.audit.rec_rule_check --summary
Appends to ``rec_rule_check.jsonl``; ``--summary`` writes ``rec_rule_check_output.md``.
"""

from __future__ import annotations

import argparse
import gzip
import json
import time
from pathlib import Path

import numpy as np
import torch
from scipy.optimize import minimize

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_normal_samples, draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn import mcmc_batch as mb  # noqa: E402
from benchmarks.partial_kgfn import pkgfn_lpbf as PL  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import violation  # noqa: E402
from benchmarks.partial_kgfn.orc import lpbf as OL  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "orc" / "results_pkgfn"
C_OUT = HERE.parent / "orc" / "results_followup" / "c_lpbf"
OUT = HERE / "rec_rule_check.jsonl"
FULL, N_INIT, BUDGET = 1051.0, 16, 24
WARMUP, SAMPLES, THINNING = 128, 64, 8  # the runs' NUTS settings


def load(arm: str, seed: int) -> dict:
    if arm == "pkgfn_a":
        p = RES / f"resume/pk_lpbf/pkgfn/q1/pending_long4_seed{seed}.json.gz"
        if not p.exists():
            p = RES / f"pk_lpbf/pkgfn/q1/pending_long_seed{seed}.json.gz"
    else:
        p = RES / f"pk_lpbf/eifn/q1/pending_sab_s025_seed{seed}.json"
    return json.load(gzip.open(p) if p.suffix == ".gz" else open(p))


def final_state(arm: str, run: dict, seed: int, prob):
    """(per-node training data, complete inputs, the run's history record) at the full budget."""
    h = [e for e in run["history"] if e["cost"] <= (N_INIT + BUDGET) * FULL + 1e-6][-1]
    X0 = draw_sobol_samples(bounds=prob.bounds, n=N_INIT, q=1, seed=seed).squeeze(-2)
    Y0 = prob.evaluate(X0)
    if arm != "pkgfn_a":
        Xb = torch.tensor([x for e in run["history"] if "X" in e and e["batch"] <= h["batch"] for x in e["X"]])
        yb = torch.tensor([y for e in run["history"] if "X" in e and e["batch"] <= h["batch"] for y in e["y_final"]])
        X = torch.cat([X0, Xb])
        Y = prob.evaluate(X)
        assert float((Y[N_INIT:, 9] - yb).abs().max()) < 1e-12, "regenerated observations differ from the run's"
        return mb.NodeData(prob, X, Y), X, h
    data = mb.NodeData(prob, X0, Y0)
    lin = PL.Lineages.from_design(prob, X0, Y0)
    recs = run["records"]
    n0 = len(lin)
    for i in range(n0):  # the stored design records are the ones rebuilt here
        assert recs[i]["batch"] == 0 and abs(recs[i]["obs"][str(PL.GROUP_NODES[lin.g[i]][0])]
                                               - lin.obs[i][PL.GROUP_NODES[lin.g[i]][0]]) < 1e-12
    for r in recs[n0:]:
        if r["batch"] > h["batch"]:
            break
        g = PL.GROUPS.index(r["group"])
        prefix = torch.tensor(r["inputs"])
        own = prefix[(PL.END[g - 1] if g else 0):PL.END[g]]
        obs = {int(k): v for k, v in r["obs"].items()}
        for k in PL.GROUP_NODES[g]:
            data.add(k, lin.node_input(k, r["parent"], own), torch.tensor(obs[k]))
        lin.add(g, r["parent"], prefix, obs, {int(k): v for k, v in r["true"].items()}, batch=r["batch"])
    return data, lin.complete_inputs(), h


def expected_obj(models, prob, X: torch.Tensor, xi: torch.Tensor) -> torch.Tensor:
    """pKGFN's inner value at the points ``X`` (``G x 13``): the mean over configurations of the
    window objective with the violation in expectation over the width and depth posterior."""
    m, v = PL.propagate_mean_var(models, prob, X, batch_ndim=1)
    return PL.expected_objective(prob, m, v, X, xi).mean(dim=-2)


def recommend_expected(models, prob, X_rec: torch.Tensor, xi: torch.Tensor, n_starts: int = 3, maxiter: int = 50):
    with torch.no_grad():
        val = torch.cat([expected_obj(models, prob, X_rec[i:i + 256], xi) for i in range(0, X_rec.shape[0], 256)])
    best_x, best_v = X_rec[val.argmax()].clone(), float(val.max())

    def f(x):
        xt = torch.tensor(x).reshape(1, -1).requires_grad_(True)
        v = expected_obj(models, prob, xt, xi)[0]
        (g,) = torch.autograd.grad(v, xt)
        return -float(v), -g[0].numpy()

    for i in val.topk(n_starts).indices:
        r = minimize(f, X_rec[i].numpy(), jac=True, bounds=[(0.0, 1.0)] * prob.dim, method="L-BFGS-B",
                     options={"maxiter": maxiter})
        if -r.fun > best_v:
            best_x, best_v = torch.tensor(r.x), -float(r.fun)
    return best_x


def score(prob, f_star: float, x: torch.Tensor) -> dict:
    xt = x.unsqueeze(0)
    with torch.no_grad():
        Y = prob.evaluate_true(xt)
        v = float(violation(Y[:, 4], Y[:, 5], xt[:, 8]))
        return {"regret": f_star - float(prob.objective_true(xt)[0]), "violation": v, "yield_shortfall": f_star - float(Y[0, 9])}


def run(arm: str, first: int, last: int) -> None:
    OL.install_lpbf(window=True)
    mb.OUT = C_OUT
    prob = mb.problem()
    f_star = json.loads((C_OUT / "optimum.json").read_text())["f"]
    grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    xi = draw_sobol_normal_samples(d=2, n=64, dtype=torch.double, seed=20261225)
    done = {(r["arm"], r["seed"]) for r in map(json.loads, OUT.read_text().splitlines())} if OUT.exists() else set()
    for seed in range(first, last + 1):
        if (arm, seed) in done:
            continue
        t0 = time.perf_counter()
        data, Xc, h = final_state(arm, load(arm, seed), seed, prob)
        models = [mb.fit_saas_node(data.tX[k], data.tY[k], warmup_steps=WARMUP, num_samples=SAMPLES,
                                   thinning=THINNING, seed=424_200_000 + 100 * seed + k) for k in range(prob.n_nodes)]
        fit_s = time.perf_counter() - t0
        X_rec = torch.cat([grid, Xc])
        x_plug = OL.refine_recommendation_obj(models, prob, X_rec, n_starts=3)
        x_exp = recommend_expected(models, prob, torch.cat([X_rec, x_plug.unsqueeze(0)]), xi)
        with torch.no_grad():
            x_rule = X_rec[OL._plugin_objective(models, prob, X_rec).argmax()]
            x_rule_exp = X_rec[torch.cat([expected_obj(models, prob, X_rec[i:i + 256], xi)
                                          for i in range(0, X_rec.shape[0], 256)]).argmax()]
        row = {"arm": arm, "seed": seed, "n_per_node": data.n(), "n_complete": int(Xc.shape[0]),
               "recorded_regret_refined": h["regret_refined"], "recorded_regret_rule": h["regret_recommended"],
               "plugin_refined": score(prob, f_star, x_plug), "expected_refined": score(prob, f_star, x_exp),
               "plugin_rule": score(prob, f_star, x_rule), "expected_rule": score(prob, f_star, x_rule_exp),
               "fit_seconds": fit_s, "seconds": time.perf_counter() - t0}
        with OUT.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(f"{arm} seed {seed}: plug-in refined {row['plugin_refined']['regret']:.2e} (recorded "
              f"{h['regret_refined']:.2e}), expected-objective refined {row['expected_refined']['regret']:.2e}; "
              f"violation {row['plugin_refined']['violation']:.1e} -> {row['expected_refined']['violation']:.1e}; "
              f"{row['seconds']:.0f} s", flush=True)


def summary() -> None:
    rows = [json.loads(line) for line in OUT.read_text().splitlines()]
    rng = np.random.default_rng(20261225)
    lg = lambda a: np.log10(np.maximum(np.asarray(a, float), 1e-6))  # noqa: E731

    def paired(d):
        bs = np.array([d[rng.integers(0, d.size, d.size)].mean() for _ in range(20000)])
        flips = rng.choice([-1.0, 1.0], size=(200000, d.size))
        p = ((np.abs((flips * d).mean(1)) >= abs(d.mean()) - 1e-15).sum() + 1) / 200001
        return f"{d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}], p {p:.3f}, {int((d < 0).sum())} of {d.size}"

    by = {a: {r["seed"]: r for r in rows if r["arm"] == a} for a in ("pkgfn_a", "eifn_sab")}
    names = {"pkgfn_a": "pKGFN (a)", "eifn_sab": "EIFN, sample_around_best"}
    rules = (("plugin_refined", "plug-in, refined (as published)"), ("expected_refined", "expected objective, refined"),
             ("plugin_rule", "plug-in, C's rule"), ("expected_rule", "expected objective, C's rule"))
    L = ["# The recommendation rule at the full budget: plug-in against expected objective", "",
         "Written by `audit/rec_rule_check.py`. Models refit here on each run's final data (the runs' own final",
         "models are not stored). d = log10 regret differences, paired by seed; mean [95% bootstrap interval],",
         "sign-flip p, seeds on which the first is lower.", "",
         "| arm | seeds | rule | geometric-mean regret x 1e-3 | mean regret x 1e-3 = violation + yield shortfall | recommendations that violate the window |",
         "|---|---|---|---|---|---|"]
    for a, name in names.items():
        R = list(by[a].values())
        if not R:
            continue
        rec = [r["recorded_regret_refined"] for r in R]
        L.append(f"| {name} | {len(R)} | recorded in the run (refined) | {10 ** lg(rec).mean() * 1e3:.2f} | {np.mean(rec) * 1e3:.2f} | |")
        for key, label in rules:
            reg = np.array([r[key]["regret"] for r in R])
            vi = np.array([r[key]["violation"] for r in R])
            ys = np.array([r[key]["yield_shortfall"] for r in R])
            L.append(f"| {name} | {len(R)} | {label} | {10 ** lg(reg).mean() * 1e3:.2f} | {reg.mean() * 1e3:.2f} = "
                     f"{vi.mean() * 1e3:.2f} + {ys.mean() * 1e3:.2f} | {int((vi > 0).sum())} of {len(R)} |")
    L += ["", "Within an arm, the same models, expected objective minus plug-in (refined):", ""]
    for a, name in names.items():
        R = list(by[a].values())
        if len(R) >= 3:
            L.append(f"- {name}: {paired(lg([r['expected_refined']['regret'] for r in R]) - lg([r['plugin_refined']['regret'] for r in R]))}")
    both = sorted(set(by["pkgfn_a"]) & set(by["eifn_sab"]))
    if len(both) >= 3:  # the two arms share each seed's starting data, so the seed is the unit: average the arms per seed
        m = sum(lg([by[a][s]["expected_refined"]["regret"] for s in both]) - lg([by[a][s]["plugin_refined"]["regret"] for s in both])
                for a in ("pkgfn_a", "eifn_sab")) / 2
        L.append(f"- the two arms averaged per seed ({len(both)} seeds both have): {paired(m)}")
        L += ["", f"pKGFN (a) minus EIFN on the {len(both)} seeds both have:", ""]
        for key, label in rules:
            d = lg([by["pkgfn_a"][s][key]["regret"] for s in both]) - lg([by["eifn_sab"][s][key]["regret"] for s in both])
            L.append(f"- {label}: {paired(d)}")
        d = lg([by["pkgfn_a"][s]["recorded_regret_refined"] for s in both]) - lg([by["eifn_sab"][s]["recorded_regret_refined"] for s in both])
        L.append(f"- recorded in the runs (refined), same seeds: {paired(d)}")
    (HERE / "rec_rule_check_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("arm", nargs="?", choices=["pkgfn_a", "eifn_sab"])
    ap.add_argument("first", nargs="?", type=int, default=0)
    ap.add_argument("last", nargs="?", type=int, default=23)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    summary() if a.summary else run(a.arm, a.first, a.last)
