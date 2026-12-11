"""Gas flow for the configuration comparison: is spatter carried off? (PR 294, 2026-12-11)

Inertial droplets are followed through a solved cross-flow (gas_cases.py / gas_run_case.sh; for FT-1T3 the fix case),
one way: the gas moves the droplets, the droplets do not move the gas, and they neither collide nor cool.

  - Gas: the steady k-omega SST mean velocity, resampled on two uniform grids: 0.5 x 0.5 x 0.25 mm from the bed to
    15 mm above it round the nozzle, the bed and the collector, and 2 mm over the whole enclosure. Argon at the gas
    temperature of the CFD (25 C): 1.65 kg/m3, 22.6 uPa s. No turbulent dispersion.
  - Droplets: AlSi10Mg (2,400 kg/m3, liquid) and 316L (7,000 kg/m3); 10, 30, 60, 100 and 150 um; launched from
    random points of the build area (Ø30 on the Ø40 plate; the three 104 x 13 mm blanks on the T3 plate), 0.05 mm
    above the bed, at 1, 3 and 10 m/s, 30, 60 and 90 deg above the bed. At 30 and 60 deg each point launches along 8
    azimuths, evenly spaced from a random first one; at 90 deg 8 times as many points are used, so every
    (alloy, size, speed, elevation) has the same number of droplets and the shares below weight them equally.
    numpy's default_rng(SEED), SEED = 20261211.
  - Forces: drag with the Schiller-Naumann correction (Cd = 24/Re (1 + 0.15 Re^0.687), 0.44 above Re 1000), gravity
    and buoyancy. Each step is exact for a constant gas velocity and drag time (exponential), taken at the midpoint;
    the step is a path length (0.2 mm near the bed, 1 mm elsewhere), never more than 2 ms.
  - A droplet ends where it first meets a solid (it sticks: no bounce), or in the collector's opening, or is still in
    the gas after 3 s. Ends: 'build' (back on the build area), 'bed' (on the plate outside it), 'collector',
    'downstream' (any other surface beyond the plate's downstream edge), 'slide' (the cover slide under the window),
    'elsewhere' (upstream, beside the plate, the walls, the roof), 'airborne'.
  - Each launch set is also run in still argon (same geometry, gas at rest), to show what the sheet itself does.

    PYTHONPATH=/tmp/cfg-gas/pylib /tmp/venv/bin/python gas_spatter.py fields /tmp/cfg-gas/box-medium
    /tmp/venv/bin/python gas_spatter.py run box-medium --config FT-1-d40 [--also FT-0]
    /tmp/venv/bin/python gas_spatter.py check box-medium          # particle count and step size
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import pathlib
import sys
import time

import numpy as np

SCR = pathlib.Path("/tmp/cfg-gas")
os.environ.setdefault("FT_CFD_SCR", str(SCR / "post"))
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cfd"))
import gas_results as R  # noqa: E402

RHO_G, MU_G, GRAV = 1.65, 2.26e-5, 9.81
MATERIALS = {"AlSi10Mg": 2400.0, "316L": 7000.0}
DIAMETERS_UM = (10, 30, 60, 100, 150)
SPEEDS = (1.0, 3.0, 10.0)
ELEVATIONS = (30.0, 60.0, 90.0)
N_AZ = 8
SEED = 20261211
T_END = 3.0
DT_MAX = 2e-3
FATES = ("build", "bed", "collector", "downstream", "slide", "elsewhere", "airborne")
CLEAR_PCT = 5.0          # 'cleared': fewer than this share of a size's launches end on the build area
SRC = "analysis/configurations/gas_spatter.py"


# ------------------------------------------------------------------------------------------------ geometry and fields
def bed_geometry(g: dict) -> dict:
    """What the tracker needs from geom.json, in mm."""
    zb = g["zb"]
    col = g["collector"]
    sx, sy = g.get("slide_c", (0.0, 0.0))
    out = dict(zb=zb, z_slide=g["z_slide"], slide_c=(sx, sy), slide_r=g.get("slide_r", 22.0), enclosure=g["enclosure"])
    if g.get("bed") == "t3":
        cx, cy = g["plate_c"]
        pw, pd = g["plate_rect"]
        bx, by = g["block_c"]
        bw, bd, _ = g["block"]
        op = (g.get("gas") or {}).get("col", {}).get("opening", {})
        cxr = tuple(op["x"]) if "x" in op else (-col["w"] / 2, col["w"] / 2)
        out.update(kind="t3", blanks=[tuple(b) for b in g["blanks"]], plate=(cx - pw / 2, cx + pw / 2, cy - pd / 2, cy + pd / 2),
                   y_edge=cy + pd / 2, block=(bx - bw / 2, bx + bw / 2, by - bd / 2, by + bd / 2),
                   col=dict(x=cxr, z=(zb + col["z0"], zb + col["z1"]), y_face=col["y_face"]),
                   near_xy=(-80.0, 80.0, min(-62.0, g["slot"]["y_inlet"] - 20.0), col["y_face"] + 30.0))
    else:
        bw, bd, _ = g["block"]
        out.update(kind="d40", build_r=15.0, plate_r=g["plate_d"] / 2, y_edge=g["plate_d"] / 2,
                   block=(-bw / 2, bw / 2, -bd / 2, bd / 2),
                   col=dict(x=(-col["w"] / 2, col["w"] / 2), z=(zb + col["z0"], zb + col["z1"]), y_face=col["y_face"]),
                   near_xy=(-45.0, 45.0, -45.0, 50.0))
    return out


def sample_fields(case_dir: str, force=False) -> pathlib.Path:
    """Resample the case's last (or averaged) velocity on the two grids; cached in /tmp/cfg-gas/fields/<case>.npz."""
    import pyvista as pv

    import post as PP

    case = pathlib.Path(case_dir)
    f = SCR / "fields" / f"{case.name}.npz"
    if f.exists() and not force:
        return f
    f.parent.mkdir(parents=True, exist_ok=True)
    cs = PP.Case(case)
    geo = bed_geometry(cs.g)
    zb = geo["zb"]

    def grid(lo, hi, h):
        ax = [lo[i] + h[i] * np.arange(int(round((hi[i] - lo[i]) / h[i])) + 1) for i in range(3)]
        rg = pv.RectilinearGrid(ax[0] / 1000.0, ax[1] / 1000.0, ax[2] / 1000.0)
        s = rg.sample(cs.mesh)
        shp = (len(ax[2]), len(ax[1]), len(ax[0]))
        u = np.asarray(s.point_data[cs.uf]).reshape(shp + (3,))
        v = np.asarray(s.point_data["vtkValidPointMask"]).reshape(shp).astype(bool)
        u = np.moveaxis(u, (0, 1, 2), (2, 1, 0)).astype(np.float32)
        v = np.moveaxis(v, (0, 1, 2), (2, 1, 0))
        u[~v] = 0.0
        return np.array(lo, float), np.array(h, float), u, v

    x0, x1, y0, y1 = geo["near_xy"]
    nlo, nh, nu, nv = grid((x0, y0, zb - 0.25), (x1, y1, zb + 15.0), (0.5, 0.5, 0.25))
    e = geo["enclosure"]
    blo, bh, bu, bv = grid((e[0], e[2], e[4]), (e[1], e[3], e[5]), (2.0, 2.0, 2.0))
    np.savez_compressed(f, near_lo=nlo, near_h=nh, near_U=nu, near_valid=nv, box_lo=blo, box_h=bh, box_U=bu, box_valid=bv,
                        geo=json.dumps(geo), meta=json.dumps(dict(case=str(case), time=float(cs.time), field=cs.uf,
                                                                  cells=int(cs.mesh.n_cells), lpm=cs.meta["nozzle_lpm"],
                                                                  res=cs.meta["res"])))
    return f


