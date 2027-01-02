"""Audit check: where does each arm's recommendation sit relative to the true keyholing limit?

For every seed and arm of issue 464, takes the refined recommendation at a budget and evaluates
the file's keyholing constraint g = depth / width - 0.8 on the noiseless network (g > 0 is a
violation). If the regret is mostly about one boundary, the arms should differ in how tightly
their recommendations scatter around g = 0, and a recommendation rule that maximizes a plug-in
estimate should sit on the violating side on average (it picks the place where the modeled limit
is most optimistic).

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.boundary_margin
Writes ``boundary_margin_output.md`` next to this file.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, demo  # noqa: E402

HERE = Path(__file__).resolve().parent
PK = HERE.parent / "orc" / "results_pkgfn"
FULL, N_INIT = 1051.0, 16


def load(p: Path):
    with (gzip.open if p.suffix == ".gz" else open)(p, "rt") as f:
        return json.load(f)


def history(arm: str, s: int) -> list[dict]:
    if arm == "pKGFN (a)":
        p = PK / f"resume/pk_lpbf/pkgfn/q1/pending_long4_seed{s}.json.gz"
        return load(p if p.exists() else PK / f"pk_lpbf/pkgfn/q1/pending_long_seed{s}.json.gz")["history"]
    if arm == "pKGFN (d)":
        return load(PK / f"pk_lpbf/pkgfn/q1/pending_point_long_seed{s}.json.gz")["history"]
    return load(PK / f"pk_lpbf/eifn/q1/pending_sab_s025_seed{s}.json")["history"]


def main() -> None:
    prob = LPBFNetwork(window=True)

    def constraints(x) -> tuple[float, float, float, int]:
        X = torch.tensor(x).unsqueeze(0)
        with torch.no_grad():
            Y = prob.evaluate_true(X)
            mp = torch.stack([Y[:, 4], Y[:, 5]], dim=-1)
            return (float(demo.keyhole_constraint(mp)), float(demo.balling_constraint(mp)),
                    float(demo.lof_constraint(mp, X[:, 8:9])))

    L = ["# Where the recommendations sit relative to the true keyholing limit (48 seeds)", "",
         "Written by `audit/boundary_margin.py`. g is the file's keyholing constraint on the noiseless network at",
         "each run's refined recommendation; g > 0 violates the window, and the regret grows by 0.87 per unit of g",
         "above 0 and 0.13 per unit below. Energy observations: width and depth measurements the arm's models",
         "have at that budget (median over seeds).", "",
         "| arm | budget | mean g (standard error) | sd of g | mean of abs(g) | g > 0 | energy observations | balling or lack-of-fusion violated |",
         "|---|---|---|---|---|---|---|---|"]
    sds = {}
    for arm in ("pKGFN (a)", "pKGFN (d)", "EIFN, sample_around_best"):
        for b in (8, 16, 24):
            G, n_energy = [], []
            for s in range(48):
                h = history(arm, s)
                e = [x for x in h if x["cost"] <= (N_INIT + b) * FULL + 1e-6][-1]
                G.append(constraints(e["x_refined"]))
                n_energy.append(N_INIT + (e["n_eval"][2] if "n_eval" in e else e["batch"]))
            G = np.array(G)
            k = G[:, 0]
            sds[(arm, b)] = (k.std(ddof=1), np.median(n_energy))
            L.append(f"| {arm} | {b} | {k.mean():+.4f} ({k.std(ddof=1) / np.sqrt(k.size):.4f}) | {k.std(ddof=1):.4f} | "
                     f"{np.abs(k).mean():.4f} | {int((k > 0).sum())} of 48 | {np.median(n_energy):.0f} | "
                     f"{int(((G[:, 1] > 0) | (G[:, 2] > 0)).sum())} |")
    L.append("")
    for b in (8, 16, 24):
        (sp, n_p), (se, n_e) = sds[("pKGFN (a)", b)], sds[("EIFN, sample_around_best", b)]
        L.append(f"- Budget {b}: EIFN's scatter is {se / sp:.2f} times pKGFN (a)'s; the square root of the ratio of "
                 f"their energy observations is {np.sqrt(n_p / n_e):.2f}.")
    (HERE / "boundary_margin_output.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
