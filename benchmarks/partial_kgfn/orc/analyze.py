"""Tables and figures for the ORC part of issue 343 (step 3 batches and the extensions).

Reads the result files brought back from ORC into ``results/`` next to this script and
writes ``figures/*.png`` and ``results/tables.md``. Run from the repo root::

    python benchmarks/partial_kgfn/orc/analyze.py all

Statistics. Every method of a seed shares its initial design and initial NUTS fit, so
methods are compared seed by seed: intervals are percentile bootstraps over seeds
(2000 resamples), resampling the same seeds for every curve, and differences are
bootstrapped as paired per-seed differences. Regret is the simple regret ``f* - f``
(EIFN: best observed final output; pKGFN: the true value at its recommended point,
since a partial evaluation yields no final output, where the recommendation is the
posterior-mean maximizer found by ``pkgfn_rec.py``, every 280 of cost). Curves average ``log10(regret)``
(floored at 1e-6), i.e. a geometric mean, because regret spans several decades.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
FIG = HERE / "figures"
FLOOR = 1e-6
B = 2000
RNG = np.random.default_rng(343)


def boot_idx(n: int) -> np.ndarray:
    """Bootstrap resamples of ``n`` seeds. The same ``n`` always gives the same resamples, so a
    quantity reported in two tables (on the same seeds) has the same interval in both."""
    return np.random.default_rng(343).integers(0, n, size=(B, n))
QS = [1, 2, 4, 8]
FULL = 70.0  # cost of one full evaluation (5 + 10 + 10 + 45)
INIT_COST = 8 * FULL

# palette: the validated reference categorical slots (dataviz skill), fixed order
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"
DARK_BLUE, DARK_ORANGE = "#0e3d7e", "#b3470e"
GRAY = "#8c8c8c"
Q_RAMP = {1: "#84b9f3", 2: "#338ced", 4: "#1b64be", 8: "#0e3d7e"}  # ordinal blue, light to dark
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#bbbbbb")
    ax.tick_params(colors=TEXT2, labelsize=8)
    ax.xaxis.label.set_color(TEXT2)
    ax.yaxis.label.set_color(TEXT2)


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------


def load_step3(root: Path, refined_only: bool = True) -> dict:
    """``runs[(family, q, method, variant)][seed] = record``; ``variant`` is the node GPs
    (``saas``, ``point``, ``map``, ``per_sample``, ``moment``) plus any control-run tag.

    A pKGFN run's regret is its refined recommendation (``pkgfn_rec.py``) at the costs it
    was scored at: its ``history`` becomes those checkpoints and the run's own per-batch
    history moves to ``history_full``. The run's recorded regret is the best of a fixed
    1024-point grid, which floors at 0.0601 on Manu. With ``refined_only``, pKGFN runs not
    scored yet are left out."""
    runs: dict = defaultdict(dict)
    for fam in ("eifn", "pkgfn"):
        for p in sorted((root / fam).glob("q*/*_seed*.json")):
            r = json.loads(p.read_text())
            if fam == "pkgfn":
                rp = root / "pkgfn_rec" / p.relative_to(root / fam)
                if rp.exists():
                    rr = json.loads(rp.read_text())
                    r["history_full"] = r["history"]
                    r["history"] = [{"cost": c["cost"], "wall": c["wall"], "regret_recommended": c["regret"],
                                     "regret_grid": c["regret_grid"]} for c in rr["checkpoints"]]
                    r["grid_match"] = rr["grid_match"]
                elif refined_only:
                    continue
            variant = r.get("nodes", "saas") + r.get("settings", {}).get("tag", "")
            runs[(r["family"], r["q"], r["method"], variant)][r["seed"]] = r
    return runs


def hist(r: dict) -> list:
    """The run's own per-batch history (a pKGFN run's ``history`` holds its checkpoints)."""
    return r.get("history_full", r["history"])


def regret_key(family: str) -> str:
    return "regret_best_observed" if family == "eifn" else "regret_recommended"


def step_at(xs: np.ndarray, ys: np.ndarray, grid: np.ndarray, hold: bool) -> np.ndarray:
    """Value of the last point with ``x <= grid``; NaN past the last point unless ``hold``."""
    idx = np.searchsorted(xs, grid, side="right") - 1
    out = np.where(idx >= 0, ys[np.clip(idx, 0, None)], np.nan)
    if not hold:
        out = np.where(grid > xs[-1] + 1e-9, np.nan, out)
    return out


def curve(rec: dict, family: str, grid: np.ndarray, axis: str, key: str | None = None) -> np.ndarray:
    h = rec["history"]
    key = key or regret_key(family)
    y = np.log10(np.maximum([e[key] for e in h], FLOOR))
    if axis == "cost":
        x = np.array([e["cost"] for e in h], dtype=float)
        # a run stopped by the time cap has no value past its last cost; a run that spent
        # its whole budget keeps its final regret
        return step_at(x, y, grid, hold=not rec.get("truncated", False))
    x = np.array([e["wall"] for e in h], dtype=float)
    return step_at(x - x[0], y, grid, hold=True)  # wall-clock after the shared initial fit


def wall_total(rec: dict) -> float:
    h = hist(rec)
    return h[-1]["wall"] - h[0]["wall"]


def boot_mean(M: np.ndarray, idx: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Mean over seeds (rows) and its percentile bootstrap interval; ``idx`` is B x n."""
    mean = np.nanmean(M, axis=0)
    bs = np.nanmean(M[idx], axis=1)
    lo, hi = np.nanpercentile(bs, [2.5, 97.5], axis=0)
    return mean, lo, hi


def boot_ci(v: np.ndarray, idx: np.ndarray) -> tuple[float, float, float]:
    bs = np.nanmean(v[idx], axis=1)
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    return float(np.nanmean(v)), float(lo), float(hi)


def seeds_common(runs: dict, keys: list) -> list[int]:
    s = None
    for k in keys:
        ks = set(runs.get(k, {}).keys())
        s = ks if s is None else s & ks
    return sorted(s or [])


NAMES = {"eifn": "EIFN", "pkgfn": "pKGFN"}
# costs for the paired comparisons: EIFN's regret moves at every full evaluation (70);
# pKGFN's refined recommendation is scored every 280 (pkgfn_rec.CHECK_COSTS)
MID_COSTS = {"eifn": (1260.0, 1750.0), "pkgfn": (1120.0, 1680.0)}
COST_GRID = np.arange(INIT_COST, INIT_COST + 24 * FULL + 1, 10.0)
FINAL = COST_GRID[-1:]


def label_of(k) -> str:
    fam, q, method, variant = k
    base = {"saas": "", "point": "median point estimate (d)", "map": "MAP GP",
            "per_sample": "(b) one draw per MC sample", "moment": "(c) moment-matched"}
    v, extra = variant, ""
    for tag, text in (("_tau1e-4", ", tau_max 1e-4"), ("_mc512", ", 512 MC samples")):
        if tag in v:
            v, extra = v.replace(tag, ""), extra + text
    local = "_local" in v  # step3.py --local-starts, run on the fixed qLogEI
    v = v.replace("_local", "")
    fixed = "_logmax" in v or local
    v = v.replace("_logmax", "")
    name = base.get(v, v) or ("sequential" if q == 1 else "MC pending points" if method == "pending" else "fantasy models")
    if local:
        name += ", local starts"
    if fam == "eifn" and method == "pending" and q > 1 and v == "saas" and not fixed:
        name += " (first runs: max over q in output units" + extra + ")"
    elif extra:
        name += " (" + extra[2:] + ")"
    return name


