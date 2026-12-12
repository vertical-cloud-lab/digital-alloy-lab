#!/usr/bin/env python
"""Two layers in a row: FT-1's one-sided recoat (spread, return, spread) against a two-sided one (spread one way,
then the other), on PR 355's spreading DEM (issue 422).

Imports desktop-lpbf/analysis/powder/deposit/{dem,spread_dem}.py and analysis/powder/dem_spread.py as they are, and
keeps their set-up: AlSi10Mg at real particle size (20-75 um, D50 37 um), JKR cohesion 1 mJ/m2, E 1 MPa, the 3 mm
silicone cord with its clamp, a 0.40 mm strip periodic across the blade, the rough last layer (fixed 30 um bumps on
35 % of the floor, 10 um proud, seed 1), a pile of 1 mm2 a unit width packed by RSA in front of the cord (seeds:
diameters 17, packing 8), 40 mm/s, a 40 um gap. What changes: the strip is 10 mm long and each stroke runs 4.8 mm
(XA to XB), so the two directions share a 2.4 mm measured zone; and there are two layers:

  A      layer 1: the cord spreads +X from XA to XB at a 40 um gap (PR 355's cord_g40 on a longer strip).
  over   the pile left ahead of the cord at XB is deleted: it falls into the overflow slot.
  B      one-sided, as FT-1 runs it: the return. The cord goes back -X to XA at the same height, at 104 mm/s with the
         vibrator off, before the plate steps (control/ftctl/supervisor.py build(): RECOAT_RETURN, then PLATE_STEP).
  Bs     one-sided, the plate stepped first (stage-b --step-first): the same return with the cord's gap at 80 um.
  B0     the control: the run restarted from A's state and the cord held still as long as B takes, to show what the
         restart alone (contact histories dropped) does to the layer.
  step   the plate steps one layer: the cord's gap rises from 40 to 80 um over the floor.
  C      layer 2 from a new pile of the same size: arm "one" after B and arm "ones" after Bs, both ahead of the cord at
         XA and spread +X; arm "two" after A, the pile's mirror image ahead of the cord at XB, spread -X (two-sided).
         --rep2 b draws the pile with the other seeds. Layer 2's grains are type 3, so they can be told apart.

Each stage is its own LAMMPS run; the state passes through a data file (positions only: the powder is at rest after
each stroke, and contact histories restart, the same way in both arms). Metrics, PR 355's where they exist: packing
in the gap, solid laid, coverage, holes wider than D50, Sa of the top surface, the thickness per 0.1 mm along the
stroke and its CV, and, new, the thickness near the end of each stroke (the far edge) and how much the return moves.

    python recoat_dem.py drive --pile 1.0 --reps a b       # A, B, then the four layer-2 runs in parallel
    python recoat_dem.py stage-b0 --pile 1.0               # the restart control
    python recoat_dem.py stage-b --pile 1.0 --step-first   # the return with the plate stepped first
    python recoat_dem.py stage-c --pile 1.0 --arm ones     # its layer 2
    python recoat_dem.py drive --pile 0.1 --reps a         # piles that run out within the stroke: the far edge
    python recoat_dem.py drive --pile 0.05 --reps a        #   (then stage-b0, stage-b --step-first, stage-c --arm ones)
    python recoat_dem.py post --pile 1.0 --rep a           # out/dem/dem_p1_a.json and its figure
    python recoat_dem.py table                             # out/dem/table.md from every dem_*.json
One core a run (OMP_NUM_THREADS=1). LAMMPS 10 Dec 2025 (Ubuntu's lammps package: GRANULAR).
"""
import argparse
import json
import math
import os
import pathlib
import subprocess
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
DL = HERE.parents[1]                                           # .../desktop-lpbf
DEPOSIT = DL / "analysis" / "powder" / "deposit"
sys.path.insert(0, str(DEPOSIT))
sys.path.insert(0, str(DEPOSIT.parent))
os.environ.setdefault("DEPOSIT_WORK", "/tmp/recoat-dem")
import dem  # noqa: E402
import spread_dem as sd  # noqa: E402
import dem_spread as ds  # noqa: E402

OUT = HERE / "out" / "dem"
WORK = pathlib.Path(os.environ["DEPOSIT_WORK"])

LX = 10.0e-3
W = sd.W                                                       # 0.40 mm, PR 355
XA, XB = 2.6e-3, 7.4e-3                                        # the cord's lowest point at each end of a stroke
GAP = 40e-6                                                    # PR 355's cord_g40
V = sd.V                                                       # 40 mm/s spreading (ftctl Motion.spread_speed)
VR = 0.104                                                     # 104 mm/s return (ftctl Motion.return_speed)
T_SETTLE, T_REST, T_HOLD = 0.015, 0.004, 0.002
E = 1.0e6
GAMMA_W = 1.0
MU_R = 0.2                                                     # spread_dem DEFAULTS
SEEDS = {"a": (17, 8), "b": (117, 108)}                        # (diameters, packing); a is PR 355's
ZONE_OFF = (1.2e-3, 0.6e-3)                                    # PR 355: past the pile's start, before the stroke's end
T_POW, T_BUMP, T_POW2 = 1, sd.T_BUMP, 3

