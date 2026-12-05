#!/usr/bin/env python3
r"""
A campaign layer that makes the 5-node synthetic network behave more like the
real Al campaign (issue #265; requested on #275 after the Dec 4 meeting).

``FiveNodeMOFunctionNetwork`` is left unchanged. ``RealisticCampaign`` wraps it
and adds what the meeting asked for:

* **Constraints like the real problem's.** The 20 inputs are given physical
  roles: x1..x10 are ten alloying additions, each as a fraction of its cap in
  the PR #72 design box (x1 is Sc, so objective 1, ``f1 = x1``, plays the
  critical-mineral burden), and x11..x20 are ten process settings (melt
  temperature, laser power, speed, hatch, layer, plate temperature, atomizer
  amplitude, ageing temperature, sieve cut). On top of the base problem's
  ``0 <= x_i <= 1`` the campaign has
    - linear composition caps from PR #72 (total solute <= 15 wt%, Sc + Zr,
      Mn + Cr, Mg + Zn; Mg + Si is optional, since it excludes AlSi10Mg),
    - an LPBF energy-density window and a sieve-cut ordering, both linear in
      the inputs,
    - a known nonlinear constraint: the melt must be 50 C above the alloy's
      liquidus (peritectic formers such as Zr and Ti raise it steeply),
    - a sparsity rule: at most four additions, each at least 0.1 wt% if used,
    - feedstock that arrives late (Zr and Fe unavailable for the first runs),
    - unknown constraints: runs that make no usable powder or crack when
      printed are ABANDONED, and runs hit by a mechanical problem are FAILED
      and can be retried (the Ax statuses of issue #274).
* **Noise.** Measurement noise on every reported output, intrinsic
  run-to-run variation that propagates downstream (a powder that came out
  coarse is the powder that gets printed), and the realized composition
  differing from the charge (Mg and Zn evaporate, Zr and Ti dissolve
  incompletely). Levels are noise-to-signal ratios, calibrated in
  ``validate_synthetic.py`` and the README.
* **Initialization.** A literature pseudo-dataset that differs from the lab's
  function (a systematic offset, a smooth discrepancy field, more scatter,
  most outputs unreported, clustered on a few alloy families), two known
  baselines (AlSi10Mg- and Scalmalloy-like), agent picks taken from the
  literature data, and space-filling points around them.

Everything is seeded; nothing here changes ``FiveNodeMOFunctionNetwork`` or
its known Pareto front. With the realistic constraints the front loses the
open interval ``0 < f1 < floor`` (Sc below its minimum dose); see
``max_hv`` and ``single_objective_optimum``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import torch
from torch import Tensor

from benchmarks.eifn_synthetic.five_node_mo_network import FiveNodeMOFunctionNetwork
from benchmarks.eifn_synthetic.tunable_network import TunableFiveNodeNetwork

# ---------------------------------------------------------------------------
# What the 20 inputs stand for
# ---------------------------------------------------------------------------

#: x1..x10: alloying additions; x_i = wt% / cap. Caps are PR #72's recommended
#: upper bounds (edison-trajectories/element-bounds/02_finalized_bounds_table.md).
ELEMENTS: Tuple[str, ...] = ("Sc", "Zr", "Mg", "Si", "Mn", "Cr", "Ti", "Fe", "Zn", "Er")
CAP_WT: Tuple[float, ...] = (0.8, 1.0, 5.0, 12.0, 5.0, 3.0, 0.5, 0.5, 8.0, 0.5)

#: x11..x20: process settings, each mapped from [-5, 5] linearly or log-linearly.
PROCESS: Tuple[Tuple[str, float, float, str], ...] = (
    ("melt_T_C", 700.0, 1100.0, "lin"),  # x11, atomizer melt setpoint
    ("power_W", 100.0, 400.0, "log"),  # x12, LPBF
    ("speed_mm_s", 200.0, 2000.0, "log"),  # x13
    ("hatch_mm", 0.05, 0.20, "log"),  # x14
    ("layer_mm", 0.02, 0.06, "log"),  # x15
    ("plate_T_C", 25.0, 200.0, "lin"),  # x16, heated build plate
    ("amplitude_pct", 40.0, 100.0, "lin"),  # x17, ultrasonic amplitude
    ("age_T_C", 150.0, 400.0, "lin"),  # x18, ageing temperature
    ("sieve_low_um", 10.0, 40.0, "lin"),  # x19, lower sieve cut
    ("sieve_high_um", 30.0, 90.0, "lin"),  # x20, upper sieve cut
)

#: Stages of one run, in order, and the node groups each one measures.
#: Node 1 is the CALPHAD-like node: computed, never fails, needs no run.
STAGES: Tuple[str, ...] = ("atomize", "print", "test")
STAGE_GROUPS: Dict[str, List[int]] = {"atomize": [1], "print": [2], "test": [3, 4]}

#: Liquidus of each primary phase against the content of its element (wt%),
#: COST 507 via pycalphad, from bofn-seeding/first-six/results/calphad/
#: liquidus_vs_content.csv. Sc is approximate (Al-Sc eutectic at ~0.55 wt%).
_LIQUIDUS_TABLES: Dict[str, Tuple[Tuple[float, ...], Tuple[float, ...]]] = {
    "Zr": ((0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0), (660.0, 726.4, 792.6, 834.7, 867.8, 894.8, 917.4, 946.0, 985.1)),
    "Ti": ((0.0, 0.2, 0.5, 0.8, 1.0), (660.0, 702.3, 791.1, 842.2, 867.8)),
    "Cr": ((0.0, 0.5, 1.0, 2.0, 3.0), (660.0, 661.7, 732.4, 779.0, 810.6)),
    "Mn": ((0.0, 2.0, 4.0, 5.0, 6.0), (660.0, 658.7, 694.8, 723.4, 744.5)),
    "Sc": ((0.0, 0.55, 0.8, 1.0), (660.0, 659.0, 700.0, 730.0)),
}
#: Slopes of the Al-rich liquidus (C per wt%) for elements that lower it.
_FCC_SLOPES: Dict[str, float] = {"Si": -6.6, "Mg": -5.6, "Zn": -2.5}
_SUPERHEAT_MIN_C = 50.0


def _interp(x: Tensor, xp: Sequence[float], fp: Sequence[float]) -> Tensor:
    """Piecewise-linear interpolation in torch, extrapolating the end segments."""
    xp_t = torch.tensor(xp, dtype=x.dtype, device=x.device)
    fp_t = torch.tensor(fp, dtype=x.dtype, device=x.device)
    i = torch.searchsorted(xp_t, x.detach().contiguous()).clamp(1, len(xp) - 1)
    x0, x1 = xp_t[i - 1], xp_t[i]
    y0, y1 = fp_t[i - 1], fp_t[i]
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def composition_wt(X: Tensor) -> Tensor:
    """wt% of the ten additions from the network inputs, ``... x 10``."""
    caps = torch.tensor(CAP_WT, dtype=X.dtype, device=X.device)
    return X[..., :10] * caps


def process_values(X: Tensor) -> Tensor:
    """Physical process settings (``PROCESS`` order) from x11..x20, ``... x 10``."""
    cols = []
    for j, (_, lo, hi, scale) in enumerate(PROCESS):
        t = (X[..., 10 + j] + 5.0) / 10.0
        if scale == "log":
            cols.append(torch.exp(math.log(lo) + t * (math.log(hi) - math.log(lo))))
        else:
            cols.append(lo + t * (hi - lo))
    return torch.stack(cols, dim=-1)


def liquidus_C(X: Tensor, sharpness: float = 2.0) -> Tensor:
    """Approximate liquidus (C) of the composition in ``X``: a smooth maximum
    over the Al-rich liquidus and each peritectic or primary phase's liquidus."""
    wt = composition_wt(X)
    idx = {e: k for k, e in enumerate(ELEMENTS)}
    t_fcc = 660.0 + sum(s * wt[..., idx[e]] for e, s in _FCC_SLOPES.items())
    t_fcc = t_fcc.clamp(min=577.0)
    temps = [t_fcc] + [_interp(wt[..., idx[e]], *tab) for e, tab in _LIQUIDUS_TABLES.items()]
    T = torch.stack(temps, dim=-1)
    return sharpness * torch.logsumexp(T / sharpness, dim=-1) - sharpness * math.log(len(temps))


