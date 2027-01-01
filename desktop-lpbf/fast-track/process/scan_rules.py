"""What a scan program must look like for FT-1's scan controller to take it (Dec 31; audit 7 C-03, audit 1 C-21, C-22).

The controller checks every list against its limits block before it runs it (control/ftctl/hw/xy2.py check_list;
control/xy2-100/PROTOCOL.md §3.2), and the supervisor turns every hatch vector toward the lens axis before it hands a
layer over (control/ftctl/backref.py make_inward). Three things in the committed programs broke those rules, and this
module is what the generators (scan_program.py, optics_t3.py) now do about each:

- RUN_SLOW: a run's travel over its gate-on time must be at least the speed floor (100 mm/s). With RTC-style laser
  delays a mark is lit for its own time plus the laser-off minus laser-on delay (250 us in the programs, up to 500 us
  in what the limits block allows), so a mark shorter than about 28 um (57 um at 500 us) is refused. The hatch clipped
  at a part's corners, and the halves the supervisor's turn cut off near the foot of the perpendicular from the lens
  axis, left marks down to 0 um. Now no mark is shorter than FLOOR_MM, which passes at any delay the limits block
  allows (floor_mm). A mark that short melts nothing its neighbors don't: the pool around the end of the line it was
  cut from, or the next line's, is 140-190 um wide (print_checks.py checks every dropped piece).
- The supervisor's turn (make_inward) splits a hatch line where the foot of the perpendicular from the lens axis
  falls inside it, so both halves run toward the foot. The generators now do that turn themselves (turn_inward), stop
  each half FOOT_GAP_MM short of the foot, and put every end on the NPZ's 1 um grid so that the supervisor's turn,
  run again on the stored program, changes nothing (no split, no reversal: what is drawn is what runs).
- GATE_LONG: no gate-on stretch may be longer than the bed's limit, 67.77 ms with the built-in block (0.9 of the
  shortest a board could have with JP2 open). The T3 bars' contours held the gate 292.7 ms. A contour longer than
  RUN_MAX_FRAC of the limit is now cut into runs of equal length that overlap by SEAM_OVERLAP_MM at each seam, and the
  seams move along the contour from layer to layer (split_loop). No seam is closer than CORNER_CLEAR_MM to a corner:
  a run that starts or ends within about 0.7 mm of one has the mirrors still turning when the gate switches, and its
  end lands up to 90 um short at two thirds of the mark speed (control/program-runs.md, Dec 31).

Plus the keep-out (keepout.py): the layouts keep KEEPOUT_MARGIN_MM beyond it for the lens axis' position, which is
known only to a few tenths of a mm until the burned grid sets it (control/ftctl/fieldcal.py).

Frame: mm, the machine frame of cad/ft_model.py; the lens axis at keepout.AXIS.
"""
from __future__ import annotations

import math
from typing import List, Optional, Sequence, Tuple

import numpy as np

from keepout import AXIS

SPEED_FLOOR_MM_S = 100.0      # the controller's speed floor (xy2.default_limits: 100 mm/s)
OFF_MINUS_ON_MAX_S = 500e-6   # the latest laser-off minus laser-on delay the built-in limits block allows (1000 x 0.5 us)
POLY_DELAY_MAX_S = 500e-6     # and the longest polygon delay (50 x 10 us)
TICK_S = 10e-6                # one XY2-100 frame
FLOOR_MM = 0.06               # the shortest mark a program holds (floor_mm at 1.25 and 0.8 m/s gives 0.055 and 0.057)
FOOT_GAP_MM = 0.005           # each half of a hatch line split at the foot stops this short of it (5 um)
END_MARGIN_MM = 0.0005        # every hatch end runs toward the axis by at least this (0.5 um), on the NPZ's 1 um grid
KEEPOUT_MARGIN_MM = 0.5       # layouts keep this much beyond the keep-out: the lens axis' position before the grid
RUN_MAX_FRAC = 0.8            # a contour run holds the gate on for at most this share of the bed's limit
GATE_ON_MAX_S = 0.06777       # the built-in block's limit for every bed (xy2.default_limits, board taken as JP2 open)
SEAM_OVERLAP_MM = 0.05        # contour runs overlap this much at each seam
CORNER_CLEAR_MM = 1.0         # a contour seam stays this far from every corner: the mirrors have settled after the
                              # corner before a run's gate turns off, and a run's gate is on before the next one
