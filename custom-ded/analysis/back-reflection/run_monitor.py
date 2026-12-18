#!/usr/bin/env python3
"""The return monitor (issue 514): what a photodiode in the head's camera port reads, where its trip goes, and how
fast it has to act.

The sourced head (Head B, a Raytools BC104-class cladding head, sources/head-optics.md) has a camera beam splitter: a
45° dichroic plate in the collimated beam between the collimator and the focus module, which sends visible process
light sideways to a C-mount camera port and passes the 1,080 nm beam. Its small reflectance at 1,080 nm sends a
share of everything traveling UP through the collimated space into the port, and the forward beam's share to the
opposite side. So a photodiode in the camera port sees the return that has come back up through the focus lens
(`mon_tap` in the tracer), and not the forward beam. This script:

  1. traces the forward beam's own ghosts off the faces below the splitter (focus lens and window, ar_R each): the
     floor every reading sits on, proportional to the laser's output;
  2. collects the tap in every case run: out/bead.json (deposition, every scan direction and tilt), out/flat.json
     (cold plates), out/design.json (the hazards and the start pad) and, when run_ripple.py has run, out/ripple.json
     (the same beads with a rippled pool, and the worst smooth caps rippled);
  3. picks the trip as a fraction k of the laser's own output signal, checks that no deposition case in the push
     sector reaches it and that every case with a high fiber-end load does;
  4. converts to volts through the detector chain and works out the timing budget.

    python run_monitor.py          # < 1 min; needs out/bead.json, out/flat.json, out/design.json (Head B)
Writes out/monitor.json and out/monitor.md.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import head as H  # noqa: E402

WHICH = H.head_arg()
P = 1000.0

# ---- acceptance limits for a continuous return (design choices, estimates; no laser maker publishes one:
#      sources/laser-makers.md)
LIM_FIBER_END = 250.0   # W onto the fiber end (core + cladding + holder): half a water-cooled QBH's 0.5 kW of
                        # stripped light (Coherent; Lightel < 500 W), which also takes the laser's own cladding light
LIM_CORE = 10.0         # W into the core (1 % of rated power; estimate, the laser's limit is unpublished)
LIM_WALLS = 100.0       # W left on the head's walls (tubes, mounts, the nozzle holder's bore) that the photodiode
                        # may not see: listed so that a thermostat covers them (estimate; not a hard limit)

# ---- the trip the design uses: a fraction of the laser's own output-power signal. The design deposits only with the
#      head tilted and the beam pushing (README §5, §7), so the trip sits in the gap between rasters plus the start pad
#      and the smallest hazard: Head B's geometric middle (out/monitor.md), rounded down to 10 %, and the same 10 % is
#      used on every head.
TRIP_DESIGN = 0.10
# ---- two levels (README §5). A sloshing pool tilts as a whole and sends brief returns over both levels
#      (run_ripple_frozen.py maps them; run_slosh_trip.py runs them through the filters in time), so each level has a
#      first-order RC. The 50 % level (TRIP_FAST, through TAU_FAST) catches the cat's eyes, the only cases that load
#      the core; the 10 % level (through TAU_SLOW) guards the fiber end, whose limit is thermal. A 2.5-4 mm pool's
#      capillary fundamental is about 20-85 Hz (estimate). In run_slosh_trip.py (the map alone), a 0.2 rad slosh at
#      20-25 Hz trips a 5 ms fast filter up to 2 times an hour with the map interpolated and 25-122 times read at its
#      nearest point, and a 200 ms slow one up to 17 times; 10 ms trips none but 3 an hour at 20 Hz read at the nearest
#      point, and 500 ms none in any case run. So the levels go through 10 ms and 500 ms (fixes of 2026-12-18: the fast
#      level was unfiltered, then 5 ms, and the slow one 50 ms, which a 50 Hz slosh trips 800 times an hour). The
#      laser's power signal goes through a matched RC at each level, so the ratio holds through a ramp or a laser-off.
TRIP_FAST = 0.50
TAU_FAST = 10e-3         # s (RC 10.0 kOhm x 1.0 uF film on the trip board)
TAU_SLOW = 0.5           # s (RC 49.9 kOhm x 10 uF film on the trip board, held between tracks and read through a
                         # buffer)

# ---- the detector chain (each an estimate unless a source is given)
CHAIN = dict(
    R_split=0.005,      # the camera splitter's reflectance at 1,080 nm, 45°: a dichroic made to pass the beam
                        # (T > 99 % typical), so 0.1-2 % (estimate; measured at commissioning)
    T_longpass=0.90,    # Thorlabs FELH1000 in its passband (estimate from the family's spec; not re-read)
    T_nd=1.0,           # no ND unless the splitter leaks more than ~1 % (then Thorlabs NE20B, OD 2)
    f_geom=1.6e-3,      # share of the port's light on a 1 mm detector behind a 600-grit diffuser that fills the
                        # port's 25 mm (1 inch, SM1) tube: 0.785 / 491 mm2 (estimate; fix of 2026-12-18: it was 30 mm)
    resp=0.60,          # InGaAs at 1,080 nm, A/W (Hamamatsu G12180-010A, read by the coaxial-head CAD child,
                        # custom-ded/cad/coaxial_head.py on PR 531's branch: about 0.6 A/W at 1,064-1,080 nm)
    gain=1.0e3,         # the trip board's transimpedance, V/A (estimate; set at commissioning)
    v_max=5.0,          # the trip board's OPA2376 runs on its 5 V regulator (trip_board.csv), V
)

# ---- the timing budget, seconds
TIMING = [
    ("photodiode and the trip board's amplifier (bandwidth >= 10 kHz)", 35e-6,
     "estimate: 0.35 / 10 kHz rise time; a 1 mm InGaAs diode into 1 kOhm is far faster"),
    ("comparator, latch, driver into the laser's MOD and EN inputs", 10e-6, "estimate"),
    ("laser emission off after MOD/EN goes low", 100e-6,
     "Raycus RFL-C1000 modulates up to 5 kHz (sources/laser-makers.md R2), so off within ~0.1 ms (estimate); IPG "
     "YLR-1000-K: 30 us typical, 50 us max (I2)"),
]
BACKUP = [
    ("safety relay 1 (G9SE-201) opens on the trip board's contact", 10e-3, "estimate"),
    ("laser stops on its interlock pins opening", 1e-3, "Raycus: 'immediately interrupt the light' (R2); estimate"),
]


def ghost_floor(h, n=400_000, seed=11):
    """Forward-beam ghosts from the faces below the splitter that reach the camera port, W at 1 kW."""
    rng = np.random.default_rng(seed)
    down, gh = H.forward(h, n, rng, H.Tally(), want_ghosts=True)
    out = {}
    for name, rays in gh:
        if name in ("foc_top", "foc"):
            out[name] = float(rays.w.sum())            # made above the focus lens, going up: straight to the splitter
        elif name in ("foc_bot", "win_top", "win_bot"):
            t = H.Tally()
            if name == "win_bot":                      # made at the window's lower face: one more pass through it
                rays = H.Rays(rays.p, rays.d, rays.w * (1.0 - h.win_abs))
            H.up_train(rays, h, t, start_after=name)
            out[name] = float(t.get("mon_tap", 0.0))
    return out


def fiber_end(r):
    return r["core"] + r["cladding"] + r.get("fiber_unguided", 0.0) + r["ferrule"] + r["qbh_face"]


def sector(az):
    az = az % 360
    if 225 <= az <= 315:
        return "push"
    if 45 <= az <= 135:
        return "drag"
    return "across"


def volts(tap_w, chain=CHAIN):
    c = chain
    return tap_w * c["R_split"] * c["T_longpass"] * c["T_nd"] * c["f_geom"] * c["resp"] * c["gain"]


def trip_text(out, normal_all, normal_raster, hazard):
    """The trip choice in words; says so plainly when no level separates normal work from the hazards."""
    ka, kr = out["trip_fraction_with_level_head"], out["trip_fraction_rasters_only"]
    m = out["margin_each_side"]
    if ka is None and kr is None:
        return (f"**No trip level separates normal work from every hazard:** the smallest hazard reads {hazard:.0f} W, "
                f"rasters and the start pad up to {normal_raster:.0f} W. The tables use the design's {out['trip_fraction'] * 100:.0f} %.")
    s = ""
    if ka is not None:
        s += (f"With level-head deposition counted as normal work, the middle would be {ka * 100:.1f} % of the laser's "
              f"output (the geometric middle of the gap: normal work, "
              f"level head included, reads at most {normal_all:.0f} W, the smallest hazard {hazard:.0f} W, "
              f"{m['with_level_head']:.2f}x margin each side). ")
    else:
        s += (f"**A level head can't be told from a hazard** (it reads up to {normal_all:.0f} W, the smallest hazard "
              f"{hazard:.0f} W). ")
    if kr is not None:
        s += (f"With rasters and the start pad alone (no level-head work) the middle is {kr * 100:.1f} %, "
              f"{m['rasters_only']:.2f}x margin each side.")
    md = out["trip_margin_at_design"]
    s += (f"\n\n**The design's trip, used in the tables below: {out['trip_fraction'] * 100:.0f} % of output** (deposition "
          f"only tilted and pushing): {md['below']:.2f}x above rasters and the start pad, {md['above']:.2f}x below the "
          f"smallest hazard.")
    return s


def main():
    out = dict(head=WHICH, chain=CHAIN, limits=dict(fiber_end_W=LIM_FIBER_END, core_W=LIM_CORE))
    h = H.trim_focus(H.make(WHICH, defocus=19.0))
    g = ghost_floor(h)
    floor = sum(g.values())
    out["ghost_floor_W"] = {k: round(v, 3) for k, v in g.items()}
    out["ghost_floor_total_W"] = round(floor, 3)

    bead = json.loads((HERE / "out" / H.out_name("bead", WHICH)).read_text())
    flat = json.loads((HERE / "out" / H.out_name("flat", WHICH)).read_text())
    design = json.loads((HERE / "out" / H.out_name("design", WHICH)).read_text())
    rip_path = HERE / "out" / H.out_name("ripple", WHICH)
    rip = json.loads(rip_path.read_text()) if rip_path.exists() else None

    # every deposition case: tap (plus the ghost floor) against the fiber-end load
    rows = []
    for r in bead["rows"]:
        rows.append(dict(src="bead", mode=r["mode"], shape=r["shape"], tilt=r["tilt"], azim=r["azim"],
                         defocus=r["defocus"], sector=sector(r["azim"]) if r["tilt"] else "level",
                         tap=r["mon_tap"] + floor, fiber_end=fiber_end(r), core=r["core"]))
    if rip:                                            # the same beads with the pool rippled (run_ripple.py)
        for r in rip["rows"]:
            rows.append(dict(src="ripple", mode=r["mode"], shape=r["shape"], tilt=r["tilt"], azim=r["azim"],
                             defocus=19.0, sigma=r["sigma"], sector=sector(r["azim"]) if r["tilt"] else "level",
                             tap=r["mon_tap"] + floor, fiber_end=fiber_end(r), core=r["core"]))
    pw_path = HERE / "out" / H.out_name("powder", WHICH)
    if pw_path.exists():                               # powder-covered plates (run_powder.py): starts, not rasters
        for r in json.loads(pw_path.read_text())["rows"]:
            rows.append(dict(src="powder", mode=f"{r['alloy']} powder, {r['cover']} on {r['plate']} plate",
                             shape="powder", tilt=r["tilt"], azim=None, defocus=19.0, sector="plate",
                             tap=r["mon_tap"] + floor, fiber_end=fiber_end(r), core=r["core"]))
    for r in flat["rows"]:
        if r["lens"] == "ideal":
            continue
        rows.append(dict(src="flat", mode=f"{r['alloy']} {r['finish']}", shape="plate", tilt=r["tilt"], azim=None,
                         defocus=r["defocus"], sector="plate", tap=r["mon_tap"] + floor, fiber_end=fiber_end(r),
                         core=r["core"]))
    # normal work: rasters pushing at the mount's working tilts (10° and 15°; README §7: no deposition at 3-6°),
    # smooth or rippled, deposition with a level head, and the grit-blasted 316 start pad
    dep = ("bead", "ripple")
    push = [r for r in rows if r["src"] in dep and r["sector"] == "push" and r["tilt"] in (10, 15)]
    push10 = [r for r in push if r["tilt"] == 10]
    push6 = [r for r in rows if r["src"] in dep and r["sector"] == "push" and r["tilt"] == 6]
    level = [r for r in rows if r["src"] in dep and r["tilt"] == 0]
    pad = [r for r in rows if r["src"] == "flat" and r["mode"] == "steel blasted"]
    max_push10 = max(r["tap"] for r in push10)
    max_push = max(r["tap"] for r in push)
    hot = [r for r in rows if r["fiber_end"] > LIM_FIBER_END or r["core"] > LIM_CORE]
    for r in design["rows"]:                           # the design cases' hazards count too (caps, cat's eyes)
        if r["fiber_end"] > LIM_FIBER_END or r["core"] > LIM_CORE:
            hot.append(dict(src="design", mode=r["case"], tilt=r["tilt"], tap=r["tap"] + floor,
                            fiber_end=r["fiber_end"], core=r["core"]))
    rip_caps = []                                      # the worst smooth caps with the pool rippled (sigma > 0)
    if rip:
        for r in rip["cap_rows"]:
            if r["sigma"] == 0:                        # the smooth cap again: already among the design cases
                continue
            rc = "flat" if r["Rc"] is None else f"{r['Rc']:g}"
            c = dict(src="ripple cap", mode=f"rippled cap, {r['pick']} pick (Rc {rc} mm, {r['w']:g} mm wide, "
                     f"{r['y0']:g} mm off), RMS slope {r['sigma']:g}", tilt=r["tilt"], tap=r["mon_tap"] + floor,
                     fiber_end=fiber_end(r), core=r["core"],
                     walls_all=sum(r[x] for x in ("collimator_housing", "collimator_mount", "upper_tube",
                                                  "focus_mount", "lower_tube", "window_mount", "drawer")),
                     walls_below_focus=sum(r[x] for x in ("focus_mount", "lower_tube", "window_mount", "drawer")),
                     drawer=r["drawer"], nozzle=r["bore"] + r["tip_face"] + r["outer_cone"])
            rip_caps.append(c)
            if c["fiber_end"] > LIM_FIBER_END or c["core"] > LIM_CORE:
                hot.append(c)
    sweep = []
    for kk in (0.03, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30):
        sweep.append(dict(k=kk, missed=sum(r["tap"] < kk * P for r in hot),
                          nuisance_push10=sum(r["tap"] >= kk * P for r in push10),
                          nuisance_level=sum(r["tap"] >= kk * P for r in level),
                          nuisance_pad=sum(r["tap"] >= kk * P for r in pad)))
    out["trip_sweep"] = sweep
    # The trip goes at the geometric middle of the gap between the largest reading in normal work and the smallest
    # reading in a hazard, so both sides keep the same factor of margin. Two choices: with level-head deposition
    # counted as normal work, and for rasters (pushing at 10-15°) and the start pad alone.
    normal_all = max(r["tap"] for r in push + pad + level)
    normal_raster = max(r["tap"] for r in push + pad)
    hazard = min(r["tap"] for r in hot) if hot else float("inf")

    def middle(normal):
        if not hot or hazard <= normal:
            return None, None
        return math.sqrt(normal * hazard) / P, math.sqrt(hazard / normal)

    k_all, m_all = middle(normal_all)
    k_raster, m_raster = middle(normal_raster)
    k = TRIP_DESIGN
    out["normal_tap_max_W"] = dict(with_level_head=round(normal_all, 1), rasters_and_pad=round(normal_raster, 1))
    out["hazard_tap_min_W"] = round(hazard, 1) if hot else None
    out["trip_fraction"] = k
    out["trip_margin_at_design"] = dict(below=round(k * P / normal_raster, 2),
                                        above=round(hazard / (k * P), 2) if hot else None)
    out["trip_fraction_with_level_head"] = None if k_all is None else round(k_all, 3)
    out["trip_fraction_rasters_only"] = None if k_raster is None else round(k_raster, 3)
    out["margin_each_side"] = dict(with_level_head=None if m_all is None else round(m_all, 2),
                                   rasters_only=None if m_raster is None else round(m_raster, 2))
    missed = [r for r in hot if r["tap"] < k * P]
    nuis = [r for r in push10 if r["tap"] >= k * P]
    out["deposition_push_tap_max_W"] = dict(tilt10=round(max_push10, 2), tilt10_15=round(max_push, 2),
                                            tilt6_not_a_working_tilt=round(max(r["tap"] for r in push6), 2))
    if rip:
        out["ripple_push10_tap_max_W"] = {f"{sg:g}": round(max(r["tap"] for r in push10 if r.get("sigma", 0.0) == sg),
                                                            2) for sg in [0.0] + rip["sigmas"]}
    out["cases_over_limits"] = len(hot)
    out["cases_over_limits_missed"] = [dict(r, tap=round(r["tap"], 1), fiber_end=round(r["fiber_end"], 1))
                                       for r in missed]
    out["nuisance_trips_push10"] = len(nuis)
    # how well the tap tracks the fiber end
    fe = np.array([r["fiber_end"] for r in rows])
    tp = np.array([r["tap"] for r in rows])
    out["tap_over_fiber_end_min"] = round(float(np.min(tp[fe > 20] / fe[fe > 20])), 3)
    out["tap_over_fiber_end_max"] = round(float(np.max(tp[fe > 20] / fe[fe > 20])), 3)
    out["tap_over_fiber_end_cases"] = int(np.sum(fe > 20))
    # A margin that doesn't hang on how close one scanned case happens to sit to the limit (the review's point 7: the
    # smallest hazard is a case at 250-260 W, so its reading moves with the ray noise). Over every case, design cases
    # and rippled caps included, the tap reads at least ratio_min x the fiber-end load; so any fiber-end hazard, at
    # LIM_FIBER_END or more, reads at least ratio_min x LIM_FIBER_END.
    allc = rows + [dict(tap=r["tap"] + floor, fiber_end=r["fiber_end"]) for r in design["rows"]] + rip_caps
    fe_a = np.array([r["fiber_end"] for r in allc])
    tp_a = np.array([r["tap"] for r in allc])
    sel = fe_a > 20
    ratio_min_all = float(np.min(tp_a[sel] / fe_a[sel]))
    out["tap_over_fiber_end_all"] = dict(min=round(ratio_min_all, 3), max=round(float(np.max(tp_a[sel] / fe_a[sel])), 3),
                                         cases=int(sel.sum()))
    out["fiber_end_hazard_tap_bound_W"] = round(LIM_FIBER_END * ratio_min_all, 1)
    out["trip_margin_at_design"]["above_bound"] = round(LIM_FIBER_END * ratio_min_all / (k * P), 2)

    # per tilt and sector: the largest tap and fiber end
    tab = []
    for tilt in sorted({r["tilt"] for r in rows if r["src"] == "bead"}):
        for sec in ("level", "push", "across", "drag"):
            sub = [r for r in rows if r["src"] == "bead" and r["tilt"] == tilt and r["sector"] == sec]
            if not sub:
                continue
            tab.append(dict(tilt=tilt, sector=sec, n=len(sub), tap_max=round(max(r["tap"] for r in sub), 1),
                            fiber_end_max=round(max(r["fiber_end"] for r in sub), 1),
                            core_max=round(max(r["core"] for r in sub), 2),
                            trips=sum(r["tap"] >= k * P for r in sub)))
    out["bead_table"] = tab

    # the design cases
    dz = []
    for r in design["rows"]:
        tap = r["tap"] + floor
        dz.append(dict(case=r["case"], tilt=r["tilt"], tap=round(tap, 1), fiber_end=round(r["fiber_end"], 1),
                       core=round(r["core"], 2), volts=round(volts(tap), 3), trips=tap >= k * P))
    out["design_cases"] = dz
    # wall loads the photodiode doesn't see (tap under the trip): the thermostats' job
    unseen = [dict(case=r["case"], tilt=r["tilt"], walls=round(r["walls_all"], 1),
                   walls_below_focus=round(r["walls_below_focus"], 1), nozzle=round(r["nozzle"], 1),
                   tap=round(r["tap"] + floor, 1))
              for r in design["rows"] if r["walls_all"] > LIM_WALLS and r["tap"] + floor < k * P]
    unseen += [dict(case=r["mode"], tilt=r["tilt"], walls=round(r["walls_all"], 1),
                    walls_below_focus=round(r["walls_below_focus"], 1), nozzle=round(r["nozzle"], 1),
                    tap=round(r["tap"], 1))
               for r in rip_caps if r["walls_all"] > LIM_WALLS and r["tap"] < k * P]
    out["unseen_wall_loads"] = unseen

    # timing
    fast = sum(t for _, t, _ in TIMING)
    slow = sum(t for _, t, _ in BACKUP)
    out["timing"] = dict(fast_s=fast, backup_s=slow, fast_parts=TIMING, backup_parts=BACKUP, tau_fast_s=TAU_FAST,
                         tau_slow_s=TAU_SLOW)

    def t_fast(tap):
        """Seconds from a step to `tap` until emission stops, through the fast level's RC and the fast path."""
        if tap <= TRIP_FAST * P:
            return math.inf
        return -TAU_FAST * math.log(1.0 - TRIP_FAST * P / tap) + fast

    # the two levels: the fast level against the core hazards, the filtered one against the rest
    core_haz = [r for r in hot if r["core"] > LIM_CORE]
    slow_only = [r for r in hot if r["tap"] < TRIP_FAST * P]
    two = dict(fast_fraction=TRIP_FAST, slow_fraction=k, tau_fast_s=TAU_FAST, tau_slow_s=TAU_SLOW,
               core_hazards=len(core_haz),
               core_hazard_tap_min_W=round(min(r["tap"] for r in core_haz), 1) if core_haz else None,
               core_hazards_missed_by_fast=sum(r["tap"] < TRIP_FAST * P for r in core_haz),
               hazards_left_to_the_filtered_level=len(slow_only),
               normal_tap_max_W=round(normal_raster, 1),
               fast_margin_above_normal=round(TRIP_FAST * P / normal_raster, 2))
    t_fast_worst = fast
    if core_haz:
        two["fast_margin_below_core_hazards"] = round(min(r["tap"] for r in core_haz) / (TRIP_FAST * P), 2)
        t_fast_worst = t_fast(min(r["tap"] for r in core_haz))
        two["fast_trip_time_ms_smallest_core_hazard"] = round(1e3 * t_fast_worst, 2)
        worst_c = max(core_haz, key=lambda r: r["core"] * t_fast(r["tap"]))
        two["fast_trip_worst_core_energy_J"] = dict(case=str(worst_c.get("mode")), tilt=worst_c.get("tilt"),
                                                    core_W=round(worst_c["core"], 1),
                                                    J=round(worst_c["core"] * t_fast(worst_c["tap"]), 3))
    if slow_only:
        # time for the filtered reading to reach the level after a step to each such hazard, and the energy onto the
        # fiber end meanwhile (plus the fast path's own delay)
        def t_slow(tap):
            return -TAU_SLOW * math.log(1.0 - k * P / tap)
        worst_e = max(slow_only, key=lambda r: r["fiber_end"] * (t_slow(r["tap"]) + fast))
        two["slow_trip_time_ms_smallest_hazard"] = round(1e3 * t_slow(min(r["tap"] for r in slow_only)), 1)
        two["slow_trip_worst_energy_J"] = dict(case=str(worst_e.get("mode")), tilt=worst_e.get("tilt"),
                                               fiber_end_W=round(worst_e["fiber_end"], 1),
                                               J=round(worst_e["fiber_end"] * (t_slow(worst_e["tap"]) + fast), 1),
                                               core_J=round(worst_e["core"] * (t_slow(worst_e["tap"]) + fast), 3))
    fz_path = HERE / "out" / H.out_name("ripple_frozen", WHICH)
    if fz_path.exists():
        fz = json.loads(fz_path.read_text())
        two["sloshing"] = {f"{t['sigma']:g}": dict(worst_share_over_10pct_unfiltered=t["worst_share_over_trip"],
                                                   worst_mean_tap_W=t.get("worst_tap_mean"),
                                                   worst_share_over_fast=t.get("max_share_over_50pct"))
                           for t in fz["long"]}
        two["short_waves_runs_over_10pct"] = {f"{t['sigma']:g}": f"{t['trips']} of {t['runs']}" for t in fz["short"]}
    out["two_level"] = two
    every = rows + [dict(fiber_end=r["fiber_end"], core=r["core"]) for r in design["rows"]] + rip_caps
    worst_fe = max(r["fiber_end"] for r in every)
    worst_core = max(r["core"] for r in every)     # a cat's eye (fix of 2026-12-18: the caps had been left out)
    # the fast level's worst case: the largest loads of any case for as long as the slowest core hazard takes to trip
    # through the fast RC (an upper bound)
    # the relay backup starts when a level trips, so the fast filter's delay adds to it (fix of 2026-12-18)
    sense = TIMING[0][1] + TIMING[1][1]
    t_backup_worst = (t_fast_worst - fast) + sense + slow
    out["energy_before_trip_J"] = dict(fiber_end_fast=round(worst_fe * t_fast_worst, 3),
                                       core_fast=round(worst_core * t_fast_worst, 4),
                                       backup_s_after_step=round(t_backup_worst, 5),
                                       fiber_end_backup=round(worst_fe * t_backup_worst, 2),
                                       core_backup=round(worst_core * t_backup_worst, 3))
    out["volts"] = dict(floor=round(volts(floor), 4), trip=round(volts(k * P), 3), full=round(volts(P), 3),
                        push10_max=round(volts(max_push10), 4))
    (HERE / "out" / H.out_name("monitor", WHICH)).write_text(json.dumps(out, indent=1, default=str))

    L = ["# Return monitor: readings, trip and timing (generated by run_monitor.py)\n",
         f"Head {WHICH}, 1 kW. 'Tap' = the return leaving the focus lens upward plus the forward ghosts ({floor:.1f} W "
         "at 1 kW), which the camera-port photodiode sees through the splitter's leak. 'Fiber end' = core + "
         "cladding + the end cap's holder and the QBH face. Limits (estimates): fiber end "
         f"{LIM_FIBER_END:.0f} W, core {LIM_CORE:.0f} W, continuous.\n",
         f"Largest tap pushing at 10°: {max_push10:.1f} W (at 10-15°: {max_push:.1f} W; at 6°, not a working tilt: "
         f"{max(r['tap'] for r in push6):.1f} W){', rippled pools included' if rip else ''}; with a level head "
         f"{max(r['tap'] for r in level):.1f} W; on the grit-blasted 316 start pad {max(r['tap'] for r in pad):.1f} "
         f"W. Cases over a limit: {len(hot)}. The tap is {out['tap_over_fiber_end_min']:.2f}-"
         f"{out['tap_over_fiber_end_max']:.2f} x the fiber-end load wherever that load is over 20 W "
         f"({out['tap_over_fiber_end_cases']:,} cases).\n",
         ("Rippled pools pushing at 10° (run_ripple.py), largest tap by RMS slope: "
          + ", ".join(f"{sg} rad {v:.1f} W" for sg, v in out["ripple_push10_tap_max_W"].items())
          + f". Rippled caps over a limit: {sum(1 for r in hot if r['src'] == 'ripple cap')} of {len(rip_caps)}.\n"
          if rip else "No out/ripple.json: rippled pools not included.\n"),
         "| Trip at (% of output) | Hazards missed | Nuisance trips: 10° push | level head | start pad |",
         "|---:|---:|---:|---:|---:|"] + [
         f"| {x['k'] * 100:.0f} | {x['missed']} of {len(hot)} | {x['nuisance_push10']} of {len(push10)} | "
         f"{x['nuisance_level']} of {len(level)} | {x['nuisance_pad']} of {len(pad)} |" for x in sweep] + [
         "", trip_text(out, normal_all, normal_raster, hazard) + "\n",
         f"Any fiber-end hazard (over {LIM_FIBER_END:.0f} W) reads at least {out['fiber_end_hazard_tap_bound_W']:.0f} W: "
         f"the tap's smallest ratio to the fiber-end load, {out['tap_over_fiber_end_all']['min']:.2f} over "
         f"{out['tap_over_fiber_end_all']['cases']:,} cases over 20 W (design cases and rippled caps included), times "
         f"{LIM_FIBER_END:.0f} W. That is {out['trip_margin_at_design']['above_bound']:.2f}x the trip, a bound that "
         "doesn't depend on how close a scanned case sits to the limit.\n",
         "| Tilt | Scan sector | Cases | Largest tap, W | Largest fiber end, W | Largest core, W | Trips |",
         "|---:|---|---:|---:|---:|---:|---:|"]
    for t in tab:
        L.append(f"| {t['tilt']}° | {t['sector']} | {t['n']} | {t['tap_max']:.1f} | {t['fiber_end_max']:.1f} | "
                 f"{t['core_max']:.2f} | {t['trips']} |")
    L += ["", "| Design case | Tilt | Tap, W | Fiber end, W | Core, W | Photodiode, V | Trips |",
          "|---|---:|---:|---:|---:|---:|---|"]
    for r in dz:
        L.append(f"| {r['case']} | {r['tilt']}° | {r['tap']:.1f} | {r['fiber_end']:.1f} | {r['core']:.2f} | "
                 f"{r['volts']:.3f} | {'yes' if r['trips'] else 'no'} |")
    L += ["", f"Loads over {LIM_WALLS:.0f} W left on the head's walls with the tap under the trip (the photodiode "
          "doesn't see them; a thermostat has to):", "",
          "| Design case | Tilt | Head walls, W | of which below the focus lens, W | Nozzle, W | Tap, W |",
          "|---|---:|---:|---:|---:|---:|"]
    for r in unseen:
        L.append(f"| {r['case']} | {r['tilt']}° | {r['walls']:.1f} | {r['walls_below_focus']:.1f} | {r['nozzle']:.1f} "
                 f"| {r['tap']:.1f} |")
    if not unseen:
        L.append("| none | | | | | |")
    L += ["", f"**Two levels.** At {TRIP_FAST * 100:.0f} % of output through a {TAU_FAST * 1e3:.0f} ms RC: "
          f"{len(core_haz)} core hazards (over "
          f"{LIM_CORE:.0f} W into the core), the smallest reading "
          + (f"{two['core_hazard_tap_min_W']:.0f} W ({two['fast_margin_below_core_hazards']:.2f}x the level), "
             f"{two['core_hazards_missed_by_fast']} missed, tripping {t_fast_worst * 1e3:.1f}"
             f" ms after a step to the smallest; at most {two['fast_trip_worst_core_energy_J']['J']:.2f} J into the "
             "core before emission stops" if core_haz else "none")
          + f"; normal work reads {normal_raster:.0f} W at most, {two['fast_margin_above_normal']:.1f}x below. "
          f"Filtered (RC, {TAU_SLOW * 1e3:.0f} ms) at {k * 100:.0f} %: every hazard, and alone for the "
          f"{len(slow_only)} that read under {TRIP_FAST * 100:.0f} %"
          + (f", tripping {two['slow_trip_time_ms_smallest_hazard']:.0f} ms after a step to the smallest; the most "
             f"energy onto the fiber end before it trips is {two['slow_trip_worst_energy_J']['J']:.1f} J "
             f"({two['slow_trip_worst_energy_J']['core_J']:.3f} J into the core)" if slow_only else "")
          + "."]
    if "sloshing" in two:
        L += ["", "Whole-pool tilts of a sloshing pool (run_ripple_frozen.py), the worst bead pushing at 10°, by RMS "
              "tilt: share of the time over 10 % unfiltered / mean reading (what the filtered level sees) / share "
              "over the fast level: " + "; ".join(
                  f"{sg} rad: {v['worst_share_over_10pct_unfiltered'] * 100:.2f} % / {v['worst_mean_tap_W']:.0f} W / "
                  f"{v['worst_share_over_fast'] * 100:.3f} %" for sg, v in two["sloshing"].items()) + "."]
    L += ["", f"Photodiode (estimate chain): floor {volts(floor):.3f} V, trip {volts(k * P):.3f} V, a full return "
          f"{volts(P):.2f} V (swing {CHAIN['v_max']:.0f} V). Fast path {fast * 1e3:.2f} ms after the fast level "
          f"trips; with its RC, {t_fast_worst * 1e3:.1f} ms after a step to the smallest core hazard: at most "
          f"{worst_fe * t_fast_worst:.1f} J onto the fiber end and {worst_core * t_fast_worst:.2f} J into the core "
          f"(the largest loads of any case for that long). The relay backup alone takes {slow * 1e3:.0f} ms after the "
          f"level trips, {t_backup_worst * 1e3:.1f} ms after that step: {worst_fe * t_backup_worst:.1f} J and "
          f"{worst_core * t_backup_worst:.2f} J."]
    (HERE / "out" / H.out_name("monitor", WHICH, ext=".md")).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
