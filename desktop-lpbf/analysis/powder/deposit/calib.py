"""Calibration of the powder model (issue #346, item 1): heaps and funnels against published Al LPBF powder data.

Tests (LAMMPS, coarse-grained by l; dem.py has the scaling):
  heap   -- powder poured from a narrow stream onto a table (plane strain: periodic in y), the slope fitted on both
            flanks. Two tables: 5 mm (Girnth et al. 2024's miniaturised test: 500 um orifice onto a 5 mm table,
            60.7 +- 4.6 deg for AlSi10Mg) and 20 mm (a standard-size heap; Kraner et al. 2020: 45 deg for
            gas-atomised AlSi10Mg, ASTM-type). The small heap is cohesion-led, the large one friction-led, so the two
            pin Gamma and mu_r together.
  funnel -- Hall (2.54 mm orifice) and Carney (5.08 mm) cones, 60 deg included angle, a quarter of the cone between
            frictionless symmetry planes. Mass flow rate against Kraner (Hall 0.95 g/s, AlSi10Mg) and Munoz-Lerma et
            al. 2018 (fine AlSi7Mg, D50 31 um: no Hall flow, Carney 15.3 s/50 g = 3.3 g/s).

    python calib.py heap --table 5 --l 8 --gamma 1.0 --mur 0.1
    python calib.py grid --l 8            # the Gamma x mu_r sensitivity grid on both tables
    python calib.py funnel --orifice 2.54 --l 4 --gamma 1.0 --mur 0.1
    python calib.py table                 # writes out/powder/deposit/calibration.md
"""
import argparse
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dem  # noqa: E402

PSD_CLASSES = 8


def poly_spec(l):
    """fix pour 'diam poly' classes: diameters and number fractions from the truncated PSD."""
    d = dem.sample_diameters(200000, l, seed=7)
    edges = np.quantile(d, np.linspace(0, 1, PSD_CLASSES + 1))
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        s = d[(d >= a) & (d <= b)]
        out.append((float(np.mean(s ** 3) ** (1 / 3)), len(s) / len(d)))
    tot = sum(p for _, p in out)
    return [(dd, p / tot) for dd, p in out]


