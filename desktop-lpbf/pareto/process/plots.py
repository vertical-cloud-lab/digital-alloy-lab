"""Plots for the laser, optics and process Pareto (issue 390). The repo's 1920 x 1080 style (analysis/configurations/
cfgstyle.py, Okabe-Ito, checked with the dataviz validator: blue/orange/green pass, orange needs labels, which every
line has). Writes desktop-lpbf/pareto/process/plots/*.png from out/process_results.json, out/thermal_300w.json and
out/telecentricity.json.

    python3 desktop-lpbf/pareto/process/plots.py
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
CFG = HERE.parents[1] / "fast-track" / "analysis" / "configurations"
sys.path.insert(0, str(CFG))
import cfgstyle as st  # noqa: E402
import process_model as M  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

OUT = HERE / "out"
PLOTS = HERE / "plots"
LASER_C = {"YLR-300-AC": st.C["blue"], "YLM-400-AC": st.C["orange"], "YLR-200-AC": st.C["green"]}
LASER_L = {"YLR-300-AC": "300 W (YLR-300-AC)", "YLM-400-AC": "400 W (YLM-400-AC)", "YLR-200-AC": "200 W (YLR-200-AC)"}


def save(f, name, sub="", rect=(0.0, 0.035, 1.0, 1.0)):
    PLOTS.mkdir(parents=True, exist_ok=True)
    if sub:
        f.text(0.012, 0.012, sub, fontsize=st.NOTE - 4, color=st.C["gray"], ha="left", va="bottom")
    f.tight_layout(rect=rect)
    f.savefig(PLOTS / name, dpi=100)
    plt.close(f)
    print("wrote", PLOTS / name)


def rate_vs_spot(res):
    f, axs = st.fig(1, 2, sharey=True)
    for ax, alloy in zip(axs, ("AlSi10Mg", "316L")):
        ax.axvspan(100, 120, color=st.C["gray"], alpha=0.12, lw=0)
        ax.text(110, 0.6, "Edison's\n100-120 µm", ha="center", va="bottom", fontsize=st.NOTE - 2, color="#444444")
        ax.axvline(76.2, color=st.C["gray"], lw=1.5, ls="--")
        ax.text(78, 23.2, "design spot\n76 µm", fontsize=st.NOTE - 2, color="#444444", va="top")
        for lz in ("YLM-400-AC", "YLR-300-AC", "YLR-200-AC"):
            rr = [r for r in res["spot_sweep"] if r["alloy"] == alloy and r["laser"] == lz and r["layer_um"] == 30.0]
            x = [r["spot_um"] for r in rr]
            y = [r["rate_cm3_h"] if r["window_open"] else np.nan for r in rr]
            ax.plot(x, y, color=LASER_C[lz], lw=st.LW, marker="o", ms=8)
            xe, ye = x[-1], y[-1]
            ax.annotate(LASER_L[lz].split(" (")[0], (xe, ye), xytext=(8, 0), textcoords="offset points",
                        fontsize=st.NOTE, va="center", color="#222222")
        ax.set_title(f"{alloy}{' (estimate)' if alloy == '316L' else ''}", fontsize=st.LABEL)
        ax.set_xlabel("Spot at the plate, 1/e² diameter (µm)")
        ax.set_xlim(60, 425)
        ax.set_ylim(0, 24)
    axs[0].set_ylabel("Build rate (cm³/h), 30 µm layers")
    h = [plt.Line2D([], [], color=LASER_C[k], lw=st.LW, marker="o", ms=8, label=LASER_L[k]) for k in LASER_C]
    axs[1].legend(handles=h, loc="upper right")
    f.suptitle("At 300 W a larger spot buys little: head speed or laser power caps it", fontsize=st.TITLE - 4,
               fontweight="bold")
    save(f, "rate-vs-spot-300w.png",
         "process_pareto.py: defocused f = 254.4 beam; optics as drawn (0.87); the hurrySCAN 25 caps speed at 1.25 m/s\n"
         "Eagar-Tsai, King <= 22.5 / 30, Tang <= 0.45 / 0.75, hatch >= 50 µm, plate 200 °C", rect=(0.0, 0.06, 1.0, 1.0))


def window_map(res):
    f, axs = st.fig(1, 2, sharey=True)
    for ax, alloy in zip(axs, ("AlSi10Mg", "316L")):
        c = next(c for c in res["cases"] if c["alloy"] == alloy and c["laser"] == "YLR-300-AC" and c["optic"] == "f254"
                 and c["layer_um"] == 30.0 and abs(c["optics_T"] - 0.869674) < 1e-4)
        mat, A, w0 = M.MATS[alloy], c["absorptivity"], c["spot_um"] * 1e-6 / 2
        kmax, tmax = res["meta"]["rules"][alloy]
        v = np.round(np.arange(0.30, 1.651, 0.05), 3)
        P_lo = np.array([M.p_lof(mat, w0, float(x), A, M.T_PLATE, 30.0, 50.0, tmax) for x in v])
        P_km = np.array([M.p_at_king(mat, float(x), A, w0, kmax) for x in v])
        P_k30 = np.array([M.p_at_king(mat, float(x), A, w0, 30.0) for x in v])
        P_lofset = np.array([M.p_lof(mat, w0, float(x), A, M.T_PLATE, 30.0, c["best"]["hatch_um"], 1.0) for x in v])
        cap = c["P_cap_W"]
        hi = np.minimum(P_km, cap)
        ok = (v <= 1.25 + 1e-9) & (hi > P_lo)
        ax.fill_between(v, P_lo, hi, where=ok, color=st.C["green"], alpha=0.18, lw=0)
        ax.plot(v, P_k30, color=st.C["red"], lw=st.LW)
        ax.plot(v, P_km, color=st.C["red"], lw=2.5, ls="--")
        ax.plot(v, P_lofset, color=st.C["blue"], lw=st.LW)
        ax.plot(v, P_lo, color=st.C["blue"], lw=2.5, ls="--")
        for Pc, lab in ((300.0, "300 W, no optics loss"), (cap, f"{cap:.0f} W at the powder, as drawn")):
            ax.axhline(Pc, color="#222222", lw=2, ls=":" if Pc == 300.0 else "-")
            ax.text(0.31, Pc + 3, lab, fontsize=st.NOTE - 3, color="#222222", va="bottom")
        ax.axvline(1.25, color=st.C["gray"], lw=2, ls="-.")
        ax.text(1.27, 30, "head limit\n1.25 m/s\nat f = 254.4", fontsize=st.NOTE - 3, color="#444444", va="bottom")
        b = c["best"]
        ax.plot([b["v_m_s"]], [b["P_W"]], "o", ms=16, color="#222222", mec="white", mew=2)
        ax.annotate(f"set {b['P_W']:.0f} W, {b['v_m_s']} m/s,\n{b['hatch_um']:.0f} µm hatch",
                    (b["v_m_s"], b["P_W"]), xytext=(-250, -150), textcoords="offset points", fontsize=st.NOTE - 2,
                    arrowprops=dict(arrowstyle="-", color="#444444", lw=1.5))
        # direct labels on the bound lines
        i = int(np.argmin(abs(v - (1.0 if alloy == "AlSi10Mg" else 1.45))))
        ax.text(v[i], P_k30[i] + 8, "keyhole, King 30", color="#222222", fontsize=st.NOTE - 3,
                ha="right", va="bottom")
        j = 4
        ax.text(v[j], P_lofset[j] - 6, f"lack of fusion at {b['hatch_um']:.0f} µm hatch (Tang 1)",
                color="#222222", fontsize=st.NOTE - 3, va="top")
        ax.set_title(f"{alloy}{' (estimate)' if alloy == '316L' else ''}: 76 µm spot, 30 µm layers",
                     fontsize=st.LABEL)
        ax.set_xlabel("Scan speed (m/s)")
        ax.set_xlim(0.28, 1.66)
        ax.set_ylim(0, 360)
    axs[0].set_ylabel("Power at the powder (W)")
    h = [plt.Line2D([], [], color=st.C["red"], lw=st.LW, label="keyhole (King 30)"),
         plt.Line2D([], [], color=st.C["red"], lw=2.5, ls="--", label="keyhole margin (King 22.5 Al / 30 steel)"),
         plt.Line2D([], [], color=st.C["blue"], lw=st.LW, label="lack of fusion at the set's hatch"),
         plt.Line2D([], [], color=st.C["blue"], lw=2.5, ls="--", label="lowest power for a 50 µm hatch (margin)"),
         plt.Rectangle((0, 0), 1, 1, color=st.C["green"], alpha=0.25, label="usable window")]
    f.legend(handles=h, loc="lower center", ncol=3, fontsize=st.NOTE - 2, bbox_to_anchor=(0.5, 0.035))
    f.suptitle("Power-speed window of the 300 W laser at the design spot", fontsize=st.TITLE - 4,
               fontweight="bold")
    save(f, "window-300w-76um.png", rect=(0.0, 0.14, 1.0, 1.0), sub="process_pareto.py with process_model.py (configurations run); optics transmission"
                                     " 0.87 as drawn (uncoated cover slide)")


def build_times(th):
    rows = [p for p in th["plates"] if p["alloy"] == "AlSi10Mg"]
    order = ["d25", "d40", "bar1", "bar1n", "t3"]
    lab = {"d25": "Ø25: two 8 mm cubes", "d40": "Ø40: five density cubes", "bar1": "one E8 bar, 112 × 51 plate",
           "bar1n": "one E8 bar, own 112 × 22 plate*", "t3": "three sub-size E8 bars"}
    rows = sorted(rows, key=lambda p: order.index(p["plate"]))
    f, ax = st.fig()
    y = np.arange(len(rows))[::-1]
    shades = ("#9ecae1", "#4292c6", "#08519c")   # one hue, light to dark: no dwell, dwell at 30 %, dwell at 60 %
    names = ("no dwell (plate drifts)", "dwell to hold +10 K, 30 % absorbed", "dwell, 60 % absorbed")
    hgt = 0.26
    for k, (key, col, nm) in enumerate(zip(("nd", "d30", "d60"), shades, names)):
        vals = [p["build_h_no_dwell"] if key == "nd" else p["build_h_dwell_30_60"][0 if key == "d30" else 1]
                for p in rows]
        ax.barh(y + (1 - k) * (hgt + 0.02), vals, height=hgt, color=col, label=nm)
        for yy, vv in zip(y + (1 - k) * (hgt + 0.02), vals):
            ax.text(vv + 0.1, yy, f"{vv:.1f} h", va="center", fontsize=st.NOTE - 2, color="#222222")
    ax.set_yticks(y)
    ax.set_yticklabels([lab[p["plate"]] for p in rows])
    ax.set_xlabel("Build time to the first coupons (h), AlSi10Mg, 300 W set, 30 µm layers")
    ax.set_xlim(0, 13)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper right")
    ax.set_title("The plate's dwell, not the laser, sets the build time")
    save(f, "build-time-by-plate-300w.png", "thermal_300w.py: plate limits from the FE (Ø25 and one bar this run; Ø40 "
                                            "and three bars the configurations run); *the bed run's scaled estimate")


def sci(v):
    """2.4e-08 -> '2.4 × 10⁻⁸'."""
    m, e = f"{v:.1e}".split("e")
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{m} × 10{str(int(e)).translate(sup)}"


def back_reflection(tc):
    """Power returned into the fiber core against the plate point's distance from the lens axis, for the three k
    readings of telecentricity.py, with the 1 µW line and each plate's nearest scanned point."""
    import options_data as D
    pl = tc["plates"]
    cases = [("288 as drawn, edge, galvo 2", st.C["green"], "edge reading, galvo 2"),
             ("288 as drawn, corner, galvo 2", st.C["blue"], "corner reading, galvo 2 (the basis)"),
             ("288 as drawn, corner, galvo 1", st.C["orange"], "corner reading, galvo 1")]
    lo, hi = 1e-12, 3e3
    r = np.linspace(0.0, 20.0, 801)
    f, ax = st.fig()
    ax.set_yscale("log")
    ax.set_xlim(0, 20)
    ax.set_ylim(lo, hi)
    ax.axhline(D.P_CORE_LIMIT, color=st.C["gray"], lw=2.0, ls="--")
    ax.text(0.25, D.P_CORE_LIMIT * 2.0, "1 µW: nothing reaches the core", fontsize=st.NOTE - 2, color="#444444")
    for name, rr, side in (("Ø40", D.NEAREST_MM["d40"], 1), ("T3, bars", D.NEAREST_MM["t3"], -1),
                           ("Ø25", D.NEAREST_MM["d25"], 1)):
        ax.axvline(rr, color=st.C["gray"], lw=1.5, ls=":")
        ax.text(rr + 0.15 * side, 1.5e3, f"{name}\nnearest point\n{rr:g} mm", fontsize=st.NOTE - 4, va="top",
                ha="left" if side > 0 else "right", color="#444444")
    for key, col, lab in cases:
        k = pl[key]["k"]
        p = np.array([D.br_core_w(x, 300.0, 5.0, k) for x in r])
        ax.plot(r, p, color=col, lw=st.LW, label=f"k {k:.2f}: {lab}")
        r1 = pl[key]["r_1uW_mm"]
        ax.plot([r1], [D.P_CORE_LIMIT], "o", color=col, ms=13, mec="white", mew=2.5)
        right = r1 > D.NEAREST_MM["d40"]           # keep the label off the Ø40's line
        ax.annotate(f"{r1:.1f} mm", (r1, D.P_CORE_LIMIT), xytext=(12, 10) if right else (-12, -30),
                    textcoords="offset points", fontsize=st.NOTE - 4, color="#222222", ha="left" if right else "right")
        x_end = (2.5 / (2 * k)) * np.sqrt(np.log(D.R_AL * D.T_ROUND * 300.0 / lo))     # where the line leaves the plot
        ax.annotate(f"k {k:.2f}", (x_end, lo), xytext=(-12, 14), textcoords="offset points", fontsize=st.NOTE,
                    color="#222222", fontweight="bold", ha="right")
        pd40 = D.br_core_w(D.NEAREST_MM["d40"], 300.0, 5.0, k)
        if pd40 > lo:
            ax.plot([D.NEAREST_MM["d40"]], [pd40], "s", color=col, ms=12, mec="white", mew=2.5)
            ax.annotate(f"{sci(pd40)} W", (D.NEAREST_MM["d40"], pd40), xytext=(12, 0), textcoords="offset points",
                        fontsize=st.NOTE - 2, va="center", color="#222222")
    ax.set_xlabel("Plate point's distance from the lens axis, r (mm)")
    ax.set_ylabel("Power back into the fiber core (W)")
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.83))
    ax.set_title("At 300 W the Ø40 clears 1 µW along galvo 2, not galvo 1", fontsize=st.TITLE - 4)
    save(f, "back-reflection-300w.png",
         "telecentricity.py: k from LINOS's 4401-526 telecentric error (9.8°), moved to the 4401-288 with the head as "
         "drawn; Edmund's Silverline 255 would sit at k 0.46.\n300 W, 5 mm beam, plate reflectance 0.90, 0.95 round "
         "trip (options_data.br_core_w). Circles: the 1 µW radius. Squares: the Ø40's nearest point.",
         rect=(0.0, 0.06, 1.0, 1.0))

def main():
    res = json.loads((OUT / "process_results.json").read_text())
    th = json.loads((OUT / "thermal_300w.json").read_text())
    rate_vs_spot(res)
    window_map(res)
    build_times(th)
    back_reflection(json.loads((OUT / "telecentricity.json").read_text()))
    M.flush()


if __name__ == "__main__":
    main()
