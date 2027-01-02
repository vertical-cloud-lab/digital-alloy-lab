"""Does pKGFN's choice on the LPBF network depend on its candidate search? (PR 468)

Issue 464's pKGFN (``pkgfn_lpbf.pkgfn_step``) scores at most 16 candidates per evaluation group
(``group_candidates``) and takes the argmax, with no gradient step, while EIFN optimizes its
acquisition with BoTorch's ``optimize_acqf``. This module gives pKGFN a full search and compares
the two on the same states and on whole runs. Only the search changes: the knowledge gradient is
``lpbf_group_kg``'s, with the same fantasies, inner set, window draws, fits and seeds.

**The full search, per group.**

- *Groups with new inputs* (CALPHAD, powder, single tracks, pads, thermal): every eligible parent
  record (every record of the previous group; CALPHAD has none) gets a set of starting inputs:
  the recommendation's inputs for the group, ``n_raw`` Sobol points (128 for CALPHAD, as EIFN's
  raw samples, 4 per parent elsewhere) and any of the 16 candidates on that parent. The best start
  per parent (the 8 best for CALPHAD) is optimized with gradients by BoTorch's
  ``gen_candidates_scipy`` (L-BFGS-B, ``maxiter``), the parent held fixed as a per-candidate
  ``fixed_features`` entry, which is how BoTorch optimizes over a discrete and a continuous part
  without one ``optimize_acqf`` call per parent (``optimize_acqf_mixed``).
- *Groups that add no inputs* (density cube, tensile test): every eligible record (every record of
  the previous group with no child there yet) is scored, not only the 16 best-scoring.

Custom code, one line each on why: the starting set per parent (BoTorch's
``gen_batch_initial_conditions`` picks restarts across the whole raw set, so it wouldn't give every
parent a start); ``GroupKGAcquisition`` (the knowledge gradient of a group evaluation on lineage
records is this repo's, not BoTorch's or the authors'); ``_PerCandidateGrad`` (computes each chunk's
gradient at once, so an L-BFGS-B batch over 100+ parents doesn't keep every chunk's graph in
memory; valid because each candidate's value depends only on its own inputs);
``fantasy_mean_var`` (GPyTorch's fantasy models don't pass the gradient from the fantasy values to
the conditioned mean, so autograd through ``mixture_fantasy_condition`` disagreed with finite
differences by up to 40 times; the rank-one update of the GP posterior gives the same values, to
1e-15 here, and gradients that match finite differences). BoTorch's batched L-BFGS-B, which takes a
different parent per candidate in one call, is switched off for SciPy 1.18 (ORC's pinned version),
so ``gen_candidates_scipy`` runs one problem per candidate. The objective is divided by the
largest starting value, since L-BFGS-B's tolerances are absolute and a knowledge gradient per dollar
is 1e-8 to 1e-4 here.

**Cheaper settings.** ``refine_top`` runs the gradient step only from the best starts of the
best ``refine_top`` parents per group (every parent is still scored), and ``s16_grad_top`` refines
only the best of the 16; ``n_raw`` and ``n_raw_calphad`` set the Sobol starts. The whole runs and
the same states of PR 468 use ``maxiter 10, n_raw 1, n_raw_calphad 32``, with the gradient step from
the best 3 or 4 starts per group (``run`` and ``same-state`` print their settings in their output).

**Two causes, separated** (``same_state``): at a saved state, each group's best knowledge gradient
per dollar under (1) the 16 candidates as logged, (2) those 16 refined with gradients (refined
inputs only), (3) every eligible parent with the starting set, no gradient step (more parents
only), and (4) the full search (both).

**States.** A run's state after step ``t`` is rebuilt from its result file: the records made by
step ``t`` (``records``, in order) and each node's NUTS fit redone with the seed the run used
(``10^7 seed + 100 b + node``, ``b`` the last step that evaluated the node's group, on the data it
had then, which is the data at ``t``). The recommendation is the run's ``x_refined`` at ``t``. The
16-candidate search at the rebuilt state must give the logged step ``t + 1``. It does, to about
10 significant digits on a GitHub runner with ORC's package versions, **with 2 threads
(``OMP_NUM_THREADS=2``), as the stored runs had on ORC**. With 1 thread the NUTS refits take
another floating-point path and land on other draws: at seed 3's step 17 the rebuilt state's
best CALPHAD value came out 13 times lower than logged (PR 468). A step-1 state needs no refit
(C's initial fits are read from files), so it matches under any thread count.

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.pkgfn_search same-state --seed 0 --steps 20 120 250
    python -m benchmarks.partial_kgfn.orc.pkgfn_search run --seed 0 --max-seconds 10800
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import resource
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.batch import mcmc_batch as mb  # noqa: E402  (sets dtype and threads)

HERE = Path(__file__).resolve().parent
C_LPBF = HERE / "results_followup" / "c_lpbf"
RUNS = [HERE / "results_pkgfn" / "pk_lpbf" / "pkgfn" / "q1" / "pending_long_seed{seed}.json.gz",
        HERE / "results_pkgfn" / "resume" / "pk_lpbf" / "pkgfn" / "q1" / "pending_long4_seed{seed}.json.gz"]
OUT = HERE / "results_search"


def setup():
    mb.OUT = C_LPBF
    from benchmarks.partial_kgfn.orc.lpbf import install_lpbf

    install_lpbf(window=True)


def load_run(seed: int) -> dict:
    for p in RUNS:
        f = Path(str(p).format(seed=seed))
        if f.exists():
            return json.loads(gzip.decompress(f.read_bytes()))
    raise FileNotFoundError(f"no stored long (a) run for seed {seed}")


def run_args(run: dict, **over) -> SimpleNamespace:
    a = dict(run["settings"])
    a.update(over)
    return SimpleNamespace(**a)


# ---------------------------------------------------------------------------
# Rebuilding a stored run's state
# ---------------------------------------------------------------------------


def rebuild(run: dict, t: int, args) -> dict:
    """The state after step ``t`` of a stored run: problem, models, lineages, node data, the
    recommendation, costs. Each node's NUTS fit is redone with the run's seed."""
    from benchmarks.partial_kgfn.pkgfn_lpbf import END, GROUP_NODES, GROUPS, Lineages, group_costs

    seed = run["seed"]
    prob = mb.problem()
    X, Y, models, _ = mb.initial_fit(prob, seed, args)
    lin = Lineages.from_design(prob, X, Y)
    data = mb.NodeData(prob, X, Y)
    n0 = len(lin)
    last = [0] * prob.n_nodes
    for rec in run["records"][n0:]:
        if rec["batch"] > t:
            break
        g = GROUPS.index(rec["group"])
        prefix = torch.tensor(rec["inputs"], dtype=torch.double)
        own = prefix[END[g - 1]:] if g > 0 else prefix
        obs = {int(k): v for k, v in rec["obs"].items()}
        true = {int(k): v for k, v in rec["true"].items()}
        for k in GROUP_NODES[g]:
            data.add(k, lin.node_input(k, rec["parent"], own), torch.tensor(obs[k], dtype=torch.double))
            last[k] = rec["batch"]
        lin.add(g, rec["parent"], prefix, obs, true, rec["batch"])
    t0 = time.perf_counter()
    for k in range(prob.n_nodes):
        if last[k] > 0:
            models[k] = mb.fit_saas_node(data.tX[k], data.tY[k], warmup_steps=args.warmup,
                                         num_samples=args.samples, thinning=args.thinning,
                                         seed=10_000_000 * seed + 100 * last[k] + k)
    h = run["history"][t]
    return {"prob": prob, "models": models, "lin": lin, "data": data, "seed": seed, "t": t,
            "x_rec": torch.tensor(h["x_refined"], dtype=torch.double), "costs": group_costs(
                getattr(args, "atomization_cost", 200.0)), "fit_seconds": time.perf_counter() - t0,
            "cost": h["cost"]}


# ---------------------------------------------------------------------------
# The knowledge gradient of one group evaluation, with gradients
# ---------------------------------------------------------------------------


class StepState:
    """What ``pkgfn_step`` fixes for a step: fantasy normals, window draws, the inner set, the
    records' scores, and the unconditioned inner values (the baseline)."""

    def __init__(self, models, lin, x_rec: torch.Tensor, costs, args, seed: int):
        from botorch.utils.sampling import draw_sobol_normal_samples

        from benchmarks.partial_kgfn.batch.mcmc_network import num_draws
        from benchmarks.partial_kgfn.saas_network import plugin_objective
        from benchmarks.partial_kgfn.pkgfn_lpbf import expected_objective, inner_set

        prob = lin.prob
        self.models, self.lin, self.prob, self.x_rec, self.costs, self.args, self.seed = (
            models, lin, prob, x_rec, costs, args, seed)
        F = args.fantasies
        C = num_draws(models[0])
        self.z = mb.fantasy_normals(F, 1, prob.n_nodes, seed=seed + 31)
        self.cf = torch.arange(F) % C
        S = getattr(args, "window_draws", 16)
        self.xi = draw_sobol_normal_samples(d=2, n=S, dtype=torch.double, seed=seed + 41) if S > 0 else None
        X_base = lin.completions(x_rec)
        with torch.no_grad():
            self.score = plugin_objective(models, prob, X_base)
        self.X_inner = inner_set(models, prob, X_base, x_rec, args.grid, args.inner_local, args.sab_sigma,
                                 seed + 17)
        with torch.no_grad():
            self.m0, self.v0 = propagate_mean_var(models, prob, self.X_inner, batch_ndim=1)
            obj0 = expected_objective(prob, self.m0, self.v0, self.X_inner, self.xi)
            self.baseline = obj0.mean(dim=-2).max(dim=-1).values