sd.LX, sd.W = LX, W                                            # bumps() reads these
ds.W = W                                                       # height_map() reads this


# ------------------------------------------------------------------------------------------------------- geometry
def pile_local(a_mm2, seed_d, seed_p, gap):
    """The pile PR 355 packs in front of the cord, in the cord's frame: x = distance ahead of the cord's lowest
    point, z over the floor the cord sits `gap` above. Returns positions (n, 3) and diameters, and the pile's size."""
    a = a_mm2 * 1e-6
    h = math.sqrt(a / 1.2)
    lp = 1.2 * h * 1.4
    x_front = math.sqrt(max(sd.R_CORD ** 2 - (sd.R_CORD - h) ** 2, 0)) if h < sd.R_CORD else sd.R_CORD
    x0p = max(x_front, 0.15e-3) + 0.03e-3
    n = int(a * W * 0.62 / dem.mean_volume(1.0)) + 50
    d = dem.sample_diameters(n, 1.0, seed=seed_d)
    z0 = 15e-6 if gap <= GAP else gap - GAP + 60e-6           # layer 2's pile starts clear of layer 1's top

    def inside(x, y, z, r):
        if math.hypot(x, z - (gap + sd.R_CORD)) < sd.R_CORD + r:
            return False
        return z - r > z0 + 1e-6

    pos, dia = dem.rsa_pack(inside, (0.02e-3, x0p + 1.6 * lp, 0.0, W, z0, z0 + 2.2 * h + 0.2e-3), d, seed=seed_p,
                            tries=60, periodic_y=(0.0, W))
    return pos, dia, dict(h_pile=h, l_pile=lp, n_drawn=n, n_placed=len(pos), z0=z0)


def place(pos_local, direction, x_cord):
    """Local pile frame -> box: ahead of the cord in +X or -X."""
    p = pos_local.copy()
    p[:, 0] = x_cord + direction * pos_local[:, 0]
    return p


def drop_overlaps(pos, dia, keep_pos, keep_dia):
    """Delete new grains that overlap grains already in the strip (periodic in y)."""
    if len(keep_pos) == 0 or len(pos) == 0:
        return pos, dia, 0
    from scipy.spatial import cKDTree
    kp = np.vstack([keep_pos, keep_pos + [0, W, 0], keep_pos - [0, W, 0]])
    kr = np.concatenate([keep_dia, keep_dia, keep_dia]) / 2
    tree = cKDTree(kp)
    rmax = kr.max()
    bad = np.zeros(len(pos), bool)
    for i, (p, d) in enumerate(zip(pos, dia)):
        for j in tree.query_ball_point(p, d / 2 + rmax):
            if np.sum((kp[j] - p) ** 2) < (d / 2 + kr[j]) ** 2:
                bad[i] = True
                break
    return pos[~bad], dia[~bad], int(bad.sum())


# ------------------------------------------------------------------------------------------------------- LAMMPS
def write_data(path, rows, box):
    """rows: (id, type, diameter, x, y, z) -> LAMMPS data file, atom_style sphere."""
    with open(path, "w") as f:
        f.write("two-sided recoat DEM (issue 422)\n\n%d atoms\n3 atom types\n\n" % len(rows))
        f.write("%.9e %.9e xlo xhi\n%.9e %.9e ylo yhi\n%.9e %.9e zlo zhi\n\nAtoms # sphere\n\n" % tuple(box))
        for (i, t, d, x, y, z) in rows:
            f.write("%d %d %.6e %.1f %.9e %.9e %.9e\n" % (int(i), int(t), d, dem.RHO, x, y, z))


def box_for(h_pile):
    return (0.0, LX, 0.0, W, -0.03e-3, max(2.6e-3, 3 * h_pile + 1e-3))