def pend(runs: dict, fam: str, q: int) -> tuple:
    """The MC-pending key for a family and q. EIFN's q > 1 runs were rerun after PR 381's
    d453c051 (qLogEI's max over q smoothed in log space; tag ``_logmax``); the first runs
    smoothed it in output units. q = 1 and pKGFN are unaffected."""
    if fam == "eifn" and q > 1 and runs.get((fam, q, "pending", "saas_logmax")):
        return (fam, q, "pending", "saas_logmax")
    return (fam, q, "pending", "saas")


def comparison_table(runs, fam, keys, ref, seeds, lines, mid_cost=None, title="", labels=None):
    """One row per key: final regret (geometric mean, CI), paired log10 difference against
    ``ref`` at ``mid_cost`` and at the full budget, seeds better than ``ref``, timing."""
    idx = boot_idx(len(seeds))
    lab = (lambda k: labels.get(k, label_of(k))) if labels else label_of
    head = "| q | method | final regret, geometric mean [95% CI] | median | arithmetic mean |"
    sep = "|---|---|---|---|---|"
    if ref is not None:
        if mid_cost:
            head += f" log10 difference vs. {lab(ref)} at cost {mid_cost:.0f} |"
            sep += "---|"
        head += f" log10 difference vs. {lab(ref)} at 2240 | seeds better (ties) |"
        sep += "---|---|"
    head += " compute to spend the budget, s | acquisition s / batch | NUTS s / batch | batches | truncated |"
    sep += "---|---|---|---|---|"
    if title:
        lines.append(title + "\n")
    lines += [head, sep]
    fin_ref = np.array([curve(runs[ref][s], fam, FINAL, "cost")[0] for s in seeds]) if ref else None
    for k in keys:
        rs = [runs[k][s] for s in seeds]
        fin = np.array([curve(r, fam, FINAL, "cost")[0] for r in rs])
        m, lo, hi = boot_ci(fin, idx)
        row = f"| {k[1]} | {lab(k)} | {10 ** m:.2e} [{10 ** lo:.2e}, {10 ** hi:.2e}] | {np.nanmedian(10 ** fin):.2e} | {np.nanmean(10 ** fin):.4f} |"
        if ref is not None:
            cells = []
            if mid_cost:
                a = np.array([curve(r, fam, np.array([mid_cost]), "cost")[0] for r in rs])
                b = np.array([curve(runs[ref][s], fam, np.array([mid_cost]), "cost")[0] for s in seeds])
                cells.append(a - b)
            cells.append(fin - fin_ref)
            for d in cells:
                if k == ref:
                    row += " |"
                else:
                    dm, dlo, dhi = boot_ci(d, idx)
                    row += f" {dm:+.2f} [{dlo:+.2f}, {dhi:+.2f}] |"
            d = fin - fin_ref
            row += " |" if k == ref else f" {int((d < -1e-12).sum())} of {len(seeds)} ({int((np.abs(d) <= 1e-12).sum())}) |"
        acq = np.mean([np.mean([e["acq_seconds"] for e in hist(r)[1:]]) for r in rs])
        fit = np.mean([np.mean([e["fit_seconds"] for e in hist(r)[1:]]) for r in rs])
        nb = np.mean([len(hist(r)) - 1 for r in rs])
        tr = sum(bool(r.get("truncated")) for r in rs)
        row += f" {np.mean([wall_total(r) for r in rs]):.0f} | {acq:.1f} | {fit:.1f} | {nb:.1f} | {tr} |"
        lines.append(row)
    lines.append("")


def draw_curves(ax, runs, fam, keys, styles, seeds, axis, grid, labels=None):
    idx = boot_idx(len(seeds))
    labels = labels or {}
    for k in keys:
        col, ls, lw, band = styles[k]
        M = np.array([curve(runs[k][s], fam, grid, axis) for s in seeds])
        m, lo, hi = boot_mean(M, idx)
        if band:
            ax.fill_between(grid, lo, hi, color=col, alpha=0.15, lw=0)
        name = labels.get(k) or (label_of(k) if k[1] > 1 or k[3] != "saas" else f"q = 1, {label_of(k)}")
        ax.plot(grid, m, color=col, lw=lw, ls=ls, label=name)


def wall_grid(runs, keys, seeds):
    tmax = max(wall_total(runs[k][s]) for k in keys for s in seeds)
    return np.geomspace(10, tmax, 300)


def step3(runs: dict, lines: list[str]) -> None:
    import matplotlib.pyplot as plt

    lines.append("## Step 3: q-batches, MC pending points vs. fantasy models\n")
    lines.append("SAAS node GPs carried by option (a), aligned draws. Every q spends the same total cost: the "
                 "8-point design (560) plus 1680, i.e. 24 full evaluations for EIFN. Seeds are matched: every "
                 "method of a seed starts from the same design and the same initial NUTS fit. Log10 differences "
                 "are paired per seed (negative: the row is better than the reference).\n")
    lines.append("EIFN's regret is that of the best full evaluation so far. pKGFN's is that of its recommendation, the "
                 "maximizer of the final node's posterior mean (L-BFGS-B from the best 8 of 1024 Sobol points), "
                 "rebuilt after the run every 280 of cost by `pkgfn_rec.py`: the run's own record took the best of the "
                 "1024 points, and the best of those has regret 0.0601. So pKGFN curves are steps at 560, 840, ..., "
                 "2240.\n")
    main_keys = {fam: [(fam, 1, "pending", "saas")] + [k for q in (2, 4, 8) for k in (pend(runs, fam, q), (fam, q, "fantasy", "saas"))]
                 for fam in ("eifn", "pkgfn")}
    for fam in ("eifn", "pkgfn"):
        keys = main_keys[fam]
        seeds = seeds_common(runs, keys)
        if not seeds:
            lines.append(f"**{NAMES[fam]}**: no seed has every run yet.\n")
            continue
        comparison_table(runs, fam, keys, None, seeds, lines,
                         title=f"**{NAMES[fam]}**, {len(seeds)} seeds (seeds {seeds[0]}-{seeds[-1]}, every run finished):")
        paired_pending_fantasy(runs, fam, seeds, lines, {q: pend(runs, fam, q) for q in (2, 4, 8)},
                               f"Paired, MC pending points minus fantasy models (log10 regret; negative: pending is better), {NAMES[fam]}:\n")
        old = {q: (fam, q, "pending", "saas") for q in (2, 4, 8)}
        if fam == "eifn" and any(pend(runs, fam, q) != old[q] for q in (2, 4, 8)):
            s_old = seeds_common(runs, keys + list(old.values()))
            paired_pending_fantasy(runs, fam, s_old, lines, old,
                                   f"The first runs (max over q smoothed in output units), {len(s_old)} seeds: MC pending points minus fantasy models:\n")

    # Figure: regret vs cost and wall-clock, pending vs fantasy per q
    _step3_figures(runs, main_keys)
    _effect_of_q(runs, lines)
    _controls(runs, lines)
    _local_starts(runs, lines)


