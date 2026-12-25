"""Audit illustration (issue 464): the FIRST step of the MAP arm with other priors.

Not a rerun of the benchmark: one acquisition per seed, from the shared 16-point design that
every arm of orc/results_followup/c_lpbf/eifn/q1 starts from, with the published settings
(64 network samples, 4 restarts, 128 raw samples, maxiter 100, acquisition seed 1000 * seed + 1).
Two thirds of the published gap between the MAP arm and the fully Bayesian arm is already there
after this one step, so it is where the MAP arm's prior can be tested cheaply. Node models:

- ``old``: ``orc/step3.fit_map_node`` (BoTorch's priors before 0.12), the published MAP arm.
  Its chosen point must equal the one in the result file (this checks the replay);
- ``old_direct`` (with ``--validate``): the same fit kept as a ``SingleTaskGP`` and used
  directly as a node model, to show that a plain ``SingleTaskGP`` goes through
  ``mcmc_batch.eifn_batch`` and ``lpbf.incumbent`` exactly as the packed one-draw model does;
- ``default``: BoTorch 0.17.2's ``SingleTaskGP`` (RBF, dimension-scaled lognormal lengthscale
  prior, LogNormal(-4, 1) noise prior), fitted with ``fit_gpytorch_mll``;
- ``map_saas``: ``botorch.fit.get_fitted_map_saas_model`` (the SAAS prior, MAP instead of NUTS).

For each: the incumbent, the chosen point's true objective, and the regret of the best evaluated
point after the step (as ``regret_best_observed`` in the result files). The file's values for
the published arms ((a) ``pending``, (d) ``pending_point``, MAP ``pending_map``) are copied next
to them. Rows are appended to ``eifn_review_step1_priors.jsonl`` (seeds already there are
skipped); ``summary`` prints the table.

``--no-old`` skips the replay of the published arm (its values are in the result file).

Run from the repo root (about 2 minutes for 3 seeds with ``--no-old`` on a busy runner):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_step1_priors 0 --validate
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_step1_priors 1 2 3 --no-old
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_step1_priors summary
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import torch
from botorch.fit import fit_gpytorch_mll, get_fitted_map_saas_model
from botorch.models import SingleTaskGP
from botorch.models.transforms.input import Normalize
from botorch.models.transforms.outcome import Standardize
from gpytorch.mlls import ExactMarginalLogLikelihood

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, run_args, setup_lpbf
from benchmarks.partial_kgfn.audit.eifn_review_map import build
from benchmarks.partial_kgfn.orc import lpbf
from benchmarks.partial_kgfn.orc.step3 import fit_map_node

OUT = Path(__file__).resolve().parent / "eifn_review_step1_priors.jsonl"
FILES = {"a": "pending", "d": "pending_point", "map": "pending_map"}


def fit(kind: str, tx, ty, seed: int):
    d = tx.shape[-1]
    tf = {"input_transform": Normalize(d=d), "outcome_transform": Standardize(m=1)}
    torch.manual_seed(seed)
    if kind == "old":
        return fit_map_node(tx, ty, seed=seed)
    if kind == "old_direct":
        gp = build(tx, ty)
    elif kind == "map_saas":
        return get_fitted_map_saas_model(tx, ty, **tf).eval()
    else:
        gp = SingleTaskGP(tx, ty, **tf)
    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    return gp.eval()


def run(seeds: list[int], kinds: list[str]) -> None:
    prob = setup_lpbf()
    args = run_args()
    f_star = mb.optimum(prob)["f"]
    done = {json.loads(line)["seed"] for line in OUT.read_text().splitlines()} if OUT.exists() else set()
    for seed in seeds:
        if seed in done:
            print(f"seed {seed}: already in {OUT.name}")
            continue
        X, Y, _ = init_models(prob, seed)
        data = mb.NodeData(prob, X, Y)
        Y_obj = torch.cat([Y, prob.objective(Y, X).unsqueeze(-1)], dim=-1)
        best_init = float(lpbf.true_final(prob, X).max())
        row = {"seed": seed, "regret_init": f_star - best_init}
        for name, stem in FILES.items():
            h = json.loads((ROOT / "eifn" / "q1" / f"{stem}_seed{seed}.json").read_text())["history"][1]
            row[f"file_{name}"] = {"regret": h["regret_best_observed"], "true": h["y_final_true"][0],
                                   "best_f": h["best_f"], "X": h["X"][0]}
        for kind in kinds:
            t0 = time.perf_counter()
            models = [fit(kind, data.tX[k], data.tY[k], 100000 * seed - 100 + k) for k in range(prob.n_nodes)]
            best_f = lpbf.incumbent(models, prob, X)
            Xb = mb.eifn_batch(models, prob, best_f, "pending", args, seed=1000 * seed + 1, diag=None,
                               X_obs=X, Y_obs=Y_obj)
            true = float(lpbf.true_final(prob, Xb))
            row[kind] = {"regret": f_star - max(best_init, true), "true": true, "best_f": best_f,
                         "X": Xb[0].tolist(), "seconds": time.perf_counter() - t0}
            note = ""
            if kind.startswith("old"):
                dx = float((Xb[0] - torch.tensor(row["file_map"]["X"])).abs().max())
                note = f", max |X - file| {dx:.1e}, best_f - file {best_f - row['file_map']['best_f']:+.1e}"
            print(f"seed {seed} {kind:10s}: best_f {best_f:.5f}, true objective at the chosen point {true:.5f}, "
                  f"regret after step 1 {row[kind]['regret']:.5f} ({row[kind]['seconds']:.0f} s){note}", flush=True)
        print(f"seed {seed} file      : regret after step 1 (a) {row['file_a']['regret']:.5f}, (d) "
              f"{row['file_d']['regret']:.5f}, MAP {row['file_map']['regret']:.5f}; before it {row['regret_init']:.5f}",
              flush=True)
        with OUT.open("a") as f:
            f.write(json.dumps(row) + "\n")


def summary() -> None:
    rows = sorted((json.loads(line) for line in OUT.read_text().splitlines()), key=lambda r: r["seed"])
    arms = [("file_a", "(a) aligned NUTS draws [file]"), ("file_d", "(d) median of the draws [file]"),
            ("file_map", "MAP, priors before 0.12 [file]"),
            ("default", "MAP, BoTorch 0.17.2 default"), ("map_saas", "MAP, SAAS prior")]
    arms = [(k, label) for k, label in arms if all(k in r for r in rows)]
    lg = {k: torch.tensor([math.log10(max(r[k]["regret"], 1e-12)) for r in rows]) for k, _ in arms}
    g = torch.Generator().manual_seed(0)
    idx = torch.randint(len(rows), (4000, len(rows)), generator=g)
    print(f"{len(rows)} seeds: {[r['seed'] for r in rows]}")
    print(f"geometric-mean regret of the best evaluated point before the step: "
          f"{10 ** float(torch.tensor([math.log10(r['regret_init']) for r in rows]).mean()):.5f}")
    print("after ONE acquisition from the same 16 points:")
    for k, label in arms:
        d = lg[k] - lg["file_a"]
        boot = d[idx].mean(1)
        true = torch.tensor([r[k]["true"] for r in rows])
        print(f"  {label:36s} geo-mean regret {10 ** float(lg[k].mean()):.5f}; log10 minus (a) "
              f"{float(d.mean()):+.2f} [{float(boot.quantile(0.025)):+.2f}, {float(boot.quantile(0.975)):+.2f}]; "
              f"mean true objective at the chosen point {float(true.mean()):.4f} (median {float(true.median()):.4f})")
    with_old = [r for r in rows if "old" in r]
    if with_old:
        dx = max(float((torch.tensor(r["old"]["X"]) - torch.tensor(r["file_map"]["X"])).abs().max()) for r in with_old)
        print(f"replay check ({len(with_old)} seeds): max |X(old, replayed) - X(file)| {dx:.1e}")
    for k in ("default", "map_saas"):
        if k in lg:
            d = lg[k] - lg["file_map"]
            boot = d[idx].mean(1)
            print(f"  {k} minus old-prior MAP, log10 regret: {float(d.mean()):+.2f} "
                  f"[{float(boot.quantile(0.025)):+.2f}, {float(boot.quantile(0.975)):+.2f}], better on "
                  f"{int((d < 0).sum())}, worse on {int((d > 0).sum())} of {len(rows)}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "summary":
        summary()
    else:
        kinds = ([] if "--no-old" in a else ["old"]) + ["default", "map_saas"] + (["old_direct"] if "--validate" in a else [])
        run([int(x) for x in a if x.lstrip("-").isdigit()] or [0], kinds)