class Fields:
    def __init__(self, npz: pathlib.Path):
        d = np.load(npz)
        self.geo = json.loads(str(d["geo"]))
        self.meta = json.loads(str(d["meta"]))
        self.g = []
        for k in ("near", "box"):                      # metres
            U = d[f"{k}_U"]
            self.g.append(dict(lo=d[f"{k}_lo"] * 1e-3, h=d[f"{k}_h"] * 1e-3, n=np.array(U.shape[:3]), U=U, valid=d[f"{k}_valid"]))
        for gd in self.g:
            gd["hi"] = gd["lo"] + gd["h"] * (gd["n"] - 1)

    @staticmethod
    def _inside(gd, p):
        return np.all((p >= gd["lo"]) & (p <= gd["hi"]), axis=1)

    @staticmethod
    def _trilin(gd, p):
        q = (p - gd["lo"]) / gd["h"]
        i = np.clip(np.floor(q).astype(np.int64), 0, gd["n"] - 2)
        f = np.clip(q - i, 0.0, 1.0)
        U = gd["U"]
        i0, j0, k0 = i[:, 0], i[:, 1], i[:, 2]
        fx, fy, fz = f[:, 0:1], f[:, 1:2], f[:, 2:3]
        c00 = U[i0, j0, k0] * (1 - fx) + U[i0 + 1, j0, k0] * fx
        c10 = U[i0, j0 + 1, k0] * (1 - fx) + U[i0 + 1, j0 + 1, k0] * fx
        c01 = U[i0, j0, k0 + 1] * (1 - fx) + U[i0 + 1, j0, k0 + 1] * fx
        c11 = U[i0, j0 + 1, k0 + 1] * (1 - fx) + U[i0 + 1, j0 + 1, k0 + 1] * fx
        return ((c00 * (1 - fy) + c10 * fy) * (1 - fz) + (c01 * (1 - fy) + c11 * fy) * fz).astype(float)

    def gas(self, p):
        near, box = self.g
        inn = self._inside(near, p)
        u = np.zeros_like(p)
        if inn.any():
            u[inn] = self._trilin(near, p[inn])
        if (~inn).any():
            u[~inn] = self._trilin(box, p[~inn])
        return u, inn

    def valid(self, p):
        """True where the nearest grid point is gas (the fine grid near the bed, the 2 mm grid elsewhere)."""
        near, box = self.g
        out = np.zeros(len(p), bool)
        inn = self._inside(near, p)
        for gd, m in ((near, inn), (box, ~inn & self._inside(box, p))):
            if m.any():
                i = np.clip(np.rint((p[m] - gd["lo"]) / gd["h"]).astype(np.int64), 0, gd["n"] - 1)
                out[m] = gd["valid"][i[:, 0], i[:, 1], i[:, 2]]
        return out


