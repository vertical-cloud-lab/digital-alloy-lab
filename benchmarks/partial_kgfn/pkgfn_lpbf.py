"""pKGFN on the LPBF network: evaluation groups, lineages and a shared atomization cost.

Each step evaluates one group of nodes: the experiment with the largest knowledge gradient
per unit cost, over every group's candidates. The groups are the file's experiments
(``bofn_expanded_demo.py``), in the order a sample goes through them:

========  ===========================  =====================  =======================  ====
group     experiment                   new inputs             nodes observed           cost
========  ===========================  =====================  =======================  ====
calphad   CALPHAD screening            composition (3)        0 phase fraction,           1
                                                              1 solidification range
powder    atomize one composition;     atomization (2)        2 D50,                    300
          PSD, flowability, density                           3 apparent density
energy    single tracks                power, speed, spot     4 width, 5 depth          100
scan      multi-track pads             hatch, rotation,       6 layer quality           100
                                       contour
thermal   thermal monitoring           preheat, dwell         7 residual stress          50
density   density cube                 none                   8 part density            200
mech      tensile test                 none                   9 yield strength          300
========  ===========================  =====================  =======================  ====

Every evaluation is a record of a lineage (``Lineages``): its parent is the record of the
previous group that made its material, and a downstream candidate is a parent record plus
the group's new inputs. Its GP inputs take the parent outputs observed along that one
lineage. The 16 initial full evaluations are 16 complete lineages. Atomization is paid once
per powder, in the powder group, so a full pass through the seven groups costs 1051, what one
EIFN evaluation costs.

The knowledge gradient of a candidate (``lpbf_group_kg``) is the expected increase, over
fantasies of the group's observations, of the inner value: the maximum over a discrete set of
full inputs (``inner_set``) of the configuration-averaged objective of the plug-in node means,
with the process window in expectation over the melt-pool width and depth
(``expected_objective``). Fantasy f is drawn from configuration ``f mod C``, and every
configuration is conditioned on it (``mixture_fantasy_condition``). ``BACKGROUND.md`` explains
these choices.

Shapes: ``b`` candidates, ``F`` fantasies, ``C`` configurations (NUTS draws), ``G`` points of
the inner set, ``K`` nodes, ``d`` inputs.
"""

from __future__ import annotations

import math
import time
from types import SimpleNamespace

import torch
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.optim.initializers import sample_points_around_best
from botorch.utils.sampling import draw_sobol_normal_samples, draw_sobol_samples
from linear_operator.utils.cholesky import psd_safe_cholesky

from benchmarks.partial_kgfn.lpbf_problem import PENALTY, LPBFNetwork, _noise, demo, violation
from benchmarks.partial_kgfn.saas_network import (
    fit_node,
    initial_fit,
    median_node,
    node_data,
    plugin_objective,
    refine_recommendation,
)

GROUPS = ["calphad", "powder", "energy", "scan", "thermal", "density", "mech"]
GROUP_NODES = [[0, 1], [2, 3], [4, 5], [6], [7], [8], [9]]
GROUP_INPUTS = [[0, 1, 2], [3, 4], [5, 6, 7], [8, 9, 10], [11, 12], [], []]
END = [3, 5, 8, 11, 13, 13, 13]  # a record of group g has fixed inputs 0..END[g]-1
NODE_GROUP = {k: g for g, ks in enumerate(GROUP_NODES) for k in ks}
WINDOW_NODES = (4, 5)  # melt-pool width and depth: the window's modeled arguments

# The stored runs' settings (issue 464; ``READING_GUIDE.md`` has the command line).
SETTINGS = {
    "n_init": 16, "evals": 24,  # the budget: the cost of n_init + evals full passes
    "nodes": "saas",  # "saas": option (a), the aligned NUTS draws; "point": option (d), their median
    "warmup": 128, "samples": 64, "thinning": 8,  # NUTS: 8 draws per node
    "fantasies": 8,  # fantasy observations per candidate
    "window_draws": 16,  # normal draws of melt-pool width and depth for the expected window
    "grid": 128, "inner_local": 128, "sab_sigma": 0.025,  # the inner set: Sobol and local points
    "n_cand": 16,  # candidates per group and step
    "chunk": 2,  # candidates scored at once, to bound memory (option (d) ran with 8)
    "rec_starts": 3,  # L-BFGS-B starts of the refined recommendation
    "atomization_cost": demo.ATOMIZATION_COST,  # 200; the one-tenth variant used 20
    "window": True,  # the process window in the objective
    "max_batches": math.inf, "max_seconds": math.inf,  # no cap (the long runs had 48 h for (a), 9 h for (d))
}


