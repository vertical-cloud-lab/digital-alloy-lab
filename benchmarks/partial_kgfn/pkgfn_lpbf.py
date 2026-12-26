"""pKGFN on the lab's LPBF network (issue 464): evaluation groups, lineages and a shared cost.

The port's pKGFN (``mcmc_batch.pkgfn_batch``) evaluates one node at a time, builds a
downstream node's candidates from any observed parent outputs, and charges each node its own
cost. That fits Manu (Buathong et al. 2024), not the lab's network
(``lpbf_problem.LPBFNetwork``), where one experiment observes several nodes, a measurement can
only be made on material an earlier step made, and atomization is paid once per powder. This
module adds the four pieces issue 464 lists, on top of the same knowledge gradient
(``mcmc_batch.group_kg_values``: option (a), aligned NUTS draws, mixture fantasies):

1. **Evaluation groups.** The file's experiments (``bofn_expanded_demo.py``), in the order a
   sample goes through them, each observing a group of the network's nodes:

   ========  ===========================  ======================  ======================  ====
   group     experiment                   new inputs              nodes observed          cost
   ========  ===========================  ======================  ======================  ====
   calphad   CALPHAD screening            composition (3)         0 phase fraction,          1
                                                                  1 solidification range
   powder    atomize one composition;     atomization (2)         2 D50,                   300
             PSD, flowability, density                            3 apparent density
   energy    single tracks                power, speed, spot      4 width, 5 depth         100
   scan      multi-track pads             hatch, rotation,        6 layer quality          100
                                          contour
   thermal   thermal monitoring           preheat, dwell          7 residual stress         50
   density   density cube                 none                    8 part density           200
   mech      tensile test                 none                    9 yield strength         300
   ========  ===========================  ======================  ======================  ====

   One evaluation of a group fantasizes all its nodes jointly (one hyperparameter
   configuration per fantasy, ``group_kg_values``), and they are all refitted after it.

2. **Lineages.** Every evaluation is a record whose parent is the record of the previous
   group that made its material: a powder is atomized from one composition (one CALPHAD
   record), single tracks are printed from one powder, a pad from one single track's laser
   settings, and so on (``GROUP_INPUTS``: each group adds the inputs of its own step). A
   downstream candidate is a parent record plus the group's new inputs, and its GP inputs
   take the parent outputs observed along that one lineage, never outputs of different
   experiments (Manu's port pairs any observed y1 with any observed y2). A record's true
   values are the noiseless network at its inputs (the powder depends on the alloy, not on
   CALPHAD's noisy reading of it), and its observations add each node's noise, a fixed
   function of the record's inputs, as for a full evaluation (``lpbf_problem``). The 16
   initial full evaluations are 16 complete lineages with the observations C's runs saw.

3. **The shared atomization cost.** The powder group atomizes one composition at the chosen
   atomization settings and makes the file's three powder measurements on that powder:
   200 + 50 + 30 + 20 = 300 (the flowability test is made and paid for, although v2's network
   does not use it). Atomization is paid once per powder, whatever is measured on it, and a
   full pass through the seven groups costs the file's ``FULL_PIPELINE_COST``, 1051: what C's
   EIFN runs charged per evaluation. ``group_costs(atomization)`` changes the 200 (the
   one-tenth variant: 20, so a powder costs 120 and a full pass 871).

4. **The process window inside the inner maximum.** The knowledge gradient's inner value is
   the maximum, over a discrete set of full inputs, of the configuration-averaged window
   objective of the plug-in node means: yield strength minus the window violation, the
   objective C's EIFN runs maximized and ``orc/lpbf.py`` recommends with. The window enters
   in expectation over the melt-pool posterior (``expected_objective``: the violation
   averaged over 16 fixed normal draws of width and depth around their plug-in means, with
   their latent posterior variance). With the plug-in window alone, every single track's
   knowledge gradient came out negative on seed 0's initial fit (at most -6e-4): near the
   window's edge, where the optimum lies, the objective is concave in the width and depth
   means, so any fantasy that spreads them lowers it. In expectation the tower property
   holds for the window's own nodes, and the single tracks' knowledge gradient was positive
   (up to 1.0e-2).

**Starting points.** BoTorch's ``sample_points_around_best`` (its ``sample_around_best``
option, here with σ = 0.025 and an ``X_baseline``) supplies the local part of the inner
maximum's set: Sobol points, perturbations of the best 5% of ``X_baseline`` by the plug-in
objective, and the recommendation. ``X_baseline`` is every record's *completion*: its inputs,
followed by the recommendation's for the steps its lineage has not reached. Each group's
candidates are, by the same rule, half global (Sobol inputs for random parent records) and
half local: the recommendation's inputs for the group, as they are and perturbed with
σ = 0.025, given to the parent records whose completions score best (the best compositions,
for CALPHAD; the eligible records themselves, for the density and tensile groups, which add no
inputs).

Everything else is Manu's pKGFN at q = 1: the largest knowledge gradient per unit cost over
all groups and candidates, mixture fantasies with equal configuration weights, the NUTS refit
of the evaluated group's nodes, and the regret of the recommendation (the maximizer of the
plug-in objective, as in C's runs, and that recommendation refined with L-BFGS-B).
``reweight=True`` weights each fantasy's configurations by its likelihood, which makes the
mixture mean a martingale; with aligned draws, though, a fantasy at one node then reweights
every node's draws, and on seed 0's initial fit that spread CALPHAD's knowledge gradient over
+-8e-4 against 2e-5 with equal weights, so it is off. The inner set's points are evaluated
one at a time (no ``G x G`` covariance) and the nodes upstream of the evaluated group are not
evaluated again; one step's acquisition took 17 s instead of 85 s on a GitHub runner.

**Resuming a run from its log** (``replay_log``). Issue 464's long (a) array lost 23 tasks to
ORC's home file quota after about 20 h, and a run writes its chosen inputs only at its end.
Every step is a deterministic function of the run's seed and the steps before it: the
candidates' generator is seeded per step, the fantasies, window draws and inner set by fixed
seeds, each NUTS refit by its own seed, and the noise by the inputs. So a run can repeat a
logged run's steps without searching every group: ``pkgfn_step(..., only_group=g)`` draws the
candidates of every group up to the logged group ``g`` (so that the generator reaches ``g``
in the same state) and computes the knowledge gradient of group ``g`` only, about a quarter
of a step's acquisition time. Each repeated step must give the logged group and cost, the
logged knowledge gradient per unit cost to within 1%, and both regrets to within 1.5e-4 of the
four decimals logged, or the run stops (``SystemExit``). After the log's last complete step
the run carries on as usual. Repeated steps are flagged ``replayed`` in the history, with the
logged run's times (``acq_seconds_log``, ``fit_seconds_log``), which ``wall`` adds up in place
of the replay's own; their ``by_group`` holds only the logged group (and any earlier group
with no candidates). The result's ``replay`` gives the log's sha256, how many steps were
repeated and how many matched every logged figure exactly.
"""

