"""Item C of the third ORC session (issue 343): the batch benchmark on the lab's LPBF network.

``install_lpbf()`` makes ``mcmc_batch`` (and so ``orc/step3.py``, with ``--problem lpbf``)
run on ``lpbf_problem.LPBFNetwork``: 10 single-output SAAS node GPs, 13 inputs, every node
observed with Gaussian noise of 3% of its output range. What changes from the Manu runs,
because the observations are noisy:

- **The incumbent** of EI is the largest plug-in posterior mean of yield strength at the
  observed points (the mean over configurations, as ``mcmc_batch.recommend`` ranks points),
  not the largest noisy observation, which is biased upward.
- **Regret** is measured on the noiseless network: ``regret_best_observed`` is ``f*`` minus
  the best noiseless yield strength among the points evaluated so far (the metric of the
  Manu analyses), ``regret_recommended`` uses the posterior-mean maximizer over a fixed
  1024-point Sobol set and the evaluated points, and ``regret_best_noisy`` the evaluated
  point with the largest noisy observation (what a practitioner without a model would pick).
- **Fantasy models** are run with ``--fantasy-noise fitted``: every node is conditioned on
  the fantasies with its fitted noise, which is the right model when observations are noisy
  (on noiseless Manu it was the flaw that ``condition_noiseless`` fixed). The fantasies
  themselves are noise-free draws, as before, which understates their spread by the factor
  ``k / (k + noise)`` (about 1-2% here, since the fitted noise is a few percent of the
  signal variance).
- **The objective** is yield strength inside the file's process window
  (``lpbf_problem.window_objective``: yield strength minus the total violation of the
  keyholing, balling and lack-of-fusion constraints, which are known functions of the
  melt-pool width and depth nodes and the hatch input). ``WindowNetwork`` appends it to the
  network's samples as one more column, so every ``samples(...)[..., -1]`` in
  ``mcmc_network`` (``NetworkQLogEI``, ``network_qei_value``) reads it; ``WindowFantasyLogEI``
  does the same for the fantasy networks, the fantasy incumbent is the objective of the
  fantasies, recommendations and the incumbent rank points by the objective of the plug-in
  means, and local starts by the objective of the noisy observations. With ``--no-window``
  (``LPBFNetwork(window=False)``) the objective is plain yield strength, the last node.
- **Costs:** a full evaluation costs ``FULL_PIPELINE_COST`` of ``bofn_expanded_demo.py``
  (1051: every node of the file and atomization), so cost is that times the evaluations.

Everything else is ``mcmc_batch.run_eifn``: the same initial-fit cache, refits after every
batch, recommendations and local starts. The initial design has ``--n-init`` Sobol points
(16 in the runs, for 13 inputs) and the budget ``--evals`` (24) more.
"""

from __future__ import annotations

import time

import torch

from botorch.utils.safe_math import logmeanexp
from botorch.utils.sampling import draw_sobol_samples
from botorch.utils.transforms import t_batch_mode_transform

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn import mcmc_network as mn
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, lpbf_optimum, window_objective
from benchmarks.partial_kgfn.mcmc_network import propagate, propagate_mean

WINDOW = {"on": True}  # set by install_lpbf


def true_final(prob: LPBFNetwork, X: torch.Tensor) -> torch.Tensor:
    """The noiseless objective at ``X``."""
    with torch.no_grad():
        return prob.objective_true(X)


def _objective_of_samples(s: torch.Tensor, hatch: torch.Tensor) -> torch.Tensor:
    return window_objective(s[..., 9], s[..., 4], s[..., 5], hatch)


class WindowNetwork(mn.FullyBayesianNetwork):
    """``FullyBayesianNetwork`` whose samples carry the objective as an extra last column."""

    def samples(self, X: torch.Tensor, base_samples: torch.Tensor) -> torch.Tensor:
        s = super().samples(X, base_samples)  # n x batch x C x q x K
        hatch = X[..., 8].unsqueeze(-2)  # batch x 1 x q, against n x batch x C x q
        return torch.cat([s, _objective_of_samples(s, hatch).unsqueeze(-1)], dim=-1)


