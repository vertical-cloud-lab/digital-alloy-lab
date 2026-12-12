"""Lids and doors on their gaskets under purge pressure: CalculiX shell models (issue #387, 2026-12-12).

For each chamber option the lid (a stock box's door, a laser-cut plate, a vacuum chamber's door plate) is a shell of its
own gauge and material, with an optional return (the formed skirt of a stock door) as shell strips round its edge. The
gasket is a line of springs to ground along its centerline, each spring the gasket's secant stiffness per length at its
squeeze times the node's share of the line. Latches and clamps are small patches of nodes; hinges hold their leaves in
x, y and z.

Two linear load cases, superposed (exact up to the first point where the gasket loses contact):
  1. closing: every latch, clamp and hinge patch is pulled down by the gasket's squeeze (no pressure);
  2. pressure: 10 mbar on the lid inside the gasket line, with the patches held where they are.
At pressure p the compression at each gasket node is c(p) = c_closed + (p / 10 mbar) * dc_10. The seal limit is the
lowest p at which any node's compression reaches zero (the line starts to open). The same superposition gives the
latch and hinge loads at any pressure.

The method follows desktop-lpbf/fast-track/analysis/fea/ft_struct.py case 4a (the Saginaw door on its poured gasket:
spring bed on the gasket footprint, latch and hinges pulling the door down by the squeeze, pressure inside the gasket
line), which used solid elements on the CAD and NLGEOM. Here the door is a flat shell, so the dished panel, the bores
and the bonded window stack are left out; case 'saginaw_drawn' is run against that model's numbers as the check.

Run:  /tmp/venv/bin/python desktop-lpbf/pareto/chamber/sim/lid_fea.py [case ...]   (all cases: a few minutes)
Writes desktop-lpbf/pareto/chamber/out/lid_fea.json and lid_fea.md. Scratch in /tmp/pareto-chamber/lid.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import subprocess
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
RUN = pathlib.Path(os.environ.get("LID_RUN", "/tmp/pareto-chamber/lid"))
IN = 25.4
PSI = 0.006894757          # MPa
P_REF = 1.0e-3             # MPa = 10 mbar

MAT = {
    "ss304": dict(E=193000.0, nu=0.29, name="304 stainless"),
    "al6061": dict(E=68900.0, nu=0.33, name="6061-T6"),
    "al5052": dict(E=70300.0, nu=0.33, name="5052-H32"),
    "steel": dict(E=200000.0, nu=0.29, name="carbon steel"),
    "acrylic": dict(E=3000.0, nu=0.37, name="cast acrylic"),
}

# Gaskets: secant stiffness per length at the squeeze (N/mm per mm of line) = force per length / squeeze.
# Sponge grades: ASTM D1056 compression-deflection at 25 % (2A2 5-9 psi, 2A4 13-17 psi), times the strip width.
# O-ring cords: Lindley's formula as ft_struct.lindley (Gent's E from Shore A).
def lindley(cs, shore, s):
    E = 0.0981 * (56 + 7.62336 * shore) / (0.137505 * (254 - 2.54 * shore))
    return cs * E * (1.25 * s ** 1.5 + 50 * s ** 6)


def sponge(width, height, cfd_psi, s=0.25):
    sq = s * height
    return dict(k=cfd_psi * PSI * width / sq, squeeze=sq, width=width,
                label=f"{width:g} x {height:g} mm closed-cell sponge, {cfd_psi:g} psi at 25 % (ASTM D1056), {s:.0%} squeeze")


def oring(cs, shore, s):
    sq = s * cs
    return dict(k=lindley(cs, shore, s) / sq, squeeze=sq, width=cs,
                label=f"Ø{cs:g} mm {shore:g}A O-ring cord, {s:.0%} squeeze (Lindley)")


GASKETS = {
    "poured_2a2": sponge(8.0, 4.0, 7.0),        # the Saginaw's poured foam, bracketed as 2A2 (ft_struct GASKETS)
    "poured_2a4": sponge(8.0, 4.0, 15.0),
    "sponge_12x6_2a2": sponge(12.7, 6.35, 7.0),  # 1/2 x 1/4 in. adhesive-backed silicone sponge strip, soft
    "oring_cube": oring(5.33, 70.0, 0.20),       # a -3xx cord (5.33 mm) in a vacuum plate's groove, 20 % squeeze
}


# --------------------------------------------------------------------------------------------------
# mesh: a structured quad grid on the lid (z = 0), with grid lines on the gasket centerline and on the patch centers,
# and the return as strips of quads going down from the four edges
# --------------------------------------------------------------------------------------------------
def axis_coords(half, keys, h):
    pts = sorted(set([-half, half] + [k for k in keys if -half < k < half]))
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.ceil((b - a) / h - 1e-9)))
        out += list(np.linspace(a, b, n + 1)[1:])
    xs = np.array(out)
    keep = np.concatenate([[True], np.diff(xs) > 0.2])
    return xs[keep]


def build_mesh(c, h):
    a, b = c["a"], c["b"]
    go = c["gasket_off"] + c["gasket"]["width"] / 2           # gasket centerline offset from the lid's edge
    gx, gy = a / 2 - go, b / 2 - go
    kx = [gx, -gx] + [p[0] for p in c["clamps"]] + [x for hh in c["hinges"] for x in (hh[0], hh[1])]
    ky = [gy, -gy] + [p[1] for p in c["clamps"]] + [y for hh in c["hinges"] for y in (hh[2], hh[3])]
    for hole in c.get("holes", []) + [(r[0], r[1], r[3]) for r in c.get("rings", [])]:
        kx += [hole[0] - hole[2], hole[0] + hole[2]]
        ky += [hole[1] - hole[2], hole[1] + hole[2]]
    xs, ys = axis_coords(a / 2, kx, h), axis_coords(b / 2, ky, h)
    nid = {}
    nodes = []

    def node(x, y, z):
        key = (round(x, 4), round(y, 4), round(z, 4))
        if key not in nid:
            nid[key] = len(nodes) + 1
            nodes.append(key)
        return nid[key]

    els, inside = [], []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            xm, ym = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any((xm - hx) ** 2 + (ym - hy) ** 2 < hr ** 2 for hx, hy, hr in c.get("holes", [])):
                continue
            if any((xm - r[0]) ** 2 + (ym - r[1]) ** 2 < r[3] ** 2 for r in c.get("rings", [])):
                continue
            e = (node(xs[i], ys[j], 0), node(xs[i + 1], ys[j], 0), node(xs[i + 1], ys[j + 1], 0), node(xs[i], ys[j + 1], 0))
            ring = [k for k, r in enumerate(c.get("rings", [])) if (xm - r[0]) ** 2 + (ym - r[1]) ** 2 < r[2] ** 2]
            els.append((f"ring{ring[0]}" if ring else "plate", e))
            inside.append(abs(xm) < gx and abs(ym) < gy)
    ret = c.get("ret", 0.0)
    if ret > 0:
        nz = max(1, int(math.ceil(ret / h)))
        zs = np.linspace(0, -ret, nz + 1)
        for k in range(nz):
            for i in range(len(xs) - 1):       # y = -b/2 and +b/2 edges
                for y0 in (-b / 2, b / 2):
                    e = (node(xs[i], y0, zs[k]), node(xs[i + 1], y0, zs[k]), node(xs[i + 1], y0, zs[k + 1]), node(xs[i], y0, zs[k + 1]))
                    els.append(("ret", e))
                    inside.append(False)
            for j in range(len(ys) - 1):
                for x0 in (-a / 2, a / 2):
                    e = (node(x0, ys[j], zs[k]), node(x0, ys[j + 1], zs[k]), node(x0, ys[j + 1], zs[k + 1]), node(x0, ys[j], zs[k + 1]))
                    els.append(("ret", e))
                    inside.append(False)
    X = np.array(nodes)
    # gasket line nodes and their tributary lengths
    on_line = []
    for n, (x, y, z) in enumerate(nodes, start=1):
        if abs(z) > 1e-6:
            continue
        if (abs(abs(x) - gx) < 1e-3 and abs(y) <= gy + 1e-3) or (abs(abs(y) - gy) < 1e-3 and abs(x) <= gx + 1e-3):
            on_line.append(n)
    trib = {}
    for n in on_line:
        x, y, _ = nodes[n - 1]
        L = 0.0
        if abs(abs(x) - gx) < 1e-3:            # on an x = +-gx side: neighbors along y
            yy = sorted(set(round(nodes[m - 1][1], 4) for m in on_line if abs(nodes[m - 1][0] - x) < 1e-3))
            k = yy.index(round(y, 4))
            L += ((yy[k + 1] - yy[k]) / 2 if k + 1 < len(yy) else 0) + ((yy[k] - yy[k - 1]) / 2 if k > 0 else 0)
        if abs(abs(y) - gy) < 1e-3:
            xx = sorted(set(round(nodes[m - 1][0], 4) for m in on_line if abs(nodes[m - 1][1] - y) < 1e-3))
            k = xx.index(round(x, 4))
            L += ((xx[k + 1] - xx[k]) / 2 if k + 1 < len(xx) else 0) + ((xx[k] - xx[k - 1]) / 2 if k > 0 else 0)
        trib[n] = L
    return dict(X=X, els=els, inside=inside, line=on_line, trib=trib, gx=gx, gy=gy, xs=xs, ys=ys)


def patch_nodes(m, x0, x1, y0, y1):
    X = m["X"]
    sel = (X[:, 0] >= x0 - 1e-3) & (X[:, 0] <= x1 + 1e-3) & (X[:, 1] >= y0 - 1e-3) & (X[:, 1] <= y1 + 1e-3) & (np.abs(X[:, 2]) < 1e-6)
    ids = list(np.nonzero(sel)[0] + 1)
    if not ids:                                    # nearest node
        d = (X[:, 0] - (x0 + x1) / 2) ** 2 + (X[:, 1] - (y0 + y1) / 2) ** 2 + 1e6 * np.abs(X[:, 2])
        ids = [int(np.argmin(d)) + 1]
    return ids


def nset(name, ids):
    ids = list(ids)
    s = f"*NSET, NSET={name}\n"
    for k in range(0, len(ids), 12):
        s += ", ".join(str(i) for i in ids[k:k + 12]) + ",\n"
    return s


def elset(name, ids):
    ids = list(ids)
    s = f"*ELSET, ELSET={name}\n"
    for k in range(0, len(ids), 12):
        s += ", ".join(str(i) for i in ids[k:k + 12]) + ",\n"
    return s


def write_inp(job, c, m, step):
    mat = MAT[c["mat"]]
    L = ["*HEADING", f"lid {c['name']} {step}", "*NODE"]
    for n, (x, y, z) in enumerate(m["X"], start=1):
        L.append(f"{n}, {x:.5f}, {y:.5f}, {z:.5f}")
    plate = [k + 1 for k, (g, _) in enumerate(m["els"]) if g == "plate"]
    ret = [k + 1 for k, (g, _) in enumerate(m["els"]) if g == "ret"]
    L.append("*ELEMENT, TYPE=S4, ELSET=EALL")
    for k, (_, e) in enumerate(m["els"], start=1):
        L.append(f"{k}, {e[0]}, {e[1]}, {e[2]}, {e[3]}")
    ne = len(m["els"])
    out = "\n".join(L) + "\n"
    out += elset("EPLATE", plate)
    if ret:
        out += elset("ERET", ret)
    out += elset("EIN", [k + 1 for k, f in enumerate(m["inside"]) if f])
    # gasket springs, grouped by stiffness
    groups = {}
    for n in m["line"]:
        kk = round(c["gasket"]["k"] * m["trib"][n], 6)
        groups.setdefault(kk, []).append(n)
    eid = ne
    for g, (kk, ns) in enumerate(sorted(groups.items())):
        out += f"*ELEMENT, TYPE=SPRING1, ELSET=GS{g}\n"
        for n in ns:
            eid += 1
            out += f"{eid}, {n}\n"
        out += f"*SPRING, ELSET=GS{g}\n3\n{kk:.6E}\n"
    out += nset("NLINE", m["line"])
    pz = [n for p in c["_patches"]["z"] for n in p]
    pxy = [n for p in c["_patches"]["xy"] for n in p]
    out += nset("NPZ", sorted(set(pz)))
    if pxy:
        out += nset("NPXY", sorted(set(pxy)))
    for k, p in enumerate(c["_patches"]["z"]):
        out += nset(f"NP{k}", p)
    out += f"*MATERIAL, NAME=M\n*ELASTIC\n{mat['E']}, {mat['nu']}\n"
    out += f"*SHELL SECTION, ELSET=EPLATE, MATERIAL=M\n{c['t']}\n"
    for k, r in enumerate(c.get("rings", [])):
        ids = [j + 1 for j, (g, _) in enumerate(m["els"]) if g == f"ring{k}"]
        if ids:
            rm = MAT[r[5]]
            out += elset(f"ERING{k}", ids) + f"*MATERIAL, NAME=MR{k}\n*ELASTIC\n{rm['E']}, {rm['nu']}\n"
            out += f"*SHELL SECTION, ELSET=ERING{k}, MATERIAL=MR{k}\n{r[4]}\n"
    if ret:
        out += f"*SHELL SECTION, ELSET=ERET, MATERIAL=M\n{c.get('t_ret', c['t'])}\n"
    out += "*STEP\n*STATIC\n*BOUNDARY\n"
    dz = -c["gasket"]["squeeze"] if step == "close" else 0.0
    out += f"NPZ, 3, 3, {dz:.6f}\n"
    if pxy:
        out += "NPXY, 1, 2, 0.0\n"
    if step == "press":
        # CalculiX S4 with these node orders (normal +z): a positive P moves the plate +z (checked: check_plate's P -1 kPa
        # deflects it -z by Timoshenko's amount), so internal pressure is +p
        out += f"*DLOAD\nEIN, P, {P_REF:.6E}\n"
    out += "*NODE PRINT, NSET=NLINE\nU\n*NODE PRINT, NSET=NPZ, TOTALS=ONLY\nRF\n"
    for k in range(len(c["_patches"]["z"])):
        out += f"*NODE PRINT, NSET=NP{k}, TOTALS=ONLY\nRF\n"
    out += "*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n"
    (RUN / f"{job}.inp").write_text(out)


def run(job):
    t0 = time.time()
    r = subprocess.run(["ccx", "-i", job], cwd=RUN, capture_output=True, text=True, env={**os.environ, "OMP_NUM_THREADS": "4"})
    if "Job finished" not in r.stdout:
        raise RuntimeError(f"ccx {job} failed:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return time.time() - t0


def read_dat(job):
    txt = (RUN / f"{job}.dat").read_text()
    blocks = re.split(r"\n\s*(displacements|forces|total force)", txt)
    U, totals = {}, []
    sec = None
    for line in txt.splitlines():
        s = line.strip()
        if s.startswith("displacements"):
            sec = "U"
            continue
        if s.startswith("total force"):
            sec = "T"
            continue
        if s.startswith("forces"):
            sec = "F"
            continue
        if not s:
            continue
        parts = s.split()
        try:
            vals = [float(v) for v in parts]
        except ValueError:
            continue
        if sec == "U" and len(vals) == 4:
            U[int(vals[0])] = vals[1:]
        elif sec == "T" and len(vals) == 3:
            totals.append(vals)
    return U, totals


def read_vm_max(job, m):
    """Peak von Mises (MPa) from the .frd's stress block, over all expanded nodes (a shell's top and bottom faces)."""
    frd = (RUN / f"{job}.frd").read_text().splitlines()
    vm = 0.0
    on = False
    for line in frd:
        if line.startswith(" -4  STRESS"):
            on = True
            continue
        if on:
            if line.startswith(" -3"):
                break
            if line.startswith(" -1"):
                s = [float(line[13 + 12 * k:25 + 12 * k]) for k in range(6)]
                sx, sy, sz, txy, tyz, tzx = s
                v = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + tyz ** 2 + tzx ** 2))
                vm = max(vm, v)
    return vm


def solve(c, h=None):
    h = h or c.get("h", 5.0)
    RUN.mkdir(parents=True, exist_ok=True)
    m = build_mesh(c, h)
    pz, pxy = [], []
    for (x, y, r_) in c["clamps"]:
        pz.append(patch_nodes(m, x - r_, x + r_, y - r_, y + r_))
    for (x0, x1, y0, y1) in c["hinges"]:
        ids = patch_nodes(m, x0, x1, y0, y1)
        pz.append(ids)
        pxy.append(ids)
    if not c["hinges"]:                              # a lift-off lid: the clamps' friction holds it in plane
        pxy = [p for p in pz]
    c["_patches"] = dict(z=pz, xy=pxy)
    job = re.sub(r"[^A-Za-z0-9_]", "_", c["name"])
    tt = 0.0
    res = {}
    for step in ("close", "press"):
        write_inp(f"{job}_{step}", c, m, step)
        tt += run(f"{job}_{step}")
        res[step] = read_dat(f"{job}_{step}")
    U0, T0 = res["close"]
    U1, T1 = res["press"]
    line = m["line"]
    c0 = np.array([-U0[n][2] for n in line])
    dc = np.array([-U1[n][2] for n in line])
    neg = dc < -1e-12
    if (c0 <= 0).any():
        p_open = 0.0
        open_closed_mm = float(sum(m["trib"][n] for n, v in zip(line, c0) if v <= 0))
    else:
        open_closed_mm = 0.0
        p_open = float(np.min(c0[neg] / -dc[neg]) * 10.0) if neg.any() else math.inf
    k_open = int(np.argmin(np.where(neg, c0 / np.where(neg, -dc, 1), np.inf))) if neg.any() else None
    where = m["X"][line[k_open] - 1][:2].round(1).tolist() if k_open is not None else None
    vm_press = read_vm_max(f"{job}_press", m)
    vm_close = read_vm_max(f"{job}_close", m)
    # T0/T1: first the all-patches total, then one per patch (z component = clamp load; ccx gives the reaction on the lid)
    nz = len(pz)
    f_close = [abs(t[2]) for t in T0[1:1 + nz]]
    f_press10 = [t[2] for t in T1[1:1 + nz]]
    area = 4 * m["gx"] * m["gy"]
    out = dict(name=c["name"], label=c["label"], lid=f"{c['a']:.1f} x {c['b']:.1f} x {c['t']:.3f} mm {MAT[c['mat']]['name']}",
               ret_mm=c.get("ret", 0.0), gasket=c["gasket"]["label"], gasket_k_N_per_mm_per_mm=c["gasket"]["k"],
               squeeze_mm=c["gasket"]["squeeze"], gasket_line_mm=float(sum(m["trib"].values())),
               area_inside_gasket_cm2=area / 100, closure_points=len(c["clamps"]) + len(c["hinges"]),
               clamps=len(c["clamps"]), hinges=len(c["hinges"]), mesh_h_mm=h, nodes=len(m["X"]), elements=len(m["els"]),
               least_compression_mm=dict(closed=float(c0.min()), p10=float((c0 + dc).min()), p20=float((c0 + 2 * dc).min()),
                                         p50=float((c0 + 5 * dc).min())),
               line_open_when_latched_mm=open_closed_mm,
               seal_limit_mbar=p_open, opens_first_at_xy=where,
               clamp_load_closed_N=[round(v, 1) for v in f_close],
               clamp_load_p50_N=[round(a_ + 5 * abs(b_), 1) for a_, b_ in zip(f_close, f_press10)],
               load_p50_N=area * 5 * P_REF,
               vm_max_closed_MPa=vm_close, vm_max_p50_MPa_linear=vm_close + 5 * read_vm_max(f"{job}_press", m) if False else None,
               vm_max_p10_only_MPa=vm_press, solve_s=tt, status="simulated (CalculiX 2.21, S4 shells, linear superposition)")
    return out


# --------------------------------------------------------------------------------------------------
# the cases
# --------------------------------------------------------------------------------------------------
# the window stack and camera port ring, relative to the door's center (door center = P['deck_c'] (-28, 45) in the model):
# round 3 v2 (the struct.md 4a run): Ø50.8 window stack at world (0, -11), Ø53 bore, ring taken as Ø90 x 12 mm 6061 (estimate);
# camera port at world (-70, -55), Ø28 bore, ring Ø44 x 7 mm (estimate). FT-1T3 (current): Ø120 ring, Ø94 bore at (0, -6.5);
# camera port at (-95, -50).
STACK_V2 = [(28.0, -56.0, 45.0, 26.5, 12.0, "al6061"), (-42.0, -100.0, 22.0, 14.0, 7.0, "al6061")]
STACK_T3 = [(28.0, -51.5, 60.0, 47.0, 12.0, "al6061"), (-67.0, -95.0, 22.0, 14.0, 7.0, "al6061")]


def saginaw(name, label, door=(15.50 * IN, 11.63 * IN), ret=5.5, gasket="poured_2a2", extra=(), latches=None, hinge_x=(-120.0, 120.0),
            rings=None):
    a, b = door
    iy = 12.0 * IN - 2 * 0.075 * IN
    lip = 22.0
    ys = -iy / 2 + lip + 8.0                     # latch shaft (ft_struct.lid_geometry)
    yh = iy / 2 - lip
    clamps = [(0.0, ys, 12.5)] if latches is None else latches
    clamps = clamps + list(extra)
    hinges = [(hx - 20.0, hx + 20.0, yh - 16.0, yh - 1.0) for hx in hinge_x]
    return dict(name=name, label=label, a=a, b=b, t=0.075 * IN, mat="ss304", ret=ret, gasket=GASKETS[gasket], gasket_off=4.0,
                clamps=clamps, hinges=hinges, rings=STACK_T3 if rings is None else rings)


def flat_lid(name, label, a, b, t, mat, n_long, n_short, gasket="sponge_12x6_2a2", inset=25.0, gasket_off=8.0, hinged=False):
    """A flat plate lid on a gasket with clamps spaced evenly round it: n_long along each long side (x), n_short along each
    short side (y), corners excluded; 'hinged': the +y side's clamps are two hinges instead."""
    go = gasket_off + GASKETS[gasket]["width"] / 2
    gx, gy = a / 2 - go, b / 2 - go
    clamps, hinges = [], []
    for k in range(n_long):
        x = -gx + (k + 0.5) * 2 * gx / n_long
        clamps.append((x, -gy, 10.0))
        if not hinged:
            clamps.append((x, gy, 10.0))
    for k in range(n_short):
        y = -gy + (k + 0.5) * 2 * gy / n_short
        clamps += [(-gx, y, 10.0), (gx, y, 10.0)]
    if hinged:
        for hx in (-gx * 0.6, gx * 0.6):
            hinges.append((hx - 20.0, hx + 20.0, gy - 7.5, gy + 7.5))
    return dict(name=name, label=label, a=a, b=b, t=t, mat=mat, ret=0.0, gasket=GASKETS[gasket], gasket_off=gasket_off,
                clamps=clamps, hinges=hinges)


