"""The hopper's deposit as drawn: a slice of FT-1's moving hopper, slit and cord in the hopper's own frame (issue #346, item 2).

The hopper stands still and the bed slides under it at the stage's speed (LAMMPS `fix wall/gran ... shear x -v`), so
a whole stroke fits in a fixed domain: the slit's V (T3, MK-28: 64 deg walls, slit
1.5 mm with its lips 1 mm above the powder plane; or the Ø40's MK-08: 25 deg lips from 6 mm down to a 3.0 mm slot), the 3 mm silicone cord 17 mm behind the slit,
its clamp, and the bed. The walls move with the vibration MuJoCo computes for the motor (motor_mujoco.dem_motion: the
slit's orbit, the cord's lift and its contact with the bed), read every step by LAMMPS python variables. The domain is
periodic along the slit (y). Powder that passes under the cord leaves the domain behind it and is counted: that is the
mass the cord lays per mm of travel (at this coarse-grained scale, a measure of what gets past it, not the layer). The
hopper is refilled at the top of the slice so its level holds.

    python hopper_dem.py run --case t3_12V            # cases: see CASES
    python hopper_dem.py post --case t3_12V
"""
import argparse
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dem  # noqa: E402

T_WALL = 0.79e-3
Z_LIP = 1.0e-3                                   # set per case in setup()/post(): the slit's lowest edge above the bed
LIP = {"t3": 1.0e-3, "d40": 2.0e-3}              # MK-28: the 1.5 mm slit's lips at z 1; MK-08: the 3.0 mm slot's at z 2
X_CORD, R_CORD = -17.0e-3, 1.5e-3                # set per case: the cord's center, 2 mm behind the hopper's back face
XC = {"t3": -17.0e-3, "d40": -12.0e-3}             # T3 hopper 30 mm across, the Ø40's 20 mm

CASES = {
    # name: hopper, slit (m), volts (None = motor off), fill, gamma_w (mJ/m2), mu_r, l, t_end (s), E
    "t3_12V":      dict(hopper="t3", slit=1.5e-3, volts=12.0),
    "t3_off":      dict(hopper="t3", slit=1.5e-3, volts=None),
    "t3_7.5V":     dict(hopper="t3", slit=1.5e-3, volts=7.5),
    "t3_6V":       dict(hopper="t3", slit=1.5e-3, volts=6.0),
    "t3_9V":       dict(hopper="t3", slit=1.5e-3, volts=9.0),
    "t3_12V_s2.4": dict(hopper="t3", slit=2.44e-3, volts=12.0),
    "t3_off_s2.4": dict(hopper="t3", slit=2.44e-3, volts=None),
    "d40_12V":     dict(hopper="d40", slit=3.0e-3, volts=12.0),
    "d40_off":     dict(hopper="d40", slit=3.0e-3, volts=None),
    "t3_12V_l3":   dict(hopper="t3", slit=1.5e-3, volts=12.0, l=3.0, t_end=0.2),
    "t3_12V_l6":   dict(hopper="t3", slit=1.5e-3, volts=12.0, l=6.0),
    "t3_12V_E25":  dict(hopper="t3", slit=1.5e-3, volts=12.0, E=25e6, t_end=0.2),
}
DEFAULTS = dict(pos="mid", fill=0.5, gamma_w=1.0, mu_r=0.2, l=4.0, t_end=0.40, E=5e6, W=1.0e-3, z_top=10.0e-3, t_settle=0.04)


def walls(hopper, slit, z_top):
    """Hopper wall prisms in the x-z plane: list of (name, xlo, xhi, zlo, zhi, xz) for LAMMPS region prism."""
    out = []
    if hopper == "t3":
        k = (14.21e-3 - 0.75e-3) / 28e-3                    # inner face dx/dz: 64.3 deg from horizontal
        th = T_WALL * math.sqrt(1 + k ** 2)                 # horizontal thickness of a 0.79 mm sheet
        H = z_top + 3e-3 - Z_LIP
        out.append(("wR", slit / 2, slit / 2 + th, Z_LIP, Z_LIP + H, k * H))
        out.append(("wL", -slit / 2 - th, -slit / 2, Z_LIP, Z_LIP + H, -k * H))
    else:                                                    # MK-08: lips (+-1.5, 2) -> (+-10, 6), vertical above
        k = (10.0e-3 - 0.79e-3 - slit / 2) / 4.0e-3          # inner face of the lip
        th = T_WALL * math.sqrt(1 + k ** 2)
        H = 4.0e-3
        out.append(("wR", slit / 2, slit / 2 + th, Z_LIP, Z_LIP + H, k * H))
        out.append(("wL", -slit / 2 - th, -slit / 2, Z_LIP, Z_LIP + H, -k * H))
        out.append(("vR", 10.0e-3 - 0.79e-3, 10.0e-3, Z_LIP + H, z_top + 3e-3, 0.0))
        out.append(("vL", -10.0e-3, -10.0e-3 + 0.79e-3, Z_LIP + H, z_top + 3e-3, 0.0))
    return out


