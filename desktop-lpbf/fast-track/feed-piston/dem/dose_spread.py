#!/usr/bin/env python
"""The dose and the spread: a dose chamber rises by one dose, the cord sweeps that powder over the chamber's lip and
across the plate, against FT-1's hopper pile on the same strip (issue 422).

PR 355's spreading DEM as PR 425 runs it (analysis/powder/deposit/{dem,spread_dem}.py, dem_spread.py): LAMMPS
GRANULAR, JKR with a 1 mJ/m2 work of adhesion, Mindlin friction 0.5 (grain-grain) and 0.4 (steel), SDS rolling 0.2,
E softened to 1 MPa, AlSi10Mg at real size (20-75 um, D50 37 um), a 0.40 mm strip periodic across the cord, the 3 mm
silicone cord (rigid, silicone's 3 MPa, friction 0.6) with its clamp, 40 mm/s, the rough last layer (30 um bumps over
35 % of the plate, 10 um proud). What is new is the strip, drawn as a slice of a machine with a dose chamber:

    x (mm)  0 ---- 0.8 ========= 3.2 -- 3.7 ~~~~~~~~~~~~~~~~ 8.5 ---- 8.9 |pit
            deck   dose chamber      land  plate (4.8 mm)        land      overflow
    z: the deck and the chamber's lips at 0; the plate's floor 30 um lower (one layer); the cord's lowest point 10 um
    above the deck (the silicone's give: PR 355 held it 0.3 D50 off the floor), so the gap over the plate is 40 um,
    PR 355's cord_g40 and PR 425's layer 1.

  piston  The chamber holds the powder dem/chamber_fill.py left (loose, tapped or vibrated), its top leveled at the
          lips. The piston raises it by `delta`; the cord, parked 0.75 mm behind the chamber, sweeps the raised powder
          off the chamber, over the land and across the plate, and pushes what is left into the overflow.
  hopper  The same strip with solid deck where the chamber is: a loose pile of the same solid (the piston's nominal
          dose), packed by random addition in front of the cord where it parks (PR 425's pile_local, the shape PR 355
          gave the hopper's heap), swept the same way.

The dose factor DF is the industry's: the powder raised in a step over the layer's volume, at the chamber's packing.
The chamber is half the plate's length (2.4 against 4.8 mm), so delta = DF x 30 um x 2. DF 2 is delta 120 um.

Grains more than Z_FREEZE under the lips stay where they are (no time integration, no contacts among themselves):
the cord's shear reaches a few D50 below the lips, and this saves a quarter of the run.

Two more geometries:
  doses   (cases d_*) no plate: the chamber (1.6 mm long, 0.52 mm deep) and a land, then the pit. Three doses in a
          row on the same chamber, to see how much each step delivers and how that varies layer to layer.
  two     (case pl_df2_two) a second chamber, flush, between the plate's far land and the pit: what the first
          chamber's surplus leaves on the second chamber's top on its way to the overflow (a two-sided layout).
  replicates (cases *_r2, *_r3) the same strip with another slice of the fill column (0.2 mm deeper and tiled
          0.27 mm over for run 2, 0.1 mm deeper and 0.15 mm over for run 3) or another hopper pile, and another rough
          floor: run-to-run noise.
  land4   (case pl_df2_l4) the plate strip with FT-1's 4 mm land between the chamber and the plate instead of 0.5 mm:
          does the chamber's thin start on the plate go away when the heap has as far to travel as the hopper's?
  pile    (case h_df2_x12) the hopper's pile at 1.2 times the nominal dose, what a fresh chamber delivers: is the
          gap between the two feeds' first layers the feed or the dose?

    python dose_spread.py run --case pl_df2        # one case (~0.5-1 h on one core)
    python dose_spread.py queue pl_df2 h_df2 ...   # cases one after another
    python dose_spread.py post                     # out/dem/dose_spread.json, .md, figures
    python dose_spread.py video --case pl_df2      # out/dem/dose_spread_pl_df2.mp4 (side view)
One core a run (OMP_NUM_THREADS=1). LAMMPS 10 Dec 2025 (Ubuntu's lammps package: GRANULAR).
"""
import argparse
import json
import math
import os
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
DL = HERE.parents[2]                                           # .../desktop-lpbf
DEPOSIT = DL / "analysis" / "powder" / "deposit"
sys.path.insert(0, str(DEPOSIT))
sys.path.insert(0, str(DEPOSIT.parent))
sys.path.insert(0, str(HERE))
os.environ.setdefault("DEPOSIT_WORK", "/tmp/feed-piston-dem")
import dem  # noqa: E402
import spread_dem as sd  # noqa: E402
import dem_spread as ds  # noqa: E402
import chamber_fill as cf  # noqa: E402

OUT = HERE.parent / "out" / "dem"
WORK = pathlib.Path(os.environ["DEPOSIT_WORK"]) / "dose"

W = sd.W                                                       # 0.40 mm (PR 355)
ds.W = W
R = sd.R_CORD                                                  # 1.5 mm
V = sd.V                                                       # 40 mm/s
E = 1.0e6                                                      # PR 355 / PR 425's spreading modulus
GAMMA_W = 1.0
MU_R = 0.2
T_L = 30e-6                                                    # the plate sits one layer below the deck
C_CORD = 10e-6                                                 # cord's lowest point above the deck
T_BUMP = sd.T_BUMP                                             # 2
T_CH, T_PILE, T_CH2 = 1, 3, 4                                  # chamber grains, hopper pile, second chamber
ZONE_OFF = (1.2e-3, 0.6e-3)                                    # PR 355's measured zone offsets
SEEDS = (17, 8)                                                # PR 355's pile seeds (diameters, packing)
Z_FREEZE = -0.15e-3                                            # chamber grains under this stay put during a sweep

