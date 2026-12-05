#!/usr/bin/env python3
r"""
``FiveNodeMOFunctionNetwork`` with a ruggedness knob (issue #265, Dec 4
follow-up on #275).

The 5-node network's nodes 3 to 5 (Rastrigin, ZDT4, ZDT4) have cosine terms
that oscillate 10 to 20 times across each input's range: Rastrigin's term is
``x^2 + 10 (1 - cos(2 pi x))`` and ZDT4's is ``x^2 + 10 (1 - cos(4 pi x))``.
Through the chain, moving every input by 1 % of its range changes objective 2
by about 7 (median over feasible designs), as much as its interquartile range
(7 to 20), so neighbouring designs are nearly unrelated. With the few percent
of composition and process scatter a real melt has, replicates of one design
disagree by 1.2 to 1.5 times the whole room for improvement
(``validate_synthetic.py``). Real process-property maps are far smoother.

``TunableFiveNodeNetwork(ruggedness=a)`` multiplies the cosines' frequencies
by ``a``: ``x^2 + 10 (1 - cos(2 pi a x))`` and ``x^2 + 10 (1 - cos(4 pi a x))``.

* ``a = 1`` is ``FiveNodeMOFunctionNetwork`` exactly (the tests check it).
* ``a = 0.1`` is what ``RealisticCampaign`` uses: the same 1 % move changes
  objective 2 by about 0.3, and replicates disagree by 0.06 to 0.11 of the
  room for improvement. It keeps a few broad local optima.
* ``a = 0`` leaves only the quadratic bowls.
* Everything else is unchanged: the chain, the inputs, the BoTorch constraints,
  the per-node layout, ``evaluate(X, idx)``, the reference point. The min-max
  maps between nodes are recomputed for ``a``, so every output still lies in
  the next node's domain.
* The Pareto front is still ``f2 = 1 - sqrt(f1)``, ``f1`` in ``[0, 1]``: node 5's
  ``g = 1 + u2^2 + 10 (1 - cos(4 pi a u2))`` is at least 1 and equals 1 at
  ``u2 = 0``, and ``gen_pareto_set`` still finds inputs with ``u2 = 0`` by
  bisection (it raises if it can't).
"""

from __future__ import annotations

import math
from typing import Tuple

import torch
from torch import Tensor

from benchmarks.eifn_synthetic.five_node_mo_network import FiveNodeMOFunctionNetwork, _minmax


def _term_max(freq: float, lo: float, hi: float, n: int = 200_001) -> Tuple[float, float]:
    """Max and argmax of ``x^2 + 10 (1 - cos(2 pi freq x))`` on ``[lo, hi]``
    (dense grid, then golden-section refinement around the best grid point)."""
    x = torch.linspace(lo, hi, n, dtype=torch.double)
    f = x**2 + 10 * (1 - torch.cos(2 * math.pi * freq * x))
    i = int(f.argmax())
    a, b = float(x[max(i - 1, 0)]), float(x[min(i + 1, n - 1)])

    def h(t: float) -> float:
        return -(t**2 + 10 * (1 - math.cos(2 * math.pi * freq * t)))

    gr = (math.sqrt(5) - 1) / 2
    c, d = b - gr * (b - a), a + gr * (b - a)
    for _ in range(80):
        if h(c) < h(d):
            b = d
        else:
            a = c
        c, d = b - gr * (b - a), a + gr * (b - a)
    t = (a + b) / 2
    best = max((float(f[i]), float(x[i])), (-h(t), t))
    return best