# ------------------------------------------------------------------------------------------------ launches
def build_points(geo, n, rng):
    """n random points of the build area, mm."""
    if geo["kind"] == "t3":
        b = np.array(geo["blanks"])
        k = rng.integers(0, len(b), n)
        return np.stack([rng.uniform(b[k, 0], b[k, 1]), rng.uniform(b[k, 2], b[k, 3])], axis=1)
    r = geo["build_r"] * np.sqrt(rng.uniform(0, 1, n))
    t = rng.uniform(0, 2 * np.pi, n)
    return np.stack([r * np.cos(t), r * np.sin(t)], axis=1)


def launches(geo, n_pts=25, seed=SEED):
    """All launches: positions (m), velocities (m/s) and the labels (alloy index, size index, speed index, elevation
    index). The same points and azimuths serve every alloy, size and speed (common random numbers)."""
    rng = np.random.default_rng(seed)
    pts = build_points(geo, n_pts, rng)                     # 30 and 60 deg
    phase = rng.uniform(0, 2 * np.pi / N_AZ, n_pts)
    pts90 = build_points(geo, n_pts * N_AZ, rng)            # 90 deg
    az = (phase[:, None] + 2 * np.pi * np.arange(N_AZ)[None, :] / N_AZ).ravel()
    pxy = np.repeat(pts, N_AZ, axis=0)
    P, Vd, EL = [], [], []
    for ie, el in enumerate(ELEVATIONS):
        e = np.radians(el)
        if el < 90:
            P.append(pxy)
            Vd.append(np.stack([np.cos(e) * np.cos(az), np.cos(e) * np.sin(az), np.full(len(az), np.sin(e))], axis=1))
        else:
            P.append(pts90)
            Vd.append(np.tile([0.0, 0.0, 1.0], (len(pts90), 1)))
        EL.append(np.full(len(P[-1]), ie))
    P, Vd, EL = np.concatenate(P), np.concatenate(Vd), np.concatenate(EL)
    m = len(P)
    pos, vel, lab = [], [], []
    for im in range(len(MATERIALS)):
        for idd in range(len(DIAMETERS_UM)):
            for isp, sp in enumerate(SPEEDS):
                pos.append(P)
                vel.append(Vd * sp)
                lab.append(np.stack([np.full(m, im), np.full(m, idd), np.full(m, isp), EL], axis=1))
    pos = np.concatenate(pos)
    p0 = np.column_stack([pos, np.full(len(pos), geo["zb"] + 0.05)]) * 1e-3
    return p0, np.concatenate(vel), np.concatenate(lab).astype(int)


