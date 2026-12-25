"""Old (stored, list search) vs new (optimized search) results, with random in every table.

    python rerun-651/analysis.py 1.0 [0.5 0.0]      # markdown tables to stdout

Speed-ups use the README's definition (analyze.speedup): the spend the baseline's
mean curve needs to first reach its own $100k mean level, divided by the spend
the method's mean curve needs to reach that level; 90% intervals from 2,000
bootstrap resamples of seeds (both arms resampled). A method that never reaches
the level within $100k gets an infinite ratio, reported as ">X" from the finite
part of the bootstrap.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import analyze as A  # noqa: E402

GRID = A.GRID
ROOTS = {"old": HERE.parent / "results", "new": HERE / "results-opt"}
KINDS = ["pkgfn", "pkgfn_free", "eifn_reuse", "eifn", "ei", "tiered", "tiered_naive", "random"]
NAMES = {
    "pkgfn": "pKGFN (picks the stage)",
    "pkgfn_free": "pKGFN, any alloy",
    "eifn_reuse": "BOFN + powder reuse",
    "eifn": "BOFN, full pipeline",
    "ei": "Standard BO",
    "tiered": "Tiered screening",
    "tiered_naive": "Tiered, no powder reuse",
    "random": "Random",
    "tiered_nofloor": "Tiered screening, GP without the 0.25 scale floor",
    "ei_nofloor": "Standard BO, GP without the 0.25 scale floor",
    "tiered_naive_nofloor": "Tiered, no reuse, GP without the 0.25 scale floor",
}
EXTRA = ["tiered_nofloor", "ei_nofloor", "tiered_naive_nofloor"]  # diagnostic variants, new search only


def load(which, kappa, kinds=KINDS + EXTRA, seeds=None):
    out = {}
    root = ROOTS[which] / f"k{kappa:g}"
    for k in kinds:
        runs = []
        for p in sorted(root.glob(f"{k}_s*.json")):
            r = json.loads(p.read_text())
            if r["kind"] != k or (seeds is not None and r["seed"] not in seeds):
                continue
            runs.append(r)
        if runs:
            out[k] = sorted(runs, key=lambda r: r["seed"])
    return out


def curves(runs, kappa, metric="best_validated"):
    return np.stack([A.curve(r["rows"], metric) for r in runs]) / A.optimum(kappa)


def at(c, spend):
    v = c[:, int(np.searchsorted(GRID, spend))]
    return np.nanmean(v), np.nanstd(v) / np.sqrt(len(v))


def first_cost(mean_curve, target):
    hit = mean_curve >= target - 1e-12
    return GRID[hit.argmax()] if hit.any() else np.inf


def speedup(Cm, Cb, n=2000, seed=0, level=None):
    """Spend the baseline needs to reach its own final mean level (or `level`),
    over the spend the method needs to reach it (mean curves)."""
    rng = np.random.default_rng(seed)

    def one(cm, cb):
        tgt = np.nanmean(cb[:, -1]) if level is None else level
        return first_cost(np.nanmean(cb, 0), tgt) / max(first_cost(np.nanmean(cm, 0), tgt), GRID[1])

    est = one(Cm, Cb)
    bs = np.array([one(Cm[rng.integers(0, len(Cm), len(Cm))], Cb[rng.integers(0, len(Cb), len(Cb))]) for _ in range(n)])
    return est, np.percentile(bs, 5), np.percentile(bs, 95), float(np.mean(bs >= 3))


def aligned(kappa, a, b):
    """Curves of two (search, kind) arms on their common seeds, in seed order."""
    ra = {r["seed"]: r for r in load(a[0], kappa, kinds=[a[1]]).get(a[1], [])}
    rb = {r["seed"]: r for r in load(b[0], kappa, kinds=[b[1]]).get(b[1], [])}
    seeds = sorted(set(ra) & set(rb))
    if not seeds:
        return None, None, []
    return curves([ra[s] for s in seeds], kappa), curves([rb[s] for s in seeds], kappa), seeds


def speedup_paired(Cm, Cb, n=2000, seed=0, level=None):
    """As `speedup`, but seeds are resampled jointly (same seed = same starting data and
    screen), which is the right bootstrap when both arms ran the same seeds."""
    rng = np.random.default_rng(seed)
    assert len(Cm) == len(Cb)

    def one(cm, cb):
        tgt = np.nanmean(cb[:, -1]) if level is None else level
        return first_cost(np.nanmean(cb, 0), tgt) / max(first_cost(np.nanmean(cm, 0), tgt), GRID[1])

    est = one(Cm, Cb)
    bs = []
    for _ in range(n):
        i = rng.integers(0, len(Cm), len(Cm))
        bs.append(one(Cm[i], Cb[i]))
    bs = np.array(bs)
    return est, np.percentile(bs, 5), np.percentile(bs, 95), float(np.mean(bs >= 3))


def headline_ratios(kappa, pairs):
    """Speed-ups on matched seeds: README definition (baseline's own $100k mean level),
    unpaired and paired 90% intervals, P(ratio >= 3), and the ratio at fixed levels."""
    out = ["| Method vs baseline | seeds | level (baseline's $100k mean) | method reaches it at | baseline at | ratio | 90% CI, unpaired (README) | 90% CI, paired | P(ratio ≥ 3), paired | ratio at 55% / 60% / 65% of the optimum |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for a, b in pairs:
        Cm, Cb, seeds = aligned(kappa, a, b)
        if not seeds:
            continue
        m, bb, tgt = crossing(Cm, Cb)
        e, lo, hi, _ = speedup(Cm, Cb)
        e2, lo2, hi2, p3 = speedup_paired(Cm, Cb)
        fixed = []
        for lv in (0.55, 0.60, 0.65):
            cm_, cb_ = first_cost(np.nanmean(Cm, 0), lv), first_cost(np.nanmean(Cb, 0), lv)
            fixed.append("—" if not np.isfinite(cm_) else ("base never" if not np.isfinite(cb_) else f"{cb_ / max(cm_, GRID[1]):.1f}×"))
        f = lambda v: "∞" if not np.isfinite(v) else f"{v:.2f}"
        mm = f"${m / 1e3:.2f}k" if np.isfinite(m) else "never"
        rt = f"{f(e)}×" if np.isfinite(m) else "never reaches it"
        out.append(f"| {NAMES[a[1]]} ({a[0]}) vs {NAMES[b[1]]} ({b[0]}) | {len(seeds)} | {100 * tgt:.1f}% | {mm} | ${bb / 1e3:.2f}k | "
                   f"{rt} | {f(lo)}–{f(hi)}× | {f(lo2)}–{f(hi2)}× | {p3:.2f} | {' / '.join(fixed)} |")
    return "\n".join(out)


def crossing(Cm, Cb):
    """(spend method needs to reach the baseline's final mean, spend the baseline needs)."""
    tgt = np.nanmean(Cb[:, -1])
    return first_cost(np.nanmean(Cm, 0), tgt), first_cost(np.nanmean(Cb, 0), tgt), tgt


def fmt_ratio(est, lo, hi):
    f = lambda v: "∞" if not np.isfinite(v) else f"{v:.1f}"
    return f"{f(est)}× ({f(lo)}–{f(hi)})"


def table(kappa, which_list=("old", "new"), seeds=None):
    rows = ["| Planner | search | n | $25k | $50k | $100k | spend to tiered's $100k level | vs tiered (90% CI) | spend to random's $100k level | vs random (90% CI) |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    data = {w: load(w, kappa, seeds=seeds) for w in which_list}
    C = {w: {k: curves(v, kappa) for k, v in data[w].items()} for w in which_list}
    for k in KINDS + EXTRA:
        for w in which_list:
            if k not in C[w]:
                continue
            c = C[w][k]
            cells = [f"{100 * at(c, s)[0]:.0f}% ± {100 * at(c, s)[1]:.0f}" for s in (25_000, 50_000, 100_000)]
            for base in ("tiered", "random"):
                cb = C[w].get(base)
                if cb is None:
                    cells += ["", ""]
                    continue
                m, b, tgt = crossing(c, cb)
                cells.append(f"${m / 1e3:.1f}k (level {100 * tgt:.0f}%; base ${b / 1e3:.1f}k)" if np.isfinite(m) else f">$100k (level {100 * tgt:.0f}%)")
                cells.append("—" if k == base else ("never reaches it" if not np.isfinite(m) else fmt_ratio(*speedup(c, cb)[:3])))
            rows.append(f"| {NAMES[k]} | {w} | {len(c)} | " + " | ".join(cells) + " |")
    return "\n".join(rows), C


def fallback_counts(kappa):
    """Fraction of pKGFN purchases chosen by the EI-per-dollar fallback: old from the
    replays (check/replay/), new from the run logs."""
    out = {}
    for k in ("pkgfn", "pkgfn_free"):
        old = [json.loads(p.read_text()) for p in sorted((HERE / "check" / "replay" / f"k{kappa:g}").glob(f"{k}_s*.json"))]
        new = load("new", kappa, kinds=[k]).get(k, [])
        o = (sum(r["n_fallback"] for r in old), sum(r["n_iters"] for r in old), len(old))
        n = (sum(sum(1 for i in r["iters"] if i.get("fallback")) for r in new), sum(len(r["iters"]) for r in new), len(new))
        out[k] = {"old": o, "new": n}
    return out


def purchases(kappa, which):
    data = load(which, kappa)
    return {k: {g: np.mean([r["counts"][g] for r in v]) for g in ("C", "A", "L", "T")} for k, v in data.items()}


def paired_table(kappa, pairs, spends=(25_000, 50_000, 100_000)):
    """Seed-matched comparisons (same seed = same starting alloys)."""
    from scipy.stats import wilcoxon

    out = ["| Comparison | n | " + " | ".join(f"${s / 1e3:.0f}k: mean diff (wins/ties/losses, Wilcoxon p)" for s in spends) + " |",
           "|---|---|" + "---|" * len(spends)]
    for (wa, ka), (wb, kb) in pairs:
        A_ = {r["seed"]: A.curve(r["rows"], "best_validated") / A.optimum(kappa) for r in load(wa, kappa, kinds=[ka]).get(ka, [])}
        B_ = {r["seed"]: A.curve(r["rows"], "best_validated") / A.optimum(kappa) for r in load(wb, kappa, kinds=[kb]).get(kb, [])}
        seeds = sorted(set(A_) & set(B_))
        if not seeds:
            continue
        cells = []
        for s in spends:
            i = int(np.searchsorted(GRID, s))
            dlt = np.array([A_[k][i] - B_[k][i] for k in seeds])
            p = wilcoxon(dlt).pvalue if np.any(np.abs(dlt) > 1e-12) else 1.0
            cells.append(f"{100 * dlt.mean():+.1f} pts ({(dlt > 1e-12).sum()}/{(np.abs(dlt) <= 1e-12).sum()}/{(dlt < -1e-12).sum()}, p = {p:.2g})")
        out.append(f"| {NAMES[ka]} ({wa}) − {NAMES[kb]} ({wb}) | {len(seeds)} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def acq_gain_table(kappa):
    """Per decision, in the new runs: acquisition value of the optimized pick over the
    best of the stored planner's candidate list, both on the same model and the same
    common-random-number estimator."""
    out = ["| Planner | decisions | median new / old-list | 10th–90th percentile | share where new > old-list by >1% |", "|---|---|---|---|---|"]
    for k in ("eifn", "eifn_reuse", "ei", "tiered", "tiered_naive"):
        runs = load("new", kappa, kinds=[k]).get(k, [])
        rat = []
        for r in runs:
            for e in r["iters"]:
                if k in ("eifn", "eifn_reuse"):
                    if "ei_new_design" in e and e.get("ei_old_list", 0) > 0:
                        rat.append(e["ei_new_design"] / e["ei_old_list"])
                elif "ei" in e and "ei_old_list" in e:
                    rat.append(float(np.exp(e["ei"] - e["ei_old_list"])))  # log-EI stored
        if rat:
            rat = np.array(rat)
            out.append(f"| {NAMES[k]} | {len(rat)} | {np.median(rat):.2f}× | {np.percentile(rat, 10):.2f}–{np.percentile(rat, 90):.2f}× | {np.mean(rat > 1.01):.0%} |")
    return "\n".join(out)


def kg_inner_table(kappa):
    """pKGFN new runs: per step and stage, the best option's KG with the continuous inner max
    against the same option's KG with the inner max restricted to the discrete warm-start
    set (shared designs + the option's own design), which is what a discrete inner set gives."""
    out = ["| Planner | stage | steps | discrete inner set gives < 1% of the continuous KG | median continuous / discrete, other steps |", "|---|---|---|---|---|"]
    for k in ("pkgfn", "pkgfn_free"):
        runs = load("new", kappa, kinds=[k]).get(k, [])
        by = {}
        for r in runs:
            for e in r["iters"]:
                for fam, v in e.get("families", {}).items():
                    if v["kg"] > 0:
                        by.setdefault(fam, []).append((v["kg"], max(v["kg_disc_inner"], 0.0)))
        for fam, v in sorted(by.items()):
            v = np.array(v)
            tiny = v[:, 1] < 0.01 * v[:, 0]
            med = np.median(v[~tiny, 0] / v[~tiny, 1]) if (~tiny).any() else float("nan")
            out.append(f"| {NAMES[k]} | {fam} | {len(v)} | {np.mean(tiny):.0%} | {med:.2f}× |")
    return "\n".join(out)


def purchase_table(kappa):
    """Mean purchases per run within the $100k, net of the shared seed data (32 CALPHAD
    points plus 5 full evaluations, i.e. 37 CALPHAD, 5 atomize, 5 print, 5 tensile)."""
    seed = {"C": 37, "A": 5, "L": 5, "T": 5}
    out = ["| Planner | search | n | CALPHAD | atomize | print | tensile |", "|---|---|---|---|---|---|---|"]
    for k in KINDS + EXTRA:
        for w in ("old", "new"):
            runs = load(w, kappa, kinds=[k]).get(k, [])
            if not runs:
                continue
            m = {g: np.mean([r["counts"][g] for r in runs]) - seed[g] for g in seed}
            out.append(f"| {NAMES[k]} | {w} | {len(runs)} | {m['C']:.1f} | {m['A']:.1f} | {m['L']:.1f} | {m['T']:.1f} |")
    return "\n".join(out)


HEAD_PAIRS = [(("old", "pkgfn"), ("old", "tiered")), (("new", "pkgfn"), ("new", "tiered")), (("new", "pkgfn"), ("old", "tiered")),
              (("old", "eifn_reuse"), ("old", "tiered")), (("new", "eifn_reuse"), ("new", "tiered")),
              (("old", "pkgfn"), ("old", "random")), (("new", "pkgfn"), ("new", "random")), (("new", "eifn_reuse"), ("new", "random")),
              (("new", "eifn"), ("new", "random")), (("new", "ei"), ("new", "random")), (("new", "pkgfn_free"), ("new", "random")),
              (("old", "random"), ("old", "tiered")), (("new", "random"), ("new", "tiered")),
              (("new", "pkgfn"), ("new", "ei")), (("new", "pkgfn"), ("new", "eifn")), (("new", "pkgfn"), ("new", "tiered_nofloor")),
              (("new", "pkgfn"), ("new", "ei_nofloor")), (("new", "pkgfn_free"), ("new", "tiered"))]


def report(kappa):
    t, _ = table(kappa)
    parts = [f"### kappa = {kappa:g} (optimum {A.optimum(kappa):.4f})", "", t, "", headline_ratios(kappa, HEAD_PAIRS), "", paired_table(kappa, [
        (("new", "pkgfn"), ("new", "tiered")), (("new", "eifn_reuse"), ("new", "tiered")), (("new", "random"), ("new", "tiered")),
        (("new", "pkgfn"), ("new", "random")), (("new", "pkgfn"), ("new", "eifn")), (("new", "pkgfn"), ("old", "pkgfn")),
        (("new", "tiered"), ("old", "tiered")), (("new", "eifn_reuse"), ("old", "eifn_reuse")), (("new", "eifn"), ("old", "eifn")),
        (("new", "ei"), ("old", "ei")), (("new", "pkgfn_free"), ("old", "pkgfn_free")), (("new", "tiered_naive"), ("old", "tiered_naive")),
        (("new", "tiered_nofloor"), ("new", "tiered")), (("new", "ei_nofloor"), ("new", "ei")),
        (("new", "tiered_naive_nofloor"), ("new", "tiered_naive")), (("new", "pkgfn"), ("new", "tiered_nofloor"))]),
        "", acq_gain_table(kappa), "", kg_inner_table(kappa), "", purchase_table(kappa)]
    if kappa == 1.0:
        parts += ["", search_check_table(kappa), "", gp_ei_brute_table(), "", ei_brute_table("eifn")]
    fb = fallback_counts(kappa)
    parts += ["", "| Planner | KG fallback, old (stored search) | KG fallback, new (optimized search) |", "|---|---|---|"]
    for k, v in fb.items():
        (fo, no, so), (fn, nn, sn) = v["old"], v["new"]
        parts.append(f"| {NAMES[k]} | {fo}/{no} purchases ({so} seeds) | {fn}/{nn} purchases ({sn} seeds) |")
    return "\n".join(parts)



def search_check_table(kappa=1.0, kind="pkgfn"):
    """Old pKGFN states (check/search_<kind>_k1_*.json): old vs new search, same estimator."""
    states = []
    for p in sorted((HERE / "check").glob(f"search_{kind}_k{kappa:g}_*.json")):
        states += json.loads(p.read_text())["states"]
    if not states:
        return ""
    states.sort(key=lambda e: (e["seed"], e["it"]))
    out = ["| Seed, step | Spent | Stored search picks | New search picks | Chosen KG per $1k, stored → new | Per stage, new best / stored best (C, A, L, T) | Brute-force grid / new | Nested inner / one-shot |",
           "|---|---|---|---|---|---|---|---|"]
    ratios, stage_r, grid_r, inner_r = [], [], [], []
    for e in states:
        c = e["chosen_kg_per_k"]
        r = c["new"] / c["old"] if c["old"] else float("inf")
        ratios.append(r)
        sr = e["stage_ratio_new_over_old"]
        stage_r += list(sr.values())
        b = e.get("brute")
        gb = ib = "—"
        if b:
            grid_r.append(b["kg_grid_max_same_estimator"] / b["kg_new"])
            inner_r.append(b["kg_nested_inner_vs_pool_base"] / b["kg_new"])
            gb, ib = f"{grid_r[-1]:.3f} ({b['grid_points']} points)", f"{inner_r[-1]:.3f}"
        f = lambda v: f"{v:.2f}" if v < 100 else (f"{v:.0f}" if v < 1e4 else f"{v:.1e}")
        out.append(f"| {e['seed']}, {e['it']} | ${e['spent'] / 1e3:.1f}k | {e['old_choice']} | {e['new_choice']} | "
                   f"{c['old']:.4f} → {c['new']:.4f} ({r:.2f}×) | " + ", ".join(f(sr[g]) if g in sr else "—" for g in "CALT") + f" | {gb} | {ib} |")
    ratios, stage_r = np.array(ratios), np.array(stage_r)
    summ = (f"\n\n{len(states)} states. The new pick's KG per dollar is at least the stored pick's on {int((ratios >= 0.999).sum())} of "
            f"{len(states)} (median {np.median(ratios):.2f}×, range {ratios.min():.2f}–{ratios.max():.1f}×). The two searches pick a different "
            f"stage on {sum(e['old_choice'] != e['new_choice'] for e in states)} of {len(states)}. Per stage, the new search's best option beats "
            f"the stored search's best on {int((stage_r > 1.001).sum())} of {len(stage_r)} comparisons and falls behind on "
            f"{int((stage_r < 0.999).sum())} (lowest {stage_r.min():.2f}×).")
    if grid_r:
        g, i = np.array(grid_r), np.array(inner_r)
        summ += (f" Brute force on {len(g)} states: the grid beats the new pick on {int((g > 1.001).sum())} (by up to "
                 f"{100 * (g.max() - 1):.0f}%); the nested inner search agrees with the one-shot inner solution within 1% on "
                 f"{int((np.abs(i - 1) < 0.01).sum())} and finds more on {int((i > 1.01).sum())} (up to {100 * (i.max() - 1):.0f}% more).")
    return "\n".join(out) + summ


def gp_ei_brute_table():
    """check/gp_ei_k1.json (check/check_gp_ei.py): brute-force log-EI max vs the run's own."""
    p = HERE / "check" / "gp_ei_k1.json"
    if not p.exists():
        return ""
    res = json.loads(p.read_text())
    out = ["| Planner | states | brute force beats the run's search (log-EI) | largest gap | run's pick has ≥ 2 settings at a bound | brute-force argmax has ≥ 2 at a bound | GP output scale at the 0.25 floor |",
           "|---|---|---|---|---|---|---|"]
    for k, rows in res.items():
        if not rows:
            continue
        gap = np.array([r["brute_minus_logged"] for r in rows])
        out.append(f"| {NAMES.get(k, k)} | {len(rows)} | {int((gap > 1e-3).sum())} | {gap.max():+.4f} | "
                   f"{sum(r['logged_pick_coords_at_bound'] >= 2 for r in rows)} | {sum(r['brute_pick_coords_at_bound'] >= 2 for r in rows)} | "
                   f"{sum(abs(r['gp_output_scale'] - 0.25) < 1e-9 for r in rows)} |")
    return "\n".join(out)


def ei_brute_table(kind="eifn"):
    """check/search_<kind>_k1.json (check_search.check_ei): stored list pick, new pick, best of 1e6 random."""
    p = HERE / "check" / f"search_{kind}_k1.json"
    if not p.exists():
        return ""
    st = json.loads(p.read_text())["states"]
    out = ["| Seed, step | Spent | EI, stored list pick | EI, new pick | EI, best of 1,000,000 random designs | new / stored | new / random best | true objective, stored pick → new pick |",
           "|---|---|---|---|---|---|---|---|"]
    for e in st:
        out.append(f"| {e['seed']}, {e['it']} | ${e['spent'] / 1e3:.1f}k | {e['acq_old_pick']:.3g} | {e['acq_new_pick']:.3g} | {e['acq_best_of_1e6_random']:.3g} | "
                   f"{e['new_over_old']:.2f}× | {e['new_over_brute']:.2f}× | {e['true_obj_old_pick']:.3f} → {e['true_obj_new_pick']:.3f} |")
    return "\n".join(out)


if __name__ == "__main__":
    for kap in [float(v) for v in sys.argv[1:]] or [1.0]:
        print(report(kap))
        print()