def fantasy_mean_var(model, x_in: torch.Tensor, P: torch.Tensor, z: torch.Tensor, cf: torch.Tensor):
    """The posterior mean and variance at ``x_in`` of ``model`` conditioned on one mixture
    fantasy per ``f`` at ``P``, as ``mixture_fantasy_condition`` and the conditioned model's
    posterior give them, written as the rank-one update of the GP posterior so that autograd
    gets the path through the fantasy values (GPyTorch's fantasy caches don't carry it, PR 468):

        mean_fc(x) = mean_c(x) + k_c(x, P) (y_f - mean_c(P)) / (k_c(P, P) + noise_c)
        var_c(x) - k_c(x, P)^2 / (k_c(P, P) + noise_c),   y_f = mean_c'(P) + sqrt(k_c'(P, P) + noise_c') z_f

    with ``c' = cf[f]`` and ``k_c`` the posterior covariance of configuration ``c``. ``x_in`` is
    ``(1, 1, C or 1, G, d)``, ``P`` is ``b x d``; returns ``b x F x C x G`` means and variances."""
    from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

    b, d = P.shape
    post = BatchedMultiOutputGPyTorchModel.posterior(model, P.reshape(b, 1, 1, d), observation_noise=True)
    mean_P = post.mean[..., 0, 0]  # b x C
    var_obs = post.variance[..., 0, 0]  # b x C: k_c(P, P) + noise_c
    y = mean_P.index_select(-1, cf) + var_obs.index_select(-1, cf).sqrt() * z  # b x F
    G = x_in.shape[-2]
    C = mean_P.shape[-1]
    xi = x_in.movedim(-2, 0)  # G x 1 x 1 x C' x d
    xi = xi.expand(G, b, 1, C, d)
    Pe = P.reshape(1, b, 1, 1, d).expand(G, b, 1, C, d)
    pairs = torch.stack([xi, Pe], dim=-2)  # G x b x 1 x C x 2 x d
    jp = BatchedMultiOutputGPyTorchModel.posterior(model, pairs)
    cov = jp.distribution.lazy_covariance_matrix.to_dense()  # G x b x 1 x C x 2 x 2
    m_x = jp.mean[..., 0, 0]  # G x b x 1 x C
    v_x, c_xP = cov[..., 0, 0], cov[..., 0, 1]
    vo = var_obs.reshape(1, b, 1, C)
    gain = c_xP / vo
    mean_f = m_x + gain * (y.reshape(1, b, -1, 1) - mean_P.reshape(1, b, 1, C))  # G x b x F x C
    var_f = (v_x - gain * c_xP).expand_as(mean_f)
    return mean_f.movedim(0, -1), var_f.movedim(0, -1)


