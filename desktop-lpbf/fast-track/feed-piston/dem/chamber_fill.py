#!/usr/bin/env python
"""Filling a dose chamber: loose, tapped and vibrated, and the packing against depth (issue 422).

A column of AlSi10Mg at real particle size (PR 355's PSD: 20-75 um, D50 37 um) on a steel piston face, periodic in x
and y (0.4 x 0.4 mm, ~11 D50 a side, PR 355's strip width), LAMMPS GRANULAR with PR 355's contact model (JKR, work of adhesion 1 mJ/m2,
Mindlin friction 0.5 particle-particle and 0.4 on steel, SDS rolling 0.2) and its softened modulus E_SIM = 5 MPa
(analysis/powder/deposit/dem.py; checked against 1 MPa in PR 355). Three ways to fill it:

  loose     poured: grains placed at random at ~12 % solids up to ~4 mm and dropped under gravity onto the piston;
  tapped    the loose column then tapped TAPS times: each tap gives every grain the 0.24 m/s an ASTM B527 / ISO 3953
            tap density tester's 3 mm drop gives the cup, and lets the column land on the piston and settle (4 ms);
  vibrated  the loose column on a piston shaken vertically at 150 Hz (the QFF-130 vibration motor's loaded speed,
            8,000-11,000 rpm) and Gamma 3 (33 um amplitude) for 0.10 s (15 cycles), then settled.

Then each column is loaded from the top, to stand in for the powder above it in a deeper chamber: a top layer of
grains (two D50 thick) carries a downward force sigma x area, stepped through SIGMAS, each step held until the column
is still, and unloaded to zero after each step. The packing under load and after unloading (what that powder keeps
when the piston has pushed it up to the lip and the powder above it is gone) gives packing against consolidation
stress, which out/fill.md maps onto depth in a real chamber with Janssen's wall friction (post()).

    python chamber_fill.py run --case loose        # ~0.3 h on one core
    python chamber_fill.py run --case tapped       # from loose's settled state: ~0.6 h
    python chamber_fill.py run --case vibrated     # from loose's settled state: ~0.6 h
    python chamber_fill.py post                    # out/fill.json, out/fill.md, out/fill_*.png

One core a run (OMP_NUM_THREADS=1). LAMMPS 10 Dec 2025 (Ubuntu's lammps package: GRANULAR).
"""
import argparse
import json
import math
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
DL = HERE.parents[2]                                           # .../desktop-lpbf
DEPOSIT = DL / "analysis" / "powder" / "deposit"
sys.path.insert(0, str(DEPOSIT))
sys.path.insert(0, str(DEPOSIT.parent))
os.environ.setdefault("DEPOSIT_WORK", "/tmp/feed-piston-dem")
import dem  # noqa: E402
import dem_spread as ds  # noqa: E402

OUT = HERE.parent / "out" / "dem"
WORK = pathlib.Path(os.environ["DEPOSIT_WORK"]) / "fill"

L = 0.40e-3                      # periodic box, x and y: PR 355's strip width, so dose_spread.py tiles it
H_POUR = 4.0e-3                  # pour height
N_GRAINS = 4600                  # settles to ~1.2 mm at ~0.45 solids, ~1.05 mm tapped
E = dem.E_SIM                    # 5 MPa
GAMMA_W = dem.GAMMA_W            # 1 mJ/m2
MU_R = 0.2                       # spread_dem DEFAULTS (PR 355's calibrated rolling friction for the spread)
SEED_D, SEED_P = 31, 32
TAPS = 20
V_TAP = math.sqrt(2 * 9.81 * 3.0e-3)                           # 0.243 m/s: a 3 mm drop (ASTM B527, ISO 3953)
T_TAP = 4.0e-3
VIB_F, VIB_GAMMA, VIB_T = 150.0, 3.0, 0.10
VIB_A = VIB_GAMMA * 9.81 / (2 * math.pi * VIB_F) ** 2          # 33 um
SIGMAS = (30.0, 100.0, 300.0, 600.0, 1200.0)                   # Pa; 600 Pa ~ 45 mm of powder at 1.4 g/cm3
T_LOAD, T_UNLOAD = 6.0e-3, 4.0e-3
T_LID = 2                                                       # loaded grains are type 2 (same material)