def lammps_input(x_cord, gap, moves, settle, force_file=None):
    """moves: list of (velocity m/s signed, duration s), run in order after `settle` s with the cord still."""
    dt = dem.timestep(E, 1.0, 0.20)
    gw = GAMMA_W * 1e-3
    m = dem.model(E=E, gamma_w=gw, mu=dem.MU_PP, mu_r=MU_R, l=1.0)
    mw = dem.model(E=E, gamma_w=gw, mu=dem.MU_PW, mu_r=MU_R, l=1.0)
    mc = dem.model(E=3.0e6 if E < 3e6 else E, gamma_w=gw, mu=0.6, mu_r=MU_R, l=1.0)       # silicone (PR 355)
    L = []
    A = L.append
    A("units si\natom_style sphere\natom_modify map array\nboundary f p f\nnewton off\ncomm_modify vel yes")
    A("read_data init.data")
    A(f"group bump type {T_BUMP}\ngroup powder type {T_POW} {T_POW2}")
    A(f"pair_style granular\npair_coeff * * {m}")
    A(f"neigh_modify exclude type {T_BUMP} {T_BUMP}")
    # the cord's displacement: piecewise linear in time, still for `settle`, then each move in turn
    t, xs, terms = settle, 0.0, []
    for (v, dur) in moves:
        te = t + dur
        terms.append(f"({v:.6e})*((time-{t:.6e})*(time>{t:.6e})*(time<{te:.6e})+({dur:.6e})*(time>={te:.6e}))")
        t += dur
    A("variable fsx equal " + ("+".join(terms) if terms else "0.0"))
    A("variable fsz equal 0.0")
    A(f"region tool cylinder y {x_cord:.6e} {gap + sd.R_CORD:.6e} {sd.R_CORD:.6e} -1e-3 {W + 1e-3:.6e} side out "
      f"move v_fsx NULL v_fsz units box")
    A(f"fix ftool powder wall/gran/region granular {mc} region tool contacts")
    A(f"region clampr block {x_cord - 2.0e-3:.6e} {x_cord + 2.0e-3:.6e} -1e-3 {W + 1e-3:.6e} {gap + 3.0e-3:.6e} 1 "
      f"side out move v_fsx NULL v_fsz units box")
    A(f"fix fclamp powder wall/gran/region granular {mw} region clampr contacts")
    A(f"fix zwall powder wall/gran granular {mw} zplane 0.0 NULL")
    A(f"fix xw0 powder wall/gran granular {mw} xplane 0.0 {LX:.6e}")
    A("fix g powder gravity 9.81 vector 0 0 -1")
    A("fix nve powder nve/sphere")
    A(f"neighbor {0.3 * dem.D50_V:.4e} bin\nneigh_modify delay 0 every 1 check yes")
    A(f"timestep {dt:.6e}")
    A("compute cf0 powder reduce sum f_ftool[2] f_ftool[4] f_ftool[1]")
    A("compute cf1 powder reduce sum f_fclamp[2] f_fclamp[4] f_fclamp[1]")
    A("variable fxs equal c_cf0[1]+c_cf1[1]\nvariable fzs equal c_cf0[2]+c_cf1[2]\nvariable ncs equal c_cf0[3]+c_cf1[3]")
    A("compute ke powder ke")
    A("thermo_style custom step time atoms c_ke v_fsx v_fxs v_fzs v_ncs")
    A(f"thermo {int(0.005 / dt)}\nthermo_modify lost ignore norm no flush yes")
    if settle > 0:
        A(f"run {int(settle / dt)}")
    if force_file:
        A(f"fix fav powder ave/time 10 100 1000 v_fsx v_fxs v_fzs v_ncs file {force_file}")
    n_mv = int(sum(d for _, d in moves) / dt)
    A(f"dump d1 powder custom {max(1, n_mv // 24)} dump/d.*.txt id type x y z radius")
    A("dump_modify d1 sort id")
    A(f"run {n_mv}")
    A("undump d1")
    if force_file:
        A("unfix fav")
    A(f"run {int(T_REST / dt)}")
    A("write_dump all custom final.txt id type x y z radius vx vy vz modify sort id")
    return "\n".join(L) + "\n", dt, n_mv


def run_stage(cdir, rows, box, x_cord, gap, moves, settle, meta):
    cdir = pathlib.Path(dem.fresh(str(cdir)))
    (cdir / "dump").mkdir()
    write_data(cdir / "init.data", rows, box)
    txt, dt, n_mv = lammps_input(x_cord, gap, moves, settle, force_file="force.txt")
    (cdir / "in.lmp").write_text(txt)
    meta = dict(meta, dt=dt, n_move=n_mv, x_cord=x_cord, gap=gap, moves=moves, settle=settle, n_atoms=len(rows))
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1, default=float))
    print(cdir.name, "atoms", len(rows), "steps", n_mv, flush=True)
    rc, wall = dem.run_lammps(str(cdir))
    meta.update(rc=rc, wall_s=wall)
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1, default=float))
    print(cdir.name, "rc", rc, "min", round(wall / 60, 1), flush=True)
    if rc != 0:
        raise SystemExit(f"{cdir}: LAMMPS returned {rc}")
    return cdir


def dump_rows(d, drop=None):
    keep = np.ones(len(d["id"]), bool) if drop is None else ~drop
    return [(d["id"][i], d["type"][i], 2 * d["radius"][i], d["x"][i], d["y"][i] % W, d["z"][i])
            for i in np.flatnonzero(keep)]


# ------------------------------------------------------------------------------------------------------- stages
def name(pile, rep, arm=None):
    s = f"p{pile:g}_{rep}"
    return s if arm is None else f"{s}_{arm}"


def stage_a(pile, rep="a"):
    sdia, spack = SEEDS[rep] if rep in SEEDS else SEEDS["a"]
    pos, dia, info = pile_local(pile, sdia, spack, GAP)
    p = place(pos, +1, XA)
    b = sd.bumps()
    rows = [(i + 1, T_POW, di, *pi) for i, (pi, di) in enumerate(zip(p, dia))]
    n0 = len(rows)
    rows += [(n0 + j + 1, T_BUMP, sd.D_BUMP, bx, by, sd.Z_BUMP) for j, (bx, by) in enumerate(b)]
    meta = dict(stage="A", pile_mm2=pile, rep=rep, seeds=[sdia, spack], **info, n_bumps=len(b), x_from=XA, x_to=XB)
    return run_stage(WORK / name(pile, rep) / "A", rows, box_for(info["h_pile"]), XA, GAP,
                     [(V, (XB - XA) / V)], T_SETTLE, meta)


