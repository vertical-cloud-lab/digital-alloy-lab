"""DEM of a powder-doser auger laying a line of AlSi10Mg ahead of the desktop LPBF's blade (issue #347). LIGGGHTS 3.8.

The doser is powder-doser's rotating printed tube (the tube is the reservoir and the screw). Its LIGGGHTS twin
(powder-doser PR #180, sim/dem/) set the contact model used here: Hertz-Mindlin with tangential history, EPSD2 rolling
resistance, E softened to 0.2 MPa, the auger meshed by the twin's own generator (auger_geometry.py, vendored) and spun
with fix move/mesh, gravity tilted instead of the mesh. What changes is the powder:

* AlSi10Mg, rho 2680 kg/m3, e 0.6, mu_pp 0.5, mu_roll 0.1 (the desktop-lpbf spreading DEM's values, powder-spreading.md),
  the 20-63 um cut of the log-normal D50 36 um, sigma_ln 0.36 PSD, in three mass bins.
* Coarse-grained: each DEM parcel is CG x the real diameter (CG 11 puts D50 at ~0.40 mm, the twin's salt size).
  Cohesion is SJKR with each pair's k set so the pull-off force equals JKR's 1.5 pi Gamma R* (as dem_spread.py does),
  with Gamma scaled by CG^2 so the Bond number (pull-off over weight) of every parcel is the real particle's.

Modes
  calib   the twin's protocol: settle with the exit plugged, spin over a counting disk for `revs`, stop for `stop_s`.
  line    the same auger, fixed in space, spinning over a horizontal deck `deck_h_mm` below the exit center that moves
          along the line at the gantry's speed (a conveyor wall, LIGGGHTS surface_vel). In the doser's frame this is
          the doser traversing a fixed deck; the powder that lands is the line. A virtual disk under the exit logs the
          exit flux without removing anything. With `prime_revs` > 0 the tube first spins that many turns (a line that
          is thrown away), stops for `pause_s` while the deck carries that line off (then deleted), and only then lays
          the measured line: the start-up of a tube that has run before, as every line but a build's first.

Usage
  python doser_dem.py run  cases/<name>.json  [--np 1]      # writes /tmp/doserline/<name>/, runs LIGGGHTS
  python doser_dem.py post <name>                           # metrics -> ../out/dem/<name>.json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from auger_geometry import AugerParams, auger_triangles, disk_triangles, write_ascii_stl, write_mesh  # noqa: E402

WORK = os.environ.get("DOSERLINE_WORK", "/tmp/doserline")
OUT = os.path.normpath(os.path.join(HERE, "..", "out", "dem"))

# ------------------------------------------------------------------ AlSi10Mg (sources in powder-spreading.md) ------
RHO = 2680.0
NU = 0.30
D50_UM, SIG_LN = 36.0, 0.36
CUT_UM = (20.0, 63.0)
BIN_EDGES_UM = (20.0, 30.0, 43.0, 63.0)

# rig auger as measured by the twin (threaded-auger-final), from powder-doser results/cases/rig_t27p5_r60/config.json
RIG = dict(bore_r=10.45, core_r=3.98, shaft_r=3.98, pitch=10.4, flight_t=0.5, n_turns=1.5, funnel_h=12.0, exit_r=1.5,
           funnel_top_r=10.45, tip_r=0.43, flight_into_funnel=True, throat_h=0.0, feed_h=5.0)

DEFAULTS = {
    "name": "case",
    "mode": "calib",
    "geometry": RIG,
    "cg": 11.0,                 # parcel diameter / real diameter
    "gamma_real": 0.0,          # J/m2, work of adhesion of the real powder (0 = dry)
    "youngs": 2.0e5,            # the twin's softened modulus
    "restitution": 0.6,
    "mu_pp": 0.5,
    "mu_pw": 0.4,               # powder on the auger (the twin's PLA value)
    "mu_roll": 0.1,
    "mu_deck": 0.5,             # powder on the 6061 deck
    "incline_deg": 22.5,
    "rpm": 60.0,
    "revs": 1.25,
    "settle_s": 0.12,
    "stop_s": 0.4,
    "log_every_s": 0.005,
    "dump_every_s": 0.0,
    "fill_x_max_mm": -4.0,
    "feed": True,
    "feed_rate_scale": 1.0,
    "np": 1,
    "seed": 12345,
    # line mode
    "v_mm_s": 20.0,             # gantry (deck) speed along the line
    "deck_h_mm": 8.0,           # deck below the exit center (the tube's low side clears it by ~1 mm at 22.5 deg)
    "after_s": 0.5,             # deck keeps moving this long after the auger stops (run-out)
    "deck_x_mm": (-14.0, 10.0), # deck extent across the line (world X, + is up the tube's tilt)
    "wiggle": None,             # optional [amp_y_mm, amp_z_mm, period_s] vibration of the auger mesh
    "prime_revs": 0.0,          # line mode: turns before the measured line (0 = start from the fresh fill)
    "pause_s": 1.0,             # stop between the priming turns and the line
}


def _phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def psd_bins():
    """Mass fraction and volume-weighted mean diameter (um) of each bin of the 20-63 um cut."""
    fr, dm = [], []
    for lo, hi in zip(BIN_EDGES_UM[:-1], BIN_EDGES_UM[1:]):
        d = np.linspace(lo, hi, 401)
        pdf = np.exp(-0.5 * (np.log(d / D50_UM) / SIG_LN) ** 2) / d      # volume (mass) density in d
        w = pdf / pdf.sum()
        fr.append(_phi(math.log(hi / D50_UM) / SIG_LN) - _phi(math.log(lo / D50_UM) / SIG_LN))
        dm.append(float((w * d ** 3).sum() / (w * d ** 2).sum()))          # Sauter-type mean within the bin
    fr = np.array(fr) / sum(fr)
    return fr, np.array(dm)


def e_star(E):
    return E / (2.0 * (1.0 - NU ** 2))


def k_sjkr(gamma, E, rstar):
    """SJKR energy density whose pull-off force equals JKR's 1.5 pi Gamma R* (dem_spread.py's derivation)."""
    if gamma <= 0:
        return 0.0
    return (9.0 * gamma * e_star(E) ** 2 / (4.0 * math.pi ** 2 * rstar)) ** (1.0 / 3.0)


def rayleigh(r, E):
    G = E / (2 * (1 + NU))
    return math.pi * r * math.sqrt(RHO / G) / (0.1631 * NU + 0.8766)


def free_point_mask(P, pts, rad, margin=1.02):
    """True where a sphere of radius rad at pts (mm) clears all walls (from the twin's run_case.py)."""
    x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    ok = np.ones(len(pts), bool)
    c = rad * margin
    ok &= r < P.bore_r - c
    zc = z < P.funnel_h + c
    slope = (P.funnel_top_r - P.exit_r) / P.funnel_h
    rc = P.exit_r + slope * z
    ok &= ~zc | (r < rc - c * math.sqrt(1 + slope ** 2))
    ok &= z > c
    if P.shaft_r > 0:
        ok &= (r > P.shaft_r + c) | (z < P.funnel_h - c)
        if P.tip_r is not None:
            ts = (P.shaft_r - P.tip_r) / P.funnel_h
            rt = P.tip_r + ts * np.clip(z, P.tip_z0, None)
            ok &= (z >= P.funnel_h) | (z < P.tip_z0 - c) | (r > rt + c * math.sqrt(1 + ts ** 2))
    r_in = max(P.core_r, P.shaft_r)
    lead = P.pitch * P.starts
    z_start = max(P.flight_z0, P.tip_z0) if P.flight_into_funnel else P.funnel_h
    in_flight_band = (r > r_in - c) | ((z < P.funnel_h) & (P.tip_r is not None))
    for k in range(P.starts):
        ph = 2 * np.pi * k / P.starts
        theta = np.mod(th - ph, 2 * np.pi)
        zl = z - P.funnel_h - lead * theta / (2 * np.pi)
        u = np.mod(zl, lead)
        rr = np.maximum(r, 1e-6)
        helix_tan = lead / (2 * np.pi * rr)
        ax_clear = c * np.sqrt(1 + helix_tan ** 2)
        clash = (u < P.flight_t + ax_clear) | (u > lead - ax_clear)
        within = (z > z_start - 2 * c) & (z < P.flight_top + P.flight_t + 2 * c)
        ok &= ~(in_flight_band & within & clash)
    return ok


def initial_packing(P, diams, fracs, z_max, seed=0):
    """Jittered FCC fill of the free voxels; sizes drawn by number from the mass fractions."""
    rng = np.random.default_rng(seed)
    d_max = diams.max()
    s = 1.03 * d_max
    a = s * math.sqrt(2)
    R = P.bore_r
    nx = int(math.ceil(2 * R / a)) + 1
    nz = int(math.ceil(z_max / a)) + 1
    base = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])
    g = np.stack(np.meshgrid(np.arange(-nx, nx), np.arange(-nx, nx), np.arange(0, nz), indexing="ij"), -1).reshape(-1, 3)
    pts = (g[:, None, :] + base[None]).reshape(-1, 3) * a
    pts[:, 2] += 0.6 * d_max
    pts = pts[(np.abs(pts[:, 0]) < R) & (np.abs(pts[:, 1]) < R) & (pts[:, 2] < z_max)]
    pts += rng.uniform(-0.01, 0.01, pts.shape) * diams.mean()
    pn = fracs / diams ** 3
    pn /= pn.sum()
    t = rng.choice(len(diams), size=len(pts), p=pn)
    ok = free_point_mask(P, pts, d_max / 2)
    return pts[ok], t[ok] + 1