from __future__ import annotations

import hashlib
import math
import re
import time
from pathlib import Path
from types import SimpleNamespace

import torch
from botorch.optim.initializers import sample_points_around_best
from botorch.utils.sampling import draw_sobol_samples
from torch import Tensor

from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.utils.sampling import draw_sobol_normal_samples

from benchmarks.partial_kgfn import mcmc_batch as mb
from benchmarks.partial_kgfn.lpbf_problem import PENALTY, LPBFNetwork, _noise, demo, violation
from benchmarks.partial_kgfn.mcmc_network import mixture_fantasy_condition, num_draws, topological_order
from benchmarks.partial_kgfn.orc.lpbf import _plugin_objective, refine_recommendation_obj

GROUPS = ["calphad", "powder", "energy", "scan", "thermal", "density", "mech"]
GROUP_NODES = [[0, 1], [2, 3], [4, 5], [6], [7], [8], [9]]
GROUP_INPUTS = [[0, 1, 2], [3, 4], [5, 6, 7], [8, 9, 10], [11, 12], [], []]
END = [3, 5, 8, 11, 13, 13, 13]  # a record of group g has fixed inputs 0..END[g]-1
NODE_GROUP = {k: g for g, ks in enumerate(GROUP_NODES) for k in ks}


def group_costs(atomization: float = demo.ATOMIZATION_COST) -> list[float]:
    """Cost of one evaluation of each group (USD, ``bofn_expanded_demo.NODE_COSTS``)."""
    c = demo.NODE_COSTS
    return [c["calphad"], atomization + c["powder_psd"] + c["powder_flow"] + c["powder_dens"],
            c["energy"], c["scan"], c["thermal"], c["density"], c["mech"]]


# ---------------------------------------------------------------------------
# Lineages
# ---------------------------------------------------------------------------


