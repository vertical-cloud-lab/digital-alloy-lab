#!/usr/bin/env python3
"""A sloshing pool, in time, through the trip board's two levels (issue 514).

run_ripple_frozen.py maps the photodiode's reading (the tap, ghost floor included) over every whole-pool tilt out to
0.5 rad for the 27 push beads, and weights the map by a Gaussian tilt to give the share of time over each level. The
trip compares a filtered reading in time, so a share doesn't say how often it trips: a burst shorter than the filter
passes. README §5 used Rice's level-crossing rate for that. This script drives each map with a sloshing tilt in time
and runs the reading through the board's levels, so the false trips per hour come out directly:

- fast level: 50 % of output, unfiltered, or through a first-order RC of tau_f = 1, 2, 3, 5, 7 or 10 ms (the design: 10);
- slow level: 10 % of output through an RC of 50 ms (the board's first value), 100, 200 or 500 ms (the design: 500).

The slosh (estimates; no measurement of a copper DED pool's slosh was found): each tilt component is a damped
oscillator driven by white noise (an AR(2) process), resonant at f0 with a damping ratio of 0.2, Gaussian with variance
sigma^2/2 per axis, so the total RMS slope is sigma, as in run_ripple_frozen.py. f0 is 100 Hz for every sigma, and 50,
25 and 20 Hz at 0.1 and 0.2 rad (a 2.5-4 mm pool's capillary fundamental is about 20-85 Hz, README §5). The reading
at each instant is the map's, interpolated bilinearly between its 0.05 rad points. Two conventions for tilts past the
map (0.5 rad, 29°), on one tilt series: "edge", the map's edge value there (the design case, since a 29° whole-pool
tilt is a 1.4 mm rise across a 2.5 mm pool), and "over", 100 % of output there, as run_ripple_frozen.py counts them.
The case that sets the fast filter is rerun at damping ratios of 0.1 and 0.4, read at its nearest map point, and at
20-200 Hz.

Also given, in closed form: how long a smooth cat's eye takes to trip the fast level through each tau_f, and the energy
it puts into the core meanwhile, through the fast path and through the relay backup alone (the smallest cat's-eye
reading with the largest core load, README §5); and the smallest fiber-end hazard through each slow filter.

    python run_slosh_trip.py [--quick]          # about 30 min on two processes
    python run_slosh_trip.py --report           # rewrite out/slosh_trip.md from out/slosh_trip.json
Reads out/ripple_frozen{,_headC,_t15,_t15_headC}.json; writes out/slosh_trip.json and out/slosh_trip.md.
"""
from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.signal import lfilter, lfilter_zi

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
QUICK = "--quick" in sys.argv

P_W = 1000.0                      # the maps are at 1 kW
FAST, SLOW = 0.50 * P_W, 0.10 * P_W
TAU_SLOW = 0.5                    # s, the design's slow filter (49.9 kOhm x 10 uF, README §5)
TAU_SLOWS = [50e-3, 100e-3, 200e-3, 500e-3]   # s: the board's first value, and longer ones to compare
TAU_FAST = [0.0, 1e-3, 2e-3, 3e-3, 5e-3, 7e-3, 10e-3]
DT = 50e-6                        # s, 20 kHz: 200 samples a 100 Hz period, 20 a 1 ms burst
F0, ZETA = 100.0, 0.2             # Hz, damping ratio (estimates)
SIGMAS = [0.05, 0.1, 0.2]
T_ALL = 20.0 if QUICK else 600.0  # s of deposition simulated for every case
T_LONG = 60.0 if QUICK else 3600.0  # s for the worst cases and the sensitivity runs
CHUNK = 2_000_000                 # samples a chunk (100 s)
BURN = 2.5                        # s discarded at the start: 5 time constants of the 500 ms filter
MAPS = [("B", 10, "ripple_frozen.json"), ("C", 10, "ripple_frozen_headC.json"),
        ("B", 15, "ripple_frozen_t15.json"), ("C", 15, "ripple_frozen_t15_headC.json")]
# cat's eyes (README §5, out/monitor*.md): the smallest reading on each head, W at 1 kW, and the largest core load
# of any smooth cap through real lenses (Head B's worst cap, 117 W; README §2)
CATS_EYE_READING = {"B": 852.0, "C": 756.0}
CORE_W = 120.0                    # W: Head C's worst smooth cap through real lenses, 119 W (README §2)
FAST_PATH_S = 0.145e-3            # photodiode, comparator, latch and laser off (run_monitor.py's TIMING, estimate)
BACKUP_S = 11e-3                  # the relay backup after a level trips: safety relay 1, then the interlock (estimate)
SENSE_S = 45e-6                   # photodiode, amplifier, comparator and latch (run_monitor.py's TIMING, estimate)


