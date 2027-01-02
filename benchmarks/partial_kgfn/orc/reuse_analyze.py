"""Analysis of PR 468's EIFN arms that reuse powder (``reuse_eifn.py``) against pKGFN at equal cost.

**Fixed before the 48-seed arrays were submitted** (this file's first commit), so the main
comparison and how it is read don't depend on the results.

Reads the reuse arms (``results_reuse/reuse/q1/{reuse,choice}_seed*.json``), issue 464's stored
arms (``pkgfn_analyze.arms()``: pKGFN (a) and (d) to the full budget, EIFN with
``sample_around_best`` and C's EIFN runs) and random search with whole passes (``results_random``,
``search_analyze.load_random``), and writes ``results_reuse/tables.md``, ``results_reuse/summary.json``
and ``figures/reuse_eifn_regret.png``.

**Equal spend.** Every arm starts from the same 16-point design; the budget is the spend after it,
in full-evaluation equivalents of 1051: a reuse evaluation (750) is 0.71 of one, so 24 of them are
33 reuse evaluations (``pkgfn_analyze.value_at``: the regret of the last evaluation or step whose
cumulative cost is within ``n`` x 1051 past the design). Statistics are ``pkgfn_analyze``'s: log10
regret floored at 1e-6, paired per-seed differences, 95% percentile bootstrap intervals over seeds
(2,000 resamples), two-sided sign-flip p-values.

**Main comparison:** pKGFN (a) minus EIFN reuse only, the refined recommendation, each seed's mean
of the difference over the budgets 12, 13, ..., 24 (the audit's band, ``range(12, 25)``), then the
mean over the 48 seeds. Read as follows (fixed in advance):

- interval below 0: pKGFN's lead survives powder reuse, so partial evaluations pay off beyond not
  re-making the powder; the share of the lead left is this mean over the same band mean against
  EIFN with ``sample_around_best`` (-0.24 [-0.37, -0.11] in ``orc/RESULTS.md``);
- interval spanning 0: these 48 seeds don't show a lead beyond reusing powder;
- interval above 0: EIFN that reuses powder does better than pKGFN.

Everything else is secondary: the same band mean for pKGFN (d), for the ``choice`` arm and on C's
rule; the paired differences at 2, 4, 8, 12, 16, 20 and 24 on both scores against pKGFN (a) and
(d), both stored EIFN arms and random search; and how the arms use powders.

Run from the repo root::

    python -m benchmarks.partial_kgfn.orc.reuse_analyze
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from benchmarks.partial_kgfn.extras import mcmc_holm as H  # noqa: E402
from benchmarks.partial_kgfn.orc import analyze as A  # noqa: E402
from benchmarks.partial_kgfn.orc import pkgfn_analyze as PA  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = HERE / "results_reuse"
RUNS = RES / "reuse" / "q1"
RANDOM = HERE / "results_random" / "random" / "q1"
FIG = HERE / "figures"
BAND = range(12, 25)  # the main comparison's budgets (full-evaluation equivalents past the design)
KEYS = (("regret_refined", "refined"), ("regret_recommended", "C's rule"))
LABELS = {"pkgfn_long": "pKGFN (a)", "pkgfn_d_long": "pKGFN (d)", "eifn_sab": "EIFN, sample_around_best",
          "eifn_c": "EIFN, C's runs", "random": "Random, whole passes", "reuse": "EIFN, reuse only",
          "choice": "EIFN, reuse or new"}
# the repo's validated categorical slots in their fixed order (analyze.py), so each stored arm keeps
# the color of pkgfn_analyze's figure; the new arms take the next two slots, random search gray
COLORS = {"pkgfn_long": A.BLUE, "eifn_sab": A.ORANGE, "pkgfn_d_long": A.AQUA, "eifn_c": A.YELLOW,
          "reuse": A.MAGENTA, "choice": A.GREEN, "random": A.GRAY}
DASH = {"pkgfn_long": "-", "pkgfn_d_long": "-", "eifn_sab": "--", "eifn_c": "--", "reuse": "-.", "choice": "-.",
        "random": ":"}
# (first, second): first minus second, negative favors the first
MAIN = ("pkgfn_long", "reuse")
BAND_ROWS = [MAIN, ("pkgfn_long", "choice"), ("pkgfn_d_long", "reuse"), ("pkgfn_d_long", "choice"),
             ("pkgfn_long", "eifn_sab"), ("reuse", "eifn_sab"), ("choice", "eifn_sab"), ("reuse", "choice"),
             ("reuse", "random")]
AT_ROWS = [("pkgfn_long", "reuse"), ("pkgfn_d_long", "reuse"), ("reuse", "eifn_sab"), ("reuse", "eifn_c"),
           ("reuse", "random"), ("pkgfn_long", "choice"), ("pkgfn_d_long", "choice"), ("choice", "eifn_sab"),
           ("choice", "eifn_c"), ("choice", "random"), ("reuse", "choice")]


def load_arm(name: str, folder: Path | None = None) -> dict[int, dict]:
    """``{name}_seed{S}.json`` (or ``.json.gz``), not the steps files."""
    folder = RUNS if folder is None else folder
    out = {}
    for f in sorted(folder.glob(f"{name}_seed*.json*")):
        if f.name.endswith(".steps.jsonl") or f.name.endswith(".steps.jsonl.gz"):
            continue
        seed = int(f.name.split(".json")[0].rsplit("_seed", 1)[1])
        out[seed] = json.loads(gzip.decompress(f.read_bytes()) if f.suffix == ".gz" else f.read_text())
    return out


def arms() -> dict[str, dict[int, dict]]:
    st = PA.arms()
    A_ = {k: st[k] for k in ("pkgfn_long", "pkgfn_d_long", "eifn_sab", "eifn_c")}
    A_["random"] = {int(f.stem.rsplit("_seed", 1)[1]): json.loads(f.read_text())
                    for f in sorted(RANDOM.glob("full_seed*.json"))}
    for arm in ("reuse", "choice"):
        A_[arm] = load_arm(arm)
    return A_


def has(runs: dict, key: str) -> bool:
    return bool(runs) and key in next(iter(runs.values()))["history"][0]


def band(a: dict, b: dict, key_a: str, key_b: str, rng=BAND) -> dict:
    """Each seed's mean of (first minus second) over the budgets ``rng``, then over seeds."""
    seeds = sorted(set(a) & set(b))
    d = []
    for s in seeds:
        v = np.array([PA.value_at(a[s], n, key_a) - PA.value_at(b[s], n, key_b) for n in rng])
        d.append(np.nanmean(v) if (~np.isnan(v)).any() else np.nan)
    d = np.array(d)
    ok = ~np.isnan(d)
    d, seeds = d[ok], [s for s, o in zip(seeds, ok) if o]
    if len(d) == 0:
        return {"n": 0}
    m, lo, hi = A.boot_ci(d, A.boot_idx(len(d)))
    return {"n": len(d), "mean": m, "lo": lo, "hi": hi, "p": H.sign_flip_p(d), "ratio": 10 ** (-m),
            "a_better": int((d < 0).sum()), "b_better": int((d > 0).sum()), "d": d.tolist(), "seeds": seeds}


