#!/usr/bin/env python3
"""Figures for the second back-reflection study (issue 451), from the tables the other scripts wrote (out/*.json,
out/stray_map_*.npz) and, for the maps, the same surface models (returns.py, surfaces.py).

  img/core_map.png       watts into the fiber core over the T3 plate and the lens axis: polished, as-machined,
                         glass-bead blasted, powder, and a melt pool scanned outward or toward the axis
  img/pool_direction.png a melt pool's return against the angle between the hatch and "outward", by radius
  img/pool_ripple.png    the worst core return with the hatch rule for each ripple, head level and tilted 1 and 3 deg
  img/tilt_sweep.png     the smooth pool's worst core and cladding watts against the head tilt, a wedged window, and
                         the rippled pools' range at 0, 1 and 3 deg
  img/stray_parts.png    where the light a plate scatters lands (mean watts on each part over the T3 blanks)
  img/stray_map.png      mean W/cm2 on the slide holder's and door's undersides, seen from below
  img/design_steps.png   the worst power into the core as the changes are added one at a time

Run: /path/to/python desktop-lpbf/analysis/optics/back-reflection/sim/figures.py   (about 2 min)
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import beamline as B  # noqa: E402
import returns as RT  # noqa: E402
import run_pool as RP  # noqa: E402
import surfaces as S  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, LogNorm  # noqa: E402

OUT = HERE.parent / "out"
IMG = HERE.parent / "img"
IMG.mkdir(exist_ok=True)

# the first study's palette (return_model.py), so the folder's figures read as one set
INK, INK2, SURF, GRID = "#0b0b0b", "#52514e", "#fcfcfb", "#e7e7e7"
C1, C2, C3, C4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
SEQ = LinearSegmentedColormap.from_list("seqblue", ["#eaf2fb", "#9cc3ee", "#2a78d6", "#0e3f7a"])
AX = np.array(B.Config().axis)
KS = (0.58, 0.72, 0.86)


def style(ax):
    ax.set_facecolor(SURF)
    ax.spines[["top", "right"]].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#c2c2c2")
    ax.tick_params(colors=INK2, labelsize=7)


def outline(ax, keepout=True):
    x0, x1, y0, y1 = RT.PLATE
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=INK, lw=0.9))
    for (a, b, c, d) in RT.BLANKS:
        ax.add_patch(plt.Rectangle((a, c), b - a, d - c, fill=False, ec=INK2, lw=0.6, ls=(0, (2, 2))))
    ax.plot(*AX, marker="+", ms=8, mew=1.4, color=C2, ls="none")
    if keepout:
        t = np.linspace(0, 2 * math.pi, 200)
        ax.plot(AX[0] + 15 * np.cos(t), AX[1] + 15 * np.sin(t), color=C2, lw=0.9, ls=(0, (3, 2)))


# ---------------------------------------------------------------------------------------------------------------
# 1. maps of watts into the core
# ---------------------------------------------------------------------------------------------------------------
def core_maps():
    xs = np.arange(-60.0, 60.01, 1.0)
    ys = np.arange(-50.0, 36.01, 1.0)
    X, Y = np.meshgrid(xs, ys)
    xy = np.c_[X.ravel(), Y.ravel()]
    fam = RT.families(n_real=32)
    maps = {}
    for key in ("polished", "milled_x", "blasted", "powder"):
        w = np.zeros(len(xy))
        for k in KS:
            W, _ = RT.core_watts(B.Config(k2=k), fam[key], xy)
            w = np.maximum(w, W)
        maps[key] = w.reshape(X.shape)
    # melt pool: worst over shapes, with the hatch at each point outward (within 22.5 deg), or >= 90 deg from it
    g = S.Grid(1024, 0.5)
    Ts = RT.stack_T(B.Config())
    scale = RT.P_LASER * RT.T_LENS * Ts * RP.R_LIQ * Ts * RT.T_LENS
    al = {k: RT.geometry(B.Config(k2=k), xy)["alpha"] for k in KS}
    rel = xy - AX
    out_dir = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))
    w_out = np.zeros(len(xy))
    w_rule = np.zeros(len(xy))
    for d in (1.0, 2.0, 5.0, 10.0, 20.0):
        for wd in (40.0, 60.0):
            for L in (0.0, 10.0, 20.0, 40.0):
                for sd in range(0, 360, 45):
                    a, eta = S.core_map(g, S.pool_surface(g, d, wd, L, sd))
                    diff = np.abs((sd - out_dir + 180) % 360 - 180)
                    for k in KS:
                        W = scale * S.eta_at(a, eta, al[k][:, 0], al[k][:, 1])
                        w_out = np.where(diff <= 22.5, np.maximum(w_out, W), w_out)
                        w_rule = np.where(diff >= 90.0, np.maximum(w_rule, W), w_rule)
    maps["pool_out"] = w_out.reshape(X.shape)
    maps["pool_rule"] = w_rule.reshape(X.shape)
    np.savez_compressed(OUT / "core_maps.npz", xs=xs, ys=ys, **maps)
    return xs, ys, maps


def fig_core_map(xs, ys, maps):
    titles = {"polished": "polished plate (Rq 0.02 µm)",
              "milled_x": "as machined, tool marks along x",
              "blasted": "glass-bead blasted (Rq 2 µm)",
              "pool_out": "melt pool, hatch scanned outward",
              "pool_rule": "melt pool, hatch ≥ 90° from outward",
              "powder": "powder layer"}
    fig, axs = plt.subplots(2, 3, figsize=(11.0, 5.6), dpi=150, sharex=True, sharey=True)
    fig.patch.set_facecolor(SURF)
    norm = LogNorm(1e-3, 400)
    for a_, key in zip(axs.ravel(), titles):
        style(a_)
        z = np.clip(maps[key], 1e-4, None)
        im = a_.pcolormesh(xs, ys, z, cmap=SEQ, norm=norm, shading="auto", rasterized=True)
        outline(a_)
        m = (np.abs(xs[None, :]) <= 52) & RT.in_blanks(np.c_[np.repeat(xs[None, :], len(ys), 0).ravel(),
                                                             np.repeat(ys[:, None], len(xs), 1).ravel()]).reshape(
            len(ys), len(xs))
        wb = float(maps[key][m].max())
        txt = f"over the blanks ≤ {wb:.2g} W" if wb >= 0.01 else f"over the blanks ≤ {wb:.1e} W"
        a_.text(-56, 36.5, txt, fontsize=7, color=INK, va="bottom")
        a_.set_title(titles[key], fontsize=8.5, color=INK, loc="left")
        a_.set_aspect("equal")
        a_.set_xlim(xs[0], xs[-1])
        a_.set_ylim(ys[0], 44.0)
    for a_ in axs[1]:
        a_.set_xlabel("machine x (mm)", fontsize=7.5, color=INK2)
    for a_ in axs[:, 0]:
        a_.set_ylabel("machine y (mm)", fontsize=7.5, color=INK2)
    axs[0, 0].annotate("lens axis", AX + np.array([3.0, -9.0]), fontsize=6.8, color=INK2)
    axs[0, 0].annotate("15 mm\nkeep-out", AX + np.array([-14.0, 0.0]), xytext=(-57.0, -47.0), fontsize=6.8,
                       color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    cb = fig.colorbar(im, ax=axs, shrink=0.8, pad=0.015)
    cb.set_label("W into the fiber core at 400 W (worst over k 0.58–0.86)", fontsize=7.5, color=INK2)
    cb.ax.tick_params(labelsize=7, colors=INK2)
    fig.suptitle("Where on the bed a return reaches the fiber core: the T3 plate (solid), its three blanks (dashed), "
                 "the lens axis (+).\nThe pool's rings are interference in the idealized smooth dimple; the worst over "
                 "shapes is what counts", fontsize=9, color=INK, x=0.06, ha="left")
    fig.savefig(IMG / "core_map.png", facecolor=SURF, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------------
# 2. the pool's return against the hatch direction
# ---------------------------------------------------------------------------------------------------------------
def fig_pool_direction():
    d = json.loads((OUT / "pool_direction.json").read_text())
    ang = np.array(d["angle_from_outward_deg"])
    rows = []
    na = d["near_axis"]
    for want in ((4, 6), (10, 12), (14, 16)):
        i = [tuple(b) for b in na["bands_mm"]].index(want)
        rows.append((f"{want[0]}–{want[1]} mm", np.array(na["worst_W"][i])))
    for want in ((16, 20), (30, 40), (50, 81)):
        i = [tuple(b) for b in d["bands_mm"]].index(want)
        rows.append((f"{want[0]}–{want[1]} mm", np.array(d["worst_W"][i])))
    cols = ["#0e3f7a", "#1b5fb0", "#2a78d6", "#5e9be3", "#8fb9ec", "#b9d3f3"]
    fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=150)
    fig.patch.set_facecolor(SURF)
    style(ax)
    ax.axvspan(90, 180, color=C3, alpha=0.08, lw=0)
    ax.axvline(90, color=C3, lw=1.0)
    ax.text(93, 250, "passes ftctl's direction rule\n(hatch at least 90° from outward)", fontsize=7, color=INK2,
            va="top")
    ends = np.log10([w[-1] for _, w in rows])
    pos = ends.copy()
    for _ in range(80):                                   # push end labels apart to 0.1 decades
        for i in np.argsort(ends)[::-1]:
            for j in range(len(pos)):
                if i != j and abs(pos[i] - pos[j]) < 0.1:
                    lo, hi = (i, j) if pos[i] < pos[j] else (j, i)
                    pos[lo] -= 0.005
                    pos[hi] += 0.005
    for (lab, w), c, yl in zip(rows, cols, pos):
        ax.plot(ang, w, color=c, lw=2.0, marker="o", ms=3.0)
        ax.annotate(lab, (180, 10 ** yl), xytext=(4, 0), textcoords="offset points", fontsize=7, color=INK,
                    va="center", annotation_clip=False)
    ax.set_yscale("log")
    ax.set_ylim(0.1, 300)
    ax.set_xlim(0, 180)
    ax.set_xticks(range(0, 181, 30))
    ax.set_xlabel("angle between the hatch direction and \"outward\" (away from the lens axis), degrees", fontsize=7.5,
                  color=INK2)
    ax.set_ylabel("W into the fiber core at 400 W (worst pool)", fontsize=7.5, color=INK2)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_title("A smooth melt pool is a mirror: when the hatch runs outward, the wall the beam rides faces the lens.\n"
                 "Worst over depth 1–20 µm, width 40–60 µm, lag 0–40 µm and k 0.58–0.86, by distance from the lens "
                 "axis",
                 fontsize=8.5, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(IMG / "pool_direction.png", facecolor=SURF)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------------
# 3. where scattered light lands
# ---------------------------------------------------------------------------------------------------------------
SHORT = {"slot nozzle (6061 on PEEK)": "slot nozzle",
         "exhaust collector (6061 on PEEK)": "exhaust collector",
         "hopper, parked (304)": "hopper (parked)",
         "slide holder underside (6061)": "slide holder, underside",
         "slide holder outer wall (6061)": "slide holder, outer wall",
         "slide holder bore (6061)": "slide holder, bore",
         "window clamp ring and seat (6061, FKM O-rings)": "window clamp ring, O-rings",
         "flange and beam tube (6061)": "flange and beam tube",
         "lens collar (6061)": "lens collar",
         "lens nose (outside the Ø70 exit)": "lens nose",
         "into the lens (returns.py)": "into the lens",
         "door underside (steel)": "door underside",
         "camera window (MK-19, FESH1000 behind it)": "camera window",
         "box walls": "box walls"}


def fig_stray_parts():
    st = json.loads((OUT / "stray.json").read_text())
    parts = st["parts"]
    fams = (("polished k 0.58", "polished", C2), ("milled_x k 0.58", "as machined, marks along x", C4),
            ("blasted k 0.58", "glass-bead blasted", C1), ("powder k 0.58", "powder layer", C3))
    order = sorted(parts, key=lambda p: -st["surfaces"]["blasted k 0.58"]["mean_W"][p])
    FLOOR = 0.01
    fig, ax = plt.subplots(figsize=(7.6, 4.8), dpi=150)
    fig.patch.set_facecolor(SURF)
    style(ax)
    yy = np.arange(len(order))[::-1]
    for j, (key, lab, c) in enumerate(fams):
        v = np.array([st["surfaces"][key]["mean_W"][p] for p in order])
        v = np.where(v > FLOOR, v, np.nan)
        ax.plot(v, yy + (j - 1.5) * 0.12, ls="none", marker="o", ms=5.5, mfc=c, mec=SURF, mew=0.8, label=lab)
    ax.set_yticks(yy)
    ax.set_yticklabels([SHORT[p] for p in order], fontsize=7.2, color=INK)
    ax.set_xscale("log")
    ax.set_xlim(FLOOR, 400)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_xlabel("mean watts on the part over the T3 blanks, 400 W at the plate, k 0.58 (left off: < 0.01 W)",
                  fontsize=7.5, color=INK2)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    ax.set_title("Where the light a plate sends back lands. A polished plate's mirror beam walks over the holder,\n"
                 "tube and lens nose (up to 320 W on one part); a blasted plate spreads it, mostly onto the door",
                 fontsize=8.5, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(IMG / "stray_parts.png", facecolor=SURF)
    plt.close(fig)


def fig_stray_map():
    fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.9), dpi=150, sharey=True)
    fig.patch.set_facecolor(SURF)
    norm = LogNorm(1e-3, 10)
    for a_, (name, lab) in zip(axs, (("polished", "polished plate"), ("blasted", "glass-bead blasted plate"))):
        d = np.load(OUT / f"stray_map_{name}.npz")
        style(a_)
        H = np.where(d["H"] > 1e-4, d["H"], np.nan)
        im = a_.pcolormesh(d["xe"], d["ye"], H, cmap=SEQ, norm=norm, shading="flat", rasterized=True)
        outline(a_, keepout=False)
        t = np.linspace(0, 2 * math.pi, 200)
        for r in (46.0, 60.0):
            a_.plot(B.SLIDE_C[0] + r * np.cos(t), B.SLIDE_C[1] + r * np.sin(t), color=INK2, lw=0.7)
        a_.set_title(f"{lab}: up to {np.nanmax(H):.1f} W/cm²", fontsize=8.5, color=INK, loc="left")
        a_.set_aspect("equal")
        a_.set_xlabel("machine x (mm)", fontsize=7.5, color=INK2)
    axs[0].set_ylabel("machine y (mm)", fontsize=7.5, color=INK2)
    axs[0].annotate("slide holder,\nØ92 bore to Ø120", (B.SLIDE_C[0] + 40, B.SLIDE_C[1] + 40),
                    xytext=(110, 110), fontsize=6.8, color=INK2,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    axs[1].annotate("camera port", (-95, -50), xytext=(-185, -95), fontsize=6.8, color=INK2,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    cb = fig.colorbar(im, ax=axs, shrink=0.85, pad=0.015)
    cb.set_label("W/cm² on the holder's and door's undersides", fontsize=7.5, color=INK2)
    cb.ax.tick_params(labelsize=7, colors=INK2)
    fig.suptitle("Scattered light on the slide holder's and door's undersides, seen from below: the mean over the T3 "
                 "blanks (400 W, k 0.58)", fontsize=9, color=INK, x=0.06, ha="left")
    fig.savefig(IMG / "stray_map.png", facecolor=SURF, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------------------
# 4. the design steps
# ---------------------------------------------------------------------------------------------------------------
def fig_design_steps():
    d = json.loads((OUT / "design.json").read_text())
    base = d["baseline"]
    names = {"plate": "the plate", "plate (1 % of spots)": "machining-mark bursts (1 % of spots)",
             "pool": "the melt pool", "keyhole": "a parked keyhole"}
    labels = {"min_speed -> True": "+ no crawling beam (speed ≥ 100 mm/s)",
              "direction_rule -> True": "+ hatch toward the axis (direction rule)",
              "finish -> glass-bead blasted": "+ glass-bead blasted plates",
              "slide -> V-coated": "+ V-coated cover slide"}
    rows = [("as drawn: machined plate, no rules", base)]
    for s_ in d["steps"]:
        rows.append((labels[s_["change"]], s_))
    rows.append(("+ head tilted 3° the right way (instead of the slide)", d["best"]))
    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=150)
    fig.patch.set_facecolor(SURF)
    style(ax)
    yy = np.arange(len(rows))[::-1] * 1.0
    hb = 0.34
    for y, (lab, r) in zip(yy, rows):
        wc, wl = r["worst_core_W"], r["worst_cladding_W"]
        ax.barh(y + hb / 2, wc, height=hb, color=C1, edgecolor=SURF, lw=1.0)
        ax.barh(y - hb / 2, wl, height=hb, color=C2, edgecolor=SURF, lw=1.0)
        extra = ""
        if "V-coated" in lab:
            g0, g1 = d["slide_ghost_Wcm2"]["uncoated 0 deg"], d["slide_ghost_Wcm2"]["V-coated 0 deg"]
            extra = f"; its ghost {g0 / 1e3:.0f} → {g1 / 1e3:.0f} kW/cm²"
        ax.annotate(f"core {wc:.3g} W: {names.get(r['worst_mechanism'], r['worst_mechanism'])}{extra}",
                    (wc, y + hb / 2), xytext=(4, 0), textcoords="offset points", fontsize=6.8, color=INK,
                    va="center")
        ax.annotate(f"cladding {wl:.3g} W: {names.get(r['worst_cladding_mechanism'], r['worst_cladding_mechanism'])}",
                    (wl, y - hb / 2), xytext=(4, 0), textcoords="offset points", fontsize=6.8, color=INK2,
                    va="center")
    ax.set_yticks(yy)
    ax.set_yticklabels([r[0] for r in rows], fontsize=7.2, color=INK)
    ax.set_xscale("log")
    ax.set_xlim(0.3, 2000)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_xlabel("worst W into the fiber at 400 W over the T3 blanks (and what sets it)", fontsize=7.5,
                  color=INK2)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=C1, label="into the core"), Patch(color=C2, label="into the cladding")],
              loc="lower right", fontsize=7, frameon=False)
    ax.set_title("Adding the changes one at a time: each row keeps the ones above it,\nexcept the last, which "
                 "swaps the V-coated slide for a 3° head tilt", fontsize=8.5, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(IMG / "design_steps.png", facecolor=SURF)
    plt.close(fig)


def fig_pool_ripple():
    d = json.loads((OUT / "pool_ripple.json").read_text())
    rows = d["rows"]
    lev, tilt = d["configs"]
    t1 = {(r["Rq_um"], r["lc_um"]): r for r in json.loads((OUT / "pool_ripple_tilt1.json").read_text())["rows"]}
    c1 = "head tilted 1 deg the right way"
    labels = []
    for r in rows:
        if r["Rq_um"] == 0:
            labels.append("smooth (a mirror)")
        else:
            wave = "short waves" if r["lc_um"] < 30 else "long waves"
            labels.append(f"{wave}: {r['Rq_um']:g} µm over {r['lc_um']:g} µm "
                          f"(RMS slope {math.degrees(r['rms_slope_per_axis_rad']):.1f}° an axis)")
    fig, ax = plt.subplots(figsize=(8.6, 4.9), dpi=150)
    fig.patch.set_facecolor(SURF)
    style(ax)
    yy = np.arange(len(rows))[::-1] * 1.0
    series = ((lambda r: r[lev], C1, "o", 0.24, "head level"),
              (lambda r: t1[(r["Rq_um"], r["lc_um"])][c1], C2, "s", 0.0, "head tilted 1° the right way (proposed)"),
              (lambda r: r[tilt], C3, "D", -0.24, "head tilted 3° the right way"))
    for get, col, mk, dy, name in series:
        w = np.array([max(get(r)["worst_core_W_direction_rule"], 1e-3) for r in rows])
        se = np.array([get(r)["worst_core_W_direction_rule_standard_error"] for r in rows])
        lo = np.minimum(se, w * 0.95)
        ax.errorbar(w, yy + dy, xerr=[lo, se], fmt=mk, ms=6 if mk != "D" else 5.2, color=col, ecolor=col,
                    elinewidth=1.4, capsize=0, mec=SURF, mew=1.2, label=name, zorder=3)
    smooth = rows[0][lev]["worst_core_W_direction_rule"]
    ax.axvline(smooth, color=INK2, lw=0.9, ls=(0, (3, 3)), zorder=1)
    ax.annotate(f"smooth pool, head level: {smooth:.2g} W", (smooth, yy[-1] - 0.5), xytext=(4, 0),
                textcoords="offset points", fontsize=6.8, color=INK2, va="center")
    ax.set_yticks(yy)
    ax.set_yticklabels(labels, fontsize=7.2, color=INK)
    ax.set_xscale("log")
    ax.set_xlim(0.1, 30)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_ylim(yy[-1] - 0.7, yy[0] + 1.25)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_xlabel("worst W into the core at 400 W over the T3 blanks, hatch toward the axis\n(uncoated slide; "
                  "bars: ±1 standard error over the ripple's realizations; values in the README's table)",
                  fontsize=7.5, color=INK2)
    ax.legend(loc="upper left", fontsize=7, frameon=False, ncol=3, handletextpad=0.3, columnspacing=1.2)
    w1 = [t1[(r["Rq_um"], r["lc_um"])][c1]["worst_core_W_direction_rule"] for r in rows]
    w3 = [r[tilt]["worst_core_W_direction_rule"] for r in rows]
    ax.set_title("With the hatch rule a rippled melt pool returns no more than a smooth one, within the noise.\n"
                 f"With the head tilted 1° every case stays at {min(w1):.1f}–{max(w1):.1f} W, and at 3° at "
                 f"{min(w3):.1f}–{max(w3):.1f} W.\nThe ripples are estimates: Edison found no measurement of a "
                 "pool's surface at this scale", fontsize=8.2, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(IMG / "pool_ripple.png", facecolor=SURF)
    plt.close(fig)


def fig_tilt_sweep():
    """Worst core and cladding watts from the smooth pool against the head tilt, and the wedged window (wedge.json)."""
    d = json.loads((OUT / "wedge.json").read_text())["pool"]
    tilts = [(-1.0, "head tilted 1 deg the wrong way"), (-0.5, "head tilted 0.5 deg the wrong way"), (0.0, "level"),
             (0.5, "head tilted 0.5 deg the right way"), (1.0, "head tilted 1 deg the right way"),
             (3.0, "head tilted 3 deg the right way")]
    lean = json.loads((OUT / "wedge.json").read_text())["ghosts"]["cases"]
    wedges = [(math.degrees(lean["V-coated slide, window wedged 2 deg (thick edge +y)"]["lean_change_mrad_mean"][1] / 1e3),
               "window wedged 2 deg (thick edge +y)", "wedged 2°,\nthick edge out"),
              (math.degrees(lean["V-coated slide, window wedged 2 deg (thick edge -y)"]["lean_change_mrad_mean"][1] / 1e3),
               "window wedged 2 deg (thick edge -y)", "wedged 2°,\nthick edge in")]
    panels = (("into the fiber's core", lambda r: r["worst_core_W_direction_rule"]),
              ("into the cladding", lambda r: r["worst_front_W_direction_rule"]["cladding"]))
    # the rippled pools' range at 0, 1 and 3 deg (pool_ripple.json, pool_ripple_tilt1.json; the seven ripples)
    rip = json.loads((OUT / "pool_ripple.json").read_text())["rows"]
    rip1 = json.loads((OUT / "pool_ripple_tilt1.json").read_text())["rows"]
    ripple = [(0.0, [r["level"] for r in rip if r["Rq_um"] > 0]),
              (1.0, [r["head tilted 1 deg the right way"] for r in rip1 if r["Rq_um"] > 0]),
              (3.0, [r["head tilted 3 deg the right way"] for r in rip if r["Rq_um"] > 0])]
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.7), dpi=150)
    fig.patch.set_facecolor(SURF)
    for ax, (name, get) in zip(axs, panels):
        style(ax)
        x = np.array([t for t, _ in tilts])
        y = np.array([get(d[k]) for _, k in tilts])
        ax.plot(x, y, color=C1, lw=2, zorder=2)
        ax.plot(x, y, "o", ms=7, color=C1, mec=SURF, mew=1.5, zorder=3)
        for xi, yi in zip(x, y):
            ax.annotate(f"{yi:.2g}", (xi, yi), xytext=(-9 if abs(xi) == 0.5 else 0, 8), textcoords="offset points",
                        fontsize=7, color=INK2, ha="center", va="bottom", zorder=5,
                        bbox=dict(boxstyle="square,pad=0.1", fc=SURF, ec="none"))
        for j, (xr, rows) in enumerate(ripple):
            vals = [get(r) for r in rows]
            ax.plot([xr + 0.17] * 2, [min(vals), max(vals)], color=C3, lw=4.5, alpha=0.5, solid_capstyle="butt",
                    zorder=1.5, label="rippled pools: range over 7 ripples" if j == 0 else None)
        for xw, k, lab in wedges:
            yw = get(d[k])
            ax.plot([xw], [yw], "D", ms=10, mfc="none", mec=C2, mew=1.8, zorder=4)
            ax.annotate(lab, (xw, yw), xytext=(0, -10), textcoords="offset points", fontsize=6.5, color=INK2,
                        ha="center", va="top")
        ax.axvline(1.0, color=INK2, lw=0.8, ls=(0, (3, 3)), zorder=1)
        ax.annotate("1°: proposed", (1.0, 0.0), xycoords=("data", "axes fraction"), xytext=(4, 4),
                    textcoords="offset points", fontsize=6.8, color=INK2, ha="left", va="bottom")
        ax.set_yscale("log")
        def fmt(v, _):
            m = v / 10 ** math.floor(math.log10(v) + 1e-9)
            return f"{v:g}" if any(abs(m - t) < 1e-6 for t in (1, 2, 3, 5)) else ""
        ax.yaxis.set_major_formatter(plt.FuncFormatter(fmt))
        ax.yaxis.set_minor_formatter(plt.FuncFormatter(fmt))
        ax.tick_params(axis="y", which="minor", labelsize=6.5, colors=INK2)
        ax.set_xticks([-1, -0.5, 0, 0.5, 1, 2, 3])
        ax.set_xticklabels(["−1", "−0.5", "0", "0.5", "1", "2", "3"])
        ax.set_xlabel("head tilt (°): − the wrong way, + the right way", fontsize=7.5, color=INK2)
        ax.set_ylabel(f"worst W {name}", fontsize=7.5, color=INK2)
        ax.grid(axis="y", color=GRID, lw=0.6, which="major")
        ax.set_axisbelow(True)
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo / 1.3, hi * 1.6)
    axs[1].legend(loc="upper right", fontsize=6.8, frameon=False, handlelength=1.2)
    fig.suptitle("Most of a head tilt's gain comes in its first degree, and a small tilt fails gently. A wedged "
                 "window (diamonds,\nat the lean it gives the beam) acts like a 0.5° tilt. Smooth melt pool (dots; "
                 "green bars: rippled), hatch toward the axis,\n400 W, uncoated slide; the core worst over the T3 blanks, "
                 "the cladding over the plate's front (the ripple study's\nbasis; out/wedge.json, "
                 "out/pool_ripple*.json). Head tilts turn about the bed, not the head's seat (§10.4)", fontsize=8.2, color=INK, x=0.01,
                 ha="left")
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.13, top=0.76, wspace=0.25)
    fig.savefig(IMG / "tilt_sweep.png", facecolor=SURF)
    plt.close(fig)


def main():
    only = sys.argv[1:]
    if not only or "core_map" in only:
        cache = OUT / "core_maps.npz"
        if cache.exists() and "--recompute" not in only:
            z = np.load(cache)
            xs, ys, maps = z["xs"], z["ys"], {k: z[k] for k in z.files if k not in ("xs", "ys")}
        else:
            xs, ys, maps = core_maps()
        fig_core_map(xs, ys, maps)
    if not only or "pool_direction" in only:
        fig_pool_direction()
    if not only or "pool_ripple" in only:
        fig_pool_ripple()
    if not only or "stray" in only:
        fig_stray_parts()
        fig_stray_map()
    if not only or "design" in only:
        fig_design_steps()
    if not only or "tilt_sweep" in only:
        fig_tilt_sweep()


if __name__ == "__main__":
    main()