def grid_of(case):
    """The case's map on a full 21 x 21 grid: points off the map's disk take the nearest map point's value."""
    pts = np.array(case["map_tx_ty_fiberend_core_tap"], dtype=float)
    g = np.round(np.arange(-0.5, 0.5 + 1e-9, 0.05), 3)
    n = len(g)
    G = np.full((n, n), np.nan)
    idx = np.rint((pts[:, :2] + 0.5) / 0.05).astype(int)
    G[idx[:, 0], idx[:, 1]] = pts[:, 4]
    missing = np.argwhere(np.isnan(G))
    for i, j in missing:
        d = (idx[:, 0] - i) ** 2 + (idx[:, 1] - j) ** 2
        G[i, j] = pts[np.argmin(d), 4]
    return G


def interp(G, tx, ty):
    """Bilinear interpolation of G (grid -0.5..0.5 step 0.05) at (tx, ty), clipped to the square."""
    u = np.clip((tx + 0.5) / 0.05, 0.0, 19.999999)
    v = np.clip((ty + 0.5) / 0.05, 0.0, 19.999999)
    i = u.astype(np.int64)
    j = v.astype(np.int64)
    fu = u - i
    fv = v - j
    return ((1 - fu) * (1 - fv) * G[i, j] + fu * (1 - fv) * G[i + 1, j]
            + (1 - fu) * fv * G[i, j + 1] + fu * fv * G[i + 1, j + 1])


def ar2(f0, zeta, dt):
    """AR(2) coefficients of a damped oscillator driven by white noise, and the noise gain for unit variance."""
    w0 = 2 * math.pi * f0
    r = math.exp(-zeta * w0 * dt)
    th = w0 * dt * math.sqrt(1 - zeta ** 2)
    a1, a2 = 2 * r * math.cos(th), -r * r
    var1 = (1 - a2) / ((1 + a2) * ((1 - a2) ** 2 - a1 ** 2))   # stationary variance for unit noise
    return a1, a2, 1.0 / math.sqrt(var1)


def rc(tau, dt):
    a = 1.0 - math.exp(-dt / tau)
    return np.array([a]), np.array([1.0, -(1.0 - a)])


def nearest(G, tx, ty):
    """The map's value at the nearest grid point (the cell weighting run_ripple_frozen.py uses)."""
    i = np.clip(np.rint((tx + 0.5) / 0.05), 0, 20).astype(np.int64)
    j = np.clip(np.rint((ty + 0.5) / 0.05), 0, 20).astype(np.int64)
    return G[i, j]


CONV = ("edge", "over")


