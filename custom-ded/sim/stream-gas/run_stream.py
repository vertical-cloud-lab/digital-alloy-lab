"""Powder-stream runs (issue 469): validation cases, the lab's 4-jet and annular nozzles, catchment, laser
attenuation and particle heating. Writes out/stream_*.json, out/stream_summary.md and figures/stream_*.png.

    python run_stream.py            # everything (about 2-4 min on one core)
"""
from __future__ import annotations

import json
import os
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import stream as S  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "wall"))
from props import MATS  # noqa: E402

OUT = os.path.join(HERE, "out")
FIG = os.path.join(HERE, "figures")
N = int(os.environ.get("STREAM_N", "20000"))  # particles per run
STD_PER_ACT = (101.325 / (S.P_AMB / 1e3)) * (S.T_GAS / 293.15)  # actual per standard liter


def lpm_for_velocity(U, area):
    """Standard L/min that gives gas velocity U through `area` at the lab's pressure (inverse of Flows.actual)."""
    return U * area * 60e3 / STD_PER_ACT


# --------------------------------------------------------------------------------------------------
# Validation 1: Precitec annular nozzles No. 1 and No. 2 measured by Doubenskaia et al. 2021, Surf. Coat.
# Technol. 406:126672 (doi:10.1016/j.surfcoat.2020.126672), as tabulated by Liu et al. 2021, Crystals 11:1306
# (doi:10.3390/cryst11111306, Tables 5-7): gap 1.0 mm, inner diameter 10 / 13 mm, cone angle 25 / 32 deg,
# inner shield gas 1.06 / 0.63 m/s, carrier gas 4.34 / 3.41 m/s, IN718 50-150 um at 18 g/min; measured powder
# focus 9.1 / 9.3 (+-0.3) mm below the nozzle and waist 3.4 / 3.9 (+-0.3) mm.
PRECITEC = [dict(name="Precitec No. 1", D_in=10e-3, theta=25.0, Uc=4.34, Us=1.06, focus=9.1e-3, waist=3.4e-3),
            dict(name="Precitec No. 2", D_in=13e-3, theta=32.0, Uc=3.41, Us=0.63, focus=9.3e-3, waist=3.9e-3)]
IN718_PSD = (55e-6, 90e-6, 140e-6)  # estimate: only "50-150 um" is published
RHO_IN718 = 8190.0  # Special Metals IN718 data sheet, 0.296 lb/in3


def _precitec_run(c, sign, sigma_a):
    th = np.radians(c["theta"])
    gap = 1.0e-3
    Re = c["D_in"] / 2 + sign * gap / (2 * np.cos(th))
    H = Re / np.tan(th)
    noz = S.Nozzle(kind="annular", H=H, theta_deg=c["theta"], gap=gap, L_ch=20e-3, D_c=4e-3, sigma_a_deg=sigma_a)
    A = 2 * np.pi * Re * gap
    fl = S.Flows(carrier_lpm=lpm_for_velocity(c["Uc"], A),
                 shield_lpm=lpm_for_velocity(c["Us"], np.pi * noz.D_c ** 2 / 4), feed_g_min=18.0)
    r = S.track(noz, fl, n=N, mat=RHO_IN718, psd=IN718_PSD, size_range=(50e-6, 150e-6), zspan=6e-3)
    w = S.waist(r)
    return dict(case=c["name"], sigma_a_deg=sigma_a, ring="bore edge minus half the gap" if sign < 0 else
                "bore edge plus half the gap", R_ring_mm=Re * 1e3, apex_mm=H * 1e3,
                model_focus_mm=w["focus_below_exit"] * 1e3, meas_focus_mm=c["focus"] * 1e3,
                err_focus_mm=(w["focus_below_exit"] - c["focus"]) * 1e3,
                model_waist_D86_mm=w["D_waist"] * 1e3, meas_waist_mm=c["waist"] * 1e3,
                err_waist_pct=100 * (w["D_waist"] - c["waist"]) / c["waist"],
                model_waist_D95_mm=S.waist(r, frac=0.95)["D_waist"] * 1e3, v_exit_mean=float(r.v_exit.mean()))


