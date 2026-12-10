"""Plate-scale DEM of the blade pushing the doser's line (issue #347): does the heap in front of FT-1's Ø3 silicone
cord even out a lumpy line along the blade, and how much spills past the cord's ends?

The line is the one a `line` case of doser_dem.py laid (its coarse-grained AlSi10Mg parcels, as they landed), or a
synthetic ridge. It is put on a flat plate, and the 57 mm cord, its bottom `gap_mm` above the plate, pushes it `stroke_mm`
along x at `v_mm_s`. With the gap at 0 nothing is laid down, so the heap's mass is conserved and what changes is how
it is spread along y (the blade's length): the measure of lateral mixing the plate-scale model (plate_map.py) needs.
The layer itself (40 um, real size) is the strip DEM's job (spread_cord.py).

    /tmp/venv/bin/python heap_push.py run --line L1_rig_line --name H1_rig       # from a line case's deposit
    /tmp/venv/bin/python heap_push.py run --synthetic 13.1,0.5,8 --name H0_sine  # 13.1 mg/mm, +-50 %, 8 mm period
    /tmp/venv/bin/python heap_push.py post H1_rig
"""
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
import doser_dem as dd  # noqa: E402

WORK = os.path.join(dd.WORK, "heap")
OUT = os.path.normpath(os.path.join(HERE, "..", "out", "dem"))
CORD_R, CORD_L = 1.5, 57.0
MG_PER_MM3 = dd.RHO * 1e-3          # AlSi10Mg, mg per mm3 of solid


def cord_stl(path, x0, zc, ylo, yhi, n=24, seg=1.0):
    """Cylinder along y (radius CORD_R, mm), end caps included, cut into ~seg mm lengths: LIGGGHTS rejects (with no
    message) the 57 mm long, 0.2 mm wide side triangles of an uncut cylinder."""
    th = np.linspace(0, 2 * np.pi, n + 1)
    ring = np.stack([x0 + CORD_R * np.cos(th), zc + CORD_R * np.sin(th)], -1)
    ys = np.linspace(ylo, yhi, max(1, int(round((yhi - ylo) / seg))) + 1)
    tris = []
    for i in range(n):
        a0, a1 = ring[i], ring[i + 1]
        for y0_, y1_ in zip(ys[:-1], ys[1:]):
            p = [(a0[0], y0_, a0[1]), (a1[0], y0_, a1[1]), (a1[0], y1_, a1[1]), (a0[0], y1_, a0[1])]
            tris += [(p[0], p[2], p[1]), (p[0], p[3], p[2])]
        tris += [((x0, ylo, zc), (a1[0], ylo, a1[1]), (a0[0], ylo, a0[1]))]
        tris += [((x0, yhi, zc), (a0[0], yhi, a0[1]), (a1[0], yhi, a1[1]))]
    with open(path, "w") as f:
        f.write("solid cord\n")
        for t in tris:
            P = np.array(t) * 1e-3
            nrm = np.cross(P[1] - P[0], P[2] - P[0])
            nrm /= np.linalg.norm(nrm) + 1e-30
            f.write(f" facet normal {nrm[0]:.6e} {nrm[1]:.6e} {nrm[2]:.6e}\n  outer loop\n")
            for v in P:
                f.write(f"   vertex {v[0]:.9e} {v[1]:.9e} {v[2]:.9e}\n")
            f.write("  endloop\n endfacet\n")
        f.write("endsolid cord\n")


def synthetic_line(mg_per_mm, amp, period, cg=11.0, length=52.0, seed=3, s=0.6, half_w=4.0):
    """Parcels for a line whose mass per mm is mg_per_mm * (1 + amp sin(2 pi y / period)), on a loose lattice (spacing
    s > the largest parcel, so nothing overlaps) 8 mm wide and as tall as each row needs; the settle before the push
    lets it fall into a ridge at its own angle of repose. (Random placement overlapped, and the overlaps blew a
    quarter of the parcels out of the box.)"""
    rng = np.random.default_rng(seed)
    fr, dreal = dd.psd_bins()
    d = dreal * cg * 1e-3
    m = MG_PER_MM3 * np.pi / 6 * d ** 3             # mg per parcel
    pn = fr / m
    pn /= pn.sum()
    xs = np.arange(-half_w + s / 2, half_w, s)
    pts, rad = [], []
    for yr in np.arange(-length / 2 + s / 2, length / 2, s):
        target = mg_per_mm * (1 + amp * math.sin(2 * math.pi * (yr + length / 2) / period)) * s
        acc, layer = 0.0, 0
        while acc < target:
            for x in xs:
                if acc >= target:
                    break
                k = rng.choice(3, p=pn)
                pts.append((x + rng.uniform(-0.01, 0.01), yr + rng.uniform(-0.01, 0.01), 0.35 + layer * s))
                rad.append(0.5 * d[k])
                acc += m[k]
            layer += 1
    return np.array(pts), np.array(rad)