GEOM = {
    "plate": dict(x_c0=0.8e-3, x_c1=3.2e-3, x_p0=3.7e-3, x_p1=8.5e-3, x_ovf=8.9e-3, lx=9.6e-3, d_ch=0.35e-3),
    "doses": dict(x_c0=0.8e-3, x_c1=2.4e-3, x_p0=None, x_p1=None, x_ovf=3.2e-3, lx=4.0e-3, d_ch=0.52e-3),
    "two":   dict(x_c0=0.8e-3, x_c1=3.2e-3, x_p0=3.7e-3, x_p1=8.5e-3, x_ovf=11.8e-3, lx=12.4e-3, d_ch=0.35e-3,
                  x_b0=9.0e-3, x_b1=11.4e-3, d_ch2=0.12e-3),
    # FT-1's concept: a 4 mm land between the chamber's front lip and the plate (out/layout.md, out/cad/)
    "land4": dict(x_c0=0.8e-3, x_c1=3.2e-3, x_p0=7.2e-3, x_p1=12.0e-3, x_ovf=12.4e-3, lx=13.1e-3, d_ch=0.35e-3),
}
CASES = {
    "pl_df2": dict(feed="piston", fill="loose", df=2.0, geom="plate", frames=90),
    "pt_df2": dict(feed="piston", fill="tapped", df=2.0, geom="plate"),
    "pv_df2": dict(feed="piston", fill="vibrated", df=2.0, geom="plate"),
    "h_df2": dict(feed="hopper", fill="loose", df=2.0, geom="plate", frames=90),
    "pl_df1": dict(feed="piston", fill="loose", df=1.0, geom="plate"),
    "h_df1": dict(feed="hopper", fill="loose", df=1.0, geom="plate"),
    "pl_df2_two": dict(feed="piston", fill="loose", df=2.0, geom="two"),
    "d_loose": dict(feed="piston", fill="loose", df=2.0, geom="doses", doses=3),
    "d_tapped": dict(feed="piston", fill="tapped", df=2.0, geom="doses", doses=3),
    "pl_df2_l4": dict(feed="piston", fill="loose", df=2.0, geom="land4"),
    # second runs of the loose and tapped chambers: is the tapped chamber's denser layer more than run-to-run noise?
    "pl_df2_r2": dict(feed="piston", fill="loose", df=2.0, geom="plate", rep=2),
    "pt_df2_r2": dict(feed="piston", fill="tapped", df=2.0, geom="plate", rep=2),
    "h_df2_r2": dict(feed="hopper", fill="loose", df=2.0, geom="plate", rep=2),
    # the hopper's pile at what a fresh chamber delivers (1.2 times the nominal): is the gap feed or dose?
    "h_df2_x12": dict(feed="hopper", fill="loose", df=2.0, geom="plate", pile=1.2),
    # third runs (and a second of the bigger pile), so that each condition has three
    "pt_df2_r3": dict(feed="piston", fill="tapped", df=2.0, geom="plate", rep=3),
    "h_df2_r3": dict(feed="hopper", fill="loose", df=2.0, geom="plate", rep=3),
    "h_df2_x12_r2": dict(feed="hopper", fill="loose", df=2.0, geom="plate", pile=1.2, rep=2),
    "pl_df2_l4_r2": dict(feed="piston", fill="loose", df=2.0, geom="land4", rep=2),
}
REP_CUT = {1: 0.0, 2: 0.2e-3, 3: 0.1e-3}                      # a replicate's slice of the fill: this much deeper


def delta_for(df):
    g = GEOM["plate"]
    return df * T_L * (g["x_p1"] - g["x_p0"]) / (g["x_c1"] - g["x_c0"])


# ------------------------------------------------------------------------------------------------------- set-up
def chamber_grains(fill, x0, x1, depth, seed_shift=0, cut_extra=0.0):
    """The chamber's powder from dem/chamber_fill.py's settled column (0.4 x 0.4 mm, periodic in x and y), tiled
    along x to fill [x0, x1] and cut `depth` deep from 3 D50 under its surface, top leveled at z = 0. Grains that
    would overlap the chamber's walls or the piston are dropped."""
    d = dem.read_dump(str(cf.WORK / fill / "settled.txt"))
    top = cf.surface_height(d)
    h_cut = top - 3 * dem.D50_V - cut_extra                     # cut_extra: a replicate takes a deeper slice
    z, r = d["z"], d["radius"]
    keep = (z <= h_cut) & (z - r >= h_cut - depth)
    if h_cut - depth < 3 * dem.D50_V:
        raise SystemExit(f"{fill}: column too short for a {depth * 1e3:.2f} mm chamber")
    xs, ys, zs, rs = (d["x"][keep] + seed_shift * 0.137e-3) % cf.L, d["y"][keep] % cf.L, z[keep] - h_cut, r[keep]
    n_t = int(round((x1 - x0) / cf.L))
    P, Rr = [], []
    for k in range(n_t + 1):
        xx = x0 + xs + k * cf.L
        ok = (xx - rs >= x0) & (xx + rs <= x1)
        P.append(np.c_[xx[ok], ys[ok], zs[ok]])
        Rr.append(rs[ok])
    return np.vstack(P), np.concatenate(Rr), dict(top_mm=top * 1e3, h_cut_mm=h_cut * 1e3,
                                                  packing_core=cf.core(d)[0])


def plate_bumps(x0, x1, seed=1):
    """PR 355's rough last layer (30 um bumps, 35 % cover, 10 um proud) on the plate between x0 and x1."""
    rng = np.random.default_rng(seed)
    rb = sd.D_BUMP / 2
    rc = math.sqrt(rb ** 2 - sd.Z_BUMP ** 2)
    target = int(sd.COVER * (x1 - x0) * W / (math.pi * rc ** 2))
    pts, tries = [], 0
    while len(pts) < target and tries < 400000:
        tries += 1
        x, y = rng.uniform(x0 + rb, x1 - rb), rng.uniform(0, W)
        ok = True
        for (px, py) in (pts[-400:] if len(pts) > 400 else pts):
            dy = abs(py - y)
            dy = min(dy, W - dy)
            if (px - x) ** 2 + dy ** 2 < (2 * rb) ** 2:
                ok = False
                break
        if ok:
            pts.append((x, y))
    return np.array(pts)


