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

from benchmarks.partial_kgfn.extras import mcmc_holm as H  # noqa: E402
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


def holm(ps: list[float]) -> list[float]:
    return H.holm(ps) if ps else []


def fp(p: float) -> str:
    return "< 0.001" if p < 1e-3 else f"{p:.3f}"


def peq(p: float) -> str:
    """``p = 0.012`` or ``p < 0.001``."""
    return "p < 0.001" if p < 1e-3 else f"p = {p:.3f}"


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
              f"{fmt(c0)} ({peq(c0['p'])}); all 96 seeds together give {fmt(cp)} ({peq(cp['p'])}).\n"]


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
                 f"{'met' if both else 'not met'}.")
    if b12 and b24:
        h = holm([b12["p"], b24["p"]])
        summary["B"]["holm"] = h
        lines.append(f"Holm's adjustment over the two: {peq(h[0])} (q = 12) and {peq(h[1])} (q = 24).\n")
    # control: MC pending points with 256 MC samples per configuration instead of 64
    ext = []
    for q in (12, 24):
        M = load(f, q, "pending_local_mc256")
        for other, name in (("pending_local", "MC pending points, 64 samples"), ("fantasy_local", "exact fantasy models")):
            c = paired(M, load(f, q, other), BUDGET)
            if c.get("n"):
                summary.setdefault("B_mc256", {})[f"{q} {other}"] = {**c, "time": compute_time(M)}
                ext.append(f"| {q} | {name} | {c['n']} | {fmt(c)} | {fp(c['p'])} | {c['a_better']} / {c['b_better']} ({c['ties']}) | {compute_time(M):.0f} |")
    if ext:
        lines += ["Control: MC pending points with 256 MC samples per configuration (4 times the runs above), "
                  "minus the other method (negative favors the 256-sample runs):\n",
                  "| q | against | seeds | mean d [95% interval] | p | 256 samples better / other better (ties) | compute, 256 samples (median s) |",
                  "|---|---|---|---|---|---|---|"] + ext + [""]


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
    worse = [q for q, v in summary["E"].items() if v["vs_local"]["lo"] > 0]
    lines.append(f"**Against the criterion** (intervals spanning 0 at every q would let it replace the helper): "
                 f"{'met' if span else 'not met'}; intervals excluding 0 against `sample_around_best`: "
                 f"{', '.join(f'q = {q}' for q in worse) if worse else 'none'}.")
    if summary["E"]:
        h = holm([v["vs_local"]["p"] for v in summary["E"].values()])
        summary["E_holm"] = dict(zip(summary["E"], h))
        lines.append("Holm's adjustment over the three (against local starts): "
                     + ", ".join(f"{peq(x)} at q = {q}" for q, x in zip(summary["E"], h)) + ".\n")
    # extensions: q = 1, and q = 12 and 24 beside B's arms
    ext = []
    S1, D1 = load(f, 1, "pending_sab_s025"), load(OLD, 1, "pending")
    c1 = paired(S1, D1, BUDGET)
    if c1.get("n"):
        summary["E1"] = {"vs_default": c1, "geo": [geo(S1, BUDGET), geo(D1, BUDGET)]}
        ext.append(f"| 1 | BoTorch's default starts (first session) | {c1['n']} | {fmt(c1)} | {fp(c1['p'])} | "
                   f"{c1['a_better']} / {c1['b_better']} ({c1['ties']}) |")
    for q in (12, 24):
        S = load(RES / "b_qlarge", q, "pending_sab_s025")
        for other, name in (("pending_local", "local starts (B)"), ("fantasy_local", "exact fantasy models, local starts (B)")):
            O = load(RES / "b_qlarge", q, other)
            c = paired(S, O, BUDGET)
            if c.get("n"):
                summary.setdefault("E_large", {})[f"{q} {other}"] = c
                ext.append(f"| {q} | {name} | {c['n']} | {fmt(c)} | {fp(c['p'])} | {c['a_better']} / {c['b_better']} ({c['ties']}) |")
    if ext:
        lines += ["Extensions (MC pending points with `sample_around_best`, sigma 0.025, minus the other method; "
                  "negative favors `sample_around_best`):\n",
                  "| q | against | seeds | mean d [95% interval] | p | sab better / other better (ties) |",
                  "|---|---|---|---|---|---|"] + ext + [""]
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