def after_overflow(cdir_a):
    """Layer 1 with the pile left ahead of the cord at XB deleted (into the overflow slot)."""
    d = dem.read_dump(str(pathlib.Path(cdir_a) / "final.txt"))
    pw = d["type"].astype(int) == T_POW
    over = pw & (d["x"] > XB)
    return d, over


def stage_b(pile, rep="a", step_first=False):
    """The return. As FT-1 runs it, before the plate steps (the cord at layer 1's 40 um gap); with step_first, after
    it (the cord 80 um over the floor): a reorder of ftctl's build() that costs nothing (directory Bs)."""
    cdir_a = WORK / name(pile, rep) / "A"
    d, over = after_overflow(cdir_a)
    meta_a = json.loads((cdir_a / "meta.json").read_text())
    meta = dict(stage="Bs" if step_first else "B", pile_mm2=pile, rep=rep, overflow_grains=int(over.sum()),
                overflow_solid_mm2=float(np.sum(4 / 3 * np.pi * d["radius"][over] ** 3) / W * 1e6))
    return run_stage(WORK / name(pile, rep) / ("Bs" if step_first else "B"), dump_rows(d, over),
                     box_for(meta_a["h_pile"]), XB, 2 * GAP if step_first else GAP, [(-VR, (XB - XA) / VR)], T_HOLD,
                     meta)


def stage_b0(pile, rep="a"):
    """The control for B: the same restart from A's state, the cord held still at XB for as long as B takes. What
    moves here moves because the run restarted (contact histories reset), not because of the return."""
    cdir_a = WORK / name(pile, rep) / "A"
    d, over = after_overflow(cdir_a)
    meta_a = json.loads((cdir_a / "meta.json").read_text())
    meta = dict(stage="B0", pile_mm2=pile, rep=rep)
    return run_stage(WORK / name(pile, rep) / "B0", dump_rows(d, over), box_for(meta_a["h_pile"]), XB, GAP,
                     [(0.0, (XB - XA) / VR)], T_HOLD, meta)


def moved_fraction(d_before, d_after):
    """Share of layer-1 grains (type 1) that moved more than D50/2 and more than 5 um between two states."""
    ia = {int(i): k for k, i in enumerate(d_before["id"])}
    out = []
    for k, i in enumerate(d_after["id"]):
        j = ia.get(int(i))
        if j is None or int(d_after["type"][k]) != T_POW:
            continue
        dy = (d_after["y"][k] - d_before["y"][j] + W / 2) % W - W / 2
        out.append(math.sqrt((d_after["x"][k] - d_before["x"][j]) ** 2 + dy ** 2 +
                             (d_after["z"][k] - d_before["z"][j]) ** 2))
    out = np.array(out)
    return dict(moved_over_half_D50=float((out > 0.5 * dem.D50_V).mean()), moved_over_5um=float((out > 5e-6).mean()),
                moved_median_um=float(np.median(out) * 1e6))


def stage_c(pile, rep, arm, rep2=None):
    """Layer 2, one-sided (arm 'one': after B, pile at XA, +X) or two-sided (arm 'two': after A's overflow, pile at
    XB, -X). rep2 picks layer 2's pile draw (default: the same draw as layer 1's)."""
    rep2 = rep2 or rep
    sdia, spack = SEEDS[rep2]
    if arm in ("one", "ones"):
        d = dem.read_dump(str(WORK / name(pile, rep) / ("B" if arm == "one" else "Bs") / "final.txt"))
        pw = d["type"].astype(int) == T_POW
        drop = pw & (d["x"] < XA - 0.05e-3)                     # what the return pushed off the plate: left at the park
        x_cord, direction = XA, +1
    else:
        d, drop = after_overflow(WORK / name(pile, rep) / "A")
        x_cord, direction = XB, -1
    pos, dia, info = pile_local(pile, sdia, spack, 2 * GAP)
    p = place(pos, direction, x_cord)
    keep = ~drop
    kp = np.c_[d["x"][keep], d["y"][keep] % W, d["z"][keep]]
    p, dia, n_ov = drop_overlaps(p, dia, kp, 2 * d["radius"][keep])
    rows = dump_rows(d, drop)
    i0 = int(max(r[0] for r in rows))
    rows += [(i0 + k + 1, T_POW2, di, *pi) for k, (pi, di) in enumerate(zip(p, dia))]
    meta = dict(stage="C", arm=arm, pile_mm2=pile, rep=rep, rep2=rep2, seeds=[sdia, spack], **info,
                overlap_deleted=n_ov, dropped_before=int(drop.sum()),
                dropped_solid_mm2=float(np.sum(4 / 3 * np.pi * d["radius"][drop] ** 3) / W * 1e6))
    tag = arm if rep2 == rep else f"{arm}_{rep2}"
    return run_stage(WORK / name(pile, rep, tag) / "C", rows, box_for(info["h_pile"]), x_cord, 2 * GAP,
                     [(direction * V, (XB - XA) / V)], T_SETTLE, meta)


