"""hopper_dem.py's slice at real particle size (l = 1) on one GPU, with Chrono DEM-Engine (DEME; issue #346).

Same geometry, powder, contact law, motion table and outputs as hopper_dem.py, which runs it coarse-grained in LAMMPS:
the hopper stands still and the bed slides under it at the stage's speed; the V's walls (hopper_dem.walls()), the
3 mm cord 17 mm behind the slit (an analytical cylinder), its clamp and, during the settle, the plug under the slit.
The walls follow MuJoCo's motion table (motor_mujoco.dem_motion, the arguments hopper_dem.setup() uses), driven from
the host every `--sub` seconds (deme_common.Driver). Powder that passes 1 mm behind the cord, or 13 mm in front of
the slit, is counted and taken out of the contact (DEME family change; it then drifts away with the bed, untouched).
The top of the hopper is refilled as hopper_dem.py does (count near the top under 60 % of full -> n_add spheres in
the refill box, at least 1.02 D_max from every other center, 40 tries each, clipped log-normal sizes).

Differences from the LAMMPS slice, all forced by DEME:
  - DEME has no periodic boundaries: the slice is closed at y = 0 and y = W by frictionless, non-cohesive planes
    (mirror planes). Use W >= 1 mm and compare W = 1 and 2 mm (the `__W=` override) before trusting a number;
  - sizes come in 48 log-spaced classes over 20-75 um (one DEME sphere template each: +-1.4 % in diameter);
  - the initial fill is packed by deme_common.rsa_pack (dem.rsa_pack's rule, vectorised); it reaches about 0.34 solid
    in the V, the settle (0.04 s, plug in) does the rest;
  - exits are counted by family change rather than deleted; m_front, m_all and n_all add this chunk's exits, as
    LAMMPS's counts before its delete_atoms do.

Outputs, in $DEME_WORK/hopper/<case> (default /tmp/deposit/deme/hopper/<case>): motion.csv, init.npz, meta.json,
exits.txt (LAMMPS's columns: t m_exit m_exitf m_hop m_wedge m_front m_under m_all n_all, per 2 ms chunk),
dump.<step>.npz every 5 ms (deme_common.read_frame gives dem.read_dump's keys: id type x y z radius vx vz),
final.txt (a LAMMPS dump that dem.read_dump reads), progress.tsv (wall time per chunk) and wall.json.

    python hopper_deme.py prep --case t3_12V              # motion table and initial fill (CPU, needs mujoco)
    python hopper_deme.py run  --case t3_12V              # the GPU part (needs deme and an NVIDIA GPU)
    python hopper_deme.py run  --case t3_12V__W=2e-3      # overrides as in hopper_dem.case_config
    python hopper_deme.py run  --case t3_12V --smoke      # 0.25 mm wide, 10 ms after the settle: checks the set-up
    python hopper_deme.py post --case t3_12V              # hopper_dem.post on the result (CPU)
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
import hopper_dem as hd  # noqa: E402

F_POWDER, F_HOPPER, F_CORD, F_CLAMP, F_BED, F_STATIC, F_PLUG, F_OFF, F_GONE_B, F_GONE_F = range(10)
CHUNK = 0.002                 # s, as hopper_dem.py
X_EXF = 13.0e-3
X0, X1 = -21.0e-3, 16.0e-3    # hopper_dem.py's box in x
V_GONE_F = 0.02               # m/s: front exits drift forward, out of the way


def halfwidth(hop, slit, z):
    """hopper_dem.inner_halfwidth for arrays."""
    z = np.asarray(z, float)
    if hop == "t3":
        k = (14.21e-3 - 0.75e-3) / 28e-3
        return slit / 2 + k * (z - hd.Z_LIP)
    k = (10.0e-3 - 0.79e-3 - slit / 2) / 4.0e-3
    return np.minimum(slit / 2 + k * (z - hd.Z_LIP), 10.0e-3 - 0.79e-3)


def config(name, smoke=False):
    """hopper_dem.case_config, with the GPU's defaults: l = 1 unless the case or its overrides set it."""
    base = name.split("__")[0]
    c = hd.case_config(name)
    if "l" not in hd.CASES[base] and "__l=" not in name:
        c["l"] = 1.0
    c["z_lip"] = c.get("z_lip") or hd.LIP[c["hopper"]]           # as hopper_dem.setup(): per hopper
    c["x_cord"] = c.get("x_cord") or hd.XC[c["hopper"]]
    use(c)
    if smoke:
        c["W"] = min(c["W"], 0.25e-3)
        c["t_end"] = 0.010
    return c


