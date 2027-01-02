"""The LPBF network with CALPHAD as features, not a node: the next benchmark's test problem.

**Everything here is synthetic.** The node functions are made up. They follow trends reported for
aluminum LPBF alloys in direction only, and their sizes are chosen, because the real sizes are not
known. No function is fitted to lab or published data. ``PLAN.md`` says which trends are assumed.

**What changed from ``lpbf_composition.py``** (issue 464, Sterling's decisions of 2027-01-02):

1. **No CALPHAD node.** CALPHAD is a calculation, so for any composition its outputs are known
   before anything is made, with no cost and no noise, and every method gets them for free. It
   gives two features: the freezing range (a Scheil solidification range) and the fraction of
   strengthening phases.
2. **CALPHAD can be wrong.** The alloy's true freezing range and strengthening are CALPHAD's plus an
   error that depends on composition (``truth``): small where alloys are well studied, and large
   toward the third component, which stands for exotic additions (scandium, zirconium, rare
   earths) whose thermodynamic data are sparse. The error is a fixed smooth field scaled by an
   error map (``error_scale``) and by the accuracy level. In the exotic region it is biased:
   CALPHAD overestimates the freezing range there, so those alloys crack less and pack better
   than it predicts.
3. **Direct effects.** The true freezing range makes parts crack, which lowers part density in
   proportion to the residual stress (``part_density``), and the true strengthening raises the
   yield strength of a dense part (``yield_strength``). Only a density cube and a tensile test see
   them. The powder also depends on the true freezing range (packing and laser coupling, as in
   ``lpbf_composition``, with the packing gain of its ``weak`` level), so a powder measurement
   gives a first hint.
4. **Features for the nodes composition affects.** The GPs of D50, apparent density, part density
   and yield strength get the normalized composition (3) and CALPHAD's two features as inputs, so
   each can learn where CALPHAD is wrong. The melt pool, layer quality and residual stress depend
   on composition only through their parents, so their inputs are unchanged.

**The graph** (8 nodes; the inputs of each GP are its own inputs, then its parents)::

    node 0  D50                 atomization (2), composition (3), CALPHAD (2)
    node 1  apparent density    atomization (2), composition (3), CALPHAD (2)
    node 2  melt-pool width     power, speed, spot; D50, apparent density
    node 3  melt-pool depth     power, speed, spot; D50, apparent density
    node 4  layer quality       hatch, rotation, contour; width, depth
    node 5  residual stress     preheat, dwell; layer quality, depth
    node 6  part density        composition (3), CALPHAD (2); depth, layer quality, stress  [new edges]
    node 7  yield strength      composition (3), CALPHAD (2); part density                 [new edges]

The 13 inputs are those of ``lpbf_problem`` (weights 3, atomization 2, process 8), all in
[0, 1]. The composition and CALPHAD's features are computed from the weights (``augment``): the
network's models see an 18-column input, the 13 inputs then the normalized composition (columns
13-15) and the two features (16-17), and an optimizer moves the 13 inputs only.

**The objective, window and noise model are those of ``lpbf_problem``:** yield strength minus the
violation of the keyholing, balling and lack-of-fusion constraints of the melt-pool width and depth
and the hatch (``window_objective``, penalty 1), with Gaussian noise of 3% of each node's output
range over 2^14 Sobol points, a fixed function of the evaluated point.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import torch
from torch import Tensor

from benchmarks.partial_kgfn.lpbf_problem import COMP_EPS, _noise, composition, demo, violation, window_objective

torch.set_default_dtype(torch.double)

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

CENTER = (0.7, 0.2, 0.1)  # the demo's CALPHAD center: narrowest freezing range, like a eutectic
PACKING, COUPLING = 0.1, 2.4  # lpbf_composition's "weak" packing gain, its laser coupling
D50_BEST, PSD_WEIGHT, AD_MAX = 0.6, 10.0, 0.95  # as lpbf_composition
CRACK_FR, CRACK_WIDTH = 0.55, 0.06  # freezing range at which half the cracking sets in, and its spread
CRACK = 1.5  # part-density logit lost per unit of residual stress by a fully crack-prone alloy
STRENGTH = 0.5  # yield strength gained by a dense part per unit of strengthening above 0.5
ERROR_MIN = 0.15  # error map in the well-studied region (no exotic component)
EXOTIC_FULL = 0.4  # exotic fraction at which the error map reaches 1
BIAS = 0.6  # in the exotic region, CALPHAD's freezing range is too high by BIAS times the error
FIELD_SEED, FIELD_TERMS = 464, 8
ACCURACY = {"none": 0.0, "small": 0.15, "medium": 0.35, "large": 0.5}  # amplitude of CALPHAD's error
NOISE_FRACTION = 0.03
NOISE_SALT = b"lpbf-calphad-464"

NAMES = ["d50", "apparent_density", "melt_pool_width", "melt_pool_depth", "layer_quality", "residual_stress",
         "part_density", "yield_strength"]
INPUT_NAMES = ["comp_1", "comp_2", "comp_3", "atom_1", "atom_2", "power", "speed", "spot_size", "hatch",
               "rotation", "contour", "preheat", "dwell"]
FEATURE_NAMES = ["comp_1_normalized", "comp_2_normalized", "comp_3_normalized", "calphad_freezing_range",
                 "calphad_strengthening"]
COMP = [13, 14, 15]  # normalized composition in the augmented input
FEAT = [16, 17]  # CALPHAD's freezing range and strengthening
CF = COMP + FEAT
WIDTH, DEPTH, YS, HATCH = 2, 3, 7, 8  # the window's nodes, the objective's node, the hatch input


# ---------------------------------------------------------------------------
# CALPHAD and the truth
# ---------------------------------------------------------------------------


def calphad(c: Tensor) -> tuple[Tensor, Tensor]:
    """CALPHAD's freezing range and strengthening of normalized compositions ``c`` (``... x 3``).

    The freezing range is the demo's solidification range (0.3 at the center, near 1 far from
    it). The strengthening fraction rises with the second component (solutes such as magnesium,
    copper or zinc) and the third (the exotic additions), and a little with the first (eutectic
    silicon)."""
    pf = torch.exp(-8.0 * ((c - torch.tensor(CENTER, dtype=c.dtype)) ** 2).sum(-1))
    fr = 0.3 + 0.7 * (1.0 - pf)
    ss = 1.0 - torch.exp(-(0.4 * c[..., 0] + 2.0 * c[..., 1] + 2.5 * c[..., 2]))
    return fr, ss


def error_scale(c: Tensor) -> Tensor:
    """How wrong CALPHAD can be at ``c``: ``ERROR_MIN`` with no exotic component, rising smoothly
    to 1 at an exotic fraction of ``EXOTIC_FULL``."""
    t = (c[..., 2] / EXOTIC_FULL).clamp(0.0, 1.0)
    return ERROR_MIN + (1.0 - ERROR_MIN) * t * t * (3.0 - 2.0 * t)


def _field_params(seed: int, salt: int):
    g = np.random.default_rng([seed, salt])
    freq = g.normal(0.0, 1.5, size=(FIELD_TERMS, 2))
    amp = g.normal(size=FIELD_TERMS)
    phase = g.uniform(0.0, 2.0 * math.pi, size=FIELD_TERMS)
    return freq, amp, phase


def _field_raw(c: Tensor, params) -> Tensor:
    freq, amp, phase = (torch.tensor(p, dtype=c.dtype) for p in params)
    arg = 2.0 * math.pi * (c[..., :2] @ freq.T) + phase
    return (amp * torch.cos(arg)).sum(-1)


def _simplex_grid(step: float = 0.01) -> Tensor:
    n = int(round(1 / step))
    pts = [(i * step, j * step, 1 - (i + j) * step) for i in range(n + 1) for j in range(n + 1 - i)]
    return torch.tensor(pts, dtype=torch.double)


_GRID_C = _simplex_grid()
_FIELDS = {}


def field(c: Tensor, which: str) -> Tensor:
    """A fixed smooth random field on the simplex, zero mean and at most 1 in size
    (``which``: ``"fr"`` or ``"ss"``): 8 random cosines of the first two components."""
    if which not in _FIELDS:
        params = _field_params(FIELD_SEED, {"fr": 1, "ss": 2}[which])
        v = _field_raw(_GRID_C, params)
        _FIELDS[which] = (params, float(v.mean()), float((v - v.mean()).abs().max()))
    params, mean, scale = _FIELDS[which]
    return (_field_raw(c, params) - mean) / scale


def truth(c: Tensor, accuracy: float) -> tuple[Tensor, Tensor]:
    """The alloy's true freezing range and strengthening: CALPHAD's plus the error, of size
    ``accuracy`` times the error map. The freezing range's error is biased downward in the
    exotic region (``BIAS``)."""
    fr_c, ss_c = calphad(c)
    s = error_scale(c)
    exotic = ((s - ERROR_MIN) / (1.0 - ERROR_MIN))
    fr = fr_c + accuracy * s * ((1 - BIAS) * field(c, "fr") - BIAS * exotic)
    ss = ss_c + accuracy * s * field(c, "ss")
    return fr.clamp(0.3, 1.0), ss.clamp(0.0, 1.0)


def eutectic_fraction(fr: Tensor) -> Tensor:
    """The demo's phase fraction from a freezing range (the demo sets fr = 0.3 + 0.7 (1 - pf))."""
    return (1.0 - (fr - 0.3) / 0.7).clamp(0.0, 1.0)


