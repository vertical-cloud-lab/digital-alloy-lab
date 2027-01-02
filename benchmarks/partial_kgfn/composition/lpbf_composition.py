"""The LPBF network with a composition effect: a synthetic test problem for the next benchmark.

**Everything here is synthetic.** The node functions are made up. They follow trends reported for
aluminum LPBF alloys in direction only, and their sizes are set by a strength level, because the
real size of the composition effect is not known. No function is fitted to lab or published data.

**Why.** On ``lpbf_problem.LPBFNetwork`` composition and powder barely matter: with the 8
process inputs re-optimized, the best of a seed's 16 design powders is within 0.4e-3 of the
optimum, and any powder within 1.6e-3 (``AUDIT.md`` finding 1). That is below the regret the
methods reach (3.5e-3 to 5.5e-3), so printing on a powder already made looks free, and screening
compositions can't pay off. The stored optimum has a phase fraction of 0.04, and the best
composition (phase fraction 1) is only 1e-5 better.

**What stays the same.** The graph, the 13 inputs and their order, the process window and the
objective (``lpbf_problem.window_objective``), the noise model (3% of each node's output range,
a fixed function of the evaluated point, the same salt), and the functions of nodes 0-2 and 6-9.
Every method's code runs on this problem unchanged.

**What changes: two node functions, scaled by two numbers.** In this graph the only route from
composition to anything downstream is the powder's D50 and apparent density (nodes 2 and 3). So
composition can matter only through the powder, and the problem makes it matter there:

- ``packing`` (node 3, apparent density). The demo's apparent density plus ``packing * pf**8``,
  where ``pf`` is CALPHAD's phase fraction. In the demo the phase fraction is 1 at one composition
  and the solidification range is narrowest there (``0.3 + 0.7 (1 - pf)``), like a eutectic.
  Assumed trend: an alloy that freezes over a narrow range gives round particles with few
  satellites, which pack better. The gain is concentrated near that composition (``pf**8`` is 1/e
  at a distance of 0.125 from it, in the normalized composition).
- ``coupling`` (nodes 4 and 5, melt-pool width and depth). Both logits get
  ``coupling * bed_coupling(D50, AD)``, which is 0 for the best possible powder bed and negative
  for every other: ``AD - PSD_WEIGHT (D50 - D50_BEST)**2 - (AD_MAX + packing)``. Trend: a densely
  packed bed of the right particle size takes up more of the laser's power, so it melts wider and
  deeper at the same settings (aluminum reflects most of a 1 um laser, so this matters more than
  for steels). Too coarse a powder packs and melts poorly, and too fine a powder spreads poorly.
  The same shift on both logits acts like a change in absorbed power. More power can win back
  part of it, but power deepens the melt pool faster than it widens it (2.5 against 2.0 on the
  logits) and runs into the keyhole limit, and speed and spot size already sit on their bounds
  at the optimum. So the process only partly makes up for a poor powder.

The optimum stays at about the same value (0.7258 to 0.7271, against 0.7282 on ``LPBFNetwork``),
now with the best composition (phase fraction 1) and a well-chosen atomization. Every other powder
prints worse, by an amount set by the level:

=========  =======  ========  =======================================================
level      packing  coupling  what it means
=========  =======  ========  =======================================================
none       0        0         ``LPBFNetwork`` itself
weak       0.1      2.4       composition costs about as much as the methods' process error
medium     0.3      2.4       composition costs about 2-3 times that (recommended)
strong     0.5      2.4       composition dominates; about 6% of random powders can't be
                              printed inside the window
=========  =======  ========  =======================================================

``composition/PLAN.md`` has the numbers behind each level, and why medium is recommended.

**What this graph can't represent.** In real aluminum LPBF the largest composition effects act
on the part, not on the powder: hot cracking over a wide freezing range, and solid-solution and
precipitation strengthening. Here yield strength depends only on part density, and composition
reaches part density only through the powder and the melt pool. So the trend "alloys near the
eutectic print denser" is kept, but by way of the powder. Representing cracking and
strengthening directly needs two more edges (solidification range to part density, phase
fraction to yield strength); ``PLAN.md`` lists that as a decision.

**Finding the optimum.** For a fixed melt pool, the best hatch is 0 and the best rotation,
contour, preheat and dwell are 1: layer quality rises with rotation and contour and falls with
hatch, stress falls with preheat and dwell, part density falls with stress, and the window's
lack-of-fusion term falls with hatch. So the best process for a powder is a search over power,
speed and spot size only (``process_value``, checked against the full 8-input search in the
tests). Composition enters only through the phase fraction, so the best composition is a search
over the phase fraction and the two atomization inputs (``optimum``).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import torch
from torch import Tensor

from benchmarks.partial_kgfn.lpbf_problem import (
    COMP_EPS,
    NODE_FNS as BASE_NODE_FNS,
    NOISE_SD as BASE_NOISE_SD,
    LPBFNetwork,
    _noise,
    composition,
    demo,
    violation,
)

LEVELS = {"none": (0.0, 0.0), "weak": (0.1, 2.4), "medium": (0.3, 2.4), "strong": (0.5, 2.4)}
SHARPNESS = 8  # pf**8: the packing gain is concentrated near the eutectic-like composition
D50_BEST = 0.6  # normalized D50 that couples best (the demo's D50 runs 0.50-0.79 over the box)
PSD_WEIGHT = 10.0  # coupling lost per squared unit of D50 away from D50_BEST
AD_MAX = 0.95  # the demo's largest apparent density (pf = 1, atom_1 = 1, atom_2 = pi/6)
CENTER = (0.7, 0.2, 0.1)  # the demo's CALPHAD center: phase fraction 1, narrowest freezing range
# 3% of each node's output range over 2^14 Sobol points (``noise_levels``; checked by the tests)
NOISE_SD = {
    "none": BASE_NOISE_SD,
    "weak": [0.029997, 0.020998, 0.008681, 0.015675, 0.024594, 0.025497, 0.017611, 0.007039,
             0.011048, 0.00616],
    "medium": [0.029997, 0.020998, 0.008681, 0.021335, 0.024222, 0.025656, 0.017912, 0.006952,
               0.011303, 0.006383],
    "strong": [0.029997, 0.020998, 0.008681, 0.026996, 0.024484, 0.025786, 0.018106, 0.006785,
               0.011508, 0.00655],
}


def apparent_density(pf: Tensor, atom: Tensor, packing: float) -> Tensor:
    """Node 3: the demo's apparent density plus the packing gain near the eutectic."""
    return demo.powder_density_fn(pf, atom) + packing * pf**SHARPNESS