def hopper_pile(solid_m2, x_cord, seeds=SEEDS):
    """PR 425's pile_local: a loose pile packed by random addition in front of the cord, with `solid_m2` of solid a
    unit width (drawn to the PSD until it holds that much)."""
    a = solid_m2 / 0.40                                        # its bulk section at ~0.40 solids (PR 355's heaps)
    h = math.sqrt(a / 1.2)
    lp = 1.2 * h * 1.4
    x_front = math.sqrt(max(R ** 2 - (R - h) ** 2, 0)) if h < R else R
    x0p = max(x_front, 0.15e-3) + 0.03e-3
    vbar = dem.mean_volume(1.0)
    n = int(solid_m2 * W / vbar * 1.5) + 50
    dd = dem.sample_diameters(n, 1.0, seed=seeds[0])           # drawn by number, in random order
    k = int(np.searchsorted(np.cumsum(np.pi / 6 * dd ** 3) / W, solid_m2)) + 1
    dd = dd[:k]                                                 # a random prefix that holds the solid: an unbiased PSD
    z0 = 15e-6 + C_CORD

    def inside(x, y, z, r):
        if math.hypot(x, z - (C_CORD + R)) < R + r:
            return False
        return z - r > z0

    pos, dia = dem.rsa_pack(inside, (0.02e-3, x0p + 2.2 * lp, 0.0, W, z0, z0 + 1.2 * h + 0.2e-3), dd, seed=seeds[1],
                            tries=200, periodic_y=(0.0, W))
    p = pos.copy()
    p[:, 0] = x_cord + pos[:, 0]
    return p, dia, dict(h_pile=h, l_pile=lp, n_placed=len(p), solid_mm2=float(np.sum(np.pi / 6 * dia ** 3) / W * 1e6))


def write_data(path, rows, box):
    with open(path, "w") as f:
        f.write("feed-piston dose and spread DEM (issue 422)\n\n%d atoms\n4 atom types\n\n" % len(rows))
        f.write("%.9e %.9e xlo xhi\n%.9e %.9e ylo yhi\n%.9e %.9e zlo zhi\n\nAtoms # sphere\n\n" % tuple(box))
        for (i, t, d, x, y, z) in rows:
            f.write("%d %d %.6e %.1f %.9e %.9e %.9e\n" % (int(i), int(t), d, dem.RHO, x, y % W, z))


def lammps_input(g, x_cord, z_piston, z_piston2, moves, settle, rest, n_frames, hopper):
    dt = dem.timestep(E, 1.0, 0.20)
    gw = GAMMA_W * 1e-3
    m = dem.model(E=E, gamma_w=gw, mu=dem.MU_PP, mu_r=MU_R, l=1.0)
    mw = dem.model(E=E, gamma_w=gw, mu=dem.MU_PW, mu_r=MU_R, l=1.0)
    mc = dem.model(E=3.0e6, gamma_w=gw, mu=0.6, mu_r=MU_R, l=1.0)       # silicone (PR 355)
    zlo = -1.0
    yl, yh = -1e-3, W + 1e-3
    L_ = []
    A = L_.append
    A("units si\natom_style sphere\natom_modify map array\nboundary f p f\nnewton off\ncomm_modify vel yes")
    A("read_data init.data")
    A(f"group bump type {T_BUMP}\ngroup powder type {T_CH} {T_PILE} {T_CH2}")
    # grains deep in a chamber stay put: no integration, no contacts among themselves
    A(f"region deepr block {g['x_c0'] - 0.1e-3:.6e} {g['x_c1'] + 0.1e-3:.6e} {yl} {yh} {zlo} {Z_FREEZE:.6e} side in")
    if "x_b0" in g:
        A(f"region deepr2 block {g['x_b0'] - 0.1e-3:.6e} {g['x_b1'] + 0.1e-3:.6e} {yl} {yh} {zlo} {Z_FREEZE:.6e} side in")
        A("region deepu union 2 deepr deepr2")
        A("group deep0 region deepu")
    else:
        A("group deep0 region deepr")
    A("group deep intersect deep0 powder")
    A("group active subtract powder deep")
    A(f"pair_style granular\npair_coeff * * {m}")
    A(f"neigh_modify exclude type {T_BUMP} {T_BUMP}")
    A("neigh_modify exclude group deep deep")
    A("neigh_modify exclude group deep bump")
    t, terms = settle, []
    for (v, dur) in moves:
        te = t + dur
        terms.append(f"({v:.6e})*((time-{t:.6e})*(time>{t:.6e})*(time<{te:.6e})+({dur:.6e})*(time>={te:.6e}))")
        t += dur
    A("variable fsx equal " + ("+".join(terms) if terms else "0.0"))
    A(f"region tool cylinder y {x_cord:.6e} {C_CORD + R:.6e} {R:.6e} {yl} {yh} side out move v_fsx NULL NULL units box")
    A(f"fix ftool active wall/gran/region granular {mc} region tool contacts")
    A(f"region clampr block {x_cord - 2.0e-3:.6e} {x_cord + 2.0e-3:.6e} {yl} {yh} {C_CORD + 3.0e-3:.6e} 1 side out "
      f"move v_fsx NULL NULL units box")
    A(f"fix fclamp active wall/gran/region granular {mw} region clampr contacts")
    # the deck, the chamber's walls, the plate one layer down, the lands; the pit past x_ovf has no floor
    blocks = []
    if hopper:
        blocks.append(("deckA", -1e-3, g["x_p0"] if g["x_p0"] else g["x_ovf"], 0.0))
    else:
        blocks.append(("deckA", -1e-3, g["x_c0"], 0.0))
        blocks.append(("piston", g["x_c0"], g["x_c1"], z_piston))
        blocks.append(("deckB", g["x_c1"], g["x_p0"] if g["x_p0"] else g["x_ovf"], 0.0))
    if g["x_p0"]:
        blocks.append(("plate", g["x_p0"], g["x_p1"], -T_L))
        if "x_b0" in g:
            blocks.append(("deckC", g["x_p1"], g["x_b0"], 0.0))
            blocks.append(("piston2", g["x_b0"], g["x_b1"], z_piston2))
            blocks.append(("deckD", g["x_b1"], g["x_ovf"], 0.0))
        else:
            blocks.append(("deckC", g["x_p1"], g["x_ovf"], 0.0))
    for (nm, a, b, ztop) in blocks:
        A(f"region {nm} block {a:.6e} {b:.6e} {yl} {yh} {zlo} {ztop:.6e} side out")
        A(f"fix w_{nm} active wall/gran/region granular {mw} region {nm}")
    A(f"fix xw active wall/gran granular {mw} xplane 0.0 {g['lx']:.6e}")
    A("fix gr active gravity 9.81 vector 0 0 -1")
    A("fix nve active nve/sphere")
    A(f"neighbor {0.3 * dem.D50_V:.4e} bin\nneigh_modify delay 0 every 1 check yes")
    A(f"timestep {dt:.6e}")
    A("compute cf0 active reduce sum f_ftool[2] f_ftool[4] f_ftool[1]")
    A("compute cf1 active reduce sum f_fclamp[2] f_fclamp[4] f_fclamp[1]")
    A("variable fxs equal c_cf0[1]+c_cf1[1]\nvariable fzs equal c_cf0[2]+c_cf1[2]\nvariable ncs equal c_cf0[3]+c_cf1[3]")
    A("compute ke active ke")
    A("thermo_style custom step time atoms c_ke v_fsx v_fxs v_fzs v_ncs")
    A(f"thermo {int(0.005 / dt)}\nthermo_modify lost ignore norm no flush yes")
    A(f"run {int(settle / dt)}")
    A("write_dump all custom pre.txt id type x y z radius modify sort id")
    A("fix fav powder ave/time 10 100 1000 v_fsx v_fxs v_fzs v_ncs file force.txt")
    n_mv = int(sum(d for _, d in moves) / dt)
    A(f"dump d1 all custom {max(1, n_mv // n_frames)} dump/d.*.txt id type x y z radius")
    A("dump_modify d1 sort id")
    A(f"run {n_mv}")
    A("undump d1\nunfix fav")
    A(f"run {int(rest / dt)}")
    A("write_dump all custom final.txt id type x y z radius vx vy vz modify sort id")
    return "\n".join(L_) + "\n", dt, n_mv