def melt_superheat_C(X: Tensor) -> Tensor:
    """Melt setpoint (x11) minus the liquidus, C."""
    return process_values(X)[..., 0] - liquidus_C(X)


def energy_density_J_mm3(X: Tensor) -> Tensor:
    """Volumetric energy density P / (v h t) of the LPBF settings, J/mm^3."""
    p = process_values(X)
    return p[..., 1] / (p[..., 2] * p[..., 3] * p[..., 4])


# ---------------------------------------------------------------------------
# Constraints
# ---------------------------------------------------------------------------


@dataclass
class ConstraintSpec:
    """The real problem's constraint types, mapped onto the 20 inputs.

    Defaults follow PR #72's design box and the seeding plan on #275.
    """

    total_solute_wt: float = 15.0  # Al >= 85 wt%
    joint_caps_wt: Dict[Tuple[str, ...], float] = field(
        default_factory=lambda: {("Sc", "Zr"): 1.5, ("Mn", "Cr"): 7.0, ("Mg", "Zn"): 10.0}
    )
    mg_si_cap_wt: Optional[float] = None  # PR #72's Mg + Si <= 6; it excludes AlSi10Mg
    max_additions: int = 4
    min_dose_wt: float = 0.1  # an addition, if used, is at least this much
    ved_window_J_mm3: Tuple[float, float] = (40.0, 120.0)
    min_sieve_gap_um: float = 15.0
    min_superheat_C: float = _SUPERHEAT_MIN_C
    #: elements not on the shelf until a given run index (0-based); empty by
    #: default. ``with_feedstock_delays()`` gives the Dec 2026 situation.
    unavailable_until: Dict[str, int] = field(default_factory=dict)

    @classmethod
    def with_feedstock_delays(cls, zr: int = 3, fe: int = 9) -> "ConstraintSpec":
        """Zr arrives after ``zr`` runs and Fe after ``fe`` (neither was on the
        Nov 13 shelf list in #146)."""
        return cls(unavailable_until={"Zr": zr, "Fe": fe})


