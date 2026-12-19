#!/usr/bin/env python3
"""analyze.py: the BYU recoater bench tests (T0-T3) from the CSVs in data/, to a markdown report with PASS/FAIL per
mark and charts. Python 3 with numpy and matplotlib only.

    python analyze.py                          # data/ -> report/report.md + report/*.png
    python analyze.py example/data example     # the synthetic example

Reads whichever of these exist (formats in the README, section "Data"): runs.csv, t0_floor.csv, t1_blade.csv,
t1b_arm.csv, t2_endurance.csv, t3_purge.csv, t3_seal.csv. Rows starting with # are skipped. Nothing is fitted or subtracted from
the T1 readings except each point's own mean (and the master, for heights between sessions).
"""
from __future__ import annotations

import csv
import math
import os
import sys
from collections import OrderedDict

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# ---- pass marks (README; the brief of Dec 18) ----
T0_SIGMA = 0.5            # um, the indicator's own scatter
T1_SIGMA = 1.5            # um, at each point
T1_DEV = 5.0              # um, every stroke within this of the point's mean
T1_GOAL = 3.0             # um, the goal (reported, not a pass mark)
T1_DRIFT = 2.0            # um, mean of the last five minus the first five
T1_STRAIGHT_FLAG = 30.0   # um, straightness is recorded and flagged above this
T1B_RELEASE = (2.0, 20.0)  # N at the blade, along x: 5 x the powder's 0.4 N drag, under the 20 N crash limit (model 2.5-4.2)
T1B_TIP_MIN = 2.0         # N pulled down at the blade before the back ball lifts (model 3.3-3.6 N)
T1B_VIB = 5.0             # um, the blade's move over 30 s of the hopper's vibration motor
T1B_RESEAT = 5.0          # um, every re-seat within this of the re-seats' mean
T1B_STIFF_FLAG = 25.0     # um/N at the blade, flagged above (model about 12 for the BYU T3 arm); recorded, not a mark
T2_STROKES = 3000
T2_HOME_MM = 0.10         # the home edge stays within this of the first homing (the switch alone: ~0.05 mm)
T2_CURRENT_RISE = 0.20    # last 100 strokes' median spread current over the first 100's
T2_SHIFT = 5.0            # um, each T1 point's height after T2 minus before
T1_POINTS = ("L", "C", "R", "E1", "E2")   # every T1 run covers these, T1_N strokes each (T1b's dosing runs: C only)
T1_N = 20
T3_ADD_MIN, T3_RATIO = 1.0, 1.3        # B's time to 1000 ppm <= A's + 1 min and <= 1.3 x A's
T3_FLOOR_ADD, T3_FLOOR_MAX = 50.0, 500.0
T3_HOLD_RATIO = 1.5
T3_SLOPE_FLOOR = 1.0      # ppm/min: a slower rise counts as none (estimate; 30 ppm over the 30 min hold)
RH_TOL = 0.25             # %RH an SHT45 can tell apart (about 3 x its repeatability; estimate)
FROST_TOL = 2.0           # C of frost point for a trace hygrometer (estimate)
SEAL_MAX = 0.02           # mbar L/s added by the turning seal (proposed; README T3 seal check)
P_ROOM_MBAR = 856.0       # Provo (fast_track.P_PROVO_KPA 85.6 kPa)

# chart styling: the dataviz skill's reference palette (validated, first three slots all-pairs) and chrome
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]
INK, INK2, GRID, AXIS, BAND, CRIT = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#eeeeee", "#dc3c3d"
plt.rcParams.update({"font.family": "sans-serif", "font.size": 8.5, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.5, "axes.spines.top": False, "axes.spines.right": False,
                     "legend.frameon": False, "text.color": INK, "axes.titlesize": 9, "axes.titlecolor": INK})


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        lines = [ln for ln in f if ln.strip() and not ln.lstrip().startswith("#")]
    rows = list(csv.DictReader(lines))
    for r in rows:                      # a hand-typed "BYU" or " byu" is still the BYU stage
        if r.get("stage") is not None:
            r["stage"] = r["stage"].strip().lower()
    return rows


def pf(ok):
    return "n/a" if ok is None else ("PASS" if ok else "**FAIL**")


def fmt(v, nd=2):
    return "-" if v is None or (isinstance(v, float) and math.isnan(v)) else ("%.*f" % (nd, v))


def groups(rows, *keys):
    out = OrderedDict()
    for r in rows:
        out.setdefault(tuple(r.get(k, "") for k in keys), []).append(r)
    return out


# ------------------------------------------------------------------------------------------------ T0 and T1
def t0_floor(rows, runs):
    """sigma of the still-target reads. The floor used to correct T1 is at least resolution / sqrt(12): a 1 um
    indicator that shows the same digit 20 times has a floor of 0.29 um, not 0."""
    res = []
    for (stage, run), rs in groups(rows, "stage", "run").items():
        tests = {(r.get("test") or "").strip().upper() for r in rs}
        tests.add((runs.get(run, {}).get("test") or "").strip().upper())
        if "T0B" in tests or "t0b" in (run.lower()[:3], run.lower()[-3:]):
            continue                    # T0b is a diagnostic (the indicator on the stage's stand), not the floor
        x = np.array([v for v in (num(r["reading_um"]) for r in rs) if v is not None])
        if len(x) < 2:
            continue
        s = float(np.std(x, ddof=1))
        res_um = num(runs.get(run, {}).get("resolution_um")) or 0.0
        q = res_um / math.sqrt(12)
        # a 1 um indicator whose reads split between two digits shows sigma ~0.51 however good it is, so for it the
        # mark is "every read on two adjacent digits" (range <= one count)
        two = res_um >= 1.0 and float(np.ptp(x)) <= res_um + 1e-6       # 12.70 / 13.97 is 1.27, not 1.2700000000000014
        res.append(dict(stage=stage, run=run, n=len(x), mean=float(x.mean()), sigma=s, rng=float(np.ptp(x)),
                        used=max(s, q), two=two, ok=s <= T0_SIGMA or two))
    return res