def box_for(g, h=0.6e-3):
    zlo = -(g["d_ch"] + 0.25e-3)
    return (0.0, g["lx"], 0.0, W, zlo, max(2.6e-3, 3 * h + 1.2e-3))


def run_lammps_stage(cdir, rows, g, x_cord, z_p, z_p2, moves, settle, rest, frames, hopper, meta):
    cdir = pathlib.Path(dem.fresh(str(cdir)))
    (cdir / "dump").mkdir()
    write_data(cdir / "init.data", rows, box_for(g, meta.get("h_pile", 0.3e-3)))
    txt, dt, n_mv = lammps_input(g, x_cord, z_p, z_p2, moves, settle, rest, frames, hopper)
    (cdir / "in.lmp").write_text(txt)
    meta = dict(meta, dt=dt, n_move=n_mv, x_cord=x_cord, z_piston=z_p, z_piston2=z_p2, moves=moves, settle=settle,
                n_atoms=len(rows), geom=g)
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1, default=float))
    print(cdir, "atoms", len(rows), "steps", n_mv, flush=True)
    rc, wall = dem.run_lammps(str(cdir))
    meta.update(rc=rc, wall_s=wall)
    (cdir / "meta.json").write_text(json.dumps(meta, indent=1, default=float))
    print(cdir, "rc", rc, "min", round(wall / 60, 1), flush=True)
    if rc != 0:
        raise SystemExit(f"{cdir}: LAMMPS returned {rc}")
    return cdir


def run_case(name):
    c = CASES[name]
    g = GEOM[c["geom"]]
    delta = delta_for(c["df"])
    hopper = c["feed"] == "hopper"
    x_start = g["x_c0"] - 0.75e-3                              # the cord's front clears the raised slab
    x_end = g["x_ovf"] + 0.2e-3
    frames = c.get("frames", 30)
    rows = []
    meta = dict(case=name, **{k: v for k, v in c.items()}, delta_um=delta * 1e6, x_start=x_start, x_end=x_end)
    if g["x_p0"]:
        b = plate_bumps(g["x_p0"], g["x_p1"], seed=c.get("rep", 1))
        rows += [(0, T_BUMP, sd.D_BUMP, bx, by, -T_L + sd.Z_BUMP) for (bx, by) in b]
        meta["n_bumps"] = len(b)
    if "x_b0" in g:                                            # the second chamber, flush with the deck
        p2, r2, _ = chamber_grains(c["fill"], g["x_b0"], g["x_b1"], g["d_ch2"], seed_shift=1)
        rows += [(0, T_CH2, 2 * ri, *pi) for pi, ri in zip(p2, r2)]
    z_p2 = -g.get("d_ch2", 0.0)
    if hopper:
        # the piston's nominal dose at this fill's packing, as a loose pile in front of the cord
        pc, rc_, info = chamber_grains(c["fill"], g["x_c0"], g["x_c1"], g["d_ch"])
        solid = info["packing_core"] * delta * (g["x_c1"] - g["x_c0"]) * c.get("pile", 1.0)
        rep = c.get("rep", 1)                                   # a replicate: another pile and other bumps
        p, dia, pinfo = hopper_pile(solid, x_start, seeds=(SEEDS[0] + 100 * (rep - 1), SEEDS[1] + 100 * (rep - 1)))
        rows += [(0, T_PILE, di, *pi) for pi, di in zip(p, dia)]
        meta.update(pinfo, chamber_packing=info["packing_core"], target_solid_mm2=solid * 1e6)
        settle = 0.020                                         # the loose pile falls <= 0.9 mm and settles
        z_p = 0.0
    else:
        rep = c.get("rep", 1)                                   # a replicate: another slice and tiling, other bumps
        pc, rc_, info = chamber_grains(c["fill"], g["x_c0"], g["x_c1"], g["d_ch"], seed_shift=2 * (rep - 1),
                                       cut_extra=REP_CUT[rep])
        pc = pc.copy()
        pc[:, 2] += delta                                      # the first step
        rows += [(0, T_CH, 2 * ri, *pi) for pi, ri in zip(pc, rc_)]
        meta.update(info, n_chamber=len(pc))
        settle = 0.004
        z_p = -g["d_ch"] + delta
    rows = [(i + 1, *r_[1:]) for i, r_ in enumerate(rows)]
    moves = [(V, (x_end - x_start) / V)]
    n_doses = c.get("doses", 1)
    base = WORK / name
    cdir = run_lammps_stage(base / "s1", rows, g, x_start, z_p, z_p2, moves, settle, 0.004, frames, hopper, meta)
    for k in range(2, n_doses + 1):                            # the next step on the same chamber (no plate)
        d = dem.read_dump(str(cdir / "final.txt"))
        typ = d["type"].astype(int)
        inch = (d["x"] >= g["x_c0"]) & (d["x"] <= g["x_c1"]) & (typ == T_CH)
        keep = d["x"] < g["x_ovf"]                              # what reached the pit is gone
        z = d["z"] + np.where(inch, delta, 0.0)
        rows = [(int(d["id"][i]), int(typ[i]), 2 * d["radius"][i], d["x"][i], d["y"][i], z[i])
                for i in np.flatnonzero(keep)]
        z_p += delta
        cdir = run_lammps_stage(base / f"s{k}", rows, g, x_start, z_p, z_p2, moves, 0.004, 0.004, 12, hopper,
                                dict(meta, dose=k))
    post_case(name)


