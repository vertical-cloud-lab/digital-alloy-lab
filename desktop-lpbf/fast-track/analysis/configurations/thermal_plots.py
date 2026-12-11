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
BEDS = {"d40": "Ø40 bed (FT-1, FT-1V)", "t3": "112 x 51 mm bed (FT-1T3)", "d25": "Ø25 sleeve"}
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
    ax.set_title(f"The heaters have {rt} times the power needed to hold 200 °C")
    ax.legend(loc="upper left")
    ax.grid(axis="x", visible=False)
    st.save(fig, "thermal-heater-power-by-bed.png", sub=SRC + "; box fan on, box air 39 °C")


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
            ax.annotate(f"no dwell, {int(A * 100)} % absorbed: +{rise:.0f} K", (Pm, rise), xytext=(14, -6 if b == "t3" else 8),
                        textcoords="offset points", fontsize=st.NOTE, color=col[b], va="top" if b == "t3" else "bottom")
        if p10:
            ax.plot([p10], [TT.BAND], "o", color=st.C["green"], ms=16, zorder=6)
    ax.axhline(TT.BAND, color=st.C["green"], ls="--", lw=3)
    ax.text(2, TT.BAND + 1.5, "+10 K limit", color=st.C["green"], fontsize=st.LEGEND)
    ax.set_xlabel("Laser heat absorbed by the plate, averaged over a layer (W)")
    ax.set_ylabel("Plate temperature rise above 200 °C (K)")
    ax.set_xlim(0, None)
    ax.set_ylim(-3, None)
    ax.legend(loc="upper left")
    t = " ; ".join(f"{'Ø40' if b == 'd40' else 'T3'} {v:.0f} W" for b, v in allowed.items() if v)
    ax.set_title(f"Laser heat a plate can take before it runs 10 K hot: {t}")
    st.save(fig, "thermal-plate-rise-vs-laser-heat.png",
            sub=SRC + "; steady state, heaters under control, block at 200 °C; markers: the reference builds with no dwell")


def window_shift():
    rows = WIN.get("rows", [])
    if not rows:
        return
    fig, ax = st.fig()
    lab = {"d50.8-box": ("Ø40 bed in the box: Ø50.8 window", st.C["blue"]), "d50.8-cube": ("vacuum cube: Ø50.8 window, higher up", st.C["purple"]),
           "d100-t3": ("T3 bed: Ø100 window", st.C["orange"])}
    top = 0
    for stack, (name, c) in lab.items():
        for case, ls, suffix in (("plausible", "-", "clean"), ("bound", "--", "worst clean case")):
            P = sorted({x["laser_W"] for x in rows})
            dz = [sum(x["scanning_max_focus_shift_mm"] for x in rows if x["stack"] == stack and x["laser_W"] == p and case in x["case"])
                  for p in P]
            top = max(top, max(dz))
            ax.plot(P, dz, ls, color=c, label=f"{name}, {suffix}", marker="o" if ls == "-" else None, ms=10)
    zr = WIN.get("z_rayleigh_mm", 3.88)
    ax.axhline(zr, color=st.C["red"], lw=3, ls=":")
    ax.text(505, zr + 0.06, f"depth of focus {zr:.1f} mm", color=st.C["red"], fontsize=st.LEGEND, va="bottom", ha="right")
    ax.set_xlabel("Laser power (W)")
    ax.set_ylabel("Focus shift while a layer scans (mm)")
    ax.set_ylim(0, zr * 1.25)
    ax.set_xlim(190, 510)
    ax.legend(loc="upper left", fontsize=st.NOTE, bbox_to_anchor=(0.0, 0.93))
    clean_max = max(sum(x["scanning_max_focus_shift_mm"] for x in rows if x["stack"] == s and x["laser_W"] == 500.0 and "plausible" in x["case"])
                    for s in lab)
    worst = max(top, 0)
    ax.set_title(f"Up to 500 W, window heating moves the focus less than {zr:.1f} mm")
    st.save(fig, "thermal-window-focus-shift.png",
            sub="analysis/configurations/thermal_window.py (process/optics.py); window + cover slide; clean: 200 ppm a face, worst clean: 0.1 % a face")


def plate_trace():
    trs = {b: (FE.get(f"lasertr_{b}") or {}).get("runs", {}) for b in ("d40", "t3")}
    if not any(trs.values()):
        return
    fig, axs = st.fig(1, 2, sharey=True)
    for ax, b in zip(axs, ("d40", "t3")):
        rb = TT.REF[b]
        for tag, c in (("set_A0.3", st.C["blue"]), ("set_A0.6", st.C["red"])):
            r = trs[b].get(tag)
            if not r:
                continue
            n = len(r["cycle_mean"])
            t = (np.arange(n) + 0.5) * r["period_s"] / 60.0
            ax.plot(t, np.array(r["cycle_mean"]) - TT.SET, color=c, label=f"no dwell, {int(r['A'] * 100)} % absorbed")
        cur = TT.sweep_curve(FE.get(f"laser_{b}"), rb["ref"])
        ax.axhline(TT.BAND, color=st.C["green"], ls="--", lw=3, label="held at +10 K by a dwell")
        ax.set_title(BEDS[b], fontsize=st.LABEL)
        ax.set_xlabel("Build time (min)")
        ax.legend(loc="lower right", fontsize=st.NOTE)
    axs[0].set_ylabel("Plate rise above 200 °C, layer mean (K)")
    fig.suptitle("Without a dwell both plates climb past +10 K within minutes", fontsize=st.TITLE, fontweight="bold")
    st.save(fig, "thermal-plate-over-build.png", sub=SRC + "; reference builds (Ø40 first coupons, T3 three bars), heaters under control")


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
    ax.set_ylim(0, None)
    ax.legend(loc="upper right")
    lo, hi = min(vals[k]["t3"] for k in ids), max(vals[k]["t3"] for k in ids)
    ax.set_title(f"On the T3 bed the plate's heat limit sets the build time: {lo:.1f}-{hi:.1f} h whatever the laser")
    st.save(fig, "thermal-t3-build-time-by-laser.png", sub=SRC + "; 30 % of the laser energy absorbed; dwell from the steady sweep")


if __name__ == "__main__":
    for f in (heater_power, plate_rise, window_shift, plate_trace, build_time_by_laser):
        try:
            f()
            print("ok", f.__name__)
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            print("failed", f.__name__, e)
