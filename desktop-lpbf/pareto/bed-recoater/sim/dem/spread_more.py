"""More spreading strokes for the bed-and-recoater Pareto study (issue 388), on PR 355's DEM without touching its files.

Imports desktop-lpbf/analysis/powder/deposit/{dem,spread_dem}.py as they are (same powder, PSD, JKR contact model,
rough last layer, pile, 40 mm/s stroke, 0.40 mm periodic strip at real particle size) and adds, in memory only:

  roller  -- a counter-rotating Ø10 mm ground steel roller (a bought h6 shaft on two bearings): a cylinder whose
             lowest point sits at the gap, travelling at 40 mm/s and turning so its bottom surface moves forward at
             `surf` x 40 mm/s (surf 1 by default; LAMMPS region `rotate`, so the wall's surface speed enters the
             contact force). The pile starts in front of the roller's face.
  rubber  -- a flat silicone/rubber strip blade, 2 mm thick, with a 0.5 mm edge radius (a bought recoater strip
             in a clamp), with the cord's silicone contact (E 3 MPa, friction 0.6). Its compliance is not modeled.
  cord, hss -- PR 355's 3 mm silicone cord and PR 266's HSS blade with its 0.75 mm full-radius nose, unchanged.

Every tool's wall fix gets LAMMPS's `contacts` output, summed over the powder each step and averaged over 1000 steps
into force.txt: the force the tool puts on the powder (x along the stroke, z down). Its negative is the drag on the
tool, per 0.40 mm of blade length; scaled to the blade's length it is the load case for the blade FEA (blade_fea.py).

The post-processing is PR 355's spread_dem.post (packing in the gap, solid laid, coverage, holes > D50, Sa, CV of the
laid thickness per 0.1 mm along the stroke), plus: the CV of the laid thickness over 0.1 x 0.1 mm cells (2-D), and
the mean and peak drag during the stroke.

    PYTHONPATH=/tmp/venv/lib/python3.14/site-packages python spread_more.py run --case roller_g40
    python spread_more.py table
Seeds as PR 355: diameters 17, packing 8, floor bumps 1. One core per case.
"""
import argparse
import json
import math
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO_DL = HERE.parents[3]                                  # .../desktop-lpbf
DEPOSIT = REPO_DL / "analysis" / "powder" / "deposit"
sys.path.insert(0, str(DEPOSIT))
sys.path.insert(0, str(DEPOSIT.parent))
os.environ.setdefault("DEPOSIT_WORK", "/tmp/pareto-dem")
import dem  # noqa: E402
import spread_dem as sd  # noqa: E402

dem.OUT = str(HERE / "out")
dem.WORK = os.environ["DEPOSIT_WORK"]
R_ROLL = 5.0e-3
T_RUB, R_RUB = 2.0e-3, 0.5e-3

CASES = {
    "roller_g40":        dict(tool="roller", gap=40e-6),
    "roller_g60":        dict(tool="roller", gap=60e-6),
    "roller_g40_s3":     dict(tool="roller", gap=40e-6, surf=3.0),
    "roller_g40_fixed":  dict(tool="roller", gap=40e-6, surf=0.0),
    "rubber_g40":        dict(tool="rubber", gap=40e-6),
    "rubber_g60":        dict(tool="rubber", gap=60e-6),
    "cord_g40":          dict(tool="cord", gap=40e-6),
    "cord_g60":          dict(tool="cord", gap=60e-6),
    "hss_g40":           dict(tool="hss", gap=40e-6),
    "hss_g60":           dict(tool="hss", gap=60e-6),
    "hss_g40_pile2":     dict(tool="hss", gap=40e-6, pile=2.0),
    "cord_g40_pile0.3":  dict(tool="cord", gap=40e-6, pile=0.3),
}
DEFAULTS = dict(volts=None, pile=1.0, E=1.0e6, gamma_w=1.0, mu_r=0.2, fill=0.5, surf=1.0)