def bed_coupling(d50: Tensor, ad: Tensor, packing: float) -> Tensor:
    """How well the powder bed takes up the laser: 0 for the best bed, negative otherwise."""
    return ad - PSD_WEIGHT * (d50 - D50_BEST) ** 2 - (AD_MAX + packing)


def melt_pool(d50: Tensor, ad: Tensor, power: Tensor, speed: Tensor, spot: Tensor,
              packing: float, coupling: float) -> Tensor:
    """Nodes 4 and 5: the demo's width and depth, both logits shifted by the bed's coupling."""
    shift = coupling * bed_coupling(d50, ad, packing)
    width = torch.sigmoid(2.0 * power - 1.5 * speed + 0.8 * spot - 0.3 * d50 + 0.2 * ad + shift)
    depth = torch.sigmoid(2.5 * power - 2.0 * speed + 0.3 * spot - 0.1 * d50 + 0.15 * ad + shift)
    return torch.cat([width, depth], dim=-1)


def node_fns(packing: float, coupling: float) -> list:
    """The ten node functions of the GP inputs (active inputs, then parents, as in
    ``lpbf_problem.NODE_FNS``); only nodes 3, 4 and 5 differ."""
    fns = list(BASE_NODE_FNS)
    fns[3] = lambda x: apparent_density(x[..., 2:3], x[..., 0:2], packing)

    def mp(x):
        return melt_pool(x[..., 3:4], x[..., 4:5], x[..., 0:1], x[..., 1:2], x[..., 2:3], packing, coupling)

    fns[4] = lambda x: mp(x)[..., 0:1]
    fns[5] = lambda x: mp(x)[..., 1:2]
    return fns