class Lineages:
    """Every evaluation as a record: its group, parent record, inputs, observations, truth.

    ``prefix[r]`` holds inputs ``0..END[g]-1`` of record ``r`` (its own and its ancestors'),
    ``obs[r]`` and ``true[r]`` map each node of the record's group to its value.
    """

    def __init__(self, prob: LPBFNetwork):
        self.prob = prob
        self.g: list[int] = []
        self.parent: list[int] = []
        self.prefix: list[Tensor] = []
        self.obs: list[dict[int, float]] = []
        self.true: list[dict[int, float]] = []
        self.batch: list[int] = []
        self.children: list[list[int]] = []

    def __len__(self) -> int:
        return len(self.g)

    def add(self, g: int, parent: int, prefix: Tensor, obs: dict, true: dict, batch: int) -> int:
        if (parent < 0) != (g == 0):
            raise ValueError("a CALPHAD record has no parent; every other record has one")
        if parent >= 0 and self.g[parent] != g - 1:
            raise ValueError(f"the parent of a {GROUPS[g]} record must be a {GROUPS[g - 1]} record")
        if prefix.shape[-1] != END[g]:
            raise ValueError(f"a {GROUPS[g]} record fixes {END[g]} inputs, got {prefix.shape[-1]}")
        r = len(self.g)
        self.g.append(g)
        self.parent.append(parent)
        self.prefix.append(prefix.detach().clone().to(torch.double))
        self.obs.append(dict(obs))
        self.true.append(dict(true))
        self.batch.append(batch)
        self.children.append([])
        if parent >= 0:
            self.children[parent].append(r)
        return r

    @classmethod
    def from_design(cls, prob: LPBFNetwork, X: Tensor, Y: Tensor) -> "Lineages":
        """The initial full evaluations as complete lineages (observations ``Y``, the noisy
        values ``prob.evaluate(X)`` gave, as in C's runs)."""
        lin = cls(prob)
        with torch.no_grad():
            Yt = prob.evaluate_true(X)
        for i in range(X.shape[0]):
            parent = -1
            for g, ks in enumerate(GROUP_NODES):
                parent = lin.add(g, parent, X[i, :END[g]], {k: float(Y[i, k]) for k in ks},
                                 {k: float(Yt[i, k]) for k in ks}, batch=0)
        return lin

    def records(self, g: int) -> list[int]:
        return [r for r, gg in enumerate(self.g) if gg == g]

    def lineage_obs(self, r: int) -> dict[int, float]:
        """Observed values of every node on record ``r``'s lineage (it and its ancestors)."""
        out: dict[int, float] = {}
        while r >= 0:
            out.update(self.obs[r])
            r = self.parent[r]
        return out

    def node_input(self, k: int, parent: int, own: Tensor) -> Tensor:
        """GP input of node ``k`` (its active inputs, then its parents, ``construct_obs_set``'s
        order) for a new record of ``k``'s group with parent ``parent`` and new inputs ``own``."""
        g = NODE_GROUP[k]
        val = dict(zip(GROUP_INPUTS[g], own.tolist()))
        par = self.lineage_obs(parent) if parent >= 0 else {}
        return torch.tensor([val[i] for i in self.prob.active_input_indices[k]]
                            + [par[j] for j in self.prob.parent_nodes[k]], dtype=torch.double)

    def new_prefix(self, g: int, parent: int, own: Tensor) -> Tensor:
        return own.to(torch.double) if parent < 0 else torch.cat([self.prefix[parent], own.to(torch.double)])

    def evaluate(self, g: int, parent: int, own: Tensor, salt: bytes = b"-pkgfn-") -> tuple[dict, dict]:
        """True values and noisy observations of group ``g``'s nodes for a new record. The
        noise is a fixed function of the record's inputs and group."""
        prefix = self.new_prefix(g, parent, own)
        x = torch.cat([prefix, torch.zeros(self.prob.dim - prefix.shape[-1], dtype=torch.double)])
        with torch.no_grad():
            yt = self.prob.evaluate_true(x.unsqueeze(0))[0]
        eps = _noise(prefix.unsqueeze(0), len(GROUP_NODES[g]),
                     self.prob.noise_salt + salt + GROUPS[g].encode())[0]
        ks = GROUP_NODES[g]
        true = {k: float(yt[k]) for k in ks}
        obs = {k: float(yt[k] + self.prob.noise_sd[k] * eps[i]) for i, k in enumerate(ks)}
        return obs, true

    def completions(self, x_rec: Tensor, rs: list[int] | None = None) -> Tensor:
        """Each record's inputs followed by ``x_rec``'s for the steps it has not reached."""
        rs = range(len(self)) if rs is None else rs
        return torch.stack([torch.cat([self.prefix[r], x_rec[END[self.g[r]]:]]) for r in rs]) \
            if len(rs) else x_rec.new_zeros(0, x_rec.shape[-1])

    def complete_inputs(self) -> Tensor:
        """Inputs of the complete lineages (records of the last group)."""
        rs = self.records(len(GROUPS) - 1)
        return torch.stack([self.prefix[r] for r in rs])

    def has_prefix(self, g: int, prefix: Tensor) -> bool:
        return any(torch.equal(self.prefix[r], prefix) for r in self.records(g))

    def to_json(self) -> list[dict]:
        return [{"group": GROUPS[g], "parent": p, "inputs": x.tolist(),
                 "obs": {str(k): v for k, v in o.items()}, "true": {str(k): v for k, v in t.items()},
                 "batch": b}
                for g, p, x, o, t, b in zip(self.g, self.parent, self.prefix, self.obs, self.true, self.batch)]


