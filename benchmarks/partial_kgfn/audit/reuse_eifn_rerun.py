"""Audit rerun: does EIFN lose anything by printing on powders it already has?

The audit's finding on issue 464's baseline: EIFN pays 1051 for every evaluation, 301 of it for
a new composition and powder, while pKGFN prints on powders it already has; and on this problem
a powder is worth almost nothing (finding 1). The first session's counterfactual ("pKGFN at the
spend of EIFN's n evaluations at 750 each") assumes that an EIFN restricted to powders already
made would do as well *per evaluation* as the EIFN that was run. That assumption was untested.
This script tests it on the MAP arm (a SAAS seed takes about an hour, a MAP seed minutes).

``reuse`` arm: the initial design, MAP fits, incumbent, acquisition function (``NetworkQLogEI``),
seeds, recommendation rule and scores of the audited EIFN code path (``orc/lpbf.run_eifn_noisy``
through ``orc/step3.py run --nodes map``), with two changes:

* the acquisition is maximized over the eight process inputs with the composition and
  atomization inputs fixed at one of the 16 design powders: 128 raw candidates (8 Sobol process
  points for each powder), then one L-BFGS-B run from the best 4, each with its powder held
  fixed (the audited arm: 128 Sobol raw samples and 4 restarts over all 13 inputs);
* an evaluation observes the six nodes downstream of the powder (melt-pool width and depth,
  layer quality, residual stress, part density, yield strength) with their usual noise. The
  powder's CALPHAD and powder measurements are not made again: the width and depth GPs take
  the powder's D50 and apparent density as measured in the design. It is charged 750 (the
  full pass, 1051, without CALPHAD, atomization and the powder measurements).

The comparison arm is ``map_prior_rerun.py dimscaled`` (the same MAP fit, unrestricted, 1051 an
evaluation), which this audit runs anyway.

Run from the repo root (resumable: one file per seed):
    python -m benchmarks.partial_kgfn.audit.reuse_eifn_rerun 0 23 --evals 33
    python -m benchmarks.partial_kgfn.audit.reuse_eifn_rerun --summary
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
RAW = HERE / "reuse_rerun_raw"
FREE = HERE / "map_rerun_raw" / "lpbf" / "eifn" / "q1"
C_OUT = HERE.parent / "orc" / "results_followup" / "c_lpbf"
FULL, REUSE_COST, N_INIT = 1051.0, 750.0, 16
RAW_PER_POWDER, RESTARTS, N_MC, MAXITER = 8, 4, 64, 100


def run_seed(seed: int, kind: str, n_evals: int) -> dict:
    from botorch.acquisition import AcquisitionFunction
    from botorch.optim import optimize_acqf
    from botorch.utils.sampling import draw_sobol_samples

    from benchmarks.partial_kgfn import mcmc_batch as mb
    from benchmarks.partial_kgfn.audit.map_prior_rerun import fit_map_node_dimscaled
    from benchmarks.partial_kgfn.orc import lpbf as OL
    from benchmarks.partial_kgfn.orc import step3

    torch.set_default_dtype(torch.double)
    torch.set_num_threads(1)
    OL.install_lpbf(window=True)
    mb.OUT = C_OUT
    prob = mb.problem()
    f_star = json.loads((C_OUT / "optimum.json").read_text())["f"]
    fit = fit_map_node_dimscaled if kind == "dimscaled" else step3.fit_map_node
    X0 = draw_sobol_samples(bounds=prob.bounds, n=N_INIT, q=1, seed=seed).squeeze(-2)
    Y0 = prob.evaluate(X0)
    data = mb.NodeData(prob, X0, Y0)
    t0 = time.perf_counter()
    models = [fit(data.tX[k], data.tY[k], seed=100000 * seed - 100 + k) for k in range(prob.n_nodes)]
    fit0 = time.perf_counter() - t0
    grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    X, Y = X0.clone(), Y0.clone()  # complete evaluations and what was measured on each
    P = X0[:, :5]

    class FixedPowder(AcquisitionFunction):
        """The acquisition as a function of the eight process inputs, with start i on powder i."""

        def __init__(self, acq, powders):
            super().__init__(model=acq.model)
            self.acq, self.powders = acq, powders

        def forward(self, Xp):
            assert Xp.shape[:-1] == (self.powders.shape[0], 1), Xp.shape
            return self.acq(torch.cat([self.powders.unsqueeze(1), Xp], dim=-1))

    def record(b, cost, fit_s, acq_s, extra=None):
        Xr = torch.cat([grid, X])
        x_rec = OL.recommend(models, prob, Xr)
        y_true = OL.true_final(prob, X)
        e = {"batch": b, "cost": cost, "fit_seconds": fit_s, "acq_seconds": acq_s,
             "regret_best_observed": f_star - float(y_true.max()),
             "regret_recommended": f_star - float(OL.true_final(prob, x_rec.unsqueeze(0))),
             "regret_best_noisy": f_star - float(y_true[prob.objective(Y, X).argmax()])}
        if b % 8 == 0 or b == n_evals:  # the refined recommendation costs as much as a step: checkpoints only
            x_ref = OL.refine_recommendation_obj(models, prob, Xr, n_starts=3)
            e["regret_refined"] = f_star - float(OL.true_final(prob, x_ref.unsqueeze(0)))
        e.update(extra or {})
        return e

    hist = [record(0, N_INIT * FULL, fit0, 0.0)]
    for b in range(1, n_evals + 1):
        best_f = OL.incumbent(models, prob, X)
        t0 = time.perf_counter()
        net = mb.FullyBayesianNetwork(models, prob.dag, prob.active_input_indices, mode="aligned")
        acq = mb.NetworkQLogEI(net, best_f=best_f, n_mc=N_MC, seed=1000 * seed + b)
        U = draw_sobol_samples(bounds=prob.bounds[:, 5:], n=RAW_PER_POWDER, q=1, seed=1000 * seed + b).squeeze(-2)
        cand = torch.cat([P.repeat_interleave(U.shape[0], 0), U.repeat(P.shape[0], 1)], dim=1)
        with torch.no_grad():
            v = torch.cat([acq(cand[i:i + 64].unsqueeze(1)) for i in range(0, cand.shape[0], 64)])
        top = [int(i) for i in v.topk(RESTARTS).indices]
        pw = [i // U.shape[0] for i in top]
        # one L-BFGS-B run over the four starts, as in the audited search; start i keeps powder pw[i]
        xp, vals = optimize_acqf(FixedPowder(acq, P[pw]), bounds=prob.bounds[:, 5:], q=1, num_restarts=RESTARTS,
                                 raw_samples=None, batch_initial_conditions=cand[top][:, 5:].unsqueeze(1),
                                 options={"maxiter": MAXITER}, return_best_only=False)
        i_best = int(vals.argmax())
        best_j, best_v = pw[i_best], float(vals[i_best])
        best_x = torch.cat([P[best_j], xp.detach()[i_best, 0]])
        with torch.no_grad():  # the wrapped search must return the acquisition's own value at the full point
            assert abs(float(acq(best_x.reshape(1, 1, -1))) - best_v) < 1e-6
        acq_s = time.perf_counter() - t0
        assert torch.equal(best_x[:5], P[best_j])
        y_new = prob.evaluate(best_x.unsqueeze(0))[0]
        y_use = torch.cat([Y0[best_j, :4], y_new[4:]])  # the powder's own readings, not new ones
        for k in range(4, prob.n_nodes):
            data.add(k, prob.node_input(k, best_x, y_use), y_use[k])
        X, Y = torch.cat([X, best_x.unsqueeze(0)]), torch.cat([Y, y_use.unsqueeze(0)])
        t0 = time.perf_counter()
        for k in range(4, prob.n_nodes):
            models[k] = fit(data.tX[k], data.tY[k], seed=100000 * seed + 100 * b + k)
        fit_s = time.perf_counter() - t0
        hist.append(record(b, N_INIT * FULL + b * REUSE_COST, fit_s, acq_s,
                           {"X": best_x.tolist(), "powder": best_j, "best_f": best_f, "log_ei": best_v,
                            "y_final": float(y_use[9])}))
        print(f"  reuse {kind} seed {seed} eval {b}: powder {best_j}, regret {hist[-1]['regret_best_observed']:.4f} "
              f"(rec {hist[-1]['regret_recommended']:.4f}), acq {acq_s:.1f} s, fit {fit_s:.1f} s", flush=True)
    return {"seed": seed, "kind": kind, "history": hist, "f_star": f_star, "n_per_node": data.n(),
            "settings": {"raw_per_powder": RAW_PER_POWDER, "restarts": RESTARTS, "n_mc": N_MC, "maxiter": MAXITER,
                         "reuse_cost": REUSE_COST, "evals": n_evals}}


def summary(kind: str) -> None:
    from benchmarks.partial_kgfn.audit import s2_common as c

    reuse = {int(f.stem.split("seed")[1]): json.loads(f.read_text()) for f in sorted(RAW.glob(f"reuse_{kind}_seed*.json"))}
    free = {int(f.stem.split("seed")[1]): json.loads(f.read_text()) for f in sorted(FREE.glob(f"pending_map_{kind}_seed*.json"))}
    seeds = sorted(set(reuse) & set(free))
    L = ["# EIFN on powders it already has, against EIFN with a new powder every time (MAP arm)", "",
         f"Written by `audit/reuse_eifn_rerun.py`. {len(seeds)} seeds with both arms ({len(reuse)} reuse runs, "
         f"{len(free)} unrestricted). The same MAP fit ({'BoTorch 0.17.2 default priors' if kind == 'dimscaled' else 'priors before 0.12'}), "
         "design, incumbent and acquisition function.",
         "d = log10 regret, reuse minus unrestricted, paired by seed: mean [95% bootstrap interval], sign-flip p,",
         "seeds on which reuse is lower.", ""]
    if len(seeds) < 4:
        L.append("Too few seeds yet.")
    else:
        fl = lambda a: np.maximum(np.asarray(a, float), 1e-6)  # noqa: E731

        def val(runs, s, n, key):
            return next(h[key] for h in runs[s]["history"] if h["batch"] == n)

        scores = (("regret_recommended", "the model's recommendation (C's rule)"),
                  ("regret_best_noisy", "the point with the best measured objective"),
                  ("regret_best_observed", "best evaluated point, noiseless (oracle)"))
        L += ["## Per evaluation: both arms after n evaluations", "",
              "| n | score | reuse x 1e-3 (geometric mean) | unrestricted x 1e-3 | d |", "|---|---|---|---|---|"]
        for n in (4, 8, 12, 16, 20, 24):
            for key, label in scores:
                a = fl([val(reuse, s, n, key) for s in seeds])
                b = fl([val(free, s, n, key) for s in seeds])
                L.append(f"| {n} | {label} | {10 ** c.lg(a).mean() * 1e3:.2f} | {10 ** c.lg(b).mean() * 1e3:.2f} | "
                         f"{c.fmt(c.paired(c.lg(a) - c.lg(b)), True)} |")
        n_max = max(h["batch"] for h in reuse[seeds[0]]["history"])
        L += ["", "## At equal spend: reuse at 750 an evaluation against unrestricted at 1051", "",
              "| unrestricted evaluations (spend in full passes) | reuse evaluations at that spend | score | reuse x 1e-3 | "
              "unrestricted x 1e-3 | d |", "|---|---|---|---|---|---|"]
        for n in (8, 12, 16, 20, 24):
            m = min(int(n * FULL / REUSE_COST), n_max)
            for key, label in scores:
                a = fl([val(reuse, s, m, key) for s in seeds])
                b = fl([val(free, s, n, key) for s in seeds])
                L.append(f"| {n} | {m} | {label} | {10 ** c.lg(a).mean() * 1e3:.2f} | {10 ** c.lg(b).mean() * 1e3:.2f} | "
                         f"{c.fmt(c.paired(c.lg(a) - c.lg(b)), True)} |")
        # each seed's mean of d over the second half of the comparable range, as in reuse_counterfactual.py
        L += ["", "## Averaged over the second half of the run", "",
              "Each seed's mean of d over unrestricted n = 13 to 24 (reuse at the same spend, or at the same n), then over seeds.", "",
              "| score | at equal spend | at equal numbers of evaluations |", "|---|---|---|"]
        for key, label in scores:
            ds, dn = [], []
            for s in seeds:
                ds.append(np.mean([c.lg(fl([val(reuse, s, min(int(n * FULL / REUSE_COST), n_max), key)]))[0]
                                   - c.lg(fl([val(free, s, n, key)]))[0] for n in range(13, 25)]))
                dn.append(np.mean([c.lg(fl([val(reuse, s, n, key)]))[0] - c.lg(fl([val(free, s, n, key)]))[0]
                                   for n in range(13, 25)]))
            L.append(f"| {label} | {c.fmt(c.paired(np.array(ds)), True)} | {c.fmt(c.paired(np.array(dn)), True)} |")
        pw = [len({h["powder"] for h in reuse[s]["history"][1:]}) for s in seeds]
        L += ["", f"The reuse arm printed on a median of {np.median(pw):.0f} of the 16 design powders per run "
              f"(range {min(pw)} to {max(pw)}).", ""]
    out = "\n".join(L) + "\n"
    (HERE / f"reuse_eifn_{kind}_output.md").write_text(out)
    print(out)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("first", nargs="?", type=int)
    p.add_argument("last", nargs="?", type=int)
    p.add_argument("--kind", choices=["old", "dimscaled"], default="dimscaled")
    p.add_argument("--evals", type=int, default=33)
    p.add_argument("--summary", action="store_true")
    a = p.parse_args()
    if a.summary:
        summary(a.kind)
        return
    RAW.mkdir(exist_ok=True)
    for seed in range(a.first, a.last + 1):
        path = RAW / f"reuse_{a.kind}_seed{seed}.json"
        if path.exists():
            print(f"skip seed {seed} (done)")
            continue
        t0 = time.perf_counter()
        res = run_seed(seed, a.kind, a.evals)
        res["total_seconds"] = time.perf_counter() - t0
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(res))
        tmp.replace(path)
        print(f"wrote {path.name} in {res['total_seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
