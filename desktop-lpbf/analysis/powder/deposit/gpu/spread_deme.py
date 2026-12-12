"""spread_dem.py's spreading strip on one GPU with Chrono DEM-Engine (DEME; issue #346), up to the full plate width.

Same pile, rough last layer (fixed 30 um bumps, 35 % cover, 10 um proud), tools (cord, HSS nose, brush), contact law,
gap, speed and vibration (motor_mujoco.dem_motion's steady part) as spread_dem.py, which runs a 0.4 mm strip,
periodic in y, in LAMMPS. Here the strip is closed at y = 0 and y = W by frictionless, non-cohesive mirror planes
(DEME has no periodic boundaries), so it can be run 0.4 mm wide (to compare with LAMMPS) or across the whole
FT-1T3 plate (--width 0.112: 112 mm x 6 mm, about 4e6 spheres).

    python spread_deme.py prep --case cord_g40 [--width 0.112]   # pile and bumps (CPU)
    python spread_deme.py run  --case cord_g40 [--width 0.112]   # the GPU part; runs post at the end
    python spread_deme.py post --case cord_g40 [--width 0.112]   # spread_dem.post on the result (needs scipy)

Outputs in $DEME_WORK/spread/deme_<case>[_w<mm>]/: init.npz, meta.json, final.txt (a LAMMPS dump, powder type 1,
bumps type 2, as spread_dem.py writes), dump/d.<step>.npz frames during the stroke, progress.tsv, wall.json; post
writes spread_deme_<case>[_w<mm>].json next to spread_dem.py's results.
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import deme_common as dc  # noqa: E402
import dem  # noqa: E402
import spread_dem as sd  # noqa: E402

F_POWDER, F_TOOL, F_TOOLMESH, F_STATIC, F_BUMP = range(5)


def dirname(name, width):
    w = "" if abs(width - sd.W) < 1e-9 else f"_w{width * 1e3:g}"
    return "deme_" + sd.tag(name) + w


def case_dir(name, width):
    return os.path.join(dc.WORK, "spread", dirname(name, width))


def bumps(W, seed=1):
    """spread_dem.bumps() for the 0.4 mm strip; for other widths the same cover by vectorised RSA (not periodic)."""
    if abs(W - sd.W) < 1e-9:
        return sd.bumps(seed)
    rb = sd.D_BUMP / 2
    rc = math.sqrt(rb ** 2 - sd.Z_BUMP ** 2)
    n = int(sd.COVER * sd.LX * W / (math.pi * rc ** 2))
    inside = lambda P, r: np.ones(len(P), bool)  # noqa: E731
    P, _ = dc.rsa_pack(inside, (rb, sd.LX - rb, 0.0, W, sd.Z_BUMP, sd.Z_BUMP + 1e-12), np.full(n, sd.D_BUMP),
                       seed=seed, tries=60)
    return P[:, :2]


def prep(name, width):
    c = sd.case_config(name)
    cdir = case_dir(name, width)
    os.makedirs(os.path.join(cdir, "dump"), exist_ok=True)
    W, gap = width, c["gap"]
    a_pile = c["pile"] * 1e-6
    h_pile = math.sqrt(a_pile / 1.2)
    l_pile = 1.2 * h_pile * 1.4
    if c["tool"] == "cord":
        x_front = (sd.X_START + math.sqrt(max(sd.R_CORD ** 2 - (sd.R_CORD - h_pile) ** 2, 0)) if h_pile < sd.R_CORD
                   else sd.X_START + sd.R_CORD)
    elif c["tool"] == "hss":
        x_front = sd.X_START + sd.R_NOSE
    else:
        x_front = sd.X_START + 0.2e-3
    x0p = max(x_front, sd.X_START + 0.15e-3) + 0.03e-3
    d = dc.snap(dem.sample_diameters(int(a_pile * W * 0.62 / dem.mean_volume(1.0)) + 50, 1.0, seed=17))

    def inside(P, r):
        ok = (P[:, 2] - r > 16e-6) & (P[:, 1] > 1.001 * r) & (P[:, 1] < W - 1.001 * r)   # nothing overlaps at the start
        if c["tool"] == "cord":
            ok &= np.hypot(P[:, 0] - sd.X_START, P[:, 2] - (gap + sd.R_CORD)) >= sd.R_CORD + 1.001 * r
        return ok

    t0 = time.time()
    pos, dia = dc.rsa_pack(inside, (sd.X_START + 0.02e-3, x0p + 1.6 * l_pile, 0.0, W, 15e-6,
                                    15e-6 + 2.2 * h_pile + 0.2e-3), d, seed=8, tries=60)
    b = bumps(W)
    centers, edges = dc.size_classes(1.0)
    np.savez_compressed(os.path.join(cdir, "init.npz"), pos=pos, d=dia, cls=dc.classify(dia, edges), centers=centers,
                        edges=edges, bumps=b)
    if c["volts"] is not None:
        import motor_mujoco as mm
        tab, info = mm.dem_motion(fill=c["fill"], volts=c["volts"], motor=True, t_end=0.40, t_stage=0.05, dz_plate=gap,
                                  hopper="t3", pos=c.get("pos", "mid"))
        s = tab[:, 0] >= 0.25
        np.savetxt(os.path.join(cdir, "motion.csv"), np.c_[tab[s, 0] - 0.25, tab[s, 4], tab[s, 5]], delimiter=",",
                   fmt="%.7e")
    dt = dem.timestep(c["E"], 1.0, 0.20)
    t_settle = 0.015
    n_sp = int(sd.TRAVEL / sd.V / dt)
    meta = dict(c, name=name, W=W, dt=dt, n_powder=len(pos), n_asked=len(d), n_bumps=len(b), pile_mm2=c["pile"],
                h_pile=h_pile, t_settle=t_settle, n_spread=n_sp, g_min=0.3 * dem.D50_V, engine="Chrono DEM-Engine",
                z_box=max(2.6e-3, 3 * h_pile + 1e-3), pack_s=time.time() - t0,
                side_walls="frictionless, non-cohesive planes at y = 0 and y = W")
    dc.write_json(os.path.join(cdir, "meta.json"), meta)
    print(f"{name}: W {W * 1e3:g} mm, {len(pos)} powder ({len(d)} asked) + {len(b)} bumps, dt {dt:.3e} s, "
          f"{int((t_settle + sd.TRAVEL / sd.V + 0.004) / dt)} steps; packed in {time.time() - t0:.0f} s", flush=True)
    return cdir, meta


def run(name, width, device=0, sub=1.0e-4, frames=None):
    cdir = case_dir(name, width)
    if not os.path.exists(os.path.join(cdir, "init.npz")):
        prep(name, width)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    ini = np.load(os.path.join(cdir, "init.npz"))
    W, gap, E, dt, t_settle = meta["W"], meta["gap"], meta["E"], meta["dt"], meta["t_settle"]
    z_box, g_min, tool = meta["z_box"], meta["g_min"], meta["tool"]
    gw = meta["gamma_w"] * 1e-3
    vib = meta["volts"] is not None
    a = np.loadtxt(os.path.join(cdir, "motion.csv"), delimiter=",") if vib else None

    def offset(t):
        """spread_dem.py's fsx, fsz: the tool's lowest point relative to (X_START, gap)."""
        s = max(t - t_settle, 0.0)
        x, z = sd.V * s, 0.0
        if vib:
            x += float(np.interp(s, a[:, 0], a[:, 1]))
            z = max(float(np.interp(s, a[:, 0], a[:, 2])), g_min) - gap
        return np.array([x, 0.0, z])

    import deme
    solver = dc.make_solver([device])
    models = {"powder": dem.model(E=E, gamma_w=gw, mu=dem.MU_PP, mu_r=meta["mu_r"], l=1.0),
              "wall": dem.model(E=E, gamma_w=gw, mu=dem.MU_PW, mu_r=meta["mu_r"], l=1.0),
              "cord": dem.model(E=3.0e6 if E < 3e6 else E, gamma_w=gw, mu=0.6, mu_r=meta["mu_r"], l=1.0),
              "nose": dem.model(E=E, gamma_w=gw, mu=dem.MU_PW, mu_r=meta["mu_r"], l=1.0),
              "lid": dem.model(E=E, gamma_w=0, mu=0, mu_r=0, l=1.0, cohesive=False)}
    table = dc.material_table(models, radii={"cord": sd.R_CORD, "nose": sd.R_NOSE})
    mats = dc.load_materials(solver, table)
    templates = dc.sphere_templates(solver, mats["powder"], ini["centers"])
    bump_t = dc.sphere_templates(solver, mats["powder"], [sd.D_BUMP])[0]       # LAMMPS: pair_coeff * * (powder's)

    y0, y1, top = -0.5e-3, W + 0.5e-3, z_box + 0.5e-3
    X, R = sd.X_START, sd.R_CORD
    p0 = {}
    if tool in ("cord", "hss"):
        r_t = R if tool == "cord" else sd.R_NOSE
        cyl = solver.AddExternalObject()
        cyl.AddCylinder([0, 0, 0], [0, 1, 0], r_t, mats["cord" if tool == "cord" else "nose"], True)
        cyl.SetInitPos([X, 0.5 * W, gap + r_t])
        cyl.SetMass(1.0e3)
        cyl.SetMOI([1.0e3, 1.0e3, 1.0e3])
        cyl.SetFamily(F_TOOL)
        p0["cyl"] = cyl
        body = (dc.box(X - 2e-3, X + 2e-3, y0, y1, gap + 3.0e-3, top) if tool == "cord"
                else dc.box(X - sd.R_NOSE, X + sd.R_NOSE, y0, y1, gap + sd.R_NOSE, top))
        mesh = dc.add_wall_mesh(solver, os.path.join(cdir, "tool.obj"), [body], mats["wall"], F_TOOLMESH)
    else:                                                     # spread_dem.brush_lines(): 3 staggered rows of bundles
        pitch, rb = 120e-6, 30e-6
        prisms = [dc.prism_ngon(X + dx, y, rb, gap + rb, top)
                  for row, dx in enumerate((0.0, 0.15e-3, 0.30e-3))
                  for y in np.arange(0.0, W, pitch) + (row % 2) * pitch / 2]
        mesh = dc.add_wall_mesh(solver, os.path.join(cdir, "tool.obj"), prisms, mats["wall"], F_TOOLMESH)
    mesh.SetInitPos([0.0, 0.0, 0.0])
    p0["mesh"] = mesh
    st = solver.AddExternalObject()
    st.AddPlane([0, 0, 0], [0, 0, 1], mats["wall"])                       # floor
    st.AddPlane([0, 0, 0], [1, 0, 0], mats["wall"])                       # x walls
    st.AddPlane([sd.LX, 0, 0], [-1, 0, 0], mats["wall"])
    st.AddPlane([0, 0, 0], [0, 1, 0], mats["lid"])                        # mirror planes for LAMMPS's periodic y
    st.AddPlane([0, W, 0], [0, -1, 0], mats["lid"])
    st.SetFamily(F_STATIC)
    b = ini["bumps"]
    if len(b):
        bb = solver.AddClumps([bump_t] * len(b), np.c_[b, np.full(len(b), sd.Z_BUMP)].tolist())
        bb.SetFamily(F_BUMP)
    batch = solver.AddClumps([templates[i] for i in ini["cls"]], ini["pos"].tolist())
    batch.SetFamily(F_POWDER)
    for fam in (F_TOOL, F_TOOLMESH):
        solver.SetFamilyPrescribedLinVel(fam)
        solver.SetFamilyPrescribedAngVel(fam)
    solver.SetFamilyFixed(F_STATIC)
    solver.SetFamilyFixed(F_BUMP)
    for f in (F_TOOL, F_TOOLMESH, F_STATIC, F_BUMP):                      # bumps meet only the powder
        solver.DisableContactBetweenFamilies(F_BUMP, f)
    walls_f = (F_TOOL, F_TOOLMESH, F_STATIC)                              # no wall-wall pairs (NaN in the model)
    for i, fa in enumerate(walls_f):
        for fb in walls_f[i:]:
            solver.DisableContactBetweenFamilies(fa, fb)
    dpull = max(1.2277228507842888 * (0.5 * dem.D_HI * t["p_g"] ** 2 / t["p_E"] ** 2) ** (1 / 3)
                for t in table.values())                                 # JKR's pull-off distance, as hopper_deme
    solver.SetFamilyExtraMargin(F_POWDER, max(3 * dpull, 1e-9))
    solver.InstructBoxDomainDimension((-3.5e-3, sd.LX + 3.5e-3), (-1.0e-3, W + 1.0e-3), (-0.2e-3, top + 1.0e-3))
    solver.InstructBoxDomainBoundingBC("none", mats["lid"])
    solver.SetTimeStepSize(dt)
    solver.SetGravitationalAcceleration([0, 0, -dem.G])
    solver.SetMaxVelocity(2.0)
    solver.SetErrorOutVelocity(50.0)
    solver.SetExpandSafetyType("auto")
    solver.SetExpandSafetyAdder(0.2)
    solver.SetErrorOutAvgContacts(200)
    trk = {k: solver.Track(o) for k, o in p0.items()}
    t0 = time.time()
    solver.Initialize()
    t_init = time.time() - t0
    q0 = {k: np.asarray(tr.Pos(), float) for k, tr in trk.items()}
    drivers = [dc.Driver(tr, (lambda k: (lambda t: q0[k] + offset(t)))(k)) for k, tr in trk.items()]
    box6 = (0.0, sd.LX, 0.0, W, -0.03e-3, z_box)
    t_sp = sd.TRAVEL / sd.V
    frames = frames or (30 if W < 5e-3 else 6)
    pg = open(os.path.join(cdir, "progress.tsv"), "w")
    pg.write("sim_t\twall_s\tn_contacts\n")

    def advance(t_from, t_to, every=None, tag_dump=False):
        n = max(1, int(round((t_to - t_from) / sub)))
        h = (t_to - t_from) / n
        nxt = t_from
        for j in range(n):
            t = t_from + j * h
            if tag_dump and t >= nxt - 1e-12:
                s = dc.owner_state(solver, {F_POWDER}, vel=False)
                dc.save_frame(os.path.join(cdir, "dump", f"d.{int(round(t / dt))}.npz"),
                              **{k: s[k] for k in ("id", "type", "x", "y", "z", "radius")})
                nxt += every
            for drv in drivers:
                drv.step(t, h)
            solver.DoDynamicsThenSync(h)
            if j % 50 == 0:
                pg.write(f"{t + h:.5f}\t{time.time() - t0:.1f}\t{solver.GetNumContacts()}\n")
                pg.flush()

    for tr in trk.values():
        tr.SetVel([0.0, 0.0, 0.0])
    solver.DoDynamicsThenSync(t_settle)
    print(f"initialized in {t_init:.0f} s, settled at {(time.time() - t0) / 60:.1f} min", flush=True)
    advance(t_settle, t_settle + t_sp, every=t_sp / frames, tag_dump=True)
    print(f"spread done at {(time.time() - t0) / 60:.1f} min", flush=True)
    advance(t_settle + t_sp, t_settle + t_sp + 0.004)                 # the tool stays where the stroke ended
    pg.close()
    s = dc.owner_state(solver, {F_POWDER, F_BUMP}, type_of={F_POWDER: 1, F_BUMP: sd.T_BUMP})
    order = np.argsort(s["id"])
    cols = {k: s[k][order] for k in ("id", "type", "x", "y", "z", "radius", "vx", "vy", "vz")}
    dc.write_lammps_dump(os.path.join(cdir, "final.txt"), int(round((t_settle + t_sp + 0.004) / dt)), box6, cols)
    wall = time.time() - t0
    dc.write_json(os.path.join(cdir, "wall.json"), dict(wall_s=wall, init_s=t_init, returncode=0,
                                                       engine="deme " + getattr(deme, "__version__", "?")))
    solver.ShowTimingStats()
    print(f"{name}: done in {wall / 60:.1f} min", flush=True)
    return cdir


def post(name, width):
    """spread_dem.post() on this run: same measured zone, height map and numbers, with this strip's width."""
    sd.W = width
    dem.WORK = dc.WORK
    return sd.post(dirname(name, width))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["prep", "run", "post"])
    ap.add_argument("--case", required=True)
    ap.add_argument("--width", type=float, default=sd.W, help="strip width in m (0.112: the FT-1T3 plate)")
    ap.add_argument("--device", type=int, default=0)
    ap.add_argument("--sub", type=float, default=1.0e-4, help="s between tool-velocity updates")
    ap.add_argument("--frames", type=int, default=None, help="frames during the stroke (default 30, 6 if W > 5 mm)")
    a = ap.parse_args()
    if a.cmd == "prep":
        prep(a.case, a.width)
    elif a.cmd == "run":
        run(a.case, a.width, a.device, a.sub, a.frames)
        post(a.case, a.width)
    else:
        post(a.case, a.width)