def group_costs(atomization=demo.ATOMIZATION_COST):
    """Cost of one evaluation of each group (USD, ``bofn_expanded_demo.NODE_COSTS``)."""
    c = demo.NODE_COSTS
    return [c["calphad"], atomization + c["powder_psd"] + c["powder_flow"] + c["powder_dens"],
            c["energy"], c["scan"], c["thermal"], c["density"], c["mech"]]


# ---------------------------------------------------------------------------
# Lineages
# ---------------------------------------------------------------------------


class Lineages:
    """Every evaluation as a record: its group, parent record, inputs, observations, truth.

    A record's parent is the record of the previous group whose material it used (-1 for a
    CALPHAD record). ``prefix[r]`` holds inputs ``0..END[g]-1`` of record ``r`` (its own and its
    ancestors'); ``obs[r]`` and ``true[r]`` map each node of the record's group to its value."""

    def __init__(self, prob):
        self.prob = prob
        self.group, self.parent, self.prefix, self.obs, self.true, self.batch = [], [], [], [], [], []
        self.children = []  # the records whose parent is each record

    def __len__(self):
        return len(self.group)

    def add(self, g, parent, prefix, obs, true, batch):
        r = len(self.group)
        self.group.append(g)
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
    def from_design(cls, prob, X, Y):
        """The initial full evaluations as complete lineages, with their observations ``Y``."""
        lin = cls(prob)
        with torch.no_grad():
            Yt = prob.evaluate_true(X)
        for i in range(X.shape[0]):
            parent = -1
            for g, ks in enumerate(GROUP_NODES):
                parent = lin.add(g, parent, X[i, :END[g]], {k: float(Y[i, k]) for k in ks},
                                 {k: float(Yt[i, k]) for k in ks}, batch=0)
        return lin

    def records(self, g):
        return [r for r, gg in enumerate(self.group) if gg == g]

    def lineage_obs(self, r):
        """Observed values of every node on record ``r``'s lineage (it and its ancestors)."""
        out = {}
        while r >= 0:
            out.update(self.obs[r])
            r = self.parent[r]
        return out

    def node_input(self, k, parent, own):
        """GP input of node ``k`` (its own inputs, then its parents) for a new record of ``k``'s
        group with parent record ``parent`` and new inputs ``own``."""
        val = dict(zip(GROUP_INPUTS[NODE_GROUP[k]], own.tolist()))
        par = self.lineage_obs(parent) if parent >= 0 else {}
        return torch.tensor([val[i] for i in self.prob.active_input_indices[k]]
                            + [par[j] for j in self.prob.parent_nodes[k]], dtype=torch.double)

    def new_prefix(self, g, parent, own):
        """Inputs ``0..END[g]-1`` of a new record of group ``g``: its parent's, then its own."""
        return own.to(torch.double) if parent < 0 else torch.cat([self.prefix[parent], own.to(torch.double)])

    def evaluate(self, g, parent, own):
        """True values and noisy observations of group ``g``'s nodes for a new record. The noise
        is a fixed function of the record's inputs and group."""
        prefix = self.new_prefix(g, parent, own)
        # the inputs of later groups do not reach this group's nodes: zeros stand in for them
        x = torch.cat([prefix, torch.zeros(self.prob.dim - prefix.shape[-1], dtype=torch.double)])
        with torch.no_grad():
            yt = self.prob.evaluate_true(x.unsqueeze(0))[0]
        ks = GROUP_NODES[g]
        eps = _noise(prefix.unsqueeze(0), len(ks), self.prob.noise_salt + b"-pkgfn-" + GROUPS[g].encode())[0]
        true = {k: float(yt[k]) for k in ks}
        obs = {k: float(yt[k] + self.prob.noise_sd[k] * eps[i]) for i, k in enumerate(ks)}
        return obs, true

    def completions(self, x_rec, rs=None):
        """Each record's inputs, followed by ``x_rec``'s for the groups it has not reached."""
        rs = range(len(self)) if rs is None else rs
        if not len(rs):
            return x_rec.new_zeros(0, x_rec.shape[-1])
        return torch.stack([torch.cat([self.prefix[r], x_rec[END[self.group[r]]:]]) for r in rs])

    def complete_inputs(self):
        """Inputs of the complete lineages (records of the last group)."""
        return torch.stack([self.prefix[r] for r in self.records(len(GROUPS) - 1)])

    def has_prefix(self, g, prefix):
        return any(torch.equal(self.prefix[r], prefix) for r in self.records(g))

    def to_json(self):
        return [{"group": GROUPS[g], "parent": p, "inputs": x.tolist(),
                 "obs": {str(k): v for k, v in o.items()}, "true": {str(k): v for k, v in t.items()}, "batch": b}
                for g, p, x, o, t, b in zip(self.group, self.parent, self.prefix, self.obs, self.true, self.batch)]


