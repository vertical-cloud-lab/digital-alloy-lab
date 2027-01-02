"""Carrying SAASBO's MCMC dimension through a Gaussian process function network.

Issue 343 (vertical-cloud-lab/digital-alloy-lab). A fully Bayesian node GP such as
``SaasFullyBayesianSingleTaskGP`` is a batch of ``M`` GPs, one per MCMC draw of the
hyperparameters. Its ``posterior`` inserts the draws as a batch dimension at
``MCMC_DIM = -3`` (``botorch/models/fully_bayesian.py``, ``X.unsqueeze(MCMC_DIM)``).
Pushing MC samples through a DAG of such nodes therefore adds one new ``M`` dimension
per node, so the final output carries ``M ** depth`` hyperparameter combinations.

This module keeps a single *configuration* dimension ``C`` instead. A configuration is
one hyperparameter draw per node. Every node model is re-indexed so that its batch
dimension holds the draw that configuration ``c`` uses at that node, and child nodes
are evaluated with BoTorch's plain batched posterior (no extra ``unsqueeze``), so draw
``c`` of a child sees exactly the samples produced by draw ``c`` of its parents. The
five options compared in ``MCMC_DIMENSION.md`` differ only in how the configurations
are chosen and how they are reduced:

``aligned`` (option a)
    ``C = M``; configuration ``i`` uses draw ``i`` at every node (zip, not product).
``per_sample`` (option b)
    ``C = n_mc``; MC sample ``s`` gets its own configuration of draws, chosen at random
    (balanced), so the MCMC dimension is folded into the MC sample dimension.
``moment`` (option c)
    No configuration dimension. Each node's ``M``-component Gaussian mixture is
    collapsed to one Gaussian with the mixture mean and covariance.
``point`` (option d)
    ``C = 1``; the element-wise median of each hyperparameter over the draws.
``outer`` (option e)
    ``C = M ** K``: every combination of draws. Exact for the given draws, but only
    feasible for small DAGs.

All options use fixed standard normal base samples, so the samples are a deterministic,
differentiable function of ``X`` (the reparameterization trick), and an acquisition
function built on them can be optimized with L-BFGS-B like any BoTorch MC acquisition.
"""

from __future__ import annotations

import copy
import math
from typing import Sequence

import torch
from botorch.acquisition import AcquisitionFunction
from botorch.models.fully_bayesian import MCMC_DIM, SaasFullyBayesianSingleTaskGP
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.models.model import Model
from botorch.models.transforms.input import Normalize
from botorch.models.transforms.outcome import Standardize
from botorch.posteriors.ensemble import EnsemblePosterior
from botorch.sampling import MCSampler
from botorch.utils.safe_math import fatmax, log_fatplus, logmeanexp
from botorch.utils.transforms import concatenate_pending_points, t_batch_mode_transform
from linear_operator.utils.cholesky import psd_safe_cholesky
from torch import Tensor

from benchmarks.partial_kgfn.dag import DAG

MODES = ("aligned", "per_sample", "moment", "point", "outer")
CONFIG_MODES = ("aligned", "per_sample", "point", "outer")

# ---------------------------------------------------------------------------
# Fitting and re-indexing fully Bayesian node models
# ---------------------------------------------------------------------------


def fit_saas_node(
    train_X: Tensor,
    train_Y: Tensor,
    warmup_steps: int = 64,
    num_samples: int = 64,
    thinning: int = 4,
    seed: int | None = None,
) -> SaasFullyBayesianSingleTaskGP:
    """Fit a ``SaasFullyBayesianSingleTaskGP`` with NUTS (``num_samples // thinning`` draws).

    Inputs are normalized and outputs standardized inside the model, as BoTorch's
    fully Bayesian GPs expect unit-cube inputs and standardized outputs.
    """
    from botorch.fit import fit_fully_bayesian_model_nuts

    if seed is not None:
        torch.manual_seed(seed)
    model = SaasFullyBayesianSingleTaskGP(
        train_X=train_X,
        train_Y=train_Y,
        input_transform=Normalize(d=train_X.shape[-1]),
        outcome_transform=Standardize(m=1),
    )
    fit_fully_bayesian_model_nuts(
        model,
        warmup_steps=warmup_steps,
        num_samples=num_samples,
        thinning=thinning,
        disable_progbar=True,
    )
    model.eval()
    return model


def get_mcmc_samples(model: SaasFullyBayesianSingleTaskGP) -> dict[str, Tensor]:
    """Read the per-draw hyperparameters back out of a fitted fully Bayesian GP.

    Returns the dict layout that ``PyroModel.load_mcmc_samples`` takes: ``mean``,
    ``outputscale`` and ``noise`` of shape ``M`` and ``lengthscale`` of shape ``M x d``.
    """
    covar = model.covar_module
    samples = {
        "mean": model.mean_module.constant.detach().clone().reshape(-1),
        "lengthscale": covar.base_kernel.lengthscale.detach().clone().squeeze(-2),
        "noise": model.likelihood.noise.detach().clone().reshape(len(covar.outputscale), -1)[:, 0],
        "outputscale": covar.outputscale.detach().clone().reshape(-1),
    }
    return samples


def model_from_mcmc_samples(
    model: SaasFullyBayesianSingleTaskGP, mcmc_samples: dict[str, Tensor]
) -> SaasFullyBayesianSingleTaskGP:
    """Copy ``model`` (training data and transforms) and load other hyperparameter draws."""
    new = copy.deepcopy(model)
    new.train()  # clears the modules; ``reset=True``
    new.load_mcmc_samples(mcmc_samples)
    new.eval()
    new.prediction_strategy = None  # drop caches computed for the old draws
    return new


def subset_draws(model: SaasFullyBayesianSingleTaskGP, idx: Tensor) -> SaasFullyBayesianSingleTaskGP:
    """Return a copy of ``model`` whose batch dimension ``c`` holds draw ``idx[c]``.

    ``idx`` may repeat draws, so this builds the configuration models for every option:
    ``arange(M)`` (aligned), a cartesian-product column (outer), or random draws
    (per_sample).
    """
    samples = get_mcmc_samples(model)
    idx = idx.to(torch.long)
    return model_from_mcmc_samples(model, {k: v[idx] for k, v in samples.items()})