def periodic_rsa(n, seed_d, seed_p, z0, z1):
    """n grains from the PSD placed without overlap in [0,L)x[0,L)x[z0,z1], periodic in x and y."""
    d = np.sort(dem.sample_diameters(n, 1.0, seed=seed_d))[::-1]
    rng = np.random.default_rng(seed_p)
    cell = float(d[0]) * 1.0001
    nc = max(1, int(L / cell))
    cl = L / nc
    grid = {}
    P, D = [], []
    for di in d:
        r = di / 2
        for _ in range(200):
            p = np.array([rng.uniform(0, L), rng.uniform(0, L), rng.uniform(z0 + r, z1 - r)])
            ix, iy, iz = int(p[0] // cl) % nc, int(p[1] // cl) % nc, int((p[2] - z0) // cell)
            ok = True
            for jx in (ix - 1, ix, ix + 1):
                for jy in (iy - 1, iy, iy + 1):
                    for jz in (iz - 1, iz, iz + 1):
                        for k in grid.get((jx % nc, jy % nc, jz), ()):
                            q = P[k]
                            dx = (p[0] - q[0] + L / 2) % L - L / 2
                            dy = (p[1] - q[1] + L / 2) % L - L / 2
                            if dx * dx + dy * dy + (p[2] - q[2]) ** 2 < (r + D[k] / 2) ** 2:
                                ok = False
                                break
                        if not ok:
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if ok:
                grid.setdefault((ix, iy, iz), []).append(len(P))
                P.append(p)
                D.append(di)
                break
    return np.array(P), np.array(D)


def write_data(path, pos, dia, types, zhi):
    with open(path, "w") as f:
        f.write("feed-piston chamber fill DEM (issue 422)\n\n%d atoms\n2 atom types\n\n" % len(pos))
        f.write("0 %.9e xlo xhi\n0 %.9e ylo yhi\n%.9e %.9e zlo zhi\n\nAtoms # sphere\n\n" % (L, L, -0.05e-3, zhi))
        for i, (p, d, t) in enumerate(zip(pos, dia, types)):
            f.write("%d %d %.6e %.1f %.9e %.9e %.9e\n" % (i + 1, t, d, dem.RHO, p[0] % L, p[1] % L, p[2]))


def header(zhi):
    dt = dem.timestep(E, 1.0, 0.20)
    m = dem.model(E=E, gamma_w=GAMMA_W, mu=dem.MU_PP, mu_r=MU_R, l=1.0)
    mw = dem.model(E=E, gamma_w=GAMMA_W, mu=dem.MU_PW, mu_r=MU_R, l=1.0)
    A = ["units si", "atom_style sphere", "atom_modify map array", "boundary p p f", "newton off",
         "comm_modify vel yes", "read_data init.data", "group powder type 1 2", f"pair_style granular",
         f"pair_coeff * * {m}", f"neighbor {0.3 * dem.D50_V:.4e} bin", "neigh_modify delay 0 every 1 check yes",
         f"timestep {dt:.6e}", "fix g powder gravity 9.81 vector 0 0 -1", "fix nve powder nve/sphere",
         "compute ke powder ke", "thermo_style custom step time atoms c_ke", "thermo_modify lost ignore norm no flush yes"]
    return A, dt, mw


def lmp_loose(cdir):
    pos, dia = periodic_rsa(N_GRAINS, SEED_D, SEED_P, 0.01e-3, H_POUR)
    write_data(cdir / "init.data", pos, dia, np.ones(len(pos), int), H_POUR + 0.5e-3)
    A, dt, mw = header(H_POUR + 0.5e-3)
    A.append(f"fix floor powder wall/gran granular {mw} zplane 0.0 NULL")
    A.append(f"thermo {int(0.005 / dt)}")
    A.append(f"run {int(0.045 / dt)}")                          # fall (a grain from 4 mm lands in 29 ms) and settle
    A.append(f"run {int(0.015 / dt)}")
    A.append("write_dump powder custom settled.txt id type x y z radius vx vy vz modify sort id")
    return A, dt, dict(n_placed=len(pos), pour_mm=H_POUR * 1e3)


def from_dump(cdir, src):
    d = dem.read_dump(str(src))
    zhi = float(np.max(d["z"]) + 1.0e-3)
    write_data(cdir / "init.data", np.c_[d["x"], d["y"], d["z"]], 2 * d["radius"], np.ones(len(d["x"]), int), zhi)
    return d, zhi


def lmp_tapped(cdir):
    d, zhi = from_dump(cdir, WORK / "loose" / "settled.txt")
    A, dt, mw = header(zhi)
    A.append(f"fix floor powder wall/gran granular {mw} zplane 0.0 NULL")
    A.append(f"thermo {int(0.002 / dt)}")
    for k in range(1, TAPS + 1):
        A.append(f"velocity powder set NULL NULL {-V_TAP:.6e} sum yes units box")
        A.append(f"run {int(T_TAP / dt)}")
        if k in (1, 2, 3, 5, 10, 15, 20):
            A.append(f"write_dump powder custom tap{k:02d}.txt id type x y z radius modify sort id")
    A.append(f"run {int(0.006 / dt)}")
    A.append("write_dump powder custom settled.txt id type x y z radius vx vy vz modify sort id")
    return A, dt, dict(taps=TAPS, v_tap=V_TAP, t_tap=T_TAP)


def lmp_vibrated(cdir):
    d, zhi = from_dump(cdir, WORK / "loose" / "settled.txt")
    A, dt, mw = header(zhi + 0.2e-3)
    A.append(f"fix floor powder wall/gran granular {mw} zplane 0.0 NULL wiggle z {VIB_A:.6e} {1 / VIB_F:.6e}")
    A.append(f"thermo {int(0.005 / dt)}")
    n = int(VIB_T / dt)
    for k in range(1, 4):
        A.append(f"run {n // 3}")
        A.append(f"write_dump powder custom vib{k}.txt id type x y z radius modify sort id")
    A.append("unfix floor")                                     # stop at the wall's rest position (an integer of periods)
    A.append(f"fix floor powder wall/gran granular {mw} zplane 0.0 NULL")
    A.append(f"run {int(0.012 / dt)}")
    A.append("write_dump powder custom settled.txt id type x y z radius vx vy vz modify sort id")
    return A, dt, dict(f_hz=VIB_F, gamma=VIB_GAMMA, amp_um=VIB_A * 1e6, t_s=VIB_T)


def lmp_compress(cdir, case):
    """Load the column's top two D50 with sigma (as a per-grain force), step by step, unloading after each step."""
    d, zhi = from_dump(cdir, WORK / case / "settled.txt")
    top = surface_height(d)
    lid = d["z"] > top - 2 * dem.D50_V
    with open(cdir / "init.data") as f:
        txt = f.read().split("Atoms # sphere\n\n")
    rows = txt[1].strip().splitlines()
    out = []
    for i, row in enumerate(rows):
        p = row.split()
        p[1] = str(T_LID if lid[i] else 1)
        out.append(" ".join(p))
    (cdir / "init.data").write_text(txt[0] + "Atoms # sphere\n\n" + "\n".join(out) + "\n")
    A, dt, mw = header(zhi)
    A.append(f"fix floor powder wall/gran granular {mw} zplane 0.0 NULL")
    A.append(f"group lid type {T_LID}")
    n_lid = int(lid.sum())
    A.append(f"thermo {int(0.002 / dt)}")
    A.append("variable fl equal 0.0")
    A.append("fix load lid addforce 0.0 0.0 v_fl")
    for s in SIGMAS:
        f_each = -s * L * L / n_lid
        A.append(f"variable fl equal {f_each:.6e}")
        A.append(f"run {int(T_LOAD / dt)}")
        A.append(f"write_dump powder custom load_{int(s)}.txt id type x y z radius modify sort id")
        A.append("variable fl equal 0.0")
        A.append(f"run {int(T_UNLOAD / dt)}")
        A.append(f"write_dump powder custom unload_{int(s)}.txt id type x y z radius modify sort id")
    return A, dt, dict(sigmas=SIGMAS, n_lid=n_lid, lid_from_um=(top - 2 * dem.D50_V) * 1e6, top_um=top * 1e6)


# ------------------------------------------------------------------------------------------------------- metrics
def surface_height(d, frac=0.5, dz=10e-6):
    """Height where the solid fraction profile falls below frac of the column's middle value."""
    z, r = d["z"], d["radius"]
    zt = float(np.max(z + r))
    edges = np.arange(0.0, zt + dz, dz)
    phi = np.array([ds.cap_volume(r, z, a, b).sum() for a, b in zip(edges[:-1], edges[1:])]) / (L * L * dz)
    mid = np.median(phi[(edges[:-1] > 0.2 * zt) & (edges[:-1] < 0.6 * zt)])
    above = np.flatnonzero(phi < frac * mid)
    above = above[edges[above] > 0.3 * zt]
    return float(edges[above[0]]) if len(above) else zt


def profile(d, dz=50e-6):
    z, r = d["z"], d["radius"]
    zt = float(np.max(z + r))
    edges = np.arange(0.0, zt + dz, dz)
    phi = np.array([ds.cap_volume(r, z, a, b).sum() for a, b in zip(edges[:-1], edges[1:])]) / (L * L * dz)
    return (edges[:-1] + dz / 2).tolist(), phi.tolist()


def core(d, lid_bottom=None):
    """Packing between 3 D50 above the piston and 3 D50 below the surface (or below the loaded layer)."""
    z, r = d["z"], d["radius"]
    top = surface_height(d) if lid_bottom is None else lid_bottom
    lo, hi = 3 * dem.D50_V, top - 3 * dem.D50_V
    v = ds.cap_volume(r, z, lo, hi).sum()
    return float(v / (L * L * (hi - lo))), float(top)


def coordination(d, tol=1.0e-3):
    """Mean contacts per grain (center distance < sum of radii x (1 + tol)), periodic in x and y."""
    from scipy.spatial import cKDTree
    p = np.c_[d["x"] % L, d["y"] % L, d["z"]]
    tree = cKDTree(p, boxsize=[L, L, 1.0])
    rmax = float(d["radius"].max())
    pairs = tree.query_pairs(2 * rmax * (1 + tol), output_type="ndarray")
    dist = np.linalg.norm(((p[pairs[:, 0]] - p[pairs[:, 1]]) + [L / 2, L / 2, 0]) % [L, L, 10.0] - [L / 2, L / 2, 0],
                          axis=1)
    touch = dist < (d["radius"][pairs[:, 0]] + d["radius"][pairs[:, 1]]) * (1 + tol)
    return float(2 * touch.sum() / len(p))


# ------------------------------------------------------------------------------------------------------- driver
BUILDERS = {"loose": lmp_loose, "tapped": lmp_tapped, "vibrated": lmp_vibrated}


def run(case, compress=True):
    cdir = pathlib.Path(dem.fresh(str(WORK / case)))
    A, dt, meta = BUILDERS[case](cdir)
    (cdir / "in.lmp").write_text("\n".join(A) + "\n")
    rc, wall = dem.run_lammps(str(cdir))
    meta.update(case=case, rc=rc, wall_s=wall, dt=dt)
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1, default=float))
    print(case, "rc", rc, "min", round(wall / 60, 1), flush=True)
    if rc != 0:
        raise SystemExit(f"{case}: LAMMPS returned {rc}")
    if compress:
        c2 = pathlib.Path(dem.fresh(str(WORK / f"{case}_load")))
        A, dt, m2 = lmp_compress(c2, case)
        (c2 / "in.lmp").write_text("\n".join(A) + "\n")
        rc, wall = dem.run_lammps(str(c2))
        m2.update(case=f"{case}_load", rc=rc, wall_s=wall, dt=dt)
        (c2 / "meta.json").write_text(json.dumps(m2, indent=1, default=float))
        print(case, "load rc", rc, "min", round(wall / 60, 1), flush=True)