HD8 = HERE / "results" / "step3_hd8"
C_FULL = 1051.0  # bofn_expanded_demo.FULL_PIPELINE_COST
C_BUDGET = 40 * C_FULL  # 16 initial evaluations and 24 more


def item_d(lines: list, summary: dict) -> None:
    lines += ["## D. (a) against (d) with more NUTS draws\n",
              "EIFN at q = 1 with BoTorch's default starts, as the M = 8 runs of the first session. M = 32: "
              "warmup 256, 256 samples, thinning 8; M = 64: warmup 256, 512 samples, thinning 8 (the M = 8 runs: "
              "warmup 128, 64 samples, thinning 8). New initial NUTS fits for every seed and M, shared by both "
              "arms. d = log10 regret (a) - log10 regret (d) at cost 2240; negative favors (a), the aligned "
              "draws, over (d), one GP per node from the median of the same draws.\n",
              "| problem | M | seeds | mean d [95% interval] | p (sign flip) | (a) better / (d) better (ties) | final regret, (a) / (d) (geometric mean) | compute, (a) / (d) (median s) |",
              "|---|---|---|---|---|---|---|---|"]
    summary["D"] = {}
    specs = [("Manu", 8, OLD), ("Manu", 32, RES / "d_m32"), ("Manu", 64, RES / "d_m64"),
             ("20-input Manu", 8, HD8), ("20-input Manu", 32, RES / "d_m32_hd8"), ("20-input Manu", 64, RES / "d_m64_hd8")]
    for prob, M, folder in specs:
        a, d = load(folder, 1, "pending"), load(folder, 1, "pending_point")
        c = paired(a, d, BUDGET)
        if not c.get("n"):
            lines.append(f"| {prob} | {M} | 0 | (running) | | | | |")
            continue
        seeds = c["seeds"]
        ga = geo({s: a[s] for s in seeds}, BUDGET)
        gd = geo({s: d[s] for s in seeds}, BUDGET)
        ta, td = compute_time({s: a[s] for s in seeds}), compute_time({s: d[s] for s in seeds})
        summary["D"][f"{prob} M={M}"] = {**c, "geo_a": ga, "geo_d": gd, "time_a": ta, "time_d": td}
        lines.append(f"| {prob} | {M}{' (first session)' if M == 8 else ''} | {c['n']} | {fmt(c)} | {fp(c['p'])} | "
                     f"{c['a_better']} / {c['b_better']} ({c['ties']}) | {ga[0]:.2e} / {gd[0]:.2e} | {ta:.0f} / {td:.0f} |")
    lines.append("")
    new_cells = [k for k in summary["D"] if not k.endswith("M=8")]
    if new_cells:
        h = holm([summary["D"][k]["p"] for k in new_cells])
        summary["D_holm"] = dict(zip(new_cells, h))
        lines.append("Holm's adjustment over the M > 8 cells: " + ", ".join(
            f"{peq(x)} ({k.replace(' M=', ', M = ')})" for k, x in zip(new_cells, h)) + ".")
    retire = [k for k, v in summary["D"].items() if not k.endswith("M=8") and v["hi"] < 0]
    lines.append("**Against the criterion** ((a) ahead with an interval excluding 0 would retire (d) as the "
                 f"fallback): {'met for ' + ', '.join(retire) if retire else 'not met at any M > 8'}.\n")