def validate_precitec():
    """Uncalibrated runs (the 3-jet divergence, 2.1 deg) for both ring readings, then the exit divergence of an
    annular slit calibrated on nozzle No. 1 and tested on nozzle No. 2 (held out)."""
    rows = [_precitec_run(c, sign, 2.1) for c in PRECITEC for sign in (-1, +1)]
    sweep = [_precitec_run(PRECITEC[0], -1, sa) for sa in (3.0, 4.0, 5.0, 6.0)]
    xs = [2.1] + [r["sigma_a_deg"] for r in sweep]
    ys = [rows[0]["model_waist_D86_mm"]] + [r["model_waist_D86_mm"] for r in sweep]
    sa_cal = float(np.interp(PRECITEC[0]["waist"] * 1e3, ys, xs))
    cal = _precitec_run(PRECITEC[0], -1, sa_cal)
    test = _precitec_run(PRECITEC[1], -1, sa_cal)
    return dict(uncalibrated=rows, sweep_no1=sweep, sigma_a_annular_deg=sa_cal, calibrated_no1=cal, heldout_no2=test)


# Validation 2: Fraunhofer ILT 3-JET-SO16-S as given by Donadello et al. 2022, Opt. Lasers Eng.
# (doi:10.1016/j.optlaseng.2021.106817; arXiv:2103.12103, Tables 4-5): orifice 1.5 mm at radius 4.7 mm,
# inclination 70 deg from the horizontal, half-dispersion 6 deg containing 98 % of a jet's particles (the source
# of SIGMA_A = 6/2.80 = 2.1 deg used here), carrier 7.5 L/min, shield 25 L/min, 316L 45-90 um, stand-off 12 mm,
# spot 1.2 mm; measured catchment "<= 0.25 within the initial layers", then 0.05-0.15.
def validate_3jet():
    th = 20.0
    H = 4.7e-3 / np.tan(np.radians(th))
    noz = S.Nozzle(kind="4jet", n_jets=3, H=H, theta_deg=th, d_ch=1.5e-3, sigma_a_deg=2.1, D_c=5e-3)
    fl = S.Flows(carrier_lpm=7.5, shield_lpm=25.0)
    r = S.track(noz, fl, n=N, mat=7990.0, psd=(48e-6, 65e-6, 86e-6), size_range=(45e-6, 90e-6))
    out = dict(apex_mm=H * 1e3, waist=S.waist(r)["D_waist"] * 1e3, focus=S.waist(r)["focus_below_exit"] * 1e3)
    z12 = -12e-3
    out["catch_at_12mm"] = {f"{Dp * 1e3:.1f}": S.catchment(r, z12, Dp) for Dp in (1.2e-3, 1.5e-3, 2.0e-3)}
    out["meas"] = "<=0.25 initial layers, then 0.05-0.15 (Donadello et al. 2022)"
    return out


# --------------------------------------------------------------------------------------------------
SIGMA_A_ANNULAR = [2.1]  # replaced by the Precitec calibration at run time


def lab_nozzles():
    return {"4jet": S.Nozzle(kind="4jet", sigma_a_deg=2.1),
            "annular": S.Nozzle(kind="annular", sigma_a_deg=SIGMA_A_ANNULAR[0])}


BINS = [(45e-6, 63e-6), (63e-6, 90e-6), (90e-6, 125e-6), (125e-6, 150e-6)]