def point_estimate_model(
    model: SaasFullyBayesianSingleTaskGP, how: str = "median"
) -> SaasFullyBayesianSingleTaskGP:
    """Option (d): one GP with the element-wise median (or mean) of the draws.

    The returned model keeps a batch dimension of size 1, so it plugs into the same
    configuration code path as the other options.
    """
    samples = get_mcmc_samples(model)
    if how == "median":
        reduced = {k: v.median(dim=0, keepdim=True).values for k, v in samples.items()}
    elif how == "mean":
        reduced = {k: v.mean(dim=0, keepdim=True) for k, v in samples.items()}
    else:
        raise ValueError(f"Unknown point estimate {how!r}")
    return model_from_mcmc_samples(model, reduced)


def synthetic_saas_model(
    train_X: Tensor,
    train_Y: Tensor,
    num_draws: int,
    seed: int = 0,
    spread: float = 0.5,
) -> SaasFullyBayesianSingleTaskGP:
    """A ``SaasFullyBayesianSingleTaskGP`` loaded with synthetic hyperparameter draws.

    Skips NUTS: draws log-normal lengthscales and outputscales around plausible values.
    Used for fast unit tests and for the runtime/memory scaling study, where the
    values of the hyperparameters do not matter, only how many there are.
    """
    g = torch.Generator().manual_seed(seed)
    d = train_X.shape[-1]
    tk = {"dtype": train_X.dtype}
    model = SaasFullyBayesianSingleTaskGP(
        train_X=train_X,
        train_Y=train_Y,
        input_transform=Normalize(d=d),
        outcome_transform=Standardize(m=1),
    )
    samples = {
        "mean": 0.1 * torch.randn(num_draws, generator=g, **tk),
        "lengthscale": (0.5 * torch.exp(spread * torch.randn(num_draws, d, generator=g, **tk))),
        "noise": 1e-3 * torch.exp(spread * torch.randn(num_draws, generator=g, **tk)),
        "outputscale": torch.exp(spread * torch.randn(num_draws, generator=g, **tk)),
    }
    model.load_mcmc_samples(samples)
    model.eval()
    return model


def fantasize_fully_bayesian(
    model: SaasFullyBayesianSingleTaskGP,
    X: Tensor,
    sampler: MCSampler,
    observation_noise: bool = True,
) -> SaasFullyBayesianSingleTaskGP:
    """``fantasize`` for a fully Bayesian GP, which BoTorch 0.17.2 does not provide.

    ``SaasFullyBayesianSingleTaskGP`` is not a ``FantasizeMixin``, and calling the
    unbound ``FantasizeMixin.fantasize`` fails: the fantasies come back as
    ``F x b x M x q x 1`` and ``condition_on_observations`` tiles ``X`` (``b x q x d``)
    with ``X.repeat``, which multiplies ``b`` by ``M`` instead of adding a draw
    dimension (see ``mcmc_shapes_probe.py``, section D). Here ``X`` gets the draw
    dimension explicitly, so draw ``m`` is conditioned on the fantasies sampled from
    draw ``m``. The result has training inputs ``F x b x M x (n + q) x d``; its
    posterior at ``b x q' x d`` is ``F x b x M x q' x 1``.

    Args:
        model: a fitted fully Bayesian GP (batch shape ``M``), or a configuration model
            from ``subset_draws`` (batch shape ``C``).
        X: ``b x q x d`` (or ``q x d``) points in the model's raw input space.
        sampler: draws the ``F`` fantasies; fixed base samples make it deterministic.
        observation_noise: sample noisy fantasies (``True``, as ``FantasizeMixin``).
    """
    post = model.posterior(X, observation_noise=observation_noise)
    Y = sampler(post)  # F x b x M x q x 1
    X_rep = X.unsqueeze(MCMC_DIM).expand(Y.shape[:-1] + X.shape[-1:])
    return model.condition_on_observations(X=X_rep, Y=Y)


def num_draws(model: Model) -> int:
    """Number of MCMC draws (batch size) of a fully Bayesian node model."""
    return int(model.batch_shape[0]) if len(model.batch_shape) else 1


def balanced_draw_indices(n: int, M: int, generator: torch.Generator) -> Tensor:
    """``n`` draw indices in ``[0, M)`` that use every draw equally often (+-1), shuffled."""
    reps = math.ceil(n / M)
    idx = torch.arange(M).repeat(reps)[:n]
    return idx[torch.randperm(n, generator=generator)]


def configuration_indices(
    mode: str,
    draws_per_node: Sequence[int],
    n_mc: int | None = None,
    seed: int = 0,
) -> Tensor | None:
    """``C x K`` long tensor: the draw that configuration ``c`` uses at node ``k``.

    ``None`` for the ``moment`` mode, which has no configuration dimension.
    """
    K = len(draws_per_node)
    if mode == "aligned":
        M = draws_per_node[0]
        if any(m != M for m in draws_per_node):
            raise ValueError("aligned mode needs the same number of draws at every node")
        return torch.arange(M).unsqueeze(-1).expand(M, K).clone()
    if mode == "outer":
        grids = [torch.arange(m) for m in draws_per_node]
        return torch.cartesian_prod(*grids).reshape(-1, K)
    if mode == "per_sample":
        if n_mc is None:
            raise ValueError("per_sample mode needs n_mc")
        g = torch.Generator().manual_seed(seed)
        cols = [balanced_draw_indices(n_mc, m, g) for m in draws_per_node]
        return torch.stack(cols, dim=-1)
    if mode == "point":
        return torch.zeros(1, K, dtype=torch.long)
    if mode == "moment":
        return None
    raise ValueError(f"Unknown mode {mode!r}; expected one of {MODES}")


# ---------------------------------------------------------------------------
# Propagating samples through the DAG
# ---------------------------------------------------------------------------


def topological_order(dag: DAG) -> list[int]:
    order: list[int] = []
    done = [False] * dag.get_n_nodes()
    while not all(done):
        progressed = False
        for k in range(dag.get_n_nodes()):
            if not done[k] and all(done[j] for j in dag.get_parent_nodes(k)):
                order.append(k)
                done[k] = True
                progressed = True
        if not progressed:
            raise ValueError("DAG has a cycle")
    return order


