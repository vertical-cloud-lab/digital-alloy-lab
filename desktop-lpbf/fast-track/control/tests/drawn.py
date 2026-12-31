"""What the simulated scan controller drew, against what the scan program asked for (Sterling's Dec 31 request on
PR 683, part 3: "compare what the simulated controller drew with what the file asked for: every line present, right
power and speed, ends melted, nothing inside the keep-out").

The controller's side is what it ran: the list it was sent, rendered frame by frame by the firmware's rules
(xy2.render, as the fake controller and the C core run it), cut at the frames it reports having sent. The beam is put
through PR 682's galvo model (process/sky_ends.py: critically damped, 0.5 ms tracking error), so an end counts as
melted only where the beam really is when the gate turns on and off. The file's side is the layer the supervisor
released (the program's vectors, or after a cut what was left of them: scanprog.remainder).

- every line present: one run a polyline of the layer, in its order, through the same points (to the bit);
- power and speed: each run's POWER code is the vector's watts through Xy2Scan.da, and its MARK_SPEED the vector's
  speed; the frames' power while the gate is on is that code;
- ends melted: the beam within END_TOL_UM of each run's first and last point along the line when the gate turns on
  and off, at V_MIN of the mark speed or more (PR 682's criteria);
- keep-out: no gate-on frame above KEEPOUT_ABOVE_W with the beam closer than the keep-out to the lens axis (the
  field frame's origin).

coverage() turns the lists of one layer into the stretch of each vector each list melted, for the holds: a layer
picked up after a cut must cover every vector once, with no gap and nothing melted twice.
"""
from __future__ import annotations

import pathlib
import sys
from typing import Dict, List, Optional

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
PROCESS = HERE.parents[1] / "process"
if str(PROCESS) not in sys.path:
    sys.path.insert(0, str(PROCESS))

import sky_ends  # noqa: E402  (PR 682's galvo model; needs scipy)
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import polylines  # noqa: E402

END_TOL_UM = 10.0          # process/sky_ends.py TOL_UM
V_MIN = 0.98               # process/sky_ends.py V_MIN
KEEPOUT_ABOVE_W = 50.0     # process/keepout.py: lines at or below this power may lie inside the keep-out
NC = xy2.CELLS


def asked_runs(card, layer) -> List[dict]:
    """The layer's polylines as the controller should get them: first point and points in field bits, the POWER code
    and the MARK_SPEED, and the indices of the layer's vectors in each."""
    out, i = [], 0
    for p0, run in polylines(layer):
        n = len(run)
        out.append(dict(p0=card.bits(p0), pts=[card.bits(p1) for p1, *_ in run], P=card.da(run[0][1]),
                        v_q16=card.speed(run[0][2]), P_W=float(run[0][1]), v_mm_s=float(run[0][2]),
                        vec=list(range(i, i + n))))
        i += n
    return out