# ------------------------------------------------------------------------------------------------------- metrics
def zone(g):
    return g["x_p0"] + ZONE_OFF[0], g["x_p1"] - ZONE_OFF[1]


def layer_metrics(d, g, types, px=2.5e-6):
    """PR 425's metrics over the plate's measured zone: packing in the 40 um gap (plate floor to the cord's lowest
    point), solid laid, coverage, holes wider than D50, Sa of the top surface (powder and bumps)."""
    x0, x1 = zone(g)
    typ = d["type"].astype(int)
    x, y, z, r = d["x"], d["y"] % W, d["z"], d["radius"]
    volp = 4 / 3 * np.pi * r ** 3
    inx = (x >= x0) & (x < x1)
    area = (x1 - x0) * W
    powd = np.isin(typ, (T_CH, T_PILE, T_CH2))
    lay = np.isin(typ, types) & (z < C_CORD + 2 * dem.D50_V)
    bump = typ == T_BUMP
    z_lo, z_hi = -T_L, C_CORD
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
    sel = (powd & (z < C_CORD + 2 * dem.D50_V)) | bump
    hm_all = ds.height_map(x[sel], y[sel], z[sel], r[sel], x0, x1, px)
    top = np.where(np.isfinite(hm_all), hm_all, -T_L)
    top = np.maximum(top, -T_L)
    sa = float(np.mean(np.abs(top - top.mean())))
    return dict(packing=phi, solid_um=h_solid * 1e6, coverage=float(cov.mean()), holes_D50=holes, Sa_um=sa * 1e6)


def subzones(d, g, types, n=6):
    """Within-run spread: layer_metrics over n equal pieces of the measured zone; mean and standard error (the pieces
    are neighbors, so this understates the run-to-run spread; the *_r2 cases measure that)."""
    global zone
    z0, z1 = zone(g)
    edges = np.linspace(z0, z1, n + 1)
    orig, rows = zone, []
    try:
        for a, b in zip(edges[:-1], edges[1:]):
            zone = (lambda g_, a=a, b=b: (a, b))
            m = layer_metrics(d, g, types)
            rows.append([m["packing"], m["coverage"], m["holes_D50"], m["solid_um"]])
    finally:
        zone = orig
    r = np.array(rows)
    se = r.std(0, ddof=1) / np.sqrt(n)
    keys = ("packing", "coverage", "holes_D50", "solid_um")
    return {**{f"{k}_mean": float(v) for k, v in zip(keys, r.mean(0))}, **{f"{k}_se": float(v) for k, v in zip(keys, se)},
            "packing_pieces": r[:, 0].tolist(), "n": n}


def profile(d, g, types, dx=0.1e-3):
    typ = d["type"].astype(int)
    sel = np.isin(typ, types) & (d["z"] < C_CORD + 2 * dem.D50_V)
    x, r = d["x"][sel], d["radius"][sel]
    edges = np.arange(g["x_p0"], g["x_p1"] + 1e-12, dx)
    h, _ = np.histogram(x, bins=edges, weights=4 / 3 * np.pi * r ** 3)
    return (edges[:-1] + dx / 2), h / (dx * W) * 1e6


def heap_state(dfr, x_cord, types):
    """The heap ahead of the cord in one frame: its solid (mm2 a unit width), its envelope (mm2, from the top-surface
    height map over the deck) and so its bulk packing."""
    typ = dfr["type"].astype(int)
    x, y, z, r = dfr["x"], dfr["y"] % W, dfr["z"], dfr["radius"]
    sel = np.isin(typ, types) & (x > x_cord) & (x < x_cord + 3.5e-3) & (z > C_CORD + 0.5 * dem.D50_V)
    if sel.sum() < 30:
        return None
    x0, x1 = x_cord, x_cord + 3.5e-3
    hm = ds.height_map(x[sel], y[sel], z[sel], r[sel], x0, x1, 5e-6)
    hgt = np.where(np.isfinite(hm), np.maximum(hm - C_CORD, 0.0), 0.0)
    env = float(hgt.mean() * (x1 - x0))                         # m2 a unit width
    # remove the cord's own volume under its surface from the envelope: the heap leans on the cord's front
    solid = float(np.sum(ds.cap_volume(r[sel], z[sel], C_CORD, 1.0)) / W)
    return dict(solid_mm2=solid * 1e6, envelope_mm2=env * 1e6, packing=solid / max(env, 1e-18),
                height_mm=float(np.percentile(np.where(np.isfinite(hm), hm, 0), 99) * 1e3))


