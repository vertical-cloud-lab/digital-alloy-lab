"""Back-reflection rules for a recipe (issue 451; analysis/optics/back-reflection/README.md, second study).

The supervisor runs them next to the scan-field check: on the whole recipe before the purge, and on each layer's list as
released. Frame: the scan program's machine frame; the lens axis sits at (Scan.x_offset_mm, Scan.y_offset_mm), where
hw/rtc5.py's field = machine - offset puts it ((0, -30) in CAD v2).

- Keep-out about the lens axis (r_min_mm): no mark vector comes closer to the axis than this anywhere along its length.
  Near the axis the plate and the melt pool face the lens: a polished plate returns 274-311 W into the fiber core on the
  axis, a smooth melt pool up to 166 W, and the pool still up to 11-57 W at 2-12 mm (sim/run_pool.py). From 14 mm out
  the pool's worst is 4.3 W when the scan direction rule below holds.
- No parked beam (min_speed_mm_s): a beam held still digs a symmetric keyhole, an ideal cat's eye that returns up to
  40-150 W into the core (sim/run_pool.py); a keyhole leaning 5 deg or more (the beam moving) returns 0.1-0.6 W. A
  recipe here is vectors and speeds, so the way to park the beam is to crawl: marks slower than the floor are refused.
  (Short vectors are not: hatch clipped at a part's edge leaves 0.02 mm pieces that last microseconds.) The floor is an
  estimate: the keyhole leans by atan(v_scan / v_drill), and v_drill isn't measured for this laser.
- Scan direction (direction, min_angle_deg): a melt pool's front wall leans its normal back against the scan. Scanning
  away from the lens axis turns that normal toward the lens, and at some radius it points straight back up the beam:
  over the T3 blanks up to 29 W into the core, 32 W into the cladding and 212 W onto the collimator's housing;
  scanning at 90 deg or more from outward keeps a smooth pool to 4.1 W into the core and 16 W into the cladding
  (sim/run_pool.py, sim/run_cladding.py; a rippled pool can return more, sim/run_pool_ripple.py). 'inward' (the
  default) turns the recipe's hatch toward the axis with make_inward() before any check (inward_program: the melted
  area is the same, the jumps change) and then refuses anything that still breaks the rule; 'enforce' refuses
  outward hatch without changing it; 'warn' only logs it; 'off' skips the check. Contours (kind 1) are exempt: a
  closed loop must point outward somewhere.
- Bare-plate power cap (bare_layers, bare_max_W): off by default (None). Every return scales with the power; the
  commissioning ramp (fast-track README) starts at 50 W.
"""
from __future__ import annotations

from typing import Iterable, List, Optional, Tuple

import numpy as np

from .scanprog import Layer, ScanProgram

TOL_MM = 1e-6


def axis_xy(scan) -> Tuple[float, float]:
    """The lens axis in the machine frame (hw/rtc5.py: field = machine - offset)."""
    return float(scan.x_offset_mm), float(scan.y_offset_mm)


