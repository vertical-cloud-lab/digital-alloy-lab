"""Figures for the copper DED melt-pool study (issue 469). Run after windows.py and fd_runs.py."""
from __future__ import annotations

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from materials import ALLOYS, ORDER, SOURCES

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
OUT = os.path.join(HERE, "out")
os.makedirs(FIG, exist_ok=True)

# categorical slots validated with the dataviz validator (adjacent pairs, light surface)
SRC_COLOR = {"IR1070": "#ec4647", "G515": "#008a17", "B450": "#257de0", "GTAW": "#f47230", "PTA": "#6a4ce2"}
SRC_LABEL = {"IR1070": "IR 1070 nm", "G515": "Green 515 nm", "B450": "Blue 450 nm", "GTAW": "GTAW arc", "PTA": "PTA arc"}
ALLOY_COLOR = dict(zip(ORDER, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]))
SHORT = {"Cu": "Pure Cu", "CuCrZr": "CuCrZr", "CuNi90": "CuNi 90/10", "CuNi70": "CuNi 70/30", "NAB": "NAB",
         "AlSi10Mg": "AlSi10Mg", "Al6061": "Al 6061"}
TEXT = "#191919"
GRID = "#d9d9d9"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#8c8c8c", "axes.labelcolor": TEXT, "xtick.color": TEXT,
                     "ytick.color": TEXT, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "lines.linewidth": 2.0, "savefig.dpi": 120})


def load():
    df = pd.read_csv(os.path.join(HERE, "process_windows.csv"))
    return df


