"""What the calendar methods share: node models, network samples with measured powders, the
expected improvement with pending points, the recommendation, and booking through the ledger.

The models see the 18-column augmented input of ``lpbf_calphad`` (the 13 inputs, the normalized
composition, CALPHAD's two features). A point can carry its powder's measured D50 and apparent
density: an evaluation on a powder already made, or bought, uses what was measured instead of
drawing D50 and density again from their GPs (as ``eifn_lpbf.search_reuse`` does). Such points are
written as 16 columns, ``[13 inputs, D50, apparent density, 1]``; a point whose powder is not yet
measured has ``[13 inputs, 0, 0, 0]``.
"""

from __future__ import annotations

import math
import time

import torch
from botorch.acquisition import AcquisitionFunction
from botorch.acquisition.logei import TAU_MAX, TAU_RELU
from botorch.models.gpytorch import BatchedMultiOutputGPyTorchModel
from botorch.utils.safe_math import fatmax, log_fatplus, logmeanexp
from botorch.utils.sampling import draw_sobol_normal_samples, draw_sobol_samples
from botorch.utils.transforms import concatenate_pending_points, t_batch_mode_transform
from linear_operator.utils.cholesky import psd_safe_cholesky
from scipy.optimize import minimize

from benchmarks.partial_kgfn.composition import lpbf_calphad as L
from benchmarks.partial_kgfn.saas_network import fit_node

D13, D16 = 13, 16
KNOWN = [13, 14]  # measured D50 and apparent density in a 16-column point
FLAG = 15
GROUP_OF_EXPERIMENT = {"first_run": "powder", "energy": "energy", "scan": "scan", "thermal": "thermal",
                       "density": "density", "mech": "mech"}
NODES_OF = {"powder": [0, 1], "energy": [2, 3], "scan": [4], "thermal": [5], "density": [6], "mech": [7]}
INPUTS_OF = {"powder": [0, 1, 2, 3, 4], "energy": [5, 6, 7], "scan": [8, 9, 10], "thermal": [11, 12],
             "density": [], "mech": []}
EXPERIMENTS = ["energy", "scan", "thermal", "density", "mech"]  # the downstream experiments, in order


def as16(X13, known=None):
    """16-column points from 13 inputs and measured (D50, density) rows (``None``: not measured)."""
    X13 = torch.as_tensor(X13, dtype=torch.double).reshape(-1, D13)
    extra = torch.zeros(X13.shape[0], 3, dtype=torch.double)
    if known is not None:
        k = torch.as_tensor(known, dtype=torch.double).reshape(-1, 2)
        extra[:, :2], extra[:, 2] = k, 1.0
    return torch.cat([X13, extra], dim=-1)


# ---------------------------------------------------------------------------
# Node models
# ---------------------------------------------------------------------------


class NodeData:
    """Each node's training rows (GP input, observation), and its fitted SAAS GP."""

    def __init__(self, prob, settings, seed):
        self.prob, self.s, self.seed = prob, settings, seed
        self.tX = [torch.zeros(0, d) for d in prob.node_dims]
        self.tY = [torch.zeros(0, 1) for _ in range(prob.n_nodes)]
        self.models = [None] * prob.n_nodes
        self.stale = set(range(prob.n_nodes))
        self.n_fits = 0
        self.fit_seconds = 0.0

    def add(self, k, x, y):
        self.tX[k] = torch.cat([self.tX[k], torch.as_tensor(x, dtype=torch.double).reshape(1, -1)])
        self.tY[k] = torch.cat([self.tY[k], torch.tensor([[float(y)]], dtype=torch.double)])
        self.stale.add(k)

    def refit(self):
        """Refit the nodes that got rows since their last fit (NUTS, seeds fixed by seed, fit
        count and node)."""
        t0 = time.perf_counter()
        for k in sorted(self.stale):
            self.n_fits += 1
            self.models[k] = fit_node(self.tX[k], self.tY[k], seed=10_000_000 * self.seed + 1000 * self.n_fits + k,
                                      warmup=self.s["warmup"], samples=self.s["samples"], thinning=self.s["thinning"])
        refitted = sorted(self.stale)
        self.stale = set()
        self.fit_seconds += time.perf_counter() - t0
        return refitted


# ---------------------------------------------------------------------------
# Samples of the network, and its expected improvement with pending points
# ---------------------------------------------------------------------------