def augment(X: Tensor) -> Tensor:
    """The 18-column input the models see: the 13 inputs, the normalized composition and
    CALPHAD's two features. Differentiable in ``X``."""
    c = composition(X[..., 0:3])
    fr, ss = calphad(c)
    return torch.cat([X, c, fr.unsqueeze(-1), ss.unsqueeze(-1)], dim=-1)


# ---------------------------------------------------------------------------
# Node functions
# ---------------------------------------------------------------------------


def crack_susceptibility(fr: Tensor) -> Tensor:
    """0 for a narrow freezing range, 1 for a wide one (hot cracking)."""
    return torch.sigmoid((fr - CRACK_FR) / CRACK_WIDTH)


def powder(atom: Tensor, fr: Tensor) -> tuple[Tensor, Tensor]:
    """D50 and apparent density of a powder of an alloy with true freezing range ``fr``
    (``... x 1``), atomized at ``atom`` (``... x 2``): the demo's functions with lpbf_composition's
    packing gain near the eutectic."""
    shape = torch.broadcast_shapes(atom.shape[:-1], fr.shape[:-1])
    atom, fr = atom.expand(shape + (2,)), fr.expand(shape + (1,))
    pf = eutectic_fraction(fr)
    d50 = demo.powder_psd_fn(pf, fr, atom)
    ad = demo.powder_density_fn(pf, atom) + PACKING * pf ** 8
    return d50, ad


