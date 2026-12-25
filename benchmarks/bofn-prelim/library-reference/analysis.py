"""Stored, issue-651 and library-built planners side by side (issue 655).

    /tmp/libref-venv/bin/python analysis.py 1 0.5 0 > out/tables.md

For each `kappa`: best tested alloy at $25k, $50k and $100k (mean % of the optimum, 90%
bootstrap interval over seeds), and the spend each planner's mean curve needs to first reach
tiered screening's and random search's $100k mean level (90% interval from 2,000 bootstrap
resamples of seeds, planner and reference resampled independently, as in the stored analysis;
"> $100k" when the level is not reached). Each source is measured against its own tiered
screening; random search is the same stored code in every source. Also: final recommended
design against best tested design, and how often each library planner picks a bound.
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
SOURCES = {
    "stored": (HERE.parent / "results", {"ei": "ei", "pkgfn": "pkgfn", "bofn_reuse": "eifn_reuse", "tiered": "tiered", "random": "random"}),
    # R651 may point at a newer copy of 651's results (git archive of its branch); default: this branch's copy
    "651": (Path(__import__("os").environ.get("R651", HERE.parent / "rerun-651" / "results-opt")), {"ei": "ei", "pkgfn": "pkgfn", "bofn_reuse": "eifn_reuse", "tiered": "tiered", "random": "random"}),
    "library": (HERE / "results", {"ei": "ax_ei", "pkgfn": "pkgfn_ref", "bofn_reuse": "bofn_reuse_lib", "tiered": "tiered_lib", "random": "random_stored"}),
}
PLANNERS = {
    "ei": "Standard BO",
    "pkgfn": "pKGFN",
    "bofn_reuse": "BOFN + powder reuse",
    "tiered": "Tiered screening",
    "random": "Random",
}
LABEL = {
    ("library", "ei"): "Ax defaults",
    ("library", "pkgfn"): "authors' code",
    ("library", "bofn_reuse"): "BoTorch",
    ("library", "tiered"): "BoTorch",
    ("library", "random"): "stored code, re-run",
}
B = 2000


def load(source, kappa, planner):
    root, kinds = SOURCES[source]
    kind = kinds[planner]
    runs = []
    for p in sorted((root / f"k{kappa:g}").glob(f"{kind}_s*.json")):
        r = json.loads(p.read_text())
        if r.get("kind") == kind:
            runs.append(r)
    if source == "library" and planner == "random" and not runs:  # k1: the stored runs are reused
        return load("stored", kappa, "random")
    return sorted(runs, key=lambda r: r["seed"])


def curves(runs, kappa, metric="best_validated"):
    return np.stack([A.curve(r["rows"], metric) for r in runs]) / A.optimum(kappa)


def boot_mean(v, rng):
    idx = rng.integers(0, len(v), (B, len(v)))
    m = v[idx].mean(1)
    return v.mean(), np.percentile(m, 5), np.percentile(m, 95)


def first_cost(mean_curve, level):
    hit = mean_curve >= level - 1e-12
    return GRID[hit.argmax()] if hit.any() else np.inf


def spend_to(C, R, rng):
    """Spend for C's mean curve to reach R's mean $100k level, with a bootstrap interval."""
    est = first_cost(C.mean(0), R[:, -1].mean())
    bs = []
    for _ in range(B):
        c = C[rng.integers(0, len(C), len(C))]
        r = R[rng.integers(0, len(R), len(R))]
        bs.append(first_cost(c.mean(0), r[:, -1].mean()))
    bs = np.array(bs)
    return est, np.percentile(bs, 5), np.percentile(bs, 95)


def fmt_k(v):
    return "> $100k" if not np.isfinite(v) else f"${v / 1e3:.1f}k"


def fmt_ci(est, lo, hi, pct=True):
    if pct:
        return f"{100 * est:.0f}% ({100 * lo:.0f}–{100 * hi:.0f})"
    return f"{fmt_k(est)} ({fmt_k(lo)}–{fmt_k(hi)})"


def table(kappa):
    rng = np.random.default_rng(0)
    out = [f"### `kappa = {kappa:g}` (optimum {A.optimum(kappa):.4f}; best tested alloy, % of the optimum, mean and 90% interval)", "",
           "| Planner | Source | n | $25k | $50k | $100k | Spend to reach tiered's $100k level | Spend to reach random's $100k level |",
           "|---|---|---|---|---|---|---|---|"]
    refs = {}
    for src in SOURCES:
        t, r = load(src, kappa, "tiered"), load(src, kappa, "random")
        refs[src] = (curves(t, kappa) if t else None, curves(r, kappa) if r else None)
    for pl, name in PLANNERS.items():
        for src in SOURCES:
            runs = load(src, kappa, pl)
            if not runs:
                continue
            C = curves(runs, kappa)
            cells = [fmt_ci(*boot_mean(C[:, int(np.searchsorted(GRID, at))], rng)) for at in (25_000, 50_000, 100_000)]
            T, R = refs[src]
            if R is None:
                R = refs["library"][1]
            cells.append(fmt_ci(*spend_to(C, T, rng), pct=False) if T is not None else "–")
            cells.append(fmt_ci(*spend_to(C, R, rng), pct=False) if R is not None else "–")
            lab = LABEL.get((src, pl), "hand-written" if src == "stored" else "hand-written, optimized search")
            out.append(f"| {name} | {src} ({lab}) | {len(runs)} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def rec_table(kappa):
    """Final recommended design against best tested design, at the end of the budget."""
    out = [f"#### `kappa = {kappa:g}`: best tested design against the final recommended design ($100k, % of the optimum)", "",
           "| Planner | Source | n | Best tested | Recommended: model's best printed design | Recommended: posterior-mean maximizer / tool's own pick |",
           "|---|---|---|---|---|---|"]
    ys = A.optimum(kappa)
    for pl, name in PLANNERS.items():
        for src in SOURCES:
            runs = load(src, kappa, pl)
            if not runs:
                continue
            last = [r["rows"][-1] for r in runs]
            bt = np.array([max(x["best_validated"] for x in r["rows"]) for r in runs]) / ys
            rp = np.array([x.get("rec_printed", np.nan) for x in last], dtype=float) / ys
            rc = np.array([x.get("rec", np.nan) for x in last], dtype=float) / ys

            def f(v):
                v = v[np.isfinite(v)]
                return f"{100 * v.mean():.0f}% (n={len(v)})" if len(v) else "–"

            out.append(f"| {name} | {src} | {len(runs)} | {f(bt)} | {f(rp)} | {f(rc)} |")
    return "\n".join(out)


def bound_table(kappas):
    out = ["| Planner | `kappa` | purchases | with a coordinate on a bound | share of free coordinates on a bound |", "|---|---|---|---|---|"]
    for kappa in kappas:
        for pl in ("ei", "tiered", "bofn_reuse", "pkgfn"):
            runs = load("library", kappa, pl)
            n = hit = cnt = free = 0
            for r in runs:
                for row in r["rows"]:
                    if "at_bound" not in row:
                        continue
                    nf = row.get("n_free", 7)
                    if not nf:
                        continue
                    n += 1
                    hit += row["at_bound"] > 0
                    cnt += row["at_bound"]
                    free += nf
            if n:
                out.append(f"| {PLANNERS[pl]} ({LABEL[('library', pl)]}) | {kappa:g} | {n} | {100 * hit / n:.0f}% | {100 * cnt / free:.0f}% |")
        f651 = HERE / "out" / "bounds_651.json"  # check/bounds_651.py, from 651's saved states (first ~20 purchases per run)
        if f651.exists():
            names = {"ei": "Standard BO (651, `TinyGP` with its 0.25 floor)", "tiered": "Tiered screening (651, with the floor)",
                     "tiered_nofloor": "Tiered screening (651, floor removed)", "eifn_reuse": "BOFN + powder reuse (651, with the floor)"}
            for r in json.loads(f651.read_text()):
                if r["kappa"] == f"k{kappa:g}" and r["planner"] in names:
                    out.append(f"| {names[r['planner']]} | {kappa:g} | {r['purchases']} | {100 * r['share_with_a_bound']:.0f}% | "
                               f"{100 * r['share_of_settings_on_a_bound']:.0f}% |")
    return "\n".join(out)


def paired(kappa, pl, a="library", b="stored"):
    from scipy.stats import wilcoxon

    ra, rb = load(a, kappa, pl), load(b, kappa, pl)
    A_ = {r["seed"]: A.curve(r["rows"], "best_validated") / A.optimum(kappa) for r in ra}
    B_ = {r["seed"]: A.curve(r["rows"], "best_validated") / A.optimum(kappa) for r in rb}
    seeds = sorted(set(A_) & set(B_))
    if len(seeds) < 3:
        return None
    res = {"n": len(seeds)}
    for at in (25_000, 50_000, 100_000):
        i = int(np.searchsorted(GRID, at))
        d = np.array([A_[s][i] - B_[s][i] for s in seeds])
        p = wilcoxon(d).pvalue if np.any(d != 0) else 1.0
        res[at] = (d.mean(), np.mean(d > 0), np.mean(d < 0), p)
    return res


def paired_table(kappa):
    out = [f"#### `kappa = {kappa:g}`: library version minus hand-written version, matched seeds (points of the optimum; wins/losses; Wilcoxon p)", "",
           "| Planner | Against | n | $25k | $50k | $100k |", "|---|---|---|---|---|---|"]
    for pl in ("ei", "pkgfn", "bofn_reuse", "tiered"):
        for b in ("stored", "651"):
            r = paired(kappa, pl, "library", b)
            if r is None:
                continue
            cells = [f"{100 * m:+.1f} ({100 * w:.0f}%/{100 * lo:.0f}%; p={p:.2g})" for m, w, lo, p in (r[at] for at in (25_000, 50_000, 100_000))]
            out.append(f"| {PLANNERS[pl]} | {b} | {r['n']} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def _at(rows, budget, ys):
    """Best tested at `budget` (% of the optimum), or None if the run hasn't spent that much yet."""
    if rows[-1]["spent"] < budget and not rows[-1].get("_final"):
        return None
    v = [r["best_validated"] for r in rows if r["spent"] <= budget]
    return 100 * max(v) / ys


