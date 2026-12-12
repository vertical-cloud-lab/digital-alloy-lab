"""Powder plots for the configuration comparison (PR 294, 2026-12-11), from powder/results.json and the DEM series.

    python powder_plots.py      # writes analysis/out/configurations/plots/powder-*.png (1920 x 1080, cfgstyle)

1. powder-load-and-dose-by-bed.png     what a stroke lays against what a layer needs, per bed, before and after the pulse
2. powder-deposit-evenness.png         powder out of the slit against time: an even line, and whether it stops
3. powder-layer-quality-by-spreader.png   share of the plate one pass covers, by spreader and powder
4. powder-parked-dose.png              issue 413: the Ø40 hopper re-cut to a 1.5 mm slit, dosed parked, for each lot run
"""
from __future__ import annotations

import glob
import json
import os
import pathlib

import matplotlib
import matplotlib.ticker  # noqa: F401  (NullFormatter for plot 4's minor ticks)
import numpy as np

import cfgstyle as st

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
LPBF = FT.parent
DEP_OUT = LPBF / "analysis" / "out" / "powder" / "deposit"
OUT = FT / "analysis" / "out" / "configurations" / "powder"
RERUN = OUT / "dem"
INK, INK2 = "#191919", "#555555"
T = 22                                         # smallest text on a plot (pt)


def jload(p):
    with open(p) as f:
        return json.load(f)


RES = jload(OUT / "results.json")


def val(cfg, metric):
    for r in RES["records"]:
        if r["config"] == cfg and r["metric"] == metric:
            return r["value"]
    return None


def rerun(pattern):
    fs = sorted(glob.glob(str(RERUN / pattern)))
    return jload(fs[0]) if fs else None


# --------------------------------------------------------------------------------------------- 1. dose by bed
def plot_dose():
    fig, ax = st.fig()
    rows = [("FT-1T3", "FT-1T3  112 × 51 mm plate\n164 g load, 125 cm³ hopper"),
            ("FT-1-d40", "FT-1 and FT-1V  Ø40 plate\n36 g load, 30 cm³ hopper"),
            ("FT-1-d25", "FT-1  Ø25 sleeve\n15 g load, 30 mm outlet"),
            ("PR266", "PR 266  S25 / M50 / L75\n26 / 70 / 138 g loads"),
            ("FT-0", "FT-0  Ø40 plate\nspread by hand")]
    y = np.arange(len(rows))[::-1].astype(float)
    ax.axvspan(1.3, 2.0, color=st.C["green"], alpha=0.16, lw=0)
    ax.text(1.62, -0.92, "a layer needs\n1.3–2×", ha="center", va="bottom", fontsize=T, color=INK)
    for (cfg, lab), yy in zip(rows, y):
        if cfg in ("FT-1T3", "FT-1-d40", "FT-1-d25"):
            a, p = val(cfg, "dose_factor_as_drawn"), val(cfg, "dose_factor_pulsed")
            ga, gp = val(cfg, "dose_per_stroke_as_drawn"), val(cfg, "dose_per_stroke_pulsed")
            la, lp = val(cfg, "strokes_per_full_hopper_as_drawn"), val(cfg, "strokes_per_full_hopper_pulsed")
            ax.plot([p, a], [yy, yy], color=st.C["gray"], lw=5, solid_capstyle="round", zorder=2)
            ax.plot(a, yy, "o", ms=30, color=st.C["gray"], mec="white", mew=2.5, zorder=3)
            ax.plot(p, yy, "o", ms=30, color=st.C["blue"], mec="white", mew=2.5, zorder=4)
            if cfg == "FT-1T3":
                ax.text(p * 1.22, yy - 0.2, f"{p:.1f}×: {gp:.2f} g a stroke, a fill lasts {lp:.0f} layers", ha="left", va="top",
                        fontsize=T, color=INK)
                ax.text(a * 1.25, yy, f"{a:.0f}×: {ga:.1f} g, {la:.0f} layers", ha="left", va="center", fontsize=T, color=INK)
            else:
                ax.text(p / 1.3, yy, f"{p:.0f}×: {gp:.1f} g a stroke, a fill lasts {lp:.0f} layers", ha="right", va="center",
                        fontsize=T, color=INK)
                ax.text(a * 1.25, yy, f"{a:.0f}×", ha="left", va="center", fontsize=T, color=INK)
        elif cfg == "PR266":
            ax.plot(1.8, yy, "o", ms=30, mfc="white", mec=st.C["blue"], mew=4, zorder=4)
            ax.text(1.8 * 1.35, yy, "1.8× is the design's assumption: the metering roller\nis not drawn, so its dose is not modeled",
                    ha="left", va="center", fontsize=T, color=INK)
        else:
            ax.text(1.8 * 1.35, yy, "no hopper: the dose is the operator's scoop (not modeled)", ha="left", va="center",
                    fontsize=T, color=INK)
    ax.set_xscale("log")
    ax.set_xlim(0.9, 420)
    ax.set_ylim(-0.95, len(rows) + 0.45)
    ax.set_xticks([1, 2, 5, 10, 20, 50, 100, 200])
    ax.set_xticklabels(["1×", "2×", "5×", "10×", "20×", "50×", "100×", "200×"])
    ax.set_yticks(y)
    ax.set_yticklabels([lab for _, lab in rows], fontsize=T)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Powder out in one stroke ÷ one 40 µm layer (hopper DEM, AlSi10Mg, 12 V)")
    h1, = ax.plot([], [], "o", ms=22, color=st.C["gray"], label="vibrator on for the whole stroke (as first drawn)")
    h2, = ax.plot([], [], "o", ms=22, color=st.C["blue"], label="vibrator pulsed 0.15 s and braked (ftctl now)")
    ax.legend(handles=[h1, h2], loc="upper right", fontsize=T)
    ax.set_title("Pulsed, FT-1T3's hopper doses 2× a layer;\nthe Ø40's wider slot still pours 90× or more", x=0.34)
    return st.save(fig, "powder-load-and-dose-by-bed.png")


