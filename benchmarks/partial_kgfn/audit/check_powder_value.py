"""Audit check: how much can a new composition or powder be worth on the synthetic LPBF network?

RESULTS.md explains "99% of screened compositions stop at CALPHAD" by the one-step knowledge
gradient's myopia. A simpler reading is testable from the problem alone: if the best objective
reachable with a powder already in the 16-point design (composition and atomization fixed, the
eight process inputs free) is already within the regret the runs reach, then there is nothing
for a new composition to buy and "never atomize" is the right policy for any rule.

For every seed's design this script fixes each design powder (inputs 0-4) and maximizes the
noiseless objective over the process inputs (5-12), in the constrained form (SLSQP, several
starts). It also does the same for random powders, to give the whole range a powder can move the
optimum.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.check_powder_value
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from scipy.optimize import minimize

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, demo  # noqa: E402

HERE = Path(__file__).resolve().parent
STORED = json.loads((HERE.parent / "orc" / "results_followup" / "c_lpbf" / "optimum.json").read_text())
PROB = LPBFNetwork(window=True)


def _full(powder: np.ndarray, proc: np.ndarray) -> torch.Tensor:
    return torch.tensor(np.concatenate([powder, proc])).unsqueeze(0)


def best_for_powder(powder: np.ndarray, starts: list[np.ndarray]) -> float:
    """Maximum of the noiseless objective over the process inputs, for fixed inputs 0-4."""
    pw = torch.tensor(powder)

    def split(z):
        xt = torch.cat([pw, z]).unsqueeze(0)
        Y = PROB.evaluate_true(xt)
        mp = torch.stack([Y[..., 4], Y[..., 5]], dim=-1)
        g = torch.cat([demo.keyhole_constraint(mp), demo.balling_constraint(mp),
                       demo.lof_constraint(mp, xt[..., 8:9])], dim=-1)
        return Y[0, 9], g[0]

    def f(z):
        zt = torch.tensor(z).requires_grad_(True)
        ys, _ = split(zt)
        (gr,) = torch.autograd.grad(ys, zt)
        return -float(ys), -gr.numpy()

    def con(z):
        with torch.no_grad():
            return -split(torch.tensor(z))[1].numpy()

    def con_jac(z):
        zt = torch.tensor(z).requires_grad_(True)
        _, g = split(zt)
        return -np.stack([torch.autograd.grad(g[i], zt, retain_graph=True)[0].numpy() for i in range(3)])

    best = -np.inf
    for z0 in starts:
        r = minimize(f, z0, jac=True, bounds=[(0.0, 1.0)] * 8, method="SLSQP",
                     constraints=[{"type": "ineq", "fun": con, "jac": con_jac}],
                     options={"maxiter": 200, "ftol": 1e-12})
        z = np.clip(r.x, 0.0, 1.0)
        with torch.no_grad():
            v = float(PROB.objective_true(_full(powder, z))[0])  # penalized: counts any leftover violation
        best = max(best, v)
    return best


def main() -> None:
    f_star = STORED["f"]
    x_star = np.array(STORED["x"])
    rng = np.random.default_rng(0)
    starts = [x_star[5:]] + [np.clip(x_star[5:] + 0.1 * rng.standard_normal(8), 0, 1) for _ in range(3)] \
        + [rng.random(8) for _ in range(4)]
    rows = []
    for seed in range(48):
        X = draw_sobol_samples(bounds=PROB.bounds, n=16, q=1, seed=seed).squeeze(-2).numpy()
        reg = [f_star - best_for_powder(X[i, :5], starts) for i in range(16)]
        rows.append({"seed": seed, "regret_by_design_powder": reg})
        print(f"seed {seed}: best design powder leaves regret {min(reg) * 1e3:.3f}e-3, median powder "
              f"{np.median(reg) * 1e3:.3f}e-3, worst {max(reg) * 1e3:.3f}e-3", flush=True)
    best = np.array([min(r["regret_by_design_powder"]) for r in rows])
    allp = np.array([v for r in rows for v in r["regret_by_design_powder"]])
    rnd = np.array([f_star - best_for_powder(rng.random(5), starts) for _ in range(300)])
    summary = {
        "f_star": f_star,
        "best_design_powder_regret": {"median": float(np.median(best)), "mean": float(best.mean()),
                                      "geomean": float(np.exp(np.log(np.clip(best, 1e-9, None)).mean())),
                                      "min": float(best.min()), "max": float(best.max())},
        "any_design_powder_regret": {"median": float(np.median(allp)), "p10": float(np.quantile(allp, 0.1)),
                                     "p90": float(np.quantile(allp, 0.9)), "max": float(allp.max())},
        "random_powder_regret": {"median": float(np.median(rnd)), "p10": float(np.quantile(rnd, 0.1)),
                                 "p90": float(np.quantile(rnd, 0.9)), "min": float(rnd.min()), "max": float(rnd.max())},
    }
    print(json.dumps(summary, indent=1))
    (HERE / "check_powder_value.json").write_text(json.dumps({"summary": summary, "seeds": rows}, indent=1))


if __name__ == "__main__":
    main()
