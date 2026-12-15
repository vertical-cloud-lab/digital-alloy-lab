"""Figures for desktop-lpbf/200w-induction/README.md (issue 450). Reads ../out/, writes ../img/.

Colors: the dataviz skill's reference palette (categorical slots in fixed order; sequential blue ramp for magnitude);
text in the text inks, hairline grids. Run: /tmp/venv/bin/python desktop-lpbf/200w-induction/models/plots.py
"""
from __future__ import annotations

import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out"
IMG = HERE.parent / "img"
IMG.mkdir(exist_ok=True)

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
BLUE_RAMP = ["#ffffff", "#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0",
             "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.8, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False, "legend.labelcolor": INK2, "savefig.dpi": 160,
    "figure.facecolor": "white", "axes.facecolor": "white", "axes.titlecolor": INK, "axes.titlesize": 10,
})


def reach_map():
    d = json.loads((OUT / "reach_map_200w.json").read_text())
    k, A = np.array(d["k"]), np.array(d["A"])
    meta = json.loads((OUT / "meltpool_200w.json").read_text())["alloys"]
    # (key, label, label offset in points); Al-Mg (5083 proxy) has AlSi10Mg's k, so it shares that marker
    marks = [("AlSi10Mg", "AlSi10Mg, Al-Mg", (0, 8)), ("7075", "7075", (2, -13)), ("6061", "6061", (-4, 8)),
             ("Al-Ce (Al-10Ce, estimate)", "Al-Ce*", (6, -13)), ("Al-Fe (Al-2Fe, estimate)", "Al-Fe*", (0, 8)),
             ("1100 (pure Al)", "1100", (2, -13))]
    levels = [0, 1, 25, 50, 75, 100, 125, 150, 175, 200]
    cmap = LinearSegmentedColormap.from_list("blue", BLUE_RAMP[:1] + BLUE_RAMP[2::1], N=256)
    colors = [cmap(x) for x in np.linspace(0, 1, len(levels) - 1)]
    from matplotlib.colors import ListedColormap
    lc = ListedColormap(colors)
    norm = BoundaryNorm(levels, lc.N)
    fig, axs = plt.subplots(1, 3, figsize=(11.2, 3.9), sharey=True, constrained_layout=True)
    for ax, T0 in zip(axs, (25, 200, 400)):
        Z = np.array(d["cases"][f"T0={T0}C, layer=30um"])
        m = ax.pcolormesh(k, A, Z, cmap=lc, norm=norm, shading="nearest")
        ax.contour(k, A, Z, levels=[0.5], colors=[INK], linewidths=1.0)
        ax.set_title(f"plate at {T0} °C", loc="left")
        ax.set_xlabel("conductivity k, W/m·K")
        ax.grid(False)
        for key, lab, off in marks:
            kk = meta[key]["k"]
            ax.plot(kk, 0.20, "o", ms=6.5, mfc="white", mec=INK, mew=1.2, zorder=5)
            ax.annotate(lab, (kk, 0.20), xytext=off, textcoords="offset points", ha="center", fontsize=7.6,
                        color=INK, zorder=6, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
        ax.axhline(0.15, color=INK2, lw=0.8, ls=(0, (3, 3)))
        ax.text(238, 0.152, "A = 0.15", ha="right", va="bottom", fontsize=7.5, color=INK2)
    axs[0].set_ylabel("effective absorptivity A (powder layer)")
    cb = fig.colorbar(m, ax=axs, shrink=0.92, pad=0.01, ticks=levels)
    cb.set_label("best area rate, mm²/s", color=INK2)
    cb.outline.set_edgecolor(AXIS)
    fig.suptitle("Best LPBF area rate at 200 W (76 µm spot, 30 µm layers, the repo's margin rule). White = no usable "
                 "window; black line = its edge.\nMarkers: alloys at A = 0.20 and the model's effective k "
                 "(* = estimated k). Dashed: an alloy that absorbs 25 % less than AlSi10Mg's fit.",
                 x=0.01, ha="left", fontsize=9, color=INK)
    fig.savefig(IMG / "reach-map-200w.png")
    plt.close(fig)


def depth_vs_preheat():
    t = pd.read_csv(OUT / "tracks_200w.csv")
    t = t[(t.spot_um.round(0) == 76) & (t.v_m_s == 0.5)]
    alloys = [("AlSi10Mg", "AlSi10Mg"), ("7075", "7075"), ("6061", "6061"), ("Al-Ce (Al-10Ce, estimate)", "Al-Ce (est.)"),
              ("1100 (pure Al)", "1100 pure Al")]
    fig, axs = plt.subplots(1, 3, figsize=(11.2, 3.7), sharey=True, constrained_layout=True)
    panels = (("powder layer (LPBF)", "powder layer, A = 0.20"), ("bare plate, bead-blasted", "bare cast surface, A = 0.10"),
              ("bare plate, ground", "ground bare surface, A = 0.05"))
    for ax, (surf, title) in zip(axs, panels):
        for i, (key, lab) in enumerate(alloys):
            s = t[(t.alloy == key) & (t.surface == surf)].sort_values("T0_C")
            ax.plot(s.T0_C, s.D_um, "-o", color=SLOTS[i], lw=1.6, ms=4.5, label=lab)
        ax.axhline(45, color=INK2, lw=0.9, ls=(0, (4, 3)))
        if surf == "bare plate, ground":
            ax.text(15, 48, "45 µm: deep enough for a 30 µm layer (Tang 0.45)", fontsize=7.5, color=INK2, va="bottom")
        ax.set_title(title, loc="left")
        ax.set_xlabel("substrate temperature, °C")
        ax.set_xlim(0, 520)
    axs[0].set_ylabel("melt-pool depth below the surface, µm")
    axs[0].set_ylim(0, 300)
    axs[2].legend(loc="upper left", fontsize=8)
    fig.suptitle("Melt-pool depth at 200 W, 0.5 m/s, 76 µm spot (Eagar–Tsai, models/meltpool_200w.py). "
                 "7075 stops at 400 °C, 30 °C under its solidus margin", x=0.01, ha="left", fontsize=9.5)
    fig.savefig(IMG / "pool-depth-vs-preheat.png")
    plt.close(fig)


def plate_hold():
    tr = np.load(OUT / "plate_thermal_traces.npz")
    t = tr["A_t"]
    fig, axs = plt.subplots(2, 1, figsize=(8.6, 5.0), sharex=True, constrained_layout=True,
                            gridspec_kw=dict(height_ratios=[1.3, 1]))
    ax = axs[0]
    ax.plot(t, tr["A_T_top_max"], color=SLOTS[1], lw=1.2, label="hottest top cell (under the laser)")
    ax.plot(t, tr["A_T_tc"], color=SLOTS[0], lw=1.6, label="control thermocouple")
    ax.plot(t, tr["A_T_top_min"], color=SLOTS[2], lw=1.2, label="coolest top cell")
    ax.set_ylabel("temperature, °C")
    ax.set_ylim(350, 500)
    ax.legend(loc="upper right", fontsize=8, ncol=1)
    ax.set_title("50 mm × 6 mm 6061 plate on a flat coil, PI control at 400 °C, laser test plan from 120 s",
                 loc="left")
    ax = axs[1]
    ax.plot(t, tr["A_P_ind"], color=SLOTS[0], lw=1.4, label="induction power into the plate")
    ax.plot(t, tr["A_P_laser"], color=SLOTS[1], lw=1.0, label="absorbed laser power (A = 0.4)")
    ax.set_ylabel("power, W")
    ax.set_xlabel("time, s")
    ax.set_ylim(0, 130)
    ax.legend(loc="upper right", fontsize=8)
    ax.text(2, 118, "heat-up capped at 600 W (off scale)", fontsize=7.5, color=INK2)
    fig.savefig(IMG / "induction-plate-hold.png")
    plt.close(fig)


def radial_profile():
    p = np.load(OUT / "induction_em_profiles.npz")
    fig, ax = plt.subplots(figsize=(6.4, 3.4), constrained_layout=True)
    cases = (("pancake 6061 at 25 C 45kHz", "50 mm plate, 25 °C", 25e-3), ("pancake 6061 at 400 C 45kHz",
             "50 mm plate, 400 °C", 25e-3), ("pancake button", "25 mm button, 400 °C", 12.5e-3))
    for i, (key, lab, R) in enumerate(cases):
        r, q = p[f"{key} r"], p[f"{key} q"]
        sel = r <= R
        area_mean = np.trapezoid(q[sel] * 2 * np.pi * r[sel], r[sel]) / (np.pi * R ** 2)
        ax.plot(r[sel] * 1e3, q[sel] / area_mean, color=SLOTS[i], lw=1.6, label=lab)
    ax.set_xlabel("radius, mm")
    ax.set_ylabel("induced power per area ÷ plate mean")
    ax.set_title("Where a 4-turn flat coil (turns at r = 9–30 mm) puts its heat (45 kHz)", loc="left")
    ax.legend(loc="upper left", fontsize=8)
    fig.savefig(IMG / "induction-radial-profile.png")
    plt.close(fig)


def fd_sections():
    d = np.load(OUT / "fd_sections.npz")
    meta = json.loads(str(d["meta_json"]))
    yc, zc, xc = d["yc_um"], d["zc_um"], d["xc_um"]
    Tl = float(d["T_liq_C"])
    short = {"ref": "LPBF reference", "bare200": "bare, 200 °C", "tstar": "bare, T0*"}
    fig, axs = plt.subplots(1, 2, figsize=(11.2, 4.5), constrained_layout=True,
                            gridspec_kw=dict(width_ratios=[1, 1.2]))
    ax = axs[0]
    yfull = np.concatenate([-yc[::-1], yc])
    handles = []
    # direct labels: inside the outline for the two shallower pools, under it for the deepest
    place = {"ref": 5.0, "bare200": -9.0, "tstar": -9.0}  # µm below (+) or above (-) the pool bottom
    for i, m in enumerate(meta):
        T = d[f"{m['key']}_T_yz"]
        Tfull = np.concatenate([T[::-1, :], T], axis=0)
        ax.contour(yfull, zc, Tfull.T, levels=[Tl], colors=[SLOTS[i]], linewidths=1.8)
        handles.append(plt.Line2D([], [], color=SLOTS[i], lw=1.8,
                                  label=f"{m['label']}: {m['W_um']:.0f} µm wide, {m['D_um']:.0f} µm deep"))
        ax.text(0, m["D_um"] + place[m["key"]], short[m["key"]], ha="center", va="center", fontsize=7.8,
                color=INK)
    ax.set_xlim(-95, 95)
    ax.set_ylim(72, 0)
    ax.set_aspect("equal")
    ax.set_xlabel("distance across the track, µm")
    ax.set_ylabel("depth below the surface, µm")
    ax.set_title("Cross-sections: liquidus outline at the deepest point", loc="left")
    ax.legend(handles=handles, loc="upper center", fontsize=7.6, bbox_to_anchor=(0.5, -0.2))
    ax = axs[1]
    sel = (xc > -260) & (xc < 40)
    for i, m in enumerate(meta):
        Ts = d[f"{m['key']}_Ts_xy"][:, 0]
        ax.plot(xc[sel], Ts[sel], color=SLOTS[i], lw=1.8,
                label=f"{short[m['key']]}: cools at {m['Tdot_K_s'] / 1e6:.1f} × 10⁶ K/s")
        # the trailing liquidus crossing, where the cooling rate is taken
        above = np.nonzero(Ts >= Tl)[0]
        k = above[0]
        xt = xc[k - 1] + (Tl - Ts[k - 1]) / (Ts[k] - Ts[k - 1]) * (xc[k] - xc[k - 1])
        ax.plot(xt, Tl, "o", ms=6.5, mfc=SLOTS[i], mec="white", mew=1.6, zorder=5)
        j = int(np.argmin(np.abs(xc - (-245))))
        ax.annotate(short[m["key"]], (xc[j], Ts[j]), xytext=(0, 4), textcoords="offset points", ha="left",
                    va="bottom", fontsize=7.8, color=INK)
    ax.axhline(Tl, color=INK2, lw=0.9, ls=(0, (4, 3)))
    ax.text(-255, Tl + 10, f"liquidus {Tl:.0f} °C; dots mark the trailing edge", ha="left", va="bottom",
            fontsize=7.6, color=INK2)
    ax.text(-255, 860, "Peaks are off scale: the model has no evaporation, so they run hot.", ha="left",
            va="top", fontsize=7.4, color=INK2)
    ax.set_xlim(-260, 40)
    ax.set_ylim(0, 1100)
    ax.set_xlabel("distance from the beam center along the track, µm (the beam moves right)")
    ax.set_ylabel("surface temperature on the centerline, °C")
    ax.set_title("Behind the beam: a gentler slope at T0* means slower cooling", loc="left")
    ax.legend(loc="upper left", fontsize=7.8)
    fig.suptitle("6061 at 200 W, 0.5 m/s and a 76 µm spot, with temperature-dependent properties and latent heat "
                 "(models/fd_check.py).\nA bead-blasted surface at T0* = 426 °C makes the LPBF reference's pool, "
                 "but cools 3.4× slower", x=0.01, ha="left", fontsize=9.5)
    fig.savefig(IMG / "fd-pool-sections.png")
    plt.close(fig)


if __name__ == "__main__":
    fd_sections()
    reach_map()
    depth_vs_preheat()
    plate_hold()
    radial_profile()
    print("figures written to", IMG)