def _local_starts(runs, lines):
    """EIFN batches with local starts (``step3.py --local-starts``): MC pending points and
    fantasy models, each with BoTorch's default starts and with local starts, and the q = 1
    reference with and without them (``--local-first``)."""
    import matplotlib.pyplot as plt

    def loc(q, m):
        return ("eifn", q, m, "saas_local")

    if not all(runs.get(loc(q, "pending")) for q in (2, 4, 8)):
        return
    keys = {q: [k for k in (pend(runs, "eifn", q), ("eifn", q, "fantasy", "saas"), loc(q, "pending"), loc(q, "fantasy"))
                if runs.get(k)] for q in (2, 4, 8)}
    seq = [k for k in (("eifn", 1, "pending", "saas"), loc(1, "pending")) if runs.get(k)]
    seeds = seeds_common(runs, seq + [k for q in (2, 4, 8) for k in keys[q]])
    if not seeds:
        return
    lines.append("### Local starts (EIFN)\n")
    lines.append("Each greedy step after the first adds, to the 128 Sobol raw samples, 16 Gaussian perturbations (sd 0.05) "
                 "of each of the 4 best observed points and of each point picked so far, and starts L-BFGS-B from the best "
                 "4 raw samples (`step3.py --local-starts`). MC pending points and fantasy models get the same raw samples "
                 "at a step with the same points picked so far; acquisitions, MC samples and restarts are unchanged. The "
                 "first point of a batch is found as before, except in the q = 1 reference with local starts, whose one "
                 "point per batch is searched around the 4 best observed points (`--local-first`).\n")
    for q in (2, 4, 8):
        comparison_table(runs, "eifn", seq + keys[q], ("eifn", q, "fantasy", "saas"), seeds, lines, mid_cost=1750.0,
                         title=f"q = {q}, {len(seeds)} seeds; reference: fantasy models, default starts")
    paired_pending_fantasy(runs, "eifn", seeds, lines, {q: loc(q, "pending") for q in (2, 4, 8)},
                           f"Paired, MC pending points with local starts minus fantasy models with default starts "
                           f"(log10 regret; negative: pending is better), {len(seeds)} seeds:\n")
    if all(runs.get(loc(q, "fantasy")) for q in (2, 4, 8)):
        paired_pending_fantasy(runs, "eifn", seeds, lines, {q: loc(q, "pending") for q in (2, 4, 8)},
                               f"Paired, both with local starts: MC pending points minus fantasy models (log10 regret; "
                               f"negative: pending is better), {len(seeds)} seeds:\n",
                               fkeys={q: loc(q, "fantasy") for q in (2, 4, 8)})
    if loc(1, "pending") in seq:
        kk = [loc(1, "pending")] + [k for q in (2, 4, 8) for k in (loc(q, "pending"), loc(q, "fantasy")) if runs.get(k)]
        comparison_table(runs, "eifn", kk, loc(1, "pending"), seeds, lines, mid_cost=1750.0,
                         title=f"Every q with local starts, {len(seeds)} seeds; reference: q = 1 with local starts")

    # hue is the method, as in the main figure (MC pending points blue, fantasy models orange);
    # local starts are the darker, thicker step of the same hue; sequential gray. Validated with
    # the dataviz validator, all pairs: CVD and normal-vision separation pass.
    st = {("eifn", 1, "pending", "saas"): (GRAY, "-", 1.2, False), loc(1, "pending"): (GRAY, "--", 1.4, False)}
    for q in (2, 4, 8):
        st[pend(runs, "eifn", q)] = (BLUE, "-", 1.4, False)
        st[("eifn", q, "fantasy", "saas")] = (ORANGE, "--", 1.4, False)
        st[loc(q, "pending")] = (DARK_BLUE, "-", 2.2, True)
        st[loc(q, "fantasy")] = (DARK_ORANGE, "--", 2.2, True)
    labels = {loc(1, "pending"): "q = 1, sequential, local starts", ("eifn", 1, "pending", "saas"): "q = 1, sequential"}
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.6), sharey=True, squeeze=False)
    for i, axis in enumerate(("cost", "wall")):
        for j, q in enumerate((2, 4, 8)):
            ax = axes[i, j]
            style(ax)
            ks = seq + keys[q]
            grid = COST_GRID if axis == "cost" else wall_grid(runs, ks, seeds)
            draw_curves(ax, runs, "eifn", ks, st, seeds, axis, grid, labels=labels)
            if axis == "wall":
                ax.set_xscale("log")
            ax.set_title(f"EIFN, q = {q} ({len(seeds)} seeds)", fontsize=9, color=TEXT, loc="left")
            ax.set_xlabel("cumulative cost" if axis == "cost" else "compute time after the initial fit (s, one core per run)",
                          fontsize=8)
            if j == 0:
                ax.set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
    h, lab = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, fontsize=8, frameon=False, loc="lower center", ncol=3)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(FIG / "orc_step3_local.png", dpi=150)
    plt.close(fig)


def paired_pending_fantasy(runs, fam, seeds, lines, pkeys, title, fkeys=None):
    """Paired log10 regret of ``pkeys[q]`` minus ``fkeys[q]`` (default: fantasy models)."""
    c1, c2 = MID_COSTS[fam]
    fkeys = fkeys or {q: (fam, q, "fantasy", "saas") for q in (2, 4, 8)}
    lines.append(title)
    lines.append(f"| q | at cost {c1:.0f} | at cost {c2:.0f} | at 2240 (full budget) | seeds where pending is better at 2240 (ties) | compute time, pending / fantasy |")
    lines.append("|---|---|---|---|---|---|")
    idx = boot_idx(len(seeds))
    if True:
        for q in (2, 4, 8):
            a = [runs[pkeys[q]][s] for s in seeds]
            f = [runs[fkeys[q]][s] for s in seeds]
            cells = []
            for c in (c1, c2, 2240.0):
                d = np.array([curve(x, fam, np.array([c]), "cost")[0] - curve(y, fam, np.array([c]), "cost")[0] for x, y in zip(a, f)])
                m, lo, hi = boot_ci(d, idx)
                cells.append(f"{m:+.2f} [{lo:+.2f}, {hi:+.2f}]")
            d = np.array([curve(x, fam, FINAL, "cost")[0] - curve(y, fam, FINAL, "cost")[0] for x, y in zip(a, f)])
            wr = np.array([wall_total(x) / max(1e-9, wall_total(y)) for x, y in zip(a, f)])
            lines.append(f"| {q} | {cells[0]} | {cells[1]} | {cells[2]} | {int((d < -1e-12).sum())} of {len(seeds)} ({int((np.abs(d) <= 1e-12).sum())}) | {np.exp(np.log(wr).mean()):.2f} |")
        lines.append("")


