"""Figures for the issue-651 rerun: best alloy demonstrated against new spend, old (list
search, dashed) and new (optimized search, solid), random in every panel.

    python rerun-651/plot_opt.py 1.0
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis as AN  # noqa: E402

# reference palette (dataviz skill, light mode): first three categorical slots + text inks
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID_C, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
X = AN.GRID / 1e3


def style(ax):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
        ax.spines[s].set_linewidth(0.8)
    ax.tick_params(colors=INK2, labelsize=9, width=0.8)
    ax.grid(axis="y", color=GRID_C, linewidth=0.8)
    ax.set_axisbelow(True)


def mean_se(c):
    m = np.nanmean(c, 0) * 100
    se = np.nanstd(c, 0) / np.sqrt(c.shape[0]) * 100
    return m, se


def matched(kappa):
    """Old and new curves per planner on the same seeds (the seeds the new runs have;
    old only where no new run exists yet). Random is the same code in both."""
    old_r, new_r = AN.load("old", kappa), AN.load("new", kappa)
    old, new = {}, {}
    for k in set(old_r) | set(new_r):
        seeds = {r["seed"] for r in new_r.get(k, [])}
        o = [r for r in old_r.get(k, []) if not seeds or r["seed"] in seeds]
        if o:
            old[k] = AN.curves(o, kappa)
        if k in new_r:
            new[k] = AN.curves(new_r[k], kappa)
    return old, new


def tiered_ceiling(kappa):
    """Mean cap from check/tiered_cap.txt (the better of the shortlist ceiling and the shared
    starting designs, per seed), else the shortlist ceiling from check/tiered_ceiling.txt, or None."""
    import re

    for name, pat in (("tiered_cap.txt", rf"kappa = {kappa:g}: cap ([0-9.]+)%"), ("tiered_ceiling.txt", rf"kappa = {kappa:g}: ceiling ([0-9.]+)%")):
        f = HERE / "check" / name
        if f.exists():
            m = re.search(pat, f.read_text())
            if m:
                return float(m.group(1))
    return None


def headline(kappa, out, title_extra="", extra_series=()):
    old, new = matched(kappa)
    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=200)
    style(ax)
    series = [("pkgfn", BLUE, "pKGFN"), ("tiered", ORANGE, "Tiered screening")]
    if "tiered_nofloor" in new:  # the fairest baseline: optimized search and no GP scale floor (new only)
        series.append(("tiered_nofloor", YELLOW, "Tiered, no GP floor"))
    series += list(extra_series)
    ends = []
    for k, col, lab in series:
        if k in old:
            m, _ = mean_se(old[k])
            ax.plot(X, m, color=col, lw=1.6, ls=(0, (4, 3)), alpha=0.85)
        if k in new:
            m, se = mean_se(new[k])
            ax.fill_between(X, m - se, m + se, color=col, alpha=0.14, lw=0)
            ax.plot(X, m, color=col, lw=2.2)
            ends.append((m[-1], f"{lab}, {len(new[k])} seed{'s' if len(new[k]) != 1 else ''}", col))
    ceil = tiered_ceiling(kappa)
    if ceil is not None:
        ax.axhline(ceil, color=INK2, lw=0.9, ls=(0, (1, 2)))
        hi = ceil > 75  # high cap (kappa = 0): label at the left, above the line; low cap: below it, mid-plot
        ax.text(2 if hi else 40, ceil + (0.8 if hi else -0.8), f"most tiered screening can score ({ceil:.1f}%)", fontsize=8,
                color=INK2, va="bottom" if hi else "top")
    rk = "random"
    cr = new.get(rk, old.get(rk))
    if cr is not None:
        m, se = mean_se(cr)
        ax.plot(X, m, color=AQUA, lw=1.6)  # random is aqua in every figure
        ends.append((m[-1], f"Random, {len(cr)} seed{'s' if len(cr) != 1 else ''}", AQUA))
    # direct labels at the right ends, nudged apart
    ends.sort()
    ys = []
    for y, lab, col in ends:
        y2 = max([y] + [v + 3.2 for v in ys[-1:]])
        ys.append(y2)
        ax.annotate(lab, (100, y), xytext=(101.5, y2), textcoords="data", va="center", fontsize=8.5, color=INK,
                    arrowprops=dict(arrowstyle="-", color=col, lw=0.8))
    ax.set_xlim(0, 100)
    ax.set_xlabel("New spend ($k)", color=INK, fontsize=10)
    ax.set_ylabel("Best alloy demonstrated (% of optimum)", color=INK, fontsize=10)
    from matplotlib.lines import Line2D

    ax.legend(handles=[Line2D([], [], color=INK2, lw=2.2, label="optimized acquisition search (new), ±1 SE"),
                       Line2D([], [], color=INK2, lw=1.6, ls=(0, (4, 3)), label="stored list search (old), same seeds")],
              loc="lower right" if (ceil or 0) > 75 else "upper left", frameon=False, fontsize=8.5)
    ax.set_title(f"Best alloy demonstrated against new spend, κ = {kappa:g}{title_extra}", color=INK, fontsize=10, loc="left")
    fig.subplots_adjust(right=0.72)
    fig.savefig(out, facecolor=SURF)
    plt.close(fig)


def panels(kappa, out):
    old, new = matched(kappa)
    kinds = [k for k in AN.KINDS if k in old or k in new]
    fig, axes = plt.subplots(2, 4, figsize=(12, 5.6), dpi=170, sharex=True, sharey=True)
    rnd = new.get("random", old.get("random"))
    mr = mean_se(rnd)[0] if rnd is not None else None
    for ax, k in zip(axes.flat, kinds):
        style(ax)
        if mr is not None and k != "random":
            ax.plot(X, mr, color=AQUA, lw=1.3)
        if k in old:
            ax.plot(X, mean_se(old[k])[0], color=INK2, lw=1.5, ls=(0, (4, 3)))
        if k in new:
            m, se = mean_se(new[k])
            ax.fill_between(X, m - se, m + se, color=BLUE, alpha=0.15, lw=0)
            ax.plot(X, m, color=BLUE, lw=2.0)
        n_old, n_new = len(old.get(k, [])), len(new.get(k, []))
        pl = lambda n: f"{n} seed{'s' if n != 1 else ''}"
        sub = f"{pl(n_new)}, old on the same seeds" if n_new else f"old only, {pl(n_old)} (new not run)"
        if k == "random":
            sub = f"{pl(n_new or n_old)}, same code old and new"
        ax.set_title(f"{AN.NAMES[k]}\n{sub}", fontsize=9, color=INK, loc="left")
        ax.set_xlim(0, 100)
    for ax in axes.flat[len(kinds):]:
        ax.axis("off")
    for ax in axes[-1]:
        ax.set_xlabel("New spend ($k)", fontsize=9, color=INK)
    for ax in axes[:, 0]:
        ax.set_ylabel("Best alloy (% of optimum)", fontsize=9, color=INK)
    from matplotlib.lines import Line2D

    handles = [Line2D([], [], color=BLUE, lw=2.0, label="Optimized search (new), ±1 SE"),
               Line2D([], [], color=INK2, lw=1.5, ls=(0, (4, 3)), label="Stored list search (old)"),
               Line2D([], [], color=AQUA, lw=1.3, label="Random search (same in both)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.suptitle(f"Best alloy demonstrated against new spend, κ = {kappa:g}", x=0.01, ha="left", fontsize=11, color=INK)
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    fig.savefig(out, facecolor=SURF)
    plt.close(fig)


def nofloor(kappa, out):
    """Standard BO and tiered screening: stored search, optimized search, and optimized search
    with the GP's 0.25 output-scale floor removed; random in both panels."""
    old_r, new_r = AN.load("old", kappa), AN.load("new", kappa)
    pairs = [("ei", "ei_nofloor"), ("tiered", "tiered_nofloor")]
    if not any(b in new_r for _, b in pairs):
        return
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), dpi=170, sharey=True)
    for ax, (a, b) in zip(axes, pairs):
        style(ax)
        seeds = sorted({r["seed"] for r in new_r.get(b, [])} & {r["seed"] for r in new_r.get(a, [])})
        pick = lambda runs: AN.curves([r for r in runs if r["seed"] in seeds], kappa) if seeds else None
        rnd = pick(new_r.get("random", old_r.get("random", [])))
        if rnd is not None and len(rnd):
            ax.plot(X, mean_se(rnd)[0], color=AQUA, lw=1.3)
        co = pick(old_r.get(a, []))
        if co is not None and len(co):
            ax.plot(X, mean_se(co)[0], color=INK2, lw=1.5, ls=(0, (4, 3)))
        for k, col in ((a, BLUE), (b, ORANGE)):
            c = pick(new_r.get(k, []))
            if c is not None and len(c):
                m, se = mean_se(c)
                ax.fill_between(X, m - se, m + se, color=col, alpha=0.14, lw=0)
                ax.plot(X, m, color=col, lw=2.0)
        ax.set_title(f"{AN.NAMES[a]}, {len(seeds)} matched seeds", fontsize=9.5, color=INK, loc="left")
        ax.set_xlim(0, 100)
        ax.set_xlabel("New spend ($k)", fontsize=9, color=INK)
    axes[0].set_ylabel("Best alloy demonstrated (% of optimum)", fontsize=9, color=INK)
    from matplotlib.lines import Line2D

    handles = [Line2D([], [], color=BLUE, lw=2.0, label="optimized search, GP as stored (scale floor 0.25)"),
               Line2D([], [], color=ORANGE, lw=2.0, label="optimized search, GP without the floor"),
               Line2D([], [], color=INK2, lw=1.5, ls=(0, (4, 3)), label="stored list search"),
               Line2D([], [], color=AQUA, lw=1.3, label="random search")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=8.5)
    fig.suptitle(f"The GP's output-scale floor and an optimized EI, κ = {kappa:g}", x=0.01, ha="left", fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0.11, 1, 0.95))
    fig.savefig(out, facecolor=SURF)
    plt.close(fig)


if __name__ == "__main__":
    for kap in [float(v) for v in sys.argv[1:]] or [1.0]:
        headline(kap, HERE / f"rerun651_best_vs_spend_k{kap:g}_headline.png")
        panels(kap, HERE / f"rerun651_best_vs_spend_k{kap:g}_all.png")
        nofloor(kap, HERE / f"rerun651_nofloor_k{kap:g}.png")