class RealLikeConstraints:
    """Feasibility of network inputs under the real problem's constraint types.

    * ``inequality_constraints``: every linear constraint, base box included,
      in ``optimize_acqf``'s ``(indices, coefficients, rhs)`` format
      (``sum_i X[indices[i]] * coefficients[i] >= rhs``).
    * ``nonlinear_inequality_constraints``: ``[(callable, True)]``, the
      superheat rule, for ``optimize_acqf`` (``callable(x) >= 0`` is feasible).
    * The sparsity rule and minimum dose are combinatorial and are not in
      either list. ``is_feasible`` checks them, ``sample`` respects them, and
      for a continuous optimizer working inside one candidate's element set,
      ``fixed_features_for`` pins the unused additions at 0 and ``bounds_for``
      keeps the used ones at or above their minimum dose.
    """

    def __init__(self, spec: Optional[ConstraintSpec] = None, dtype: torch.dtype = torch.double) -> None:
        self.spec = spec or ConstraintSpec()
        self.dtype = dtype
        s = self.spec
        caps = torch.tensor(CAP_WT, dtype=dtype)
        self.caps = caps
        self.floors = (s.min_dose_wt / caps).clamp(max=1.0)
        idx = {e: k for k, e in enumerate(ELEMENTS)}

        lin: List[Tuple[Tensor, Tensor, float]] = []
        names: List[str] = []

        def add(indices: Sequence[int], coefs: Sequence[float], rhs: float, name: str) -> None:
            lin.append(
                (
                    torch.tensor(list(indices), dtype=torch.long),
                    torch.tensor(list(coefs), dtype=dtype),
                    float(rhs),
                )
            )
            names.append(name)

        for i in range(10):  # the base problem's box on x1..x10
            add([i], [1.0], 0.0, f"x{i + 1} >= 0")
            add([i], [-1.0], -1.0, f"x{i + 1} <= 1")
        add(range(10), [-c for c in CAP_WT], -s.total_solute_wt, f"total solute <= {s.total_solute_wt} wt%")
        joint = dict(s.joint_caps_wt)
        if s.mg_si_cap_wt is not None:
            joint[("Mg", "Si")] = s.mg_si_cap_wt
        for els, cap in joint.items():
            ks = [idx[e] for e in els]
            add(ks, [-CAP_WT[k] for k in ks], -cap, f"{' + '.join(els)} <= {cap} wt%")

        # log VED = log P - log v - log h - log t is linear in x12..x15
        c0, coef = 0.0, []
        for j, sign in zip(range(1, 5), (1.0, -1.0, -1.0, -1.0)):
            _, lo, hi, _ = PROCESS[j]
            span = math.log(hi) - math.log(lo)
            c0 += sign * (math.log(lo) + span / 2)
            coef.append(sign * span / 10)
        lo_ved, hi_ved = s.ved_window_J_mm3
        add(range(11, 15), coef, math.log(lo_ved) - c0, f"VED >= {lo_ved} J/mm3")
        add(range(11, 15), [-c for c in coef], -(math.log(hi_ved) - c0), f"VED <= {hi_ved} J/mm3")

        # sieve: high - low >= gap; low = 25 + 3 x19, high = 60 + 6 x20
        (_, l_lo, l_hi, _), (_, h_lo, h_hi, _) = PROCESS[8], PROCESS[9]
        a_l, b_l = (l_lo + l_hi) / 2, (l_hi - l_lo) / 10
        a_h, b_h = (h_lo + h_hi) / 2, (h_hi - h_lo) / 10
        add([18, 19], [-b_l, b_h], s.min_sieve_gap_um - (a_h - a_l), f"sieve gap >= {s.min_sieve_gap_um} um")

        self.inequality_constraints = lin
        self.constraint_names = names
        self.nonlinear_inequality_constraints = [(self.superheat_margin, True)]

    # -------------------------------------------------------------- pieces

    def superheat_margin(self, X: Tensor) -> Tensor:
        """Melt setpoint minus (liquidus + minimum superheat), C; >= 0 is feasible."""
        return melt_superheat_C(X) - self.spec.min_superheat_C

    def linear_slack(self, X: Tensor) -> Tensor:
        """``sum(coef * x) - rhs`` for every linear constraint, ``... x n_linear``."""
        cols = [(X[..., i] * c.to(X)).sum(-1) - r for i, c, r in self.inequality_constraints]
        return torch.stack(cols, dim=-1)

    def get_inequality_constraints(self, normalized: bool = False) -> List[Tuple[Tensor, Tensor, float]]:
        """Linear constraints for inputs in ``[-5, 5]^20`` or, with
        ``normalized=True``, for ``z`` in the unit cube (``x = -5 + 10 z``)."""
        if not normalized:
            return list(self.inequality_constraints)
        return [(i, 10.0 * c, r + 5.0 * float(c.sum())) for i, c, r in self.inequality_constraints]

    def available_mask(self, run_index: Optional[int]) -> Tensor:
        """Which of the ten additions can be charged at ``run_index`` (None: all)."""
        mask = torch.ones(10, dtype=torch.bool)
        if run_index is None:
            return mask
        for e, until in self.spec.unavailable_until.items():
            if run_index < until:
                mask[ELEMENTS.index(e)] = False
        return mask

    def fixed_features_for(self, x: Tensor) -> Dict[int, float]:
        """``{index: 0.0}`` for the additions ``x`` does not use, for
        ``optimize_acqf(..., fixed_features=...)`` inside its element set."""
        return {i: 0.0 for i in range(10) if float(x[..., i]) <= 0.0}

    def bounds_for(self, x: Tensor) -> Tensor:
        """``2 x 20`` bounds for ``optimize_acqf`` inside ``x``'s element set:
        each addition ``x`` uses runs from its minimum dose to 1, the unused
        ones are pinned at 0 (pass ``fixed_features_for(x)`` too), and the
        process settings keep ``[-5, 5]``."""
        b = torch.empty(2, 20, dtype=self.dtype)
        used = x[..., :10].reshape(10) > 0
        b[0, :10] = torch.where(used, self.floors, torch.zeros_like(self.floors))
        b[1, :10] = used.to(self.dtype)
        b[0, 10:], b[1, 10:] = -5.0, 5.0
        return b

    def is_feasible(self, X: Tensor, run_index: Optional[int] = None, tol: float = 1e-8) -> Tensor:
        """All constraints at once, ``...`` booleans. ``run_index`` applies the
        feedstock schedule to every row (None: everything is on the shelf)."""
        comp = X[..., :10]
        used = comp > tol
        ok = ((X[..., 10:] >= -5 - tol) & (X[..., 10:] <= 5 + tol)).all(-1)
        ok &= (self.linear_slack(X) >= -1e-6).all(-1)
        ok &= self.superheat_margin(X) >= -1e-6
        ok &= used.sum(-1) <= self.spec.max_additions
        ok &= (~used | (comp >= self.floors.to(X) - tol)).all(-1)
        ok &= (~used | self.available_mask(run_index).to(X.device)).all(-1)
        return ok

    def sample(
        self,
        n: int,
        seed: int = 0,
        run_index: Optional[int] = None,
        n_additions: Optional[Sequence[int]] = None,
    ) -> Tensor:
        """``n`` feasible inputs, ``n x 20``, by rejection sampling.

        Each composition uses 1 to ``max_additions`` of the available elements
        (equally likely counts unless ``n_additions`` lists the allowed ones),
        with amounts uniform between the floor and the cap. The LPBF and sieve
        settings are uniform, and the melt setpoint is uniform over what the
        superheat rule leaves.
        """
        gen = torch.Generator().manual_seed(seed)
        avail = torch.nonzero(self.available_mask(run_index)).flatten()
        counts = list(n_additions) if n_additions is not None else list(range(1, self.spec.max_additions + 1))
        counts = [k for k in counts if k <= len(avail)]
        out, have = [], 0
        while have < n:
            m = max(4 * (n - have), 256)
            X = torch.zeros(m, 20, dtype=self.dtype)
            k = torch.tensor(counts)[torch.randint(len(counts), (m,), generator=gen)]
            scores = torch.rand(m, len(avail), generator=gen)
            ranks = scores.argsort(dim=-1).argsort(dim=-1)
            chosen = ranks < k.unsqueeze(-1)
            amounts = self.floors[avail] + (1 - self.floors[avail]) * torch.rand(m, len(avail), generator=gen, dtype=self.dtype)
            X[:, avail] = torch.where(chosen, amounts, torch.zeros_like(amounts))
            X[:, 10:] = -5 + 10 * torch.rand(m, 10, generator=gen, dtype=self.dtype)
            # melt setpoint: uniform between liquidus + superheat and the top of its range
            _, t_lo, t_hi, _ = PROCESS[0]
            t_min = (liquidus_C(X) + self.spec.min_superheat_C).clamp(min=t_lo)
            u = torch.rand(m, generator=gen, dtype=self.dtype)
            t_set = t_min + u * (t_hi - t_min).clamp(min=0.0)
            X[:, 10] = -5 + 10 * (t_set - t_lo) / (t_hi - t_lo)
            X[:, 10] = X[:, 10].clamp(-5, 5)
            keep = self.is_feasible(X, run_index=run_index)
            out.append(X[keep])
            have += int(keep.sum())
        return torch.cat(out)[:n]