def propagate_mean_var_fant(models, prob, X: torch.Tensor, known: dict, fant: dict):
    """``pkgfn_lpbf.propagate_mean_var(..., batch_ndim=3, known=known)`` with the evaluated
    group's nodes (``fant``: node -> ``(P, z, cf)``) conditioned by ``fantasy_mean_var``
    instead of fantasy models. The group's nodes have no parents inside the group."""

    from benchmarks.partial_kgfn.batch.mcmc_network import topological_order
    from benchmarks.partial_kgfn.pkgfn_lpbf import WINDOW_NODES

    batch_ndim = 3
    dag, aii_all = prob.dag, prob.active_input_indices
    outs: list = [None] * prob.n_nodes
    var: dict = {}
    for k in topological_order(dag):
        if k in known:
            mk, v = known[k]
            pad = (1,) * (batch_ndim + 1 - mk.dim())
            outs[k] = mk.reshape(pad + mk.shape)
            if k in WINDOW_NODES:
                var[k] = v.reshape(pad + v.shape)
            continue
        aii = list(aii_all[k])
        x_act = X[..., aii].reshape((1,) * batch_ndim + (X.shape[-2], len(aii)))
        parents = dag.get_parent_nodes(k)
        if parents:
            par = torch.stack(torch.broadcast_tensors(*[outs[j] for j in parents]), dim=-1)
            x_in = torch.cat([x_act.expand(par.shape[:-1] + (len(aii),)), par], dim=-1)
        else:
            x_in = x_act
        if k in fant:
            P, z, cf = fant[k]
            outs[k], vk = fantasy_mean_var(models[k], x_in, P, z, cf)
            if k in WINDOW_NODES:
                var[k] = vk
            continue
        outs[k], vk = node_mean_var(models[k], x_in, k in WINDOW_NODES)
        if k in WINDOW_NODES:
            var[k] = vk
    return torch.stack(torch.broadcast_tensors(*outs), dim=-1), var


# The memory-light node posterior (PR 468). ``pkgfn_lpbf.propagate_mean_var`` evaluates each node
# at the G inner points one at a time (``G x batch x 1 x d``, so that no G x G covariance is
# formed), which makes the GP's batch ``G x chunk x F x C`` (16,448 at chunk 1). Under BoTorch's
# posterior settings GPyTorch then multiplies by the node's cached n x k root of the inverse
# training covariance, and ``torch.matmul`` expands and copies that root to the whole batch:
# 16,448 n^2 doubles, 3.2 GB for the busiest node late in a run (n = 157 single-track records).
# That is where the 7-9 GB peaks on a GitHub runner came from (and likely ORC's 10-24 GiB). With
# gradients, autograd also keeps each copy until the backward pass, so they add up over the nodes.
#   - Without gradients, the points are still evaluated one at a time (the stored runs' path, the
#     same values), but ``PIECE`` inner points at a time, so a copy is G / PIECE times smaller.
#   - With gradients, the inner points are the posterior's point dimension (``batch x G x d``):
#     the batch is ``chunk x F x C``, the copy G times smaller, the test kernel is kept lazy (only
#     its diagonal is evaluated) and the predictive covariance of a node whose variance isn't used
#     is skipped. A point's posterior mean and variance don't depend on the other test points,
#     so the values agree to rounding (checked against the per-point path, PR 468).
# PKGFN_LIGHT=0 restores the per-point evaluation of every inner point at once.
LIGHT = os.environ.get("PKGFN_LIGHT", "1") == "1"
PIECE = int(os.environ.get("PKGFN_PIECE", "32"))


def node_mean_var(model, x_in: torch.Tensor, want_var: bool):
    """Posterior mean (and variance) of one node at ``x_in`` (``batch x G x d``, batch
    right-aligned against the model's), each point on its own: ``batch x G``."""
    from contextlib import ExitStack

    import gpytorch
    from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel

    if LIGHT and torch.is_grad_enabled():
        with ExitStack() as es:
            es.enter_context(gpytorch.settings.max_eager_kernel_size(0))
            if not want_var:
                es.enter_context(gpytorch.settings.skip_posterior_variances())
            post = BatchedMultiOutputGPyTorchModel.posterior(model, x_in)
            return post.mean[..., 0], (post.variance[..., 0] if want_var else None)
    G = x_in.shape[-2]
    step = PIECE if LIGHT else G
    ms, vs = [], []
    for i in range(0, G, step):
        x1 = x_in[..., i:i + step, :].movedim(-2, 0).unsqueeze(-2)
        post = BatchedMultiOutputGPyTorchModel.posterior(model, x1)
        ms.append(post.mean[..., 0, 0].movedim(0, -1))
        if want_var:
            vs.append(post.variance[..., 0, 0].movedim(0, -1))
    return torch.cat(ms, dim=-1), (torch.cat(vs, dim=-1) if want_var else None)


def propagate_mean_var(models, prob, X: torch.Tensor, batch_ndim: int, known: dict | None = None):
    """``pkgfn_lpbf.propagate_mean_var`` with each node's posterior from ``node_mean_var``."""
    from benchmarks.partial_kgfn.batch.mcmc_network import topological_order
    from benchmarks.partial_kgfn.pkgfn_lpbf import WINDOW_NODES

    known = known or {}
    dag, aii_all = prob.dag, prob.active_input_indices
    outs: list = [None] * prob.n_nodes
    var: dict = {}
    for k in topological_order(dag):
        if k in known:
            mk, v = known[k]
            pad = (1,) * (batch_ndim + 1 - mk.dim())
            outs[k] = mk.reshape(pad + mk.shape)
            if k in WINDOW_NODES:
                var[k] = v.reshape(pad + v.shape)
            continue
        aii = list(aii_all[k])
        x_act = X[..., aii].reshape((1,) * batch_ndim + (X.shape[-2], len(aii)))
        parents = dag.get_parent_nodes(k)
        if parents:
            par = torch.stack(torch.broadcast_tensors(*[outs[j] for j in parents]), dim=-1)
            x_in = torch.cat([x_act.expand(par.shape[:-1] + (len(aii),)), par], dim=-1)
        else:
            x_in = x_act
        outs[k], vk = node_mean_var(models[k], x_in, k in WINDOW_NODES)
        if k in WINDOW_NODES:
            var[k] = vk
    return torch.stack(torch.broadcast_tensors(*outs), dim=-1), var