# ---------------------------------------------------------------------------
# Candidates and the inner maximum's set
# ---------------------------------------------------------------------------


def _perturb(centers, n, sd, lo, hi, gen):
    """``n`` Gaussian perturbations of ``centers`` (round robin), sd ``sd`` times the box
    width, clamped to the box."""
    idx = torch.arange(n) % centers.shape[0]
    eps = torch.randn(n, centers.shape[-1], generator=gen, dtype=centers.dtype)
    return (centers[idx] + eps * sd * (hi - lo)).clamp(lo, hi)


def group_candidates(lin, g, x_rec, score, n_cand, sd, gen, sobol_seed, n_top=4):
    """Up to ``n_cand`` candidates ``(parent record, new inputs, kind)`` for group ``g``.

    ``score[r]`` ranks records by the plug-in objective of their completion. Half the
    candidates are global (Sobol inputs, random parents) and half local (the recommendation's
    inputs for the group, as they are and perturbed, for the ``n_top`` best parent records;
    for CALPHAD, the recommendation's composition, and perturbations of it and of the best
    completions' compositions). The density and
    tensile groups add no inputs: their candidates are the best records of the previous group
    with no child there yet. Exact repeats of a record are dropped."""
    prob = lin.prob
    ins = GROUP_INPUTS[g]
    if not ins:
        elig = [r for r in lin.records(g - 1) if not lin.children[r]]
        elig.sort(key=lambda r: -float(score[r]))
        return [(r, torch.zeros(0, dtype=torch.double), "eligible") for r in elig[:n_cand]]
    lo, hi = prob.bounds[0, ins], prob.bounds[1, ins]
    n_glob = n_cand // 2
    n_loc = n_cand - n_glob
    sob = draw_sobol_samples(bounds=prob.bounds[:, ins], n=max(n_glob, 1), q=1, seed=sobol_seed).squeeze(-2)
    if g == 0:
        cents = [x_rec[ins]]
        for r in sorted(range(len(lin)), key=lambda r: -float(score[r])):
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
        pert = _perturb(x_rec[ins].unsqueeze(0), n_loc, sd, lo, hi, gen)  # the first len(top) go unused
        for i in range(n_loc):
            cand.append((top[i % len(top)], x_rec[ins].clone() if i < len(top) else pert[i], "local"))
    return [(r, u, kind) for r, u, kind in cand if not lin.has_prefix(g, lin.new_prefix(g, r, u))]


def inner_set(models, prob, X_baseline, x_rec, n_sobol, n_local, sigma, seed):
    """The inner maximum's discrete set: ``n_sobol`` Sobol points, ``n_local`` points from
    BoTorch's ``sample_points_around_best`` (perturbations, sd ``sigma`` times the box width,
    of the best 5% of ``X_baseline`` by the plug-in objective), and the recommendation."""
    sob = draw_sobol_samples(bounds=prob.bounds, n=n_sobol, q=1, seed=seed).squeeze(-2)
    parts = [sob, x_rec.unsqueeze(0)]
    if n_local > 0 and X_baseline.shape[0] > 0:
        # sample_points_around_best ranks acq.X_baseline by acq.model.posterior(X).mean
        def posterior(X):
            return SimpleNamespace(mean=plugin_objective(models, prob, X).unsqueeze(-1))

        acq = SimpleNamespace(X_baseline=X_baseline, model=SimpleNamespace(posterior=posterior))
        with torch.random.fork_rng():
            torch.manual_seed(seed)
            loc = sample_points_around_best(acq, n_discrete_points=n_local, sigma=sigma, bounds=prob.bounds)
        if loc is not None:
            parts.insert(1, loc)
    return torch.cat(parts)