# ---------------------------------------------------------------------------
# Noise and failures
# ---------------------------------------------------------------------------

#: Output columns of ``FiveNodeMOFunctionNetwork.evaluate``.
OUTPUT_NAMES: Tuple[str, ...] = (
    "node 1 (CALPHAD-like)",
    "node 2a (atomization)",
    "node 2b (atomization)",
    "node 3 (print)",
    "node 4a (= x1, measured Sc)",
    "node 4b (microstructure)",
    "objective 1 (burden, = x1)",
    "objective 2 (strength, minimized)",
)
#: Domain each intermediate output must stay in, for the node it feeds.
_OUTPUT_DOMAINS: Tuple[Tuple[float, float], ...] = (
    (0.0, 1.0),
    (-5.12, 5.12),
    (-5.12, 5.12),
    (-5.0, 5.0),
    (0.0, 1.0),
    (-5.0, 5.0),
)


@dataclass
class NoiseSpec:
    """Noise levels as noise-to-signal ratios: noise SD over the output's
    robust spread (IQR / 1.349) across feasible designs.

    Objective 2 (strength) is the exception, because its spread over random
    designs is dominated by poor alloys: its noise SD is
    ``sqrt(a^2 + (r * |f2|)^2)``, where ``a`` is ``objective2_abs_frac`` of the
    room for improvement (the AlSi10Mg-like baseline's value minus the best
    value at the Scalmalloy-like burden) and ``r`` is ``objective2_rel_sd``.
    That compares with tensile scatter of about 3-14 MPa within a build and
    8-23 MPa from build to build (CV 3-5 %, Edison q14) against roughly 280 MPa
    between as-built AlSi10Mg and the best LPBF Al alloys, and lets weak,
    defect-ridden alloys scatter more. Defaults and their sources are in the
    README ("Noise"); ``validate_synthetic.py`` checks them.
    """

    #: measurement error on what is reported (does not propagate). The powder
    #: is measured precisely (laser diffraction D50 CV < 1 %, q14); its
    #: variation is in ``process_nsr``. Node 4a and objective 1 are the measured
    #: Sc, so they take the composition measurement below; objective 2 takes
    #: ``objective2_abs_frac`` and ``objective2_rel_sd``.
    measurement_nsr: Tuple[float, ...] = (0.0, 0.05, 0.05, 0.15, 0.0, 0.15, 0.0, 0.0)
    #: objective 2: absolute SD as a fraction of the room for improvement, and relative SD
    objective2_abs_frac: float = 0.05
    objective2_rel_sd: float = 0.05
    #: intrinsic run-to-run variation, passed on to the next node (a small
    #: ultrasonic atomizer, remade feedstock every run: larger than the 2-5 %
    #: CV of routine gas-atomized batches in q14)
    process_nsr: Tuple[float, ...] = (0.0, 0.20, 0.20, 0.10, 0.0, 0.05, 0.0, 0.0)
    #: realized / charged amount of each addition: mean and SD (``ELEMENTS`` order).
    #: LPBF alone loses 6-19 % of the Mg and 14-27 % of the Zn (q14)
    recovery_mean: Tuple[float, ...] = (0.97, 0.85, 0.88, 0.95, 0.97, 0.95, 0.85, 0.98, 0.80, 0.95)
    recovery_sd: Tuple[float, ...] = (0.03, 0.10, 0.05, 0.05, 0.03, 0.05, 0.10, 0.03, 0.07, 0.05)
    #: SD of the composition measurement, as a fraction of the amount (ICP is
    #: about +-0.03 wt% for Mg and Zn, q14: 5 % at 0.6 wt%)
    composition_rel_sd: float = 0.05

    @classmethod
    def none(cls) -> "NoiseSpec":
        return cls(
            measurement_nsr=(0.0,) * 8,
            objective2_abs_frac=0.0,
            objective2_rel_sd=0.0,
            process_nsr=(0.0,) * 8,
            recovery_mean=(1.0,) * 10,
            recovery_sd=(0.0,) * 10,
            composition_rel_sd=0.0,
        )


@dataclass
class FailureSpec:
    """Abandoned and failed runs (Ax's ABANDONED and FAILED, issue #274).

    ABANDONED: the inputs don't work. A run is abandoned at ``atomize`` if
    node 2a's actual value is above the ``abandon_quantile`` of feasible
    designs (no usable powder in the cut), and at ``print`` if node 3's is
    (the cubes crack). The stage's own outputs are still measured; nothing
    downstream is. FAILED: something mechanical went wrong (a clogged nozzle,
    a recoater crash, a bad grip) with probability ``p_failed`` per stage,
    regardless of the inputs; the stage and everything after it is lost, and
    the same inputs can be run again.
    """

    p_failed: Dict[str, float] = field(default_factory=lambda: {"atomize": 0.10, "print": 0.05, "test": 0.02})
    abandon_quantile: Dict[str, float] = field(default_factory=lambda: {"atomize": 0.85, "print": 0.75})

    @classmethod
    def none(cls) -> "FailureSpec":
        return cls(p_failed={s: 0.0 for s in STAGES}, abandon_quantile={"atomize": 1.0, "print": 1.0})