def melt_pool(d50, ad, power, speed, spot):
    """Melt-pool width and depth: the demo's, both logits shifted by how well the bed couples
    (``lpbf_composition.melt_pool``, with the packing of its ``weak`` level)."""
    shift = COUPLING * (ad - PSD_WEIGHT * (d50 - D50_BEST) ** 2 - (AD_MAX + PACKING))
    width = torch.sigmoid(2.0 * power - 1.5 * speed + 0.8 * spot - 0.3 * d50 + 0.2 * ad + shift)
    depth = torch.sigmoid(2.5 * power - 2.0 * speed + 0.3 * spot - 0.1 * d50 + 0.15 * ad + shift)
    return width, depth


def part_density(depth, lq, stress, fr):
    """The demo's part density, less the cracks: a crack-prone alloy loses density in
    proportion to the residual stress (hot cracking is driven by thermal strain)."""
    return torch.sigmoid(1.5 * depth + 1.0 * lq - 0.8 * stress - CRACK * crack_susceptibility(fr) * stress)


def yield_strength(pd, ss):
    """The demo's yield strength, with the strength a dense part reaches raised by the alloy's
    strengthening: 0.3 + (0.5 + STRENGTH (ss - 0.5)) sigmoid(6 (pd - 0.5))."""
    return 0.3 + (0.5 + STRENGTH * (ss - 0.5)) * torch.sigmoid(6.0 * (pd - 0.5))


