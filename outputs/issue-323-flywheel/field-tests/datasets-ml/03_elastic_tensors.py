"""elastic_tensor_2015 (de Jong et al. 2015, Sci. Data 2:150009): DFT (PBE)
elastic tensors of 1181 inorganic compounds. Young's modulus from the VRH
averages, E = 9KG/(3K+G); density from the relaxed structure; specific
modulus E/rho (GPa per g/cm3 = MJ/kg).

Usage: python -I 03_elastic_tensors.py <matminer_data_home> <out_dir>
"""
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _style  # noqa: E402
from _style import CAT, NEUTRAL, TEXT2  # noqa: E402

warnings.filterwarnings("ignore")
from matminer.datasets import load_dataset  # noqa: E402

data_home, out = sys.argv[1], sys.argv[2]
df = load_dataset("elastic_tensor_2015", data_home=data_home)
df["density"] = [s.density for s in df["structure"]]
df["reduced"] = [s.composition.reduced_formula for s in df["structure"]]
K, G = df["K_VRH"], df["G_VRH"]
df["E"] = 9 * K * G / (3 * K + G)
df["E_over_rho"] = df["E"] / df["density"]
ok = (K > 0) & (G > 0)

# structural metals, preferred ground-state space groups at room temperature
METALS = {"Fe": 229, "Ni": 225, "Ti": 194, "Al": 225, "Mg": 194, "Be": 194, "Co": 194, "Cu": 225,
          "W": 229, "Mo": 229, "Cr": 229, "V": 229, "Nb": 229, "Zr": 194}
# typical room-temperature polycrystalline values (handbook): E (GPa), density (g/cm3)
EXP = {"Fe": (211, 7.87), "Ni": (200, 8.91), "Ti": (116, 4.51), "Al": (70, 2.70), "Mg": (45, 1.74),
       "Be": (287, 1.85), "Co": (209, 8.90), "Cu": (130, 8.96), "W": (411, 19.3), "Mo": (329, 10.2)}
REINF = ["TiB2", "ZrB2", "TiC", "ZrC", "B4C", "SiC", "Al2O3", "WC", "TiN", "AlN", "Si3N4", "BN",
         "B6O", "MgO", "Al4C3", "Be2C", "AlB2", "Mo2C", "VC", "NbC", "HfC", "TaC", "CrB2", "HfB2"]
SHOW_METALS = ["Fe", "Ni", "Ti", "Al", "Mg", "Be", "Co", "Cu"]

rows, metal_rows, reinf_rows = [], [], []
for i, r in df[ok].iterrows():
    cat = "other"
    if r["reduced"] in METALS and int(r["space_group"]) == METALS[r["reduced"]]:
        cat = "metal_element"  # room-temperature polymorph only
    elif r["reduced"] in REINF and (r["reduced"] != "BN" or int(r["space_group"]) == 216):
        cat = "reinforcement"  # h-BN excluded, cubic BN kept
    rows.append({"formula": r["reduced"], "material_id": r["material_id"], "space_group": int(r["space_group"]),
                 "density_g_cm3": round(r["density"], 4), "K_VRH_GPa": r["K_VRH"], "G_VRH_GPa": r["G_VRH"],
                 "E_GPa": round(r["E"], 2), "E_over_rho_MJ_per_kg": round(r["E_over_rho"], 3), "category": cat})
allrows = pd.DataFrame(rows)
allrows[["formula", "density_g_cm3", "E_GPa", "E_over_rho_MJ_per_kg", "category", "material_id", "space_group"]] \
    .sort_values(["category", "formula"]).to_csv(os.path.join(out, "elastic_specific_modulus.csv"), index=False)

met = allrows[allrows.category == "metal_element"].copy()
met["preferred_sg"] = met.formula.map(METALS)
met_main = met[met.space_group == met.preferred_sg].sort_values("E_over_rho_MJ_per_kg")
comp = []
for _, r in met_main.iterrows():
    e_exp, rho_exp = EXP.get(r.formula, (np.nan, np.nan))
    comp.append({"element": r.formula, "mp_id": r.material_id, "sg": r.space_group,
                 "E_DFT_GPa": r.E_GPa, "E_exp_GPa": e_exp,
                 "E_err_pct": round(100 * (r.E_GPa - e_exp) / e_exp, 1) if e_exp == e_exp else None,
                 "rho_DFT": r.density_g_cm3, "rho_exp": rho_exp,
                 "Erho_DFT": r.E_over_rho_MJ_per_kg,
                 "Erho_exp": round(e_exp / rho_exp, 1) if e_exp == e_exp else None})
