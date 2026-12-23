"""Task 3: thick baseline disk (b = 0.80 m, t = 0.15 m, clamped at the shaft radius 0.10 m),
lowest disk (plate) modes for each isotropic alloy in ../materials.json, at rest and at the
alloy's own maximum speed (solid-disk centre stress = 0.6 sigma_y), with CalculiX C3D20R.

Backward-wave critical speeds from a two-point Southwell fit per nodal diameter, compared
with each alloy's own maximum speed. Writes results/task3_*, fig3_thick_disk_alloys.png.
Run: /tmp/sci/bin/python task3_thick_alloys.py
"""
import json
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
J = json.load(open(OUT.parent / "materials.json"))
base = J["baseline_rotor"]
B = base["disk_outer_radius_m"]
T = base["disk_thickness_m"]
A = base["shaft_diameter_m"] / 2
FRAC = base["allowable_stress_fraction_of_yield"]
MESH = dict(nr=10, nz=3, nc=48)  # convergence checked against the cyclic sector runs (task4)
NS = range(5)
REUSE = "--reuse" in sys.argv  # re-classify existing ccx results without re-running
ALLOYS = [k for k in J["materials"] if not k.startswith("CFRP")]  # CFRP is anisotropic: not modelled


def omega_max(E, nu, rho, sy):
    """Speed at which a flat solid disk's centre stress (3+nu)/8 rho w^2 b^2 reaches FRAC*sigma_y."""
    return np.sqrt(FRAC * sy * 8 / ((3 + nu) * rho * B**2))


def main():
    rows = []
    modes_all = []
    for name in ALLOYS:
        m = J["materials"][name]
        E, nu, rho, sy = m["E"] * 1e9, m["nu"], m["rho"], m["sigma_y"] * 1e6
        wmax = omega_max(E, nu, rho, sy)
        res = {}
        for lab, w in (("rest", 0.0), ("max", wmax)):
            slug = "".join(ch for ch in name.split()[0] if ch.isalnum())
            tag = "t3_%s_%s" % (slug, lab)
            keep = DECKS / ("task3_4340_%s.inp" % lab) if name.startswith("AISI 4340") and lab == "max" else None
            r = modal.run_modal(tag, A, B, T, MESH["nr"], MESH["nz"], MESH["nc"], E, nu, rho, w, nmodes=16,
                                keep_deck=keep, subdir="task3", reuse=REUSE)
            if not r["ok"]:
                raise RuntimeError(r["log"])
            res[lab] = r
            for md in r["modes"]:
                modes_all.append(dict(md, alloy=name, state=lab, omega_rad_s=w))
            print("%-22s %-4s %.1f s  dof %d" % (name, lab, r["runtime_s"], r["dof"]))
        for n in NS:
            f0 = modal.family(res["rest"]["modes"], n)[0]
            f1 = modal.family(res["max"]["modes"], n)[0]
            w0, w1 = 2 * np.pi * f0, 2 * np.pi * f1
            lam = (w1**2 - w0**2) / wmax**2
            crit = w0 / np.sqrt(n**2 - lam) if n**2 > lam else np.nan
            rows.append({"alloy": name, "E_GPa": m["E"], "nu": nu, "rho": rho, "sigma_y_MPa": m["sigma_y"],
                         "E_over_rho_MJ_per_kg": m["E"] * 1e9 / rho / 1e6, "eps_y_pct": 100 * m["sigma_y"] / (m["E"] * 1e3),
                         "omega_max_rad_s": wmax, "rpm_max": wmax * 30 / np.pi, "f_rot_max_Hz": wmax / (2 * np.pi),
                         "n": n, "f_rest_Hz": f0, "f_at_max_Hz": f1, "southwell_lambda_2pt": lam,
                         "crit_rad_s": crit, "crit_over_max": crit / wmax,
                         "f_backward_at_max_Hz": f1 - n * wmax / (2 * np.pi),
                         "f_rest_over_f_rot_max": f0 / (wmax / (2 * np.pi))})
    df = pd.DataFrame(rows)
    ref = df[df.alloy.str.startswith("AISI 4340")].set_index("n")
    df["f_rest_sqrtE_rho_scaled_from_4340_Hz"] = [
        ref.loc[r.n, "f_rest_Hz"] * np.sqrt(r.E_over_rho_MJ_per_kg / ref.loc[r.n, "E_over_rho_MJ_per_kg"]) for r in df.itertuples()]
    df["scaling_err_pct"] = 100 * (df.f_rest_Hz - df.f_rest_sqrtE_rho_scaled_from_4340_Hz) / df.f_rest_Hz
    # Kirchhoff plate scaling also carries 1/sqrt(1 - nu^2)
    df["f_rest_plate_scaled_Hz"] = [
        ref.loc[r.n, "f_rest_Hz"] * np.sqrt(r.E_over_rho_MJ_per_kg / ref.loc[r.n, "E_over_rho_MJ_per_kg"]
                                            * (1 - ref.loc[r.n, "nu"]**2) / (1 - r.nu**2)) for r in df.itertuples()]
    df["plate_scaling_err_pct"] = 100 * (df.f_rest_Hz - df.f_rest_plate_scaled_Hz) / df.f_rest_Hz
    df.to_csv(RES / "task3_thick_disk_alloys.csv", index=False, float_format="%.6g")
    pd.DataFrame(modes_all).to_csv(RES / "task3_all_modes.csv", index=False, float_format="%.6g")

    # Kirchhoff reference for the thick disk (4340) to show the thick-plate (Mindlin) effect
    m = J["materials"]["AISI 4340 Q&T"]
    E, nu, rho = m["E"] * 1e9, m["nu"], m["rho"]
    Dk = E * T**3 / (12 * (1 - nu**2))
    fper = np.sqrt(Dk / (rho * T)) / B**2 / (2 * np.pi)
    kir = []
    for n in NS:
        l2 = modal.lambda2_roots(n, nu, A / B, nroots=1)[0]
        f_fe = ref.loc[n, "f_rest_Hz"]
        kir.append({"n": n, "lambda2": l2, "f_kirchhoff_Hz": l2 * fper, "f_FE_Hz": f_fe,
                    "FE_vs_kirchhoff_pct": 100 * (f_fe - l2 * fper) / (l2 * fper)})
    print(pd.DataFrame(kir).round(3).to_string())

    summ = df.groupby("alloy", sort=False).apply(
        lambda g: pd.Series({"rpm_max": g.rpm_max.iloc[0], "f_rot_max_Hz": g.f_rot_max_Hz.iloc[0],
                             "lowest_mode_n": int(g.loc[g.f_rest_Hz.idxmin(), "n"]),
                             "lowest_f_rest_Hz": g.f_rest_Hz.min(), "lowest_f_at_max_Hz": g.f_at_max_Hz.min(),
                             "min_crit_over_max": g.crit_over_max.min(),
                             "n_of_min_crit": int(g.loc[g.crit_over_max.idxmin(), "n"]) if g.crit_over_max.notna().any() else -1,
                             "E_over_rho_MJ_per_kg": g.E_over_rho_MJ_per_kg.iloc[0], "eps_y_pct": g.eps_y_pct.iloc[0]}),
        include_groups=False).reset_index()
    summ.to_csv(RES / "task3_summary_by_alloy.csv", index=False, float_format="%.5g")
    print(summ.round(3).to_string())
    json.dump({"inputs": {"b_m": B, "t_m": T, "clamp_radius_m": A, "mesh": MESH, "dof": res["rest"]["dof"],
                          "alloys": ALLOYS, "excluded": "CFRP hoop (anisotropic; isotropic disk model not meaningful)"},
               "kirchhoff_vs_FE_4340": kir,
               "summary_by_alloy": summ.to_dict(orient="records")},
              open(RES / "task3_summary.json", "w"), indent=1, default=float)
    make_figure(df, summ)