# ---------------------------------------------------------------------------
# The knowledge gradient
# ---------------------------------------------------------------------------


def descendants(parents, nodes):
    """``nodes`` and every node downstream of them (parents come before their children)."""
    out = set(nodes)
    for k, ps in enumerate(parents):
        if any(j in out for j in ps):
            out.add(k)
    return out


def propagate_mean_var(models, prob, X, batch_ndim, known=None):
    """Plug-in means of every node at the points ``X`` (``G x d``), and the posterior variance
    of the window nodes. Each point is evaluated on its own: no ``G x G`` covariance.

    ``batch_ndim`` is the number of batch dimensions of the models: 1 (``C``) as fitted, 3
    (``b x F x C``) once a group's nodes are conditioned on fantasies. ``known`` maps the nodes
    that the fantasies do not change to their means and variances as fitted (``C x G``). Returns
    ``batch x G x K`` means and ``{4: batch x G, 5: batch x G}`` variances.

    An example: the energy group's fantasies for ``b = 2`` candidates, ``F = C = 8`` and
    ``G = 257`` (``batch_ndim = 3``).

    - Nodes 0-3 are upstream of the group, so they are in ``known``. Their ``8 x 257`` means
      are padded to ``1 x 1 x 8 x 257``, which lines up with ``2 x 8 x 8 x 257``.
    - Node 4, the width, takes inputs 5-7 and the outputs of nodes 2 and 3. The inputs, padded
      to ``1 x 1 x 1 x 257 x 3``, are joined to the parents' means, ``1 x 1 x 8 x 257 x 2``,
      as ``1 x 1 x 8 x 257 x 5``. Moving the 257 points to the front (``257 x 1 x 1 x 8 x 1 x
      5``) makes each point a batch of its own. The node's fantasy model has batch ``2 x 8 x 8``,
      so its posterior mean is ``257 x 2 x 8 x 8 x 1 x 1``, returned as ``2 x 8 x 8 x 257``.
    - Node 6, downstream of the width and depth, keeps its fitted model (batch 8). Its parents'
      means carry the ``2 x 8 x 8`` batch, and the model's batch lines up with the last 8.
    """
    known = known or {}
    outs, var = [], {}
    for k, model in enumerate(models):
        if k in known:
            mk, v = known[k]  # C x G, padded on the left to batch x G
            pad = (1,) * (batch_ndim + 1 - mk.dim())
            outs.append(mk.reshape(pad + mk.shape))
            if k in WINDOW_NODES:
                var[k] = v.reshape(pad + v.shape)
            continue
        active = prob.active_input_indices[k]
        x = X[..., active].reshape((1,) * batch_ndim + (X.shape[-2], len(active)))
        if prob.parent_nodes[k]:
            par = torch.stack(torch.broadcast_tensors(*[outs[j] for j in prob.parent_nodes[k]]), dim=-1)
            x = torch.cat([x.expand(par.shape[:-1] + (len(active),)), par], dim=-1)
        x1 = x.movedim(-2, 0).unsqueeze(-2)  # G x batch x 1 x d: each point on its own
        post = BatchedMultiOutputGPyTorchModel.posterior(model, x1)
        outs.append(post.mean[..., 0, 0].movedim(0, -1))
        if k in WINDOW_NODES:
            var[k] = post.variance[..., 0, 0].movedim(0, -1)
    return torch.stack(torch.broadcast_tensors(*outs), dim=-1), var