def post_case(name):
    c = CASES[name]
    g = GEOM[c["geom"]]
    base = WORK / name
    res = dict(case=name, **c, delta_um=delta_for(c["df"]) * 1e6)
    stages = sorted(base.glob("s*/final.txt"), key=lambda p: int(p.parent.name[1:]))
    doses = []
    for f in stages:
        sdir = f.parent
        m = json.loads((sdir / "meta.json").read_text())
        pre = dem.read_dump(str(sdir / "pre.txt"))
        fin = dem.read_dump(str(f))
        tp = pre["type"].astype(int)
        vol_pre = 4 / 3 * np.pi * pre["radius"] ** 3
        row = dict(stage=sdir.name, wall_min=m["wall_s"] / 60, n_atoms=m["n_atoms"])
        if c["feed"] == "piston":
            inch = (tp == T_CH) & (pre["x"] >= g["x_c0"]) & (pre["x"] <= g["x_c1"])
            above = float(np.sum(ds.cap_volume(pre["radius"][inch], pre["z"][inch], 0.0, 1.0)) / W)
            fin_id = {int(i): k for k, i in enumerate(fin["id"])}
            left = np.zeros(len(pre["id"]), bool)
            for k_, i in enumerate(pre["id"]):
                j = fin_id.get(int(i))
                left[k_] = (j is None) or (fin["x"][j] > g["x_c1"])
            deliv = float(np.sum(vol_pre[inch & left]) / W)
            from_below = float(np.sum(vol_pre[inch & left & (pre["z"] < 0.0)]) / W)
            tf = fin["type"].astype(int)
            inf = (tf == T_CH) & (fin["x"] >= g["x_c0"]) & (fin["x"] <= g["x_c1"])
            above_after = float(np.sum(ds.cap_volume(fin["radius"][inf], fin["z"][inf], 0.0, 1.0)) / W)
            hm = ds.height_map(fin["x"][inf], fin["y"][inf] % W, fin["z"][inf], fin["radius"][inf],
                               g["x_c0"] + 0.1e-3, g["x_c1"] - 0.1e-3, 5e-6)
            topc = np.where(np.isfinite(hm), hm, np.nan)
            row.update(nominal_solid_mm2=above * 1e6, delivered_solid_mm2=deliv * 1e6,
                       delivered_mg_per_mm=deliv * 1e6 * dem.RHO * 1e-3,   # mm2 x 2.68 mg/mm3 = mg per mm of width
                       pickup=deliv / max(above, 1e-18), from_below_lip_solid_mm2=from_below * 1e6,
                       left_above_lip_solid_mm2=above_after * 1e6,
                       chamber_top_mean_um=float(np.nanmean(topc) * 1e6),
                       chamber_top_sa_um=float(np.nanmean(np.abs(topc - np.nanmean(topc))) * 1e6),
                       slab_packing=above / max(m["delta_um"] * 1e-6 * (g["x_c1"] - g["x_c0"]), 1e-18))
        elif "solid_mm2" in m:                                  # the hopper: its pile is the dose, all of it moved
            row.update(pile_solid_mm2=m["solid_mm2"], delivered_solid_mm2=m["solid_mm2"],
                       delivered_mg_per_mm=m["solid_mm2"] * dem.RHO * 1e-3)
        doses.append(row)
    res["doses"] = doses
    # the layer on the plate and the heap on its way (first stage)
    s1 = base / "s1"
    if g["x_p0"] and (s1 / "final.txt").exists():
        fin = dem.read_dump(str(s1 / "final.txt"))
        types = (T_PILE,) if c["feed"] == "hopper" else (T_CH,)
        res["layer"] = layer_metrics(fin, g, types)
        res["layer"]["subzones"] = subzones(fin, g, types)
        xc, pr = profile(fin, g, types)
        z0, z1 = zone(g)
        inz = (xc >= z0) & (xc < z1)
        end = (xc >= g["x_p1"] - 0.6e-3)
        res["layer"].update(profile_x_mm=(xc * 1e3).tolist(), profile_um=pr.tolist(),
                            cv_zone=float(pr[inz].std() / max(pr[inz].mean(), 1e-12)),
                            cv_plate=float(pr.std() / max(pr.mean(), 1e-12)),
                            far_edge_ratio=float(pr[end].mean() / max(pr[inz].mean(), 1e-12)),
                            first_mm_ratio=float(pr[xc < g["x_p0"] + 1e-3].mean() / max(pr[inz].mean(), 1e-12)))
        m = json.loads((s1 / "meta.json").read_text())
        frames = sorted((s1 / "dump").glob("d.*.txt"), key=lambda p: int(p.name.split(".")[1]))
        heap = []
        for fr in frames[:: max(1, len(frames) // 30)]:
            step = int(fr.name.split(".")[1])
            t = step * m["dt"] - m["settle"]
            xcd = m["x_cord"] + V * max(t, 0.0)
            hs = heap_state(dem.read_dump(str(fr)), xcd, types)
            if hs:
                heap.append(dict(t_ms=t * 1e3, x_cord_mm=xcd * 1e3, **hs))
        res["heap"] = heap
        f = np.loadtxt(s1 / "force.txt", comments="#", ndmin=2)
        if len(f):
            on = np.abs(f[:, 1]) > 0.2e-3
            res["cord_drag_N_per_m"] = float(-f[on, 2].mean() / W) if on.any() else None
            res["cord_lift_N_per_m"] = float(-f[on, 3].mean() / W) if on.any() else None
        if "x_b0" in g:                                         # what the surplus left on the second chamber's top
            t2 = fin["type"].astype(int)
            onb = (fin["x"] >= g["x_b0"]) & (fin["x"] <= g["x_b1"])
            extra = (t2 == T_CH) & onb
            res["second_chamber"] = dict(
                left_on_top_solid_mm2=float(np.sum(4 / 3 * np.pi * fin["radius"][extra] ** 3) / W * 1e6),
                left_on_top_um=float(np.sum(4 / 3 * np.pi * fin["radius"][extra] ** 3) / W / (g["x_b1"] - g["x_b0"]) * 1e6),
                its_grains_moved=None)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"dose_{name}.json").write_text(json.dumps(res, indent=1, default=float))
    return res


# ------------------------------------------------------------------------------------------------------- tables
def post():
    rows = {}
    for f in sorted(OUT.glob("dose_*.json")):
        r = json.loads(f.read_text())
        rows[r["case"]] = r
    L_ = ["| Case | Feed | Fill | DF | delta (um) | Dose delivered (mg/mm) | Pickup | Layer packing | Solid laid (um) | "
          "Coverage | Holes > D50 | Sa (um) | CV in zone | First mm / zone | Far edge / zone | Heap packing on the plate | "
          "Wall (min) |",
          "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, r in rows.items():
        if "layer" not in r:
            continue
        lay = r["layer"]
        d0 = r["doses"][0] if r["doses"] else {}
        hp = [h["packing"] for h in r.get("heap", []) if h["x_cord_mm"] > GEOM[r["geom"]]["x_p0"] * 1e3 - 0.5]
        L_.append(f"| {name} | {r['feed']} | {r['fill']} | {r['df']:g} | {r['delta_um']:.0f} | "
                  f"{d0.get('delivered_mg_per_mm', float('nan')):.3f} | "
                  f"{('%.2f' % d0['pickup']) if 'pickup' in d0 else 'pile'} | "
                  f"{lay['packing']:.3f} | {lay['solid_um']:.1f} | {lay['coverage']:.0%} | {lay['holes_D50']:.0%} | "
                  f"{lay['Sa_um']:.1f} | {lay['cv_zone']:.2f} | {lay['first_mm_ratio']:.2f} | "
                  f"{lay['far_edge_ratio']:.2f} | "
                  f"{(np.mean(hp) if hp else float('nan')):.2f} | {sum(x['wall_min'] for x in r['doses']):.0f} |")
    # across runs: the same condition run more than once (another slice of the fill, pile or rough floor; pl_df2_two's
    # plate sees the same chamber as pl_df2 with a different far end, so it counts as a run of the loose chamber)
    groups = {"chamber, loose fill, DF 2": ("pl_df2", "pl_df2_r2", "pl_df2_two"),
              "chamber, tapped fill, DF 2": ("pt_df2", "pt_df2_r2", "pt_df2_r3"),
              "hopper, DF 2": ("h_df2", "h_df2_r2", "h_df2_r3"),
              "hopper, pile 1.2 times, DF 2": ("h_df2_x12", "h_df2_x12_r2"),
              "chamber, vibrated fill, DF 2": ("pv_df2",),
              "chamber, loose fill, FT-1's 4 mm land, DF 2": ("pl_df2_l4", "pl_df2_l4_r2")}
    L_ += ["", "Across runs (mean, and the range in brackets):", "",
           "| Condition | Runs | Layer packing | Coverage | Holes > D50 | Solid laid (um) | Dose delivered (mg/mm) | "
           "Solid laid per dose (um per mg/mm) |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    for gname, members in groups.items():
        rs = [rows[m] for m in members if m in rows and "layer" in rows[m]]
        if not rs:
            continue

        def cell(vals, fmt):
            v = np.array(vals, float)
            spread = len(v) > 1 and fmt % v.min() != fmt % v.max()
            return (fmt % v.mean()) + (f" ({fmt % v.min()}–{fmt % v.max()})" if spread else "")
        lay = [r_["layer"] for r_ in rs]
        dose = [r_["doses"][0].get("delivered_mg_per_mm", float("nan")) for r_ in rs]
        L_.append(f"| {gname} | {', '.join(r_['case'] for r_ in rs)} | {cell([x['packing'] for x in lay], '%.3f')} | "
                  f"{cell([100 * x['coverage'] for x in lay], '%.0f')} % | {cell([100 * x['holes_D50'] for x in lay], '%.0f')} % | "
                  f"{cell([x['solid_um'] for x in lay], '%.1f')} | {cell(dose, '%.3f')} | "
                  f"{cell([x['solid_um'] / d_ for x, d_ in zip(lay, dose)], '%.1f')} |")
    L_ += ["", "Within-run spread (mean ± standard error over six 0.5 mm pieces of the zone):", "",
           "| Case | Packing | Coverage | Holes > D50 | Solid laid (um) |", "|---|---:|---:|---:|---:|"]
    for name, r in rows.items():
        sz = r.get("layer", {}).get("subzones")
        if sz:
            L_.append(f"| {name} | {sz['packing_mean']:.3f} ± {sz['packing_se']:.3f} | "
                      f"{sz['coverage_mean']:.0%} ± {sz['coverage_se']:.0%} | {sz['holes_D50_mean']:.0%} ± "
                      f"{sz['holes_D50_se']:.0%} | {sz['solid_um_mean']:.1f} ± {sz['solid_um_se']:.1f} |")
    L_ += ["", "| Case | Dose | delta (um) | Raised solid (mm² a mm) | Delivered (mm² a mm) | mg per mm of width | "
           "Pickup | From below the lip (mm²) | Left above the lip (mm²) | Chamber top after: mean (um), Sa (um) |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for name, r in rows.items():
        for k, d in enumerate(r["doses"]):
            if "nominal_solid_mm2" not in d:
                continue
            L_.append(f"| {name} | {k + 1} | {r['delta_um']:.0f} | {d['nominal_solid_mm2']:.4f} | "
                      f"{d['delivered_solid_mm2']:.4f} | {d['delivered_mg_per_mm']:.3f} | {d['pickup']:.2f} | "
                      f"{d['from_below_lip_solid_mm2']:.4f} | {d['left_above_lip_solid_mm2']:.4f} | "
                      f"{d['chamber_top_mean_um']:.1f}, {d['chamber_top_sa_um']:.1f} |")
    L_ += ["", "Dose delivered: solid that left the chamber over its front lip, per mm of the strip's width (the hopper: its "
           "whole pile). Pickup: that over the solid the step raised above the lips. Layer metrics in the measured zone "
           "(PR 355's offsets from the plate's ends): packing in the 40 µm gap, solid laid as an equivalent thickness, "
           "coverage of the plate on a 10 µm grid, holes wider than D50, Sa of the top surface, CV of the solid laid "
           "along x. First mm and far edge: the solid laid in the plate's first mm and last 0.6 mm over the zone's mean. "
           "Heap packing: solid over the heap's envelope in front of the cord, over the plate."]
    (OUT / "dose_spread.md").write_text("\n".join(L_) + "\n")
    print("\n".join(L_))
    figures(rows)


def figures(rows):
    """The layer along the plate: each condition's mean over its runs, with the range across runs shaded."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # the feed's color as in every figure here: chamber blue, tapped chamber aqua, hopper orange
    df2 = [("chamber, loose fill", ("pl_df2", "pl_df2_r2", "pl_df2_two"), "#257de0", "-"),
           ("chamber, tapped fill", ("pt_df2", "pt_df2_r2", "pt_df2_r3"), "#00b894", "-"),
           ("chamber, vibrated fill", ("pv_df2",), "#00b894", (0, (5, 1.5, 1, 1.5))),   # pre-compacted: tapped's hue
           ("hopper pile, the chamber's nominal dose", ("h_df2", "h_df2_r2", "h_df2_r3"), "#f47230", "-"),
           ("hopper pile, 1.2 times (what a fresh chamber delivers)", ("h_df2_x12", "h_df2_x12_r2"), "#f47230",
            (0, (4, 2))),
           ("chamber, loose fill, FT-1's 4 mm land", ("pl_df2_l4", "pl_df2_l4_r2"), "#257de0", (0, (1, 1.5)))]
    df1 = [("chamber, loose fill", ("pl_df1",), "#257de0", "-"),
           ("hopper pile, the chamber's nominal dose", ("h_df1",), "#f47230", "-")]
    g = GEOM["plate"]
    xg = np.arange(0.05, (g["x_p1"] - g["x_p0"]) * 1e3, 0.1)      # the 0.1 mm bins, from where the cord enters
    k = np.ones(5) / 5                                              # a 0.5 mm running mean, the zone's pieces

    def prof(r):
        x = np.array(r["layer"]["profile_x_mm"]) - GEOM[r["geom"]]["x_p0"] * 1e3
        y = np.interp(xg, x, r["layer"]["profile_um"])
        return np.convolve(np.pad(y, 2, mode="edge"), k, mode="valid")

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), sharey=True, gridspec_kw=dict(width_ratios=[1.5, 1]))
    z0, z1 = zone(g)
    for ax, groups, title in ((axs[0], df2, "Dose factor 2"), (axs[1], df1, "Dose factor 1")):
        for lab, names, col, ls in groups:
            P = np.array([prof(rows[n]) for n in names if n in rows and "layer" in rows[n]])
            if not len(P):
                continue
            ax.plot(xg, P.mean(0), color=col, lw=2, ls=ls,
                    label=lab + (f", mean of {len(P)} runs" if len(P) > 1 else ""))
            if len(P) > 1:
                ax.fill_between(xg, P.min(0), P.max(0), color=col, alpha=0.15, lw=0)
        ax.axvspan((z0 - g["x_p0"]) * 1e3, (z1 - g["x_p0"]) * 1e3, color="#f3f3f3", zorder=0)
        ax.set_title(title, fontsize=10, loc="left")
        ax.set_xlabel("along the plate from where the cord enters (mm)")
        ax.legend(frameon=False, fontsize=8, loc="upper left")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(True, axis="y", color="#e7e7e7", lw=0.6)
        ax.set_ylim(bottom=0)
    axs[0].set_ylabel("solid laid (µm), 0.5 mm running mean")
    fig.suptitle("The first layer on the plate, 40 µm gap, 3 mm cord at 40 mm/s (PR 355's DEM). Shaded: the range "
                 "across runs. Gray: the measured zone.", fontsize=9, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(OUT / "dose_spread_profiles.png", dpi=130)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------------- video
def video(name, fps=20):
    """Side view (x-z) of every grain, colored by where it came from, with the cord and the walls: an mp4."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PatchCollection
    from matplotlib.patches import Circle, Rectangle
    c = CASES[name]
    g = GEOM[c["geom"]]
    s1 = WORK / name / "s1"
    m = json.loads((s1 / "meta.json").read_text())
    frames = sorted((s1 / "dump").glob("d.*.txt"), key=lambda p: int(p.name.split(".")[1]))
    fdir = WORK / name / "frames"
    fdir.mkdir(exist_ok=True)
    for f in fdir.glob("*.png"):
        f.unlink()
    col = {T_CH: "#3d7be0", T_PILE: "#e0873d", T_BUMP: "#9a9a9a", T_CH2: "#7bbf6a"}
    hop = c["feed"] == "hopper"
    for k, fr in enumerate(frames):
        d = dem.read_dump(str(fr))
        step = int(fr.name.split(".")[1])
        t = step * m["dt"] - m["settle"]
        xcd = m["x_cord"] + V * min(max(t, 0.0), (m["x_end"] - m["x_start"]) / V)
        fig, ax = plt.subplots(figsize=(12.8, 3.6), dpi=100)
        typ = d["type"].astype(int)
        front = (d["y"] % W) < W                                # every grain, projected
        pats = [Circle((x * 1e3, z * 1e3), r * 1e3) for x, z, r in zip(d["x"][front], d["z"][front], d["radius"][front])]
        pc = PatchCollection(pats, facecolors=[col.get(int(t_), "#000") for t_ in typ[front]], edgecolors="none",
                             alpha=0.55)
        ax.add_collection(pc)
        zlo = box_for(g)[4] * 1e3
        def blk(a, b, top):
            ax.add_patch(Rectangle((a * 1e3, zlo), (b - a) * 1e3, top * 1e3 - zlo, color="#d9d4cc", zorder=0))
        if hop:
            blk(0, g["x_p0"], 0.0)
        else:
            blk(0, g["x_c0"], 0.0)
            blk(g["x_c0"], g["x_c1"], m["z_piston"])
            blk(g["x_c1"], g["x_p0"], 0.0)
        blk(g["x_p0"], g["x_p1"], -T_L)
        blk(g["x_p1"], g["x_ovf"], 0.0)
        ax.add_patch(Circle((xcd * 1e3, (C_CORD + R) * 1e3), R * 1e3, color="#c0392b", alpha=0.35, zorder=3))
        ax.set_xlim(0, g["lx"] * 1e3)
        ax.set_ylim(zlo, 0.9)
        ax.set_aspect("equal")
        ax.set_xlabel("x (mm)")
        ax.set_ylabel("z (mm)")
        title = ("FT-1 hopper's pile" if hop else f"dose chamber ({c['fill']} fill) raised {m['delta_um']:.0f} µm") + \
            f", swept by the 3 mm cord at 40 mm/s onto the plate (40 µm gap). t = {max(t, 0) * 1e3:5.1f} ms"
        ax.set_title(title, fontsize=9, loc="left")
        ax.text(g["x_c0"] * 1e3 + 0.1, zlo + 0.05, "" if hop else "dose chamber", fontsize=8, color="#555")
        ax.text(g["x_p0"] * 1e3 + 1.5, zlo + 0.05, "build plate (one layer down)", fontsize=8, color="#555")
        ax.text(g["x_ovf"] * 1e3 + 0.05, zlo + 0.05, "overflow", fontsize=8, color="#555")
        fig.tight_layout()
        fig.savefig(fdir / f"f{k:04d}.png")
        plt.close(fig)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"dose_spread_{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(fdir / "f%04d.png"),
                    "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "26",
                    str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "queue", "post", "post-case", "video"])
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--case")
    a = ap.parse_args()
    if a.cmd == "run":
        run_case(a.case)
    elif a.cmd == "queue":
        for nm in a.cases:
            try:
                run_case(nm)
            except SystemExit as e:
                print("FAILED", nm, e, flush=True)
    elif a.cmd == "post-case":
        print(json.dumps({k: v for k, v in post_case(a.case).items() if k not in ("heap",)}, indent=1,
                         default=float)[:3000])
    elif a.cmd == "post":
        post()
    else:
        video(a.case)
