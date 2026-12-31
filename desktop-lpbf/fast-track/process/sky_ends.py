"""Does the scan controller's sky-writing leave gaps or double-melted ends on FT-1's lines? A galvo model says.

The records the driver sends (control/ftctl/hw/xy2.py, Xy2Scan.build_records) are run frame by frame as the
controller's executor runs them (xy2.render, which the firmware's C executor matches frame by frame), the commanded
position goes through a model of the hurrySCAN 25's servo, and for every mark run this measures where the beam is when
the gate turns on and off, how fast it is moving then, and the energy it leaves per unit length near each end. It
compares sky-writing with the RTC-style laser delays and sweeps the sky-writing settings for ones that leave neither a
gap nor an over-melted end.

    /tmp/venv/bin/python desktop-lpbf/fast-track/process/sky_ends.py    # about 1.5 min on 4 cores, 4 on one

writes out/sky_ends.json and img/sky-ends.png. From other code (process/ on sys.path):

    from sky_ends import end_metrics, galvo_path
    m = end_metrics(blob, K16)                    # per run: start and end errors, speeds, energy-per-length peaks
    p = galvo_path(blob, K16, step_s=10e-6)       # the beam's t, x, y (mm) and gate, e.g. for an animation

`blob` is what Xy2Scan.build_records returns first; K16 = Config().scan.K() / 16 bits per mm.

The galvo model. An estimate: nothing here is measured on FT-1's head yet.
- Input: the commanded position of each 10 us frame (render's x, y, before the correction table), taking effect at
  the end of its frame (the head latches a frame once it has shifted in), linear between frames. The list starts
  with the mirrors at rest where it starts (the park point unless given).
- cd2, the main model: a critically damped 2nd-order servo with wn = 4000 rad/s. Its lag on a ramp is 2/wn = 0.50 ms,
  the hurrySCAN 25's tracking error (process/scan_program.py, Timing), and a step settles to 10 % in 0.97 ms
  (SCANLAB's 0.90 ms step response is a 1 %-of-full-scale step settling to 0.1 % of full scale, 10 % of the step).
- Sensitivities with the same 0.50 ms ramp lag: lag1, a 1st-order lag with tau = 0.5 ms; ud2, a 2nd-order servo with
  zeta = 0.7 (wn = 2800 rad/s), which overshoots.
- Exact for a piecewise-linear input: a first-order hold at the frames and exact sub-steps to the gate's 0.5 us cells,
  so there is no integration error. Both axes alike and independent; no current, speed or acceleration limit (a
  real head saturates on long jumps, which would make the settling after them slower than modeled here).
- The laser is on in every 0.5 us cell the gate is on, at that frame's power, with no rise time of its own. A laser
  that follows its gate d later at both edges (a fiber laser takes of order 10-20 us) moves both ends the same way:
  the best timelag is then 0.50 ms minus d. end_metrics(laser_delay_s=d) models that.
- The melt is taken where the beam's center is: where the gate turns on and off, and the energy per unit length
  along the line, P dt binned by the beam center's position along it. The pool's own size is used only to judge a
  gap: a gap between two ends wider than about a pool half-width (88 um for the cube set, 73 um for the contour,
  out/process_window.json) is taken as unmelted powder.

The metrics, per mark run (a polyline the driver marks with one gate window):
- start_um: where the beam is, along the line, when the gate turns on, from the intended start. Positive: the melt
  begins after the start (a gap); negative: before it (an overshoot). end_um: the same when the gate turns off, from
  the intended end. Positive: past the end (an overshoot); negative: short of it (a shortfall, a gap).
  lat_start_um, lat_end_um: the same sideways (+ to the left of the travel).
- v_on, v_off: the beam's speed along the line at those two moments over the mark speed.
- peak_start, peak_end: the largest energy per unit length within 0.5 mm of the start or end (5 um bins) over the
  nominal P/v (1.0 is one pass at speed); peak_*_76um averages over the beam's 76 um diameter first (which dilutes a
  piece shorter than that).
- corners (runs of several segments): how close the beam comes to each inside corner (rounding_um), its least speed
  there, and the energy within a pool half-width of that closest point over that of one straight pass at speed. A
  closed run's start and end meet at one corner: closing_energy_ratio is the energy within a pool half-width of it.
- Where two pieces of a hatch line meet head-on (the inward turn splits a line at the foot of the perpendicular from
  the lens axis, and both halves end there, 10 um apart in the committed programs): the gap between where the two
  gates turn off, the energy around the meeting point over one pass, and the energy per unit length across it.

The cases: (a) the RTC-style laser delays of scan_program's Timing (laser on 250 us, off 500 us, mark delay 550 us,
polygon delay 250 us, jump delay 300-700 us); (b) sky-writing with the driver tests' settings, which the programs
carried until this analysis chose (c) (run-in 200 us, run-out 200 us, timelag 250 us); (c) a sweep of the run-in (100-2000 us) and the
timelag (200-700 us), the run-out being the timelag. The test lines: one 10 mm hatch line at 255 W and 1.25 m/s; a
meander of five such lines 0.1 mm apart; a 10 x 10 mm contour at 150 W and 0.8 m/s; two pieces meeting head-on 0, 5
and 10 um apart; pieces 0.03 and 0.3 mm long; and three short hatch pieces 0.1 mm apart run the same way, as at a
coupon's corner, 0.25-0.41 mm long and each just over a whole number of frames (the controller marks such a piece up
to one frame in n slower, and the short jump back before each leaves the mirrors less time to settle: these are the
programs' slowest starts). Candidates, the passing settings in order of the time they add per run, are then checked
on layers 1-10 of the committed coupon programs (out/build_first_coupons_15mm.npz and its at-keepout-15 variant), and
the first that passes there on every layer of both (1000 layers, about 400 000 runs) is the pick. Layer 1 of each
program is then run under (a), (b) and (c).

Frames. The controller gives every move ceil(length / speed) frames, and the driver sizes the run-in and run-out as
run_x_s x the mark speed, in whole bits. A run-in or run-out of a whole number of frames n then comes out n + 1 frames
long on about half the lines, up to 1/n slower than the mark speed (2 % at 50 frames), and the beam's speed at the
gate's edges flickers with the line's coordinates. So the sweep sets each a quarter frame (2.5 us) under its frame
count (sky_of), which gives n frames at 99-100 % of the mark speed for any line direction at 0.8 m/s and faster; the
JSON also gives what the round values do. (The driver could size these moves in whole frames itself.)
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time
from dataclasses import asdict
from functools import lru_cache
from typing import Dict, List, Optional, Sequence

import numpy as np
from scipy import linalg, signal

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
IMG = HERE / "img"
CONTROL = HERE.parent / "control"
for _p in (str(CONTROL), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from ftctl import backref, scanprog  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from scan_program import PSETS, Timing  # noqa: E402

TICK = xy2.TICK                         # one XY2-100 frame, 10 us
NC = xy2.CELLS                          # gate cells a frame
H = TICK / NC                           # one gate cell, 0.5 us
TRACKING_S = Timing().tracking_error    # hurrySCAN 25: 0.50 ms
MODELS = {
    "cd2": dict(order=2, zeta=1.0, wn=2.0 / TRACKING_S,
                text="critically damped 2nd order, wn 4000 rad/s (ramp lag 0.50 ms)"),
    "lag1": dict(order=1, tau=TRACKING_S, text="1st-order lag, tau 0.50 ms (ramp lag 0.50 ms)"),
    "ud2": dict(order=2, zeta=0.7, wn=2.0 * 0.7 / TRACKING_S,
                text="2nd order, zeta 0.7, wn 2800 rad/s (ramp lag 0.50 ms)"),
}
BIN_MM = 0.005                          # energy-per-length bins
WINDOW_MM = 0.5                         # "near an end": within this of it
TOL_UM = 10.0                           # the criteria: every end within +-10 um along the line ...
V_MIN = 0.98                            # ... and the beam at >= 98 % of the mark speed at gate on and off
QUARTER_US = 2.5                        # run-in and run-out a quarter frame under their frame count (sky_of)
SKY_TESTS = dict(run_in_s=200e-6, run_out_s=200e-6, timelag_s=250e-6)   # control/tests/test_xy2_firmware.py
SWEEP_RUN_IN_US = np.arange(100, 2001, 50)
SWEEP_TIMELAG_US = np.arange(200, 701, 5)
PROGRAMS = {"coupons": OUT / "build_first_coupons_15mm.npz",
            "coupons_keepout15": OUT / "at-keepout-15" / "build_first_coupons_15mm.npz"}
VERIFY_LAYERS = 10


def _pool_sizes() -> dict:
    """Pool widths and the beam's diameter (um) from meltpool.py's output, with its values as the fallback."""
    try:
        d = json.loads((OUT / "process_window.json").read_text())
        r = d["recommended"]
        return dict(hatch_W=r["cubes, 200 C, 30 um"]["W_um"], contour_W=r["contour, 200 C"]["W_um"],
                    beam_d=2.0 * d["spot_w0_um"]["5.0"])
    except (OSError, KeyError, ValueError):
        return dict(hatch_W=176.3, contour_W=145.7, beam_d=76.1)


POOL = _pool_sizes()


# ---------------------------------------------------------------------------------------------------- the galvo model
def _ss(model: str):
    """Continuous state space of one axis: A, B, C_pos, C_vel, D_vel (input: commanded position)."""
    m = MODELS[model]
    if m["order"] == 1:
        a = 1.0 / m["tau"]
        return np.array([[-a]]), np.array([a]), np.array([1.0]), np.array([-a]), a
    w, z = m["wn"], m["zeta"]
    return (np.array([[0.0, 1.0], [-w * w, -2.0 * z * w]]), np.array([0.0, w * w]), np.array([1.0, 0.0]),
            np.array([0.0, 1.0]), 0.0)


def _foh(model: str, dt: float):
    """Exact step of length dt for an input linear over it: x(dt) = Phi x(0) + G0 u(0) + G1 u(dt)."""
    A, B = _ss(model)[:2]
    n = len(B)
    M = np.zeros((n + 2, n + 2))
    M[:n, :n] = A
    M[:n, n] = B
    M[n, n + 1] = 1.0
    E = linalg.expm(M * dt)
    Phi, g1, g2 = E[:n, :n], E[:n, n], E[:n, n + 1]
    return Phi, g1 - g2 / dt, g2 / dt


@lru_cache(maxsize=None)
def _sub(model: str):
    """The steps from a frame boundary to each of its 20 cells: Phi (20, n, n), G0 (20, n), G1 (20, n)."""
    n = len(_ss(model)[1])
    Phi, G0, G1 = np.zeros((NC, n, n)), np.zeros((NC, n)), np.zeros((NC, n))
    Phi[0] = np.eye(n)
    for j in range(1, NC):
        Phi[j], G0[j], G1[j] = _foh(model, j * H)
    return Phi, G0, G1


@lru_cache(maxsize=None)
def _tf(model: str):
    """Discrete transfer functions (b, a) from the commanded position to the beam's position and (2nd order) its
    velocity, exact at the frame boundaries for an input linear between them."""
    _A, _B, Cp, Cv, Dv = _ss(model)
    Phi, G0, G1 = _foh(model, TICK)
    Bd = (Phi @ G1 + G0)[:, None]
    out = []
    for C, D in ((Cp, 0.0), (Cv, Dv)):
        num, den = signal.ss2tf(Phi, Bd, C[None, :], np.array([[C @ G1 + D]]))
        out.append((num[0], den))
    return tuple(out)


def _park(cfg: Config) -> tuple:
    """Where every list starts and ends (Xy2Scan.park for bed 0, the d40): the middle of its box, in bits."""
    b = xy2.default_limits(cfg).beds[0]
    return ((b["x_min"] + b["x_max"]) // 2, (b["y_min"] + b["y_max"]) // 2)


def _watts(code, cfg: Config, dac_full_V: float = 10.0):
    """DAC code -> W: Xy2Scan.da inverted (the laser's 1-10 V setpoint and its calibration table)."""
    las = cfg.laser
    code = np.asarray(code, float)
    pct = code / xy2.DAC_MAX * dac_full_V / las.analog_max_V * 100.0
    pts = sorted(las.calibration)
    return np.where(code > 0, np.interp(pct, [p[0] for p in pts], [p[1] for p in pts]), 0.0)


def runs_of(blob: bytes, start, walk: Optional[dict] = None) -> List[dict]:
    """The list's mark runs, timed by the executor's rules (PROTOCOL.md §3, xy2._walk), each as a dict: p0 and pts
    (bits), seg_t (tick and frames of each mark), t0 and t1 (the commanded run's first and last tick), win (the gate
    window, 0.5 us cells from EXECUTE), P (DAC code), v_q16 (bits per tick, Q16.16), ramp. Checked against _walk."""
    recs = list(xy2.iter_records(blob))
    jump_v = mark_v = 0
    jd = md = pd = 0
    on_d = off_d = 0
    t = 0
    px, py = int(start[0]), int(start[1])
    P = 0
    runs, cur = [], None
    nrec = len(recs)
    for k, (op, _fl, a, b) in enumerate(recs):
        if op in xy2.MOVES:
            x, y = (xy2._s16(a), xy2._s16(a >> 16)) if op == xy2.MARK_RAMP else (a, b)
            n = xy2.move_ticks((x - px) ** 2 + (y - py) ** 2, jump_v if op == xy2.JUMP_ABS else mark_v)
            if op in xy2.MARKS:
                if cur is None:
                    cur = dict(p0=(px, py), pts=[], seg_t=[], t0=t, P=P, v_q16=mark_v, ramp=False)
                cur["pts"].append((x, y))
                cur["seg_t"].append((t, n))
                cur["ramp"] = cur["ramp"] or op == xy2.MARK_RAMP
            t += n
            px, py = x, y
            if op == xy2.JUMP_ABS:
                t += jd
            elif op in xy2.MARKS:
                if k + 1 < nrec and recs[k + 1][0] in xy2.MARKS:
                    t += pd
                else:
                    cur["t1"] = t
                    cur["win"] = (NC * cur["t0"] + on_d, NC * t + off_d)
                    runs.append(cur)
                    cur = None
                    t += md
        elif op == xy2.JUMP_SPEED:
            jump_v = a
        elif op == xy2.MARK_SPEED:
            mark_v = a
        elif op == xy2.SCANNER_DELAYS:
            jd, md, pd = max(a, 0), b & 0xFFFF, (b >> 16) & 0xFFFF
        elif op == xy2.LASER_DELAYS:
            on_d, off_d = a, b
        elif op == xy2.POWER:
            P = a
        elif op == xy2.WAIT:
            t += max(a, 0)
        elif op == xy2.END:
            break
    w = walk if walk is not None else xy2._walk(recs, start)
    if t != w["ticks"] or [r["win"] for r in runs if r["win"][1] > r["win"][0]] != [tuple(v) for v in w["wins"]]:
        raise RuntimeError("runs_of's timeline differs from xy2._walk's")
    return runs


def simulate(blob: bytes, K16: float, model: str = "cd2", start=None, cfg: Optional[Config] = None,
             tail_s: float = 3e-3) -> dict:
    """Run a list through the galvo model: the command at the frame boundaries (mm, field frame), the beam's
    position and velocity there, the gate per 0.5 us cell, the power per frame (DAC code) and the runs. The command
    holds its last point for tail_s after the list so that the beam settles."""
    cfg = cfg or Config()
    start = _park(cfg) if start is None else (int(start[0]), int(start[1]))
    fr = xy2.render(blob, start=start)
    T = fr["ticks"]
    ntail = int(round(tail_s / TICK))
    c = np.empty((T + 1 + ntail, 2))
    c[0] = start
    c[1:T + 1, 0] = fr["x"]
    c[1:T + 1, 1] = fr["y"]
    c[T + 1:] = c[T]
    c /= K16
    (bp, ap), (bv, av) = _tf(model)
    u = c - c[0]
    pos = signal.lfilter(bp, ap, u, axis=0) + c[0]
    if MODELS[model]["order"] == 1:
        vel = (c - pos) / MODELS[model]["tau"]
    else:
        vel = signal.lfilter(bv, av, u, axis=0)
    g = fr["gate"].astype("<u4")
    gate = np.unpackbits(g.view(np.uint8).reshape(-1, 4), axis=1, bitorder="little")[:, :NC].reshape(-1)
    return dict(c=c, pos=pos, vel=vel, gate=gate.astype(bool), power=fr["power"], ticks=T, K16=float(K16),
                model=model, start=start, runs=runs_of(blob, start, fr["walk"]), cfg=cfg)


def _at(sim: dict, k):
    """The beam's position and velocity ((m, 2) mm and mm/s) at the times k * 0.5 us, k cell indices from EXECUTE."""
    k = np.asarray(k, np.int64).reshape(-1)
    c, pos, vel = sim["c"], sim["pos"], sim["vel"]
    m = MODELS[sim["model"]]
    Phi, G0, G1 = _sub(sim["model"])
    i, j = np.divmod(k, NC)
    i = np.clip(i, 0, len(c) - 1)
    u0 = c[i]
    u1 = u0 + (c[np.minimum(i + 1, len(c) - 1)] - u0) * (j / NC)[:, None]
    if m["order"] == 1:
        p = Phi[j, 0, 0][:, None] * pos[i] + G0[j, 0][:, None] * u0 + G1[j, 0][:, None] * u1
        return p, (u1 - p) / m["tau"]
    p = (Phi[j, 0, 0][:, None] * pos[i] + Phi[j, 0, 1][:, None] * vel[i] + G0[j, 0][:, None] * u0
         + G1[j, 0][:, None] * u1)
    v = (Phi[j, 1, 0][:, None] * pos[i] + Phi[j, 1, 1][:, None] * vel[i] + G0[j, 1][:, None] * u0
         + G1[j, 1][:, None] * u1)
    return p, v


def galvo_path(blob: bytes, K16: float, model: str = "cd2", start=None, step_s: float = H,
               cfg: Optional[Config] = None, frame: str = "field", laser_delay_s: float = 0.0,
               tail_s: float = 3e-3) -> dict:
    """The beam's path through a list: t_s, x_mm, y_mm (where the beam is), vx_mm_s, vy_mm_s, cx_mm, cy_mm (the
    command, linear between frames), gate (the share of each step with the gate on, 0..1; at the default step,
    one 0.5 us cell: 0 or 1) and P_W (the frame's power while the gate is on), every step_s (a multiple of 0.5 us;
    10e-6 or more for an animation, since a whole layer at 0.5 us is millions of samples). frame "field": the
    controller's coordinates over K16 (lens axis at 0, 0); "machine": the scan program's frame (cfg.scan's offsets,
    swap and signs undone). laser_delay_s: the laser follows its gate this much later."""
    cfg = cfg or Config()
    sim = simulate(blob, K16, model, start, cfg, tail_s)
    stride = max(1, int(round(step_s / H)))
    ncell = (len(sim["c"]) - 1) * NC
    k = np.arange(0, ncell + 1, stride)
    p, v = _at(sim, k)
    gate = np.zeros(ncell + NC, float)
    gate[:len(sim["gate"])] = sim["gate"]
    if laser_delay_s:
        gate = np.roll(gate, int(round(laser_delay_s / H)))
    ks = k[k < ncell]
    on = np.add.reduceat(gate[:ncell], ks) / stride
    on = np.r_[on, np.zeros(len(k) - len(on))]
    fidx = np.minimum(k // NC, max(sim["ticks"] - 1, 0))
    P = _watts(sim["power"][fidx], cfg) if sim["ticks"] else np.zeros(len(k))
    i = np.minimum(k // NC, len(sim["c"]) - 1)
    cc = sim["c"][i] + (sim["c"][np.minimum(i + 1, len(sim["c"]) - 1)] - sim["c"][i]) * ((k % NC) / NC)[:, None]
    xy, cxy, vv = p, cc, v
    if frame == "machine":
        xy, cxy, vv = _to_machine(p, cfg.scan, True), _to_machine(cc, cfg.scan, True), _to_machine(v, cfg.scan, False)
    elif frame != "field":
        raise ValueError(f"frame {frame!r}: 'field' or 'machine'")
    return dict(t_s=k * H, x_mm=xy[:, 0], y_mm=xy[:, 1], vx_mm_s=vv[:, 0], vy_mm_s=vv[:, 1], cx_mm=cxy[:, 0],
                cy_mm=cxy[:, 1], gate=on, P_W=np.where(on > 0, P, 0.0), frame=frame, model=model)


def _to_machine(a, sc, shift: bool):
    """Field-frame mm (n, 2) -> the machine frame: Rtc5Scan._xy undone (signs, swap, then the lens-axis offset)."""
    x, y = a[:, 0].copy(), a[:, 1].copy()
    if sc.flip_x:
        x = -x
    if sc.flip_y:
        y = -y
    if sc.swap_xy:
        x, y = y, x
    if shift:
        x, y = x + sc.x_offset_mm, y + sc.y_offset_mm
    return np.c_[x, y]


# ---------------------------------------------------------------------------------------------------- the metrics
def _deposit(sa, sb, e, lo: float, dx: float, nb: int) -> np.ndarray:
    """Energy e of each step spread evenly over [sa, sb] (mm along a line), summed into nb bins of dx from lo."""
    a, b = np.minimum(sa, sb), np.maximum(sa, sb)
    L = b - a
    m = np.maximum(1, np.ceil(L / (0.5 * dx))).astype(np.int64)
    if (m > 1).any():                                  # a step longer than half a bin: cut it into pieces
        idx = np.repeat(np.arange(len(a)), m)
        q = np.arange(len(idx)) - np.repeat(np.cumsum(m) - m, m)
        a, b, e = a[idx] + L[idx] * q / m[idx], a[idx] + L[idx] * (q + 1) / m[idx], e[idx] / m[idx]
        L = b - a
    ia = np.floor((a - lo) / dx).astype(np.int64)
    ib = np.floor((b - lo) / dx).astype(np.int64)
    with np.errstate(invalid="ignore", divide="ignore"):
        fa = np.where(ib > ia, (lo + (ia + 1) * dx - a) / np.where(L > 0, L, 1.0), 1.0)
    out = np.bincount(np.clip(ia, -1, nb) + 1, e * fa, minlength=nb + 2)
    out += np.bincount(np.clip(ib, -1, nb) + 1, e * (1.0 - fa), minlength=nb + 2)
    return out[1:nb + 1]


def _geom(r: dict, K16: float) -> dict:
    """A run's polyline in mm: points, unit directions of its first and last segments, length."""
    P = np.vstack([np.asarray(r["p0"], float)[None, :], np.asarray(r["pts"], float)]) / K16
    d = np.diff(P, axis=0)
    L = np.hypot(d[:, 0], d[:, 1])
    nz = np.flatnonzero(L > 0)
    if not len(nz):
        return dict(P=P, u0=np.zeros(2), u1=np.zeros(2), total=0.0)
    return dict(P=P, u0=d[nz[0]] / L[nz[0]], u1=d[nz[-1]] / L[nz[-1]], total=float(L.sum()))


def _nearest_seg(q, P) -> np.ndarray:
    """For points q (m, 2), the index of the nearest segment of the polyline P (the first and last extended)."""
    best = np.full(len(q), np.inf)
    idx = np.zeros(len(q), np.int64)
    ns = len(P) - 1
    for s in range(ns):
        a, d = P[s], P[s + 1] - P[s]
        L2 = float(d @ d)
        t = ((q - a) @ d) / L2 if L2 > 0 else np.zeros(len(q))
        t = np.clip(t, -np.inf if s == 0 else 0.0, np.inf if s == ns - 1 else 1.0)
        dist = np.hypot(*(q - (a + t[:, None] * d)).T)
        better = dist < best
        best[better], idx[better] = dist[better], s
    return idx


def _moving_peak(prof: np.ndarray, width_mm: float) -> float:
    n = max(1, int(round(width_mm / BIN_MM)))
    return float(np.convolve(prof, np.ones(n) / n, mode="same").max()) if len(prof) else 0.0


def end_metrics(blob: bytes, K16: float, P_W=None, v_mm_s=None, model: str = "cd2", start=None,
                cfg: Optional[Config] = None, peaks: bool = True, profiles: bool = False,
                laser_delay_s: float = 0.0, sim: Optional[dict] = None) -> dict:
    """Per mark run of a list (the records Xy2Scan.build_records makes), through the galvo model: start_um and
    end_um (signed, along the line: see the module docstring), lat_start_um and lat_end_um (sideways, + to the left
    of the travel), v_on and v_off (speed along the line over the mark speed), and with peaks the largest energy per
    unit length near each end over P/v, corner figures for runs of several segments, and the closing corner of a
    closed run. profiles adds the energy per unit length near each end (J/mm, 5 um bins, from 0.5 mm before to
    0.5 mm after the end point). P_W, v_mm_s: a number or one per run; None reads them from the list (the POWER and
    MARK_SPEED records). laser_delay_s: the laser follows its gate this much later. start: where the mirrors are when
    the list starts (bits; the d40's park point if None). Returns dict(runs, summary, t_list_s, model)."""
    cfg = cfg or Config()
    sim = sim or simulate(blob, K16, model, start, cfg)
    runs = sim["runs"]
    n = len(runs)
    if not n:
        return dict(runs=[], summary={}, t_list_s=sim["ticks"] * TICK, model=sim["model"])
    shift = int(round(laser_delay_s / H))
    Pv = None if P_W is None else np.broadcast_to(np.asarray(P_W, float), (n,))
    vv = None if v_mm_s is None else np.broadcast_to(np.asarray(v_mm_s, float), (n,))
    G = [_geom(r, K16) for r in runs]
    P_run = Pv if Pv is not None else _watts([r["P"] for r in runs], cfg)
    v_run = vv if vv is not None else np.array([r["v_q16"] / 65536.0 / K16 / TICK for r in runs])
    on = np.array([r["win"][0] for r in runs]) + shift
    off = np.array([r["win"][1] for r in runs]) + shift
    p, v = _at(sim, np.r_[on, off])
    p_on, p_off, v_on, v_off = p[:n], p[n:], v[:n], v[n:]
    S = np.array([g["P"][0] for g in G])
    E = np.array([g["P"][-1] for g in G])
    u0 = np.array([g["u0"] for g in G])
    u1 = np.array([g["u1"] for g in G])
    ds, de = p_on - S, p_off - E
    out = []
    for i, r in enumerate(runs):
        g = G[i]
        rec = dict(i=i, n_seg=len(r["pts"]), L_mm=g["total"], P_W=float(P_run[i]), v_mm_s=float(v_run[i]),
                   start_um=1e3 * float(ds[i] @ u0[i]), end_um=1e3 * float(de[i] @ u1[i]),
                   lat_start_um=1e3 * float(u0[i, 0] * ds[i, 1] - u0[i, 1] * ds[i, 0]),
                   lat_end_um=1e3 * float(u1[i, 0] * de[i, 1] - u1[i, 1] * de[i, 0]),
                   v_on=float(v_on[i] @ u0[i] / v_run[i]), v_off=float(v_off[i] @ u1[i] / v_run[i]),
                   gate_on_s=float(on[i] * H), gate_off_s=float(off[i] * H), ramp=bool(r["ramp"]))
        if peaks:
            rec.update(_run_energy(sim, r, g, float(P_run[i]) if Pv is not None else None, float(v_run[i]),
                                   int(on[i]), int(off[i]), profiles, cfg))
        out.append(rec)
    return dict(runs=out, summary=summarize(out), t_list_s=sim["ticks"] * TICK, model=sim["model"])


def _energy_cells(sim: dict, k0: int, k1: int, P_W: Optional[float], cfg: Config):
    """Cells k0..k1-1: the beam's position at their edges ((k1-k0+1, 2) mm) and the energy each delivers (J)."""
    k = np.arange(k0, k1 + 1)
    p, _ = _at(sim, k)
    kc = k[:-1]
    g = np.zeros(len(kc), bool)
    inside = (kc >= 0) & (kc < len(sim["gate"]))
    g[inside] = sim["gate"][kc[inside]]
    if P_W is None:
        P = _watts(sim["power"][np.clip(kc // NC, 0, max(sim["ticks"] - 1, 0))], cfg)
    else:
        P = np.full(len(kc), P_W)
    return p, np.where(g, P * H, 0.0)


def _run_energy(sim, r, g, P_W, v, on, off, profiles, cfg) -> dict:
    """Energy per unit length near a run's two ends, its corners and, for a closed run, its closing corner."""
    Pn = P_W if P_W is not None else float(_watts(r["P"], cfg))
    nominal = Pn / v if v > 0 else float("nan")             # J/mm
    span = int(math.ceil((2.0 * WINDOW_MM / v + 3.0 * TRACKING_S) / H)) if v > 0 else off - on
    nb = int(round(2 * WINDOW_MM / BIN_MM))
    rc = 0.5 * (POOL["contour_W"] if v < 1000 else POOL["hatch_W"]) * 1e-3   # pool half-width, mm
    res = {}
    multi = len(g["P"]) > 2
    cells = {}
    for end, (k0, k1) in (("start", (on, min(off, on + span))), ("end", (max(on, off - span), off))):
        if k1 <= k0:
            res[f"peak_{end}"] = res[f"peak_{end}_76um"] = 0.0
            continue
        p, e = _energy_cells(sim, k0, k1, P_W, cfg)
        cells[end] = (k0, p, e)
        ref, u = (g["P"][0], g["u0"]) if end == "start" else (g["P"][-1], g["u1"])
        keep = np.ones(len(e), bool)
        if multi:
            seg = _nearest_seg(0.5 * (p[:-1] + p[1:]), g["P"])
            keep = seg == (0 if end == "start" else len(g["P"]) - 2)
        s = (p - ref) @ u
        prof = _deposit(s[:-1][keep], s[1:][keep], e[keep], -WINDOW_MM, BIN_MM, nb) / BIN_MM
        ratio = prof / nominal
        res[f"peak_{end}"] = float(ratio.max())
        res[f"peak_{end}_76um"] = _moving_peak(ratio, POOL["beam_d"] * 1e-3)
        if profiles:
            res[f"profile_{end}"] = dict(s_mm=(-WINDOW_MM + BIN_MM * (np.arange(nb) + 0.5)).tolist(),
                                         E_J_mm=prof.tolist(), nominal_J_mm=nominal)
    if multi:
        corners = []
        for c_i in range(1, len(g["P"]) - 1):
            V = g["P"][c_i]
            t_arr = r["seg_t"][c_i - 1][0] + r["seg_t"][c_i - 1][1]
            k0 = max(on, NC * t_arr - int(3 * TRACKING_S / H))
            k1 = min(off, NC * r["seg_t"][c_i][0] + int(4 * TRACKING_S / H))
            if k1 <= k0:
                continue
            p, e = _energy_cells(sim, k0, k1, P_W, cfg)
            _, vel = _at(sim, np.arange(k0, k1 + 1))
            mid = 0.5 * (p[:-1] + p[1:])
            dist = np.hypot(*(mid - V).T)
            Q = mid[int(np.argmin(dist))]                       # where the beam comes closest to the corner
            dq = np.hypot(*(mid - Q).T)
            spd = np.hypot(*(0.5 * (vel[:-1] + vel[1:])).T)
            corners.append(dict(rounding_um=1e3 * float(dist.min()), v_min=float(spd[dq <= rc].min() / v),
                                energy_ratio=float(e[dq <= rc].sum() / (2 * rc * nominal))))
        res["corners"] = corners
    if np.hypot(*(g["P"][0] - g["P"][-1])) < 3.0 / sim["K16"] and len(cells) == 2:
        V = g["P"][0]                                          # a closed run: start and end at one corner
        ks, es, ds = [], [], []
        for k0, p, e in cells.values():
            ks.append(np.arange(k0, k0 + len(e)))
            es.append(e)
            ds.append(np.hypot(*(0.5 * (p[:-1] + p[1:]) - V).T))
        ks, es, ds = np.concatenate(ks), np.concatenate(es), np.concatenate(ds)
        _, first = np.unique(ks, return_index=True)            # a cell in both sets counts once
        sel = first[ds[first] <= rc]
        res["closing_energy_ratio"] = float(es[sel].sum() / (2 * rc * nominal))
    return res


def _pct(a) -> dict:
    a = np.asarray([x for x in a if x is not None and np.isfinite(x)], float)
    if not len(a):
        return {}
    q = np.percentile(a, [0, 5, 50, 95, 100])
    return dict(min=float(q[0]), p5=float(q[1]), median=float(q[2]), p95=float(q[3]), max=float(q[4]), n=int(len(a)))


def summarize(runs: Sequence[dict]) -> dict:
    """Percentiles of each metric over the runs, the worst |end| (um), the least speed, and whether both pass."""
    keys = ("start_um", "end_um", "lat_start_um", "lat_end_um", "v_on", "v_off", "peak_start", "peak_end",
            "peak_start_76um", "peak_end_76um")
    s = {k: _pct([r.get(k) for r in runs]) for k in keys if any(k in r for r in runs)}
    s["worst_abs_end_um"] = float(max(max(abs(r["start_um"]), abs(r["end_um"])) for r in runs))
    s["least_speed"] = float(min(min(r["v_on"], r["v_off"]) for r in runs))
    s["passes"] = bool(s["worst_abs_end_um"] <= TOL_UM and s["least_speed"] >= V_MIN)
    return s


def meeting(sim: dict, ra: dict, rb: dict, cfg: Config, laser_delay_s: float = 0.0, half_mm: float = 0.8) -> dict:
    """Two collinear pieces that run toward each other and end at one point M (piece a, then piece b): where the
    two gates turn off along the line (sigma, um from M, + toward b's start), the gap between them (+: a gap; -: a
    length melted from both sides), the energy within a pool half-width of M over one pass at speed, and the energy
    per unit length across M (J/mm in 5 um bins over +-half_mm)."""
    K16 = sim["K16"]
    ga, gb = _geom(ra, K16), _geom(rb, K16)
    u = ga["u1"]
    M = 0.5 * (ga["P"][-1] + gb["P"][-1])
    P = float(_watts(ra["P"], cfg))
    v = ra["v_q16"] / 65536.0 / K16 / TICK
    nominal = P / v
    shift = int(round(laser_delay_s / H))
    span = int(math.ceil((2.0 * half_mm / v + 3.0 * TRACKING_S) / H))
    nb = int(round(2 * half_mm / BIN_MM))
    prof = np.zeros(nb)
    sig_off = []
    rc = 0.5 * POOL["hatch_W"] * 1e-3
    e_near = 0.0
    for r in (ra, rb):
        on, off = r["win"][0] + shift, r["win"][1] + shift
        p, e = _energy_cells(sim, max(on, off - span), off, None, cfg)
        s = (p - M) @ u
        prof += _deposit(s[:-1], s[1:], e, -half_mm, BIN_MM, nb)
        sig_off.append(float(s[-1]))
        e_near += float(e[np.hypot(*(0.5 * (p[:-1] + p[1:]) - M).T) <= rc].sum())
    prof /= BIN_MM
    gap = 1e3 * (sig_off[1] - sig_off[0])
    ratio = prof / nominal
    sc = -half_mm + BIN_MM * (np.arange(nb) + 0.5)
    return dict(delta_um=1e3 * float((gb["P"][-1] - ga["P"][-1]) @ u), sigma_off_a_um=1e3 * sig_off[0],
                sigma_off_b_um=1e3 * sig_off[1], gap_um=gap, unmelted=bool(gap > 1e3 * rc),
                double_melted_um=max(0.0, -gap), energy_ratio=float(e_near / (2 * rc * nominal)),
                peak=float(ratio.max()), peak_76um=_moving_peak(ratio, POOL["beam_d"] * 1e-3),
                s_mm=sc.tolist(), E_J_mm=prof.tolist(), nominal_J_mm=nominal)


# ---------------------------------------------------------------------------------------------------- the cases
def timing_dict() -> dict:
    """The RTC-style timing the driver reads from a program (scanprog.ScanProgram.timing with scan_program's)."""
    t = dict(scanprog.DEFAULT_TIMING)
    t.update({k: v for k, v in asdict(Timing()).items() if k in scanprog.DEFAULT_TIMING})
    return t


def card(cfg: Config, timing: dict, sky: Optional[dict] = None) -> xy2.Xy2Scan:
    c = xy2.Xy2Scan(cfg, timing, link=None, skywriting=sky)
    c.limits = xy2.default_limits(cfg)
    return c


def sky_of(run_in_us: float, timelag_us: float, run_out_us: Optional[float] = None) -> dict:
    """The driver's skywriting dict for a run-in of round(run_in_us / 10 us) frames and a run-out of the timelag (or
    run_out_us) rounded up to whole frames, each given a quarter frame short (see the module docstring, Frames)."""
    n_in = int(round(run_in_us / 10.0))
    n_out = int(math.ceil((timelag_us if run_out_us is None else run_out_us) / 10.0 - 1e-9))
    return dict(run_in_s=(10.0 * n_in - QUARTER_US) * 1e-6, run_out_s=(10.0 * n_out - QUARTER_US) * 1e-6,
                timelag_s=timelag_us * 1e-6)


MEET = ((12.0, 0.0), (12.5, 0.005), (13.0, 0.010))           # (y mm, gap between the two ends mm)


def test_layer() -> tuple:
    """The request's lines as one layer in the d40 bed (machine frame mm, inside the usable r = 15 mm and outside
    the 15 mm keep-out about the lens axis at (0, -30)), in this order, and each run's tag."""
    ps = PSETS["nominal"]
    hP, hv, cP, cv = ps.P_hatch, ps.v_hatch, ps.P_contour, ps.v_contour
    rows, tags = [], []

    def add(seg, P, v, kind):
        rows.append((*seg, P, v, kind))

    add((-5.0, 10.0, 5.0, 10.0), hP, hv, 0)                               # 1. one 10 mm hatch line
    tags.append("line")
    for i in range(5):                                                    # ... and a meander of five, 0.1 mm apart
        y = 6.0 - 0.1 * i
        add((-5.0, y, 5.0, y) if i % 2 == 0 else (5.0, y, -5.0, y), hP, hv, 0)
        tags.append(f"meander{i}")
    pts = [(-5.0, -10.0), (5.0, -10.0), (5.0, 0.0), (-5.0, 0.0), (-5.0, -10.0)]
    for a, b in zip(pts, pts[1:]):                                        # 2. the 10 x 10 mm contour
        add((*a, *b), cP, cv, 1)
    tags.append("contour")
    for y, d in MEET:                                                     # 3. two pieces meeting at the foot (0, y)
        add((-4.0, y, -d / 2, y), hP, hv, 0)
        add((4.0, y, d / 2, y), hP, hv, 0)
        tags += [f"meet{d * 1e3:g}a", f"meet{d * 1e3:g}b"]
    add((-3.0, -13.0, -2.97, -13.0), hP, hv, 0)                           # 4. short pieces
    add((2.0, -13.0, 2.3, -13.0), hP, hv, 0)
    tags += ["short0.03", "short0.3"]
    for i, n in enumerate((20, 23, 33)):                                  # ... and short hatch, as at a coupon's
        L = (n + 0.05) * hv * TICK                                        # corner: n + 0.05 frames long
        y = -14.0 - 0.1 * i
        add((-3.0, y, -3.0 + L, y), hP, hv, 0)
        tags.append(f"short_hatch{i}")
    a = np.array(rows, float)
    lay = scanprog.Layer(0, 0.03, a[:, :4], a[:, 4], a[:, 5], a[:, 6].astype(np.uint8), np.zeros(len(a), np.uint8))
    return lay, tags


def _list(cfg, timing, layer, sky) -> bytes:
    return card(cfg, timing, sky).build_records(layer)[0]


def _ticks(blob: bytes, start) -> int:
    return xy2._walk(list(xy2.iter_records(blob)), start)["ticks"]


def _refusal(blob: bytes, cfg: Config) -> Optional[str]:
    bad = xy2.check_list(blob, xy2.default_limits(cfg))
    return None if bad is None else f"{xy2.RULE_NAMES[bad[0]]} at record {bad[1]}"


PICK = ("start_um", "end_um", "lat_start_um", "lat_end_um", "v_on", "v_off", "peak_start", "peak_end",
        "peak_start_76um", "peak_end_76um")


def case_table(m: dict, tags: Sequence[str], sim: dict, cfg: Config) -> dict:
    """end_metrics of the test layer, by case."""
    runs = dict(zip(tags, m["runs"]))
    tab = {}
    for t in ("line", "contour", "short0.03", "short0.3"):
        tab[t] = {k: runs[t][k] for k in PICK + ("corners", "closing_energy_ratio") if k in runs[t]}
    inner = [runs[f"meander{i}"] for i in (1, 2, 3)]                      # the meander's inside lines
    tab["meander_inner"] = {k: runs["meander2"][k] for k in PICK}
    tab["meander_inner"].update(worst_abs_end_um=summarize(inner)["worst_abs_end_um"],
                                least_speed=summarize(inner)["least_speed"])
    sh = [runs[t] for t in tags if t.startswith("short_hatch")]
    tab["short_hatch"] = {k: [r[k] for r in sh] for k in ("L_mm", "start_um", "end_um", "v_on", "v_off",
                                                          "peak_start", "peak_end")}
    tab["short_hatch"].update(worst_abs_end_um=summarize(sh)["worst_abs_end_um"], least_speed=summarize(sh)["least_speed"])
    tab["meeting"] = {}
    for _y, d in MEET:
        a, b = tags.index(f"meet{d * 1e3:g}a"), tags.index(f"meet{d * 1e3:g}b")
        mt = meeting(sim, sim["runs"][a], sim["runs"][b], cfg)
        tab["meeting"][f"{d * 1e3:g}um"] = {k: v for k, v in mt.items() if k not in ("s_mm", "E_J_mm")}
    return tab


def sweep(cfg: Config, timing: dict, layer, run_in_us, timelag_us, model: str = "cd2", run_out_us=None,
          literal: bool = False) -> dict:
    """Every end of the test layer for each (run-in, timelag) pair (sky_of; literal: the values as given, run-out =
    timelag unless given): the worst |end| (um), the least speed, and the time added per run against the RTC-style
    delays (us)."""
    K16 = cfg.scan.K() / 16.0
    start = _park(cfg)
    lim = xy2.default_limits(cfg)
    n_runs = len(list(scanprog.polylines(layer)))
    t_rtc = _ticks(_list(cfg, timing, layer, None), start)
    c = card(cfg, timing, None)
    shape = (len(run_in_us), len(timelag_us))
    worst, vmin, tadd, refused = np.zeros(shape), np.zeros(shape), np.zeros(shape), np.zeros(shape, bool)
    for a, ri in enumerate(run_in_us):
        for b, tl in enumerate(timelag_us):
            if literal:
                ro = tl if run_out_us is None else run_out_us
                c.sky = dict(run_in_s=ri * 1e-6, run_out_s=ro * 1e-6, timelag_s=tl * 1e-6)
            else:
                c.sky = sky_of(ri, tl, run_out_us)
            blob = c.build_records(layer)[0]
            sim = simulate(blob, K16, model, start, cfg)
            m = end_metrics(blob, K16, model=model, cfg=cfg, peaks=False, sim=sim)
            worst[a, b] = m["summary"]["worst_abs_end_um"]
            vmin[a, b] = m["summary"]["least_speed"]
            tadd[a, b] = (sim["ticks"] - t_rtc) * TICK * 1e6 / n_runs
            refused[a, b] = xy2.Xy2Scan.half_us(tl * 1e-6) > lim.on_delay_max
    ok = (worst <= TOL_UM) & (vmin >= V_MIN)
    return dict(run_in_us=np.asarray(run_in_us).tolist(), timelag_us=np.asarray(timelag_us).tolist(),
                worst_abs_end_um=worst, least_speed=vmin, t_added_per_run_us=tadd, refused_by_limits=refused,
                passes=ok, model=model)


def candidates(sw: dict) -> List[tuple]:
    """The passing pairs the limits block allows, least time added per run first (then the smaller worst error)."""
    ok = np.argwhere(sw["passes"] & ~sw["refused_by_limits"])
    rows = [(sw["t_added_per_run_us"][a, b], sw["worst_abs_end_um"][a, b], int(sw["run_in_us"][a]),
             int(sw["timelag_us"][b])) for a, b in ok]
    return [(r[2], r[3]) for r in sorted(rows)]


@lru_cache(maxsize=None)
def _program(path: str) -> scanprog.ScanProgram:
    return scanprog.load_npz(path)


def programs() -> Dict[str, scanprog.ScanProgram]:
    return {k: _program(str(p)) for k, p in PROGRAMS.items() if p.exists()}


def _verify_layers(job) -> tuple:
    """verify's work on some layers of one program: (worst |end| um, least speed, runs)."""
    path, ks, sky, model = job
    cfg = Config()
    K16 = cfg.scan.K() / 16.0
    prog = _program(path)
    c = card(cfg, prog.timing(), sky)
    w, s, n = 0.0, float("inf"), 0
    for k in ks:
        blob = c.build_records(prog.layer(k))[0]
        sim = simulate(blob, K16, model, c.park(), cfg)
        sm = end_metrics(blob, K16, model=model, cfg=cfg, peaks=False, sim=sim)["summary"]
        w, s, n = max(w, sm["worst_abs_end_um"]), min(s, sm["least_speed"]), n + len(sim["runs"])
    return w, s, n


def verify(sky: Optional[dict], n_layers: Optional[int] = VERIFY_LAYERS, model: str = "cd2", names=None,
           pool=None, workers: int = 1) -> dict:
    """Every end of layers 1..n_layers (None: all) of each committed program under one setting: the worst |end|
    and the least speed, per program and over all. pool: a process pool to share the layers among."""
    per = {}
    for name, path in PROGRAMS.items():
        if not path.exists() or (names is not None and name not in names):
            continue
        nl = _program(str(path)).n_layers
        ks = list(range(nl if n_layers is None else min(n_layers, nl)))
        if pool is not None and workers > 1:
            parts = list(pool.map(_verify_layers, [(str(path), ks[i::workers], sky, model) for i in range(workers)]))
        else:
            parts = [_verify_layers((str(path), ks, sky, model))]
        per[name] = dict(layers=len(ks), runs=sum(p[2] for p in parts),
                         worst_abs_end_um=max(p[0] for p in parts), least_speed=min(p[1] for p in parts))
    w = max(p["worst_abs_end_um"] for p in per.values())
    s = min(p["least_speed"] for p in per.values())
    return dict(per_program=per, worst_abs_end_um=w, least_speed=s, passes=bool(w <= TOL_UM and s >= V_MIN))


def least_run_in(cfg, timing, layer, timelags_us, model: str, run_ins=None) -> dict:
    """For one model: the setting (run-out = timelag) that passes on the test lines and adds the least time."""
    run_ins = np.arange(100, 3001, 50) if run_ins is None else run_ins
    sw = sweep(cfg, timing, layer, run_ins, timelags_us, model)
    c = candidates(sw)
    if not c:
        return dict(run_in_us=None, note=f"nothing up to {run_ins[-1]} us passes at timelags {list(timelags_us)}")
    a, b = sw["run_in_us"].index(c[0][0]), sw["timelag_us"].index(c[0][1])
    return dict(run_in_us=c[0][0], timelag_us=c[0][1], t_added_per_run_us=float(sw["t_added_per_run_us"][a, b]),
                worst_abs_end_um=float(sw["worst_abs_end_um"][a, b]), least_speed=float(sw["least_speed"][a, b]),
                run_in_mm_at_1p25=c[0][0] * 1.25e-3)


def inward_pairs(sim: dict, tol_mm: float = 0.02) -> List[tuple]:
    """Consecutive runs that end within tol_mm of each other running toward each other: the halves of a hatch line
    split at the foot of the perpendicular from the lens axis."""
    out = []
    runs = sim["runs"]
    tol = tol_mm * sim["K16"]
    for i in range(len(runs) - 1):
        a, b = runs[i], runs[i + 1]
        if len(a["pts"]) != 1 or len(b["pts"]) != 1:
            continue
        ea, eb = np.asarray(a["pts"][-1], float), np.asarray(b["pts"][-1], float)
        da, db = ea - np.asarray(a["p0"], float), eb - np.asarray(b["p0"], float)
        if np.hypot(*(ea - eb)) <= tol and da @ db < -0.99 * np.hypot(*da) * np.hypot(*db):
            out.append((i, i + 1))
    return out


def _run_kinds(layer) -> List[int]:
    return [run[0][3] for _p0, run in scanprog.polylines(layer)]


def layer_study(cfg, prog, settings: Dict[str, Optional[dict]], model: str = "cd2", peaks: bool = True,
                per_run: bool = False) -> dict:
    """Layer 1 under each setting, as the supervisor hands it over (hatch turned toward the lens axis; the committed
    programs are turned already): the list time, the distribution of every run's end figures (hatch and contour
    apart), and the meeting points of split hatch lines."""
    K16 = cfg.scan.K() / 16.0
    L, n_turned = backref.make_inward(prog.layer(0), backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg,
                                      count=True)
    kinds = _run_kinds(L)
    res = dict(supervisor_turn_changes=int(n_turned), vectors=int(len(L)))
    for name, sky in settings.items():
        c = card(cfg, prog.timing(), sky)
        blob = c.build_records(L)[0]
        sim = simulate(blob, K16, model, c.park(), cfg)
        m = end_metrics(blob, K16, model=model, cfg=cfg, peaks=peaks, sim=sim)
        hatch = [r for r, k in zip(m["runs"], kinds) if k == 0]
        cont = [r for r, k in zip(m["runs"], kinds) if k == 1]
        pairs = [meeting(sim, sim["runs"][a], sim["runs"][b], cfg) for a, b in inward_pairs(sim)]
        res[name] = dict(
            t_list_s=m["t_list_s"], n_runs=len(m["runs"]), n_hatch=len(hatch), n_contour=len(cont),
            check_list=_refusal(blob, cfg), all=m["summary"], hatch=summarize(hatch) if hatch else {},
            contour=summarize(cont) if cont else {},
            meeting_points=dict(n=len(pairs), delta_um=_pct([p["delta_um"] for p in pairs]),
                                gap_um=_pct([p["gap_um"] for p in pairs]),
                                energy_ratio=_pct([p["energy_ratio"] for p in pairs]),
                                unmelted=int(sum(p["unmelted"] for p in pairs))))
        if per_run:
            res[name]["per_run"] = dict(kind=kinds, start_um=[round(r["start_um"], 1) for r in m["runs"]],
                                        end_um=[round(r["end_um"], 1) for r in m["runs"]],
                                        v_on=[round(r["v_on"], 4) for r in m["runs"]],
                                        v_off=[round(r["v_off"], 4) for r in m["runs"]])
    return res


def _selfcheck(model: str = "cd2") -> dict:
    """The model against its closed forms: the lag on a ramp, the 10 % settling of a step (cd2), and the
    frames-plus-sub-step evaluation against a direct run at 0.5 us."""
    m = MODELS[model]
    n = 400
    c = np.zeros((n, 2))
    c[50:, 0] = np.arange(n - 50) * TICK * 1000.0          # a ramp at 1000 mm/s from t = 0.5 ms
    (bp, ap), (bv, av) = _tf(model)
    pos = signal.lfilter(bp, ap, c, axis=0)
    lag = (c[-1, 0] - pos[-1, 0]) / 1000.0                 # s
    st = np.ones(n)
    st[0] = 0.0
    step = signal.lfilter(bp, ap, st)                       # a step at t = 0, linear over the first 10 us
    t10 = None
    if m["order"] == 2 and m["zeta"] >= 1.0:
        t10 = (np.flatnonzero(np.abs(1 - step) > 0.1)[-1] + 1) * TICK
    vel = (c - pos) / m["tau"] if m["order"] == 1 else signal.lfilter(bv, av, c, axis=0)
    sim = dict(c=c, pos=pos, vel=vel, model=model)
    kk = np.arange(0, (n - 1) * NC)
    pa, _ = _at(sim, kk)
    Phi, G0, G1 = _foh(model, H)
    x = np.zeros(len(_ss(model)[1]))
    cf = np.interp(kk * H, np.arange(n) * TICK, c[:, 0])
    direct = np.empty(len(kk))
    for i in range(len(kk)):
        direct[i] = x[0]
        if i + 1 < len(kk):
            x = Phi @ x + G0 * cf[i] + G1 * cf[i + 1]
    return dict(ramp_lag_ms=lag * 1e3, step_10pct_ms=None if t10 is None else t10 * 1e3,
                substep_vs_direct_max_nm=float(np.abs(pa[:, 0] - direct).max() * 1e6))


# ---------------------------------------------------------------------------------------------------- the figure
C_A, C_B, C_C = "#257de0", "#f47230", "#00b894"           # categorical slots 1-3 (validated, all pairs)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
RAMP = ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]


def figure(prof: dict, sw: dict, rec: dict, curve: dict, path: pathlib.Path) -> None:
    """The energy per unit length at a hatch line's two ends and across a meeting point under (a), (b) and (c); the
    sweep map; the least speed against the run-in at the pick's timelag."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap

    plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                         "axes.labelcolor": INK, "axes.spines.top": False, "axes.spines.right": False,
                         "hatch.linewidth": 0.8})
    fig = plt.figure(figsize=(13.5, 9.8))
    gs = fig.add_gridspec(2, 1, height_ratios=(1.0, 1.08), hspace=0.62, left=0.055, right=0.985, top=0.885,
                          bottom=0.085)
    top = gs[0].subgridspec(1, 3, wspace=0.26)
    bot = gs[1].subgridspec(1, 2, width_ratios=(2.05, 1.0), wspace=0.3)
    names = (("a", C_A), ("b", C_B), ("c", C_C))
    labels = dict(a="(a) RTC-style delays: laser on 250 us, off 500 us, mark delay 550 us",
                  b="(b) sky-writing with the driver tests' settings: run-in 200 us, run-out 200 us, timelag 250 us",
                  c=f"(c) sky-writing, recommended: run-in {rec['run_in_s'] * 1e6:g} us, run-out "
                    f"{rec['run_out_s'] * 1e6:g} us, timelag {rec['timelag_s'] * 1e6:g} us")
    panels = ((fig.add_subplot(top[0]), "start", "One 10 mm hatch line (255 W, 1.25 m/s): its start",
               "along the line from the intended start (mm)", (-0.35, 0.5)),
              (fig.add_subplot(top[1]), "end", "The same line: its end", "along the line from the intended end (mm)",
               (-0.5, 0.35)),
              (fig.add_subplot(top[2]), "meet", "Two halves of a hatch line meeting head-on, 10 um apart",
               "along the line from the meeting point (mm)", (-0.6, 0.6)))
    for ax, key, title, xl, xlim in panels:
        ax.axhline(1.0, color=INK2, lw=1.0, ls=(0, (6, 4)), zorder=1)
        ax.axvline(0.0, color=INK2, lw=0.6, zorder=1)
        ymax = 0.0
        for nm, col in names:
            s, r = prof[nm][key]
            ax.plot(s, r, color=col, lw=1.4, solid_joinstyle="round", solid_capstyle="round", zorder=3)
            sel = (np.asarray(s) >= xlim[0]) & (np.asarray(s) <= xlim[1])
            ymax = max(ymax, float(np.asarray(r)[sel].max()))
        ax.set_xlim(*xlim)
        ax.set_ylim(0, max(2.4, 1.08 * ymax))
        ax.set_xlabel(xl)
        ax.set_ylabel("energy per length / P/v  (1 = one pass at speed)")
        ax.set_title(title, fontsize=9, color=INK, loc="left")
        ax.grid(color=GRID, lw=0.5)
        y = -0.25
        for nm, col in names:                                     # the numbers each panel is about, under it
            ax.plot([0.0, 0.05], [y - 0.025, y - 0.025], transform=ax.transAxes, color=col, lw=2.2, clip_on=False)
            ax.text(0.07, y, f"({nm}) " + prof[nm][f"{key}_text"], transform=ax.transAxes, fontsize=7.4, color=INK,
                    va="top")
            y -= 0.085
    # the sweep map
    ax = fig.add_subplot(bot[0])
    ri = np.asarray(sw["run_in_us"], float)
    tl = np.asarray(sw["timelag_us"], float)
    W = np.asarray(sw["worst_abs_end_um"], float)
    ok = np.asarray(sw["passes"], bool) & ~np.asarray(sw["refused_by_limits"], bool)
    ex = np.r_[ri - 25.0, ri[-1] + 25.0]
    ey = np.r_[tl - 2.5, tl[-1] + 2.5]
    cmap = ListedColormap(RAMP)
    norm = BoundaryNorm([0, 10, 30, 100, 300, 1e9], cmap.N)
    pm = ax.pcolormesh(ex, ey, W.T, cmap=cmap, norm=norm, shading="flat", rasterized=True)
    for b_ in range(len(tl)):                                     # outline each row's run of passing cells
        a_ = np.flatnonzero(ok[:, b_])
        if not len(a_):
            continue
        for grp in np.split(a_, np.flatnonzero(np.diff(a_) > 1) + 1):
            ax.add_patch(plt.Rectangle((ri[grp[0]] - 25, tl[b_] - 2.5), 50 * len(grp), 5, fill=False, ec=INK,
                                       lw=1.3, zorder=4))
    lim_us = 500.0
    ax.add_patch(plt.Rectangle((ex[0], lim_us + 2.5), ex[-1] - ex[0], ey[-1] - lim_us - 2.5, fill=False,
                               hatch="////", ec=(1, 1, 1, 0.6), lw=0, zorder=2))
    ax.axhline(lim_us + 2.5, color=INK, lw=0.8, zorder=3)
    ax.text(ex[0] + 20, ey[-1] - 10, "hatched: refused by the limits block (laser delays over 500 us)", fontsize=7.4,
            color=INK, va="top", zorder=6, bbox=dict(boxstyle="square,pad=0.3", fc="white", ec="none", alpha=0.9))
    xr, yr = rec["run_in_us"], rec["timelag_us"]
    for (x, y, col, txt, xt, yt) in ((200, 250, C_B, "(b)", 420, 300), (xr, yr, C_C, "(c)", xr - 160, 610)):
        ax.plot([x], [y], "o", ms=8, mfc=col, mec="white", mew=1.8, zorder=5)
        ax.annotate(txt, (x, y), (xt, yt), fontsize=8.5, color=INK, zorder=6,
                    bbox=dict(boxstyle="square,pad=0.2", fc="white", ec="none", alpha=0.9),
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))
    cb = fig.colorbar(pm, ax=ax, ticks=[5, 20, 65, 200, 650], fraction=0.035, pad=0.012)
    cb.ax.set_yticklabels(["<= 10", "10-30", "30-100", "100-300", "> 300"], fontsize=7)
    cb.set_label("worst |end error| over the test lines (um)", fontsize=7.5, color=INK)
    cb.outline.set_visible(False)
    ax.set_xlim(ex[0], ex[-1])
    ax.set_ylim(ey[0], ey[-1])
    ax.set_xlabel("run-in move (us, whole frames; the driver is given 2.5 us less); run-out = timelag")
    ax.set_ylabel("timelag: the laser's on and off delay (us)")
    ax.set_title("Sweep of the sky-writing settings (cd2 model). Outlined: every end within +-10 um and >= 98 % "
                 "speed on the test lines", fontsize=9, color=INK, loc="left")
    # least speed against the run-in at the pick's timelag
    ax = fig.add_subplot(bot[1])
    x = np.asarray(curve["run_in_us"], float)
    ax.axhline(V_MIN, color=INK2, lw=1.0, ls=(0, (6, 4)))
    ax.text(x[0], V_MIN + 0.0004, "98 %", fontsize=7.2, color=INK2, va="bottom")
    for key, col, lab, dy in (("programs_1_10", INK, "programs,\nlayers 1-10", 0.0022),
                              ("test_lines", INK2, "test lines", -0.0016)):
        y = np.asarray(curve[key], float)
        ax.plot(x, y, color=col, lw=1.4, marker="o", ms=3.2, zorder=3)
        ax.text(x[-1] + 25, y[-1] + dy, lab, color=INK, fontsize=7.2, va="center", linespacing=1.0)
    for r in curve["all_layers"]:
        good = r["passes"]
        ax.plot([r["run_in_us"]], [r["least_speed"]], "D", ms=7.5, mfc=C_C if good else "white", mec=INK, mew=1.2,
                zorder=5)
        txt = f"every layer, {r['run_in_us']} us: {r['least_speed']:.4f}" + (" (c)" if good else "")
        xy_t = (r["run_in_us"] + 90, r["least_speed"] - 0.0075) if good else (r["run_in_us"] - 90, r["least_speed"] + 0.0075)
        ax.annotate(txt, (r["run_in_us"], r["least_speed"]), xy_t, fontsize=7.2, color=INK,
                    ha="left" if good else "right", va="center", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    w10 = [xx for xx, w in zip(curve["run_in_us"], curve["programs_1_10_worst_um"]) if w <= TOL_UM]
    lo = min(min(curve["test_lines"]), min(curve["programs_1_10"]))
    ax.set_ylim(max(0.9, lo - 0.004), 0.995)
    if w10:
        ax.text(x[-1] + 300, max(0.9, lo - 0.004) + 0.0015,
                f"every end within +-10 um from {min(w10)} us on (programs)", fontsize=7.2, color=INK, ha="right",
                va="bottom")
    ax.set_xlim(x[0] - 30, x[-1] + 320)
    ax.set_xlabel("run-in move (us)")
    ax.set_ylabel("least beam speed at gate on or off / mark speed")
    ax.set_title(f"At timelag {rec['timelag_us']} us: the speed floor sets the run-in", fontsize=9, color=INK,
                 loc="left")
    ax.grid(color=GRID, lw=0.5)
    handles = [plt.Line2D([], [], color=col, lw=2.2) for _, col in names]
    fig.legend(handles, [labels[n] for n, _ in names], loc="upper left", ncol=1, frameon=False, fontsize=8.2,
               bbox_to_anchor=(0.05, 0.995))
    fig.text(0.055, 0.012, "Galvo model, an estimate: a critically damped 2nd-order servo with a 0.50 ms lag on a "
             "ramp (the hurrySCAN 25's tracking error). Energy binned at the beam's center in 5 um bins; the laser "
             "follows its gate with no delay of its own.\nDiamonds: every layer (1000, about 400 000 runs) of both "
             "committed coupon programs. Test lines and programs: process/sky_ends.py.", ha="left", fontsize=7.2,
             color=INK2, linespacing=1.4)
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------- main
def _round(o, nd=5):
    """Floats to nd significant digits (so 1597.5e-6 s stays 0.0015975), for the JSON."""
    if isinstance(o, dict):
        return {k: _round(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_round(v, nd) for v in o]
    if isinstance(o, np.ndarray):
        return _round(o.tolist(), nd)
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else float(f"{float(o):.{nd}g}")
    return o


def _dumps(o, ind: str = "") -> str:
    """JSON, indented, with every list of plain values on one line."""
    nxt = ind + " "
    if isinstance(o, dict):
        if not o:
            return "{}"
        items = [f"{nxt}{json.dumps(str(k))}: {_dumps(v, nxt)}" for k, v in o.items()]
        return "{\n" + ",\n".join(items) + "\n" + ind + "}"
    if isinstance(o, list):
        if all(not isinstance(v, (dict, list)) for v in o):
            return json.dumps(o)
        return "[\n" + ",\n".join(nxt + _dumps(v, nxt) for v in o) + "\n" + ind + "]"
    return json.dumps(o)


def _text(r: dict, end: str) -> str:
    pct = lambda v: f"{round(100 * v) + 0:d}"                     # noqa: E731  (no "-0")
    um = lambda v: f"{round(v) + 0:+d}"                           # noqa: E731
    if end == "start":
        return f"starts {um(r['start_um'])} um at {pct(r['v_on'])} % speed, peak {r['peak_start']:.1f}"
    return f"ends {um(r['end_um'])} um at {pct(r['v_off'])} % speed, peak {r['peak_end']:.1f}"


def main() -> dict:
    import concurrent.futures
    import multiprocessing
    import os

    workers = max(1, min(4, os.cpu_count() or 1))
    if workers > 1:
        with concurrent.futures.ProcessPoolExecutor(workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            return _main(pool, workers)
    return _main(None, 1)


def _main(pool, workers: int) -> dict:
    t0 = time.time()
    OUT.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    cfg = Config()
    K16 = cfg.scan.K() / 16.0
    timing = timing_dict()
    start = _park(cfg)
    lay, tags = test_layer()
    checks = {m: _selfcheck(m) for m in MODELS}
    print("model checks:", {m: {k: (round(v, 4) if v is not None else None) for k, v in c.items()}
                            for m, c in checks.items()})
    progs = programs()
    vkw = dict(pool=pool, workers=workers)

    # (c) the sweep on the test lines; then candidates in order of the time they add, checked on the programs'
    # layers 1-10 and, if they pass there, on every layer: the first that passes on every layer is the pick
    sw = sweep(cfg, timing, lay, SWEEP_RUN_IN_US, SWEEP_TIMELAG_US)
    tried, pick = [], None
    for ri, tl in candidates(sw)[:16]:
        row = dict(run_in_us=ri, timelag_us=tl, layers_1_10=verify(sky_of(ri, tl), **vkw))
        if row["layers_1_10"]["passes"]:
            row["every_layer"] = verify(sky_of(ri, tl), n_layers=None, **vkw)
        tried.append(row)
        print(f"  candidate {ri}/{tl} us: layers 1-10 least speed {row['layers_1_10']['least_speed']:.4f}, worst "
              f"{row['layers_1_10']['worst_abs_end_um']:.1f} um"
              + (f"; every layer {row['every_layer']['least_speed']:.4f}, {row['every_layer']['worst_abs_end_um']:.1f}"
                 " um" if "every_layer" in row else "") + f" ({time.time() - t0:.0f} s)", flush=True)
        if row.get("every_layer", {}).get("passes"):
            pick = (ri, tl)
            break
    print(f"sweep: {int(sw['passes'].sum())} of {sw['passes'].size} pass on the test lines ({time.time() - t0:.0f} s)")
    if pick is None:
        raise SystemExit("no sky-writing setting passes")
    SKY_REC = sky_of(*pick)
    rec = dict(run_in_us=pick[0], timelag_us=pick[1], **SKY_REC)
    run_out_us = int(round(SKY_REC["run_out_s"] * 1e6 + QUARTER_US))
    settings = {"a_rtc": None, "b_sky_tests": SKY_TESTS, "c_sky_recommended": SKY_REC}

    # the least speed against the run-in at the pick's timelag: test lines, programs' layers 1-10, every layer
    j = sw["timelag_us"].index(pick[1])
    rows = [i for i, r in enumerate(sw["run_in_us"]) if r >= 1000]
    curve = dict(run_in_us=[sw["run_in_us"][i] for i in rows], timelag_us=pick[1],
                 test_lines=[float(sw["least_speed"][i, j]) for i in rows],
                 test_lines_worst_um=[float(sw["worst_abs_end_um"][i, j]) for i in rows])
    v10 = [verify(sky_of(r, pick[1]), **vkw) for r in curve["run_in_us"]]
    curve.update(programs_1_10=[v["least_speed"] for v in v10], programs_1_10_worst_um=[v["worst_abs_end_um"] for v in v10],
                 all_layers=[dict(run_in_us=t["run_in_us"], least_speed=t["every_layer"]["least_speed"],
                                  worst_abs_end_um=t["every_layer"]["worst_abs_end_um"],
                                  passes=t["every_layer"]["passes"])
                             for t in tried if "every_layer" in t and t["timelag_us"] == pick[1]])
    print(f"speed curve done ({time.time() - t0:.0f} s)")

    # the run-out: moves of whole frames around the timelag, at the picked run-in and timelag
    ro_rows = []
    for ro in range(int(0.6 * pick[1]) // 10 * 10, int(1.2 * pick[1]) + 1, 10):
        s = sweep(cfg, timing, lay, [pick[0]], [pick[1]], run_out_us=ro)
        ro_rows.append(dict(run_out_move_us=ro, worst_abs_end_um=float(s["worst_abs_end_um"][0, 0]),
                            least_speed=float(s["least_speed"][0, 0]), passes=bool(s["passes"][0, 0])))
    # the same values given round: the driver sizes the moves from them, and about half the lines get a frame more
    round_vals = dict(run_in_s=pick[0] * 1e-6, run_out_s=run_out_us * 1e-6, timelag_s=pick[1] * 1e-6)
    rs = sweep(cfg, timing, lay, [pick[0]], [pick[1]], literal=True, run_out_us=run_out_us)
    rounded = dict(setting=round_vals, test_lines=dict(worst_abs_end_um=float(rs["worst_abs_end_um"][0, 0]),
                                                       least_speed=float(rs["least_speed"][0, 0])),
                   programs_every_layer=verify(round_vals, n_layers=None, **vkw))
    print(f"round values: every layer least speed {rounded['programs_every_layer']['least_speed']:.4f}, worst "
          f"{rounded['programs_every_layer']['worst_abs_end_um']:.1f} um ({time.time() - t0:.0f} s)")

    # the test lines under (a), (b), (c), with the energy profiles
    cases, prof = {}, {}
    t_rtc = None
    for key, sky in settings.items():
        blob = _list(cfg, timing, lay, sky)
        sim = simulate(blob, K16, "cd2", start, cfg)
        m = end_metrics(blob, K16, cfg=cfg, profiles=True, sim=sim)
        tab = case_table(m, tags, sim, cfg)
        if sky is None:
            t_rtc = sim["ticks"]
        tab.update(t_list_ms=sim["ticks"] * TICK * 1e3, check_list=_refusal(blob, cfg), all_ends=m["summary"],
                   t_added_per_run_us_vs_rtc=(sim["ticks"] - t_rtc) * TICK * 1e6 / len(tags))
        cases[key] = tab
        line = m["runs"][tags.index("line")]
        mt = meeting(sim, sim["runs"][tags.index("meet10a")], sim["runs"][tags.index("meet10b")], cfg)
        ps, pe = line["profile_start"], line["profile_end"]
        prof[key[0]] = dict(start=(ps["s_mm"], np.asarray(ps["E_J_mm"]) / ps["nominal_J_mm"]),
                            end=(pe["s_mm"], np.asarray(pe["E_J_mm"]) / pe["nominal_J_mm"]),
                            meet=(mt["s_mm"], np.asarray(mt["E_J_mm"]) / mt["nominal_J_mm"]),
                            start_text=_text(line, "start"), end_text=_text(line, "end"),
                            meet_text=(f"gap {mt['gap_um']:.0f} um" if mt["gap_um"] >= 0 else
                                       f"overlap {-mt['gap_um']:.0f} um")
                            + f", energy near it {mt['energy_ratio']:.2f} x one pass")
    print(f"test lines done ({time.time() - t0:.0f} s)")

    # sensitivities: the recommended setting under the other models and with a laser delay; what each model needs
    sens = {}
    for model in ("lag1", "ud2"):
        blob = _list(cfg, timing, lay, SKY_REC)
        sim = simulate(blob, K16, model, start, cfg)
        m = end_metrics(blob, K16, model=model, cfg=cfg, sim=sim)
        mt = meeting(sim, sim["runs"][tags.index("meet10a")], sim["runs"][tags.index("meet10b")], cfg)
        sens[model] = dict(recommended_on_test_lines=m["summary"],
                           recommended_meeting_10um={k: v for k, v in mt.items() if k not in ("s_mm", "E_J_mm")},
                           recommended_on_layers_1_10=verify(SKY_REC, model=model, names=("coupons",), **vkw),
                           least_on_test_lines=least_run_in(cfg, timing, lay, [pick[1] - 5, pick[1]], model))
    sens["laser_delay_15us"] = {}
    for tl in (pick[1], pick[1] - 15):
        blob = _list(cfg, timing, lay, sky_of(pick[0], tl))
        sim = simulate(blob, K16, "cd2", start, cfg)
        sm = end_metrics(blob, K16, cfg=cfg, sim=sim, laser_delay_s=15e-6, peaks=False)["summary"]
        sens["laser_delay_15us"][f"timelag_{tl}us"] = {k: sm[k] for k in ("worst_abs_end_um", "least_speed",
                                                                         "start_um", "end_um", "passes")}
    print(f"sensitivities done ({time.time() - t0:.0f} s)")

    # layer 1 of the coupon programs
    l1 = {}
    for name, prog in progs.items():
        l1[name] = layer_study(cfg, prog, settings, per_run=(name == "coupons"))
        base = l1[name]["a_rtc"]["t_list_s"]
        for key in settings:
            r = l1[name][key]
            r["t_added_s_vs_rtc"] = r["t_list_s"] - base
            r["t_added_pct_vs_rtc"] = 100.0 * (r["t_list_s"] - base) / base
            r["t_added_per_run_us_vs_rtc"] = 1e6 * (r["t_list_s"] - base) / r["n_runs"]
    print(f"layer 1 done ({time.time() - t0:.0f} s)")

    lengths = {f"{v:g} m/s": dict(run_in_mm=SKY_REC["run_in_s"] * v * 1e3, run_out_mm=SKY_REC["run_out_s"] * v * 1e3)
               for v in (1.25, 0.8)}
    figure(prof, sw, rec, curve, IMG / "sky-ends.png")
    lim = xy2.default_limits(cfg)
    res = dict(
        what="Sky-writing against the RTC-style laser delays at the ends of FT-1's lines, through a galvo model "
             "(an estimate). sky_ends.py's docstring defines every figure.",
        model=dict(main="cd2", models={k: v["text"] for k, v in MODELS.items()}, checks=checks,
                   frame_latency="a frame's position takes effect at the end of its 10 us frame",
                   laser="on in every gate cell, no rise time", pool_um=POOL),
        units=dict(start_um="+: the melt begins after the intended start (gap); -: before it (overshoot)",
                   end_um="+: past the intended end (overshoot); -: short of it (shortfall)",
                   v_on="beam speed along the line at gate on / mark speed", v_off="the same at gate off",
                   peak="largest energy per unit length within 0.5 mm of the end (5 um bins) / nominal P/v",
                   gap_um="between where the two meeting pieces' gates turn off; +: a gap, -: melted from both "
                          "sides; unmelted if wider than a pool half-width",
                   energy_ratio="energy within a pool half-width of the point / one straight pass at speed",
                   t_added_per_run_us="list time with sky-writing minus with the RTC-style delays, per run"),
        settings=dict(a_rtc={k: timing[k] for k in ("laser_on_delay", "laser_off_delay", "mark_delay",
                                                    "polygon_delay", "jump_delay", "jump_delay_min", "jump_limit",
                                                    "v_jump")},
                      b_sky_tests=SKY_TESTS, c_sky_recommended=SKY_REC),
        recommended=dict(
            skywriting=SKY_REC, run_in_move_us=pick[0], run_out_move_us=run_out_us, timelag_us=pick[1],
            lengths=lengths, fits_2mm_box_margin_at_1p25=bool(max(lengths["1.25 m/s"].values()) <= 2.0),
            box_margin=dict(margin_mm=2.0, of="default_limits' d40 box: 2 mm past the edge of the Ø39.8 bed",
                            run_in_bits_at_1p25=int(round(1250.0 * K16 * SKY_REC["run_in_s"])),
                            margin_bits_x=int(lim.beds[0]["x_max"] - math.floor(19.9 * K16)),
                            room_left_mm_at_1p25=2.0 - lengths["1.25 m/s"]["run_in_mm"],
                            room_inside_30mm_build_area_mm=21.9 - 15.0 - lengths["1.25 m/s"]["run_in_mm"]),
            timelag_vs_limits=f"timelag {pick[1]} us = {xy2.Xy2Scan.half_us(pick[1] * 1e-6)} x 0.5 us; the limits "
                              f"block allows on_delay_max = {lim.on_delay_max} x 0.5 us",
            t_added_per_run_us_test_lines=cases["c_sky_recommended"]["t_added_per_run_us_vs_rtc"],
            criteria=f"every end within +-{TOL_UM:g} um along the line and >= {100 * V_MIN:g} % speed at gate on and "
                     "off, on the test lines and on every layer of both committed coupon programs; then the least "
                     "time added per run; timelag within the limits block",
            candidates_checked_on_programs=tried, speed_vs_run_in=curve, run_out_moves=ro_rows,
            as_round_values=rounded),
        test_lines=cases,
        sweep=dict(run_in_move_us=sw["run_in_us"], timelag_us=sw["timelag_us"],
                   run_out_move="the timelag rounded up to whole frames", driver_values="sky_of()",
                   run_in_mm_at_1p25=[round(x * 1.25e-3, 4) for x in sw["run_in_us"]],
                   run_in_mm_at_0p8=[round(x * 0.8e-3, 4) for x in sw["run_in_us"]],
                   worst_abs_end_um=np.round(sw["worst_abs_end_um"], 1).tolist(),
                   least_speed=np.round(sw["least_speed"], 4).tolist(),
                   t_added_per_run_us=np.round(sw["t_added_per_run_us"], 1).tolist(),
                   passes=sw["passes"].astype(int).tolist(), refused_by_limits=sw["refused_by_limits"].astype(int).tolist(),
                   n_pass=int(sw["passes"].sum()), n_pass_allowed=int((sw["passes"] & ~sw["refused_by_limits"]).sum())),
        sensitivity=sens,
        layer1=l1)
    res["runtime_s"] = time.time() - t0
    (OUT / "sky_ends.json").write_text(_dumps(_round(res)) + "\n")
    print(f"wrote {OUT / 'sky_ends.json'} and {IMG / 'sky-ends.png'} in {res['runtime_s']:.0f} s")
    return res


if __name__ == "__main__":
    main()