def heap_case(table_mm, l, gamma_mj, mur, E=None, mu=dem.MU_PP, tag=None, frac=0.22):
    E = E or dem.E_SIM
    name = tag or f"heap_T{table_mm:g}_l{l:g}_G{gamma_mj:g}_r{mur:g}_E{E/1e6:g}"
    cdir = dem.fresh(os.path.join(dem.WORK, "calib", name))
    d50 = dem.D50_V * l
    W = max(8 * d50, 0.6e-3)                        # periodic width
    T = table_mm * 1e-3
    hmax = 0.5 * T * math.tan(math.radians(72))     # room for a steep heap
    vheap = 0.5 * T * (0.5 * T * math.tan(math.radians(65))) * W   # heap bulk volume at 65 deg
    vpour = 2.2 * vheap * 0.55                       # solid volume poured (the surplus spills off the edges)
    npart = int(vpour / dem.mean_volume(l))
    x0, x1 = -0.5 * T - 3e-3, 0.5 * T + 3e-3
    z0, z1 = -2e-3, hmax + 4e-3
    dt = dem.timestep(E, l, frac)
    pol = poly_spec(l)
    m = dem.model(E=E, gamma_w=gamma_mj * 1e-3, mu=mu, mu_r=mur, l=l)
    mw = dem.model(E=E, gamma_w=gamma_mj * 1e-3, mu=dem.MU_PW, mu_r=mur, l=l)
    # pour: a stream 1 mm wide falling from ~1 mm above the heap's top; fix pour refills its 3 mm-tall region each
    # time the last batch has fallen through it (at ~0.4 m/s: every ~8 ms)
    ins_w = max(1.0e-3, 4 * d50)
    zin0 = hmax + 1.0e-3
    h_ins = 3.0e-3
    n_batch = 0.20 * ins_w * W * h_ins / dem.mean_volume(l)
    t_batch = h_ins / 0.45
    t_fill = (npart / max(n_batch, 1.0)) * t_batch * 1.15 + 0.02
    L = []
    A = L.append
    A("units si\natom_style sphere\natom_modify map array\nboundary f p f\nnewton off\ncomm_modify vel yes")
    A(f"region box block {x0:.6e} {x1:.6e} 0 {W:.6e} {z0:.6e} {zin0 + h_ins + 0.5e-3:.6e} units box")
    A("create_box 1 box")
    A(f"pair_style granular\npair_coeff * * {m}")
    A(f"region tab block {-0.5*T:.6e} {0.5*T:.6e} -1 1 {-1.0e-3:.6e} 0.0 units box")
    A(f"fix wt all wall/gran/region granular {mw} region tab")
    A(f"region ins block {-ins_w/2:.6e} {ins_w/2:.6e} 0 {W:.6e} {zin0:.6e} {zin0 + h_ins:.6e} units box")
    A("fix g all gravity 9.81 vector 0 0 -1")
    poly = " ".join(f"{dd:.6e} {p:.6f}" for dd, p in pol)
    A(f"fix p all pour {npart} 1 4767548 region ins diam poly {len(pol)} {poly} dens {dem.RHO} {dem.RHO} "
      f"vol 0.25 300 vel 0 0 0 0 -0.30")
    A("fix nve all nve/sphere")
    A(f"region drop block {x0:.6e} {x1:.6e} -1 1 {z0:.6e} {-1.0e-3:.6e} units box")
    A(f"neighbor {0.3*d50:.4e} bin\nneigh_modify delay 0 every 1 check yes")
    A(f"timestep {dt:.6e}")
    A("compute ke all ke")
    A("thermo_style custom step time atoms c_ke")
    A("thermo 5000\nthermo_modify lost ignore")
    n_fill = int(t_fill / dt)
    n_chunk = 5000
    A(f"label loop\nvariable i loop {int(n_fill / n_chunk) + 1}\nrun {n_chunk}\ndelete_atoms region drop\nnext i\njump SELF loop")
    A("unfix p")
    A(f"run {int(0.06 / dt)}")                         # let the heap settle 60 ms after the last insertion
    A(f"delete_atoms region drop")
    A("write_dump all custom final.txt id type x y z radius vx vy vz modify sort id")
    with open(os.path.join(cdir, "in.lmp"), "w") as f:
        f.write("\n".join(L) + "\n")
    meta = dict(name=name, test="heap", table_mm=table_mm, l=l, gamma_w_mJ=gamma_mj, mu_r=mur, mu=mu, E=E, dt=dt,
                npart=npart, W=W, t_fill=t_fill, d50=d50)
    json.dump(meta, open(os.path.join(cdir, "meta.json"), "w"), indent=1)
    return name, cdir, meta


def heap_post(cdir):
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    d = dem.read_dump(os.path.join(cdir, "final.txt"))
    x, z, r = d["x"], d["z"], d["radius"]
    T = meta["table_mm"] * 1e-3
    on = (z > 0) & (np.abs(x) < 0.5 * T + 0.5e-3)
    # surface profile: top of the highest particle in 0.5 d50 bins
    bw = 0.5 * meta["d50"]
    edges = np.arange(-0.5 * T, 0.5 * T + bw, bw)
    xc, zs = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        s = on & (x >= a) & (x < b)
        if s.any():
            xc.append(0.5 * (a + b))
            zs.append(np.max(z[s] + r[s]))
    xc, zs = np.array(xc), np.array(zs)
    H = zs.max() if len(zs) else 0.0
    ang = []
    for side in (-1, 1):
        s = (np.sign(xc) == side) & (zs > 0.2 * H) & (zs < 0.8 * H)
        if s.sum() >= 4:
            k = np.polyfit(xc[s], zs[s], 1)[0]
            ang.append(math.degrees(math.atan(abs(k))))
    vol = np.sum(4 / 3 * np.pi * r[on] ** 3)
    bulk = 0.0
    # heap mean packing: solid volume / area under the profile x W
    area = np.trapezoid(np.clip(zs, 0, None), xc) if len(xc) > 1 else float("nan")
    phi = vol / (area * meta["W"]) if area > 0 else float("nan")
    wall = json.load(open(os.path.join(cdir, "wall.json")))
    res = dict(meta, angle_deg=float(np.mean(ang)) if ang else float("nan"), angles=ang, height_mm=H * 1e3,
               angle_from_height_deg=math.degrees(math.atan(2 * H / T)),
               packing=float(phi), n_on_table=int(on.sum()), wall_s=wall["wall_s"], rc=wall["returncode"],
               profile=dict(x_mm=(xc * 1e3).tolist(), z_mm=(zs * 1e3).tolist()))
    return res