class TunableFiveNodeNetwork(FiveNodeMOFunctionNetwork):
    """The 5-node network with its cosine frequencies scaled by ``ruggedness``."""

    def __init__(self, ruggedness: float = 1.0, **kwargs) -> None:
        super().__init__(**kwargs)
        if ruggedness < 0:
            raise ValueError("ruggedness must be >= 0")
        self.ruggedness = a = float(ruggedness)
        self._ras_freq = a  # Rastrigin: cos(2 pi a x)
        self._zdt_freq = 2 * a  # ZDT4: cos(4 pi a x)
        ras01, _ = _term_max(self._ras_freq, 0.0, 1.0)
        ras55, _ = _term_max(self._ras_freq, -5.0, 5.0)
        ras512, _ = _term_max(self._ras_freq, -5.12, 5.12)
        z01, z01_arg = _term_max(self._zdt_freq, 0.0, 1.0)
        z55, z55_arg = _term_max(self._zdt_freq, -5.0, 5.0)
        # node 3: Rastrigin over x1..x10 in [0, 1], x11..x20 in [-5, 5], node 2 in [-5.12, 5.12]
        self._node3_hi = 10 * ras01 + 10 * ras55 + 2 * ras512
        # node 4: ZDT4's g over x2..x10 in [0, 1] and x11..x20, node 3 in [-5, 5]
        self._node4_f2_hi = 1.0 + 9 * z01 + 11 * z55
        self._zdt_argmax_01, self._zdt_argmax_55 = abs(z01_arg), abs(z55_arg)
        self.output_scaling["node 3 -> ZDT4 distance input"] = ((0.0, self._node3_hi), (-5.0, 5.0))
        self.output_scaling["node 4 f2 -> ZDT4 distance input"] = ((0.0, self._node4_f2_hi), (-5.0, 5.0))
        if a != 1.0:
            self.node_names = [
                "Styblinski-Tang (20-D)",
                "DTLZ2 (11-D, 2 objectives)",
                f"Rastrigin (22-D), frequency x {a:g}",
                f"ZDT4 (21-D, 2 objectives), frequency x {a:g}",
                f"ZDT4 (2-D, 2 objectives), frequency x {a:g}",
            ]

    # ------------------------------------------------------------- the terms

    def _rastrigin(self, Z: Tensor) -> Tensor:
        return (Z.pow(2) + 10 * (1 - torch.cos(2 * math.pi * self._ras_freq * Z))).sum(dim=-1)

    def _zdt4(self, Z: Tensor) -> Tensor:
        f0 = Z[..., 0]
        D = Z[..., 1:]
        g = 1 + (D.pow(2) + 10 * (1 - torch.cos(2 * math.pi * self._zdt_freq * D))).sum(dim=-1)
        f1 = g * (1 - (f0 / g).sqrt())
        return torch.stack([f0, f1], dim=-1)

    # ------------------------------------------------------------- the nodes

    def _node3(self, Z: Tensor) -> Tensor:
        y = self._rastrigin(Z)
        return _minmax(y, 0.0, self._node3_hi, -5.0, 5.0).unsqueeze(-1)

    def _node4(self, Z: Tensor) -> Tensor:
        y = self._zdt4(Z)
        f1 = _minmax(y[..., 0], 0.0, 1.0, 0.0, 1.0)
        f2 = _minmax(y[..., 1], 0.0, self._node4_f2_hi, -5.0, 5.0)
        return torch.stack([f1, f2], dim=-1)

    def _node5(self, Z: Tensor) -> Tensor:
        return self._zdt4(Z)

    # --------------------------------------------------------- Pareto set

    def gen_pareto_set(self, n: int, n_bisect: int = 100) -> Tensor:
        """``n`` feasible inputs on the Pareto front (see the base class); the
        search direction uses this ruggedness's maximisers of ZDT4's term."""
        dtype, device = self.bounds.dtype, self.bounds.device
        t = torch.linspace(0, 1, n, dtype=dtype, device=device)
        start = torch.zeros(n, self.dim, dtype=dtype, device=device)
        start[:, 0] = t
        direction = torch.zeros(self.dim, dtype=dtype, device=device)
        direction[1:10] = self._zdt_argmax_01
        direction[10:20] = self._zdt_argmax_55

        def u2(s: Tensor) -> Tensor:
            return self._evaluate_network(start + s.unsqueeze(-1) * direction)[..., 5]

        lo = torch.zeros(n, dtype=dtype, device=device)
        hi = torch.ones(n, dtype=dtype, device=device)
        if not ((u2(lo) < 0).all() and (u2(hi) > 0).all()):
            raise RuntimeError("No sign change to bisect on at this ruggedness.")
        for _ in range(n_bisect):
            mid = (lo + hi) / 2
            below = u2(mid) < 0
            lo = torch.where(below, mid, lo)
            hi = torch.where(below, hi, mid)
        return start + ((lo + hi) / 2).unsqueeze(-1) * direction