def run_main():
    res = {}
    for kind, noz in lab_nozzles().items():
        for qc in (3.0, 4.5, 6.0):
            fl = S.Flows(carrier_lpm=qc, shield_lpm=10.0)
            r = S.track(noz, fl, n=N)
            w = S.waist(r)
            bins = {}
            for lo, hi in BINS:
                m = (r.d >= lo) & (r.d < hi)
                wb = S.waist(r, mask=m)
                bins[f"{lo * 1e6:.0f}-{hi * 1e6:.0f}"] = dict(D86_mm=wb["D_waist"] * 1e3,
                                                             focus_mm=wb["focus_below_exit"] * 1e3,
                                                             v_exit=float(r.v_exit[m].mean()), mass_frac=float(m.mean()))
            catch = {}
            for e in (-2e-3, -1e-3, 0.0, 1e-3, 2e-3):
                for Dp in (1e-3, 2e-3, 3e-3):
                    catch[f"e{e * 1e3:+.0f}_D{Dp * 1e3:.0f}"] = S.catchment(r, -noz.H - e, Dp)
            res[f"{kind}_{qc}"] = dict(kind=kind, carrier=qc, shield=10.0, D86_mm=w["D_waist"] * 1e3,
                                       focus_mm=w["focus_below_exit"] * 1e3, apex_mm=noz.H * 1e3,
                                       D95_mm=S.waist(r, frac=0.95)["D_waist"] * 1e3,
                                       v_exit_mean=float(r.v_exit.mean()), v_exit_p10=float(np.quantile(r.v_exit, 0.1)),
                                       v_exit_p90=float(np.quantile(r.v_exit, 0.9)),
                                       v_arrive_median=float(np.nanmedian(r.v_arrive)),
                                       tau_per_g_s=r.tau_per_g_s, bins=bins, catch=catch,
                                       profile_z_mm=(-r.zplanes * 1e3).round(3).tolist(),
                                       profile_D86_mm=(w["D_profile"] * 1e3).round(4).tolist())
            print(f"{kind} carrier {qc}: waist {w['D_waist'] * 1e3:.2f} mm at {w['focus_below_exit'] * 1e3:.2f} mm "
                  f"(apex {noz.H * 1e3:.1f}); catch e0 D1/2/3 = {catch['e+0_D1']:.2f}/{catch['e+0_D2']:.2f}/"
                  f"{catch['e+0_D3']:.2f}; tau/(g/s) {r.tau_per_g_s:.3f}", flush=True)
    # sensitivities on the 4-jet at 4.5 L/min
    sens = {}
    for name, noz, fl in [
        ("shield 5 L/min", S.Nozzle(kind="4jet", sigma_a_deg=2.1), S.Flows(4.5, 5.0)),
        ("shield 15 L/min", S.Nozzle(kind="4jet", sigma_a_deg=2.1), S.Flows(4.5, 15.0)),
        ("divergence 1.5 deg", S.Nozzle(kind="4jet", sigma_a_deg=1.5), S.Flows(4.5, 10.0)),
        ("divergence 3.5 deg", S.Nozzle(kind="4jet", sigma_a_deg=3.5), S.Flows(4.5, 10.0)),
        ("no turbulence", S.Nozzle(kind="4jet", sigma_a_deg=2.1), S.Flows(4.5, 10.0)),
        ("H 12 mm", S.Nozzle(kind="4jet", sigma_a_deg=2.1, H=12e-3), S.Flows(4.5, 10.0)),
        ("H 16 mm", S.Nozzle(kind="4jet", sigma_a_deg=2.1, H=16e-3), S.Flows(4.5, 10.0)),
        ("N 40000 (convergence)", S.Nozzle(kind="4jet", sigma_a_deg=2.1), S.Flows(4.5, 10.0)),
        ("dt 5 us (convergence)", S.Nozzle(kind="4jet", sigma_a_deg=2.1), S.Flows(4.5, 10.0)),
        ("seed 2", S.Nozzle(kind="4jet", sigma_a_deg=2.1), S.Flows(4.5, 10.0)),
        ("velocity superposition (upper bound)", S.Nozzle(kind="4jet", sigma_a_deg=2.1), S.Flows(4.5, 10.0)),
        ("fastest jet only (lower bound)", S.Nozzle(kind="4jet", sigma_a_deg=2.1), S.Flows(4.5, 10.0)),
    ]:
        kw = {}
        if name == "no turbulence":
            kw["turb"] = False
        if name.startswith("N 40000"):
            kw["n"] = 2 * N
        if name.startswith("dt 5"):
            kw["dt"] = 5e-6
        if name == "seed 2":
            kw["seed"] = 2
        S.SUPERPOSE = "velocity" if name.startswith("velocity") else "max" if name.startswith("fastest") else "momentum"
        r = S.track(noz, fl, **({"n": N} | kw))
        S.SUPERPOSE = "momentum"
        w = S.waist(r)
        sens[name] = dict(D86_mm=w["D_waist"] * 1e3, focus_mm=w["focus_below_exit"] * 1e3,
                          v_arrive_median=float(np.nanmedian(r.v_arrive)),
                          catch_D2=S.catchment(r, -noz.H, 2e-3), catch_D1=S.catchment(r, -noz.H, 1e-3),
                          tau_per_g_s=r.tau_per_g_s)
        print(f"  sens {name}: waist {w['D_waist'] * 1e3:.2f} mm at {w['focus_below_exit'] * 1e3:.2f}, "
              f"catch D2 {sens[name]['catch_D2']:.3f}", flush=True)
    return res, sens


