"""Two figures for the README (issue 389): the sweep's speed-shear trade-off and the peak shear on three meshes.

  python figures.py      # out/fig_sweep_T3.png, out/fig_mesh.png
"""
from __future__ import annotations

import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
# the reference palette's first categorical slots (light mode), text and grid inks
S1, S2, S3, S4 = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
LIFT, TARGET = 0.118, 0.094


def _style(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def sweep_fig(plate="T3"):
    pts = {"s": [], "b": [], "t": []}
    named = {}
    for p in sorted((OUT / "cases").glob(f"sw_{plate}_*.json")):
        m = json.loads(p.read_text())
        if "error" in m or "x" not in m:
            continue
        x, y = m["shear"]["plate"]["max"], 100 * m["sheet"]["z3"]["share_ge_2p5"]
        tag = m["name"].split("_")[-1]
        pts[tag[0]].append((x, y))
        named[tag] = (x, y)
    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
    _style(ax)
    lab = {"s": f"Sobol ({len(pts['s'])})", "b": f"SAASBO ({len(pts['b'])})", "t": f"targeted ({len(pts['t'])})"}
    for k, c in (("s", S1), ("b", S2), ("t", S3)):
        if pts[k]:
            xs, ys = zip(*pts[k])
            ax.scatter(xs, ys, s=30, color=c, edgecolor="white", linewidth=1.0, label=lab[k], zorder=3)
    for xv, txt in ((TARGET, "0.094 Pa: full shear score"), (LIFT, "0.118 Pa: 63 µm powder lifts")):
        ax.axvline(xv, color=INK2, lw=1.0, ls=(0, (4, 3)), zorder=1)
        ax.text(xv - 0.003, 22, txt, color=INK2, fontsize=8, va="bottom", ha="right", rotation=90)
    for tag, txt, tx, ty in (("t001", "5.3 mm slot flush with the bed,\n15 mm before the plate, 100 L/min", 0.175, 74),
                             ("t002", "the same, 7 mm before the plate", 0.175, 104),
                             ("s007", "4 mm slot 13° down, 30 mm before the plate", 0.175, 50)):
        if tag in named:
            x, y = named[tag]
            ax.annotate(txt, (x, y), (tx, ty), fontsize=8, color=INK, va="center",
                        arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8, shrinkA=2, shrinkB=4))
    ax.set_xlim(0, 0.3)
    ax.set_ylim(-3, 112)
    ax.set_xlabel("peak wall shear on the plate (Pa)", color=INK, fontsize=10)
    ax.set_ylabel("plate at ≥ 2.5 m/s, 3 mm up (%)", color=INK, fontsize=10)
    ax.set_title(f"Even-slot sweep on the {plate} bed: 2D centre-plane cases, medium mesh", color=INK, fontsize=11,
                 loc="left")
    ax.legend(frameon=False, fontsize=8, loc="lower right", bbox_to_anchor=(1.0, 0.12), labelcolor=INK)
    n_off = sum(1 for k in pts for x, _ in pts[k] if x > 0.3)
    if n_off:
        ax.text(0.299, -2, f"{n_off} points beyond 0.3 Pa not shown", color=INK2, fontsize=7, ha="right", va="bottom")
    fig.tight_layout()
    fig.savefig(OUT / f"fig_sweep_{plate}.png")
    plt.close(fig)


def mesh_fig(names=(("REF_T3", "T3, current slot (fix 2)"), ("U120_T3", "T3, even 120 x 4 slot"),
                    ("OPT_T3", "T3, sweep's best (128 x 5 flush)"), ("U45_D40", "Ø40, flat MK-11 (even 45 x 4)"))):
    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
    _style(ax)
    cols = (S1, S2, S3, S4)
    for (n, lab), c in zip(names, cols):
        p = OUT / "studies" / f"{n}.json"
        if not p.exists():
            continue
        st = json.loads(p.read_text())
        L = st["levels"]
        have = [l for l in ("xcoarse", "coarse", "medium", "fine") if l in L]
        xs = [L[l]["cells"] / 1e6 for l in have]
        ys = [L[l]["metrics"]["tau_max_plate_Pa"] for l in have]
        ax.plot(xs, ys, color=c, lw=2.0, marker="o", ms=6, mec="white", mew=1.0, zorder=3, label=lab)
        ax.text(xs[-1] * 1.04, ys[-1], lab, color=INK, fontsize=8, va="center")
    ax.axhline(LIFT, color=INK2, lw=1.0, ls=(0, (4, 3)))
    ax.text(0.105, LIFT + 0.002, "0.118 Pa: 63 µm powder lifts", color=INK2, fontsize=8)
    ax.axhline(TARGET, color=INK2, lw=1.0, ls=(0, (1, 2)))
    ax.text(0.105, TARGET + 0.002, "0.094 Pa", color=INK2, fontsize=8)
    ax.set_xscale("log")
    ax.set_xlim(0.1, 6)
    ax.set_xlabel("cells (millions, half the chamber)", color=INK, fontsize=10)
    ax.set_ylabel("peak wall shear on the plate (Pa)", color=INK, fontsize=10)
    ax.set_title("Peak plate shear on three meshes (3D)", color=INK, fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="lower right", labelcolor=INK)
    fig.tight_layout()
    fig.savefig(OUT / "fig_mesh.png")
    plt.close(fig)


if __name__ == "__main__":
    sweep_fig()
    mesh_fig()
    print(OUT / "fig_sweep_T3.png", OUT / "fig_mesh.png")