class GroupKG:
    """``lpbf_group_kg`` for group ``g`` at a ``StepState``, as a function of the candidates'
    parent records and new inputs, differentiable in the new inputs."""

    def __init__(self, st: StepState, g: int):
        from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_INPUTS, GROUP_NODES, descendants

        self.st, self.g = st, g
        prob = st.prob
        self.nodes = GROUP_NODES[g]
        self.ins = GROUP_INPUTS[g]
        changed = descendants(prob.parent_nodes, self.nodes)
        self.known = {k: (st.m0[..., k], st.v0.get(k)) for k in range(prob.n_nodes) if k not in changed}
        self.cost = st.costs[g]
        self.pos = {k: [self.ins.index(i) for i in prob.active_input_indices[k]] for k in self.nodes}
        self._par: dict[int, dict[int, torch.Tensor]] = {k: {} for k in self.nodes}

    def parent_values(self, k: int, parents: list[int]) -> torch.Tensor:
        """Node ``k``'s parent-node inputs for each parent record (lineage observations)."""
        lin, pn = self.st.lin, self.st.prob.parent_nodes[k]
        out = []
        for r in parents:
            if r not in self._par[k]:
                obs = lin.lineage_obs(r) if r >= 0 else {}
                self._par[k][r] = torch.tensor([obs[j] for j in pn], dtype=torch.double)
            out.append(self._par[k][r])
        return torch.stack(out) if out else torch.zeros(0, len(pn), dtype=torch.double)

    def node_inputs(self, parents: list[int], U: torch.Tensor) -> dict[int, torch.Tensor]:
        """``lin.node_input`` for a batch: ``U`` is ``b x len(ins)``, differentiable."""
        return {k: torch.cat([U[:, self.pos[k]], self.parent_values(k, parents)], dim=-1) for k in self.nodes}

    def kg_of_inputs(self, inputs: dict[int, torch.Tensor]) -> torch.Tensor:
        """The loop body of ``lpbf_group_kg`` for one chunk (equal weights, as the runs)."""
        from benchmarks.partial_kgfn.batch.mcmc_network import mixture_fantasy_condition
        from benchmarks.partial_kgfn.pkgfn_lpbf import expected_objective

        st = self.st
        mods = list(st.models)
        for k in self.nodes:
            P = inputs[k].unsqueeze(-2)
            mods[k], _ = mixture_fantasy_condition(st.models[k], P, st.z[k][:, :1], st.cf, return_loglik=True)
        m, v = propagate_mean_var(mods, st.prob, st.X_inner, batch_ndim=3, known=self.known)
        obj = expected_objective(st.prob, m, v, st.X_inner, st.xi)
        return obj.mean(dim=-2).max(dim=-1).values.mean(dim=-1) - st.baseline

    def kg_diff(self, inputs: dict[int, torch.Tensor]) -> torch.Tensor:
        """``kg_of_inputs`` through ``propagate_mean_var_fant``: the same values (to rounding),
        with autograd's gradient in the candidates' inputs (checked against finite differences)."""
        from benchmarks.partial_kgfn.pkgfn_lpbf import expected_objective

        st = self.st
        fant = {k: (inputs[k], st.z[k][:, 0], st.cf) for k in self.nodes}
        m, v = propagate_mean_var_fant(st.models, st.prob, st.X_inner, self.known, fant)
        obj = expected_objective(st.prob, m, v, st.X_inner, st.xi)
        return obj.mean(dim=-2).max(dim=-1).values.mean(dim=-1) - st.baseline

    def __call__(self, parents: list[int], U: torch.Tensor, chunk: int | None = None) -> torch.Tensor:
        """Knowledge gradient per unit cost of the candidates ``(parents[i], U[i])``, without
        gradients, ``chunk`` candidates at a time (the run's ``--chunk``)."""
        chunk = chunk or self.st.args.chunk
        with torch.no_grad():
            vals = [self.kg_of_inputs(self.node_inputs(parents[i:i + chunk], U[i:i + chunk]))
                    for i in range(0, len(parents), chunk)]
        return (torch.cat(vals) if vals else torch.zeros(0, dtype=torch.double)) / self.cost


class _PerCandidateGrad(torch.autograd.Function):
    """Values of ``fn`` on ``X`` chunk by chunk, each chunk's gradient taken at once. Valid when
    ``fn(X)[i]`` depends on ``X[i]`` only (the Jacobian is block diagonal)."""

    @staticmethod
    def forward(ctx, X, fn, chunk):
        vals, grads = [], []
        for i in range(0, X.shape[0], chunk):
            x = X[i:i + chunk].detach().requires_grad_(True)
            with torch.enable_grad():
                v = fn(x, i)
                (gx,) = torch.autograd.grad(v.sum(), x)
            vals.append(v.detach())
            grads.append(gx)
        ctx.save_for_backward(torch.cat(grads))
        return torch.cat(vals)

    @staticmethod
    def backward(ctx, go):
        (gx,) = ctx.saved_tensors
        return go.reshape((-1,) + (1,) * (gx.dim() - 1)) * gx, None, None


def make_acquisition(gkg: GroupKG, scale: float = 1.0):
    """``GroupKG`` as a BoTorch ``AcquisitionFunction`` on ``b x 1 x (1 + d)``: column 0 is the
    parent record (held fixed per candidate through ``fixed_features``), the rest the new inputs.
    Values are multiplied by ``scale`` (L-BFGS-B's tolerances are absolute, and a knowledge
    gradient per dollar is 1e-8 to 1e-4 here, so unscaled it stops at its first step)."""
    from botorch.acquisition import AcquisitionFunction

    class GroupKGAcquisition(AcquisitionFunction):
        def __init__(self):
            torch.nn.Module.__init__(self)
            self.gkg = gkg

        def forward(self, X: torch.Tensor) -> torch.Tensor:
            parents = [int(round(float(p))) for p in X[..., 0, 0].detach()]
            U = X[..., 0, 1:]

            def fn(u, i):
                return self.gkg.kg_diff(self.gkg.node_inputs(parents[i:i + u.shape[0]], u)) * (scale / self.gkg.cost)

            if not U.requires_grad:
                with torch.no_grad():
                    return torch.cat([fn(U[i:i + gkg.st.args.chunk], i) for i in range(0, U.shape[0], gkg.st.args.chunk)])
            return _PerCandidateGrad.apply(U, fn, gkg.st.args.chunk)

    return GroupKGAcquisition()


