"""Analysis of the third ORC session (issue 343): items A-E of the follow-up to PR 381.

Reads ``orc/results_followup/`` (``fetch_followup.sh``) and, for E, the first session's
local-start runs (``orc/results/step3/``), and writes ``orc/results_followup/tables.md``,
``orc/results_followup/summary.json`` and figures in ``orc/figures/``. Statistics are those of
``orc/analyze.py``: log10 regret floored at 1e-6, paired per-seed differences, 95% percentile
bootstrap intervals over seeds (``boot_ci``, 2,000 resamples), and the two-sided sign-flip
permutation p-value of ``mcmc_holm.py`` (10^6 sign vectors).

**A** is the comparison fixed in the issue comment before any result came in: EIFN at q = 8,
both arms with local starts, seeds 48-95, d = log10 regret (MC pending points) - log10 regret
(exact fantasy models) of the best observed point at cost 2240. One comparison, no adjustment.
Everything else is descriptive unless a table says otherwise.

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.followup_analyze
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn import mcmc_holm as H  # noqa: E402
from benchmarks.partial_kgfn.orc import analyze as A  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE / "results_followup"
OLD = HERE / "results" / "step3"
OLD2 = HERE / "results_fixed_fantasy" / "step3"
FIG = HERE / "figures"
BUDGET = 2240.0  # Manu: 8 + 24 evaluations of cost 70


def load(folder: Path, q: int, name: str, seeds=None) -> dict[int, dict]:
    out = {}
    for f in sorted((folder / "eifn" / f"q{q}").glob(f"{name}_seed*.json")):
        s = int(f.stem.rsplit("_seed", 1)[1])
        if seeds is None or s in seeds:
            out[s] = json.loads(f.read_text())
    return out


def final(r: dict, cost: float, key: str | None = None) -> float:
    return float(A.curve(r, "eifn", np.array([cost]), "cost", key=key)[0])


def paired(a: dict, b: dict, cost: float, key: str | None = None) -> dict:
    """Mean of log10 regret(a) - log10 regret(b) over the seeds both have, its 95% interval,
    the sign-flip p-value, and how many seeds favor each."""
    seeds = sorted(set(a) & set(b))
    d = np.array([final(a[s], cost, key) - final(b[s], cost, key) for s in seeds])
    if len(seeds) == 0:
        return {"n": 0}
    m, lo, hi = A.boot_ci(d, A.boot_idx(len(d)))
    return {"n": len(seeds), "mean": m, "lo": lo, "hi": hi, "p": H.sign_flip_p(d),
            "a_better": int((d < 0).sum()), "b_better": int((d > 0).sum()), "ties": int((d == 0).sum()),
            "median": float(np.median(d)), "d": d.tolist(), "seeds": seeds}


def geo(runs: dict, cost: float, key: str | None = None) -> tuple[float, float, float]:
    """Geometric-mean regret over seeds and its interval (10 ** mean log10)."""
    v = np.array([final(r, cost, key) for r in runs.values()])
    m, lo, hi = A.boot_ci(v, A.boot_idx(len(v)))
    return 10 ** m, 10 ** lo, 10 ** hi


def compute_time(runs: dict) -> float:
    """Median over seeds of the acquisition and refit time after the initial fit (s)."""
    return float(np.median([A.wall_total(r) for r in runs.values()]))


def fp(p: float) -> str:
    return "< 0.001" if p < 1e-3 else f"{p:.3f}"


def fmt(c: dict) -> str:
    if not c.get("n"):
        return "(no runs)"
    return f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}]"


def item_a(lines: list, summary: dict) -> None:
    f = RES / "a_q8"
    P, F = load(f, 8, "pending_local"), load(f, 8, "fantasy_local")
    c = paired(P, F, BUDGET)
    summary["A"] = {k: v for k, v in c.items()}
    lines += ["## A. The q = 8 lead on new seeds (the test fixed in advance)\n",
              "EIFN, q = 8, local starts in both arms, seeds 48-95 with fresh initial NUTS fits (M = 8). "
              "d = log10 regret (MC pending points) - log10 regret (exact fantasy models) of the best observed "
              "point at cost 2240; positive favors fantasy models.\n",
              "| seeds | mean d [95% interval] | p (sign flip) | median d | seeds where fantasy is better / pending is better (ties) |",
              "|---|---|---|---|---|",
              f"| {c['n']} | {fmt(c)} | {fp(c['p'])} | {c['median']:+.2f} | {c['b_better']} / {c['a_better']} ({c['ties']}) |\n"]
    gp, gf = geo(P, BUDGET), geo(F, BUDGET)
    lines += [f"Final regret (geometric mean over seeds, 95% interval): MC pending points {gp[0]:.2e} "
              f"[{gp[1]:.2e}, {gp[2]:.2e}], exact fantasy models {gf[0]:.2e} [{gf[1]:.2e}, {gf[2]:.2e}]. "
              f"Median compute after the initial fit: {compute_time(P):.0f} s and {compute_time(F):.0f} s.\n"]
    confirmed = c["lo"] > 0
    lines.append(f"**Verdict: {'confirmed' if confirmed else 'not confirmed'}.** "
                 + ("The interval excludes 0 on the positive side." if confirmed else
                    "The interval does not exclude 0 on the positive side.") + "\n")
    # descriptive: the same comparison on seeds 0-47 (second session) and pooled
    old_P = load(OLD, 8, "pending_local")
    old_F = load(OLD2, 8, "fantasy_local")
    c0 = paired(old_P, old_F, BUDGET)
    pooled_P = {**old_P, **P}
    pooled_F = {**old_F, **F}
    cp = paired(pooled_P, pooled_F, BUDGET)
    summary["A_old"], summary["A_pooled"] = c0, cp
    lines += ["Descriptive, not part of the test: seeds 0-47 of the second session gave "
              f"{fmt(c0)} (p = {fp(c0['p'])}); all 96 seeds together give {fmt(cp)} (p = {fp(cp['p'])}).\n"]


def item_b(lines: list, summary: dict) -> None:
    f = RES / "b_qlarge"
    lines += ["## B. Past q = 8: q = 12 and 24\n",
              "EIFN, local starts in both arms, seeds 0-47 (the first session's initial fits), the same budget "
              "(24 evaluations after 8: two batches at q = 12, one at q = 24). d = log10 regret (MC pending "
              "points) - log10 regret (exact fantasy models) at cost 2240; positive favors fantasy models. "
              "q = 2, 4 and 8 are the second session's runs (seeds 0-47), for comparison.\n",
              "| q | mean d [95% interval] | p (sign flip) | fantasy better / pending better (ties) | final regret, pending / fantasy (geometric mean) | compute, pending / fantasy (median s) |",
              "|---|---|---|---|---|---|"]
    summary["B"] = {}
    for q in (2, 4, 8, 12, 24):
        if q <= 8:
            P, F = load(OLD, q, "pending_local"), load(OLD2, q, "fantasy_local")
        else:
            P, F = load(f, q, "pending_local"), load(f, q, "fantasy_local")
        c = paired(P, F, BUDGET)
        if not c.get("n"):
            continue
        gp, gf = geo(P, BUDGET), geo(F, BUDGET)
        tp, tf = compute_time(P), compute_time(F)
        summary["B"][q] = {**c, "geo_pending": gp, "geo_fantasy": gf, "time_pending": tp, "time_fantasy": tf}
        lines.append(f"| {q}{'' if q > 8 else ' (second session)'} | {fmt(c)} | {fp(c['p'])} | {c['b_better']} / {c['a_better']} ({c['ties']}) | "
                     f"{gp[0]:.2e} / {gf[0]:.2e} | {tp:.0f} / {tf:.0f} ({tp / tf:.2f}) |")
    lines.append("")
    b12, b24 = summary["B"].get(12, {}), summary["B"].get(24, {})
    both = bool(b12) and bool(b24) and b12["lo"] > 0 and b24["lo"] > 0
    lines.append(f"**Against the criterion** (a lead whose interval excludes 0 at both q = 12 and 24): "
                 f"{'met' if both else 'not met'}.\n")


def item_e(lines: list, summary: dict) -> None:
    f = RES / "e_sab"
    lines += ["## E. `sample_around_best` (sigma 0.025) against local starts, 48 seeds\n",
              "EIFN with MC pending points: BoTorch's sequential greedy with `sample_around_best` at every step "
              "(sigma 0.025, through `NetworkQLogEI`'s `X_baseline`), against the first session's runs with local "
              "starts (`greedy_batch_local_starts`) and with BoTorch's default starts, on the same initial fits "
              "(seeds 0-47). d = log10 regret (sample_around_best) - log10 regret (other) at cost 2240; negative "
              "favors `sample_around_best`.\n",
              "| q | vs. local starts: mean d [95% interval] | p | sab better / local better (ties) | vs. default starts: mean d [95% interval] | p | final regret: sab / local / default (geometric mean) | compute, sab / local (median s) |",
              "|---|---|---|---|---|---|---|---|"]
    summary["E"] = {}
    for q in (2, 4, 8):
        S = load(f, q, "pending_sab_s025")
        Lc, D = load(OLD, q, "pending_local"), load(OLD, q, "pending")
        c, cd = paired(S, Lc, BUDGET), paired(S, D, BUDGET)
        if not c.get("n"):
            continue
        gs, gl, gd = geo(S, BUDGET), geo(Lc, BUDGET), geo(D, BUDGET)
        ts, tl = compute_time(S), compute_time(Lc)
        summary["E"][q] = {"vs_local": c, "vs_default": cd, "geo": [gs, gl, gd], "time": [ts, tl]}
        lines.append(f"| {q} | {fmt(c)} | {fp(c['p'])} | {c['a_better']} / {c['b_better']} ({c['ties']}) | {fmt(cd)} | {fp(cd['p'])} | "
                     f"{gs[0]:.2e} / {gl[0]:.2e} / {gd[0]:.2e} | {ts:.0f} / {tl:.0f} |")
    lines.append("")
    span = all(v["vs_local"]["lo"] < 0 < v["vs_local"]["hi"] for v in summary["E"].values())
    lines.append(f"**Against the criterion** (intervals spanning 0 at every q would let it replace the helper): "
                 f"{'met' if span else 'not met'}.\n")
    # the control: local starts rerun at this commit (seeds 0-7) against the first session's runs
    rows = []
    for q in (2, 4, 8):
        R, Lc = load(f, q, "pending_local_repro"), load(OLD, q, "pending_local")
        same = [s for s in R if s in Lc and np.allclose(
            [e["regret_best_observed"] for e in R[s]["history"]], [e["regret_best_observed"] for e in Lc[s]["history"]],
            rtol=0, atol=0)]
        xs = [s for s in R if s in Lc and np.allclose(
            np.concatenate([np.array(e["X"]).ravel() for e in R[s]["history"][1:]]),
            np.concatenate([np.array(e["X"]).ravel() for e in Lc[s]["history"][1:]]), atol=1e-6)]
        rows.append(f"q = {q}: {len(same)} of {len(R)} reruns have the same regret history exactly, "
                    f"{len(xs)} the same points to 1e-6")
        summary.setdefault("E_control", {})[q] = {"n": len(R), "same_regret": len(same), "same_points": len(xs)}
    lines.append("Control (local starts rerun at this session's commit, seeds 0-7, against the first session's "
                 "runs): " + "; ".join(rows) + ".\n")


def main() -> None:
    lines = ["# Third ORC session (2026-12-15): tables\n",
             "Written by `orc/followup_analyze.py` from `orc/results_followup/`. Paired log10 regret "
             "differences with 95% percentile bootstrap intervals over seeds (2,000 resamples) and two-sided "
             "sign-flip p-values (10^6 sign vectors).\n"]
    summary: dict = {}
    for item in (item_a, item_b, item_e):
        item(lines, summary)
    (RES / "tables.md").write_text("\n".join(lines))
    (RES / "summary.json").write_text(json.dumps(summary, indent=1))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