def _step3_figures(runs, main_keys):
    import matplotlib.pyplot as plt

    styles = {}
    for fam in ("eifn", "pkgfn"):
        styles[(fam, 1, "pending", "saas")] = (GRAY, "-", 1.2, False)
        for q in (2, 4, 8, 12, 24):
            styles[pend(runs, fam, q)] = (BLUE, "-", 2, True)
            styles[(fam, q, "fantasy", "saas")] = (ORANGE, "--", 2, True)
            if pend(runs, fam, q) != (fam, q, "pending", "saas"):
                styles[(fam, q, "pending", "saas")] = (AQUA, ":", 1.6, False)
    for axis, fname, xlabel in (("cost", "orc_step3_regret_cost.png", "cumulative cost"),
                                ("wall", "orc_step3_regret_wall.png", "compute time after the initial fit (s, one core per run)")):
        fams = [f for f in ("eifn", "pkgfn") if seeds_common(runs, main_keys[f])]
        if not fams:
            continue
        fig, axes = plt.subplots(len(fams), 3, figsize=(11, 3.2 * len(fams)), sharey="row", squeeze=False)
        for i, fam in enumerate(fams):
            seeds = seeds_common(runs, main_keys[fam])
            grid = COST_GRID if axis == "cost" else wall_grid(runs, main_keys[fam], seeds)
            for j, q in enumerate((2, 4, 8)):
                ax = axes[i, j]
                style(ax)
                ks = [(fam, 1, "pending", "saas"), pend(runs, fam, q), (fam, q, "fantasy", "saas")]
                if pend(runs, fam, q) != (fam, q, "pending", "saas") and axis == "cost":
                    ks.append((fam, q, "pending", "saas"))
                s_k = [s for s in seeds if all(s in runs.get(k, {}) for k in ks)]
                draw_curves(ax, runs, fam, ks, styles, s_k, axis, grid)
                if axis == "wall":
                    ax.set_xscale("log")
                ax.set_title(f"{NAMES[fam]}, q = {q} ({len(seeds)} seeds)", fontsize=9, color=TEXT, loc="left")
                if j == 0:
                    ax.set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
                ax.set_xlabel(xlabel, fontsize=8)
        axes[0, 0].legend(fontsize=7, frameon=False, loc="lower left")
        fig.tight_layout()
        FIG.mkdir(exist_ok=True)
        fig.savefig(FIG / fname, dpi=150)
        plt.close(fig)



def _effect_of_q(runs, lines):
    """Effect of q, including the large batches (q = 12, 24: seeds 0-23)."""
    import matplotlib.pyplot as plt

    lines.append("### Effect of q (same total cost)\n")
    qs_all = (1, 2, 4, 8, 12, 24)
    ramp = {1: "#84b9f3", 2: "#519ced", 4: "#257de0", 8: "#1b64be", 12: "#0f4a96", 24: "#0e3d7e"}
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.4), sharey="row")
    for i, fam in enumerate(("eifn", "pkgfn")):
        keys = [(fam, 1, "pending", "saas")] + [k for q in qs_all[1:] for k in (pend(runs, fam, q), (fam, q, "fantasy", "saas"))]
        keys = [k for k in keys if runs.get(k)]
        seeds = seeds_common(runs, keys)
        if not seeds:
            continue
        comparison_table(runs, fam, keys, (fam, 1, "pending", "saas"), seeds, lines,
                         title=f"**{NAMES[fam]}**, every q, {len(seeds)} seeds; reference: q = 1")
        st = {k: (ramp[k[1]], "-" if k[2] == "pending" else "--", 1.8, False) for k in keys}
        pkeys = [k for k in keys if k[2] == "pending"]
        for j, axis in enumerate(("cost", "wall")):
            ax = axes[i, j]
            style(ax)
            grid = COST_GRID if axis == "cost" else wall_grid(runs, pkeys, seeds)
            idx = boot_idx(len(seeds))
            for k in pkeys:
                M = np.array([curve(runs[k][s], fam, grid, axis) for s in seeds])
                m, lo, hi = boot_mean(M, idx)
                ax.plot(grid, m, color=ramp[k[1]], lw=2, label=f"q = {k[1]}")
            if axis == "wall":
                ax.set_xscale("log")
            ax.set_title(f"{NAMES[fam]}, MC pending points ({len(seeds)} seeds)", fontsize=9, color=TEXT, loc="left")
            if j == 0:
                ax.set_ylabel("log10 simple regret\n(mean over seeds)", fontsize=8)
            ax.set_xlabel("cumulative cost" if axis == "cost" else "compute time after the initial fit (s)", fontsize=8)
        axes[i, 0].legend(fontsize=7, frameon=False, loc="lower left", ncol=2)
    fig.tight_layout()
    fig.savefig(FIG / "orc_step3_by_q.png", dpi=150)
    plt.close(fig)



def _controls(runs, lines):
    """The first runs' controls for MC pending points (EIFN), with the corrected runs."""
    import matplotlib.pyplot as plt

    ctrl = [(q, v) for q in (2, 4, 8) for v in ("saas", "saas_tau1e-4", "saas_mc512", "saas_logmax")]
    keys_all = [("eifn", q, "pending", v) for q, v in ctrl] + [("eifn", q, "fantasy", "saas") for q in (2, 4, 8)]
    keys_all = [k for k in keys_all if runs.get(k)]
    seeds = seeds_common(runs, keys_all)
    if seeds and any("_tau" in k[3] or "_mc" in k[3] for k in keys_all):
        lines.append("### Why fantasy models pulled ahead in the first runs: controls for MC pending points (EIFN)\n")
        lines.append("The first runs smoothed qLogEI's max over the q points in output units (temperature tau_max = 0.01), "
                     "which adds up to tau_max log q to the improvement and rewards a candidate close to a pending point. "
                     "Two controls were run on that version: a 100x lower temperature, and 8x more MC samples. The "
                     "corrected version (max in log space, as BoTorch's qLogEI) is the row without a note.\n")
        for q in (2, 4, 8):
            keys = [k for k in keys_all if k[1] == q]
            comparison_table(runs, "eifn", keys, ("eifn", q, "fantasy", "saas"), seeds, lines, mid_cost=1260.0,
                             title=f"q = {q}, {len(seeds)} seeds; reference: fantasy models")
        cst = {}
        for q in (2, 4, 8):
            # same entities, same colors as the main figure: corrected pending blue, fantasy
            # orange, the first runs' pending aqua; the two controls take the next slots
            cst[("eifn", q, "pending", "saas_logmax")] = (BLUE, "-", 2, True)
            cst[("eifn", q, "fantasy", "saas")] = (ORANGE, "--", 2, True)
            cst[("eifn", q, "pending", "saas")] = (AQUA, ":", 1.8, False)
            cst[("eifn", q, "pending", "saas_tau1e-4")] = (YELLOW, "-.", 1.6, False)
            cst[("eifn", q, "pending", "saas_mc512")] = (MAGENTA, (0, (1, 1)), 1.6, False)
        fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), sharey=True)
        for j, q in enumerate((2, 4, 8)):
            ax = axes[j]
            style(ax)
            draw_curves(ax, runs, "eifn", [k for k in keys_all if k[1] == q], cst, seeds, "cost", COST_GRID)
            ax.set_title(f"EIFN, q = {q} ({len(seeds)} seeds)", fontsize=9, color=TEXT, loc="left")
            ax.set_xlabel("cumulative cost", fontsize=8)
            if j == 0:
                ax.set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
        axes[0].legend(fontsize=7, frameon=False, loc="lower left")
        fig.tight_layout()
        fig.savefig(FIG / "orc_step3_controls.png", dpi=150)
        plt.close(fig)