def janssen_sigma(depth, rho_b, dh, k=0.4, mu_w=0.3, pushed=False):
    """Vertical stress (Pa) at `depth` (m) under the free surface of a powder column of hydraulic diameter dh, with
    Janssen's ratio k and wall friction mu_w. pushed: the piston pushes the column up against the walls' friction
    (the passive case, as each piston step does): sigma = rho g lambda (exp(z/lambda) - 1)."""
    lam = dh / (4 * k * mu_w)
    g = 9.81
    if pushed:
        return rho_b * g * lam * (np.exp(depth / lam) - 1)
    return rho_b * g * lam * (1 - np.exp(-depth / lam))


def post():
    res = {}
    for case in ("loose", "tapped", "vibrated"):
        cdir = WORK / case
        if not (cdir / "settled.txt").exists():
            continue
        d = dem.read_dump(str(cdir / "settled.txt"))
        phi, top = core(d)
        r = dict(settled=dict(packing=phi, top_mm=top * 1e3, coordination=coordination(d)),
                 wall_min=json.loads((cdir / "meta.json").read_text())["wall_s"] / 60)
        r["profile_z_mm"], r["profile_phi"] = [v * 1e3 for v in profile(d)[0]], profile(d)[1]
        hist = []
        if case == "tapped":
            for k in (1, 2, 3, 5, 10, 15, 20):
                f = cdir / f"tap{k:02d}.txt"
                if f.exists():
                    hist.append((k, core(dem.read_dump(str(f)))[0]))
        if case == "vibrated":
            for k in (1, 2, 3):
                f = cdir / f"vib{k}.txt"
                if f.exists():
                    hist.append((k * VIB_T / 3, core(dem.read_dump(str(f)))[0]))
        r["history"] = hist
        lc = WORK / f"{case}_load"
        if (lc / "meta.json").exists():
            m2 = json.loads((lc / "meta.json").read_text())
            lid_med0 = float(np.median(d["z"][d["z"] > m2["lid_from_um"] * 1e-6]))
            rows = []
            for s in SIGMAS:
                fl, fu = lc / f"load_{int(s)}.txt", lc / f"unload_{int(s)}.txt"
                if not fu.exists():
                    continue
                dl, du = dem.read_dump(str(fl)), dem.read_dump(str(fu))
                # the loaded layer moves down with the column: measure below its lowest grain's center less a radius
                lb_l = float(np.min(dl["z"][dl["type"] == T_LID])) - dem.D50_V / 2
                lb_u = float(np.min(du["z"][du["type"] == T_LID])) - dem.D50_V / 2
                # rebound: after unloading, the loaded layer sits higher than it did before any load. Stiff metal
                # grains can't do that (their stored elastic energy is ~580x smaller than at E 5 MPa), so the
                # unloaded packing is an artifact of the softened contacts there.
                lid_up = float(np.median(du["z"][du["type"] == T_LID]) - lid_med0)
                rows.append(dict(sigma_pa=s, loaded=core(dl, lb_l)[0], unloaded=core(du, lb_u)[0],
                                 coordination_unloaded=coordination(du), lid_rise_um=lid_up * 1e6,
                                 rebound=bool(lid_up > dem.D50_V / 2)))
            r["compression"] = rows
            r["load_wall_min"] = m2["wall_s"] / 60
        res[case] = r
    # map onto depth. Each piston step pushes the column up against the walls' friction (Janssen's passive case), so
    # powder that starts at depth z sees sigma = rho g lambda (exp(z/lambda) - 1) at the build's first steps, its
    # largest. Packing there: the under-load curve (settled at zero stress; held at the last point past 1.2 kPa).
    # What it keeps when the piston brings it up to the lip lies between the settled value (all recovered) and that
    # (all kept: rearrangement is irreversible and stiff grains store little elastic energy); the DEM's own unloaded
    # values can't settle it above ~100 Pa (rebound, above). Chambers: the T3 concept 52 x 30 x 85 deep and the
    # Ø40's 42 x 30 x 25 deep (out/layout.md); Janssen k 0.4, wall mu 0.3.
    rho = dem.RHO
    maps = {}
    for case, r in res.items():
        if "compression" not in r:
            continue
        s = np.array([0.0] + [row["sigma_pa"] for row in r["compression"]])
        pl = np.array([r["settled"]["packing"]] + [row["loaded"] for row in r["compression"]])
        for name, (a, b, deep) in {"t3_52x30": (52e-3, 30e-3, 85e-3), "d40_42x30": (42e-3, 30e-3, 25e-3)}.items():
            depth = np.linspace(0, deep, 86)
            dh = 4 * a * b / (2 * (a + b))
            rho_b = rho * r["settled"]["packing"]
            sig = janssen_sigma(depth, rho_b, dh, pushed=True)
            ph = np.interp(sig, s, pl)
            maps[f"{case}:{name}"] = dict(depth_mm=(depth * 1e3).tolist(), sigma_pa=sig.tolist(), packing=ph.tolist(),
                                         settled=r["settled"]["packing"], dh_mm=dh * 1e3)
    res["depth_maps"] = maps
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "fill.json").write_text(json.dumps(res, indent=1, default=float))
    table(res)
    figures(res)
    return res


