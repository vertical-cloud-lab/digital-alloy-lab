"""Renders of the BYU-built recoater in FT-1 (flat-shaded, orthographic, painter's algorithm in matplotlib).

  ../out/render_iso.png      the module in the box at the T3 bed's left park, from the front left, the box cut away
  ../out/render_section.png  a section at the carriage, looking along +x: rail plate, rails, blocks, carriage, nut, screw
  ../out/render_top.png      from above: the module behind the bed, the wires re-routed, the drive outside the left wall
  ../out/render_breakaway.png the carriage's top with the kinematic seat, and the T3 arm lifted off it

Context parts come from the base branch's FT-1 build cached for fit_check.py. Run:  python render.py
"""
from __future__ import annotations

import math
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import byu_recoater as B  # noqa: E402
import fit_check as F  # noqa: E402

OUT = HERE.parent / "out"
INK, INK2 = "#1f1f1f", "#5c5c5c"
CTX, CTX_DARK = "#c8c8c8", "#9a9a9a"
SLOT = {"fixed": "#257de0", "moving": "#f47230", "arm": "#00b894", "drive": "#7f7f7f", "wire": "#3a3a3a"}


def tris(shape, tol=0.4):
    vs, ts = shape.tessellate(tol, 0.5)
    P = np.array([(v.x, v.y, v.z) for v in vs])
    T = np.array(ts, dtype=int) if len(ts) else np.zeros((0, 3), dtype=int)
    return P, T


def basis(view, up=(0, 0, 1)):
    d = np.array(view, float)
    d /= np.linalg.norm(d)
    u = np.array(up, float)
    r = np.cross(u, d)
    if np.linalg.norm(r) < 1e-9:
        r = np.array([1.0, 0, 0])
    r /= np.linalg.norm(r)
    u2 = np.cross(d, r)
    return r, u2, d


def draw(ax, items, view, up=(0, 0, 1), light=(0.4, -0.6, 0.8), clip=None):
    """items: list of (shape, hex color, alpha). clip: (xmin, xmax, ymin, ymax, zmin, zmax) to drop triangles outside."""
    r, u, d = basis(view, up)
    L = np.array(light, float)
    L /= np.linalg.norm(L)
    polys, depth, cols = [], [], []
    for shape, color, alpha in items:
        P, T = tris(shape)
        if not len(T):
            continue
        A, Bv, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
        if clip is not None:
            c = (A + Bv + C) / 3
            keep = ((c[:, 0] > clip[0]) & (c[:, 0] < clip[1]) & (c[:, 1] > clip[2]) & (c[:, 1] < clip[3])
                    & (c[:, 2] > clip[4]) & (c[:, 2] < clip[5]))
            A, Bv, C = A[keep], Bv[keep], C[keep]
        n = np.cross(Bv - A, C - A)
        nn = np.linalg.norm(n, axis=1)
        ok = nn > 1e-12
        A, Bv, C, n = A[ok], Bv[ok], C[ok], n[ok] / nn[ok][:, None]
        facing = (n @ d) > -1e-6
        A, Bv, C, n = A[facing], Bv[facing], C[facing], n[facing]
        shade = 0.55 + 0.45 * np.clip(n @ L, 0, 1)
        rgb = np.array(matplotlib.colors.to_rgb(color))
        for a, b, c, s in zip(A, Bv, C, shade):
            polys.append([(a @ r, a @ u), (b @ r, b @ u), (c @ r, c @ u)])
            depth.append(((a + b + c) / 3) @ d)
            cols.append((*np.clip(rgb * s, 0, 1), alpha))
    order = np.argsort(depth)
    pc = PolyCollection([polys[i] for i in order], facecolors=[cols[i] for i in order], edgecolors="none", linewidths=0)
    ax.add_collection(pc)
    xs = [p[0] for poly in polys for p in poly]
    ys = [p[1] for poly in polys for p in poly]
    ax.set_xlim(min(xs) - 5, max(xs) + 5)
    ax.set_ylim(min(ys) - 5, max(ys) + 5)
    ax.set_aspect("equal")
    ax.axis("off")
    return r, u, d


def proj(p, r, u):
    p = np.array(p, float)
    return p @ r, p @ u


def label(ax, txt, p, r, u, dx=0, dy=0, size=7):
    x, y = proj(p, r, u)
    ax.annotate(txt, (x, y), (x + dx, y + dy), fontsize=size, color=INK, ha="center",
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6) if (dx or dy) else None)


