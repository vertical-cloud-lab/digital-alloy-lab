"""matbench_steels: composition -> yield strength (312 steels, Citrine/Matbench).

Magpie ElementProperty features + atomic fractions, RandomForest and
GradientBoosting, nested 5-fold CV on the Matbench folds
(KFold(5, shuffle=True, random_state=18012019)). Then fit on all data and
predict three flywheel / rotor steels from nominal compositions.

Usage: python -I 01_matbench_steels.py <matminer_data_home> <out_dir>
"""
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _style  # noqa: E402
from _style import CAT, TEXT2, NEUTRAL  # noqa: E402

warnings.filterwarnings("ignore")
# matminer 0.8.0 imports pymatgen's old private `_pt_data` (renamed `_PT_DATA`, now 120 entries
# incl. D and T); give it the first 118 elements so MagpieData loads.
import pymatgen.core.periodic_table as _pt  # noqa: E402
if not hasattr(_pt, "_pt_data"):
    _pt._pt_data = dict(list(_pt._PT_DATA.items())[:118])
from matminer.datasets import load_dataset  # noqa: E402
from matminer.featurizers.composition import ElementProperty  # noqa: E402
from pymatgen.core import Composition  # noqa: E402
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor  # noqa: E402
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score  # noqa: E402
from sklearn.model_selection import GridSearchCV, KFold  # noqa: E402

data_home, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
df = load_dataset("matbench_steels", data_home=data_home)
y = df["yield strength"].to_numpy()
comps = [Composition(c) for c in df["composition"]]
ELS = ["Fe", "C", "Mn", "Si", "Cr", "Ni", "Mo", "V", "N", "Nb", "Co", "W", "Al", "Ti"]

# Nominal compositions (wt%), mid-points of the specification ranges:
# AISI 4340 (SAE J404 / AMS 6414), 300M (AMS 6417 / 6419), 18Ni(300) maraging (AMS 6514).
# Handbook yield strengths are typical heat-treated values (see RESULTS.md for sources).
TARGETS = {
    "AISI 4340": ({"C": 0.40, "Mn": 0.70, "Si": 0.25, "Ni": 1.83, "Cr": 0.80, "Mo": 0.25}, (860, 1675),
                  "Q&T; 860 MPa (650 C temper) to 1675 MPa (205 C temper)"),
    "300M": ({"C": 0.43, "Mn": 0.78, "Si": 1.63, "Ni": 1.83, "Cr": 0.83, "Mo": 0.38, "V": 0.08}, (1586, 1724),
             "Q&T 300-315 C; 230 ksi (1586 MPa) design minimum to ~1700 MPa typical"),
    "18Ni(300) maraging": ({"C": 0.01, "Ni": 18.5, "Co": 9.0, "Mo": 4.8, "Ti": 0.65, "Al": 0.10}, (1790, 2070),
                           "solution treated + aged 480 C; ~1790-2070 MPa"),
}


def target_comp(wt):
    w = dict(wt)
    w["Fe"] = 100.0 - sum(w.values())
    return Composition.from_weight_dict(w)


def frac_matrix(cs):
    return np.array([[c.get_atomic_fraction(e) for e in ELS] for c in cs])


ep = ElementProperty.from_preset("magpie")
ep.set_n_jobs(1)


def featurize(cs):
    mag = np.array([ep.featurize(c) for c in cs], dtype=float)
    return np.hstack([mag, 100 * frac_matrix(cs)])


X = featurize(comps)
names = ep.feature_labels() + [f"at%_{e}" for e in ELS]
keep = np.isfinite(X).all(0) & (X.std(0) > 0)
X = X[:, keep]
names = [n for n, k in zip(names, keep) if k]

# ---- domain description -------------------------------------------------
F = 100 * frac_matrix(comps)
fam = []
for row in F:
    d = dict(zip(ELS, row))
    if d["Cr"] >= 10.0:
        fam.append("stainless (Cr >= 10 at%)")
    elif d["Ni"] >= 10.0 and d["Co"] >= 5.0:
        fam.append("maraging-type (Ni >= 10, Co >= 5 at%)")
    elif d["Co"] >= 5.0 or d["Ni"] >= 5.0:
        fam.append("other high Co/Ni (secondary hardening)")
    else:
        fam.append("Cr-Mo-V(-Co) tool-steel type (Ni, Co < 5, Cr < 10 at%)")