# --------------------------------------------------------------------------------------------- 2. outflow vs time
def layers_worth(h, bed, rho):
    """Cumulative discharge (mg per mm of slit) as multiples of one 40 um layer at 0.5 packing over the bed's plate."""
    slit = {"t3": 55.42, "d40": 44.42}[bed]
    plate = {"t3": 112.0 * 51.0 - (4 - np.pi) * 4.9 ** 2, "d40": np.pi / 4 * 39.8 ** 2}[bed]
    layer_mg = plate * 0.040 * 0.5 * rho * 1e-3            # mm3 of solid x mg/mm3
    s = h["series"]
    return np.array(s["tf"]) - 0.04, np.array(s["discharged_mg_per_mm"]) * slit / layer_mg


def plot_outflow():
    fig, ax = st.fig()
    ax.axhspan(1.3, 2.0, color=st.C["green"], alpha=0.16, lw=0)
    ax.text(0.575, 1.62, "what a layer needs", ha="right", va="center", fontsize=T, color=INK)
    curves = []
    h = jload(DEP_OUT / "hopper_t3_12V_l6_t_end0.5_z_top0.007_t_off0.15.json")
    curves.append((*layers_worth(h, "t3", 2680.0), st.C["blue"], "-", "FT-1T3 slit 1.5 mm, AlSi10Mg"))
    h = jload(DEP_OUT / "hopper_d40_12V_l6_t_end0.4_z_top0.007_t_off0.15.json")
    curves.append((*layers_worth(h, "d40", 2680.0), st.C["orange"], "-", "Ø40 slot 3.0 mm, AlSi10Mg"))
    h = rerun("hopper_316L__t3_12V_l6_t_end0.5_z_top0.007_t_off0.15.json")
    if h:
        curves.append((*layers_worth(h, "t3", h["rho_kg_m3"]), st.C["purple"], "-", "FT-1T3 slit 1.5 mm, 316L (re-run)"))
    ends = []
    for t, y, col, ls, lab in curves:
        ax.plot(t, np.maximum(y, 1e-3), color=col, ls=ls, lw=st.LW + 1, label=lab)
        ends.append((t[-1], y[-1], lab))
    ax.axvline(0.15, color=INK2, lw=2)
    ax.text(0.155, 0.36, "motor braked\nat 0.15 s", ha="left", va="bottom", fontsize=T, color=INK)
    ax.axvline(0.05, color=INK2, lw=2)
    ax.text(0.045, 0.36, "stage\nstarts", ha="right", va="bottom", fontsize=T, color=INK)
    for te, ye, lab in ends:
        ax.annotate(f"{ye:.1f}×" if ye < 10 else f"{ye:.0f}×", (te, ye), xytext=(12, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=T + 2, color=INK, fontweight="bold")
    ax.set_yscale("log")
    ax.set_ylim(0.3, 60)
    ax.set_xlim(0, 0.58)
    ax.set_yticks([0.5, 1, 2, 5, 10, 20, 50])
    ax.set_yticklabels(["0.5×", "1×", "2×", "5×", "10×", "20×", "50×"])
    ax.set_xlabel("Time since the vibrator switched on (s); the stage then moves at 40 mm/s")
    ax.set_ylabel("Powder out of the slit so far\n(× one 40 µm layer)")
    ax.legend(loc="upper left", fontsize=T, title="Hopper DEM, 12 V pulse, work of adhesion 1 mJ/m²", title_fontsize=T)
    return fig, ax, curves


# --------------------------------------------------------------------------------------------- 4. parked dose (#413)
LOTS_413 = [("AlSi10Mg", "AlSi10Mg, base lot", "blue"), ("AlSi10Mg_fine", "AlSi10Mg, finer lot (D50 30 µm)", "sky"),
            ("AlSi10Mg_coarse", "AlSi10Mg, coarser lot (D50 46 µm)", "green"), ("316L", "316L", "purple")]
SHORT_413 = {"AlSi10Mg, base lot": "base lot", "AlSi10Mg, finer lot (D50 30 µm)": "finer lot",
             "AlSi10Mg, coarser lot (D50 46 µm)": "coarser lot", "316L": "316L",
             "316L with no pulse (vibrator off)": "316L, no pulse"}


def pp_short(lab):
    return SHORT_413.get(lab, lab)


def _dodge(ys, gap):
    """label heights (log10) pushed apart to at least gap, keeping their order"""
    order = np.argsort(ys)
    out = np.array(ys, dtype=float)
    for i in range(1, len(order)):
        a, b = order[i - 1], order[i]
        out[b] = max(out[b], out[a] + gap)
    return out


def plot_parked():
    """Issue 413's runs (powder_slit_dem.py): the re-cut slit through the parked sequence, one curve per lot, in
    multiples of one 40 um layer over the Ø39.8 plate (as plot 2), with PR 355's old 3.0 mm slot for reference."""
    runs = []
    for key, lab, col in LOTS_413:
        h = rerun(f"hopper_{key}__d40_12V_slit0.0015_z_lip0.001_*t_off*.json")
        if h:
            t, y = layers_worth(h, "d40", h["rho_kg_m3"])
            t = np.array(h["series"]["tf"]) - h["phases"].get("t_settle_s", 0.04)
            runs.append((t, y, st.C[col], "-", lab, h))
    if not runs:
        return None
    h = rerun("hopper_316L__d40_off_slit0.0015_z_lip0.001_*.json")     # the vibrator off throughout: no pulse
    if h and "phases" in h:
        t, y = layers_worth(h, "d40", h["rho_kg_m3"])
        t = np.array(h["series"]["tf"]) - h["phases"].get("t_settle_s", 0.04)
        runs.append((t, y, st.C["purple"], (0, (1.2, 2.2)), "316L with no pulse (vibrator off)", h))
    fig, ax = st.fig()
    ax.axhspan(1.3, 2.0, color=st.C["gray"], alpha=0.16, lw=0)
    ax.text(0.23, 1.27, "what a layer needs (1.3–2×)", ha="center", va="top", fontsize=T, color=INK)
    old = jload(DEP_OUT / "hopper_d40_12V_l6_t_end0.4_z_top0.007_t_off0.15.json")
    to, yo = layers_worth(old, "d40", 2680.0)
    ax.plot(to, np.maximum(yo, 1e-3), color=st.C["orange"], ls=(0, (6, 3)), lw=st.LW,
            label="Before: 3.0 mm slot, PR 355")
    ax.annotate(f"{yo[-1]:.0f}× and still pouring", (to[-1], yo[-1]), xytext=(12, 0), textcoords="offset points",
                ha="left", va="center", fontsize=T, color=INK)
    h0 = next(r[-1]["phases"] for r in runs if r[-1]["phases"].get("t_pulse_s"))
    for x_, txt in ((h0["t_pulse_s"], "brake"), (h0["t_stage_s"], "stroke starts,\nvibrator off")):
        ax.axvline(x_, color=INK2, lw=2)
        ax.text(x_ + 0.006, 0.34, txt, ha="left", va="bottom", fontsize=T, color=INK)
    ax.text(h0["t_pulse_s"] * 0.75, 0.34, "pulse,\nparked", ha="center", va="bottom", fontsize=T, color=INK)
    ends = []
    for t, y, col, ls, lab, h in runs:
        ax.plot(t, np.maximum(y, 1e-3), color=col, ls=ls, lw=st.LW + 1,
                label="After: " + lab.replace("AlSi10Mg, finer lot", "AlSi10Mg finer").replace(
                    "AlSi10Mg, coarser lot", "AlSi10Mg coarser").replace(" with no pulse (vibrator off)", ", no pulse"))
        ends.append((t[-1], y[-1], SHORT_413.get(lab, lab)))
    ly = 10 ** _dodge([np.log10(max(e[1], 1e-3)) for e in ends], 0.11)
    for (te, ye, short), yl in zip(ends, ly):
        ax.annotate(f"{short}: {ye:.1f}×", (te, ye),
                    xytext=(te + 0.012, yl), textcoords="data", ha="left", va="center", fontsize=T, color=INK,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=1.2, shrinkA=0, shrinkB=2))
    ax.set_yscale("log")
    ax.set_ylim(0.3, 300)                                  # room above the old slot's curve for the legend
    ax.set_xlim(0, max(r[0][-1] for r in runs) + 0.17)
    ax.set_yticks([0.5, 1, 2, 5, 10, 20, 50])
    ax.set_yticklabels(["0.5×", "1×", "2×", "5×", "10×", "20×", "50×"])
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlabel("Time since the vibrator switched on (s)")
    ax.set_ylabel("Powder out of the slit so far\n(× one 40 µm layer on the Ø39.8 plate)")
    ax.legend(loc="upper left", ncol=2, fontsize=T - 2, title_fontsize=T - 2,
              title="Ø40 hopper DEM, 12 V, 1 mJ/m²; after: the 1.5 mm slit, dosed parked")
    return fig, ax, runs, (to, yo)


