"""NIMS steel fatigue data (Agrawal et al. 2014, IMMI 3:8, Additional file 1):
437 steels, composition + processing + inclusion area fractions -> rotating-
bending fatigue strength at 1e7 cycles (MPa).

GBM / RF with repeated 10-fold CV, permutation importance on held-out folds,
partial dependence for the inclusion parameters and tempering temperature,
"does inclusion content add information beyond composition + processing"
(CV with and without dA/dB/dC, residual regression), Murakami sqrt(area)
comparison.

The raw table is NOT written out (NIMS restricts redistribution); only
derived results are.

Usage: python -I 02_nims_fatigue.py <path/to/40192_2013_16_MOESM1_ESM.xlsx> <out_dir>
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
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor  # noqa: E402
from sklearn.inspection import partial_dependence, permutation_importance  # noqa: E402
from sklearn.linear_model import LinearRegression, RidgeCV  # noqa: E402
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score  # noqa: E402
from sklearn.model_selection import KFold, RepeatedKFold  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

xlsx, out = sys.argv[1], sys.argv[2]
df = pd.read_excel(xlsx)
y = df["Fatigue"].to_numpy(float)
FEATS = [c for c in df.columns if c not in ("Sl. No.", "Fatigue")]
X = df[FEATS].to_numpy(float)
INCL = ["dA", "dB", "dC"]
LABEL = {"dA": "dA, A-type (sulfide) inclusions", "dB": "dB, B-type (alumina stringer) inclusions",
         "dC": "dC, C-type (globular oxide) inclusions", "TT": "Tempering temperature TT"}

route = np.where(df["CT"] > 30, "carburized + hardened + tempered",
                 np.where(df["THT"] > 30, "through-hardened + tempered", "normalized (carbon steels)"))
routes = pd.Series(route).value_counts().to_dict()


def gbm():
    return GradientBoostingRegressor(n_estimators=800, learning_rate=0.03, max_depth=3, subsample=0.8,
                                     random_state=0)


def rf():
    return RandomForestRegressor(n_estimators=500, max_features=0.5, n_jobs=2, random_state=0)


def ridge():
    return make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 3, 13)))


def cv_eval(make, Xm, n_rep=3, perm=False):
    rkf = RepeatedKFold(n_splits=10, n_repeats=n_rep, random_state=42)
    preds = np.zeros((n_rep, len(y)))
    pi = []
    for i, (tr, te) in enumerate(rkf.split(Xm)):
        m = make().fit(Xm[tr], y[tr])
        preds[i // 10, te] = m.predict(Xm[te])
        if perm:
            r = permutation_importance(m, Xm[te], y[te], n_repeats=5, random_state=i, scoring="r2")
            pi.append(r.importances_mean)
    r2s = [r2_score(y, p) for p in preds]
    maes = [mean_absolute_error(y, p) for p in preds]
    rmses = [np.sqrt(mean_squared_error(y, p)) for p in preds]
    rs = [np.corrcoef(y, p)[0, 1] for p in preds]
    res = {"R2": float(np.mean(r2s)), "R2_sd": float(np.std(r2s)), "MAE": float(np.mean(maes)),
           "RMSE": float(np.mean(rmses)), "pearson_r": float(np.mean(rs))}
    return res, preds.mean(0), (np.mean(pi, 0) if perm else None)


results = {}
res_gbm, oof_gbm, pi_gbm = cv_eval(gbm, X, perm=True)
results["GBM_all25"] = res_gbm
results["RF_all25"], oof_rf, _ = cv_eval(rf, X)
results["Ridge_all25"], _, _ = cv_eval(ridge, X)
noinc = [i for i, f in enumerate(FEATS) if f not in INCL]
results["GBM_without_dA_dB_dC"], oof_noinc, _ = cv_eval(gbm, X[:, noinc])
for k, v in results.items():
    print(k, v, flush=True)

# inclusions vs the residual of a model that never saw them
resid = y - oof_noinc
lr = LinearRegression().fit(df[INCL].to_numpy(), resid)
resid_fit = {"coef_MPa_per_pct_area": dict(zip(INCL, lr.coef_.round(1).tolist())),
             "R2_of_residual": float(lr.score(df[INCL].to_numpy(), resid))}
per_route_resid = {}
for rname in sorted(set(route)):
    msk = route == rname
    if msk.sum() > 20:
        l2 = LinearRegression().fit(df.loc[msk, INCL].to_numpy(), resid[msk])
        per_route_resid[rname] = {"n": int(msk.sum()), "coef": dict(zip(INCL, l2.coef_.round(1).tolist())),
                                  "R2": float(l2.score(df.loc[msk, INCL].to_numpy(), resid[msk]))}

# final model, partial dependence
m = gbm().fit(X, y)
pdp_rows, pdp_summary = [], {}
for f in INCL + ["TT"]:
    j = FEATS.index(f)
    pdr = partial_dependence(m, X, [j], grid_resolution=40, percentiles=(0.0, 1.0), kind="average",
                             method="brute")
    grid = pdr["grid_values"][0]
    avg = pdr["average"][0]
    for g, a in zip(grid, avg):
        pdp_rows.append({"feature": f, "value": float(g), "predicted_fatigue_MPa": float(a)})
    q05, q95 = np.percentile(df[f], [5, 95])
    a05, a95 = np.interp([q05, q95], grid, avg)
    pdp_summary[f] = {"p5": float(q05), "p95": float(q95), "PD_at_p5": float(a05), "PD_at_p95": float(a95),
                      "delta_MPa_p5_to_p95": float(a95 - a05), "PD_full_range_MPa": float(avg.max() - avg.min())}
pd.DataFrame(pdp_rows).to_csv(os.path.join(out, "nims_inclusion_pdp.csv"), index=False, float_format="%.4g")

# PD restricted to the hardened (high-strength) subset, where Murakami says inclusions matter most
hard = (route != "normalized (carbon steels)") & (df["TT"] <= 450)
pd_hard = {}
if hard.sum() > 30:
    for f in INCL:
        j = FEATS.index(f)
        pdr = partial_dependence(m, X[hard.to_numpy() if hasattr(hard, "to_numpy") else hard], [j],
                                 grid_resolution=30, percentiles=(0.0, 1.0), kind="average", method="brute")
        q05, q95 = np.percentile(df.loc[hard, f], [5, 95])
        a05, a95 = np.interp([q05, q95], pdr["grid_values"][0], pdr["average"][0])
        pd_hard[f] = {"n": int(hard.sum()), "p5": float(q05), "p95": float(q95), "delta_MPa_p5_to_p95": float(a95 - a05)}

# Murakami sqrt(area) model, for scale only (the data have area fractions, not sizes)
mur = {}
for hv in (300, 400, 500, 600):
    mur[f"HV{hv}"] = {f"sqrt_area_{a}um": round(1.56 * (hv + 120) / a ** (1 / 6), 1) for a in (5, 10, 20, 50, 100)}

pi = pd.Series(pi_gbm, index=FEATS).sort_values(ascending=False)
stats = {
    "source": "Agrawal et al. 2014, IMMI 3:8, doi:10.1186/2193-9772-3-8, Additional file 1 (40192_2013_16_MOESM1_ESM.xlsx)",
    "n": int(len(y)), "fatigue_MPa_min_median_max": [float(y.min()), float(np.median(y)), float(y.max())],
    "routes": routes,
    "inclusion_pct_area_mean_max": {f: [float(df[f].mean()), float(df[f].max())] for f in INCL},
    "fraction_rows_with_nonzero": {f: float((df[f] > 0).mean()) for f in INCL},
    "cv_10fold_x3": results,
    "permutation_importance_R2_drop_heldout": pi.round(4).to_dict(),
    "partial_dependence": pdp_summary,
    "partial_dependence_hardened_TT_le_450C": pd_hard,
    "inclusions_vs_residual_of_model_without_them": resid_fit,
    "inclusions_vs_residual_by_route": per_route_resid,
    "fatigue_by_route_median_MPa": pd.Series(y).groupby(route).median().round(0).to_dict(),
    "murakami_sigma_w_MPa": mur,
    "note": "No tensile strength or hardness in this file, so the fatigue/tensile ratio cannot be computed from it.",
}
with open(os.path.join(out, "nims_fatigue_results.json"), "w") as f:
    json.dump(stats, f, indent=1)
# out-of-fold predictions only, keyed by the file's "Sl. No."; the measured fatigue strengths are
# not written (NIMS restricts redistribution of the table)
pd.DataFrame({"sl_no": df["Sl. No."], "route": route, "oof_GBM": oof_gbm.round(1), "oof_RF": oof_rf.round(1),
              "oof_GBM_no_inclusions": oof_noinc.round(1)}).to_csv(
    os.path.join(out, "nims_fatigue_oof.csv"), index=False)
print(json.dumps({k: stats[k] for k in ("partial_dependence", "partial_dependence_hardened_TT_le_450C",
                                         "inclusions_vs_residual_of_model_without_them",
                                         "inclusions_vs_residual_by_route", "fatigue_by_route_median_MPa")}, indent=1))
print(pi.head(10))

# ---- figures ----------------------------------------------------------------
_style.apply()
import matplotlib.pyplot as plt  # noqa: E402

# parity: GBM coloured by route (3 categories)
fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.8), gridspec_kw={"width_ratios": [1, 1.1]})
ax = axs[0]
lo, hi = 150, 1250
ax.plot([lo, hi], [lo, hi], color=NEUTRAL, lw=1.2, zorder=1)
order = ["normalized (carbon steels)", "through-hardened + tempered", "carburized + hardened + tempered"]
for col, rname in zip(CAT[:3], order):
    msk = route == rname
    ax.scatter(y[msk], oof_gbm[msk], s=20, color=col, edgecolor="white", linewidth=0.5, label=f"{rname} (n={msk.sum()})")
ax.set_xlim(lo, hi)
ax.set_ylim(lo, hi)
ax.set_aspect("equal")
ax.set_xlabel("Measured fatigue strength at 10⁷ cycles (MPa)")
ax.set_ylabel("Predicted, out-of-fold (MPa)")
r = results["GBM_all25"]
ax.set_title("Gradient boosting, 10-fold CV ×3", loc="left")
ax.text(0.04, 0.96, f"R² {r['R2']:.3f}   MAE {r['MAE']:.0f} MPa\nRMSE {r['RMSE']:.0f} MPa   r {r['pearson_r']:.3f}\n"
        f"Agrawal et al. 2014: R² > 0.97", transform=ax.transAxes, va="top", fontsize=9)
ax.legend(loc="lower right", fontsize=8)
ax = axs[1]
top = pi.head(12)[::-1]
ax.barh(range(len(top)), top.values, color=[CAT[1] if f in INCL else CAT[0] for f in top.index], height=0.65)
ax.set_yticks(range(len(top)))
ax.set_yticklabels(top.index)
ax.set_xlabel("Drop in held-out R² when the feature is shuffled")
ax.set_title("Permutation importance (held-out folds)", loc="left")
for i, f in enumerate(top.index):
    if f in INCL:
        ax.text(top.values[i] + 0.002, i, "inclusions", va="center", fontsize=8, color=TEXT2)
lowest_incl = {f: pi[f] for f in INCL}
ax.text(0.98, 0.04, "Inclusion terms: " + ", ".join(f"{k} {v:.3f}" for k, v in lowest_incl.items()),
        transform=ax.transAxes, ha="right", fontsize=8, color=TEXT2)
fig.tight_layout()
fig.savefig(os.path.join(out, "fig_nims_parity_importance.png"), bbox_inches="tight")

# partial dependence: 4 facets, shared y
fig, axs = plt.subplots(1, 4, figsize=(13.5, 3.8), sharey=True)
pdp = pd.DataFrame(pdp_rows)
ylo = np.floor(pdp.predicted_fatigue_MPa.min() / 10) * 10 - 20
yhi = np.ceil(pdp.predicted_fatigue_MPa.max() / 10) * 10 + 30
for ax, f in zip(axs, INCL + ["TT"]):
    s = pdp[pdp.feature == f]
    ax.plot(s.value, s.predicted_fatigue_MPa, color=CAT[1] if f in INCL else CAT[0], lw=2)
    vals = df[f].to_numpy()
    ax.plot(vals, np.full_like(vals, ylo + 4.0), "|", color=TEXT2, ms=7, alpha=0.35)
    ax.set_title(LABEL[f], loc="left", fontsize=9.5)
    ax.set_xlabel("% area" if f in INCL else "°C (30 = no temper)")
    d = pdp_summary[f]
    ax.text(0.04, 0.95, f"5th→95th pct: {d['delta_MPa_p5_to_p95']:+.0f} MPa", transform=ax.transAxes,
            va="top", fontsize=8.5)
axs[0].set_ylabel("Partial dependence:\npredicted fatigue strength (MPa)")
axs[0].set_ylim(ylo, yhi)
fig.suptitle("NIMS fatigue (437 steels): average model response; ticks show where the data are",
             x=0.01, ha="left", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(out, "fig_nims_partial_dependence.png"), bbox_inches="tight")
print("done")
