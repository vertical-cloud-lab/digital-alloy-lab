#!/usr/bin/env python
"""Plots for the thermal area of the configuration comparison (PR 294, 2026-12-11): 1920 x 1080 for the decision video.

Reads analysis/out/configurations/thermal/fe_cases.json and window_lens.json; writes analysis/out/configurations/plots/
thermal-*.png. A plot whose cases have not landed is skipped.

    python thermal_plots.py
"""
from __future__ import annotations

import json

import numpy as np

import cfgstyle as st
import thermal_table as TT

FE = TT.load_json(TT.OUT / "fe_cases.json")
WIN = TT.load_json(TT.OUT / "window_lens.json")
BEDS = {"d40": "Ø40 bed (FT-1, FT-1V)", "t3": "three-bar bed, 112 x 51 mm (FT-1T3)", "d25": "Ø25 sleeve"}
SRC = "analysis/configurations/thermal_fe.py (ft_thermal.py finite elements)"


def heater_power():
    beds = [(b, f"steady_{b}", f"warmup_{b}") for b in ("d40", "t3", "d25") if f"steady_{b}" in FE]
    if not beds:
        return
    fig, ax = st.fig()
    x = np.arange(len(beds))
    w = 0.26
    held, idle, sup = [], [], []
    for b, sk, _ in beds:
        runs = FE[sk]["runs"]
        held.append(runs["gason_fan"]["Q_total"])
        idle.append(runs.get("gasoff_fan", runs["gason_fan"])["Q_total"])
        s = TT.SUPPLY[b]
        sup.append(s["plate"] + s["block"])
    for i, (vals, lab, c) in enumerate(((idle, "held at 200 °C, argon off", st.C["sky"]),
                                         (held, "held at 200 °C, argon on", st.C["blue"]),
                                         (sup, "all heaters at full power", st.C["orange"]))):
        bars = ax.bar(x + (i - 1) * w, vals, w * 0.95, color=c, label=lab)
        for bb, v in zip(bars, vals):
            ax.text(bb.get_x() + bb.get_width() / 2, v + 6, f"{v:.0f} W", ha="center", va="bottom", fontsize=st.TICK)
    ax.set_xticks(x, [BEDS[b] for b, _, _ in beds])
    ax.set_ylabel("Heater power (W)")
    ax.set_ylim(0, max(sup) * 1.18)
    ratio = [s / h for s, h in zip(sup, held)]
    rt = f"{min(ratio):.0f}" if round(min(ratio)) == round(max(ratio)) else f"{min(ratio):.0f} to {max(ratio):.0f}"
    fig.suptitle(f"The heaters have about {rt} times the power needed to hold 200 °C", fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    ax.legend(loc="upper left")
    ax.grid(axis="x", visible=False)
    st.save(fig, "thermal-heater-power-by-bed.png", rect=(0.0, 0.03, 1.0, 1.0), sub=SRC + "; box fan on, box air 39 °C")


def plate_rise():
    curves = {b: TT.sweep_curve(FE.get(f"laser_{b}"), TT.REF[b]["ref"]) for b in ("d40", "t3")}
    curves = {b: c for b, c in curves.items() if c is not None}
    if not curves:
        return
    fig, ax = st.fig()
    col = {"d40": st.C["blue"], "t3": st.C["orange"]}
    allowed = {}
    for b, (P, T, _) in curves.items():
        ax.plot(P, T, "-o", color=col[b], label=BEDS[b], ms=9)
        p10 = TT.p_at_rise((P, T, None))
        allowed[b] = p10
        rb = TT.REF[b]
        for A, mk in ((0.3, "s"), (0.6, "D")):
            Pm = A * rb["E"] / rb["period"]
            rise, _ = TT.rise_at((P, T, None), Pm)
            ax.plot([Pm], [rise], mk, color=col[b], ms=20, mfc="white", mew=3.5, zorder=5)
            off = {("d40", 0.3): (18, -4, "left", "top"), ("d40", 0.6): (-20, 10, "right", "bottom"),
                   ("t3", 0.3): (18, -62, "left", "center"), ("t3", 0.6): (18, -10, "left", "top")}[(b, A)]
            ax.annotate(f"no dwell, {int(A * 100)} %: +{rise:.0f} K", (Pm, rise), xytext=off[:2], ha=off[2], va=off[3],
                        textcoords="offset points", fontsize=st.NOTE, color=col[b])
        if p10:
            ax.plot([p10], [TT.BAND], "o", color=st.C["green"], ms=16, zorder=6)
    ax.axhline(TT.BAND, color=st.C["green"], ls="--", lw=3)
    ax.text(ax.get_xlim()[1] * 0.98, TT.BAND + 2, "+10 K limit", color=st.C["green"], fontsize=st.LEGEND, ha="right", va="bottom")
    ax.set_xlabel("Laser heat absorbed by the plate, averaged over a layer (W)")
    ax.set_ylabel("Plate temperature rise above 200 °C (K)")
    ax.set_xlim(0, None)
    ax.set_ylim(-22, None)
    ax.legend(loc="upper center", bbox_to_anchor=(0.64, 1.0))
    a40, a3 = allowed.get("d40"), allowed.get("t3")
    t = (f"A plate runs 10 K hot at {a40:.0f} W of laser heat on the Ø40 bed\nand at {a3:.0f} W on the three-bar bed. " if a40 and a3 else "") + \
        "Builds with no dwell put in more."
    fig.suptitle(t, fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    st.save(fig, "thermal-plate-rise-vs-laser-heat.png", rect=(0.0, 0.03, 1.0, 1.0),
            sub="ft_thermal.py finite elements, steady, heaters under control; open markers: reference builds with no dwell, 30 % or 60 % of the laser energy absorbed")


def window_shift():
    rows = WIN.get("rows", [])
    if not rows:
        return
    fig, ax = st.fig()
    lab = {"d50.8-box": ("Ø40 bed in the box", st.C["blue"]), "d50.8-cube": ("vacuum cube (window higher up)", st.C["purple"]),
           "d100-t3": ("three-bar bed", st.C["orange"])}
    P = sorted({x["laser_W"] for x in rows})
    worst = {}
    for stack, (name, c) in lab.items():
        for case, ls in (("plausible", "-"), ("bound", "--")):
            dz = [sum(x["scanning_max_focus_shift_mm"] for x in rows if x["stack"] == stack and x["laser_W"] == p and case in x["case"])
                  for p in P]
            worst[(stack, case)] = dz[-1]
            ax.plot(P, dz, ls, color=c, marker="o" if ls == "-" else None, ms=10)
    zr = WIN.get("z_rayleigh_mm", 3.88)
    ax.axhline(zr, color=st.C["red"], lw=3, ls=":")
    ax.text(505, zr + 0.08, f"Rayleigh range {zr:.1f} mm (spot 41 % wider)", color=st.C["red"], fontsize=st.LEGEND, va="bottom", ha="right")
    ax.set_xlabel("Laser power (W)")
    ax.set_ylabel("Focus shift while a layer scans (mm)")
    ax.set_ylim(0, zr * 1.5)
    ax.set_xlim(190, 510)
    from matplotlib.lines import Line2D
    h1 = [Line2D([], [], color=c, lw=st.LW) for _, c in lab.values()]
    h2 = [Line2D([], [], color=st.C["gray"], lw=st.LW, ls="-", marker="o", ms=10), Line2D([], [], color=st.C["gray"], lw=st.LW, ls="--")]
    l1 = ax.legend(h1, [n for n, _ in lab.values()], loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=st.NOTE)
    ax.add_artist(l1)
    ax.legend(h2, ["clean, 200 ppm absorbed a face", "worst clean case, 0.1 % a face"], loc="upper left", bbox_to_anchor=(0.34, 1.0),
              fontsize=st.NOTE)
    clean_max = max(v for (s_, c_), v in worst.items() if c_ == "plausible")
    cube = worst[("d50.8-cube", "bound")]
    fig.suptitle(f"A clean window moves the focus under {max(1, round(clean_max + 0.05, 1)):g} mm at any power.\n"
                 f"In the vacuum cube, 0.1 % absorption moves it {cube:.1f} mm at 500 W.", fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    st.save(fig, "thermal-window-focus-shift.png", rect=(0.0, 0.03, 1.0, 1.0),
            sub="analysis/configurations/thermal_window.py (process/optics.py); window + cover slide added; beam scanning a layer")


def plate_trace():
    trs = {b: (FE.get(f"lasertr_{b}") or {}).get("runs", {}) for b in ("d40", "t3")}
    if not all(trs.values()):
        return
    fig, axs = st.fig(1, 2, sharey=True)
    name = {"d40": "Ø40 bed: first coupons, 6.5 s layers", "t3": "three-bar bed: three bars, 39.9 s layers"}
    what = {"d40": "substrate top center", "t3": "mean of the three blanks"}
    ends = {}
    for ax, b in zip(axs, ("d40", "t3")):
        for tag, c in (("set_A0.6", st.C["red"]), ("set_A0.3", st.C["blue"])):
            r = trs[b].get(tag)
            if not r:
                continue
            tr = r["trace"]
            ax.plot(np.array(tr["t"]) / 60.0, tr[r["ref"]], color=c, lw=1.2, alpha=0.45)
            n = len(r["cycle_mean"])
            t = (np.arange(n) + 0.5) * r["period_s"] / 60.0
            ax.plot(t, r["cycle_mean"], color=c, lw=st.LW, label=f"{int(r['A'] * 100)} % of the laser energy absorbed")
            ends[(b, r["A"])] = r["rise_last_K"]
        ax.axhline(TT.SET + TT.BAND, color=st.C["green"], ls="--", lw=3, label="200 °C + 10 K")
        ax.set_title(name[b], fontsize=st.LABEL)
        ax.set_xlabel("Time into the build, no dwell (min)")
        if b == "d40":
            ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.55), fontsize=st.NOTE)
        ax.text(0.02, 0.97, f"plate: {what[b]}\nthin line: within each layer\nthick line: layer mean", transform=ax.transAxes,
                va="top", fontsize=st.NOTE - 2, color=st.C["gray"])
    axs[0].set_ylabel("Plate temperature (°C)")
    lo = min(v for (b, A), v in ends.items() if A == 0.3)
    fig.suptitle(f"With no dwell, both plates pass 210 °C in the first layers\n"
                 f"and end the run {lo:.0f} to {max(ends.values()):.0f} K above 200 °C", fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    st.save(fig, "thermal-plate-over-build.png", rect=(0.0, 0.03, 1.0, 1.0),
            sub="ft_thermal.py finite elements, layer by layer, heaters under control; Ø40: 110 layers, three-bar bed: 24 layers")


def build_time_by_laser():
    res = TT.load_json(TT.OUT / "results.json")
    rec = res.get("records", [])
    vals = {}
    for x in rec:
        if x["metric"] == "build_time_plus10K" and x.get("alloy") == "AlSi10Mg" and x.get("A") == 0.3 and x["config"].startswith("L"):
            vals.setdefault(x["config"], {})[x["bed"]] = x["value"]
    nd = {x["config"]: x["value"] for x in rec if x["metric"] == "build_time_no_dwell" and x.get("alloy") == "AlSi10Mg" and x.get("bed") == "t3"}
    if not vals or not all("t3" in v for v in vals.values()):
        return
    pw = {x["config"]: float(x["note"].split(" at ")[1].split(" W")[0]) for x in rec
          if x["metric"] == "layer_energy" and x.get("alloy") == "AlSi10Mg" and x.get("bed") == "t3"}
    ids = sorted(vals, key=lambda k: pw.get(k, 0))
    P = np.array([pw[k] for k in ids])
    fig, ax = st.fig()
    ax.plot(P, [nd[k] for k in ids], "o", color=st.C["gray"], ms=16, label="no dwell (plate runs hot)")
    ax.plot(P, [vals[k]["t3"] for k in ids], "D", color=st.C["orange"], ms=16, label="with the dwell that holds +10 K")
    ax.set_xlabel("Laser power used at the best process point, AlSi10Mg (W)")
    ax.set_ylabel("Time for the three 11 mm bars (h)")
    ax.set_ylim(0, 7.2)
    ax.legend(loc="lower left")
    lo, hi = min(vals[k]["t3"] for k in ids), max(vals[k]["t3"] for k in ids)
    n0, n1 = min(nd[k] for k in ids), max(nd[k] for k in ids)
    fig.suptitle(f"Holding the three-bar plate within 10 K sets its build time:\n{lo:.1f} to {hi:.1f} h with any laser, "
                 f"against {n0:.1f} to {n1:.1f} h with no dwell", fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    st.save(fig, "thermal-t3-build-time-by-laser.png", rect=(0.0, 0.03, 1.0, 1.0), sub=SRC + "; 30 % of the laser energy absorbed; dwell from the steady sweep")


if __name__ == "__main__":
    for f in (heater_power, plate_rise, window_shift, plate_trace, build_time_by_laser):
        try:
            f()
            print("ok", f.__name__)
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            print("failed", f.__name__, e)
