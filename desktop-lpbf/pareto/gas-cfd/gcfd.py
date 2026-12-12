"""Parametric OpenFOAM cases for the gas-sheet Pareto study (issue 389, 2026-12-12).

One generator for every nozzle family: a structured multi-block blockMesh of the gas above the powder plane, with the
nozzle body and the collector body cut out as solid blocks, the nozzle's exit (a slot, a porous face or a row of jets)
as inlet patches on the nozzle body's front face, and the collector's opening as an even-draw outlet on the
collector body's front face. The solver set-up is the repo's (analysis/cfd/make_case.py): simpleFoam, k-omega SST,
argon at 1.65 kg/m3 and 22.6 uPa s, SIMPLEC, linearUpwind for U and limitedLinear for k and omega, the same wall
functions (nutLowReWallFunction, so the first cell is held near y+ 1 here), fieldAverage over the last iterations.

Modes:
  3d    half of the chamber (symmetryPlane at x = 0): the 3D runs whose numbers are reported, three meshes each.
  2d    one cell across, in the y-z plane (front and back 'empty'): the sweep's screening model for slot-like exits.
  cell  one jet's half-pitch between two symmetry planes: rows of jets (drilled tubes, flat-jet nozzles).

Frame (mm): the powder plane is z = 0, the plate's centre is (0, 0), the gas flows along +y. The nozzle exit faces +y
at y_n = -plate_l/2 - gap; the collector's opening faces -y at y_c = +plate_l/2 + col_gap.

Mesh: every target cell size scales with one factor (RES: coarse 1.4, medium 1.0, fine 1/1.4), the wall's first cell
included, so the three meshes of a case are geometrically similar (h ratio 1.4) for a Richardson/GCI estimate.

  python gcfd.py write spec.json /tmp/gcfd/case --res medium     # writes the case
  bash grun.sh /tmp/gcfd/case                                    # blockMesh, simpleFoam, cell centres (Docker)
"""
from __future__ import annotations

import copy
import json
import math
import pathlib
import sys

RHO, MU = 1.65, 2.26e-5           # argon at 25 C (analysis/cfd/make_case.py)
NU = MU / RHO
TAU_LO, TAU_HI = 0.05251100894428571, 0.11791577084904764   # 63 um pick-up band, Pa (analysis/out/cfd/ft1t3.json)
RES = {"coarse": 1.4, "medium": 1.0, "fine": 1.0 / 1.4, "xcoarse": 1.96}

# sizes at the medium mesh (mm)
BASE = dict(sx_f=1.5, sx_cell=0.2, sy_f=1.0, sz_wall=0.04, sz_sheet=0.30, a_wall=0.15, a_far=0.22, s_far=10.0,
            sx_far_cap=12.0)

DEFAULT = dict(
    mode="3d",
    plate=dict(shape="rect", w=112.0, l=51.0),                 # FT-1T3's 112 x 51 plate
    build=dict(kind="rects", rects=[[-52, 52, -22.5, -9.5], [-52, 52, -6.5, 6.5], [-52, 52, 9.5, 22.5]]),
    noz=dict(kind="slot", w=120.0, h=4.0, z0=2.0, theta=0.0, gap=7.0, lpm=86.0, tu=0.05, lm=None, profile=None,
             body_h=14.0, body_d=28.0, body_margin=7.5, n=1, pitch=4.0, fan_deg=0.0),
    col=dict(w=125.0, z0=2.0, z1=8.0, gap=7.0, body_h=15.0, body_d=20.0, body_margin=5.0),
    chamber=dict(xh=200.0, y0=-150.0, y1=150.0, zt=148.0),
    iters=800, avg=300,
)