def world_axes(a):
    """Unit vectors of the twin frame (auger axis z_t, gravity in the x_t-z_t plane) in world coordinates (Z up)."""
    zt = np.array([math.cos(a), 0.0, math.sin(a)])      # up the tube
    xt = np.array([-math.sin(a), 0.0, math.cos(a)])
    yt = np.cross(zt, xt)                                # = (0, -1, 0)
    return xt, yt, zt


def to_twin(Pw, a):
    xt, yt, zt = world_axes(a)
    return np.stack([Pw @ xt, Pw @ yt, Pw @ zt], -1)


def to_world(Pt, a):
    xt, yt, zt = world_axes(a)
    return Pt[..., 0:1] * xt + Pt[..., 1:2] * yt + Pt[..., 2:3] * zt


def deck_triangles(a, h, xw, yt_range, n=24):
    """Horizontal deck Z_w = -h (mm) as a triangle strip, returned in twin coordinates."""
    X = np.linspace(xw[0], xw[1], 3)
    Yt = np.linspace(yt_range[0], yt_range[1], n + 1)
    tris = []
    for i in range(len(X) - 1):
        for j in range(n):
            # world Y = -y_t
            p = [np.array([X[i], -Yt[j], -h]), np.array([X[i + 1], -Yt[j], -h]),
                 np.array([X[i + 1], -Yt[j + 1], -h]), np.array([X[i], -Yt[j + 1], -h])]
            q = [to_twin(v[None], a)[0] for v in p]
            # normal must point up (world +Z)
            n1 = np.cross(q[1] - q[0], q[2] - q[0])
            if to_world(n1[None], a)[0][2] < 0:
                q = q[::-1]
            tris.append([q[0], q[1], q[2]])
            tris.append([q[0], q[2], q[3]])
    return np.array(tris)


