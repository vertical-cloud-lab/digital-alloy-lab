"""Commissioning routines (README, arrival and commissioning checks). Each runs on the real machine or the simulation.

- focus_ladder: first light. Short lines at ~50 W on an anodised or bead-blasted plate, off the field centre (so a
  back-reflection travels back off-axis), one line per plate height (Edison round 2: first powered tests ~50 W).
- hot_piston_test: 10 full strokes at 200 C, then the stall margin: the stroke repeated at falling motor run current
  until it stalls (Zaber flag FS). Thrust scales with current, so the lowest current that still moves the piston
  gives the hot O-ring drag plus the plate's weight, against the X-VSR20A's 100 N continuous thrust.
- dose_calibration (#413): the hopper's dose weighed at several pulse lengths with the lot to be used, the plate level
  with the well top so the whole dose reaches the overflow cup; a line fit gives the pulse for the target dose, and
  the strokes with no pulse show whether the lot runs free through the slit (then fit the shutter, parts.csv M3s).
- dose_spread_test: 20 dose-and-spread cycles with the real powder; each dose weighed; coefficient of variation < 15 %.
- chain_proof_test: operate each safety device alone and check the chain opens and re-arms (a stuck contact is only
  revealed by operating its own device alone; ftctl.interlock).
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, replace
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from . import backref
from . import field as fieldcheck
from .config import scan_field
from .faults import Code, Fault
from .scanprog import Layer


def ladder_layer(P_W: float = 50.0, v_mm_s: float = 500.0, x0: float = 8.0, y: float = 0.0, length: float = 5.0,
                 index: int = 0) -> Layer:
    # marked from x0 + length back to x0: toward the lens axis's side (x = 0), so the melt pool's front wall leans
    # away from the lens (issue 451, backref.py's direction rule)
    segs = np.array([[x0 + length, y, x0, y]] if x0 + length / 2 >= 0 else [[x0, y, x0 + length, y]])
    return Layer(index, 0.0, segs, np.array([P_W]), np.array([v_mm_s]), np.zeros(1, np.uint8), np.zeros(1, np.uint8))


def focus_ladder(sup, dz_mm=(-1.0, -0.5, 0.0, 0.5, 1.0), P_W: float = 50.0, v_mm_s: float = 500.0,
                 x0: float = 8.0, pitch: float = 1.5) -> List[dict]:
    """One 5 mm line per plate height, stacked in y, starting x0 mm off the field centre. The plate must be bare
    (no powder); the supervisor must be armed (READY)."""
    m, mo = sup.m, sup.cfg.motion
    out = []
    for i, dz in enumerate(dz_mm):
        sup.move(m.piston, mo.piston_build_start_mm + dz, mo.piston_step_speed)
        lay = ladder_layer(P_W, v_mm_s, x0, (i - (len(dz_mm) - 1) / 2) * pitch, index=i)
        planned = m.scan.load_layer(lay, sup.cfg.laser)
        sup.scanning = True
        m.scan.start()
        ok = sup.wait_until(lambda: not m.scan.busy(), planned["t_list"] + 1.0)
        sup.scanning = False
        if not ok:
            m.scan.stop()
            raise Fault(Code.RTC_ERROR, "ladder line overran", sup.clock.now())
        out.append(dict(dz_mm=dz, y_mm=float(lay.segs[0, 1]), P_W=P_W, energy_J=planned["energy_J"]))
    sup.move(m.piston, mo.piston_build_start_mm, mo.piston_step_speed)
    sup.log.event("commission", "FOCUS_LADDER", f"{len(out)} lines at {P_W:.0f} W, x0 = {x0} mm")
    return out


def hot_piston_test(sup, strokes: int = 10, stroke_mm: float = 15.0,
                    currents=(1.0, 0.6, 0.45, 0.35, 0.3, 0.25, 0.2, 0.15)) -> dict:
    """Run after HEAT (plate and block at 200 C). Returns stroke times and the stall margin."""
    m, mo = sup.m, sup.cfg.motion
    top, bottom = mo.piston_build_start_mm, mo.piston_build_start_mm - stroke_mm
    times = []
    for _ in range(strokes):
        times.append(sup.move(m.piston, bottom, mo.piston_step_speed))
        times.append(sup.move(m.piston, top, mo.piston_step_speed))
    lowest_ok = None
    for frac in currents:
        m.piston.set_run_current(frac)
        try:
            sup.move(m.piston, bottom, mo.piston_step_speed)
            sup.move(m.piston, top, mo.piston_step_speed)
            lowest_ok = frac
        except Fault:
            m.piston.clear_flags()
            break
    m.piston.set_run_current(1.0)
    thrust = getattr(m.piston, "thrust_N", 100.0)
    res = dict(strokes=strokes, stroke_mm=stroke_mm, mean_stroke_s=statistics.mean(times),
               spread_stroke_s=max(times) - min(times), lowest_current_that_moved=lowest_ok,
               drag_upper_bound_N=None if lowest_ok is None else round(lowest_ok * thrust, 1),
               margin=None if lowest_ok is None else round(1.0 / lowest_ok, 1))
    sup.log.event("commission", "HOT_PISTON", str(res))
    return res


def layer_mass_g(plate_d_mm: float = 39.8, layer_mm: float = 0.030, rho_kg_m3: float = 2680.0,
                 packing: float = 0.5) -> float:
    """One layer's worth over a round plate (the configurations table's basis: 0.5 packing). Ø40, 30 um: 0.050 g
    AlSi10Mg, 0.147 g 316L (7,900 kg/m3). Ø25 (24.8): 0.019 g AlSi10Mg."""
    return math.pi * plate_d_mm ** 2 / 4 * layer_mm * packing * rho_kg_m3 * 1e-6


def dose_calibration(sup, weigh: Callable[[float, int], float], layer_g: float,
                     pulses: Iterable[float] = (0.0, 0.03, 0.06, 0.11, 0.16, 0.25), repeats: int = 3,
                     target_layers: float = 2.0, free_flow_layers: float = 0.5) -> dict:
    """#413's bench calibration of the dose against the pulse length, with the lot to be used (README, commissioning).

    The plate stays level with the well top (no layer step), so everything a stroke doses ends in the overflow cup:
    weigh(pulse_s, k) is the cup's gain over that stroke, in g (a balance under the cup, or the cup emptied onto one).
    Each stroke is the build's own (Supervisor.spread, parked dosing on the Ø40 and Ø25: the pulse with the hopper at
    the left park, the brake, choke_s, then the stroke with the vibrator off), at each pulse length in turn, repeats
    times. A pulse of 0 is the stroke alone: what comes out then is the lot running free through the slit.

    Returns the doses, a least-squares line dose = a + b * pulse over the pulses > 0 (a summary: the DEM's doses
    flatten as the pulse grows), the pulse that gives target_layers x layer_g, interpolated between the two pulses
    tried whose mean doses bracket it (None if none do), and runs_free: the strokes with no pulse let out more than
    free_flow_layers x layer_g on average. The pulses start at 0.03 s for a lot that pours fast while the vibrator
    runs (by #413's DEM the base AlSi10Mg lot needs ~0.11 s). A lot that runs free can't be dosed by the pulse, and by
    #413's DEM 316L does at the 1.5 mm slit: with the vibrator off it pours until its own heap chokes the slit, and the
    stroke drags out more, ~4.5 layers' worth a stroke whatever the pulse. Fit the shutter (parts.csv M3s), which
    closes the slit when the vibrator stops. Sets nothing: put the pulse in DOSE_S (config.py) for the bed and the lot,
    then run dose_spread_test with it."""
    m, mo0 = sup.m, sup.cfg.motion
    pulses = [float(p) for p in pulses]
    rows = []
    try:
        for p in pulses:
            sup.cfg.motion = replace(mo0, dose_s=p)
            for k in range(repeats):
                sup.move(m.recoater, mo0.stage_x(mo0.park_left_x), mo0.return_speed)
                on = sup.spread("dose calibration", state=False)
                rows.append(dict(pulse_s=p, k=k, vibrator_on_s=round(on, 3), dose_g=float(weigh(p, k))))
    finally:
        sup.cfg.motion = mo0
    by = {p: [r["dose_g"] for r in rows if r["pulse_s"] == p] for p in pulses}
    table = [dict(pulse_s=p, mean_g=round(statistics.mean(v), 4), sd_g=round(statistics.stdev(v), 4) if len(v) > 1
                  else None, layers=round(statistics.mean(v) / layer_g, 2)) for p, v in by.items()]
    xs = [r["pulse_s"] for r in rows if r["pulse_s"] > 0]
    ys = [r["dose_g"] for r in rows if r["pulse_s"] > 0]
    fit, pulse_for_target = None, None
    target_g = target_layers * layer_g
    if len(set(xs)) >= 2:
        b, a = np.polyfit(xs, ys, 1)
        pred = [a + b * x for x in xs]
        ss_res = sum((y - q) ** 2 for y, q in zip(ys, pred))
        ss_tot = sum((y - statistics.mean(ys)) ** 2 for y in ys)
        fit = dict(a_g=round(float(a), 4), b_g_per_s=round(float(b), 4),
                   r2=round(1 - ss_res / ss_tot, 3) if ss_tot > 0 else None)
    means = sorted((p, statistics.mean(v)) for p, v in by.items() if p > 0)
    for (p0, m0), (p1, m1) in zip(means, means[1:]):
        if m0 <= target_g <= m1 and m1 > m0:
            pulse_for_target = round(p0 + (target_g - m0) * (p1 - p0) / (m1 - m0), 3)
            break
    free = by.get(0.0)
    free_g = statistics.mean(free) if free else None
    res = dict(layer_g=round(layer_g, 4), target_g=round(target_g, 4), table=table, fit=fit,
               pulse_for_target_s=pulse_for_target, free_flow_g=None if free_g is None else round(free_g, 4),
               runs_free=None if free_g is None else free_g > free_flow_layers * layer_g, rows=rows)
    sup.log.event("commission", "DOSE_CALIBRATION", str({k: v for k, v in res.items() if k != "rows"}))
    return res


def dose_spread_test(sup, weigh: Callable[[int], float], cycles: int = 20, cv_limit: float = 0.15) -> dict:
    """The hopper doses and spreads over the plate lowered by one layer each cycle; the operator (or a balance)
    weighs what reaches the overflow cup each cycle. Pass if the coefficient of variation is under cv_limit.
    Each stroke is the build's own (Supervisor.spread: the vibrator pulsed for Motion.dose_s and braked), so this is
    bench check 3 of desktop-lpbf/powder-deposit.md section 10 when run with the lot to be used: set dose_s from it."""
    m, mo = sup.m, sup.cfg.motion
    doses, on = [], []
    for k in range(cycles):
        sup.move(m.recoater, mo.stage_x(mo.park_left_x), mo.return_speed)
        on.append(sup.spread("dose test", state=False))
        doses.append(float(weigh(k)))
    mean = statistics.mean(doses)
    cv = statistics.stdev(doses) / mean if mean > 0 else math.inf
    res = dict(cycles=cycles, mean_g=round(mean, 4), cv=round(cv, 3), passed=cv < cv_limit, dose_s=mo.dose_s,
               vibrator_on_s=round(statistics.mean(on), 3))
    sup.log.event("commission", "DOSE_SPREAD", str(res))
    return res


# =====================================================================================================================
# Pass marks for chapter 6's gaps (issue 489). The procedures, the marks and their bases are in
# desktop-lpbf/fast-track/commissioning/README.md; the numbers in [brackets] are its check numbers. Most of these score
# what a check measured. power_ladder, thermostat_proof_test and heater_cutout_test also run their check on the machine
# (or the simulation).
# =====================================================================================================================


@dataclass(frozen=True)
class Marks:
    """The pass marks in one place. Each one's basis (source, model or estimate) is in the commissioning README."""
    # [1] S1, the guide laser over the field
    s1_scale_tol: float = 0.02              # the +-20 mm square's scale, +-2 %
    s1_residual_mm: float = 0.5             # each 5 x 5 point from its best affine fit
    axis_nominal: tuple = (0.0, -30.0)      # the lens axis, machine frame (config.Scan offsets)
    s1_axis_tol_mm: float = 2.0             # passes as is
    s1_axis_fix_mm: float = 5.0             # past this, fix the head's mount before S2
    # [2] protective-earth bonds
    bond_ohm: float = 0.1
    # [3] the 75 C thermostats
    stat_open_C: tuple = (70.0, 80.0)       # on the bench
    stat_in_place_C: float = 80.0           # in place: the chain opens before the probe reads this
    stat_abort_C: float = 90.0              # stop heating, replace the switch
    stat_rearm_below_C: float = 45.0        # cooled enough to clear the latch
    # [4] the calorimetric power check
    probe_offset_K: float = 1.0
    zero_band_K: float = 0.03
    full_power_min_W: float = 360.0
    repeat_rel: float = 0.02
    repeat_abs_W: float = 3.0
    stability_rel: float = 0.01
    # [5] the power ladder
    ladder_up_pct: tuple = (10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0)
    ladder_down_pct: tuple = (75.0, 50.0, 25.0)
    hold_min_s: float = 120.0
    average_s: float = 60.0
    steady_per_min: float = 0.005           # steady: the 10 s means drift under 0.5 % of the rise a minute
    # [6] the laser's step responses
    gate_rise_s: float = 20e-6
    gate_mod_50k: float = 0.9
    analog_rise_s: float = 100e-6
    # [7] the burned grid
    grid_n: int = 9
    grid_pitch_mm: float = 5.0
    grid_max_um: float = 50.0
    grid_rms_um: float = 25.0
    grid_usable_um: float = 100.0
    axis_keep_mm: float = 1.0
    axis_recompute_mm: float = 3.0
    # [8] drift over a build
    drift_pass_mm: float = 0.15
    drift_fail_mm: float = 0.5
    # [9] the trace O2 cell
    t90_max_s: float = 30.0
    t90_fix_s: float = 60.0
    sample_Lpm: tuple = (0.5, 1.0)
    # [10] the cross-flow over the 40 mm plate
    crossflow_cfd_m_s: float = 2.5
    crossflow_band: float = 0.3
    crossflow_low_share: float = 0.6
    # [11] thermocouples
    warm_rise_K: float = 2.0
    warm_other_K: float = 0.5
    hot_agree_K: float = 5.0
    # [12] the 240 C cutout
    cutout_test_C: float = 100.0
    cutout_tol_K: float = 5.0
    cutout_plate_max_C: float = 120.0
    # [13] the cover slide
    slide_keep: float = 0.01
    slide_retire: float = 0.02
    slide_never: float = 0.05
    # [14] rung 1
    rung1_pitch_tol_mm: float = 0.05
    rung1_length_tol_mm: float = 0.1
    rung1_center_tol_mm: float = 0.3
    rung1_rms_log: float = 0.25
    rung1_A: tuple = (0.05, 0.6)
    rung1_trend_tol: float = 0.10
    rung1_continuous: float = 0.9
    # [15] single-layer pads
    pad_cover: float = 0.95
    pad_lift_mm: float = 0.1
    pad_tang: float = 0.6
    pad_hatch_cap_mm: float = 0.10
    # [17] the coupons
    rho_ref_g_cm3: float = 2.67
    rel_density_min: float = 0.985
    section_porosity_max: float = 0.015


MARKS = Marks()

RHO_WATER = 998.2       # kg/m3 at 20 C
CP_WATER = 4182.0       # J/kg K at 20 C
STATS = ("beam tube, channel A", "beam tube, channel B", "window ring, channel A", "window ring, channel B")
PADS = (("A", 255.0, 1250.0, 0.08), ("B", 255.0, 1250.0, 0.10), ("C", 255.0, 1250.0, 0.12),
        ("D", 255.0, 1250.0, 0.14), ("E", 255.0, 1000.0, 0.10), ("F", 205.0, 1250.0, 0.10))
PAD_CENTERS = ((-7.0, 4.0), (0.0, 4.0), (7.0, 4.0), (-7.0, -3.0), (0.0, -3.0), (7.0, -3.0))


# ---------------------------------------------------------------------------------------------- [1], [7] the field
def grid_points(n: int = 5, pitch: float = 10.0, center=(0.0, 0.0), offset=(0.0, 0.0), axis=None,
                r_min: Optional[float] = None) -> List[Tuple[float, float]]:
    """An n x n grid at pitch (mm) about center + offset, row by row from -Y. Points closer than r_min to axis (the
    back-reflection keep-out) are left out."""
    h = (n - 1) / 2
    pts = []
    for j in range(n):
        for i in range(n):
            x = center[0] + offset[0] + (i - h) * pitch
            y = center[1] + offset[1] + (j - h) * pitch
            if axis is not None and r_min is not None and math.hypot(x - axis[0], y - axis[1]) < r_min:
                continue
            pts.append((round(x, 9), round(y, 9)))
    return pts


def field_fit(commanded, measured, model: str = "affine") -> dict:
    """Fit measured = M @ commanded + t (mm). 'affine': offset, rotation, a scale per axis and skew, so the residuals
    are the distortion ([1]). 'rigid': offset and rotation only, so scale errors stay in the residuals ([7])."""
    c = np.asarray(commanded, float).reshape(-1, 2)
    m = np.asarray(measured, float).reshape(-1, 2)
    if len(c) != len(m) or len(c) < 3:
        raise ValueError("field_fit needs at least 3 matched points")
    if model == "affine":
        sol, *_ = np.linalg.lstsq(np.c_[c, np.ones(len(c))], m, rcond=None)
        M, t = sol[:2].T, sol[2]
        rot = math.atan2(M[1, 0], M[0, 0])
        R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
        S = R.T @ M                                       # upper triangular: [[sx, k], [0, sy]]
        sx, sy, skew = float(S[0, 0]), float(S[1, 1]), math.atan2(S[0, 1], S[1, 1])
    elif model == "rigid":
        cc, mc = c.mean(0), m.mean(0)
        U, _, Vt = np.linalg.svd((c - cc).T @ (m - mc))
        d = np.sign(np.linalg.det(Vt.T @ U.T))
        M = Vt.T @ np.diag([1.0, d]) @ U.T
        t = mc - M @ cc
        rot, sx, sy, skew = math.atan2(M[1, 0], M[0, 0]), 1.0, 1.0, 0.0
    else:
        raise ValueError(f"model {model!r}: 'affine' or 'rigid'")
    res = m - (c @ M.T + t)
    r = np.hypot(res[:, 0], res[:, 1])
    return dict(model=model, offset_mm=(float(t[0]), float(t[1])), rotation_mrad=1e3 * rot, scale_x=sx, scale_y=sy,
                skew_mrad=1e3 * skew, residual_mm=r.tolist(), max_mm=float(r.max()),
                rms_mm=float(np.sqrt(np.mean(r ** 2))))


def s1_field_verdict(fit: dict, axis_measured=None, directions_ok: bool = True, reach_ok: bool = True,
                     marks: Marks = MARKS) -> dict:
    """[1] The guide-laser field against its marks, from field_fit(..., 'affine') of the 5 x 5 grid, the measured
    lens axis (the card's origin, machine frame), the axis directions and the 16 edge points."""
    scale_ok = all(abs(fit[k] - 1.0) <= marks.s1_scale_tol for k in ("scale_x", "scale_y"))
    distortion_ok = fit["max_mm"] <= marks.s1_residual_mm
    axis_off, axis_note = None, "not measured"
    if axis_measured is not None:
        axis_off = math.hypot(axis_measured[0] - marks.axis_nominal[0], axis_measured[1] - marks.axis_nominal[1])
        axis_note = ("as designed" if axis_off <= marks.s1_axis_tol_mm else
                     "carry on: the burned grid ([7]) measures it" if axis_off <= marks.s1_axis_fix_mm else
                     "fix the head's mount before S2")
    proceed = (directions_ok and reach_ok and scale_ok and distortion_ok
               and (axis_off is None or axis_off <= marks.s1_axis_fix_mm))
    return dict(scale_ok=scale_ok, distortion_ok=distortion_ok, directions_ok=directions_ok, reach_ok=reach_ok,
                axis_offset_mm=axis_off, axis=axis_note, passed=proceed)


def burned_grid_layer(cfg, n: int = MARKS.grid_n, pitch: float = MARKS.grid_pitch_mm, offset=(0.0, 0.0),
                      arm_mm: float = 1.0, P_W: float = 50.0, v_mm_s: float = 1000.0, orientation: bool = True,
                      index: int = 0, state: str = "S2") -> Layer:
    """[7] Crosses (arms +-arm_mm) on an n x n grid about the bed's center, for the MK-18b target at the powder plane.
    Crosses whose arms would reach into the back-reflection keep-out are left out (the beam never scans there in a
    build). orientation adds an L from (23, 0) pointing +X and +Y. The arms are turned toward the lens axis
    (backref.make_inward) and the layer must pass backref.check_layer. n=8 puts the crosses half a pitch from the
    9 x 9 grid's nodes (x, y = -17.5 ... 17.5): the check grid after correction. The corner crosses reach 29 mm from the
    bed's center, past the 39.8 mm bed, so it is run with the config in S2 (cfg.for_state("S2")), whose 62.1 mm field
    has no bed limit; the layer is checked against that field here."""
    axis = backref.axis_xy(cfg.scan)
    pts = grid_points(n, pitch, (0.0, 0.0), offset, axis, cfg.backref.r_min_mm + arm_mm)
    segs = []
    for x, y in pts:
        segs += [(x - arm_mm, y, x + arm_mm, y), (x, y - arm_mm, x, y + arm_mm)]
    if orientation:
        segs += [(23.0, 0.0, 26.0, 0.0), (23.0, 0.0, 23.0, 3.0)]
    k = len(segs)
    lay = Layer(index, 0.0, np.array(segs, float), np.full(k, float(P_W)), np.full(k, float(v_mm_s)),
                np.zeros(k, np.uint8), np.zeros(k, np.uint8))
    lay = backref.make_inward(lay, axis, cfg.backref.min_angle_deg)
    errors = fieldcheck.check_layer(scan_field(state), lay) + backref.check_layer(cfg.backref, axis, lay)[0]
    if errors:
        raise ValueError("burned grid breaks the field or the back-reflection rules: " + "; ".join(errors))
    return lay


def grid_verdict(commanded, measured, marks: Marks = MARKS) -> dict:
    """[7] The half-pitch check grid after correction: rigid fit (scale kept in the residuals)."""
    fit = field_fit(commanded, measured, "rigid")
    mx, rms = 1e3 * fit["max_mm"], 1e3 * fit["rms_mm"]
    if mx <= marks.grid_max_um and rms <= marks.grid_rms_um:
        verdict = "pass"
    elif mx <= marks.grid_usable_um:
        verdict = ("burn and measure again (focus, the plate's height, the scanner's calibration); after two tries "
                   "it will do for FT-1's density coupons")
    else:
        verdict = "fail: something mechanical is loose (head, lens, stand)"
    return dict(max_um=round(mx, 1), rms_um=round(rms, 1), rotation_mrad=round(fit["rotation_mrad"], 3),
                offset_mm=fit["offset_mm"], verdict=verdict, passed=verdict == "pass")


def lens_axis_action(measured_xy, marks: Marks = MARKS) -> dict:
    """[7] What to do with the lens axis the burned grid found (machine frame)."""
    dx, dy = measured_xy[0] - marks.axis_nominal[0], measured_xy[1] - marks.axis_nominal[1]
    d = math.hypot(dx, dy)
    if d <= marks.axis_keep_mm:
        action = "keep the fields and the keep-out as they are"
    elif d <= marks.axis_recompute_mm:
        action = ("set Scan.x_offset_mm and y_offset_mm to the measured axis; recompute the scan fields and the "
                  "back-reflection keep-out (cad/ft_checks.py)")
    else:
        action = "fix the head's mount: the back-reflection study assumed the axis at (0, -30)"
    return dict(offset_mm=round(d, 3), dx_mm=round(dx, 3), dy_mm=round(dy, 3), action=action,
                x_offset_mm=float(measured_xy[0]), y_offset_mm=float(measured_xy[1]))


def drift_check(start_xy, end_xy, marks: Marks = MARKS) -> dict:
    """[8] Start-to-end shift of reference marks (mm): the drift test's '+' and 'x' centers."""
    s = np.asarray(start_xy, float).reshape(-1, 2)
    e = np.asarray(end_xy, float).reshape(-1, 2)
    d = np.hypot(*(e - s).T)
    mx = float(d.max())
    if mx <= marks.drift_pass_mm:
        verdict = "pass"
    elif mx <= marks.drift_fail_mm:
        verdict = ("the build stands; the head isn't meeting its spec: re-run the drift test after a 1 h warm-up, "
                   "check the chilled water and the room")
    else:
        verdict = "the build fails: take the head out of service until the drift test passes"
    return dict(shift_mm=[round(float(x), 4) for x in d], max_mm=round(mx, 4),
                mean_shift_mm=tuple(round(float(x), 4) for x in (e - s).mean(0)), verdict=verdict,
                build_ok=mx <= marks.drift_fail_mm, passed=mx <= marks.drift_pass_mm)


# ------------------------------------------------------------------------------------ [2], [3] earth and thermostats
def bond_check(readings_ohm: Dict[str, float], limit_ohm: float = MARKS.bond_ohm) -> dict:
    """[2] Protective-earth bonds: every reading (PE bar to the part, 4-wire) at or under limit_ohm. A reading that
    is not a number fails."""
    failed = {k: v for k, v in readings_ohm.items() if not (v is not None and v <= limit_ohm)}
    return dict(limit_ohm=limit_ohm, n=len(readings_ohm), failed=failed, passed=bool(readings_ohm) and not failed)


def thermostat_bench_check(readings: Dict[str, Tuple[Optional[float], Optional[float]]],
                           marks: Marks = MARKS) -> dict:
    """[3] Bench readings, name -> (opened at C, re-closed at C or None): opens inside stat_open_C and re-closes
    lower."""
    lo, hi = marks.stat_open_C
    rows = {}
    for k, (o, c) in readings.items():
        ok = o is not None and lo <= o <= hi and (c is None or c < o)
        rows[k] = dict(open_C=o, close_C=c, passed=ok)
    return dict(rows=rows, passed=bool(rows) and all(r["passed"] for r in rows.values()))


def thermostat_proof_test(sup, operate: Callable[[str, bool], None],
                          read_probe_C: Optional[Callable[[str], float]] = None, names: Sequence[str] = STATS,
                          timeout_s: float = 900.0, marks: Marks = MARKS) -> List[dict]:
    """[3] In place, in S2's dead state (laser off): each 67L075 heated alone must open the chain before its probe
    reads stat_in_place_C, and the chain must stay open after it cools until the E-stop cycle and the reset.

    operate(name, True / False) starts or stops the hot air on that thermostat; operate('estop', True / False)
    presses or releases the E-stop, which clears the G9SE's channel mismatch (one thermostat opens one channel).
    read_probe_C(name) is the probe taped beside it; by default the window ring's or the beam tube's thermocouple.
    ftctl's window and beam-tube faults are raised above the abort temperature for the test and put back after."""
    th0 = sup.cfg.thermal
    sup.m.laser.emission(False)
    sup.armed = False                    # the chain is about to open on purpose
    if read_probe_C is None:
        def read_probe_C(name):
            return sup.snap["window" if "window" in name else "beam_tube"]
    lift = marks.stat_abort_C + 10.0
    out = []
    try:
        sup.cfg.thermal = replace(th0, window_warn_C=max(th0.window_warn_C, lift),
                                  window_fault_C=max(th0.window_fault_C, lift),
                                  beam_tube_fault_C=max(th0.beam_tube_fault_C, lift))
        for name in names:
            sup.log.event("prompt", "THERMOSTAT", f"heat the {name} thermostat alone: hot air through a foil shield")
            operate(name, True)
            seen = {}

            def opened():
                T = read_probe_C(name)
                if not sup.snap["SAFETY_OK"]:
                    seen["open_C"] = T
                    return True
                if T >= marks.stat_abort_C:
                    seen["abort_C"] = T
                    return True
                return False

            sup.wait_until(opened, timeout_s, poll=0.5)
            operate(name, False)
            cooled = sup.wait_until(lambda: read_probe_C(name) < marks.stat_rearm_below_C, timeout_s, poll=1.0)
            held = not sup.snap["SAFETY_OK"]
            operate("estop", True)
            operate("estop", False)
            sup.ask("safety_reset", "E-stop pressed and released: press SAFETY RESET", lambda: sup.snap["SAFETY_OK"],
                    timeout_s)
            T_open = seen.get("open_C")
            ok = T_open is not None and T_open <= marks.stat_in_place_C and held and cooled
            out.append(dict(thermostat=name, opened=T_open is not None,
                            probe_C=None if T_open is None else round(float(T_open), 1),
                            aborted_at_C=seen.get("abort_C"), held_open_until_reset=held, passed=ok))
    finally:
        sup.cfg.thermal = th0
    sup.log.event("commission", "THERMOSTATS", str(out))
    return out


# ------------------------------------------------------------------------------- [4], [5] power into the dump
def zero_check(means_K: Sequence[float], band_K: float = MARKS.zero_band_K) -> dict:
    """[4] 10 s means of (outlet - inlet) with the laser off: each within band_K of their average."""
    a = np.asarray(means_K, float)
    z = float(a.mean())
    dev = float(np.max(np.abs(a - z)))
    return dict(zero_K=z, max_dev_K=dev, n=len(a), passed=dev <= band_K)


# NIST ITS-90 type T, 0 to 400 C: E (uV) = sum c_i t^i (source: NIST Monograph 175)
TYPE_T_UV = (0.0, 3.8748106364e1, 3.3292227880e-2, 2.0618243404e-4, -2.1882256846e-6, 1.0996880928e-8,
             -3.0815758772e-11, 4.5479135290e-14, -2.7512901673e-17)


def type_t_uV(t_C: float) -> float:
    """[4] The type T thermocouple's EMF in uV at t_C against 0 C (ITS-90 polynomial)."""
    return sum(c * t_C ** i for i, c in enumerate(TYPE_T_UV))


def pair_rise_K(volts_V: float, zero_V: float = 0.0, water_C: float = 20.0) -> float:
    """[4] The rise (outlet - inlet) in K from the two type T probes wired in series opposition and read as one
    voltage: the zero (laser off) subtracted, then E(water + rise) - E(water) solved for the rise. water_C is the
    inlet water's temperature: the Seebeck coefficient moves 0.2 % a kelvin near 20 C, so +-2 K in it is +-0.4 % in
    the rise."""
    e = (volts_V - zero_V) * 1e6
    e0 = type_t_uV(water_C)
    d = 0.0
    for _ in range(4):                       # Newton on E(water + d) - E(water) = e
        s = type_t_uV(water_C + d + 0.5) - type_t_uV(water_C + d - 0.5)
        d -= (type_t_uV(water_C + d) - e0 - e) / s
    return d


def calorimetric_power(dT_K: float, flow_Lpm: float, duty: float = 1.0, rho: float = RHO_WATER,
                       cp: float = CP_WATER) -> float:
    """[4] Watts from the zeroed rise dT_K at flow_Lpm, divided by the list's duty (laser-on time over list time)."""
    return flow_Lpm / 60e3 * rho * cp * dT_K / duty


def power_uncertainty(P_W: float, flow_Lpm: float, u_dT_K: float = MARKS.zero_band_K, u_flow_rel: float = 0.005,
                      rho: float = RHO_WATER, cp: float = CP_WATER) -> float:
    """[4] 1 sigma relative uncertainty of a calorimetric reading (the rise's scatter and the flow's)."""
    dT = P_W / (flow_Lpm / 60e3 * rho * cp)
    return math.hypot(u_dT_K / dT, u_flow_rel)


def dump_circle_layer(P_W: float, d_mm: float = 10.0, v_mm_s: float = 1000.0, seconds: float = 1.0,
                      center=(0.0, 0.0), n_seg: int = 36, index: int = 0) -> Layer:
    """[5] A closed circle at the dump's center, repeated to fill about `seconds` of marking: the beam never parks."""
    loops = max(1, int(round(seconds * v_mm_s / (math.pi * d_mm))))
    a = np.linspace(0.0, 2 * math.pi, n_seg + 1)
    x, y = center[0] + d_mm / 2 * np.cos(a), center[1] + d_mm / 2 * np.sin(a)
    segs = np.tile(np.c_[x[:-1], y[:-1], x[1:], y[1:]], (loops, 1))
    k = len(segs)
    return Layer(index, 0.0, segs, np.full(k, float(P_W)), np.full(k, float(v_mm_s)), np.ones(k, np.uint8),
                 np.zeros(k, np.uint8))


def _table_W(laser_cfg, pct: float) -> float:
    """The power the current calibration table gives a setpoint: the inverse of Laser.setpoint_pct."""
    pts = sorted(laser_cfg.calibration)
    for (sa, pa), (sb, pb) in zip(pts, pts[1:]):
        if pct <= sb:
            return pa + (pb - pa) * (pct - sa) / (sb - sa)
    (sa, pa), (sb, pb) = pts[-2], pts[-1]
    return pa + (pb - pa) * (pct - sa) / (sb - sa)


def _means(t, y, width: float = 10.0):
    """Means of y over consecutive windows of `width` seconds: (window centers, means)."""
    t, y = np.asarray(t, float), np.asarray(y, float)
    if len(t) == 0:
        return np.array([]), np.array([])
    edges = np.arange(t[0], t[-1] + 1e-9, width)
    cs, ms = [], []
    for a in edges:
        sel = (t >= a) & (t < a + width)
        if sel.sum():
            cs.append(a + width / 2)
            ms.append(float(y[sel].mean()))
    return np.array(cs), np.array(ms)


def _steady(t, y, zero_K: float, marks: Marks) -> bool:
    """The 10 s means over the last average_s drift by under steady_per_min of the rise a minute, or by less than
    twice their slope's standard error (a drift the noise can't tell from none)."""
    t, y = np.asarray(t, float), np.asarray(y, float)
    if len(t) < 2 or t[-1] - t[0] < marks.average_s:
        return False
    sel = t >= t[-1] - marks.average_s
    c, m = _means(t[sel], y[sel])
    if len(c) < 4:
        return False
    coef, cov = np.polyfit(c, m, 1, cov=True)
    slope, se = abs(float(coef[0])) * 60.0, math.sqrt(max(float(cov[0, 0]), 0.0)) * 60.0
    rise = abs(float(np.mean(m)) - zero_K)
    return rise > 0 and slope <= marks.steady_per_min * rise + 2.0 * se


def _tau(t, y, zero_K: float) -> Optional[float]:
    """Time to 63 % of the final rise (the final rise: the mean of the last fifth of the trace)."""
    final = float(np.mean(y[t >= t[-1] - (t[-1] - t[0]) / 5])) - zero_K
    if final <= 0:
        return None
    f = (np.asarray(y) - zero_K) / final
    i = int(np.argmax(f >= 1 - math.exp(-1)))
    if f[i] < 1 - math.exp(-1):
        return None
    if i == 0:
        return float(t[0])
    return float(t[i - 1] + (t[i] - t[i - 1]) * ((1 - math.exp(-1)) - f[i - 1]) / (f[i] - f[i - 1]))


def _duty(runs: Sequence[float], lt: dict, a: float, b: float) -> float:
    """Laser-on share of [a, b] for lists started at `runs` (s), each t_list long with t_laser_on of marking: the
    gaps between one list's end and the next start count as off."""
    on = sum(max(0.0, min(b, s + lt["t_list"]) - max(a, s)) for s in runs)
    return on / (b - a) * lt["t_laser_on"] / lt["t_list"]


def power_ladder(sup, read_dT: Callable[[], float], flow_Lpm: float, steps: Optional[Sequence[float]] = None,
                 zero_s: float = 300.0, sample_s: float = 1.0, list_s: float = 5.0, max_hold_s: float = 900.0,
                 marks: Marks = MARKS) -> dict:
    """[5] The power ladder into the water-cooled dump (S2, box closed, the laser armed).

    read_dT() is the calorimeter's raw (outlet - inlet) in K, read every sample_s. A zero (laser off, zero_s) comes
    first, again before the first repeated setpoint (after 5 tau of settling), and at the end. At each setpoint the
    beam circles the dump's center (dump_circle_layer, list_s a list, re-started list after list) for at least
    max(hold_min_s, 5 tau + average_s), tau fitted on the first step, and on until the 10 s means are steady (up to
    max_hold_s). The power is the mean rise over the last average_s, zeroed, times m_dot c_p, over the laser-on share
    of that window (the lists' own duty and the gaps between them). Returns the rows, the zeros, tau and
    ladder_table()'s verdict and calibration pairs."""
    m, las = sup.m, sup.cfg.laser
    steps = list(steps if steps is not None else marks.ladder_up_pct + marks.ladder_down_pct)
    k = flow_Lpm / 60e3 * RHO_WATER * CP_WATER

    def run(layer, min_s, max_s, z, fit_tau=False):
        ts, ys, runs, done = [], [], [], {}
        t0 = sup.clock.now()
        nxt = [t0]
        lt = None
        if layer is not None:
            lt = m.scan.load_layer(layer, las)
            sup.scanning = True
            m.scan.start()
            runs.append(0.0)

        def tick():
            now = sup.clock.now()
            e = now - t0
            if now >= nxt[0]:
                ts.append(e)
                ys.append(float(read_dT()))
                nxt[0] += sample_s
                long_enough = e >= min_s
                if long_enough and fit_tau:                 # the first step: 5 tau + average_s, tau fitted as it runs
                    tau_now = _tau(np.array(ts), np.array(ys), z)
                    long_enough = tau_now is not None and e >= 5 * tau_now + marks.average_s
                if (long_enough and (z is None or _steady(ts, ys, z, marks))) or e >= max_s:
                    done["at"] = e
            if "at" not in done and layer is not None and not m.scan.busy():
                m.scan.start()
                runs.append(e)
            return "at" in done

        try:
            sup.wait_until(tick, max_s + 5.0, poll=min(sample_s, 0.25))
        finally:
            if layer is not None:
                sup.wait_until(lambda: not m.scan.busy(), lt["t_list"] + 2.0)
                sup.scanning = False
        return np.array(ts), np.array(ys), lt, runs

    def zero():
        t, y, _, _ = run(None, zero_s, zero_s, None)
        return zero_check(_means(t, y)[1], marks.zero_band_K)

    zeros = [zero()]
    rows, tau, top = [], None, -math.inf
    for i, s in enumerate(steps):
        if s <= top and len(zeros) == 1:                 # the first repeat: let the water settle, zero again
            run(None, 5 * (tau or 30.0), 5 * (tau or 30.0), None)
            zeros.append(zero())
        z = zeros[-1]["zero_K"]
        P_cmd = _table_W(las, s)
        lay = dump_circle_layer(P_cmd, seconds=list_s, index=i)
        hold = marks.hold_min_s if tau is None else max(marks.hold_min_s, 5 * tau + marks.average_s)
        t, y, lt, runs = run(lay, hold, max_hold_s, z, fit_tau=tau is None)
        if tau is None:
            tau = _tau(t, y, z)
        a = t[-1] - marks.average_s
        duty = _duty(runs, lt, a, float(t[-1]))
        rise = float(y[t >= a].mean()) - z
        rows.append(dict(setpoint_pct=float(s), P_cmd_W=round(P_cmd, 2), P_W=round(k * rise / duty, 2),
                         rise_K=round(rise, 4), duty=round(duty, 4), hold_s=round(float(t[-1]), 1),
                         steady=bool(_steady(t, y, z, marks)), repeat=s <= top))
        top = max(top, s)
    run(None, 5 * (tau or 30.0), 5 * (tau or 30.0), None)
    zeros.append(zero())
    res = ladder_table(rows, marks)
    res.update(rows=rows, zeros=zeros, tau_s=None if tau is None else round(tau, 1), flow_Lpm=flow_Lpm,
               zero_shift_K=round(zeros[-1]["zero_K"] - zeros[0]["zero_K"], 4))
    res["zeros_ok"] = all(zz["passed"] for zz in zeros) and abs(res["zero_shift_K"]) <= marks.zero_band_K
    res["passed"] = res["passed"] and res["zeros_ok"] and all(r_["steady"] for r_ in rows)
    sup.log.event("commission", "POWER_LADDER", str({k_: v for k_, v in res.items() if k_ != "rows"}))
    return res


def ladder_table(rows: Sequence[dict], marks: Marks = MARKS) -> dict:
    """[5] The ladder's table: monotone, the repeats within repeat_rel or repeat_abs_W of the first pass, 100 % at
    full_power_min_W or more. calibration is the (setpoint %, W) pairs for config.Laser.calibration."""
    first, repeats = {}, []
    for r in rows:
        s = float(r["setpoint_pct"])
        if s in first:
            repeats.append(r)
        else:
            first[s] = float(r["P_W"])
    table = sorted(first.items())
    monotone = all(b[1] > a[1] for a, b in zip(table, table[1:]))
    rep = []
    for r in repeats:
        p0 = first[float(r["setpoint_pct"])]
        tol = max(marks.repeat_rel * p0, marks.repeat_abs_W)
        rep.append(dict(setpoint_pct=r["setpoint_pct"], first_W=p0, repeat_W=r["P_W"],
                        ok=abs(float(r["P_W"]) - p0) <= tol))
    full = first.get(100.0)
    full_ok = full is None or full >= marks.full_power_min_W
    passed = monotone and all(x["ok"] for x in rep) and full_ok and len(table) >= 2
    return dict(calibration=tuple((s, round(p, 1)) for s, p in table), monotone=monotone, repeats=rep,
                full_power_W=full, full_power_ok=full_ok, passed=passed)


# ------------------------------------------------------------------------------------- [6] the laser's responses
def step_response(t, y, t_edge: Optional[float] = None) -> dict:
    """[6] One edge on the scope: the 10-90 % time (rise or fall) and the delay from the command edge to 10 %. The
    levels before and after are the medians of the first and last tenth of the trace."""
    t, y = np.asarray(t, float), np.asarray(y, float)
    n = max(1, len(y) // 10)
    y0, y1 = float(np.median(y[:n])), float(np.median(y[-n:]))
    if y1 == y0:
        raise ValueError("no step in the trace")
    f = (y - y0) / (y1 - y0)

    def cross(level):
        i = int(np.argmax(f >= level))
        if f[i] < level:
            return math.nan
        return float(t[i]) if i == 0 else float(t[i - 1] + (t[i] - t[i - 1]) * (level - f[i - 1]) / (f[i] - f[i - 1]))

    t10, t90 = cross(0.1), cross(0.9)
    return dict(rising=y1 > y0, t10_90_s=t90 - t10, t10_s=t10, t90_s=t90,
                delay_s=None if t_edge is None else t10 - t_edge)


def modulation_depth(y) -> float:
    """[6] (high - low) / high of a pulsed trace, from its 95th and 5th percentiles."""
    hi, lo = np.percentile(np.asarray(y, float), [95, 5])
    return float((hi - lo) / hi) if hi > 0 else 0.0


def step_response_verdict(gate_rise_s: float, gate_fall_s: float, modulation_50k: float,
                          analog_rise_s: Optional[float] = None, marks: Marks = MARKS) -> dict:
    """[6] Against IPG's 24-pin guide figures. A miss changes the laser delays and rules out mode 3; it isn't a
    reason to return the laser."""
    gate_ok = gate_rise_s <= marks.gate_rise_s and gate_fall_s <= marks.gate_rise_s and \
        modulation_50k >= marks.gate_mod_50k
    analog_ok = None if analog_rise_s is None else analog_rise_s <= marks.analog_rise_s
    return dict(gate_ok=gate_ok, analog_ok=analog_ok, closed_loop_ok=bool(gate_ok and analog_ok),
                note="set the RTC laser delays from the measured times either way")


# ---------------------------------------------------------------------------------- [9], [10] the gas
def o2_step_response(t, ppm, t_switch: float) -> dict:
    """[9] One step of the trace analyzer: t90 from the valve's switch to 90 % of the way from the level before (the
    median of the last tenth before the switch) to the level after (the median of the last tenth of the trace)."""
    t, y = np.asarray(t, float), np.asarray(ppm, float)
    before = y[t < t_switch]
    after = y[t >= t_switch]
    ta = t[t >= t_switch]
    if len(before) < 2 or len(after) < 10:
        raise ValueError("need readings before and after the switch")
    y0 = float(np.median(before[-max(1, len(before) // 10):]))
    y1 = float(np.median(after[-max(1, len(after) // 10):]))
    f = (after - y0) / (y1 - y0)
    i = int(np.argmax(f >= 0.9))
    t90 = math.nan if f[i] < 0.9 else float(ta[i] - t_switch)
    return dict(from_ppm=y0, to_ppm=y1, t90_s=t90)


def o2_verdict(t90_up_s: float, t90_down_s: float, sample_Lpm: float, marks: Marks = MARKS) -> dict:
    """[9] The slower direction against the marks, and the settings to write (Gas.analyzer_t90_s, trace_settle_s)."""
    t90 = max(t90_up_s, t90_down_s)
    lo, hi = marks.sample_Lpm
    flow_ok = lo <= sample_Lpm <= hi
    settings = {}
    if not t90 <= marks.t90_max_s and t90 <= marks.t90_fix_s:
        settings = dict(analyzer_t90_s=round(t90, 1), trace_settle_s=round(3 * t90, 1))
    action = ("pass" if t90 <= marks.t90_max_s and flow_ok else
              "set the analyzer's t90 and settle time from the measurement" if t90 <= marks.t90_fix_s and flow_ok
              else "shorten or narrow the sample line, or move the analyzer closer" if t90 > marks.t90_fix_s
              else "fit the sample pump (parts.csv G8)" if sample_Lpm < lo else "throttle the sample flow")
    return dict(t90_s=t90, flow_ok=flow_ok, settings=settings, action=action,
                passed=t90 <= marks.t90_max_s and flow_ok)


def gas_density(p_kPa: float = 85.6, T_C: float = 20.0, M_kg_mol: float = 0.039948) -> float:
    """kg/m3 of an ideal gas (argon by default) at the box's pressure and temperature."""
    return p_kPa * 1e3 * M_kg_mol / (8.314462618 * (T_C + 273.15))


def crossflow_check(points: Sequence[Tuple[float, float, float, float]], p_box_kPa: float = 85.6,
                    T_C: float = 20.0, blow_test_ok: Optional[bool] = None, z_mm: float = 3.0,
                    M_kg_mol: float = 0.039948, marks: Marks = MARKS) -> dict:
    """[10] points: (x, y, z, dp_Pa) of the total-pressure tube against the box's static tap. Speeds from
    v = sqrt(2 dp / rho) at the box's pressure and temperature; the mean and the low point at z_mm against the CFD,
    and the blow test (None: not done yet)."""
    rho = gas_density(p_box_kPa, T_C, M_kg_mol)
    pts = [(x, y, z, math.sqrt(2 * max(dp, 0.0) / rho)) for x, y, z, dp in points]
    v = np.array([p[3] for p in pts if abs(p[2] - z_mm) < 1e-6])
    if len(v) == 0:
        raise ValueError(f"no points at z = {z_mm} mm")
    mean, low = float(v.mean()), float(v.min())
    lo, hi = marks.crossflow_cfd_m_s * (1 - marks.crossflow_band), marks.crossflow_cfd_m_s * (1 + marks.crossflow_band)
    speed_ok = lo <= mean <= hi
    even_ok = low >= marks.crossflow_low_share * mean
    return dict(rho_kg_m3=round(rho, 4), speeds=[(x, y, z, round(s, 3)) for x, y, z, s in pts],
                mean_m_s=round(mean, 3), low_m_s=round(low, 3), band_m_s=(lo, hi), speed_ok=speed_ok,
                even_ok=even_ok, blow_test_ok=blow_test_ok,
                passed=speed_ok and even_ok and blow_test_ok is True)


# --------------------------------------------------------------------------- [11], [12] thermocouples and cutout
E230_TOL = {"K standard": (2.2, 0.0075), "K special": (1.1, 0.004), "T standard": (1.0, 0.0075),
            "T special": (0.5, 0.004)}           # ASTM E230: the larger of a fixed value and a share of the reading


def e230_tolerance_C(t_C: float, cls: str = "K standard") -> float:
    """[11] ASTM E230 initial tolerance at t_C (C) for a class: 'K standard', 'K special', 'T standard' or
    'T special'."""
    a, b = E230_TOL[cls]
    return max(a, b * abs(t_C))


def boiling_point_C(p_kPa: float = 85.6) -> float:
    """[11] Water's boiling point at station pressure p_kPa (Antoine, NIST WebBook, Bridgeman and Aldrich 1964,
    344-373 K): 95.3 C at Provo's 85.6 kPa, 100.0 C at 101.325 kPa."""
    return 1663.125 / (5.08354 - math.log10(p_kPa / 100.0)) + 45.622 - 273.15


def warm_tip_check(channel: str, rises_K: Dict[str, float], marks: Marks = MARKS) -> dict:
    """[11] Warm one probe's tip: its channel must rise warm_rise_K or more, every other channel move less than
    warm_other_K, and none fall (a channel that falls is reversed)."""
    own = rises_K.get(channel)
    others = {k: v for k, v in rises_K.items() if k != channel}
    reversed_ = [k for k, v in rises_K.items() if v < -marks.warm_other_K]
    crossed = [k for k, v in others.items() if abs(v) >= marks.warm_other_K]
    ok = own is not None and own >= marks.warm_rise_K and not crossed and not reversed_
    return dict(channel=channel, rise_K=own, crossed=crossed, reversed=reversed_, passed=ok)


def fixed_point_check(readings: Dict[str, Tuple[str, Optional[float], Optional[float]]], p_kPa: float = 85.6) -> dict:
    """[11] Ice point and local boiling point, probe -> (class, ice reading C, boiling reading C): each within its
    ASTM E230 class tolerance. Returns each probe's offsets too (the SOLOs' PV offset is minus the ice error)."""
    tb = boiling_point_C(p_kPa)
    rows = {}
    for name, (cls, ice, boil) in readings.items():
        e_ice = None if ice is None else ice - 0.0
        e_b = None if boil is None else boil - tb
        ok = all(e is None or abs(e) <= e230_tolerance_C(t, cls) for e, t in ((e_ice, 0.0), (e_b, tb)))
        rows[name] = dict(cls=cls, ice_error_K=e_ice, boil_error_K=e_b, passed=ok and (ice is not None or
                                                                                   boil is not None))
    return dict(boiling_C=round(tb, 2), rows=rows, passed=bool(rows) and all(r["passed"] for r in rows.values()))


def hot_agreement(readings_C: Dict[str, float], marks: Marks = MARKS) -> dict:
    """[11] At a steady 200 C: the plate, block and limit probes within hot_agree_K of each other."""
    v = [x for x in readings_C.values() if x is not None and math.isfinite(x)]
    spread = max(v) - min(v) if len(v) == len(readings_C) and v else math.inf
    return dict(spread_K=spread, passed=spread <= marks.hot_agree_K)


def heater_cutout_test(sup, operate: Callable[[str, Optional[float]], None], test_C: float = MARKS.cutout_test_C,
                       timeout_s: float = 3600.0, marks: Marks = MARKS) -> dict:
    """[12] Prove the CN708 cutout at a lowered setpoint, then ftctl's soft limit under it, then restore both.

    operate('cn708_set', C): a person sets the CN708's setpoint to C (and reads it back); operate('cn708_reset', None):
    a person presses its reset. config.Thermal.limit_C mirrors the CN708's setting while the test runs (the
    simulation's CN708 reads it); soft_limit_C is set 10 K above the test setpoint for the cutout, then 10 K under it
    for the soft limit. Both are restored, and the CN708 set back, even if the test fails. Never heats the plate past
    cutout_plate_max_C."""
    m, th0 = sup.m, sup.cfg.thermal
    res = dict(test_C=test_C)

    def heat(sv):
        for z in (m.plate, m.block):
            z.set_sv(sv)
            z.run(True)
        sup.set_out("HEAT_EN", True)
        sup.heating = True

    def off():
        for z in (m.plate, m.block):
            z.run(False)
        sup.set_out("HEAT_EN", False)
        sup.heating = False

    def hottest():
        return max(sup.snap.get("plate_C", -math.inf), sup.snap.get("block_C", -math.inf))

    def run_until_fault():
        try:
            sup.wait_until(lambda: hottest() >= marks.cutout_plate_max_C, timeout_s, poll=0.5)
        except Fault as f:
            return f.code, hottest()
        return None, hottest()

    try:
        operate("cn708_set", test_C)
        sup.cfg.thermal = replace(th0, limit_C=test_C, soft_limit_C=test_C + 10.0)
        sup.log.event("commission", "CUTOUT_TEST", f"CN708 at {test_C:g} C, soft limit {test_C + 10:g} C")
        heat(test_C + 15.0)
        code, T = run_until_fault()
        off()
        res.update(trip_code=None if code is None else code.name, trip_C=round(T, 1),
                   trip_ok=code == Code.LIMIT_TRIPPED and abs(T - test_C) <= marks.cutout_tol_K)
        sup.wait_until(lambda: hottest() < test_C - 15.0, timeout_s, poll=1.0)
        res["latched"] = not sup.snap["LIMIT_OK"]
        operate("cn708_reset", None)
        res["reset_ok"] = sup.wait_until(lambda: sup.snap["LIMIT_OK"], 300.0, poll=0.5)
        sup.cfg.thermal = replace(th0, limit_C=test_C, soft_limit_C=test_C - 10.0)
        sup.log.event("commission", "CUTOUT_TEST", f"soft limit {test_C - 10:g} C under the CN708's {test_C:g} C")
        heat(test_C + 15.0)
        code2, T2 = run_until_fault()
        off()
        res.update(soft_code=None if code2 is None else code2.name, soft_C=round(T2, 1),
                   soft_ok=code2 == Code.PLATE_OVERTEMP and T2 < test_C)
    finally:
        off()
        sup.cfg.thermal = th0
        operate("cn708_set", th0.limit_C)
    res["passed"] = all(bool(res.get(k)) for k in ("trip_ok", "latched", "reset_ok", "soft_ok"))
    sup.log.event("commission", "CUTOUT_TEST", str(res))
    return res


# ------------------------------------------------------------------------------------------- [13] the cover slide
def slide_loss(p_new_W: Sequence[float], p_used_W: Sequence[float], marks: Marks = MARKS) -> dict:
    """[13] Calorimetric readings at 300 W, alternating new and used slides: the loss, its 1 sigma from the readings'
    scatter, and the action."""
    a, b = np.asarray(p_new_W, float), np.asarray(p_used_W, float)
    ra, rb = a.mean(), b.mean()
    loss = float(1.0 - rb / ra)
    se = math.sqrt(((a.var(ddof=1) / len(a)) if len(a) > 1 else 0.0) / ra ** 2 +
                   ((b.var(ddof=1) / len(b)) if len(b) > 1 else 0.0) / rb ** 2)
    if loss < marks.slide_keep:
        action = "keep"
    elif loss < marks.slide_retire:
        action = "clean it as its maker allows, and measure again"
    elif loss < marks.slide_never:
        action = "retire the slide"
    else:
        action = "retire the slide (past 5 %: never run a slide like this)"
    return dict(loss=round(loss, 4), u_loss=round(se, 4), action=action, keep=loss < marks.slide_keep)


# ---------------------------------------------------------------------------------- [14] rung 1, the bare plate
def table_model(rows: Sequence[dict]) -> Callable[[float, float, float], float]:
    """model(P_W, v_m_s, A) -> width (um), interpolated (linear in A) in a table such as commissioning/out/
    marks.json's rung-1 rows (keys P_W, v_m_s, W_um_A<A>). Outside the table's A range it holds the end value."""
    tab = {}
    for r in rows:
        As = sorted((float(k[6:]), float(v)) for k, v in r.items() if k.startswith("W_um_A"))
        tab[(float(r["P_W"]), float(r["v_m_s"]))] = As

    def model(P, v, A):
        pts = tab[(float(P), float(v))]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return float(np.interp(A, xs, ys))
    return model


def rung1_fit(rows: Sequence[dict], model: Callable[[float, float, float], float], placement: Optional[dict] = None,
              sta_clear: bool = True, A_grid=None, marks: Marks = MARKS) -> dict:
    """[14] One absorptivity for every bare-plate line that melted, and the rung's marks.

    rows: dicts with P_W, v_m_s, W_um (measured width; 0 or None: no track) and, optionally, continuous (the share of
    the line's length that is a continuous track). model(P_W, v_m_s, A) is the modeled width in um (0: no melt), e.g.
    process/meltpool.py's track(AL6061, P, v, A, 25)['W_um'], or table_model(). The fit minimizes the RMS of
    log(measured / modeled) over the lines that melted, a modeled 0 counted as 5 um. placement: optional dict of the
    measured pitch_mm, length_mm and center_offset_mm."""
    A_grid = np.exp(np.linspace(math.log(0.02), math.log(1.0), 400)) if A_grid is None else np.asarray(A_grid)
    melted = [r for r in rows if (r.get("W_um") or 0) > 0]
    if len(melted) < 3:
        raise ValueError("fewer than 3 lines melted: nothing to fit")

    def resid(A):
        return np.array([math.log(r["W_um"] / max(model(r["P_W"], r["v_m_s"], A), 5.0)) for r in melted])

    costs = [float(np.sqrt(np.mean(resid(A) ** 2))) for A in A_grid]
    A_fit = float(A_grid[int(np.argmin(costs))])
    rms = min(costs)
    # trend: width rises with power at each speed and falls with speed at each power (within the reading's scatter)
    tol = marks.rung1_trend_tol
    trend_bad = []
    for key, other in (("v_m_s", "P_W"), ("P_W", "v_m_s")):
        groups = {}
        for r in melted:
            groups.setdefault(r[key], []).append(r)
        for g, rs in groups.items():
            rs = sorted(rs, key=lambda r: r[other])
            for a, b in zip(rs, rs[1:]):
                bad = (b["W_um"] < a["W_um"] * (1 - tol)) if other == "P_W" else (b["W_um"] > a["W_um"] * (1 + tol))
                if bad:
                    trend_bad.append((a["P_W"], a["v_m_s"], b["P_W"], b["v_m_s"]))
    # continuity: every line the fitted model says melts is a continuous track over rung1_continuous of its length
    gaps = []
    for r in rows:
        if model(r["P_W"], r["v_m_s"], A_fit) > 0:
            share = r.get("continuous", 1.0 if (r.get("W_um") or 0) > 0 else 0.0)
            if share < marks.rung1_continuous:
                gaps.append((r["P_W"], r["v_m_s"], share))
    place_ok = True
    if placement is not None:
        place_ok = (abs(placement.get("pitch_mm", 1.5) - 1.5) <= marks.rung1_pitch_tol_mm and
                    abs(placement.get("length_mm", 10.0) - 10.0) <= marks.rung1_length_tol_mm and
                    abs(placement.get("center_offset_mm", 0.0)) <= marks.rung1_center_tol_mm)
    A_ok = marks.rung1_A[0] <= A_fit <= marks.rung1_A[1]
    passed = place_ok and sta_clear and not trend_bad and rms <= marks.rung1_rms_log and A_ok and not gaps
    return dict(A=round(A_fit, 4), rms_log=round(rms, 4), n_fit=len(melted), A_ok=A_ok, trend_breaks=trend_bad,
                not_continuous=gaps, placement_ok=place_ok, sta_clear=sta_clear, passed=passed,
                note=None if A_ok else "recheck the power table, the focus and the surface before blaming the model")


# ----------------------------------------------------------------------------------- [15] single-layer pads
def pad_layer(cfg, pads: Sequence[tuple] = PADS, centers: Sequence[tuple] = PAD_CENTERS, size_mm: float = 5.0,
              contour=(150.0, 800.0), state: str = "FT-1", bed: str = "d40", layer_mm: float = 0.030,
              index: int = 0) -> Layer:
    """[15] Six 5 x 5 mm pads on one layer: (name, P_W, v_mm_s, hatch_mm) at each center, hatch along X from +Y to
    -Y, one contour each (kind 1). The hatch is turned toward the lens axis (backref.make_inward); the layer must pass
    the scan-field check for state and bed and the back-reflection rules, or this raises ValueError."""
    segs, P, v, kind, part = [], [], [], [], []
    for i, ((_, Pw, vv, h), (cx, cy)) in enumerate(zip(pads, centers)):
        x0, x1, y0, y1 = cx - size_mm / 2, cx + size_mm / 2, cy - size_mm / 2, cy + size_mm / 2
        ys = np.arange(y1 - h / 2, y0, -h)
        for y in ys:
            segs.append((x0 + h / 2, y, x1 - h / 2, y))
            P.append(Pw)
            v.append(vv)
            kind.append(0)
            part.append(i)
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            segs.append((*a, *b))
            P.append(contour[0])
            v.append(contour[1])
            kind.append(1)
            part.append(i)
    lay = Layer(index, layer_mm, np.array(segs, float), np.array(P, float), np.array(v, float),
                np.array(kind, np.uint8), np.array(part, np.uint8))
    axis = backref.axis_xy(cfg.scan)
    lay = backref.make_inward(lay, axis, cfg.backref.min_angle_deg)
    errors = fieldcheck.check_layer(scan_field(state, bed), lay) + backref.check_layer(cfg.backref, axis, lay)[0]
    if errors:
        raise ValueError("pad layer refused: " + "; ".join(errors))
    return lay


def tang_value(W_um: float, D_um: float, hatch_mm: float, layer_um: float = 30.0) -> float:
    """Tang, Pistorius and Beuth 2017: (H/W)^2 + (t/D)^2; full overlap at 1 or less (process/meltpool.py)."""
    return (hatch_mm * 1e3 / W_um) ** 2 + (layer_um / D_um) ** 2


def pad_verdict(results: Dict[str, dict], pads: Sequence[tuple] = PADS, marks: Marks = MARKS) -> dict:
    """[15] results: pad name -> dict(cover (share of the area that is continuous), balling (bool), lift_mm, and
    tang (measured on the section; optional)). A pad passes at pad_cover or more, no balling, lifted no more than
    pad_lift_mm, and a measured Tang value of 1 or less. The hatch carried to rung 4: the largest at the cube set's
    power and speed whose pad passes (with a measured Tang of pad_tang or less), capped at pad_hatch_cap_mm."""
    per = {}
    for name, Pw, vv, h in pads:
        r = results.get(name)
        if r is None:
            continue
        tang = r.get("tang")
        ok = (r.get("cover", 0.0) >= marks.pad_cover and not r.get("balling", False)
              and r.get("lift_mm", 0.0) <= marks.pad_lift_mm and (tang is None or tang <= 1.0))
        per[name] = dict(P_W=Pw, v_mm_s=vv, hatch_mm=h, tang=tang, passed=ok)
    P0, v0 = pads[1][1], pads[1][2]                      # pad B: the cube set
    same = [p for p in per.values() if p["P_W"] == P0 and p["v_mm_s"] == v0]
    # a section over pad_tang rules out its hatch and every wider one (Tang's sum grows with the hatch)
    over = [p["hatch_mm"] for p in same if p["tang"] is not None and p["tang"] > marks.pad_tang]
    ceiling = min(over) if over else math.inf
    carry = [p["hatch_mm"] for p in same if p["passed"] and p["hatch_mm"] < ceiling]
    hatch = min(max(carry), marks.pad_hatch_cap_mm) if carry else None
    return dict(pads=per, hatch_for_rung4_mm=hatch, passed=hatch is not None)


# ------------------------------------------------------------------------------------------- [17] the coupons
def water_density_g_cm3(t_C: float) -> float:
    """Air-free water at 1 atm (Tanaka et al. 2001, Metrologia 38: 301), g/cm3."""
    a1, a2, a3, a4, a5 = -3.983035, 301.797, 522528.9, 69.34881, 999.974950
    return a5 * (1 - (t_C + a1) ** 2 * (t_C + a2) / (a3 * (t_C + a4))) / 1e3


def coupon_density(m_air_g: float, m_water_g: float, water_C: float = 22.0, rho_air_g_cm3: float = 0.0012) -> float:
    """[17] ASTM B311 Archimedes density (g/cm3) from the dry mass in air and the apparent mass in water, with the
    water's density at water_C and the air's buoyancy."""
    rho_w = water_density_g_cm3(water_C)
    return m_air_g * (rho_w - rho_air_g_cm3) / (m_air_g - m_water_g) + rho_air_g_cm3


# The first build's cubes and their parameter sets (process/out/build_first_coupons_15mm.npz meta): the three 10 mm
# cubes bracket the starting set, the two 5 mm cubes repeat it.
FIRST_BUILD_SETS = {"A": "nominal", "B": "wide", "C": "slow", "d": "nominal", "e": "nominal"}


def coupon_verdict(densities_g_cm3: Dict[str, float], section_porosity: Optional[Dict[str, float]] = None,
                   cracks: bool = False, completed: bool = True, sets: Optional[Dict[str, str]] = None,
                   judged: str = "nominal", marks: Marks = MARKS) -> dict:
    """[17] Each cube at rel_density_min of rho_ref or more by Archimedes; each sectioned cube at
    section_porosity_max or less above the first 0.3 mm; no cracks; the build completed. The section decides when it
    and the Archimedes figure disagree (the reference density is uncertain by about 0.4 %).

    sets maps each cube to its parameter set (FIRST_BUILD_SETS for the first build). The rung is judged on the cubes of
    the `judged` set; the others are scored for the record and don't fail it. If the judged set fails and another set's
    cubes all pass, next_set names it: the next build runs it on every cube and is judged on it. With sets None,
    every cube is judged."""
    rel = {k: v / marks.rho_ref_g_cm3 for k, v in densities_g_cm3.items()}
    arch_ok = {k: r >= marks.rel_density_min for k, r in rel.items()}
    sec = section_porosity or {}
    sec_ok = {k: p <= marks.section_porosity_max for k, p in sec.items()}
    decided = {k: sec_ok.get(k, arch_ok.get(k, True)) for k in set(rel) | set(sec)}
    of = (lambda k: sets.get(k, "?")) if sets else (lambda k: judged)
    by_set: Dict[str, bool] = {}
    for k, ok in decided.items():
        by_set[of(k)] = by_set.get(of(k), True) and ok
    judged_ok = by_set.get(judged)
    passed = bool(judged_ok) and not cracks and completed
    next_set = None
    if not passed and not cracks and completed:
        better = [n for n, ok in sorted(by_set.items()) if ok and n != judged]
        next_set = better[0] if better else None
    return dict(relative_density={k: round(r, 4) for k, r in rel.items()}, archimedes_ok=arch_ok, section_ok=sec_ok,
                set_ok=by_set, judged=judged, next_set=next_set, cracks=cracks, completed=completed, passed=passed)


def chain_proof_test(sup, devices=("estop", "key", "lid", "beam_tube"),
                     operate: Optional[Callable[[str, bool], None]] = None, timeout: float = 120.0) -> List[dict]:
    """Daily: with the laser off, each device alone opens the chain (SAFETY_OK drops), then the chain re-arms.
    operate(device, open) is the operator (or the simulation)."""
    sup.m.laser.emission(False)
    sup.armed = False                    # the chain is about to open on purpose
    out = []
    for dev in devices:
        sup.log.event("prompt", f"PROOF_{dev.upper()}", f"open the {dev} alone")
        operate(dev, True)
        dropped = sup.wait_until(lambda: not sup.snap["SAFETY_OK"], timeout, poll=0.2)
        operate(dev, False)
        sup.ask("safety_reset", "close it again and press SAFETY RESET", lambda: sup.snap["SAFETY_OK"], timeout)
        out.append(dict(device=dev, opened_chain=dropped))
    return out
