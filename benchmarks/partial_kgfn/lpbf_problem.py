"""The lab's expanded LPBF function network, with synthetic node functions (issue 343, item C).

The network and its node functions are those of ``benchmarks/bofn_expanded_demo.py`` (v2,
after Edison review 98edd2c3), the newest definition of the lab's network in the repo
(``bofn_expanded_bayesian_test.py`` and ``bofn_expanded_visualize.py`` import or redraw the
same one). Its objective is yield strength, the first output of the characterization node
(``bofn_expanded_visualize.py`` labels it "Yield strength (objective)").

The file's nine nodes, and how they become single-output GP nodes here (a multi-output node
is a list of single-output nodes with the same inputs, each its own SAAS GP)::

    node 0   CALPHAD screening         composition (3) -> phase fraction, solidification
                                       range, CSC                     -> nodes 0, 1 (CSC: none)
    node 1a  powder PSD                phase fraction, solidification range, atomization (2)
                                       -> D50                         -> node 2
    node 1b  powder flowability        phase fraction, atomization (2) -> Hausner ratio
                                                                      -> none
    node 1c  powder density            phase fraction, atomization (2) -> apparent density
                                                                      -> node 3
    node 2a  energy delivery           D50, apparent density, power, speed, spot size
                                       -> melt-pool width, depth       -> nodes 4, 5
    node 2b  scan strategy             width, depth, hatch, rotation, contour
                                       -> layer quality                -> node 6
    node 2c  thermal management        layer quality, depth, preheat, dwell
                                       -> residual stress              -> node 7
    node 2d  integration               depth, layer quality, stress -> part density
                                                                      -> node 8
    node 3   characterization          part density -> yield strength, elongation
                                                                      -> node 9 (elongation: none)

Three of the file's 13 outputs feed nothing that reaches yield strength in v2: CSC, the
flowability of node 1b (v2 swapped it for apparent density at node 2a), and elongation. They
can't change a decision about yield strength, so the optimizer does not model them;
``evaluate_all`` still returns them. That leaves 10 single-output nodes, seven deep (inputs ->
CALPHAD -> powder -> energy -> scan -> thermal -> integration -> characterization), with the
file's branching: phase fraction feeds both powder nodes, melt-pool depth feeds scan, thermal
and integration, and layer quality feeds thermal and integration.

**Inputs.** The file's decision vector, ``[composition (3), atomization (2), power, speed,
spot size, hatch, rotation, contour, preheat, dwell]``, every entry in ``[0, 1]`` as the file
samples them. Its docstring says d = 14 ("plus 1 passthrough"), but the vector and the node
functions take 13 inputs, and no 14th is defined, so the problem has 13. As in the file,
the composition is the three weights normalized to sum to one (with 1e-3 added to each so
that all zeros is defined).

**Noise.** Every node is observed with Gaussian noise of standard deviation 3% of that
node's output range (``NOISE_FRACTION``; the ranges are over 2^14 Sobol points of the input
box, ``noise_levels``). It is measurement noise: the true values propagate through the
network unchanged, and each node's observation is its true value plus noise, so a child's
training inputs are its parents' noisy observations. The noise of an evaluation is a fixed
function of the evaluated point (a generator seeded from its bytes), so every method and
restart sees the same initial observations, and the runs are reproducible.

**Objective: yield strength inside the file's process window.** The file also defines the
LPBF process window: keyholing (melt-pool depth / width at most 0.8), balling (pi w / l at
least 1) and lack of fusion ((h / w)^2 + (l_t / d)^2 at most 1), as functions of the
melt-pool width and depth (nodes 4 and 5) and the hatch spacing (input 8), and
``bofn_expanded_visualize.py`` draws the yield-strength map with that window. Without the
window, yield strength rises monotonically toward a corner of the box (full power, zero
speed, full spot size, the smallest hatch, full preheat and dwell), where the first EI step
lands: in a smoke test the regret fell from 7.7e-3 after the 16 initial points to 3.4e-5
after one evaluation, below the noise on yield strength (5.1e-3), so no method could be told
apart. The corner keyholes (depth / width about 1.0). So the objective is yield strength minus
the total violation of the three constraints (``window_objective``, an exact L1 penalty of
weight ``PENALTY``): equal to yield strength inside the window (2.2% of the box), and lower
outside it. Its maximum, 0.7282, is on the keyholing boundary at an interior power and
composition. ``LPBFNetwork(window=False)`` gives the plain yield strength. The constraints
are known functions of modeled outputs, so the optimizer applies them to the network's samples
(``orc/lpbf.py``), not to a GP of its own.

**Regret** is measured on the noiseless network (``objective_true``); ``optimum.json`` holds
its maximum (``lpbf_optimum``).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import torch
from torch import Tensor

from benchmarks.partial_kgfn.dag import DAG

with torch.random.fork_rng():  # the demo seeds torch's global generator when imported
    from benchmarks import bofn_expanded_demo as demo

NOISE_FRACTION = 0.03
COMP_EPS = 1e-3
PENALTY = 1.0
NAMES = ["phase_fraction", "solidification_range", "d50", "apparent_density", "melt_pool_width",
         "melt_pool_depth", "layer_quality", "residual_stress", "part_density", "yield_strength"]
INPUT_NAMES = ["comp_1", "comp_2", "comp_3", "atom_1", "atom_2", "power", "speed", "spot_size",
               "hatch", "rotation", "contour", "preheat", "dwell"]
# the file's nine nodes as groups of single-output nodes, and their costs (USD, the file's
# NODE_COSTS; atomization, 200 per composition, comes before any powder measurement)
GROUPS = {"calphad": [0, 1], "powder_psd": [2], "powder_dens": [3], "energy": [4, 5], "scan": [6],
          "thermal": [7], "density": [8], "mech": [9]}
# 3% of each node's output range over 2^14 Sobol points (``noise_levels(0.03)``; checked by
# test_lpbf_problem.py)
NOISE_SD = [0.029997, 0.020998, 0.008681, 0.013015, 0.022734, 0.024470, 0.016503, 0.007013,
            0.009953, 0.005112]


def composition(w: Tensor) -> Tensor:
    w = w + COMP_EPS
    return w / w.sum(dim=-1, keepdim=True)


def violation(width: Tensor, depth: Tensor, hatch: Tensor) -> Tensor:
    """Total violation of the file's keyholing, balling and lack-of-fusion constraints
    (``keyhole_constraint``, ``balling_constraint``, ``lof_constraint``; 0 inside the window).
    The three arguments broadcast against each other."""
    w, d, h = torch.broadcast_tensors(width, depth, hatch)
    mp = torch.stack([w, d], dim=-1)
    g = torch.cat([demo.keyhole_constraint(mp), demo.balling_constraint(mp),
                   demo.lof_constraint(mp, h.unsqueeze(-1))], dim=-1)
    return g.clamp_min(0).sum(dim=-1)


def window_objective(ys: Tensor, width: Tensor, depth: Tensor, hatch: Tensor,
                     penalty: float = PENALTY) -> Tensor:
    """Yield strength minus ``penalty`` times the window violation."""
    return ys - penalty * violation(width, depth, hatch)


def _calphad(x):
    return demo.calphad_fn(composition(x[..., 0:3]))


# node functions of the node's GP input: its active inputs, then its parents (``propagate``'s
# order, and ``utils.construct_obs_set``'s)
NODE_FNS = [
    lambda x: _calphad(x)[..., 0:1],
    lambda x: _calphad(x)[..., 1:2],
    lambda x: demo.powder_psd_fn(x[..., 2:3], x[..., 3:4], x[..., 0:2]),
    lambda x: demo.powder_density_fn(x[..., 2:3], x[..., 0:2]),
    lambda x: demo.energy_delivery_fn(x[..., 3:4], x[..., 4:5], x[..., 0:1], x[..., 1:2], x[..., 2:3])[..., 0:1],
    lambda x: demo.energy_delivery_fn(x[..., 3:4], x[..., 4:5], x[..., 0:1], x[..., 1:2], x[..., 2:3])[..., 1:2],
    lambda x: demo.scan_strategy_fn(x[..., 3:4], x[..., 4:5], x[..., 0:1], x[..., 1:2], x[..., 2:3]),
    lambda x: demo.thermal_mgmt_fn(x[..., 2:3], x[..., 3:4], x[..., 0:1], x[..., 1:2]),
    lambda x: demo.integration_fn(x[..., 0:1], x[..., 1:2], x[..., 2:3]),
    lambda x: demo.characterization_fn(x[..., 0:1])[..., 0:1],
]


def _noise(X: Tensor, n_out: int, salt: bytes) -> Tensor:
    """Standard normals, a fixed function of each row of ``X`` (``... x d``)."""
    flat = X.detach().reshape(-1, X.shape[-1]).to(torch.double).contiguous().numpy()
    eps = np.empty((flat.shape[0], n_out))
    for i, row in enumerate(flat):
        h = hashlib.sha256(salt + (row + 0.0).tobytes()).digest()  # + 0.0: -0.0 as 0.0
        eps[i] = np.random.default_rng(int.from_bytes(h[:8], "little")).standard_normal(n_out)
    return torch.from_numpy(eps).reshape(X.shape[:-1] + (n_out,)).to(X.dtype)


class LPBFNetwork:
    """The expanded LPBF network as a problem for ``mcmc_batch`` (Manu's interface)."""

    n_nodes = 10
    node_groups = [[k] for k in range(10)]
    parent_nodes = [[], [], [0, 1], [0], [2, 3], [2, 3], [4, 5], [6, 5], [5, 6, 7], [8]]
    dag = DAG(parent_nodes=parent_nodes)
    active_input_indices = [[0, 1, 2], [0, 1, 2], [3, 4], [3, 4], [5, 6, 7], [5, 6, 7],
                            [8, 9, 10], [11, 12], [], []]
    names = NAMES
    input_names = INPUT_NAMES

    def __init__(self, noise_sd: list[float] | None = None, noise_salt: bytes = b"lpbf-343",
                 window: bool = True) -> None:
        self.window = window
        self.dim = 13
        self.node_dims = [len(a) + len(p) for a, p in zip(self.active_input_indices, self.parent_nodes)]
        self.bounds = torch.tensor([[0.0] * 13, [1.0] * 13], dtype=torch.double)
        self.noise_sd = torch.tensor(NOISE_SD if noise_sd is None else noise_sd, dtype=torch.double)
        self.noise_salt = noise_salt
        self.full_cost = demo.FULL_PIPELINE_COST  # every node of the file, and atomization
        self.group_costs = {g: demo.NODE_COSTS[g] for g in GROUPS}

    def node_input(self, k: int, X: Tensor, Y: Tensor) -> Tensor:
        parts = [X[..., self.active_input_indices[k]]] + [Y[..., [j]] for j in self.parent_nodes[k]]
        return torch.cat(parts, dim=-1)

    def evaluate_true(self, X: Tensor) -> Tensor:
        """Noiseless values of the 10 nodes, ``... x 10`` (differentiable)."""
        outs: list[Tensor] = []
        for k in range(self.n_nodes):  # 0..9 is a topological order
            parts = [X[..., self.active_input_indices[k]]] + [outs[j] for j in self.parent_nodes[k]]
            outs.append(NODE_FNS[k](torch.cat(parts, dim=-1)))
        return torch.cat(outs, dim=-1)

    def objective(self, Y: Tensor, X: Tensor) -> Tensor:
        """The objective from node values ``Y`` (``... x 10``) at inputs ``X`` (``... x 13``)."""
        if not self.window:
            return Y[..., 9]
        return window_objective(Y[..., 9], Y[..., 4], Y[..., 5], X[..., 8])

    def objective_true(self, X: Tensor) -> Tensor:
        return self.objective(self.evaluate_true(X), X)

    def evaluate(self, X: Tensor, idx: list[int] | None = None) -> Tensor:
        """Noisy observations: every node (``idx=None``, ``X`` the 13 inputs), or node ``idx``
        (``X`` its GP input: active inputs, then its parents' values)."""
        with torch.no_grad():
            if idx is None:
                return self.evaluate_true(X) + self.noise_sd * _noise(X, self.n_nodes, self.noise_salt)
            (k,) = idx
            sd = self.noise_sd[k]
            return NODE_FNS[k](X) + sd * _noise(X, 1, self.noise_salt + b"-node%d" % k)

    def evaluate_all(self, X: Tensor) -> dict[str, Tensor]:
        """All 13 outputs of the file's nine nodes, noiseless, including the three that the
        optimizer does not model (CSC, flowability, elongation)."""
        with torch.no_grad():
            Y = self.evaluate_true(X)
            comp = composition(X[..., 0:3])
            out = {n: Y[..., k] for k, n in enumerate(NAMES)}
            out["csc"] = demo.calphad_fn(comp)[..., 2]
            out["flowability"] = demo.powder_flow_fn(Y[..., [0]], X[..., 3:5])[..., 0]
            out["elongation"] = demo.characterization_fn(Y[..., [8]])[..., 1]
            return out


def demo_chain(X: Tensor) -> Tensor:
    """Yield strength by the file's own forward pass (``main``'s ground truth), for tests."""
    comp = composition(X[..., 0:3])
    atom, (power, speed, spot, hatch, rot, contour, preheat, dwell) = X[..., 3:5], X[..., 5:13].split(1, dim=-1)
    c = demo.calphad_fn(comp)
    psd = demo.powder_psd_fn(c[..., 0:1], c[..., 1:2], atom)
    dens = demo.powder_density_fn(c[..., 0:1], atom)
    mp = demo.energy_delivery_fn(psd, dens, power, speed, spot)
    lq = demo.scan_strategy_fn(mp[..., 0:1], mp[..., 1:2], hatch, rot, contour)
    stress = demo.thermal_mgmt_fn(lq, mp[..., 1:2], preheat, dwell)
    pd = demo.integration_fn(mp[..., 1:2], lq, stress)
    return demo.characterization_fn(pd)[..., 0]


def noise_levels(fraction: float = NOISE_FRACTION, n_log2: int = 14) -> list[float]:
    """``fraction`` of each node's output range over ``2^n_log2`` Sobol points of the box."""
    from botorch.utils.sampling import draw_sobol_samples

    prob = LPBFNetwork()
    X = draw_sobol_samples(bounds=prob.bounds, n=2 ** n_log2, q=1, seed=0).squeeze(-2)
    with torch.no_grad():
        Y = prob.evaluate_true(X)
    return [fraction * float(Y[:, k].max() - Y[:, k].min()) for k in range(prob.n_nodes)]


def lpbf_optimum(path: Path | None = None, window: bool = True, n_log2: int = 17,
                 n_starts: int = 256) -> dict:
    """Maximum of the noiseless objective: a ``2^n_log2`` Sobol scan, then L-BFGS-B from the
    best ``n_starts`` points of the scan and from the corner the node functions point to."""
    if path is not None and Path(path).exists():
        return json.loads(Path(path).read_text())
    from botorch.utils.sampling import draw_sobol_samples
    from scipy.optimize import minimize

    prob = LPBFNetwork(window=window)
    X = draw_sobol_samples(bounds=prob.bounds, n=2 ** n_log2, q=1, seed=0).squeeze(-2)
    with torch.no_grad():
        Y = torch.cat([prob.evaluate_true(X[i:i + 8192]) for i in range(0, X.shape[0], 8192)])
        y = prob.objective(Y, X)
        feasible = violation(Y[:, 4], Y[:, 5], X[:, 8]) == 0
    best_x, best_y = X[y.argmax()].clone(), float(y.max())

    def f(x):
        xt = torch.tensor(x, dtype=torch.double).unsqueeze(0).requires_grad_(True)
        v = prob.objective_true(xt)[0]
        (g,) = torch.autograd.grad(v, xt)
        return -float(v.detach()), -g[0].numpy()

    starts = [X[i].numpy() for i in y.topk(n_starts).indices]
    starts.append(np.array([0.7, 0.2, 0.1, 0.0, 1.0, 1.0, 0.0, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0]))
    for x0 in starts:
        r = minimize(f, x0, jac=True, bounds=[(0.0, 1.0)] * prob.dim, method="L-BFGS-B")
        with torch.no_grad():
            yy = float(prob.objective_true(torch.tensor(r.x).unsqueeze(0))[0])
        if yy > best_y:
            best_x, best_y = torch.tensor(r.x), yy
    with torch.no_grad():
        Yb = prob.evaluate_true(best_x.unsqueeze(0))[0]
    res = {"x": best_x.tolist(), "f": best_y, "scan_max": float(y.max()), "window": window,
           "penalty": PENALTY, "feasible_fraction": float(feasible.double().mean()),
           "violation_at_optimum": float(violation(Yb[4], Yb[5], best_x[8])),
           "nodes_at_optimum": dict(zip(NAMES, Yb.tolist())), "noise_sd": prob.noise_sd.tolist(),
           "noise_fraction": NOISE_FRACTION, "scan_points": 2 ** n_log2, "starts": n_starts + 1}
    if path is not None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(res))
    return res