def deck_rect(a, h, X_rng, Y_rng, nx, ny):
    """Horizontal deck Z_w = -h (mm) over world X_rng x Y_rng as triangles, returned in twin coordinates."""
    X = np.linspace(X_rng[0], X_rng[1], nx + 1)
    Y = np.linspace(Y_rng[0], Y_rng[1], ny + 1)
    tris = []
    for i in range(nx):
        for j in range(ny):
            p = [np.array([X[i], Y[j], -h]), np.array([X[i + 1], Y[j], -h]),
                 np.array([X[i + 1], Y[j + 1], -h]), np.array([X[i], Y[j + 1], -h])]
            q = [to_twin(v[None], a)[0] for v in p]
            n1 = np.cross(q[1] - q[0], q[2] - q[0])
            if to_world(n1[None], a)[0][2] < 0:
                q = q[::-1]
            tris.append([q[0], q[1], q[2]])
            tris.append([q[0], q[2], q[3]])
    return np.array(tris)


def write_data(path, pts_mm, types, radii_m, box):
    with open(path, "w") as f:
        f.write("LIGGGHTS data file: initial auger packing (AlSi10Mg CG parcels)\n\n")
        f.write(f"{len(pts_mm)} atoms\n5 atom types\n\n")
        f.write(f"{box[0]:.6e} {box[1]:.6e} xlo xhi\n{box[2]:.6e} {box[3]:.6e} ylo yhi\n{box[4]:.6e} {box[5]:.6e} zlo zhi\n\n")
        f.write("Atoms\n\n")
        for i, (p, t) in enumerate(zip(pts_mm, types), 1):
            f.write(f"{i} {t} {2 * radii_m[t - 1]:.6e} {RHO:.1f} {p[0] * 1e-3:.6e} {p[1] * 1e-3:.6e} {p[2] * 1e-3:.6e}\n")


