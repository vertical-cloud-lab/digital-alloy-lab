#!/usr/bin/env python3
r"""
Per-node training data for an EIFN campaign on ``FiveNodeMOFunctionNetwork``
(issue #265).

EIFN fits one model per node, so its training data are two lists with one entry
per node: ``train_X[k]`` is node k's input, its x columns followed by its
parents' outputs, and ``train_Y[k]`` is node k's output, with 2 columns for the
2-output nodes 2, 4 and 5. This is the layout of the ``MultiTest`` branches of
the campaign script quoted in issue #265. ``node_training_data`` builds the two
lists from ``problem.evaluate(X)``:

    X = draw_sobol_samples(bounds=problem.feasible_bounds, n=n_init_evals, q=1).squeeze(-2)
    network_output_at_X = problem.evaluate(X)
    train_X, train_Y = node_training_data(X, network_output_at_X)

Draw the initial design in ``problem.feasible_bounds``, not ``problem.bounds``:
x1..x10 must lie in [0, 1], and ``evaluate`` raises on inputs outside that box.

``python -m benchmarks.eifn_synthetic.training_data`` builds the lists for 42
Sobol inputs and prints their shapes. It then fits a GP to each node and prints
each output's held-out R^2 for three noise levels: none, the campaign script's
N(0, 1), and 10% of each output's spread.
"""

from __future__ import annotations

from typing import List, Tuple

import torch
from torch import Tensor


def node_training_data(
    X: Tensor, network_output_at_X: Tensor
) -> Tuple[List[Tensor], List[Tensor]]:
    """One ``(train_x, train_y)`` pair per node of ``FiveNodeMOFunctionNetwork``.

    Args:
        X: Network inputs x1..x20, ``batch_shape x 20``.
        network_output_at_X: ``problem.evaluate(X)``, ``batch_shape x 8``, with
            noise added if the campaign is noisy. Its columns are node 1 (0),
            node 2 (1, 2), node 3 (3), node 4 (4, 5) and node 5 (6, 7, the
            objectives, negated if the problem has ``negate=True``).

    Returns:
        ``(train_X, train_Y)``, each a list of 5 tensors, one per node. Node k's
        ``train_X`` has its x columns, then its parents' outputs, which is the
        order ``problem.evaluate(x, idx=problem.node_groups[k])`` takes. Its
        last dimension is 20, 11, 22, 21 and 2 for nodes 1 to 5. ``train_Y`` has
        each node's outputs, with last dimension 1, 2, 1, 2 and 2.
    """
    if X.shape[-1] != 20 or network_output_at_X.shape[-1] != 8:
        raise ValueError(
            "Expected X with 20 columns and problem.evaluate(X) with 8, got "
            f"{X.shape[-1]} and {network_output_at_X.shape[-1]}."
        )
    Y = network_output_at_X
    train_X = [
        X[..., :20],  # node 1: x1..x20
        torch.cat((X[..., :10], Y[..., [0]]), dim=-1),  # node 2: x1..x10, node 1
        torch.cat((X[..., :20], Y[..., [1, 2]]), dim=-1),  # node 3: x1..x20, node 2 (2 outputs)
        torch.cat((X[..., :20], Y[..., [3]]), dim=-1),  # node 4: x1..x20, node 3
        Y[..., [4, 5]],  # node 5: node 4 (2 outputs)
    ]
    train_Y = [Y[..., [0]], Y[..., [1, 2]], Y[..., [3]], Y[..., [4, 5]], Y[..., [6, 7]]]
    return train_X, train_Y


def _heldout_r2(problem, n_train: int, noise_std: Tensor, seed: int) -> Tensor:
    """Held-out R^2 of each output, from a ``SingleTaskGP`` fitted to each node.

    The training outputs get ``N(0, noise_std^2)`` noise, which also reaches the
    children's inputs, as in the campaign script. The test data are noise-free.
    """
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from botorch.utils.sampling import draw_sobol_samples
    from gpytorch.mlls import ExactMarginalLogLikelihood

    X = draw_sobol_samples(problem.feasible_bounds, n=n_train, q=1, seed=seed).squeeze(-2)
    Y = problem.evaluate(X)
    gen = torch.Generator().manual_seed(seed)
    Y = Y + noise_std * torch.randn(Y.shape, generator=gen, dtype=Y.dtype)
    train_X, train_Y = node_training_data(X, Y)

    X_test = draw_sobol_samples(problem.feasible_bounds, n=2000, q=1, seed=10_000 + seed).squeeze(-2)
    test_X, test_Y = node_training_data(X_test, problem.evaluate(X_test))

    r2 = []
    for tx, ty, sx, sy in zip(train_X, train_Y, test_X, test_Y):
        gp = SingleTaskGP(
            tx,
            ty,
            input_transform=Normalize(d=tx.shape[-1]),
            outcome_transform=Standardize(m=ty.shape[-1]),
        )
        fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
        with torch.no_grad():
            mean = gp.posterior(sx).mean
        r2.append(1 - ((mean - sy) ** 2).sum(0) / ((sy - sy.mean(0)) ** 2).sum(0))
    return torch.cat(r2)


def main(n_init_evals: int = 42, n_seeds: int = 5) -> None:
    import warnings

    from botorch.utils.sampling import draw_sobol_samples

    from benchmarks.eifn_synthetic.five_node_mo_network import FiveNodeMOFunctionNetwork

    warnings.filterwarnings("ignore")
    problem = FiveNodeMOFunctionNetwork(negate=True)

    X = draw_sobol_samples(problem.feasible_bounds, n=n_init_evals, q=1, seed=0).squeeze(-2)
    train_X, train_Y = node_training_data(X, problem.evaluate(X))
    print(f"{n_init_evals} Sobol inputs in feasible_bounds:")
    for k, (tx, ty) in enumerate(zip(train_X, train_Y)):
        print(f"  node {k + 1}: train_X {tuple(tx.shape)}, train_Y {tuple(ty.shape)}")

    # spread of each output over the feasible inputs
    X_big = draw_sobol_samples(problem.feasible_bounds, n=2**15, q=1, seed=1).squeeze(-2)
    spread = problem.evaluate(X_big).std(dim=0)
    levels = {
        "none": torch.zeros_like(spread),
        "N(0, 1)": torch.ones_like(spread),
        "0.1 x spread": 0.1 * spread,
    }
    r2 = {
        name: torch.stack(
            [_heldout_r2(problem, n_init_evals, std, seed) for seed in range(n_seeds)]
        ).mean(0)
        for name, std in levels.items()
    }

    names = ["node 1", "node 2a", "node 2b", "node 3", "node 4a (x1)", "node 4b", "obj 1", "obj 2"]
    print(
        f"\nHeld-out R^2 of a SingleTaskGP per node, {n_init_evals} training inputs, "
        f"mean of {n_seeds} seeds:"
    )
    print(f"{'output':>13} {'spread (std)':>13} " + " ".join(f"{n:>13}" for n in levels))
    for j, name in enumerate(names):
        row = " ".join(f"{float(r2[n][j]):13.2f}" for n in levels)
        print(f"{name:>13} {float(spread[j]):13.3f} {row}")


if __name__ == "__main__":
    main()