def run_heap(args):
    table_mm, l, g, mur, E = args
    name, cdir, meta = heap_case(table_mm, l, g, mur, E)
    rc, wall = dem.run_lammps(cdir)
    if rc != 0:
        return dict(meta, rc=rc, error=open(os.path.join(cdir, "log.lammps")).read()[-800:])
    res = heap_post(cdir)
    dem.save_json(f"calib_{name}.json", res)
    print(f"{name}: angle {res['angle_deg']:.1f} deg, H {res['height_mm']:.2f} mm, phi {res['packing']:.3f}, "
          f"{wall/60:.1f} min", flush=True)
    return res


# ------------------------------------------------------------------ funnel ----------------------------------------
def funnel_case(orifice_mm, l, gamma_mj, mur, E=None, head_mm=6.0, t_run=0.25, frac=0.22, tag=None):
    """Quarter of a 60 deg (included) cone with the orifice at z 0; frictionless symmetry planes x=0, y=0."""
    E = E or dem.E_SIM
    name = tag or f"funnel_D{orifice_mm:g}_l{l:g}_G{gamma_mj:g}_r{mur:g}_E{E/1e6:g}"
    cdir = dem.fresh(os.path.join(dem.WORK, "calib", name))
    r0 = 0.5 * orifice_mm * 1e-3
    H = head_mm * 1e-3
    tan30 = math.tan(math.radians(30))
    R = r0 + H * tan30
    # pack the quarter cone by RSA
    d = dem.sample_diameters(int(0.25 * math.pi / 3 * H * (r0 ** 2 + r0 * R + R ** 2) * 0.62 / dem.mean_volume(l)) + 10, l, seed=5)

    def inside(x, y, z, r):
        rad = math.hypot(x, y)
        return x >= r and y >= r and (rad + r / math.cos(math.radians(30))) <= r0 + z * tan30 and z >= r + 0.05e-3

    pos, dia = dem.rsa_pack(inside, (0, R, 0, R, 0, H), d, seed=11, tries=80)
    box = (-0.1e-3, R + 0.5e-3, -0.1e-3, R + 0.5e-3, -8e-3, H + 2e-3)
    dem.write_data(os.path.join(cdir, "init.data"), pos, dia, box)
    dt = dem.timestep(E, l, frac)
    m = dem.model(E=E, gamma_w=gamma_mj * 1e-3, mu=dem.MU_PP, mu_r=mur, l=l)
    mw = dem.model(E=E, gamma_w=gamma_mj * 1e-3, mu=dem.MU_PW, mu_r=mur, l=l)
    msym = dem.model(E=E, gamma_w=0.0, mu=0.0, mu_r=0.0, l=l, cohesive=False)
    L = []
    A = L.append
    A("units si\natom_style sphere\natom_modify map array\nboundary f f f\nnewton off\ncomm_modify vel yes")
    A("read_data init.data")
    A(f"pair_style granular\npair_coeff * * {m}")
    # cone wall: LAMMPS 'cone' region along z, radius r0 at z=0 to R at z=H (+ extension), particles inside (side in)
    Hc = H + 1.5e-3
    A(f"region cone cone z 0 0 {r0:.6e} {r0 + Hc*tan30:.6e} 0.0 {Hc:.6e} side in units box open 1 open 2")
    A(f"fix wc all wall/gran/region granular {mw} region cone")
    A(f"fix sx all wall/gran granular {msym} xplane 0.0 NULL")
    A(f"fix sy all wall/gran granular {msym} yplane 0.0 NULL")
    A("fix g all gravity 9.81 vector 0 0 -1")
    A("fix nve all nve/sphere")
    A(f"region below block -1 1 -1 1 -1 {-3.0e-3:.6e} units box")
    A(f"neighbor {0.3*dem.D50_V*l:.4e} bin\nneigh_modify delay 0 every 1 check yes")
    A(f"timestep {dt:.6e}")
    # settle with the orifice closed (a plug wall at z 0), then open it
    A(f"fix plug all wall/gran granular {mw} zplane 0.0 NULL")
    A(f"run {int(0.03/dt)}")
    A("unfix plug")
    A("variable mout equal mass(all,below)")
    A("variable tt equal time")
    A(f"fix mo all print {max(1, int(0.002/dt))} \"${{tt}} $(mass(all))\" file mass.txt screen no")
    A("thermo_style custom step time atoms")
    A(f"thermo {int(0.01/dt)}\nthermo_modify lost ignore")
    n_run = int(t_run / dt)
    A(f"label loop\nvariable i loop {int(n_run/4000)+1}\nrun 4000\ndelete_atoms region below\nnext i\njump SELF loop")
    with open(os.path.join(cdir, "in.lmp"), "w") as f:
        f.write("\n".join(L) + "\n")
    meta = dict(name=name, test="funnel", orifice_mm=orifice_mm, l=l, gamma_w_mJ=gamma_mj, mu_r=mur, E=E, dt=dt,
                npart=len(pos), head_mm=head_mm, t_run=t_run)
    json.dump(meta, open(os.path.join(cdir, "meta.json"), "w"), indent=1)
    return name, cdir, meta