# ------------------------------------------------------------------------------------------------------- metrics
def zone_for(direction):
    """PR 355's measured zone for a stroke in +X (direction 1) or -X (-1)."""
    if direction > 0:
        return XA + ZONE_OFF[0], XB - ZONE_OFF[1]
    return XA + ZONE_OFF[1], XB - ZONE_OFF[0]


COMMON = (XA + ZONE_OFF[0], XB - ZONE_OFF[0])                  # inside both directions' zones: 3.8-6.2 mm


def metrics(d, zone, z_lo, z_hi, types_layer, px=2.5e-6):
    """Packing of all powder between z_lo and z_hi, the solid the given grain types lay, their coverage and holes
    (PR 355's definitions), and Sa of the top surface of everything (powder and the bumps)."""
    x0, x1 = zone
    typ = d["type"].astype(int)
    x, y, z, r = d["x"], d["y"] % W, d["z"], d["radius"]
    volp = 4 / 3 * np.pi * r ** 3
    inx = (x >= x0) & (x < x1)
    area = (x1 - x0) * W
    powd = (typ == T_POW) | (typ == T_POW2)
    lay = np.isin(typ, types_layer)
    bump = typ == T_BUMP
    v_slab = float(np.sum(ds.cap_volume(r[powd & inx], z[powd & inx], z_lo, z_hi)))
    v_bump = float(np.sum(ds.cap_volume(r[bump & inx], z[bump & inx], z_lo, z_hi)))
    phi = v_slab / (area * (z_hi - z_lo) - v_bump)
    h_solid = float(np.sum(volp[lay & inx]) / area)
    from scipy import ndimage
    hm_l = ds.height_map(x[lay], y[lay], z[lay], r[lay], x0, x1, px)
    cov = np.isfinite(hm_l)
    big = np.vstack([~cov] * 3)
    dist = ndimage.distance_transform_edt(big)[cov.shape[0]:2 * cov.shape[0]] * px
    holes = float((dist > 0.5 * dem.D50_V).mean())
    hm_all = ds.height_map(x[powd | bump], y[powd | bump], z[powd | bump], r[powd | bump], x0, x1, px)
    top = np.where(np.isfinite(hm_all), hm_all, 0.0)
    top = np.maximum(top, 0.0)
    sa = float(np.mean(np.abs(top - top.mean())))
    return dict(packing=phi, solid_um=h_solid * 1e6, coverage=float(cov.mean()), holes_D50=holes, Sa_um=sa * 1e6,
                top_mean_um=float(top.mean() * 1e6))


def profile(d, types, x0=XA - 0.4e-3, x1=XB + 0.4e-3, dx=0.1e-3):
    typ = d["type"].astype(int)
    sel = np.isin(typ, types)
    x, r = d["x"][sel], d["radius"][sel]
    volp = 4 / 3 * np.pi * r ** 3
    edges = np.arange(x0, x1 + 1e-12, dx)
    h, _ = np.histogram(x, bins=edges, weights=volp)
    return (edges[:-1] + dx / 2).tolist(), (h / (dx * W) * 1e6).tolist()


def far_edge(xc, prof, direction, zone):
    """Mean solid laid in the last 0.6 mm before the stroke's end against the zone's mean: under 1 is a short feed."""
    xc, prof = np.array(xc), np.array(prof)
    z0, z1 = zone
    mid = prof[(xc >= z0) & (xc < z1)].mean()
    if direction > 0:
        end = prof[(xc >= XB - 0.6e-3) & (xc < XB)].mean()
    else:
        end = prof[(xc >= XA) & (xc < XA + 0.6e-3)].mean()
    return dict(far_edge_um=float(end), zone_mean_um=float(mid), far_edge_ratio=float(end / max(mid, 1e-12)))