class CalphadLPBFNetwork:
    """The test problem with CALPHAD's error at one level (``ACCURACY``; ``"none"``: CALPHAD is exact)."""

    n_nodes = 8
    dim = 13
    parent_nodes = [[], [], [0, 1], [0, 1], [2, 3], [4, 3], [3, 4, 5], [6]]
    active_input_indices = [[3, 4] + CF, [3, 4] + CF, [5, 6, 7], [5, 6, 7], [8, 9, 10], [11, 12], CF, CF]
    names, input_names, feature_names = NAMES, INPUT_NAMES, FEATURE_NAMES
    width, depth, ys, hatch = WIDTH, DEPTH, YS, HATCH

    def __init__(self, accuracy: str = "medium", noise_sd: list[float] | None = None, noise_salt: bytes = NOISE_SALT):
        self.accuracy, self.amp = accuracy, ACCURACY[accuracy]
        self.bounds = torch.tensor([[0.0] * 13, [1.0] * 13])
        self.noise_salt = noise_salt
        self.noise_sd = torch.tensor(noise_sd if noise_sd is not None else NOISE_SD[accuracy])
        self.node_dims = [len(a) + len(p) for a, p in zip(self.active_input_indices, self.parent_nodes)]

    # the true descriptors, from the normalized composition
    def truth(self, c: Tensor) -> tuple[Tensor, Tensor]:
        return truth(c, self.amp)

    def node_fn(self, k: int, x: Tensor) -> Tensor:
        """Node ``k``'s true value from its GP input ``x`` (its active columns of the augmented
        input, then its parents), ``... x 1``."""
        if k in (0, 1):
            fr, _ = self.truth(x[..., 2:5])
            return powder(x[..., 0:2], fr.unsqueeze(-1))[k]
        if k in (2, 3):
            return melt_pool(x[..., 3:4], x[..., 4:5], x[..., 0:1], x[..., 1:2], x[..., 2:3])[k - 2]
        if k == 4:
            return demo.scan_strategy_fn(x[..., 3:4], x[..., 4:5], x[..., 0:1], x[..., 1:2], x[..., 2:3])
        if k == 5:
            return demo.thermal_mgmt_fn(x[..., 2:3], x[..., 3:4], x[..., 0:1], x[..., 1:2])
        fr, ss = self.truth(x[..., 0:3])
        if k == 6:
            return part_density(x[..., 5:6], x[..., 6:7], x[..., 7:8], fr.unsqueeze(-1))
        return yield_strength(x[..., 5:6], ss.unsqueeze(-1))

    def node_input(self, k: int, Z: Tensor, Y: Tensor) -> Tensor:
        """GP input of node ``k`` from the augmented input ``Z`` and node values ``Y``."""
        return torch.cat([Z[..., self.active_input_indices[k]]] + [Y[..., [j]] for j in self.parent_nodes[k]], dim=-1)

    def evaluate_true(self, X: Tensor) -> Tensor:
        """Noiseless values of the 8 nodes at the 13 inputs ``X``, ``... x 8`` (differentiable)."""
        Z = augment(X)
        outs: list[Tensor] = []
        for k in range(self.n_nodes):  # 0..7 is a topological order
            parts = [Z[..., self.active_input_indices[k]]] + [outs[j] for j in self.parent_nodes[k]]
            outs.append(self.node_fn(k, torch.cat(parts, dim=-1)))
        return torch.cat(outs, dim=-1)

    def objective(self, Y: Tensor, X: Tensor) -> Tensor:
        """Yield strength minus the window violation, from node values ``Y`` at inputs ``X``
        (13 or 18 columns; the hatch is column 8 of either)."""
        return window_objective(Y[..., YS], Y[..., WIDTH], Y[..., DEPTH], X[..., HATCH])

    def objective_true(self, X: Tensor) -> Tensor:
        return self.objective(self.evaluate_true(X), X)

    def evaluate(self, X: Tensor) -> Tensor:
        """Noisy observations of every node at the 13 inputs ``X`` (a full evaluation). The noise
        is a fixed function of each row of ``X``."""
        with torch.no_grad():
            return self.evaluate_true(X) + self.noise_sd * _noise(X, self.n_nodes, self.noise_salt)

    def evaluate_nodes(self, nodes: list[int], x_nodes: dict[int, Tensor], salt: bytes) -> dict[int, tuple[float, float]]:
        """True value and noisy observation of each of ``nodes`` from its GP input
        ``x_nodes[k]`` (one row). The noise is a fixed function of the input and ``salt``."""
        out = {}
        with torch.no_grad():
            for k in nodes:
                x = x_nodes[k].reshape(1, -1)
                true = float(self.node_fn(k, x)[0, 0])
                eps = float(_noise(x, 1, self.noise_salt + salt + b"-node%d" % k)[0, 0])
                out[k] = (true, true + float(self.noise_sd[k]) * eps)
        return out


