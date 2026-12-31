#!/usr/bin/env python3
"""MK-10a's lathe setups (L1A, L1B, L2 on the ST-25Y) cut and checked in 2D, on the half-section (r, z).

    /tmp/venv/bin/python lathe_check.py [--frames]   -> sim/out/lathe.json, lathe.md, stills/L*.png
                                                       (--frames: sim/out/lathe_frames/<op>/*.png for the video)

../sim/gsim.py is a mill simulator. A lathe part spins, so its material, the soft jaws and the chuck sweep solids of
revolution: on the plane through the axis (r, z) they are exact, and so is a turning tool's insert, which cuts on
that plane. The tool's holder (and the boring bar, a Ø20 cylinder whose outer side is 2.5 below the insert's tip)
is drawn by its largest radius at each z, so its clearances can only read low. The program's moves come from
cam10a.py (sim/lathe_job.json), the same list that wrote programs/L1A.nc, L1B.nc and L2.nc.

Checked: the insert (nose radius and body) removes material only on G01 moves; a G00 move whose insert sweeps stock
is RAPID INTO STOCK; the holder or bar sweeping stock or any tool sweeping a jaw or the chuck is a COLLISION;
the least clearances; the finished section against the drawing's (gouges, material left). Grid 0.05 mm.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402
from scipy import ndimage  # noqa: E402
from scipy.spatial import ConvexHull, cKDTree  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
J = json.loads((HERE / "sim" / "lathe_job.json").read_text())
OUT = HERE / "sim" / "out"
RES = 0.05
RO, RI = J["od"] / 2, J["id"] / 2
CB_R, CB_H = J["cb"][0] / 2, J["cb"][1]
CH = 0.5
SJ = J["soft_jaws"]


def circle(c, r, n=32):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]


def tool_shapes(tn, tip):
    """-> (insert polygon, [non-cutting body polygons]) in (r, z) for the imaginary tip at tip = (r, z)"""
    t = J["tools"][tn]
    rn = t["nose_r"]
    r, z = tip
    if t["kind"] == "od":                                 # nose center at tip + (rn, rn); the insert up and out
        c = (r + rn, z + rn)
        ins = np.vstack([circle(c, rn), [[c[0] + 11.0, c[1] + 2.0], [c[0] + 11.0, c[1] + 11.0],
                                          [c[0] + 2.0, c[1] + 11.0]]])
        bodies = [np.array([[c[0] + 9.0, c[1] + 3.0], [c[0] + 150.0, c[1] + 3.0], [c[0] + 150.0, c[1] + 28.4],
                            [c[0] + 9.0, c[1] + 28.4]])]              # 1 in. square shank, radial
    else:                                                 # boring bar: nose center at tip + (-rn, rn)
        c = (r - rn, z + rn)
        ins = np.vstack([circle(c, rn), [[c[0] - 7.0, c[1] + 1.5], [c[0] - 7.0, c[1] + 7.0],
                                          [c[0] - 1.0, c[1] + 7.0]]])
        ro = r - 2.5                                      # the bar's outer side (Ø25 min bore: the tip 2.5 proud)
        bodies = [np.array([[ro - 20.0, z + 2.0], [ro, z + 2.0], [ro, z + t["bar_out"]], [ro - 20.0, z + t["bar_out"]]]),
                  np.array([[ro - 45.0, z + t["bar_out"]], [ro + 15.0, z + t["bar_out"]], [ro + 15.0, z + t["bar_out"] + 60],
                            [ro - 45.0, z + t["bar_out"] + 60]])]     # the turret's block
    return np.asarray(ins), bodies


def swept(poly_a, poly_b):
    pts = np.vstack([poly_a, poly_b])
    try:
        h = ConvexHull(pts)
        return pts[h.vertices]
    except Exception:
        return pts


class Grid:
    def __init__(self, r0, r1, z0, z1):
        self.r0, self.z0 = r0, z0
        self.nr, self.nz = int(round((r1 - r0) / RES)), int(round((z1 - z0) / RES))
        rr = r0 + (np.arange(self.nr) + 0.5) * RES
        zz = z0 + (np.arange(self.nz) + 0.5) * RES
        self.R, self.Z = np.meshgrid(rr, zz, indexing="ij")

    def mask(self, fn):
        return fn(self.R, self.Z)

    def window(self, poly, pad=0.0):
        a = int(max(0, math.floor((poly[:, 0].min() - pad - self.r0) / RES)))
        b = int(min(self.nr, math.ceil((poly[:, 0].max() + pad - self.r0) / RES) + 1))
        c = int(max(0, math.floor((poly[:, 1].min() - pad - self.z0) / RES)))
        d = int(min(self.nz, math.ceil((poly[:, 1].max() + pad - self.z0) / RES) + 1))
        return a, b, c, d

    def inside(self, poly):
        """-> (window, bool array of the cells inside poly)"""
        a, b, c, d = self.window(poly)
        if a >= b or c >= d:
            return (a, b, c, d), np.zeros((0, 0), bool)
        pts = np.c_[self.R[a:b, c:d].ravel(), self.Z[a:b, c:d].ravel()]
        m = MPath(poly).contains_points(pts).reshape(b - a, d - c)
        return (a, b, c, d), m


def op_geometry(name):
    """stock, target, jaws and chuck for each op, in its own frame: Z0 the face it finishes, the piece at z < 0"""
    ls, lfin, bl = J["ls"], J["l_fin"], J["blank_l"]
    face = (bl - ls) / 2
    if name == "L1A":                          # the sawn blank, its back end on the jaws' step; Z0 the foot face
        z_back, z_front = -(bl - face), face
        cb = None
    elif name == "L1B":                        # flipped: the foot on the step; Z0 the top end at ls
        z_back, z_front = -ls, face
        cb = z_back
    else:                                      # L2: Z0 the top end at BLANK B; the stock FACE_LAST above it
        z_back, z_front = -lfin, ls - lfin
        cb = z_back
    jf = z_back + SJ["grip"]                  # the jaws' front face
    g = Grid(30.0, 140.0, z_back - SJ["jaw_len"] - 25.0, z_front + 40.0)

    def stock(R, Z):
        m = (R >= RI) & (R <= RO) & (Z >= z_back) & (Z <= z_front)
        if cb is not None:                     # the counterbore at the foot (already cut in L1A)
            m &= ~((R < CB_R) & (Z < cb + CB_H))
        return m

    def target(R, Z):
        m = (R >= RI) & (R <= RO) & (Z >= z_back) & (Z <= 0.0)
        m &= ~(R + Z > RO - CH + 0.0)                       # the OD chamfer at Z0
        if name == "L1A":
            m &= ~((R < CB_R) & (Z > -CB_H))                  # the counterbore
            m &= ~((R - Z < CB_R + CH) & (R < CB_R + CH) & (Z > -CH - 0.01))   # its mouth's chamfer
        else:
            m &= ~(R - Z < RI + CH)                           # the bore's chamfer at Z0
            if cb is not None:
                m &= ~((R < CB_R) & (Z < cb + CB_H))
        return m

    def jaws(R, Z):
        grip = (R >= RO) & (R <= SJ["jaw_r_out"]) & (Z >= jf - SJ["jaw_len"]) & (Z <= jf)
        grip &= ~((R < RO + 1e-6) & (Z > z_back))           # the bore of the jaws: the piece sits in it
        step = (R >= SJ["step_r"]) & (R <= SJ["jaw_r_out"]) & (Z >= jf - SJ["jaw_len"]) & (Z < z_back)
        return grip | step

    def chuck(R, Z):
        return (R <= SJ["chuck_r"]) & (Z < jf - SJ["jaw_len"])

    return g, stock, target, jaws, chuck, dict(z_back=z_back, z_front=z_front, jaw_front=jf)


def run_op(name, frames_dir=None, n_frames=150):
    op = J["ops"][name]
    g, f_stock, f_target, f_jaws, f_chuck, info = op_geometry(name)
    stock = g.mask(f_stock)
    target = g.mask(f_target)
    fix = {"soft jaws": g.mask(f_jaws), "chuck": g.mask(f_chuck)}
    fix_dt = {k: ndimage.distance_transform_edt(~m) * RES for k, m in fix.items()}
    removed_target = np.zeros_like(stock)
    res = dict(op=name, program="programs/%s.nc" % name, o=op["o"], moves=0, collisions=[], rapids_into_stock=[],
               min_clearance={}, removed_mm2=0.0)
    tool, pos = None, None
    hist = []                                             # (tool, tip0, tip1, code, stock crop) for the frames
    VIEW = ((-25.0, 12.0), (30.0, 62.0))                  # the frames' window: z, r
    ca, cb_, cc, cd = g.window(np.array([[VIEW[1][0], VIEW[0][0]], [VIEW[1][1], VIEW[0][1]]]))
    crop = (ca, cb_, cc, cd)
    ln = 0

    def note_clear(body, obst, d, line):
        k = "%s to %s" % (body, obst)
        if k not in res["min_clearance"] or d < res["min_clearance"][k]["mm"]:
            res["min_clearance"][k] = dict(mm=round(float(d), 2), move=line)

    for m in op["moves"]:
        ln += 1
        if m[1] is None:
            tool, pos = m[0], None
            continue
        tip = (m[1] / 2.0, m[2])
        if pos is None:                                   # the first move comes from the safe point
            pos = (J["od"] / 2 + 15.0, 30.0)
        ins0, bod0 = tool_shapes(tool, pos)
        ins1, bod1 = tool_shapes(tool, tip)
        sw_ins = swept(ins0, ins1)
        win, inside = g.inside(sw_ins)
        a, b, c, d = win
        if inside.size:
            hit_stock = stock[a:b, c:d] & inside
            if m[0] == "G00" and hit_stock.any():
                res["rapids_into_stock"].append(dict(move=ln, cells=int(hit_stock.sum())))
            if m[0] == "G01":
                res["removed_mm2"] += float(hit_stock.sum()) * RES * RES
                removed_target[a:b, c:d] |= hit_stock & target[a:b, c:d]
                stock[a:b, c:d] &= ~inside
            for k, fm in fix.items():
                if (fm[a:b, c:d] & inside).any():
                    res["collisions"].append(dict(move=ln, body="insert", obstacle=k))
        # clearances: the insert to the fixtures; the holder / bar / turret block to the stock and the fixtures
        for bname, poly in [("insert", sw_ins)] + [("holder" if J["tools"][tool]["kind"] == "od" else
                                                     ("bar" if i == 0 else "turret block"), swept(p0, p1))
                                                    for i, (p0, p1) in enumerate(zip(bod0, bod1))]:
            # boundary points of the swept polygon, every 0.1 mm
            pts = []
            for i in range(len(poly)):
                p, q = poly[i], poly[(i + 1) % len(poly)]
                n = max(2, int(math.hypot(*(q - p)) / 0.1))
                pts.append(np.linspace(p, q, n, endpoint=False))
            pts = np.vstack(pts)
            ii = np.clip(((pts[:, 0] - g.r0) / RES).astype(int), 0, g.nr - 1)
            jj = np.clip(((pts[:, 1] - g.z0) / RES).astype(int), 0, g.nz - 1)
            for k, dt in fix_dt.items():
                dd = float(dt[ii, jj].min())
                note_clear(bname, k, dd, ln)
            if bname != "insert":
                w2, ins2 = g.inside(poly)
                a2, b2, c2, d2 = w2
                if ins2.size and (stock[a2:b2, c2:d2] & ins2).any():
                    res["collisions"].append(dict(move=ln, body=bname, obstacle="stock"))
                    note_clear(bname, "stock", 0.0, ln)
                else:
                    a3, b3, c3, d3 = g.window(poly, pad=25.0)
                    sub = stock[a3:b3, c3:d3]
                    if sub.any():
                        edge = sub & ~ndimage.binary_erosion(sub)
                        ei, ej = np.nonzero(edge)
                        tree = cKDTree(np.c_[g.r0 + (a3 + ei + 0.5) * RES, g.z0 + (c3 + ej + 0.5) * RES])
                        dd, _ = tree.query(pts, k=1)
                        note_clear(bname, "stock", float(dd.min()), ln)
        hist.append((tool, pos, tip, m[0], stock[ca:cb_, cc:cd].copy() if frames_dir else None))
        pos = tip
        res["moves"] += 1
    # the finished section against the drawing's
    tgt_dt = ndimage.distance_transform_edt(target) * RES
    left = stock & ~target
    left_dt = ndimage.distance_transform_edt(left) * RES
    res["gouges"] = dict(cells=int(removed_target.sum()), mm2=round(float(removed_target.sum()) * RES * RES, 4),
                         deepest_mm=round(float(tgt_dt[removed_target].max()) if removed_target.any() else 0.0, 3))
    res["material_left"] = dict(cells=int(left.sum()), mm2=round(float(left.sum()) * RES * RES, 4),
                                thickest_mm=round(float(left_dt.max()) if left.any() else 0.0, 3))
    res["missing_target"] = int((target & ~stock & ~removed_target).sum())   # target cells never stock (a check)
    res["min_clearance"] = dict(sorted(res["min_clearance"].items()))
    res["geometry"] = info
    res["verdict"] = "PASS" if not res["collisions"] and not res["rapids_into_stock"] else "FAIL"
    still(name, g, f_stock, stock, target, fix, op, info, res)
    if frames_dir:
        st0 = g.mask(f_stock)[ca:cb_, cc:cd]
        frames(name, g, crop, st0, target[ca:cb_, cc:cd], {k: v[ca:cb_, cc:cd] for k, v in fix.items()}, hist,
               frames_dir, n_frames)
    return res


def _draw_base(ax, g, stock, target, fix, info, view):
    ext = [g.z0, g.z0 + g.nz * RES, g.r0, g.r0 + g.nr * RES]
    ax.imshow(np.where(fix["chuck"], 1, np.nan), extent=ext, origin="lower", cmap="Greys", vmin=0, vmax=1.6,
              aspect="equal", interpolation="nearest")
    ax.imshow(np.where(fix["soft jaws"], 1, np.nan), extent=ext, origin="lower", cmap="copper", vmin=0, vmax=2.2,
              aspect="equal", interpolation="nearest")
    ax.imshow(np.where(stock, 1, np.nan), extent=ext, origin="lower", cmap="Greys", vmin=0, vmax=3.0, aspect="equal",
              interpolation="nearest")
    ax.contour(g.Z[0, :] if False else np.linspace(ext[0], ext[1], g.nz), np.linspace(ext[2], ext[3], g.nr),
               target.astype(float), levels=[0.5], colors="#1f6fb4", linewidths=0.6)
    ax.set_xlim(*view[0])
    ax.set_ylim(*view[1])
    ax.set_xlabel("z, mm (the spindle to the left)")
    ax.set_ylabel("r, mm")
    ax.axhline(0, color="0.5", lw=0.5)


def still(name, g, f_stock, stock, target, fix, op, info, res):
    fig, axs = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=100, gridspec_kw=dict(width_ratios=[1.5, 1]))
    whole = ((info["z_back"] - SJ["jaw_len"] - 20, info["z_front"] + 30), (25, 140))
    near = ((-12, 6), (36, 56))
    for ax, view in zip(axs, (whole, near)):
        _draw_base(ax, g, stock, target, fix, info, view)
        pos = None
        for mv in op["moves"]:
            if mv[1] is None:
                pos = (J["od"] / 2 + 15.0, 30.0)
                continue
            tip = (mv[1] / 2, mv[2])
            ax.plot([pos[1], tip[1]], [pos[0], tip[0]], color="#c0392b" if mv[0] == "G00" else "#2e86de",
                    lw=0.5, ls=(0, (3, 2)) if mv[0] == "G00" else "-")
            pos = tip
    axs[0].set_title("%s (O%05d): the finished half-section, jaws and chuck; the path (blue cut, red rapid)" %
                     (name, op["o"]), fontsize=9)
    axs[1].set_title("the cut end, close up (blue: the drawing's outline)", fontsize=9)
    txt = "%s: %d moves, %s; gouges deepest %.3f mm, material left thickest %.3f mm (grid %.2f mm)" % (
        res["verdict"], res["moves"], "no collisions, no rapids into stock" if res["verdict"] == "PASS" else
        "%d collisions, %d rapids into stock" % (len(res["collisions"]), len(res["rapids_into_stock"])),
        res["gouges"]["deepest_mm"], res["material_left"]["thickest_mm"], RES)
    fig.text(0.01, 0.01, txt + "   Simulation, not footage.", fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    (OUT / "stills").mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "stills" / ("%s.png" % name))
    plt.close(fig)


def frames(name, g, crop, st0, target, fix, hist, fdir, n):
    """n frames along the path's length (cuts weighted 1, rapids 0.15), each the stock then and the tool there"""
    fdir.mkdir(parents=True, exist_ok=True)
    a, b, c, d = crop
    ext = [g.z0 + c * RES, g.z0 + d * RES, g.r0 + a * RES, g.r0 + b * RES]
    lens = np.array([max(0.3, math.hypot(h[2][0] - h[1][0], h[2][1] - h[1][1])) * (1.0 if h[3] == "G01" else 0.15)
                     for h in hist])
    cum = np.concatenate([[0], np.cumsum(lens)])
    zz = np.linspace(ext[0], ext[1], d - c)
    rr = np.linspace(ext[2], ext[3], b - a)
    for k in range(n):
        s_ = cum[-1] * k / (n - 1)
        i = int(np.clip(np.searchsorted(cum, s_, side="right") - 1, 0, len(hist) - 1))
        tool, p0, p1, code, _ = hist[i]
        u = 0.0 if lens[i] == 0 else min(1.0, (s_ - cum[i]) / lens[i])
        tip = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
        prev = hist[i - 1][4] if i > 0 else st0
        fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
        ax.imshow(np.where(fix["soft jaws"], 1, np.nan), extent=ext, origin="lower", cmap="copper", vmin=0, vmax=2.2,
                  aspect="equal", interpolation="nearest")
        ax.imshow(np.where(prev, 1, np.nan), extent=ext, origin="lower", cmap="Greys", vmin=0, vmax=3.0,
                  aspect="equal", interpolation="nearest")
        ax.contour(zz, rr, target.astype(float), levels=[0.5], colors="#1f6fb4", linewidths=0.8)
        ins, bodies = tool_shapes(tool, tip)
        ax.add_patch(Polygon(np.c_[ins[:, 1], ins[:, 0]], closed=True, fc="#f39c12", ec="k", lw=0.5))
        for bd in bodies:
            ax.add_patch(Polygon(np.c_[bd[:, 1], bd[:, 0]], closed=True, fc="#2c3e50", ec="k", lw=0.5, alpha=0.85))
        ax.set_xlim(ext[0], ext[1])
        ax.set_ylim(ext[2], ext[3])
        ax.set_xlabel("z, mm (the chuck to the left)")
        ax.set_ylabel("r, mm (the axis below)")
        ax.set_title("MK-10a %s on the ST-25Y (O%05d): half-section through the axis; %s, %s" % (
            name, J["ops"][name]["o"], J["tools"][tool]["name"].split(",")[0], "cutting" if code == "G01" else "rapid"),
            fontsize=11)
        fig.text(0.01, 0.01, "Simulation, not footage. Gray: the tube; blue line: the drawing's outline; orange: the "
                 "insert; dark: the holder or boring bar.", fontsize=9)
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(fdir / ("%04d.png" % k))
        plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    want = "--frames" in sys.argv
    allres = {}
    for name in ("L1A", "L1B", "L2"):
        r = run_op(name, frames_dir=(OUT / "lathe_frames" / name) if want else None)
        allres[name] = r
        print("%s: %s, %d moves, %d collisions, %d rapids into stock; gouge %.3f, left %.3f; least: %s" % (
            name, r["verdict"], r["moves"], len(r["collisions"]), len(r["rapids_into_stock"]),
            r["gouges"]["deepest_mm"], r["material_left"]["thickest_mm"],
            ", ".join("%s %.2f" % (k, v["mm"]) for k, v in r["min_clearance"].items())), flush=True)
    (OUT / "lathe.json").write_text(json.dumps(allres, indent=1) + "\n")
    md = ["# MK-10a lathe setups: 2D check (`lathe_check.py`)", "",
          "The half-section through the axis, grid %.2f mm. Simulation of the programs, not a record of a cut. "
          "How exact: see the script's docstring." % RES, "",
          "| Op | Program | Moves | Verdict | Collisions | Rapids into stock | Gouge, deepest (mm) | Left, thickest (mm) |",
          "|---|---|---|---|---|---|---|---|"]
    for k, r in allres.items():
        md.append("| %s | `%s` (O%05d) | %d | %s | %d | %d | %.3f | %.3f |" % (
            k, r["program"], r["o"], r["moves"], r["verdict"], len(r["collisions"]), len(r["rapids_into_stock"]),
            r["gouges"]["deepest_mm"], r["material_left"]["thickest_mm"]))
    md += ["", "Least clearances (mm, move number in the op's list):", ""]
    for k, r in allres.items():
        md.append("- **%s:** " % k + "; ".join("%s %.2f (move %d)" % (b, v["mm"], v["move"])
                                                for b, v in r["min_clearance"].items()))
    (OUT / "lathe.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
