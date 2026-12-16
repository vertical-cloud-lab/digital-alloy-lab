"""CalculiX decks for the 3D wall check (issue 469): a 60 x 40 x 2 mm wall (80 layers of 0.5 mm) on a
150 x 150 x 10 mm plate, half model (symmetry plane y = 0 through the wall's mid-plane), C3D8 elements.

    python make_deck.py W01 --out /path/W01          # writes heat.inp and mech.inp (+ case_info.json)
    python make_deck.py --list
    python make_deck.py --post /path/W01/mech.dat    # plate bow from the bottom center line

Sequential analysis, the same idealization as ../../wall (the 2D fast model):
1. heat.inp, *HEAT TRANSFER: wall elements removed at the start and added a layer at a time
   (*MODEL CHANGE, TYPE=ELEMENT, ADD) in 10 mm segments, each heated for 1 s by the absorbed power as a
   uniform body flux (the fast model's segmented moving source, alternating direction), then a 5 s dwell;
   convection (15 W/m2 K) and radiation on exposed faces, the plate bottom to the heater at the preheat
   through 300 W/m2 K (all three as in ../../wall/thermal.py); latent heat as an apparent heat capacity.
2. mech.inp, *STATIC with nonlinear geometry off: reads the nodal temperatures at the end of each heat step
   (*TEMPERATURE, FILE=heat.frd, BSTEP); each segment is added strain-free one step after it was heated, at its
   end-of-heating temperature (the fast model's "born at snapshot" variant; ADD=STRAIN FREE needs CalculiX
   2.19 or later); J2 plasticity with linear hardening, all properties from ../../wall/props.py.
   Supports: free plate (three-point support) or clamped at |x| >= 65 mm then released (the fast model's cases).

Tested only on a one-layer deck (CalculiX 2.21, one core): it coupled correctly but was not run to the end, and
the 80-layer decks were not run. Check the first two layers with a short deck (--layers 2) before a full run
(README).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "wall"))
from props import MATS  # noqa: E402

CASES = os.path.join(HERE, "..", "cases.csv")
Q_ABS = {"NAB": 300.0, "CuNi70": 300.0, "Cu": 700.0}  # W, as ../../wall/run_wall.py (estimates)
V, WALL_L, WALL_T, LAYER_H, N_LAYERS = 10e-3, 60e-3, 2e-3, 0.5e-3, 80
PLATE = (150e-3, 150e-3, 10e-3)
H_CONV, H_CONTACT, CLAMP_X = 15.0, 300.0, 65e-3


def rows():
    return [r for r in csv.DictReader(open(CASES)) if r["job"] == "wall_ccx"]


def params(r):
    p = dict(mat=r["variant"].split()[0], preheat=25.0, clamp="free", dwell=5.0, mesh="base")
    for k in ("param1", "param2", "param3"):
        if r.get(k) and "=" in r[k]:
            a, b = r[k].split("=", 1)
            p[a.strip()] = b.strip() if a.strip() in ("clamp", "mesh") else float(b)
    return p


def graded(a, b, h0, g, hmax):
    out, x, h = [a], a, h0
    while x + h < b - 1e-9:
        x += h
        out.append(x)
        h = min(h * g, hmax)
    if b - out[-1] < 0.3 * h and len(out) > 1:
        out[-1] = b
    else:
        out.append(b)
    return np.array(out)


def grid(mesh):
    dxw, nyw, sub = (1e-3, 2, 1) if mesh == "base" else (0.5e-3, 2, 2)
    hw = WALL_L / 2
    xr = graded(hw, PLATE[0] / 2, dxw, 1.3, 6e-3)
    xs = np.concatenate([-xr[::-1], np.linspace(-hw, hw, int(round(WALL_L / dxw)) + 1)[1:-1], xr])
    ys = np.concatenate([np.linspace(0, WALL_T / 2, nyw + 1), graded(WALL_T / 2, PLATE[1] / 2, WALL_T / 2 / nyw, 1.3, 8e-3)[1:]])
    zp = -graded(0.0, PLATE[2], 0.5e-3, 1.35, 2.5e-3)[::-1] + PLATE[2]
    zw = PLATE[2] + np.linspace(0, N_LAYERS * LAYER_H, N_LAYERS * sub + 1)[1:]
    return xs, ys, np.concatenate([zp, zw]), len(zp) - 1, sub


def mat_cards(m, name):
    T = np.array([20, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, m.Tsol_C() - 1, m.Tsol_C() + 1,
                  m.Tl - 273.15 + 50])
    T = np.unique(np.round(T, 1))
    Tk = T + 273.15
    out = [f"*MATERIAL, NAME={name}", "*DENSITY", f"{m.rho:.6g}", "*CONDUCTIVITY"]
    out += [f"{float(m.k(t)):.6g}, {tc:.6g}" for t, tc in zip(Tk, T)]
    out += ["*SPECIFIC HEAT"]
    Tc = np.unique(np.concatenate([T, np.linspace(m.Ts - 273.15 - 20, m.Tl - 273.15 + 20, 9)]))
    out += [f"{float(m.c_app(t + 273.15)):.6g}, {t:.6g}" for t in Tc]
    out += ["*ELASTIC"]
    out += [f"{float(m.E(t)):.6g}, {m.nu:.4g}, {t:.6g}" for t in T]
    out += ["*EXPANSION, ZERO=20."]
    for t in T:
        a = m.alpha0 if t <= 20.5 else float(m.eps_th(t)) / (t - 20.0)
        out.append(f"{a:.6g}, {t:.6g}")
    out += ["*PLASTIC"]
    for t in T:
        sy, Ht = float(m.sy(t)), m.H_frac * float(m.E(t))
        out += [f"{sy:.6g}, 0., {t:.6g}", f"{sy + Ht * 0.5:.6g}, 0.5, {t:.6g}"]
    return out


def make(case_id, out, layers=N_LAYERS, nseg=6):
    r = {x["id"]: x for x in rows()}[case_id]
    p = params(r)
    m = MATS[p["mat"]]
    xs, ys, zs, nzp, sub = grid(p["mesh"])
    nx, ny, nz = len(xs), len(ys), len(zs)
    nid = lambda i, j, k: 1 + i + nx * (j + ny * k)  # noqa: E731
    hw = WALL_L / 2
    els, kind, layer = [], [], []
    for k in range(nz - 1):
        for j in range(ny - 1):
            for i in range(nx - 1):
                xc, yc = 0.5 * (xs[i] + xs[i + 1]), 0.5 * (ys[j] + ys[j + 1])
                if k < nzp:
                    kind.append("P")
                    layer.append(-1)
                elif abs(xc) < hw and yc < WALL_T / 2:
                    L = (k - nzp) // sub
                    if L >= layers:
                        continue
                    kind.append("W")
                    layer.append(L)
                else:
                    continue
                # C3D8 node order: bottom face (z-) counterclockwise seen from +z, then top face
                els.append([nid(i, j, k), nid(i + 1, j, k), nid(i + 1, j + 1, k), nid(i, j + 1, k),
                            nid(i, j, k + 1), nid(i + 1, j, k + 1), nid(i + 1, j + 1, k + 1), nid(i, j + 1, k + 1)])
    els = np.array(els)
    kind, layer = np.array(kind), np.array(layer)
    used = np.unique(els)
    os.makedirs(out, exist_ok=True)
    lines = ["*NODE, NSET=NALL"]
    for n in used:
        n0 = n - 1
        i, j, k = n0 % nx, (n0 // nx) % ny, n0 // (nx * ny)
        lines.append(f"{n}, {xs[i]:.7g}, {ys[j]:.7g}, {zs[k]:.7g}")
    lines.append("*ELEMENT, TYPE=C3D8, ELSET=EALL")
    lines += [f"{e + 1}, " + ", ".join(map(str, els[e])) for e in range(len(els))]

    def elset(name, ids):
        out_ = [f"*ELSET, ELSET={name}"]
        ids = list(ids)
        for a in range(0, len(ids), 12):
            out_.append(", ".join(str(x + 1) for x in ids[a:a + 12]))
        return out_

    def nset(name, ids):
        out_ = [f"*NSET, NSET={name}"]
        ids = list(ids)
        for a in range(0, len(ids), 12):
            out_.append(", ".join(str(x) for x in ids[a:a + 12]))
        return out_

    lines += elset("PLATE", np.nonzero(kind == "P")[0]) + elset("WALL", np.nonzero(kind == "W")[0])
    seg_edges = np.linspace(-hw, hw, nseg + 1)
    xc_el = np.array([0.5 * (xs[(e0 - 1) % nx] + xs[(e0 - 1) % nx + 1]) for e0 in els[:, 0]])
    for L in range(layers):
        lines += elset(f"L{L + 1:03d}", np.nonzero(layer == L)[0])
        for sg in range(nseg):
            sel = (layer == L) & (xc_el >= seg_edges[sg] - 1e-9) & (xc_el < seg_edges[sg + 1] - 1e-9)
            lines += elset(f"L{L + 1:03d}S{sg + 1:02d}", np.nonzero(sel)[0])
    coords = {n: (xs[(n - 1) % nx], ys[((n - 1) // nx) % ny], zs[(n - 1) // (nx * ny)]) for n in used}
    sym = [n for n in used if coords[n][1] < 1e-9]
    bot = [n for n in used if coords[n][2] < 1e-9]
    botline = sorted([n for n in bot if coords[n][1] < 1e-9], key=lambda n: coords[n][0])
    clamp = [n for n in used if abs(coords[n][0]) >= CLAMP_X - 1e-9 and (coords[n][2] < 1e-9 or abs(coords[n][2] - PLATE[2]) < 1e-9)]
    xmin, xmax = min(c[0] for c in coords.values()), max(c[0] for c in coords.values())
    c1 = [n for n in botline if abs(coords[n][0] - xmin) < 1e-9][0]
    c2 = [n for n in botline if abs(coords[n][0] - xmax) < 1e-9][0]
    lines += nset("NSYM", sym) + nset("BOTLINE", botline) + nset("CLAMP", clamp)
    lines += [f"*NSET, NSET=C1\n{c1}", f"*NSET, NSET=C2\n{c2}"]
    # surfaces (element faces): S1 = z-, S2 = z+, S3 = y-, S4 = x+, S5 = y+, S6 = x- for this node order
    face = {}
    for e in range(len(els)):
        i0 = (els[e][0] - 1) % nx
        j0 = ((els[e][0] - 1) // nx) % ny
        k0 = (els[e][0] - 1) // (nx * ny)
        face[(i0, j0, k0)] = e
    plate_ids = np.nonzero(kind == "P")[0]
    fsets = {"PBOT": [], "PTOP": [], "PX0": [], "PX1": [], "PY1": []}
    for e in plate_ids:
        i0, j0, k0 = (els[e][0] - 1) % nx, ((els[e][0] - 1) // nx) % ny, (els[e][0] - 1) // (nx * ny)
        if k0 == 0:
            fsets["PBOT"].append(e)
        if k0 == nzp - 1 and not (abs(0.5 * (xs[i0] + xs[i0 + 1])) < hw and 0.5 * (ys[j0] + ys[j0 + 1]) < WALL_T / 2):
            fsets["PTOP"].append(e)
        if i0 == 0:
            fsets["PX0"].append(e)
        if i0 == nx - 2:
            fsets["PX1"].append(e)
        if j0 == ny - 2:
            fsets["PY1"].append(e)
    jside = np.searchsorted(ys, WALL_T / 2) - 1
    for L in range(layers):
        ids = np.nonzero((kind == "W") & (layer == L))[0]
        fsets[f"WS{L + 1:03d}"] = [e for e in ids if ((els[e][0] - 1) // nx) % ny == jside]
        fsets[f"WT{L + 1:03d}"] = [e for e in ids if ((els[e][4] - 1) // (nx * ny)) == nzp + (L + 1) * sub]
    for k_, v_ in fsets.items():
        lines += elset(k_, v_)
    label = {"PBOT": 1, "PTOP": 2, "PX0": 6, "PX1": 4, "PY1": 5}
    open(f"{out}/mesh.inp", "w").write("\n".join(lines) + "\n")
    mats = mat_cards(m, p["mat"])
    T_pre = p["preheat"]
    sec = ["*SOLID SECTION, ELSET=EALL, MATERIAL=" + p["mat"]]
    phys = ["*PHYSICAL CONSTANTS, ABSOLUTE ZERO=-273.15, STEFAN BOLTZMANN=5.670374E-8"]
    t_pass = WALL_L / V
    wall_vol_half = WALL_L * WALL_T / 2 * LAYER_H
    bf = (Q_ABS[p["mat"]] / 2) / wall_vol_half
    heat = ["*INCLUDE, INPUT=mesh.inp"] + mats + sec + phys
    heat += ["*INITIAL CONDITIONS, TYPE=TEMPERATURE", f"NALL, {T_pre}"]
    mech = ["*INCLUDE, INPUT=mesh.inp"] + mats + sec + phys
    mech += ["*INITIAL CONDITIONS, TYPE=TEMPERATURE", f"NALL, {T_pre}"]
    if p["clamp"] == "clamped":
        mech += ["*BOUNDARY", "CLAMP, 1, 3"]
    mech += ["*BOUNDARY", "NSYM, 2, 2", "C1, 1, 3", "C2, 3, 3"]
    eps = m.eps_rad
    step, pending = 0, None
    for L in range(layers):
        free = [("PTOP", 2), ("PX0", 6), ("PX1", 4), ("PY1", 5), (f"WT{L + 1:03d}", 2)]
        free += [(f"WS{k_ + 1:03d}", 5) for k_ in range(L + 1)]
        film = ["*FILM, OP=NEW"] + [f"{n_}, F{f_}, 20., {H_CONV}" for n_, f_ in free]
        film += [f"PBOT, F1, {T_pre}, {H_CONTACT}"]
        rad = ["*RADIATE, OP=NEW"] + [f"{n_}, R{f_}, 20., {eps}" for n_, f_ in free]
        order = range(nseg) if L % 2 == 0 else range(nseg - 1, -1, -1)  # bidirectional travel, as the fast model
        parts = [(f"L{L + 1:03d}S{sg + 1:02d}", t_pass / nseg) for sg in order] + [(None, p["dwell"])]
        for seg, dur in parts:
            step += 1
            heat += [f"** layer {L + 1} " + (f"segment {seg}" if seg else "dwell"), "*STEP, INC=10000", "*HEAT TRANSFER",
                     f"{min(0.5, dur / 2):.4g}, {dur:.4g}, 1e-4, {min(2.0, dur):.4g}"]
            if step == 1:
                heat += ["*MODEL CHANGE, TYPE=ELEMENT, REMOVE", "WALL"]
            if seg:
                heat += ["*MODEL CHANGE, TYPE=ELEMENT, ADD", seg, "*DFLUX, OP=NEW", f"{seg}, BF, {bf * nseg:.6g}"]
            else:
                heat += ["*DFLUX, OP=NEW"]
            heat += film + rad + ["*NODE FILE, FREQUENCY=100000", "NT", "*END STEP"]
            mech += [f"** layer {L + 1} " + (f"segment {seg}" if seg else "dwell"), "*STEP, INC=1000", "*STATIC",
                     f"{dur / 2:.4g}, {dur:.4g}, 1e-5, {dur:.4g}"]
            if step == 1:
                mech += ["*MODEL CHANGE, TYPE=ELEMENT, REMOVE", "WALL"]
            if pending:  # the segment heated in the previous step is born now, at its end-of-heating temperature
                mech += ["*MODEL CHANGE, TYPE=ELEMENT, ADD=STRAIN FREE", pending]
            pending = seg
            mech += [f"*TEMPERATURE, FILE=heat.frd, BSTEP={step}", "*NODE PRINT, NSET=BOTLINE", "U", "*END STEP"]
    # cool-down to the preheat (600 s, as the fast model), then to room temperature and release
    step += 1
    heat += ["** cool-down", "*STEP, INC=10000", "*HEAT TRANSFER", "1., 600., 1e-4, 60."] + film + rad + \
        ["*DFLUX, OP=NEW", "*NODE FILE, FREQUENCY=100000", "NT", "*END STEP"]
    mech += ["** cool-down", "*STEP, INC=1000", "*STATIC", "60., 600., 1e-5, 600.", f"*TEMPERATURE, FILE=heat.frd, BSTEP={step}",
             "*NODE PRINT, NSET=BOTLINE", "U", "*END STEP"]
    mech += ["** to room temperature", "*STEP, INC=1000", "*STATIC", "0.25, 1., 1e-5, 1.", "*TEMPERATURE", "NALL, 20.",
             "*NODE PRINT, NSET=BOTLINE", "U", "*EL FILE", "S, PE", "*NODE FILE", "U", "*END STEP"]
    if p["clamp"] == "clamped":
        mech += ["** release the clamps", "*STEP, INC=1000", "*STATIC", "0.25, 1., 1e-5, 1.", "*BOUNDARY, OP=NEW",
                 "NSYM, 2, 2", "C1, 1, 3", "C2, 3, 3", "*TEMPERATURE", "NALL, 20.", "*NODE PRINT, NSET=BOTLINE", "U",
                 "*EL FILE", "S, PE", "*NODE FILE", "U", "*END STEP"]
    open(f"{out}/heat.inp", "w").write("\n".join(heat) + "\n")
    open(f"{out}/mech.inp", "w").write("\n".join(mech) + "\n")
    info = dict(id=case_id, **p, q_abs_W=Q_ABS[p["mat"]], body_flux_W_m3=bf, n_elements=len(els), n_nodes=len(used),
                wall_elements=int((kind == "W").sum()), layers=layers, heat_steps=step, segments_per_layer=nseg, mesh_dx_wall_m=float(np.diff(xs).min()))
    json.dump(info, open(f"{out}/case_info.json", "w"), indent=1)
    return info


def post(dat):
    """Bow of the plate bottom center line (y = 0) at the last NODE PRINT block: max - min of u_z about the chord."""
    blocks, cur = [], None
    for line in open(dat):
        if "displacements" in line and "BOTLINE" in line:
            cur = []
            blocks.append(cur)
        elif cur is not None:
            v = line.split()
            if len(v) == 4:
                try:
                    cur.append((int(v[0]), float(v[3])))
                except ValueError:
                    cur = None
            elif v:
                cur = None
    last = dict(blocks[-1])
    return last


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--layers", type=int, default=N_LAYERS)
    ap.add_argument("--segments", type=int, default=6, help="heated segments per layer (6 = 10 mm, as the fast model)")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--post")
    ap.add_argument("--mesh-inp", help="mesh.inp next to the .dat, for node x positions (default: same folder)")
    a = ap.parse_args()
    if a.list:
        print("\n".join(r["id"] for r in rows()))
    elif a.post:
        uz = post(a.post)
        mesh = a.mesh_inp or os.path.join(os.path.dirname(a.post), "mesh.inp")
        x = {}
        for line in open(mesh):
            if line.startswith("*ELEMENT"):
                break
            v = line.split(",")
            if len(v) == 4 and not line.startswith("*"):
                x[int(v[0])] = float(v[1])
        pts = sorted((x[n], u) for n, u in uz.items())
        (x0, u0), (x1, u1) = pts[0], pts[-1]
        d = [u - (u0 + (u1 - u0) * (xx - x0) / (x1 - x0)) for xx, u in pts]
        print(json.dumps(dict(bow_mm=(max(d) - min(d)) * 1e3, center_defl_mm=d[len(d) // 2] * 1e3, n=len(pts))))
    else:
        print(make(a.case_id, a.out or a.case_id, a.layers, a.segments))
