"""Audit illustration (issue 464): the MAP baseline's priors on the 20-input Manu, node by node.

Not a rerun of the benchmark. ``orc/highdim.ManuHD`` with 8 dummies gives each root node (0 and
2) ten inputs, two of which matter. For each seed, on the 8 initial points and on the first 20
and all 32 points of the published MAP run (orc/results/step3_hd8/eifn/q1/pending_map_seedN.json;
the problem is noiseless, so the observations follow from the inputs), fit every node as

- ``old``: ``orc/step3.fit_map_node`` (Matern-5/2, Gamma(3, 6) lengthscales: BoTorch's defaults
  before 0.12), the benchmark's MAP arm;
- ``default``: BoTorch 0.17.2's ``SingleTaskGP`` (RBF, dimension-scaled lognormal lengthscales);
- ``map_saas``: ``botorch.fit.get_fitted_map_saas_model``;
- at 8 points also the cached NUTS draws of the published runs: ``nuts_a`` (all 8) and ``nuts_d``
  (their element-wise median);

and score the prediction of the node's function at 512 Sobol points of the box and at 512 points
near the optimum (active inputs: normal, sd 0.1 of the box width, around the optimum; dummies
uniform). For the root nodes it also prints the fitted lengthscales (in the normalized inputs)
of the two active inputs and of the eight dummies.

Run from the repo root (about a minute for 6 seeds):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_map_priors_hd 0 1 2 3 4 5
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import torch
from botorch.utils.sampling import draw_sobol_samples

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_map_priors import fit, predict, scores
from benchmarks.partial_kgfn.mcmc_compare import saas_from_draws
from benchmarks.partial_kgfn.mcmc_network import get_mcmc_samples, point_estimate_model
from benchmarks.partial_kgfn.orc.highdim import ManuHD
from benchmarks.partial_kgfn.utils import construct_obs_set

ROOT_HD = Path(__file__).resolve().parents[1] / "orc" / "results" / "step3_hd8"


def lengthscales(model) -> torch.Tensor:
    cm = model.covar_module
    ls = getattr(cm, "base_kernel", cm).lengthscale.detach()
    return ls.reshape(-1, ls.shape[-1]).median(0).values  # the median over draws for a NUTS model


def main(seeds: list[int]) -> None:
    prob = ManuHD(node_costs=mb.NODE_COSTS, dummies=8, seed=0)
    opt = json.loads((ROOT_HD / "optimum.json").read_text())
    Xs = draw_sobol_samples(bounds=prob.bounds, n=512, q=1, seed=777).squeeze(-2)
    g = torch.Generator().manual_seed(5)
    Xo = 2 * torch.rand(512, prob.dim, generator=g, dtype=torch.double) - 1
    Xo[:, :4] = (torch.tensor(opt["x"])[:4] + 0.2 * torch.randn(512, 4, generator=g, dtype=torch.double)).clamp(-1, 1)
    tests = {}
    for tag, Xt in (("sobol", Xs), ("opt", Xo)):
        Yt = prob.evaluate(Xt)
        tests[tag] = (construct_obs_set(Xt, Yt, prob.parent_nodes, prob.active_input_indices)[0], Yt)
    sd = tests["sobol"][1].std(0)
    kinds = ["old", "default", "map_saas"]
    rows = []
    for seed in seeds:
        X0 = draw_sobol_samples(bounds=prob.bounds, n=8, q=1, seed=seed).squeeze(-2)
        hist = json.loads((ROOT_HD / "eifn" / "q1" / f"pending_map_seed{seed}.json").read_text())["history"]
        Xall = torch.cat([X0] + [torch.tensor(h["X"]) for h in hist[1:]])
        draws = json.loads((ROOT_HD / "init" / f"seed{seed}.json").read_text())["draws"]
        for n in (8, 20, 32):
            Xn = Xall[:n]
            data = mb.NodeData(prob, Xn, prob.evaluate(Xn))
            for k in range(prob.n_nodes):
                tx, ty = data.tX[k], data.tY[k]
                models = {kind: fit(kind, tx, ty, 100000 * seed - 100 + k) for kind in kinds}
                if n == 8:
                    models["nuts_a"] = saas_from_draws(tx, ty, {kk: torch.tensor(v) for kk, v in draws[k].items()})
                    models["nuts_d"] = point_estimate_model(models["nuts_a"])
                row = {"seed": seed, "n": n, "node": k}
                for name, model in models.items():
                    for tag, (tXt, Yt) in tests.items():
                        m, v = predict(model, tXt[k])
                        row[f"rmse_{tag}_{name}"], row[f"nlpd_{tag}_{name}"] = scores(m, v, Yt[:, k], float(sd[k]))
                    if k in (0, 2):
                        ls = lengthscales(model)
                        row[f"ls_active_{name}"], row[f"ls_dummy_{name}"] = float(ls[:2].median()), float(ls[2:].median())
                    row[f"noise_{name}"] = float(get_mcmc_samples(model)["noise"].median()) if name in ("old", "nuts_a", "nuts_d") \
                        else float(model.likelihood.noise.reshape(-1)[0])
                rows.append(row)
    for n in (8, 20, 32):
        names = kinds + (["nuts_a", "nuts_d"] if n == 8 else [])
        for label, nodes in (("root nodes 0 and 2 (10 inputs, 2 active)", (0, 2)), ("nodes 1 and 3 (parents only)", (1, 3))):
            rn = [r for r in rows if r["n"] == n and r["node"] in nodes]
            print(f"\nn = {n}, {label}: {len(rn)} fits, median [mean]")
            for name in names:
                t = lambda key: torch.tensor([r[f"{key}_{name}"] for r in rn])  # noqa: E731
                line = (f"  {name:9s} RMSE/sd over the box {t('rmse_sobol').median():.3f} [{t('rmse_sobol').mean():.3f}], near the "
                        f"optimum {t('rmse_opt').median():.3f} [{t('rmse_opt').mean():.3f}]; NLPD over the box "
                        f"{t('nlpd_sobol').median():+.2f}, near the optimum {t('nlpd_opt').median():+.2f}")
                if nodes == (0, 2):
                    line += (f"; lengthscale of the active inputs {t('ls_active').median():.2f}, of the dummies "
                             f"{t('ls_dummy').median():.2f}")
                print(line + f"; noise variance {t('noise').median():.1e}")


if __name__ == "__main__":
    main([int(s) for s in sys.argv[1:]] or [0, 1, 2, 3, 4, 5])