class CompositionLPBFNetwork(LPBFNetwork):
    """``LPBFNetwork`` with the composition effect of ``level`` (or explicit ``packing`` and
    ``coupling``, whose noise levels are then computed on the fly)."""

    def __init__(self, level: str = "medium", packing: float | None = None, coupling: float | None = None,
                 noise_sd: list[float] | None = None, noise_salt: bytes = b"lpbf-343", window: bool = True):
        if packing is None:
            packing, coupling = LEVELS[level]
        else:
            level = "custom"
        self.level, self.packing, self.coupling = level, float(packing), float(coupling)
        self.node_fns = node_fns(self.packing, self.coupling)
        super().__init__(noise_sd=[0.0] * 10, noise_salt=noise_salt, window=window)
        if noise_sd is None:
            noise_sd = NOISE_SD[level] if level in NOISE_SD else noise_levels(self)
        self.noise_sd = torch.tensor(noise_sd, dtype=torch.double)

    def evaluate_true(self, X: Tensor) -> Tensor:
        outs: list[Tensor] = []
        for k in range(self.n_nodes):
            parts = [X[..., self.active_input_indices[k]]] + [outs[j] for j in self.parent_nodes[k]]
            outs.append(self.node_fns[k](torch.cat(parts, dim=-1)))
        return torch.cat(outs, dim=-1)

    def evaluate(self, X: Tensor, idx: list[int] | None = None) -> Tensor:
        with torch.no_grad():
            if idx is None:
                return self.evaluate_true(X) + self.noise_sd * _noise(X, self.n_nodes, self.noise_salt)
            (k,) = idx
            return self.node_fns[k](X) + self.noise_sd[k] * _noise(X, 1, self.noise_salt + b"-node%d" % k)

    def evaluate_all(self, X: Tensor) -> dict[str, Tensor]:
        raise NotImplementedError("the dead-end outputs are not part of this problem")

    def powder(self, X5: Tensor) -> tuple[Tensor, Tensor, Tensor]:
        """Phase fraction, D50 and apparent density of the powders ``X5`` (composition weights
        and atomization, ``... x 5``)."""
        Y = self.evaluate_true(torch.cat([X5, torch.zeros(X5.shape[:-1] + (8,), dtype=X5.dtype)], dim=-1))
        return Y[..., 0], Y[..., 2], Y[..., 3]


def noise_levels(prob: CompositionLPBFNetwork, fraction: float = 0.03, n_log2: int = 14) -> list[float]:
    """``fraction`` of each node's output range over ``2^n_log2`` Sobol points of the box."""
    from botorch.utils.sampling import draw_sobol_samples

    X = draw_sobol_samples(bounds=prob.bounds, n=2**n_log2, q=1, seed=0).squeeze(-2)
    with torch.no_grad():
        Y = prob.evaluate_true(X)
    return [round(fraction * float(Y[:, k].max() - Y[:, k].min()), 6) for k in range(prob.n_nodes)]


# ---------------------------------------------------------------------------
# The best process for a powder, and the optimum
# ---------------------------------------------------------------------------

_GRID = torch.stack(torch.meshgrid(torch.linspace(0, 1, 101, dtype=torch.double),
                                   torch.linspace(0, 1, 41, dtype=torch.double),
                                   torch.linspace(0, 1, 11, dtype=torch.double), indexing="ij"), -1).reshape(-1, 3)


