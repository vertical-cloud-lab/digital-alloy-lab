"""Task 2: thin spinning disk, CalculiX prestressed modal analysis vs Kirchhoff/Southwell.

Validation disk: 4340 steel, outer radius b = 0.5 m, t = 0.01 m, clamped at r = a = 0.1 m,
free rim. CalculiX: full 360-degree C3D20R model from gmsh; *STATIC NLGEOM CENTRIF step, then
*FREQUENCY in a PERTURBATION step, at several speeds. Theory: Bessel characteristic equation
of the clamped-free annular Kirchhoff plate + first-order (Rayleigh) Southwell coefficients.
Also tests *COMPLEX FREQUENCY, CORIOLIS. Writes results/task2_*, fig2_campbell_thin_disk.png.
Run: /tmp/sci/bin/python task2_spinning_disk.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fecommon as fc  # noqa: E402
import modal  # noqa: E402

OUT = fc.HERE
RES = OUT / "results"
DECKS = OUT / "decks"
mat = json.load(open(OUT.parent / "materials.json"))["materials"]["AISI 4340 Q&T"]
E, NU, RHO = mat["E"] * 1e9, mat["nu"], mat["rho"]
A, B, T = 0.10, 0.50, 0.01
ALPHA = A / B
MESH = dict(nr=16, nz=1, nc=96)
SPEEDS = [0.0, 100.0, 200.0, 300.0, 400.0, 500.0, 600.0]
NS = range(5)
REUSE = "--reuse" in sys.argv  # re-classify existing ccx results in /tmp/fe323/task2 without re-running
D = E * T**3 / (12 * (1 - NU**2))
F_PER_L2 = np.sqrt(D / (RHO * T)) / B**2 / (2 * np.pi)   # Hz per unit lambda^2


def main():
    # ---------------------------------------------------------------- theory
    theory = []
    for n in NS:
        l2 = modal.lambda2_roots(n, NU, ALPHA, nroots=2)
        lam_s = modal.southwell_rayleigh(n, NU, ALPHA, l2[0])
        w0 = 2 * np.pi * F_PER_L2 * l2[0]
        crit = w0 / np.sqrt(n**2 - lam_s) if n**2 > lam_s else np.nan
        theory.append({"n": n, "lambda2_s0": l2[0], "lambda2_s1": l2[1], "f0_s0_Hz": F_PER_L2 * l2[0],
                       "f0_s1_Hz": F_PER_L2 * l2[1], "southwell_rayleigh": lam_s,
                       "crit_rad_s": crit, "crit_rpm": crit * 60 / (2 * np.pi)})
    checks = {"clamped_solid_plate_lambda2_n0_n1_n2": [modal.lambda2_roots(n, 0.3, kind="clamped_solid", nroots=1)[0]
                                                      for n in range(3)],
              "published_clamped_solid_plate": [10.2158, 21.260, 34.877]}
    print(pd.DataFrame(theory).round(4).to_string())
    print(checks)

    # ---------------------------------------------------------------- FE speed sweep
    rows = []
    allmodes = {}
    for w in SPEEDS:
        tag = "t2_thin_w%03d" % int(w)
        keep = DECKS / ("task2_thin_disk_w%03d.inp" % int(w)) if w == 0.0 else None
        res = modal.run_modal(tag, A, B, T, MESH["nr"], MESH["nz"], MESH["nc"], E, NU, RHO, w, nmodes=20,
                              keep_deck=keep, subdir="task2", reuse=REUSE)
        if not res["ok"]:
            raise RuntimeError(res["log"])
        allmodes[w] = res["modes"]
        for n in NS:
            f, split, cnt = modal.family(res["modes"], n)
            rows.append({"omega_rad_s": w, "rpm": w * 60 / (2 * np.pi), "n": n, "f_rot_Hz": f,
                         "pair_split_Hz": split, "n_found": cnt, "runtime_s": res["runtime_s"], "dof": res["dof"]})
        print("speed %5.0f rad/s done in %.1f s, dof %d" % (w, res["runtime_s"], res["dof"]))
    df = pd.DataFrame(rows)
    df.to_csv(RES / "task2_fe_rotating_frame.csv", index=False, float_format="%.6g")
    pd.DataFrame([dict(m, omega_rad_s=w) for w, ms in allmodes.items() for m in ms]).to_csv(
        RES / "task2_fe_all_modes.csv", index=False, float_format="%.6g")

    # ---------------------------------------------------------------- mesh check at rest
    fine = modal.run_modal("t2_thin_fine_w000", A, B, T, 24, 2, 128, E, NU, RHO, 0.0, nmodes=12, subdir="task2",
                           reuse=REUSE)
    mesh_check = []
    for n in NS:
        f_c = df[(df.omega_rad_s == 0) & (df.n == n)].f_rot_Hz.iloc[0]
        f_f = modal.family(fine["modes"], n)[0]
        th = theory[n]["f0_s0_Hz"]
        mesh_check.append({"n": n, "f_coarse_Hz": f_c, "f_fine_Hz": f_f, "f_kirchhoff_Hz": th,
                           "coarse_vs_fine_pct": 100 * (f_c - f_f) / f_f,
                           "coarse_vs_kirchhoff_pct": 100 * (f_c - th) / th,
                           "fine_vs_kirchhoff_pct": 100 * (f_f - th) / th})
    mesh_meta = {"coarse": dict(MESH, dof=int(df.dof.iloc[0])), "fine": {"nr": 24, "nz": 2, "nc": 128, "dof": fine["dof"],
                                                                         "runtime_s": fine["runtime_s"]}}
    print(pd.DataFrame(mesh_check).round(3).to_string())

    # ---------------------------------------------------------------- Southwell fits
    fits = []
    for n in NS:
        sub = df[df.n == n].sort_values("omega_rad_s")
        W = sub.omega_rad_s.values
        w2 = (2 * np.pi * sub.f_rot_Hz.values)**2
        Amat = np.vstack([np.ones_like(W), W**2]).T
        coef, *_ = np.linalg.lstsq(Amat, w2, rcond=None)
        pred = Amat @ coef
        r2 = 1 - np.sum((w2 - pred)**2) / np.sum((w2 - w2.mean())**2)
        # local slope between successive speeds (shows any departure from linearity in Omega^2)
        loc = np.diff(w2) / np.diff(W**2)
        w0 = np.sqrt(coef[0])
        lam = coef[1]
        crit_fit = w0 / np.sqrt(n**2 - lam) if n**2 > lam else np.nan
        # direct: root of omega_n(Omega) - n Omega from the FE points (linear interpolation)
        g = 2 * np.pi * sub.f_rot_Hz.values - n * W
        crit_direct = np.nan
        for i in range(len(W) - 1):
            if n > 0 and np.sign(g[i]) != np.sign(g[i + 1]):
                crit_direct = W[i] - g[i] * (W[i + 1] - W[i]) / (g[i + 1] - g[i])
                break
        fits.append({"n": n, "f0_fit_Hz": w0 / (2 * np.pi), "lambda_FE_fit": lam, "R2": r2,
                     "lambda_local_min": loc.min(), "lambda_local_max": loc.max(),
                     "lambda_Rayleigh_1st_order": theory[n]["southwell_rayleigh"],
                     "crit_fit_rad_s": crit_fit, "crit_fit_rpm": crit_fit * 30 / np.pi,
                     "crit_direct_rad_s": crit_direct, "crit_direct_rpm": crit_direct * 30 / np.pi,
                     "crit_theory_rad_s": theory[n]["crit_rad_s"]})
    fits_df = pd.DataFrame(fits)
    fits_df.to_csv(RES / "task2_southwell_fits.csv", index=False, float_format="%.6g")
    print(fits_df.round(4).to_string())

    # stationary-frame frequencies
    df["f_forward_Hz"] = df.f_rot_Hz + df.n * df.omega_rad_s / (2 * np.pi)
    df["f_backward_Hz"] = df.f_rot_Hz - df.n * df.omega_rad_s / (2 * np.pi)
    df.to_csv(RES / "task2_fe_rotating_frame.csv", index=False, float_format="%.6g")

    # ---------------------------------------------------------------- *COMPLEX FREQUENCY, CORIOLIS test
    wc = 400.0
    cplx_txt = ("*STEP, PERTURBATION\n*COMPLEX FREQUENCY, CORIOLIS\n16\n*DLOAD\n"
                "Eall, CENTRIF, %.8g, 0., 0., 0., 0., 0., 1.\n*NODE FILE\nU\n*END STEP\n" % wc**2)
    cres = modal.run_modal("t2_thin_coriolis_w400", A, B, T, MESH["nr"], MESH["nz"], MESH["nc"], E, NU, RHO, wc,
                           nmodes=20, extra_steps=cplx_txt, subdir="task2",
                           keep_deck=DECKS / "task2_thin_disk_w400_coriolis.inp", reuse=REUSE)
    coriolis = {"ok": cres["ok"], "omega_rad_s": wc}
    dat = Path(cres["dir"]) / "t2_thin_coriolis_w400.dat"
    if dat.exists():
        txt = dat.read_text()
        coriolis["dat_excerpt"] = txt[-6000:]
        # last eigenvalue table belongs to the complex step
        blocks = re.split(r"E I G E N V A L U E   O U T P U T", txt)
        tabs = []
        for bl in blocks[1:]:
            vals = []
            for line in bl.splitlines():
                p = line.split()
                if len(p) >= 4 and p[0].isdigit():
                    try:
                        vals.append([float(x) for x in p[1:]])
                    except ValueError:
                        pass
                elif vals and not line.strip():
                    if len(vals) > 3:
                        break
            tabs.append(vals)
        coriolis["tables"] = tabs
    if not cres["ok"]:
        coriolis["log_tail"] = cres["log"][-2500:]
    print("coriolis ok:", cres["ok"])
    print(coriolis.get("dat_excerpt", "")[-3500:] if cres["ok"] else coriolis.get("log_tail"))

    json.dump({"inputs": {"E_Pa": E, "nu": NU, "rho": RHO, "a_m": A, "b_m": B, "t_m": T, "mesh": MESH,
                          "speeds_rad_s": SPEEDS, "D_Nm": D, "Hz_per_lambda2": F_PER_L2},
               "theory": theory, "solver_checks": checks, "mesh_check": mesh_check, "mesh_meta": mesh_meta,
               "southwell_fits": fits, "coriolis_test": coriolis},
              open(RES / "task2_summary.json", "w"), indent=1, default=float)
    make_figure(df, fits_df, theory)


def make_figure(df, fits_df, theory):
    import matplotlib.pyplot as plt
    fc.apply_style()
    fig, axs = plt.subplots(1, 2, figsize=(10.0, 4.3))
    Wl = np.linspace(0, 640, 400)
    rpm = Wl * 30 / np.pi
    ax = axs[0]
    for n in NS:
        col = fc.COLORS[n]
        sub = df[df.n == n]
        fit = fits_df[fits_df.n == n].iloc[0]
        f_fit = np.sqrt(fit.f0_fit_Hz**2 * (2 * np.pi)**2 + fit.lambda_FE_fit * Wl**2) / (2 * np.pi)
        ax.plot(rpm, f_fit, color=col, label="n = %d (λ = %.2f)" % (n, fit.lambda_FE_fit))
        ax.plot(sub.rpm, sub.f_rot_Hz, "o", color=col, mfc="white", mew=1.2)
    ax.set_title("(a) Rotating frame: FE points, Southwell fits", loc="left")
    ax.set_xlabel("rotor speed (rpm)")
    ax.set_ylabel("frequency in rotating frame (Hz)")
    ax.set_xlim(0, 6100)
    ax.set_ylim(0, 400)
    ax.legend(loc="upper left", title="nodal diameters, s = 0", title_fontsize=8)
    ax = axs[1]
    for n in NS:
        col = fc.COLORS[n]
        sub = df[df.n == n]
        fit = fits_df[fits_df.n == n].iloc[0]
        f_fit = np.sqrt(fit.f0_fit_Hz**2 * (2 * np.pi)**2 + fit.lambda_FE_fit * Wl**2) / (2 * np.pi)
        fF = f_fit + n * Wl / (2 * np.pi)
        fB = np.abs(f_fit - n * Wl / (2 * np.pi))
        ax.plot(rpm, fF, color=col, label="n = %d" % n)
        ax.plot(sub.rpm, sub.f_forward_Hz, "o", color=col, mfc="white", mew=1.2)
        if n > 0:
            ax.plot(rpm, fB, color=col, ls=(0, (4, 2)))
            ax.plot(sub.rpm, np.abs(sub.f_backward_Hz), "^", color=col, mfc="white", mew=1.2)
        if np.isfinite(fit.crit_fit_rpm):
            ax.plot([fit.crit_fit_rpm], [0], "v", color=col, ms=fc.MS * 1.3, clip_on=False, zorder=5)
    from matplotlib.lines import Line2D
    h, l = ax.get_legend_handles_labels()
    h += [Line2D([], [], color=fc.TEXT2, ls="-"), Line2D([], [], color=fc.TEXT2, ls=(0, (4, 2))),
          Line2D([], [], color=fc.TEXT2, marker="v", ls="none")]
    crit_txt = ", ".join("n=%d %d" % (r.n, round(r.crit_fit_rpm, -1)) for r in fits_df.itertuples()
                         if np.isfinite(r.crit_fit_rpm))
    l += ["forward wave (f + nΩ/2π)", "backward wave |f − nΩ/2π|",
          "critical speed, backward = 0:\n" + crit_txt + " rpm"]
    ax.legend(h, l, loc="upper left", ncol=2, fontsize=7.5)
    ax.set_title("(b) Stationary frame (Campbell diagram)", loc="left")
    ax.set_xlabel("rotor speed (rpm)")
    ax.set_ylabel("frequency seen by a fixed observer (Hz)")
    ax.set_xlim(0, 6100)
    ax.set_ylim(0, 800)
    fig.suptitle("Thin 4340 disk, b = 0.5 m, t = 10 mm, clamped at r = 0.1 m: CalculiX C3D20R prestressed modes",
                 x=0.01, ha="left", fontsize=10, color=fc.TEXT)
    fig.tight_layout()
    fig.savefig(OUT / "fig2_campbell_thin_disk.png")
    print("saved fig2")


if __name__ == "__main__":
    if "fig" in sys.argv[1:]:
        df = pd.read_csv(RES / "task2_fe_rotating_frame.csv")
        fits_df = pd.read_csv(RES / "task2_southwell_fits.csv")
        make_figure(df, fits_df, None)
    else:
        main()