def inner_halfwidth(hopper, slit, z):
    if hopper == "t3":
        k = (14.21e-3 - 0.75e-3) / 28e-3
        return slit / 2 + k * (z - Z_LIP)
    k = (10.0e-3 - 0.79e-3 - slit / 2) / 4.0e-3
    return min(slit / 2 + k * (z - Z_LIP), 10.0e-3 - 0.79e-3)


def case_config(name):
    """A named case, or a named case with overrides appended as __key=value (e.g. t3_12V__l=6__gamma_w=2)."""
    base, *ov = name.split("__")
    c = dict(DEFAULTS, **CASES[base])
    for kv in ov:
        k, v = kv.split("=")
        try:
            c[k] = None if v == "none" else float(v)
        except ValueError:
            c[k] = v
    return c


def setup(name):
    global Z_LIP, X_CORD
    c = case_config(name)
    c["z_lip"] = c.get("z_lip") or LIP[c["hopper"]]
    Z_LIP = c["z_lip"]
    c["x_cord"] = c.get("x_cord") or XC[c["hopper"]]
    X_CORD = c["x_cord"]
    l, E, W, z_top = c["l"], c["E"], c["W"], c["z_top"]
    cdir = dem.fresh(os.path.join(dem.WORK, "hopper", name))
    # motion from MuJoCo
    import motor_mujoco as mm
    # t_stage: when the stage starts (s after the plug is pulled); t_off: when the driver brakes the motor (None = never)
    tab, info = mm.dem_motion(fill=c["fill"], volts=c["volts"] or 12.0, motor=c["volts"] is not None,
                              t_end=c["t_end"] + 0.01, t_stage=c.get("t_stage", 0.05), hopper=c["hopper"],
                              pos=c.get("pos", "mid"), t_off=c.get("t_off"))
    np.savetxt(os.path.join(cdir, "motion.csv"), tab, delimiter=",", fmt="%.7e")
    t_settle = c["t_settle"]
    # initial fill: RSA in the V from just above the lips to z_top, slit closed by a plug during the settle
    hop = c["hopper"]
    slit = c["slit"]
    d = dem.sample_diameters(400000, l, seed=21)
    vol_target = 0.0
    zs = np.linspace(Z_LIP, z_top, 200)
    area = np.trapezoid([2 * inner_halfwidth(hop, slit, z) for z in zs], zs)
    n = int(area * W * 0.42 / dem.mean_volume(l))
    d = d[:n]
    xr = inner_halfwidth(hop, slit, z_top)

    def inside(x, y, z, r):
        return (z - r > Z_LIP + 0.05e-3) and (abs(x) + r * 1.15 < inner_halfwidth(hop, slit, z - r)) and z + r < z_top

    pos, dia = dem.rsa_pack(inside, (-xr, xr, 0.0, W, Z_LIP, z_top), d, seed=4, tries=40, periodic_y=(0.0, W))
    x0, x1 = -21.0e-3, 16.0e-3
    box = (x0, x1, 0.0, W, -1.0e-3, z_top + 6e-3)
    dem.write_data(os.path.join(cdir, "init.data"), pos, dia, box)
    dt = dem.timestep(E, l, 0.20)
    gw = c["gamma_w"] * 1e-3
    m = dem.model(E=E, gamma_w=gw, mu=dem.MU_PP, mu_r=c["mu_r"], l=l)
    mw = dem.model(E=E, gamma_w=gw, mu=dem.MU_PW, mu_r=c["mu_r"], l=l)
    mc = dem.model(E=3.0e6, gamma_w=gw, mu=0.6, mu_r=c["mu_r"], l=l)              # silicone cord
    g_min = 0.5 * dem.D50_V * l                                                   # cord's lowest point (stands in for its give)
    L = []
    A = L.append
    A("units si\natom_style sphere\natom_modify map array\nboundary f p f\nnewton off\ncomm_modify vel yes")
    A("read_data init.data")
    A(f"pair_style granular\npair_coeff * * {m}")
    A("variable tt equal time")
    A(f"""python setup_motion input 2 SELF {t_settle} format pf here \"\"\"
import numpy as np
_M = {{}}
def setup_motion(lmp, t0):
    a = np.loadtxt('motion.csv', delimiter=',')
    _M['a'] = a
    _M['t0'] = t0
    return
\"\"\"""")
    A(f"python setup_motion invoke")
    for col, fn in ((2, "fxs"), (3, "fzs"), (4, "fxc"), (5, "fgap"), (1, "fvs")):
        A(f"""python {fn} input 1 v_tt return v_{fn} format ff here \"\"\"
def {fn}(t):
    a = _M['a']; s = t - _M['t0']
    if s <= 0: s = 0.0
    v = float(np.interp(s, a[:, 0], a[:, {col}]))
    {"return v" if fn != "fgap" else f"return max(v, {g_min:.6e}) + {R_CORD:.6e}"}
\"\"\"""")
        A(f"variable {fn} python {fn}")
    for nm, xlo, xhi, zlo, zhi, xz in walls(hop, slit, z_top):
        A(f"region {nm} prism {xlo:.6e} {xhi:.6e} -1e-3 {W + 1e-3:.6e} {zlo:.6e} {zhi:.6e} 0.0 {xz:.6e} 0.0 "
          f"side out move v_fxs NULL v_fzs units box")
        A(f"fix f{nm} all wall/gran/region granular {mw} region {nm}")
    A(f"region cord cylinder y {X_CORD:.6e} 0.0 {R_CORD:.6e} -1e-3 {W + 1e-3:.6e} side out move v_fxc NULL v_fgap units box")
    A(f"fix fcord all wall/gran/region granular {mc} region cord")
    A(f"region clamp block {X_CORD - 2e-3:.6e} {X_CORD + 2e-3:.6e} -1e-3 {W + 1e-3:.6e} {3.0e-3:.6e} {z_top + 6e-3:.6e} "
      f"side out move v_fxc NULL v_fzs units box")
    A(f"fix fclamp all wall/gran/region granular {mw} region clamp")
    A(f"region plug block {-slit/2 - 0.1e-3:.6e} {slit/2 + 0.1e-3:.6e} -1e-3 {W + 1e-3:.6e} {Z_LIP - 0.2e-3:.6e} {Z_LIP:.6e} "
      f"side out units box")
    A(f"fix fplug all wall/gran/region granular {mw} region plug")
    A(f"fix ftop all wall/gran granular {dem.model(E=E, gamma_w=0, mu=0, mu_r=0, l=l, cohesive=False)} zplane NULL {z_top + 5e-3:.6e}")
    A("fix g all gravity 9.81 vector 0 0 -1")
    A("fix nve all nve/sphere")
    A(f"neighbor {0.3 * dem.D50_V * l:.4e} bin\nneigh_modify delay 0 every 1 check yes")
    A(f"timestep {dt:.6e}")
    A(f"region exitb block {x0:.6e} {X_CORD - R_CORD - 1.0e-3:.6e} -1 1 -1 1 units box")
    A(f"region exitf block {13.0e-3:.6e} {x1:.6e} -1 1 -1 1 units box")
    A(f"region inhop block {-xr - 2e-3:.6e} {xr + 2e-3:.6e} -1 1 {Z_LIP:.6e} 1 units box")
    A(f"region wedge block {X_CORD - R_CORD:.6e} {-slit/2:.6e} -1 1 -1 {Z_LIP:.6e} units box")
    A(f"region front block {slit/2:.6e} {x1:.6e} -1 1 -1 {Z_LIP:.6e} units box")
    A(f"region refill block {-0.8*inner_halfwidth(hop, slit, z_top - 1.2e-3):.6e} {0.8*inner_halfwidth(hop, slit, z_top - 1.2e-3):.6e} "
      f"0 {W:.6e} {z_top - 1.6e-3:.6e} {z_top + 0.4e-3:.6e} units box")
    A(f"region toplev block -1 1 -1 1 {z_top - 2.0e-3:.6e} 1 units box")
    A("variable mhop equal mass(all,inhop)\nvariable mwedge equal mass(all,wedge)\nvariable mfront equal mass(all,front)")
    A("variable mall equal mass(all)\nvariable nall equal count(all)\nvariable ntop equal count(all,toplev)")
    A("variable mexb equal mass(all,exitb)\nvariable mexf equal mass(all,exitf)")
    A(f"region under block {-slit/2:.6e} {slit/2:.6e} -1 1 -1 {Z_LIP:.6e} units box")
    A("variable munder equal mass(all,under)")
    A("compute ke all ke")
    A("thermo_style custom step time atoms v_mhop v_mwedge v_mfront c_ke v_fvs v_fzs v_fgap")
    A(f"thermo {int(0.005/dt)}\nthermo_modify lost ignore norm no flush yes")
    # settle with the plug in, no motion
    A(f"run {int(t_settle / dt)}")
    A("unfix fplug")
    # the run, in 2 ms chunks: the bed's speed follows the stage (re-set only when it changes, so contact history on
    # the bed survives the steady part); after each chunk the mass that left behind the cord is logged and deleted,
    # and the top of the slice is topped up (new atoms as type 3, given PSD diameters, then type 1)
    tab = np.loadtxt(os.path.join(cdir, "motion.csv"), delimiter=",")
    nchunk = int(round(0.002 / dt))
    n_chunks = int(c["t_end"] / 0.002)
    ntop_full = int(2 * inner_halfwidth(hop, slit, z_top - 1e-3) * 2.0e-3 * W * 0.40 / dem.mean_volume(l))
    n_add = max(10, int(ntop_full * 0.25))
    mu_n = math.log(dem.D50_V * l) - 3 * dem.SIG ** 2
    lo, hi = dem.D_LO * l, dem.D_HI * l
    A(f"variable draw atom exp({mu_n:.6f}+{dem.SIG}*normal(0,1,91))")
    A(f"variable dclip atom (2*radius<{lo:.6e})*{lo:.6e}+(2*radius>{hi:.6e})*{hi:.6e}+(2*radius>={lo:.6e})*(2*radius<={hi:.6e})*2*radius")
    A('print "t m_exit m_exitf m_hop m_wedge m_front m_under m_all n_all" file exits.txt screen no')
    A(f"dump dd all custom {int(round(0.005 / dt))} dump.*.txt id type x y z radius vx vz")
    A("dump_modify dd sort id")
    v_prev = None
    for k in range(n_chunks):
        tm = (k + 0.5) * 0.002
        v = float(np.interp(tm, tab[:, 0], tab[:, 1]))
        v = round(v, 4)
        if v_prev is None or abs(v - v_prev) > 1e-5:
            if v_prev is not None:
                A("unfix fbed")
            A(f"fix fbed all wall/gran granular {mw} zplane 0.0 NULL shear x {-v:.6e}")
            v_prev = v
        A(f"run {nchunk} post no")
        A('print "${tt} ${mexb} ${mexf} ${mhop} ${mwedge} ${mfront} ${munder} ${mall} ${nall}" append exits.txt screen no')
        A("delete_atoms region exitb")
        A("delete_atoms region exitf")
        A(f'if "${{ntop}} < {int(0.6 * ntop_full)}" then "create_atoms 3 random {n_add} {1000 + k} refill overlap '
          f'{dem.D_HI*l*1.02:.6e} maxtry 40" "set type 3 diameter v_draw" "set type 3 diameter v_dclip" "set type 3 density {dem.RHO}" "set type 3 type 1"')
    A("write_dump all custom final.txt id type x y z radius vx vy vz modify sort id")
    with open(os.path.join(cdir, "in.lmp"), "w") as f:
        f.write("\n".join(x for x in L if x) + "\n")
    meta = dict(c, name=name, dt=dt, n0=len(pos), ntop_full=ntop_full, n_add=n_add, slit=slit, motor_info=info)
    json.dump(meta, open(os.path.join(cdir, "meta.json"), "w"), indent=1, default=float)
    return cdir, meta


