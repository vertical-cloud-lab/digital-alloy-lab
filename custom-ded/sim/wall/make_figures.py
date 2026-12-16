"""Figures for the wall study from out/cases/*.json (run after run_wall.py).

    figures/wall_interlayer.png  interlayer temperature vs layer, by alloy and preheat (+ dwell sensitivity)
    figures/wall_bow.png         plate bow by alloy and preheat (free and clamped-then-released) and bow profiles
    figures/wall_stress.png      longitudinal residual stress along the wall height
"""
from __future__ import annotations

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = os.path.join(HERE, "out", "cases")
FIG = os.path.join(HERE, "figures")
ALLOYS = [("NAB", "NAB (C95800)"), ("CuNi70", "CuNi 70/30"), ("Cu", "Pure Cu")]
PRE = [25, 200, 400]
COL = {25: "#257de0", 200: "#f47230", 400: "#00b894"}  # validated categorical slots 1-3
LS = {25: "-", 200: "--", 400: ":"}
TXT, TXT2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "legend.frameon": False})


def load():
    out = {}
    if not os.path.isdir(CASES):
        return out
    for fn in os.listdir(CASES):
        if fn.endswith(".json"):
            r = json.load(open(os.path.join(CASES, fn)))
            out[r["id"]] = r
    return out


def fig_interlayer(R):
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    for ax, (m, name) in zip(axs, ALLOYS):
        for T in PRE:
            r = R.get(f"{m}_T{T}")
            if not r:
                continue
            il = r["interlayer"]
            ax.plot([x["layer"] for x in il], [x["T_mean"] for x in il], color=COL[T], ls=LS[T], lw=2,
                    label=f"{T} °C plate")
        for d, c in (("dwell0", "#6a4ce2"), ("dwell20", "#ee7fac")):
            r = R.get(f"{m}_T25_{d}")
            if r:
                il = r["interlayer"]
                ax.plot([x["layer"] for x in il], [x["T_mean"] for x in il], color=c, lw=1.2,
                        label=f"25 °C, {d[5:]} s dwell")
        q = next((R[k]["q_abs"] for k in R if k.startswith(m + "_T")), None)
        ax.set_title(f"{name}" + (f", {q:.0f} W absorbed" if q else ""), fontsize=9, color=TXT)
        ax.set_xlabel("Layer (0.5 mm each)")
        ax.legend(fontsize=7, loc="upper left")
    axs[0].set_ylabel("Interlayer temperature (°C)\n(top layer mean, start of next pass)")
    fig.suptitle("60 x 2 mm wall, 10 mm/s, 5 s dwell after each pass unless noted (model)", fontsize=9, color=TXT2)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "wall_interlayer.png"), dpi=130)
    plt.close(fig)


def anomalous(mf):
    """Free-plate profile with interior points well above the end supports: unconverged plasticity (Cu, 25 C)."""
    return max(mf["defl_um"]) / 1e3 > 0.2 * mf["bow_mm"]


def fig_bow(R):
    vm = json.load(open(os.path.join(HERE, "out", "validate_mech.json"))) if os.path.exists(
        os.path.join(HERE, "out", "validate_mech.json")) else {}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axs[0]
    w = 0.26
    for j, T in enumerate(PRE):
        xs, free, clamp, bad = [], [], [], []
        for i, (m, _) in enumerate(ALLOYS):
            r = R.get(f"{m}_T{T}")
            if not r:
                continue
            xs.append(i + (j - 1) * w)
            mf = r["mech"]["free"]
            free.append(mf["bow_mm"])
            bad.append(anomalous(mf))
            clamp.append(r["mech"].get("clamped", {}).get("bow_mm", np.nan))
        ok = [not b for b in bad]
        ax.bar(np.array(xs)[ok], np.array(free)[ok], w * 0.92, color=COL[T], label=f"{T} °C, free plate")
        if any(bad):
            ax.bar(np.array(xs)[bad], np.array(free)[bad], w * 0.92, color="white", edgecolor=COL[T], hatch="///",
                   label="free, not converged (excluded)")
        ax.scatter(xs, clamp, marker="D", s=26, color=TXT, zorder=3, label="clamped, then released" if j == 0 else None)
    yb = {e["mat"]: e["bow_mm"] for e in vm.get("yield_bound", [])}
    for i, (m, _) in enumerate(ALLOYS):
        if m in yb:
            ax.hlines(yb[m], i - 1.5 * w, i + 1.5 * w, colors=TXT2, linestyles="--", lw=1,
                      label="beam estimate, wall at yield" if i == 0 else None)
    ax.set_xticks(range(3), [n for _, n in ALLOYS])
    ax.set_ylabel("Plate bow over 150 mm (mm)")
    ax.legend(fontsize=7, loc="upper left", scatterpoints=1)
    ax.set_title("Bow of the 10 mm plate after cooling to 20 °C", fontsize=9, color=TXT)
    ax = axs[1]
    for i, (m, name) in enumerate(ALLOYS):
        r = R.get(f"{m}_T200")
        if not r:
            continue
        mf = r["mech"]["free"]
        ax.plot(mf["x_mm"], np.array(mf["defl_um"]) / 1e3, color=["#257de0", "#f47230", "#00b894"][i], lw=2,
                ls=["-", "--", ":"][i], label=name)
    ax.set_xlabel("Position along plate (mm)")
    ax.set_ylabel("Plate bottom deflection (mm)\n(relative to a line through the ends)")
    ax.set_title("Bow shape, 200 °C plate, free", fontsize=9, color=TXT)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "wall_bow.png"), dpi=130)
    plt.close(fig)


def fig_stress(R):
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    for ax, (m, name) in zip(axs, ALLOYS):
        for T in PRE:
            r = R.get(f"{m}_T{T}")
            if not r:
                continue
            mf = r["mech"]["free"]
            z = (np.array(mf["sxx_layer"]) + 0.5) * 0.5
            ax.plot(mf["sxx_MPa"], z, color=COL[T], ls=LS[T], lw=2, label=f"{T} °C plate")
        ax.axvline(0, color=TXT2, lw=0.8)
        ax.set_title(name, fontsize=9, color=TXT)
        ax.set_xlabel("Longitudinal stress at wall center (MPa)")
        ax.legend(fontsize=7)
    axs[0].set_ylabel("Height in wall (mm)")
    fig.suptitle("Residual stress after cooling, free plate (model; tension positive)", fontsize=9, color=TXT2)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "wall_stress.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(FIG, exist_ok=True)
    R = load()
    fig_interlayer(R)
    fig_bow(R)
    fig_stress(R)
    for f in sorted(os.listdir(FIG)):
        print(f, os.path.getsize(os.path.join(FIG, f)) // 1024, "KB")