def save(fig, name):
    path = os.path.join(FIG, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print("wrote", path, os.path.getsize(path) // 1024, "KB")


def fig_windows(df):
    from matplotlib.lines import Line2D
    levels = {"IR1070": (500, 1000, 1500, 2000), "G515": (500, 1000, 2000), "B450": (200, 500, 1000),
              "GTAW": (1000, 2000, 4000), "PTA": (1000, 2000, 4000)}
    for akey in ORDER:
        fig, axs = plt.subplots(1, 4, figsize=(15, 4.4), sharey=True)
        for ax, srcs in zip(axs, (["IR1070"], ["G515"], ["B450"], ["GTAW", "PTA"])):
            for s in srcs:
                c = SRC_COLOR[s]
                d = df[(df.alloy == akey) & (df.source == s) & (df.T0_C == 25)].sort_values("v_mm_s")
                d4 = df[(df.alloy == akey) & (df.source == s) & (df.T0_C == 400)].sort_values("v_mm_s")
                v = d.v_mm_s.values
                lo = d.P_fusion_thick.values
                up = np.minimum(d.P_overmelt_thick.values, d.P_keyhole_thick.values)
                ax.fill_between(v, lo, np.maximum(up, lo), color=c, alpha=0.18, lw=0)
                ax.plot(v, lo, color=c)
                ax.plot(v, up, color=c, lw=1.0)
                ax.plot(v, d.P_fusion_wall.values, color=c, ls="--")
                ax.plot(v, np.minimum(d.P_overmelt_wall.values, d.P_keyhole_wall.values), color=c, ls=":", lw=1.2)
                ax.plot(d4.v_mm_s.values, d4.P_fusion_thick.values, color=c, ls="-.", lw=1.2)
                if len(srcs) > 1:
                    ax.text(v[0], lo[0] * 0.86, SRC_LABEL[s], color=TEXT, fontsize=8, va="top")
            xmax = 10 if srcs[0] in ("GTAW", "PTA") else 30
            for L in levels[srcs[0]]:
                ax.axhline(L, color="#8c8c8c", lw=0.8)
                ax.text(xmax, L * 1.04, f"{L/1000:g} kW", ha="right", va="bottom", fontsize=8, color="#666666")
            ax.set_yscale("log")
            ax.set_ylim(50, 40000)
            ax.set_xlabel("Travel speed (mm/s)")
            ax.set_title(" + ".join(SRC_LABEL[s] for s in srcs), color=TEXT)
        axs[0].set_ylabel("Delivered power (W)")
        handles = [Line2D([], [], color=TEXT, ls="-", lw=2, label="fusion boundary, thick plate (25 C)"),
                   Line2D([], [], color=TEXT, ls="-", lw=1, label="upper limit, thick plate (over-melting or keyhole)"),
                   Line2D([], [], color=TEXT, ls="--", lw=2, label="fusion boundary, thin wall"),
                   Line2D([], [], color=TEXT, ls=":", lw=1.2, label="upper limit, thin wall"),
                   Line2D([], [], color=TEXT, ls="-.", lw=1.2, label="fusion boundary, thick plate, 400 C preheat")]
        fig.legend(handles=handles, loc="lower center", ncol=5, fontsize=8, bbox_to_anchor=(0.5, -0.07))
        fig.suptitle(f"{ALLOYS[akey].name}: conduction-model process window", color=TEXT)
        fig.text(0.01, -0.12, "Shaded: thick-plate window between the fusion (lack-of-fusion) boundary and the lower of "
                 "over-melting and keyhole. Laser: 1 mm spot (1/e2 diameter), 0.5 mm layers, 1 mm bead; arcs: 4 mm "
                 "bead, 1.5 mm layers. Coupling = base pool absorptance or arc efficiency (README). Gray lines: "
                 "machine power levels.", fontsize=8, color="#666666")
        save(fig, f"window_{akey}.png")


def fig_summary(df):
    srcs = ["IR1070", "G515", "B450", "GTAW", "PTA"]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
    for ax, geo, title in zip(axs, ("thick", "wall"), ("Thick plate (3D heat flow)", "Thin wall (2D heat flow)")):
        M = np.zeros((len(ORDER), len(srcs)))
        for i, a in enumerate(ORDER):
            for j, s in enumerate(srcs):
                v = 10 if s in ("IR1070", "G515", "B450") else 3
                r = df[(df.alloy == a) & (df.source == s) & (df.T0_C == 25) & (df.v_mm_s == v)].iloc[0]
                M[i, j] = r[f"P_fusion_{geo}"]
        im = ax.imshow(np.log10(M), cmap="Blues", vmin=2.0, vmax=4.6, aspect="auto")
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                val = M[i, j]
                txt = f"{val/1000:.1f} kW" if val >= 1000 else f"{val:.0f} W"
                ax.text(j, i, txt, ha="center", va="center", fontsize=9,
                        color="white" if np.log10(val) > 3.5 else TEXT)
        ax.set_xticks(range(len(srcs)), [SRC_LABEL[s].replace(" ", "\n", 1) for s in srcs])
        ax.set_yticks(range(len(ORDER)), [SHORT[a] for a in ORDER])
        ax.grid(False)
        ax.set_title(title, color=TEXT)
    fig.suptitle("Minimum delivered power for a fused bead (25 C substrate; lasers 10 mm/s, arcs 3 mm/s)", color=TEXT)
    fig.text(0.01, -0.06, "Fusion = liquidus isotherm 0.5 layer below the previous layer's top (total pool depth 1.5 "
             "layers) and, on a plate, at least the bead width (laser 1 mm bead, 0.5 mm layers; arc 4 mm bead, 1.5 mm layers).\n"
             "Lasers: base absorptance of the pool; arcs: thermal efficiency. See process_windows.csv for every speed, "
             "preheat and the low/high-absorptance bounds.",
             fontsize=8, color="#666666", wrap=True)
    save(fig, "min_power_summary.png")


def fig_preheat(df):
    fig, axs = plt.subplots(1, 4, figsize=(15, 4.0), sharey=True)
    for ax, (s, geo) in zip(axs, [("IR1070", "thick"), ("IR1070", "wall"), ("B450", "thick"), ("B450", "wall")]):
        ends = []
        for a in ORDER:
            d = df[(df.alloy == a) & (df.source == s) & (df.v_mm_s == 10)].sort_values("T0_C")
            ax.plot(d.T0_C, d[f"P_fusion_{geo}"], color=ALLOY_COLOR[a], marker="o", ms=5)
            ends.append([d[f"P_fusion_{geo}"].values[-1], SHORT[a]])
        ends.sort()
        for i in range(1, len(ends)):  # keep labels at least 12 % apart
            ends[i][0] = max(ends[i][0], ends[i - 1][0] * 1.12)
        for y, name in ends:
            ax.text(412, y, name, fontsize=7, va="center", color=TEXT)
        ax.set_yscale("log")
        ax.set_xlim(0, 520)
        ax.set_xlabel("Substrate / interlayer temperature (C)")
        ax.set_title(f"{SRC_LABEL[s]}, {'thick plate' if geo == 'thick' else 'thin wall'}", color=TEXT)
    axs[0].set_ylabel("Minimum delivered power for fusion (W)")
    fig.suptitle("Effect of preheat on the minimum power (10 mm/s)", color=TEXT)
    save(fig, "preheat_effect.png")


def fig_startup(df):
    fd = json.load(open(os.path.join(OUT, "fd_results.json"))) if os.path.exists(os.path.join(OUT, "fd_results.json")) else []
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.2))
    ax = axs[0]
    labels, xs = [], []
    for i, a in enumerate(["Cu", "CuCrZr", "CuNi90", "CuNi70", "NAB", "AlSi10Mg"]):
        for g, geo in enumerate(("thick", "wall")):
            r = df[(df.alloy == a) & (df.source == "IR1070") & (df.T0_C == 25) & (df.v_mm_s == 10)].iloc[0]
            x = i * 2.6 + g * 1.1
            ax.vlines(x, r[f"P_start_{geo}_oxidized"], r[f"P_start_{geo}_polished"], color="#ec4647", lw=6, alpha=0.5)
            ax.plot(x, r[f"P_fusion_{geo}"], "o", color=TEXT, ms=7)
            labels.append(f"{SHORT[a]} {'plate' if geo == 'thick' else 'wall'}")
            xs.append(x)
    ax.set_xticks(xs, labels, fontsize=7, rotation=45, ha="right")
    ax.set_yscale("log")
    ax.set_ylabel("Delivered IR power (W)")
    ax.set_title("IR 1070 nm, 10 mm/s: start a pool (bar: solid absorptance\nhigh to low) vs keep a fused bead (dot: pool absorptance)",
                 fontsize=9, color=TEXT)
    ax = axs[1]
    cols = ["#257de0", "#f47230", "#00b894"]
    for r, c in zip([r for r in fd if r["label"].startswith("Cu wall IR")], cols):
        lab = r["label"].replace("Cu wall IR 2.5 kW, ", "absorptance ").replace("->", " to ")
        ax.plot(np.array(r["hist_x"]) * 1e3 - 3, np.array(r["hist_depth"]) * 1e3, color=c, label=lab)
    ax.set_xlabel("Distance traveled (mm)")
    ax.set_ylabel("Pool depth below the wall top (mm)")
    ax.set_title("Transient model: 2.5 kW IR on a 1 mm Cu wall (12 mm tall, base held at 25 C), 10 mm/s",
                 fontsize=9, color=TEXT)
    ax.legend(fontsize=8)
    save(fig, "ir_startup_absorptance.png")