def batched_mean_chol(model: Model, X: Tensor) -> tuple[Tensor, Tensor]:
    """Mean ``(...) x q`` and Cholesky factor ``(...) x q x q`` of a batched GP at ``X``.

    Calls ``BatchedMultiOutputGPyTorchModel.posterior`` directly, which skips the
    ``X.unsqueeze(MCMC_DIM)`` that the fully Bayesian ``posterior`` adds. The model's
    batch dimension(s) then broadcast against the trailing batch dimensions of ``X``,
    so batch element ``c`` of the model is evaluated on batch element ``c`` of ``X``.
    """
    post = BatchedMultiOutputGPyTorchModel.posterior(model, X)
    mvn = post.distribution
    mean = mvn.mean
    cov = mvn.lazy_covariance_matrix.to_dense()
    return mean, psd_safe_cholesky(cov)


def mixture_mean_chol(model: SaasFullyBayesianSingleTaskGP, X: Tensor) -> tuple[Tensor, Tensor]:
    """Option (c): moment-matched Gaussian of the ``M``-component mixture at ``X``.

    Uses ``GaussianMixturePosterior.mixture_mean`` and ``mixture_covariance_matrix``
    (``botorch/posteriors/fully_bayesian.py``), which average over ``MCMC_DIM``.
    """
    post = model.posterior(X)
    mean = post.mixture_mean[..., 0]
    cov = post.mixture_covariance_matrix
    if hasattr(cov, "to_dense"):
        cov = cov.to_dense()
    return mean, psd_safe_cholesky(cov)


def propagate(
    node_models: Sequence[Model],
    dag: DAG,
    active_input_indices: Sequence[Sequence[int]],
    X: Tensor,
    base_samples: Tensor,
    model_batch_ndim: int,
    moment: bool = False,
) -> Tensor:
    """Push reparameterized samples through the DAG.

    Args:
        node_models: one model per node. For configuration modes each has batch shape
            ``B`` (``model_batch_ndim = len(B)``); for ``moment`` they are the fully
            Bayesian models themselves and ``model_batch_ndim`` must be 0.
        X: ``batch x q x d`` network inputs.
        base_samples: ``n_mc x batch x B' x q x K`` standard normals, where ``B'``
            broadcasts to ``B`` (ones to share base samples across configurations).
        moment: use the moment-matched mixture at each node (option c).

    Returns:
        ``n_mc x batch x B x q x K`` samples of every node's output.
    """
    K = dag.get_n_nodes()
    pad = (1,) * model_batch_ndim
    outs: list[Tensor | None] = [None] * K
    for k in topological_order(dag):
        x_act = X[..., list(active_input_indices[k])]
        x_act = x_act.reshape(x_act.shape[:-2] + pad + x_act.shape[-2:])
        parents = dag.get_parent_nodes(k)
        if parents:
            par = torch.stack([outs[j] for j in parents], dim=-1)
            if x_act.shape[-1] > 0:
                x_act = x_act.expand(par.shape[:-1] + x_act.shape[-1:])
                x_in = torch.cat([x_act, par], dim=-1)
            else:
                x_in = par
        else:
            x_in = x_act
        if moment:
            mean, L = mixture_mean_chol(node_models[k], x_in)
        else:
            mean, L = batched_mean_chol(node_models[k], x_in)
        z = base_samples[..., k]
        outs[k] = mean + (L @ z.unsqueeze(-1)).squeeze(-1)
    return torch.stack(outs, dim=-1)


def mean_propagate(
    node_models: Sequence[Model],
    dag: DAG,
    active_input_indices: Sequence[Sequence[int]],
    X: Tensor,
    model_batch_ndim: int,
) -> Tensor:
    """Plug-in posterior means through the DAG, per configuration.

    ``X`` is ``batch x q x d``; returns ``batch x B x q x K``. This is the cheap inner
    value used by the repo's p-KGFN port (``_network_posterior_mean``), extended to keep
    the configuration dimension.
    """
    K = dag.get_n_nodes()
    pad = (1,) * model_batch_ndim
    outs: list[Tensor | None] = [None] * K
    for k in topological_order(dag):
        x_act = X[..., list(active_input_indices[k])]
        x_act = x_act.reshape(x_act.shape[:-2] + pad + x_act.shape[-2:])
        parents = dag.get_parent_nodes(k)
        if parents:
            par = torch.stack([outs[j] for j in parents], dim=-1)
            if x_act.shape[-1] > 0:
                x_act = x_act.expand(par.shape[:-1] + x_act.shape[-1:])
                x_in = torch.cat([x_act, par], dim=-1)
            else:
                x_in = par
        else:
            x_in = x_act
        post = BatchedMultiOutputGPyTorchModel.posterior(node_models[k], x_in)
        outs[k] = post.mean[..., 0]
    return torch.stack(outs, dim=-1)