def simulate(G, sigma, T, seed, f0=F0, zeta=ZETA, how="bilinear"):
    """Run one case for T seconds. Both conventions for tilts past the map share one tilt series: 'edge' (the map's
    edge value there) and 'over' (100 % of output there). Returns, for each, the upcrossings of each level and the
    share of time the unfiltered reading is over 50 %."""
    rng = np.random.default_rng(seed)
    a1, a2, g = ar2(f0, zeta, DT)
    s_ax = sigma / math.sqrt(2.0)
    A = np.array([1.0, -a1, -a2])
    zx = np.zeros(2)
    zy = np.zeros(2)
    taus = [t for t in TAU_FAST if t > 0]
    zf = {cv: {} for cv in CONV}
    zs = {cv: {} for cv in CONV}
    prev = {cv: {t: False for t in TAU_FAST} for cv in CONV}
    prev_s = {cv: {t: False for t in TAU_SLOWS} for cv in CONV}
    ev = {cv: {t: 0 for t in TAU_FAST} for cv in CONV}
    ev_s = {cv: {t: 0 for t in TAU_SLOWS} for cv in CONV}
    over50 = {cv: 0 for cv in CONV}
    n_total = int(round((T + BURN) / DT))
    n_burn = int(round(BURN / DT))
    done = 0
    var_acc = [0.0, 0]
    outside = 0

    def count(over, p):
        if not over.size:
            return 0, p
        return int(np.count_nonzero(over[1:] & ~over[:-1])) + int(over[0] and not p), bool(over[-1])

    while done < n_total:
        n = min(CHUNK, n_total - done)
        tx, zx = lfilter([1.0], A, rng.standard_normal(n) * g * s_ax, zi=zx)
        ty, zy = lfilter([1.0], A, rng.standard_normal(n) * g * s_ax, zi=zy)
        base = interp(G, tx, ty) if how == "bilinear" else nearest(G, tx, ty)
        past = tx * tx + ty * ty > 0.25
        start = max(0, n_burn - done)
        for cv in CONV:
            reading = base if cv == "edge" else np.where(past, P_W, base)
            if not zs[cv]:        # filters start at the first sample's value: no start-up transient
                for t in TAU_SLOWS:
                    zs[cv][t] = lfilter_zi(*rc(t, DT)) * reading[0]
                for t in taus:
                    zf[cv][t] = lfilter_zi(*rc(t, DT)) * reading[0]
            for t in TAU_FAST:
                if t == 0:
                    y = reading
                else:
                    y, zf[cv][t] = lfilter(*rc(t, DT), reading, zi=zf[cv][t])
                over = y[start:] >= FAST
                k, prev[cv][t] = count(over, prev[cv][t])
                ev[cv][t] += k
                if t == 0:
                    over50[cv] += int(np.count_nonzero(over))
            for t in TAU_SLOWS:
                ys, zs[cv][t] = lfilter(*rc(t, DT), reading, zi=zs[cv][t])
                k, prev_s[cv][t] = count(ys[start:] >= SLOW, prev_s[cv][t])
                ev_s[cv][t] += k
        var_acc[0] += float(np.sum(tx[start:] ** 2) + np.sum(ty[start:] ** 2))
        var_acc[1] += n - start
        outside += int(np.count_nonzero(past[start:]))
        done += n
    n_kept = n_total - n_burn
    return dict(seconds=T, rms_tilt=round(math.sqrt(var_acc[0] / var_acc[1]), 4),
                share_past_map=outside / n_kept,
                **{cv: dict(events_fast={f"{t * 1e3:g} ms": ev[cv][t] for t in TAU_FAST},
                            events_slow=ev_s[cv][TAU_SLOW],
                            events_slow_by_tau={f"{t * 1e3:g} ms": ev_s[cv][t] for t in TAU_SLOWS},
                            share_over_50=over50[cv] / n_kept) for cv in CONV})


def cats_eye():
    """Closed form: time for a step to the cat's eye's reading to pass the fast level through each tau_f."""
    rows = []
    for head, rd in CATS_EYE_READING.items():
        for tau in TAU_FAST:
            d = 0.0 if tau == 0 else -tau * math.log(1.0 - FAST / rd)
            t = FAST_PATH_S + d
            tb = d + SENSE_S + BACKUP_S
            rows.append(dict(head=head, tau_ms=tau * 1e3, reading_W=rd, trip_ms=round(t * 1e3, 2),
                             core_J=round(CORE_W * t, 3), backup_ms=round(tb * 1e3, 2),
                             backup_core_J=round(CORE_W * tb, 3)))
    return rows


HAZARD_READING = {"B": 266.0, "C": 279.0}   # W at 1 kW, the smallest fiber-end hazard's reading (README §5)


def slow_hazard():
    rows = []
    for head, rd in HAZARD_READING.items():
        for tau in TAU_SLOWS:
            t = FAST_PATH_S - tau * math.log(1.0 - SLOW / rd)
            rows.append(dict(head=head, tau_ms=tau * 1e3, reading_W=rd, trip_ms=round(t * 1e3, 1),
                             fiber_end_J=round(rd * t, 1)))
    return rows


def label(c):
    return f"{c['mode']}, {c['shape']}, {c['azim']}°"


def upper95(events, T):
    """One-sided 95 % upper bound on a Poisson rate, per hour (3.0 events for none)."""
    ub = {0: 3.0, 1: 4.74, 2: 6.30, 3: 7.75}.get(events, events + 1.645 * math.sqrt(events) + 1.0)
    return ub * 3600.0 / T


KEYS = ["0 ms", "1 ms", "2 ms", "3 ms", "5 ms", "7 ms", "10 ms"]
SKEYS = ["50 ms", "100 ms", "200 ms", "500 ms"]