# ------------------------------------------------------------------------------------------------ the tracker
def track(F: Fields, p0, v0, d, rho_p, ds_near=0.2e-3, ds_far=None, still=False, t_end=T_END):
    """Follow droplets (arrays of position m, velocity m/s, diameter m, density kg/m3). Returns the fate index
    (FATES), the end point (m), the flight time (s) and the highest point reached above the bed (m)."""
    geo = F.geo
    ds_far = 5.0 * ds_near if ds_far is None else ds_far
    zb = geo["zb"] * 1e-3
    col = geo["col"]
    cx0, cx1 = col["x"][0] * 1e-3, col["x"][1] * 1e-3
    cz0, cz1 = col["z"][0] * 1e-3, col["z"][1] * 1e-3
    y_cap = (col["y_face"] + 1.0) * 1e-3
    y_edge = geo["y_edge"] * 1e-3
    bx0, bx1, by0, by1 = (v * 1e-3 for v in geo["block"])
    zs = geo["z_slide"] * 1e-3
    sx, sy = (v * 1e-3 for v in geo["slide_c"])
    sr = geo["slide_r"] * 1e-3
    n = len(p0)
    p, v = p0.astype(float).copy(), v0.astype(float).copy()
    t = np.zeros(n)
    top = np.zeros(n)
    fate = np.full(n, -1, np.int8)
    tau0 = rho_p * d * d / (18.0 * MU_G)
    geff = GRAV * (1.0 - RHO_G / rho_p)
    gv = np.array([0.0, 0.0, -1.0])

    def tau(rel, idx):
        re = RHO_G * np.linalg.norm(rel, axis=1) * d[idx] / MU_G
        f = np.where(re < 1000.0, 1.0 + 0.15 * re ** 0.687, 0.44 * re / 24.0)
        return tau0[idx] / f

    def on_plate(x, y):
        """(in the build area, on the plate), coordinates in m."""
        xm, ym = x * 1e3, y * 1e3
        if geo["kind"] == "t3":
            b = np.zeros(len(xm), bool)
            for (a0, a1, c0, c1) in geo["blanks"]:
                b |= (xm >= a0) & (xm <= a1) & (ym >= c0) & (ym <= c1)
            q0, q1, r0, r1 = geo["plate"]
            return b, (xm >= q0) & (xm <= q1) & (ym >= r0) & (ym <= r1)
        r = np.hypot(xm, ym)
        return r <= geo["build_r"], r <= geo["plate_r"]

    act = np.arange(n)
    steps = 0
    while len(act) and steps < 400000:
        steps += 1
        pa, va = p[act], v[act]
        if still:
            u1, inn = np.zeros_like(pa), F._inside(F.g[0], pa)
        else:
            u1, inn = F.gas(pa)
        t1 = tau(u1 - va, act)
        sp = np.maximum(np.linalg.norm(va, axis=1), np.linalg.norm(u1, axis=1))
        dt = np.minimum(np.where(inn, ds_near, ds_far) / np.maximum(sp, 1e-4), DT_MAX)
        dt = np.minimum(dt, t_end - t[act] + 1e-9)
        # half step with the start's gas velocity and drag time, then the full step with the midpoint's
        vt = u1 + (t1 * geff[act])[:, None] * gv
        e = np.exp(-0.5 * dt / t1)[:, None]
        ph = pa + vt * (0.5 * dt)[:, None] + (va - vt) * (t1[:, None] * (1 - e))
        vh = vt + (va - vt) * e
        u2 = np.zeros_like(pa) if still else F.gas(ph)[0]
        t2 = tau(u2 - vh, act)
        vt = u2 + (t2 * geff[act])[:, None] * gv
        e = np.exp(-dt / t2)[:, None]
        pn = pa + vt * dt[:, None] + (va - vt) * (t2[:, None] * (1 - e))
        vn = vt + (va - vt) * e
        tn = t[act] + dt
        new = np.full(len(act), -1, np.int8)
        # 1. down through the bed plane inside the block top
        down = (pn[:, 2] <= zb) & (pa[:, 2] > zb)
        s = np.where(down, (pa[:, 2] - zb) / np.maximum(pa[:, 2] - pn[:, 2], 1e-12), 0.0)
        xl, yl = pa[:, 0] + s * (pn[:, 0] - pa[:, 0]), pa[:, 1] + s * (pn[:, 1] - pa[:, 1])
        floor = down & (xl >= bx0) & (xl <= bx1) & (yl >= by0) & (yl <= by1)
        if floor.any():
            b, pl = on_plate(xl, yl)
            new[floor] = np.where(b, 0, np.where(pl, 1, np.where(yl > y_edge, 3, 5)))[floor]
            pn[floor, 0], pn[floor, 1], pn[floor, 2] = xl[floor], yl[floor], zb
        # 2. into the collector's opening
        cap = (new < 0) & (pn[:, 1] > y_cap) & (pn[:, 0] > cx0) & (pn[:, 0] < cx1) & (pn[:, 2] > cz0) & (pn[:, 2] < cz1) & \
              (pn[:, 1] < y_cap + 0.012)
        new[cap] = 2
        # 3. any other solid (or out of the enclosure)
        hit = (new < 0) & ~F.valid(pn)
        if hit.any():
            sl = (pn[:, 2] > zs - 2.5e-3) & (np.hypot(pn[:, 0] - sx, pn[:, 1] - sy) < sr + 1e-3)
            new[hit] = np.where(sl, 4, np.where(pn[:, 1] > y_edge, 3, 5))[hit]
        # 4. out of time
        late = (new < 0) & (tn >= t_end)
        new[late] = 6
        p[act], v[act], t[act] = pn, vn, tn
        top[act] = np.maximum(top[act], pn[:, 2] - zb)
        fate[act] = new
        act = act[new < 0]
    fate[fate < 0] = 6
    return fate, p, t, top