class FullyBayesianNetwork(torch.nn.Module):
    """A function network of fully Bayesian node GPs with a chosen MCMC handling.

    ``samples(X, base_samples)`` returns ``n_mc x batch x C x q x K`` (``C = 1`` for
    ``moment`` and ``point``). For ``per_sample`` the MC samples are folded into ``C``:
    the result is ``1 x batch x n_mc x q x K``, and ``base_samples`` must have
    ``n_mc`` equal to the number of configurations.
    """

    def __init__(
        self,
        node_models: Sequence[SaasFullyBayesianSingleTaskGP],
        dag: DAG,
        active_input_indices: Sequence[Sequence[int]],
        mode: str = "aligned",
        n_mc: int | None = None,
        seed: int = 0,
        config_index: Tensor | None = None,
        max_configs: int = 2**17,
    ) -> None:
        super().__init__()
        if mode not in MODES:
            raise ValueError(f"Unknown mode {mode!r}; expected one of {MODES}")
        self.fb_models = list(node_models)
        self.dag = dag
        self.active_input_indices = [list(a) for a in active_input_indices]
        self.mode = mode
        self.n_nodes = dag.get_n_nodes()
        self.draws_per_node = [num_draws(m) for m in self.fb_models]
        if config_index is None:
            config_index = configuration_indices(mode, self.draws_per_node, n_mc=n_mc, seed=seed)
        self.config_index = config_index
        if mode == "moment":
            self.node_models = self.fb_models
            self.num_configs = 1
        elif mode == "point":
            self.node_models = [point_estimate_model(m) for m in self.fb_models]
            self.num_configs = 1
        elif mode == "aligned" and config_index is not None and torch.equal(
            config_index[:, 0], torch.arange(self.draws_per_node[0])
        ) and all(torch.equal(config_index[:, k], config_index[:, 0]) for k in range(self.n_nodes)):
            self.node_models = self.fb_models  # identity re-indexing: reuse the fitted models
            self.num_configs = config_index.shape[0]
        else:
            if config_index.shape[0] > max_configs:
                raise MemoryError(
                    f"{config_index.shape[0]} configurations exceed max_configs={max_configs}"
                )
            self.node_models = [
                subset_draws(m, config_index[:, k]) for k, m in enumerate(self.fb_models)
            ]
            self.num_configs = config_index.shape[0]

    @property
    def folded(self) -> bool:
        return self.mode == "per_sample"

    def samples(self, X: Tensor, base_samples: Tensor) -> Tensor:
        """Network samples. ``base_samples``: ``n_mc x batch(or 1) x q x K``."""
        if self.mode == "moment":
            s = propagate(self.node_models, self.dag, self.active_input_indices, X,
                          base_samples, model_batch_ndim=0, moment=True)
            return s.unsqueeze(-3)
        if self.folded:
            if base_samples.shape[0] != self.num_configs:
                raise ValueError(
                    f"per_sample needs n_mc == num_configs ({self.num_configs}), "
                    f"got {base_samples.shape[0]}"
                )
            z = base_samples.movedim(0, -3).unsqueeze(0)  # 1 x batch x C x q x K
        else:
            z = base_samples.unsqueeze(-3)  # n_mc x batch x 1 x q x K (shared over C)
        return propagate(self.node_models, self.dag, self.active_input_indices, X,
                         z, model_batch_ndim=1)

    def final_samples(self, X: Tensor, base_samples: Tensor) -> Tensor:
        """Final-node samples flattened to ``N x batch x q`` with equal weights."""
        s = self.samples(X, base_samples)[..., -1]  # n x batch x C x q
        s = s.movedim(-2, 1)  # n x C x batch x q
        return s.reshape(-1, *s.shape[2:])

    def posterior_mean(self, X: Tensor, base_samples: Tensor) -> Tensor:
        """MC estimate of the mixture posterior mean of the final node, ``batch x q``."""
        return self.final_samples(X, base_samples).mean(dim=0)

    def posterior(self, X: Tensor, n_mc: int = 128, seed: int = 0) -> EnsemblePosterior:
        """The final node's posterior at each point of ``X`` (``(b) x n x d``), as samples.

        Every point is sampled on its own with ``n_mc`` fixed base samples (shared over
        points) under every configuration, so the result's ``mean`` (``(b) x n x 1``) is
        the MC estimate of the mixture posterior mean at each point, with equal weights.
        The samples are not a joint draw over the ``n`` points. This is what BoTorch's
        ``sample_points_around_best`` needs to rank ``X_baseline``
        (``acq_function.model.posterior(X).mean``, ``optim/initializers.py:1185-1196`` at
        v0.17.2); see ``NetworkQLogEI``'s ``X_baseline``.
        """
        shape = X.shape[:-1]  # (b) x n
        Xf = X.reshape(-1, 1, X.shape[-1])  # N x 1 x d: one t-batch per point
        n = self.num_configs if self.folded else n_mc
        z = draw_base_samples(n, 1, self.n_nodes, seed=seed, dtype=X.dtype)
        f = self.samples(Xf, z)[..., 0, -1]  # n x N x C
        f = f.movedim(1, -1).reshape(-1, *shape)  # (n * C) x (b) x n
        return EnsemblePosterior(f.movedim(0, -2).unsqueeze(-1))  # (b) x s x n x 1


def draw_base_samples(n_mc: int, q: int, n_nodes: int, seed: int = 0, sobol: bool = True,
                      dtype: torch.dtype = torch.double) -> Tensor:
    """Fixed ``n_mc x 1 x q x K`` N(0, 1) base samples (scrambled Sobol by default)."""
    if sobol:
        from botorch.utils.sampling import draw_sobol_normal_samples

        z = draw_sobol_normal_samples(d=q * n_nodes, n=n_mc, dtype=dtype, seed=seed)
    else:
        g = torch.Generator().manual_seed(seed)
        z = torch.randn(n_mc, q * n_nodes, generator=g, dtype=dtype)
    return z.reshape(n_mc, 1, q, n_nodes)


# ---------------------------------------------------------------------------
# Acquisition functions on top of the network samples
# ---------------------------------------------------------------------------


