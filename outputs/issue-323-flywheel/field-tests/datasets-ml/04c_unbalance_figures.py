"""Figures for the Fraunhofer unbalance analysis, drawn from the CSV/JSON that
04b_unbalance_analysis.py writes (so they can be redrawn without retraining).

Usage: python -I 04c_unbalance_figures.py <out_dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _style  # noqa: E402
from _style import CAT, NEUTRAL, TEXT2  # noqa: E402

OUT = sys.argv[1]
U = {0: 0.0, 1: 45.9, 2: 60.7, 3: 75.5, 4: 152.1}
RAMP = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]  # ordinal blue ramp (validated)
amp = pd.read_csv(os.path.join(OUT, "unbalance_1x_amplitude_all.csv"))
res = json.load(open(os.path.join(OUT, "unbalance_results.json")))
acs = pd.read_csv(os.path.join(OUT, "unbalance_accuracy_vs_speed.csv"))

_style.apply()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

# ---- figure 1: 1x amplitude vs speed, and the level-3 -> level-4 doubling test
fig, axs = plt.subplots(1, 2, figsize=(12.8, 4.7), gridspec_kw={"width_ratios": [1.15, 1]})
ax = axs[0]
a1 = amp[(amp.set == "D") & (amp.sensor == 1)]
for lvl in range(5):
    s = a1[a1.unbalance_level == lvl]
    ax.plot(s.speed_rpm, s.amp_1x, color=RAMP[lvl], lw=2, label=f"{lvl}: U = {U[lvl]:g} g·mm")
ax.set_yscale("log")
ax.set_xlabel("Shaft speed (rpm)")
ax.set_ylabel("1× amplitude, sensor 1 (raw signal units, log)")
ax.set_title("1× vibration vs speed by unbalance level (development runs)", loc="left")
ax.legend(title="Level: added unbalance", loc="lower right", fontsize=8, title_fontsize=8.5)
ax.annotate("rig resonance\n≈1500 rpm (25 Hz)", xy=(1525, 0.017), xytext=(1750, 0.03), fontsize=8.5, color=TEXT2,
            arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.8))
ax.set_ylim(1e-5, 6e-2)
ax = axs[1]
for col, st, lab in ((CAT[0], "D", "Development runs"), (CAT[1], "E", "Evaluation runs (re-assembled)")):
    p = amp[(amp.set == st) & (amp.sensor == 1)].pivot(index="speed_rpm", columns="unbalance_level", values="amp_1x").dropna()
    ax.plot(p.index, p[4] / p[3], "-o", color=col, ms=4, lw=2, label=lab)
ax.axhline(U[4] / U[3], color=NEUTRAL, lw=1.5, ls="--")
ax.text(2390, 0.2, f"Dashed: U ratio {U[4] / U[3]:.2f} (mass doubled, same 23 mm radius)", ha="right",
        fontsize=8.5, color=TEXT2)
ax.set_ylim(0, 4)
ax.set_xlabel("Shaft speed (rpm)")
ax.set_ylabel("1× amplitude ratio, level 4 / level 3")
ax.set_title("Doubling the unbalance roughly doubles the 1× amplitude", loc="left")
ax.legend(loc="upper left", fontsize=8.5)
ph = res["physics"]["sensor1"]
_style.note(ax, f"Median ratio, development runs: {ph['A4_over_A3_median']:.2f} (10th–90th pct "
                f"{ph['A4_over_A3_p10_p90'][0]:.2f}–{ph['A4_over_A3_p10_p90'][1]:.2f}). Levels 1–2 are not "
                "monotone in U: the added\nmass adds vectorially to the shaft's own residual unbalance, "
                "whose phase is not recorded.", loc=(0.0, -0.15))
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_unbalance_1x_vs_speed.png"), bbox_inches="tight")

# ---- figure 2: confusion matrix (best 5-class) and accuracy vs speed
best_5, best_bin = res["best_5class"], res["best_binary"]
cm = np.array(res["confusion_5class_best"], float)
cmn = cm / cm.sum(1, keepdims=True)
fig, axs = plt.subplots(1, 2, figsize=(12.4, 4.7), gridspec_kw={"width_ratios": [1, 1.3]})
ax = axs[0]
ax.imshow(cmn, cmap=LinearSegmentedColormap.from_list("b", ["#ffffff", "#cce3fd", "#257de0", "#0e3d7e"]), vmin=0, vmax=1)
for i in range(5):
    for j in range(5):
        ax.text(j, i, f"{cmn[i, j]:.2f}", ha="center", va="center", fontsize=9,
                color="white" if cmn[i, j] > 0.55 else "#191919")
ax.set_xticks(range(5))
ax.set_yticks(range(5))
ax.set_xticklabels([f"{k}\n{U[k]:g}" for k in range(5)], fontsize=8.5)
ax.set_yticklabels([f"{k} ({U[k]:g})" for k in range(5)], fontsize=8.5)
ax.set_xlabel("Predicted level (U, g·mm)")
ax.set_ylabel("True level (U, g·mm), evaluation runs")
ax.grid(False)
for s in ax.spines.values():
    s.set_visible(False)
short5 = best_5.split(" | ")[0].split(" (")[0]
ax.set_title(f"5-class: {short5}\nevaluation accuracy {res['classifiers'][best_5]['acc']:.3f}, row-normalised",
             loc="left", fontsize=10)
ax = axs[1]
ax.plot(acs.speed_rpm, acs.acc_binary_best, "-o", color=CAT[0], ms=5, label="Binary (any unbalance vs none)")
ax.plot(acs.speed_rpm, acs.acc_5class_best, "-s", color=CAT[1], ms=5, label="5-class (level 0–4)")
ax.set_ylim(0, 1.03)
ax.set_xlabel("Shaft speed (rpm), evaluation runs")
ax.set_ylabel("Accuracy")
shortb = best_bin.split(" | ")[0].split(" (")[0]
ax.set_title("Accuracy vs speed (train on D, test on E)", loc="left")
ax.legend(loc="lower left", fontsize=8.5)
_style.note(ax, f"Binary model: {shortb}, accuracy {res['classifiers'][best_bin]['acc']:.3f}. "
                "Mey et al. 2020 best (binary, FCN on FFT): 0.986.", loc=(0.0, -0.14))
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_unbalance_classifier.png"), bbox_inches="tight")
print("done")
