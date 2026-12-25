"""Audit check: a random-search anchor for the Manu problem (issue 343's first two sessions).

PR 381 compares model-based arms with each other and never with random search. On Manu (noiseless,
8 initial evaluations, then 24 more full evaluations' worth of cost, 70 each) random search needs no
model: its regret is that of the best of the design and n more random points. The 20-input Manu
only adds inputs that do nothing, so the same anchor serves it.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.random_anchor_manu
Writes ``random_anchor_manu_output.md`` next to this file.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from botorch.utils.sampling import draw_sobol_samples  # noqa: E402

from benchmarks.partial_kgfn import mcmc_batch as mb  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "orc" / "results"
FLOOR = 1e-6


def geo(a) -> float:
    return float(np.exp(np.log(np.maximum(np.asarray(a, float), FLOOR)).mean()))


def main() -> None:
    prob = mb.problem()
    f_star = json.loads((RES / "step3" / "optimum.json").read_text())["f"]
    steps = (0, 8, 16, 24)
    rand = {n: [] for n in steps}
    for s in range(48):
        X0 = draw_sobol_samples(bounds=prob.bounds, n=8, q=1, seed=s).squeeze(-2)  # the runs' design
        Xr = draw_sobol_samples(bounds=prob.bounds, n=24, q=1, seed=10_000 + s).squeeze(-2)
        y0, yr = mb.true_final(prob, X0), mb.true_final(prob, Xr)
        for n in steps:
            rand[n].append(f_star - float(torch.cat([y0, yr[:n]]).max()))
    L = ["# Random search on the Manu problem (the first sessions of issue 343)", "",
         "Written by `audit/random_anchor_manu.py`. Geometric-mean regret of the best evaluated point (the",
         "problem is noiseless, so this is also what random search would recommend), regrets floored at 1e-6",
         "as published. Random search adds n scrambled Sobol points to the seed's 8-point design.", "",
         "| arm | seeds | at the design | 8 more | 16 more | 24 more (cost 2240) |", "|---|---|---|---|---|---|",
         "| random search | 48 | " + " | ".join(f"{geo(rand[n]):.2e}" for n in steps) + " |"]

    def eifn(root: Path, tag: str, seeds) -> list[list[dict]]:
        return [json.loads((root / f"eifn/q1/pending{tag}_seed{s}.json").read_text())["history"] for s in seeds]

    def row(name: str, H: list[list[dict]]) -> str:
        cells = []
        for n in steps:
            vals = [h[n]["regret_best_observed"] for h in H if len(h) > n]
            cells.append(f"{geo(vals):.2e}" if len(vals) == len(H) else "")
        return f"| {name} | {len(H)} | " + " | ".join(cells) + " |"

    for tag, name in (("", "EIFN, SAAS (a), default starts"), ("_local", "EIFN, SAAS (a), local starts"),
                      ("_point", "EIFN, median model (d)"), ("_map", "EIFN, MAP (pre-0.12 priors)")):
        L.append(row("Manu: " + name, eifn(RES / "step3", tag, range(48))))
    for tag, name in (("", "EIFN, SAAS (a)"), ("_point", "EIFN, median model (d)"), ("_map", "EIFN, MAP (pre-0.12 priors)")):
        L.append(row("20-input Manu: " + name, eifn(RES / "step3_hd8", tag, range(24))))
    L += ["", "pKGFN's refined recommendation at cost 2240 (`pkgfn_rec`), for comparison:", ""]
    for root, label, n in ((RES / "step3", "Manu", 48), (RES / "step3_hd8", "20-input Manu", 24)):
        for tag, name in (("", "SAAS (a)"), ("_point", "median model (d)"), ("_map", "MAP (pre-0.12 priors)")):
            vals = []
            for s in range(n):
                f = root / f"pkgfn_rec/q1/pending{tag}_seed{s}.json"
                if f.exists():
                    vals += [c["regret"] for c in json.loads(f.read_text())["checkpoints"] if c["cost_target"] == 2240]
            if vals:
                L.append(f"- {label}, pKGFN {name}: {geo(vals):.2e} ({len(vals)} seeds)")
    (HERE / "random_anchor_manu_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