def post_case(pile, rep):
    """All the metrics of one pile and replicate: layer 1 after A and after B, and layer 2 for each arm found."""
    base = WORK / name(pile, rep)
    res = dict(pile_mm2=pile, rep=rep, gap_um=GAP * 1e6, strip_mm=[LX * 1e3, W * 1e3], stroke_mm=[XA * 1e3, XB * 1e3],
               common_zone_mm=[COMMON[0] * 1e3, COMMON[1] * 1e3])
    za = zone_for(+1)
    d_a, over = after_overflow(base / "A")
    keep = ~over
    da = {k: v[keep] for k, v in d_a.items()}
    m_a = json.loads((base / "A" / "meta.json").read_text())
    res["L1"] = dict(metrics(da, za, 0.0, GAP, [T_POW]), common=metrics(da, COMMON, 0.0, GAP, [T_POW]),
                     wall_min=m_a["wall_s"] / 60, n_grains=m_a["n_placed"],
                     pile_solid_mm2=float(np.sum(4 / 3 * np.pi * d_a["radius"][d_a["type"] == T_POW] ** 3) / W * 1e6),
                     overflow_solid_mm2=float(np.sum(4 / 3 * np.pi * d_a["radius"][over] ** 3) / W * 1e6))
    xc, pr = profile(da, [T_POW])
    res["L1"].update(far_edge(xc, pr, +1, za), profile_x_mm=[v * 1e3 for v in xc], profile_um=pr)
    if (base / "B" / "final.txt").exists():
        d_b = dem.read_dump(str(base / "B" / "final.txt"))
        pw = d_b["type"].astype(int) == T_POW
        offp = pw & (d_b["x"] < XA - 0.05e-3)
        db = {k: v[~offp] for k, v in d_b.items()}
        mv = moved_fraction(da, d_b)
        m_b = json.loads((base / "B" / "meta.json").read_text())
        f = np.loadtxt(base / "B" / "force.txt", comments="#", ndmin=2)
        res["L1_after_return"] = dict(
            metrics(db, za, 0.0, GAP, [T_POW]), common=metrics(db, COMMON, 0.0, GAP, [T_POW]),
            wall_min=m_b["wall_s"] / 60, **mv,
            pushed_off_solid_mm2=float(np.sum(4 / 3 * np.pi * d_b["radius"][offp] ** 3) / W * 1e6),
            drag_N_per_m_mean=float(-f[:, 2].mean() / W) if len(f) else None,
            lift_N_per_m_mean=float(-f[:, 3].mean() / W) if len(f) else None)
        xc, pr = profile(db, [T_POW])
        res["L1_after_return"].update(profile_um=pr)
    if (base / "Bs" / "final.txt").exists():
        d_bs = dem.read_dump(str(base / "Bs" / "final.txt"))
        pw = d_bs["type"].astype(int) == T_POW
        offp = pw & (d_bs["x"] < XA - 0.05e-3)
        dbs = {k: v[~offp] for k, v in d_bs.items()}
        res["L1_after_return_stepped"] = dict(
            metrics(dbs, za, 0.0, GAP, [T_POW]), **moved_fraction(da, d_bs),
            pushed_off_solid_mm2=float(np.sum(4 / 3 * np.pi * d_bs["radius"][offp] ** 3) / W * 1e6),
            wall_min=json.loads((base / "Bs" / "meta.json").read_text())["wall_s"] / 60)
        res["L1_after_return_stepped"]["profile_um"] = profile(dbs, [T_POW])[1]
    if (base / "B0" / "final.txt").exists():
        d_b0 = dem.read_dump(str(base / "B0" / "final.txt"))
        res["L1_after_hold"] = dict(metrics(d_b0, za, 0.0, GAP, [T_POW]), **moved_fraction(da, d_b0),
                                    wall_min=json.loads((base / "B0" / "meta.json").read_text())["wall_s"] / 60)
        res["L1_after_hold"]["profile_um"] = profile(d_b0, [T_POW])[1]
    res["L2"] = {}
    for cdir in sorted(WORK.glob(f"{name(pile, rep)}_*/C")):
        if not (cdir / "final.txt").exists():
            continue
        tag = cdir.parent.name[len(name(pile, rep)) + 1:]
        arm = tag.split("_")[0]
        direction = -1 if arm == "two" else +1
        d_c = dem.read_dump(str(cdir / "final.txt"))
        typ = d_c["type"].astype(int)
        x = d_c["x"]
        # the pile layer 2 leaves ahead of the cord goes to the overflow too
        over2 = (typ == T_POW2) & ((x > XB) if direction > 0 else (x < XA))
        dc = {k: v[~over2] for k, v in d_c.items()}
        zc = zone_for(direction)
        m_c = json.loads((cdir / "meta.json").read_text())
        f = np.loadtxt(cdir / "force.txt", comments="#", ndmin=2)
        s = np.abs(f[:, 1]) > 0.3e-3
        r2 = dict(arm=arm, direction=direction, zone_mm=[zc[0] * 1e3, zc[1] * 1e3],
                  layer2=metrics(dc, zc, GAP, 2 * GAP, [T_POW2]),
                  stack=metrics(dc, zc, 0.0, 2 * GAP, [T_POW, T_POW2]),
                  common_layer2=metrics(dc, COMMON, GAP, 2 * GAP, [T_POW2]),
                  common_stack=metrics(dc, COMMON, 0.0, 2 * GAP, [T_POW, T_POW2]),
                  layer1_under=metrics(dc, COMMON, 0.0, GAP, [T_POW]),
                  wall_min=m_c["wall_s"] / 60, rep2=m_c["rep2"],
                  drag_N_per_m_mean=float(direction * f[s, 2].mean() / W) if s.any() else None,
                  lift_N_per_m_mean=float(-f[s, 3].mean() / W) if s.any() else None)
        xc, pr2 = profile(dc, [T_POW2])
        _, pr12 = profile(dc, [T_POW, T_POW2])
        r2.update(far_edge(xc, pr2, direction, zc), profile_um=pr2, stack_profile_um=pr12)
        p2 = np.array(pr2)
        xa = np.array(xc)
        inz = (xa >= zc[0]) & (xa < zc[1])
        r2["layer2_profile_cv"] = float(p2[inz].std() / max(p2[inz].mean(), 1e-12))
        st = np.array(pr12)
        inc = (xa >= XA) & (xa < XB)
        r2["stack_cv_whole_stroke"] = float(st[inc].std() / max(st[inc].mean(), 1e-12))
        res["L2"][tag] = r2
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"dem_{name(pile, rep)}.json").write_text(json.dumps(res, indent=1, default=float))
    return res


