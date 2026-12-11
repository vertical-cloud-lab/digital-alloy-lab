"""Spreading the deposited powder at real particle size (issue #346, item 3): LAMMPS, a strip periodic across the spreader.

A pile shaped like what the hopper leaves in front of the cord (hopper_dem.py) is pushed over a rough last layer
(fixed 30 um bumps on a flat wall, 35 % cover, 10 um proud, as dem_spread.py) by:
  cord  -- FT-1's 3 mm silicone cord (a rigid cylinder of radius 1.5 mm with silicone's E, 3 MPa), still or moving
           as MuJoCo says the vibration motor shakes it (motor_mujoco.dem_motion; the cord's lowest point limited to
           0.3 D50 above the floor, standing in for the silicone's give);
  hss   -- PR 266's HSS blade with a full-radius 0.75 mm nose (dem_spread.py's blade);
  brush -- PR 266's carbon-fiber brush option, as a curtain of bristle tips on springs (see brush_lines()).
The gap is the layer: the spreader's lowest point sits dz above the substrate's mid-plane. Real PSD (20-75 um of the
spec-limit lot), JKR with the calibrated Gamma and mu_r, E 1 MPa (checked at 5 MPa).

    python spread_dem.py run --case cord_g40
    python spread_dem.py table
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import dem  # noqa: E402

W = 0.40e-3               # periodic width (~7 D90)
LX = 6.0e-3
T_BUMP = 2
D_BUMP, Z_BUMP, COVER = 30e-6, -5e-6, 0.35
X_START = 0.8e-3          # spreader's lowest point at the start
TRAVEL = 3.6e-3
V = 0.040
R_CORD = 1.5e-3
R_NOSE = 0.75e-3

CASES = {
    "cord_g40":        dict(tool="cord", gap=40e-6),
    "cord_g30":        dict(tool="cord", gap=30e-6),
    "cord_g50":        dict(tool="cord", gap=50e-6),
    "cord_g40_12V":    dict(tool="cord", gap=40e-6, volts=12.0),
    "cord_g40_7.5V":   dict(tool="cord", gap=40e-6, volts=7.5),
    "cord_g40_6V":     dict(tool="cord", gap=40e-6, volts=6.0),
    "hss_g40":         dict(tool="hss", gap=40e-6),
    "hss_g30":         dict(tool="hss", gap=30e-6),
    "hss_g50":         dict(tool="hss", gap=50e-6),
    "brush_g40":       dict(tool="brush", gap=40e-6),
    "cord_g40_small":  dict(tool="cord", gap=40e-6, pile=0.25),
    "cord_g40_E5":     dict(tool="cord", gap=40e-6, E=5e6),
    "cord_g40_dry":    dict(tool="cord", gap=40e-6, gamma_w=0.4),
    "cord_g40_wet":    dict(tool="cord", gap=40e-6, gamma_w=3.0),
}
DEFAULTS = dict(volts=None, pile=1.0, E=1.0e6, gamma_w=1.0, mu_r=0.2, fill=0.5)


def bumps(seed=1):
    rng = np.random.default_rng(seed)
    rb = D_BUMP / 2
    rc = math.sqrt(rb ** 2 - Z_BUMP ** 2)
    target = int(COVER * LX * W / (math.pi * rc ** 2))
    pts = []
    tries = 0
    while len(pts) < target and tries < 400000:
        tries += 1
        x, y = rng.uniform(rb, LX - rb), rng.uniform(0, W)
        ok = True
        for (px, py) in pts[-400:] if len(pts) > 400 else pts:
            dy = abs(py - y)
            dy = min(dy, W - dy)
            if (px - x) ** 2 + dy ** 2 < (2 * rb) ** 2:
                ok = False
                break
        if ok:
            pts.append((x, y))
    return np.array(pts)


def case_config(name):
    """A named case, or one with overrides appended as __key=value (e.g. cord_g40__mu_r=0.4)."""
    base, *ov = name.split("__")
    c = dict(DEFAULTS, **CASES[base])
    for kv in ov:
        k, v = kv.split("=")
        try:
            c[k] = None if v == "none" else float(v)
        except ValueError:
            c[k] = v
    return c


def tag(name):
    return name.replace("__", "_").replace("=", "")


def setup(name):
    c = case_config(name)
    cdir = dem.fresh(os.path.join(dem.WORK, "spread", name))
    gap, E = c["gap"], c["E"]
    # pile: bulk cross-section (per unit width) c["pile"] mm2, as a heap in front of the spreader, inserted by RSA at
    # 0.40 solids and settled; 1 mm2 ~ the pile a 2 mm-high ribbon builds in 0.5 mm of travel
    a_pile = c["pile"] * 1e-6
    h_pile = math.sqrt(a_pile / 1.2)
    l_pile = 1.2 * h_pile * 1.4
    if c["tool"] == "cord":
        x_front = X_START + math.sqrt(max(R_CORD ** 2 - (R_CORD - h_pile) ** 2, 0)) if h_pile < R_CORD else X_START + R_CORD
    elif c["tool"] == "hss":
        x_front = X_START + R_NOSE
    else:
        x_front = X_START + 0.2e-3
    x0p = max(x_front, X_START + 0.15e-3) + 0.03e-3
    d = dem.sample_diameters(int(a_pile * W * 0.62 / dem.mean_volume(1.0)) + 50, 1.0, seed=17)

    def inside(x, y, z, r):
        # under the cord's surface when the pile leans on it
        if c["tool"] == "cord":
            if math.hypot(x - X_START, z - (gap + R_CORD)) < R_CORD + r:
                return False
        return z - r > 16e-6

    pos, dia = dem.rsa_pack(inside, (X_START + 0.02e-3, x0p + 1.6 * l_pile, 0.0, W, 15e-6, 15e-6 + 2.2 * h_pile + 0.2e-3), d,
                            seed=8, tries=60, periodic_y=(0.0, W))
    b = bumps()
    box = (0.0, LX, 0.0, W, -0.03e-3, max(2.6e-3, 3 * h_pile + 1e-3))
    dem.write_data(os.path.join(cdir, "init.data"), pos, dia, box,
                   extra=(np.c_[b[:, 0], b[:, 1], np.full(len(b), Z_BUMP)], np.full(len(b), D_BUMP), np.full(len(b), T_BUMP)))
    dt = dem.timestep(E, 1.0, 0.20)
    gw = c["gamma_w"] * 1e-3
    m = dem.model(E=E, gamma_w=gw, mu=dem.MU_PP, mu_r=c["mu_r"], l=1.0)
    mw = dem.model(E=E, gamma_w=gw, mu=dem.MU_PW, mu_r=c["mu_r"], l=1.0)
    mc = dem.model(E=3.0e6 if E < 3e6 else E, gamma_w=gw, mu=0.6, mu_r=c["mu_r"], l=1.0)
    g_min = 0.3 * dem.D50_V
    t_settle = 0.015
    L = []
    A = L.append
    A("units si\natom_style sphere\natom_modify map array\nboundary f p f\nnewton off\ncomm_modify vel yes")
    A("read_data init.data")
    A("group bump type 2\ngroup powder type 1")
    A(f"pair_style granular\npair_coeff * * {m}")
    A("neigh_modify exclude type 2 2")
    A("variable tt equal time")
    vib = c["volts"] is not None
    if vib:
        import motor_mujoco as mm
        tab, info = mm.dem_motion(fill=c["fill"], volts=c["volts"], motor=True, t_end=0.40, t_stage=0.05, dz_plate=gap,
                                  hopper="t3", pos=c.get("pos", "mid"))
        # steady part only: from 0.25 s on, restarted at 0 for the spread
        s = tab[:, 0] >= 0.25
        tt = tab[s, 0] - 0.25
        np.savetxt(os.path.join(cdir, "motion.csv"), np.c_[tt, tab[s, 4], tab[s, 5]], delimiter=",", fmt="%.7e")
    t0 = t_settle
    A(f"""python setup_motion input 2 SELF {t0} format pf here \"\"\"