def refine(gkg: GroupKG, parents: list[int], U0: torch.Tensor, maxiter: int,
           v0: torch.Tensor | None = None) -> tuple[torch.Tensor, torch.Tensor]:
    """L-BFGS-B from each ``(parents[i], U0[i])`` with BoTorch's ``gen_candidates_scipy``, the
    parent fixed per candidate, on the knowledge gradient per dollar divided by the largest
    ``|v0|`` (the starts' values). Returns the refined inputs and their values (KG per unit cost,
    by ``GroupKG.__call__``, the runs' own computation)."""
    from botorch.generation.gen import gen_candidates_scipy

    if not parents:
        return U0, torch.zeros(0, dtype=torch.double)
    v0 = gkg(parents, U0) if v0 is None else v0
    scale = 1.0 / max(float(v0.abs().max()), 1e-12)
    prob = gkg.st.prob
    lo, hi = prob.bounds[0, gkg.ins], prob.bounds[1, gkg.ins]
    par = torch.tensor(parents, dtype=torch.double)
    X0 = torch.cat([par.unsqueeze(-1), U0], dim=-1).unsqueeze(-2)  # b x 1 x (1 + d)
    lower = torch.cat([torch.tensor([-1.0], dtype=torch.double), lo])
    upper = torch.cat([torch.tensor([1e9], dtype=torch.double), hi])
    acq = make_acquisition(gkg, scale)
    # one L-BFGS-B problem per candidate: BoTorch's batched L-BFGS-B, which takes a parent per
    # candidate in one call, is off for SciPy 1.18 (ORC's pinned version), outside its tested range
    Xr, _ = gen_candidates_scipy(X0, acq, lower_bounds=lower, upper_bounds=upper,
                                 options={"maxiter": maxiter, "max_optimization_problem_aggregation_size": 1},
                                 fixed_features={0: par})
    U = Xr[..., 0, 1:].detach()
    return U, gkg(parents, U)


# ---------------------------------------------------------------------------
# The searches
# ---------------------------------------------------------------------------


def candidates16(st: StepState) -> dict[int, list]:
    """``pkgfn_step``'s candidates per group, drawn with its generator in its order."""
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUPS, group_candidates

    gen = torch.Generator().manual_seed(st.seed)
    return {g: group_candidates(st.lin, g, st.x_rec, st.score, st.args.n_cand, st.args.sab_sigma, gen,
                                sobol_seed=st.seed + 1 + g) for g in range(len(GROUPS))}


def eligible(lin, g: int) -> list[int]:
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_INPUTS

    if g == 0:
        return [-1]
    if GROUP_INPUTS[g]:
        return lin.records(g - 1)
    return [r for r in lin.records(g - 1) if not lin.children[r]]


def starts_all(st: StepState, g: int, cands: list, n_raw: int) -> tuple[list[int], torch.Tensor, list[str]]:
    """Every eligible parent with the starting inputs (the recommendation's, ``n_raw`` Sobol
    points, and the 16 candidates' own inputs on that parent), exact repeats of a record dropped."""
    from botorch.utils.sampling import draw_sobol_samples

    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_INPUTS

    lin, prob, ins = st.lin, st.prob, GROUP_INPUTS[g]
    par, U, kind = [], [], []
    sob = draw_sobol_samples(bounds=prob.bounds[:, ins], n=n_raw, q=1, seed=st.seed + 101 + g).squeeze(-2)
    for r in eligible(lin, g):
        pool = [(st.x_rec[ins], "rec")] + [(u, "sobol") for u in sob] + \
               [(u, "cand16") for rr, u, _ in cands if rr == r]
        for u, kd in pool:
            if not lin.has_prefix(g, lin.new_prefix(g, r, u)):
                par.append(r)
                U.append(u.to(torch.double))
                kind.append(kd)
    return par, (torch.stack(U) if U else torch.zeros(0, len(ins), dtype=torch.double)), kind


def best_per_parent(par: list[int], v: torch.Tensor, k: int = 1) -> list[int]:
    """Indices of the ``k`` best entries for each parent."""
    by: dict[int, list[int]] = {}
    for i, r in enumerate(par):
        by.setdefault(r, []).append(i)
    out = []
    for r, idx in by.items():
        idx.sort(key=lambda i: -float(v[i]))
        out += idx[:k]
    return out