class NetworkQLogEI(AcquisitionFunction):
    """qLogEI for a fully Bayesian function network, with MC pending points.

    The utility is computed per (MC sample, configuration) and then averaged over
    both, the same way ``SampleReducingMCAcquisitionFunction`` averages over the
    ensemble dimension of a SAAS model (``sample_dim + (-1,)`` in
    ``botorch/acquisition/monte_carlo.py``). Base samples are fixed at construction
    for each total number of points, so the value is deterministic in ``X``.
    ``X_pending`` is appended to every candidate batch (``concatenate_pending_points``),
    so pending points are sampled jointly with the candidates: BoTorch's sequential
    greedy batch construction, with no fantasy models.

    ``X_baseline`` (``n x d``, raw inputs: the observed design points) is read only by
    BoTorch's ``sample_around_best`` (``optimize_acqf(..., options={"sample_around_best":
    True})``). ``get_X_baseline`` looks for ``X_baseline`` on the acquisition function and
    then for the model's training inputs (``optim/utils/acquisition_utils.py:129-169`` at
    v0.17.2), and a ``FullyBayesianNetwork`` has none, so without it BoTorch warns "Failed
    to extract X_baseline." and adds no points. With it, ``sample_points_around_best``
    ranks the points by the network's posterior mean (``FullyBayesianNetwork.posterior``)
    and adds ``raw_samples`` truncated-normal perturbations of the best 5% of them (at
    least one; ``optim/initializers.py:1157-1260``) to the Sobol raw samples, with the
    standard deviation ``sample_around_best_sigma`` (default 1e-3) in units of the box
    width. The pending points are not perturbed.
    """

    def __init__(
        self,
        network: FullyBayesianNetwork,
        best_f: float | Tensor,
        n_mc: int = 128,
        seed: int = 0,
        X_pending: Tensor | None = None,
        tau_max: float = 1e-2,
        tau_relu: float = 1e-6,
        log: bool = True,
        X_baseline: Tensor | None = None,
    ) -> None:
        super().__init__(model=network)  # type: ignore[arg-type]
        self.network = network
        self.register_buffer("best_f", torch.as_tensor(best_f, dtype=torch.double))
        if X_baseline is not None:
            self.register_buffer("X_baseline", X_baseline.detach().clone())
        self.n_mc = network.num_configs if network.folded else n_mc
        self.seed = seed
        self.tau_max = tau_max
        self.tau_relu = tau_relu
        self.log = log
        self._base: dict[int, Tensor] = {}
        self.set_X_pending(X_pending)

    def base_samples(self, q: int) -> Tensor:
        if q not in self._base:
            self._base[q] = draw_base_samples(self.n_mc, q, self.network.n_nodes, seed=self.seed)
        return self._base[q]

    @concatenate_pending_points
    @t_batch_mode_transform()
    def forward(self, X: Tensor) -> Tensor:
        z = self.base_samples(X.shape[-2])
        f = self.network.samples(X, z)[..., -1]  # n x batch x C x q
        if self.log:
            # as in qLogExpectedImprovement: log improvement per point, then a smooth
            # max over the q points in log space (a relative error of at most q**tau_max).
            # The step 3 runs in results/mcmc_batch used an earlier version that smoothed
            # the max in output units, which adds up to tau_max * log(q) to the improvement
            # and so rewards a candidate whose value is close to a pending point's.
            log_imp = log_fatplus(f - self.best_f, tau=self.tau_relu)  # n x batch x C x q
            log_imp = fatmax(log_imp, dim=-1, tau=self.tau_max)  # n x batch x C
            log_imp = log_imp.movedim(-1, 1)  # n x C x batch
            return logmeanexp(log_imp.reshape(-1, *log_imp.shape[2:]), dim=0)
        imp = (f.max(dim=-1).values - self.best_f).clamp_min(0)
        return imp.movedim(-1, 1).reshape(-1, imp.shape[1]).mean(dim=0)


def network_qei_value(
    network: FullyBayesianNetwork, X: Tensor, best_f: float, base_samples: Tensor
) -> Tensor:
    """Plain (non-log) qEI per t-batch of ``X`` (``batch x q x d``)."""
    f = network.samples(X, base_samples)[..., -1]
    imp = (f.max(dim=-1).values - best_f).clamp_min(0)  # n x batch x C
    return imp.mean(dim=(0, 2))


# ---------------------------------------------------------------------------
# Fantasy networks (batches built with fantasy models, and pKGFN)
# ---------------------------------------------------------------------------


def config_batch_shape(model: Model) -> torch.Size:
    """True batch shape of a (possibly conditioned) configuration model: ``S x C``.

    ``AbstractFullyBayesianSingleTaskGP.batch_shape`` always reports the number of
    draws (``fully_bayesian.py:907-911``), even after ``condition_on_observations`` has
    added fantasy batch dimensions, so read the batch shape off the training inputs.
    """
    C = torch.Size([num_draws(model)])
    return torch.broadcast_shapes(model.train_inputs[0].shape[:-2], C)


# Noise variance (in the model's standardized output units) given to noise-free
# fantasies: a jitter, 100 times below the floor of BoTorch's inferred noise
# (``MIN_INFERRED_NOISE_LEVEL`` = 1e-4), so a fantasy network passes through its fantasies.
FANTASY_NOISE = 1e-6


def condition_noiseless(model: Model, X: Tensor, Y: Tensor, noise: float = FANTASY_NOISE) -> Model:
    """Condition a GP on observations ``Y`` at ``X`` that carry no observation noise.

    The training points keep the noise the model was fitted with (each draw its own);
    the new points get the variance ``noise`` (standardized units), so the conditioned
    posterior passes through ``Y`` at ``X`` (to about ``noise`` over the predictive
    variance there).

    ``model.condition_on_observations(X, Y, noise=...)`` alone does not do this for a
    homoskedastic ``GaussianLikelihood`` in GPyTorch 1.15.2. ``get_fantasy_strategy``
    computes the updated mean cache with ``noise`` but stores it under the cache key
    ``("mean_cache", ())`` (``exact_prediction_strategies.py:260``), while predictions
    read ``_mean_cache(nan_policy)``, keyed ``("mean_cache", ("ignore",))``
    (``:272-277``). The update is never read, and the mean cache is recomputed from the
    fantasy likelihood, a copy of the homoskedastic likelihood
    (``likelihood.py:57-58``) that applies the fitted noise to every point and has
    nowhere to keep ``noise``. The covariance cache is keyed ``("covar_cache", ())`` and
    does use ``noise``. So the variance at ``X`` collapses while the mean stays the
    posterior mean with the fitted noise at the new points, which misses ``Y`` by an
    amount that grows with the fitted noise.

    Here the conditioned model gets a ``FixedNoiseGaussianLikelihood`` with one noise
    per training point (the fitted noise for the old points, ``noise`` for the new
    ones), and both caches are rebuilt from it. The returned model is meant for
    noise-free posteriors (``observation_noise=False``), which is all the network
    code uses.

    Args:
        model: a GP in eval mode, e.g. a SAAS node model with batch shape ``C`` or a
            configuration model from ``subset_draws``.
        X: ``batch x p x d`` raw inputs; ``batch`` must broadcast with the model's.
        Y: ``batch x p x 1`` observations in the model's original output units.
        noise: variance of the new observations in standardized units.
    """
    from gpytorch.likelihoods import FixedNoiseGaussianLikelihood

    if getattr(model, "prediction_strategy", None) is None:
        # GPyTorch conditions through the cached prediction strategy; build it first
        with torch.no_grad():
            BatchedMultiOutputGPyTorchModel.posterior(model, X[..., :1, :])
    fitted = model.likelihood.noise.detach()  # (batch) x 1, or (batch) x n for fixed noise
    fm = model.condition_on_observations(X=X, Y=Y, noise=torch.full_like(Y, noise))
    batch, n_all = fm.train_targets.shape[:-1], fm.train_targets.shape[-1]
    p = Y.shape[-2]
    n = n_all - p
    if fitted.shape[-1] != n:
        fitted = fitted.expand(fitted.shape[:-1] + (n,))
    per_point = torch.cat([fitted.expand(batch + (n,)),
                           torch.full(batch + (p,), noise, dtype=fitted.dtype)], dim=-1)
    fm.likelihood = FixedNoiseGaussianLikelihood(noise=per_point)
    fm.prediction_strategy = None  # rebuild the mean and covariance caches with it
    with torch.no_grad():
        BatchedMultiOutputGPyTorchModel.posterior(fm, X)
    return fm