def check_plate():
    """A clamped 400 x 300 x 1.905 mm 304 plate at 1 kPa against Timoshenko & Woinowsky-Krieger (Table 35), as ft_struct's 4a-check."""
    RUN.mkdir(parents=True, exist_ok=True)
    a, b, t, h = 400.0, 300.0, 0.075 * IN, 5.0
    xs, ys = axis_coords(a / 2, [], h), axis_coords(b / 2, [], h)
    nodes, nid = [], {}
    for x in xs:
        for y in ys:
            nid[(round(x, 4), round(y, 4))] = len(nodes) + 1
            nodes.append((x, y))
    L = ["*NODE"] + [f"{k + 1}, {x:.4f}, {y:.4f}, 0" for k, (x, y) in enumerate(nodes)]
    L.append("*ELEMENT, TYPE=S4, ELSET=EALL")
    e = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            e += 1
            q = [nid[(round(xs[i], 4), round(ys[j], 4))], nid[(round(xs[i + 1], 4), round(ys[j], 4))],
                 nid[(round(xs[i + 1], 4), round(ys[j + 1], 4))], nid[(round(xs[i], 4), round(ys[j + 1], 4))]]
            L.append(f"{e}, {q[0]}, {q[1]}, {q[2]}, {q[3]}")
    edge = [k + 1 for k, (x, y) in enumerate(nodes) if abs(abs(x) - a / 2) < 1e-6 or abs(abs(y) - b / 2) < 1e-6]
    ctr = min(range(len(nodes)), key=lambda k: nodes[k][0] ** 2 + nodes[k][1] ** 2) + 1
    txt = "\n".join(L) + "\n" + nset("EDGE", edge) + nset("CTR", [ctr])
    mat = MAT["ss304"]
    txt += f"*MATERIAL, NAME=M\n*ELASTIC\n{mat['E']}, {mat['nu']}\n*SHELL SECTION, ELSET=EALL, MATERIAL=M\n{t}\n"
    txt += "*STEP\n*STATIC\n*BOUNDARY\nEDGE, 1, 6, 0.0\n*DLOAD\nEALL, P, 0.001\n*NODE PRINT, NSET=CTR\nU\n*END STEP\n"
    (RUN / "check_plate.inp").write_text(txt)
    run("check_plate")
    U, _ = read_dat("check_plate")
    w = U[ctr][2]
    D = mat["E"] * t ** 3 / (12 * (1 - mat["nu"] ** 2))
    alpha = 0.00191 + (a / b - 1.3) / 0.1 * (0.00207 - 0.00191)
    w_th = alpha * 0.001 * b ** 4 / D
    return dict(case="clamped 400 x 300 x 1.905 mm 304 plate at 1 kPa, S4 at 5 mm", w_fe_mm=w, w_timoshenko_mm=w_th, ratio=w / w_th,
                note="ft_struct.py's solid model gave 130.2 um against 131.0 um (ratio 0.994)")