def line_from_case(name, length=52.0):
    """The parcels the twin laid, cut to one FT-1T3 line (52 mm) and centred on the plate. The twins lay longer lines
    (62-80 mm), so this takes a line's worth: from the start for a primed run (its start-up is the real line's), and
    the last 52 mm with the run-out for a run from an empty tube (whose four-turn start-up a real line never sees)."""
    z = np.load(os.path.join(dd.WORK, name, "line_profile.npz"))
    xw, yw, zw, r = z["xw"], z["yw"], z["zw"], z["r"]
    meta = json.load(open(os.path.join(dd.WORK, name, "case.json")))
    c = meta["cfg"]
    h = c["deck_h_mm"]
    v = c["v_mm_s"]
    # on the moving deck the line's first powder ends up at y = v (run_s + after_s) and its last near v after_s
    y_start, y_stop = v * (meta["run_s"] + c["after_s"]), v * c["after_s"]
    if c.get("prime_revs", 0) > 0:
        lo, hi = y_start - length, y_start + 3.0
    else:
        lo, hi = y_stop - 3.0, y_stop + length
    keep = (yw >= lo) & (yw <= hi)
    y = yw[keep] - 0.5 * (lo + hi)
    x = xw[keep] - np.median(xw[keep])
    zz = zw[keep] + h
    return np.stack([x, y, zz], -1), r[keep]