def use(c):
    """hopper_dem's walls() and inner_halfwidth() read its module globals: set them for this case."""
    hd.Z_LIP, hd.X_CORD = c["z_lip"], c["x_cord"]


def x_exit_back():
    return hd.X_CORD - hd.R_CORD - 1.0e-3


def case_dir(name, smoke=False):
    return os.path.join(dc.WORK, "hopper", name + ("_smoke" if smoke else ""))


def motion_table(c, mm):
    """MuJoCo's table for the case (motor_mujoco.dem_motion). With f_hz and/or a_scale set (issue 502's frequency x
    amplitude sweep), the motor's waveform at the case's voltage is time-warped to f_hz and scaled by a_scale about
    its rest values: the slit's x and z vibration and the cord's x vibration are multiplied by a_scale, the cord's gap
    about its rest gap (run() still keeps the cord g_min above the bed). The stage's speed is left alone."""
    f_hz, a_sc = c.get("f_hz"), c.get("a_scale")
    t_end = c["t_end"] + 0.01
    if c["volts"] is None or not (f_hz or a_sc):
        return mm.dem_motion(fill=c["fill"], volts=c["volts"] or 12.0, motor=c["volts"] is not None, t_end=t_end,
                             t_stage=c.get("t_stage", 0.05), hopper=c["hopper"], pos=c.get("pos", "mid"),
                             t_off=c.get("t_off"))
    a_sc = float(a_sc or 1.0)
    probe, _ = mm.dem_motion(fill=c["fill"], volts=c["volts"], motor=True, t_end=0.31, t_stage=c.get("t_stage", 0.05),
                             hopper=c["hopper"], pos=c.get("pos", "mid"))
    t = probe[:, 0]
    sel = t > 0.15                                                       # the motor is up to speed by then
    tt = np.linspace(t[sel][0], t[sel][-1], 2 ** 14)
    sp = sum(np.abs(np.fft.rfft(np.interp(tt, t, probe[:, j]) - np.mean(probe[sel, j]))) for j in (2, 3))
    fq = np.fft.rfftfreq(tt.size, tt[1] - tt[0])
    band = (fq > 40.0) & (fq < 220.0)                                    # the motor's own speed (80-170 Hz, 6-12 V);
    f0 = float(fq[band][np.argmax(sp[band])])                            # the Ø40's x has a strong 2nd harmonic
    ratio = float(f_hz) / f0 if f_hz else 1.0
    base, info = mm.dem_motion(fill=c["fill"], volts=c["volts"], motor=True, t_end=t_end * max(1.0, ratio) + 0.01,
                               t_stage=c.get("t_stage", 0.05), hopper=c["hopper"], pos=c.get("pos", "mid"),
                               t_off=c.get("t_off"))
    tb = base[:, 0]
    tn = tb[tb <= t_end + 1e-12]
    out = np.empty((tn.size, base.shape[1]))
    out[:, 0] = tn
    out[:, 1] = np.interp(tn, tb, base[:, 1])
    for j in (2, 3, 4):
        out[:, j] = a_sc * np.interp(tn * ratio, tb, base[:, j])
    g0 = base[0, 5]
    out[:, 5] = g0 + a_sc * (np.interp(tn * ratio, tb, base[:, 5]) - g0)
    info = dict(info, f_base_hz=f0, f_hz=f0 * ratio, a_scale=a_sc, warp="issue 502: MuJoCo waveform time-warped and scaled")
    return out, info


