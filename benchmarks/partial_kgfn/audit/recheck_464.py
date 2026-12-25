"""Audit, second session: an independent recomputation of the numbers behind three findings of
the first session (its findings 5, 6 and the score comparison), from the raw per-seed files, with
none of the first session's code.

1. pKGFN (a) against EIFN at 24, by EIFN arm and score (the first session's "1.3x to 1.5x").
2. The same at every integer budget ("at every budget" holds on one of two scores).
3. Scores that need no model: the evaluated point with the best *measured* objective, and the
   best completely evaluated point on the noiseless network (the oracle score of PR 381's
   item C). For pKGFN the evaluated points are its complete lineages; a lineage's measured
   objective is its measured yield strength minus the window violation of its measured width
   and depth, as ``orc/lpbf.py`` computes it for EIFN's evaluations.

Run from the repo root:  python -m benchmarks.partial_kgfn.audit.recheck_464
Writes ``recheck_464_output.md`` next to this file.
"""

from __future__ import annotations

import numpy as np
import torch

torch.set_default_dtype(torch.double)
torch.set_num_threads(1)

from benchmarks.partial_kgfn.audit import s2_common as c  # noqa: E402
from benchmarks.partial_kgfn.lpbf_problem import LPBFNetwork, violation  # noqa: E402


def pk_measured(run: dict, prob, f_star: float, n_full: float) -> tuple[float, float, int]:
    """(regret of the complete lineage with the best measured objective, regret of the best
    complete lineage on the noiseless network, complete lineages) at a budget."""
    h = c.at_budget(run["history"], n_full)
    recs = run["records"]
    X, meas = [], []
    for r in recs:
        if r["group"] != "mech" or r["batch"] > h["batch"]:
            continue
        obs, q = dict(r["obs"]), r
        while q["parent"] >= 0:
            q = recs[q["parent"]]
            obs.update(q["obs"])
        x = torch.tensor(r["inputs"])
        meas.append(obs["9"] - float(violation(torch.tensor(obs["4"]), torch.tensor(obs["5"]), x[8])))
        X.append(x)
    X = torch.stack(X)
    with torch.no_grad():
        true = prob.objective_true(X)
    return f_star - float(true[int(np.argmax(meas))]), f_star - float(true.max()), len(meas)