def build(name, P, R, gap=0.0, stroke=120.0, v=40.0, E=2.0e5, ndump=24):
    wd = os.path.join(WORK, name)
    if os.path.isdir(wd):
        shutil.rmtree(wd)
    os.makedirs(os.path.join(wd, "dump"))
    fr, dreal = dd.psd_bins()
    radii = np.sort(np.unique(np.round(R, 6)))
    # types by size bin (3 powder types)
    edges = (radii[:-1] + radii[1:]) / 2 if len(radii) > 1 else []
    typ = np.digitize(R, edges) + 1 if len(radii) > 1 else np.ones(len(R), int)
    x_cord0 = P[:, 0].min() - CORD_R - 0.6
    zc = gap + CORD_R
    ylo, yhi = -CORD_L / 2, CORD_L / 2
    cord_stl(os.path.join(wd, "cord.stl"), x_cord0, zc, ylo, yhi)
    box = (x_cord0 - CORD_R - 2, x_cord0 + stroke + 25, -48.0, 48.0, -0.5, 14.0)
    with open(os.path.join(wd, "data.init"), "w") as f:
        f.write("LIGGGHTS data file: doser line on the plate\n\n")
        f.write(f"{len(P)} atoms\n5 atom types\n\n")
        f.write(f"{box[0] * 1e-3:.6e} {box[1] * 1e-3:.6e} xlo xhi\n{box[2] * 1e-3:.6e} {box[3] * 1e-3:.6e} ylo yhi\n"
                f"{box[4] * 1e-3:.6e} {box[5] * 1e-3:.6e} zlo zhi\n\nAtoms\n\n")
        for i, (p, r, t) in enumerate(zip(P, R, typ), 1):
            f.write(f"{i} {t} {2 * r * 1e-3:.6e} {dd.RHO:.1f} {p[0] * 1e-3:.6e} {p[1] * 1e-3:.6e} {max(p[2], r) * 1e-3:.6e}\n")
    dt = 0.2 * dd.rayleigh(R.min() * 1e-3, E)
    steps = lambda s: max(1, int(round(s / dt)))  # noqa: E731
    t_move = stroke / v
    NT = 5

    def mu(i, j):
        if 4 in (i, j):
            return 0.8          # silicone cord
        if 5 in (i, j):
            return 0.5          # plate
        return 0.5

    def rest(i, j):
        return 0.3 if 4 in (i, j) else 0.6
    L = [f"# doser-line heap push (#347), generated by heap_push.py: {name}",
         "atom_style granular\natom_modify map array\nboundary f f f\nnewton off\ncommunicate single vel yes\nunits si",
         "soft_particles yes\nprocessors * 1 1\nread_data data.init",
         f"neighbor {R.max() * 1e-3:.4e} bin\nneigh_modify delay 0",
         f"fix m1 all property/global youngsModulus peratomtype {' '.join([f'{E:.4e}'] * NT)}",
         f"fix m2 all property/global poissonsRatio peratomtype {' '.join(['0.3'] * NT)}",
         f"fix m3 all property/global coefficientRestitution peratomtypepair {NT} {dd.mat(NT, rest)}",
         f"fix m4 all property/global coefficientFriction peratomtypepair {NT} {dd.mat(NT, mu)}",
         f"fix m5 all property/global coefficientRollingFriction peratomtypepair {NT} {dd.mat(NT, lambda i, j: 0.1)}",
         "pair_style gran model hertz tangential history rolling_friction epsd2\npair_coeff * *",
         f"timestep {dt:.5e}",
         "fix gravi all gravity 9.81 vector 0.0 0.0 -1.0",
         "fix floor all wall/gran model hertz tangential history rolling_friction epsd2 primitive type 5 zplane 0.0",
         "fix cord all mesh/surface/stress file cord.stl type 4",
         "fix cwall all wall/gran model hertz tangential history rolling_friction epsd2 mesh n_meshes 1 meshes cord",
         "fix integr all nve/sphere",
         "thermo_style custom step time atoms ke f_cord[1] f_cord[2] f_cord[3]",
         f"thermo {steps(0.05)}\nthermo_modify lost ignore norm no",
         f"run {steps(0.15)}",
         f"dump d1 all custom {steps(t_move / ndump)} dump/d_*.txt id type radius x y z vx vy vz\ndump_modify d1 sort id",
         f"fix mv all move/mesh mesh cord linear {v * 1e-3:.6e} 0.0 0.0",
         f"run {steps(t_move)}",
         "unfix mv",
         f"run {steps(0.1)}",
         "dump dfin all custom 1 final.txt id type radius x y z vx vy vz\ndump_modify dfin sort id\nrun 1"]
    open(os.path.join(wd, "in.push"), "w").write("\n".join(L) + "\n")
    meta = dict(name=name, gap=gap, stroke=stroke, v=v, dt=dt, n=len(P), x_cord0=x_cord0, cord=(CORD_R, CORD_L),
                mass_mg=float(np.sum(MG_PER_MM3 * 4 / 3 * np.pi * R ** 3)))
    json.dump(meta, open(os.path.join(wd, "meta.json"), "w"), indent=1)
    return wd, meta


def run(wd, nproc=1):
    cmd = ["liggghts", "-in", "in.push", "-log", "log.liggghts", "-echo", "none", "-screen", "screen.txt"]
    if nproc > 1:
        cmd = ["mpirun", "--oversubscribe", "-np", str(nproc)] + cmd
    t0 = time.time()
    p = subprocess.run(cmd, cwd=wd, capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS="1"))
    return p.returncode, time.time() - t0


def profile(D, ylo=-28.5, yhi=28.5, bw=1.0):
    m = MG_PER_MM3 * 4 / 3 * np.pi * (D["radius"] * 1e3) ** 3
    e = np.arange(ylo, yhi + 1e-9, bw)
    h, _ = np.histogram(D["y"] * 1e3, bins=e, weights=m)
    return e, h / bw