def item_c(lines: list, summary: dict) -> None:
    f = RES / "c_lpbf"
    lines += ["## C. The lab's LPBF network (synthetic node functions, noisy nodes)\n",
              "`lpbf_problem.py`: 10 single-output SAAS nodes, 13 inputs, Gaussian observation noise of 3% of each "
              "node's output range; objective: yield strength inside the process window. 16 initial evaluations "
              "and 24 more (cost 1051 each, so the budget is 42,040). Regret is measured on the noiseless network: "
              "the best evaluated point (`regret_best_observed`), and the posterior-mean recommendation "
              "(`regret_recommended`). 48 seeds.\n",
              "### q = 1: how the node GPs carry their hyperparameters\n",
              "| comparison | metric | seeds | mean d [95% interval] | p (sign flip) | first better / second better (ties) |",
              "|---|---|---|---|---|---|"]
    summary["C"] = {"q1": {}, "batch": {}}
    a, d, m = load(f, 1, "pending"), load(f, 1, "pending_point"), load(f, 1, "pending_map")
    for name, x, y in (("(a) - (d)", a, d), ("(a) - MAP", a, m), ("(d) - MAP", d, m)):
        for key in ("regret_best_observed", "regret_recommended"):
            c = paired(x, y, C_BUDGET, key)
            if not c.get("n"):
                continue
            summary["C"]["q1"][f"{name} {key}"] = c
            lines.append(f"| {name} | {key.replace('regret_', '')} | {c['n']} | {fmt(c)} | {fp(c['p'])} | "
                         f"{c['a_better']} / {c['b_better']} ({c['ties']}) |")
    lines.append("")
    for key in ("regret_best_observed", "regret_recommended"):
        names = [n for n in ("(a) - (d)", "(a) - MAP") if f"{n} {key}" in summary["C"]["q1"]]
        if len(names) == 2:
            h = holm([summary["C"]["q1"][f"{n} {key}"]["p"] for n in names])
            summary["C"].setdefault("q1_holm", {})[key] = dict(zip(names, h))
            lines.append(f"Holm's adjustment over (a) - (d) and (a) - MAP, {key.replace('regret_', '')}: "
                         + ", ".join(f"{peq(x)} ({n})" for n, x in zip(names, h)) + ".")
    lines.append("")
    if a and d and m:
        g = [geo(r, C_BUDGET) for r in (a, d, m)]
        lines.append(f"Final regret of the best evaluated point (geometric mean): (a) {g[0][0]:.2e}, (d) {g[1][0]:.2e}, "
                     f"MAP {g[2][0]:.2e}; median compute after the initial fit {compute_time(a):.0f}, {compute_time(d):.0f} "
                     f"and {compute_time(m):.0f} s.\n")
    lines += ["### q = 2, 4, 8: MC pending points against fantasy models (fitted noise), both with local starts\n",
              "| q | metric | seeds | mean d [95% interval] | p (sign flip) | fantasy better / pending better (ties) | final regret, pending / fantasy | compute, pending / fantasy (median s) |",
              "|---|---|---|---|---|---|---|---|"]
    for q in (2, 4, 8):
        P, F = load(f, q, "pending_local"), load(f, q, "fantasy_local")
        for key in ("regret_best_observed", "regret_recommended"):
            c = paired(P, F, C_BUDGET, key)
            if not c.get("n"):
                continue
            seeds = c["seeds"]
            gp, gf = geo({s: P[s] for s in seeds}, C_BUDGET, key), geo({s: F[s] for s in seeds}, C_BUDGET, key)
            tp, tf = compute_time({s: P[s] for s in seeds}), compute_time({s: F[s] for s in seeds})
            summary["C"]["batch"][f"q{q} {key}"] = {**c, "geo_pending": gp, "geo_fantasy": gf, "time": [tp, tf]}
            lines.append(f"| {q} | {key.replace('regret_', '')} | {c['n']} | {fmt(c)} | {fp(c['p'])} | "
                         f"{c['b_better']} / {c['a_better']} ({c['ties']}) | {gp[0]:.2e} / {gf[0]:.2e} | {tp:.0f} / {tf:.0f} |")
    lines.append("")
    for key in ("regret_best_observed", "regret_recommended"):
        qs = [q for q in (2, 4, 8) if f"q{q} {key}" in summary["C"]["batch"]]
        if len(qs) == 3:
            h = holm([summary["C"]["batch"][f"q{q} {key}"]["p"] for q in qs])
            summary["C"].setdefault("batch_holm", {})[key] = dict(zip(qs, h))
            lines.append(f"Holm's adjustment over q = 2, 4 and 8, {key.replace('regret_', '')}: "
                         + ", ".join(f"{peq(x)} at q = {q}" for q, x in zip(qs, h)) + ".")
    lines.append("")
    # the control without the window
    nw = load(RES / "c_lpbf_nowin", 1, "pending")
    if nw:
        r0 = [r["history"][0]["regret_best_observed"] for r in nw.values()]
        r1 = [r["history"][1]["regret_best_observed"] for r in nw.values()]
        rf = [r["history"][-1]["regret_best_observed"] for r in nw.values()]
        summary["C"]["no_window"] = {"n": len(nw), "initial": r0, "after_1": r1, "final": rf}
        lines.append(f"Control, plain yield strength (no window), (a) at q = 1, {len(nw)} seeds: median regret "
                     f"{np.median(r0):.1e} after the initial design, {np.median(r1):.1e} after one EI evaluation, "
                     f"{np.median(rf):.1e} at the end; the noise on yield strength is 5.1e-3.\n")


