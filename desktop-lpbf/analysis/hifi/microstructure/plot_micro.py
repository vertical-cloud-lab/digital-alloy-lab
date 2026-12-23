"""Figure for the issue 503 ExaCA runs (simulated): transverse mid-section grain maps and the grain statistics.

Rows 1-2: the YZ section at mid-length of the 5-track, 10-layer patch for each alloy on the 200 C and the 25 C plate
(each grain a random color; cells that never melted light gray). Row 3: the nucleated (equiaxed) volume share, the
area-weighted grain size in that section, and the median cooling rate of each cell's last solidification (Finch), by
alloy and plate temperature, all in the bulk window that post_micro.py uses.

    python plot_micro.py out/micro/micro_summary.csv out/micro/sections --out out/micro.png
"""
from __future__ import annotations

import argparse
import csv
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

TEXT, TEXT2, GRID, GRAY = "#191919", "#666666", "#e4e4e4", "#efefef"
C25, C200 = "#257de0", "#f47230"          # categorical slots 1 and 2 (dataviz reference palette)
ALLOYS = ["6061", "7075", "2024", "AlMg5083"]
LABEL = {"6061": "6061", "7075": "7075", "2024": "2024", "AlMg5083": "5083"}


def grain_rgb(g, layer, seed=3):
    """Random color per grain ID (identity, not magnitude); never-melted cells light gray."""
    u, inv = np.unique(g, return_inverse=True)
    rng = np.random.default_rng(seed)
    hsv = np.c_[rng.random(len(u)), 0.45 + 0.4 * rng.random(len(u)), 0.55 + 0.4 * rng.random(len(u))]
    rgb = matplotlib.colors.hsv_to_rgb(hsv)[inv.reshape(g.shape)]
    rgb[layer < 0] = matplotlib.colors.to_rgb(GRAY)
    return rgb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("summary")
    ap.add_argument("sections")
    ap.add_argument("--out", default="out/micro.png")
    a = ap.parse_args()
    rows = {r["case"]: r for r in csv.DictReader(open(a.summary))}
    plt.rcParams.update({"font.size": 8.5, "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
                         "ytick.color": TEXT2, "axes.edgecolor": TEXT2})
    fig = plt.figure(figsize=(12, 8.2))
    gs = fig.add_gridspec(3, 12, height_ratios=[1, 1, 1.0], hspace=0.42, wspace=0.6, top=0.93)
    for r, (T, tag) in enumerate(((200, "T200"), (25, "T25"))):
        for k, al in enumerate(ALLOYS):
            ax = fig.add_subplot(gs[r, 3 * k:3 * k + 3])
            p = pathlib.Path(a.sections) / f"{al}-{tag}_yz.npz"
            if not p.exists():
                ax.set_axis_off(); continue
            d = np.load(p)
            g, lay, y, z = d["grain"], d["layer"], d["axis"], d["z"]
            ax.imshow(grain_rgb(g, lay), origin="lower", interpolation="nearest",
                      extent=[y[0] * 1e6, y[-1] * 1e6, z[0] * 1e6, z[-1] * 1e6])
            ax.set_title(f"{LABEL[al]}, {T} °C plate", fontsize=9, color=TEXT, loc="left")
            ax.set_xlabel("y across the tracks (µm)")
            if k == 0:
                ax.set_ylabel("z, build direction (µm)")
            else:
                ax.set_yticklabels([])
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
    # statistics row
    metrics = [("nucleated_vol_frac", "nucleated (equiaxed) volume share", 1.0, "{:.2f}"),
               ("yz_ecd_areaw_um", "grain size, area-weighted ECD, 5 sections (µm)", 1.0, "{:.0f}"),
               ("cr_last_median_K_s", "median cooling rate (10$^5$ K/s)", 1e-5, "{:.1f}")]
    for m, (key, title, scale, fmt) in enumerate(metrics):
        ax = fig.add_subplot(gs[2, 4 * m:4 * m + 4])
        xs = np.arange(len(ALLOYS))
        for off, tag, col, lab in ((-0.19, "T25", C25, "25 °C plate"), (0.19, "T200", C200, "200 °C plate")):
            vals = [float(rows[f"{al}-{tag}"][key]) * scale if f"{al}-{tag}" in rows else np.nan for al in ALLOYS]
            bars = ax.bar(xs + off, vals, width=0.36, color=col, label=lab, edgecolor="white", linewidth=1.0)
            for b, v in zip(bars, vals):
                if np.isfinite(v):
                    ax.text(b.get_x() + b.get_width() / 2, v, fmt.format(v), ha="center", va="bottom", fontsize=7, color=TEXT2)
        ax.set_xticks(xs, [LABEL[al] for al in ALLOYS])
        ax.set_title(title, fontsize=9, color=TEXT, loc="left")
        ax.grid(True, axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        top = np.nanmax([float(rows[f"{al}-{t}"][key]) * scale for al in ALLOYS for t in ("T25", "T200") if f"{al}-{t}" in rows])
        ax.set_ylim(0, top * 1.3)
        if m == 0:
            ax.legend(frameon=False, fontsize=8, loc="upper left", ncols=2)
    fig.suptitle("ExaCA grain structure on Finch thermal histories (simulated): 5 tracks × 10 layers, 261 W at the bed, "
                 "1.25 m/s, 110 µm spot, A = 0.3. Maps: transverse section at mid-length", fontsize=10, color=TEXT,
                 x=0.06, y=0.985, ha="left")
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=130, bbox_inches="tight")
    print("wrote", a.out)


if __name__ == "__main__":
    main()