# ---------------------------------------------------------------------------
# Candidates and the inner maximum's set
# ---------------------------------------------------------------------------


def _perturb(centers: Tensor, n: int, sd: float, lo: Tensor, hi: Tensor, gen: torch.Generator) -> Tensor:
    """``n`` Gaussian perturbations of ``centers`` (round robin), sd ``sd`` times the width,
    clamped to the box."""
    idx = torch.arange(n) % centers.shape[0]
    eps = torch.randn(n, centers.shape[-1], generator=gen, dtype=centers.dtype)
    return (centers[idx] + eps * sd * (hi - lo)).clamp(lo, hi)


def group_candidates(lin: Lineages, g: int, x_rec: Tensor, score: Tensor, n_cand: int, sd: float,
                     gen: torch.Generator, sobol_seed: int, n_top: int = 4) -> list[tuple[int, Tensor, str]]:
    """Up to ``n_cand`` candidates ``(parent record, new inputs, kind)`` for group ``g``.

    ``score[r]`` ranks records by the plug-in objective of their completion. Half the
    candidates are global (Sobol inputs; random parents), half local (the recommendation's
    inputs for the group, then perturbations of them, for the ``n_top`` best-scoring parent
    records; for CALPHAD, perturbations of the best completions' compositions). The density
    and tensile groups add no inputs: their candidates are the best-scoring records of the
    previous group that have no child there yet. Exact repeats of a record are dropped.
    """
    prob = lin.prob
    ins = GROUP_INPUTS[g]
    out: list[tuple[int, Tensor, str]] = []
    if not ins:
        elig = [r for r in lin.records(g - 1) if not lin.children[r]]
        elig.sort(key=lambda r: -float(score[r]))
        return [(r, torch.zeros(0, dtype=torch.double), "eligible") for r in elig[:n_cand]]
    lo, hi = prob.bounds[0, ins], prob.bounds[1, ins]
    n_glob = n_cand // 2
    n_loc = n_cand - n_glob
    sob = draw_sobol_samples(bounds=prob.bounds[:, ins], n=max(n_glob, 1), q=1, seed=sobol_seed).squeeze(-2)
    if g == 0:
        best = sorted(range(len(lin)), key=lambda r: -float(score[r]))
        cents = [x_rec[ins]]
        for r in best:
            c = lin.completions(x_rec, [r])[0, ins]
            if all(not torch.equal(c, cc) for cc in cents):
                cents.append(c)
            if len(cents) >= n_top:
                break
        loc = torch.cat([x_rec[ins].unsqueeze(0), _perturb(torch.stack(cents), n_loc - 1, sd, lo, hi, gen)])
        cand = [(-1, u, "global") for u in sob[:n_glob]] + [(-1, u, "local") for u in loc]
    else:
        parents = lin.records(g - 1)
        top = sorted(parents, key=lambda r: -float(score[r]))[:n_top]
        cand = []
        for i in range(n_glob):
            r = parents[int(torch.randint(len(parents), (1,), generator=gen))]
            cand.append((r, sob[i], "global"))
        pert = _perturb(x_rec[ins].unsqueeze(0), n_loc, sd, lo, hi, gen)
        for i in range(n_loc):
            r = top[i % len(top)]
            cand.append((r, x_rec[ins].clone() if i < len(top) else pert[i], "local"))
    for r, u, kind in cand:
        if not lin.has_prefix(g, lin.new_prefix(g, r, u)):
            out.append((r, u, kind))
    return out