def noise_levels(prob: CalphadLPBFNetwork, fraction: float = NOISE_FRACTION, n_log2: int = 14) -> list[float]:
    """``fraction`` of each node's output range over ``2^n_log2`` Sobol points of the box."""
    from botorch.utils.sampling import draw_sobol_samples

    X = draw_sobol_samples(bounds=prob.bounds, n=2 ** n_log2, q=1, seed=0).squeeze(-2)
    with torch.no_grad():
        Y = prob.evaluate_true(X)
    return [round(fraction * float(Y[:, k].max() - Y[:, k].min()), 6) for k in range(prob.n_nodes)]


# 3% of each node's output range over 2^14 Sobol points (``noise_levels``; checked by the tests)
NOISE_SD = {
    "none": [0.008681, 0.015675, 0.024594, 0.025497, 0.017611, 0.007039, 0.018193, 0.012391],
    "small": [0.008531, 0.01491, 0.024552, 0.025464, 0.017601, 0.007049, 0.018093, 0.01308],
    "medium": [0.008474, 0.014244, 0.024499, 0.02542, 0.017587, 0.007061, 0.017876, 0.014337],
    "large": [0.008439, 0.013943, 0.02446, 0.025389, 0.017576, 0.00707, 0.017825, 0.015819],
}


# ---------------------------------------------------------------------------
# The best process for a powder, the best powder for a composition, and the optimum
# ---------------------------------------------------------------------------
#
# For a fixed melt pool, the best hatch is 0 and the best rotation, contour, preheat and dwell are
# 1, as on lpbf_composition: layer quality rises with rotation and contour and falls with hatch,
# stress falls with preheat and dwell, part density falls with stress (the cracks too), and the
# window's lack-of-fusion term falls with hatch. So the best process for a powder is a search over
# power, speed and spot size (checked against an 8-input search in the tests).

_PGRID = torch.stack(torch.meshgrid(torch.linspace(0, 1, 41), torch.linspace(0, 1, 21), torch.linspace(0, 1, 6),
                                    indexing="ij"), -1).reshape(-1, 3)
_AGRID = torch.stack(torch.meshgrid(torch.linspace(0, 1, 6), torch.linspace(0, 1, 6), indexing="ij"), -1).reshape(-1, 2)
BEST_REST = [0.0, 1.0, 1.0, 1.0, 1.0]  # hatch, rotation, contour, preheat, dwell


def downstream(d50, ad, fr, ss, pvs):
    """Objective at power, speed and spot ``pvs`` (``... x 3``) and the best rest of the process,
    for powders with D50 ``d50``, apparent density ``ad`` and true freezing range and
    strengthening ``fr``, ``ss`` (all ``...``, broadcast against ``pvs[..., 0]``)."""
    w, d = melt_pool(d50, ad, pvs[..., 0], pvs[..., 1], pvs[..., 2])
    zero, one = torch.zeros_like(w), torch.ones_like(w)
    lq = demo.scan_strategy_fn(w, d, zero, one, one)
    stress = demo.thermal_mgmt_fn(lq, d, one, one)
    ys = yield_strength(part_density(d, lq, stress, fr), ss)
    return window_objective(ys, w, d, zero)


def powder_values(descr, C: Tensor, A: Tensor, chunk: int = 8, pgrid: Tensor | None = None) -> Tensor:
    """The best objective over power, speed and spot (on ``_PGRID``) for each composition of
    ``C`` (``n x 3``, normalized) atomized at each row of ``A`` (``m x 2``): ``n x m``. ``descr``
    maps compositions to (freezing range, strengthening): the truth or CALPHAD."""
    fr, ss = descr(C)
    pgrid = _PGRID if pgrid is None else pgrid
    out = []
    with torch.no_grad():
        for i in range(0, C.shape[0], chunk):
            f, s = fr[i:i + chunk, None], ss[i:i + chunk, None]
            d50, ad = powder(A.unsqueeze(0), f.unsqueeze(-1).expand(-1, A.shape[0], 1))
            d50, ad = d50[..., 0], ad[..., 0]  # b x m
            v = downstream(d50[..., None], ad[..., None], f[..., None], s[..., None], pgrid)  # b x m x g
            out.append(v.max(dim=-1).values)
    return torch.cat(out)