# Particle absorptance per wavelength (polished, oxidized): the "start" values of ../meltpool/materials.py
# (Johnson & Christy 1972 n,k for Cu; estimates for CuNi and NAB between the Cu and Ni anchors).
A_P = {"Cu": {"IR1070": (0.03, 0.10), "B450": (0.46, 0.65)},
       "CuNi70": {"IR1070": (0.085, 0.20), "B450": (0.42, 0.55)},
       "NAB": {"IR1070": (0.05, 0.15), "B450": (0.42, 0.55)}}


def run_heating(P=1000.0, feed_g_min=5.0):
    out = {}
    for mat in ("NAB", "CuNi70", "Cu"):
        noz = S.Nozzle(kind="4jet", sigma_a_deg=2.1)
        fl = S.Flows(4.5, 10.0)
        r = S.track(noz, fl, n=N, mat=mat)
        m = MATS[mat]
        mp = S.RHO_P[mat] * np.pi * r.d ** 3 / 6
        H0 = m.H(298.0)
        for src, (alo, ahi) in A_P[mat].items():
            for lab, A in (("polished", alo), ("oxidized", ahi)):
                E = A * P * r.E_abs_per_I
                T = m.T_of_H(H0 + E / mp) - 273.15
                molten = T >= m.Tl - 273.15
                key = f"{mat}_{src}_{lab}"
                out[key] = dict(mat=mat, src=src, A=A, T_mean_C=float(np.mean(T)), T_p90_C=float(np.quantile(T, 0.9)),
                                T_max_C=float(T.max()), frac_above_500C=float(np.mean(T > 500)),
                                frac_molten=float(np.mean(molten)),
                                T_by_bin={f"{lo * 1e6:.0f}-{hi * 1e6:.0f}": float(np.mean(T[(r.d >= lo) & (r.d < hi)]))
                                          for lo, hi in BINS})
        out[f"{mat}_tau"] = dict(tau_5gmin=r.tau_per_g_s * feed_g_min / 60, tau_10gmin=r.tau_per_g_s * 10 / 60,
                                 attenuation_5gmin=1 - np.exp(-r.tau_per_g_s * feed_g_min / 60),
                                 attenuation_10gmin=1 - np.exp(-r.tau_per_g_s * 10 / 60))
        print(f"{mat}: attenuation at 5 g/min {out[f'{mat}_tau']['attenuation_5gmin'] * 100:.2f} %, "
              f"IR oxidized mean dT {out[f'{mat}_IR1070_oxidized']['T_mean_C']:.0f} C, blue oxidized "
              f"{out[f'{mat}_B450_oxidized']['T_mean_C']:.0f} C", flush=True)
    return out