def inner_set(models, prob: LPBFNetwork, X_baseline: Tensor, x_rec: Tensor, n_sobol: int,
              n_local: int, sigma: float, seed: int) -> Tensor:
    """The inner maximum's discrete set: ``n_sobol`` Sobol points, ``n_local`` points from
    BoTorch's ``sample_points_around_best`` (perturbations, sd ``sigma`` times the box width,
    of the best 5% of ``X_baseline`` by the plug-in objective), and the recommendation."""
    sob = draw_sobol_samples(bounds=prob.bounds, n=n_sobol, q=1, seed=seed).squeeze(-2)
    parts = [sob, x_rec.unsqueeze(0)]
    if n_local > 0 and X_baseline.shape[0] > 0:
        def posterior(X):
            return SimpleNamespace(mean=_plugin_objective(models, prob, X).unsqueeze(-1))

        acq = SimpleNamespace(X_baseline=X_baseline, model=SimpleNamespace(posterior=posterior))
        with torch.random.fork_rng():
            torch.manual_seed(seed)
            loc = sample_points_around_best(acq, n_discrete_points=n_local, sigma=sigma,
                                            bounds=prob.bounds)
        if loc is not None:
            parts.insert(1, loc)
    return torch.cat(parts)


# ---------------------------------------------------------------------------
# The knowledge gradient's inner value
# ---------------------------------------------------------------------------

WINDOW_NODES = (4, 5)  # melt-pool width and depth: the window's modeled arguments


def descendants(dag, nodes) -> set[int]:
    """``nodes`` and every node downstream of them."""
    out = set(nodes)
    for k in topological_order(dag):
        if any(j in out for j in dag.get_parent_nodes(k)):
            out.add(k)
    return out


def propagate_mean_var(models, prob: LPBFNetwork, X: Tensor, batch_ndim: int,
                       known: dict | None = None) -> tuple[Tensor, dict[int, Tensor]]:
    """Plug-in posterior means through the network at the points ``X`` (``G x d``), each
    evaluated on its own (``propagate_mean(..., marginal=True)``), and the latent posterior
    variance of the window nodes (width and depth) given their plug-in inputs.

    ``known`` maps nodes that a fantasy does not change (upstream of the evaluated group) to
    their unconditioned ``(mean, variance)``, so they are not evaluated again. Returns
    ``batch x G x K`` means and ``{4: batch x G, 5: batch x G}`` variances.
    """
    known = known or {}
    dag, aii_all = prob.dag, prob.active_input_indices
    K = prob.n_nodes
    outs: list[Tensor | None] = [None] * K
    var: dict[int, Tensor] = {}
    for k in topological_order(dag):
        if k in known:
            mk, v = known[k]  # C x G, right-aligned against batch x G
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
        x1 = x_in.movedim(-2, 0).unsqueeze(-2)  # G x batch x 1 x d: no G x G covariance
        post = BatchedMultiOutputGPyTorchModel.posterior(models[k], x1)
        outs[k] = post.mean[..., 0, 0].movedim(0, -1)
        if k in WINDOW_NODES:
            var[k] = post.variance[..., 0, 0].movedim(0, -1)
    return torch.stack(torch.broadcast_tensors(*outs), dim=-1), var


def expected_objective(prob: LPBFNetwork, m: Tensor, var: dict[int, Tensor], X: Tensor,
                       xi: Tensor | None) -> Tensor:
    """The window objective with the window in expectation over the melt-pool posterior:
    yield strength's plug-in mean minus the mean violation over ``S`` fixed normal draws
    ``xi`` (``S x 2``) of width and depth (independent GPs) around their plug-in means.

    The plug-in objective (``xi=None``) is concave in the width and depth means near the
    window's edge, where the optimum lies, so a fantasy that spreads them lowers its
    expectation and the knowledge gradient of a single track came out negative; with the
    posterior variance in the window, conditioning on the fantasy keeps the expectation (the
    tower property) for the window's own nodes."""
    if not prob.window:
        return m[..., 9]
    if xi is None:
        return prob.objective(m, X)
    sw = var[4].clamp_min(0).sqrt().unsqueeze(-1)
    sd = var[5].clamp_min(0).sqrt().unsqueeze(-1)
    w = m[..., 4].unsqueeze(-1) + sw * xi[:, 0]
    d = m[..., 5].unsqueeze(-1) + sd * xi[:, 1]
    h = X[..., 8].unsqueeze(-1).expand(w.shape)
    return m[..., 9] - PENALTY * violation(w, d, h).mean(dim=-1)