import numpy as np
_M = {{}}
def setup_motion(lmp, t0):
    _M['t0'] = t0
    _M['a'] = np.loadtxt('motion.csv', delimiter=',') if {vib} else None
    return
\"\"\"""")
    A("python setup_motion invoke")
    # spreader x: lowest point; travels at V after t0; vibration adds the cord's x and its gap
    A(f"""python fsx input 1 v_tt return v_fsx format ff here \"\"\"
def fsx(t):
    s = max(t - _M['t0'], 0.0)
    v = {V} * s
    if _M['a'] is not None:
        v += float(np.interp(s, _M['a'][:, 0], _M['a'][:, 1]))
    return v
\"\"\"""")
    A(f"""python fsz input 1 v_tt return v_fsz format ff here \"\"\"
def fsz(t):
    s = max(t - _M['t0'], 0.0)
    if _M['a'] is None:
        return 0.0
    g = float(np.interp(s, _M['a'][:, 0], _M['a'][:, 2]))
    return max(g, {g_min:.6e}) - {gap:.6e}
\"\"\"""")
    A("variable fsx python fsx\nvariable fsz python fsz")
    if c["tool"] == "cord":
        A(f"region tool cylinder y {X_START:.6e} {gap + R_CORD:.6e} {R_CORD:.6e} -1e-3 {W + 1e-3:.6e} side out "
          f"move v_fsx NULL v_fsz units box")
        A(f"fix ftool powder wall/gran/region granular {mc} region tool")
        A(f"region clampr block {X_START - 2.0e-3:.6e} {X_START + 2.0e-3:.6e} -1e-3 {W + 1e-3:.6e} {gap + 3.0e-3:.6e} 1 "
          f"side out move v_fsx NULL v_fsz units box")
        A(f"fix fclamp powder wall/gran/region granular {mw} region clampr")
    elif c["tool"] == "hss":
        A(f"region nose cylinder y {X_START:.6e} {gap + R_NOSE:.6e} {R_NOSE:.6e} -1e-3 {W + 1e-3:.6e} side out "
          f"move v_fsx NULL v_fsz units box")
        A(f"fix fnose powder wall/gran/region granular {mw} region nose")
        A(f"region body block {X_START - R_NOSE:.6e} {X_START + R_NOSE:.6e} -1e-3 {W + 1e-3:.6e} {gap + R_NOSE:.6e} 1 "
          f"side out move v_fsx NULL v_fsz units box")
        A(f"fix fbody powder wall/gran/region granular {mw} region body")
    else:
        A(brush_lines(c, mw, gap))
    A(f"fix zwall powder wall/gran granular {mw} zplane 0.0 NULL")
    A(f"fix xw0 powder wall/gran granular {mw} xplane 0.0 {LX:.6e}")
    A("fix g powder gravity 9.81 vector 0 0 -1")
    A("fix nve powder nve/sphere")
    A(f"neighbor {0.3 * dem.D50_V:.4e} bin\nneigh_modify delay 0 every 1 check yes")
    A(f"timestep {dt:.6e}")
    A("compute ke powder ke")
    A("thermo_style custom step time atoms c_ke v_fsx v_fsz")
    A(f"thermo {int(0.005/dt)}\nthermo_modify lost ignore norm no flush yes")
    A(f"run {int(t_settle / dt)}")
    n_sp = int(TRAVEL / V / dt)
    A(f"dump d1 powder custom {max(1, n_sp // 30)} dump/d.*.txt id type x y z radius")
    A("dump_modify d1 sort id")
    A(f"run {n_sp}")
    A("undump d1")
    A(f"run {int(0.004 / dt)}")
    A("write_dump all custom final.txt id type x y z radius vx vy vz modify sort id")
    with open(os.path.join(cdir, "in.lmp"), "w") as f:
        f.write("\n".join(L) + "\n")
    os.makedirs(os.path.join(cdir, "dump"), exist_ok=True)
    meta = dict(c, name=name, dt=dt, n_powder=len(pos), n_bumps=len(b), pile_mm2=c["pile"], h_pile=h_pile,
                t_settle=t_settle, n_spread=n_sp, g_min=g_min)
    json.dump(meta, open(os.path.join(cdir, "meta.json"), "w"), indent=1, default=float)
    return cdir, meta