def run_map(i, f0=F0, sigmas=None):
    """All 27 cases of one map at every sigma, plus the long reruns. Every case of every map gets the same tilt series
    at a given sigma and frequency (common random numbers), so the cases compare fairly; the long reruns get another."""
    sigmas = SIGMAS if sigmas is None else sigmas
    head, tilt, fn = MAPS[i]
    d = json.load(open(OUT / fn))
    entry = dict(head=head, tilt=tilt, f0_hz=f0, source=f"out/{fn}", by_sigma=[])
    grids = [(c, grid_of(c)) for c in d["long_cases"]]
    for sig in sigmas:
        base = 1_000_000 + int(round(sig * 1000)) * 1_000 + int(round(f0))
        cases = []
        for ci, (c, G) in enumerate(grids):
            r = simulate(G, sig, T_ALL, base, f0=f0)
            cases.append(dict(case=label(c), **r, share_over_50_map=c["by_sigma"][str(sig)]["share_over_50pct"]))

        def badness(r):   # the map alone, through 5 ms and 500 ms first, then through shorter filters
            e = r["edge"]
            return (e["events_fast"]["5 ms"], e["events_slow_by_tau"]["500 ms"], e["events_fast"]["3 ms"],
                    e["events_slow_by_tau"]["200 ms"], e["events_fast"]["1 ms"], e["events_slow_by_tau"]["50 ms"],
                    e["events_fast"]["0 ms"])
        order = sorted(range(len(cases)), key=lambda k: badness(cases[k]), reverse=True)
        long_runs = []
        if sig >= 0.1:
            for k in order[:3]:
                long_runs.append(dict(case=cases[k]["case"], **simulate(grids[k][1], sig, T_LONG, base + 500_000, f0=f0)))
        entry["by_sigma"].append(dict(sigma=sig, cases=cases, long=long_runs))
        print(f"{head} {tilt}° sigma {sig}, {f0:g} Hz: done", flush=True)
    return entry


def main():
    t0 = time.time()
    res = dict(note=__doc__.split("\n\n")[0], f0_hz=F0, zeta=ZETA, dt_s=DT, tau_slow_s=TAU_SLOW,
               tau_fast_s=TAU_FAST, levels_W=dict(fast=FAST, slow=SLOW), t_all_s=T_ALL, t_long_s=T_LONG,
               quick=QUICK, cats_eye=cats_eye(), slow_hazard=slow_hazard())
    with ProcessPoolExecutor(max_workers=2) as ex:
        res["maps"] = list(ex.map(run_map, range(len(MAPS))))
        # slower sloshes (50, 25 and 20 Hz: a 2.5-4 mm pool's capillary fundamental is about 20-85 Hz, README §5) over
        # every case of each map at 0.1 and 0.2 rad
        res["maps_slow"] = list(ex.map(run_map, [0, 1, 2, 3] * 3, [50.0] * 4 + [25.0] * 4 + [20.0] * 4,
                                       [[0.1, 0.2]] * 12))
    print(f"maps done ({time.time() - t0:.0f} s)", flush=True)
    seed = 9_000_000
    # sensitivity on the case that sets the fast filter: Head B at 10°, 25 Hz, sigma 0.2, the most trips through the
    # design's 5 ms (then 3 ms, 1 ms) by the map alone
    b10 = next(m for m in res["maps_slow"] if m["head"] == "B" and m["tilt"] == 10 and m["f0_hz"] == 25.0)
    b10 = next(b for b in b10["by_sigma"] if b["sigma"] == 0.2)
    worst = max(best_runs(b10), key=lambda r: tuple(r["edge"]["events_fast"][k] / r["seconds"]
                                                     for k in ("5 ms", "3 ms", "1 ms", "0 ms")))["case"]
    d = json.load(open(OUT / MAPS[0][2]))
    Gw = next(grid_of(c) for c in d["long_cases"] if label(c) == worst)
    sens = []
    for f0, zeta, how in [(25.0, ZETA, "bilinear"), (25.0, 0.1, "bilinear"), (25.0, 0.4, "bilinear"),
                          (25.0, ZETA, "nearest"), (20.0, ZETA, "bilinear"), (20.0, ZETA, "nearest"),
                          (50.0, ZETA, "nearest"), (F0, ZETA, "nearest"), (200.0, ZETA, "bilinear")]:
        seed += 1
        r = simulate(Gw, 0.2, T_LONG, seed, f0=f0, zeta=zeta, how=how)
        sens.append(dict(case=worst, sigma=0.2, f0_hz=f0, zeta=zeta, how=how, **r))
        print(f"sensitivity {f0} Hz, zeta {zeta}, {how}: done ({time.time() - t0:.0f} s)", flush=True)
    res["sensitivity"] = sens
    res["seconds_run"] = round(time.time() - t0)
    stem = "slosh_trip" + ("_quick" if QUICK else "")
    json.dump(res, open(OUT / (stem + ".json"), "w"), indent=1)
    (OUT / (stem + ".md")).write_text(report(res))
    print(f"wrote out/{stem}.json and .md in {res['seconds_run']} s")