def tag(name):
    """file-name form of a case name: t3_12V__l=6 -> t3_12V_l6"""
    return name.replace("__", "_").replace("=", "")


def in_vee(x, z, hop, slit):
    """True for atoms inside the hopper's V (above the lips, between the inner faces)."""
    hw = np.array([inner_halfwidth(hop, slit, zz) for zz in np.maximum(z, Z_LIP)])
    return (z > Z_LIP) & (np.abs(x) < hw + 0.2e-3)


def post(name, figure=True):
    """Discharge from the slit, the pile riding between slit and cord, what passes under the cord per mm of travel."""
    global Z_LIP, X_CORD
    cdir = os.path.join(dem.WORK, "hopper", name)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    hop, slit, W, l = meta["hopper"], meta["slit"], meta["W"], meta["l"]
    Z_LIP = meta.get("z_lip", 2.0e-3)                # runs before 14:58 UTC had the lips at 2 mm
    X_CORD = meta.get("x_cord", -17.0e-3)
    t_settle = meta["t_settle"]
    ex = np.loadtxt(os.path.join(cdir, "exits.txt"), skiprows=1, ndmin=2)
    t, m_b, m_f, m_hop, m_w, m_fr, m_u, m_all, n_all = ex.T
    mot = np.loadtxt(os.path.join(cdir, "motion.csv"), delimiter=",")
    s = np.clip(t - t_settle, 0, None)
    v = np.interp(s, mot[:, 0], mot[:, 1])
    x_trav = np.interp(s, mot[:, 0], np.r_[0, np.cumsum(0.5 * (mot[1:, 1] + mot[:-1, 1]) * np.diff(mot[:, 0]))])
    cum_b, cum_f = np.cumsum(m_b), np.cumsum(m_f)
    # dumps: mass outside the V (the riding pile + what is in flight) and the pile's height along x
    frames = dem.read_dumps(cdir, "dump.")
    dt = meta["dt"]
    tf, m_out_v, prof = [], [], []
    xb = np.arange(X_CORD - 3e-3, 8e-3, 0.25e-3)
    for step, d in frames:
        tt = step * dt
        m = dem.RHO * 4 / 3 * np.pi * d["radius"] ** 3
        inv = in_vee(d["x"], d["z"], hop, slit)
        tf.append(tt)
        m_out_v.append(m[~inv].sum())
        out = ~inv
        k = np.digitize(d["x"][out], xb)
        h = np.zeros(len(xb) + 1)
        np.maximum.at(h, k, d["z"][out] + d["radius"][out])
        prof.append(h[1:len(xb)])
    tf = np.array(tf)
    m_out_v = np.array(m_out_v)
    cum_at = lambda tt, c: np.interp(tt, t, c)
    discharged = m_out_v + cum_at(tf, cum_b) + cum_at(tf, cum_f)        # kg, per W of slit
    # what passes under the cord: areal density laid (kg/m2 = mg/mm2) per chunk, binned per 1 mm of travel
    dtc = np.diff(np.r_[t[0] - (t[1] - t[0]), t])
    moving = v > 0.5 * 0.040
    lam = np.where(moving, m_b / np.maximum(v * dtc, 1e-12) / W, 0.0)     # mg/mm2 per chunk
    xe = x_trav
    bins = np.arange(0, xe.max() + 1e-9, 1.0e-3)
    lam_bin, x_bin = [], []
    for a, b in zip(bins[:-1], bins[1:]):
        sel = (xe > a) & (xe <= b)
        if sel.sum() and moving[sel].all():
            lam_bin.append(m_b[sel].sum() / ((b - a) * W))
            x_bin.append(0.5 * (a + b))
    lam_bin, x_bin = np.array(lam_bin), np.array(x_bin)
    # start-up: first 1 mm bin with at least a quarter of the late mean
    late = lam_bin[len(lam_bin) // 2:] if len(lam_bin) >= 4 else lam_bin
    lam_late = float(late.mean()) if len(late) else 0.0
    i0 = int(np.argmax(lam_bin >= 0.25 * lam_late)) if lam_late > 0 else -1
    x_start = float(x_bin[i0]) if i0 >= 0 else None
    steady = lam_bin[i0 + 1:] if i0 >= 0 else np.array([])
    rate = np.gradient(discharged, tf) if len(tf) > 2 else np.zeros_like(tf)
    sel_late = tf > tf[-1] - 0.1
    res = dict(name=name, hopper=hop, slit_mm=slit * 1e3, z_lip_mm=Z_LIP * 1e3, z_top_mm=meta["z_top"] * 1e3,
               x_cord_mm=X_CORD * 1e3, volts=meta["volts"], l=l, gamma_w=meta["gamma_w"],
               mu_r=meta["mu_r"], E=meta["E"], t_end=float(t[-1]), travel_mm=float(x_trav[-1] * 1e3),
               t_off=meta.get("t_off"), t_stage=meta.get("t_stage", 0.05), fill=meta.get("fill"), pos=meta.get("pos", "mid"),
               discharged_mg_per_mm=float(discharged[-1] / W * 1e6 / 1e3),
               discharge_rate_early_mg_mm_s=float(np.max(rate) / W * 1e3) if len(rate) else 0.0,
               discharge_rate_late_mg_mm_s=float(rate[sel_late].mean() / W * 1e3) if sel_late.any() else 0.0,
               riding_pile_mg_per_mm=float(m_out_v[-1] / W * 1e3),
               passed_cord_mg_per_mm=float(cum_b[-1] / W * 1e3),
               spilled_front_mg_per_mm=float(cum_f[-1] / W * 1e3),
               start_mm=None if x_start is None else x_start * 1e3,
               laid_late_mg_mm2=lam_late, laid_late_solid_um=lam_late / dem.RHO * 1e6 * 1e-0 / 1e3 * 1e3,
               laid_cv_1mm=float(steady.std() / steady.mean()) if len(steady) > 2 and steady.mean() > 0 else None,
               gaps_1mm=int((steady == 0).sum()) if len(steady) else None, n_bins=int(len(steady)),
               n_final=int(n_all[-1]))
    # the sheet's top between the slit and the cord's pile (x -7..-2.5 mm), in the last frame
    if prof:
        sel_x = (xb[:-1] > -7.0e-3) & (xb[:-1] < -2.5e-3)
        res["sheet_top_mm"] = float(np.median(prof[-1][sel_x]) * 1e3)
    # areal density (mg/mm2) -> solid-equivalent thickness (um): mg/mm2 / (2.68 mg/mm3) * 1000
    res["laid_late_solid_um"] = lam_late / (dem.RHO * 1e-3) * 1e3 if lam_late else 0.0
    series = dict(t=t.tolist(), x_trav_mm=(x_trav * 1e3).tolist(), laid_mg_mm2=lam.tolist(),
                  tf=tf.tolist(), discharged_mg_per_mm=(discharged / W * 1e3).tolist(),
                  pile_mg_per_mm=(m_out_v / W * 1e3).tolist(), x_bin_mm=(x_bin * 1e3).tolist(),
                  laid_bin_mg_mm2=lam_bin.tolist(), prof_x_mm=(xb[:-1] * 1e3).tolist(),
                  prof_mm=[(p * 1e3).tolist() for p in prof[:: max(1, len(prof) // 8)]],
                  prof_t=tf[:: max(1, len(prof) // 8)].tolist())
    res["series"] = series
    dem.save_json(f"hopper_{tag(name)}.json", res)
    if figure:
        hopper_figure(cdir, res, frames[-1][1] if frames else None)
    return res


def hopper_figure(cdir, res, last):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    s = res["series"]
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    if last is not None:
        sp = np.sqrt(last["vx"] ** 2 + last["vz"] ** 2)
        sc = ax[0].scatter(last["x"] * 1e3, last["z"] * 1e3, s=(last["radius"] * 1e3 * 8) ** 2, c=np.clip(sp, 0, 0.08),
                           cmap="viridis", lw=0)
        plt.colorbar(sc, ax=ax[0], label="speed (m/s)")
        for nm, xlo, xhi, zlo, zhi, xz in walls(res["hopper"], res["slit_mm"] * 1e-3, res["z_top_mm"] * 1e-3):
            xs = np.array([xlo, xhi, xhi + xz, xlo + xz, xlo]) * 1e3
            zs = np.array([zlo, zlo, zhi, zhi, zlo]) * 1e3
            ax[0].fill(xs, zs, color="0.6")
        ax[0].add_patch(plt.Circle((X_CORD * 1e3, R_CORD * 1e3), R_CORD * 1e3, color="tab:red", alpha=0.6))
        ax[0].set_xlim(X_CORD * 1e3 - 3, 8)
        ax[0].set_ylim(-0.5, 12)
        ax[0].set_aspect("equal")
        ax[0].set_xlabel("x in the hopper's frame (mm); the bed moves to -x")
        ax[0].set_ylabel("z (mm)")
        ax[0].set_title(f"{res['name']}: end of run")
    ax[1].plot(s["tf"], s["discharged_mg_per_mm"], label="out of the slit (cumulative)")
    ax[1].plot(s["tf"], s["pile_mg_per_mm"], label="riding between slit and cord")
    tt = np.array(s["t"])
    ax[1].plot(tt, np.cumsum(np.array(s["laid_mg_mm2"]) * 0) + 0, alpha=0)
    ax[1].set_xlabel("time (s)")
    ax[1].set_ylabel("mg per mm of slit")
    ax[1].legend(fontsize=8)
    ax[2].bar(s["x_bin_mm"], s["laid_bin_mg_mm2"], width=0.9)
    ax[2].set_xlabel("travel (mm)")
    ax[2].set_ylabel("passed under the cord (mg/mm²)")
    fig.tight_layout()
    fig.savefig(os.path.join(dem.OUT, f"hopper_{tag(res['name'])}.png"), dpi=110)
    plt.close(fig)


def motor_label(v):
    return "off" if v is None else "%g V" % v


def table():
    """hopper_table.md and hopper_compare.png from every hopper_*.json."""
    import glob
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import budget
    rows = []
    for f in sorted(glob.glob(os.path.join(dem.OUT, "hopper_*.json"))):
        r = json.load(open(f))
        if "series" in r:
            rows.append(r)
    rows.sort(key=budget.order)                    # as drawn first, then one change at a time, the Ø40 last
    f_ = lambda v, p=1: "–" if v is None else f"{v:.{p}f}"
    md = ["| Run | hopper | lips (mm) | motor | Γ (mJ/m²) | l | run (s) | travel (mm) | out of the slit (mg/mm) "
          "| late rate (mg/mm/s) | sheet top (mm) | sheet reaches the cord at (mm) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        mot = motor_label(r["volts"])
        if r.get("t_off") is not None:
            mot += f", braked at {r['t_off']:g} s"
        if (r.get("t_stage") or 0.05) >= r["t_end"]:
            mot += ", stage still"
        sheet = r.get("sheet_top_mm")
        md.append(f"| `{tag(r['name'])}` | {r['hopper']} | {f_(r.get('z_lip_mm'))} | {mot} | "
                  f"{r['gamma_w']:g} | {r['l']:g} | {r['t_end']:.2f} | {r['travel_mm']:.1f} | "
                  f"{r['discharged_mg_per_mm']:.1f} | {r['discharge_rate_late_mg_mm_s']:.0f} | "
                  f"{'–' if not sheet else f'{sheet:.2f}'} | {f_(r['start_mm'])} |")
    with open(os.path.join(dem.OUT, "hopper_table.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")
    fig, ax = plt.subplots(1, 2, figsize=(12, 4))
    for r in rows:
        s = r["series"]
        ax[0].plot(s["tf"], s["discharged_mg_per_mm"], label=tag(r["name"]))
        if s["prof_mm"]:
            ax[1].plot(s["prof_x_mm"], s["prof_mm"][-1], label=f"{tag(r['name'])}, t {s['prof_t'][-1]:.2f} s")
    ax[0].set_xlabel("time (s)")
    ax[0].set_ylabel("out of the slit (mg per mm of slit)")
    ax[1].set_xlabel("x in the hopper's frame (mm): slit at 0, cord at the left")
    ax[1].set_ylabel("top of the powder outside the hopper (mm)")
    for a_ in ax:
        a_.legend(frameon=False, fontsize=7)
        a_.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(dem.OUT, "hopper_compare.png"), dpi=130)
    print("\n".join(md))



SERIES = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")   # fixed order
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"


def figure_summary():
    """hopper_summary.png: (a) what leaves the slit against time for each motor schedule, as drawn; (b) the outflow
    rate against the lip gap at 12 V; (c) the slit raised 8 mm, so nothing bridges to the bed."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    load = lambda n: json.load(open(os.path.join(dem.OUT, f"hopper_{tag(n)}.json")))
    have = lambda n: os.path.exists(os.path.join(dem.OUT, f"hopper_{tag(n)}.json"))
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4), gridspec_kw=dict(width_ratios=[1.6, 1, 1.1]))
    a = ax[0]
    sched = [("t3_12V__l=6__t_end=0.8__z_top=0.007", "12 V, whole stroke (as drawn)", "12 V"),
             ("t3_7.5V__l=6__t_end=0.4__z_top=0.007", "7.5 V, whole stroke", "7.5 V"),
             ("t3_6V__l=6__t_end=0.4__z_top=0.007", "6 V, whole stroke", "6 V"),
             ("t3_off__l=6__t_end=0.4__z_top=0.007", "motor off", "off"),
             ("t3_12V__l=6__t_end=0.6__z_top=0.007__t_off=0.3", "12 V, braked at 0.3 s", "braked at 0.3 s"),
             ("t3_12V__l=6__t_end=0.3__z_top=0.007__t_stage=5", "12 V, stage still", "still"),
             ("t3_12V__l=6__t_end=0.5__z_top=0.007__t_off=0.15", "12 V, braked at 0.15 s", "braked at 0.15 s")]
    for (n, lab, short), col in zip(sched, SERIES):
        if not have(n):
            continue
        r = load(n)
        tt = np.array(r["series"]["tf"]) - 0.04
        y = np.array(r["series"]["discharged_mg_per_mm"])
        a.plot(tt, y, color=col, lw=2, label=lab)
        dy = {"7.5 V": 4, "6 V": -5}.get(short, 0)                      # the two end close together
        a.annotate(short, (tt[-1], y[-1]), xytext=(4, dy), textcoords="offset points", fontsize=8, color=INK, va="center")
        if r.get("t_off") is not None:
            a.axvline(r["t_off"], color=INK2, lw=1, ls=":")
            a.text(r["t_off"] + 0.005, 0.02, "brake", fontsize=8, color=INK2, va="bottom", transform=a.get_xaxis_transform())
    a.axvline(0.05, color=INK2, lw=1, ls=":")
    a.text(0.055, 0.02, "stage", fontsize=8, color=INK2, va="bottom", transform=a.get_xaxis_transform())
    a.set_xlabel("time since the motor was switched on (s); the stage starts at 0.05 s, then 40 mm/s", color=INK2)
    a.set_ylabel("out of the slit (mg per mm of slit)", color=INK2)
    a.set_title("(a) T3 as drawn (lips 1.0 mm up), by motor schedule", fontsize=10, color=INK, loc="left")
    a.set_xlim(0, None)
    b = ax[1]
    gaps = [(0.5, "t3_12V__l=6__t_end=0.4__z_top=0.007__z_lip=0.0005"), (1.0, "t3_12V__l=6__t_end=0.8__z_top=0.007"),
            (2.0, "t3_12V__l=6__z_lip=0.002")]
    pts = [(g, load(n)["discharge_rate_late_mg_mm_s"]) for g, n in gaps if have(n)]
    if pts:
        g_, q_ = zip(*pts)
        b.plot(g_, q_, "o", color=SERIES[0], ms=8)
        for g, q in pts:
            b.annotate(f"{q:.0f}", (g, q), xytext=(6, -3), textcoords="offset points", fontsize=8, color=INK)
        gg = np.linspace(0, 2.2, 10)
        b.plot(gg, 0.98 * 40.0 * gg, color=INK2, lw=1, ls="--")
        b.text(1.25, 0.98 * 40 * 1.25 - 12, "sheet as thick as the gap\nat 0.98 mg/mm² per mm, 40 mm/s", fontsize=8, color=INK2)
    b.set_xlim(0, 2.3)
    b.set_ylim(0, None)
    b.set_xlabel("lip gap above the powder plane (mm)", color=INK2)
    b.set_ylabel("outflow while moving (mg per mm of slit per s)", color=INK2)
    b.set_title("(b) 12 V: the gap sets the outflow", fontsize=10, color=INK, loc="left")
    c = ax[2]
    free = [("t3_12V__l=6__t_end=0.3__z_lip=0.008__z_top=0.014", "12 V"), ("t3_6V__l=6__t_end=0.3__z_lip=0.008__z_top=0.014", "6 V"),
            ("t3_off__l=6__t_end=0.3__z_lip=0.008__z_top=0.014", "motor off")]
    for (n, lab), col in zip(free, (SERIES[0], SERIES[2], SERIES[3])):   # the same colors as in (a)
        if not have(n):
            continue
        r = load(n)
        tt = np.array(r["series"]["tf"]) - 0.04
        y = np.array(r["series"]["discharged_mg_per_mm"])
        c.plot(tt, y, color=col, lw=2, label=lab)
        c.annotate(lab, (tt[-1], y[-1]), xytext=(4, 0), textcoords="offset points", fontsize=8, color=INK, va="center")
    c.set_xlim(0, None)
    c.set_xlabel("time since the motor was switched on (s)", color=INK2)
    c.set_ylabel("out of the slit (mg per mm of slit)", color=INK2)
    c.set_title("(c) slit 8 mm up: free discharge", fontsize=10, color=INK, loc="left")
    for a_ in ax:
        a_.spines[["top", "right"]].set_visible(False)
        a_.spines[["left", "bottom"]].set_color("#c2c2c2")
        a_.tick_params(colors=INK2, labelsize=8)
        a_.grid(True, color=GRID, lw=0.6)
        a_.set_axisbelow(True)
        if len(a_.get_legend_handles_labels()[0]) > 1:
            a_.legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(dem.OUT, "hopper_summary.png"), dpi=130)
    plt.close(fig)

def animate(name, every=2, out=None):
    """hopper_<case>.gif: the slice through the run (every n-th 5 ms frame), colored by speed."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter
    global Z_LIP, X_CORD
    cdir = os.path.join(dem.WORK, "hopper", name)
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    Z_LIP = meta.get("z_lip", 2.0e-3)
    X_CORD = meta.get("x_cord", -17.0e-3)
    frames = dem.read_dumps(cdir, "dump.")[::every]
    mot = np.loadtxt(os.path.join(cdir, "motion.csv"), delimiter=",")
    fig, ax = plt.subplots(figsize=(9, 3.4))
    sc = ax.scatter([], [], s=4, c=[], cmap="viridis", vmin=0, vmax=0.06, lw=0)
    polys = []
    for nm, xlo, xhi, zlo, zhi, xz in walls(meta["hopper"], meta["slit"], meta["z_top"]):
        polys.append(ax.fill([], [], color="0.6")[0])
    cord = plt.Circle((X_CORD * 1e3, R_CORD * 1e3), R_CORD * 1e3, color="tab:red", alpha=0.6)
    ax.add_patch(cord)
    ax.set_xlim(X_CORD * 1e3 - 3, 7)
    ax.set_ylim(-0.3, meta["z_top"] * 1e3 + 1)
    ax.set_aspect("equal")
    ax.set_xlabel("x in the hopper's frame (mm); the bed slides to the left at the stage's speed")
    ax.set_ylabel("z (mm)")
    ttl = ax.set_title("")
    wl = walls(meta["hopper"], meta["slit"], meta["z_top"])

    def upd(i):
        step, d = frames[i]
        t = step * meta["dt"]
        s_ = max(t - meta["t_settle"], 0.0)
        xs = np.interp(s_, mot[:, 0], mot[:, 2]) if t > meta["t_settle"] else 0.0
        zs = np.interp(s_, mot[:, 0], mot[:, 3]) if t > meta["t_settle"] else 0.0
        gap = max(np.interp(s_, mot[:, 0], mot[:, 5]), 0.5 * dem.D50_V * meta["l"])
        xc = np.interp(s_, mot[:, 0], mot[:, 4]) if t > meta["t_settle"] else 0.0
        sc.set_offsets(np.c_[d["x"] * 1e3, d["z"] * 1e3])
        sc.set_sizes((d["radius"] * 1e3 * 26) ** 2)
        sc.set_array(np.hypot(d["vx"], d["vz"]))
        for p, (nm, xlo, xhi, zlo, zhi, xz) in zip(polys, wl):
            xx = np.array([xlo, xhi, xhi + xz, xlo + xz]) + xs
            zz = np.array([zlo, zlo, zhi, zhi]) + zs
            p.set_xy(np.c_[xx * 1e3, zz * 1e3])
        cord.center = ((X_CORD + xc) * 1e3, (gap + R_CORD) * 1e3)
        v = np.interp(s_, mot[:, 0], mot[:, 1])
        ttl.set_text(f"{tag(name)}   t = {t:.3f} s   stage {v * 1e3:.0f} mm/s")
        return [sc, cord, ttl] + polys

    fig.tight_layout()
    anim = FuncAnimation(fig, upd, frames=len(frames), blit=False)
    path = out or os.path.join(dem.OUT, f"hopper_{tag(name)}.gif")
    anim.save(path, writer=PillowWriter(fps=12), dpi=70)
    plt.close(fig)
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["setup", "run", "post", "table", "gif", "summary"])
    ap.add_argument("--case")
    ap.add_argument("--np", type=int, default=1)
    a = ap.parse_args()
    if a.cmd in ("setup", "run"):
        cdir, meta = setup(a.case)
        print("n0", meta["n0"], "dt", meta["dt"])
        if a.cmd == "run":
            rc, wall = dem.run_lammps(cdir, np_=a.np)
            print(a.case, "rc", rc, "wall min", wall / 60)
            r = post(a.case)
            print({k: v for k, v in r.items() if k != "series"})
    if a.cmd == "table":
        table()
        figure_summary()
    if a.cmd == "summary":
        figure_summary()
    if a.cmd == "gif":
        print(animate(a.case))
    if a.cmd == "post":
        r = post(a.case)
        print({k: v for k, v in r.items() if k != "series"})