def table(res):
    L_ = ["| Fill | Packing, settled | Contacts a grain | " + " | ".join(f"after {int(s)} Pa" for s in SIGMAS) +
          " | Wall (min) |", "|---|---:|---:|" + "---:|" * len(SIGMAS) + "---:|"]
    for case in ("loose", "tapped", "vibrated"):
        r = res.get(case)
        if not r:
            continue
        comp = {row["sigma_pa"]: row for row in r.get("compression", [])}
        cells = [f"{comp[s]['unloaded']:.3f}{'†' if comp[s].get('rebound') else ''} ({comp[s]['loaded']:.3f})"
                 if s in comp else "" for s in SIGMAS]
        L_.append(f"| {case} | {r['settled']['packing']:.3f} | {r['settled']['coordination']:.2f} | " +
                  " | ".join(cells) + f" | {r['wall_min'] + r.get('load_wall_min', 0):.0f} |")
    L_.append("")
    L_.append("Cells: packing after unloading from that stress (under it, in brackets). Core of the column: 3 D50 "
              "above the piston to 3 D50 below the surface or the loaded layer. †: rebound; on unloading the loaded "
              "layer rose more than D50/2 above where it sat before any load (the softened 5 MPa contacts give back "
              "~580x the elastic energy of real AlSi10Mg grains), so that unloaded value is an artifact; read the "
              "loaded one.")
    maps = res.get("depth_maps", {})
    if maps:
        L_.append("")
        L_.append("Packing in the chamber at the first piston push (Janssen, pushed: k 0.4, wall mu 0.3), from the "
                  "under-load curve:")
        L_.append("")
        L_.append("| Fill | Chamber | at the top | 1/4 down | 1/2 down | at the piston | stress at the piston (Pa) |")
        L_.append("|---|---|---:|---:|---:|---:|---:|")
        for key, m in maps.items():
            case, name = key.split(":")
            ph, n = m["packing"], len(m["packing"])
            L_.append(f"| {case} | {name.replace('_', ' ')} ({m['depth_mm'][-1]:.0f} mm deep) | {ph[0]:.3f} | "
                      f"{ph[n // 4]:.3f} | {ph[n // 2]:.3f} | {ph[-1]:.3f} | {m['sigma_pa'][-1]:.0f} |")
    for case in ("tapped", "vibrated"):
        if res.get(case, {}).get("history"):
            L_.append("")
            L_.append(f"{case}: " + ", ".join(f"{k:g} -> {p:.3f}" for k, p in res[case]["history"]) +
                      (" (taps -> packing)" if case == "tapped" else " (s of shaking -> packing)"))
    (OUT / "fill.md").write_text("\n".join(L_) + "\n")
    print("\n".join(L_))