def expected_objective(prob, m, var, X, xi):
    """The objective with the window in expectation: yield strength's plug-in mean minus the
    mean violation over the normal draws ``xi`` (``S x 2``) of width and depth around their
    plug-in means, with each node's own posterior variance at its plug-in inputs (the
    uncertainty of the nodes upstream is not carried). ``xi=None`` is the plug-in objective.

    Near the window's edge, where the optimum lies, the plug-in objective is concave in the
    width and depth means, so any fantasy that spreads them lowers it, and with the plug-in
    window the knowledge gradient of every single track came out negative (``BACKGROUND.md``).
    In expectation over width and depth, that bias is gone."""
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


def mixture_fantasy_condition(model, P, z, config_of_fantasy):
    """``model`` (batch ``C``) conditioned on ``F`` fantasy observations at the points ``P``
    (``b x n x d``: ``n`` points for each of ``b`` candidates; pKGFN has ``n = 1``), each
    fantasy given to every configuration: GP ``(i, f, c)`` is configuration ``c`` conditioned
    on candidate ``i``'s fantasy ``f``. The result's training data, and so its posterior, have
    batch ``b x F x C`` (its ``batch_shape`` attribute still says ``C``).

    Fantasy f is an observation drawn from configuration ``config_of_fantasy[f]``, with
    observation noise, from the standard normals ``z[f]`` (``n`` of them). Giving it to every
    configuration makes the fantasy posterior mean the mixture over configurations of one
    coherent update, with the configurations' weights left equal (``BACKGROUND.md``).

    For the width node of ``b = 2`` candidates (``n = 1``, ``d = 5``, ``F = C = 8``): the
    posterior at ``P`` has means ``2 x 8 x 1`` and Cholesky factors ``2 x 8 x 1 x 1``, one per
    configuration; the fantasies are ``2 x 8 x 1``, one per fantasy; each is given to every
    configuration as targets ``2 x 8 x 8 x 1 x 1`` at inputs ``2 x 8 x 8 x 1 x 5``."""
    b, n, d = P.shape
    F = z.shape[0]
    post = BatchedMultiOutputGPyTorchModel.posterior(model, P.reshape(b, 1, n, d), observation_noise=True)
    mean = post.mean[..., 0]  # b x C x n
    L = psd_safe_cholesky(post.distribution.lazy_covariance_matrix.to_dense())  # b x C x n x n
    C = mean.shape[-2]
    cf = config_of_fantasy
    y = mean.index_select(-2, cf) + (L.index_select(-3, cf) @ z.unsqueeze(-1)).squeeze(-1)  # b x F x n
    Y_cond = y.reshape(b, F, 1, n).expand(b, F, C, n).unsqueeze(-1)
    X_cond = P.reshape(b, 1, 1, n, d).expand(b, F, C, n, d)
    # condition_on_observations applies the model's input and outcome transforms to X_cond and Y_cond
    return model.condition_on_observations(X=X_cond, Y=Y_cond)


def lpbf_group_kg(models, prob, nodes, inputs, X_inner, z, cf, chunk, xi):
    """Knowledge gradient of one evaluation of the group ``nodes`` at each of ``b`` candidates
    (``inputs[k]``: ``b x d_k`` GP inputs of node ``k``).

    Each chunk of candidates conditions the group's nodes on ``F`` fantasies (``z[k]``:
    ``F x 1`` normals; ``cf``: each fantasy's configuration), and only the group's nodes and
    those downstream of them are evaluated again. The value is the fantasy-averaged inner
    maximum minus the current one."""
    with torch.no_grad():
        m0, v0 = propagate_mean_var(models, prob, X_inner, batch_ndim=1)
        baseline = expected_objective(prob, m0, v0, X_inner, xi).mean(dim=-2).max(dim=-1).values
        changed = descendants(prob.parent_nodes, nodes)
        known = {k: (m0[..., k], v0.get(k)) for k in range(prob.n_nodes) if k not in changed}
        vals = []
        for i in range(0, inputs[nodes[0]].shape[0], chunk):
            mods = list(models)
            for k in nodes:
                mods[k] = mixture_fantasy_condition(models[k], inputs[k][i:i + chunk].unsqueeze(-2), z[k], cf)
            m, v = propagate_mean_var(mods, prob, X_inner, batch_ndim=3, known=known)
            obj = expected_objective(prob, m, v, X_inner, xi)  # b x F x C x G
            vals.append(obj.mean(dim=-2).max(dim=-1).values.mean(dim=-1))
        return torch.cat(vals) - baseline