def search_group(st: StepState, g: int, cands: list, maxiter: int, n_raw: int, n_raw_calphad: int,
                 calphad_starts: int, parts: tuple = ("s16", "s16_grad", "all", "full"),
                 refine_top: int = 0, s16_grad_top: int = 0) -> dict:
    """The four searches of one group at one state. Each returns its best knowledge gradient per
    unit cost, the parent and inputs that give it, and the number of candidates it scored."""
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_INPUTS

    gkg = GroupKG(st, g)
    out: dict = {}
    t0 = time.perf_counter()

    def pick(name, par, U, v, kinds=None, n=None, secs=None):
        if len(par) == 0:
            out[name] = {"n": 0}
            return
        j = int(v.argmax())
        out[name] = {"n": int(n if n is not None else len(par)), "kg_per_cost": float(v[j]), "parent": par[j],
                     "own": U[j].tolist(), "kind": kinds[j] if kinds else None,
                     "seconds": secs if secs is not None else time.perf_counter() - t0}

    p16 = [r for r, _, _ in cands]
    U16 = torch.stack([u.to(torch.double) for _, u, _ in cands]) if cands else torch.zeros(0, len(GROUP_INPUTS[g]))
    k16 = [kd for _, _, kd in cands]
    v16 = gkg(p16, U16)
    pick("s16", p16, U16, v16, k16)
    if not GROUP_INPUTS[g]:  # density, tensile: score every eligible record
        t1 = time.perf_counter()
        pa = eligible(st.lin, g)
        Ua = torch.zeros(len(pa), 0, dtype=torch.double)
        va = gkg(pa, Ua)
        pick("all", pa, Ua, va, ["eligible"] * len(pa), secs=time.perf_counter() - t1)
        out["s16_grad"], out["full"] = out["s16"], out["all"]
        out["n_eligible"] = len(pa)
        return out
    if "s16_grad" in parts:
        t1 = time.perf_counter()
        top = sorted(range(len(p16)), key=lambda i: -float(v16[i]))[:s16_grad_top or len(p16)]
        Ug, vg = U16.clone(), v16.clone()
        Ug[top], vg[top] = refine(gkg, [p16[i] for i in top], U16[top], maxiter, v16[top])
        v16b = torch.maximum(vg, v16)  # L-BFGS-B keeps its start's value or better; guard anyway
        U16b = torch.where((vg >= v16).unsqueeze(-1), Ug, U16)
        out["n_refined_16"] = len(top)
        pick("s16_grad", p16, U16b, v16b, k16, secs=time.perf_counter() - t1)
    if "all" not in parts and "full" not in parts:
        return out
    t1 = time.perf_counter()
    nr = n_raw_calphad if g == 0 else n_raw
    pa, Ua, ka = starts_all(st, g, cands, nr)
    va = gkg(pa, Ua)
    pick("all", pa, Ua, va, ka, secs=time.perf_counter() - t1)
    out["n_eligible"] = len(set(pa))
    if "full" in parts:
        t1 = time.perf_counter()
        idx = best_per_parent(pa, va, k=calphad_starts if g == 0 else 1)
        if refine_top:  # the cheaper variant for whole runs: the gradient step from the best starts only
            idx = sorted(idx, key=lambda i: -float(va[i]))[:refine_top]
        ps = [pa[i] for i in idx]
        Uf, vf = refine(gkg, ps, Ua[idx], maxiter, va[idx])
        v0 = va[idx]
        vb = torch.maximum(vf, v0)
        Ub = torch.where((vf >= v0).unsqueeze(-1), Uf, Ua[idx])
        kinds = [ka[i] + ("+grad" if float(vf[n]) >= float(v0[n]) else "") for n, i in enumerate(idx)]
        # the full search also keeps the refined 16 and every screened start, so it is never
        # below any other part
        if "s16_grad" in parts and out["s16_grad"].get("n"):
            ps = ps + p16
            Ub = torch.cat([Ub, U16b])
            vb = torch.cat([vb, v16b])
            kinds = kinds + [kd + "+grad" for kd in k16]
        ps, Ub, vb, kinds = ps + pa, torch.cat([Ub, Ua]), torch.cat([vb, va]), kinds + ka
        out["n_refined"] = len(idx)
        pick("full", ps, Ub, vb, kinds, n=len(pa), secs=time.perf_counter() - t1 + out.get("s16_grad", {}).get("seconds", 0.0))
    return out


def full_step(models, lin, x_rec, costs, args, seed, maxiter=20, n_raw=4, n_raw_calphad=128, calphad_starts=8,
              parts=("s16", "s16_grad", "all", "full"), choose="full", refine_top=0, s16_grad_top=0,
              groups=None) -> dict:
    """One pKGFN step: every group searched (``search_group``), the choice by ``choose``'s best
    knowledge gradient per unit cost. Returns the choice (as ``pkgfn_step`` does) and the searches.
    ``groups`` (names) limits the searches past the 16 candidates to those groups, for a targeted
    check; its choice is then not a full step's."""
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_NODES, GROUPS

    t0 = time.perf_counter()
    st = StepState(models, lin, x_rec, costs, args, seed)
    c16 = candidates16(st)
    res, best = {}, {"value": -math.inf}
    for g, name in enumerate(GROUPS):
        if not eligible(lin, g):
            res[name] = {"s16": {"n": 0}, "all": {"n": 0}, "full": {"n": 0}, "s16_grad": {"n": 0}}
            continue
        res[name] = search_group(st, g, c16[g], maxiter, n_raw, n_raw_calphad, calphad_starts,
                                 parts if groups is None or name in groups else ("s16",), refine_top, s16_grad_top)
        sel = res[name].get(choose, {})
        if sel.get("n") and sel["kg_per_cost"] > best["value"]:
            gkg = GroupKG(st, g)
            r = sel["parent"]
            u = torch.tensor(sel["own"], dtype=torch.double)
            best = {"value": sel["kg_per_cost"], "group": g, "parent": r, "own": u, "kind": sel["kind"],
                    "inputs": {k: v[0] for k, v in gkg.node_inputs([r], u.unsqueeze(0)).items()}}
    best["by_group"] = {name: {"n": r.get(choose, {}).get("n", 0), "kg_per_cost": r.get(choose, {}).get("kg_per_cost"),
                               "kind": r.get(choose, {}).get("kind")} for name, r in res.items()}
    best["searches"] = res
    best["n_inner"] = st.X_inner.shape[0]
    best["seconds"] = time.perf_counter() - t0
    return best


# ---------------------------------------------------------------------------
# Same states, and whole runs
# ---------------------------------------------------------------------------


def fresh_values(models, lin, x_rec, costs, args, searches: dict, seeds: list[int]) -> dict:
    """Out-of-sample knowledge gradient per unit cost of each search's best candidate in each
    group: its value under fresh fantasy normals, window draws and inner set (a ``StepState`` per
    seed in ``seeds``), averaged. The searches maximize over one set of 8 fantasies, so their
    in-sample maxima are biased up, more so the more candidates are searched; these aren't."""
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUPS

    picks = {}
    for g, name in enumerate(GROUPS):
        for part, c in searches.get(name, {}).items():
            if isinstance(c, dict) and c.get("n"):
                picks[(g, part)] = (c["parent"], torch.tensor(c["own"], dtype=torch.double))
    vals: dict = {k: [] for k in picks}
    for sd in seeds:
        st = StepState(models, lin, x_rec, costs, args, sd)
        for g in sorted({g for g, _ in picks}):
            keys = [k for k in picks if k[0] == g]
            U = torch.stack([picks[k][1] for k in keys])
            for k, v in zip(keys, GroupKG(st, g)([picks[k][0] for k in keys], U).tolist()):
                vals[k].append(v)
    out: dict = {}
    for (g, part), v in vals.items():
        a = np.array(v)
        out.setdefault(GROUPS[g], {})[part] = {"mean": float(a.mean()), "se": float(a.std(ddof=1) / np.sqrt(len(a)))
                                               if len(a) > 1 else None, "values": v}
    return out