def fig_pool_curves():
    curves = np.load(os.path.join(OUT, "curves.npy"), allow_pickle=True).item()
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.2))
    for a in ORDER:
        P, dth, wth, dw = curves[(a, "laser", 25, 10)]
        c = ALLOY_COLOR[a]
        axs[0].plot(P, wth * 1e3, color=c, label=SHORT[a])
        axs[1].plot(P, dth * 1e3, color=c, label=SHORT[a])
        axs[2].plot(P, dw * 1e3, color=c, label=SHORT[a])
    for ax, t in zip(axs, ("Pool width, thick plate", "Pool depth, thick plate", "Pool depth below wall top, 1 mm wall")):
        ax.set_xscale("log")
        ax.set_xlim(20, 20000)
        ax.set_ylim(0, 3)
        ax.set_xlabel("Net absorbed power (W)")
        ax.set_title(t, color=TEXT)
    axs[0].set_ylabel("mm")
    axs[0].axhline(1.0, color="#8c8c8c", lw=0.8)
    axs[1].axhline(0.25, color="#8c8c8c", lw=0.8)
    axs[2].axhline(0.25, color="#8c8c8c", lw=0.8)
    axs[0].legend(fontsize=8)
    fig.suptitle("Eagar-Tsai (plate) and 2D Gaussian (wall) conduction models, 1 mm laser spot, 10 mm/s, 25 C; gray = criteria",
                 color=TEXT)
    save(fig, "pool_vs_absorbed_power.png")
    # width vs speed at fixed absorbed power
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.0))
    for a in ORDER:
        vs, ws, ds = [], [], []
        for v in (2, 3, 5, 7.5, 10, 15, 20, 30):
            P, dth, wth, dw = curves[(a, "laser", 25, v)]
            vs.append(v)
            ws.append(np.interp(np.log(500), np.log(P), wth) * 1e3)
            ds.append(np.interp(np.log(500), np.log(P), dw) * 1e3)
        axs[0].plot(vs, ws, color=ALLOY_COLOR[a], marker="o", ms=4, label=SHORT[a])
        axs[1].plot(vs, ds, color=ALLOY_COLOR[a], marker="o", ms=4, label=SHORT[a])
    axs[0].set_title("Pool width, thick plate, 500 W absorbed", color=TEXT)
    axs[1].set_title("Pool depth, 1 mm thin wall, 500 W absorbed", color=TEXT)
    for ax in axs:
        ax.set_xlabel("Travel speed (mm/s)")
        ax.set_ylabel("mm")
    axs[0].legend(fontsize=8)
    save(fig, "pool_vs_speed.png")
    # delivered power: thick plate width for each laser wavelength
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.0), sharey=True)
    for ax, s in zip(axs, ("IR1070", "G515", "B450")):
        for a in ORDER:
            P, dth, wth, dw = curves[(a, "laser", 25, 10)]
            A = ALLOYS[a].A[s][1][1]
            ax.plot(P / A, wth * 1e3, color=ALLOY_COLOR[a], label=SHORT[a])
        ax.set_xscale("log")
        ax.set_xlim(50, 20000)
        ax.set_ylim(0, 3)
        ax.axhline(1.0, color="#8c8c8c", lw=0.8)
        ax.set_xlabel("Delivered power (W)")
        ax.set_title(f"{SRC_LABEL[s]} (base absorptance)", color=TEXT)
    axs[0].set_ylabel("Pool width, thick plate (mm)")
    axs[0].legend(fontsize=8)
    fig.suptitle("Pool width vs delivered laser power, 10 mm/s, 25 C (powder sink not subtracted)", color=TEXT)
    save(fig, "pool_vs_delivered_power.png")


