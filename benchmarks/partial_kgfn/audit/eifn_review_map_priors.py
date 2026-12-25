"""Audit illustration (issue 464): the MAP baseline's priors against current ones, node by node.

Not a rerun of the benchmark. For each seed, on the 16 initial points and on the 40 points the
MAP arm had evaluated at the end of its published run (orc/results_followup/c_lpbf/eifn/q1/
pending_map_seedN.json; the observations are a fixed function of the inputs), fit every node
four ways and predict the noiseless node function at test inputs (true parent values):

- ``old``: ``orc/step3.fit_map_node`` (Matern-5/2, Gamma(3, 6) lengthscales, Gamma(2, 0.15)
  outputscale, Gamma(1.1, 0.05) noise: BoTorch's defaults before 0.12), the benchmark's MAP arm;
- ``default``: BoTorch 0.17.2's ``SingleTaskGP`` (RBF, dimension-scaled lognormal lengthscales,
  LogNormal(-4, 1) noise; Hvarfner et al. 2024);
- ``dim_matern``: the Matern-5/2 kernel with those priors;
- ``map_saas``: ``botorch.fit.get_fitted_map_saas_model`` (the SAAS prior, MAP instead of NUTS).

Test inputs: 512 Sobol points of the box, and 512 points around the true optimum (normal, sd
0.1 of the box, clipped), where the BO loop needs the model. Scores: RMSE over the node's sd on
the Sobol set (both sets use that sd), and mean negative log predictive density of the latent.
At 16 points the cached NUTS draws ((a), and (d)) are scored too.

Run from the repo root (about 1.5 minutes for 4 seeds):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_map_priors 0 1 2 3
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import torch
from botorch.fit import fit_gpytorch_mll, get_fitted_map_saas_model
from botorch.models import SingleTaskGP
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.models.transforms.input import Normalize
from botorch.models.transforms.outcome import Standardize
from botorch.models.utils.gpytorch_modules import (
    get_covar_module_with_dim_scaled_prior,
    get_gaussian_likelihood_with_lognormal_prior,
)
from botorch.utils.sampling import draw_sobol_samples
from gpytorch.mlls import ExactMarginalLogLikelihood

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import ROOT, init_models, setup_lpbf
from benchmarks.partial_kgfn.mcmc_network import point_estimate_model
from benchmarks.partial_kgfn.orc.step3 import fit_map_node

OUT = Path(__file__).resolve().parent / "eifn_review_map_priors_output.json"


def fit(kind: str, tx, ty, seed: int):
    d = tx.shape[-1]
    tf = {"input_transform": Normalize(d=d), "outcome_transform": Standardize(m=1)}
    if kind == "old":
        return fit_map_node(tx, ty, seed=seed)
    if kind == "map_saas":
        torch.manual_seed(seed)
        return get_fitted_map_saas_model(tx, ty, **tf).eval()
    kw = {}
    if kind == "dim_matern":
        kw = {"covar_module": get_covar_module_with_dim_scaled_prior(ard_num_dims=d, use_rbf_kernel=False),
              "likelihood": get_gaussian_likelihood_with_lognormal_prior()}
    gp = SingleTaskGP(tx, ty, **tf, **kw)
    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    return gp.eval()


def predict(model, x):
    with torch.no_grad():
        p = BatchedMultiOutputGPyTorchModel.posterior(model, x.unsqueeze(-2).unsqueeze(-2))  # G x 1 x 1 x d
        m, v = p.mean[..., 0, 0], p.variance[..., 0, 0]
    return m.reshape(x.shape[0], -1).T, v.reshape(x.shape[0], -1).T.clamp_min(1e-18)


def scores(m, v, y, sd):
    rmse = float(((m.mean(0) - y) ** 2).mean().sqrt() / sd)
    logp = -0.5 * ((y - m) ** 2 / v + v.log() + math.log(2 * math.pi))
    return rmse, float(-(torch.logsumexp(logp, 0) - math.log(m.shape[0])).mean())


def main(seeds: list[int]) -> None:
    prob = setup_lpbf()
    opt = mb.optimum(prob)
    Xs = draw_sobol_samples(bounds=prob.bounds, n=512, q=1, seed=777).squeeze(-2)
    g = torch.Generator().manual_seed(5)
    Xo = (torch.tensor(opt["x"]) + 0.1 * torch.randn(512, 13, generator=g)).clamp(0, 1)
    with torch.no_grad():
        Ys, Yo = prob.evaluate_true(Xs), prob.evaluate_true(Xo)
    rows = []
    kinds = ["old", "default", "dim_matern", "map_saas"]
    for seed in seeds:
        X, Y, saas = init_models(prob, seed)
        hist = json.loads((ROOT / "eifn" / "q1" / f"pending_map_seed{seed}.json").read_text())["history"]
        X40 = torch.cat([X] + [torch.tensor(h["X"]) for h in hist[1:]])
        Y40 = prob.evaluate(X40)
        assert torch.equal(Y40[:16], Y)
        for n, (Xn, Yn) in ((16, (X, Y)), (40, (X40, Y40))):
            data = mb.NodeData(prob, Xn, Yn)
            for k in range(prob.n_nodes):
                tx, ty = data.tX[k], data.tY[k]
                sd = float(Ys[:, k].std())
                models = {kind: fit(kind, tx, ty, 100000 * seed - 100 + k) for kind in kinds}
                if n == 16:
                    models["nuts_a"] = saas[k]
                    models["nuts_d"] = point_estimate_model(saas[k])
                row = {"seed": seed, "n": n, "node": k}
                for name, model in models.items():
                    for tag, Xt, Yt in (("sobol", Xs, Ys), ("opt", Xo, Yo)):
                        m, v = predict(model, prob.node_input(k, Xt, Yt))
                        row[f"rmse_{tag}_{name}"], row[f"nlpd_{tag}_{name}"] = scores(m, v, Yt[:, k], sd)
                rows.append(row)
    OUT.write_text(json.dumps(rows))
    for n in (16, 40):
        rn = [r for r in rows if r["n"] == n]
        print(f"\nn = {n} ({len(rn)} node fits): median over node fits [mean]")
        names = kinds + (["nuts_a", "nuts_d"] if n == 16 else [])
        for name in names:
            t = lambda key: torch.tensor([r[f"{key}_{name}"] for r in rn])  # noqa: E731
            print(f"  {name:11s} Sobol set: RMSE/sd {t('rmse_sobol').median():.3f} [{t('rmse_sobol').mean():.3f}] "
                  f"NLPD {t('nlpd_sobol').median():+.2f} [{t('nlpd_sobol').mean():+.2f}]   near the optimum: RMSE/sd "
                  f"{t('rmse_opt').median():.3f} [{t('rmse_opt').mean():.3f}] NLPD {t('nlpd_opt').median():+.2f} "
                  f"[{t('nlpd_opt').mean():+.2f}]")
    print(f"\nwrote {OUT.name}")


if __name__ == "__main__":
    main([int(s) for s in sys.argv[1:]] or [0, 1, 2, 3])
