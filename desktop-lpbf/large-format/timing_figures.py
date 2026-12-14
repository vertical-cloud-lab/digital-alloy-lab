"""Figures for the timing model (issue 441). Run timing_model.py first.

    python desktop-lpbf/large-format/timing_figures.py

Writes out/timing/fig_build_time_vs_size.png, fig_time_split.png and fig_recoat_share_vs_lasers.png,
plus fig_recoat_share_vs_lasers.csv (the data behind the third figure). Colors are the dataviz skill's
validated categorical palette (light), assigned to the same architecture in every panel.
"""

import csv
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "timing"
sys.path.insert(0, str(HERE))
import timing_model as tm  # noqa: E402

TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
SERIES = [  # (machine id, legend label, color): fixed order, never cycled
    ("array", "Fixed galvo array sized to the part (16 lasers at 1 m, 36 at 2 m)", "#257de0"),
    ("gantry8", "Moving gantry, 8 heads (the concept)", "#f47230"),
    ("headxy4", "Roaming heads with local levelers, 4", "#00b894"),
    ("rotary8x2", "Rotary helical bed, 8 lasers, 2 stations", "#f2a600"),
    ("tiles2", "Step-and-repeat tiles, 2 lasers", "#ee7fac"),
    ("lpded", "Laser powder DED, one 2-3 kW head", "#008a17"),
    ("wded", "Wire arc DED, one torch", "#6a4ce2"),
]
PARTS = [("ring", "Ring (adapter-ring-like)"), ("nozzle", "Channel-wall nozzle"),
         ("truss", "Lattice frame, 3 % solid (no DED)"), ("block", "Dense manifold, 25 % solid")]


def style(ax):
    ax.set_facecolor("white")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=TEXT2, labelsize=8)
    ax.grid(True, which="major", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def load(tag=""):
    rows = list(csv.DictReader(open(OUT / f"builds{tag}.csv")))
    for r in rows:
        for k, v in r.items():
            try:
                r[k] = float(v)
            except (TypeError, ValueError):
                pass
    return rows


MAT_NAMES = {"in": "IN718", "ti": "Ti-6Al-4V", "al": "AlSi10Mg"}


def fig_build_time(rows, mat="in"):
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.9), sharey=True)
    for ax, (kind, title) in zip(axes, PARTS):
        style(ax)
        for mid, label, color in SERIES:
            pts = sorted((r["D_mm"], r["hours"]) for r in rows
                         if r["material"] == mat and r["part"] == kind and r["machine"] == mid
                         and str(r.get("ded_applicable", "1")) not in ("0", "0.0"))
            if not pts:
                continue
            x, y = zip(*pts)
            ax.plot(np.array(x) / 1000, y, color=color, lw=2, solid_capstyle="round", label=label,
                    marker="o", ms=4.5, mec="white", mew=1.2)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_title(title, fontsize=9.5, color=TEXT, loc="left")
        ax.set_xlabel("part size D (m)", fontsize=8.5, color=TEXT2)
        ax.set_xticks([0.25, 0.5, 1, 2, 3])
        ax.set_xticklabels(["0.25", "0.5", "1", "2", "3"])
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        for h, lab in ((24, "1 day"), (168, "1 week"), (720, "1 month")):
            ax.axhline(h, color=TEXT2, lw=1.0, ls=(0, (6, 4)), zorder=0)
            if kind == PARTS[-1][0]:
                # label the reference lines outside the last panel, where no data can collide with them
                ax.text(1.02, h, lab, fontsize=7.5, color=TEXT2, va="center",
                        transform=ax.get_yaxis_transform(), clip_on=False)
    axes[0].set_ylabel("build time (h)", fontsize=8.5, color=TEXT2)
    h, l = axes[1].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, fontsize=8, labelcolor=TEXT)
    fig.suptitle(f"Build time against part size, {MAT_NAMES.get(mat, mat)}: 1 kW lasers, 80 um layers, "
                 "spreading at 100 mm/s (timing_model.py)", fontsize=10.5, color=TEXT, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.12, 0.965, 0.95))
    fig.savefig(OUT / f"fig_build_time_vs_size_{mat}.png", dpi=150, facecolor="white")
    plt.close(fig)