def options_and_saasbo(runs: dict, runs_hd: dict, lines: list[str]) -> None:
    """End-to-end BO at q = 1: options (a)-(d) and a MAP GP (EIFN), and SAAS vs. point
    estimates for both families, on Manu and on the 20-input Manu."""
    import matplotlib.pyplot as plt

    # the same entity colors as the scaling figure: (a) blue, (b) orange, (c) aqua, (d) yellow;
    # the MAP GP takes the next slot, magenta
    colors = {"saas": (BLUE, "-"), "per_sample": (ORANGE, "--"), "moment": (AQUA, "-."),
              "point": (YELLOW, "-"), "map": (MAGENTA, ":")}
    panels = []
    lines.append("## End-to-end BO at q = 1: how the MCMC draws are carried, and SAAS vs. point estimates\n")
    for title, rr in (("Manu (4 inputs)", runs), ("Manu with 8 irrelevant inputs per root node (20 inputs)", runs_hd)):
        for fam in ("eifn", "pkgfn"):
            variants = ["saas", "per_sample", "moment", "point", "map"] if fam == "eifn" else ["saas", "point", "map"]
            keys = [(fam, 1, "pending", v) for v in variants if rr.get((fam, 1, "pending", v))]
            seeds = seeds_common(rr, keys)
            if len(keys) < 2 or not seeds or (fam, 1, "pending", "saas") not in keys:
                continue
            comparison_table(rr, fam, keys, (fam, 1, "pending", "saas"), seeds, lines, mid_cost=MID_COSTS[fam][0],
                             title=f"**{NAMES[fam]}, {title}**, {len(seeds)} seeds; reference: SAAS draws with (a)",
                             labels={(fam, 1, "pending", "saas"): "(a) SAAS draws, aligned"})
            panels.append((title, fam, rr, keys, seeds))
    if not panels:
        return
    n = len(panels)
    cols = 2
    rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(10, 3.4 * rows), squeeze=False)
    for i, (title, fam, rr, keys, seeds) in enumerate(panels):
        ax = axes[i // cols, i % cols]
        style(ax)
        st = {k: (colors[k[3]][0], colors[k[3]][1], 2, k[3] in ("saas", "map", "point")) for k in keys}
        draw_curves(ax, rr, fam, keys, st, seeds, "cost", COST_GRID,
                    labels={(fam, 1, "pending", "saas"): "(a) SAAS draws, aligned"})
        ax.set_title(f"{NAMES[fam]}, {title.split(' (')[0] if 'irrelevant' not in title else 'Manu, 20 inputs'} ({len(seeds)} seeds)",
                     fontsize=9, color=TEXT, loc="left")
        ax.set_xlabel("cumulative cost", fontsize=8)
        ax.set_ylabel("log10 simple regret\n(mean over seeds, 95% CI)", fontsize=8)
        # pKGFN's curves end at the bottom left of the panel, so its legend goes top right
        ax.legend(fontsize=7, frameon=False, loc="lower left" if fam == "eifn" else "upper right")
    for j in range(n, rows * cols):
        axes[j // cols, j % cols].axis("off")
    fig.tight_layout()
    fig.savefig(FIG / "orc_bo_options_saasbo.png", dpi=150)
    plt.close(fig)


def targets(runs: dict, lines: list[str], fam: str = "pkgfn", target: float = 1e-3) -> None:
    """Share of seeds whose regret is at most ``target`` at each checkpoint, and the cost and
    compute time at which each run first gets there. On Manu, pKGFN's recommendation often
    stops at regret 5.1e-4: its posterior mean puts x4 on the bound (-1) where the optimum
    has x4 = -0.955, so below about 5e-4 the regret mostly records whether a run found the
    optimum's basin."""
    keys = [(fam, 1, "pending", "saas")] + [k for q in (2, 4, 8, 12, 24) for k in (pend(runs, fam, q), (fam, q, "fantasy", "saas"))]
    keys = [k for k in keys if runs.get(k)]
    if not keys:
        return
    costs = [560.0, 840.0, 1120.0, 1400.0, 1680.0, 1960.0, 2240.0]
    lines.append(f"### {NAMES[fam]}: how soon each method gets within {target:g} of the optimum\n")
    lines.append("| q | method | seeds | share of seeds at regret <= " + f"{target:g}" + " at cost " + ", ".join(f"{c:.0f}" for c in costs)
                 + " | median cost to get there | median compute time to get there, s |")
    lines.append("|---|---|---|---|---|---|")
    for k in keys:
        rs = list(runs[k].values())
        share = []
        for c in costs:
            v = np.array([curve(r, fam, np.array([c]), "cost")[0] for r in rs])
            share.append(np.mean(v <= math.log10(target) + 1e-12))
        first_c, first_t = [], []
        for r in rs:
            h = r["history"]
            hit = [e for e in h if e["regret_recommended" if fam == "pkgfn" else "regret_best_observed"] <= target]
            first_c.append(hit[0]["cost"] if hit else np.inf)
            first_t.append(hit[0]["wall"] - h[0]["wall"] if hit else np.inf)
        mc, mt = np.median(first_c), np.median(first_t)
        lines.append(f"| {k[1]} | {label_of(k)} | {len(rs)} | " + " / ".join(f"{x:.2f}" for x in share)
                     + f" | {'> 2240' if not np.isfinite(mc) else f'{mc:.0f}'} | {'never' if not np.isfinite(mt) else f'{mt:.0f}'} |")
    lines.append("")


def pkgfn_nodes(runs: dict, lines: list[str]) -> None:
    keys = [k for k in runs if k[0] == "pkgfn" and k[3] == "saas"]
    if not keys:
        return
    lines.append("### pKGFN: where the evaluations went\n")
    lines.append("| q | method | seeds | evaluations per run | share at node 0 / 1 / 2 / 3 (costs 5 / 10 / 10 / 45) | runs stopped by the time cap |")
    lines.append("|---|---|---|---|---|---|")
    for k in sorted(keys, key=lambda k: (k[1], k[2])):
        rs = list(runs[k].values())
        counts = np.zeros(4)
        for r in rs:
            for e in hist(r)[1:]:
                for c in e.get("chosen", []):
                    counts[c["node"]] += 1
        share = counts / max(1, counts.sum())
        lines.append(f"| {k[1]} | {label_of(k)} | {len(rs)} | {counts.sum() / max(1, len(rs)):.0f} | "
                     + " / ".join(f"{x:.2f}" for x in share) + f" | {sum(bool(r.get('truncated')) for r in rs)} |")
    lines.append("")


# ---------------------------------------------------------------------------
# Scaling
# ---------------------------------------------------------------------------


def scaling(lines: list[str]) -> None:
    import matplotlib.pyplot as plt

    rows = []
    for p in sorted((RES / "scaling").glob("scaling_M*.jsonl")):
        rows += [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()]
    if not rows:
        return
    modes = [("aligned", "(a) aligned", BLUE), ("per_sample", "(b) per MC sample", ORANGE),
             ("moment", "(c) moment-matched", AQUA), ("point", "(d) point estimate", YELLOW),
             ("outer", "(e) outer product", MAGENTA)]
    Ms = sorted({r["M"] for r in rows})
    Ks = sorted({r["K"] for r in rows})
    get = {(r["mode"], r["K"], r["M"]): r for r in rows}
    lines.append("## Scaling: one network qLogEI forward + backward (32 candidates, 128 base samples, one thread)\n")
    lines.append("Seconds and peak memory increase (GB) per cell; `oom` = failed under the cap, `skip` = more than 2^15 configurations.\n")
    lines.append("| M | K | " + " | ".join(m[1] for m in modes) + " |")
    lines.append("|---|---|" + "---|" * len(modes))
    for M in Ms:
        for K in Ks:
            cells = []
            for mode, _, _ in modes:
                r = get.get((mode, K, M))
                if r is None:
                    cells.append("")
                elif "seconds" in r:
                    cells.append(f"{r['seconds']:.3g} s, {r['peak_rss_increase_mb'] / 1024:.2g} GB")
                elif "skipped" in r:
                    cells.append(f"skip ({r['configs']:.0e})")
                else:
                    cells.append("oom" if ("exit" in r.get("failed", "") or "memory" in r.get("failed", "").lower()) else r.get("failed", "")[:20])
            lines.append(f"| {M} | {K} | " + " | ".join(cells) + " |")
    lines.append("")
    # columns: against M for K = 2 (where (e) fits up to M = 64) and K = 6, and against K for M = 8
    panels = [("M", 2), ("M", max(Ks)), ("K", 8)]
    fig, axes = plt.subplots(2, 3, figsize=(13, 7))
    for col, (xvar, fixed) in enumerate(panels):
        for row, (field, ylabel) in enumerate((("seconds", "seconds per forward + backward"),
                                               ("peak_rss_increase_mb", "peak memory increase (GB)"))):
            ax = axes[row, col]
            style(ax)
            for mode, label, color in modes:
                xs = Ms if xvar == "M" else Ks
                key = (lambda x: (mode, fixed, x)) if xvar == "M" else (lambda x: (mode, x, fixed))
                pts = [(x, get[key(x)][field]) for x in xs if key(x) in get and field in get[key(x)]]
                if not pts:
                    continue
                x, y = zip(*pts)
                y = np.array(y) / (1024 if field != "seconds" else 1)
                ax.plot(x, y, color=color, lw=2, marker="o", ms=4, label=label)
                failed = [xx for xx in xs if key(xx) in get and field not in get[key(xx)]]
                if mode == "outer" and failed:
                    ax.annotate(f"(e) fails or is skipped from {xvar} = {failed[0]}", xy=(0.02, 0.97),
                                xycoords="axes fraction", fontsize=7, color=TEXT2, va="top")
            if xvar == "M":
                ax.set_xscale("log", base=2)
                ax.set_title(f"chain of K = {fixed} nodes, against draws M", fontsize=9, color=TEXT, loc="left")
            else:
                ax.set_xticks(Ks)
                ax.set_title(f"M = {fixed} draws per node, against chain length K", fontsize=9, color=TEXT, loc="left")
            ax.set_yscale("log")
            ax.set_ylabel(ylabel, fontsize=8)
            if row == 1:
                ax.set_xlabel("MCMC draws per node, M" if xvar == "M" else "nodes in the chain, K", fontsize=8)
    axes[0, 0].legend(fontsize=7, frameon=False, loc="center left")
    fig.tight_layout()
    fig.savefig(FIG / "orc_scaling.png", dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Wilson et al. check
# ---------------------------------------------------------------------------


def wilson(lines: list[str]) -> None:
    import matplotlib.pyplot as plt

    disc = [json.loads(p.read_text()) for p in sorted((RES / "wilson").glob("discrete_seed*.json"))]
    cont = [json.loads(p.read_text()) for p in sorted((RES / "wilson_logmax").glob("continuous_seed*.json"))]
    cont_old = [json.loads(p.read_text()) for p in sorted((RES / "wilson").glob("continuous_seed*.json"))]
    if not cont:  # the corrected acquisition's runs are not in yet
        cont, cont_old = cont_old, []
    if not disc and not cont:
        return
    bound = 1 - 1 / math.e
    lines.append("## Greedy vs. joint batches (Wilson, Hutter and Deisenroth 2018)\n")
    D = defaultdict(list)
    for d in disc:
        for r in d["records"]:
            if r["ratio"] is not None:
                D[r["q"]].append(r)
    if D:
        lines.append(f"Discrete and exact: {len(disc)} seeds, joint network samples at a fixed candidate set "
                     "(512 paths x 8 configurations), greedy computed exactly and the best batch by enumerating every subset.\n")
        lines.append("| q | candidates | seeds | greedy / best batch: min, median | greedy found the best batch | below 1 - 1/e |")
        lines.append("|---|---|---|---|---|---|")
        for q in sorted(D):
            r = np.array([x["ratio"] for x in D[q]])
            same = sum(x["same_set"] or abs(x["ratio"] - 1) < 1e-12 for x in D[q])
            lines.append(f"| {q} | {D[q][0]['n_cand']} | {len(r)} | {r.min():.4f}, {np.median(r):.4f} | {same} of {len(r)} | {(r < bound).sum()} |")
        lines.append("")
    C, Rs = _wilson_cont_table(cont, lines, f"Continuous, with BoTorch's optimizer: {len(cont)} seeds. Ratio of the greedy "
                               "batch's qEI to the best batch any run found for that seed and q (greedy or joint, any number "
                               "of restarts), scored with 4096 fresh QMC samples.\n")
    if cont_old:
        _wilson_cont_table(cont_old, lines, f"The same with the first runs' qLogEI (max over q smoothed in output units), "
                           f"{len(cont_old)} seeds:\n")
    _wilson_figure(D, C, Rs, bound)


def _wilson_cont_table(cont, lines, title):
    bound = 1 - 1 / math.e
    C = defaultdict(lambda: defaultdict(list))
    Rs = []
    for c in cont:
        Rs = c["settings"]["restarts"]
        for r in c["records"]:
            for R in Rs:
                C[r["q"]][R].append(r[f"R{R}"])
    if C:
        lines.append(title)
        lines.append("| q | restarts | greedy / best: min, median | greedy below 1 - 1/e | joint (same restarts) / best: median | greedy beats joint | greedy s | joint s |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for q in sorted(C):
            for R in Rs:
                xs = C[q][R]
                g = np.array([x["ratio_to_best_any"] for x in xs if x["ratio_to_best_any"] is not None])
                best = np.array([x["greedy"] / x["ratio_to_best_any"] for x in xs if x["ratio_to_best_any"]])
                j = np.array([max(x["joint"], 0.0) for x in xs if x["ratio_to_best_any"]]) / best
                beats = sum(x["greedy"] > x["joint"] for x in xs)
                lines.append(f"| {q} | {R} | {g.min():.3f}, {np.median(g):.3f} | {(g < bound).sum()} of {len(g)} | {np.median(j):.3f} | "
                             f"{beats} of {len(xs)} | {np.mean([x['greedy_seconds'] for x in xs]):.1f} | {np.mean([x['joint_seconds'] for x in xs]):.1f} |")
        lines.append("")
    return C, Rs


def _wilson_figure(D, C, Rs, bound):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1, 2]})
    ax = axes[0]
    style(ax)
    for i, q in enumerate(sorted(D)):
        r = np.array([x["ratio"] for x in D[q]])
        jitter = (RNG.random(len(r)) - 0.5) * 0.25
        ax.scatter(i + jitter, r, s=14, color=BLUE, edgecolor="white", lw=0.5, zorder=3)
    ax.axhline(bound, color=TEXT2, lw=1, ls=":")
    ax.text(-0.4, bound + 0.01, "1 - 1/e", fontsize=7, color=TEXT2)
    ax.set_xticks(range(len(D)), [f"q = {q}" for q in sorted(D)])
    ax.set_ylim(min(0.55, bound - 0.05), 1.02)
    ax.set_title("discrete, exact: greedy / best batch", fontsize=9, color=TEXT, loc="left")
    ax = axes[1]
    style(ax)
    cols = {R: c for R, c in zip(Rs, ["#84b9f3", "#257de0", "#0e3d7e"])}  # ordinal: a light-to-dark blue ramp
    for i, q in enumerate(sorted(C)):
        for j, R in enumerate(Rs):
            g = np.array([x["ratio_to_best_any"] for x in C[q][R] if x["ratio_to_best_any"] is not None])
            pos = i * (len(Rs) + 1) + j
            jitter = (RNG.random(len(g)) - 0.5) * 0.5
            ax.scatter(pos + jitter, g, s=14, color=cols[R], edgecolor="white", lw=0.5, zorder=3,
                       label=f"{R} restarts" if i == 0 else None)
    ax.axhline(bound, color=TEXT2, lw=1, ls=":")
    ax.set_xticks([i * (len(Rs) + 1) + (len(Rs) - 1) / 2 for i in range(len(C))], [f"q = {q}" for q in sorted(C)])
    ax.set_ylim(min(0.55, bound - 0.05), 1.02)
    ax.set_title("BoTorch greedy (MC pending points) / best batch found", fontsize=9, color=TEXT, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "orc_wilson.png", dpi=150)
    plt.close(fig)


def wilson_in_loop(runs: dict, lines: list[str]) -> None:
    for variant, note in (("saas_logmax", ""), ("saas", " The first runs (max over q smoothed in output units):")):
        if any(runs.get(("eifn", q, "pending", variant)) for q in (2, 4, 8)):
            _wilson_in_loop(runs, lines, variant, note)


def _wilson_in_loop(runs: dict, lines: list[str], variant: str, note: str) -> None:
    """The greedy-vs-joint check recorded inside the EIFN step 3 runs (MC pending points,
    every batch): BoTorch's sequential greedy batch against a joint optimization of all q
    points (4 restarts from random starts, and one started from the greedy batch), all
    scored with the same 1024 QMC samples."""
    bound = 1 - 1 / math.e
    rows = []
    for q in (2, 4, 8):
        k = ("eifn", q, "pending", variant)
        recs = [(s, b, w) for s, r in runs.get(k, {}).items() for b, w in enumerate(r.get("wilson", []), start=1)]
        if not recs:
            continue
        ratio = np.array([w["ratio"] for _, _, w in recs if w.get("ratio") is not None])
        below = [(s, b, w) for s, b, w in recs if w.get("ratio") is not None and w["ratio"] < bound]
        missed = sum(w["qei_joint"] > q * w["ei_first"] for _, _, w in below)
        from_greedy = np.array([w["qei_joint_from_greedy"] >= w["qei_joint_random_starts"] for _, _, w in recs])
        first = sum(1 for _, b, w in below if b == 1)
        n_first = sum(1 for _, b, _ in recs if b == 1)
        qei_below = np.median([w["qei_joint"] for _, _, w in below]) if below else float("nan")
        qei_all = np.median([w["qei_joint"] for _, _, w in recs])
        rows.append(f"| {q} | {len(recs)} ({len(runs[k])} seeds) | {np.min(ratio):.3f}, {np.median(ratio):.3f} | "
                    f"{(ratio >= 1 - 1e-9).mean():.2f} | {len(below)} | {first} of {n_first} | "
                    f"{qei_below:.1e} vs {qei_all:.1e} | {missed} of {len(below)} | {from_greedy.mean():.2f} |")
    if rows:
        lines.append("In the loop (EIFN step 3, MC pending points, every batch):" + note + " greedy batch over the best of a "
                     "joint optimization from 4 random starts and one started from the greedy batch, same 1024 QMC samples.\n")
        lines.append("| q | batches | greedy / joint: min, median | greedy at least as good | greedy below 1 - 1/e "
                     "| of those in the first batch | median joint qEI: below the bound vs. all | "
                     "below the bound with joint qEI > q x greedy's first-point EI (greedy's first step missed a "
                     "better point) | joint run from the greedy batch was the better joint |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        lines += rows
        lines.append("")


def batch_check(lines: list[str]) -> None:
    """Same-state batches (``batch_check.py``): the first runs' MC-pending batch, the corrected
    MC-pending batch, the fantasy batch and corrected MC pending with 16 restarts, each scored
    by its qEI on the SAAS network with the same 4096 QMC samples."""
    recs = [json.loads(p.read_text()) for p in sorted((RES / "batch_check").glob("q*_seed*.json"))]
    if not recs:
        return
    lines.append("### Same state, four batches: which finds the higher qEI? (EIFN, `batch_check.py`)\n")
    lines.append("At two states of each seed's first MC-pending run (before batch 1, and after 16 full evaluations), "
                 "with that run's node models rebuilt exactly: the batch the run chose (max over q smoothed in output "
                 "units), the corrected MC-pending batch, the fantasy batch (same settings and seed), and corrected MC "
                 "pending with 16 restarts and 512 raw samples (4x). Every batch is scored by its qEI on the SAAS network "
                 "with the same 4096 QMC samples. Ratios are geometric means over seeds with 95% bootstrap intervals.\n")
    lines.append("| q | state | seeds | qEI of the fantasy batch, median | first runs' pending / fantasy | corrected pending / fantasy "
                 "| corrected pending, 16 restarts / fantasy | corrected pending at least as good as fantasy | "
                 "seconds per batch: corrected pending, fantasy, corrected pending with 16 restarts |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for q in sorted({r["q"] for r in recs}):
        for si, state in enumerate(("before batch 1", "after 16 evaluations")):
            rows = [r["states"][si] for r in recs if r["q"] == q and len(r["states"]) > si]
            if not rows:
                continue
            idx = boot_idx(len(rows))
            f = np.array([x["fantasy"]["qei"] for x in rows])
            cells = []
            for name in ("old_pending", "pending", "pending_r16"):
                v = np.array([x[name]["qei"] for x in rows])
                d = np.log10(np.maximum(v, 1e-300)) - np.log10(np.maximum(f, 1e-300))
                m, lo, hi = boot_ci(d, idx)
                cells.append(f"{10 ** m:.2f} [{10 ** lo:.2f}, {10 ** hi:.2f}]")
            pv = np.array([x["pending"]["qei"] for x in rows])
            secs = [np.mean([x[n]["seconds"] for x in rows]) for n in ("pending", "fantasy", "pending_r16")]
            lines.append(f"| {q} | {state} | {len(rows)} | {np.median(f):.2e} | {cells[0]} | {cells[1]} | {cells[2]} | "
                         f"{int((pv >= f * (1 - 1e-9)).sum())} of {len(rows)} | {secs[0]:.0f}, {secs[1]:.0f}, {secs[2]:.0f} |")
    lines.append("")
    lines.append("How close the points of each batch are: batches with two points within 0.05 of each other (inputs in "
                 "[-1, 1]^4), and the median over seeds of the closest pair's distance.\n")
    lines.append("| q | state | first runs' pending | corrected pending | fantasy | corrected pending, 16 restarts |")
    lines.append("|---|---|---|---|---|---|")
    for q in sorted({r["q"] for r in recs}):
        for si, state in enumerate(("before batch 1", "after 16 evaluations")):
            rows = [r["states"][si] for r in recs if r["q"] == q and len(r["states"]) > si]
            cells = []
            for name in ("old_pending", "pending", "fantasy", "pending_r16"):
                mins = []
                for x in rows:
                    Xb = np.array(x[name]["X"])
                    D = np.linalg.norm(Xb[:, None] - Xb[None], axis=-1)[np.triu_indices(len(Xb), 1)]
                    mins.append(D.min())
                mins = np.array(mins)
                cells.append(f"{int((mins < 0.05).sum())} of {len(mins)}, {np.median(mins):.2f}")
            lines.append(f"| {q} | {state} | " + " | ".join(cells) + " |")
    lines.append("")


def grad_check(lines: list[str]) -> None:
    """``grad_check.py``: gradients and L-BFGS-B moves for the second point at the late state,
    and two more corrected MC-pending batches (512 MC samples; local starts), compared with
    ``batch_check.py``'s fantasy batch at the same state and with the same 4096 samples."""
    recs = [json.loads(p.read_text()) for p in sorted((RES / "grad_check2").glob("q*_seed*.json"))]
    bc = {(r["q"], r["seed"]): r for r in (json.loads(p.read_text()) for p in sorted((RES / "batch_check").glob("q*_seed*.json")))}
    if not recs:
        return
    lines.append("### Why corrected MC pending points fall behind late: gradients, MC samples and starting points (`grad_check.py`)\n")
    lines.append("Same late state as above. Second point, with x1 the shared first point: the largest gradient component of "
                 "each acquisition at 128 Sobol points, and L-BFGS-B from the best 4 of them (how far it moves). Then two more "
                 "corrected MC-pending batches, scored against the fantasy batch with the same 4096 samples: 512 MC samples "
                 "instead of 64, and raw samples that add points near the 4 best observations and the pending points.\n")
    lines.append("| q | seeds | raw points with gradient < 1e-3: pending, fantasy | median L-BFGS-B move: pending, fantasy | "
                 "second point, qEI([x1, x2]) pending / fantasy: median ratio; seeds where pending >= fantasy | "
                 "batch qEI / fantasy batch: corrected pending | "
                 "512 MC samples | local starts | seconds per batch: 512 MC samples, local starts |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for q in sorted({r["q"] for r in recs}):
        rs = [r for r in recs if r["q"] == q and (q, r["seed"]) in bc]
        if not rs:
            continue
        idx = boot_idx(len(rs))
        gp = np.mean([r["pending"]["frac_grad_below_1e-3"] for r in rs])
        gf = np.mean([r["fantasy"]["frac_grad_below_1e-3"] for r in rs])
        mp = np.median([np.median(r["pending"]["climb"]["moved"]) for r in rs])
        mf = np.median([np.median(r["fantasy"]["climb"]["moved"]) for r in rs])

        def ratio(a, b):
            d = np.log10(np.maximum(np.array(a), 1e-300)) - np.log10(np.maximum(np.array(b), 1e-300))
            m, lo, hi = boot_ci(d, idx)
            return f"{10 ** m:.2f} [{10 ** lo:.2f}, {10 ** hi:.2f}]"

        late = [bc[(q, r["seed"])]["states"][1] for r in rs]
        f = [x["fantasy"]["qei"] for x in late]
        pp = np.array([r["pending"]["qei_pair"] for r in rs])
        pf = np.array([r["fantasy"]["qei_pair"] for r in rs])
        # a pair's qEI can be exactly 0 with 4096 samples late in a run, so no geometric mean here
        rp = np.where(pf > 0, pp / np.where(pf > 0, pf, 1.0), np.where(pp > 0, np.inf, 1.0))
        cells = [f"{np.median(rp):.2f}; {int((pp >= pf).sum())} of {len(rs)}",
                 ratio([x["pending"]["qei"] for x in late], f),
                 ratio([r["pending_mc512"]["qei"] for r in rs], f),
                 ratio([r["pending_local"]["qei"] for r in rs], f)]
        lines.append(f"| {q} | {len(rs)} | {gp:.2f}, {gf:.2f} | {mp:.2f}, {mf:.2f} | " + " | ".join(cells)
                     + f" | {np.mean([r['pending_mc512']['seconds'] for r in rs]):.0f}, "
                       f"{np.mean([r['pending_local']['seconds'] for r in rs]):.0f} |")
    lines.append("")


def equivalence(runs: dict, lines: list[str]) -> None:
    """Tower-property check recorded on the first batch of every EIFN fantasy run: over 128
    Sobol points x, qEI([x, x_p]) on the SAAS network minus EI(x) on the fantasy networks
    conditioned on x_p should be the constant EI(x_p). A high correlation and a small spread
    of the difference (relative to the spread of qEI itself) mean the two batch methods are
    optimizing the same function, up to Monte Carlo noise."""
    rows = []
    for q in (2, 4, 8, 12, 24):
        es = [e for r in runs.get(("eifn", q, "fantasy", "saas"), {}).values() for e in r.get("equivalence", [])]
        if not es:
            continue
        corr = np.array([e["equiv_corr"] for e in es])
        rel_sd = np.array([e["equiv_diff_sd"] / max(e["equiv_joint_sd"], 1e-12) for e in es])
        off = np.array([(e["equiv_diff_mean"] - e["equiv_ei_pending"]) / max(e["equiv_ei_pending"], 1e-12) for e in es])
        rows.append(f"| {q} | {len(es)} | {np.median(corr):.3f} [{np.min(corr):.3f}, {np.max(corr):.3f}] | "
                    f"{np.median(rel_sd):.2f} | {np.median(off):+.3f} |")
    if rows:
        lines.append("### Do MC pending points and fantasy models optimize the same function? (EIFN, first batch)\n")
        lines.append("Over 128 Sobol points x: qEI([x, x_p]) on the SAAS network (512 joint samples) against EI(x) "
                     "averaged over the fantasy networks conditioned on x_p (8 fantasies). The tower property says the "
                     "difference is the constant EI(x_p).\n")
        lines.append("| q | runs | correlation: median [min, max] | spread of the difference / spread of qEI | "
                     "(mean difference - EI(x_p)) / EI(x_p), median |")
        lines.append("|---|---|---|---|---|")
        lines += rows
        lines.append("")


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("part", choices=["all", "step3", "scaling", "wilson"], nargs="?", default="all")
    args = a.parse_args()
    FIG.mkdir(exist_ok=True)
    lines = ["# ORC results tables (issue 343)\n", "Generated by `analyze.py` from the files in `results/`.\n"]
    if args.part in ("all", "step3"):
        runs = load_step3(RES / "step3")
        runs_hd = load_step3(RES / "step3_hd8")
        step3(runs, lines)
        targets(runs, lines)
        pkgfn_nodes(load_step3(RES / "step3", refined_only=False), lines)
        options_and_saasbo(runs, runs_hd, lines)
        equivalence(runs, lines)
        batch_check(lines)
        grad_check(lines)
    if args.part in ("all", "scaling"):
        scaling(lines)
    if args.part in ("all", "wilson"):
        wilson(lines)
        wilson_in_loop(load_step3(RES / "step3"), lines)
    (RES / "tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