def _forest(ax, rows, title, xlabel, note=None):
    """Dot-and-interval rows ``(label, stats, highlight)``, top to bottom, with a zero line."""
    A.style(ax)
    ys = np.arange(len(rows))[::-1]
    done = [r[1] for r in rows if r[1] and r[1].get("n")]
    lo = min([c["lo"] for c in done] + [-0.5])
    hi = max([c["hi"] for c in done] + [0.5])
    xt = hi + 0.12  # one column of value labels, right of every interval
    for y, (lab, c, hl) in zip(ys, rows):
        if not c or not c.get("n"):
            ax.text(xt, y, "still running", va="center", fontsize=7, color=A.TEXT2)
            continue
        col = A.ORANGE if hl else A.DARK_BLUE
        ax.plot([c["lo"], c["hi"]], [y, y], color=col, lw=2, solid_capstyle="round")
        ax.plot([c["mean"]], [y], "o", color=col, ms=6, mec="white", mew=1)
        ax.text(xt, y, f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}]   p {fp(c['p'])}   {c['n']} seeds",
                va="center", fontsize=7, color=A.TEXT)
    ax.axvline(0, color=A.TEXT2, lw=0.8)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=8, color=A.TEXT)
    ax.set_xlabel(xlabel, fontsize=8)
    ax.set_title(title, fontsize=9, color=A.TEXT, loc="left")
    ax.set_xlim(lo - 0.1, hi + 1.3)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xticks([t for t in ax.get_xticks() if lo - 0.1 <= t <= hi + 0.05])
    if note:
        ax.text(0.0, -0.32, note, transform=ax.transAxes, fontsize=7, color=A.TEXT2, va="top")