def same_state(seed: int, t: int, opts: dict, fresh: int = 0) -> dict:
    """The four searches of every group at the state after step ``t`` of seed ``seed``'s
    stored run, with the 16-candidate search checked against the logged step ``t + 1``."""
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUPS

    run = load_run(seed)
    args = run_args(run)
    # KG_CHUNK sets how many candidates are scored at once (the runs' --chunk, 2). A candidate's
    # value doesn't depend on the others in its chunk, but the peak memory grows with the chunk
    # and with the nodes' data: late in a run (about 160 points on the busiest node), one chunk of
    # 2 took about 7 GB for a moment on a GitHub runner (PR 468), so late states use 1.
    if os.environ.get("KG_CHUNK"):
        args.chunk = int(os.environ["KG_CHUNK"])
    t0 = time.perf_counter()
    fit_threads = torch.get_num_threads()
    state = rebuild(run, t, args)
    t_rebuild = time.perf_counter() - t0
    # The NUTS refits need the stored runs' thread count to land on their draws (see the module
    # docstring); the searches don't (a knowledge gradient's value moves by about 1e-12 with it),
    # so SEARCH_THREADS can give the searches fewer threads and the runner more processes.
    if os.environ.get("SEARCH_THREADS"):
        torch.set_num_threads(int(os.environ["SEARCH_THREADS"]))
    step = full_step(state["models"], state["lin"], state["x_rec"], state["costs"], args, 1000 * seed + t + 1,
                     choose="s16", **opts)
    logged = run["history"][t + 1]
    res = step["searches"]
    check = {}
    for name in GROUPS:
        lg = logged.get("by_group", {}).get(name, {})
        s16 = res[name].get("s16", {})
        check[name] = {"n": [s16.get("n", 0), lg.get("n", 0)],
                       "kg_per_cost": [s16.get("kg_per_cost"), lg.get("kg_per_cost")]}
    choice = {}
    for part in ("s16", "s16_grad", "all", "full"):
        best = max(((n, r[part]) for n, r in res.items() if r.get(part, {}).get("n")),
                   key=lambda x: x[1]["kg_per_cost"], default=(None, {}))
        choice[part] = {"group": best[0], "kg_per_cost": best[1].get("kg_per_cost"),
                        "parent": best[1].get("parent"), "own": best[1].get("own"), "kind": best[1].get("kind")}
    lin = state["lin"]
    t1 = time.perf_counter()
    fr = fresh_values(state["models"], lin, state["x_rec"], state["costs"], args, res,
                      [10**9 + 100 * (1000 * seed + t + 1) + r for r in range(fresh)]) if fresh else None
    t_fresh = time.perf_counter() - t1
    return {"fresh": fr, "fresh_seconds": t_fresh,
            "seed": seed, "t": t, "cost": state["cost"], "x_full": state["cost"] / sum(state["costs"]) - 16,
            "n_records": {g: len(lin.records(i)) for i, g in enumerate(GROUPS)},
            "logged_next": {"group": logged.get("group"), "kg_per_cost": logged.get("kg_per_cost"),
                            "parent": logged.get("parent"), "own": logged.get("own")},
            "s16_matches_log": choice["s16"]["group"] == logged.get("group") and math.isclose(
                choice["s16"]["kg_per_cost"], logged.get("kg_per_cost"), rel_tol=1e-6, abs_tol=1e-15),
            "check": check, "choice": choice, "searches": res, "opts": opts,
            "seconds": {"rebuild": t_rebuild, "fits": state["fit_seconds"], "search": step["seconds"]},
            "threads": torch.get_num_threads(), "fit_threads": fit_threads, "chunk": args.chunk,
            "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024}


def run_full_search(seed: int, args, opts: dict, max_seconds: float, out_path: Path, every: int = 5) -> dict:
    """pKGFN (a) from C's initial design and fit with the full search choosing each step
    (``full_step(..., choose="full")``), otherwise ``run_pkgfn_lpbf``: the same evaluation,
    refits (seeds ``10^7 seed + 100 step + node``), recommendation and regret. Each step also
    records what the 16-candidate search would have chosen at the same state. Stops at the
    budget or after ``max_seconds``; the partial run is written every ``every`` steps."""
    from botorch.utils.sampling import draw_sobol_samples

    from benchmarks.partial_kgfn.saas_network import plugin_objective, refine_recommendation
    from benchmarks.partial_kgfn.pkgfn_lpbf import GROUP_NODES, GROUPS, Lineages, fit_group, group_costs

    t_start = time.perf_counter()
    prob = mb.problem()
    f_star = mb.optimum(prob)["f"]
    X, Y, models, fit0 = mb.initial_fit(prob, seed, args)
    data = mb.NodeData(prob, X, Y)
    lin = Lineages.from_design(prob, X, Y)
    costs = group_costs(200.0)
    full = sum(costs)
    cost, wall = args.n_init * full, fit0
    budget = (args.n_init + args.evals) * full
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    spend, n_eval = [0.0] * len(GROUPS), [0] * len(GROUPS)
    state = {"x_rec": None}

    def record(b, fit_s, acq_s, step=None):
        Xc = lin.complete_inputs()
        X_rec = torch.cat([X_rec_grid, Xc])
        with torch.no_grad():
            x_grid = X_rec[plugin_objective(models, prob, X_rec).argmax()]
        starts = X_rec if state["x_rec"] is None else torch.cat([X_rec, state["x_rec"].unsqueeze(0)])
        x_ref = refine_recommendation(models, prob, starts, n_starts=args.rec_starts)
        state["x_rec"] = x_ref
        with torch.no_grad():
            yc = prob.objective_true(Xc)
            e = {"batch": b, "cost": cost, "wall": wall, "fit_seconds": fit_s, "acq_seconds": acq_s,
                 "regret_recommended": f_star - float(prob.objective_true(x_grid.unsqueeze(0))),
                 "regret_refined": f_star - float(prob.objective_true(x_ref.unsqueeze(0))),
                 "regret_best_completed": f_star - float(yc.max()), "n_complete": int(Xc.shape[0]),
                 "x_refined": x_ref.tolist(), "spend": list(spend), "n_eval": list(n_eval)}
        if step is not None:
            s16 = max(((n, r["s16"]) for n, r in step["searches"].items() if r.get("s16", {}).get("n")),
                      key=lambda x: x[1]["kg_per_cost"])
            e.update({"group": GROUPS[step["group"]], "parent": step["parent"], "own": step["own"].tolist(),
                      "kind": step["kind"], "kg_per_cost": step["value"], "by_group": step["by_group"],
                      "n_inner": step["n_inner"], "s16_choice": {"group": s16[0], **s16[1]},
                      "searches": {n: {p: {k: v for k, v in r.get(p, {}).items() if k != "own"}
                                       for p in ("s16", "s16_grad", "all", "full")} for n, r in step["searches"].items()}})
        return e

    def write(truncated):
        res = {"history": hist, "problem": "lpbf", "groups": GROUPS, "group_costs": costs, "full_cost": full,
               "budget": budget, "truncated": truncated, "records": lin.to_json(), "spend": spend,
               "n_eval": n_eval, "seed": seed, "f_star": f_star, "family": "pkgfn_full_search", "opts": opts,
               "settings": {k: v for k, v in vars(args).items()}, "total_seconds": time.perf_counter() - t_start,
               "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
               "threads": torch.get_num_threads()}
        out_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = out_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(res))
        tmp.replace(out_path)
        return res

    hist = [record(0, fit0, 0.0)]
    b = 0
    while cost < budget:
        if time.perf_counter() - t_start > max_seconds:
            return write(True)
        b += 1
        t0 = time.perf_counter()
        step = full_step(models, lin, state["x_rec"], costs, args, seed=1000 * seed + b, choose="full", **opts)
        g, r, u = step["group"], step["parent"], step["own"]
        obs, true = lin.evaluate(g, r, u)
        acq_s = time.perf_counter() - t0
        lin.add(g, r, lin.new_prefix(g, r, u), obs, true, batch=b)
        for k in GROUP_NODES[g]:
            data.add(k, step["inputs"][k].detach(), torch.tensor(obs[k], dtype=torch.double))
        cost += costs[g]
        spend[g] += costs[g]
        n_eval[g] += 1
        fit_s = fit_group(models, data.tX, data.tY, GROUP_NODES[g], args, seed, b)
        wall += acq_s + fit_s
        hist.append(record(b, fit_s, acq_s, step))
        h = hist[-1]
        print(f"  lpbf pkgfn-full seed {seed} step {b}: {GROUPS[g]} (kg/cost {step['value']:.3g}; 16-cand "
              f"{h['s16_choice']['group']} {h['s16_choice']['kg_per_cost']:.3g}), cost {cost:.0f}, "
              f"regret rec {h['regret_recommended']:.4f} refined {h['regret_refined']:.4f}, "
              f"acq {acq_s:.1f} s, fit {fit_s:.1f} s", flush=True)
        if b % every == 0:
            write(False)
    return write(False)


