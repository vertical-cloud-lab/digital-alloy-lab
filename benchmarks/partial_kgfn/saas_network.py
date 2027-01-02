"""SAAS node GPs and the network's posterior with aligned draws (option (a)).

Every node of the LPBF network (``lpbf_problem.py``) is a ``SaasFullyBayesianSingleTaskGP``
fitted with NUTS. Such a model is a batch of GPs, one per hyperparameter draw: 8 draws here
(64 NUTS samples, thinned by 8). With aligned draws, draw c of every node forms configuration
c, so the network's posterior is an equal-weight mixture of 8 GP networks.
``MCMC_DIMENSION.md`` compares this with the other ways of handling the draws.

Samples of the network are drawn node by node. The nodes are numbered so that every parent
comes before its children. A node's input is its own inputs followed by its parents'
samples, and draw c of the node is evaluated on the samples of configuration c. The standard
normals are fixed, so the samples are a smooth function of the inputs (the
reparameterization trick), and L-BFGS-B can maximize an expected improvement built on them.

Shapes: ``n`` MC samples, ``b`` points or candidate sets (the t-batch), ``C``
configurations, ``q`` points per candidate set (1 in EIFN), ``K`` nodes, ``d`` inputs and
``G`` points of a discrete set.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import torch
from botorch.acquisition import AcquisitionFunction
from botorch.acquisition.logei import TAU_MAX, TAU_RELU
from botorch.fit import fit_fully_bayesian_model_nuts
from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.models.transforms.input import Normalize
from botorch.models.transforms.outcome import Standardize
from botorch.posteriors.ensemble import EnsemblePosterior
from botorch.utils.safe_math import fatmax, log_fatplus, logmeanexp
from botorch.utils.sampling import draw_sobol_normal_samples, draw_sobol_samples
from botorch.utils.transforms import t_batch_mode_transform
from linear_operator.utils.cholesky import psd_safe_cholesky
from scipy.optimize import minimize

from benchmarks.partial_kgfn.utils import construct_obs_set

# ---------------------------------------------------------------------------
# Node models
# ---------------------------------------------------------------------------


def fit_node(train_X, train_Y, seed, warmup=128, samples=64, thinning=8):
    """A node's SAAS GP, fitted with NUTS from ``seed`` (``samples // thinning`` draws).

    Inputs are normalized and outputs standardized inside the model, as BoTorch's fully
    Bayesian GPs expect."""
    torch.manual_seed(seed)
    model = SaasFullyBayesianSingleTaskGP(
        train_X=train_X,
        train_Y=train_Y,
        input_transform=Normalize(d=train_X.shape[-1]),
        outcome_transform=Standardize(m=1),
    )
    fit_fully_bayesian_model_nuts(
        model, warmup_steps=warmup, num_samples=samples, thinning=thinning, disable_progbar=True
    )
    model.eval()
    return model


def node_from_draws(train_X, train_Y, draws):
    """A node's SAAS GP rebuilt from its training data and saved NUTS draws."""
    model = SaasFullyBayesianSingleTaskGP(
        train_X=train_X,
        train_Y=train_Y,
        input_transform=Normalize(d=train_X.shape[-1]),
        outcome_transform=Standardize(m=1),
    )
    model.load_mcmc_samples(draws)
    model.eval()
    return model


def draws_of(model):
    """A fitted node's NUTS draws, in the form ``load_mcmc_samples`` takes."""
    covar = model.covar_module
    return {
        "mean": model.mean_module.constant.detach().clone().reshape(-1),
        "lengthscale": covar.base_kernel.lengthscale.detach().clone().squeeze(-2),
        "noise": model.likelihood.noise.detach().clone().reshape(len(covar.outputscale), -1)[:, 0],
        "outputscale": covar.outputscale.detach().clone().reshape(-1),
    }


def node_from_saved(train_X, train_Y, draws, state):
    """A node rebuilt bit for bit, on any machine, from its training data and what a steps file
    saves of it: its NUTS draws (``draws_of``) and its ``state_dict()``, as lists. The draws give
    the model its modules; the state dict then sets the exact raw parameters (the draws give them
    only up to rounding) and the transforms' statistics. The training targets are then the data
    standardized with the saved mean and standard deviation, as the saved node had them; those
    computed here can differ in the last bit on another machine. The state dict is loaded with
    torch's own ``load_state_dict``: BoTorch's would take the standardized targets back to the
    original scale and standardize them again, which changes some of them in the last bit."""
    model = node_from_draws(train_X, train_Y, {n: torch.tensor(v, dtype=torch.double) for n, v in draws.items()})
    torch.nn.Module.load_state_dict(model, {n: torch.tensor(v) for n, v in state.items()})
    model.set_train_data(targets=model.outcome_transform(train_Y)[0].squeeze(-1))
    return model