def fmt(c: dict) -> str:
    if not c.get("n"):
        return "n/a"
    return (f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}], p {PA.fmt_p(c['p'])}, "
            f"{c['a_better']}/{c['b_better']} of {c['n']}")


def powder_use(runs: dict) -> dict:
    """How a reuse arm uses powders: distinct powders printed per run, the share of evaluations on
    the run's most used powder, and new powders made (``choice``), overall and by third of the budget."""
    if not runs:
        return {}
    distinct, top, new, n_eval, by_third = [], [], [], [], {t: [0, 0] for t in PA.THIRDS}
    for r in runs.values():
        steps = r["steps"]
        pw = [s["powder"] for s in steps]
        distinct.append(len(set(pw)))
        top.append(max(pw.count(p) for p in set(pw)) / len(pw))
        new.append(sum(s["kind"] == "new" for s in steps))
        n_eval.append(len(steps))
        for e, s in zip(r["history"][1:], steps):
            x = e["cost"] / PA.own_full(r) - PA.N_INIT
            for t in PA.THIRDS:
                if t[0] < x <= t[1] + 1e-9:
                    by_third[t][0] += s["kind"] == "new"
                    by_third[t][1] += 1
    q = lambda v: [float(np.median(v)), float(min(v)), float(max(v)), float(np.mean(v))]  # noqa: E731
    return {"runs": len(runs), "evaluations": q(n_eval), "distinct_powders": q(distinct),
            "top_powder_share": q(top), "new_powders": q(new), "new_total": int(sum(new)),
            "evaluations_total": int(sum(n_eval)),
            "new_share_by_third": {f"{a}-{b}": (v[0] / v[1] if v[1] else None, v[1]) for (a, b), v in by_third.items()}}