def module_items(hx, bed, drive=True, wires=True):
    items = []
    for p in B.fixed_parts():
        if p.pid in ("MK-48", "RB10", "RB11", "RB12", "RB15") and not drive:
            continue
        col = SLOT["drive"] if p.pid in ("MK-48", "RB10", "RB11", "RB12", "RB15") else SLOT["fixed"]
        if p.name.startswith(("Top cover", "End cover", "End cap")):
            items.append((p.shape, "#9fc3ef", 0.35))
            continue
        items.append((p.shape, col, 1.0))
    for p in B.moving_parts(hx, bed):
        if p.name.startswith("PTFE lip"):
            continue
        items.append((p.shape, SLOT["arm"] if p.pid in ("MK-46", "MK-47") else SLOT["moving"], 1.0))
    if wires:
        for p in B.wire_routes(bed) + [B.vib_cable(hx, bed)] + B.purge_branch():
            items.append((p.shape, SLOT["wire"], 1.0))
    return items


def context(bed, hx, names):
    ft = F.ft1_parts(bed, B.PARKS[bed][0])
    out = []
    for e in ft:
        if any(e["name"].startswith(n) for n in names):
            sh = e["shape"]
            if e["group"] == "recoater":
                sh = sh.translate(B.V(hx - B.PARKS[bed][0], 0, 0))
            out.append((sh, CTX_DARK if e["group"] == "recoater" else CTX, 1.0))
    return out


CTX_NAMES = ("Deck plate", "Hopper", "Silicone-cord", "Cord clamp", "Vibration motor", "Exhaust", "PEEK base plate",
             "Well-block", "Box-air", "IP68 cable glands", "T3", "Build plate", "Substrate", "Well block", "Cassette")


