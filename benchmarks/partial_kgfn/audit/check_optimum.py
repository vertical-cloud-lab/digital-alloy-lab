"""Audit check: is the optimum used for LPBF regret (f* = 0.7282023) the global maximum?

Independent of ``lpbf_problem.lpbf_optimum`` (a Sobol scan plus L-BFGS-B on the L1-penalized
objective, which has a kink exactly where the optimum lies). Here the problem is solved in its
constrained form, max yield strength subject to the three window constraints g_i(x) <= 0, with
SLSQP from many starts, and the penalized objective is then polished from the best points.
Also reports:

- whether PENALTY = 1 is an exact penalty (penalized maximum == constrained maximum);
- the true objective at the 1024-point recommendation grid (Sobol seed 4242) that "C's rule"
  picks from: the best regret that rule can reach without an evaluated point.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.check_optimum
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from scipy.optimize import minimize

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, demo, violation  # noqa: E402

HERE = Path(__file__).resolve().parent
STORED = json.loads((HERE.parent / "orc" / "results_followup" / "c_lpbf" / "optimum.json").read_text())


def constraints(prob, xt):
    Y = prob.evaluate_true(xt)
    mp = torch.stack([Y[..., 4], Y[..., 5]], dim=-1)
    g = torch.cat([demo.keyhole_constraint(mp), demo.balling_constraint(mp),
                   demo.lof_constraint(mp, xt[..., 8:9])], dim=-1)
    return Y, g


def main(n_starts: int = 600, seed: int = 1) -> None:
    prob = LPBFNetwork(window=True)
    f_star = STORED["f"]
    t0 = time.time()

    def ys_and_grad(x):
        xt = torch.tensor(x).unsqueeze(0).requires_grad_(True)
        v = prob.evaluate_true(xt)[0, 9]
        (g,) = torch.autograd.grad(v, xt)
        return -float(v), -g[0].numpy()

    def con(x):
        with torch.no_grad():
            _, g = constraints(prob, torch.tensor(x).unsqueeze(0))
        return -g[0].numpy()  # SLSQP: fun(x) >= 0

    def con_jac(x):
        xt = torch.tensor(x).unsqueeze(0).requires_grad_(True)
        _, g = constraints(prob, xt)
        rows = [torch.autograd.grad(g[0, i], xt, retain_graph=True)[0][0].numpy() for i in range(3)]
        return -np.stack(rows)

    def pen_and_grad(x):
        xt = torch.tensor(x).unsqueeze(0).requires_grad_(True)
        v = prob.objective_true(xt)[0]
        (g,) = torch.autograd.grad(v, xt)
        return -float(v), -g[0].numpy()

    # starts: random points, the best feasible Sobol points, and the stored optimum perturbed
    rng = np.random.default_rng(seed)
    X = draw_sobol_samples(bounds=prob.bounds, n=2 ** 16, q=1, seed=123).squeeze(-2)
    with torch.no_grad():
        y = prob.objective_true(X)
    starts = [X[i].numpy() for i in y.topk(n_starts // 2).indices]
    starts += [rng.random(13) for _ in range(n_starts // 2)]
    best = (-np.inf, None)
    n_ok = 0
    finals = []
    for x0 in starts:
        try:
            r = minimize(ys_and_grad, x0, jac=True, bounds=[(0.0, 1.0)] * 13, method="SLSQP",
                         constraints=[{"type": "ineq", "fun": con, "jac": con_jac}],
                         options={"maxiter": 300, "ftol": 1e-13})
        except Exception:
            continue
        x = np.clip(r.x, 0.0, 1.0)
        with torch.no_grad():
            xt = torch.tensor(x).unsqueeze(0)
            Y, g = constraints(prob, xt)
            viol = float(g.clamp_min(0).sum())
            ys = float(Y[0, 9])
        if viol < 1e-9:
            n_ok += 1
            finals.append(ys)
            if ys > best[0]:
                best = (ys, x)
    finals = np.array(finals)
    print(f"SLSQP: {n_ok} of {len(starts)} starts ended feasible, {time.time() - t0:.0f} s")
    print(f"constrained maximum of yield strength: {best[0]:.10f}  (stored f* {f_star:.10f}, "
          f"difference {best[0] - f_star:+.3e})")
    print(f"starts ending within 1e-6 of the best: {(finals > best[0] - 1e-6).sum()}; "
          f"within 1e-3: {(finals > best[0] - 1e-3).sum()}; distinct local maxima (rounded 1e-4): "
          f"{len(set(np.round(finals, 4)))}")
    print("x at the constrained maximum:", np.round(best[1], 4).tolist())

    # is the L1 penalty exact? polish the penalized objective from the constrained maximum and
    # from points pushed outside the window
    pen_best = -np.inf
    for x0 in [best[1]] + [np.clip(best[1] + 0.02 * rng.standard_normal(13), 0, 1) for _ in range(40)] \
            + starts[:100]:
        r = minimize(pen_and_grad, x0, jac=True, bounds=[(0.0, 1.0)] * 13, method="L-BFGS-B")
        with torch.no_grad():
            xt = torch.tensor(r.x).unsqueeze(0)
            v = float(prob.objective_true(xt)[0])
            Y, g = constraints(prob, xt)
        if v > pen_best:
            pen_best, pen_viol, pen_x = v, float(g.clamp_min(0).sum()), r.x
    print(f"penalized maximum (L-BFGS-B, PENALTY=1): {pen_best:.10f}, violation there {pen_viol:.2e}  "
          f"(difference from stored f* {pen_best - f_star:+.3e})")

    # Lagrange multiplier of the keyholing constraint at the optimum, by finite differences:
    # relax depth/width <= 0.8 + t and see how the constrained maximum moves
    def solve_relaxed(t):
        def con_t(x):
            c = con(x)
            c[0] += t
            return c
        r = minimize(ys_and_grad, best[1], jac=True, bounds=[(0.0, 1.0)] * 13, method="SLSQP",
                     constraints=[{"type": "ineq", "fun": con_t, "jac": con_jac}],
                     options={"maxiter": 300, "ftol": 1e-14})
        return -r.fun
    lam = (solve_relaxed(1e-3) - solve_relaxed(-1e-3)) / 2e-3
    print(f"multiplier of the keyholing constraint at the optimum: {lam:.4f} per unit of depth/width "
          f"(the L1 penalty is exact when PENALTY = 1 exceeds it)")

    # the recommendation grid of "C's rule"
    G = draw_sobol_samples(bounds=prob.bounds, n=1024, q=1, seed=4242).squeeze(-2)
    with torch.no_grad():
        yg = prob.objective_true(G)
        Yg = prob.evaluate_true(G)
        feas = violation(Yg[:, 4], Yg[:, 5], G[:, 8]) == 0
    reg = (f_star - yg).sort().values
    print(f"recommendation grid (1024 Sobol points, seed 4242): {int(feas.sum())} feasible; "
          f"smallest regrets x1e3: {[round(float(v) * 1e3, 2) for v in reg[:8]]}")
    print(f"grid points with regret below 5e-3: {int((reg < 5e-3).sum())}, below 1e-2: {int((reg < 1e-2).sum())}, "
          f"below 2.4e-2: {int((reg < 2.4e-2).sum())}")
    out = {"constrained_max": best[0], "stored_f_star": f_star, "x": best[1].tolist(),
           "penalized_max": pen_best, "penalized_violation": pen_viol, "keyhole_multiplier": lam,
           "grid_regrets_sorted_first20": [float(v) for v in reg[:20]], "grid_feasible": int(feas.sum())}
    (HERE / "check_optimum.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(n_starts=int(sys.argv[1]) if len(sys.argv) > 1 else 600)