def make_figure(df, summ):
    import matplotlib.pyplot as plt
    fc.apply_style()
    names = list(summ.alloy)
    short = [s.replace(" Q&T", "").replace("18Ni(300) ", "").replace(" HMS", "") for s in names]
    y = np.arange(len(names))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.9), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axs[0]
    h = 0.26
    ax.barh(y + h, summ.lowest_f_rest_Hz, height=h * 0.92, color=fc.COLORS[0],
            label="lowest disk mode (n = 1) at rest")
    ax.barh(y, summ.lowest_f_at_max_Hz, height=h * 0.92, color=fc.COLORS[1],
            label="same, prestressed at the alloy's own max speed")
    ax.barh(y - h, summ.f_rot_max_Hz, height=h * 0.92, color="#b3b3b3", label="rotation frequency at max speed")
    sc = [df[(df.alloy == a)].sort_values("f_rest_Hz").f_rest_plate_scaled_Hz.iloc[0] for a in names]
    ax.plot(sc, y + h, "|", color=fc.TEXT, ms=11, mew=1.6, label="4340 result scaled by √(E/ρ(1−ν²))")
    for yi, v1, v2, v3 in zip(y, summ.lowest_f_rest_Hz, summ.lowest_f_at_max_Hz, summ.f_rot_max_Hz):
        ax.text(max(v1, v2) + 6, yi + h / 2, "%.0f → %.0f Hz" % (v1, v2), va="center", fontsize=7.5, color=fc.TEXT)
        ax.text(v3 + 6, yi - h, "%.0f Hz" % v3, va="center", fontsize=7, color=fc.TEXT2)
    ax.set_yticks(y)
    ax.set_yticklabels(short)
    ax.set_xlabel("frequency (Hz)")
    ax.set_xlim(0, 300)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=7.2)
    ax = axs[1]
    v = summ.min_crit_over_max.values
    ax.barh(y, v, height=0.5, color=fc.COLORS[0])
    for yi, vi, n in zip(y, v, summ.n_of_min_crit):
        ax.text(vi + 0.1, yi, "%.1f× (n = %d)" % (vi, n), va="center", fontsize=7.5, color=fc.TEXT)
    ax.axvline(1.0, color=fc.TEXT2, lw=0.8, ls=":")
    ax.text(1.05, y.max() + 0.45, "critical = max speed", fontsize=7.5, color=fc.TEXT2, va="bottom")
    ax.set_yticks(y)
    ax.set_yticklabels([])
    ax.set_xlabel("lowest backward-wave critical speed ÷ own max speed")
    ax.set_xlim(0, max(v) * 1.3)
    ax.set_ylim(y.min() - 0.6, y.max() + 1.0)
    ax.grid(axis="y", visible=False)
    ax.set_title("Critical-speed margin (2-point Southwell fit)", loc="left")
    fig.suptitle("Thick disk b = 0.80 m, t = 0.15 m, clamped at r = 0.10 m: CalculiX C3D20R, by alloy",
                 x=0.01, ha="left", fontsize=10, color=fc.TEXT)
    fig.tight_layout()
    fig.savefig(OUT / "fig3_thick_disk_alloys.png")
    print("saved fig3")


if __name__ == "__main__":
    if "fig" in sys.argv[1:]:
        make_figure(pd.read_csv(RES / "task3_thick_disk_alloys.csv"), pd.read_csv(RES / "task3_summary_by_alloy.csv"))
    else:
        main()
