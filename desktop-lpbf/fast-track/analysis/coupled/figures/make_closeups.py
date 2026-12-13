"""Close-ups of the key results, each labeled SIMULATED with the tool and its settings on the figure.

    python make_closeups.py plate [precice_case_dir]   # the bed's temperature: top and a section (3D CalculiX bed)
    python make_closeups.py window [bound|design]      # window and slide: temperature and max principal stress (CAX8)
    python make_closeups.py gas <case_dir>              # streamlines over the bed in the symmetry plane (heated CFD)
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
CPL = HERE.parent
for sub in ("", "q1_bed", "q2_window", "cht", "common"):
    sys.path.insert(0, str(CPL / sub))

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUES = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
ORANGES = ["#fde3d3", "#f9c2a1", "#f6a06f", "#f47230", "#d95f22", "#b04b17", "#7f340f"]
CM_T = LinearSegmentedColormap.from_list("t", ORANGES)      # temperature: one warm hue, light to dark
CM_V = LinearSegmentedColormap.from_list("v", BLUES)        # speed, stress: one cool hue


def tag(fig, title, settings):
    try:
        fig.get_layout_engine().set(rect=(0, 0.06, 1, 0.93))
    except Exception:  # noqa: BLE001
        pass
    fig.suptitle("SIMULATED: " + title, fontsize=10, color=INK)
    fig.text(0.01, 0.008, settings, fontsize=6.5, color=INK2, ha="left", va="bottom", wrap=True)


def style(ax):
    ax.tick_params(colors=INK2, labelsize=7)
    for s in ax.spines.values():
        s.set_color(AXIS)


def plate(pc_dir=None):
    import bed_ccx as B
    lw = 0.6 * 8329 / (4.03 * 3600 / 367)
    r, top, (bed, T) = B.solve_state(5.5, lw)
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2), constrained_layout=True, gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axs[0]
    sc = ax.tricontourf(top[:, 0], top[:, 1], top[:, 2], levels=16, cmap=CM_T)
    for x0, x1, y0, y1 in B.BARS:
        ax.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color=INK, lw=0.6)
    ax.plot([-56, 56, 56, -56, -56], [-25.5, -25.5, 25.5, 25.5, -25.5], color=INK2, lw=0.6, ls="--")
    ax.set_aspect("equal"); style(ax)
    ax.set_xlabel("x (mm)", fontsize=8, color=INK2); ax.set_ylabel("y (mm), the gas flows +y", fontsize=8, color=INK2)
    ax.set_title(f"top at the powder plane: bars {r['T_bar_top_mean_C']:.0f} °C mean, block top ~{r['T_block_mean_C']:.0f} °C",
                 fontsize=8.5, color=INK)
    cb = fig.colorbar(sc, ax=ax, shrink=0.85); cb.set_label("°C", fontsize=8, color=INK2); cb.ax.tick_params(labelsize=7)
    # section y = 0 (nodes nearest)
    ax = axs[1]
    yy = bed.Y[np.argmin(np.abs(bed.Y - 0.0))]
    pts = [(x * 1e3, z * 1e3, T[n] - 273.15) for n, (x, y, z) in bed.nodes.items() if abs(y * 1e3 - yy) < 1e-6]
    pts = np.array(pts)
    tc = ax.tricontourf(pts[:, 0], pts[:, 1], pts[:, 2], levels=14, cmap=CM_T)
    ax.set_aspect("equal"); style(ax)
    ax.set_xlabel("x (mm)", fontsize=8, color=INK2); ax.set_ylabel("z (mm)", fontsize=8, color=INK2)
    ax.set_title(f"section y = 0: substrate {r['T_sub_C']:.0f} °C, block TC {r['T_blockTC_C']:.0f} °C (heaters off)",
                 fontsize=8.5, color=INK)
    cb = fig.colorbar(tc, ax=ax, shrink=0.85); cb.set_label("°C", fontsize=8, color=INK2); cb.ax.tick_params(labelsize=7)
    tag(fig, "FT-1T3 bed at absorptivity 0.6, 5.5 mm built (layer-mean laser 126 W on the bars)",
        f"CalculiX 2.21 C3D8, {r['n_elems']:,} elements, steady; one-way top film 17.9 W/m²K to 45.1 °C; sides 2.6, plate underside "
        f"12.9 W/m²K to 35 °C (calibrated to the thermal FE's 31.3 / 77.2 W); gap 0.1 mm; heaters clamped 0-200 W (both off here). q1_bed/bed_ccx.py")
    fig.savefig(HERE / "closeup_plate_temperature.png", dpi=150)
    plt.close(fig)
    return "closeup_plate_temperature.png"


DESIGN = "two-way, as designed: box fan, ftctl's 5 K dwell, A 0.45, bare lid"


def window(which="bound"):
    """which: "bound" (no box fan, planned duty: the worst case) or "design" (box fan, ftctl's dwell, A 0.45)."""
    from dataclasses import replace
    import window as W
    from ccx_axi import read_frd
    wd = pathlib.Path(f"/tmp/cpl/closeup_window_{which}")
    lw, ls = W.Load("window"), W.Load("slide sooted 2 %", face_low=0.02)
    if which == "design":
        v = json.loads((HERE.parent / "out/q2/coupled_states.json").read_text())[DESIGN]
        gs = W.GasSide("two-way, as designed", T_gas_C=v["T_gas_C"], h_low=v["h_low"], T_lid_C=v["T_lid_C"],
                       T_walls_C=v["T_walls_C"], T_bed_C=v["T_bed_C"])
        lw, ls = replace(lw, duty=lw.duty * v["duty_scale"]), replace(ls, duty=ls.duty * v["duty_scale"])
        what = (f"as designed (box fan, ftctl's dwell, A 0.45): lid {v['T_lid_C']:.0f} °C, gas under the slide "
                f"{v['T_gas_C']:.1f} °C")
        out = "closeup_window_T_stress_design.png"
    else:
        gs = W.GasSide("two-way, bare lid", T_gas_C=43.5, h_low=4.0, T_lid_C=61.0, T_walls_C=50.0, T_bed_C=229.2)
        what = "the two-way bound (no box fan, planned duty): lid 61 °C, gas under the slide 43.5 °C"
        out = "closeup_window_T_stress.png"
    Tw_low = None
    for _ in range(3):
        rs_, Tsl_low, Tsl_up, _ = W.solve_glass(W.SLIDE, ls, gs, other_face_T=Tw_low, workdir=wd / "slide")
        rw_, Tw_low, Tw_up, _ = W.solve_glass(W.WINDOW, lw, gs, other_face_T=Tsl_up, workdir=wd / "window")
    fig, axs = plt.subplots(2, 1, figsize=(11, 5.6), constrained_layout=True)
    for g, sub, res in ((W.SLIDE, "slide", rs_), (W.WINDOW, "window", rw_)):
        frd = sorted((wd / sub).glob("*.frd"))[-1]
        m = W.mesh_glass(g)
        d = read_frd(frd, ("NDTEMP", "STRESS"))
        Tn = d["NDTEMP"][-1][1]; Sn = d["STRESS"][-1][1]
        nodes = list(m.nodes.keys())
        rz = np.array([m.nodes[n] for n in nodes]) * 1e3
        T = np.array([Tn[n][0] for n in nodes]) - 273.15
        S = np.array([Sn[n][:4] for n in nodes])
        a, b, c = S[:, 0], S[:, 1], S[:, 3]
        smax = np.maximum(0.5 * (a + b) + np.sqrt((0.5 * (a - b)) ** 2 + c ** 2), S[:, 2]) / 1e6
        z0 = g.z_low * 1e3
        for ax, val, cm, lab in ((axs[0], T, CM_T, "°C"), (axs[1], smax, CM_V, "MPa")):
            R = np.r_[rz[:, 0], -rz[:, 0]]; Z = np.r_[rz[:, 1], rz[:, 1]] + z0; V = np.r_[val, val]
            tc = ax.tricontourf(R, Z, V, levels=14, cmap=cm)
            cb = fig.colorbar(tc, ax=ax, shrink=0.8, pad=0.01)
            cb.set_label(f"{sub} ({lab})", fontsize=7, color=INK2); cb.ax.tick_params(labelsize=6)
    for ax, t in zip(axs, (f"temperature: slide max {rs_['T_max_C']:.0f} °C, window max {rw_['T_max_C']:.0f} °C (seat {rw_['T_seat_C']:.0f} °C)",
                           f"max principal stress: slide {rs_['sigma_max_MPa']:.2f} MPa, window {rw_['sigma_max_MPa']:.2f} MPa "
                           f"(limit 6.9 MPa); focus shift {rs_['focus_shift_mm'] + rw_['focus_shift_mm']:.3f} mm")):
        ax.set_title(t, fontsize=8.5, color=INK); style(ax)
        ax.set_ylabel("height over the bed (mm)", fontsize=8, color=INK2)
        ax.set_ylim(128, 154)
    axs[1].set_xlabel("radius (mm)", fontsize=8, color=INK2)
    tag(fig, f"the slide (sooted 2 %) and the window at 300 W, {what}",
        "CalculiX 2.21 CAX8 axisymmetric, steady; fused silica (k 1.38, E 72.7 GPa, α 0.52e-6, dn/dT 9e-6); layer-mean scan over a 24 mm disk, "
        f"duty {ls.duty:.2f}; pocket conduction + radiation; seats 250-300 W/m²K to the lid. q2_window/window.py. Vertical scale stretched.")
    fig.savefig(HERE / out, dpi=150)
    plt.close(fig)
    return out


def _vec(path, n):
    txt = pathlib.Path(path).read_text()
    m = re.search(r"internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\(", txt)
    body = txt[m.end():]
    arr = np.array(re.findall(r"[-+0-9.eE]+", body[: body.find(")\n;")]), dtype=float)
    return arr[: 3 * n].reshape(-1, 3)


def gas(case):
    import foam_io as fio
    import post_heat as PH
    from scipy.interpolate import griddata
    o = pathlib.Path(case)
    tl = fio.latest_time(o)
    C = PH.read_cells(o, tl) * 1e3
    n = len(C)
    U = _vec(tl / ("UMean" if (tl / "UMean").exists() else "U"), n)
    T = PH.read_internal_scalar(tl / ("TMean" if (tl / "TMean").exists() else "T")) - 273.15
    info = json.loads((o / "heat.json").read_text())
    dx = np.sort(np.unique(np.round(C[:, 0], 3)))[0]
    sl = C[:, 0] <= dx + 1e-6
    fig, axs = plt.subplots(2, 1, figsize=(10.5, 7.2), constrained_layout=True, gridspec_kw=dict(height_ratios=[1.35, 1]))
    for ax, (y0, y1, z1, dens) in zip(axs, ((-150, 150, 148, 1.6), (-45, 45, 22, 2.2))):
        yi, zi = np.linspace(y0, y1, 360), np.linspace(0.2, z1, 200)
        Y, Z = np.meshgrid(yi, zi)
        pts = C[sl][:, 1:3]
        Uy = griddata(pts, U[sl, 1], (Y, Z), method="linear")
        Uz = griddata(pts, U[sl, 2], (Y, Z), method="linear")
        Ti = griddata(pts, T[sl], (Y, Z), method="linear")
        lay = json.loads((o / "gcfd.json").read_text())["layout"]     # the nozzle and collector bodies (solid, unmeshed)
        solid = (((Y >= lay["yn_back"]) & (Y <= lay["yn"]) & (Z <= lay["noz_bh"]))
                 | ((Y >= lay["yc"]) & (Y <= lay["yc_back"]) & (Z <= lay["col_bh"])))
        Uy[solid] = np.nan; Uz[solid] = np.nan; Ti[solid] = np.nan
        ax.set_facecolor("#c2c2c2")
        pc = ax.pcolormesh(Y, Z, Ti, cmap=CM_T, shading="auto")
        sp = np.hypot(Uy, Uz)
        ax.streamplot(yi, zi, np.ma.masked_invalid(Uy), np.ma.masked_invalid(Uz), color=INK, density=dens, linewidth=0.5 + 1.2 * np.nan_to_num(sp) / 3.0,
                      arrowsize=0.6)
        ax.axhline(0.2, color=INK2, lw=0.4)
        for yb0, yb1 in ((-22.5, -9.5), (-6.5, 6.5), (9.5, 22.5)):
            ax.plot([yb0, yb1], [0.25, 0.25], color="#7f340f", lw=3, solid_capstyle="butt")
        ax.set_xlim(y0, y1); ax.set_ylim(0, z1)
        ax.set_aspect("equal" if z1 > 100 else "auto"); style(ax)
        ax.set_ylabel("z (mm)", fontsize=8, color=INK2)
        cb = fig.colorbar(pc, ax=ax, shrink=0.85, pad=0.01); cb.set_label("gas °C", fontsize=7, color=INK2); cb.ax.tick_params(labelsize=6)
    axs[0].set_title("symmetry plane x = 0: the jet from the nozzle (left) runs over the bed to the collector (right)", fontsize=8.5, color=INK)
    axs[1].set_title("close-up over the plate: the three bars (dark) under the wall jet; line width ∝ speed; gray = nozzle and collector bodies", fontsize=8.5, color=INK)
    axs[1].set_xlabel("y (mm), flow direction", fontsize=8, color=INK2)
    tag(fig, f"argon over the T3 bed at {info.get('tbed_C', 200):g} °C, {info.get('spec_lpm', 86):g} L/min through the REF slot, gravity on",
        f"OpenFOAM v2406 buoyantSimpleFoam, k-ω SST, argon (Sutherland, Pr 0.667), {info.get('ncells', 0):,} cells ({info.get('res')}), "
        "time-averaged over the last 200 iterations; walls 1.9 mm 304 to a 25 °C room. cht/gas_case.py")
    fig.savefig(HERE / "closeup_gas_streamlines.png", dpi=150)
    plt.close(fig)
    return "closeup_gas_streamlines.png"


if __name__ == "__main__":
    w = sys.argv[1]
    print({"plate": lambda: plate(sys.argv[2] if len(sys.argv) > 2 else None),
           "window": lambda: window(sys.argv[2] if len(sys.argv) > 2 else "bound"),
           "gas": lambda: gas(sys.argv[2])}[w]())