def post(name):
    wd = os.path.join(WORK, name)
    meta = json.load(open(os.path.join(wd, "meta.json")))
    files = sorted(os.listdir(os.path.join(wd, "dump")), key=lambda s: int(s.split("_")[1].split(".")[0]))
    rows = []
    x0 = meta["x_cord0"]
    D0 = dd.read_dump(os.path.join(wd, "dump", files[0]))
    y0 = D0["y"] * 1e3
    m0 = MG_PER_MM3 * 4 / 3 * np.pi * (D0["radius"] * 1e3) ** 3
    for fn in files:
        D = dd.read_dump(os.path.join(wd, "dump", fn))
        # lateral mixing: each parcel's y against where it started (the dumps are sorted by id; none are deleted)
        dy = D["y"] * 1e3 - y0
        inside = (np.abs(y0) < 20.0) & (np.abs(D["y"] * 1e3) < CORD_L / 2)
        # two powders split at y = 0 (and at the gaps between FT-1T3's blanks, y = +-8): the foreign share over each
        # side's blank (|y| 9.5-22.5 for the outer blanks, |y| < 6.5 for the middle one), by mass
        yf = D["y"] * 1e3
        def foreign(lo, hi, src_lo, src_hi):
            sel = (yf > lo) & (yf < hi)
            own = sel & (y0 > src_lo) & (y0 < src_hi)
            return float(1.0 - m0[own].sum() / max(m0[sel].sum(), 1e-12))
        mix = dict(var_dy_mm2=float(np.average(dy[inside] ** 2, weights=m0[inside])),
                   foreign_over_blank_minus=foreign(-22.5, -9.5, -99, -8.0),
                   foreign_over_blank_mid=foreign(-6.5, 6.5, -8.0, 8.0),
                   foreign_over_blank_plus=foreign(9.5, 22.5, 8.0, 99))
        # the heap is what sits within 15 mm ahead of the cord's current position; spill is everything with |y| > 28.5
        xc = np.median(D["x"]) * 1e3
        e, prof = profile(D)
        m = MG_PER_MM3 * 4 / 3 * np.pi * (D["radius"] * 1e3) ** 3
        spill = float(m[np.abs(D["y"] * 1e3) > CORD_L / 2].sum())
        mid = (np.abs(e[:-1] + 0.5) < 24.0)
        cv = float(np.std(prof[mid]) / max(np.mean(prof[mid]), 1e-9))
        # spectral content: amplitude at the auger-pulse wavelengths
        rows.append(dict(file=fn, x_heap_mm=float(xc), travel_mm=float(xc - (x0 + 2.0)), cv_1mm=cv,
                         spill_mg=spill, total_mg=float(m.sum()), profile=prof.tolist(), **mix))
    # D_y (mm^2 per mm of travel) from the slope of var(dy) against travel over the second half of the stroke
    tr = np.array([r["travel_mm"] for r in rows])
    vy = np.array([r["var_dy_mm2"] for r in rows])
    h = tr > 0.5 * tr.max()
    Dy = float(np.polyfit(tr[h], vy[h], 1)[0] / 2) if h.sum() >= 3 else None
    res = dict(name=name, meta=meta, rows=rows, edges=e.tolist(), D_y_mm2_per_mm=Dy,
               D_y_whole_stroke=float(vy[-1] / (2 * max(tr[-1], 1e-9))))
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, f"{name}.json"), "w"), indent=1)
    print(json.dumps({k: [round(r[k], 3) for r in rows] for k in ("travel_mm", "cv_1mm", "spill_mg", "var_dy_mm2",
                                                                     "foreign_over_blank_mid")}))
    print("D_y", Dy, res["D_y_whole_stroke"])
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "post", "build"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("--name", dest="nm")
    ap.add_argument("--line")
    ap.add_argument("--synthetic")
    ap.add_argument("--gap", type=float, default=0.0)
    ap.add_argument("--stroke", type=float, default=120.0, help="the line at x -62 to the overflow slot at +58")
    ap.add_argument("--v", type=float, default=40.0, help="ftctl's spread_speed")
    ap.add_argument("--np", type=int, default=1)
    a = ap.parse_args()
    if a.cmd == "post":
        post(a.name)
        sys.exit(0)
    if a.line:
        P, R = line_from_case(a.line)
    else:
        mgmm, amp, per = map(float, a.synthetic.split(","))
        P, R = synthetic_line(mgmm, amp, per)
    wd, meta = build(a.nm, P, R, a.gap, a.stroke, a.v)
    if a.line:
        meta["line"] = a.line
    else:
        meta["synthetic"] = [mgmm, amp, per]
    json.dump(meta, open(os.path.join(wd, "meta.json"), "w"), indent=1)
    print(json.dumps(meta))
    if a.cmd == "run":
        rc, wall = run(wd, a.np)
        print(f"{a.nm}: exit {rc} after {wall / 60:.1f} min", flush=True)
        if rc == 0:
            post(a.nm)