def cases():
    C = {}
    # --- the check against ft_struct.py case 4a on CAD v2 (struct.md: closed 0.157, +10 mbar 0.088 mm; opens near +22 mbar)
    C["v2_drawn"] = saginaw("v2_drawn", "check: Saginaw door as in struct.md 4a v2 (Ø50.8 stack): 5.5 mm return, one latch, two hinges", rings=STACK_V2)
    C["v2_2a4"] = saginaw("v2_2a4", "check: the same, gasket as the stiffer 2A4 sponge", gasket="poured_2a4", rings=STACK_V2)
    C["v2_ret20"] = saginaw("v2_ret20", "check: the same door with a 20 mm return", ret=20.0, rings=STACK_V2)
    C["saginaw_drawn"] = saginaw("saginaw_drawn", "Saginaw SCE-16EL1208SSLP door, FT-1T3's Ø120 window stack: 5.5 mm return, one latch, two hinges")
    C["saginaw_2a4"] = saginaw("saginaw_2a4", "the same, poured gasket as the stiffer 2A4 sponge", gasket="poured_2a4")
    C["saginaw_ret20"] = saginaw("saginaw_ret20", "the same door with a 20 mm return", ret=20.0)
    gx = 15.50 * IN / 2 - 8.0
    iy = 12.0 * IN - 2 * 0.075 * IN
    gyf = -(11.63 * IN / 2 - 8.0)
    C["v2_clamps"] = saginaw("v2_clamps", "check: v2 door + a clamp over the gasket 47 mm in from each front corner",
                             extra=[(-gx + 47.0, gyf, 12.5), (gx - 47.0, gyf, 12.5)], rings=STACK_V2)
    C["saginaw_clamps"] = saginaw("saginaw_clamps", "drawn door + a toggle clamp over the gasket 47 mm in from each front corner (FT-1's fix)",
                                  extra=[(-gx + 47.0, gyf, 12.5), (gx - 47.0, gyf, 12.5)])
    C["saginaw_2latch"] = saginaw("saginaw_2latch", "drawn door with its latch moved: two quarter-turn latches at the front corners (parts.csv E1 note)",
                                  latches=[(-gx + 47.0, -iy / 2 + 22.0 + 8.0, 12.5), (gx - 47.0, -iy / 2 + 22.0 + 8.0, 12.5)])
    return C