GOLDEN = (math.sqrt(5.0) - 1.0) / 2.0

# Sky-writing for the XY2-100 controller (Xy2Scan(skywriting=...); PR 556), carried in each program's metadata so the
# check and the driver use the same: run-in and run-out at the mark speed with the gate off, and the gate's lag behind
# the command (the laser on and off delays). process/sky_ends.py chose it on a galvo model (critically damped, 0.5 ms
# tracking error): over every layer of both coupon programs, every end of every run lands within 6.4 um of where it
# is commanded and the mirrors are at 98 % of the mark speed or more when the gate turns on and off. The quarter-frame
# values matter: the controller rounds each move up to whole 10 us frames, and 1600 / 500 us leave half the lines a
# frame slow (97.3 %). The timelag is the limits block's ceiling (on_delay_max, 500 us). Without sky-writing (RTC-style
# delays) the model leaves the hatch ends 0.17 mm short and every pair of pieces that meet at a foot unmelted between
# them; with the driver tests' 200 / 200 / 250 us, 0.5-0.6 mm gaps there. Retune on the bench with a delay pattern.
SKYWRITING = dict(run_in_s=1597.5e-6, run_out_s=497.5e-6, timelag_s=500e-6)


def floor_mm(v_mm_s: float, off_minus_on_s: float = OFF_MINUS_ON_MAX_S, v_floor: float = SPEED_FLOOR_MM_S) -> float:
    """The shortest single mark at v that passes RUN_SLOW with the given laser-off minus laser-on delay: travel L over
    a gate-on time of L/v rounded up to a frame (at most one more) plus the delay difference."""
    return v_floor * (off_minus_on_s + TICK_S) / (1.0 - v_floor / v_mm_s)


def q_um(p) -> np.ndarray:
    """Onto the NPZ's 1 um grid (scan_program.save_build stores int32 um; load_build and scanprog.load_npz divide by
    1000), as the same floats the loaders give back."""
    return np.round(np.asarray(p, float) * 1000.0) / 1000.0


def end_inward(p0, p1, axis=AXIS) -> np.ndarray:
    """How far (mm) each vector's end runs toward the axis per unit length: -(d . (p1 - a)) / |d|. make_inward leaves
    a vector alone (no split, no reversal) exactly when this is >= 0; check_layer's direction rule then holds too."""
    p0, p1 = np.atleast_2d(p0), np.atleast_2d(p1)
    d = p1 - p0
    L = np.hypot(d[:, 0], d[:, 1])
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(L > 0, -np.sum(d * (p1 - np.asarray(axis, float)), 1) / np.where(L > 0, L, 1.0), -np.inf)


def _nudge(p0, p1, axis, floor) -> Optional[Tuple[np.ndarray, np.ndarray]]:
    """A piece on the 1 um grid whose end runs toward the axis: p0 moved by up to 1 um, p1 pulled back by up to
    8 um. A short piece's direction swings with its ends' rounding, and the foot of the perpendicular from the axis,
    30 mm off, swings 30 mm times that, so rounding alone can leave the foot inside it. None if no nudge works."""
    d = p1 - p0
    L = math.hypot(d[0], d[1])
    if L <= 0:
        return None
    u = d / L
    q0s = [q_um(p0) + np.array([dx, dy]) * 1e-3 for dx in (0, -1, 1) for dy in (0, -1, 1)]
    for back in (0.0, 1.0, 2.0, 3.0, 5.0, 8.0):
        q1 = q_um(p1 - u * back * 1e-3)
        for q0 in q0s:
            if math.hypot(*(q1 - q0)) >= floor and end_inward(q0, q1, axis)[0] >= END_MARGIN_MM:
                return q0, q1
    return None