@dataclass
class LiteratureSpec:
    """How the published record differs from the lab's own results.

    Objective 2's offset and field are in units of the room for improvement
    (about 280 MPa), the rest in units of each output's spread. Strength:
    published values look 0.2 of the room (about 55 MPa, 10-20 % of the
    strength) better than the lab will get, with a smooth field of SD 0.15 on
    top; Edison q14 puts lab-vs-literature offsets at 10-20 % for strength,
    in either direction (one lab's own powder came out 13 % stronger). Print
    (density): the field's SD is 1.0 spread, because in the Barrionuevo
    AlSi10Mg rows papers printing at the same energy density disagree by
    1.2 spreads (4.2 % density), seven times their replicates.
    """

    n_rows: int = 40
    #: systematic offset per output (published minus lab)
    offset: Tuple[float, ...] = (0.0, 0.3, -0.2, -0.3, 0.0, -0.2, 0.0, -0.2)
    #: SD of a smooth discrepancy field per output
    field_sd: Tuple[float, ...] = (0.0, 0.3, 0.3, 1.0, 0.0, 0.3, 0.0, 0.15)
    field_lengthscale: float = 0.3  # in the unit cube of the feasible inputs
    #: published scatter relative to the lab's measurement noise: 2x the SD is
    #: 4x the variance, the NIST round robin's between-lab ratio (q14)
    noise_mult: float = 2.0
    #: chance that a paper reports each node group (node 1 is always computable)
    report_prob: Tuple[float, ...] = (1.0, 0.10, 0.60, 0.40, 0.80)


# ---------------------------------------------------------------------------
# Alloy families for the literature and the baselines
# ---------------------------------------------------------------------------

#: Nominal compositions (wt%) of the families in the published record. The
#: first two are the baselines. Amounts above a cap are clipped to it.
FAMILIES: Dict[str, Dict[str, float]] = {
    "AlSi10Mg-like": {"Si": 10.0, "Mg": 0.35},
    "Scalmalloy-like": {"Sc": 0.66, "Zr": 0.42, "Mg": 4.6, "Mn": 0.49},
    "Al-Mn-Cr-Zr": {"Mn": 4.8, "Cr": 0.9, "Zr": 1.0, "Mg": 1.2},
    "Al-Fe-Mg-Zr": {"Fe": 0.5, "Mg": 1.0, "Zr": 1.0},
    "Al-Mg-Si-Ti": {"Mg": 5.0, "Si": 2.5, "Ti": 0.5},
    "7xxx+Zr": {"Zn": 5.5, "Mg": 2.5, "Zr": 0.5},
}


def family_x(name: str, dtype: torch.dtype = torch.double) -> Tensor:
    """x1..x10 of a family's nominal composition."""
    x = torch.zeros(10, dtype=dtype)
    for e, wt in FAMILIES[name].items():
        k = ELEMENTS.index(e)
        x[k] = min(wt / CAP_WT[k], 1.0)
    return x


# ---------------------------------------------------------------------------
# The campaign
# ---------------------------------------------------------------------------


@dataclass
class RunRecord:
    """What a batch of runs gave."""

    X_target: Tensor  # n x 20, what was asked for
    X_realized: Tensor  # n x 20, what was made (composition after losses)
    X_measured: Tensor  # n x 20, composition as measured; process as set
    Y_actual: Tensor  # n x 8, the physical values (no measurement error)
    Y: Tensor  # n x 8, as reported: measurement error, NaN where not measured
    status: List[str]  # COMPLETED, ABANDONED@<stage> or FAILED@<stage>
    cost: Tensor  # n, cost of the stages actually run