def node_data(prob, X, Y):
    """Each node's training inputs (its own inputs, then its parents' observations) and
    outputs, from full evaluations ``X`` (``n x d``) and ``Y`` (``n x K``)."""
    return construct_obs_set(X, Y, prob.parent_nodes, prob.active_input_indices)


def initial_fit(prob, seed, init_dir, n_init=16):
    """The initial design for ``seed`` (``n_init`` Sobol points), its noisy observations, and
    the node models rebuilt from the initial NUTS draws saved in ``init_dir/init/seed{seed}.json``
    (``orc/results_followup/c_lpbf/``, fitted once for issue 343's benchmark). Every method starts
    from these."""
    X = draw_sobol_samples(bounds=prob.bounds, n=n_init, q=1, seed=seed).squeeze(-2)
    Y = prob.evaluate(X)
    tX, tY = node_data(prob, X, Y)
    rec = json.loads((Path(init_dir) / "init" / f"seed{seed}.json").read_text())
    models = [node_from_draws(tX[k], tY[k], {name: torch.tensor(v, dtype=torch.double)
                                             for name, v in rec["draws"][k].items()})
              for k in range(prob.n_nodes)]
    return X, Y, models, rec["fit_seconds"]


def median_node(model):
    """Option (d): one GP with the element-wise median of the node's draws (``C = 1``; of an even
    number of draws, ``torch.median`` takes the lower of the two middle ones)."""
    draws = {k: v.median(dim=0, keepdim=True).values for k, v in draws_of(model).items()}
    new = copy.deepcopy(model)
    new.train()  # clears the loaded draws
    new.load_mcmc_samples(draws)
    new.eval()
    new.prediction_strategy = None  # drop caches computed for the old draws
    return new


# ---------------------------------------------------------------------------
# Samples of the network, and its expected improvement
# ---------------------------------------------------------------------------


def sample_nodes(models, parents, active, X, z):
    """Samples of every node at ``X`` (``b x q x d``) from the standard normals ``z``
    (``n x 1 x q x K``, shared by the configurations): ``n x b x C x q x K``."""
    z = z.unsqueeze(-3)
    outs = []
    for k, model in enumerate(models):
        x = X[..., active[k]]
        x = x.reshape(x.shape[:-2] + (1,) + x.shape[-2:])  # b x 1 x q x d_k
        if parents[k]:
            par = torch.stack([outs[j] for j in parents[k]], dim=-1)  # n x b x C x q x p
            if active[k]:
                x = torch.cat([x.expand(par.shape[:-1] + x.shape[-1:]), par], dim=-1)
            else:
                x = par
        # BatchedMultiOutputGPyTorchModel.posterior skips the draw dimension that the SAAS
        # model's own posterior adds, so draw c is evaluated on configuration c of its inputs
        mvn = BatchedMultiOutputGPyTorchModel.posterior(model, x).distribution
        mean = mvn.mean
        L = psd_safe_cholesky(mvn.lazy_covariance_matrix.to_dense())
        outs.append(mean + (L @ z[..., k].unsqueeze(-1)).squeeze(-1))
    return torch.stack(outs, dim=-1)


class Network:
    """Node models, their wiring, and the objective computed from the node samples.

    ``objective(s, X)`` maps node samples ``s`` (``n x b x C x q x K``) at ``X`` to the
    objective (``n x b x C x q``)."""

    def __init__(self, models, parents, active, objective):
        self.models, self.parents, self.active, self.objective = models, parents, active, objective
        self.n_nodes = len(models)

    def objective_samples(self, X, z):
        """Samples of the objective at ``X`` under every configuration: ``n x b x C x q``."""
        return self.objective(sample_nodes(self.models, self.parents, self.active, X, z), X)

    def posterior(self, X):
        """The objective at each point of ``X`` (``(b) x m x d``) on its own, as 128 fixed
        samples under every configuration (an ``EnsemblePosterior``).

        BoTorch's ``sample_around_best`` calls this to rank ``X_baseline`` by the posterior
        mean. The samples are not joint over the points."""
        shape = X.shape[:-1]
        Xf = X.reshape(-1, 1, X.shape[-1])  # one t-batch per point
        z = draw_sobol_normal_samples(d=self.n_nodes, n=128, dtype=X.dtype, seed=0)
        f = self.objective_samples(Xf, z.reshape(128, 1, 1, self.n_nodes))[..., 0]  # 128 x N x C
        f = f.movedim(1, -1).reshape(-1, *shape)  # (128 C) x (b) x m
        return EnsemblePosterior(f.movedim(0, -2).unsqueeze(-1))