def turn_inward(segs: np.ndarray, kinds: np.ndarray, pidx: np.ndarray, axis=AXIS, floor: float = FLOOR_MM,
                gap: float = FOOT_GAP_MM) -> Tuple[np.ndarray, np.ndarray, np.ndarray, dict]:
    """One layer's vectors with every hatch vector (kind 0) running toward the lens axis, as backref.make_inward turns
    them (reversed where that is enough; split at the foot of the perpendicular from the axis where the foot falls
    inside, the halves in make_inward's order, p0's half first), but:
    - each half stops `gap` short of the foot;
    - no hatch piece shorter than `floor` is kept;
    - every end is on the 1 um grid with the end running toward the axis by END_MARGIN_MM or more (nudged if rounding
      broke that), so make_inward run again on the stored program changes nothing.
    Contours (kind 1) are put on the grid unchanged. Returns (segs, kinds, pidx, stats)."""
    a = np.asarray(axis, float)
    out_s, out_k, out_p = [], [], []
    st = dict(hatch_in=0, split=0, reversed=0, dropped=0, dropped_mm=0.0, nudged=0, dropped_pieces=[])
    for s, kd, pi in zip(segs, kinds, pidx):
        if kd != 0:
            out_s.append(np.r_[q_um(s[:2]), q_um(s[2:])])
            out_k.append(kd)
            out_p.append(pi)
            continue
        st["hatch_in"] += 1
        p0, p1 = np.asarray(s[:2], float), np.asarray(s[2:], float)
        d = p1 - p0
        L2 = float(d @ d)
        t = float(-((p0 - a) @ d) / L2) if L2 > 0 else 0.0
        if 0.0 < t < 1.0:
            st["split"] += 1
            f = p0 + t * d
            pieces = []
            for q in (p0, p1):
                v = f - q
                Lq = math.hypot(v[0], v[1])
                pieces.append((q, f - v / Lq * gap) if Lq > gap else (q, q))
        elif float(d @ (p0 - a)) > 0:
            st["reversed"] += 1
            pieces = [(p1, p0)]
        else:
            pieces = [(p0, p1)]
        for q0, q1 in pieces:
            Lq = math.hypot(*(q1 - q0))
            if Lq < floor:
                if Lq > 0:
                    st["dropped"] += 1
                    st["dropped_mm"] += Lq
                    st["dropped_pieces"].append((*q0, *q1, int(pi)))
                continue
            r0, r1 = q_um(q0), q_um(q1)
            if end_inward(r0, r1, a)[0] < END_MARGIN_MM or math.hypot(*(r1 - r0)) < floor:
                fixed = _nudge(q0, q1, a, floor)
                if fixed is None:
                    st["dropped"] += 1
                    st["dropped_mm"] += Lq
                    st["dropped_pieces"].append((*q0, *q1, int(pi)))
                    continue
                st["nudged"] += 1
                r0, r1 = fixed
            out_s.append(np.r_[r0, r1])
            out_k.append(0)
            out_p.append(pi)
    S = np.array(out_s, float).reshape(-1, 4)
    return S, np.array(out_k, np.uint8), np.array(out_p, np.uint8), st


def _loop_points(segs: np.ndarray) -> np.ndarray:
    pts = [segs[0, :2]] + [s[2:] for s in segs]
    return np.array(pts, float)


def clear_of_corners(s: float, verts: Sequence[float], P: float, clear: float = CORNER_CLEAR_MM) -> float:
    """The arc position nearest to s (mm along a closed polyline of length P with corners at `verts`) that is at
    least `clear` from every corner. A side shorter than 2 x clear has no such place, so a seam near it goes to the
    nearest one on a side that has; ValueError if no side is long enough."""
    s = s % P
    v = sorted(float(x) % P for x in verts)
    best = None
    for i, a in enumerate(v):
        b = v[i + 1] if i + 1 < len(v) else v[0] + P                # the side from this corner to the next
        lo, hi = a + clear, b - clear
        if hi < lo - 1e-12:
            continue
        for shift in (-P, 0.0, P):                                   # the nearest copy of the side round the loop
            c = min(max(s, lo + shift), hi + shift)
            if best is None or abs(c - s) < abs(best - s) - 1e-12:
                best = c
    if best is None:
        raise ValueError(f"no side of this contour is {2 * clear:g} mm long: it has no place for a seam "
                         f"{clear:g} mm from its corners")
    return best % P