rein = allrows[allrows.category == "reinforcement"].sort_values("E_over_rho_MJ_per_kg", ascending=False)
summary = {
    "n_total": int(len(df)), "n_valid": int(ok.sum()),
    "metals_dft_vs_exp": comp,
    "metal_polymorphs_listed": met[["formula", "space_group", "E_GPa", "E_over_rho_MJ_per_kg"]].to_dict("records"),
    "reinforcements": rein[["formula", "material_id", "space_group", "density_g_cm3", "E_GPa",
                            "E_over_rho_MJ_per_kg"]].to_dict("records"),
    "reinforcements_missing": sorted(set(REINF) - set(rein.formula)),
    "all_median_E_over_rho": float(allrows.E_over_rho_MJ_per_kg.median()),
}
with open(os.path.join(out, "elastic_tensor_results.json"), "w") as f:
    json.dump(summary, f, indent=1, default=float)
print(pd.DataFrame(comp).to_string())
print(rein[["formula", "material_id", "space_group", "density_g_cm3", "E_GPa", "E_over_rho_MJ_per_kg"]].to_string())
print("missing:", summary["reinforcements_missing"])

# ---- figure ---------------------------------------------------------------
_style.apply()
import matplotlib.pyplot as plt  # noqa: E402

fig, ax = plt.subplots(figsize=(9.6, 6.0))
oth = allrows[allrows.category == "other"]
ax.scatter(oth.density_g_cm3, oth.E_over_rho_MJ_per_kg, s=9, color="#d9d9d9", lw=0, label="Other compounds in the data set", zorder=1)
# one point per reinforcement formula: the stiffest polymorph
rbest = rein.sort_values("E_over_rho_MJ_per_kg", ascending=False).drop_duplicates("formula")
ax.scatter(rbest.density_g_cm3, rbest.E_over_rho_MJ_per_kg, s=46, color=CAT[1], edgecolor="white", lw=0.8,
           label="Ceramic reinforcement phases (DFT)", zorder=3)
shown = met_main[met_main.formula.isin(SHOW_METALS)]
ax.scatter(shown.density_g_cm3, shown.E_over_rho_MJ_per_kg, s=46, color=CAT[0], edgecolor="white", lw=0.8,
           label="Elemental metals (DFT, PBE)", zorder=4)
ex = pd.DataFrame([(k, v[1], v[0] / v[1]) for k, v in EXP.items() if k in SHOW_METALS], columns=["el", "rho", "erho"])
ax.scatter(ex.rho, ex.erho, s=46, facecolor="white", edgecolor=CAT[0], lw=1.6, marker="D",
           label="Elemental metals (experiment, handbook)", zorder=4)
ax.axhspan(25.5, 27, color=CAT[0], alpha=0.10, lw=0, zorder=0)
ax.text(19.8, 28.0, "Fe, Ti, Al, Mg (experiment): 25.7-26.8 MJ/kg", color=TEXT2, fontsize=8.5, ha="right")
# labels (subset; every point is in elastic_specific_modulus.csv)
RLAB = {"TiB2": (6, 2), "SiC": (-6, 3), "Al2O3": (6, 3), "TiC": (6, -10), "VC": (6, 2), "WC": (6, 2), "B6O": (6, 2),
        "Si3N4": (-6, -8), "NbC": (6, 2), "TaC": (6, 2), "MgO": (6, -9), "Mo2C": (6, 2), "HfC": (6, 2)}
lab_off = {"Be": (-7, 3), "Fe": (6, -10), "Al": (6, 2), "Ti": (6, 4), "Mg": (-6, 6), "Ni": (6, -6), "Co": (6, 4),
           "Cu": (6, -4), "W": (6, 2), "Mo": (6, 2), "Cr": (6, 2), "V": (6, 2), "Nb": (6, -6), "Zr": (6, 2)}
for _, r in shown.iterrows():
    dx, dy = lab_off.get(r.formula, (6, 2))
    ax.annotate(r.formula, (r.density_g_cm3, r.E_over_rho_MJ_per_kg), xytext=(dx, dy), textcoords="offset points",
                fontsize=8.5, color="#191919", ha="right" if dx < 0 else "left")
for _, r in rbest.iterrows():
    if r.formula in RLAB:
        dx, dy = RLAB[r.formula]
        ax.annotate(r.formula, (r.density_g_cm3, r.E_over_rho_MJ_per_kg), xytext=(dx, dy), textcoords="offset points",
                    fontsize=8.5, color="#191919", ha="right" if dx < 0 else "left")
ax.set_yscale("log")
ax.set_xlim(0, 20)
ax.set_ylim(3, 600)
ax.set_xlabel("Density (g/cm³)")
ax.set_ylabel("Specific modulus E/ρ (MJ/kg = GPa per g/cm³), log")
ax.set_title("Specific stiffness: structural metals sit together; only Be, borides and carbides move it", loc="left")
ax.legend(loc="upper right", fontsize=8.5)
_style.note(ax, "Data: elastic_tensor_2015 (de Jong et al. 2015, doi:10.1038/sdata.2015.9), E = 9KG/(3K+G) from VRH averages.",
            loc=(0.0, -0.1))
fig.tight_layout()
fig.savefig(os.path.join(out, "fig_elastic_specific_modulus.png"), bbox_inches="tight")
print("done")