def fig_split(rows, cases=(("in", "nozzle", 1000), ("ti", "ring", 2000))):
    comps = [("lase", "lasing (all lasers busy)", "#257de0"), ("powder", "powder handling with lasers idle", "#f47230"),
             ("check", "blocking check, re-leveling", "#00b894"), ("other", "moves between tiles", "#f2a600")]
    order = ["array", "array-check", "gantry8-fixed", "gantry8", "gantry2x4", "headxy4-block", "headxy4", "tiles2",
             "rotary8", "rotary8x2"]
    fig, axes = plt.subplots(1, len(cases), figsize=(13, 4.6), sharey=True)
    for ax, (mat, kind, D) in zip(axes, cases):
        style(ax)
        ax.grid(True, axis="x", color=GRID, linewidth=0.8)
        ax.grid(False, axis="y")
        ys, labels = [], []
        for i, mid in enumerate(order):
            r = next((r for r in rows if r["material"] == mat and r["part"] == kind and r["D_mm"] == D and r["machine"] == mid), None)
            if r is None:
                continue
            y = len(order) - i
            left = 0.0
            # time attributed: lasing = laser-busy time / lasers (for gantry/rotary the rest is wait)
            wall = r["hours"]
            parts = {"lase": r["lase"] / 3600, "powder": r["powder"] / 3600, "check": r["check"] / 3600,
                     "other": r["other"] / 3600}
            tot = sum(parts.values())
            scale = wall / tot if tot > 0 else 1.0
            for key, lab, color in comps:
                w = parts[key] * scale
                if w <= 0:
                    continue
                ax.barh(y, w, left=left, height=0.62, color=color, edgecolor="white", linewidth=2,
                        label=lab if (ax is axes[0] and i == 0) or False else None)
                left += w
            n = int(r.get("n_lasers") or 0)
            ax.text(left + wall * 0.01, y, f"{wall:,.0f} h, {n} lasers", va="center", fontsize=7.5, color=TEXT)
            ys.append(y)
            labels.append(next(m["label"] for m in MACH if m["id"] == mid))
        ax.set_yticks(ys)
        ax.set_yticklabels([short(l) for l in labels], fontsize=7.8, color=TEXT)
        ax.tick_params(axis="y", length=0)
        name = MAT_NAMES[mat]
        ax.set_title(f"{name} {kind}, {D/1000:g} m", fontsize=9.5, color=TEXT, loc="left")
        ax.set_xlabel("build time (h)", fontsize=8.5, color=TEXT2)
        ax.margins(x=0.25)
    handles = [matplotlib.patches.Patch(color=c, label=l) for _, l, c in comps]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=8, labelcolor=TEXT)
    fig.suptitle("Where the build time goes (timing_model.py; spreading at 100 mm/s)", fontsize=10.5, color=TEXT,
                 x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    fig.savefig(OUT / "fig_time_split.png", dpi=150, facecolor="white")
    plt.close(fig)


def short(label):
    rep = {
        "Fixed galvo array sized to the part (one 1 kW laser per 400 mm field), full-bed recoat": "Fixed galvo array",
        "As array, plus a blocking check each layer": "Fixed array + blocking check",
        "Moving gantry (the concept): 8 x 1 kW heads on their own carriages, slot doser": "Moving gantry, 8 movable heads",
        "Moving gantry: 8 x 1 kW heads fixed along the bridge": "Moving gantry, 8 fixed heads",
        "Moving gantry: a train of 2 bridges x 4 heads (8 x 1 kW), each bridge lays and lases its own layer": "Gantry train, 2 bridges x 4 heads",
        "Roaming heads: 4 x 1 kW, check blocks the laser": "Roaming heads (4), blocking check",
        "Roaming heads: 4 x 1 kW, each with a local leveler, check pipelined": "Roaming heads (4), pipelined",
        "Step-and-repeat tiles: 2 x 1 kW per tile head, local recoat": "Step-and-repeat tiles (2 lasers)",
        "Rotary helical bed: 8 x 1 kW fixed galvos (rings, nozzles)": "Rotary helical bed, 1 station",
        "Rotary helical bed, 8 x 1 kW, two doser/leveler stations (2-start helix)": "Rotary helical bed, 2 stations",
    }
    return rep.get(label, label[:40])


def fig_recoat_share():
    """Share of build time spent recoating on a fixed 1.1 m bed against the number of lasers (ideal balance)."""
    V, _ = tm.read_kv(HERE / "timing_inputs.csv")
    base = {"kind": "fixed", "group": "x", "label": "x", "laser_class": "1k", "bed_x": 1100, "bed_y": 1100,
            "bed_z": 1e9, "nx": 1, "ny": 1, "overlap_mm": 0, "scaled": 0}
    rec = 4 + 1100 / 100.0
    rows = []
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    style(ax)
    colors = ["#257de0", "#f47230", "#00b894", "#f2a600"]
    for (kind, title), color in zip(PARTS, colors):
        part = tm.Part(kind, 1000)
        xs, ys_ = [], []
        for n in (1, 2, 4, 8, 16, 32, 64):
            m = dict(base, n_lasers=n, recoat_s=rec)
            r = tm.build(part, "in", m, V, nz=8, pix=max(4.0, 1000 / 160))
            share = r["powder"] / r["wall"]
            xs.append(n)
            ys_.append(100 * share)
            rows.append({"part": kind, "lasers": n, "recoat_share_pct": round(100 * share, 1), "hours": round(r["hours"], 1)})
        ax.plot(xs, ys_, color=color, lw=2, marker="o", ms=4.5, mec="white", mew=1.2, label=title)
        ax.text(xs[-1] * 1.08, ys_[-1], title.split(" (")[0].split(",")[0], fontsize=7.5, color=TEXT, va="center")
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16, 32, 64])
    ax.set_xticklabels(["1", "2", "4", "8", "16", "32", "64"])
    ax.set_xlim(0.8, 160)
    ax.set_ylim(0, 100)
    ax.set_xlabel("lasers over the bed (ideal load balance)", fontsize=8.5, color=TEXT2)
    ax.set_ylabel("share of build time spent recoating (%)", fontsize=8.5, color=TEXT2)
    ax.set_title(f"1 m parts in IN718 on a 1.1 m bed, 80 um layers, {rec:.0f} s recoat", fontsize=9.5, color=TEXT, loc="left")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left", labelcolor=TEXT)
    fig.tight_layout()
    fig.savefig(OUT / "fig_recoat_share_vs_lasers.png", dpi=150, facecolor="white")
    plt.close(fig)
    with open(OUT / "fig_recoat_share_vs_lasers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


MACH = tm.read_machines(HERE / "machines.csv")

if __name__ == "__main__":
    rows = load()
    for mat in ("in", "ti", "al"):
        fig_build_time(rows, mat)
    fig_split(rows)
    rs = fig_recoat_share()
    for r in rs:
        print(r)