def figures(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cols = {"loose": "#257de0", "tapped": "#00b894", "vibrated": "#f2a600"}   # slots 1, 3, 4: orange is the hopper
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for case, r in res.items():
        if case == "depth_maps" or "compression" not in r:
            continue
        s = [1.0] + [row["sigma_pa"] for row in r["compression"]]
        ok = [True] + [not row.get("rebound") for row in r["compression"]]
        pu = [r["settled"]["packing"]] + [row["unloaded"] for row in r["compression"]]
        ax[0].plot([x for x, k in zip(s, ok) if k], [y for y, k in zip(pu, ok) if k], "o-", color=cols[case],
                   lw=2, ms=8, label=f"{case}, unloaded")
        ax[0].plot([x for x, k in zip(s, ok) if not k], [y for y, k in zip(pu, ok) if not k], "o", mfc="none",
                   color=cols[case], ms=8, label=f"{case}, unloaded: rebound artifact")
        ax[0].plot(s[1:], [row["loaded"] for row in r["compression"]], "s--", color=cols[case], lw=2, ms=8,
                   label=f"{case}, under load")
    ax[0].set_xscale("log")
    ax[0].set_xlabel("consolidation stress (Pa); 1 = none")
    ax[0].set_ylabel("packing (solid fraction)")
    ax[0].axhline(1.40 / 2.68, color="#888", lw=0.8, ls=":")
    ax[0].axhline(1.50 / 2.68, color="#888", lw=0.8, ls="-.")
    ax[0].text(1.1, 1.40 / 2.68 + 0.003, "apparent 1.40 g/cm³ (Kraner 2020)", fontsize=7, color="#666")
    ax[0].text(1.1, 1.50 / 2.68 + 0.003, "tapped 1.50 g/cm³ (Kraner 2020)", fontsize=7, color="#666")
    ax[0].legend(frameon=False, fontsize=7)
    styles = {"t3_52x30": "-", "d40_42x30": ":"}
    for key, m in res.get("depth_maps", {}).items():
        case, name = key.split(":")
        lab = {"t3_52x30": "T3 52 x 30", "d40_42x30": "Ø40 42 x 30"}[name]
        ax[1].plot(m["packing"], m["depth_mm"], styles[name], color=cols[case], lw=2, label=f"{case}, {lab}")
    ax[1].invert_yaxis()
    ax[1].set_xlabel("packing under the first piston push")
    ax[1].set_ylabel("depth below the chamber's surface (mm)")
    ax[1].set_title("in the chamber (Janssen, pushed: k 0.4, wall mu 0.3); the lip sees between\n"
                    "this and the settled value, depending on how much compaction the powder keeps", fontsize=8)
    ax[1].legend(frameon=False, fontsize=7)
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
        a.grid(True, color="#e7e7e7", lw=0.6)
    fig.tight_layout()
    fig.savefig(OUT / "fill_packing.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "post"])
    ap.add_argument("--case", choices=list(BUILDERS))
    ap.add_argument("--no-compress", action="store_true")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.case, not a.no_compress)
    else:
        post()