# ---------------------------------------------------------------------------
# One step and the loop
# ---------------------------------------------------------------------------


def step_setup(models, lin, x_rec, args, seed):
    """What a step fixes from its seed before it scores anything: each node's ``F x 1``
    fantasy normals, the configuration each fantasy is drawn from, the window draws, the inner
    set, and every group's candidates (drawn in group order from one generator)."""
    prob = lin.prob
    F, C = args.fantasies, models[0].batch_shape[0]
    zz = draw_sobol_normal_samples(d=prob.n_nodes, n=F, dtype=torch.double, seed=seed + 31)
    z = {k: zz[:, k:k + 1] for k in range(prob.n_nodes)}
    cf = torch.arange(F) % C
    xi = None
    if args.window_draws > 0:
        xi = draw_sobol_normal_samples(d=2, n=args.window_draws, dtype=torch.double, seed=seed + 41)
    X_base = lin.completions(x_rec)
    score = plugin_objective(models, prob, X_base)
    X_inner = inner_set(models, prob, X_base, x_rec, args.grid, args.inner_local, args.sab_sigma, seed + 17)
    gen = torch.Generator().manual_seed(seed)
    cands = [group_candidates(lin, g, x_rec, score, args.n_cand, args.sab_sigma, gen, sobol_seed=seed + 1 + g)
             for g in range(len(GROUPS))]
    return z, cf, xi, X_inner, cands


def pkgfn_step(models, lin, x_rec, costs, args, seed):
    """The evaluation with the largest knowledge gradient per unit cost over every group's
    candidates, and per group the best value found."""
    z, cf, xi, X_inner, cands = step_setup(models, lin, x_rec, args, seed)
    best, by_group = {"value": -math.inf}, {}
    for g, name in enumerate(GROUPS):
        if not cands[g]:
            by_group[name] = {"n": 0}
            continue
        inputs = {k: torch.stack([lin.node_input(k, r, u) for r, u, _ in cands[g]]) for k in GROUP_NODES[g]}
        v = lpbf_group_kg(models, lin.prob, GROUP_NODES[g], inputs, X_inner, z, cf, args.chunk, xi) / costs[g]
        j = int(v.argmax())
        by_group[name] = {"n": len(cands[g]), "kg_per_cost": float(v[j]), "kind": cands[g][j][2]}
        if float(v[j]) > best["value"]:
            r, u, kind = cands[g][j]
            best = {"value": float(v[j]), "group": g, "parent": r, "own": u, "kind": kind,
                    "inputs": {k: inputs[k][j] for k in GROUP_NODES[g]}}
    best["by_group"] = by_group
    best["n_inner"] = X_inner.shape[0]
    return best


def fit_group(models, tX, tY, nodes, args, seed, batch):
    """NUTS refit of the evaluated group's nodes from the seeds ``10^7 seed + 100 batch +
    node``; with ``args.nodes == "point"`` (option (d)), the median of the draws."""
    t0 = time.perf_counter()
    for k in nodes:
        models[k] = fit_node(tX[k], tY[k], seed=10_000_000 * seed + 100 * batch + k, warmup=args.warmup,
                             samples=args.samples, thinning=args.thinning)
        if args.nodes == "point":
            models[k] = median_node(models[k])
    return time.perf_counter() - t0


