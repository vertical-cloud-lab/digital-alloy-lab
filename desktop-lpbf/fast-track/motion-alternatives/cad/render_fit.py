"""Side elevation of option A's piston drive at both ends of the stroke (fit_check.png), from the cached builds.

Looking along +x: y across (the rod at y 0, the stage toward +y), z up. Each part's tessellation is projected and
filled, so the picture is the parts' silhouettes, not a section.

Run (CadQuery env):  python render_fit.py   (after _build_cache.py; see fit_check.py)
"""
from __future__ import annotations

import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit_check as F  # noqa: E402

INK, INK2, GRID = "#1f1f1f", "#5c5c5c", "#d9d9d9"
CTX, CTX_DARK = "#c8c8c8", "#9a9a9a"            # context parts: box, gland, rails
STAGE, BRIDGE, MOVING = "#257de0", "#f47230", "#00b894"   # reference palette slots 1-3, in order
SHOW = [  # (name prefix, color, label or "", label anchor (y, z) offset)
    ("Saginaw SCE-16EL1208SSLP 304 box", CTX, "box floor", None),
    ("Rod gland plate", CTX_DARK, "gland plate MK-07", None),
    ("T-slot base and support rails", CTX, "base rail", None),
    ("Thorlabs MTS50/M-Z8 piston stage", STAGE, "MTS50/M-Z8 (on end)", None),
    ("MTS50 carriage", STAGE, "", None),
    ("MTS50 tower plate", BRIDGE, "tower plate + bracket plate", None),
    ("MTS50 L-arm", BRIDGE, "L-arm", None),
    ("Rod-end block", MOVING, "rod-end block", None),
    ("Piston rod", MOVING, "rod", None),
    ("AE sensor on the rod-end block", MOVING, "", None),
    ("Lead terminal block", MOVING, "", None),
]
YLIM, ZLIM = (-118, 112), (-280, -50)


def silhouettes(shape, tol=0.6):
    vs, ts = shape.tessellate(tol, 0.4)
    pts = [(v.y, v.z) for v in vs]
    return [[pts[a], pts[b], pts[c]] for a, b, c in ts]


def draw(ax, parts, title):
    for key, color, label, _ in SHOW:
        hits = [p for p in parts if p.name.startswith(key)]
        for p in hits:
            tris = silhouettes(p.shape)
            tris = [t for t in tris if any(YLIM[0] - 50 < y < YLIM[1] + 50 and ZLIM[0] - 50 < z < ZLIM[1] + 50 for y, z in t)]
            ax.add_collection(PolyCollection(tris, facecolors=color, edgecolors="none", linewidths=0, zorder=2))
    ax.axhline(0, color=GRID, lw=0.8)
    ax.set_xlim(*YLIM)
    ax.set_ylim(*ZLIM)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10, color=INK, loc="left")
    ax.set_xlabel("y (mm): rod axis at 0, the stage toward +y", fontsize=8, color=INK2)
    ax.set_ylabel("z (mm), powder plane at 0", fontsize=8, color=INK2)
    ax.tick_params(labelsize=7, colors=INK2)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.axvline(0, color=INK2, lw=0.6, ls=(0, (4, 3)), zorder=3)


def label(ax, text, xy, xytext, ha="left"):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=7.5, color=INK, ha=ha, va="center", zorder=5,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=1, shrinkB=0))


def main():
    import json
    parts_b = F.load(F.POSES["bottom"])
    parts_t = F.load(F.POSES["top"])
    res = json.loads((HERE / "fit_check.json").read_text()) if (HERE / "fit_check.json").exists() else {}
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 6.1), dpi=110, sharey=True)
    draw(axs[0], parts_b, "Stroke bottom: plate at -15, stage at 0 of its 50 mm")
    draw(axs[1], parts_t, "Stroke top: plate at +5, stage at 20 of 50")
    m = res.get("poses", {}).get("bottom", {}).get("moments", {})
    sy = m.get("screw_axis_y", 41.97)
    for ax, parts, pose in ((axs[0], parts_b, "bottom"), (axs[1], parts_t, "top")):
        bb = lambda key: F.byname(parts, key).shape.BoundingBox()  # noqa: E731
        blk, arm, ae, gl = bb("Rod-end block"), bb("MTS50 L-arm"), bb("AE sensor on"), bb("Rod gland plate")
        ax.axvline(sy, color=STAGE, lw=0.8, ls=(0, (2, 2)), zorder=3)
        ax.text(sy + 2, -276, f"lead screw, y {sy:.1f}", fontsize=7, color=INK2)
        ax.text(1.5, -276, "rod axis", fontsize=7, color=INK2)
        ax.text(-114, -57, "box floor", fontsize=7.5, color=INK, va="center")
        z_ae, z_blk, z_arm = ((-113, -146, -163) if pose == "bottom" else (-104, -118, -132))   # label rows, clear of each other
        label(ax, "gland plate MK-07", (-28, (gl.zmin + gl.zmax) / 2), (-114, -70))
        label(ax, "AE sensor", (ae.ymin + 2, (ae.zmin + ae.zmax) / 2), (-114, z_ae))
        label(ax, "rod-end block", (-19, blk.zmin + 4), (-114, z_blk))
        label(ax, "L-arm", (-18, arm.zmin + 3), (-114, z_arm))
        label(ax, "MTS50/M-Z8, on end", (44, -195), (66, -205))
        label(ax, "MTS50 carriage", (44, (bb("MTS50 carriage").zmin + bb("MTS50 carriage").zmax) / 2), (66, -128))
        label(ax, "tower plate", (60, -165), (66, -165))
        ax.text(66, -237.6, "bracket plate", fontsize=7.5, color=INK, va="center")
        ax.text(66, -257, "base rail", fontsize=7.5, color=INK, va="center")
        d = res.get("poses", {}).get(pose, {})
        if d and pose == "top":
            label(ax, f"block top {d['block_top_below_gland_mm']:.1f} mm\nunder the gland", (0, blk.zmax + 1), (-114, -86))
        if d and pose == "bottom":
            label(ax, f"L-arm {d['arm_bottom_above_bracket_plate_mm']:.0f} mm\nover the bracket plate", (-10, arm.zmin), (-114, -205))
    fig.suptitle("Option A: Thorlabs MTS50/M-Z8 piston beside the rod, FT-1 with the Ø40 bed (side view, CAD silhouettes)",
                 fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.012, "Blue: Thorlabs stage. Orange: the three bridge pieces (as modeled). Green: parts that ride on the carriage. "
             "Gray: box, gland and frame.\nFrom ft_model.py build('FT-1', piston='thorlabs', bed='d40'), pz -15 and +5; "
             "fit_check.py has the numbers.", fontsize=7, color=INK2, va="bottom")
    fig.tight_layout(rect=(0, 0.065, 1, 0.96))
    fig.savefig(HERE / "fit_check.png", dpi=110)
    print("wrote", HERE / "fit_check.png")


if __name__ == "__main__":
    main()