def fig_fd():
    path = os.path.join(OUT, "fd_results.json")
    if not os.path.exists(path):
        return
    fd = [r for r in json.load(open(path)) if r["A_s"] == r["A_l"] and "et_depth" in r and r["A_s"] == 1.0]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
    seen = set()
    for r in fd:
        c = ALLOY_COLOR[r["alloy"]]
        lab = SHORT[r["alloy"]] if r["alloy"] not in seen else None
        seen.add(r["alloy"])
        mk = "o" if r["mode"] == "thick" else "^"
        axs[0].plot(r["et_depth"] * 1e3, r["fd_depth"] * 1e3, mk, color=c, ms=8, label=lab)
        axs[0].plot(r["ros_depth"] * 1e3, r["fd_depth"] * 1e3, mk, mfc="none", color=c, ms=8)
        if r["mode"] == "thick":
            axs[1].plot(r["et_width"] * 1e3, r["fd_width"] * 1e3, mk, color=c, ms=8)
            axs[1].plot(r["ros_width"] * 1e3, r["fd_width"] * 1e3, mk, mfc="none", color=c, ms=8)
    for ax, t in zip(axs, ("pool depth (mm)", "pool width, thick plate (mm)")):
        lim = 1.05 * max(ax.get_xlim()[1], ax.get_ylim()[1])
        ax.plot([0, lim], [0, lim], color="#8c8c8c", lw=0.8)
        ax.set_xlim(0, lim)
        ax.set_ylim(0, lim)
        ax.set_xlabel(f"Analytic {t}")
        ax.set_ylabel(f"Transient FV model {t}")
    axs[0].legend(fontsize=8, loc="upper left")
    fig.suptitle("Transient FV model (k(T), latent heat) vs averaged-property analytic models\n"
                 "filled = Eagar-Tsai or 2D Gaussian wall, open = Rosenthal; circle = plate, triangle = 1 mm wall",
                 color=TEXT, fontsize=10)
    save(fig, "fd_vs_analytic.png")


if __name__ == "__main__":
    df = load()
    fig_windows(df)
    fig_summary(df)
    fig_preheat(df)
    fig_pool_curves()
    fig_startup(df)
    fig_fd()