fam_counts = pd.Series(fam).value_counts().to_dict()
ranges = {e: [float(F[:, i].min()), float(np.median(F[:, i])), float(F[:, i].max())] for i, e in enumerate(ELS)}

# ---- nested CV ------------------------------------------------------------
outer = KFold(5, shuffle=True, random_state=18012019)
models = {
    "RandomForest": (RandomForestRegressor(n_estimators=400, n_jobs=2, random_state=0),
                     {"max_features": [0.33, 1.0], "min_samples_leaf": [1, 3]}),
    "GradientBoosting": (GradientBoostingRegressor(n_estimators=600, subsample=0.8, random_state=0),
                         {"learning_rate": [0.03, 0.1], "max_depth": [3, 5]}),
}
results, oof = {}, {}
for name, (est, grid) in models.items():
    pred = np.zeros_like(y)
    folds = []
    for tr, te in outer.split(X):
        gs = GridSearchCV(est, grid, cv=KFold(3, shuffle=True, random_state=1),
                          scoring="neg_mean_absolute_error", n_jobs=1)
        gs.fit(X[tr], y[tr])
        p = gs.predict(X[te])
        pred[te] = p
        folds.append({"MAE": mean_absolute_error(y[te], p),
                      "RMSE": float(np.sqrt(mean_squared_error(y[te], p))),
                      "R2": r2_score(y[te], p), "best": gs.best_params_})
    oof[name] = pred
    results[name] = {
        "MAE_mean": float(np.mean([f["MAE"] for f in folds])),
        "MAE_std": float(np.std([f["MAE"] for f in folds])),
        "RMSE_mean": float(np.mean([f["RMSE"] for f in folds])),
        "R2_mean": float(np.mean([f["R2"] for f in folds])),
        "R2_pooled": float(r2_score(y, pred)),
        "folds": folds,
    }
    print(name, {k: v for k, v in results[name].items() if k != "folds"}, flush=True)

# dummy baseline on the same folds
dm = [mean_absolute_error(y[te], np.full(len(te), y[tr].mean())) for tr, te in outer.split(X)]
results["Dummy(mean)"] = {"MAE_mean": float(np.mean(dm)), "MAE_std": float(np.std(dm))}

# ---- final fit + flywheel steels --------------------------------------------
rf = RandomForestRegressor(n_estimators=1000, n_jobs=2, random_state=0, max_features=0.33).fit(X, y)
gb = GradientBoostingRegressor(n_estimators=600, subsample=0.8, learning_rate=0.03, max_depth=3, random_state=0).fit(X, y)
tcomps = [target_comp(v[0]) for v in TARGETS.values()]
Xt = featurize(tcomps)[:, keep]
Ft = 100 * frac_matrix(tcomps)
# applicability: nearest-neighbour distance in at% space vs the data set's own NN distances
D = np.sqrt(((F[:, None, :] - F[None, :, :]) ** 2).sum(-1))
np.fill_diagonal(D, np.inf)
nn_in = D.min(1)
pred_rows = []
for (tname, (wt, hb, hbnote)), xt, ft in zip(TARGETS.items(), Xt, Ft):
    tree_preds = np.array([t.predict(xt[None, :])[0] for t in rf.estimators_])
    dist = np.sqrt(((F - ft) ** 2).sum(1))
    j = int(dist.argmin())
    pred_rows.append({
        "steel": tname,
        "wt_pct": wt,
        "RF_pred_MPa": float(tree_preds.mean()),
        "RF_tree_std_MPa": float(tree_preds.std()),
        "GB_pred_MPa": float(gb.predict(xt[None, :])[0]),
        "handbook_yield_MPa": list(hb),
        "handbook_note": hbnote,
        "nn_distance_at_pct": float(dist[j]),
        "nn_yield_MPa": float(y[j]),
        "nn_composition": df["composition"].iloc[j],
        "nn_distance_percentile_vs_dataset": float((nn_in < dist[j]).mean() * 100),
    })
    print(pred_rows[-1], flush=True)