def iso():
    hx = B.PARKS["t3"][0]
    items = context("t3", hx, CTX_NAMES) + module_items(hx, "t3")
    wall = B.box(B.WALL_L_OUT, B.WALL_L_IN, -105.5, 195.5, -64.6, 40.0)
    wall = wall.cut(B.cyl(B.HOUSING["hole_d"] / 2, (B.WALL_L_OUT - 1, B.SCREW_Y, B.SCREW_Z), "x", 4.0))
    back = B.box(B.WALL_L_IN, 175.2, B.WALL_B_IN, B.WALL_B_IN + 1.9, -64.6, 40.0)
    floor = B.box(B.WALL_L_IN, 173.3, -105.5, B.WALL_B_IN, -64.6, -62.7)
    items = [(floor, "#e6e6e6", 1.0), (wall, "#dcdcdc", 1.0), (back, "#e2e2e2", 1.0)] + items
    fig, ax = plt.subplots(figsize=(11, 7.2), dpi=150)
    r, u, d = draw(ax, items, view=(-0.55, -1.0, 0.75), clip=(-360, 180, -110, 200, -66, 130))
    label(ax, "rail plate (416), rails behind it", (40, B.RP_Y0, 5), r, u, 40, -40)
    label(ax, "carriage + kinematic seat", (hx, 104, 23), r, u, -10, 45)
    label(ax, "T3 arm (MK-46) on the seat", (hx, 90, 95), r, u, 30, 30)
    label(ax, "hopper and cord (as drawn)", (hx, 0, 40), r, u, -60, -20)
    label(ax, "seal housing in the left wall", (B.WALL_L_OUT, B.SCREW_Y, B.SCREW_Z + 30), r, u, -40, 40)
    label(ax, "motor and GT2 belt, outside", (-300, B.DRIVE["motor_axis"][0], B.SCREW_Z), r, u, -30, -50)
    label(ax, "covers (304, shown clear)", (60, 140, 15), r, u, 40, 30)
    ax.set_title("BYU-built recoater in FT-1's box: T3 bed, hopper at the left park (hx -64)  ·  blue fixed, orange "
                 "moving, green the arm, gray outside", fontsize=9, color=INK, loc="left")
    fig.savefig(OUT / "render_iso.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def section():
    hx = B.PARKS["t3"][0]
    cut = (hx - 6.0, hx + 6.0, -400, 400, -400, 400)
    items = []
    for sh, c, a in context("t3", hx, CTX_NAMES) + module_items(hx, "t3", drive=False):
        bb = sh.BoundingBox()
        if bb.xmax < cut[0] or bb.xmin > cut[1]:
            continue
        try:
            s2 = sh.intersect(B.box(hx - 0.5, 400, -400, 400, -400, 400))
            s2.BoundingBox()
        except Exception:
            continue
        items.append((s2, c, 1.0 if a > 0.5 else 0.6))
    fig, ax = plt.subplots(figsize=(9, 7), dpi=150)
    r, u, d = draw(ax, items, view=(-1.0, 0.0, 0.0), up=(0, 0, 1), light=(-0.6, -0.4, 0.7),
                   clip=(hx - 0.6, hx + 60, -40, 175, -60, 120))
    ax.set_title(f"Section at the carriage (x = {hx:g}), looking along +x: the bed to the right, the back wall to the left",
                 fontsize=9, color=INK, loc="left")
    ann = [("rail plate", (hx, B.RP_Y0 + 5, -20)), ("rails + MGN12H", (hx, B.RP_Y1 + 6, -30)),
           ("carriage", (hx, B.RP_Y1 + B.BLK_H + 5, -40)), ("nut block + ball nut", (hx, B.SCREW_Y, B.SCREW_Z - 16)),
           ("sensor (behind)", (hx, B.sensor_y0() + 20, B.SENSOR_Z)), ("kinematic seat", (hx, 100, 25)),
           ("arm and riser", (hx, 89, 70)), ("hopper", (hx, 8.5, 50)), ("deck", (hx, 30, -57))]
    for t, p in ann:
        x, y = proj(p, r, u)
        ax.annotate(t, (x, y), (x + 25, y + 12), fontsize=7, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    fig.savefig(OUT / "render_section.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def top():
    hx = B.PARKS["t3"][0]
    names = CTX_NAMES + ("Brace pivots", "Gantry uprights", "Brace pivot screws")
    items = context("t3", hx, names) + module_items(hx, "t3")
    wall = B.box(B.WALL_L_OUT, B.WALL_L_IN, -105.5, 195.5, -64.6, -20.0)
    back = B.box(B.WALL_L_IN, 175.2, B.WALL_B_IN, B.WALL_B_IN + 1.9, -64.6, -20.0)
    items = [(wall, "#cfcfcf", 1.0), (back, "#cfcfcf", 1.0)] + items
    fig, ax = plt.subplots(figsize=(11, 6.5), dpi=150)
    r, u, d = draw(ax, items, view=(0, 0, 1.0), up=(0, 1, 0), light=(0.3, -0.3, 1.0),
                   clip=(-360, 180, -110, 215, -70, 60))
    ax.set_title("From above (z below 60): the module behind the bed, the leads re-routed over its left end, the drive "
                 "outside the left wall", fontsize=9, color=INK, loc="left")
    for t, p, dx, dy in [("left wall", (B.WALL_L_IN, -60, 0), -30, 0), ("brace pivot (80/20)", (-288, 132, 0), -20, 40),
                         ("motor + belt", (-300, B.DRIVE["motor_axis"][0], 0), 0, -40),
                         ("leads to the M20 gland", (-134, 120, 24), -40, 20), ("purge branch", (-190, 170, -38), 0, 30),
                         ("module", (60, 120, 15), 40, 50)]:
        x, y = proj(p, r, u)
        ax.annotate(t, (x, y), (x + dx, y + dy), fontsize=7, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    fig.savefig(OUT / "render_top.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def breakaway():
    hx = 0.0
    seat, arm_ = [], []
    for p in B.moving_parts(hx, "t3"):
        if p.name.startswith(("PTFE", "MGN12H", "FKM wiper", "Nut block", "SFU", "Sensor flags")):
            continue
        if p.pid == "MK-46" or p.name.startswith("Ball"):
            col = SLOT["arm"] if p.pid == "MK-46" and not p.name.startswith("Striker") else "#4d4d4d"
            arm_.append((p.shape, col, 1.0))
        else:
            col = "#4d4d4d" if p.name.startswith(("Seat pin", "Pot magnet", "Magnet shim")) else SLOT["moving"]
            seat.append((p.shape, col, 1.0))
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.5), dpi=150)
    draw(axs[0], seat, view=(-0.6, -1.0, 1.3), clip=(-40, 40, 70, 125, 5, 40))
    axs[0].set_title("The seat: the carriage's top flange, three pairs of Ø4 pins, two pot magnets", fontsize=8,
                     color=INK, loc="left")
    draw(axs[1], arm_, view=(-0.6, -1.0, -1.1), clip=(-40, 40, 30, 125, 20, 50))
    axs[1].set_title("The T3 arm's foot from below: three 440C balls, two 416 strikers", fontsize=8, color=INK, loc="left")
    fig.suptitle("Magnetic kinematic breakaway: the arm lets go at about 2.5-4 N along x at the blade (model); T1b "
                 "measures how well it re-seats", fontsize=9, color=INK, x=0.02, ha="left")
    fig.savefig(OUT / "render_breakaway.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in (iso, section, top, breakaway):
        f()
        print("done", f.__name__, flush=True)