def compute(runs: dict) -> dict:
    if not runs:
        return {}
    acq = [e["acq_seconds"] for r in runs.values() for e in r["history"][1:]]
    fit = [e["fit_seconds"] for r in runs.values() for e in r["history"][1:]]
    tot = [r["total_seconds"] for r in runs.values() if "total_seconds" in r]
    rss = [r["peak_rss_mb"] for r in runs.values() if "peak_rss_mb" in r]
    q = lambda v: [float(np.median(v)), float(np.max(v))] if v else None  # noqa: E731
    return {"acq_seconds": q(acq), "fit_seconds": q(fit), "total_seconds": q(tot), "peak_rss_mb": q(rss)}


def tables(A_: dict, summary: dict) -> list[str]:
    n = {k: len(v) for k, v in A_.items()}
    summary["n"] = n
    L = ["# PR 468: EIFN that reuses powder, against pKGFN at equal cost", "",
         "Written by `orc/reuse_analyze.py`. Seeds per arm: " + ", ".join(f"{LABELS[k]} {v}" for k, v in n.items()) + ".",
         "Budgets are the spend after the 16-point design in full-evaluation equivalents of 1051; a reuse "
         "evaluation costs 750. d = log10 regret, first minus second (negative favors the first): mean [95% "
         "bootstrap interval], sign-flip p, seeds on which each arm is lower.", ""]
    L += ["## Seeds with a value at each budget", "", "| arm | " + " | ".join(str(b) for b in PA.BUDGETS) + " |",
          "|---" * (len(PA.BUDGETS) + 1) + "|"]
    for arm, runs in A_.items():
        for key, kname in KEYS:
            if not has(runs, key):
                continue
            cnt = [int(sum(~np.isnan(PA.value_at(r, b, key)) for r in runs.values())) for b in PA.BUDGETS]
            L.append(f"| {LABELS[arm]}, {kname} | " + " | ".join(str(c) for c in cnt) + " |")
    summary["main"] = {}
    m = band(A_[MAIN[0]], A_[MAIN[1]], "regret_refined", "regret_refined")
    ref = band(A_["pkgfn_long"], A_["eifn_sab"], "regret_refined", "regret_refined")
    summary["main"] = {"pkgfn_minus_reuse": m, "pkgfn_minus_eifn_sab": ref}
    L += ["", "## Main comparison (fixed before the runs)", "",
          "pKGFN (a) minus EIFN reuse only, refined recommendation, each seed's mean over budgets 12 to 24:", "",
          f"**{fmt(m)}**" + (f" ({m['ratio']:.2f}x)" if m.get("n") else ""), ""]
    if m.get("n") and ref.get("n"):
        share = m["mean"] / ref["mean"] if ref["mean"] else float("nan")
        summary["main"]["share_of_lead_left"] = share
        L += [f"Against EIFN with `sample_around_best` on the same score and band: {fmt(ref)} ({ref['ratio']:.2f}x). "
              f"Share of that lead left against reuse only: {100 * share:.0f}%.", ""]
    L += ["## Each seed's mean over budgets 12 to 24", "", "| first - second | refined | C's rule |", "|---|---|---|"]
    summary["band"] = {}
    for a, b in BAND_ROWS + [("pkgfn_long", "eifn_c"), ("reuse", "eifn_c"), ("choice", "eifn_c")]:
        cells = []
        for key, kname in KEYS:
            if not (has(A_[a], key) and has(A_[b], key)):
                cells.append("n/a")
                continue
            c = band(A_[a], A_[b], key, key)
            summary["band"].setdefault(f"{a}-{b}", {})[key] = c
            cells.append(fmt(c) + (f", {c['ratio']:.2f}x" if c.get("n") else ""))
        L.append(f"| {LABELS[a]} - {LABELS[b]} | " + " | ".join(cells) + " |")
    L += ["", "## Geometric-mean regret (x 1e-3) at each budget", ""]
    summary["geo"] = {}
    for key, kname in KEYS:
        L += [f"*{kname}*", "", "| arm | " + " | ".join(str(b) for b in PA.BUDGETS) + " |",
              "|---" * (len(PA.BUDGETS) + 1) + "|"]
        for arm, runs in A_.items():
            if not has(runs, key):
                continue
            row = []
            for b in PA.BUDGETS:
                g, lo, hi, k = PA.geo(runs, b, key)
                summary["geo"].setdefault(arm, {}).setdefault(key, {})[b] = [g, lo, hi, k]
                row.append("" if k < 0.5 * len(runs) else f"{1e3 * g:.1f}" + ("" if k == len(runs) else f" ({k})"))
            L.append(f"| {LABELS[arm]} | " + " | ".join(row) + " |")
        L.append("")
    L += ["## Paired differences at each budget", ""]
    summary["paired"] = {}
    for key, kname in KEYS:
        L += [f"*{kname}*", "", "| first - second | " + " | ".join(str(b) for b in PA.PAIRED) + " |",
              "|---" * (len(PA.PAIRED) + 1) + "|"]
        for a, b in AT_ROWS + [("pkgfn_long", "eifn_sab"), ("pkgfn_long", "eifn_c")]:
            if not (has(A_[a], key) and has(A_[b], key)):
                continue
            cells = []
            for bb in PA.PAIRED:
                c = PA.paired(A_[a], A_[b], bb, key, key)
                summary["paired"].setdefault(f"{a}-{b}", {}).setdefault(key, {})[bb] = {
                    k: v for k, v in c.items() if k not in ("d", "seeds")}
                cells.append("n/a" if not c.get("n") else
                             f"{c['mean']:+.2f} [{c['lo']:+.2f}, {c['hi']:+.2f}], p {PA.fmt_p(c['p'])}, "
                             f"{c['a_better']}/{c['b_better']}")
            L.append(f"| {LABELS[a]} - {LABELS[b]} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["## How the reuse arms use powders", "",
          "Median [range] per run; the choice arm's share of evaluations that made a new powder, by third of the "
          "budget (full-evaluation equivalents).", ""]
    summary["powders"] = {}
    for arm in ("reuse", "choice"):
        pu = powder_use(A_[arm])
        summary["powders"][arm] = pu
        if not pu:
            continue
        ev, di, tp, nw = pu["evaluations"], pu["distinct_powders"], pu["top_powder_share"], pu["new_powders"]
        L.append(f"- **{LABELS[arm]}** ({pu['runs']} runs): {ev[0]:.0f} evaluations [{ev[1]:.0f}, {ev[2]:.0f}]; "
                 f"{di[0]:.0f} distinct powders printed [{di[1]:.0f}, {di[2]:.0f}]; the most used powder took "
                 f"{100 * tp[0]:.0f}% of a run's evaluations [{100 * tp[1]:.0f}%, {100 * tp[2]:.0f}%]; new powders "
                 f"{nw[0]:.0f} [{nw[1]:.0f}, {nw[2]:.0f}], {pu['new_total']} of {pu['evaluations_total']} evaluations; "
                 "by third: "
                 + ", ".join(f"{k}: {'n/a' if v[0] is None else f'{100 * v[0]:.0f}%'} of {v[1]}"
                             for k, v in pu["new_share_by_third"].items()))
    L += ["", "## Compute", "", "| arm | acquisition s per evaluation (median, max) | refits s (median, max) | "
          "total s per run (median, max) | peak RSS MB (median, max) |", "|---|---|---|---|---|"]
    summary["compute"] = {}
    for arm in ("eifn_sab", "reuse", "choice"):
        c = compute(A_[arm])
        summary["compute"][arm] = c
        if c:
            f2 = lambda v: "n/a" if v is None else f"{v[0]:.0f}, {v[1]:.0f}"  # noqa: E731
            L.append(f"| {LABELS[arm]} | {f2(c['acq_seconds'])} | {f2(c['fit_seconds'])} | "
                     f"{f2(c['total_seconds'])} | {f2(c['peak_rss_mb'])} |")
    return L