# --------------------------------------------------------------------------------------------- 3. layer quality
def plot_layer():
    fig, ax = st.fig()
    items = []
    for key, lab in (("spread_cord_g40.json", "Silicone cord, still\n(every FT-1 bed, pulsed dose)"),
                     ("spread_cord_g40_12V.json", "Silicone cord shaken at 12 V\n(vibrator on all stroke)"),
                     ("spread_hss_g40.json", "HSS wide-nose blade\n(PR 266)")):
        r = jload(DEP_OUT / key)
        items.append((lab, 100 * r["coverage"], r["packing_in_gap"], 100 * r["empty_D50"], st.C["blue"], "AlSi10Mg"))
    r = rerun("spread_316L__cord_g40.json")
    if r:
        items.append(("Silicone cord, still\n316L (re-run)", 100 * r["coverage"], r["packing_in_gap"], 100 * r["empty_D50"],
                      st.C["orange"], "316L"))
    y = np.arange(len(items))[::-1].astype(float)
    for (lab, cov, phi, holes, col, mat), yy in zip(items, y):
        ax.barh(yy, cov, height=0.4, color=col, lw=0, zorder=3)
        ax.text(cov + 1.2, yy, f"{cov:.0f} % covered, packing {phi:.2f}, {holes:.0f} % in holes", ha="left",
                va="center", fontsize=T, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels([i[0] for i in items], fontsize=T)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, len(items) - 0.4)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0", "20", "40", "60", "80", "100 %"])
    ax.set_xlabel("Share of the plate covered after one pass at a 40 µm gap and 40 mm/s\n(DEM at real particle size, 1 mJ/m²; holes: bare patches wider than D50)")
    if r:
        from matplotlib.patches import Patch
        ax.legend(handles=[Patch(color=st.C["blue"], label="AlSi10Mg, 2,680 kg/m³"), Patch(color=st.C["orange"], label="316L, 7,900 kg/m³")],
                  loc="lower right", fontsize=T)
    return fig, ax, items, r