def pkgfn_seed_table(kappa):
    """Per seed: the authors' pKGFN (finished or not) next to the stored and 651 pKGFN runs of the same seed."""
    ys = A.optimum(kappa)
    lib = {r["seed"]: dict(r, _final=True) for r in load("library", kappa, "pkgfn")}
    for p in sorted((HERE / "out" / "partial" / f"k{kappa:g}").glob("pkgfn_ref_s*.json")):  # check/dump_pkgfn_partial.py
        r = json.loads(p.read_text())
        lib.setdefault(r["seed"], dict(r, _final=False))
    if not lib:
        return ""
    other = {src: {r["seed"]: r for r in load(src, kappa, "pkgfn")} for src in ("stored", "651")}
    out = [f"#### `kappa = {kappa:g}`: pKGFN per seed, best tested alloy (% of the optimum) at $25k / $50k / $100k, and at the spend the authors' run has reached", "",
           "| Seed | Authors' code: spend so far | Authors' code | Stored (hand-written) | 651 (optimized search) | "
           "At that spend: authors' / stored / 651 | Authors' code: recommended (best printed / posterior-mean maximizer) | Authors' code: steps C/A/L/T |",
           "|---|---|---|---|---|---|---|---|"]

    def trip(rows, final=True):
        cells = []
        for b in (25_000, 50_000, 100_000):
            rr = [dict(x) for x in rows]
            if final:
                rr[-1]["_final"] = True
            v = _at(rr, b, ys)
            cells.append("–" if v is None else f"{v:.0f}")
        return " / ".join(cells)

    for s in sorted(lib):
        r = lib[s]
        rows = r["rows"]
        last = rows[-1]
        acts = [x.get("action") for x in rows[1:]]
        steps = "/".join(str(acts.count(g)) for g in "CALT")
        sto = trip(other["stored"][s]["rows"]) if s in other["stored"] else "–"
        o651 = trip(other["651"][s]["rows"]) if s in other["651"] else "–"
        rec = f"{100 * last.get('rec_printed', np.nan) / ys:.0f} / {100 * last.get('rec', np.nan) / ys:.0f}"
        spent = f"${last['spent'] / 1e3:.1f}k" + ("" if r["_final"] else f" ({r.get('status', 'running')})")
        b = last["spent"]
        same = " / ".join("–" if R is None else f"{100 * max(x['best_validated'] for x in R if x['spent'] <= b) / ys:.0f}"
                          for R in (rows, other["stored"].get(s, {}).get("rows"), other["651"].get(s, {}).get("rows")))
        out.append(f"| {s} | {spent} | {trip(rows, r['_final'])} | {sto} | {o651} | {same} | {rec} | {steps} |")
    return "\n".join(out)


if __name__ == "__main__":
    kappas = [float(v) for v in sys.argv[1:]] or [1.0]
    for k in kappas:
        print(table(k), end="\n\n")
        print(rec_table(k), end="\n\n")
        print(paired_table(k), end="\n\n")
        t = pkgfn_seed_table(k)
        if t:
            print(t, end="\n\n")
    print("#### How often the library planners put a chosen setting on a bound of the box", "")
    print(bound_table(kappas))