def sample_nodes(models, prob, Z, z, known=None):
    """Samples of every node at the augmented inputs ``Z`` (``b x q x 18``) from the standard
    normals ``z`` (``n x 1 x q x K``): ``n x b x C x q x K``, aligned draws (option (a)), as
    ``saas_network.sample_nodes``. ``known`` = (values ``b x q x 2``, mask ``b x q``): where the mask
    is 1, nodes 0 and 1 are the measured D50 and density instead of samples."""
    z = z.unsqueeze(-3)
    outs = []
    for k, model in enumerate(models):
        act = prob.active_input_indices[k]
        x = Z[..., act]
        x = x.reshape(x.shape[:-2] + (1,) + x.shape[-2:])  # b x 1 x q x d_k
        if prob.parent_nodes[k]:
            par = torch.stack([outs[j] for j in prob.parent_nodes[k]], dim=-1)  # n x b x C x q x p
            x = torch.cat([x.expand(par.shape[:-1] + x.shape[-1:]), par], dim=-1) if act else par
        mvn = BatchedMultiOutputGPyTorchModel.posterior(model, x).distribution
        L_ = psd_safe_cholesky(mvn.lazy_covariance_matrix.to_dense())
        s = mvn.mean + (L_ @ z[..., k].unsqueeze(-1)).squeeze(-1)
        if known is not None and k in (0, 1):
            vals, mask = known
            s = torch.where(mask.unsqueeze(-2) > 0.5, vals[..., k].unsqueeze(-2).expand(s.shape), s)
        outs.append(s)
    return torch.stack(torch.broadcast_tensors(*outs), dim=-1)


class PendingLogEI(AcquisitionFunction):
    """Log expected improvement of the network's objective over ``best_f`` at 16-column points,
    with pending points.

    It is BoTorch's ``qLogExpectedImprovement`` on the network's samples (``NetworkLogEI``), and it
    takes pending points the way BoTorch's acquisition functions do: ``set_X_pending`` stores
    them and ``concatenate_pending_points`` appends them to every candidate set, so the candidate and
    the running evaluations are sampled jointly and the improvement is that of the best of them.
    With no pending points it is the one-at-a-time value."""

    def __init__(self, models, prob, best_f, n_mc=64, seed=0, X_pending=None):
        super().__init__(model=None)
        self.models, self.prob = models, prob
        self.register_buffer("best_f", torch.as_tensor(best_f, dtype=torch.double))
        self.n_mc, self.seed = n_mc, seed
        self.set_X_pending(X_pending)

    def objective_samples(self, X16):
        """Objective samples at ``b x q x 16`` points: ``n x b x C x q``."""
        q, K = X16.shape[-2], self.prob.n_nodes
        z = draw_sobol_normal_samples(d=q * K, n=self.n_mc, dtype=torch.double, seed=self.seed)
        Z = L.augment(X16[..., :D13])
        s = sample_nodes(self.models, self.prob, Z, z.reshape(self.n_mc, 1, q, K),
                         known=(X16[..., KNOWN], X16[..., FLAG]))
        return self.prob.objective(s, Z.unsqueeze(-3))

    def log_ei(self, X16):
        f = self.objective_samples(X16)  # n x b x C x q
        log_imp = fatmax(log_fatplus(f - self.best_f, tau=TAU_RELU), dim=-1, tau=TAU_MAX)  # n x b x C
        log_imp = log_imp.movedim(-1, 1)  # n x C x b
        return logmeanexp(log_imp.reshape(-1, *log_imp.shape[2:]), dim=0)

    @concatenate_pending_points
    @t_batch_mode_transform()
    def forward(self, X):
        return self.log_ei(X)

    def marginal(self, X16):
        """Log of the expected improvement a candidate adds to the pending points: the joint
        value minus the pending points' own (both in log space). With nothing pending it is the
        candidate's log EI. A cost-aware choice must divide this, not the joint value, by the
        cost, or the pending points' value would favor the cheaper option."""
        with torch.no_grad():
            joint = self(X16)
            if self.X_pending is None:
                return joint
            alone = self.log_ei(self.X_pending.unsqueeze(0))
            diff = (alone - joint).clamp(max=-1e-12)
            return joint + torch.log(-torch.expm1(diff))


# ---------------------------------------------------------------------------
# Plug-in means, the incumbent and the recommendation
# ---------------------------------------------------------------------------


def plugin_means(models, prob, X13, known=None):
    """Each node's posterior mean at its parents' means, at ``G x 13`` points: ``C x G x K``.
    ``known`` = (``G x 2`` values, ``G`` mask) replaces nodes 0 and 1 where measured."""
    Z = L.augment(X13)
    G = X13.shape[-2]
    outs = []
    for k, model in enumerate(models):
        act = prob.active_input_indices[k]
        x = Z[..., act].reshape(1, G, len(act))
        if prob.parent_nodes[k]:
            par = torch.stack(torch.broadcast_tensors(*[outs[j] for j in prob.parent_nodes[k]]), dim=-1)
            x = torch.cat([x.expand(par.shape[:-1] + (len(act),)), par], dim=-1) if act else par
        m = BatchedMultiOutputGPyTorchModel.posterior(model, x).mean[..., 0]
        if known is not None and k in (0, 1):
            vals, mask = known
            m = torch.where(mask > 0.5, vals[:, k], m)
        outs.append(m)
    return torch.stack(torch.broadcast_tensors(*outs), dim=-1)