def main() -> None:
    prob = LPBFNetwork(window=True)
    pk = {s: c.pkgfn_a(s) for s in c.SEEDS}
    sab = {s: c.eifn_sab(s) for s in c.SEEDS}
    cr = {s: c.eifn_c(s) for s in c.SEEDS}
    f_star = pk[0]["f_star"]
    L = ["# Issue 464's comparison recomputed a second time (written by `audit/recheck_464.py`)", "",
         "pKGFN (a), 48 h runs, minus EIFN, 48 seeds: paired log10 regret differences, mean [95% bootstrap",
         "interval], sign-flip p, seeds on which pKGFN is lower, ratio of geometric means.", "",
         "## 1. At 24, by EIFN arm and score", "", "| EIFN arm | score | d |", "|---|---|---|"]

    def at(run, b, key):
        return np.array([c.at_budget(run[s]["history"], b)[key] for s in c.SEEDS])

    for b in (16, 24):
        L.append(f"| budget {b} | | |")
        L.append(f"| `sample_around_best` | refined | {c.fmt(c.paired(c.lg(at(pk, b, 'regret_refined')) - c.lg(at(sab, b, 'regret_refined'))), True)} |")
        L.append(f"| `sample_around_best` | C's rule | {c.fmt(c.paired(c.lg(at(pk, b, 'regret_recommended')) - c.lg(at(sab, b, 'regret_recommended'))), True)} |")
        L.append(f"| C's runs (the baseline issue 464's request named) | C's rule | {c.fmt(c.paired(c.lg(at(pk, b, 'regret_recommended')) - c.lg(at(cr, b, 'regret_recommended'))), True)} |")
        pooled = 0.5 * (c.lg(at(sab, b, 'regret_recommended')) + c.lg(at(cr, b, 'regret_recommended')))
        L.append(f"| the two EIFN arms, mean of their log10 regrets | C's rule | {c.fmt(c.paired(c.lg(at(pk, b, 'regret_recommended')) - pooled), True)} |")

    L += ["", "## 2. At every integer budget: the sign of d and whether its interval excludes 0", "",
          "| budget | refined, against `sample_around_best` | C's rule, against `sample_around_best` | C's rule, against C's runs |",
          "|---|---|---|---|"]
    n_ref = n_rule = n_c = 0
    for b in range(1, 25):
        cells = []
        for key, other in (("regret_refined", sab), ("regret_recommended", sab), ("regret_recommended", cr)):
            s = c.paired(c.lg(at(pk, b, key)) - c.lg(at(other, b, key)), n_boot=4000, n_flip=20000)
            cells.append(f"{s['mean']:+.2f} [{s['lo']:+.2f}, {s['hi']:+.2f}]")
            if key == "regret_refined":
                n_ref += s["mean"] < 0
            elif other is sab:
                n_rule += s["mean"] < 0
            else:
                n_c += s["mean"] < 0
        L.append(f"| {b} | " + " | ".join(cells) + " |")
    L += ["", f"pKGFN's mean is lower at {n_ref} of 24 budgets on the refined score, at {n_rule} of 24 by C's rule against "
          f"the `sample_around_best` arm, and at {n_c} of 24 by C's rule against C's runs.", "",
          "## 3. Scores that need no model", "",
          "| budget | best measured point: pKGFN regret x 1e-3 (geometric mean) | EIFN `sample_around_best` | d | "
          "best completed point, noiseless: pKGFN | EIFN | d | pKGFN's complete lineages (median) |",
          "|---|---|---|---|---|---|---|---|"]
    for b in (2, 4, 8, 12, 16, 20, 24):
        pm, po, nc = zip(*[pk_measured(pk[s], prob, f_star, b) for s in c.SEEDS])
        em, eo = at(sab, b, "regret_best_noisy"), at(sab, b, "regret_best_observed")
        chk = at(pk, b, "regret_best_completed")
        assert np.allclose(np.array(po), chk, atol=1e-12), "best completed point differs from the run's own record"
        fl = lambda a: np.maximum(np.asarray(a, float), 1e-6)  # noqa: E731
        L.append(f"| {b} | {10 ** c.lg(fl(pm)).mean() * 1e3:.2f} | {10 ** c.lg(fl(em)).mean() * 1e3:.2f} | "
                 f"{c.fmt(c.paired(c.lg(fl(pm)) - c.lg(fl(em))), True)} | {10 ** c.lg(fl(po)).mean() * 1e3:.2f} | "
                 f"{10 ** c.lg(fl(eo)).mean() * 1e3:.2f} | {c.fmt(c.paired(c.lg(fl(po)) - c.lg(fl(eo))), True)} | {np.median(nc):.0f} |")
    L += ["", "The best completed point of each pKGFN run equals the run's own `regret_best_completed` at every budget",
          "and seed (asserted). Regrets under 1e-6 are set to 1e-6 before the log, as in the published tables.", ""]
    L += ["## 4. The two EIFN arms against each other", "",
          "The `sample_around_best` arm and C's runs are the same method, seeds, design and initial fits and differ only in",
          "the raw samples of the acquisition search (AUDIT.md, finding 9: with the default raw samples the search often",
          "stops short of the acquisition's maximum; with `sample_around_best` it is steadier). d = log10 regret",
          "(`sample_around_best`) - log10 regret (C's runs); negative would mean the steadier search ends lower.", "",
          "| evaluations | C's rule (the model's recommendation) | best evaluated point, noiseless |", "|---|---|---|"]
    for b in (4, 8, 12, 16, 20, 24):
        L.append(f"| {b} | " + " | ".join(c.fmt(c.paired(c.lg(at(sab, b, k)) - c.lg(at(cr, b, k))), True)
                                        for k in ("regret_recommended", "regret_best_observed")) + " |")
    half = {k: np.mean([c.lg(at(sab, b, k)) - c.lg(at(cr, b, k)) for b in range(13, 25)], axis=0)
            for k in ("regret_recommended", "regret_best_observed")}
    L += [f"| each seed's mean over 13 to 24 | {c.fmt(c.paired(half['regret_recommended']), True)} | "
          f"{c.fmt(c.paired(half['regret_best_observed']), True)} |", ""]
    out = "\n".join(L) + "\n"
    (c.HERE / "recheck_464_output.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