def case_config(name):
    base, *ov = name.split("__")
    c = dict(DEFAULTS, **CASES[base])
    for kv in ov:
        k, v = kv.split("=")
        c[k] = float(v)
    return c


def setup(name):
    c = case_config(name)
    tool = c["tool"]
    sd.W = c.get("W", 0.40e-3)                                  # periodic width: __W=0.0008 doubles it (width check)
    sd.LX = 10.0e-3 if tool == "roller" else 6.0e-3            # the roller pushes its heap ~3 mm ahead of its lowest point
    cdir = dem.fresh(os.path.join(dem.WORK, "spread", name))
    gap, E = c["gap"], c["E"]
    X0 = sd.X_START
    a_pile = c["pile"] * 1e-6
    h_pile = math.sqrt(a_pile / 1.2)
    l_pile = 1.2 * h_pile * 1.4
    if tool == "cord":
        x_front = X0 + math.sqrt(max(sd.R_CORD ** 2 - (sd.R_CORD - h_pile) ** 2, 0)) if h_pile < sd.R_CORD else X0 + sd.R_CORD
    elif tool == "hss":
        x_front = X0 + sd.R_NOSE
    elif tool == "rubber":
        x_front = X0 + T_RUB / 2
    else:                                                     # roller: its face at the pile's top
        zt = min(h_pile * 1.6, R_ROLL)
        x_front = X0 + math.sqrt(max(R_ROLL ** 2 - (R_ROLL + gap - zt) ** 2, 0.0))
    x0p = max(x_front, X0 + 0.15e-3) + 0.03e-3
    d = dem.sample_diameters(int(a_pile * sd.W * 0.62 / dem.mean_volume(1.0)) + 50, 1.0, seed=17)

    def in_tool(x, z, r):
        """True if a particle at (x, z) of radius r overlaps the tool's body (the pile is packed outside it)."""
        if tool == "cord":
            return math.hypot(x - X0, z - (gap + sd.R_CORD)) < sd.R_CORD + r
        if tool == "roller":
            return math.hypot(x - X0, z - (gap + R_ROLL)) < R_ROLL + r
        if tool == "hss":
            return (math.hypot(x - X0, z - (gap + sd.R_NOSE)) < sd.R_NOSE + r
                    or (abs(x - X0) < sd.R_NOSE + r and z > gap + sd.R_NOSE))
        xa, xb = X0 - (T_RUB / 2 - R_RUB), X0 + (T_RUB / 2 - R_RUB)
        return (math.hypot(x - xb, z - (gap + R_RUB)) < R_RUB + r or math.hypot(x - xa, z - (gap + R_RUB)) < R_RUB + r
                or (xa - r < x < xb + r and z + r > gap) or (abs(x - X0) < T_RUB / 2 + r and z > gap + R_RUB))

    def inside(x, y, z, r):
        if in_tool(x, z, r):
            return False
        return z - r > 16e-6

    x_lo = X0 + 0.02e-3
    pos, dia = dem.rsa_pack(inside, (x_lo, x0p + 1.6 * l_pile, 0.0, sd.W, 15e-6, 15e-6 + 2.2 * h_pile + 0.2e-3), d,
                            seed=8, tries=60, periodic_y=(0.0, sd.W))
    b = sd.bumps()
    box = (0.0, sd.LX, 0.0, sd.W, -0.03e-3, max(2.6e-3, 3 * h_pile + 1e-3))
    dem.write_data(os.path.join(cdir, "init.data"), pos, dia, box,
                   extra=(np.c_[b[:, 0], b[:, 1], np.full(len(b), sd.Z_BUMP)], np.full(len(b), sd.D_BUMP),
                          np.full(len(b), sd.T_BUMP)))
    dt = dem.timestep(E, 1.0, 0.20)
    gw = c["gamma_w"] * 1e-3
    m = dem.model(E=E, gamma_w=gw, mu=dem.MU_PP, mu_r=c["mu_r"], l=1.0)
    mw = dem.model(E=E, gamma_w=gw, mu=dem.MU_PW, mu_r=c["mu_r"], l=1.0)          # steel (HSS, roller)
    mc = dem.model(E=3.0e6 if E < 3e6 else E, gamma_w=gw, mu=0.6, mu_r=c["mu_r"], l=1.0)   # silicone (cord, rubber)
    t0 = 0.015
    V = sd.V
    L = []
    A = L.append
    A("units si\natom_style sphere\natom_modify map array\nboundary f p f\nnewton off\ncomm_modify vel yes")
    A("read_data init.data")
    A("group bump type 2\ngroup powder type 1")
    A(f"pair_style granular\npair_coeff * * {m}")
    A("neigh_modify exclude type 2 2")
    A(f"variable fsx equal {V}*(time-{t0})*(time>{t0})")
    A("variable fsz equal 0.0")
    fixes = []
    if tool == "cord":
        A(f"region tool cylinder y {X0:.6e} {gap + sd.R_CORD:.6e} {sd.R_CORD:.6e} -1e-3 {sd.W + 1e-3:.6e} side out "
          f"move v_fsx NULL v_fsz units box")
        A(f"fix ftool powder wall/gran/region granular {mc} region tool contacts")
        A(f"region clampr block {X0 - 2.0e-3:.6e} {X0 + 2.0e-3:.6e} -1e-3 {sd.W + 1e-3:.6e} {gap + 3.0e-3:.6e} 1 "
          f"side out move v_fsx NULL v_fsz units box")
        A(f"fix fclamp powder wall/gran/region granular {mw} region clampr contacts")
        fixes = ["ftool", "fclamp"]
    elif tool == "hss":
        A(f"region nose cylinder y {X0:.6e} {gap + sd.R_NOSE:.6e} {sd.R_NOSE:.6e} -1e-3 {sd.W + 1e-3:.6e} side out "
          f"move v_fsx NULL v_fsz units box")
        A(f"fix fnose powder wall/gran/region granular {mw} region nose contacts")
        A(f"region body block {X0 - sd.R_NOSE:.6e} {X0 + sd.R_NOSE:.6e} -1e-3 {sd.W + 1e-3:.6e} {gap + sd.R_NOSE:.6e} 1 "
          f"side out move v_fsx NULL v_fsz units box")
        A(f"fix fbody powder wall/gran/region granular {mw} region body contacts")
        fixes = ["fnose", "fbody"]
    elif tool == "rubber":
        # a 2 mm strip with 0.5 mm radii on both lower corners: two nose cylinders and the block between and above
        xa, xb = X0 - (T_RUB / 2 - R_RUB), X0 + (T_RUB / 2 - R_RUB)
        A(f"region nf cylinder y {xb:.6e} {gap + R_RUB:.6e} {R_RUB:.6e} -1e-3 {sd.W + 1e-3:.6e} side out "
          f"move v_fsx NULL v_fsz units box")
        A(f"region nb cylinder y {xa:.6e} {gap + R_RUB:.6e} {R_RUB:.6e} -1e-3 {sd.W + 1e-3:.6e} side out "
          f"move v_fsx NULL v_fsz units box")
        A(f"region core block {xa:.6e} {xb:.6e} -1e-3 {sd.W + 1e-3:.6e} {gap:.6e} 1 side out "
          f"move v_fsx NULL v_fsz units box")
        A(f"region upper block {X0 - T_RUB / 2:.6e} {X0 + T_RUB / 2:.6e} -1e-3 {sd.W + 1e-3:.6e} {gap + R_RUB:.6e} 1 "
          f"side out move v_fsx NULL v_fsz units box")
        A(f"fix fnf powder wall/gran/region granular {mc} region nf contacts")
        A(f"fix fnb powder wall/gran/region granular {mc} region nb contacts")
        A(f"fix fcore powder wall/gran/region granular {mc} region core contacts")
        A(f"fix fup powder wall/gran/region granular {mc} region upper contacts")
        fixes = ["fnf", "fnb", "fcore", "fup"]
    else:
        w = -c["surf"] * V / R_ROLL                            # counter-rotating: bottom surface moves forward
        A(f"variable th equal {w:.8e}*(time-{t0})*(time>{t0})")
        A(f"region roll cylinder y {X0:.6e} {gap + R_ROLL:.6e} {R_ROLL:.6e} -1e-3 {sd.W + 1e-3:.6e} side out "
          f"move v_fsx NULL v_fsz rotate v_th {X0:.6e} 0.0 {gap + R_ROLL:.6e} 0 1 0 units box")
        A(f"fix froll powder wall/gran/region granular {mw} region roll contacts")
        fixes = ["froll"]
    A(f"fix zwall powder wall/gran granular {mw} zplane 0.0 NULL")
    A(f"fix xw0 powder wall/gran granular {mw} xplane 0.0 {sd.LX:.6e}")
    A("fix g powder gravity 9.81 vector 0 0 -1")
    A("fix nve powder nve/sphere")
    A(f"neighbor {0.3 * dem.D50_V:.4e} bin\nneigh_modify delay 0 every 1 check yes")
    A(f"timestep {dt:.6e}")
    refs = []
    for i, fx in enumerate(fixes):
        A(f"compute cf{i} powder reduce sum f_{fx}[2] f_{fx}[4] f_{fx}[1]")
        refs += [f"c_cf{i}[1]", f"c_cf{i}[2]", f"c_cf{i}[3]"]
    A("variable fxs equal " + "+".join(f"c_cf{i}[1]" for i in range(len(fixes))))
    A("variable fzs equal " + "+".join(f"c_cf{i}[2]" for i in range(len(fixes))))
    A("variable ncs equal " + "+".join(f"c_cf{i}[3]" for i in range(len(fixes))))
    A("compute ke powder ke")
    A("thermo_style custom step time atoms c_ke v_fsx v_fxs v_fzs v_ncs")
    A(f"thermo {int(0.005 / dt)}\nthermo_modify lost ignore norm no flush yes")
    A(f"run {int(t0 / dt)}")
    n_sp = int(sd.TRAVEL / V / dt)
    A(f"fix fav powder ave/time 10 100 1000 v_fsx v_fxs v_fzs v_ncs file force.txt")
    A(f"dump d1 powder custom {max(1, n_sp // 30)} dump/d.*.txt id type x y z radius")
    A("dump_modify d1 sort id")
    A(f"run {n_sp}")
    A("undump d1\nunfix fav")
    A(f"run {int(0.004 / dt)}")
    A("write_dump all custom final.txt id type x y z radius vx vy vz modify sort id")
    with open(os.path.join(cdir, "in.lmp"), "w") as f:
        f.write("\n".join(L) + "\n")
    os.makedirs(os.path.join(cdir, "dump"), exist_ok=True)
    meta = dict(c, name=name, dt=dt, n_powder=len(pos), n_bumps=len(b), pile_mm2=c["pile"], h_pile=h_pile,
                t_settle=t0, n_spread=n_sp, g_min=0.0, LX=sd.LX, R_roll=R_ROLL if tool == "roller" else None)
    json.dump(meta, open(os.path.join(cdir, "meta.json"), "w"), indent=1, default=float)
    return cdir, meta