def plugin_objective(models, prob, X13, known=None):
    """The objective of the plug-in means, averaged over the configurations: ``G``."""
    m = plugin_means(models, prob, X13, known)
    return prob.objective(m, X13.expand(m.shape[:-1] + X13.shape[-1:])).mean(dim=-2)


def incumbent(models, prob, X16):
    """EI's incumbent: the largest plug-in objective at the completed points, each with its
    powder's measured D50 and density (PR 468's fix 2)."""
    with torch.no_grad():
        return float(plugin_objective(models, prob, X16[:, :D13], (X16[:, KNOWN], X16[:, FLAG])).max())


def refine_recommendation(models, prob, X_rec, n_starts=3, maxiter=50):
    """The best point of ``X_rec`` (13 inputs) by the plug-in objective, refined with L-BFGS-B
    from the ``n_starts`` best (``saas_network.refine_recommendation`` with the augmented input).
    A recommendation is a powder the lab would make: composition, atomization and process."""
    with torch.no_grad():
        m = plugin_objective(models, prob, X_rec)
    best_x, best_v = X_rec[m.argmax()].clone(), float(m.max())

    def f(x):
        xt = torch.tensor(x, dtype=torch.double).reshape(1, -1).requires_grad_(True)
        v = plugin_objective(models, prob, xt).sum()
        (g,) = torch.autograd.grad(v, xt)
        return -float(v.detach()), -g[0].numpy()

    bounds = list(zip(prob.bounds[0].tolist(), prob.bounds[1].tolist()))
    for i in m.topk(min(n_starts, m.shape[0])).indices:
        r = minimize(f, X_rec[i].numpy(), jac=True, bounds=bounds, method="L-BFGS-B", options={"maxiter": maxiter})
        if -r.fun > best_v:
            best_x, best_v = torch.tensor(r.x, dtype=torch.double), -float(r.fun)
    return best_x


REC_GRID = draw_sobol_samples(bounds=torch.tensor([[0.0] * 13, [1.0] * 13]), n=1024, q=1, seed=4242).squeeze(-2)


class Recorder:
    """The checkpoints' regrets: the refined recommendation from the grid, the made powders'
    evaluated points and the last refined recommendation (the stored runs' rule)."""

    def __init__(self, prob, f_star, rec_starts=3):
        self.prob, self.f_star, self.rec_starts = prob, f_star, rec_starts
        self.x_last = None
        self.rows = []

    def record(self, t, models, X_made, spent, extra=None):
        X_rec = torch.cat([REC_GRID, X_made]) if X_made.shape[0] else REC_GRID
        starts = X_rec if self.x_last is None else torch.cat([X_rec, self.x_last.unsqueeze(0)])
        t0 = time.perf_counter()
        x = refine_recommendation(models, self.prob, starts, n_starts=self.rec_starts)
        self.x_last = x
        with torch.no_grad():
            regret = self.f_star - float(self.prob.objective_true(x.unsqueeze(0)))
        row = {"t": t, "spent": spent, "regret": regret, "x": x.tolist(), "rec_seconds": time.perf_counter() - t0}
        row.update(extra or {})
        self.rows.append(row)
        return row


# ---------------------------------------------------------------------------
# Booking through the ledger
# ---------------------------------------------------------------------------


def book_experiment(cal, led, key, group, tag, after=0.0, bought=False):
    """Book one downstream experiment on powder ``key``: first the restocks the ledger says it
    needs (atomizer runs, or a container for a bought powder), then the experiment. Charges the
    ledger. Returns the experiment's booking."""
    n = led._restocks(key, group)
    for _ in range(n):
        cal.book("container" if bought else "restock_run", key, after=after)
    led.run(key, group)
    return cal.book(group, key, tag=tag, after=after)


def first_machine(led, key, group, bought=False):
    """The machine the first booking of ``group`` on ``key`` needs (a restock's, if any)."""
    if led._restocks(key, group) > 0:
        return None if bought else "atomizer"
    return "atomizer" if group == "powder" else "printer"


def can_start_now(cal, machine, what):
    """Whether an experiment of ``what`` could start on ``machine`` now (a gap long enough)."""
    if machine is None:
        return True
    days = cal.durations[what][1]
    return cal.idle(machine) and cal._earliest(machine, cal.t, days) <= cal.t + 1e-9


def log_cost(price):
    return math.log(max(price, 1e-9))