def compare(card, layer, entry: dict, keepout_mm: float, cfg=None) -> dict:
    """One list the controller ran (an entry of FakeXy2Device.executed: blob, start, frames) against the layer it was
    made from. Returns counts, the worst figures and `problems` (empty when every check passes). A list cut short is
    checked over the runs it finished, the run it was cut in up to the cut."""
    cfg = cfg or card.cfg
    blob, start = entry["blob"], entry["start"]
    sim = sky_ends.simulate(blob, card.K, "cd2", start, cfg)
    runs = sim["runs"]
    asked = asked_runs(card, layer)
    frames = int(entry.get("frames", sim["ticks"]))
    cells = frames * NC
    problems = []
    if len(runs) != len(asked):
        problems.append(f"{len(runs)} runs drawn for the {len(asked)} the layer has")
    n_ok = n_lines = 0
    for i, (r, a) in enumerate(zip(runs, asked)):
        if tuple(r["p0"]) != tuple(a["p0"]) or [tuple(p) for p in r["pts"]] != [tuple(p) for p in a["pts"]]:
            problems.append(f"run {i}: drawn through other points than the layer's")
        if r["P"] != a["P"]:
            problems.append(f"run {i}: power code {r['P']}, the layer asks {a['P']} ({a['P_W']:g} W)")
        if r["v_q16"] != a["v_q16"]:
            problems.append(f"run {i}: speed {r['v_q16']}, the layer asks {a['v_q16']} ({a['v_mm_s']:g} mm/s)")
        n_lines += len(a["vec"])
    em = sky_ends.end_metrics(blob, card.K, model="cd2", start=start, cfg=cfg, peaks=False, sim=sim)["runs"]
    worst = dict(start_um=0.0, end_um=0.0, v_on=1.0, v_off=1.0)
    finished = cut_in = 0
    for i, (r, m) in enumerate(zip(runs, em)):
        on, off = r["win"]
        if on >= cells:                       # never started: the list was cut before it
            continue
        if abs(m["start_um"]) > END_TOL_UM or m["v_on"] < V_MIN:
            problems.append(f"run {i}: the gate turns on {m['start_um']:+.1f} um from its start at "
                            f"{m['v_on']:.1%} of the mark speed")
        worst["start_um"] = max(worst["start_um"], abs(m["start_um"]))
        worst["v_on"] = min(worst["v_on"], m["v_on"])
        if off > cells:                       # cut in this run: its end wasn't reached
            cut_in += 1
            continue
        finished += 1
        if abs(m["end_um"]) > END_TOL_UM or m["v_off"] < V_MIN:
            problems.append(f"run {i}: the gate turns off {m['end_um']:+.1f} um from its end at "
                            f"{m['v_off']:.1%} of the mark speed")
        worst["end_um"] = max(worst["end_um"], abs(m["end_um"]))
        worst["v_off"] = min(worst["v_off"], m["v_off"])
        n_ok += 1
    # the frames' power while the gate is on is the code of the run it belongs to
    gate = sim["gate"][:cells].reshape(-1, NC).any(axis=1)
    codes = sorted({int(c) for c in np.unique(sim["power"][:frames][gate])}) if gate.any() else []
    if set(codes) - {a["P"] for a in asked}:
        problems.append(f"power codes {sorted(set(codes) - {a['P'] for a in asked})} lit that no run asks for")
    # the keep-out: the beam at the end of each gate-on frame, the frames above KEEPOUT_ABOVE_W
    pos = sim["pos"][1:frames + 1]
    watts = sky_ends._watts(sim["power"][:frames], cfg) if frames else np.zeros(0)
    hot = gate & (np.asarray(watts) > KEEPOUT_ABOVE_W)
    r_min = float(np.hypot(pos[hot, 0], pos[hot, 1]).min()) if hot.any() else float("inf")
    if r_min < keepout_mm:
        problems.append(f"the beam lit above {KEEPOUT_ABOVE_W:g} W at {r_min:.2f} mm from the lens axis, inside the "
                        f"{keepout_mm:g} mm keep-out")
    # a list cut short: where the galvo model has the beam when the gate went off, against the point the supervisor
    # picks the layer up from (Xy2Scan.cut_point: the command a timelag earlier). + : the beam was past it (that much
    # is melted twice); - : short of it (a gap)
    cut_err_um = None
    lit = np.flatnonzero(sim["gate"][:cells]) if frames < sim["ticks"] else np.zeros(0, int)
    if len(lit):
        k = int(lit[-1]) + 1
        p, _ = sky_ends._at(sim, [k])
        tau = (k - card.half_us(card.sky["timelag_s"])) / NC
        i0 = int(np.floor(tau))
        c = sim["c"]
        q = c[i0] + (c[min(i0 + 1, len(c) - 1)] - c[i0]) * (tau - i0)
        u = c[min(i0 + 1, len(c) - 1)] - c[i0]
        nu = float(np.hypot(*u))
        if nu > 0:
            cut_err_um = round(1e3 * float((p[0] - q) @ (u / nu)), 2)
    return dict(runs=len(runs), runs_asked=len(asked), lines=n_lines, runs_finished=finished, runs_cut=cut_in,
                frames=frames, planned=sim["ticks"], worst_start_um=round(worst["start_um"], 2),
                worst_end_um=round(worst["end_um"], 2), min_v_on=round(worst["v_on"], 4),
                min_v_off=round(worst["v_off"], 4), r_min_lit_mm=round(r_min, 3), cut_err_um=cut_err_um,
                problems=problems)