def run_set(F: Fields, n_pts=25, ds_near=0.2e-3, still=False, seed=SEED):
    p0, v0, lab = launches(F.geo, n_pts, seed)
    d = np.array(DIAMETERS_UM, float)[lab[:, 1]] * 1e-6
    rho = np.array(list(MATERIALS.values()))[lab[:, 0]]
    fate, pe, t, top = track(F, p0, v0, d, rho, ds_near=ds_near, still=still)
    return dict(lab=lab, fate=fate, end=pe, t=t, top=top, p0=p0)


def shares(res, by=("alloy", "d")):
    """Shares of the fates (percent) per group; groups from the labels' columns."""
    cols = {"alloy": 0, "d": 1, "speed": 2, "elev": 3}
    lab, fate = res["lab"], res["fate"]
    key = lab[:, [cols[b] for b in by]]
    out = []
    for k in np.unique(key, axis=0):
        m = np.all(key == k, axis=1)
        row = {b: int(v) for b, v in zip(by, k)}
        row["n"] = int(m.sum())
        for i, fn in enumerate(FATES):
            row[fn] = float(100.0 * (fate[m] == i).mean())
        row["top_mm_median"] = float(1e3 * np.median(res["top"][m]))
        out.append(row)
    return out


def label(row):
    out = {}
    if "alloy" in row:
        out["alloy"] = list(MATERIALS)[row["alloy"]]
    if "d" in row:
        out["d_um"] = DIAMETERS_UM[row["d"]]
    if "speed" in row:
        out["speed_m_s"] = SPEEDS[row["speed"]]
    if "elev" in row:
        out["elevation_deg"] = ELEVATIONS[row["elev"]]
    return out


def cleared(rows_alloy):
    """Largest size such that it and every smaller size leave under CLEAR_PCT on the build area (0 if none)."""
    best = 0
    for r in sorted(rows_alloy, key=lambda r: r["d"]):
        if r["build"] < CLEAR_PCT:
            best = DIAMETERS_UM[r["d"]]
        else:
            break
    return best