def _downstream(prob: CompositionLPBFNetwork, d50: Tensor, ad: Tensor, pvs: Tensor) -> tuple[Tensor, Tensor]:
    """Objective and the three window terms at hatch 0, rotation, contour, preheat and dwell 1,
    for a powder (``d50``, ``ad``) and power, speed and spot ``pvs`` (``... x 3``)."""
    d50, ad = d50.unsqueeze(-1), ad.unsqueeze(-1)
    mp = melt_pool(d50, ad, pvs[..., 0:1], pvs[..., 1:2], pvs[..., 2:3], prob.packing, prob.coupling)
    w, d = mp[..., 0:1], mp[..., 1:2]
    one, zero = torch.ones_like(w), torch.zeros_like(w)
    lq = demo.scan_strategy_fn(w, d, zero, one, one)
    stress = demo.thermal_mgmt_fn(lq, d, one, one)
    ys = demo.characterization_fn(demo.integration_fn(d, lq, stress))[..., 0]
    g = torch.cat([demo.keyhole_constraint(mp), demo.balling_constraint(mp), demo.lof_constraint(mp, zero)], dim=-1)
    return ys - g.clamp_min(0).sum(dim=-1), g


def process_value(prob: CompositionLPBFNetwork, d50: float, ad: float) -> tuple[float, np.ndarray]:
    """Best objective over the 8 process inputs for a powder with this D50 and apparent density,
    and the process inputs (power, speed, spot, hatch, rotation, contour, preheat, dwell)."""
    from scipy.optimize import minimize

    d50t, adt = torch.tensor(float(d50), dtype=torch.double), torch.tensor(float(ad), dtype=torch.double)
    with torch.no_grad():
        start = _GRID[_downstream(prob, d50t, adt, _GRID)[0].argmax()].numpy()

    def f(z):
        zt = torch.tensor(z, dtype=torch.double, requires_grad=True)
        v = -_downstream(prob, d50t, adt, zt)[0]
        (g,) = torch.autograd.grad(v, zt)
        return float(v), g.numpy()

    def cons(z):
        with torch.no_grad():
            return -_downstream(prob, d50t, adt, torch.tensor(z, dtype=torch.double))[1].numpy()

    def value(z):
        with torch.no_grad():
            return float(_downstream(prob, d50t, adt, torch.tensor(np.clip(z, 0.0, 1.0), dtype=torch.double))[0])

    best_v, best_z = -math.inf, start
    for z0 in (start, np.array([0.7, 1.0, 1.0])):
        r = minimize(f, z0, jac=True, bounds=[(0.0, 1.0)] * 3, method="SLSQP",
                     constraints=[{"type": "ineq", "fun": cons}], options={"maxiter": 300, "ftol": 1e-13})
        for z in (np.clip(r.x, 0.0, 1.0), z0):
            if value(z) > best_v:
                best_v, best_z = value(z), z
    if cons(best_z).min() < -1e-9:
        # No melt pool of this powder fits the window, so the constraints have no feasible point
        # and SLSQP stops anywhere. Search the penalized objective itself instead.
        r = minimize(lambda z: -value(z), best_z, method="Powell", bounds=[(0.0, 1.0)] * 3,
                     options={"xtol": 1e-10, "ftol": 1e-15, "maxiter": 20000})
        if -r.fun > best_v:
            best_v, best_z = -r.fun, np.clip(r.x, 0.0, 1.0)
    return best_v, np.concatenate([best_z, [0.0, 1.0, 1.0, 1.0, 1.0]])


def weights_for(pf: float) -> np.ndarray:
    """Composition weights (inputs 0-2) whose phase fraction is ``pf``: on the segment from the
    CALPHAD center toward the third corner, undoing ``composition``'s 1e-3 offset."""
    c0, e3 = np.array(CENTER), np.array([0.0, 0.0, 1.0])
    t = math.sqrt(max(-math.log(max(pf, 1e-300)), 0.0) / (8.0 * float(((e3 - c0) ** 2).sum())))
    c = c0 + min(t, 1.0) * (e3 - c0)
    return np.clip(c * (1.0 + 3 * COMP_EPS) - COMP_EPS, 0.0, 1.0)