def fantasize_network(
    node_models: Sequence[Model],
    dag: DAG,
    active_input_indices: Sequence[Sequence[int]],
    X_pending: Tensor,
    num_fantasies: int,
    seed: int = 0,
    noise: float | None = FANTASY_NOISE,
) -> tuple[list[Model], Tensor]:
    """Condition every node of a configuration network on joint fantasies at ``X_pending``.

    The network is sampled jointly at the ``p`` pending points (``p x d``), with fixed
    base samples, separately under each configuration ``c`` (so fantasy ``f`` of
    configuration ``c`` is a draw from the GP network with hyperparameters ``c``).
    Node ``k`` of configuration ``c`` is then conditioned on its own fantasized inputs
    (the pending points' active inputs and the parents' fantasized outputs) and
    outputs. Returns the conditioned models (batch ``F x C``) and the fantasized node
    values ``F x C x p x K``. This is what a fantasy-model batch method conditions on;
    ``NetworkQLogEI`` with ``X_pending`` samples the same points jointly instead.

    The fantasies are noise-free network values, the same random variables that
    ``NetworkQLogEI`` samples at pending points, so every node is conditioned on them
    without noise (``condition_noiseless``) and each fantasy network passes through its
    fantasy. Then, by the tower property, ``qEI([x, X_pending])`` minus the fantasy
    networks' EI at ``x`` (each with incumbent ``max(best_f, fantasized outputs)``) is
    ``qEI(X_pending)`` at every ``x``, including next to a pending point.

    ``noise=None`` reproduces the runs recorded before this fix: each node is
    conditioned with its fitted noise (up to 0.3 at Manu's root nodes, in standardized
    units), so the fantasy networks miss their fantasies and keep a spurious
    improvement next to the pending points.
    """
    K = dag.get_n_nodes()
    p = X_pending.shape[-2]
    z = draw_base_samples(num_fantasies, p, K, seed=seed, dtype=X_pending.dtype)
    with torch.no_grad():
        s = propagate(node_models, dag, active_input_indices, X_pending.unsqueeze(0),
                      z.unsqueeze(-3), model_batch_ndim=1)[:, 0]  # F x C x p x K
        F, C = s.shape[:2]
        out = []
        for k in range(K):
            aii = list(active_input_indices[k])
            x_in = X_pending[..., aii].expand(F, C, p, len(aii))
            parents = dag.get_parent_nodes(k)
            if parents:
                x_in = torch.cat([x_in, s[..., parents]], dim=-1)
            if noise is None:
                out.append(node_models[k].condition_on_observations(X=x_in, Y=s[..., [k]]))
            else:
                out.append(condition_noiseless(node_models[k], x_in, s[..., [k]], noise=noise))
    return out, s


class FantasyNetworkLogEI(AcquisitionFunction):
    """q = 1 LogEI averaged over fantasy networks (the fantasy-model batch method).

    ``node_models`` have batch ``F x C`` (from ``fantasize_network``) and ``best_f`` is
    ``F x C``: the incumbent of each fantasy network, ``max(best_f, fantasized final
    outputs)``. The log-improvement is averaged over MC samples, fantasies and
    configurations with ``logmeanexp``, so it is the log of the mean improvement.

    Not for BoTorch's ``sample_around_best``: this acquisition's ``model`` is the first
    node's GP, so ``get_X_baseline`` would return that node's inputs. Use
    ``greedy_batch_local_starts`` for fantasy models.
    """

    def __init__(
        self,
        node_models: Sequence[Model],
        dag: DAG,
        active_input_indices: Sequence[Sequence[int]],
        best_f: Tensor,
        n_mc: int = 64,
        seed: int = 0,
        tau_relu: float = 1e-6,
    ) -> None:
        super().__init__(model=node_models[0])  # type: ignore[arg-type]
        self.node_models = list(node_models)
        self.dag = dag
        self.active_input_indices = [list(a) for a in active_input_indices]
        self.register_buffer("best_f", best_f)
        self.n_mc = n_mc
        self.tau_relu = tau_relu
        K = dag.get_n_nodes()
        z = draw_base_samples(n_mc, 1, K, seed=seed, dtype=best_f.dtype)  # n x 1 x 1 x K
        self.register_buffer("z", z.reshape(n_mc, 1, 1, 1, 1, K))

    @t_batch_mode_transform(expected_q=1)
    def forward(self, X: Tensor) -> Tensor:
        s = propagate(self.node_models, self.dag, self.active_input_indices, X, self.z,
                      model_batch_ndim=2)  # n x b x F x C x 1 x K
        f = s[..., 0, -1]  # n x b x F x C
        log_imp = log_fatplus(f - self.best_f, tau=self.tau_relu)
        log_imp = log_imp.movedim(1, 0).reshape(X.shape[0], -1)
        return logmeanexp(log_imp, dim=-1)