def prep(name, smoke=False):
    c = config(name, smoke)
    cdir = case_dir(name, smoke)
    os.makedirs(cdir, exist_ok=True)
    hop, slit, l, W, z_top = c["hopper"], c["slit"], c["l"], c["W"], c["z_top"]
    for z in (hd.Z_LIP, 0.5 * (hd.Z_LIP + z_top), z_top):           # one source of truth for the V
        assert abs(float(halfwidth(hop, slit, z)) - hd.inner_halfwidth(hop, slit, z)) < 1e-12
    import motor_mujoco as mm
    tab, info = motion_table(c, mm)
    np.savetxt(os.path.join(cdir, "motion.csv"), tab, delimiter=",", fmt="%.7e")
    zs = np.linspace(hd.Z_LIP, z_top, 200)
    area = np.trapezoid(2 * halfwidth(hop, slit, zs), zs)
    n = int(area * W * 0.42 / dem.mean_volume(l))
    d = dc.snap(dem.sample_diameters(n, l, seed=21), l)               # packed at the templates' sizes
    xr = float(halfwidth(hop, slit, z_top))

    def inside(P, r):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        return ((z - r > hd.Z_LIP + 0.05e-3) & (np.abs(x) + r * 1.15 < halfwidth(hop, slit, z - r)) & (z + r < z_top)
                & (y > 1.001 * r) & (y < W - 1.001 * r))                     # clear of the mirror planes at the start

    t0 = time.time()
    pos, dia = dc.rsa_pack(inside, (-xr, xr, 0.0, W, hd.Z_LIP, z_top), d, seed=4, tries=40)
    centers, edges = dc.size_classes(l)
    cls = dc.classify(dia, edges)
    np.savez_compressed(os.path.join(cdir, "init.npz"), pos=pos, d=dia, cls=cls, centers=centers, edges=edges)
    dt = dem.timestep(c["E"], l, 0.20)
    ntop_full = int(2 * float(halfwidth(hop, slit, z_top - 1e-3)) * 2.0e-3 * W * 0.40 / dem.mean_volume(l))
    phi = float(np.sum(np.pi / 6 * dia ** 3) / (area * W))
    meta = dict(c, name=name, smoke=smoke, dt=dt, n_target=n, n0=len(pos), phi0=phi, pack_s=time.time() - t0,
                ntop_full=ntop_full, n_add=max(10, int(ntop_full * 0.25)), slit=slit, motor_info=info,
                engine="Chrono DEM-Engine", size_classes=len(centers), chunk=CHUNK, x_exit_back=x_exit_back(),
                x_exit_front=X_EXF, side_walls="frictionless, non-cohesive planes at y = 0 and y = W")
    dc.write_json(os.path.join(cdir, "meta.json"), meta)
    print(f"{name}: {len(pos)} spheres ({n} asked, solid {phi:.3f} of the V), W {W*1e3:.2f} mm, l {l:g}, "
          f"dt {dt:.3e} s, {int((c['t_end'] + c['t_settle']) / dt)} steps; packed in {time.time() - t0:.0f} s", flush=True)
    return cdir, meta