def figures(summary: dict) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIG.mkdir(exist_ok=True)
    # A, B, C, D, E: paired differences
    fig, axes = plt.subplots(5, 1, figsize=(8.6, 16.0), gridspec_kw={"height_ratios": [8, 2.4, 3.2, 6, 6]})
    B = summary.get("B", {})
    rows = [(f"q = {q}, seeds 0-47{' (second session)' if q <= 8 else ''}", B.get(q), False) for q in (2, 4, 8)]
    rows.insert(3, ("q = 8, seeds 48-95 (A, the fixed test)", summary.get("A"), True))
    rows += [(f"q = {q}, seeds 0-47 (B)", B.get(q), False) for q in (12, 24)]
    BC = summary.get("B_mc256", {})
    rows += [(f"q = {q}, 256 MC samples (B's control)", BC.get(f"{q} fantasy_local"), False) for q in (12, 24)]
    _forest(axes[0], rows, "A and B. Manu, EIFN with local starts: MC pending points minus exact fantasy models",
            "paired log10 regret at cost 2240 (positive: fantasy models better)")
    C = summary.get("C", {})
    rows = [(lab, C.get("q1", {}).get(f"{k} regret_best_observed"), False)
            for lab, k in (("(a) minus (d)", "(a) - (d)"), ("(a) minus the MAP GP", "(a) - MAP"))]
    _forest(axes[1], rows, "C. The LPBF network, q = 1: (a) aligned draws minus (d) and minus a MAP GP",
            "paired log10 regret of the best evaluated point at 40 evaluations (negative: (a) better)")
    rows = [(f"q = {q}", C.get("batch", {}).get(f"q{q} regret_best_observed"), False) for q in (2, 4, 8)]
    _forest(axes[2], rows, "C. The LPBF network, local starts: MC pending points minus fantasy models (fitted noise)",
            "paired log10 regret of the best evaluated point at 40 evaluations (positive: fantasy models better)")
    D = summary.get("D", {})
    rows = [(f"{p}, M = {M}", D.get(f"{p} M={M}"), False) for p in ("Manu", "20-input Manu") for M in (8, 32, 64)]
    _forest(axes[3], rows, "D. q = 1: (a) aligned draws minus (d) median of the draws",
            "paired log10 regret at cost 2240 (negative: (a) better)")
    E = summary.get("E", {})
    EL = summary.get("E_large", {})
    rows = ([("q = 1: vs. default starts", summary.get("E1", {}).get("vs_default"), False)]
            + [(f"q = {q}: vs. local starts", E.get(q, {}).get("vs_local"), False) for q in (2, 4, 8)]
            + [(f"q = {q}: vs. local starts (B's runs)", EL.get(f"{q} pending_local"), False) for q in (12, 24)])
    _forest(axes[4], rows, "E. Manu, MC pending points: sample_around_best (sigma 0.025) minus the other starts",
            "paired log10 regret at cost 2240 (negative: sample_around_best better)")
    fig.text(0.01, 0.003, "Mean over seeds with 95% percentile bootstrap intervals; p: two-sided sign-flip test. "
             "ORC, 2026-12-12 to 2026-12-15.", fontsize=7, color=A.TEXT2)
    fig.tight_layout(rect=(0, 0.01, 1, 1))
    fig.savefig(FIG / "followup_paired.png", dpi=160)
    plt.close(fig)

    # C: the LPBF network
    f = RES / "c_lpbf"
    grid = np.arange(16 * C_FULL, C_BUDGET + 1, C_FULL / 2)
    q1 = [("(a) aligned draws", load(f, 1, "pending"), A.BLUE), ("(d) median of the draws", load(f, 1, "pending_point"), A.AQUA),
          ("MAP GP", load(f, 1, "pending_map"), A.YELLOW)]
    panels = [("q = 1", q1)] + [(f"q = {q}, local starts", [("MC pending points", load(f, q, "pending_local"), A.BLUE),
                                                           ("fantasy models (fitted noise)", load(f, q, "fantasy_local"), A.ORANGE)])
                                for q in (2, 4, 8)]
    fig, axes = plt.subplots(2, 4, figsize=(12.5, 6.2), sharey="row", squeeze=False)
    for j, (title, series) in enumerate(panels):
        for i, key in enumerate(("regret_best_observed", "regret_recommended")):
            ax = axes[i, j]
            A.style(ax)
            for lab, runs, col in series:
                if not runs:
                    continue
                M = np.array([A.curve(r, "eifn", grid, "cost", key=key) for r in runs.values()])
                m, lo, hi = A.boot_mean(M, A.boot_idx(M.shape[0]))
                ax.fill_between(grid / C_FULL, lo, hi, color=col, alpha=0.18, lw=0)
                ax.plot(grid / C_FULL, m, color=col, lw=2, label=f"{lab} ({len(runs)})")
            if i == 0:
                ax.set_title(title, fontsize=9, color=A.TEXT, loc="left")
                ax.legend(fontsize=7, frameon=False, loc="upper right")
            if i == 1:
                ax.set_xlabel("evaluations (cost / 1051)", fontsize=8)
        axes[0, 0].set_ylabel("log10 regret, best evaluated point\n(mean over seeds, 95% CI)", fontsize=8)
        axes[1, 0].set_ylabel("log10 regret, recommendation\n(mean over seeds, 95% CI)", fontsize=8)
    fig.suptitle("C. The lab's LPBF network (10 noisy SAAS nodes, 13 inputs): yield strength inside the process window",
                 fontsize=10, color=A.TEXT, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIG / "followup_lpbf.png", dpi=160)
    plt.close(fig)


def main() -> None:
    lines = ["# Third ORC session (2026-12-15): tables\n",
             "Written by `orc/followup_analyze.py` from `orc/results_followup/`. Paired log10 regret "
             "differences with 95% percentile bootstrap intervals over seeds (2,000 resamples) and two-sided "
             "sign-flip p-values (10^6 sign vectors).\n"]
    summary: dict = {}
    for item in (item_a, item_b, item_c, item_d, item_e):
        item(lines, summary)
    (RES / "tables.md").write_text("\n".join(lines))
    (RES / "summary.json").write_text(json.dumps(summary, indent=1))
    figures(summary)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