def run_pkgfn_lpbf(seed, args, f_star, init_dir, choose_step=None):
    """pKGFN from the shared initial design and NUTS fit. ``args`` has the fields of
    ``SETTINGS``. The budget is that of the EIFN runs (``n_init + evals`` full passes), and it
    is strict: each step is chosen as if there were no budget, and the run stops when the chosen
    step costs more than what is left, rather than switch to a cheaper group. It also stops after
    ``max_batches`` steps or ``max_seconds`` (``truncated``).

    ``choose_step`` can stand in for ``pkgfn_step``: ``orc/pkgfn_replay.py`` uses it to repeat
    the steps of a logged run."""
    t_start = time.perf_counter()
    choose_step = choose_step or pkgfn_step
    prob = LPBFNetwork(window=args.window)
    X, Y, models, fit0 = initial_fit(prob, seed, init_dir, args.n_init)
    if args.nodes == "point":
        models = [median_node(m) for m in models]
    tX, tY = node_data(prob, X, Y)
    lin = Lineages.from_design(prob, X, Y)
    costs = group_costs(args.atomization_cost)
    full = sum(costs)
    cost, wall = args.n_init * full, fit0
    budget = (args.n_init + args.evals) * full
    X_rec_grid = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    spend, n_eval = [0.0] * len(GROUPS), [0] * len(GROUPS)
    x_rec = None

    def record(b, fit_s, acq_s, step=None):
        """Regrets after step ``b``. The refined recommendation also starts from the last one."""
        nonlocal x_rec
        Xc = lin.complete_inputs()
        X_rec = torch.cat([X_rec_grid, Xc])
        x_grid = X_rec[plugin_objective(models, prob, X_rec).argmax()]
        starts = X_rec if x_rec is None else torch.cat([X_rec, x_rec.unsqueeze(0)])
        x_rec = refine_recommendation(models, prob, starts, n_starts=args.rec_starts)
        with torch.no_grad():
            e = {"batch": b, "cost": cost, "wall": wall, "fit_seconds": fit_s, "acq_seconds": acq_s,
                 "regret_recommended": f_star - float(prob.objective_true(x_grid.unsqueeze(0))),
                 "regret_refined": f_star - float(prob.objective_true(x_rec.unsqueeze(0))),
                 "regret_best_completed": f_star - float(prob.objective_true(Xc).max()),
                 "n_complete": int(Xc.shape[0]), "x_refined": x_rec.tolist(),
                 "spend": list(spend), "n_eval": list(n_eval)}
        if step is not None:
            e.update({"group": GROUPS[step["group"]], "parent": step["parent"], "own": step["own"].tolist(),
                      "kind": step["kind"], "kg_per_cost": step["value"], "by_group": step["by_group"],
                      "n_inner": step["n_inner"]})
        return e

    hist = [record(0, fit0, 0.0)]
    b, truncated = 0, False
    while cost < budget:
        if b >= args.max_batches or time.perf_counter() - t_start > args.max_seconds:
            truncated = True
            break
        b += 1
        t0 = time.perf_counter()
        step = choose_step(models, lin, x_rec, costs, args, seed=1000 * seed + b)
        g, r, u = step["group"], step["parent"], step["own"]
        if cost + costs[g] > budget:
            print(f"  lpbf pkgfn seed {seed}: stopping, as the {GROUPS[g]} step it chose costs {costs[g]:.0f} "
                  f"and {budget - cost:.0f} is left", flush=True)
            break
        obs, true = lin.evaluate(g, r, u)
        acq_s = time.perf_counter() - t0
        lin.add(g, r, lin.new_prefix(g, r, u), obs, true, batch=b)
        for k in GROUP_NODES[g]:
            tX[k] = torch.cat([tX[k], step["inputs"][k].reshape(1, -1)])
            tY[k] = torch.cat([tY[k], torch.tensor(obs[k], dtype=torch.double).reshape(1, 1)])
        cost += costs[g]
        spend[g] += costs[g]
        n_eval[g] += 1
        fit_s = fit_group(models, tX, tY, GROUP_NODES[g], args, seed, b)
        wall += acq_s + fit_s
        h = record(b, fit_s, acq_s, step)
        hist.append(h)
        print(f"  lpbf pkgfn seed {seed} step {b}: {GROUPS[g]} (kg/cost {step['value']:.3g}), cost {cost:.0f}, "
              f"regret rec {h['regret_recommended']:.4f} refined {h['regret_refined']:.4f}, "
              f"acq {acq_s:.1f} s, fit {fit_s:.1f} s", flush=True)
    return {"history": hist, "problem": "lpbf", "window": prob.window, "noise_sd": prob.noise_sd.tolist(),
            "groups": GROUPS, "group_costs": costs, "full_cost": full, "budget": budget, "truncated": truncated,
            "records": lin.to_json(), "spend": spend, "n_eval": n_eval}