def mixture_fantasy_condition(
    model: Model,
    P: Tensor,
    z: Tensor,
    config_of_fantasy: Tensor,
    extra_dims: int = 0,
    return_loglik: bool = False,
) -> Model | tuple[Model, Tensor]:
    """Condition every configuration of ``model`` on the same mixture fantasies at ``P``.

    Fantasy ``f`` is an observation drawn from configuration ``config_of_fantasy[f]``
    (the predictive with observation noise, jointly over the ``n`` points of ``P``,
    with the standard normals ``z[f]``). All ``C`` configurations are then conditioned
    on that same observation, so the fantasy posterior mean of fantasy ``f`` is the
    mixture over configurations of one coherent update. This is the knowledge-gradient
    fantasy for a fully Bayesian model (hyperparameter weights are not updated by the
    fantasy). It differs from ``fantasize_fully_bayesian``, which conditions draw ``m``
    on a fantasy drawn from draw ``m``.

    Args:
        model: a configuration model with batch ``S x C`` (see ``config_batch_shape``).
        P: ``B x n x d`` raw inputs (``B`` may be empty, e.g. candidates).
        z: ``F x n`` standard normals.
        config_of_fantasy: ``F`` configuration indices.
        extra_dims: singleton dims to insert between ``F`` and ``S``, to align the
            result with models that carry more fantasy dimensions.
        return_loglik: also return the log predictive density of each fantasy under
            each configuration, ``B x F x S x C`` (with ``extra_dims`` singleton dims after
            ``F``): the weights that make the mixture posterior mean a martingale under the
            fantasies (``softmax`` over ``C``; issue 464's pKGFN on the LPBF network).

    Returns:
        A model with batch ``B x F x (1,) * extra_dims x S x C`` (and the log densities).
    """
    batch = config_batch_shape(model)
    S, C = batch[:-1], batch[-1]
    B = P.shape[:-2]
    n, d = P.shape[-2:]
    F = z.shape[0]
    Pv = P.reshape(B + (1,) * len(batch) + (n, d))
    post = BatchedMultiOutputGPyTorchModel.posterior(model, Pv, observation_noise=True)
    mean = post.mean[..., 0]  # B x S x C x n
    cov = post.distribution.lazy_covariance_matrix.to_dense()
    L = psd_safe_cholesky(cov)  # B x S x C x n x n
    mean_f = mean.index_select(-2, config_of_fantasy)  # B x S x F x n
    L_f = L.index_select(-3, config_of_fantasy)  # B x S x F x n x n
    y = mean_f + (L_f @ z.unsqueeze(-1)).squeeze(-1)  # B x S x F x n
    if return_loglik:
        # log N(y_f; mean_c, L_c L_c^T) for every fantasy f and configuration c
        diff = y.unsqueeze(-2) - mean.unsqueeze(-3)  # B x S x F x C x n
        sol = torch.linalg.solve_triangular(L.unsqueeze(-4), diff.unsqueeze(-1), upper=False)[..., 0]
        logdet = L.diagonal(dim1=-2, dim2=-1).log().sum(-1)  # B x S x C
        ll = -0.5 * sol.pow(2).sum(-1) - logdet.unsqueeze(-2) - 0.5 * n * math.log(2 * math.pi)
        ll = ll.movedim(-2, len(B))  # B x F x S x C
        ll = ll.reshape(B + (F,) + (1,) * extra_dims + S + (C,))
    y = y.movedim(-2, len(B))  # B x F x S x n
    y = y.reshape(B + (F,) + (1,) * extra_dims + S + (1, n))
    shape = B + (F,) + (1,) * extra_dims + S + (C, n)
    Y_cond = y.expand(shape).unsqueeze(-1)
    X_cond = P.reshape(B + (1,) * (1 + extra_dims + len(S) + 1) + (n, d)).expand(shape + (d,))
    fm = model.condition_on_observations(X=X_cond, Y=Y_cond)
    return (fm, ll) if return_loglik else fm


def propagate_mean(
    node_models: Sequence[Model],
    dag: DAG,
    active_input_indices: Sequence[Sequence[int]],
    X: Tensor,
    batch_ndim: int,
    marginal: bool = False,
) -> Tensor:
    """Plug-in posterior means through the DAG for models with different batch shapes.

    ``X`` is ``G x d``. Every model's batch (``... x C``) is right-aligned against
    ``batch_ndim`` leading dimensions, and parents' outputs are broadcast before they
    are stacked, so conditioned and unconditioned nodes mix freely. Returns
    ``batch x G x K`` with the configuration dimension last in ``batch``.

    ``marginal=True`` evaluates the ``G`` points as a leading batch of single points
    (``G x batch x 1 x d``) instead of one joint set, so GPyTorch never builds their
    ``G x G`` prior covariance, which it does even for the mean (5 times faster on the LPBF
    network's inner maximum, issue 464). The means are the same up to rounding; ``False``,
    the default, keeps the operations every earlier run used.
    """
    K = dag.get_n_nodes()
    outs: list[Tensor | None] = [None] * K
    for k in topological_order(dag):
        aii = list(active_input_indices[k])
        x_act = X[..., aii].reshape((1,) * batch_ndim + (X.shape[-2], len(aii)))
        parents = dag.get_parent_nodes(k)
        if parents:
            par = torch.stack(torch.broadcast_tensors(*[outs[j] for j in parents]), dim=-1)
            x_in = torch.cat([x_act.expand(par.shape[:-1] + (len(aii),)), par], dim=-1)
        else:
            x_in = x_act
        if marginal:
            x1 = x_in.movedim(-2, 0).unsqueeze(-2)  # G x batch x 1 x d
            m = BatchedMultiOutputGPyTorchModel.posterior(node_models[k], x1).mean[..., 0, 0]
            outs[k] = m.movedim(0, -1)
        else:
            outs[k] = BatchedMultiOutputGPyTorchModel.posterior(node_models[k], x_in).mean[..., 0]
    return torch.stack(torch.broadcast_tensors(*outs), dim=-1)


def grid_value(
    node_models: Sequence[Model],
    dag: DAG,
    active_input_indices: Sequence[Sequence[int]],
    X_grid: Tensor,
    batch_ndim: int,
    objective=None,
    marginal: bool = False,
    weights: Tensor | None = None,
) -> Tensor:
    """``max`` over ``X_grid`` of the mixture posterior mean of the final node.

    The mixture mean is the average over the configuration dimension (the last batch
    dimension) of the plug-in network means. Returns the leading batch shape (without
    ``C``). ``objective(m, X_grid)``, if given, maps the plug-in node means ``m``
    (``batch x G x K``) to the value maximized (``batch x G``), per configuration, before
    the average over configurations: the LPBF network's process window, for example
    (``pkgfn_lpbf.py``). ``None`` is the final node, as before. ``weights`` (the batch
    shape, ``... x C``, summing to one over ``C``) replaces the equal weights of the
    configurations; ``marginal`` is ``propagate_mean``'s.
    """
    m = propagate_mean(node_models, dag, active_input_indices, X_grid, batch_ndim, marginal=marginal)
    m = m[..., -1] if objective is None else objective(m, X_grid)
    if weights is None:
        return m.mean(dim=-2).max(dim=-1).values
    return (m * weights.unsqueeze(-1)).sum(dim=-2).max(dim=-1).values


