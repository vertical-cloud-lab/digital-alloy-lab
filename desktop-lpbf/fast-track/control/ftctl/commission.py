"""Commissioning routines (README, arrival and commissioning checks). Each runs on the real machine or the simulation.

- focus_ladder: first light. Short lines at ~50 W on an anodised or bead-blasted plate, off the field centre (so a
  back-reflection travels back off-axis), one line per plate height (Edison round 2: first powered tests ~50 W).
  The heights run 8 mm either side of the powder plane in 1 mm steps, as far as the piston reaches (FT-1 audit 3 F3:
  the beam's Rayleigh range is about 3.9 mm, so the old ladder of -1 to +1 mm showed five lines that look alike).
  fit_focus turns the lines' measured widths into the focus's height and a pass or fail.
- hot_piston_test: 10 full strokes at 200 C, then the stall margin: the stroke repeated at falling motor run current
  until it stalls (Zaber flag FS). Thrust scales with current, so the lowest current that still moves the piston
  gives the hot O-ring drag plus the plate's weight, against the X-VSR20A's 100 N continuous thrust.
- dose_calibration (#413): the hopper's dose weighed at several pulse lengths with the lot to be used, the plate level
  with the well top so the whole dose reaches the overflow cup; a line fit gives the pulse for the target dose, and
  the strokes with no pulse show whether the lot runs free through the slit (then fit the shutter, parts.csv M3s).
- dose_spread_test: 20 dose-and-spread cycles with the real powder; each dose weighed; coefficient of variation < 15 %.
- chain_proof_test: operate each safety device alone and check the chain opens and re-arms (a stuck contact is only
  revealed by operating its own device alone; ftctl.interlock), and that the lid's own input (LID_CLOSED) reads it.

Each routine runs outside Supervisor.run(), so it brings its own safe stop: a fault or an exception inside it (the lid
opened, the E-stop pressed, a thermocouple lost, Ctrl-C) runs Supervisor.safe_stop, as run() would, before it is raised
to the caller (the C-38 recheck: before this a fault left the heaters on, and the stall-margin test took a lid fault for
a stall and carried on).
"""
from __future__ import annotations

import functools
import math
import statistics
from dataclasses import replace
from typing import Callable, Iterable, List, Optional

import numpy as np

from .faults import Code, Fault
from .scanprog import Layer


def _safe_stop_on_fault(routine):
    """Run a commissioning routine as run() runs a build: any fault or exception raised inside it goes through
    sup.safe_stop (the list stopped, EMOFF, both stages stopped, the vibrator and the heaters off, the state STOPPED)
    and is then raised to the caller. A Ctrl-C is an OPERATOR_STOP."""
    @functools.wraps(routine)
    def guarded(sup, *args, **kwargs):
        try:
            return routine(sup, *args, **kwargs)
        except Fault as f:
            f.t = f.t or sup.clock.now()
            sup.safe_stop(f)
            raise
        except KeyboardInterrupt:
            sup.safe_stop(Fault(Code.OPERATOR_STOP, f"Ctrl-C in {routine.__name__}", sup.clock.now()))
            raise
        except BaseException as e:
            sup.safe_stop(Fault(Code.INTERNAL_ERROR, f"{routine.__name__}: unexpected: {e!r}", sup.clock.now()))
            raise
    return guarded


def ladder_layer(P_W: float = 50.0, v_mm_s: float = 500.0, x0: float = 8.0, y: float = 0.0, length: float = 5.0,
                 index: int = 0) -> Layer:
    # marked from x0 + length back to x0: toward the lens axis's side (x = 0), so the melt pool's front wall leans
    # away from the lens (issue 451, backref.py's direction rule)
    segs = np.array([[x0 + length, y, x0, y]] if x0 + length / 2 >= 0 else [[x0, y, x0 + length, y]])
    return Layer(index, 0.0, segs, np.array([P_W]), np.array([v_mm_s]), np.zeros(1, np.uint8), np.zeros(1, np.uint8))


FOCUS_SPAN_MM = 8.0     # the ladder reaches this far either side of the powder plane: about two Rayleigh ranges
FOCUS_STEP_MM = 1.0
FOCUS_TOL_MM = 1.0      # pass mark: the fitted focus within this of the powder plane (the spot is then within 3.3 %)


def focus_heights(motion, span_mm: float = FOCUS_SPAN_MM, step_mm: float = FOCUS_STEP_MM) -> tuple:
    """Plate heights for the focus ladder, in mm from the build-start height (+ is up, toward the lens): every
    step_mm over +/- span_mm, less the heights the piston cannot reach."""
    n = int(round(span_mm / step_mm))
    lo = motion.piston_min_mm - motion.piston_build_start_mm
    hi = motion.piston_travel_mm - motion.piston_build_start_mm
    return tuple(z for z in (i * step_mm for i in range(-n, n + 1)) if lo <= z <= hi)