# ------------------------------------------------------------------------------------------------ commands
def cmd_run(a):
    F = Fields(SCR / "fields" / f"{a.field}.npz")
    t0 = time.time()
    on = run_set(F, a.n_pts, a.ds * 1e-3)
    off = run_set(F, a.n_pts, a.ds * 1e-3, still=True)
    el = time.time() - t0
    summary = dict(field=a.field, meta=F.meta, n=int(len(on["fate"])), n_pts=a.n_pts, ds_near_mm=a.ds, seed=SEED, seconds=el)
    by_d, by_d_off = shares(on), shares(off)
    full, full_off = shares(on, ("alloy", "d", "speed", "elev")), shares(off, ("alloy", "d", "speed", "elev"))
    summary["by_size"] = [dict(label(r), **{k: r[k] for k in FATES + ("n", "top_mm_median")},
                               still={k: o[k] for k in FATES}) for r, o in zip(by_d, by_d_off)]
    summary["cleared_um"] = {al: cleared([r for r in by_d if r["alloy"] == i]) for i, al in enumerate(MATERIALS)}
    summary["cleared_um_still"] = {al: cleared([r for r in by_d_off if r["alloy"] == i]) for i, al in enumerate(MATERIALS)}
    (SCR / "spatter").mkdir(exist_ok=True)
    (SCR / "spatter" / f"{a.field}.json").write_text(json.dumps(summary, indent=1))
    np.savez_compressed(SCR / "spatter" / f"{a.field}.npz", lab=on["lab"], fate=on["fate"], end=on["end"], p0=on["p0"],
                        t=on["t"], top=on["top"], fate_still=off["fate"], end_still=off["end"])
    cfgs = [a.config] + list(a.also or [])
    mesh = F.meta["res"]
    for cfg in cfgs:
        tag = f"spatter-{cfg}-{a.field}"
        extra = "" if cfg == a.config else f" ({a.config}'s field: the same box, nozzle, collector and plate)"
        kw = dict(mesh=mesh, cells=F.meta["cells"], flow_L_min=F.meta["lpm"], headline=bool(a.headline))
        recs = []
        for r in summary["by_size"]:
            var = f"{r['alloy']} {r['d_um']} um"
            n = r["n"]
            base = (f"{n} droplets: 1, 3, 10 m/s x 30, 60, 90 deg, equal weights, from random points of the build area; "
                    f"field {a.field}{extra}")
            recs += [
                R.rec(cfg, "spatter_back_on_build_area", r["build"], "%", "simulated", SRC, base + f"; in still argon {r['still']['build']:.1f} %", variant=var, **kw),
                R.rec(cfg, "spatter_on_powder_bed", r["build"] + r["bed"], "%", "simulated", SRC, "build area or the rest of the plate; " + base, variant=var, **kw),
                R.rec(cfg, "spatter_carried_off", r["collector"] + r["downstream"], "%", "simulated", SRC,
                      f"into the collector ({r['collector']:.1f} %) or onto a surface past the plate's downstream edge ({r['downstream']:.1f} %); " + base +
                      f"; in still argon {r['still']['collector'] + r['still']['downstream']:.1f} %", variant=var, **kw),
                R.rec(cfg, "spatter_into_collector", r["collector"], "%", "simulated", SRC, base, variant=var, **kw),
                R.rec(cfg, "spatter_on_cover_slide", r["slide"], "%", "simulated", SRC, "droplets that reach the cover slide under the window; " + base, variant=var, **kw),
                R.rec(cfg, "spatter_elsewhere", r["elsewhere"], "%", "simulated", SRC, "upstream, beside the plate, walls or roof; " + base, variant=var, **kw),
                R.rec(cfg, "spatter_airborne_3s", r["airborne"], "%", "simulated", SRC, "still in the gas after 3 s; " + base, variant=var, **kw),
                R.rec(cfg, "spatter_back_on_build_area_still_argon", r["still"]["build"], "%", "simulated", SRC, "the same launches with the gas at rest; " + base, variant=var, **kw),
            ]
        for al, dmax in summary["cleared_um"].items():
            recs.append(R.rec(cfg, "spatter_largest_diameter_cleared", dmax, "um", "simulated", SRC,
                              f"largest of 10, 30, 60, 100, 150 um such that it and every smaller size leave under {CLEAR_PCT:g} % of "
                              f"their launches on the build area (in still argon: {summary['cleared_um_still'][al]} um); field {a.field}{extra}",
                              variant=al, **kw))
        R.put(tag, records=recs, meta={"seed": SEED, "spatter": {
            "launches": "1, 3, 10 m/s x 30, 60, 90 deg x 8 azimuths (90 deg: 8 x the points), random points of the build area",
            "n_points": a.n_pts, "step_near_mm": a.ds, "step_far_mm": 5 * a.ds, "t_end_s": T_END, "drag": "Schiller-Naumann",
            "gas": "argon, 25 C: 1.65 kg/m3, 22.6 uPa s", "alloys_kg_m3": MATERIALS, "cleared_below_pct": CLEAR_PCT}})
        with open(R.OUT / f"spatter_{cfg}_{a.field.split('-', 1)[1]}.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["config", "field", "alloy", "d_um", "speed_m_s", "elevation_deg", "n"] + [f"{k}_pct" for k in FATES] +
                       [f"still_{k}_pct" for k in ("build", "bed", "collector", "downstream")] + ["top_mm_median"])
            for r, o in zip(full, full_off):
                lb = label(r)
                w.writerow([cfg, a.field, lb["alloy"], lb["d_um"], lb["speed_m_s"], lb["elevation_deg"], r["n"]] +
                           [f"{r[k]:.2f}" for k in FATES] + [f"{o[k]:.2f}" for k in ("build", "bed", "collector", "downstream")] +
                           [f"{r['top_mm_median']:.2f}"])
    print(f"{a.field}: {summary['n']} droplets x 2 (sheet, still) in {el:.0f} s; cleared {summary['cleared_um']} (still: {summary['cleared_um_still']})")
    for r in summary["by_size"]:
        print(f"  {r['alloy']:9s} {r['d_um']:4d} um  " + "  ".join(f"{k} {r[k]:5.1f}" for k in FATES) +
              f"   | still: build {r['still']['build']:5.1f} bed {r['still']['bed']:5.1f}  top {r['top_mm_median']:.1f} mm")