class RealisticCampaign:
    """The synthetic network with real-problem constraints, noise, failures,
    literature pseudo-data and seed designs (see module doc).

    ``ruggedness`` scales the cosine frequencies of nodes 3 to 5
    (``TunableFiveNodeNetwork``). The default, 0.1, is the calibrated value:
    at 1 (the #265 function as published) a few percent of composition and
    process scatter moves objective 2 by more than the whole improvement
    range, so replicates of the baselines disagree by 1.2 to 1.5 times the
    room to improve; at 0.1 they disagree by 0.06 to 0.09 of it, or 0.10 to
    0.11 with measurement error (``validate_synthetic.py``, README). Pass
    ``ruggedness=1.0`` for the original function.

    Example::

        camp = RealisticCampaign(seed=0)
        lit = camp.literature_data()            # published pseudo-data
        X0, roles = camp.initial_design({"baseline": 2, "literature": 3, "space_filling": 1})
        rec = camp.run(X0)                      # noisy, partial, with statuses
        train_X, train_Y = camp.node_training_data(rec.X_measured, rec.Y)
    """

    #: cost of each stage in dollars (bofn-prelim's COSTS)
    STAGE_COST = {"calphad": 10.0, "atomize": 1500.0, "print": 2500.0, "test": 200.0}

    def __init__(
        self,
        seed: int = 0,
        constraints: Optional[ConstraintSpec] = None,
        noise: Optional[NoiseSpec] = None,
        failures: Optional[FailureSpec] = None,
        literature: Optional[LiteratureSpec] = None,
        negate: bool = False,
        ruggedness: float = 0.1,
        n_reference: int = 2**14,
        dtype: torch.dtype = torch.double,
    ) -> None:
        self.seed = seed
        self.dtype = dtype
        self.ruggedness = ruggedness
        self.problem: FiveNodeMOFunctionNetwork = TunableFiveNodeNetwork(ruggedness=ruggedness, negate=False, dtype=dtype)
        self.negate = negate
        self.constraints = RealLikeConstraints(constraints, dtype=dtype)
        self.noise = noise or NoiseSpec()
        self.failures = failures or FailureSpec()
        self.literature = literature or LiteratureSpec()

        # reference population: feasible designs, noise-free outputs. It, the
        # baselines and the noise levels are the same for every seed; the seed
        # sets the noise draws, failures and the literature record.
        X_ref = self.constraints.sample(n_reference, seed=10_000)
        Y_ref = self.problem.evaluate(X_ref)
        q = torch.quantile(Y_ref, torch.tensor([0.25, 0.75], dtype=dtype), dim=0)
        spread = (q[1] - q[0]) / 1.349
        self.spread = torch.where(spread > 0, spread, Y_ref.std(0))
        self.X_reference, self.Y_reference = X_ref, Y_ref
        fq = self.failures.abandon_quantile
        self.abandon_threshold = {
            "atomize": float(torch.quantile(Y_ref[:, 1], fq["atomize"])) if fq["atomize"] < 1 else math.inf,
            "print": float(torch.quantile(Y_ref[:, 3], fq["print"])) if fq["print"] < 1 else math.inf,
        }

        self.baselines = self._make_baselines()
        Yb = self.problem.evaluate(self.baselines)
        self.baseline_values = Yb[:, 6:]
        room = float(Yb[0, 7]) - self.single_objective_optimum(float(Yb[1, 6]))
        self.improvement_room = room
        self.objective2_abs_sd = self.noise.objective2_abs_frac * room
        meas = torch.tensor(self.noise.measurement_nsr, dtype=dtype) * self.spread
        meas[7] = 0.0  # objective 2 uses objective2_sd()
        self.measurement_sd = meas
        self.process_sd = torch.tensor(self.noise.process_nsr, dtype=dtype) * self.spread
        self._gen = torch.Generator().manual_seed(seed)
        self._rff = self._make_discrepancy_field()

    # ------------------------------------------------------------ baselines

    def _make_baselines(self, quantile: float = 0.10) -> Tensor:
        """AlSi10Mg-like and Scalmalloy-like inputs: the family's composition
        and the process setting at the ``quantile`` of objective 2 over feasible
        process settings for that composition. A published alloy comes with a
        tuned process, but not the best one: in this network any composition
        can reach the front by re-tuning the process (see the README), so the
        best-of-many setting would leave no room to improve on the baselines."""
        out = []
        for k, name in enumerate(("AlSi10Mg-like", "Scalmalloy-like")):
            x_comp = family_x(name, self.dtype)
            pool = self.constraints.sample(4096, seed=20_000 + 7 * k)
            pool[:, :10] = x_comp
            pool = pool[self.constraints.is_feasible(pool)]
            f2 = self.problem.evaluate(pool)[:, 7]
            target = torch.quantile(f2, quantile)
            out.append(pool[(f2 - target).abs().argmin()])
        return torch.stack(out)

    @property
    def target(self) -> Dict[str, float]:
        """Beat AlSi10Mg (objective 2 below its value) with less burden than
        Scalmalloy (objective 1 below its value), in minimization terms."""
        return {
            "objective 1 below": float(self.baseline_values[1, 0]),
            "objective 2 below": float(self.baseline_values[0, 1]),
        }

    # ----------------------------------------------------------- evaluation

    def _forward(self, X: Tensor, process_sd: Tensor, gen: torch.Generator) -> Tensor:
        """Actual node values with intrinsic variation passed downstream."""
        p = self.problem

        def vary(y: Tensor, cols: Sequence[int]) -> Tensor:
            sd = process_sd[list(cols)].to(y)
            if float(sd.abs().sum()) == 0.0:
                return y
            y = y + sd * torch.randn(y.shape, generator=gen, dtype=y.dtype)
            lo = torch.tensor([_OUTPUT_DOMAINS[c][0] for c in cols], dtype=y.dtype)
            hi = torch.tensor([_OUTPUT_DOMAINS[c][1] for c in cols], dtype=y.dtype)
            return torch.maximum(torch.minimum(y, hi), lo)

        y1 = vary(p._node1(X), [0])
        y2 = vary(p._node2(torch.cat([X[..., :10], y1], -1)), [1, 2])
        y3 = vary(p._node3(torch.cat([X[..., :20], y2], -1)), [3])
        y4 = vary(p._node4(torch.cat([X[..., :20], y3], -1)), [4, 5])
        y5 = p._node5(y4)
        return torch.cat([y1, y2, y3, y4, y5], dim=-1)

    def objective2_sd(self, f2: Tensor) -> Tensor:
        """Measurement SD of objective 2 at true value ``f2`` (minimization signs)."""
        a, r = self.objective2_abs_sd, self.noise.objective2_rel_sd
        return torch.sqrt(a**2 + (r * f2.abs()) ** 2)

    def _sign(self, Y: Tensor) -> Tensor:
        if not self.negate:
            return Y
        return torch.cat([Y[..., :6], -Y[..., 6:]], dim=-1)

    def run(self, X: Tensor, run_index: Optional[int] = None, check: bool = True) -> RunRecord:
        """Make, print and test the alloys in ``X`` (``n x 20``), one run each.

        ``run_index`` (the campaign's count of runs so far) applies the
        feedstock schedule. Returns a ``RunRecord``; ``Y`` has NaN for every
        output that was not measured.
        """
        X = X.to(self.dtype)
        if check:
            bad = [
                r
                for r in range(X.shape[0])
                if not bool(
                    self.constraints.is_feasible(X[r], run_index=None if run_index is None else run_index + r)
                )
            ]
            if bad:
                raise ValueError(f"Runs {bad} violate the campaign's constraints (or need feedstock not yet on hand).")
        g = self._gen
        n = X.shape[0]
        ns = self.noise
        rec_mean = torch.tensor(ns.recovery_mean, dtype=self.dtype)
        rec_sd = torch.tensor(ns.recovery_sd, dtype=self.dtype)
        recovery = rec_mean + rec_sd * torch.randn(n, 10, generator=g, dtype=self.dtype)
        X_real = X.clone()
        X_real[:, :10] = (X[:, :10] * recovery).clamp(0.0, 1.0)
        X_meas = X_real.clone()
        X_meas[:, :10] = (X_real[:, :10] * (1 + ns.composition_rel_sd * torch.randn(n, 10, generator=g, dtype=self.dtype))).clamp(0.0, 1.0)

        Y_act = self._forward(X_real, self.process_sd, g)
        Y = Y_act + self.measurement_sd * torch.randn(n, 8, generator=g, dtype=self.dtype)
        Y[:, 7] = Y_act[:, 7] + self.objective2_sd(Y_act[:, 7]) * torch.randn(n, generator=g, dtype=self.dtype)
        # what the lab knows: CALPHAD on the measured composition, and the
        # measured Sc as node 4a and as the burden (objective 1)
        Y[:, 0] = self.problem._node1(X_meas)[:, 0]
        Y[:, 4] = X_meas[:, 0]
        Y[:, 6] = X_meas[:, 0]

        status, cost = [], torch.zeros(n, dtype=self.dtype)
        groups = self.problem.node_groups
        for r in range(n):
            cost[r] += self.STAGE_COST["calphad"]
            state = "COMPLETED"
            for stage in STAGES:
                cost[r] += self.STAGE_COST[stage]
                cols = [c for gidx in STAGE_GROUPS[stage] for c in groups[gidx]]
                if float(torch.rand(1, generator=g)) < self.failures.p_failed[stage]:
                    state = f"FAILED@{stage}"
                    first_lost = cols[0]
                    Y[r, first_lost:] = math.nan
                    break
                if stage in self.abandon_threshold and float(Y_act[r, cols[0]]) > self.abandon_threshold[stage]:
                    state = f"ABANDONED@{stage}"
                    Y[r, cols[-1] + 1 :] = math.nan
                    break
            status.append(state)
        return RunRecord(
            X_target=X,
            X_realized=X_real,
            X_measured=X_meas,
            Y_actual=self._sign(Y_act),
            Y=self._sign(Y),
            status=status,
            cost=cost,
        )

    # ---------------------------------------------------------- literature

    def _make_discrepancy_field(self, n_features: int = 256):
        g = torch.Generator().manual_seed(30_000 + self.seed)
        W = torch.randn(20, n_features, generator=g, dtype=self.dtype) / self.literature.field_lengthscale
        b = 2 * math.pi * torch.rand(n_features, generator=g, dtype=self.dtype)
        w = torch.randn(n_features, 8, generator=g, dtype=self.dtype)
        return W, b, w

    def discrepancy(self, X: Tensor) -> Tensor:
        """Published minus lab value for each output, without scatter, ``n x 8``
        (minimization signs)."""
        lb, ub = self.problem.feasible_bounds
        Z = (X - lb) / (ub - lb)
        W, b, w = self._rff
        phi = math.sqrt(2.0 / W.shape[1]) * torch.cos(Z @ W + b)
        lit = self.literature
        field_ = phi @ w * torch.tensor(lit.field_sd, dtype=self.dtype) * self.spread
        offset = torch.tensor(lit.offset, dtype=self.dtype) * self.spread
        # objective 2 on the scale that matters: the room for improvement
        offset[7] = lit.offset[7] * self.improvement_room
        field_[..., 7] = field_[..., 7] / self.spread[7] * self.improvement_room
        return offset + field_

    def literature_data(self, n_rows: Optional[int] = None) -> Dict[str, object]:
        """Pseudo-data standing in for the published record.

        Rows cluster on ``FAMILIES`` (each baseline is reported at least
        three times), at process settings near each paper's own optimum.
        Values are the lab's function plus ``discrepancy`` plus between-lab
        scatter, and each node group is reported with ``report_prob``.

        Returns a dict with ``X`` (``n x 20``), ``Y`` (``n x 8``, NaN where not
        reported), ``family`` (list of names) and ``source`` ("literature").
        """
        lit = self.literature
        n = n_rows or lit.n_rows
        g = torch.Generator().manual_seed(40_000 + self.seed)
        names = list(FAMILIES)
        fam = names[:2] * 3 + [names[int(i)] for i in torch.randint(len(names), (n - 6,), generator=g)]
        rows, kept = [], []
        for k, name in enumerate(fam):
            x_comp = family_x(name, self.dtype)
            used = x_comp > 0
            jitter = 1 + 0.08 * torch.randn(10, generator=g, dtype=self.dtype)
            x_comp = torch.where(used, torch.minimum(torch.maximum(x_comp * jitter, self.constraints.floors), torch.ones_like(x_comp)), x_comp)
            pool = self.constraints.sample(2048, seed=50_000 + 13 * k + self.seed)
            pool[:, :10] = x_comp
            pool = pool[self.constraints.is_feasible(pool)][:16]
            if len(pool) == 0:
                continue
            f2 = self.problem.evaluate(pool)[:, 7]
            rows.append(pool[f2.argmin()])  # each paper reports its own best process
            kept.append(name)
        X = torch.stack(rows)
        fam = kept
        Y0 = self.problem.evaluate(X)
        Y = Y0 + self.discrepancy(X)
        sd = (lit.noise_mult * self.measurement_sd).expand(len(X), 8).clone()
        sd[:, 7] = lit.noise_mult * self.objective2_sd(Y0[:, 7])
        sd[:, 4] = sd[:, 6] = lit.noise_mult * self.noise.composition_rel_sd * Y0[:, 4]
        Y = Y + sd * torch.randn(Y.shape, generator=g, dtype=self.dtype)
        Y[:, 4] = Y[:, 4].clamp(0.0, 1.0)
        Y[:, 6] = Y[:, 4]
        groups = self.problem.node_groups
        for gi, group in enumerate(groups):
            if gi == 0:
                continue  # node 1 is computed, not reported
            report = torch.rand(len(X), generator=g) < lit.report_prob[gi]
            for c in group:
                Y[~report, c] = math.nan
        # baselines are always fully reported for strength and burden
        for r, name in enumerate(fam):
            if name in ("AlSi10Mg-like", "Scalmalloy-like"):
                truth = self.problem.evaluate(X[r : r + 1])[0] + self.discrepancy(X[r : r + 1])[0]
                Y[r, 6:] = truth[6:] + sd[r, 6:] * torch.randn(2, generator=g, dtype=self.dtype)
        return {"X": X, "Y": self._sign(Y), "family": fam, "source": "literature"}

    # ------------------------------------------------------- initial design

    def space_filling(self, existing: Tensor, n: int, pool_size: int = 8192, seed: int = 0, run_index: Optional[int] = None) -> Tensor:
        """Greedy maximin points from a feasible pool, around ``existing``.

        Distance is Euclidean in the unit cube of the feasible inputs, so each
        addition's full range and each process setting's full range count the
        same.
        """
        pool = self.constraints.sample(pool_size, seed=60_000 + seed + self.seed, run_index=run_index)
        lb, ub = self.problem.feasible_bounds
        Zp = (pool - lb) / (ub - lb)
        chosen: List[Tensor] = []
        ref = (existing - lb) / (ub - lb) if existing is not None and len(existing) else None
        for _ in range(n):
            if ref is None or len(ref) == 0:
                i = 0
            else:
                d = torch.cdist(Zp, ref).min(dim=1).values
                i = int(d.argmax())
            chosen.append(pool[i])
            ref = Zp[i : i + 1] if ref is None or len(ref) == 0 else torch.cat([ref, Zp[i : i + 1]])
        return torch.stack(chosen)

    def agent_picks(self, lit: Dict[str, object], n: int, run_index: Optional[int] = None) -> Tensor:
        """The best published alloys that meet the burden target, one per
        family, best first: what an agent reading the literature would pick.
        Families the lab can't make yet are skipped."""
        X, Y, fam = lit["X"], lit["Y"], lit["family"]
        f1 = Y[:, 6] * (-1 if self.negate else 1)
        f2 = Y[:, 7] * (-1 if self.negate else 1)
        ok = (~torch.isnan(f2)) & (f1 < self.target["objective 1 below"])
        ok &= self.constraints.is_feasible(X, run_index=run_index)
        order = [int(i) for i in torch.argsort(torch.where(ok, f2, torch.full_like(f2, math.inf)))]
        picks, seen = [], {"AlSi10Mg-like", "Scalmalloy-like"}
        for i in order:
            if not bool(ok[i]) or fam[i] in seen:
                continue
            picks.append(X[i])
            seen.add(fam[i])
            if len(picks) == n:
                break
        return torch.stack(picks) if picks else torch.zeros(0, 20, dtype=self.dtype)

    def initial_design(
        self,
        recipe: Dict[str, int],
        lit: Optional[Dict[str, object]] = None,
        seed: int = 0,
    ) -> Tuple[Tensor, List[str]]:
        """Seed experiments, in run order, and the role of each.

        ``recipe`` counts ``baseline`` (0 to 2: AlSi10Mg-like, then
        Scalmalloy-like), ``literature`` (agent picks from ``lit``),
        ``space_filling`` (maximin around the others, with the feedstock on
        hand at the start) and ``sobol`` (feasible random points that ignore
        the others). Runs are ordered baselines, agent picks, space-filling,
        Sobol, except that a run needing feedstock that hasn't arrived moves
        later; ``ValueError`` if no order works.
        """
        lit = lit if lit is not None else self.literature_data()
        planned: List[Tuple[Tensor, str]] = []
        nb = min(recipe.get("baseline", 0), 2)
        for k in range(nb):
            planned.append((self.baselines[k], "baseline"))
        na = recipe.get("literature", 0)
        if na:
            # skip families whose feedstock won't arrive before the last seed run
            last = nb + na + recipe.get("space_filling", 0) + recipe.get("sobol", 0) - 1
            picks = self.agent_picks(lit, na, run_index=last)
            planned += [(x, "literature") for x in picks]
        existing = torch.stack([x for x, _ in planned]) if planned else None
        ns = recipe.get("space_filling", 0)
        if ns:
            planned += [(x, "space_filling") for x in self.space_filling(existing, ns, seed=seed, run_index=0)]
        nr = recipe.get("sobol", 0)
        if nr:
            sob = self.constraints.sample(nr, seed=70_000 + seed + self.seed, run_index=0)
            planned += [(x, "sobol") for x in sob]
        order: List[Tuple[Tensor, str]] = []
        remaining = list(planned)
        for i in range(len(planned)):
            for j, (x, role) in enumerate(remaining):
                if bool(self.constraints.is_feasible(x, run_index=i)):
                    order.append(remaining.pop(j))
                    break
            else:
                raise ValueError(
                    f"No seed can run at position {i} with the feedstock on hand; "
                    "add space-filling or Sobol seeds, or shorten the delays."
                )
        if not order:
            return torch.zeros(0, 20, dtype=self.dtype), []
        return torch.stack([x for x, _ in order]), [r for _, r in order]

    # ------------------------------------------------------ training data

    def node_training_data(self, X: Tensor, Y: Tensor) -> Tuple[List[Tensor], List[Tensor]]:
        """Per-node ``(train_x, train_y)`` lists, like ``node_training_data``,
        keeping for each node only the rows where its outputs and its
        parents' outputs were measured. Node 1 is computed for every row."""
        lists_X, lists_Y = [], []
        p = self.problem
        for g, group in enumerate(p.node_groups):
            k = group[0]
            x_cols = X[..., p.active_input_indices[k]]
            parents = p.parent_nodes[k]
            if g == 0:
                y = self._sign(p.evaluate(X))[..., group]
                lists_X.append(x_cols)
                lists_Y.append(y)
                continue
            par = Y[..., parents]
            tx = torch.cat([x_cols, par], dim=-1)
            ty = Y[..., group]
            ok = ~(torch.isnan(tx).any(-1) | torch.isnan(ty).any(-1))
            lists_X.append(tx[ok])
            lists_Y.append(ty[ok])
        return lists_X, lists_Y

    # ------------------------------------------------------------- optima

    def burden_constraint(self, f1_max: Optional[float] = None) -> Tuple[Tensor, Tensor, float]:
        """Objective 1 at most ``f1_max`` (default: the Scalmalloy-like burden),
        as a linear constraint on x1 in ``optimize_acqf``'s format. With it the
        problem has one objective, objective 2, whose best value is
        ``single_objective_optimum(f1_max)``."""
        f1_max = self.target["objective 1 below"] if f1_max is None else float(f1_max)
        return (torch.tensor([0]), torch.tensor([-1.0], dtype=self.dtype), -f1_max)

    def single_objective_optimum(self, f1_max: float) -> float:
        """Best objective 2 with objective 1 at most ``f1_max`` (minimization),
        when the realistic constraints still let node 4's f2 reach 0: the front
        value at the largest allowed Sc content (see ``validate_synthetic``)."""
        floor = float(self.constraints.floors[0])
        if f1_max < floor:
            return 1.0  # Sc-free: f1 = 0, front value 1
        return 1.0 - math.sqrt(min(f1_max, 1.0))

    def max_hv(self, ref_point: Sequence[float] = (11.0, 11.0)) -> float:
        """Maximum hypervolume when f1 can only be 0 or at least the Sc floor."""
        floor = float(self.constraints.floors[0])
        full = self.problem.max_hv_for_ref_point(list(ref_point))  # minimization signs
        return full - (2.0 / 3.0) * floor**1.5