def fit_focus(dz_mm, widths_um, tol_mm: float = FOCUS_TOL_MM) -> dict:
    """Where the focus is, from the measured widths of the ladder's lines (read under a microscope, to 5 um or
    better). A Gaussian beam's width follows w^2 = w0^2 (1 + ((z - z0) / zR)^2), a parabola in z, so a least-squares
    parabola through width^2 gives the focus height z0, the narrowest width and the Rayleigh range.

    focus_mm is in the ladder's own heights: + means the narrowest line was burned with the plate above the powder
    plane, so the focus sits that far above the plane and the head has to come down by as much. ok is True when the
    focus lies inside the ladder and within tol_mm of the powder plane."""
    z = np.asarray(list(dz_mm), float)
    w2 = np.asarray(list(widths_um), float) ** 2
    if z.shape != w2.shape or len(z) < 5 or float(np.ptp(z)) < 4.0:
        raise ValueError("fit_focus needs one width per height, at five or more heights spread over 4 mm or more: "
                         "the lines of a shorter ladder look alike (Rayleigh range about 3.9 mm)")
    c, b, a = (float(v) for v in np.polyfit(z, w2, 2))
    if c <= 0:
        return dict(ok=False, focus_mm=float("nan"), inside=False, waist_um=float("nan"), rayleigh_mm=float("nan"),
                    why="the widths do not open out on both sides: the focus is outside the ladder")
    z0 = -b / (2 * c)
    w0sq = a - b * b / (4 * c)
    inside = bool(z.min() <= z0 <= z.max())
    ok = inside and abs(z0) <= tol_mm
    why = ("" if ok else f"the focus is {abs(z0):.1f} mm {'above' if z0 > 0 else 'below'} the powder plane: move the "
           f"head {'down' if z0 > 0 else 'up'} by that much and run the ladder again" if inside
           else "the narrowest line is at the ladder's end: the focus is outside it")
    return dict(ok=ok, focus_mm=z0, inside=inside, waist_um=math.sqrt(w0sq) if w0sq > 0 else float("nan"),
                rayleigh_mm=math.sqrt(w0sq / c) if w0sq > 0 else float("nan"), why=why)


@_safe_stop_on_fault
def focus_ladder(sup, dz_mm=None, P_W: float = 50.0, v_mm_s: float = 500.0,
                 x0: float = 8.0, pitch: float = 1.5) -> List[dict]:
    """One 5 mm line per plate height, stacked in y, starting x0 mm off the field centre. The plate must be bare
    (no powder); the supervisor must be armed (READY). With no heights given it uses focus_heights: -8 to +8 mm in
    1 mm steps, as far as the piston reaches. Measure each line's width and give them to fit_focus."""
    m, mo = sup.m, sup.cfg.motion
    if dz_mm is None:
        dz_mm = focus_heights(mo)
    dz_mm = tuple(float(z) for z in dz_mm)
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
    sup.log.event("commission", "FOCUS_LADDER", f"{len(out)} lines at {P_W:.0f} W, x0 = {x0} mm, plate heights "
                  f"{min(dz_mm):+.1f} to {max(dz_mm):+.1f} mm about the build start")
    return out


@_safe_stop_on_fault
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
    try:
        for frac in currents:
            m.piston.set_run_current(frac)
            try:
                sup.move(m.piston, bottom, mo.piston_step_speed)
                sup.move(m.piston, top, mo.piston_step_speed)
                lowest_ok = frac
            except Fault as f:
                if f.code != Code.STAGE_FAULT:   # a stall is a STAGE_FAULT; the lid, the E-stop or anything else is
                    raise                        # not, and ends the test (C-38 recheck)
                m.piston.clear_flags()
                break
    finally:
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


@_safe_stop_on_fault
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


@_safe_stop_on_fault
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


@_safe_stop_on_fault
def chain_proof_test(sup, devices=("estop", "key", "lid", "beam_tube"),
                     operate: Optional[Callable[[str, bool], None]] = None, timeout: float = 120.0) -> List[dict]:
    """Daily: with the laser off, each device alone opens the chain (SAFETY_OK drops), then the chain re-arms.
    operate(device, open) is the operator (or the simulation).

    The heaters are switched off first and stay off: heat again afterwards.

    The lid also has its own input, LID_CLOSED, which is what stops the stages and the heaters before the laser is armed
    (C-38). Its row carries lid_input: True if LID_CLOSED read low with the lid open (and a LID_INPUT warning if not: an
    input stuck closed, which the chain's own test can't show)."""
    sup.m.laser.emission(False)
    sup.armed = False                    # the chain is about to open on purpose
    if sup.heating:                      # and so is the lid: nothing heats with it open, in this test either (run
        sup.heaters(False)               # after start-up, it used to leave the plate heating at 200 C, lid open)
        sup.log.event("info", "PROOF_HEAT_OFF", "heaters off for the chain proof test: the lid is opened in it")
    sup.chain_test = True                # and so are the lid and the E-stop: no lid or E-stop fault during the test
    out = []                             # (Supervisor._check_lid_estop). Nothing here moves a stage
    try:
        for dev in devices:
            sup.log.event("prompt", f"PROOF_{dev.upper()}", f"open the {dev} alone")
            operate(dev, True)
            dropped = sup.wait_until(lambda: not sup.snap["SAFETY_OK"], timeout, poll=0.2)
            row = dict(device=dev, opened_chain=dropped)
            if dev == "lid":
                row["lid_input"] = sup.wait_until(lambda: not sup.snap["LID_CLOSED"], 1.0, poll=0.2)
                if not row["lid_input"]:
                    sup.log.event("warning", "LID_INPUT", "the lid was opened and LID_CLOSED still read closed: the "
                                                          "lid's own input (or its opto channel) is stuck, so an open "
                                                          "lid would not stop the stages or the heaters before arming")
            operate(dev, False)
            sup.ask("safety_reset", "close it again and press SAFETY RESET", lambda: sup.snap["SAFETY_OK"], timeout)
            out.append(row)
    finally:
        sup.chain_test = False
    return out
