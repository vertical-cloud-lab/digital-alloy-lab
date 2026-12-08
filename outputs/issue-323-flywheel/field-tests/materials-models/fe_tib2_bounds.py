#!/usr/bin/env python
"""Issue #323, task 3: Fe-TiB2 high-modulus steel (HMS) -- Hashin-Shtrikman bounds, rules of mixtures,
density and specific modulus versus TiB2 volume fraction.

Inputs (isotropic, room temperature):
  Fe (ferrite)  E = 211 GPa (Hill average of Rayne & Chandrasekhar single-crystal data, texture_modulus.py),
                nu = 0.29, rho = 7.874 g/cm3
  TiB2          E = 565 GPa, nu = 0.108, rho = 4.500 g/cm3  (Munro, J. Res. NIST 105, 709 (2000),
                doi:10.6028/jres.105.057; the brief's 560 / 0.11 / 4.52 are within its uncertainty)
Measured HMS points: Tanaka, Oshima & Saito, Tetsu-to-Hagane 84, 747 (1998),
doi:10.2355/tetsutohagane1955.84.10_747 -- 289 GPa (30 vol% TiB2 powder) and 293 GPa (30 vol% in situ TiB2),
bending tests.
Writes fe_tib2_bounds.csv, fe_tib2_results.json and fig_fe_tib2_bounds.png next to this script.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FE = {"E": 211.0, "nu": 0.29, "rho": 7.874}
TIB2 = {"E": 565.0, "nu": 0.108, "rho": 4.500}
MEASURED = [(30.0, 289.0, "30 vol% powder route"), (30.0, 293.0, "30 vol% in situ route")]


def KG(m):
    return m["E"] / (3 * (1 - 2 * m["nu"])), m["E"] / (2 * (1 + m["nu"]))


def hs(K1, G1, K2, G2, f2):
    """Hashin-Shtrikman bound with phase 1 as reference (stiffer -> upper, softer -> lower)."""
    f1 = 1 - f2
    K = K1 + f2 / (1 / (K2 - K1) + 3 * f1 / (3 * K1 + 4 * G1))
    G = G1 + f2 / (1 / (G2 - G1) + 6 * f1 * (K1 + 2 * G1) / (5 * G1 * (3 * K1 + 4 * G1)))
    return K, G


def E_of(K, G):
    return 9 * K * G / (3 * K + G)


def main():
    Kf, Gf = KG(FE)
    Kt, Gt = KG(TIB2)
    f = np.linspace(0, 0.35, 71)
    Kl, Gl = hs(Kf, Gf, Kt, Gt, f)
    Ku, Gu = hs(Kt, Gt, Kf, Gf, 1 - f)
    rows = {
        "vol_pct": 100 * f,
        "E_Voigt": (1 - f) * FE["E"] + f * TIB2["E"],
        "E_Reuss": 1 / ((1 - f) / FE["E"] + f / TIB2["E"]),
        "E_HS_lower": E_of(Kl, Gl),
        "E_HS_upper": E_of(Ku, Gu),
        "rho": (1 - f) * FE["rho"] + f * TIB2["rho"],
    }
    rows["E_HS_mid"] = 0.5 * (rows["E_HS_lower"] + rows["E_HS_upper"])
    for k in ("E_HS_lower", "E_HS_upper", "E_HS_mid", "E_Voigt", "E_Reuss"):
        rows["spec_" + k] = rows[k] / rows["rho"]  # GPa cm3/g = MJ/kg
    import pandas as pd
    df = pd.DataFrame(rows)
    df.round(3).to_csv(HERE / "fe_tib2_bounds.csv", index=False)
    pick = df[df.vol_pct.round(1).isin([0.0, 5.0, 10.0, 12.5, 15.0, 20.0, 30.0])]
    out = {"inputs": {"Fe": FE, "TiB2": TIB2, "K_G_Fe": [Kf, Gf], "K_G_TiB2": [Kt, Gt]},
           "table": pick.round(2).to_dict(orient="records"),
           "measured": [{"vol_pct": v, "E": e, "note": n} for v, e, n in MEASURED]}
    s0 = df.spec_E_HS_mid.iloc[0]
    for r in out["table"]:
        r["specific_gain_pct_vs_Fe"] = round(100 * (r["spec_E_HS_mid"] / s0 - 1), 1)
        r["freq_gain_pct_sqrt_E_over_rho"] = round(100 * (np.sqrt(r["spec_E_HS_mid"] / s0) - 1), 1)
    (HERE / "fe_tib2_results.json").write_text(json.dumps(out, indent=1))
    print(pick.round(1).to_string(index=False))
    for r in out["table"]:
        print(r["vol_pct"], "E/rho gain %", r["specific_gain_pct_vs_Fe"], "freq gain %", r["freq_gain_pct_sqrt_E_over_rho"])
    plot(df)


def plot(df):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, str(HERE))
    from style import apply_style, COLORS, TEXT, TEXT2
    apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    ax = axes[0]
    ax.fill_between(df.vol_pct, df.E_HS_lower, df.E_HS_upper, color=COLORS[0], alpha=0.12, lw=0)
    ax.plot(df.vol_pct, df.E_HS_upper, color=COLORS[0], label="Hashin-Shtrikman upper / lower")
    ax.plot(df.vol_pct, df.E_HS_lower, color=COLORS[0])
    ax.plot(df.vol_pct, df.E_Voigt, color=COLORS[1], ls=(0, (4, 2)), label="rule of mixtures (Voigt)")
    ax.plot(df.vol_pct, df.E_Reuss, color=COLORS[2], ls=(0, (1, 1.5)), label="inverse rule (Reuss)")
    ax.scatter([m[0] for m in MEASURED], [m[1] for m in MEASURED], s=40, color=TEXT, zorder=5,
               edgecolor="white", linewidth=1.5, label="measured HMS, 30 vol% (Tanaka 1998)")
    ax.axvspan(12, 13, color="#999999", alpha=0.15, lw=0)
    ax.text(12.5, 205, "12-13 vol%\n(commercial HMS)", ha="center", va="bottom", fontsize=8, color=TEXT2)
    ax.set_xlabel("TiB2 volume fraction (%)")
    ax.set_ylabel("Young's modulus E (GPa)")
    ax.set_title("Stiffness", loc="left", fontsize=11)
    ax.set_xlim(0, 35)
    ax.legend(fontsize=8.5, loc="upper left")
    ax = axes[1]
    ax.fill_between(df.vol_pct, df.spec_E_HS_lower, df.spec_E_HS_upper, color=COLORS[0], alpha=0.12, lw=0)
    ax.plot(df.vol_pct, df.spec_E_HS_upper, color=COLORS[0], label="HS upper / lower")
    ax.plot(df.vol_pct, df.spec_E_HS_lower, color=COLORS[0])
    ax.plot(df.vol_pct, df.spec_E_Voigt, color=COLORS[1], ls=(0, (4, 2)), label="rule of mixtures (Voigt)")
    ax.plot(df.vol_pct, df.spec_E_Reuss, color=COLORS[2], ls=(0, (1, 1.5)), label="inverse rule (Reuss)")
    rho30 = df.rho[np.argmin(np.abs(df.vol_pct - 30))]
    ax.scatter([m[0] for m in MEASURED], [m[1] / rho30 for m in MEASURED], s=40, color=TEXT, zorder=5,
               edgecolor="white", linewidth=1.5, label="measured E / mixture density")
    ax.axvspan(12, 13, color="#999999", alpha=0.15, lw=0)
    ax.set_xlabel("TiB2 volume fraction (%)")
    ax.set_ylabel("Specific modulus E/rho (GPa cm3/g = MJ/kg)")
    ax.set_title("Specific stiffness (natural frequency ~ sqrt(E/rho))", loc="left", fontsize=11)
    ax.set_xlim(0, 35)
    ax.legend(fontsize=8.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(HERE / "fig_fe_tib2_bounds.png", dpi=120, facecolor="white")


if __name__ == "__main__":
    main()
