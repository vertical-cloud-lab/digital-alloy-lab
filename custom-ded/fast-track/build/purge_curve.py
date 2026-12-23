#!/usr/bin/env python3
"""O2 purge curve for commissioning the fast-track DED's argon box (ping 11, issue 523).

The expected curve and its pass lines, and a fit for the first measured purge.

The chamber is CuDED-1's (850 x 750 x 600 mm inside, 0.372 m3 of gas with the bellows and fixtures;
custom-ded/design/gas_budget.py), purged from air with welding-grade argon through a low diffuser, exhaust high.
The models are the stream-gas study's (custom-ded/sim/stream-gas/purge.py), imported, not copied:

- well mixed: c(t) = c_in + (c0 - c_in) exp(-eps Q t / V), eps the mixing efficiency (1 well mixed, 0.5-0.7 a
  poorly placed inlet, 1.5 bottom-fill displacement; estimates in that study);
- two-zone: a dead pocket of 15 % of the volume exchanging at 5 % of the flow (estimate), for the slow tail.

Commissioning pass lines (this plan's choice, from those models):
- P1, purge speed: the fitted eps Q/V gives eps >= 0.7 at 100 L/min (the stream-gas study's poorly-mixed case);
  that is 500 ppm within 27 min and 100 ppm within 35 min for this volume;
- P2, the floor: with the process flow (25 L/min) and the door shut, the chamber settles below 50 ppm (half of
  NAB's 100 ppm target), and holds it for 30 min;
- P3, overpressure: at least +3 Pa at the top of the chamber at the process flow (the stream-gas study's door-gap
  result: +3 Pa holds 100 ppm with any door gap up to 0.5 mm);
- P4, leak-down: from +500 Pa (below the 10-20 mbar relief valve) with the inlet and outlet closed, the pressure
  half-life is at least 10 s, which bounds the equivalent door-seal gap at about 0.07 mm (model below).

Fit: the slope of ln(c - c_in) against time is -eps Q / V, read off the part of the log between 20,000 and 200 ppm
(above that the analyzer's ppm range may saturate; below it the floor and the dead zone bend the line).

    python purge_curve.py                    # curves, pass lines, figure and a self-test of the fit
    python purge_curve.py --fit log.csv      # fit a measured log: columns t_min,o2_ppm (and optional flow_lpm)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "sim", "stream-gas")))
import purge  # noqa: E402  (custom-ded/sim/stream-gas/purge.py)

OUT = os.path.join(HERE, "out")
V = float(purge.V_DESIGN)          # m3 of gas, design
Q = 100.0                           # std L/min purge flow
Q_PROC = 25.0                       # std L/min while depositing (design estimate)
CIN = 5.0                           # ppm O2 in welding-grade argon (estimate, as purge.py)
C0 = purge.C0
EPS_PASS = 0.7
T_HALF_PASS_S = 10.0
DP_TEST = 500.0                     # Pa, leak-down start


def curve_well_mixed(t_min, eps, q=Q, v=V, cin=CIN):
    qa = q / 1e3 * purge.ACT_PER_STD
    return cin + (C0 - cin) * np.exp(-eps * qa * t_min / v)


def curve_two_zone(t_min, q=Q, v=V, cin=CIN, f_dead=0.15, beta=0.05):
    from scipy.linalg import expm
    qa = q / 1e3 * purge.ACT_PER_STD
    v1, v2, qx = (1 - f_dead) * v, f_dead * v, beta * qa
    m = np.zeros((3, 3))
    m[:2, :2] = [[-(qa + qx) / v1, qx / v1], [qx / v2, -qx / v2]]
    m[:2, 2] = [qa * cin / v1, 0.0]
    x = np.array([C0, C0, 1.0])
    dt = t_min[1] - t_min[0]
    e = expm(m * dt)
    out = []
    for _ in t_min:
        out.append(x[0])
        x = e @ x
    return np.array(out)


def t_to(target, eps, q=Q, v=V, cin=CIN):
    return purge.well_mixed(v, q, target, cin, eps)["minutes"]


def leak_half_life_s(h_m, v=V, lp=2.5, ls=0.015):
    """Pressure half-life (s) of the sealed chamber through a uniform door gap h (plane Poiseuille, isothermal)."""
    c = purge.gap_flow(h_m, 1.0, ls, lp)  # m3/s per Pa
    tau = v / (purge.P_LAB * c)
    return tau * math.log(2)


def gap_for_half_life(t_half_s):
    lo, hi = 1e-6, 2e-3
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        if leak_half_life_s(mid) > t_half_s:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def fit_log(t_min, c_ppm, cin=CIN, hi=20000.0, lo=200.0, q=Q, v=V):
    t_min, c_ppm = np.asarray(t_min, float), np.asarray(c_ppm, float)
    sel = (c_ppm <= hi) & (c_ppm >= lo)
    if sel.sum() < 5:
        raise ValueError("fewer than 5 points between 200 and 20,000 ppm")
    slope, icpt = np.polyfit(t_min[sel], np.log(c_ppm[sel] - cin), 1)
    qa = q / 1e3 * purge.ACT_PER_STD
    eps = -slope * v / qa
    tail = c_ppm[t_min >= t_min.max() - 5.0]
    return dict(eps=float(eps), rate_per_min=float(-slope), n_points=int(sel.sum()),
                t500_min=float(np.interp(-500, -c_ppm, t_min)) if c_ppm.min() <= 500 else None,
                t100_min=float(np.interp(-100, -c_ppm, t_min)) if c_ppm.min() <= 100 else None,
                last5min_median_ppm=float(np.median(tail)),
                pass_P1=bool(eps >= EPS_PASS))


def self_test(rng):
    t = np.arange(0, 60.01, 0.25)
    true_eps = 0.82
    c = curve_well_mixed(t, true_eps) * np.exp(rng.normal(0, 0.03, t.size))  # 3 % analyzer noise
    c = np.minimum(c, 25000.0)  # a ppm analyzer that saturates at 25,000 ppm
    f = fit_log(t, c)
    return dict(true_eps=true_eps, fitted_eps=f["eps"], error_pct=100 * (f["eps"] / true_eps - 1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fit", help="measured log CSV with columns t_min,o2_ppm")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.fit:
        rows = list(csv.DictReader(open(a.fit)))
        t = [float(r["t_min"]) for r in rows]
        c = [float(r["o2_ppm"]) for r in rows]
        q = float(rows[0].get("flow_lpm") or Q)
        print(json.dumps(fit_log(t, c, q=q), indent=1))
        return 0

    t = np.linspace(0, 90, 1801)
    cases = {
        "well mixed, eps 1.5 (bottom fill)": curve_well_mixed(t, 1.5),
        "well mixed, eps 1.0": curve_well_mixed(t, 1.0),
        "pass line, eps 0.7": curve_well_mixed(t, EPS_PASS),
        "two-zone, 15 % dead volume at 5 % exchange": curve_two_zone(t),
    }
    res = dict(volume_m3=V, purge_flow_std_lpm=Q, process_flow_std_lpm=Q_PROC, argon_o2_ppm=CIN,
               times_min={}, argon_std_m3={}, pass_lines={}, leak_down={}, steady_with_door_gap={})
    for eps in (0.5, 0.7, 1.0, 1.5):
        for target in (500.0, 100.0, 50.0):
            r = purge.well_mixed(V, Q, target, CIN, eps)
            res["times_min"][f"eps{eps}|{target:.0f}ppm"] = round(r["minutes"], 1)
            res["argon_std_m3"][f"eps{eps}|{target:.0f}ppm"] = round(r["argon_std_m3"], 2)
    for target in (500.0, 100.0):
        r = purge.two_zone(V, Q, target, CIN, 0.15, 0.05)
        res["times_min"][f"two-zone|{target:.0f}ppm"] = round(r["minutes"], 1)
    res["pass_lines"] = dict(
        P1=f"fitted eps >= {EPS_PASS} at {Q:.0f} L/min: 500 ppm by {t_to(500, EPS_PASS):.0f} min, "
           f"100 ppm by {t_to(100, EPS_PASS):.0f} min",
        P2=f"floor below 50 ppm at {Q_PROC:.0f} L/min process flow, held 30 min",
        P3="at least +3 Pa at the top of the chamber at the process flow",
        P4=f"leak-down half-life from +{DP_TEST:.0f} Pa at least {T_HALF_PASS_S:.0f} s "
           f"(equivalent door gap <= {gap_for_half_life(T_HALF_PASS_S) * 1e3:.3f} mm)")
    for h in (0.02e-3, 0.05e-3, 0.08e-3, 0.1e-3, 0.2e-3, 0.5e-3):
        res["leak_down"][f"gap {h * 1e3:.2f} mm"] = round(leak_half_life_s(h), 2)
        for dp in (1.0, 3.0, 10.0):
            res["steady_with_door_gap"][f"gap {h * 1e3:.2f} mm, +{dp:.0f} Pa"] = round(
                purge.chamber_o2_with_gap(h, dp, Q_PROC, CIN), 1)
    res["self_test"] = self_test(np.random.default_rng(523))

    with open(os.path.join(OUT, "purge_curve.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    with open(os.path.join(OUT, "purge_curve.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_min"] + list(cases))
        for i in range(0, t.size, 20):  # every 1 min
            w.writerow([f"{t[i]:.1f}"] + [f"{cases[k][i]:.1f}" for k in cases])

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # reference palette (dataviz skill): categorical slots 1-3 for the three model curves, text inks for the
    # threshold and labels, a recessive grid
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    series = [("well mixed, eps 1.5 (bottom fill)", "#257de0", "bottom fill, eps 1.5"),
              ("well mixed, eps 1.0", "#f47230", "well mixed, eps 1.0"),
              ("two-zone, 15 % dead volume at 5 % exchange", "#00b894", "15 % dead pocket")]
    fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=130)
    label_at = {"bottom fill, eps 1.5": 11.0, "well mixed, eps 1.0": 25.5, "15 % dead pocket": 62.0}
    for k, col, short in series:
        ax.semilogy(t, cases[k], "-", color=col, lw=2, label=k)
        i = int(np.searchsorted(t, label_at[short]))
        ax.annotate(short, (t[i], cases[k][i]), textcoords="offset points", xytext=(6, 3), fontsize=7.5, color=ink)
    ax.semilogy(t, cases["pass line, eps 0.7"], "--", color=ink2, lw=1.6, label="pass line P1, eps 0.7")
    for lvl, lab in ((500, "CuNi limit, 500 ppm"), (100, "NAB limit, 100 ppm"), (50, "P2 floor, 50 ppm")):
        ax.axhline(lvl, color=ink2, lw=0.7)
        ax.text(1, lvl * 1.1, lab, ha="left", va="bottom", fontsize=7.5, color=ink2)
    for target in (500, 100):
        tt = t_to(target, EPS_PASS)
        ax.plot([tt], [target], "o", ms=6, color=ink2, mec="white", mew=1.5)
        ax.annotate(f"P1: by {tt:.0f} min", (tt, target), textcoords="offset points", xytext=(7, 4), fontsize=7.5,
                    color=ink)
    ax.set_xlim(0, 90)
    ax.set_ylim(10, 3e5)
    ax.set_xlabel("time from the start of the purge (min)", color=ink)
    ax.set_ylabel("chamber O2 (ppm)", color=ink)
    ax.set_title(f"Expected purge of the {V:.3f} m³ box at {Q:.0f} L/min argon (models) and the pass line",
                 fontsize=9, color=ink)
    ax.grid(True, which="major", color=grid, lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(ink2)
    ax.tick_params(colors=ink2, labelsize=8)
    ax.legend(fontsize=7.5, loc="upper right", frameon=False)
    fig.savefig(os.path.join(OUT, "purge_curve.png"), bbox_inches="tight")
    print(json.dumps({k: res[k] for k in ("times_min", "pass_lines", "leak_down", "self_test")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
