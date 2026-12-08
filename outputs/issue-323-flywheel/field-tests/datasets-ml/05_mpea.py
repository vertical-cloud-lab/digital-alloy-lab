"""MPEA mechanical property data set (Borg et al. 2020, Sci. Data 7:430,
doi:10.1038/s41597-020-00768-9; github.com/CitrineInformatics/MPEA_dataset).

Room-temperature yield strength, density and Young's modulus summary:
specific yield strength (YS/rho) and specific modulus (E/rho) of multi-
principal-element alloys next to typical rotor steels / Ti-6Al-4V.

Usage: python -I 05_mpea.py <MPEA_dataset.csv> <out_dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _style  # noqa: E402
from _style import CAT, NEUTRAL, TEXT2  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
df = pd.read_csv(src)
c = {k: [x for x in df.columns if k in x][0] for k in
     ["Microstructure", "BCC/FCC/other", "Exp. Density", "Calculated Density", "Type of test", "Test temperature",
      "YS (MPa)", "UTS (MPa)", "Exp. Young", "Calculated Young", "Elongation (%)"]}
df["rho"] = df[c["Exp. Density"]].fillna(df[c["Calculated Density"]])
df["E_exp"] = df[c["Exp. Young"]]
df["E_calc"] = df[c["Calculated Young"]]
T = df[c["Test temperature"]]
rt = T.between(15, 30)
ys = df[c["YS (MPa)"]]
test = df[c["Type of test"]].fillna("?")
sel = rt & ys.notna() & df.rho.notna()
d = df[sel].copy()
d["YS"] = ys[sel]
d["test"] = test[sel]
d["phase"] = df.loc[sel, c["BCC/FCC/other"]]
d["spec_YS"] = d.YS / d.rho  # MPa/(g/cm3) = kN*m/kg
d["elong"] = df.loc[sel, c["Elongation (%)"]]

summ = {"rows_total": int(len(df)), "rows_RT_with_YS": int(len(d)),
        "by_test": d.test.value_counts().to_dict()}
for t in ("T", "C"):
    s = d[d.test == t]
    summ[f"specific_YS_kNm_per_kg_{t}"] = {
        "n": int(len(s)), "median": float(s.spec_YS.median()), "p90": float(s.spec_YS.quantile(0.9)),
        "max": float(s.spec_YS.max()),
        "by_phase_median": s.groupby("phase").spec_YS.median().round(1).to_dict(),
        "n_above_250": int((s.spec_YS > 250).sum()),
    }
tens = d[(d.test == "T")].sort_values("spec_YS", ascending=False)
summ["top10_tension_specific_YS"] = tens[["FORMULA", "phase", "rho", "YS", "spec_YS", "elong"]].head(10).round(2).to_dict("records")
# Young's modulus: measured where available, otherwise the data set's calculated (rule-of-mixtures) value
e = df[df.rho.notna() & df.E_exp.notna()].drop_duplicates("FORMULA")
e2 = df[df.rho.notna() & df.E_calc.notna()].drop_duplicates("FORMULA")
summ["E_over_rho_measured"] = {"n_alloys": int(len(e)), "median": float((e.E_exp / e.rho).median()),
                               "p10_p90": [float((e.E_exp / e.rho).quantile(0.1)), float((e.E_exp / e.rho).quantile(0.9))],
                               "max": float((e.E_exp / e.rho).max()),
                               "max_formula": e.loc[(e.E_exp / e.rho).idxmax(), "FORMULA"]}
summ["E_over_rho_calculated"] = {"n_alloys": int(len(e2)), "median": float((e2.E_calc / e2.rho).median()),
                                 "p10_p90": [float((e2.E_calc / e2.rho).quantile(0.1)), float((e2.E_calc / e2.rho).quantile(0.9))]}
# typical handbook reference points (YS MPa, rho g/cm3)
REF = {"AISI 4340 (Q&T 205 C)": (1675, 7.85), "18Ni(300) maraging": (2000, 8.0), "Ti-6Al-4V (annealed)": (880, 4.43),
       "7075-T6 Al": (503, 2.81)}
summ["reference_specific_YS"] = {k: round(v[0] / v[1], 1) for k, v in REF.items()}
with open(os.path.join(out, "mpea_results.json"), "w") as f:
    json.dump(summ, f, indent=1, default=float)
print(json.dumps(summ, indent=1, default=float))

_style.apply()
import matplotlib.pyplot as plt  # noqa: E402

fig, axs = plt.subplots(1, 2, figsize=(12.4, 4.8))
ax = axs[0]
for col, t, lab in ((CAT[0], "C", "Compression"), (CAT[1], "T", "Tension")):
    s = d[d.test == t]
    ax.scatter(s.rho, s.YS, s=16, color=col, edgecolor="white", lw=0.4, label=f"MPEA, {lab.lower()} (n={len(s)})", zorder=2)
xx = np.linspace(2, 14, 50)
for k, xl in ((100, 13.9), (200, 13.9), (300, 9.6)):
    ax.plot(xx, k * xx, color=NEUTRAL, lw=1, zorder=1)
    ax.text(xl, k * xl + 30, f"YS/ρ = {k} kN·m/kg", fontsize=8, color=TEXT2, ha="right", va="bottom",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85), zorder=4)
for name, (y0, r0) in REF.items():
    ax.plot(r0, y0, "D", color="#191919", ms=6, zorder=3)
    ax.annotate(name, (r0, y0), xytext=(6, 4), textcoords="offset points", fontsize=8, color="#191919",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85), zorder=4)
ax.set_xlim(2, 14)
ax.set_ylim(0, 3000)
ax.set_xlabel("Density (g/cm³)")
ax.set_ylabel("Room-temperature yield strength (MPa)")
ax.set_title("MPEA yield strength vs density (Borg et al. 2020)", loc="left")
ax.legend(loc="lower right", fontsize=8.5, frameon=True, facecolor="white", edgecolor="none", framealpha=0.9)
ax = axs[1]
ax.scatter(e2.rho, e2.E_calc, s=12, color="#d0d0d0", lw=0, label=f"Calculated E, rule of mixtures (n={len(e2)})", zorder=1)
ax.scatter(e.rho, e.E_exp, s=22, color=CAT[0], edgecolor="white", lw=0.5, label=f"Measured E (n={len(e)})", zorder=2)
ax.plot(xx, 25 * xx, color=NEUTRAL, lw=1)
ax.text(13.8, 25 * 13.8 - 8, "E/ρ = 25 MJ/kg (steel, Ti, Al)", ha="right", va="top", fontsize=8, color=TEXT2)
ax.set_xlim(2, 14)
ax.set_ylim(0, 420)
ax.set_xlabel("Density (g/cm³)")
ax.set_ylabel("Young's modulus (GPa)")
ax.set_title("MPEA Young's modulus vs density", loc="left")
ax.legend(loc="upper left", fontsize=8.5)
fig.tight_layout()
fig.savefig(os.path.join(out, "fig_mpea_strength_modulus.png"), bbox_inches="tight")
print("done")