def figures(main, val, heat):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(FIG, exist_ok=True)
    cols = {3.0: "#257de0", 4.5: "#f47230", 6.0: "#00b894"}
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8), dpi=110, sharey=True)
    for ax, kind in zip(axs, ("4jet", "annular")):
        for qc in (3.0, 4.5, 6.0):
            r = main[f"{kind}_{qc}"]
            ax.plot(r["profile_z_mm"], r["profile_D86_mm"], color=cols[qc], label=f"carrier {qc:g} L/min")
        ax.axvline(14.0, color="0.5", ls=":", lw=1)
        ax.set_xlabel("distance below nozzle exit (mm)")
        ax.set_title({"4jet": "4-jet nozzle, 2.1° exit spread (estimated geometry)",
                      "annular": "annular slit, 4.6° exit spread (estimated geometry)"}[kind], fontsize=10)
        ax.grid(alpha=0.3)
    axs[0].set_ylabel("stream diameter holding 86 % of mass (mm)")
    axs[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "stream_waist.png"))
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8), dpi=110, sharey=True)
    es = [-2, -1, 0, 1, 2]
    for ax, kind in zip(axs, ("4jet", "annular")):
        r = main[f"{kind}_4.5"]
        for Dp, c in zip((1, 2, 3), ("#257de0", "#f47230", "#00b894")):
            ax.plot(es, [100 * r["catch"][f"e{e:+d}_D{Dp}"] for e in es], "o-", color=c, label=f"pool {Dp} mm")
        ax.set_xlabel("stand-off error (mm, + = nozzle too high)")
        ax.set_title(f"{'4-jet' if kind == '4jet' else 'annular'}, carrier 4.5 L/min", fontsize=10)
        ax.grid(alpha=0.3)
    axs[0].set_ylabel("powder caught by the pool (%)")
    axs[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "stream_catchment.png"))
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 3.8), dpi=110)
    labels, lo, hi = [], [], []
    for mat in ("NAB", "CuNi70", "Cu"):
        for src in ("IR1070", "B450"):
            labels.append(f"{ {'NAB': 'NAB', 'CuNi70': 'CuNi 70/30', 'Cu': 'Cu'}[mat]}\n{'IR 1070' if src == 'IR1070' else 'blue 450'}")
            lo.append(heat[f"{mat}_{src}_polished"]["T_mean_C"])
            hi.append(heat[f"{mat}_{src}_oxidized"]["T_mean_C"])
    x = np.arange(len(labels))
    ax.bar(x, np.array(hi) - 25, bottom=25, color="#f47230", alpha=0.45, label="oxidized-surface absorptance")
    ax.bar(x, np.array(lo) - 25, bottom=25, color="#257de0", label="polished absorptance")
    ax.set_xticks(x, labels, fontsize=8)
    ax.set_ylabel("mean particle temperature on arrival (°C)")
    ax.set_title("In-flight heating, 1 kW, 4-jet nozzle, 4.5 L/min", fontsize=10)
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "stream_heating.png"))
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "figures":  # redraw from out/stream_results.json
        d = json.load(open(os.path.join(OUT, "stream_results.json")))
        figures(d["main"], d["validation"], d["heating"])
        sys.exit(0)
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    val = dict(precitec=validate_precitec(), ilt_3jet=validate_3jet())
    SIGMA_A_ANNULAR[0] = val["precitec"]["sigma_a_annular_deg"]
    print(json.dumps(val, indent=1))
    main, sens = run_main()
    heat = run_heating()
    json.dump(dict(validation=val, main=main, sensitivity=sens, heating=heat, runtime_s=time.time() - t0),
              open(os.path.join(OUT, "stream_results.json"), "w"), indent=1)
    figures(main, val, heat)
    print(f"done in {time.time() - t0:.0f} s")