def more_cases():
    """Cases added once the vendor reads are in (box sizes, plates for the frame and sheet-metal boxes, the cube door)."""
    C = {}
    p = HERE / "lid_cases.json"
    if p.exists():
        for d in json.loads(p.read_text()):
            kind = d.pop("kind")
            if kind == "saginaw":
                C[d["name"]] = saginaw(**d)
            elif kind == "flat":
                C[d["name"]] = flat_lid(**d)
            elif kind == "raw":
                d["gasket"] = GASKETS[d["gasket"]]
                C[d["name"]] = d
    return C


def write_md(R):
    L = ["# Lids and doors under purge pressure (CalculiX)", "",
         "Written by [`../sim/lid_fea.py`](../sim/lid_fea.py). Linear shell models; the seal limit is the pressure at which the "
         "gasket line first loses contact (superposition of closing and pressure, exact up to that point). Status: simulated.", "",
         "| Case | Lid | Gasket | Closure points | Least compression closed / +10 / +20 / +50 mbar (mm) | Seal limit (mbar) | Opens first at (x, y mm) | Clamp loads closed (N) | Load inside the gasket at +50 mbar (N) |",
         "|---|---|---|---:|---|---:|---|---|---:|"]
    for k, r in R.items():
        if not isinstance(r, dict) or "least_compression_mm" not in r:
            continue
        lc = r["least_compression_mm"]
        lim = "open when latched" if r["line_open_when_latched_mm"] > 0 else (f"{r['seal_limit_mbar']:.0f}" if math.isfinite(r["seal_limit_mbar"]) else "> 1000")
        L.append(f"| `{k}`: {r['label']} | {r['lid']}, return {r['ret_mm']:g} mm | {r['gasket']} | {r['closure_points']} | "
                 f"{lc['closed']:.3f} / {lc['p10']:.3f} / {lc['p20']:.3f} / {lc['p50']:.3f} | {lim} | {r['opens_first_at_xy']} | "
                 f"{', '.join(f'{v:.0f}' for v in r['clamp_load_closed_N'])} | {r['load_p50_N']:.0f} |")
    if "check_plate" in R:
        c = R["check_plate"]
        L += ["", f"Mesh check: {c['case']}: {c['w_fe_mm'] * 1000:.1f} µm against Timoshenko's {c['w_timoshenko_mm'] * 1000:.1f} µm "
              f"(ratio {c['ratio']:.3f}); {c['note']}."]
    (OUT / "lid_fea.md").write_text("\n".join(L) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jp = OUT / "lid_fea.json"
    R = json.loads(jp.read_text()) if jp.exists() else {}
    C = {**cases(), **more_cases()}
    want = sys.argv[1:] or (["check_plate"] + list(C))
    for k in want:
        t0 = time.time()
        if k == "check_plate":
            R[k] = check_plate()
            print(f"check_plate: ratio {R[k]['ratio']:.3f}", flush=True)
        else:
            R[k] = solve(C[k])
            r = R[k]
            print(f"{k}: closed {r['least_compression_mm']['closed']:.3f} mm, +10 {r['least_compression_mm']['p10']:.3f}, "
                  f"limit {r['seal_limit_mbar']:.1f} mbar, open-when-latched {r['line_open_when_latched_mm']:.0f} mm "
                  f"({time.time() - t0:.0f} s)", flush=True)
        jp.write_text(json.dumps(R, indent=1))
    write_md(R)


if __name__ == "__main__":
    main()