def lpbf_group_kg(models, prob: LPBFNetwork, nodes: list[int], inputs: dict[int, Tensor],
                  X_inner: Tensor, z: dict, cf: Tensor, chunk: int, xi: Tensor | None,
                  reweight: bool = False) -> Tensor:
    """Knowledge gradient of one evaluation of the group ``nodes`` at each of ``B``
    candidates (``inputs[k]``: ``B x d_k`` GP inputs of node ``k``), on the LPBF network.

    ``mcmc_batch.group_kg_values`` (Manu's), with three changes for this network: the
    inner value is ``expected_objective`` (``xi``: the window's normal draws); with
    ``reweight``, each fantasy reweights the configurations by its likelihood under each
    (``mixture_fantasy_condition(..., return_loglik=True)``, summed over the group's nodes),
    which makes the mixture posterior mean a martingale under the fantasies (with equal
    weights it is not, ``MCMC_DIMENSION.md``'s caveats); and only the nodes downstream of
    the group are evaluated again.
    """
    with torch.no_grad():
        m0, v0 = propagate_mean_var(models, prob, X_inner, batch_ndim=1)
        obj0 = expected_objective(prob, m0, v0, X_inner, xi)  # C x G
        baseline = obj0.mean(dim=-2).max(dim=-1).values
        changed = descendants(prob.dag, nodes)
        known = {k: (m0[..., k], v0.get(k)) for k in range(prob.n_nodes) if k not in changed}
        B = inputs[nodes[0]].shape[0]
        vals = []
        for i in range(0, B, chunk):
            mods = list(models)
            ll = 0.0
            for k in nodes:
                P = inputs[k][i:i + chunk].unsqueeze(-2)
                mods[k], llk = mixture_fantasy_condition(models[k], P, z[k][:, :1], cf, return_loglik=True)
                ll = ll + llk  # b x F x C
            m, v = propagate_mean_var(mods, prob, X_inner, batch_ndim=3, known=known)
            obj = expected_objective(prob, m, v, X_inner, xi)  # b x F x C x G
            if reweight:
                w = torch.softmax(ll, dim=-1)
                val = (obj * w.unsqueeze(-1)).sum(dim=-2).max(dim=-1).values
            else:
                val = obj.mean(dim=-2).max(dim=-1).values
            vals.append(val.mean(dim=-1))
        return torch.cat(vals) - baseline


# ---------------------------------------------------------------------------
# One step and the loop
# ---------------------------------------------------------------------------


def pkgfn_step(models, lin: Lineages, x_rec: Tensor, costs: list[float], args, seed: int,
               only_group: int | None = None) -> dict:
    """The evaluation with the largest knowledge gradient per unit cost over every group's
    candidates. Returns the choice and, per group, the best value found. With ``only_group``
    (a logged step repeated, ``replay_log``), only that group's knowledge gradient is computed;
    the groups before it still draw their candidates, so that the generator reaches it in the
    same state."""
    prob = lin.prob
    K = prob.n_nodes
    F = args.fantasies
    C = num_draws(models[0])
    z = mb.fantasy_normals(F, 1, K, seed=seed + 31)
    cf = torch.arange(F) % C
    S = getattr(args, "window_draws", 16)
    xi = draw_sobol_normal_samples(d=2, n=S, dtype=torch.double, seed=seed + 41) if S > 0 else None
    X_base = lin.completions(x_rec)
    with torch.no_grad():
        score = _plugin_objective(models, prob, X_base)
    X_inner = inner_set(models, prob, X_base, x_rec, args.grid, args.inner_local, args.sab_sigma,
                        seed + 17)
    gen = torch.Generator().manual_seed(seed)
    best = {"value": -math.inf}
    by_group = {}
    for g, name in enumerate(GROUPS):
        if only_group is not None and g > only_group:
            break
        cands = group_candidates(lin, g, x_rec, score, args.n_cand, args.sab_sigma, gen,
                                 sobol_seed=seed + 1 + g)
        if not cands:
            by_group[name] = {"n": 0}
            continue
        if only_group is not None and g < only_group:
            continue
        inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in cands]) for k in GROUP_NODES[g]}
        kg = lpbf_group_kg(models, prob, GROUP_NODES[g], inputs, X_inner, z, cf, args.chunk, xi,
                           reweight=getattr(args, "kg_reweight", False))
        v = kg / costs[g]
        j = int(v.argmax())
        by_group[name] = {"n": len(cands), "kg_per_cost": float(v[j]), "kind": cands[j][2]}
        if float(v[j]) > best["value"]:
            r, u, kind = cands[j]
            best = {"value": float(v[j]), "group": g, "parent": r, "own": u, "kind": kind,
                    "inputs": {k: inputs[k][j] for k in GROUP_NODES[g]}}
    best["by_group"] = by_group
    best["n_inner"] = X_inner.shape[0]
    return best


