"""Audit check: what is the final regret of each arm made of?

For the refined recommendation ``x_refined`` that every pKGFN and EIFN (sample_around_best) run
of issue 464 stores, at a budget of B full evaluations past the start, this splits the regret
f* - objective(x) two ways, both exact:

1. window violation + yield-strength shortfall:  regret = violation(x) + (f* - yield(x));
2. powder + process:  regret = [f* - V(p)] + [V(p) - objective(x)], where p is the recommended
   powder (inputs 0-4) and V(p) the best objective reachable with that powder when the eight
   process inputs are re-optimized (SLSQP, the solver of ``check_powder_value.py``).

It also reports whether the recommended powder is one that the run atomized.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.decompose_regret
Writes ``decompose_regret.json`` and ``decompose_regret_output.md`` next to this file.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn.audit.check_powder_value import PROB, STORED, best_for_powder  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import violation  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "orc" / "results_pkgfn"
FULL, N_INIT = 1051.0, 16
F_STAR = STORED["f"]
BUDGETS = (8, 16, 24)


def load(arm: str, seed: int) -> dict:
    if arm == "pkgfn_a":
        p = RES / f"resume/pk_lpbf/pkgfn/q1/pending_long4_seed{seed}.json.gz"
        if not p.exists():
            p = RES / f"pk_lpbf/pkgfn/q1/pending_long_seed{seed}.json.gz"
    elif arm == "pkgfn_d":
        p = RES / f"pk_lpbf/pkgfn/q1/pending_point_long_seed{seed}.json.gz"
    else:
        p = RES / f"pk_lpbf/eifn/q1/pending_sab_s025_seed{seed}.json"
    return json.load(gzip.open(p) if p.suffix == ".gz" else open(p))


def at_budget(run: dict, b: int) -> dict:
    """Last history record whose cost is within the start plus b full evaluations."""
    cap = (N_INIT + b) * FULL + 1e-6
    return [h for h in run["history"] if h["cost"] <= cap][-1]


def powders_made(arm: str, run: dict, seed: int, h: dict) -> np.ndarray:
    """Inputs 0-4 of every powder the run had atomized when it wrote history record ``h``."""
    if arm.startswith("pkgfn"):
        return np.array([r["inputs"][:5] for r in run["records"] if r["group"] == "powder" and r["batch"] <= h["batch"]])
    X0 = draw_sobol_samples(bounds=PROB.bounds, n=N_INIT, q=1, seed=seed).squeeze(-2).numpy()
    X = [x for g in run["history"] if "X" in g and g["batch"] <= h["batch"] for x in g["X"]]
    return np.concatenate([X0, np.array(X).reshape(-1, 13)])[:, :5]


def main() -> None:
    rng = np.random.default_rng(0)
    x_star = np.array(STORED["x"])
    starts = [x_star[5:]] + [np.clip(x_star[5:] + 0.1 * rng.standard_normal(8), 0, 1) for _ in range(3)] \
        + [rng.random(8) for _ in range(4)]
    rows = []
    for arm in ("pkgfn_a", "pkgfn_d", "eifn_sab"):
        for seed in range(48):
            run = load(arm, seed)
            for b in BUDGETS:
                h = at_budget(run, b)
                x = np.array(h["x_refined"])
                xt = torch.tensor(x).unsqueeze(0)
                with torch.no_grad():
                    Y = PROB.evaluate_true(xt)
                    viol = float(violation(Y[:, 4], Y[:, 5], xt[:, 8]))
                    ys = float(Y[0, 9])
                    obj = float(PROB.objective_true(xt)[0])
                v_p = max(best_for_powder(x[:5], starts + [x[5:]]), obj)
                made = powders_made(arm, run, seed, h)
                rows.append({"arm": arm, "seed": seed, "budget": b, "regret": F_STAR - obj,
                             "recorded_regret_refined": h["regret_refined"], "violation": viol,
                             "yield_shortfall": F_STAR - ys, "regret_powder": F_STAR - v_p,
                             "regret_process": v_p - obj,
                             "dist_to_nearest_made_powder": float(np.abs(made - x[:5]).max(axis=1).min()),
                             "n_powders_made": int(len(made))})
        print(arm, "done", flush=True)
    (HERE / "decompose_regret.json").write_text(json.dumps(rows, indent=0))

    def col(arm, b, k):
        return np.array([r[k] for r in rows if r["arm"] == arm and r["budget"] == b])

    names = {"pkgfn_a": "pKGFN (a), 48 h cap", "pkgfn_d": "pKGFN (d)", "eifn_sab": "EIFN, sample_around_best"}
    L = ["# What the final regret is made of (refined recommendation, 48 seeds)", "",
         "Written by `audit/decompose_regret.py`. Arithmetic means, in units of 1e-3 of the objective, so that",
         "the parts add up to the mean regret. `powder` is the regret that would remain if the process",
         "inputs were re-optimized for the recommended powder; `process` is the rest.", "",
         "| arm | budget | mean regret | = violation | + yield shortfall | = powder | + process | "
         "share of seeds that violate the window | recommended powder is one the run made | "
         "median distance to the nearest powder made (largest of the 5 inputs) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for arm in names:
        for b in BUDGETS:
            reg, vi, ysf = col(arm, b, "regret"), col(arm, b, "violation"), col(arm, b, "yield_shortfall")
            rp, rq, dist = col(arm, b, "regret_powder"), col(arm, b, "regret_process"), col(arm, b, "dist_to_nearest_made_powder")
            assert np.abs(reg - col(arm, b, "recorded_regret_refined")).max() < 1e-9
            L.append(f"| {names[arm]} | {b} | {reg.mean() * 1e3:.2f} | {vi.mean() * 1e3:.2f} | {ysf.mean() * 1e3:.2f} | "
                     f"{rp.mean() * 1e3:.2f} | {rq.mean() * 1e3:.2f} | {int((vi > 0).sum())} of 48 | "
                     f"{int((dist < 1e-9).sum())} of 48 | {np.median(dist):.3f} |")
    L += ["", "Paired differences at 24 (pKGFN (a) minus EIFN), mean over seeds, 1e-3 units, with a 95% bootstrap interval:", ""]
    brng = np.random.default_rng(1)
    for k in ("regret", "violation", "yield_shortfall", "regret_powder", "regret_process"):
        d = (col("pkgfn_a", 24, k) - col("eifn_sab", 24, k)) * 1e3
        bs = np.array([d[brng.integers(0, 48, 48)].mean() for _ in range(20000)])
        L.append(f"- {k}: {d.mean():+.2f} [{np.percentile(bs, 2.5):+.2f}, {np.percentile(bs, 97.5):+.2f}]")
    (HERE / "decompose_regret_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