def split_loop(segs: np.ndarray, n: int, overlap: float = SEAM_OVERLAP_MM, phase: float = 0.0,
               clear: float = CORNER_CLEAR_MM) -> List[np.ndarray]:
    """A closed polyline (chained segments, last end on the first start) cut into n runs of about equal arc length,
    the first starting `phase` mm along it. Each run goes on `overlap` mm past its nominal end, over the next run's
    start, so no seam is left open. A seam closer than `clear` to a corner moves along the contour to `clear` from it
    (clear_of_corners), so every run starts at least `clear` before a corner and ends at least `clear` + `overlap`
    after one: the gate switches with the mirrors on a straight line at the mark speed. Returns n arrays of
    segments."""
    pts = _loop_points(segs)
    seg_len = np.hypot(*(pts[1:] - pts[:-1]).T)
    cum = np.r_[0.0, np.cumsum(seg_len)]
    P = float(cum[-1])
    verts = cum[:-1]                                          # arc position of each corner (the first is 0)

    def at(s):
        s = s % P
        i = min(int(np.searchsorted(cum, s, side="right") - 1), len(seg_len) - 1)
        f = (s - cum[i]) / seg_len[i] if seg_len[i] > 0 else 0.0
        return pts[i] + f * (pts[i + 1] - pts[i])

    Lp = P / n
    seams = [clear_of_corners(phase + k * Lp, verts, P, clear) for k in range(n)]   # each run starts on its seam
    runs = []
    for k in range(n):
        s0 = seams[k]
        s1 = seams[(k + 1) % n] + overlap                         # ... and ends `overlap` past the next seam
        while s1 <= s0 + 1e-9:
            s1 += P
        if n > 1 and not (Lp - 2 * clear - 1e-9 <= s1 - overlap - s0 <= Lp + 2 * clear + 1e-9):
            raise ValueError(f"run {k} of {n} would be {s1 - overlap - s0:.3f} mm for a nominal {Lp:.3f} mm: the "
                             f"seams can't be kept {clear:g} mm from this contour's corners")
        cuts = [s0] + [v + P * m for m in (0, 1) for v in verts if s0 + 1e-9 < v + P * m < s1 - 1e-9] + [s1]
        cuts = sorted(cuts)
        q = [at(c) for c in cuts]
        runs.append(np.array([(*q[i], *q[i + 1]) for i in range(len(q) - 1)], float))
    return runs


def contour_runs(segs: np.ndarray, v_mm_s: float, polygon_delay_s: float, off_minus_on_s: float, layer: int,
                 gate_on_max_s: float = GATE_ON_MAX_S, frac: float = RUN_MAX_FRAC,
                 overlap: float = SEAM_OVERLAP_MM, clear: float = CORNER_CLEAR_MM) -> List[np.ndarray]:
    """One part's contour as runs that each hold the gate on for at most frac x gate_on_max_s (a run's gate-on time:
    its marks at v, a polygon delay at each corner inside it, and the laser-off minus laser-on delay). A contour that
    fits is one run, as before. Otherwise it is cut into the fewest equal runs that fit, with the seams moved along
    the contour by the golden ratio of a run's length each layer, so no two layers in a row share a seam. A seam
    that would fall within CORNER_CLEAR_MM of a corner is moved clear of it (split_loop), which can make a run up to
    2 x CORNER_CLEAR_MM longer than the rest; the count of runs allows for that."""
    pts = _loop_points(segs)
    P = float(np.hypot(*(pts[1:] - pts[:-1]).T).sum())
    budget = frac * gate_on_max_s - off_minus_on_s
    corners = len(segs) - 1
    if P / v_mm_s + corners * polygon_delay_s <= budget:
        return [segs]
    n = 2
    while (P / n + overlap + 2 * clear) / v_mm_s + min(corners, 3) * polygon_delay_s > budget:   # at most 3 corners
        n += 1                                                                                   # in a run
    phase = ((layer * GOLDEN) % 1.0) * (P / n)
    return split_loop(segs, n, overlap, phase, clear)


def gate_on_s(run: np.ndarray, v_mm_s: float, polygon_delay_s: float, off_minus_on_s: float) -> float:
    L = float(np.hypot(run[:, 2] - run[:, 0], run[:, 3] - run[:, 1]).sum())
    return L / v_mm_s + (len(run) - 1) * polygon_delay_s + off_minus_on_s


def keepout_clear(points: Sequence[Tuple[float, float]], keepout_mm: float, axis=AXIS) -> float:
    """Least distance (mm) from the axis to a set of points, less the keep-out."""
    P = np.asarray(points, float).reshape(-1, 2)
    return float(np.hypot(P[:, 0] - axis[0], P[:, 1] - axis[1]).min() - keepout_mm)