# ------------------------------------------------------------------------------------------------------- driver
def drive(pile, reps):
    """A and B for the first replicate's layer 1, then every layer-2 run in parallel (one process each)."""
    rep = reps[0]
    t0 = time.time()
    if not (WORK / name(pile, rep) / "A" / "final.txt").exists():
        stage_a(pile, rep)
    if not (WORK / name(pile, rep) / "B" / "final.txt").exists():
        stage_b(pile, rep)
    procs = []
    for rep2 in reps:
        for arm in ("one", "two"):
            tag = arm if rep2 == rep else f"{arm}_{rep2}"
            if (WORK / name(pile, rep, tag) / "C" / "final.txt").exists():
                continue
            log = open(WORK / f"{name(pile, rep, tag)}.log", "w")
            procs.append(subprocess.Popen([sys.executable, __file__, "stage-c", "--pile", str(pile), "--rep", rep,
                                           "--arm", arm, "--rep2", rep2], stdout=log, stderr=subprocess.STDOUT))
    for p in procs:
        p.wait()
    post_case(pile, rep)
    print("done", pile, reps, "min", round((time.time() - t0) / 60, 1), flush=True)


# ------------------------------------------------------------------------------------------------------- table, figures
def table():
    import glob
    rows = [json.loads(pathlib.Path(f).read_text()) for f in sorted(glob.glob(str(OUT / "dem_p*.json")))]
    L = ["| Pile (mm² a unit width) | Run | Layer | Zone (mm) | Packing | Solid laid (µm) | Coverage | Holes > D50 | "
         "Sa (µm) | Far edge ÷ zone mean | Wall (min) |", "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]

    def row(pile, run, layer, zone, m, fe=None, wall=None):
        L.append(f"| {pile:g} | {run} | {layer} | {zone} | {m['packing']:.3f} | {m['solid_um']:.1f} | "
                 f"{m['coverage']:.0%} | {m['holes_D50']:.0%} | {m['Sa_um']:.1f} | "
                 f"{'' if fe is None else f'{fe:.2f}'} | {'' if wall is None else f'{wall:.0f}'} |")
    for r in rows:
        p = r["pile_mm2"]
        z1 = "%.1f-%.1f" % (XA * 1e3 + 1.2, XB * 1e3 - 0.6)
        zc = "%.1f-%.1f" % tuple(r["common_zone_mm"])
        row(p, "layer 1 (+X)", "1", z1, r["L1"], r["L1"]["far_edge_ratio"], r["L1"]["wall_min"])
        if "L1_after_hold" in r:
            row(p, "control: restarted, cord held still", "1", z1, r["L1_after_hold"], None, r["L1_after_hold"]["wall_min"])
        if "L1_after_return" in r:
            row(p, "after the return (one-sided, as FT-1 runs it)", "1", z1, r["L1_after_return"], None,
                r["L1_after_return"]["wall_min"])
        if "L1_after_return_stepped" in r:
            row(p, "after the return, plate stepped first", "1", z1, r["L1_after_return_stepped"], None,
                r["L1_after_return_stepped"]["wall_min"])
        for tag, r2 in sorted(r["L2"].items()):
            lab = {"one": "one-sided: return, step, +X", "ones": "one-sided, stepped first: step, return, +X",
                   "two": "two-sided: step, -X"}[r2["arm"]] + \
                  ("" if r2["rep2"] == r["rep"] else f", pile draw {r2['rep2']}")
            zz = "%.1f-%.1f" % tuple(r2["zone_mm"])
            row(p, lab, "2", zz, r2["layer2"], r2["far_edge_ratio"], r2["wall_min"])
            row(p, lab, "2", zc, r2["common_layer2"])
            row(p, lab, "1+2", zc, r2["common_stack"])
    (OUT / "table.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    summary(rows)
    figures(rows)


def summary(rows):
    """out/dem/summary.md: each arm's layer 2 and both layers, averaged over its pile draws (range in brackets)."""
    names = {"one": "one-sided, as FT-1 runs it", "ones": "one-sided, plate stepped before the return",
             "two": "two-sided"}
    before = {"one": "L1_after_return", "ones": "L1_after_return_stepped", "two": "L1"}

    def mr(vals, fmt, pct=False):
        v = np.array(vals, dtype=float)
        f = (lambda x: f"{x:.0%}") if pct else (lambda x: format(x, fmt))
        return f(v.mean()) if len(v) == 1 else f"{f(v.mean())} ({f(v.min())}-{f(v.max())})"
    L = ["| Pile (mm² a unit width) | Run | Pile draws | Layer 1 before layer 2: solid (µm) | Layer 2: solid (µm) | "
         "Layer 2: coverage | Layer 2: Sa (µm) | Layer 2: far edge ÷ zone | Both layers, x 3.8-6.2: solid (µm) | "
         "coverage | holes > D50 |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        for arm in ("one", "ones", "two"):
            rs = [r2 for r2 in r["L2"].values() if r2["arm"] == arm]
            if not rs:
                continue
            b1 = r.get(before[arm], {}).get("solid_um")
            L.append(f"| {r['pile_mm2']:g} | {names[arm]} | {len(rs)} | {'' if b1 is None else f'{b1:.1f}'} | "
                     f"{mr([x['layer2']['solid_um'] for x in rs], '.1f')} | "
                     f"{mr([x['layer2']['coverage'] for x in rs], '', pct=True)} | "
                     f"{mr([x['layer2']['Sa_um'] for x in rs], '.1f')} | {mr([x['far_edge_ratio'] for x in rs], '.2f')} | "
                     f"{mr([x['common_stack']['solid_um'] for x in rs], '.1f')} | "
                     f"{mr([x['common_stack']['coverage'] for x in rs], '', pct=True)} | "
                     f"{mr([x['common_stack']['holes_D50'] for x in rs], '', pct=True)} |")
    (OUT / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def figures(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, ink2, grid = "#191919", "#666666", "#e7e7e7"
    c_one, c_two, c_l1 = "#2a6fdb", "#e3743a", "#8a8a8a"
    for r in rows:
        if not r["L2"]:
            continue
        x = np.array(r["L1"]["profile_x_mm"])
        fig, ax = plt.subplots(3, 1, figsize=(10, 7.5), sharex=True)
        ax[0].step(x, r["L1"]["profile_um"], where="mid", color=c_l1, lw=1.4, label="layer 1, spread +X")
        if "L1_after_return" in r:
            ax[0].step(x, r["L1_after_return"]["profile_um"], where="mid", color=c_one, lw=1.0, ls="--",
                       label="layer 1 after the return stroke, as FT-1 runs it (cord at layer 1's height)")
        if "L1_after_return_stepped" in r:
            ax[0].step(x, r["L1_after_return_stepped"]["profile_um"], where="mid", color="#2b9e78", lw=1.0, ls=":",
                       label="layer 1 after the return with the plate stepped first")
        ax[0].set_ylabel("solid laid (µm)")
        for tag, r2 in sorted(r["L2"].items()):
            if r2["rep2"] != r["rep"]:
                continue
            col = {"one": c_one, "ones": "#2b9e78", "two": c_two}[r2["arm"]]
            lab = {"one": "one-sided as FT-1 runs it: return, step, layer 2 spread +X",
                   "ones": "one-sided, plate stepped before the return: layer 2 spread +X",
                   "two": "two-sided: step, layer 2 spread −X"}[r2["arm"]]
            ax[1].step(x, r2["profile_um"], where="mid", color=col, lw=1.4, label=lab)
            ax[2].step(x, r2["stack_profile_um"], where="mid", color=col, lw=1.4, label=lab.split(":")[0] + ", both layers")
        ax[1].set_ylabel("solid laid (µm)")
        ax[2].set_ylabel("solid, both layers (µm)")
        ax[2].set_xlabel("x along the strip (mm); strokes run between %.1f and %.1f mm" % (XA * 1e3, XB * 1e3))
        for a_ in ax:
            a_.axvspan(COMMON[0] * 1e3, COMMON[1] * 1e3, color="#f3f3f3", zorder=0)
            a_.axvline(XA * 1e3, color=ink2, lw=0.6, ls=":")
            a_.axvline(XB * 1e3, color=ink2, lw=0.6, ls=":")
            a_.legend(frameon=False, fontsize=8, loc="upper left")
            a_.spines[["top", "right"]].set_visible(False)
            a_.grid(True, axis="y", color=grid, lw=0.6)
            a_.tick_params(colors=ink2, labelsize=8)
        ax[0].set_title(f"Pile of {r['pile_mm2']:g} mm² a unit width, 40 µm layers, 3 mm silicone cord at 40 mm/s "
                        f"(PR 355's DEM). Gray band: the zone both directions measure.", fontsize=9, color=ink, loc="left")
        fig.tight_layout()
        fig.savefig(OUT / f"dem_profile_p{r['pile_mm2']:g}_{r['rep']}.png", dpi=120)
        plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["drive", "stage-a", "stage-b", "stage-b0", "stage-c", "post", "table"])
    ap.add_argument("--pile", type=float, default=1.0)
    ap.add_argument("--rep", default="a")
    ap.add_argument("--reps", nargs="+", default=["a"])
    ap.add_argument("--arm", choices=["one", "ones", "two"])
    ap.add_argument("--step-first", action="store_true")
    ap.add_argument("--rep2")
    a = ap.parse_args()
    if a.cmd == "drive":
        drive(a.pile, a.reps)
    elif a.cmd == "stage-a":
        stage_a(a.pile, a.rep)
    elif a.cmd == "stage-b":
        stage_b(a.pile, a.rep, a.step_first)
    elif a.cmd == "stage-b0":
        stage_b0(a.pile, a.rep)
    elif a.cmd == "stage-c":
        stage_c(a.pile, a.rep, a.arm, a.rep2)
    elif a.cmd == "post":
        print(json.dumps(post_case(a.pile, a.rep), indent=1, default=float)[:4000])
    else:
        table()