REPLAY_STEP = re.compile(r"lpbf pkgfn seed (\d+) step (\d+): (\w+) \(kg/cost ([^)]*)\), cost (\S+), "
                         r"regret rec (\S+) refined (\S+), acq ([0-9.]+) s, fit ([0-9.]+) s$")


def read_replay_log(path: str | Path, seed: int) -> list[dict]:
    """A logged run's steps in order, as its log prints them (strings): ``group``, ``kg`` (the
    knowledge gradient per unit cost), ``cost``, the regrets ``rec`` and ``refined``, and the
    step's ``acq`` and ``fit`` seconds. A last line cut short by the process dying does not
    match and is left out; a number the job's log scrub replaced (``<uid>``) is not checked."""
    steps: list[dict] = []
    for line in Path(path).read_text(errors="replace").splitlines():
        m = REPLAY_STEP.search(line)
        if not m or int(m.group(1)) != seed:
            continue
        if int(m.group(2)) != len(steps) + 1:
            raise SystemExit(f"replay log {path}: step {m.group(2)} follows step {len(steps)}")
        steps.append(dict(zip(("group", "kg", "cost", "rec", "refined", "acq", "fit"), m.groups()[2:])))
    return steps


def replay_check(rp: dict, got: dict, kg: float) -> tuple[bool, bool]:
    """Whether a repeated step matches its logged line ``rp``: within the tolerances (group and
    cost exactly, the knowledge gradient per unit cost to 1%, each regret to 1.5e-4) and exactly
    as printed. ``got`` holds the step's figures formatted as the log prints them."""
    known = [k for k in got if "<" not in rp[k]]
    exact = all(got[k] == rp[k] for k in known)
    close = (got["group"] == rp["group"] and ("cost" not in known or got["cost"] == rp["cost"])
             and ("kg" not in known or math.isclose(kg, float(rp["kg"]), rel_tol=0.01, abs_tol=1e-15))
             and all(abs(float(got[k]) - float(rp[k])) < 1.5e-4 for k in ("rec", "refined") if k in known))
    return close, exact


def fit_group(models, data, nodes, args, seed: int, batch: int) -> float:
    """NUTS refit of the evaluated group's nodes (``mb.fit_saas_node``, which ``step3``'s
    node variants patch). Seeds are ``10^7 seed + 100 batch + node``, so runs of thousands of
    steps never reuse another seed's (Manu's runs used ``10^5 seed + ...``)."""
    t0 = time.perf_counter()
    for k in nodes:
        models[k] = mb.fit_saas_node(data.tX[k], data.tY[k], warmup_steps=args.warmup,
                                     num_samples=args.samples, thinning=args.thinning,
                                     seed=10_000_000 * seed + 100 * batch + k)
    return time.perf_counter() - t0