def fmt_rate(ev, T):
    if ev == 0:
        return f"0 (<{upper95(0, T):.0f})"
    return f"{ev * 3600.0 / T:,.0f}"


def best_runs(bs):
    """Every case's run, with the long run in place of the short one where there is one."""
    longs = {r["case"]: r for r in bs["long"]}
    return [longs.get(c["case"], c) for c in bs["cases"]]


def report(res):
    L = ["# A sloshing pool through the trip's two levels (generated by run_slosh_trip.py)", "",
         f"Whole-pool tilt in time: each axis a damped oscillator driven by white noise, {res['f0_hz']:g} Hz, damping "
         f"ratio {res['zeta']:g} (estimates), total RMS slope sigma. The reading is the tilt map of "
         "run_ripple_frozen.py (floor included), interpolated bilinearly. Levels at 1 kW: fast "
         f"{res['levels_W']['fast']:.0f} W, unfiltered or through a first-order RC of tau_f; slow "
         f"{res['levels_W']['slow']:.0f} W through 50-500 ms (the design: 10 ms and 500 ms). Trips per hour of "
         "deposition: upcrossings of the filtered reading over the level (with the latch, the first one stops the "
         f"build). Each case ran {res['t_all_s']:.0f} s, every case on the same tilt series; at 0.1 and 0.2 rad the "
         "three worst of each row (by the map alone, through 5 ms and 500 ms first) were rerun for "
         f"{res['t_long_s']:.0f} s on a fresh series, and those rates replace theirs. '0 (<N)': none seen in any "
         "case, with N the one-sided 95 % bound for the shortest run. Each row gives the most trips of any of its "
         "27 cases, column by column.", ""]
    for cv, title in [("edge", "## 1. The map alone (tilts past 0.5 rad, 29°, take the map's edge value)"),
                      ("over", "## 2. Tilts past 0.5 rad read 100 % of output (run_ripple_frozen.py's convention)")]:
        L += [title, "", "| Head, tilt | RMS slope (rad) | Time over 50 %, unfiltered: map / simulated (most of any case) "
              "| Fast, unfiltered | 1 ms | 2 ms | 3 ms | 5 ms | 7 ms | 10 ms | Slow, 50 ms | 100 ms | 200 ms | 500 ms | Case with the most trips through 5 ms |",
              "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for m in res["maps"] + res["maps_slow"]:
            for bs in m["by_sigma"]:
                runs = best_runs(bs)
                t_min = min(r["seconds"] for r in runs)

                def cell(get):
                    w = max(runs, key=lambda r: get(r) / r["seconds"])
                    return fmt_rate(get(w), w["seconds"] if get(w) else t_min)
                cells = [cell(lambda r, k=k: r[cv]["events_fast"][k]) for k in KEYS]
                slow = [cell(lambda r, k=k: r[cv]["events_slow_by_tau"][k]) for k in SKEYS]
                ws = max(runs, key=lambda r: r[cv]["events_fast"]["5 ms"] / r["seconds"])
                share_map = max(c["share_over_50_map"] for c in bs["cases"])
                share_sim = max(r[cv]["share_over_50"] for r in runs)
                hz = "" if m in res["maps"] else f", {m['f0_hz']:g} Hz slosh"
                L.append(f"| {m['head']}, {m['tilt']}°{hz} | {bs['sigma']:g} | {100 * share_map:.2f} % / "
                         f"{100 * share_sim:.2f} % | " + " | ".join(cells)
                         + " | " + " | ".join(slow) + " | "
                         + (ws["case"] if ws[cv]["events_fast"]["5 ms"] else "-") + " |")
        L.append("")
    L += ["The map's share counts tilts past 0.5 rad as over (0.19 % of the time at 0.2 rad) and weights each map "
          "point by its whole cell; the simulation interpolates between points, which shrinks narrow peaks (§3 "
          "gives the nearest-point reading for one case).", "",
          "## 3. One case with other slosh assumptions", "",
          "| Slosh | Map | Fast, unfiltered | 1 ms | 2 ms | 3 ms | 5 ms | 7 ms | 10 ms | Slow, 50 / 100 / 200 / 500 ms | Same, tilts past the map at 100 %: fast 5 ms / 10 ms, slow 500 ms | RMS tilt, simulated |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---:|"]
    for s in res["sensitivity"]:
        T = s["seconds"]
        e, o = s["edge"], s["over"]
        fast = [fmt_rate(e["events_fast"][k], T) for k in KEYS]
        L.append(f"| {s['f0_hz']:g} Hz, damping {s['zeta']:g} | {s['how']} | " + " | ".join(fast)
                 + " | " + " / ".join(fmt_rate(e["events_slow_by_tau"][k], T) for k in SKEYS)
                 + f" | {fmt_rate(o['events_fast']['5 ms'], T)} / {fmt_rate(o['events_fast']['10 ms'], T)}, "
                 f"{fmt_rate(o['events_slow_by_tau']['500 ms'], T)} | {s['rms_tilt']:.3f} |")
    s0 = res["sensitivity"][0]
    L += ["", f"Case: Head B, 10°, {s0['case']} (the most trips through 5 ms at 25 Hz), sigma 0.2; "
          f"{s0['seconds']:.0f} s each."]
    fz = json.load(open(OUT / MAPS[0][2]))
    m = next(c for c in fz["long_cases"] if label(c) == s0["case"])["by_sigma"]["0.2"]
    near = next(x for x in res["sensitivity"] if x["how"] == "nearest")
    L += ["", f"Check of the slosh's statistics: read at the nearest map point, with tilts past the map counted as over "
          f"(the map's own weighting), the simulated time over 50 % is {100 * near['over']['share_over_50']:.2f} % "
          f"against the map's {100 * m['share_over_50pct']:.2f} %, and the time past the map "
          f"{100 * near['share_past_map']:.3f} % against the Gaussian tail's {100 * m['share_outside_map']:.3f} %. "
          f"Interpolated, the time over 50 % is {100 * s0['over']['share_over_50']:.2f} %, which suggests the peaks "
          "over 50 % are narrower than the map's 0.05 rad spacing. (This checks the tilt's distribution, not how long "
          "the bursts last.)", "",
          "## 4. A smooth cat's eye through each fast filter (closed form)", "",
          f"A step to the smallest cat's-eye reading; the trip is the filter's delay plus the {FAST_PATH_S * 1e3:.2f} ms "
          f"fast path. Core energy at the largest smooth-cap core load through real lenses, {CORE_W:.0f} W. The backup "
          f"path alone (the relay, {BACKUP_S * 1e3:.0f} ms) starts when the level trips, so the filter's delay adds to "
          "it.", "",
          "| Head | Reading (W) | tau_f | Trip (ms) | Core (J) | Backup alone: trip (ms) | Core (J) |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for r in res["cats_eye"]:
        L.append(f"| {r['head']} | {r['reading_W']:.0f} | {r['tau_ms']:g} ms | {r['trip_ms']:.2f} | {r['core_J']:.2f} "
                 f"| {r['backup_ms']:.1f} | {r['backup_core_J']:.2f} |")
    L += ["", "## 5. The smallest fiber-end hazard through each slow filter (closed form)", "",
          "A step to the smallest reading of any fiber-end hazard (README §5: 266 W on Head B, 279 W on Head C); the "
          "fiber end takes about the reading meanwhile. The water-cooled QBH plug is rated for 2 kW for 10 s, 20 kJ "
          "(README §4).", "",
          "| Head | Reading (W) | Slow filter | Trip (ms) | Onto the fiber end (J) |", "|---|---:|---:|---:|---:|"]
    for r in res["slow_hazard"]:
        L.append(f"| {r['head']} | {r['reading_W']:.0f} | {r['tau_ms']:g} ms | {r['trip_ms']:.0f} | {r['fiber_end_J']:.0f} |")
    L += ["", f"{res['seconds_run']} s"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    if "--report" in sys.argv:
        (OUT / "slosh_trip.md").write_text(report(json.load(open(OUT / "slosh_trip.json"))))
    else:
        main()
