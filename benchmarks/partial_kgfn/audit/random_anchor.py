"""Audit check: a random-search anchor that needs no model (issue 343, item C).

Issues 343 and 464 have no random-search arm. For the recommendation scores one needs model
fits (a separate run on PR 468 is doing that). For the score PR 381's item C headlines, the best
evaluated point by its noiseless value, it needs none: random search's score after n evaluations
is the best true objective among the 16-point design and n more random points.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.random_anchor
Writes ``random_anchor_output.md`` next to this file.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork  # noqa: E402

HERE = Path(__file__).resolve().parent
C = HERE.parent / "orc" / "results_followup" / "c_lpbf"
STEPS = (0, 4, 8, 12, 16, 20, 24)


def main() -> None:
    prob = LPBFNetwork(window=True)
    f_star = json.loads((C / "optimum.json").read_text())["f"]
    geo = lambda a: float(np.exp(np.log(np.maximum(np.asarray(a), 1e-6)).mean()))  # noqa: E731
    rand = {n: [] for n in STEPS}
    for s in range(48):
        X0 = draw_sobol_samples(bounds=prob.bounds, n=16, q=1, seed=s).squeeze(-2)  # the runs' design
        Xr = draw_sobol_samples(bounds=prob.bounds, n=24, q=1, seed=10_000 + s).squeeze(-2)
        with torch.no_grad():
            y0, yr = prob.objective_true(X0), prob.objective_true(Xr)
        for n in STEPS:
            rand[n].append(f_star - float(torch.cat([y0, yr[:n]]).max()))
    L = ["# Random search on item C's headline score (LPBF network, 48 seeds)", "",
         "Written by `audit/random_anchor.py`. Geometric-mean regret (x 1e-3) of the best evaluated point by its",
         "noiseless value, after the 16-point design and n more evaluations. Random search adds n scrambled",
         "Sobol points; it needs no model on this score.", "",
         "| arm | " + " | ".join(str(n) for n in STEPS) + " |", "|---|" + "---|" * len(STEPS),
         "| random search | " + " | ".join(f"{geo(rand[n]) * 1e3:.1f}" for n in STEPS) + " |"]
    for tag, name in (("", "EIFN, SAAS (a)"), ("_point", "EIFN, median model (d)"), ("_map", "EIFN, MAP (pre-0.12 priors)")):
        H = [json.loads((C / f"eifn/q1/pending{tag}_seed{s}.json").read_text())["history"] for s in range(48)]
        L.append(f"| {name} | " + " | ".join(f"{geo([h[n]['regret_best_observed'] for h in H]) * 1e3:.1f}" for n in STEPS) + " |")
    (HERE / "random_anchor_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