class WindowFantasyLogEI(mn.FantasyNetworkLogEI):
    """``FantasyNetworkLogEI`` of the objective instead of the last node."""

    @t_batch_mode_transform(expected_q=1)
    def forward(self, X: torch.Tensor) -> torch.Tensor:
        s = propagate(self.node_models, self.dag, self.active_input_indices, X, self.z,
                      model_batch_ndim=2)[..., 0, :]  # n x b x F x C x K
        hatch = X[..., 0, 8].reshape(1, -1, 1, 1)
        f = _objective_of_samples(s, hatch)  # n x b x F x C
        log_imp = mn.log_fatplus(f - self.best_f, tau=self.tau_relu)
        log_imp = log_imp.movedim(1, 0).reshape(X.shape[0], -1)
        return logmeanexp(log_imp, dim=-1)


def _plugin_objective(models, prob, X: torch.Tensor) -> torch.Tensor:
    """Objective of the plug-in posterior means at ``X`` (``G x d``), averaged over
    configurations: ``G``."""
    with torch.no_grad():
        m = propagate_mean(models, prob.dag, prob.active_input_indices, X, batch_ndim=1)  # C x G x K
        v = prob.objective(m, X.expand(m.shape[:-1] + X.shape[-1:]))
        return v.mean(dim=-2)


def recommend(models, prob, X_rec: torch.Tensor) -> torch.Tensor:
    return X_rec[_plugin_objective(models, prob, X_rec).argmax()]


def refine_recommendation_obj(models, prob, X_rec: torch.Tensor, n_starts: int = 3,
                              maxiter: int = 50) -> torch.Tensor:
    """Maximize the configuration-averaged plug-in objective with L-BFGS-B from the
    ``n_starts`` best points of ``X_rec`` (``mcmc_batch.refine_recommendation`` for the
    objective instead of the last node; issue 464). Returns the best point found, which is
    never worse under the model than the best point of ``X_rec``."""
    from scipy.optimize import minimize

    with torch.no_grad():
        m = _plugin_objective(models, prob, X_rec)
    best_x, best_v = X_rec[m.argmax()].clone(), float(m.max())
    lo, hi = prob.bounds[0].tolist(), prob.bounds[1].tolist()

    def f(x):
        xt = torch.tensor(x, dtype=torch.double).reshape(1, -1).requires_grad_(True)
        mm = propagate_mean(models, prob.dag, prob.active_input_indices, xt, batch_ndim=1)
        v = prob.objective(mm, xt.expand(mm.shape[:-1] + xt.shape[-1:])).mean()
        (g,) = torch.autograd.grad(v, xt)
        return -float(v), -g[0].numpy()

    for i in m.topk(min(n_starts, m.shape[0])).indices:
        r = minimize(f, X_rec[i].numpy(), jac=True, bounds=list(zip(lo, hi)), method="L-BFGS-B",
                     options={"maxiter": maxiter})
        if -r.fun > best_v:
            best_x, best_v = torch.tensor(r.x, dtype=torch.double), -float(r.fun)
    return best_x


def incumbent(models, prob, X: torch.Tensor) -> float:
    """Largest plug-in objective at the observed points."""
    return float(_plugin_objective(models, prob, X).max())