def funnel_post(cdir):
    meta = json.load(open(os.path.join(cdir, "meta.json")))
    a = np.loadtxt(os.path.join(cdir, "mass.txt"))
    t, m = a[:, 0], a[:, 1]
    t0 = t[0]
    tt = t - t0
    dm = m[0] - m                              # discharged mass (quarter)
    # steady rate: fit between 25 % and 75 % of the discharged total, or over the window if it never empties
    s = (dm > 0.2 * dm[-1]) & (dm < 0.7 * dm[-1])
    rate = float(np.polyfit(tt[s], dm[s], 1)[0] * 4) if s.sum() > 3 else 0.0      # full cone, kg/s
    flowed = float(dm[-1] / m[0])
    wall = json.load(open(os.path.join(cdir, "wall.json")))
    res = dict(meta, rate_g_s=rate * 1e3, time_50g_s=(0.05 / rate) if rate > 0 else None, fraction_out=flowed,
               wall_s=wall["wall_s"], rc=wall["returncode"], t=tt.tolist()[::5], discharged_g=(4e3 * dm).tolist()[::5])
    return res


def run_funnel(args):
    D, l, g, mur, E = args
    name, cdir, meta = funnel_case(D, l, g, mur, E)
    rc, wall = dem.run_lammps(cdir)
    if rc != 0:
        return dict(meta, rc=rc, error=open(os.path.join(cdir, "log.lammps")).read()[-800:])
    res = funnel_post(cdir)
    dem.save_json(f"calib_{name}.json", res)
    print(f"{name}: {res['rate_g_s']:.2f} g/s, {res['fraction_out']*100:.0f} % out, {wall/60:.1f} min", flush=True)
    return res