def powder_value(prob: CompositionLPBFNetwork, x5: np.ndarray) -> float:
    """Best objective over the process for the powder with inputs ``x5`` (composition weights,
    atomization)."""
    _, d50, ad = prob.powder(torch.as_tensor(np.asarray(x5, dtype=float)).unsqueeze(0))
    return process_value(prob, float(d50[0]), float(ad[0]))[0]


def objective_on_powder(prob: CompositionLPBFNetwork, d50: float, ad: float, proc) -> Tensor:
    """Noiseless objective of prints at the process inputs ``proc`` (``... x 8``) on a powder with
    this D50 and apparent density. Only nodes 4-9 are evaluated, so no composition or atomization
    inputs are needed (a bought powder)."""
    proc = torch.as_tensor(np.asarray(proc, dtype=float), dtype=torch.double)
    X = torch.cat([torch.zeros(proc.shape[:-1] + (5,), dtype=torch.double), proc], dim=-1)
    Y = torch.zeros(X.shape[:-1] + (prob.n_nodes,), dtype=torch.double)
    Y[..., 2], Y[..., 3] = float(d50), float(ad)
    with torch.no_grad():
        for k in range(4, prob.n_nodes):
            Y[..., k] = prob.node_fns[k](prob.node_input(k, X, Y))[..., 0]
    return prob.objective(Y, X)


def optimum(prob: CompositionLPBFNetwork, path: Path | None = None) -> dict:
    """Maximum of the noiseless objective: a grid over the phase fraction and the two atomization
    inputs, scored by a vectorized process grid, then Nelder-Mead on the best few."""
    if path is not None and Path(path).exists():
        return json.loads(Path(path).read_text())
    from scipy.optimize import minimize

    def x5_of(u):  # u = (phase fraction, atom_1, atom_2)
        return np.concatenate([weights_for(float(np.clip(u[0], 1e-6, 1.0))), np.clip(u[1:], 0.0, 1.0)])

    U = np.stack(np.meshgrid(np.linspace(0.05, 1, 20), np.linspace(0, 1, 21), np.linspace(0, 1, 21),
                             indexing="ij"), -1).reshape(-1, 3)
    X5 = torch.tensor(np.stack([x5_of(u) for u in U]))
    _, d50, ad = prob.powder(X5)
    with torch.no_grad():
        coarse = torch.stack([_downstream(prob, d50[i], ad[i], _GRID)[0].max() for i in range(len(U))])
    best = (-math.inf, None)
    for i in coarse.argsort(descending=True)[:4].tolist():
        r = minimize(lambda u: -powder_value(prob, x5_of(u)), U[i], method="Nelder-Mead",
                     options={"xatol": 1e-6, "fatol": 1e-10, "maxiter": 400})
        if -r.fun > best[0]:
            best = (-r.fun, r.x)
    x5 = x5_of(best[1])
    pf, d50b, adb = (float(t[0]) for t in prob.powder(torch.tensor(x5).unsqueeze(0)))
    f, proc = process_value(prob, d50b, adb)
    x = torch.tensor(np.concatenate([x5, proc]))
    with torch.no_grad():
        Y = prob.evaluate_true(x.unsqueeze(0))[0]
        f13 = float(prob.objective_true(x.unsqueeze(0))[0])
    res = {"x": x.tolist(), "f": f13, "f_process_search": f, "level": prob.level, "packing": prob.packing,
           "coupling": prob.coupling, "phase_fraction": pf, "violation_at_optimum": float(violation(Y[4], Y[5], x[8])),
           "nodes_at_optimum": Y.tolist(), "noise_sd": prob.noise_sd.tolist()}
    if path is not None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(res, indent=1))
    return res