def axis_distance(segs, axis) -> np.ndarray:
    """Least distance (mm) from the lens axis to each vector (x0 y0 x1 y1), anywhere along it."""
    s = np.asarray(segs, float).reshape(-1, 4)
    a = s[:, :2] - np.asarray(axis, float)
    d = s[:, 2:] - s[:, :2]
    L2 = np.sum(d * d, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        t = np.where(L2 > 0, np.clip(-np.sum(a * d, 1) / L2, 0.0, 1.0), 0.0)
    p = a + t[:, None] * d
    return np.hypot(p[:, 0], p[:, 1])


def angle_from_outward(segs, axis) -> np.ndarray:
    """Least angle (deg) between each vector's direction and the outward radial direction from the lens axis, over
    the vector's length (the radial direction turns monotonically along a straight vector, so its two ends bound it).
    0 = scanning straight away from the axis, 180 = straight toward it; NaN for a zero-length vector."""
    s = np.asarray(segs, float).reshape(-1, 4)
    d = s[:, 2:] - s[:, :2]
    L = np.hypot(d[:, 0], d[:, 1])
    out = np.full(len(s), np.nan)
    ok = L > 0
    u = d[ok] / L[ok, None]
    worst = np.full(ok.sum(), 180.0)
    for e in (s[ok, :2], s[ok, 2:]):
        rvec = e - np.asarray(axis, float)
        r = np.hypot(rvec[:, 0], rvec[:, 1])
        c = np.where(r > 0, np.sum(u * rvec, 1) / np.where(r > 0, r, 1.0), 1.0)
        worst = np.minimum(worst, np.degrees(np.arccos(np.clip(c, -1.0, 1.0))))
    out[ok] = worst
    return out


def _layer_arrays(layer):
    segs = np.asarray(layer.segs, float).reshape(-1, 4)
    n = len(segs)
    P = np.asarray(getattr(layer, "power_W", np.zeros(n)), float).reshape(-1)
    v = np.asarray(getattr(layer, "speed_mm_s", np.full(n, np.inf)), float).reshape(-1)
    kind = np.asarray(getattr(layer, "kind", np.zeros(n)), float).reshape(-1)
    return segs, P, v, kind


def violations(rules, axis, segs, P, v, kind, index: int):
    """(errors, warnings): one line per rule a layer breaks."""
    errors, warnings = [], []
    if len(segs) == 0:
        return errors, warnings

    def line(what, mask):
        i = int(np.flatnonzero(mask)[0])
        s = segs[i]
        return (f"layer {index}: {int(mask.sum())} of {len(mask)} vectors {what}; the first ({s[0]:.2f}, {s[1]:.2f}) -> "
                f"({s[2]:.2f}, {s[3]:.2f}) mm")

    with np.errstate(invalid="ignore"):
        L = np.hypot(segs[:, 2] - segs[:, 0], segs[:, 3] - segs[:, 1])
        near = ~(axis_distance(segs, axis) >= rules.r_min_mm - TOL_MM)          # NaN: refused
        if near.any():
            errors.append(line(f"within {rules.r_min_mm:g} mm of the lens axis at ({axis[0]:g}, {axis[1]:g}) "
                               "(back-reflection keep-out)", near))
        bad_xy = ~np.isfinite(segs).all(1)
        if bad_xy.any():
            errors.append(line("with an end that is not a number", bad_xy))
        slow = ~(v >= rules.min_speed_mm_s)
        if slow.any():
            errors.append(line(f"marked slower than {rules.min_speed_mm_s:g} mm/s (a near-parked beam)", slow))
        if rules.bare_max_W is not None and index < rules.bare_layers:
            hot = ~(P <= rules.bare_max_W + TOL_MM)
            if hot.any():
                errors.append(line(f"above {rules.bare_max_W:g} W on a bare-plate layer (the first "
                                   f"{rules.bare_layers})", hot))
        if rules.direction != "off":
            ang = angle_from_outward(segs, axis)
            out = (kind == 0) & (L > 0) & ~(ang >= rules.min_angle_deg - 1e-9)
            if out.any():
                msg = line(f"scanned less than {rules.min_angle_deg:g} deg from straight away from the lens axis "
                           "(the melt pool's front wall can face the lens: scan hatch toward the axis)", out)
                (errors if rules.direction in ("enforce", "inward") else warnings).append(msg)
    return errors, warnings


def keepout_error(rules, axis, layer) -> Optional[str]:
    """The keep-out rule alone, for a driver's load_layer(): None, or the line check_layer() gives for it. The
    direction rule is left to the supervisor, which turns the hatch before it checks; the keep-out has no such step,
    so a layer that breaks it is wrong whoever loads it."""
    segs = _layer_arrays(layer)[0]
    if len(segs) == 0 or not rules.r_min_mm > 0:
        return None
    with np.errstate(invalid="ignore"):
        near = ~(axis_distance(segs, axis) >= rules.r_min_mm - TOL_MM)              # NaN: refused
    if not near.any():
        return None
    s = segs[int(np.flatnonzero(near)[0])]
    return (f"layer {int(layer.index)}: {int(near.sum())} of {len(near)} vectors within {rules.r_min_mm:g} mm of the "
            f"lens axis at ({axis[0]:g}, {axis[1]:g}) (back-reflection keep-out); the first ({s[0]:.2f}, {s[1]:.2f}) "
            f"-> ({s[2]:.2f}, {s[3]:.2f}) mm")


def check_layer(rules, axis, layer):
    """(errors, warnings) for one layer (scanprog.Layer or anything with .index, .segs, .power_W, .speed_mm_s, .kind)."""
    segs, P, v, kind = _layer_arrays(layer)
    return violations(rules, axis, segs, P, v, kind, int(layer.index))


def check_program(rules, axis, prog, layers: Iterable[int]):
    """(errors, warnings) over the recipe's layers (scanprog.ScanProgram)."""
    errors, warnings = [], []
    for k in layers:
        e, w = check_layer(rules, axis, prog.layer(k))
        errors += e
        warnings += w
    return errors, warnings


def _turn(s, a):
    """One hatch vector run toward the axis a: (pieces, changed). Reversed if it runs outward; split at the foot of the
    perpendicular from the axis if the foot falls inside it (both halves then end at the foot, tangential there)."""
    p0, p1 = s[:2], s[2:]
    d = p1 - p0
    L2 = float(d @ d)
    t = float(-((p0 - a) @ d) / L2) if L2 > 0 else 0.0
    if 0.0 < t < 1.0:
        f = p0 + t * d
        return [q for q in (np.r_[p0, f], np.r_[p1, f]) if np.hypot(q[2] - q[0], q[3] - q[1]) > 0], True
    if float(d @ (p0 - a)) > 0:                                  # runs outward from p0: reverse it
        return [np.r_[p1, p0]], True
    return [s], False


def make_inward(layer: Layer, axis, min_angle_deg: float = 90.0, count: bool = False):
    """The layer with every hatch vector (kind 0) turned to run toward the lens axis: reversed where that's enough,
    split at the foot of the perpendicular from the axis where the foot falls inside it (both halves then run toward
    the foot, tangential there). Contours are kept as they are. The melted area is the same; the scan order and the
    jumps change. With min_angle_deg 90 every hatch vector passes check_layer's direction rule. count=True also returns
    how many hatch vectors were reversed or split."""
    segs, P, v, kind = _layer_arrays(layer)
    a = np.asarray(axis, float)
    rows, Ps, vs, ks, parts = [], [], [], [], []
    part = np.asarray(getattr(layer, "part", np.zeros(len(segs))))
    n_changed = 0
    for i, s in enumerate(segs):
        if kind[i] != 0:
            pieces = [s]
        else:
            pieces, ch = _turn(s, a)
            n_changed += int(ch)
        for q in pieces:
            rows.append(q)
            Ps.append(P[i])
            vs.append(v[i])
            ks.append(kind[i])
            parts.append(part[i])
    out = Layer(layer.index, getattr(layer, "z_mm", 0.0), np.array(rows, float).reshape(-1, 4), np.array(Ps),
                np.array(vs), np.array(ks, np.uint8), np.array(parts, np.uint8))
    return (out, n_changed) if count else out


def inward_program(prog: ScanProgram, axis, min_angle_deg: float = 90.0) -> Tuple[ScanProgram, int]:
    """The recipe with every layer's hatch turned toward the lens axis (make_inward), and the number of hatch vectors
    that were reversed or split. The source, parts and parameter sets are kept; P and v follow each vector's part and
    kind as before."""
    segs, kinds, parts, ptr = [], [], [], [0]
    changed = 0
    for k in range(prog.n_layers):
        new, n = make_inward(prog.layer(k), axis, min_angle_deg, count=True)
        changed += n
        segs.append(new.segs)
        kinds.append(new.kind)
        parts.append(new.part)
        ptr.append(ptr[-1] + len(new.segs))
    if not segs:
        return prog, 0
    out = ScanProgram(np.vstack(segs), np.concatenate(kinds).astype(np.uint8), np.concatenate(parts).astype(np.uint8),
                      np.array(ptr, np.int64), prog.meta, prog.source)
    return out, changed