def run(name, smoke=False, device=0, sub=1.0e-4, dump_every=0.005, text_dumps=False, refill_on=True):
    cdir = case_dir(name, smoke)
    if not os.path.exists(os.path.join(cdir, "init.npz")):
        prep(name, smoke)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    use(meta)
    X_EXB = x_exit_back()
    tab = np.loadtxt(os.path.join(cdir, "motion.csv"), delimiter=",")
    ini = np.load(os.path.join(cdir, "init.npz"))
    hop, slit, l, W, z_top, E = meta["hopper"], meta["slit"], meta["l"], meta["W"], meta["z_top"], meta["E"]
    t_settle, t_end, dt = meta["t_settle"], meta["t_end"], meta["dt"]
    gw = meta["gamma_w"] * 1e-3
    g_min = 0.5 * dem.D50_V * l
    xr = float(halfwidth(hop, slit, z_top))
    V = 0.040

    import deme
    solver = dc.make_solver([device])
    models = {"powder": dem.model(E=E, gamma_w=gw, mu=dem.MU_PP, mu_r=meta["mu_r"], l=l),
              "wall": dem.model(E=E, gamma_w=gw, mu=dem.MU_PW, mu_r=meta["mu_r"], l=l),
              "cord": dem.model(E=3.0e6, gamma_w=gw, mu=0.6, mu_r=meta["mu_r"], l=l),
              "lid": dem.model(E=E, gamma_w=0, mu=0, mu_r=0, l=l, cohesive=False)}
    table = dc.material_table(models, radii={"cord": hd.R_CORD})
    mats = dc.load_materials(solver, table)
    templates = dc.sphere_templates(solver, mats["powder"], ini["centers"])

    # motion: s = time since the settle ended; offsets relative to s = 0
    def col(j, s):
        return float(np.interp(max(s, 0.0), tab[:, 0], tab[:, j]))

    def cord_z(s):
        return max(col(5, s), g_min) + hd.R_CORD

    y0, y1 = -0.5e-3, W + 0.5e-3
    solids = [dc.hexahedron((xlo, y0, zlo), (xhi - xlo, 0, 0), (0, y1 - y0, 0), (xz, 0, zhi - zlo))
              for _, xlo, xhi, zlo, zhi, xz in hd.walls(hop, slit, z_top)]
    hopper = dc.add_wall_mesh(solver, os.path.join(cdir, "walls.obj"), solids, mats["wall"], F_HOPPER)
    clamp = dc.add_wall_mesh(solver, os.path.join(cdir, "clamp.obj"),
                             [dc.box(hd.X_CORD - 2e-3, hd.X_CORD + 2e-3, y0, y1, 3.0e-3, z_top + 6e-3)],
                             mats["wall"], F_CLAMP)
    dc.add_wall_mesh(solver, os.path.join(cdir, "plug.obj"),
                     [dc.box(-slit / 2 - 0.1e-3, slit / 2 + 0.1e-3, y0, y1, hd.Z_LIP - 0.2e-3, hd.Z_LIP)],
                     mats["wall"], F_PLUG)
    for m in (hopper, clamp):
        m.SetInitPos([0.0, 0.0, 0.0])
    cord = solver.AddExternalObject()
    cord.AddCylinder([0, 0, 0], [0, 1, 0], hd.R_CORD, mats["cord"], True)     # True: particles outside
    cord.SetInitPos([hd.X_CORD, 0.5 * W, cord_z(0.0)])
    bed = solver.AddExternalObject()
    bed.AddPlane([0, 0, 0], [0, 0, 1], mats["wall"])
    bed.SetInitPos([0.0, 0.5 * W, 0.0])
    static = solver.AddExternalObject()
    static.AddPlane([0, 0, z_top + 5e-3], [0, 0, -1], mats["lid"])            # hopper_dem.py's lid
    static.AddPlane([0, 0, 0], [0, 1, 0], mats["lid"])                         # mirror planes for the periodic y
    static.AddPlane([0, W, 0], [0, -1, 0], mats["lid"])
    for obj, fam in ((cord, F_CORD), (bed, F_BED), (static, F_STATIC)):
        obj.SetMass(1.0e3)
        obj.SetMOI([1.0e3, 1.0e3, 1.0e3])
        obj.SetFamily(fam)
    batch = solver.AddClumps([templates[i] for i in ini["cls"]], ini["pos"].tolist())
    batch.SetFamily(F_POWDER)

    for fam in (F_HOPPER, F_CORD, F_CLAMP, F_BED):                              # moved from the host
        solver.SetFamilyPrescribedLinVel(fam)
        solver.SetFamilyPrescribedAngVel(fam)
    for fam in (F_STATIC, F_PLUG, F_OFF):
        solver.SetFamilyFixed(fam)
    solver.DisableContactBetweenFamilies(F_OFF, F_POWDER)
    # The force model is written for contacts with powder. Wall-wall pairs (the wall meshes cross the mirror planes and
    # touch the plug) give R* = 0 in it and NaN, which DEME 3.2 aborts on ("Non-finite rollingResistanceLength").
    walls_f = (F_HOPPER, F_CORD, F_CLAMP, F_BED, F_STATIC, F_PLUG, F_OFF)
    for i, fa in enumerate(walls_f):
        for fb in walls_f[i:]:
            solver.DisableContactBetweenFamilies(fa, fb)
    for gone, vx in ((F_GONE_B, -V), (F_GONE_F, V_GONE_F)):
        solver.SetFamilyPrescribedLinVel(gone, f"{vx:.6e}", "0", "0")
        solver.SetFamilyPrescribedAngVel(gone, "0", "0", "0")
        for f in range(10):
            solver.DisableContactBetweenFamilies(gone, f)
        solver.DisableFamilyOutput(gone)
    solver.ChangeFamilyWhen(F_POWDER, F_GONE_B, f"return X < {X_EXB:.9e};")
    solver.ChangeFamilyWhen(F_POWDER, F_GONE_F, f"return X > {X_EXF:.9e};")
    # JKR acts out to the pull-off distance: let DEME hand the force model pairs up to 3x the largest one
    dpull = max(1.2277228507842888 * (0.5 * dem.D_HI * l * t["p_g"] ** 2 / t["p_E"] ** 2) ** (1 / 3)
                for t in table.values())
    solver.SetFamilyExtraMargin(F_POWDER, max(3 * dpull, 1e-9))

    t_run = t_settle + t_end
    solver.InstructBoxDomainDimension((X0 - V * t_run - 2e-3, X1 + V_GONE_F * t_run + 2e-3), (-1.0e-3, W + 1.0e-3),
                                      (-1.0e-3, z_top + 7e-3))
    solver.InstructBoxDomainBoundingBC("none", mats["lid"])
    solver.SetTimeStepSize(dt)
    solver.SetGravitationalAcceleration([0, 0, -dem.G])
    solver.SetMaxVelocity(2.0)
    debug = bool(os.environ.get("DEME_DEBUG_FAST"))    # report the fastest owners instead of aborting at 50 m/s
    solver.SetErrorOutVelocity(1.0e4 if debug else 50.0)
    solver.SetExpandSafetyType("auto")
    solver.SetExpandSafetyAdder(0.2)                 # m/s: walls and vibration on top of the particles' own speed
    solver.SetErrorOutAvgContacts(200)
    trk = {k: solver.Track(o) for k, o in (("hopper", hopper), ("clamp", clamp), ("cord", cord), ("bed", bed))}
    t0 = time.time()
    solver.Initialize()
    t_init = time.time() - t0
    p0 = {k: np.asarray(tr.Pos(), float) for k, tr in trk.items()}
    xs0, zs0, xc0, zc0 = col(2, 0), col(3, 0), col(4, 0), cord_z(0.0)
    drivers = [dc.Driver(trk["hopper"], lambda t: p0["hopper"] + [col(2, t - t_settle) - xs0, 0, col(3, t - t_settle) - zs0]),
               dc.Driver(trk["clamp"], lambda t: p0["clamp"] + [col(4, t - t_settle) - xc0, 0, col(3, t - t_settle) - zs0]),
               dc.Driver(trk["cord"], lambda t: p0["cord"] + [col(4, t - t_settle) - xc0, 0, cord_z(t - t_settle) - zc0])]

    q = {k: solver.CreateInspector("clump_mass", f"return {v};") for k, v in dict(
        back=f"X < {X_EXB:.9e}", front_exit=f"X > {X_EXF:.9e}",
        hop=f"(X > {-xr - 2e-3:.9e}) && (X < {xr + 2e-3:.9e}) && (Z > {hd.Z_LIP:.9e})",
        wedge=f"(X > {hd.X_CORD - hd.R_CORD:.9e}) && (X < {-slit / 2:.9e}) && (Z < {hd.Z_LIP:.9e})",
        front=f"(X > {slit / 2:.9e}) && (X <= {X_EXF:.9e}) && (Z < {hd.Z_LIP:.9e})",
        under=f"(X > {-slit / 2:.9e}) && (X < {slit / 2:.9e}) && (Z < {hd.Z_LIP:.9e})",
        live=f"(X >= {X_EXB:.9e}) && (X <= {X_EXF:.9e})",
        top=f"(Z > {z_top - 2.0e-3:.9e}) && (X > {-xr - 2e-3:.9e}) && (X < {xr + 2e-3:.9e})").items()}
    m_mean = dem.RHO * dem.mean_volume(l)
    rng = np.random.default_rng(91)
    centers, edges = ini["centers"], ini["edges"]

    def refill(k):
        """hopper_dem.py's refill: n_add spheres in its refill box, centers >= 1.02 D_max from all others."""
        st = dc.owner_state(solver, {F_POWDER}, vel=False)
        near = st["z"] > z_top - 2.5e-3
        hw = 0.8 * float(halfwidth(hop, slit, z_top - 1.2e-3))
        dsep = dem.D_HI * l * 1.02
        # centers at least dsep/2 from the mirror planes, so no sphere starts inside one (as first written, y was
        # clipped after the packing, which pushed new spheres into their neighbors: a 113 m/s divergence at real size)
        ins = lambda P, r: (P[:, 1] >= 0.51 * dsep) & (P[:, 1] <= W - 0.51 * dsep)           # noqa: E731
        P, _ = dc.rsa_pack(ins, (-hw, hw, 0.0, W, z_top - 1.6e-3, z_top + 0.4e-3), np.full(meta["n_add"], dsep),
                           seed=1000 + k, tries=40, fixed=(np.c_[st["x"], st["y"], st["z"]][near],
                                                         np.full(int(near.sum()), dsep)))
        if len(P) == 0:
            return 0
        cnew = dc.classify(dc.refill_diameters(len(P), l, rng), edges)
        nb = solver.AddClumps([templates[i] for i in cnew], P.tolist())
        nb.SetFamily(F_POWDER)
        solver.Update()
        return len(P)

    box6 = (X0, X1, 0.0, W, -1.0e-3, z_top + 6e-3)

    def dump(step, final=False):
        st = dc.owner_state(solver, {F_POWDER})
        cols = dict(id=st["id"], type=st["type"], x=st["x"], y=st["y"], z=st["z"], radius=st["radius"],
                    vx=st["vx"], vz=st["vz"])
        if final:
            cols["vy"] = st["vy"]
            cols = {k: cols[k] for k in ("id", "type", "x", "y", "z", "radius", "vx", "vy", "vz")}
            dc.write_lammps_dump(os.path.join(cdir, "final.txt"), step, box6, cols)
        elif text_dumps:
            dc.write_lammps_dump(os.path.join(cdir, f"dump.{step}.txt"), step, box6, cols)
        else:
            dc.save_frame(os.path.join(cdir, f"dump.{step}.npz"), **cols)

    # settle, plug in, nothing moving
    for tr in trk.values():
        tr.SetVel([0.0, 0.0, 0.0])
    t1 = time.time()
    solver.DoDynamicsThenSync(t_settle)
    solver.ChangeFamily(F_PLUG, F_OFF)
    t_settle_wall = time.time() - t1
    n_sub = max(1, int(round(CHUNK / sub)))
    h = CHUNK / n_sub
    n_chunks = int(t_end / CHUNK)
    n_dump = max(1, int(round(dump_every / CHUNK)))
    prev_b = prev_f = 0.0
    n_gone_prev = 0
    added = 0
    ex = open(os.path.join(cdir, "exits.txt"), "w")
    ex.write("t m_exit m_exitf m_hop m_wedge m_front m_under m_all n_all\n")
    pg = open(os.path.join(cdir, "progress.tsv"), "w")
    pg.write("chunk\tsim_t\twall_s\tn_owners\tn_contacts\n")
    print(f"initialized in {t_init:.0f} s; settle {t_settle} s took {t_settle_wall:.0f} s", flush=True)
    n_reports, n_first = 0, solver.GetNumOwners()

    def report_fast(t, detail=True):
        st = dc.owner_state(solver, {F_POWDER})
        sp = np.sqrt(st["vx"] ** 2 + st["vy"] ** 2 + st["vz"] ** 2)
        if sp.max() < 1.0:
            return 0
        fast = sp > 1.0
        if not detail:
            print(f"t {t:.5f}: {int(fast.sum())} above 1 m/s ({int((fast & (st['id'] - 1 >= n_first)).sum())} refilled), "
                  f"max {sp.max():.3g} m/s", flush=True)
            return 1
        print(f"t {t:.5f}: {int((sp > 1.0).sum())} owners above 1 m/s; walls " + ", ".join(
            f"{k} {np.round(np.asarray(tr.Pos()) * 1e3, 3).tolist()} mm v {np.round(np.asarray(tr.Vel()), 3).tolist()}"
            for k, tr in trk.items()), flush=True)
        for i in np.argsort(-sp)[:6]:
            print(f"  owner {st['id'][i] - 1} fam {st['family'][i]} {'new' if st['id'][i] - 1 >= n_first else 'old'} "
                  f"r {st['radius'][i] * 1e6:.1f} um at {np.round([st['x'][i] * 1e3, st['y'][i] * 1e3, st['z'][i] * 1e3], 3).tolist()} mm, "
                  f"|v| {sp[i]:.3g}", flush=True)
        return 1
    t2 = time.time()
    for k in range(n_chunks):
        for j in range(n_sub):
            t = t_settle + k * CHUNK + j * h
            for drv in drivers:
                drv.step(t, h)
            trk["bed"].SetVel([-col(1, t - t_settle + 0.5 * h), 0.0, 0.0])
            solver.DoDynamicsThenSync(h)
            if debug and n_reports < 400:
                n_reports += report_fast(t + h, detail=n_reports < 3)
        tt = t_settle + (k + 1) * CHUNK
        mb, mf = q["back"].GetValue(), q["front_exit"].GetValue()
        fam = np.asarray(solver.GetOwnerFamily(0, solver.GetNumOwners()), int)
        n_gone = int(np.isin(fam, (F_GONE_B, F_GONE_F)).sum())
        n_all = int((fam == F_POWDER).sum()) + n_gone - n_gone_prev
        m_exit, m_exitf = mb - prev_b, mf - prev_f
        row = (tt, m_exit, m_exitf, q["hop"].GetValue(), q["wedge"].GetValue(), q["front"].GetValue() + m_exitf,
               q["under"].GetValue(), q["live"].GetValue() + m_exit + m_exitf, n_all)
        ex.write(" ".join("%.9g" % v for v in row) + "\n")
        ex.flush()
        prev_b, prev_f, n_gone_prev = mb, mf, n_gone
        if (k + 1) % n_dump == 0:
            dump(int(round(tt / dt)))
        if refill_on and q["top"].GetValue() / m_mean < 0.6 * meta["ntop_full"]:
            added += refill(k)
        pg.write(f"{k}\t{tt:.4f}\t{time.time() - t2:.1f}\t{solver.GetNumOwners()}\t{solver.GetNumContacts()}\n")
        pg.flush()
        if k % 10 == 0:
            el = time.time() - t2
            print(f"chunk {k + 1}/{n_chunks}: t {tt:.3f} s, {el / 60:.1f} min, "
                  f"{(k + 1) * CHUNK / dt * len(fam) / max(el, 1e-9):.3g} particle-steps/s, refilled {added}", flush=True)
    ex.close()
    pg.close()
    dump(int(round((t_settle + n_chunks * CHUNK) / dt)), final=True)
    wall = time.time() - t0
    dc.write_json(os.path.join(cdir, "wall.json"), dict(wall_s=wall, init_s=t_init, settle_s=t_settle_wall,
                                                       run_s=time.time() - t2, returncode=0, refilled=added,
                                                       engine="deme " + getattr(deme, "__version__", "?")))
    solver.ShowTimingStats()
    print(f"{name}: done in {wall / 60:.1f} min", flush=True)
    return cdir


