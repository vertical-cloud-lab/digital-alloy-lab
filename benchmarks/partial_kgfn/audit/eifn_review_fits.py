"""Audit check (issue 464): what the three node-model arms look like on the LPBF initial data.

For each seed's cached initial design (16 points) and NUTS draws (orc/results_followup/c_lpbf/init):

- hyperparameters per node of (a) the 8 SAAS draws, (d) ``point_estimate_model`` and the MAP
  baseline (``orc/step3.fit_map_node``), next to the true noise variance in each node's
  standardized units;
- the exact log marginal likelihood of the data under every draw, under (d) and under MAP;
- node-level prediction of the noiseless node function at 512 Sobol test points (true parent
  values as inputs): RMSE over the test sd, and mean negative log predictive density of the
  latent value (the equal-weight mixture for (a));
- the same for two other MAP fits, as an illustration only: BoTorch 0.17.2's default
  ``SingleTaskGP`` (RBF, dimension-scaled lognormal lengthscale prior, LogNormal(-4, 1) noise
  prior) and the Matern-5/2 kernel with those priors.

Run from the repo root (about a minute for 6 seeds):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_fits 0 1 2 3 4 5
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import torch
from botorch.fit import fit_gpytorch_mll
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
from benchmarks.partial_kgfn.audit.eifn_review_common import init_models, log_marginal, setup_lpbf
from benchmarks.partial_kgfn.mcmc_network import get_mcmc_samples, point_estimate_model
from benchmarks.partial_kgfn.orc.step3 import fit_map_node

OUT = Path(__file__).resolve().parent / "eifn_review_fits_output.json"


def fit_default(tx, ty, matern: bool = False):
    d = tx.shape[-1]
    kw = {}
    if matern:
        kw = {"covar_module": get_covar_module_with_dim_scaled_prior(ard_num_dims=d, use_rbf_kernel=False),
              "likelihood": get_gaussian_likelihood_with_lognormal_prior()}
    gp = SingleTaskGP(tx, ty, input_transform=Normalize(d=d), outcome_transform=Standardize(m=1), **kw)
    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    return gp.eval()


def predict(model, x):
    """Latent mean and variance per batch element at ``x`` (G x d): ``C x G`` each."""
    with torch.no_grad():
        p = BatchedMultiOutputGPyTorchModel.posterior(model, x.unsqueeze(0).unsqueeze(-2).movedim(1, 0))
        # x as G x 1 x 1 x d: one point per t-batch, against the model's batch (C or none)
        m, v = p.mean[..., 0, 0], p.variance[..., 0, 0]  # G x C  (or G x 1)
    return m.reshape(x.shape[0], -1).T, v.reshape(x.shape[0], -1).T.clamp_min(1e-18)


def scores(m, v, y):
    """RMSE of the equal-weight mixture mean over sd(y), and mean NLPD of the mixture."""
    mix = m.mean(0)
    rmse = float(((mix - y) ** 2).mean().sqrt() / y.std())
    logp = -0.5 * ((y - m) ** 2 / v + v.log() + math.log(2 * math.pi))  # C x G
    nlpd = float(-(torch.logsumexp(logp, 0) - math.log(m.shape[0])).mean())
    return rmse, nlpd


def main(seeds: list[int]) -> None:
    prob = setup_lpbf()
    Xt = draw_sobol_samples(bounds=prob.bounds, n=512, q=1, seed=777).squeeze(-2)
    with torch.no_grad():
        Yt = prob.evaluate_true(Xt)
    rows = []
    for seed in seeds:
        X, Y, saas = init_models(prob, seed)
        data = mb.NodeData(prob, X, Y)
        for k in range(prob.n_nodes):
            tx, ty = data.tX[k], data.tY[k]
            d = tx.shape[-1]
            draws = get_mcmc_samples(saas[k])
            point = point_estimate_model(saas[k])
            hp_d = {kk: v[0] for kk, v in get_mcmc_samples(point).items()}
            mapm = fit_map_node(tx, ty, seed=100000 * seed - 100 + k)
            hp_m = {kk: v[0] for kk, v in get_mcmc_samples(mapm).items()}
            true_noise = float((prob.noise_sd[k] / ty.std()) ** 2)
            lml = [log_marginal(tx, ty, {kk: v[c] for kk, v in draws.items()}) for c in range(len(draws["mean"]))]
            xt = prob.node_input(k, Xt, Yt)
            yt = Yt[:, k]
            row = {"seed": seed, "node": k, "d": d, "true_noise": true_noise,
                   "noise_draws": sorted(draws["noise"].tolist()), "noise_point": float(hp_d["noise"]),
                   "noise_map": float(hp_m["noise"]),
                   "ls_draw_median": draws["lengthscale"].quantile(0.5, 0).tolist(),
                   "ls_point": hp_d["lengthscale"].tolist(), "ls_map": hp_m["lengthscale"].tolist(),
                   "os_draws": sorted(draws["outputscale"].tolist()), "os_point": float(hp_d["outputscale"]),
                   "os_map": float(hp_m["outputscale"]),
                   "lml_draws": sorted(lml), "lml_point": log_marginal(tx, ty, hp_d),
                   "lml_map": log_marginal(tx, ty, hp_m)}
            for name, model in (("saas", saas[k]), ("point", point), ("map", mapm),
                                ("default", fit_default(tx, ty)), ("default_matern", fit_default(tx, ty, True))):
                m, v = predict(model, xt)
                row[f"rmse_{name}"], row[f"nlpd_{name}"] = scores(m, v, yt)
                if name.startswith("default"):
                    row[f"noise_{name}"] = float(model.likelihood.noise)
            rows.append(row)
    OUT.write_text(json.dumps(rows))
    t = lambda key: torch.tensor([r[key] for r in rows])  # noqa: E731
    print(f"{len(seeds)} seeds x {prob.n_nodes} nodes, 16 points each; true noise variance (standardized) "
          f"median {t('true_noise').median():.4f}, range {t('true_noise').min():.4f}-{t('true_noise').max():.4f}")
    print("\nfitted noise variance / true noise variance (median over node fits; share within a factor 3; share at the 1e-4 floor):")
    for name, key in (("(a) each draw", None), ("(d) point", "noise_point"), ("MAP (old priors)", "noise_map"),
                      ("0.17.2 default (RBF)", "noise_default"), ("0.17.2 priors, Matern", "noise_default_matern")):
        if key is None:
            ratio = torch.tensor([[v / r["true_noise"] for v in r["noise_draws"]] for r in rows]).flatten()
            raw = torch.tensor([r["noise_draws"] for r in rows]).flatten()
        else:
            ratio, raw = t(key) / t("true_noise"), t(key)
        print(f"  {name:24s} median ratio {ratio.median():8.3f}, within 3x {((ratio > 1 / 3) & (ratio < 3)).double().mean():.2f}, "
              f"> 10x {(ratio > 10).double().mean():.2f}, < 0.1x {(ratio < 0.1).double().mean():.2f}, "
              f"at floor {(raw < 1.5e-4).double().mean():.2f}")
    print("\nlog marginal likelihood of the data, relative to the best draw of the node (median over node fits):")
    best = torch.tensor([max(r["lml_draws"]) for r in rows])
    worst = torch.tensor([min(r["lml_draws"]) for r in rows])
    print(f"  worst draw {float((worst - best).median()):+.2f}; (d) point {float((t('lml_point') - best).median()):+.2f} "
          f"(below the worst draw in {float((t('lml_point') < worst).double().mean()):.2f} of fits, min "
          f"{float((t('lml_point') - best).min()):+.1f}); MAP {float((t('lml_map') - best).median()):+.2f}")
    print("\nprediction of the noiseless node function at 512 test points (median over node fits; mean in brackets):")
    for name in ("saas", "point", "map", "default", "default_matern"):
        print(f"  {name:15s} RMSE/sd {t('rmse_' + name).median():.3f} [{t('rmse_' + name).mean():.3f}]   "
              f"NLPD {t('nlpd_' + name).median():+.3f} [{t('nlpd_' + name).mean():+.3f}]")
    print("\nper node (median over seeds): d, true noise, noise (a) median draw / (d) / MAP, RMSE/sd (a) / (d) / MAP / default")
    for k in range(prob.n_nodes):
        rk = [r for r in rows if r["node"] == k]
        med = lambda key: float(torch.tensor([r[key] for r in rk]).median())  # noqa: E731
        nd = float(torch.tensor([r["noise_draws"] for r in rk]).median())
        print(f"  node {k} {prob.names[k]:22s} d={rk[0]['d']} true {med('true_noise'):.4f} | {nd:.4f} / "
              f"{med('noise_point'):.4f} / {med('noise_map'):.4f} | {med('rmse_saas'):.3f} / {med('rmse_point'):.3f} / "
              f"{med('rmse_map'):.3f} / {med('rmse_default'):.3f}")
    print(f"\nwrote {OUT.name}")


if __name__ == "__main__":
    main([int(s) for s in sys.argv[1:]] or [0, 1, 2, 3, 4, 5])