def main():
    p = [plot_dose()]
    fig, ax, curves = plot_outflow()
    has316 = any("316L" in c[-1] for c in curves)
    if has316:
        y316 = [c for c in curves if "316L" in c[-1]][0][1]
        leak = y316[-1] > 1.3 * np.interp(0.36, [c for c in curves if "316L" in c[-1]][0][0], y316)
        ax.set_title("The pulse shuts the 1.5 mm slit on the Al base lot;\n316L and the Ø40's 3 mm slot keep pouring" if leak else
                     "The pulse shuts the 1.5 mm slit for AlSi10Mg and for 316L;\nthe Ø40's 3 mm slot keeps pouring")
    else:
        ax.set_title("The pulse shuts FT-1T3's 1.5 mm slit after 2× a layer;\nthe Ø40's 3 mm slot keeps pouring")
    p.append(st.save(fig, "powder-deposit-evenness.png"))
    fig, ax, items, r = plot_layer()
    if r:
        d = 100 * r["coverage"] - items[0][1]
        ax.set_title(("One pass covers under half the plate with any spreader;\n316L covers %.0f %% against AlSi10Mg's %.0f %%"
                      % (100 * r["coverage"], items[0][1])) if 100 * r["coverage"] < 50 else
                     ("One pass covers under half the plate in AlSi10Mg;\nheavier 316L covers %.0f %% with the same cord"
                      % (100 * r["coverage"])))
    else:
        ax.set_title("One pass at a 40 µm gap covers under half the plate,\nwhatever the spreader", x=0.34)
    p.append(st.save(fig, "powder-layer-quality-by-spreader.png"))
    got = plot_parked()
    if got:
        fig, ax, runs, _ = got
        # running on: still pouring over the DEM's last 0.1 s at more than half a 30 um layer's worth a second
        # (1.13 mg/mm/s of AlSi10Mg on the Ø40); a surge that chokes again is not running on
        on = [pp_short(r[4]) for r in runs if r[5]["phases"].get("t_pulse_s")
              and r[5]["phases"].get("stroke_rate_last_0.1s_mg_mm_s", 0.0) > 0.5 * 1.13 * r[5]["rho_kg_m3"] / 2680]
        nop = [r[5] for r in runs if not r[5]["phases"].get("t_pulse_s")]
        free = nop and (nop[0]["phases"]["out_by_stage_start_mg_per_mm"]
                        - nop[0]["phases"].get("out_by_pulse_start_mg_per_mm", 0.0)) > 0.5 * 1.13 * 7900 / 2680
        if on:
            title = "Re-cut to 1.5 mm and dosed parked, the Ø40 hopper's slit\nstill runs in the stroke for: " + ", ".join(on)
        elif free:
            title = ("Re-cut to 1.5 mm and dosed parked, the Ø40 hopper's slit\nstops after the brake for AlSi10Mg; "
                     "316L pours with no pulse")
        else:
            title = "Re-cut to 1.5 mm and dosed parked, the Ø40 hopper's slit\nstops after the brake for every lot run"
        ax.set_title(title)
        p.append(st.save(fig, "powder-parked-dose.png", sub="issue 413: analysis/configurations/powder_slit_dem.py "
                         "(PR 355's hopper slice); the old slot: PR 355's hopper_d40_12V_l6_t_end0.4_z_top0.007_t_off0.15"))
    for q in p:
        print(q)


if __name__ == "__main__":
    main()