class NetworkLogEI(AcquisitionFunction):
    """Log expected improvement of the network's objective over ``best_f``.

    This is BoTorch's ``qLogExpectedImprovement`` with the network's samples: the smoothed
    log improvement of each sample (``log_fatplus``), a smoothed maximum over the q points
    (``fatmax``), and the mean over samples and configurations in log space (``logmeanexp``).
    The ``n_mc`` standard normals are scrambled Sobol points drawn from ``seed``, so the value
    is a deterministic function of ``X``.

    ``X_baseline`` (the observed inputs) is for BoTorch's ``sample_around_best`` option of
    ``optimize_acqf``, which perturbs the best of these points by the network's posterior
    mean (``Network.posterior``) to add raw samples."""

    def __init__(self, network, best_f, n_mc=64, seed=0, X_baseline=None):
        super().__init__(model=network)
        self.network = network
        self.register_buffer("best_f", torch.as_tensor(best_f, dtype=torch.double))
        if X_baseline is not None:
            self.register_buffer("X_baseline", X_baseline.detach().clone())
        self.n_mc, self.seed = n_mc, seed

    @t_batch_mode_transform()
    def forward(self, X):
        q, K = X.shape[-2], self.network.n_nodes
        z = draw_sobol_normal_samples(d=q * K, n=self.n_mc, dtype=torch.double, seed=self.seed)
        f = self.network.objective_samples(X, z.reshape(self.n_mc, 1, q, K))  # n x b x C x q
        log_imp = log_fatplus(f - self.best_f, tau=TAU_RELU)
        log_imp = fatmax(log_imp, dim=-1, tau=TAU_MAX)  # n x b x C
        log_imp = log_imp.movedim(-1, 1)  # n x C x b
        return logmeanexp(log_imp.reshape(-1, *log_imp.shape[2:]), dim=0)


# ---------------------------------------------------------------------------
# Plug-in means, the recommendation and the incumbent
# ---------------------------------------------------------------------------


def plugin_means(models, prob, X):
    """Each node's posterior mean at its parents' means, at the points ``X`` (``G x d``),
    under every configuration: ``C x G x K``."""
    outs = []
    for k, model in enumerate(models):
        active = prob.active_input_indices[k]
        x = X[..., active].reshape((1, X.shape[-2], len(active)))
        if prob.parent_nodes[k]:
            par = torch.stack(torch.broadcast_tensors(*[outs[j] for j in prob.parent_nodes[k]]), dim=-1)
            x = torch.cat([x.expand(par.shape[:-1] + (len(active),)), par], dim=-1)
        outs.append(BatchedMultiOutputGPyTorchModel.posterior(model, x).mean[..., 0])
    return torch.stack(torch.broadcast_tensors(*outs), dim=-1)


def plugin_objective(models, prob, X):
    """The objective of the plug-in means at ``X`` (``G x d``), averaged over the
    configurations: ``G``."""
    with torch.no_grad():
        m = plugin_means(models, prob, X)
        return prob.objective(m, X.expand(m.shape[:-1] + X.shape[-1:])).mean(dim=-2)


def recommend(models, prob, X_rec):
    """The point of ``X_rec`` with the largest plug-in objective."""
    return X_rec[plugin_objective(models, prob, X_rec).argmax()]


def incumbent(models, prob, X):
    """EI's incumbent: the largest plug-in objective at the observed points ``X``. The noisy
    observations themselves would bias it upward."""
    return float(plugin_objective(models, prob, X).max())


def refine_recommendation(models, prob, X_rec, n_starts=3, maxiter=50):
    """The recommendation refined with L-BFGS-B from the ``n_starts`` best points of
    ``X_rec``. It is never worse under the model than ``recommend``'s point."""
    m = plugin_objective(models, prob, X_rec)
    best_x, best_v = X_rec[m.argmax()].clone(), float(m.max())

    def f(x):
        xt = torch.tensor(x, dtype=torch.double).reshape(1, -1).requires_grad_(True)
        mm = plugin_means(models, prob, xt)
        v = prob.objective(mm, xt.expand(mm.shape[:-1] + xt.shape[-1:])).mean()
        (g,) = torch.autograd.grad(v, xt)
        return -float(v), -g[0].numpy()

    bounds = list(zip(prob.bounds[0].tolist(), prob.bounds[1].tolist()))
    for i in m.topk(min(n_starts, m.shape[0])).indices:
        r = minimize(f, X_rec[i].numpy(), jac=True, bounds=bounds, method="L-BFGS-B",
                     options={"maxiter": maxiter})
        if -r.fun > best_v:
            best_x, best_v = torch.tensor(r.x, dtype=torch.double), -float(r.fun)
    return best_x