def floor_for(run, runs, t0):
    """The T0 scatter to correct a T1 run with: the T0 runs with the same indicator (runs.csv), else all of them."""
    ind = runs.get(run, {}).get("indicator", "")
    pick = [r for r in t0 if ind and runs.get(r["run"], {}).get("indicator", "") == ind] or t0
    return math.sqrt(sum(r["used"] ** 2 for r in pick) / len(pick)) if pick else None


def t1_points(rows, runs, t0):
    """Per (stage, run, point): the marks. Heights (target mean minus master mean) where masters were read."""
    out = OrderedDict()
    for (stage, run), rs in groups(rows, "stage", "run").items():
        flo = floor_for(run, runs, t0)
        pts = OrderedDict()
        for (p,), prs in groups(rs, "point").items():
            tg = sorted((r for r in prs if r.get("kind", "target") == "target" and num(r["reading_um"]) is not None),
                        key=lambda r: num(r["stroke"]))
            if len(tg) < 2:
                continue
            x = np.array([num(r["reading_um"]) for r in tg])
            ms = [r for r in prs if r.get("kind") == "master" and num(r["reading_um"]) is not None]
            mb = [num(r["reading_um"]) for r in ms if num(r["stroke"]) == 0]
            ma = [num(r["reading_um"]) for r in ms if (num(r["stroke"]) or 0) > 0]
            m = x.mean()
            dev = x - m
            s = float(np.std(x, ddof=1))
            k = min(5, len(x) // 2)
            drift = float(x[-k:].mean() - x[:k].mean())
            mdrift = (np.mean(ma) - np.mean(mb)) if mb and ma else None
            master = np.mean(mb + ma) if (mb or ma) else None
            pts[p] = dict(n=len(x), mean=float(m), sigma=s, sigma_c=None if flo is None else math.sqrt(max(s * s - flo * flo, 0)),
                          rng=float(np.ptp(x)), maxdev=float(np.abs(dev).max()), drift=drift, mdrift=mdrift,
                          height=None if master is None else float(m - master), strokes=[num(r["stroke"]) for r in tg],
                          dev=dev, ok_sigma=s <= T1_SIGMA, ok_dev=float(np.abs(dev).max()) <= T1_DEV,
                          goal=float(np.abs(dev).max()) <= T1_GOAL, ok_drift=abs(drift) <= T1_DRIFT)
        if pts:
            out[(stage, run)] = dict(points=pts, floor=flo)
    for (stage, run), d in out.items():
        P = d["points"]
        need = ("C",) if "dose" in run else T1_POINTS
        d["missing"] = [q for q in need if q not in P or P[q]["n"] < T1_N]
        d["ok"] = all(p["ok_sigma"] and p["ok_dev"] and p["ok_drift"] for p in P.values()) and not d["missing"]
        d["straight"], d["straight_note"] = None, ""
        if all(q in P for q in "LCR"):
            use = "height" if all(P[q]["height"] is not None for q in "LCR") else "mean"
            h = {q: P[q][use] for q in "LCR"}
            d["straight"] = h["C"] - (h["L"] + h["R"]) / 2           # the line through x = -45 and +45, at x = 0
            d["straight_note"] = "" if use == "height" else "no masters: includes the indicator's re-seating"
        d["roll"] = (P["E2"]["height"] - P["E1"]["height"]) if all(
            q in P and P[q]["height"] is not None for q in ("E1", "E2")) else None
    return out


def t1_shifts(t1, runs):
    """Runs with a baseline in runs.csv (the T1 repeat after T2, and T1b's bench check after 3,000 doses): each
    point's height change."""
    res = []
    for (stage, run), d in t1.items():
        base = runs.get(run, {}).get("baseline", "")
        b = next((v for (s2, r2), v in t1.items() if r2 == base), None)
        if not base or b is None:
            continue
        for p, q in d["points"].items():
            if p not in b["points"]:
                continue
            q0 = b["points"][p]
            useh = q["height"] is not None and q0["height"] is not None
            delta = (q["height"] - q0["height"]) if useh else (q["mean"] - q0["mean"])
            res.append(dict(run=run, base=base, point=p, delta=delta,
                            by="master" if useh else "raw means: no master, so not comparable",
                            ok=(abs(delta) <= T2_SHIFT) if useh else None))
    return res


# ------------------------------------------------------------------------------------------------------- T2
def t1b_summary(rows):
    """T1b, the arm and the breakaway: per stage and run, the stiffness at the blade (um/N, least squares over the
    loads), the release forces along +x and -x, the tipping force, the vibration check and the re-seats."""
    res = []
    for (stage, run), rs in groups(rows, "stage", "run").items():
        by = lambda c: [r for r in rs if (r.get("check") or "").strip() == c]
        d = dict(stage=stage, run=run)
        st = [(num(r["load_n"]), num(r["reading_um"])) for r in by("stiffness")]
        st = [(f, h) for f, h in st if f is not None and h is not None]
        d["stiff"] = None
        if len(st) >= 3 and len({f for f, _ in st}) >= 2:
            f, h = np.array(st).T
            d["stiff"] = abs(float(np.polyfit(f, h, 1)[0]))
        rel = [num(r["load_n"]) for c in ("release+x", "release-x") for r in by(c)]
        rel = [v for v in rel if v is not None]
        d["release"] = rel
        d["ok_release"] = (all(T1B_RELEASE[0] <= v <= T1B_RELEASE[1] for v in rel)) if rel else None
        tip = [num(r["load_n"]) for r in by("tip")]
        tip = [v for v in tip if v is not None]
        d["tip"] = min(tip) if tip else None
        d["ok_tip"] = (d["tip"] >= T1B_TIP_MIN) if tip else None
        vib = []
        for (trial,), vs in groups(by("vibration"), "trial").items():
            b = [num(r["reading_um"]) for r in vs if r.get("kind") == "before"]
            a = [num(r["reading_um"]) for r in vs if r.get("kind") == "after"]
            if b and a and None not in b + a:
                vib.append(float(np.mean(a) - np.mean(b)))
        d["vib"] = vib
        d["ok_vib"] = all(abs(v) <= T1B_VIB for v in vib) if vib else None
        rs_ = [num(r["reading_um"]) for r in by("reseat")]
        rs_ = [v for v in rs_ if v is not None]
        d["reseat_n"] = len(rs_)
        d["reseat_dev"] = float(np.max(np.abs(np.array(rs_) - np.mean(rs_)))) if len(rs_) >= 2 else None
        d["reseat_sigma"] = float(np.std(rs_, ddof=1)) if len(rs_) >= 2 else None
        d["ok_reseat"] = (d["reseat_dev"] <= T1B_RESEAT) if d["reseat_dev"] is not None else None
        marks = [d[k] for k in ("ok_release", "ok_tip", "ok_vib", "ok_reseat")]
        d["ok"] = None if all(m is None for m in marks) else all(m is not False for m in marks) and None not in marks
        res.append(d)
    return res


def t2_summary(rows):
    out = []
    for (stage, run), rs in groups(rows, "stage", "run").items():
        st = [r for r in rs if r["event"] == "stroke"]
        k = np.array([num(r["stroke"]) for r in st])
        isp = np.array([num(r["i_spread_A"]) if num(r["i_spread_A"]) is not None else np.nan for r in st])
        homes = [(num(r["stroke"]), num(r["home_edge_mm"])) for r in rs if r["event"] == "home"
                 and num(r["home_edge_mm"]) is not None]
        alarms = [r for r in rs if r["event"] == "alarm" or num(r.get("alarm")) == 1]
        done = int(np.nanmax(k)) if len(k) else 0
        first, last = isp[:100], isp[-100:]
        rise = None
        if np.isfinite(first).sum() >= 10 and np.isfinite(last).sum() >= 10:
            rise = float(np.nanmedian(last) / np.nanmedian(first) - 1)
        edge = max((abs(e) for _, e in homes), default=None)
        out.append(dict(stage=stage, run=run, done=done, alarms=len(alarms), alarm_notes=[r["notes"] for r in alarms],
                        edge=edge, rise=rise, k=k, isp=isp, homes=homes,
                        ok_done=done >= T2_STROKES, ok_alarm=len(alarms) == 0,
                        ok_edge=None if edge is None else edge <= T2_HOME_MM,
                        ok_rise=None if rise is None else rise <= T2_CURRENT_RISE))
    return out


# ------------------------------------------------------------------------------------------------------- T3
def h2o_ppmv(rh, t_c, p_gauge, frost):
    """Water by volume: from a hygrometer's frost point, or an RH sensor's RH and temperature (Magnus)."""
    p = P_ROOM_MBAR + (p_gauge or 0.0)
    if frost is not None:
        e = 6.112 * math.exp(22.46 * frost / (272.62 + frost))          # over ice, hPa
    elif rh is not None and t_c is not None:
        e = rh / 100 * 6.112 * math.exp(17.62 * t_c / (243.12 + t_c))   # over water, hPa
    else:
        return None
    return e / p * 1e6


def last_cross(t, y, thr):
    """The time after which y stays below thr (the cell may start low, so the first crossing can be false)."""
    if len(y) == 0 or y[-1] >= thr:
        return None
    above = np.where(y >= thr)[0]
    if len(above) == 0:
        return None
    i = above[-1]
    y0, y1 = math.log(max(y[i], 1e-3)), math.log(max(y[i + 1], 1e-3))
    f = 0.0 if y0 == y1 else (y0 - math.log(thr)) / (y0 - y1)
    return float(t[i] + f * (t[i + 1] - t[i]))


def slope(t, y):
    ok = np.isfinite(y)
    if ok.sum() < 3:
        return None
    return float(np.polyfit(t[ok], y[ok], 1)[0])


def t3_summary(rows):
    res = OrderedDict()
    for (stage, run), rs in groups(rows, "stage", "run").items():
        t = np.array([num(r["t_s"]) for r in rs]) / 60.0
        o2 = np.array([num(r["o2_ppm"]) if num(r["o2_ppm"]) is not None else np.nan for r in rs])
        ph = np.array([r["phase"] for r in rs])
        p = np.array([num(r["p_mbar"]) if num(r["p_mbar"]) is not None else np.nan for r in rs])
        h = np.array([h2o_ppmv(num(r["rh_pct"]), num(r["gas_C"]), num(r["p_mbar"]), num(r["frost_C"])) or np.nan
                      for r in rs])
        pu, idl, ho = ph == "purge", ph == "idle", ph == "hold"
        tp, op = t[pu], o2[pu]
        ok = np.isfinite(op)
        d = dict(stage=stage, run=run, t=t, o2=o2, p=p, h=h, ph=ph,
                 t1000=last_cross(tp[ok], op[ok], 1000.0), t100=last_cross(tp[ok], op[ok], 100.0))
        d["t_purge_end"] = float(tp.max()) if pu.any() else None
        end = pu & (t >= tp.max() - 1.0) if pu.any() else pu
        d["h2o_end"] = float(np.nanmean(h[end])) if end.any() and np.isfinite(h[end]).any() else None
        d["frost"] = any(num(r["frost_C"]) is not None for r in rs)
        d["gas_C"] = np.nanmean([num(r["gas_C"]) for r in rs if num(r["gas_C"]) is not None] or [np.nan])
        if idl.any():
            w = idl & (t >= t[idl].max() - 5.0)
            d["floor"], d["floor_slope"] = float(np.nanmean(o2[w])), slope(t[w], o2[w])
        else:
            d["floor"] = d["floor_slope"] = None
        if ho.any():
            d["hold_slope"], d["p_slope"] = slope(t[ho], o2[ho]), slope(t[ho], p[ho])
            d["p_start"], d["p_end"] = float(p[ho][0]), float(p[ho][-1])
        else:
            d["hold_slope"] = d["p_slope"] = d["p_start"] = d["p_end"] = None
        res[run] = d
    return res


def t3_marks(t3):
    a = t3.get("A")
    marks = []
    if a is None:
        return marks
    for run, b in t3.items():
        if run == "A":
            continue
        m = OrderedDict()
        if a["t1000"] and b["t1000"]:
            m["time to 1000 ppm <= A + %g min and <= %g x A" % (T3_ADD_MIN, T3_RATIO)] = (
                "%.2f vs %.2f min" % (b["t1000"], a["t1000"]),
                b["t1000"] <= a["t1000"] + T3_ADD_MIN and b["t1000"] <= T3_RATIO * a["t1000"])
        elif a["t1000"]:
            m["time to 1000 ppm"] = ("B never reached it, or its sensor missed it", False)
        else:
            m["time to 1000 ppm"] = ("A's crossing not seen (open the trace cell by 2.0 min); rerun A", False)
        k = "idle floor <= A + %g ppm and < %g ppm" % (T3_FLOOR_ADD, T3_FLOOR_MAX)
        if a["floor"] is not None and b["floor"] is not None:
            m[k] = ("%.0f vs %.0f ppm" % (b["floor"], a["floor"]),
                    b["floor"] <= a["floor"] + T3_FLOOR_ADD and b["floor"] < T3_FLOOR_MAX)
        else:
            m[k] = ("missing: no idle data for %s" % ("A" if a["floor"] is None else run), False)
        k = "hold O2 rise <= %g x A (A taken as at least %g ppm/min)" % (T3_HOLD_RATIO, T3_SLOPE_FLOOR)
        if a["hold_slope"] is not None and b["hold_slope"] is not None:
            ref = max(a["hold_slope"], T3_SLOPE_FLOOR)
            m[k] = ("%.2f vs %.2f ppm/min" % (b["hold_slope"], a["hold_slope"]), b["hold_slope"] <= T3_HOLD_RATIO * ref)
        else:
            m[k] = ("missing: no hold data for %s" % ("A" if a["hold_slope"] is None else run), False)
        tc = min(a["t_purge_end"] or 0, b["t_purge_end"] or 0)
        ha, hb = h2o_at(a, tc), h2o_at(b, tc)
        if ha is not None and hb is not None:
            if b["frost"]:
                tol = h2o_ppmv(None, None, 0, frost_of(ha * P_ROOM_MBAR / 1e6) + FROST_TOL) - ha
                lab = "%g C of frost point" % FROST_TOL
            else:
                tol = h2o_ppmv(RH_TOL, b["gas_C"], 0, None)
                lab = "%g %%RH" % RH_TOL
            m["water at %.1f min (the shorter purge's end) <= A + %s (%.0f ppmv)" % (tc, lab, tol)] = (
                "%.0f vs %.0f ppmv" % (hb, ha), hb <= ha + tol)
        else:
            m["water at the end of the purge"] = ("missing: no humidity data", False)
        marks.append((run, b["stage"], m))
    return marks


def h2o_at(d, tc):
    """Mean water over the minute before tc (min from argon on), in the purge."""
    w = (d["ph"] == "purge") & (d["t"] <= tc) & (d["t"] >= tc - 1.0)
    return float(np.nanmean(d["h"][w])) if w.any() and np.isfinite(d["h"][w]).any() else None


def frost_of(e_hpa):
    x = math.log(e_hpa / 6.112)
    return 272.62 * x / (22.46 - x)


def seal_summary(rows):
    res = []
    for (run,), rs in groups(rows, "run").items():
        t = np.array([num(r["t_s"]) for r in rs])
        p = np.array([num(r["p_mbar"]) for r in rs])
        v = num(rs[0]["pot_volume_L"])
        rpm = num(rs[0]["shaft_rpm"]) or 0.0
        sl = slope(t, p)
        res.append(dict(run=run, rpm=rpm, vol=v, slope=sl, leak=None if sl is None or v is None else -sl * v, t=t, p=p))
    blank = next((r["leak"] for r in res if r["run"].lower().startswith("blank")), 0.0) or 0.0
    for r in res:
        r["ok"] = None if r["rpm"] <= 0 or r["leak"] is None else (r["leak"] - blank) <= SEAL_MAX
    return res


# --------------------------------------------------------------------------------------------------- charts
def chart_t1(t1, path, banner):
    pts = [p for p in ("L", "C", "R", "E1", "E2") if any(p in d["points"] for d in t1.values())]
    fig, axs = plt.subplots(1, len(pts), figsize=(2.3 * len(pts) + 0.6, 2.9), sharey=True, squeeze=False)
    runs = list(t1.keys())
    for j, p in enumerate(pts):
        ax = axs[0][j]
        ax.axhspan(-T1_DEV, T1_DEV, color=BAND, zorder=0, lw=0)
        for y in (-T1_GOAL, T1_GOAL):
            ax.axhline(y, color=AXIS, lw=0.8, ls=(0, (3, 3)), zorder=1)
        for i, key in enumerate(runs):
            q = t1[key]["points"].get(p)
            if q is None:
                continue
            ax.plot(q["strokes"], q["dev"], color=SERIES[i % 4], lw=1.0, marker="o", ms=3.2, zorder=3,
                    label="%s %s" % key, mec="white", mew=0.5)
            bad = np.abs(q["dev"]) > T1_DEV
            if bad.any():
                ax.plot(np.array(q["strokes"])[bad], q["dev"][bad], "x", color=CRIT, ms=7, mew=1.6, zorder=4)
        ax.set_title({"L": "L (x -45 mm)", "C": "C (x 0)", "R": "R (x +45 mm)", "E1": "E1 (x 0, blade end 1)",
                      "E2": "E2 (x 0, blade end 2)"}.get(p, p), loc="left")
        ax.set_xlabel("stroke")
        if j == 0:
            ax.set_ylabel("reading minus the point's mean (um)")
    lim = max(T1_DEV + 1.5, max((np.abs(q["dev"]).max() for d in t1.values() for q in d["points"].values()),
                                default=0) + 1)
    axs[0][0].set_ylim(-lim, lim)
    h, lab = axs[0][0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=min(4, len(lab)), bbox_to_anchor=(0.5, 1.0))
    fig.text(0.01, 0.01, "gray band: the +-%g um pass mark; dashed: the +-%g um goal; red x: a stroke outside the band"
             % (T1_DEV, T1_GOAL) + ("   |   " + banner if banner else ""), color=INK2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_t2(t2, path, banner):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True)
    for i, d in enumerate(t2):
        c = SERIES[i % 4]
        if d["homes"]:
            k, e = zip(*d["homes"])
            a1.plot(k, np.array(e) * 1000, color=c, lw=1.0, marker="o", ms=3.5, mec="white", mew=0.5, label=d["run"])
        a2.plot(d["k"], d["isp"], color=c, lw=0.6, label=d["run"])
        if np.isfinite(d["isp"][:100]).sum() >= 10:
            lim = np.nanmedian(d["isp"][:100]) * (1 + T2_CURRENT_RISE)
            a2.axhline(lim, color=AXIS, lw=0.8, ls=(0, (3, 3)))
            a2.annotate("first 100 strokes' median + %d %%" % (T2_CURRENT_RISE * 100), (d["k"][-1], lim),
                        ha="right", va="bottom", color=INK2, fontsize=7.5)
    a1.axhspan(-T2_HOME_MM * 1000, T2_HOME_MM * 1000, color=BAND, zorder=0, lw=0)
    a1.set_ylabel("home edge (um)")
    a1.set_title("Home switch edge in the first homing's frame (gray: the +-%g um mark)" % (T2_HOME_MM * 1000),
                 loc="left")
    a2.set_ylabel("spread stroke, 48 V current (A)")
    a2.set_xlabel("stroke")
    a2.set_title("Supply current, mean over each spread stroke", loc="left")
    if len(t2) > 1:
        a1.legend(loc="upper left")
    if banner:
        fig.text(0.01, 0.005, banner, color=INK2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_t3(t3, path, banner):
    fig, axs = plt.subplots(3, 1, figsize=(7.2, 6.6), sharex=True)
    for i, (run, d) in enumerate(t3.items()):
        c = SERIES[i % 4]
        lab = "%s (%s)" % (run, d["stage"])
        ok = np.isfinite(d["o2"])
        axs[0].plot(d["t"][ok], d["o2"][ok], color=c, lw=1.0, label=lab)
        axs[0].annotate(run, (d["t"][ok][-1], d["o2"][ok][-1]), xytext=(4, 0), textcoords="offset points",
                        color=INK, fontsize=8, va="center")
        okh = np.isfinite(d["h"])
        if okh.any():
            axs[1].plot(d["t"][okh], d["h"][okh], color=c, lw=1.0, label=lab)
        okp = np.isfinite(d["p"])
        axs[2].plot(d["t"][okp], d["p"][okp], color=c, lw=1.0, label=lab)
    axs[0].set_yscale("log")
    for thr in (1000, 100):
        axs[0].axhline(thr, color=AXIS, lw=0.8, ls=(0, (3, 3)))
        axs[0].annotate("%d ppm" % thr, (0, thr), xytext=(2, 2), textcoords="offset points", color=INK2, fontsize=7.5)
    axs[0].set_ylabel("O2 (ppm, log)")
    axs[0].set_title("Trace O2 (G5) from the start of the purge", loc="left")
    axs[1].set_yscale("log")
    axs[1].set_ylabel("water (ppmv, log)")
    axs[1].set_title("Water in the exhaust (from RH and temperature, or a frost point)", loc="left")
    axs[2].set_ylabel("box (mbar gauge)")
    axs[2].set_xlabel("minutes from argon on (purge; idle at 5 L/min where the pressure steps down; hold from +10 mbar)")
    axs[0].legend(loc="upper right", ncol=len(t3))
    if banner:
        fig.text(0.01, 0.005, banner, color=INK2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_seal(seal, path, banner):
    fig, ax = plt.subplots(figsize=(5.2, 2.8))
    for i, d in enumerate(seal):
        ax.plot(d["t"] / 60, d["p"], color=SERIES[i % 4], lw=1.0, label="%s (%g rpm)" % (d["run"], d["rpm"]))
    ax.set_xlabel("minutes")
    ax.set_ylabel("pot (mbar gauge)")
    ax.set_title("Seal housing on the test pot: pressure decay", loc="left")
    ax.legend(loc="lower left")
    if banner:
        fig.text(0.01, 0.005, banner, color=INK2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


# --------------------------------------------------------------------------------------------------- report
def main(argv):
    data = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    out = argv[2] if len(argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "report")
    os.makedirs(out, exist_ok=True)
    R = {n: load(os.path.join(data, n + ".csv")) for n in
         ("runs", "t0_floor", "t1_blade", "t1b_arm", "t2_endurance", "t3_purge", "t3_seal")}
    runs = {r["run"]: r for r in R["runs"]}
    synthetic = any("SYNTHETIC" in (r.get("notes") or "") for rs in R.values() for r in rs)
    banner = "SYNTHETIC DATA: made up by example/make_example.py, not measured" if synthetic else ""
    L = ["# BYU recoater bench tests: report", ""]
    if synthetic:
        L += ["> **SYNTHETIC EXAMPLE.** Every number below comes from `example/make_example.py`'s made-up data. "
              "It shows the report's layout and marks. Nothing here was measured.", ""]
    L += ["Written by `analyze.py` from `%s`. Marks are the README's (draft of Dec 18, 2026)." %
          os.path.relpath(data, os.path.dirname(os.path.abspath(__file__))), ""]

    t0 = t0_floor(R["t0_floor"], runs)
    L += ["## T0: the indicator's floor", ""]
    if t0:
        L += ["| stage | run | n | sigma (um) | range (um) | floor used (um) | result |",
              "|---|---|---:|---:|---:|---:|---|"]
        L += ["| %s | %s | %d | %.2f | %.1f | %.2f | %s |" % (r["stage"], r["run"], r["n"], r["sigma"], r["rng"],
                                                            r["used"], pf(r["ok"])) for r in t0]
        L += ["", "Pass: sigma <= %g um, or, for a 1 um indicator, every read on two adjacent digits (%s). The floor "
              "used for T1 is the larger of sigma and the resolution over sqrt(12) (runs.csv resolution_um)." % (
                  T0_SIGMA, ", ".join("%s: %s" % (r["run"], "yes" if r["two"] else "no") for r in t0))]
    else:
        L += ["No T0 data yet."]
    L += [""]

    t1 = t1_points(R["t1_blade"], runs, t0)
    L += ["## T1: blade-height repeatability", ""]
    if t1:
        chart_t1(t1, os.path.join(out, "t1.png"), banner)
        L += ["![T1: each stroke's reading minus its point's mean](t1.png)", ""]
        for (stage, run), d in t1.items():
            meta = runs.get(run, {})
            sp, rt = meta.get("spread_mm_s") or "", meta.get("return_mm_s") or ""
            how = "%s/%s mm/s" % (sp, rt) if sp or rt else "no stage moves"
            L += ["### %s, run %s (%s; floor %s um)" % (stage, run, how, fmt(d["floor"])), ""]
            L += ["| point | n | height | sigma | sigma, floor removed | range | max dev | last 5 - first 5 | master drift "
                  "| sigma <= %g | all within +-%g | goal +-%g | drift <= %g |" % (T1_SIGMA, T1_DEV, T1_GOAL, T1_DRIFT),
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|"]
            for p, q in d["points"].items():
                L += ["| %s | %d | %.1f | %.2f | %s | %.1f | %.1f | %+.1f | %s | %s | %s | %s | %s |" % (
                    p, q["n"], q["mean"] if q["height"] is None else q["height"], q["sigma"], fmt(q["sigma_c"]),
                    q["rng"], q["maxdev"], q["drift"],
                    fmt(q["mdrift"], 1), pf(q["ok_sigma"]), pf(q["ok_dev"]), "met" if q["goal"] else "not met",
                    pf(q["ok_drift"]) + (" (the master drifted too)" if not q["ok_drift"] and q["mdrift"] is not None
                                         and abs(q["drift"] - q["mdrift"]) <= T1_DRIFT else ""))]
            s = d["straight"]
            L += ["", "- **Run verdict: %s** (every point's sigma, deviation and drift marks, and every point run: %s, "
                  "%d strokes each). Height is the target's mean minus the master's (the raw mean where no master "
                  "was read), in um." % (pf(d["ok"]), "C" if "dose" in run else ", ".join(T1_POINTS), T1_N)]
            if d["missing"]:
                L += ["- **Missing or short:** %s. A point redone in a later run under the same speeds replaces this "
                      "one in the decision sheet." % ", ".join(d["missing"])]
            if s is not None:
                L += ["- Straightness (point C against the line through L and R): %+.1f um%s%s. Recorded, not a mark."
                      % (s, " **FLAG: over %g um**" % T1_STRAIGHT_FLAG if abs(s) > T1_STRAIGHT_FLAG else "",
                         "; " + d["straight_note"] if d["straight_note"] else "")]
            if d["roll"] is not None:
                L += ["- Roll check: blade end E2 minus E1, %+.1f um (master-referenced). Recorded." % d["roll"]]
            L += [""]
    else:
        L += ["No T1 data yet.", ""]

    t1b = t1b_summary(R["t1b_arm"])
    L += ["## T1b: the arm and the breakaway", ""]
    if t1b:
        L += ["| stage | run | stiffness at the blade (um/N) | release along x (N) | tip (N) | vibration move (um) | "
              "re-seats: n, max dev, sigma (um) | release %g-%g N | tip >= %g N | vibration <= %g um | re-seat <= +-%g um |"
              % (T1B_RELEASE[0], T1B_RELEASE[1], T1B_TIP_MIN, T1B_VIB, T1B_RESEAT),
              "|---|---|---:|---|---:|---|---|---|---|---|---|"]
        for d in t1b:
            stiff = "-" if d["stiff"] is None else "%.1f%s" % (d["stiff"], " **FLAG**" if d["stiff"] > T1B_STIFF_FLAG else "")
            rel = "-" if not d["release"] else "%.1f-%.1f (%d pulls)" % (min(d["release"]), max(d["release"]),
                                                                       len(d["release"]))
            vib = "-" if not d["vib"] else "%+.1f to %+.1f (%d runs)" % (min(d["vib"]), max(d["vib"]), len(d["vib"]))
            rsd = "-" if d["reseat_dev"] is None else "%d, %.1f, %.2f" % (d["reseat_n"], d["reseat_dev"], d["reseat_sigma"])
            yn_ = lambda v: "not run" if v is None else pf(v)
            L += ["| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                d["stage"], d["run"], stiff, rel, fmt(d["tip"], 1), vib, rsd, yn_(d["ok_release"]), yn_(d["ok_tip"]),
                yn_(d["ok_vib"]), yn_(d["ok_reseat"]))]
        L += ["", "- Stiffness is recorded, not a mark: flagged above %g um/N. Model: about 12 um/N for the BYU T3 arm "
              "and 10 for the Ø40's (out/arm_fe.md, with the seat); 16.8 and 11.0 for the hopper on the Zaber's upright "
              "with its carriage rigid (bed-recoater FE). The Zaber runs the stiffness check only." % T1B_STIFF_FLAG]
    else:
        L += ["No T1b data yet."]
    drs = [(r, d) for (st, r), d in t1.items() if st == "byu" and "dose" in r]
    L += ["", "**Dosing run** (T1 at point C with the vibrator's dose at the left park before each stroke, as in FT-1; "
          "the seat opens at every dose (model, out/seat_statics.md), so this measures how it comes back): "
          "T1's marks apply."]
    for r, d in drs:
        for pt, q in d["points"].items():
            L += ["- %s, point %s: sigma %.2f um, max dev %.1f um, drift %+.1f um: %s" % (
                r, pt, q["sigma"], q["maxdev"], q["drift"], pf(q["ok_sigma"] and q["ok_dev"] and q["ok_drift"]))]
    if not drs:
        L += ["- not run yet."]
    L += [""]

    sh = t1_shifts(t1, runs)
    t2 = t2_summary(R["t2_endurance"])
    L += ["## T2: endurance in powder (BYU stage)", ""]
    if t2:
        chart_t2(t2, os.path.join(out, "t2.png"), banner)
        L += ["![T2: home edge and stroke current](t2.png)", "",
              "| run | strokes | alarms | worst home edge (mm) | current rise | %d strokes | no alarm | edge <= %g mm "
              "| rise <= %d %% |" % (T2_STROKES, T2_HOME_MM, T2_CURRENT_RISE * 100),
              "|---|---:|---:|---:|---:|---|---|---|---|"]
        for d in t2:
            L += ["| %s | %d | %d | %s | %s | %s | %s | %s | %s |" % (
                d["run"], d["done"], d["alarms"], fmt(d["edge"], 3), "-" if d["rise"] is None else "%+.1f %%" %
                (100 * d["rise"]), pf(d["ok_done"]), pf(d["ok_alarm"]), pf(d["ok_edge"]), pf(d["ok_rise"]))]
            for n in d["alarm_notes"]:
                L += ["", "- alarm: %s" % n]
    else:
        L += ["No T2 data yet."]
    L += ["", "**Heights against a baseline** (T1 after T2, and T1b's bench check after 3,000 doses: each point's "
          "height against the run named as its baseline in runs.csv):", ""]
    if sh:
        L += ["| run | baseline | point | change (um) | by | <= %g um |" % T2_SHIFT, "|---|---|---|---:|---|---|"]
        L += ["| %s | %s | %s | %+.1f | %s | %s |" % (r["run"], r["base"], r["point"], r["delta"], r["by"], pf(r["ok"]))
              for r in sh]
    else:
        L += ["No T1 repeat with a baseline yet."]
    L += [""]

    t3 = t3_summary(R["t3_purge"])
    mk = t3_marks(t3)
    L += ["## T3: the box with the stage inside", ""]
    if t3:
        chart_t3(t3, os.path.join(out, "t3.png"), banner)
        L += ["![T3: O2, water and pressure through the purge, idle and hold](t3.png)", "",
              "| run | stage | to 1000 ppm (min) | to 100 ppm (min) | idle floor (ppm) | floor slope (ppm/min) | "
              "water, end of purge (ppmv) | hold O2 (ppm/min) | hold pressure (mbar/min) |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for run, d in t3.items():
            L += ["| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                run, d["stage"], fmt(d["t1000"]), fmt(d["t100"]) if d["t100"] else "not reached", fmt(d["floor"], 0),
                fmt(d["floor_slope"]), fmt(d["h2o_end"], 0), fmt(d["hold_slope"]), fmt(d["p_slope"], 3))]
        for run, stage, m in mk:
            L += ["", "**Run %s (%s) against A:**" % (run, stage), "", "| mark | value | result |", "|---|---|---|"]
            L += ["| %s | %s | %s |" % (k, v, pf(ok)) for k, (v, ok) in m.items()]
    else:
        L += ["No T3 data yet."]
    seal = seal_summary(R["t3_seal"])
    L += ["", "**Seal check on the bench pot** (proposed mark: the turning seal adds <= %g mbar L/s):" % SEAL_MAX, ""]
    if seal:
        chart_seal(seal, os.path.join(out, "seal.png"), banner)
        L += ["| run | shaft (rpm) | pot (L) | decay (mbar/min) | leak (mbar L/s) | result |", "|---|---:|---:|---:|---:|---|"]
        L += ["| %s | %g | %s | %s | %s | %s |" % (r["run"], r["rpm"], fmt(r["vol"]), fmt(
            None if r["slope"] is None else r["slope"] * 60, 3), fmt(r["leak"], 4), pf(r["ok"])) for r in seal]
        L += ["", "![Seal check](seal.png)"]
    else:
        L += ["No seal data yet."]
    L += [""]

    # the decision sheet
    dose = lambda r: "dose" in r.lower()    # T1b's dosing run: T1 at C with a dose before each stroke (byu-dose)
    order = {r: i for i, r in enumerate(runs)}          # runs.csv's row order: a later run redoes an earlier one

    def clean_t1(stage, speeds):
        """The clean T1 at each required spread speed, each point judged on the latest run (runs.csv order) that
        measured it with T1_N strokes, so a point redone in a later run replaces the first try. Per speed: (True if
        every point passes, False if any measured point fails, None if none fails but points are missing; missing)."""
        res = []
        for sp in speeds:
            pts = {}
            for (s_, r), d in sorted(t1.items(), key=lambda kv: order.get(kv[0][1], -1)):
                if s_ != stage or dose(r) or runs.get(r, {}).get("baseline"):
                    continue
                if num(runs.get(r, {}).get("spread_mm_s")) != sp:
                    continue
                for q, v in d["points"].items():
                    if v["n"] >= T1_N:
                        pts[q] = v
            bad = [q for q, v in pts.items() if not (v["ok_sigma"] and v["ok_dev"] and v["ok_drift"])]
            missing = [q for q in T1_POINTS if q not in pts]
            res.append((False if bad else (None if missing else True), missing))
        return res

    def t1_cell(res, speeds):
        if not res:
            return "not run"
        if any(st is False for st, _ in res):
            return pf(False)
        if all(st is True for st, _ in res):
            return pf(True)
        return "incomplete: " + "; ".join("%g mm/s %s" % (sp, " ".join(m) if m else "done")
                                           for sp, (st, m) in zip(speeds, res)) + " still to run"

    any_t1 = lambda stage: any(s_ == stage and not dose(r) and not runs.get(r, {}).get("baseline") for s_, r in t1)
    byu_t1 = clean_t1("byu", (40.0, 26.0)) if any_t1("byu") else []
    bench = lambda r: "bench" in r.lower()   # T1b's early seat check on the bench (byu-dose-bench, ...-3000)
    byu_dose = [d["ok"] for (s, r), d in t1.items() if s == "byu" and dose(r) and not bench(r)]   # on the stage
    zab_t1 = clean_t1("zaber", (26.0,)) if any_t1("zaber") else []
    byu_t2 = [d for d in t2 if d["stage"] == "byu"]
    t2_ok = bool(byu_t2) and all(d["ok_done"] and d["ok_alarm"] and d["ok_edge"] and d["ok_rise"] for d in byu_t2)
    def repeat_ok(pick):
        """The BYU runs with a baseline that pick() selects: None if there are none; else True only if each run and
        its baseline are complete within T1's marks and every point's height (master-referenced) moved <= T2_SHIFT."""
        rr = [r for (s, r) in t1 if s == "byu" and runs.get(r, {}).get("baseline") and pick(r)]
        if not rr:
            return None
        return all(t1[("byu", r)]["ok"] and t1.get(("byu", runs[r]["baseline"]), {}).get("ok")
                   and [x for x in sh if x["run"] == r] and all(x["ok"] for x in sh if x["run"] == r) for r in rr)

    post_ok = repeat_ok(lambda r: not bench(r))    # T1 after T2 (byu-40-postT2, baseline byu-40)
    bench_ok = repeat_ok(bench)                    # the bench seat after 3,000 doses (baseline byu-dose-bench)
    rep_ok = bool(post_ok) and bool(bench_ok)
    b3 = [m for run, stage, m in mk if stage == "byu"]
    t3_ok = bool(b3) and all(ok for m in b3 for _, ok in m.values())
    seal_oks = [r["ok"] for r in seal if r["ok"] is not None]   # a turning run without its shaft_rpm isn't a pass
    seal_ok = all(seal_oks) if seal_oks else None
    b1b = [d for d in t1b if d["stage"] == "byu"]
    t1b_ok = bool(b1b) and all(d["ok"] for d in b1b)
    zab_fail = any(st is False for st, _ in zab_t1)
    verdict = (bool(byu_t1) and all(st is True for st, _ in byu_t1) and t1b_ok and bool(byu_dose) and all(byu_dose)
               and t2_ok and rep_ok and t3_ok)
    yn = lambda v: "not run" if v is None else pf(v)
    L += ["## Decision sheet", "",
          "| test | BYU stage | Zaber X-LSM150A |", "|---|---|---|",
          "| T0 indicator floor | %s | (same indicator) |" % yn(all(r["ok"] for r in t0) if t0 else None),
          "| T1 blade height, clean (BYU at 40 and 26 mm/s, the Zaber at 26; every point, %d strokes) | %s | %s |" % (
              T1_N, t1_cell(byu_t1, (40.0, 26.0)), t1_cell(zab_t1, (26.0,))),
          "| T1b arm and breakaway (release, tip, vibration, re-seat) | %s | stiffness only |" % yn(
              t1b_ok if b1b else None),
          "| T1b dosing run: T1's marks at C with a dose before each stroke | %s | - |" % yn(
              all(byu_dose) if byu_dose else None),
          "| T2 endurance in powder | %s | not run (no powder on the Zaber) |" % yn(t2_ok if byu_t2 else None),
          "| T1 after T2: every point within T1's marks, heights moved <= %g um | %s | - |" % (T2_SHIFT, yn(post_ok)),
          "| T1b's bench seat: 20 doses within T1's marks before and after 3,000 more, moved <= %g um | %s | - |" % (
              T2_SHIFT, yn(bench_ok)),
          "| T3 purge, idle floor, hold, water (B against A) | %s | %s |" % (
              yn(t3_ok if b3 else None), yn(all(ok for run, st, m in mk if st == "zaber" for _, ok in m.values())
                                            if any(st == "zaber" for _, st, _m in mk) else None)),
          "| Seal check on the pot (proposed mark) | %s | - |" % yn(seal_ok), "",
          "**Rule:** return the Zaber only if the BYU stage passes T1, T1b, T2 (with T1 after it) and T3 by Tue Jan 19; "
          "open "
          "the eBay return by Wed Jan 20 (any return by Fri Jan 22; the window closes about Jan 29: read the date off the "
          "order). Otherwise "
          "keep the Zaber.", "",
          "**From these data: %s**" % (
              "the Zaber failed its own T1: open its return whatever the BYU result (README, decision sheet)."
              if zab_fail else
              "the BYU stage passes every gate: return the Zaber." if verdict else
              "the BYU stage has not passed every gate: keep the Zaber."), ""]
    if zab_fail:
        L += ["FT-1 then needs the BYU stage (route C's dates) or the X-LSM150B on a requisition.", ""]
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("\n".join(L))
    print("wrote", os.path.join(out, "report.md"))


if __name__ == "__main__":
    main(sys.argv)