imp = pd.Series(rf.feature_importances_, index=names).sort_values(ascending=False).head(12)
summary = {
    "n": int(len(y)),
    "yield_MPa_range": [float(y.min()), float(np.median(y)), float(y.max())],
    "families": fam_counts,
    "at_pct_ranges_min_median_max": ranges,
    "dataset_nn_distance_at_pct_median": float(np.median(nn_in)),
    "dataset_nn_distance_at_pct_p95": float(np.percentile(nn_in, 95)),
    "cv": results,
    "flywheel_steels": pred_rows,
    "rf_top_importances": imp.round(4).to_dict(),
}
with open(os.path.join(out, "matbench_steels_results.json"), "w") as f:
    json.dump(summary, f, indent=1, default=str)
# out-of-fold predictions only (row = position in the matbench_steels order); the measured values
# come from matminer.datasets.load_dataset("matbench_steels")
pd.DataFrame({"row": np.arange(len(y)), "family": fam,
              "oof_RF": oof["RandomForest"].round(1), "oof_GB": oof["GradientBoosting"].round(1)}).to_csv(
    os.path.join(out, "matbench_steels_oof.csv"), index=False)

# ---- figure ---------------------------------------------------------------
_style.apply()
import matplotlib.pyplot as plt  # noqa: E402

fig, axs = plt.subplots(1, 3, figsize=(13.2, 4.4), gridspec_kw={"width_ratios": [1, 1, 1.15]})
lo, hi = 900, 2650
for ax, (name, col) in zip(axs[:2], [("RandomForest", CAT[0]), ("GradientBoosting", CAT[1])]):
    ax.plot([lo, hi], [lo, hi], color=NEUTRAL, lw=1.2, zorder=1)
    ax.scatter(y, oof[name], s=22, color=col, edgecolor="white", linewidth=0.6, zorder=2)
    r = results[name]
    ax.set_title(f"{name}, nested 5-fold CV", loc="left")
    ax.text(0.04, 0.96, f"MAE {r['MAE_mean']:.0f} ± {r['MAE_std']:.0f} MPa\nRMSE {r['RMSE_mean']:.0f} MPa\n"
            f"R² {r['R2_pooled']:.2f} (pooled)", transform=ax.transAxes, va="top", fontsize=9)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal")
    ax.set_xlabel("Measured yield strength (MPa)")
axs[0].set_ylabel("Predicted yield strength (MPa)")
ax = axs[2]
summary_p95 = float(np.percentile(nn_in, 95))
ypos = np.arange(len(pred_rows))[::-1]
for yp, r in zip(ypos, pred_rows):
    ax.plot(r["handbook_yield_MPa"], [yp, yp], color=NEUTRAL, lw=8, solid_capstyle="round", zorder=1)
    ax.errorbar(r["RF_pred_MPa"], yp + 0.12, xerr=r["RF_tree_std_MPa"], fmt="o", ms=7, color=CAT[0],
                ecolor=CAT[0], elinewidth=1.5, capsize=0, zorder=3)
    ax.plot(r["GB_pred_MPa"], yp - 0.12, "s", ms=7, color=CAT[1], zorder=3)
    ood = r["nn_distance_at_pct"] > summary_p95
    ax.text(710, yp - 0.36, f"nearest training steel {r['nn_distance_at_pct']:.1f} at% away"
            + (" (outside the data)" if ood else " (inside the data)"), fontsize=8, color=TEXT2, va="center")
ax.set_yticks(ypos)
ax.set_yticklabels([r["steel"] for r in pred_rows])
ax.set_ylim(-0.7, len(pred_rows) - 0.3)
ax.set_xlim(700, 2300)
ax.set_xlabel("Yield strength (MPa)")
ax.set_title("Flywheel steels: prediction vs handbook", loc="left")
from matplotlib.lines import Line2D  # noqa: E402
ax.legend(handles=[Line2D([], [], color=NEUTRAL, lw=8, label="Handbook range (heat-treatment dependent)"),
                   Line2D([], [], marker="o", ls="", color=CAT[0], label="RandomForest (± tree spread)"),
                   Line2D([], [], marker="s", ls="", color=CAT[1], label="GradientBoosting")],
          loc="upper center", bbox_to_anchor=(0.45, -0.17), ncol=1, fontsize=8.5)
fig.suptitle("matbench_steels (312 steels): composition-only models cannot see heat treatment",
             x=0.01, ha="left", fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(out, "fig_matbench_steels_parity.png"), bbox_inches="tight")
print("done")
