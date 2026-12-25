"""Audit, second session: an attempt to disprove finding 1 with a solver that shares nothing
with the first session's.

Finding 1 rests on "the regret left after fixing the powder and re-optimizing the process",
computed with SLSQP from many starts (``check_powder_value.py``) and, independently, with an
analytic reduction (Edison). Both assume a smooth constrained problem and could share a blind
spot: another basin, or another window constraint becoming active. Here the same quantity is
found by differential evolution on the penalized objective itself (no gradients, no constraint
handling, the eight process inputs as a box), for

* every design powder of seeds 0 and 1 (32 powders), against ``check_powder_value.json``;
* the powder of each arm's final recommendation for seeds 0-5, against the ``regret_powder``
  of ``decompose_regret.json``;
* 40 random powders, for the largest regret a powder can leave.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.powder_value_de
Writes ``powder_value_de_output.md`` next to this file.
"""

from __future__ import annotations

import json

import numpy as np
import torch
from botorch.utils.sampling import draw_sobol_samples
from scipy.optimize import differential_evolution

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from benchmarks.partial_kgfn.audit import s2_common as c  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork  # noqa: E402

PROB = LPBFNetwork(window=True)


def best_with_powder(powder: np.ndarray, seed: int = 0) -> float:
    """Maximum of the true objective over the eight process inputs with the five composition
    and atomization inputs fixed."""
    p = torch.tensor(powder)

    def neg(U):  # U: 8 x S (scipy's vectorized layout)
        X = torch.cat([p.expand(U.shape[1], 5), torch.tensor(U.T)], dim=1)
        with torch.no_grad():
            return -PROB.objective_true(X).numpy()

    r = differential_evolution(neg, [(0.0, 1.0)] * 8, seed=seed, popsize=30, maxiter=400, tol=1e-12, atol=1e-12,
                               mutation=(0.4, 1.0), recombination=0.8, polish=False, vectorized=True,
                               updating="deferred", init="sobol")
    return -float(r.fun)


def main() -> None:
    f_star_stored = json.loads((c.C_LPBF / "optimum.json").read_text())["f"]
    ref = json.loads((c.HERE / "check_powder_value.json").read_text())
    dec = json.loads((c.HERE / "decompose_regret.json").read_text())
    L = ["# The value of a powder, by differential evolution (written by `audit/powder_value_de.py`)", "",
         "Regret left after fixing the five composition and atomization inputs and re-optimizing the eight",
         "process inputs on the true function, against the stored optimum. Differential evolution on the",
         "penalized objective, no gradients; the first session used SLSQP.", ""]
    diffs = []
    L += ["## Design powders of seeds 0 and 1", "",
          "| seed | best design powder x 1e-3: here | first session | worst: here | first session | largest "
          "difference over the 16 powders |", "|---|---|---|---|---|---|"]
    for seed in (0, 1):
        X0 = draw_sobol_samples(bounds=PROB.bounds, n=c.N_INIT, q=1, seed=seed).squeeze(-2).numpy()
        mine = np.array([f_star_stored - best_with_powder(x[:5]) for x in X0])
        theirs = np.array(ref["seeds"][seed]["regret_by_design_powder"])
        diffs += list(mine - theirs)
        L.append(f"| {seed} | {mine.min() * 1e3:.3f} | {theirs.min() * 1e3:.3f} | {mine.max() * 1e3:.3f} | "
                 f"{theirs.max() * 1e3:.3f} | {np.abs(mine - theirs).max():.1e} |")
    L += ["", "## The powder of each arm's final recommendation, seeds 0-5", "",
          "| arm | seed | regret of the recommendation x 1e-3 | of which the powder: here | first session |", "|---|---|---|---|---|"]
    for arm, load in (("pkgfn_a", c.pkgfn_a), ("eifn_sab", c.eifn_sab)):
        for seed in range(6):
            h = c.at_budget(load(seed)["history"], 24)
            mine = f_star_stored - best_with_powder(np.array(h["x_refined"][:5]))
            theirs = next(r["regret_powder"] for r in dec if r["arm"] == arm and r["seed"] == seed and r["budget"] == 24)
            diffs.append(mine - theirs)
            L.append(f"| {arm} | {seed} | {h['regret_refined'] * 1e3:.2f} | {mine * 1e3:.3f} | {theirs * 1e3:.3f} |")
    rng = np.random.default_rng(7)
    rand = np.array([f_star_stored - best_with_powder(rng.random(5)) for _ in range(40)])
    d = np.array(diffs)
    L += ["", "## 40 random powders", "",
          f"Regret left: median {np.median(rand) * 1e3:.2f}e-3, largest {rand.max() * 1e3:.2f}e-3, smallest "
          f"{rand.min() * 1e3:.3f}e-3 (first session, 300 random powders: median 0.74e-3, largest 1.59e-3).", "",
          f"Over the {d.size} powders compared one for one, this solver minus the first session's: mean {d.mean():+.1e}, "
          f"largest absolute difference {np.abs(d).max():.1e}. A negative difference means differential evolution "
          f"found a better process for that powder than SLSQP did.", ""]
    out = "\n".join(L) + "\n"
    (c.HERE / "powder_value_de_output.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