def brush_lines(c, mw, gap):
    """A carbon-fiber brush as three staggered rows of rigid 'bristle bundles' (cylinders of 60 um along z, 120 um
    pitch in y), whose tips sit at the gap: powder passes between bundles as through a real brush's tufts, and the
    bundles do not deflect (a stiff brush; a soft one leaves more)."""
    out = []
    pitch, rb = 120e-6, 30e-6
    k = 0
    for row, dx in enumerate((0.0, 0.15e-3, 0.30e-3)):
        ys = np.arange(0.0, W, pitch) + (row % 2) * pitch / 2
        for y in ys:
            k += 1
            out.append(f"region b{k} cylinder z {X_START + dx:.6e} {y:.6e} {rb:.6e} {gap + rb:.6e} 1 side out "
                       f"move v_fsx NULL v_fsz units box")
    names = " ".join(f"b{i}" for i in range(1, k + 1))
    out.append(f"region brush union {k} {names}")
    out.append(f"fix fbrush powder wall/gran/region granular {mw} region brush")
    return "\n".join(out)


def post(name):
    import dem_spread as ds                      # the earlier study's height map and cap volumes
    from scipy import ndimage
    cdir = os.path.join(dem.WORK, "spread", name)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    gap = meta["gap"]
    d = dem.read_dump(os.path.join(cdir, "final.txt"))
    typ = d["type"].astype(int)
    pw = typ == 1
    x, y, z, r = d["x"], d["y"], d["z"], d["radius"]
    volp = 4 / 3 * np.pi * r ** 3
    x_end = X_START + TRAVEL
    xm0 = X_START + 1.2e-3                       # measured zone: past the pile's start, before the stroke's end
    xm1 = x_end - 0.6e-3
    area = (xm1 - xm0) * W
    inx = (x >= xm0) & (x < xm1)
    p = pw & inx
    v_layer = float(np.sum(ds.cap_volume(r[p], z[p], 0.0, gap)))
    b = (typ == T_BUMP) & inx
    v_bump = float(np.sum(ds.cap_volume(r[b], z[b], 0.0, gap)))
    phi = v_layer / (area * gap - v_bump)
    h_solid = float(np.sum(volp[p]) / area)
    ds.W = W
    px = 2.5e-6
    hm_p = ds.height_map(x[pw], y[pw], z[pw], r[pw], xm0, xm1, px)
    covered = np.isfinite(hm_p)
    coverage = float(covered.mean())
    big = np.vstack([~covered] * 3)
    dist = ndimage.distance_transform_edt(big)[covered.shape[0]:2 * covered.shape[0]] * px
    empty_d50 = float((dist > 0.5 * dem.D50_V).mean())
    hm_b = ds.height_map(x[b], y[b], z[b], r[b], xm0, xm1, px)
    surf = np.where(covered, hm_p, np.maximum(np.where(np.isfinite(hm_b), hm_b, 0.0), 0.0))
    sa = float(np.mean(np.abs(surf - surf.mean())))
    nb = int((xm1 - xm0) / 0.1e-3)
    edges = np.linspace(xm0, xm0 + nb * 0.1e-3, nb + 1)
    prof = [float(np.sum(volp[pw & (x >= a0) & (x < a1)]) / ((a1 - a0) * W) * 1e6) for a0, a1 in zip(edges[:-1], edges[1:])]
    v_feed = float(np.sum(volp[pw]))
    v_dep = float(np.sum(volp[pw & (x < x_end - 0.2e-3)]))
    # deposit rate: solid laid per unit area; the dose factor on budgets.py's basis (0.5 x dz solid)
    dose_factor_needed = h_solid / (0.5 * gap)
    wall = json.load(open(os.path.join(cdir, "wall.json")))
    res = dict(case=name, tool=meta["tool"], gap_um=gap * 1e6, volts=meta["volts"], gamma_w=meta["gamma_w"], E=meta["E"],
               pile_mm2=meta["pile"], packing_in_gap=phi, solid_equiv_um=h_solid * 1e6, coverage=coverage,
               empty_D50=empty_d50, Sa_um=sa * 1e6, profile_um=prof, profile_cv=float(np.std(prof) / max(np.mean(prof), 1e-12)),
               leftover_frac=1 - v_dep / v_feed, dose_factor_laid=dose_factor_needed, n_powder=int(pw.sum()),
               wall_s=wall["wall_s"], heightmap_shape=list(surf.shape))
    np.save(os.path.join(cdir, "heightmap.npy"), surf)
    np.save(os.path.join(cdir, "covered.npy"), covered)
    dem.save_json(f"spread_{tag(name)}.json", res)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items() if k != "profile_um"}))
    return res