def full_x(c, atom, pvs) -> Tensor:
    """The 13 inputs for a normalized composition, atomization and power, speed and spot, with
    the best rest of the process (the weights undo ``composition``'s offset)."""
    w = (torch.as_tensor(c) * (1 + 3 * COMP_EPS) - COMP_EPS).clamp(0.0, 1.0)
    return torch.cat([w, torch.as_tensor(atom), torch.as_tensor(pvs), torch.tensor(BEST_REST)]).to(torch.double)


def refine(prob: CalphadLPBFNetwork, descr, c0, a0, p0, fix_c=False, maxiter=3000):
    """Nelder-Mead on (composition's first two components, atomization, power, speed, spot),
    or with the composition held (``fix_c``), from a start. Returns (value, c, atom, pvs)."""
    from scipy.optimize import minimize

    def unpack(u):
        if fix_c:
            c = torch.as_tensor(c0, dtype=torch.double)
            a, p = u[0:2], u[2:5]
        else:
            c12 = np.clip(u[0:2], 0.0, 1.0)
            c12 = c12 / max(1.0, c12.sum())
            c = torch.tensor([c12[0], c12[1], 1.0 - c12.sum()], dtype=torch.double)
            a, p = u[2:4], u[4:7]
        return c, torch.tensor(np.clip(a, 0, 1)), torch.tensor(np.clip(p, 0, 1))

    def f(u):
        c, a, p = unpack(u)
        fr, ss = descr(c.unsqueeze(0))
        d50, ad = powder(a.unsqueeze(0), fr.reshape(1, 1))
        with torch.no_grad():
            return -float(downstream(d50[0, 0], ad[0, 0], fr[0], ss[0], p))

    u0 = np.concatenate([[] if fix_c else np.asarray(c0)[:2], np.asarray(a0), np.asarray(p0)])
    r = minimize(f, u0, method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-11, "maxiter": maxiter,
                                                       "adaptive": True})
    c, a, p = unpack(r.x)
    return -float(r.fun), c, a, p


def best_of(prob, descr, C: Tensor, top: int = 6, grid: Tensor | None = None):
    """The best composition of ``C`` (and its best atomization and process) under ``descr``:
    the grids, then Nelder-Mead from the ``top`` best grid points. Returns (value, x)."""
    V = powder_values(descr, C, _AGRID if grid is None else grid)
    vc, ia = V.max(dim=1)
    best = (-math.inf, None)
    for i in vc.topk(min(top, C.shape[0])).indices.tolist():
        c, a = C[i], (_AGRID if grid is None else grid)[ia[i]]
        fr, ss = descr(c.unsqueeze(0))
        d50, ad = powder(a.unsqueeze(0), fr.reshape(1, 1))
        with torch.no_grad():
            p = _PGRID[downstream(d50[0, 0], ad[0, 0], fr[0], ss[0], _PGRID).argmax()]
        v, c2, a2, p2 = refine(prob, descr, c, a, p)
        if v > best[0]:
            best = (v, full_x(c2, a2, p2))
    return best


def composition_value(prob, c: Tensor, descr=None) -> tuple[float, Tensor]:
    """The best objective over atomization and process for one normalized composition ``c``,
    under the truth (or ``descr``), and the inputs that reach it."""
    descr = descr or prob.truth
    V = powder_values(descr, c.unsqueeze(0), _AGRID)[0]
    a = _AGRID[V.argmax()]
    fr, ss = descr(c.unsqueeze(0))
    d50, ad = powder(a.unsqueeze(0), fr.reshape(1, 1))
    with torch.no_grad():
        p = _PGRID[downstream(d50[0, 0], ad[0, 0], fr[0], ss[0], _PGRID).argmax()]
    v, c2, a2, p2 = refine(prob, descr, c, a, p, fix_c=True)
    return v, full_x(c2, a2, p2)