def coverage(card, layer, entry: dict) -> Dict[int, List[tuple]]:
    """The stretch of each of the whole layer's vectors that one list melted: {whole index: [(a, b)]} as fractions of
    the vector, the beam taken a timelag behind the commands (the delay the sky-writing is tuned to; where the galvo
    model puts it at the mark speed). `layer` is the one the list was made from: a remainder carries its vectors'
    places in the whole layer (src, f0)."""
    blob, start = entry["blob"], entry["start"]
    w = xy2._walk(list(xy2.iter_records(blob)), start)
    frames = int(entry.get("frames", w["ticks"]))
    lag = card.half_us(card.sky["timelag_s"])
    g = xy2._gate_cells(w["wins"], w["ticks"])[:frames]
    bits = np.unpackbits(g.astype("<u4").view(np.uint8).reshape(-1, 4), axis=1, bitorder="little")[:, :NC].ravel()
    d = np.diff(np.r_[0, bits.astype(np.int8), 0])
    on, off = np.flatnonzero(d == 1), np.flatnonzero(d == -1)      # gate-on stretches, in 0.5 us cells
    src = layer.src if layer.src is not None else np.arange(len(layer))
    out: Dict[int, List[tuple]] = {}
    if len(w["marks"]) != len(layer):
        raise ValueError(f"{len(w['marks'])} marks in the list for the layer's {len(layer)} vectors")
    t0s = np.array([t for t, _ in w["marks"]], float)
    ns = np.array([n for _, n in w["marks"]], float)
    for a, b in zip((on - lag) / NC, (off - lag) / NC):              # the beam's stretch, in the commands' frames
        hit = np.flatnonzero((t0s < b) & (t0s + ns > a) & (ns > 0))
        for m in hit:
            fa = max(0.0, (a - t0s[m]) / ns[m])
            fb = min(1.0, (b - t0s[m]) / ns[m])
            if m == 0 and layer.f0:                                  # a remainder's first vector: as of the whole one
                fa, fb = layer.f0 + fa * (1 - layer.f0), layer.f0 + fb * (1 - layer.f0)
            out.setdefault(int(src[m]), []).append((fa, fb))
    return out


def gaps_and_overlaps(cov: Dict[int, List[tuple]], lengths_mm: np.ndarray, tol_mm: float = 0.001,
                      floor_mm: float = 0.06) -> dict:
    """Over one layer's lists: every vector covered from 0 to 1, once. A gap or an overlap longer than tol_mm counts;
    a gap at a cut no longer than floor_mm (the piece scanprog.remainder drops) is counted apart, as allowed."""
    gaps, overlaps, small = [], [], []
    for v, L in enumerate(lengths_mm):
        iv = sorted(cov.get(v, []))
        if not iv:
            gaps.append((v, 0.0, 1.0, float(L)))
            continue
        x = 0.0
        for a, b in iv:
            if (a - x) * L > tol_mm:
                (small if (a - x) * L <= floor_mm else gaps).append((v, x, a, float((a - x) * L)))
            elif (x - a) * L > tol_mm:
                overlaps.append((v, a, min(x, b), float((min(x, b) - a) * L)))
            x = max(x, b)
        if (1.0 - x) * L > tol_mm:
            (small if (1.0 - x) * L <= floor_mm else gaps).append((v, x, 1.0, float((1.0 - x) * L)))
    return dict(gaps=gaps, overlaps=overlaps, small_gaps=small)