def figure(name):
    """spread_<case>.png: side view, top-view height map and the thickness along the stroke."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cdir = os.path.join(dem.WORK, "spread", name)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    res = json.load(open(os.path.join(dem.OUT, f"spread_{tag(name)}.json")))
    d = dem.read_dump(os.path.join(cdir, "final.txt"))
    surf = np.load(os.path.join(cdir, "heightmap.npy"))
    cov = np.load(os.path.join(cdir, "covered.npy"))
    gap = meta["gap"]
    fig = plt.figure(figsize=(14, 6.2))
    ax0 = fig.add_subplot(3, 1, 1)
    pw = d["type"] == 1
    sel = pw & (d["y"] < 0.12e-3)
    ax0.scatter(d["x"][sel] * 1e3, d["z"][sel] * 1e6, s=(d["radius"][sel] * 1e6 * 0.35) ** 2, c="#4c72b0", lw=0)
    bb = d["type"] == T_BUMP
    sb = bb & (d["y"] < 0.12e-3)
    ax0.scatter(d["x"][sb] * 1e3, d["z"][sb] * 1e6, s=(d["radius"][sb] * 1e6 * 0.35) ** 2, c="0.5", lw=0)
    ax0.axhline(gap * 1e6, color="#d62728", lw=0.8, ls="--")
    ax0.set_ylim(-30, 400)
    ax0.set_xlim(0, LX * 1e3)
    ax0.set_ylabel("z (µm)")
    ax0.set_title(f"{tag(name)}: a 120 µm-deep slice after the stroke (dashed: the gap)", fontsize=9)
    ax1 = fig.add_subplot(3, 1, 2)
    im = ax1.imshow(np.where(cov, surf * 1e6, np.nan), origin="lower", aspect="auto", cmap="viridis",
                    extent=[(X_START + 1.2e-3) * 1e3, (X_START + TRAVEL - 0.6e-3) * 1e3, 0, W * 1e3], vmin=0,
                    vmax=max(1.6 * gap * 1e6, 60))
    ax1.set_facecolor("#f0c0c0")
    plt.colorbar(im, ax=ax1, label="top of the layer (µm)", pad=0.01)
    ax1.set_ylabel("y (mm)")
    ax1.set_title(f"top view of the measured zone: pink = bare (coverage {res['coverage']:.0%}, "
                  f"holes > D50 {res['empty_D50']:.0%})", fontsize=9)
    ax2 = fig.add_subplot(3, 1, 3)
    prof = np.array(res["profile_um"])
    xs = (X_START + 1.2e-3 + 0.05e-3 + 0.1e-3 * np.arange(len(prof))) * 1e3
    ax2.bar(xs, prof, width=0.09, color="#4c72b0")
    ax2.axhline(0.5 * gap * 1e6, color="0.4", ls=":", lw=1)
    ax2.set_xlabel("x along the stroke (mm)")
    ax2.set_ylabel("solid laid (µm)")
    ax2.set_title(f"solid-equivalent thickness per 0.1 mm (dotted: half the gap); packing in the gap "
                  f"{res['packing_in_gap']:.2f}, CV {res['profile_cv']:.2f}", fontsize=9)
    for a_ in (ax0, ax2):
        a_.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(dem.OUT, f"spread_{tag(name)}.png"), dpi=110)
    plt.close(fig)


def table():
    import glob
    rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(dem.OUT, "spread_*.json")))]
    md = ["| Case | tool | gap (µm) | motor | Γ | E (MPa) | packing in the gap | solid laid (µm) | coverage | holes > D50 "
          "| Sa (µm) | CV per 0.1 mm | laid ÷ (0.5 × gap) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        mv = "still" if r["volts"] is None else "%g V" % r["volts"]
        md.append(f"| {tag(r['case'])} | {r['tool']} | {r['gap_um']:.0f} | {mv} | {r['gamma_w']:g} | {r['E']/1e6:g} | "
                  f"{r['packing_in_gap']:.2f} | {r['solid_equiv_um']:.1f} | {r['coverage']:.0%} | {r['empty_D50']:.0%} | "
                  f"{r['Sa_um']:.1f} | {r['profile_cv']:.2f} | {r['dose_factor_laid']:.2f} |")
    with open(os.path.join(dem.OUT, "spread_table.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")
    print("\n".join(md))



def label(r):
    tool = {"cord": "cord", "hss": "HSS blade", "brush": "brush"}[r["tool"]]
    bits = [f"{tool}, {r['gap_um']:.0f} µm"]
    if r["volts"] is not None:
        bits.append(f"shaken at {r['volts']:g} V")
    if abs(r["gamma_w"] - 1.0) > 1e-9:
        bits.append(f"Γ {r['gamma_w']:g}")
    if abs(r["E"] - 1e6) > 1:
        bits.append(f"E {r['E'] / 1e6:g} MPa")
    if abs(r.get("pile_mm2", 1.0) - 1.0) > 1e-9:
        bits.append(f"pile {r['pile_mm2']:g} mm²")
    return ", ".join(bits)


def figure_compare():
    """spread_compare.png: packing in the gap, coverage and holes wider than D50 for every spread run, side by side."""
    import glob
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    rows = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(dem.OUT, "spread_*.json")))]
    # the rigid-tuft brush combed through the pile without spreading it (section 5 of powder-deposit.md): no result
    rows = [r for r in rows if r["tool"] != "brush"]
    order = {"cord": 0, "hss": 1, "brush": 2}
    rows.sort(key=lambda r: (order[r["tool"]], r["volts"] is not None, r["gap_um"], r["gamma_w"], r["E"]))
    labs = [label(r) for r in rows]
    y = np.arange(len(rows))[::-1]
    blue, ink, ink2, grid = "#257de0", "#191919", "#666666", "#e7e7e7"
    fig, ax = plt.subplots(1, 3, figsize=(13, 0.45 * len(rows) + 1.4), sharey=True)
    for a_, key, title, fmt in ((ax[0], "packing_in_gap", "packing in the gap", "{:.2f}"),
                                (ax[1], "coverage", "share of the floor covered", "{:.0%}"),
                                (ax[2], "empty_D50", "share in holes wider than D50", "{:.0%}")):
        v = np.array([r[key] for r in rows])
        a_.barh(y, v, height=0.6, color=blue)
        for yy, vv in zip(y, v):
            a_.text(vv, yy, " " + fmt.format(vv), va="center", fontsize=8, color=ink)
        a_.set_title(title, fontsize=10, color=ink, loc="left")
        a_.set_xlim(0, max(v.max() * 1.25, 0.05))
        if fmt.endswith("%}"):
            a_.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
        a_.spines[["top", "right"]].set_visible(False)
        a_.spines[["left", "bottom"]].set_color("#c2c2c2")
        a_.tick_params(colors=ink2, labelsize=8)
        a_.grid(True, axis="x", color=grid, lw=0.6)
        a_.set_axisbelow(True)
    ax[0].set_yticks(y)
    ax[0].set_yticklabels(labs, fontsize=8, color=ink)
    fig.suptitle("One stroke at real particle size over a rough last layer (Γ 1 mJ/m² unless noted; the brush model "
                 "failed and is left out)", fontsize=10,
                 color=ink, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(os.path.join(dem.OUT, "spread_compare.png"), dpi=130)
    plt.close(fig)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["setup", "run", "post", "table", "compare"])
    ap.add_argument("--case")
    ap.add_argument("--np", type=int, default=1)
    a = ap.parse_args()
    if a.cmd in ("setup", "run"):
        cdir, meta = setup(a.case)
        print(a.case, "n_powder", meta["n_powder"], "dt", meta["dt"], "steps", meta["n_spread"])
        if a.cmd == "run":
            rc, wall = dem.run_lammps(cdir, np_=a.np)
            print(a.case, "rc", rc, "min", wall / 60, flush=True)
            if rc == 0:
                post(a.case)
                figure(a.case)
    elif a.cmd == "post":
        post(a.case)
        figure(a.case)
    elif a.cmd == "compare":
        figure_compare()
    elif a.cmd == "table":
        table()
        figure_compare()