def cmd_check(a):
    """The tracker's own convergence: the number of launch points and the step size."""
    F = Fields(SCR / "fields" / f"{a.field}.npz")
    out = []

    def tot(res):
        s = shares(res)
        return {(r["alloy"], r["d"]): (r["build"], r["build"] + r["bed"], r["collector"] + r["downstream"]) for r in s}

    runs = {}
    for n_pts, ds in ((12, 0.2), (25, 0.2), (50, 0.2), (25, 0.4), (25, 0.1)):
        t0 = time.time()
        runs[(n_pts, ds)] = tot(run_set(F, n_pts, ds * 1e-3))
        print(f"n_pts {n_pts} ds {ds}: {time.time() - t0:.0f} s", flush=True)
    names = ("spatter_back_on_build_area", "spatter_on_powder_bed", "spatter_carried_off")
    for i, nm in enumerate(names):
        for what, keys, labs in (("launch points per (alloy, size, speed, elevation): 96 / 200 / 400 droplets", ((12, 0.2), (25, 0.2), (50, 0.2)), "n"),
                                 ("path step near the bed: 0.4 / 0.2 / 0.1 mm", ((25, 0.4), (25, 0.2), (25, 0.1)), "ds")):
            c, m, f = (np.array([runs[k][g][i] for g in sorted(runs[k])]) for k in keys)
            out.append(dict(case=f"spatter tracking on {a.field} ({a.config}), {what}", config=a.config, metric=nm, unit="% of launches, mean over the 10 alloy-size groups",
                            coarse=float(f"{c.mean():.4g}"), medium=float(f"{m.mean():.4g}"), fine=float(f"{f.mean():.4g}"),
                            change_pct=float(f"{f.mean() - m.mean():.3g}"),
                            max_abs_change_any_group_points=float(f"{np.abs(f - m).max():.3g}"),
                            note="change_pct here is the change in percentage points from the middle to the finest setting"))
    R.put(f"spatter-check-{a.field}", convergence=out)
    for r in out:
        print(r["metric"], "|", r["case"].split(", ", 1)[1], "|", r["coarse"], r["medium"], r["fine"], "| max group change", r["max_abs_change_any_group_points"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    f_ = sub.add_parser("fields")
    f_.add_argument("case")
    f_.add_argument("--force", action="store_true")
    r_ = sub.add_parser("run")
    r_.add_argument("field", help="case name under /tmp/cfg-gas (its fields .npz)")
    r_.add_argument("--config", required=True, choices=R.CONFIGS)
    r_.add_argument("--also", nargs="*", choices=R.CONFIGS, help="configurations that share this field (FT-0 with FT-1-d40)")
    r_.add_argument("--n-pts", type=int, default=25)
    r_.add_argument("--ds", type=float, default=0.2, help="path step near the bed, mm")
    r_.add_argument("--headline", action="store_true")
    c_ = sub.add_parser("check")
    c_.add_argument("field")
    c_.add_argument("--config", required=True, choices=R.CONFIGS)
    a = ap.parse_args()
    if a.what == "fields":
        print(sample_fields(a.case, a.force))
    elif a.what == "run":
        cmd_run(a)
    else:
        cmd_check(a)