def run_eifn_noisy(seed: int, method: str, args, opt: dict) -> dict:
    prob = mb.problem()
    X, Y, models, fit0 = mb.initial_fit(prob, seed, args)
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    full = prob.full_cost
    cost, wall = args.n_init * full, fit0
    f_star = opt["f"]

    def record(b, fit_s, acq_s, Xb=None, Yb=None, best_f=None):
        x_rec = mb.recommend(models, prob, torch.cat([X_rec_grid, X]))
        y_true = true_final(prob, X)
        e = {"batch": b, "cost": cost, "wall": wall, "fit_seconds": fit_s, "acq_seconds": acq_s,
             "regret_best_observed": f_star - float(y_true.max()),
             "regret_recommended": f_star - float(true_final(prob, x_rec.unsqueeze(0))),
             "regret_best_noisy": f_star - float(y_true[prob.objective(Y, X).argmax()]),
             "best_noisy_observation": float(prob.objective(Y, X).max()),
             "feasible_evaluated": int((prob.objective_true(X) == prob.evaluate_true(X)[:, 9]).sum())}
        if getattr(args, "refine_rec", False):
            # the recommendation refined with L-BFGS-B, as pKGFN's runs record it (issue 464)
            x_ref = refine_recommendation_obj(models, prob, torch.cat([X_rec_grid, X]),
                                              n_starts=getattr(args, "rec_starts", 3))
            e["regret_refined"] = f_star - float(true_final(prob, x_ref.unsqueeze(0)))
            e["x_refined"] = x_ref.tolist()
        if Xb is not None:
            e.update({"X": Xb.tolist(), "y_final": Yb[:, -1].tolist(),
                      "y_final_true": true_final(prob, Xb).tolist(), "best_f": best_f})
        return e

    hist = [record(0, fit0, 0.0)]
    for b in range(1, args.batches + 1):
        best_f = incumbent(models, prob, X)
        t0 = time.perf_counter()
        Y_obj = torch.cat([Y, prob.objective(Y, X).unsqueeze(-1)], dim=-1)  # local starts rank by it
        Xb = mb.eifn_batch(models, prob, best_f, method, args, seed=1000 * seed + b, diag=None,
                           X_obs=X, Y_obs=Y_obj)
        acq_s = time.perf_counter() - t0
        Yb = prob.evaluate(Xb)
        X, Y = torch.cat([X, Xb]), torch.cat([Y, Yb])
        data = mb.NodeData(prob, X, Y)
        cost += args.q * full
        fit_s = mb.fit_nodes(data, range(prob.n_nodes), models, args, seed, batch=b)
        wall += acq_s + fit_s
        hist.append(record(b, fit_s, acq_s, Xb, Yb, best_f))
        print(f"  lpbf eifn/{method} seed {seed} batch {b}: regret {hist[-1]['regret_best_observed']:.4f} "
              f"(rec {hist[-1]['regret_recommended']:.4f}), acq {acq_s:.1f} s, fit {fit_s:.1f} s",
              flush=True)
    return {"history": hist, "wilson": [], "equivalence": [], "problem": "lpbf",
            "window": prob.window, "noise_sd": prob.noise_sd.tolist(), "full_cost": full}


def install_lpbf(window: bool = True) -> None:
    """Point ``mcmc_batch`` at the LPBF network: EIFN, and pKGFN with evaluation groups,
    lineages and the shared atomization cost (``pkgfn_lpbf.py``, issue 464)."""
    WINDOW["on"] = window
    mb.problem = lambda: LPBFNetwork(window=window)
    mb.true_final = true_final
    mb.optimum = lambda prob: lpbf_optimum(mb.OUT / "optimum.json", window=window)
    mb.run_eifn = run_eifn_noisy
    mb.recommend = recommend
    if window:
        orig_fantasize = mb.fantasize_network

        def fantasize_network(node_models, dag, aii, X_pending, num_fantasies, seed=0,
                              noise=mn.FANTASY_NOISE):
            fm, s = orig_fantasize(node_models, dag, aii, X_pending, num_fantasies, seed=seed, noise=noise)
            obj = _objective_of_samples(s, X_pending[..., 8])  # F x C x p
            return fm, torch.cat([s, obj.unsqueeze(-1)], dim=-1)

        mb.FullyBayesianNetwork = WindowNetwork
        mb.FantasyNetworkLogEI = WindowFantasyLogEI
        mb.fantasize_network = fantasize_network

    from benchmarks.partial_kgfn.pkgfn_lpbf import run_pkgfn_lpbf  # issue 464

    mb.run_pkgfn = run_pkgfn_lpbf