def mat(n, fn):
    return " ".join(f"{fn(i, j):.6g}" for i in range(1, n + 1) for j in range(1, n + 1))


def build(cfg):
    name = cfg["name"]
    wd = os.path.join(WORK, name)
    if os.path.isdir(wd):
        shutil.rmtree(wd)
    os.makedirs(os.path.join(wd, "dump"))
    P = AugerParams(**cfg["geometry"])
    a = math.radians(cfg["incline_deg"])
    fr, dreal = psd_bins()
    d_mm = dreal * cfg["cg"] * 1e-3                      # parcel diameters (mm)
    radii = d_mm * 0.5e-3                                # m
    E = cfg["youngs"]
    gamma_cg = cfg["gamma_real"] * cfg["cg"] ** 2

    tris = auger_triangles(P)
    write_ascii_stl(os.path.join(wd, "auger.stl"), tris)
    write_mesh(os.path.join(wd, "auger.vtk"), tris)
    write_mesh(os.path.join(wd, "plug.vtk"), disk_triangles(P.exit_r + 0.6, 0.0), "plug")
    line = cfg["mode"] == "line"
    if line:
        write_mesh(os.path.join(wd, "outlet.vtk"), disk_triangles(6.0, -0.3), "outlet")
    else:
        write_mesh(os.path.join(wd, "outlet.vtk"), disk_triangles(P.bore_r + 40.0, -0.3), "outlet")

    z_fill = P.z_top - d_mm.max()
    pts, types = initial_packing(P, d_mm, fr, z_fill, cfg["seed"])
    if cfg["fill_x_max_mm"] is not None:
        keep = (pts[:, 0] < cfg["fill_x_max_mm"]) | (pts[:, 2] < P.funnel_h)
        pts, types = pts[keep], types[keep]

    R = P.bore_r + 1.0
    run_s = cfg["revs"] * 60.0 / cfg["rpm"]
    prime_s = cfg.get("prime_revs", 0.0) * 60.0 / cfg["rpm"]
    pre_s = prime_s + (cfg.get("pause_s", 0.0) if prime_s > 0 else 0.0)     # before the measured spin
    deck_x = cfg.get("deck_dir", "y") == "x"
    if line:
        h = cfg["deck_h_mm"]
        L = cfg["v_mm_s"] * (pre_s + run_s + cfg["after_s"]) + 12.0
        if deck_x:
            # the deck runs down the tube's tilt (world -X): the bridge carries the tube toward its raised end, as in
            # the concept CAD, so the line lies in the tube's tilt plane and the laid ridge trails behind the exit
            dtri = deck_rect(a, h, (-L, cfg.get("deck_up_mm", 8.0)), tuple(cfg.get("deck_y_mm", (-10.0, 10.0))),
                             nx=int(math.ceil(L / 4.0)), ny=2)
        else:
            yt_rng = (-R - 2.0, L)
            dtri = deck_triangles(a, h, cfg["deck_x_mm"], yt_rng)
        write_mesh(os.path.join(wd, "deck.vtk"), dtri, "deck")
        lo = np.minimum(dtri.reshape(-1, 3).min(0), [-R, -R, -2.0])
        hi = np.maximum(dtri.reshape(-1, 3).max(0), [R, R, P.z_top + 2.0])
        if deck_x:
            box = (lo[0] - 3, hi[0] + 3, lo[1] - 3, hi[1] + 3, lo[2] - 3, hi[2])
        else:
            box = (lo[0] - 3, hi[0] + 3, yt_rng[0] - 3, yt_rng[1] + 3, lo[2] - 3, hi[2])
    else:
        box = (-(R + 40.0), R, -R, R, -6.0, P.z_top + 2.0)
    write_data(os.path.join(wd, "data.init"), pts, types, radii, tuple(b * 1e-3 for b in box))

    dt = 0.2 * rayleigh(radii.min(), E)
    steps = lambda s: max(1, int(round(s / dt)))  # noqa: E731
    gx, gy, gz = -math.cos(a), 0.0, -math.sin(a)
    period = 60.0 / cfg["rpm"]

    NT = 5                                               # 1-3 powder, 4 auger (PLA), 5 deck (6061)

    def rad(t):
        return radii[t - 1] if t <= 3 else None

    def kfun(i, j):
        ri, rj = rad(i), rad(j)
        if ri is None and rj is None:
            return 0.0
        rs = (ri if rj is None else rj) if (ri is None or rj is None) else ri * rj / (ri + rj)
        return k_sjkr(gamma_cg, E, rs)

    def mufun(i, j):
        if i <= 3 and j <= 3:
            return cfg["mu_pp"]
        if 5 in (i, j):
            return cfg["mu_deck"]
        return cfg["mu_pw"]

    coh = "cohesion sjkr" if gamma_cg > 0 else ""
    L_ = []
    A = L_.append
    A(f"# generated by desktop-lpbf/analysis/doser-line/dem/doser_dem.py -- case {name} ({cfg['mode']})")
    A("atom_style granular\natom_modify map array\nboundary f f f\nnewton off\ncommunicate single vel yes\nunits si")
    A("soft_particles yes\nprocessors 1 1 *\nread_data data.init")
    A(f"neighbor {0.5 * d_mm.max() * 1e-3:.4e} bin\nneigh_modify delay 0")
    A(f"fix m1 all property/global youngsModulus peratomtype {' '.join([f'{E:.4e}'] * NT)}")
    A(f"fix m2 all property/global poissonsRatio peratomtype {' '.join([str(NU)] * NT)}")
    A(f"fix m3 all property/global coefficientRestitution peratomtypepair {NT} {mat(NT, lambda i, j: cfg['restitution'])}")
    A(f"fix m4 all property/global coefficientFriction peratomtypepair {NT} {mat(NT, mufun)}")
    A(f"fix m5 all property/global coefficientRollingFriction peratomtypepair {NT} {mat(NT, lambda i, j: cfg['mu_roll'])}")
    if coh:
        A(f"fix m6 all property/global cohesionEnergyDensity peratomtypepair {NT} {mat(NT, kfun)}")
    A(f"pair_style gran model hertz tangential history {coh} rolling_friction epsd2\npair_coeff * *")
    A(f"timestep {dt:.5e}")
    A(f"fix gravi all gravity 9.81 vector {gx:.6f} {gy:.6f} {gz:.6f}")
    A("fix auger all mesh/surface file auger.vtk type 4 scale 0.001 curvature_tolerant yes")
    A("fix plug all mesh/surface file plug.vtk type 4 scale 0.001")
    A("fix outlet all mesh/surface/planar file outlet.vtk type 4 scale 0.001")
    A(f"fix walls all wall/gran model hertz tangential history {coh} rolling_friction epsd2 mesh n_meshes 2 meshes auger plug")
    for b in range(3):
        A(f"fix pts{b + 1} all particletemplate/sphere {[15485863, 15485867, 32452843][b]} atom_type {b + 1} "
          f"density constant {RHO:.1f} radius constant {radii[b]:.6e}")
    A("fix pdd all particledistribution/discrete/massbased 49979687 3 " + " ".join(f"pts{b + 1} {fr[b]:.6f}" for b in range(3)))
    A("fix integr all nve/sphere")
    if line:
        A("fix mf all massflow/mesh mesh outlet vec_side 0. 0. -1. count once file exitlog.txt")   # id, d, x, v at crossing
    else:
        A("fix mf all massflow/mesh mesh outlet vec_side 0. 0. -1. count once delete_atoms yes")
    A("variable t equal time\nvariable mout equal f_mf[1]\nvariable nout equal f_mf[2]\nvariable natoms equal atoms")
    A("thermo_style custom step time atoms f_mf[1] f_mf[2] ke")
    A(f"thermo {steps(0.05)}\nthermo_modify lost ignore norm no flush yes")
    A(f"fix logmf all print {steps(cfg['log_every_s'])} \"${{t}} ${{mout}} ${{nout}} ${{natoms}}\" file outflow.txt screen no")
    if cfg["feed"]:
        dmax = d_mm.max()
        zf0 = (P.flight_top + P.flight_t + 2 * dmax) * 1e-3
        zf1 = (P.z_top - 1.0 * dmax) * 1e-3
        rfeed = (P.bore_r - 1.2 * dmax) * 1e-3
        fx = cfg["fill_x_max_mm"]
        feed_x = (fx if fx is not None else P.bore_r) * 1e-3
        rate = int(4000 * (0.4 / float(np.median(d_mm))) ** 3 * cfg["feed_rate_scale"])
        A(f"region feedcyl cylinder z 0. 0. {rfeed:.6e} {zf0:.6e} {zf1:.6e} units box")
        A(f"region feedlow block {-rfeed:.6e} {feed_x:.6e} {-rfeed:.6e} {rfeed:.6e} {zf0:.6e} {zf1:.6e} units box")
        A("region feedreg intersect 2 feedcyl feedlow")
        A(f"fix feed all insert/rate/region seed 86028157 distributiontemplate pdd nparticles INF particlerate {rate} "
          f"insert_every {steps(0.02)} overlapcheck yes all_in yes vel constant 0. 0. -0.05 region feedreg ntry_mc 2000")
    if cfg["dump_every_s"] > 0:
        A(f"dump dmp all custom {steps(cfg['dump_every_s'])} dump/p.*.txt id type radius x y z vx vy vz\ndump_modify dmp sort id")
    A("# settle with the exit plugged")
    A(f"run {steps(cfg['settle_s'])}")
    A("unfix walls")
    if line:
        vd = cfg["v_mm_s"] * 1e-3
        vel = (vd * math.sin(a), 0.0, -vd * math.cos(a)) if deck_x else (0.0, vd, 0.0)     # twin frame
        A(f"fix deck all mesh/surface file deck.vtk type 5 scale 0.001 surface_vel {vel[0]:.6e} {vel[1]:.6e} {vel[2]:.6e}")
        A(f"fix walls2 all wall/gran model hertz tangential history {coh} rolling_friction epsd2 mesh n_meshes 2 meshes auger deck")
    else:
        A(f"fix walls2 all wall/gran model hertz tangential history {coh} rolling_friction epsd2 mesh n_meshes 1 meshes auger")
    if cfg.get("wiggle"):
        ay, az, pw = cfg["wiggle"]
        A(f"fix wig all move/mesh mesh auger wiggle amplitude 0. {ay * 1e-3:.4e} {az * 1e-3:.4e} period {pw:.6e}")
    if line and prime_s > 0:
        A(f"fix spin0 all move/mesh mesh auger rotate origin 0. 0. 0. axis 0. 0. 1. period {period:.6f}")
        A("print \"PHASE prime start t=${t}\"")
        A(f"run {steps(prime_s)}")
        A("unfix spin0")
        A(f"run {steps(cfg['pause_s'])}")
        # the priming line, carried > 25 mm down the deck, is thrown away (the tube's parcels are within |y_t| < R)
        if deck_x:
            p0 = to_twin(np.array([[-25.0, 0.0, 0.0]]), a)[0] * 1e-3     # world X < -25 mm, as a half-space
            A(f"region far plane {p0[0]:.5e} {p0[1]:.5e} {p0[2]:.5e} {math.sin(a):.6f} 0. {-math.cos(a):.6f} units box")
        else:
            A(f"region far block INF INF {25e-3:.4e} INF INF INF units box")
        A("delete_atoms region far")
    A(f"fix spin all move/mesh mesh auger rotate origin 0. 0. 0. axis 0. 0. 1. period {period:.6f}")
    A("print \"PHASE rotate start t=${t}\"")
    A(f"run {steps(run_s)}")
    A("unfix spin")
    A("print \"PHASE stop t=${t}\"")
    tail = cfg["after_s"] if line else cfg["stop_s"]
    if tail > 0:
        A(f"run {steps(tail)}")
    A("print \"PHASE done t=${t}\"")
    A("dump dfin all custom 1 final.txt id type radius x y z vx vy vz\ndump_modify dfin sort id\nrun 1")
    with open(os.path.join(wd, "in.doser"), "w") as f:
        f.write("\n".join(L_) + "\n")
    meta = dict(cfg=cfg, geometry=P.__dict__, dt=dt, n_init=int(len(pts)), d_parcel_mm=d_mm.tolist(),
                d_real_um=dreal.tolist(), mass_frac=fr.tolist(), gamma_cg=gamma_cg, period_s=period, run_s=run_s,
                t_main0=cfg["settle_s"] + pre_s,
                parcel_mass_mg=(RHO * math.pi / 6 * (d_mm * 1e-3) ** 3 * 1e6).tolist(), box_mm=list(box))
    with open(os.path.join(wd, "case.json"), "w") as f:
        json.dump(meta, f, indent=1)
    return wd, meta