def post(name, smoke=False, figure=True):
    """hopper_dem.post() on this run: its npz dumps as LAMMPS text dumps in $DEME_WORK/post/hopper/deme_<case>, next
    to links to exits.txt, motion.csv, meta.json and final.txt; results as hopper_deme_<case>.json in out/."""
    cdir = case_dir(name, smoke)
    tag = "deme_" + hd.tag(name) + ("_smoke" if smoke else "")
    pdir = os.path.join(dc.WORK, "post", "hopper", tag)
    os.makedirs(pdir, exist_ok=True)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    for f in ("exits.txt", "motion.csv", "meta.json", "final.txt"):
        if not os.path.exists(os.path.join(pdir, f)):
            os.symlink(os.path.join(cdir, f), os.path.join(pdir, f))
    box6 = (X0, X1, 0.0, meta["W"], -1.0e-3, meta["z_top"] + 6e-3)
    for f in sorted(os.listdir(cdir)):
        if f.startswith("dump.") and f.endswith(".npz"):
            out = os.path.join(pdir, f[:-4] + ".txt")
            if not os.path.exists(out):
                dc.write_lammps_dump(out, int(f.split(".")[1]), box6, dc.read_frame(os.path.join(cdir, f)))
        elif f.startswith("dump.") and f.endswith(".txt") and not os.path.exists(os.path.join(pdir, f)):
            os.symlink(os.path.join(cdir, f), os.path.join(pdir, f))
    dem.WORK = os.path.join(dc.WORK, "post")
    return hd.post(tag, figure=figure)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["prep", "run", "post"])
    ap.add_argument("--case", required=True)
    ap.add_argument("--smoke", action="store_true", help="0.25 mm wide, 10 ms after the settle")
    ap.add_argument("--device", type=int, default=0)
    ap.add_argument("--sub", type=float, default=1.0e-4, help="s between wall-velocity updates (default 0.1 ms)")
    ap.add_argument("--dump-every", type=float, default=0.005)
    ap.add_argument("--text-dumps", action="store_true", help="LAMMPS text dumps instead of npz (large)")
    ap.add_argument("--no-refill", action="store_true", help="never top the hopper up")
    a = ap.parse_args()
    if a.cmd == "prep":
        prep(a.case, a.smoke)
    elif a.cmd == "run":
        run(a.case, a.smoke, a.device, a.sub, a.dump_every, a.text_dumps, not a.no_refill)
    else:
        post(a.case, a.smoke)