def post_more(name):
    """PR 355's post, then the 2-D CV and the drag on the tool."""
    cdir = os.path.join(dem.WORK, "spread", name)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    sd.LX = meta.get("LX", 6.0e-3)
    sd.W = meta.get("W", 0.40e-3)
    # spread_dem.post reads meta['tool'] only for the label; it handles any tool name
    res = sd.post(name)
    d = dem.read_dump(os.path.join(cdir, "final.txt"))
    pw = d["type"].astype(int) == 1
    x, y, r = d["x"][pw], d["y"][pw], d["radius"][pw]
    volp = 4 / 3 * np.pi * r ** 3
    xm0 = sd.X_START + 1.2e-3
    xm1 = sd.X_START + sd.TRAVEL - 0.6e-3
    cell = 0.1e-3
    nx, ny = int(round((xm1 - xm0) / cell)), int(round(sd.W / cell))
    ix = np.floor((x - xm0) / cell).astype(int)
    iy = np.floor((y % sd.W) / cell).astype(int)
    ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    grid = np.zeros((ny, nx))
    np.add.at(grid, (iy[ok], ix[ok]), volp[ok])
    t2d = grid / (cell * cell) * 1e6                                # solid-equivalent um per cell
    res["cell_cv_2d"] = float(t2d.std() / max(t2d.mean(), 1e-12))
    res["cell_mean_solid_um"] = float(t2d.mean())
    res["cell_size_um"] = 100
    # drag: force.txt columns: step, fsx (m), fxs (N on the powder, x), fzs (z), ncs (contacts)
    f = np.loadtxt(os.path.join(cdir, "force.txt"), comments="#", ndmin=2)
    s = f[:, 1] > 0.3e-3                                            # once the pile is fully engaged
    fx, fz = -f[s, 2], -f[s, 3]                                      # on the tool
    res["drag_x_N_per_m_mean"] = float(fx.mean() / sd.W)
    res["drag_x_N_per_m_p95"] = float(np.percentile(fx, 95) / sd.W)
    res["lift_z_N_per_m_mean"] = float(fz.mean() / sd.W)
    res["contacts_mean"] = float(f[s, 4].mean())
    res["surf"] = meta.get("surf")
    res["tool_detail"] = {"roller": "counter-rotating Ø10 steel roller", "rubber": "2 mm silicone strip, R0.5 edges",
                          "cord": "3 mm silicone cord (PR 355)", "hss": "HSS blade, R0.75 nose (PR 266)"}[meta["tool"]]
    res["source"] = "desktop-lpbf/pareto/bed-recoater/sim/dem/spread_more.py on PR 355's dem.py and spread_dem.py"
    dem.save_json(f"spread_{sd.tag(name)}.json", res)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items() if k != "profile_um"}))
    return res


