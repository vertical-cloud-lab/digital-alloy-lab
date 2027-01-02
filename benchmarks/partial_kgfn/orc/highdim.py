"""A higher-dimensional Manu network, where SAAS's sparsity prior has work to do (issue 343).

SAASBO (Eriksson and Jankowiak 2021) is built for many inputs of which few matter. The
Manu network has two inputs per root node, all relevant, so the SAAS prior has little to
do there. ``ManuHD`` adds ``D`` irrelevant inputs to each root node: node 0 sees inputs
``[0, 1]`` plus ``D`` dummies and node 2 sees ``[2, 3]`` plus ``D`` others, so the network
has ``4 + 2 D`` inputs and the same optimum ``f*`` (the dummies change nothing). This is
the usual way SAASBO is benchmarked: a low-dimensional function embedded in more inputs.
"""

from __future__ import annotations

import torch

from benchmarks.partial_kgfn.batch import mcmc_batch as mb
from benchmarks.partial_kgfn.batch.manufacturing_problem import ManufacturingGPNetwork
from botorch.utils.sampling import draw_sobol_samples


class ManuHD(ManufacturingGPNetwork):
    def __init__(self, node_costs, dummies: int, seed: int = 0) -> None:
        super().__init__(node_costs=node_costs, seed=seed)
        D = dummies
        self.dummies = D
        self.dim = 4 + 2 * D
        self.bounds = torch.tensor([[-1.0] * self.dim, [1.0] * self.dim], dtype=torch.double)
        self.active_input_indices = [[0, 1] + list(range(4, 4 + D)), [],
                                     [2, 3] + list(range(4 + D, 4 + 2 * D)), []]
        self.node_dims = [2 + D, 1, 2 + D, 2]

    def evaluate(self, X, idx=None):
        if idx is None:
            return super().evaluate(X[..., :4], None)
        if idx in ([0], [2]):  # a root node's inputs are its two active inputs, then dummies
            return super().evaluate(X[..., :2], idx)
        return super().evaluate(X, idx)


def node_candidates(prob, data, n_c: int, seed: int) -> dict:
    """``mcmc_batch.node_candidates`` with root candidates over all of a root's inputs.

    For the plain Manu problem (``aii = [[0, 1], [], [2, 3], []]``) this draws exactly the
    same candidates as the original.
    """
    aii = prob.active_input_indices
    g = torch.Generator().manual_seed(seed)
    c = {0: draw_sobol_samples(bounds=prob.bounds[:, aii[0]], n=n_c, q=1, seed=seed).squeeze(-2),
         2: draw_sobol_samples(bounds=prob.bounds[:, aii[2]], n=n_c, q=1, seed=seed + 1).squeeze(-2)}
    y0, used1 = data.tY[0][:, 0], data.tX[1][:, 0]
    new1 = y0[~(y0.unsqueeze(-1) - used1).abs().lt(1e-12).any(-1)]
    c[1] = new1[torch.randperm(new1.shape[0], generator=g)[:n_c]].unsqueeze(-1)
    pairs = torch.cartesian_prod(data.tY[1][:, 0], data.tY[2][:, 0])
    used3 = data.tX[3]
    new3 = pairs[~(pairs.unsqueeze(1) - used3.unsqueeze(0)).abs().lt(1e-12).all(-1).any(-1)]
    c[3] = new3[torch.randperm(new3.shape[0], generator=g)[:n_c]]
    return c


def install_highdim(dummies: int) -> None:
    """Make ``mcmc_batch`` run on ``ManuHD`` (same node costs) instead of Manu."""
    mb.problem = lambda: ManuHD(node_costs=mb.NODE_COSTS, dummies=dummies, seed=0)
    mb.node_candidates = node_candidates