def figure(A_: dict) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = ["pkgfn_long", "pkgfn_d_long", "eifn_sab", "eifn_c", "reuse", "choice", "random"]
    shaded = {"pkgfn_long", "reuse", "eifn_sab"}  # the main comparison and its reference; the rest as lines
    grid = np.linspace(0, PA.EVALS, 97)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.9), sharey=True)
    for ax, key, title in ((axes[0], "regret_refined", "Refined recommendation"),
                           (axes[1], "regret_recommended", "Recommendation by C's rule")):
        for arm in order:
            runs = A_.get(arm)
            if not has(runs, key):
                continue
            M = np.array([[PA.value_at(r, x, key) for x in grid] for r in runs.values()])
            m, lo, hi = A.boot_mean(M, A.boot_idx(M.shape[0]))
            few = (~np.isnan(M)).sum(axis=0) < 0.9 * M.shape[0]
            m, lo, hi = (np.where(few, np.nan, v) for v in (m, lo, hi))
            ax.plot(grid, m, color=COLORS[arm], lw=2, ls=DASH[arm], label=f"{LABELS[arm]} ({len(runs)})")
            if arm in shaded:
                ax.fill_between(grid, lo, hi, color=COLORS[arm], alpha=0.12, lw=0)
        A.style(ax)
        ax.set_title(title, fontsize=10, color="#333333")
        ax.set_xlabel("spend after the initial design (full evaluations of 1051; a reuse costs 750)", fontsize=8)
    axes[0].set_ylabel("log10 regret (mean over seeds)")
    handles, labels = axes[1].get_legend_handles_labels()  # the right panel has every arm (C's runs too)
    fig.legend(handles, labels, fontsize=8, frameon=False, loc="lower center", ncol=4, bbox_to_anchor=(0.5, 0.04))
    fig.text(0.5, 0.01, "Shaded: 95% bootstrap intervals over seeds for pKGFN (a), EIFN reuse only and EIFN "
             "sample_around_best", ha="center", fontsize=7.5, color="#555555")
    fig.suptitle("LPBF network: pKGFN against EIFN that reuses powder, at equal spend (PR 468)", fontsize=11,
                 color="#333333")
    fig.tight_layout(rect=(0, 0.13, 1, 1))
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "reuse_eifn_regret.png", dpi=150)
    plt.close(fig)


def main() -> None:
    A_ = arms()
    summary: dict = {}
    L = tables(A_, summary)
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "tables.md").write_text("\n".join(L) + "\n")
    (RES / "summary.json").write_text(json.dumps(summary, indent=1))
    figure(A_)
    print("\n".join(L))


if __name__ == "__main__":
    main()