DEFAULT_OPTS = {"maxiter": 20, "n_raw": 4, "n_raw_calphad": 128, "calphad_starts": 8, "refine_top": 0,
                "s16_grad_top": 0}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="stage", required=True)
    s = sub.add_parser("same-state")
    s.add_argument("--seed", type=int, required=True)
    s.add_argument("--steps", type=int, nargs="+", required=True)
    r = sub.add_parser("run")
    r.add_argument("--seed", type=int, required=True)
    r.add_argument("--max-seconds", type=float, default=3 * 3600)
    for q in (s, r):
        q.add_argument("--out", default=str(OUT))
        for k, v in DEFAULT_OPTS.items():
            q.add_argument("--" + k.replace("_", "-"), type=int, default=v)
    for q in (s, r):
        q.add_argument("--parts", nargs="+", default=None,
                       help="searches to run (default: all four for same-state, s16 all full for run)")
    s.add_argument("--fresh", type=int, default=8,
                   help="fresh fantasy sets for the out-of-sample values of each search's best candidates")
    s.add_argument("--groups", nargs="+", default=None,
                   help="search past the 16 candidates only in these groups (a targeted check)")
    a = p.parse_args()
    setup()
    opts = {k: getattr(a, k) for k in DEFAULT_OPTS}
    if getattr(a, "groups", None):
        opts["groups"] = tuple(a.groups)
    opts["parts"] = tuple(a.parts) if a.parts else (("s16", "s16_grad", "all", "full") if a.stage == "same-state"
                                                    else ("s16", "all", "full"))
    if a.stage == "same-state":
        for t in a.steps:
            path = Path(a.out) / "same_state" / f"seed{a.seed}_step{t}.json"
            if path.exists():
                print(f"skip {path.name}")
                continue
            res = same_state(a.seed, t, opts, fresh=a.fresh)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(res))
            c = res["choice"]
            print(f"seed {a.seed} step {t} (x = {res['x_full']:.2f}): logged {res['logged_next']['group']}, "
                  f"s16 {c['s16']['group']} {c['s16']['kg_per_cost']:.3g} (matches log: {res['s16_matches_log']}), "
                  f"s16+grad {c['s16_grad']['group']} {c['s16_grad']['kg_per_cost']:.3g}, all {c['all']['group']} "
                  f"{c['all']['kg_per_cost']:.3g}, full {c['full']['group']} {c['full']['kg_per_cost']:.3g}; "
                  f"{res['seconds']['search']:.0f} s", flush=True)
    else:
        run = load_run(a.seed)
        args = run_args(run)
        path = Path(a.out) / "runs" / f"full_search_seed{a.seed}.json"
        res = run_full_search(a.seed, args, opts, a.max_seconds, path)
        print(f"wrote {path.name}: {len(res['history']) - 1} steps in {res['total_seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