def optimum(prob: CalphadLPBFNetwork, path: Path | None = None, step: float = 0.02) -> dict:
    """Maximum of the noiseless objective: a simplex grid of compositions (``step``) with the
    atomization and process grids, then Nelder-Mead from the best few, checked by evaluating the
    13 inputs through the network."""
    if path is not None and Path(path).exists():
        return json.loads(Path(path).read_text())
    v, x = best_of(prob, prob.truth, _simplex_grid(step), top=8)
    with torch.no_grad():
        Y = prob.evaluate_true(x.unsqueeze(0))[0]
        f13 = float(prob.objective_true(x.unsqueeze(0))[0])
    c = composition(x[:3])
    fr, ss = prob.truth(c.unsqueeze(0))
    frc, ssc = calphad(c.unsqueeze(0))
    res = {"x": x.tolist(), "f": f13, "f_search": v, "accuracy": prob.accuracy, "composition": c.tolist(),
           "freezing_range": {"true": float(fr[0]), "calphad": float(frc[0])},
           "strengthening": {"true": float(ss[0]), "calphad": float(ssc[0])},
           "violation_at_optimum": float(violation(Y[WIDTH], Y[DEPTH], x[HATCH])),
           "nodes_at_optimum": dict(zip(NAMES, Y.tolist())), "noise_sd": prob.noise_sd.tolist()}
    if path is not None:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(res, indent=1))
    return res


def calphad_choice(prob: CalphadLPBFNetwork, step: float = 0.02) -> dict:
    """The composition a method would pick from CALPHAD's features alone (the best composition if
    CALPHAD were right, atomization and process tuned on that belief), and the true best value
    that composition can reach once its atomization and process are tuned on the truth."""
    v_cal, x_cal = best_of(prob, lambda c: calphad(c), _simplex_grid(step), top=8)
    c = composition(x_cal[:3])
    v_true, x_true = composition_value(prob, c)
    return {"composition": c.tolist(), "value_believed": v_cal, "value_true": v_true, "x": x_true.tolist()}


def process_value(prob: CalphadLPBFNetwork, c, atom, polish: bool = True) -> tuple[float, Tensor]:
    """The best objective over the process for the powder of normalized composition ``c``
    atomized at ``atom`` (true behavior), and the 13 inputs that reach it."""
    from scipy.optimize import minimize

    c, atom = torch.as_tensor(c, dtype=torch.double), torch.as_tensor(atom, dtype=torch.double)
    fr, ss = prob.truth(c.unsqueeze(0))
    d50, ad = powder(atom.unsqueeze(0), fr.reshape(1, 1))
    d50, ad, fr, ss = d50[0, 0], ad[0, 0], fr[0], ss[0]
    with torch.no_grad():
        v = downstream(d50, ad, fr, ss, _PGRID)
    p0 = _PGRID[v.argmax()]
    best = (float(v.max()), p0)
    if polish:
        def f(u):
            with torch.no_grad():
                return -float(downstream(d50, ad, fr, ss, torch.tensor(np.clip(u, 0, 1))))
        r = minimize(f, p0.numpy(), method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-11, "maxiter": 2000,
                                                                   "adaptive": True})
        if -r.fun > best[0]:
            best = (-float(r.fun), torch.tensor(np.clip(r.x, 0, 1)))
    return best[0], full_x(c, atom, best[1])


def powder_values_rows(prob: CalphadLPBFNetwork, C: Tensor, A: Tensor, pgrid: Tensor | None = None,
                       chunk: int = 256) -> Tensor:
    """The best objective over power, speed and spot (on a grid) for each row pair of normalized
    compositions ``C`` and atomizations ``A`` (true behavior): ``n``."""
    pgrid = _PGRID if pgrid is None else pgrid
    fr, ss = prob.truth(C)
    d50, ad = powder(A, fr.unsqueeze(-1))
    out = []
    with torch.no_grad():
        for i in range(0, C.shape[0], chunk):
            sl = slice(i, i + chunk)
            v = downstream(d50[sl], ad[sl], fr[sl, None], ss[sl, None], pgrid)
            out.append(v.max(dim=-1).values)
    return torch.cat(out)