# ---------------------------------------------------------------------------
# Starting points for the later steps of a sequential greedy batch
# ---------------------------------------------------------------------------


def local_raw_samples(
    bounds: Tensor,
    centers: Tensor,
    n_sobol: int = 128,
    n_local: int = 16,
    sd: float = 0.025,
    sobol_seed: int | None = None,
    generator: torch.Generator | None = None,
) -> Tensor:
    """Raw samples for one greedy step: Sobol points plus perturbations of ``centers``.

    Returns ``(n_sobol + n_local * len(centers)) x 1 x d``: ``n_sobol`` scrambled Sobol
    points in ``bounds`` (``2 x d``), then ``n_local`` Gaussian perturbations of each
    center (``len(centers) x d``) with standard deviation ``sd`` times the width of
    ``bounds`` in each dimension (0.05 on ``[-1, 1]``), clamped to ``bounds``.
    """
    from botorch.utils.sampling import draw_sobol_samples

    lo, hi = bounds[0], bounds[1]
    sob = draw_sobol_samples(bounds=bounds, n=n_sobol, q=1, seed=sobol_seed).squeeze(-2)
    eps = torch.randn(centers.shape[0] * n_local, centers.shape[-1], generator=generator,
                      dtype=centers.dtype)
    loc = centers.repeat_interleave(n_local, 0) + eps * (sd * (hi - lo))
    return torch.cat([sob, loc.clamp(lo, hi)]).unsqueeze(-2)


def optimize_from_raw_samples(
    acq: AcquisitionFunction, bounds: Tensor, raw: Tensor, num_restarts: int = 4,
    maxiter: int = 100,
) -> Tensor:
    """Maximize a q = 1 acquisition with L-BFGS-B from the ``num_restarts`` best of
    ``raw`` (``N x 1 x d``); returns the best point found, ``1 x d``."""
    from botorch.generation.gen import gen_candidates_scipy

    with torch.no_grad():
        v = acq(raw)
    starts = raw[v.topk(min(num_restarts, raw.shape[0])).indices]
    Xc, val = gen_candidates_scipy(starts, acq, lower_bounds=bounds[0], upper_bounds=bounds[1],
                                   options={"maxiter": maxiter})
    return Xc[val.argmax()].reshape(1, -1).detach()


def greedy_batch_local_starts(
    acq_for,
    bounds: Tensor,
    q: int,
    X_best: Tensor,
    first: Tensor | None = None,
    local_first: bool = False,
    num_restarts: int = 4,
    raw_samples: int = 128,
    n_local: int = 16,
    sd: float = 0.025,
    seed: int = 0,
    maxiter: int = 100,
) -> Tensor:
    """A sequential greedy q-batch whose later steps start near the best and picked points.

    Late in a run the best next points of a batch tend to lie near the incumbent or the
    points already picked, where a global set of Sobol raw samples rarely lands
    (``orc/RESULTS.md``). So each step after the first adds to its ``raw_samples``
    Sobol points ``n_local`` perturbations (``local_raw_samples``) of each of
    ``X_best`` (e.g. the 4 best observed points) and of each point picked so far, and
    starts L-BFGS-B from the ``num_restarts`` best of them. The first point keeps a
    global search: pass it as ``first`` (found with BoTorch's ``optimize_acqf``), or
    leave ``first=None`` to find it here with ``optimize_acqf`` and the same settings.
    ``local_first=True`` searches the first point around ``X_best`` too; that left 3 of
    48 q = 1 runs stuck in a poor region on ORC, so it is off by default.

    Args:
        acq_for: ``acq_for(X_pending)`` returns the q = 1 acquisition for the next point
            given the ``i x d`` points picked so far (``None`` for the first point),
            e.g. ``NetworkQLogEI`` with ``set_X_pending`` (MC pending points) or
            ``FantasyNetworkLogEI`` on ``fantasize_network(..., X_pending)``.
        bounds: ``2 x d`` box.
        X_best: ``b x d`` points to search around at every later step.
        seed: step ``i`` uses Sobol seed ``seed + 100 + i``; the perturbations of all
            steps come from one generator seeded ``seed + 5`` (as in the ORC runs).

    Returns:
        ``q x d`` batch.
    """
    from botorch.optim import optimize_acqf

    g = torch.Generator().manual_seed(seed + 5)
    if first is None and local_first:
        raw = local_raw_samples(bounds, X_best, raw_samples, n_local, sd, seed + 100, g)
        first = optimize_from_raw_samples(acq_for(None), bounds, raw, num_restarts, maxiter)
    elif first is None:
        torch.manual_seed(seed)
        first, _ = optimize_acqf(acq_for(None), bounds=bounds, q=1, num_restarts=num_restarts,
                                 raw_samples=raw_samples, options={"maxiter": maxiter})
    picked = [first.reshape(1, -1).detach()]
    for i in range(1, q):
        Xp = torch.cat(picked)
        raw = local_raw_samples(bounds, torch.cat([X_best, Xp]), raw_samples, n_local, sd,
                                seed + 100 + i, g)
        picked.append(optimize_from_raw_samples(acq_for(Xp), bounds, raw, num_restarts, maxiter))
    return torch.cat(picked)


__all__ = [
    "FANTASY_NOISE",
    "MODES",
    "FantasyNetworkLogEI",
    "FullyBayesianNetwork",
    "NetworkQLogEI",
    "balanced_draw_indices",
    "batched_mean_chol",
    "config_batch_shape",
    "condition_noiseless",
    "configuration_indices",
    "draw_base_samples",
    "fantasize_fully_bayesian",
    "fantasize_network",
    "greedy_batch_local_starts",
    "grid_value",
    "local_raw_samples",
    "mixture_fantasy_condition",
    "propagate_mean",
    "fit_saas_node",
    "get_mcmc_samples",
    "mean_propagate",
    "mixture_mean_chol",
    "model_from_mcmc_samples",
    "network_qei_value",
    "optimize_from_raw_samples",
    "point_estimate_model",
    "propagate",
    "subset_draws",
    "synthetic_saas_model",
    "topological_order",
]
