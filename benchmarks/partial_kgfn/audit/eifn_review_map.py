"""Audit check (issue 464): the MAP baseline (``orc/step3.fit_map_node``) as an optimizer.

On each seed's LPBF initial data (16 points) and every node:

1. packing: the one-draw SAAS container returned by ``fit_map_node`` against the fitted
   ``SingleTaskGP`` it was built from (same construction, rebuilt here): posterior mean and
   variance at 64 test inputs must agree;
2. attempts: how often ``fit_gpytorch_mll`` needed more than its first attempt (a retry starts
   from hyperparameters sampled from the priors), and whether any fit raised;
3. restarts: the MAP objective (log marginal likelihood plus log priors, per point, as
   ``ExactMarginalLogLikelihood`` returns it) reached from the default start against the best of
   8 starts sampled from the priors;
4. where the estimate sits in its lengthscale prior: the Gamma(3, 6) log density at the MAP
   lengthscales and at the SAAS draws' median lengthscales (summed over inputs), next to the
   gain in log marginal likelihood that the longer lengthscales bring.

Run from the repo root (about a minute for 4 seeds):
    OMP_NUM_THREADS=1 python -W ignore -m benchmarks.partial_kgfn.audit.eifn_review_map 0 1 2 3
"""

from __future__ import annotations

import sys

import torch
from botorch import fit as botorch_fit
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.models.transforms.input import Normalize
from botorch.models.transforms.outcome import Standardize
from botorch.optim.utils import sample_all_priors
from gpytorch.kernels import MaternKernel, ScaleKernel
from gpytorch.likelihoods import GaussianLikelihood
from gpytorch.mlls import ExactMarginalLogLikelihood
from gpytorch.priors import GammaPrior

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.audit.eifn_review_common import init_models, log_marginal, setup_lpbf
from benchmarks.partial_kgfn.mcmc_network import get_mcmc_samples
from benchmarks.partial_kgfn.orc.step3 import fit_map_node


def build(tx, ty):
    """The model ``fit_map_node`` builds (copied from orc/step3.py, lines 155-161)."""
    d = tx.shape[-1]
    covar = ScaleKernel(MaternKernel(nu=2.5, ard_num_dims=d, lengthscale_prior=GammaPrior(3.0, 6.0)),
                        outputscale_prior=GammaPrior(2.0, 0.15))
    lik = GaussianLikelihood(noise_prior=GammaPrior(1.1, 0.05))
    return SingleTaskGP(tx, ty, covar_module=covar, likelihood=lik,
                        input_transform=Normalize(d=d), outcome_transform=Standardize(m=1))


def objective(gp) -> float:
    mll = ExactMarginalLogLikelihood(gp.likelihood, gp)
    gp.train()
    with torch.no_grad():
        v = float(mll(gp(*gp.train_inputs), gp.train_targets))
    gp.eval()
    return v


def main(seeds: list[int]) -> None:
    prob = setup_lpbf()
    calls = {"n": 0}
    orig = botorch_fit.sample_all_priors

    def counting(model, *a, **kw):
        calls["n"] += 1
        return orig(model, *a, **kw)

    worst_pack, retried, n_fit, gaps, raised = 0.0, 0, 0, [], 0
    prior_pen, lml_gain = [], []
    g = torch.Generator().manual_seed(0)
    lsp = GammaPrior(3.0, 6.0)
    for seed in seeds:
        X, Y, saas = init_models(prob, seed)
        data = mb.NodeData(prob, X, Y)
        for k in range(prob.n_nodes):
            tx, ty = data.tX[k], data.tY[k]
            s = 100000 * seed - 100 + k
            packed = fit_map_node(tx, ty, seed=s)
            hp = {kk: v[0] for kk, v in get_mcmc_samples(packed).items()}
            # 1. the same construction and fit, kept as a SingleTaskGP
            torch.manual_seed(s)
            gp = build(tx, ty)
            calls["n"] = 0
            botorch_fit.sample_all_priors = counting
            try:
                fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
            except Exception as e:  # noqa: BLE001
                raised += 1
                print(f"  seed {seed} node {k}: fit raised {type(e).__name__}")
            finally:
                botorch_fit.sample_all_priors = orig
            n_fit += 1
            retried += calls["n"] > 0
            lo, hi = tx.min(0).values, tx.max(0).values
            xt = lo + (hi - lo) * (1.4 * torch.rand(64, tx.shape[-1], generator=g) - 0.2)  # some outside the data
            with torch.no_grad():
                a = gp.posterior(xt)
                b = BatchedMultiOutputGPyTorchModel.posterior(packed, xt.unsqueeze(0))
                scale = float(ty.std())
                worst_pack = max(worst_pack, float((a.mean[:, 0] - b.mean[0, :, 0]).abs().max()) / scale,
                                 float((a.variance[:, 0] - b.variance[0, :, 0]).abs().max()) / scale ** 2)
            # 3. restarts from the priors
            best_default = objective(gp)
            best = best_default
            for r in range(8):
                torch.manual_seed(7000 + 100 * s + r)
                g2 = build(tx, ty)
                sample_all_priors(g2)
                try:
                    fit_gpytorch_mll(ExactMarginalLogLikelihood(g2.likelihood, g2), max_attempts=1)
                    best = max(best, objective(g2))
                except Exception:  # noqa: BLE001
                    pass
            gaps.append((best - best_default) * len(tx))  # in nats (the objective is per point)
            # 4. prior against likelihood
            ls_saas = get_mcmc_samples(saas[k])["lengthscale"].quantile(0.5, 0)
            prior_pen.append(float(lsp.log_prob(ls_saas).sum() - lsp.log_prob(hp["lengthscale"]).sum()))
            draws = get_mcmc_samples(saas[k])
            best_draw = max(log_marginal(tx, ty, {kk: v[c] for kk, v in draws.items()}) for c in range(8))
            lml_gain.append(best_draw - log_marginal(tx, ty, hp))
    gaps_t, pen, gain = torch.tensor(gaps), torch.tensor(prior_pen), torch.tensor(lml_gain)
    print(f"{n_fit} node fits ({len(seeds)} seeds x {prob.n_nodes} nodes, 16 points)")
    print(f"1. packing into the one-draw SAAS container: max |difference| in mean (per sd) or variance (per sd^2) "
          f"against the fitted SingleTaskGP {worst_pack:.2e}")
    print(f"2. fits that needed a retry from sampled hyperparameters: {retried} of {n_fit}; raised: {raised}")
    print(f"3. best of 8 prior-sampled starts minus the default start, MAP objective in nats: median "
          f"{float(gaps_t.median()):.3f}, max {float(gaps_t.max()):.3f}, share above 0.5 nats "
          f"{float((gaps_t > 0.5).double().mean()):.2f}")
    print(f"4. Gamma(3, 6) lengthscale log prior at the SAAS median lengthscales minus at the MAP lengthscales "
          f"(summed over inputs): median {float(pen.median()):+.1f} nats, range {float(pen.min()):+.1f} to "
          f"{float(pen.max()):+.1f}; log marginal likelihood of the best SAAS draw minus MAP's: median "
          f"{float(gain.median()):+.1f}, range {float(gain.min()):+.1f} to {float(gain.max()):+.1f}")


if __name__ == "__main__":
    main([int(s) for s in sys.argv[1:]] or [0, 1, 2, 3])