def run_pkgfn_lpbf(seed: int, method: str, args, opt: dict) -> dict:
    """pKGFN on the LPBF network from C's initial design and NUTS fit, until the cost reaches
    that of C's EIFN runs (``n_init + evals`` full passes) or ``max_seconds`` pass."""
    if args.q != 1:
        raise SystemExit("pKGFN on the LPBF network runs at q = 1")
    t_start = time.perf_counter()
    prob = mb.problem()
    X, Y, models, fit0 = mb.initial_fit(prob, seed, args)
    data = mb.NodeData(prob, X, Y)
    lin = Lineages.from_design(prob, X, Y)
    costs = group_costs(getattr(args, "atomization_cost", demo.ATOMIZATION_COST))
    full = sum(costs)
    cost, wall = args.n_init * full, fit0
    budget = (args.n_init + args.evals) * full
    f_star = opt["f"]
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    spend = [0.0] * len(GROUPS)
    n_eval = [0] * len(GROUPS)
    state = {"x_rec": None}
    replay_path = getattr(args, "replay_log", None)
    replay_path = replay_path.format(seed=seed) if replay_path else None
    replay = read_replay_log(replay_path, seed) if replay_path else []
    n_exact = 0

    def record(b, fit_s, acq_s, step=None):
        Xc = lin.complete_inputs()
        X_rec = torch.cat([X_rec_grid, Xc])
        with torch.no_grad():
            x_grid = X_rec[_plugin_objective(models, prob, X_rec).argmax()]
        starts = X_rec if state["x_rec"] is None else torch.cat([X_rec, state["x_rec"].unsqueeze(0)])
        x_ref = refine_recommendation_obj(models, prob, starts, n_starts=args.rec_starts)
        state["x_rec"] = x_ref
        with torch.no_grad():
            yc = prob.objective_true(Xc)
            e = {"batch": b, "cost": cost, "wall": wall, "fit_seconds": fit_s, "acq_seconds": acq_s,
                 "regret_recommended": f_star - float(prob.objective_true(x_grid.unsqueeze(0))),
                 "regret_refined": f_star - float(prob.objective_true(x_ref.unsqueeze(0))),
                 "regret_best_completed": f_star - float(yc.max()),
                 "n_complete": int(Xc.shape[0]), "x_refined": x_ref.tolist(),
                 "spend": list(spend), "n_eval": list(n_eval)}
        if step is not None:
            e.update({"group": GROUPS[step["group"]], "parent": step["parent"],
                      "own": step["own"].tolist(), "kind": step["kind"], "kg_per_cost": step["value"],
                      "by_group": step["by_group"], "n_inner": step["n_inner"]})
        return e

    hist = [record(0, fit0, 0.0)]
    b, truncated = 0, False
    while cost < budget:
        if b >= args.max_batches or time.perf_counter() - t_start > args.max_seconds:
            truncated = True
            break
        b += 1
        rp = replay[b - 1] if b <= len(replay) else None
        t0 = time.perf_counter()
        step = pkgfn_step(models, lin, state["x_rec"], costs, args, seed=1000 * seed + b,
                          only_group=GROUPS.index(rp["group"]) if rp else None)
        if "group" not in step:
            raise SystemExit(f"replay of seed {seed} step {b}: no {rp['group']} candidates")
        g, r, u = step["group"], step["parent"], step["own"]
        obs, true = lin.evaluate(g, r, u)
        acq_s = time.perf_counter() - t0
        lin.add(g, r, lin.new_prefix(g, r, u), obs, true, batch=b)
        for k in GROUP_NODES[g]:
            data.add(k, step["inputs"][k], torch.tensor(obs[k], dtype=torch.double))
        cost += costs[g]
        spend[g] += costs[g]
        n_eval[g] += 1
        fit_s = fit_group(models, data, GROUP_NODES[g], args, seed, b)
        wall += float(rp["acq"]) + float(rp["fit"]) if rp else acq_s + fit_s
        hist.append(record(b, fit_s, acq_s, step))
        h = hist[-1]
        print(f"  lpbf pkgfn seed {seed} step {b}: {GROUPS[g]} (kg/cost {step['value']:.3g}), cost {cost:.0f}, "
              f"regret rec {h['regret_recommended']:.4f} refined {h['regret_refined']:.4f}, "
              f"acq {acq_s:.1f} s, fit {fit_s:.1f} s" + (" (replayed)" if rp else ""), flush=True)
        if rp:
            h.update({"replayed": True, "acq_seconds_log": float(rp["acq"]), "fit_seconds_log": float(rp["fit"])})
            got = {"group": GROUPS[g], "kg": f"{step['value']:.3g}", "cost": f"{cost:.0f}",
                   "rec": f"{h['regret_recommended']:.4f}", "refined": f"{h['regret_refined']:.4f}"}
            close, exact = replay_check(rp, got, step["value"])
            if not close:
                raise SystemExit(f"replay of seed {seed} step {b} differs from its log: {got} against {rp}")
            n_exact += exact
            if b == len(replay):
                print(f"  replayed {b} logged steps ({n_exact} exactly as logged); carrying on", flush=True)
    out = {"history": hist, "problem": "lpbf", "window": prob.window, "noise_sd": prob.noise_sd.tolist(),
           "groups": GROUPS, "group_costs": costs, "full_cost": full, "budget": budget,
           "truncated": truncated, "records": lin.to_json(), "spend": spend, "n_eval": n_eval}
    if replay_path:
        out["replay"] = {"log": replay_path, "sha256": hashlib.sha256(Path(replay_path).read_bytes()).hexdigest(),
                         "steps": len(replay), "replayed": min(b, len(replay)), "exact": n_exact}
    return out