def table():
    """calibration.md rows and calib.png from every calib_*.json in OUT."""
    import glob
    heaps, funnels = [], []
    for f in sorted(glob.glob(os.path.join(dem.OUT, "calib_*.json"))):
        r = json.load(open(f))
        if r.get("test") == "heap" and "angle_from_height_deg" not in r:
            r["angle_from_height_deg"] = math.degrees(math.atan(2 * r["height_mm"] / r["table_mm"]))
        (heaps if r.get("test") == "heap" else funnels).append(r)
    lines = ["| Test | l | Γ (mJ/m²) | μ_r | AoR from height (°) | flank slope (°) | heap packing | wall (min) |",
             "|---|---|---|---|---|---|---|---|"]
    for r in sorted(heaps, key=lambda r: (r["table_mm"], r["l"], r["gamma_w_mJ"], r["mu_r"])):
        lines.append(f"| heap, {r['table_mm']:g} mm table | {r['l']:g} | {r['gamma_w_mJ']:g} | {r['mu_r']:g} | "
                     f"{r.get('angle_from_height_deg', float('nan')):.1f} | {r['angle_deg']:.1f} | {r['packing']:.2f} | "
                     f"{r['wall_s']/60:.0f} |")
    lines += ["", "| Test | l | Γ (mJ/m²) | μ_r | rate (g/s) | s per 50 g | out of the cone in 0.25 s | wall (min) |",
              "|---|---|---|---|---|---|---|---|"]
    for r in sorted(funnels, key=lambda r: (r["orifice_mm"], r["l"], r["gamma_w_mJ"], r["mu_r"])):
        nm = "Hall" if abs(r["orifice_mm"] - 2.54) < 0.1 else ("Carney" if abs(r["orifice_mm"] - 5.08) < 0.1 else "cone")
        arched = r["fraction_out"] < 0.10
        t50 = "arched" if arched or not r.get("time_50g_s") else f"{r['time_50g_s']:.0f}"
        rate = "–" if arched else f"{r['rate_g_s']:.2f}"
        lines.append(f"| {nm} ({r['orifice_mm']:g} mm) | {r['l']:g} | {r['gamma_w_mJ']:g} | {r['mu_r']:g} | "
                     f"{rate} | {t50} | {r['fraction_out']:.0%} | {r['wall_s']/60:.0f} |")
    md = "\n".join(lines)
    with open(os.path.join(dem.OUT, "calibration_table.md"), "w") as f:
        f.write(md + "\n")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
        for mur, c in ((0.1, "#1f77b4"), (0.2, "#2ca02c"), (0.3, "#9467bd"), (0.4, "#d62728")):
            for l, mk in ((4.0, "o-"), (8.0, "s--")):
                rr = sorted([r for r in heaps if abs(r["mu_r"] - mur) < 1e-6 and r["l"] == l and r["table_mm"] == 5.0],
                            key=lambda r: r["gamma_w_mJ"])
                if rr:
                    ax[0].plot([r["gamma_w_mJ"] for r in rr], [r.get("angle_from_height_deg", np.nan) for r in rr], mk,
                               color=c, label=f"μ_r {mur:g}, l {l:g}")
        ax[0].axhspan(60.7 - 4.6, 60.7 + 4.6, color="0.85", label="Girnth 2024, 5 mm table")
        ax[0].axhline(45, color="0.5", ls=":", label="Kraner 2020 (ASTM, larger heap)")
        ax[0].set_xscale("log", base=2)
        ax[0].set_xlabel("work of adhesion Γ (mJ/m²)")
        ax[0].set_ylabel("angle of repose, from height (°)")
        ax[0].legend(frameon=False, fontsize=7)
        for D, c in ((2.54, "#d62728"), (5.08, "#1f77b4")):
            rr = sorted([r for r in funnels if abs(r["orifice_mm"] - D) < 0.1], key=lambda r: r["gamma_w_mJ"])
            if rr:
                ax[1].plot([r["gamma_w_mJ"] for r in rr], [r["rate_g_s"] if r["fraction_out"] >= 0.1 else 0.0
                                                            for r in rr], "o-", color=c,
                           label=f"{'Hall' if D < 3 else 'Carney'} {D:g} mm (l {rr[0]['l']:g})")
        ax[1].axhline(0.95, color="#d62728", ls=":", label="Kraner 2020 Hall, 0.95 g/s")
        ax[1].axhline(3.3, color="#1f77b4", ls=":", label="Muñiz-Lerma 2018 Carney, 3.3 g/s")
        ax[1].set_xscale("symlog", linthresh=0.25)
        ax[1].set_xlabel("work of adhesion Γ (mJ/m²)")
        ax[1].set_ylabel("mass flow (g/s)")
        ax[1].legend(frameon=False, fontsize=7)
        for a_ in ax:
            a_.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(os.path.join(dem.OUT, "calib.png"), dpi=140)
    except ImportError:
        pass
    print(md)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["heap", "grid", "funnel", "post", "table"])
    ap.add_argument("--table", type=float, default=5.0)
    ap.add_argument("--orifice", type=float, default=2.54)
    ap.add_argument("--l", type=float, default=8.0)
    ap.add_argument("--gamma", type=float, default=1.0, help="work of adhesion, mJ/m2")
    ap.add_argument("--mur", type=float, default=0.1)
    ap.add_argument("--E", type=float, default=dem.E_SIM)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--gammas", default="0.25,0.5,1.0,2.0")
    ap.add_argument("--murs", default="0.05,0.1,0.2")
    ap.add_argument("--tables", default="5,20")
    ap.add_argument("--case")
    a = ap.parse_args()
    if a.cmd == "heap":
        run_heap((a.table, a.l, a.gamma, a.mur, a.E))
    elif a.cmd == "funnel":
        run_funnel((a.orifice, a.l, a.gamma, a.mur, a.E))
    elif a.cmd == "grid":
        cases = [(float(T), a.l, float(g), float(r), a.E) for T in a.tables.split(",") for g in a.gammas.split(",")
                 for r in a.murs.split(",")]
        with ProcessPoolExecutor(a.jobs) as ex:
            list(ex.map(run_heap, cases))
    elif a.cmd == "table":
        table()
    elif a.cmd == "post":
        cdir = os.path.join(dem.WORK, "calib", a.case)
        res = heap_post(cdir) if a.case.startswith("heap") else funnel_post(cdir)
        print({k: v for k, v in res.items() if k not in ("profile", "t", "discharged_g")})