def table():
    import glob
    rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(dem.OUT, "spread_*.json")))]
    md = ["| Case | tool | gap (µm) | packing in the gap | solid laid (µm) | coverage | holes > D50 | Sa (µm) | CV along the "
          "stroke, 0.1 mm | CV over 0.1 × 0.1 mm cells | drag (N per m of blade), mean / p95 | wall (min) |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {sd.tag(r['case'])} | {r.get('tool_detail', r['tool'])} | {r['gap_um']:.0f} | {r['packing_in_gap']:.2f} | "
                  f"{r['solid_equiv_um']:.1f} | {r['coverage']:.0%} | {r['empty_D50']:.0%} | {r['Sa_um']:.1f} | "
                  f"{r['profile_cv']:.2f} | {r.get('cell_cv_2d', float('nan')):.2f} | "
                  f"{r.get('drag_x_N_per_m_mean', float('nan')):.1f} / {r.get('drag_x_N_per_m_p95', float('nan')):.1f} | "
                  f"{r['wall_s'] / 60:.0f} |")
    (pathlib.Path(dem.OUT) / "spread_table.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["setup", "run", "post", "table"])
    ap.add_argument("--case")
    a = ap.parse_args()
    if a.cmd in ("setup", "run"):
        cdir, meta = setup(a.case)
        print(a.case, "n_powder", meta["n_powder"], "dt", meta["dt"], "steps", meta["n_spread"], flush=True)
        if a.cmd == "run":
            rc, wall = dem.run_lammps(cdir)
            print(a.case, "rc", rc, "min", wall / 60, flush=True)
            if rc == 0:
                post_more(a.case)
                sd.figure(a.case)
    elif a.cmd == "post":
        post_more(a.case)
        sd.figure(a.case)
    else:
        table()