def merge(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    for k, v in (b or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


# ------------------------------------------------------------------------------------------------------------ geometry
def layout(s: dict) -> dict:
    """Key coordinates (mm) of a spec."""
    p, n, c, ch = s["plate"], s["noz"], s["col"], s["chamber"]
    pl = p["l"] if p["shape"] == "rect" else p["d"]
    pw = p["w"] if p["shape"] == "rect" else p["d"]
    yn = -pl / 2 - n["gap"]
    yc = pl / 2 + c["gap"]
    zt_n = n["z0"] + n["h"]
    body_h = max(n["body_h"], zt_n + 2.0)
    col_bh = max(c["body_h"], c["z1"] + 2.0)
    return dict(pl=pl, pw=pw, yn=yn, yc=yc, zn0=n["z0"], zn1=zt_n, noz_bh=body_h, col_bh=col_bh,
                xn=n["w"] / 2 + n["body_margin"], xc=c["w"] / 2 + c["body_margin"],
                yn_back=yn - n["body_d"], yc_back=yc + c["body_d"])


# ------------------------------------------------------------------------------------------------------------- sizing
def axis_nodes(breaks: list[float], size, extra: list[float] | None = None):
    """Segments between sorted breakpoints: [(t0, t1, n, grading)], sizes from size(t)."""
    bs = sorted(set(round(b, 6) for b in list(breaks) + list(extra or [])))
    segs = []
    for t0, t1 in zip(bs[:-1], bs[1:]):
        L = t1 - t0
        if L <= 1e-6:
            continue
        m = 200
        integ = sum((L / m) / size(t0 + (i + 0.5) * L / m) for i in range(m))
        nn = max(1, int(round(integ)))
        sa, sb = size(t0 + 1e-6), size(t1 - 1e-6)
        g = sb / sa if nn > 1 else 1.0
        if abs(g - 1.0) < 0.02:
            g = 1.0
        segs.append((t0, t1, nn, g))
    return segs


def nodes_from_segs(segs):
    """Cell edges along an axis exactly as blockMesh grades them (simpleGrading: last/first = g, geometric)."""
    pts = [segs[0][0]]
    for t0, t1, nn, g in segs:
        L = t1 - t0
        if nn == 1 or abs(g - 1) < 1e-12:
            ds = [L / nn] * nn
        else:
            e = g ** (1.0 / (nn - 1))
            a = L * (e - 1) / (e ** nn - 1)
            ds = [a * e ** i for i in range(nn)]
        t = t0
        for d in ds[:-1]:
            t += d
            pts.append(t)
        pts.append(t1)
    return pts


def sizing(s: dict, f: float):
    """Size functions for x, y and z (mm), and their extra breakpoints (where a ramp meets a plateau)."""
    lay = layout(s)
    b = {k: v * f for k, v in BASE.items() if k.startswith("s")}
    a_w, a_f = BASE["a_wall"], BASE["a_far"]
    mode = s["mode"]
    # x
    if mode == "cell":
        sxf = max(b["sx_cell"], s["noz"]["pitch"] / 60.0 * f)   # wide cells (flat nozzles far apart) get coarser x
        def sx(t):
            return sxf
        xex = []
    else:
        xf = max(lay["xn"], lay["xc"], lay["pw"] / 2) + 5.0
        sxf = b["sx_f"]
        sfar = min(b["sx_far_cap"], 12.0 * f)
        def sx(t):
            d = max(0.0, abs(t) - xf)
            return min(sfar, sxf + a_f * d)
        xex = [xf, xf + (sfar - sxf) / a_f]
    # y
    yf0, yf1 = lay["yn"] - 3.0, lay["yc"] + 3.0
    syf, sfar = b["sy_f"], b["s_far"]
    def sy(t):
        d = max(0.0, yf0 - t, t - yf1)
        return min(sfar, syf + a_f * d)
    yex = [yf0, yf1, yf0 - (sfar - syf) / a_f, yf1 + (sfar - syf) / a_f]
    # z
    zf = max(lay["zn1"], s["col"]["z1"]) + 4.0
    sw, ssh = b["sz_wall"], b["sz_sheet"]
    sze = s["noz"].get("sz_exit")            # a thin exit (an air knife's virtual slot): finer cells round it
    ze0, ze1 = lay["zn0"] - 1.0, lay["zn1"] + 1.0
    def sz(t):
        if t <= zf:
            v = min(ssh, sw + a_w * t)
        else:
            v = min(sfar, ssh + a_f * (t - zf))
        if sze and ze0 <= t <= ze1:
            v = min(v, sze * f)
        return v
    zex = [(ssh - sw) / a_w, zf, zf + (sfar - ssh) / a_f] + ([max(0.0, ze0), ze1] if sze else [])
    return (sx, xex), (sy, yex), (sz, zex)


# --------------------------------------------------------------------------------------------------------- blockMesh
def build_mesh(s: dict, f: float):
    lay = layout(s)
    mode = s["mode"]
    n, c, ch = s["noz"], s["col"], s["chamber"]
    (sx, xex), (sy, yex), (sz, zex) = sizing(s, f)

    # x breakpoints
    if mode == "2d":
        xb = [0.0, 1.0]
        xsegs = [(0.0, 1.0, 1, 1.0)]
    elif mode == "cell":
        half = n["pitch"] / 2
        a = (n.get("jet_w") or n["h"]) / 2
        xb = [0.0, a, half] + ([a * t for t in (0.25, 0.5, 0.75)] if n.get("fan_deg") else [])
        xsegs = axis_nodes(sorted(xb), sx)
    else:
        xb = [0.0, lay["pw"] / 2, n["w"] / 2, c["w"] / 2, lay["xn"], lay["xc"], ch["xh"]]
        if n.get("profile"):
            xb += [px for px in n["profile"]["edges"] if 0 < px < n["w"] / 2]
        if n["kind"] == "jets":   # a row of orifices (jet_w wide, h tall) across the half domain
            jw = n.get("jet_w") or n["h"]
            k = 0
            while True:
                xc0 = (k + 0.5) * n["pitch"] if n.get("stagger") else k * n["pitch"]
                if xc0 - jw / 2 >= n["w"] / 2:
                    break
                xb += [max(0.0, xc0 - jw / 2), xc0 + jw / 2]
                if n.get("fan_deg"):          # columns across a fanned orifice
                    xb += [xc0 + jw / 2 * t for t in (-0.5, 0.0, 0.5) if xc0 + jw / 2 * t > 0]
                k += 1
        xb = [x for x in xb if 0 <= x <= ch["xh"]]
        xsegs = axis_nodes(xb, sx, [x for x in xex if 0 < x < ch["xh"]])
    yb = [ch["y0"], lay["yn_back"], lay["yn"], -lay["pl"] / 2, lay["pl"] / 2, lay["yc"], lay["yc_back"], ch["y1"]]
    ysegs = axis_nodes(yb, sy, [y for y in yex if ch["y0"] < y < ch["y1"]])
    zb = [0.0, lay["zn0"], lay["zn1"], c["z0"], c["z1"], lay["noz_bh"], lay["col_bh"], ch["zt"]]
    zsegs = axis_nodes(zb, sz, [z for z in zex if 0 < z < ch["zt"]])

    X = [xsegs[0][0]] + [sg[1] for sg in xsegs]
    Y = [ysegs[0][0]] + [sg[1] for sg in ysegs]
    Z = [zsegs[0][0]] + [sg[1] for sg in zsegs]
    NX, NY, NZ = len(X), len(Y), len(Z)

    def vid(i, j, k):
        return i + NX * (j + NY * k)

    def solid(i, j, k):
        xm, ym, zm = 0.5 * (X[i] + X[i + 1]), 0.5 * (Y[j] + Y[j + 1]), 0.5 * (Z[k] + Z[k + 1])
        in_x_n = True if mode in ("2d", "cell") else xm < lay["xn"]
        in_x_c = True if mode in ("2d", "cell") else xm < lay["xc"]
        if lay["yn_back"] < ym < lay["yn"] and zm < lay["noz_bh"] and in_x_n:
            return "noz"
        if lay["yc"] < ym < lay["yc_back"] and zm < lay["col_bh"] and in_x_c:
            return "col"
        return None

    def in_inlet(i, k):
        xm, zm = 0.5 * (X[i] + X[i + 1]), 0.5 * (Z[k] + Z[k + 1])
        if not (lay["zn0"] < zm < lay["zn1"]):
            return None
        if mode == "2d":
            return 0
        if n["kind"] == "jets":
            jw = n.get("jet_w") or n["h"]
            if mode == "cell":
                return i if xm < jw / 2 else None
            p = n["pitch"]
            off = 0.5 * p if n.get("stagger") else 0.0
            kk = round((xm - off) / p)
            xc0 = off + kk * p
            if abs(xm - xc0) < jw / 2 and xc0 - jw / 2 < n["w"] / 2:
                return i
            return None
        if xm < n["w"] / 2:
            return i
        return None

    def in_outlet(i, k):
        xm, zm = 0.5 * (X[i] + X[i + 1]), 0.5 * (Z[k] + Z[k + 1])
        if not (c["z0"] < zm < c["z1"]):
            return False
        if mode in ("2d", "cell"):
            return True
        return xm < c["w"] / 2

    blocks, patches = [], {}
    nxb, nyb, nzb = NX - 1, NY - 1, NZ - 1
    inlet_cols = {}

    def add(name, face):
        patches.setdefault(name, []).append(face)

    for k in range(nzb):
        for j in range(nyb):
            for i in range(nxb):
                if solid(i, j, k):
                    continue
                v = [vid(i, j, k), vid(i + 1, j, k), vid(i + 1, j + 1, k), vid(i, j + 1, k),
                     vid(i, j, k + 1), vid(i + 1, j, k + 1), vid(i + 1, j + 1, k + 1), vid(i, j + 1, k + 1)]
                blocks.append((v, xsegs[i][2] if mode != "2d" else 1, ysegs[j][2], zsegs[k][2],
                               xsegs[i][3] if mode != "2d" else 1.0, ysegs[j][3], zsegs[k][3]))
                # x-min
                if i == 0:
                    add("front" if mode == "2d" else "sym", (v[0], v[4], v[7], v[3]))
                elif solid(i - 1, j, k):
                    add("nozzle" if solid(i - 1, j, k) == "noz" else "collector", (v[0], v[4], v[7], v[3]))
                # x-max
                if i == nxb - 1:
                    add("back" if mode == "2d" else ("sym2" if mode == "cell" else "walls"), (v[1], v[2], v[6], v[5]))
                elif solid(i + 1, j, k):
                    add("nozzle" if solid(i + 1, j, k) == "noz" else "collector", (v[1], v[2], v[6], v[5]))
                # y-min
                face = (v[0], v[1], v[5], v[4])
                if j == 0:
                    add("walls", face)
                elif solid(i, j - 1, k) == "noz":
                    col = in_inlet(i, k) if abs(Y[j] - lay["yn"]) < 1e-6 else None
                    if col is None:
                        add("nozzle", face)
                    else:
                        add(f"in{col:03d}", face)
                        inlet_cols.setdefault(col, (X[i], X[i + 1]))
                elif solid(i, j - 1, k) == "col":
                    add("collector", face)
                # y-max
                face = (v[3], v[7], v[6], v[2])
                if j == nyb - 1:
                    add("walls", face)
                elif solid(i, j + 1, k) == "col":
                    if abs(Y[j + 1] - lay["yc"]) < 1e-6 and in_outlet(i, k):
                        add("outlet", face)
                    else:
                        add("collector", face)
                elif solid(i, j + 1, k) == "noz":
                    add("nozzle", face)
                # z-min
                face = (v[0], v[3], v[2], v[1])
                if k == 0:
                    add("floor", face)
                elif solid(i, j, k - 1):
                    add("nozzle" if solid(i, j, k - 1) == "noz" else "collector", face)
                # z-max
                face = (v[4], v[5], v[6], v[7])
                if k == nzb - 1:
                    vent = c.get("vent") and Y[j] >= lay["yc_back"] - 1e-6
                    add("vent" if vent else "walls", face)
                elif solid(i, j, k + 1):
                    add("nozzle" if solid(i, j, k + 1) == "noz" else "collector", face)

    verts = [(X[i], Y[j], Z[k]) for k in range(NZ) for j in range(NY) for i in range(NX)]
    ncells = sum(b[1] * b[2] * b[3] for b in blocks)
    Xn = nodes_from_segs(xsegs) if mode != "2d" else [0.0, 1.0]
    return dict(X=X, Y=Y, Z=Z, Xn=Xn, Yn=nodes_from_segs(ysegs), Zn=nodes_from_segs(zsegs), xsegs=xsegs, ysegs=ysegs,
                zsegs=zsegs, verts=verts, blocks=blocks, patches=patches, inlet_cols=inlet_cols, ncells=ncells, layout=lay)


def hdr(cls, obj, loc=""):
    return ("FoamFile\n{\n    version 2.0;\n    format ascii;\n    class " + cls + ";\n" +
            (f'    location "{loc}";\n' if loc else "") + f"    object {obj};\n}}\n")


def blockmesh_dict(m: dict, mode: str) -> str:
    out = [hdr("dictionary", "blockMeshDict"), "scale 0.001;\n", "vertices\n(\n"]
    out += [f"    ({x:.10g} {y:.10g} {z:.10g})\n" for x, y, z in m["verts"]]
    out.append(");\nblocks\n(\n")
    for v, nx, ny, nz, gx, gy, gz in m["blocks"]:
        out.append(f"    hex ({' '.join(map(str, v))}) ({nx} {ny} {nz}) simpleGrading ({gx:.6g} {gy:.6g} {gz:.6g})\n")
    out.append(");\nedges ();\nboundary\n(\n")
    types = {"sym": "symmetryPlane", "sym2": "symmetryPlane", "front": "empty", "back": "empty", "outlet": "patch",
             "vent": "patch"}
    for name, faces in m["patches"].items():
        t = types.get(name, "patch" if name.startswith("in") else "wall")
        out.append(f"    {name}\n    {{\n        type {t};\n        faces\n        (\n")
        out += [f"            ({' '.join(map(str, fc))})\n" for fc in faces]
        out.append("        );\n    }\n")
    out.append(");\nmergePatchPairs ();\n")
    return "".join(out)


# ---------------------------------------------------------------------------------------------------- inlet velocity
def inlet_values(s: dict, m: dict):
    """{patch: (Ux, Uy, Uz) m/s} and the flows (m3/s, in the modelled part) in and out."""
    lay = m["layout"]
    n, mode = s["noz"], s["mode"]
    th = math.radians(n["theta"])
    Z = m["Z"]
    hz = lay["zn1"] - lay["zn0"]
    cols = m["inlet_cols"]
    # flow through the modelled part of the exit
    q_total = n["lpm"] / 60000.0
    if n["kind"] == "jets":
        if mode == "cell":
            q_model = q_total / n["n"] / 2.0          # half a jet
            area = ((n.get("jet_w") or n["h"]) / 2) * hz * 1e-6
        else:
            q_model = q_total / 2.0
            area = sum((x1 - x0) for x0, x1 in cols.values()) * hz * 1e-6
    elif mode == "2d":
        # 2d: the flow of a 1 mm wide strip of the slot
        q_model = q_total * (1.0 / n["w"])
        area = 1.0 * hz * 1e-6
    else:
        q_model = q_total / 2.0
        area = sum((x1 - x0) for x0, x1 in cols.values()) * hz * 1e-6
    prof = n.get("profile")
    vals = {}
    if prof and mode == "3d" and n["kind"] == "slot":
        import numpy as np
        pe, pf = np.array(prof["edges"], float), np.array(prof["f"], float)
        w = {c: float(pf[min(len(pf) - 1, max(0, int(np.searchsorted(pe, 0.5 * (x0 + x1)) - 1)))]) for c, (x0, x1) in cols.items()}
        wsum = sum(w[c] * (x1 - x0) for c, (x0, x1) in cols.items()) * hz * 1e-6
        for c in cols:
            u = q_model / wsum * w[c] / math.cos(th)
            vals[f"in{c:03d}"] = (0.0, u * math.cos(th), -u * math.sin(th))
    else:
        u0 = q_model / area / math.cos(th)
        fan = math.radians(n.get("fan_deg", 0.0)) / 2.0
        for c, (x0, x1) in cols.items():
            ux = 0.0
            if fan > 0 and n["kind"] == "jets":
                # the half-fan: the jet's columns turn outward in proportion to their offset from the jet's centre
                p = n["pitch"]
                off = 0.5 * p if n.get("stagger") else 0.0
                xm = 0.5 * (x0 + x1)
                xc0 = 0.0 if mode == "cell" else off + round((xm - off) / p) * p
                ux = math.sin(fan * (xm - xc0) / ((n.get("jet_w") or n["h"]) / 2))
            uy = math.sqrt(max(0.0, 1 - ux ** 2))
            vals[f"in{c:03d}"] = (u0 * ux, u0 * uy * math.cos(th), -u0 * uy * math.sin(th))
        if fan > 0 and n["kind"] == "jets" and mode != "2d":
            # a fanned exit turns part of its speed sideways: scale so the flow through the exit stays q_model
            q_t = sum(vals[f"in{c:03d}"][1] * (x1 - x0) for c, (x0, x1) in cols.items()) * hz * 1e-6
            vals = {k: tuple(v * q_model / q_t for v in vv) for k, vv in vals.items()}
        if mode == "2d":
            vals = {"in000": (0.0, u0 * math.cos(th), -u0 * math.sin(th))}
    # outlet: even draw of the same flow
    oc = s["col"]
    Zc = oc["z1"] - oc["z0"]
    if mode == "2d":
        a_out = 1.0 * Zc * 1e-6
    elif mode == "cell":
        a_out = n["pitch"] / 2 * Zc * 1e-6
    else:
        a_out = oc["w"] / 2 * Zc * 1e-6
    # exact inflow from the patch areas
    q_in = 0.0
    if mode == "2d":
        q_in = vals["in000"][1] * area
    else:
        for c, (x0, x1) in cols.items():
            q_in += vals[f"in{c:03d}"][1] * (x1 - x0) * hz * 1e-6
    q_out = q_in * (oc["lpm"] / n["lpm"]) if oc.get("lpm") else q_in
    u_out = q_out / a_out
    return vals, q_in, u_out, area


def write_case(spec: dict, out: str, res: str = "medium") -> dict:
    s = merge(DEFAULT, spec)
    f = RES[res]
    m = build_mesh(s, f)
    o = pathlib.Path(out)
    (o / "system").mkdir(parents=True, exist_ok=True)
    (o / "constant").mkdir(exist_ok=True)
    (o / "0").mkdir(exist_ok=True)
    (o / "system" / "blockMeshDict").write_text(blockmesh_dict(m, s["mode"]))
    vals, q_in, u_out, a_in = inlet_values(s, m)
    n = s["noz"]
    hz = m["layout"]["zn1"] - m["layout"]["zn0"]
    u0 = max(abs(v[1]) for v in vals.values())
    tu = n["tu"]
    lm = (n["lm"] if n.get("lm") else 0.07 * hz) * 1e-3
    k_in = 1.5 * (tu * u0) ** 2
    w_in = math.sqrt(k_in) / (0.09 ** 0.25 * lm)
    k0, w0 = max(k_in * 0.1, 1e-6), max(w_in * 0.1, 10.0)
    inl = [p for p in m["patches"] if p.startswith("in")]
    walls = [p for p in m["patches"] if p in ("floor", "walls", "nozzle", "collector")]
    special = {"sym": "symmetryPlane", "sym2": "symmetryPlane", "front": "empty", "back": "empty"}
    sp_bc = "".join(f"    {p} {{ type {t}; }}\n" for p, t in special.items() if p in m["patches"])
    ub = "".join(f"    {p} {{ type fixedValue; value uniform ({v[0]:.12g} {v[1]:.12g} {v[2]:.12g}); }}\n" for p, v in vals.items())
    has_vent = "vent" in m["patches"]
    vU = "    vent { type pressureInletOutletVelocity; value uniform (0 0 0); }\n" if has_vent else ""
    vp = "    vent { type fixedValue; value uniform 0; }\n" if has_vent else ""
    vnut = "    vent { type calculated; value uniform 0; }\n" if has_vent else ""
    W = "(" + "|".join(walls) + ")"
    files = {}
    files["0/U"] = hdr("volVectorField", "U") + f"""dimensions [0 1 -1 0 0 0 0];
internalField uniform (0 {0.0 if s["mode"] != "3d" else 0.3} 0);
boundaryField
{{
{ub}    outlet {{ type fixedValue; value uniform (0 {u_out:.12g} 0); }}
    "{W}" {{ type noSlip; }}
{vU}{sp_bc}}}
"""
    files["0/p"] = hdr("volScalarField", "p") + f"""dimensions [0 2 -2 0 0 0 0];
internalField uniform 0;
boundaryField
{{
    "(in.*|outlet)" {{ type zeroGradient; }}
    "{W}" {{ type zeroGradient; }}
{vp}{sp_bc}}}
"""
    for name, val0, inbc, wall in (("k", k0, f"turbulentIntensityKineticEnergyInlet; intensity {tu:.4g}; value uniform {k_in:.4g}", "kqRWallFunction"),
                                   ("omega", w0, f"turbulentMixingLengthFrequencyInlet; mixingLength {lm:.4g}; value uniform {w_in:.4g}", "omegaWallFunction")):
        dim = "[0 2 -2 0 0 0 0]" if name == "k" else "[0 0 -1 0 0 0 0]"
        files[f"0/{name}"] = hdr("volScalarField", name) + f"""dimensions {dim};
internalField uniform {val0:.4g};
boundaryField
{{
    "in.*" {{ type {inbc}; }}
    outlet {{ type zeroGradient; }}
    "{W}" {{ type {wall}; value uniform {val0:.4g}; }}
{"    vent { type inletOutlet; inletValue uniform %.4g; value uniform %.4g; }" % (val0, val0) + chr(10) if has_vent else ""}{sp_bc}}}
"""
    files["0/nut"] = hdr("volScalarField", "nut") + f"""dimensions [0 2 -1 0 0 0 0];
internalField uniform 0;
boundaryField
{{
    "(in.*|outlet)" {{ type calculated; value uniform 0; }}
    "{W}" {{ type nutLowReWallFunction; value uniform 0; }}
{vnut}{sp_bc}}}
"""
    files["constant/transportProperties"] = hdr("dictionary", "transportProperties") + f"transportModel Newtonian;\nnu {NU:.6g};\n"
    files["constant/turbulenceProperties"] = hdr("dictionary", "turbulenceProperties") + \
        "simulationType RAS;\nRAS\n{\n    RASModel kOmegaSST;\n    turbulence on;\n    printCoeffs on;\n}\n"
    ch = s["chamber"]
    xr = 0.5 if s["mode"] == "2d" else (0.25 * n["pitch"] if s["mode"] == "cell" else ch["xh"] - 5.0)
    pref = (xr * 1e-3, (ch["y1"] - 5.0) * 1e-3, (ch["zt"] - 5.0) * 1e-3)
    it, avg = int(s["iters"]), int(s["avg"])
    files["system/controlDict"] = hdr("dictionary", "controlDict") + f"""application simpleFoam;
startFrom latestTime;
startTime 0;
stopAt endTime;
endTime {it};
deltaT 1;
writeControl timeStep;
writeInterval {it};
purgeWrite 0;
writeFormat ascii;
writePrecision 7;
writeCompression off;
timeFormat general;
runTimeModifiable true;
functions
{{
    wallShearStress {{ type wallShearStress; libs (fieldFunctionObjects); patches (floor); writeControl writeTime; log false; }}
    avg {{ type fieldAverage; libs (fieldFunctionObjects); timeStart {max(0, it - avg)}; writeControl writeTime;
          fields ( U {{ mean on; prime2Mean off; base time; }} p {{ mean on; prime2Mean off; base time; }}
                   k {{ mean on; prime2Mean off; base time; }}
                   wallShearStress {{ mean on; prime2Mean off; base time; }} ); }}
    yPlus {{ type yPlus; libs (fieldFunctionObjects); writeControl writeTime; log false; }}
    pIn {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name {inl[0]}; operation areaAverage; fields (p); writeFields false; writeControl timeStep; writeInterval 10; log false; }}
    pOut {{ type surfaceFieldValue; libs (fieldFunctionObjects); regionType patch; name outlet; operation areaAverage; fields (p); writeFields false; writeControl timeStep; writeInterval 10; log false; }}
}}
"""
    files["system/fvSchemes"] = hdr("dictionary", "fvSchemes") + """ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; grad(k) cellLimited Gauss linear 1; grad(omega) cellLimited Gauss linear 1; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,k) bounded Gauss limitedLinear 1;
    div(phi,omega) bounded Gauss limitedLinear 1;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }
"""
    simplec = s.get("solver", "simplec" if s["mode"] == "3d" else "simple") == "simplec"
    files["system/fvSolution"] = hdr("dictionary", "fvSolution") + f"""solvers
{{
    p {{ solver GAMG; tolerance 1e-8; relTol 0.05; smoother GaussSeidel; }}
    "(U|k|omega)" {{ solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0.1; }}
}}
SIMPLE
{{
    nNonOrthogonalCorrectors 0;
    consistent {"yes" if simplec else "no"};
    pRefPoint ({pref[0]:.6g} {pref[1]:.6g} {pref[2]:.6g});
    pRefValue 0;
    residualControl {{ p 1e-6; U 1e-7; "(k|omega)" 1e-7; }}
}}
relaxationFactors
{{
    fields {{ p {1 if simplec else 0.3}; }}
    equations {{ U 0.7; k {0.6 if simplec else 0.7}; omega {0.6 if simplec else 0.7}; }}
}}
"""
    files["system/decomposeParDict"] = hdr("dictionary", "decomposeParDict") + "numberOfSubdomains 2;\nmethod scotch;\n"
    for k_, v_ in files.items():
        (o / k_).write_text(v_)
    meta = dict(spec=s, res=res, factor=f, ncells=m["ncells"], layout=m["layout"], q_in_model_m3s=q_in,
                u_out=u_out, inlet_area_m2=a_in, inlet=dict((p, list(v)) for p, v in vals.items()),
                inlet_cols={str(c): list(v) for c, v in m["inlet_cols"].items()},
                X=m["Xn"], Y=m["Yn"], Z=m["Zn"], k_in=k_in, omega_in=w_in, u0=u0)
    (o / "gcfd.json").write_text(json.dumps(meta, indent=1))
    return meta


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("write",))
    ap.add_argument("spec")
    ap.add_argument("out")
    ap.add_argument("--res", default="medium", choices=tuple(RES))
    a = ap.parse_args()
    sp = json.loads(pathlib.Path(a.spec).read_text()) if a.spec.endswith(".json") else json.loads(a.spec)
    meta = write_case(sp, a.out, a.res)
    print(a.out, meta["ncells"], "cells")