def run(cfg, nproc):
    wd, meta = build(cfg)
    print(json.dumps({k: meta[k] for k in ("dt", "n_init", "d_parcel_mm", "gamma_cg")}), flush=True)
    cmd = ["liggghts", "-in", "in.doser", "-log", "log.liggghts", "-echo", "none", "-screen", "screen.txt"]
    if nproc > 1:
        cmd = ["mpirun", "--oversubscribe", "-np", str(nproc)] + cmd
    env = dict(os.environ, OMP_NUM_THREADS="1")
    t0 = time.time()
    p = subprocess.run(cmd, cwd=wd, capture_output=True, text=True, env=env)
    meta["wall_s"] = time.time() - t0
    meta["rc"] = p.returncode
    with open(os.path.join(wd, "case.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print(f"{cfg['name']}: exit {p.returncode} after {meta['wall_s'] / 60:.1f} min", flush=True)
    if p.returncode:
        print(p.stdout[-1500:], p.stderr[-1500:])
    return p.returncode


def load_outflow(wd):
    rows = [list(map(float, ln.split())) for ln in open(os.path.join(wd, "outflow.txt"))
            if ln.strip() and not ln.startswith("#")]
    return np.array(rows)


def read_dump(path):
    """The last snapshot in a LIGGGHTS custom dump (final.txt holds two: 'run 1' writes steps 0 and 1)."""
    with open(path) as f:
        lines = f.readlines()
    i = max(k for k, ln in enumerate(lines) if ln.startswith("ITEM: ATOMS"))
    cols = lines[i].split()[2:]
    rows = []
    for ln in lines[i + 1:]:
        if ln.startswith("ITEM:"):
            break
        if ln.strip():
            rows.append(list(map(float, ln.split())))
    A = np.array(rows)
    return {c: A[:, k] for k, c in enumerate(cols)}


def post(name):
    wd = os.path.join(WORK, name)
    meta = json.load(open(os.path.join(wd, "case.json")))
    cfg = meta["cfg"]
    O = load_outflow(wd)
    t, m = O[:, 0], O[:, 1] * 1e6                        # mg
    t0 = meta.get("t_main0", cfg["settle_s"])
    T = meta["period_s"]
    run_s = meta["run_s"]
    res = dict(name=name, mode=cfg["mode"], cg=cfg["cg"], gamma_real=cfg["gamma_real"], rpm=cfg["rpm"],
               incline_deg=cfg["incline_deg"], dt=meta["dt"], wall_min=meta.get("wall_s", 0) / 60,
               d_parcel_mm=meta["d_parcel_mm"], n_init=meta["n_init"])
    # exit flux: per revolution, after the first quarter, in quarter-rev blocks, and its spectrum
    nrev = int(math.floor(run_s / T + 1e-9))
    res["per_rev_mg"] = [float(np.interp(t0 + (k + 1) * T, t, m) - np.interp(t0 + k * T, t, m)) for k in range(nrev)]
    res["whole_run_mg_per_rev"] = float((np.interp(t0 + run_s, t, m) - np.interp(t0, t, m)) / (run_s / T))
    q = [float(np.interp(t0 + (k + 1) * T / 4, t, m) - np.interp(t0 + k * T / 4, t, m)) for k in range(1, int(run_s / T * 4))]
    res["after_first_quarter_mg_per_rev"] = float(np.mean(q) * 4) if q else None
    res["quarter_block_se_mg_per_rev"] = float(np.std(q, ddof=1) * 4 / math.sqrt(len(q))) if len(q) > 2 else None
    res["afterflow_mg"] = float(m[-1] - np.interp(t0 + run_s, t, m))
    # rate in 15 deg and 45 deg windows over the steady part
    for deg in (15, 45):
        w = T * deg / 360
        edges = np.arange(t0 + T / 4, t0 + run_s - 1e-9, w)
        if len(edges) > 3:
            dm = np.diff(np.interp(edges, t, m))
            res[f"cv_{deg}deg"] = float(np.std(dm) / max(np.mean(dm), 1e-9))
            res[f"empty_{deg}deg"] = float(np.mean(dm < 0.5 * meta["parcel_mass_mg"][1]))
    sel = (t >= t0 + T / 4) & (t <= t0 + run_s)
    if sel.sum() > 16:
        rate = np.gradient(m[sel], t[sel])
        rate = rate - rate.mean()
        sp = np.abs(np.fft.rfft(rate * np.hanning(len(rate)))) ** 2
        fq = np.fft.rfftfreq(len(rate), d=float(np.median(np.diff(t[sel]))))
        k = int(np.argmax(sp[1:]) + 1)
        res["exit_flux_peak_hz"] = float(fq[k])
        res["auger_hz"] = 1.0 / T
        np.savez(os.path.join(wd, "spectrum.npz"), f=fq, p=sp)
    if cfg["mode"] == "line":
        D = read_dump(os.path.join(wd, "final.txt"))
        a = math.radians(cfg["incline_deg"])
        Pt = np.stack([D["x"], D["y"], D["z"]], -1) * 1e3
        Pw = to_world(Pt, a)
        r = D["radius"] * 1e3
        mass = RHO * 4 / 3 * math.pi * (r * 1e-3) ** 3 * 1e6   # mg
        h = cfg["deck_h_mm"]
        # still in the tube: above the counting disk and inside the funnel's or the bore's radius
        G = meta["geometry"]
        zt, rt = Pt[:, 2], np.hypot(Pt[:, 0], Pt[:, 1])
        rf = np.where(zt < G["funnel_h"], G["exit_r"] + (G["funnel_top_r"] - G["exit_r"]) * np.clip(zt, 0, None) / G["funnel_h"],
                      G["bore_r"])
        in_tube = (zt > -0.3) & (rt < rf + 0.3)
        on = (Pw[:, 2] < -h + 8.0) & (Pw[:, 2] > -h - 1.0) & ~in_tube   # landed on the deck
        if cfg.get("deck_dir", "y") == "x":
            yl, xl = -Pw[on, 0], Pw[on, 1]                # along the line: down the tilt (world -X); across: world Y
        else:
            yl, xl = D["y"][on] * 1e3, Pw[on, 0]          # along the line (twin y = position on the moving deck)
        v = cfg["v_mm_s"]
        # a parcel at deck position y left the exit about (y / v) after the deck started: line coordinate s = y
        edges = np.arange(np.floor(yl.min()), np.ceil(yl.max()) + 1.0, 1.0)
        hist, _ = np.histogram(yl, bins=edges, weights=mass[on])
        cnt, _ = np.histogram(yl, bins=edges)
        np.savez(os.path.join(wd, "line_profile.npz"), edges=edges, mg=hist, n=cnt,
                 xw=xl, yw=yl, zw=Pw[on, 2], r=r[on], t=np.array([t0, run_s, v]))
        res["line_total_mg"] = float(mass[on].sum())
        res["line_n"] = int(on.sum())
        res["v_mm_s"] = v
        res["line_mg_per_mm_nominal"] = res["whole_run_mg_per_rev"] / (T * v)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"{name}.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("config")
    r.add_argument("--np", type=int, default=None)
    r.add_argument("--build-only", action="store_true")
    p = sub.add_parser("post")
    p.add_argument("name")
    A = ap.parse_args()
    if A.cmd == "run":
        user = json.load(open(A.config)) if os.path.exists(A.config) else json.loads(A.config)
        cfg = {**DEFAULTS, **user}
        if "geometry_override" in user:
            cfg["geometry"] = {**RIG, **user["geometry_override"]}
        os.makedirs(os.path.join(HERE, "cases"), exist_ok=True)
        if A.build_only:
            wd, meta = build(cfg)
            print(json.dumps({k: meta[k] for k in ("dt", "n_init", "d_parcel_mm", "gamma_cg", "box_mm")}))
            sys.exit(0)
        rc = run(cfg, A.np or cfg["np"])
        if rc == 0:
            post(cfg["name"])
        sys.exit(rc)
    else:
        post(A.name)
