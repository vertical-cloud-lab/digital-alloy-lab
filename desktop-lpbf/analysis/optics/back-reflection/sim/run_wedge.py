#!/usr/bin/env python3
"""A wedged window (issue 451, §10.6): its ghosts, and what its turn of the beam does to the melt pool's return.

1. Ghosts. run_stray.ghosts() mirrors each glass face's ghost off the forward chief ray below the stack and leaves
   out the glass's refraction. For parallel faces that is exact in direction (the refractions in and out cancel) and
   moves where the ray crosses by a fraction of a millimeter. In a wedge it isn't: the lower face's ghost leaves
   through a face at another angle. Here each ghost's chief ray is traced through the glass: down from above the
   stack through the faces above it (refracting), reflected at the face, back up through them (refracting) and out.
   Its focus is put on that ray at the distance from the face to the bed's focus, as run_stray.ghosts() has it (the
   glass's focal shift, about 1-2 mm, is left out). The worst W/cm2 is where it lands, over the same bed points as
   run_stray.py (a 4 mm grid on the T3 blanks), not counting ghosts that go back into the lens. The level and 2 deg
   tilt rows repeat run_stray.py's, to check this against out/stray.json.

2. The melt pool. A wedge turns the beam by about (n - 1) x its angle. The galvos make up the position, so every
   chief ray reaches the bed leaning a little more one way, and a uniform lean acts on the returns like a head tilt
   (run_design.py, §10.3). The smooth pool's worst case (run_pool_ripple.py's Rq 0 row: 170 dimples, the T3 blanks
   on a 2 mm grid, k 0.58-0.86, the cladding, housing and head at run_cladding.py's points) is re-run with the
   window wedged both ways, and with the head tilted 0.5, 1 and 3 deg, to compare. The wedge is in
   returns.geometry's forward trace and in the return's trace back up.

3. The design basis. Part 2 runs on run_pool_ripple.py's grid (2 mm, 30 shapes, 400 rays), where the level and
   3 deg rows come out a little lower than the numbers quoted elsewhere. So the cases that matter are also run on
   run_design.py's basis for the core (a 1 mm grid over the blanks, 40 shapes, 8 directions) and run_cladding.py's
   for the cladding, housing and head (its 60 points, 600 rays, k 0.58 and 0.86). Its level and 3 deg rows repeat
   out/design.json's tilt_pool and out/cladding.json. The window wedged the wrong way round (thick edge -y) is here
   too, as a wedge's setup error. --design-only re-runs part 3 alone into an existing out/wedge.json, checking that
   the core rows already there come out the same, and adds the cladding cases it lacks (a few minutes).

4. The field (wedge_field(), --field-only to add it to an existing out/wedge.json in a few seconds). For each wedge
   and k 0.58, 0.72 and 0.86, over the T3 blanks on a 2 mm grid: the chief ray's extra lean on the bed against the
   level window at the same k, and the window's thickness where the chief ray crosses each face, against its 5 mm
   at the center (0, -6.5). The focus moves by about (1 - 1/n) x that change (a plate's focal shift; estimate).

The slide isn't wedged here: it is 1.0 mm thick and Ø101.6, and a 1-2 deg wedge changes the thickness by 1.8-3.5 mm
across it, so a wedged slide would be a thick custom part, not a cheap cover slide.

-> out/wedge.json.  Run: /path/to/python desktop-lpbf/analysis/optics/back-reflection/sim/run_wedge.py
(numpy; about 5 min on two processes, < 4 GB; --ghosts-only for parts 1 and 4, a few seconds)
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import beamline as B  # noqa: E402
import returns as RT  # noqa: E402
import run_cladding as RC  # noqa: E402
import run_pool as RP  # noqa: E402
import run_pool_ripple as RPR  # noqa: E402
import surfaces as S  # noqa: E402
import run_stray as ST  # noqa: E402

V_R = 0.0025          # the V-coated slide, a face (ft1t3-optics.md §4.4)
GHOST_CASES = {
    "uncoated slide, level": B.Config(),
    "uncoated slide, normal tilted 2 deg toward -y (the axis)": B.Config(slide_tilt=math.radians(2)),
    "V-coated slide, level": B.Config(slide_R=V_R),
    "V-coated slide, window wedged 1 deg (thick edge +y)": B.Config(slide_R=V_R, win_wedge=math.radians(1)),
    "V-coated slide, window wedged 2 deg (thick edge +y)": B.Config(slide_R=V_R, win_wedge=math.radians(2)),
    "V-coated slide, window wedged 1 deg (thick edge -y)": B.Config(slide_R=V_R, win_wedge=math.radians(-1)),
    "V-coated slide, window wedged 2 deg (thick edge -y)": B.Config(slide_R=V_R, win_wedge=math.radians(-2)),
}
POOL_CASES = {
    "level": {},
    "window wedged 2 deg (thick edge +y)": dict(win_wedge=math.radians(2)),
    "window wedged 2 deg (thick edge -y)": dict(win_wedge=math.radians(-2)),
    # for comparison, small head tilts (run_design.py has only 3 deg): +ty leans the chief ray further outward
    "head tilted 0.5 deg the right way": dict(head_tilt=(0.0, math.radians(0.5))),
    "head tilted 1 deg the right way": dict(head_tilt=(0.0, math.radians(1.0))),
    "head tilted 3 deg the right way": dict(head_tilt=(0.0, math.radians(3.0))),
    "head tilted 0.5 deg the wrong way": dict(head_tilt=(0.0, -math.radians(0.5))),
    "head tilted 1 deg the wrong way": dict(head_tilt=(0.0, -math.radians(1.0))),
}
DESIGN_CORE_CASES = {
    "level": {},
    "head tilted 0.5 deg the right way": dict(head_tilt=(0.0, math.radians(0.5))),
    "head tilted 1 deg the right way": dict(head_tilt=(0.0, math.radians(1.0))),
    "head tilted 3 deg the right way": dict(head_tilt=(0.0, math.radians(3.0))),
    "head tilted 1 deg the wrong way": dict(head_tilt=(0.0, -math.radians(1.0))),
    "window wedged 2 deg (thick edge +y)": dict(win_wedge=math.radians(2)),
    "window wedged 2 deg (thick edge -y)": dict(win_wedge=math.radians(-2)),     # installed the wrong way round
}
DESIGN_CLAD_CASES = {      # level and 3 deg the right way are in out/cladding.json
    "head tilted 1 deg the right way": dict(head_tilt=(0.0, math.radians(1.0))),
    "head tilted 1 deg the wrong way": dict(head_tilt=(0.0, -math.radians(1.0))),
    "window wedged 2 deg (thick edge +y)": dict(win_wedge=math.radians(2)),
    "window wedged 2 deg (thick edge -y)": dict(win_wedge=math.radians(-2)),
}
INTO_LENS = "into the lens (returns.py)"


def chief_above(cfg, xy):
    """The chief ray just below the lens (image space, in air, going down) for bed points xy, and returns.geometry."""
    geo = RT.geometry(cfg, xy)
    p, d = B.input_ray(cfg)
    n = len(xy)
    p = np.repeat(p, n, 0)
    d = np.repeat(d, n, 0)
    p, d = B.to_lens(cfg, p, d, geo["phi1"], geo["phi2"])
    q, e = B.lens_in(cfg, p, d)
    return q, e, geo


def ghosts_refracted(cfg, xy):
    """Each glass face's ghost of the forward beam, its chief ray traced through the glass (see the docstring)."""
    q, e, geo = chief_above(cfg, xy)
    faces = B.plates(cfg)[::-1]                               # top down: (name, z, center, normal, n_below, n_above, R)
    acc = RT.P_LASER * RT.T_LENS
    F = np.c_[xy, np.zeros(len(xy))]
    p, d = q.copy(), e.copy()
    above = []                                                # faces crossed so far: (z, center, normal, n_below, n_above)
    rows = []
    for nm, z, c, nrm, nb, na, R in faces:
        nrm = np.asarray(nrm, float)
        t = B.hit_plane(p, d, np.array([c[0], c[1], z]), nrm)
        pf = p + t[:, None] * d
        P = acc * R
        dg = B.reflect(d, nrm)
        pg = pf.copy()
        for zz, cc, nn, nbb, naa in reversed(above):         # back up through the faces above, refracting
            tt = B.hit_plane(pg, dg, np.array([cc[0], cc[1], zz]), nn)
            pg = pg + tt[:, None] * dg
            dg, _ = B.refract(dg, np.broadcast_to(nn, dg.shape), nbb, naa)
        s = np.linalg.norm(F - pf, axis=1)                    # the face to the bed's focus
        Fg = pg + (s - np.linalg.norm(pg - pf, axis=1))[:, None] * dg
        k, qh = ST.first_hit(pg + 1e-3 * dg, dg)
        L = np.linalg.norm(Fg - qh, axis=1)
        w = B.W0 * np.sqrt(1 + (L / B.ZR) ** 2)
        Ipk = 2 * P / (math.pi * (w / 10) ** 2)
        al = (dg + e)[:, :2]                                  # the ghost's angle from the way back to the fiber
        eta = 1 / (1 + (z / B.ZR) ** 2) * np.exp(-np.sum(al ** 2, 1) / B.TH0 ** 2)
        parts = [ST.PARTS[i] for i in k]
        out_lens = np.array([x != INTO_LENS for x in parts])
        Iw = np.where(out_lens, Ipk, 0.0)
        i = int(np.argmax(Iw))
        rows.append(dict(face=nm, P_W=float(P), worst_Wcm2=float(Iw[i]), worst_at=xy[i].tolist(),
                         worst_on=parts[i], worst_L_mm=float(L[i]),
                         into_lens_share=float(1 - out_lens.mean()),
                         parts={x: int(sum(1 for y in parts if y == x)) for x in sorted(set(parts))},
                         core_W_max=float((P * RT.T_LENS * eta).max())))
        # the forward beam goes on through this face
        d, _ = B.refract(d, np.broadcast_to(nrm, d.shape), na, nb)
        p = pf
        acc *= 1 - R
        above.append((z, c, nrm, nb, na))
    return rows, geo


def ghosts():
    _, _, xy = RT.plate_grid(4.0)
    xy = xy[RT.in_blanks(xy)]
    out = {}
    u0 = None
    for label, cfg in GHOST_CASES.items():
        rows, geo = ghosts_refracted(cfg, xy)
        u = geo["u"]
        if u0 is None:
            u0 = u
        du = (u - u0) * 1e3                                   # mrad, the chief ray's extra lean on the bed
        out[label] = dict(faces=rows, lean_change_mrad_mean=du.mean(0).tolist(),
                          lean_change_mrad_range_y=[float(du[:, 1].min()), float(du[:, 1].max())])
        for r in rows:
            print(f"{label}: {r['face']}: {r['P_W']:.2f} W, worst {r['worst_Wcm2'] / 1e3:.1f} kW/cm2 on "
                  f"{r['worst_on'].split(' (')[0]} at {r['worst_at']} (L {r['worst_L_mm']:.1f} mm), into the lens "
                  f"{r['into_lens_share']:.2f}, core {r['core_W_max']:.2e} W", flush=True)
        print(f"  lean change on the bed: mean {du.mean(0).round(2).tolist()} mrad, y {du[:, 1].min():.2f} to "
              f"{du[:, 1].max():.2f} mrad", flush=True)
    return dict(n_points=int(len(xy)), cases=out)


def core_design_basis():
    """run_design.pool_under_tilt() with DESIGN_CORE_CASES: worst core W from a smooth pool over the T3 blanks on a
    1 mm grid, 40 shapes, 8 scan directions, k 0.58 and 0.86, with and without the hatch rule."""
    g = S.Grid(1024, 0.5)
    _, _, xy = RT.plate_grid(1.0)
    xy = xy[RT.in_blanks(xy)]
    Ts = RT.stack_T(B.Config())
    scale = RT.P_LASER * RT.T_LENS * Ts * RP.R_LIQ * Ts * RT.T_LENS
    geos = {(c, k): RT.geometry(B.Config(k2=k, **kw), xy)["alpha"] for c, kw in DESIGN_CORE_CASES.items()
            for k in (0.58, 0.86)}
    rel = xy - np.array(B.Config().axis)
    out_dir = np.degrees(np.arctan2(rel[:, 1], rel[:, 0]))
    worst = {c: 0.0 for c in DESIGN_CORE_CASES}
    worst_rule = {c: 0.0 for c in DESIGN_CORE_CASES}
    where = {}
    shapes = [(d, w, L) for d in (1.0, 2.0, 5.0, 10.0, 20.0) for w in (40.0, 60.0) for L in (0.0, 10.0, 20.0, 40.0)]
    for d, w, L in shapes:
        for sd in range(0, 360, 45):
            a, eta = S.core_map(g, S.pool_surface(g, d, w, L, sd))
            inward = np.abs((sd - out_dir + 180) % 360 - 180) >= 90.0
            for (c, k), al in geos.items():
                W = scale * S.eta_at(a, eta, al[:, 0], al[:, 1])
                if inward.any() and W[inward].max() > worst_rule[c]:
                    i = int(np.argmax(np.where(inward, W, 0.0)))
                    worst_rule[c] = float(W[i])
                    where[c] = dict(at=xy[i].tolist(), k=k, depth_um=d, width_um=w, lag_um=L, scan_deg=sd)
                worst[c] = max(worst[c], float(W.max()))
    print("core, design basis: " + "; ".join(f"{c} {worst_rule[c]:.2f} W ({worst[c]:.1f} any direction)"
                                             for c in DESIGN_CORE_CASES), flush=True)
    return {c: dict(worst_W=worst[c], worst_with_direction_rule_W=worst_rule[c], worst_with_rule_at=where.get(c))
            for c in DESIGN_CORE_CASES}


def _task(t):
    kind, arg = t
    if kind == "ripple grid":
        RPR.CONFIGS = {k: POOL_CASES[k] for k in arg}
        RPR._SETUP.clear()
        _, row = RPR.run_row((0, 0.0, 15.0, False))
        return kind, row
    if kind == "core, design basis":
        return kind, core_design_basis()
    res = RC.pool(RC.points(), 600, **DESIGN_CLAD_CASES[arg])
    print(f"front, design basis, {arg}: " + ", ".join(f"{m} {res['direction rule'][m]['max_W']:.1f}"
                                                     for m in ("core", "cladding", "coll_housing", "head")) +
          " W with the rule", flush=True)
    return arg, res


def pool(jobs):
    """Parts 2 and 3 as tasks over `jobs` processes."""
    keys = list(POOL_CASES)
    tasks = [("core, design basis", None)] + [("front", c) for c in DESIGN_CLAD_CASES] + \
        [("ripple grid", keys[i::2]) for i in range(2)]
    if jobs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pl:
            done = pl.map(_task, tasks, chunksize=1)
    else:
        done = [_task(t) for t in tasks]
    ripple, front, core = {}, {}, None
    for kind, r in done:
        if kind == "ripple grid":
            ripple.update(r)
        elif kind == "core, design basis":
            core = r
        else:
            front[kind] = r
    return ripple, dict(core=core, front=front)


def wedge_field():
    """Part 4: the lean, thickness and focus change over the blanks, by wedge and k (see the docstring)."""
    _, _, xy = RT.plate_grid(2.0)
    xy = xy[RT.in_blanks(xy)]
    out = dict(n_points=int(len(xy)), cases={})
    for wdeg in (1.0, 2.0, -1.0, -2.0):
        label = f"window wedged {abs(wdeg):g} deg (thick edge {'+y' if wdeg > 0 else '-y'})"
        rows = {}
        for k in (0.58, 0.72, 0.86):
            u0 = RT.geometry(B.Config(k2=k), xy)["u"]
            cfg = B.Config(k2=k, win_wedge=math.radians(wdeg))
            q, e, geo = chief_above(cfg, xy)
            du = (geo["u"][:, 1] - u0[:, 1]) * 1e3
            dts = []
            p, d = q.copy(), e.copy()
            for nm, z, c, nrm, nb, na, R in B.plates(cfg)[::-1]:
                if not nm.startswith("window"):
                    continue
                nrm = np.asarray(nrm, float)
                t = B.hit_plane(p, d, np.array([c[0], c[1], z]), nrm)
                p = p + t[:, None] * d
                y = p[:, 1] - c[1]
                dts.append(math.tan(cfg.win_wedge) * y)        # upper face z = z1 + tan(w) (y - yc); lower face flat
                d, _ = B.refract(d, np.broadcast_to(nrm, d.shape), na, nb)
            dt = np.stack(dts)
            rows[f"k {k:.2f}"] = dict(
                lean_change_mrad_y=[float(du.min()), float(du.mean()), float(du.max())],
                thickness_change_mm=[float(dt.min()), float(dt.max())],
                thickness_change_mm_by_face=dict(upper=[float(dt[0].min()), float(dt[0].max())],
                                                 lower=[float(dt[1].min()), float(dt[1].max())]),
                focus_shift_mm=[float(dt.min() * (1 - 1 / B.N_FS)), float(dt.max() * (1 - 1 / B.N_FS))])
            print(f"{label}, k {k:.2f}: lean {du.min():.2f}/{du.mean():.2f}/{du.max():.2f} mrad, thickness "
                  f"{dt.min():+.2f} to {dt.max():+.2f} mm", flush=True)
        out["cases"][label] = rows
    out["note"] = ("T3 blanks, 2 mm grid; lean change: min/mean/max of the chief ray's extra lean on the bed in y "
                   "(+y away from the lens axis) against the level window at the same k, mrad; thickness change: "
                   "the window's thickness at the chief ray's crossings of its upper and lower faces against its "
                   "5 mm at the center (0, -6.5); focus shift: (1 - 1/n) x that, an estimate")
    return out


def main():
    t0 = time.time()
    path = HERE.parent / "out" / "wedge.json"
    if "--design-only" in sys.argv:     # part 3 alone, merged into an existing out/wedge.json (checks the old rows)
        res = json.loads(path.read_text())
        db = res["design_basis"]
        new = [c for c in DESIGN_CLAD_CASES if c not in db["front"]]
        tasks = [("core, design basis", None)] + [("front", c) for c in new]
        jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
        if jobs > 1:
            import multiprocessing as mp
            with mp.get_context("fork").Pool(jobs) as pl:
                done = pl.map(_task, tasks, chunksize=1)
        else:
            done = [_task(t) for t in tasks]
        for kind, r in done:
            if kind == "core, design basis":
                for c, row in db["core"].items():
                    for key in ("worst_W", "worst_with_direction_rule_W"):
                        assert abs(r[c][key] - row[key]) <= 1e-9 * max(1.0, abs(row[key])), (c, key)
                db["core"] = r
            else:
                db["front"][kind] = r
        path.write_text(json.dumps(res, indent=1) + "\n")
        print(f"design basis updated: {new} [{time.time() - t0:.0f} s]")
        return
    if "--field-only" in sys.argv:
        res = json.loads(path.read_text())
        res["field"] = wedge_field()
        path.write_text(json.dumps(res, indent=1) + "\n")
        print(f"field added to {path.name} [{time.time() - t0:.0f} s]")
        return
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
    res = dict(note="400 W, k 0.72 for the ghosts (as run_stray.py); the pool rows are uncoated-slide watts like "
                    "out/pool_ripple.json (a V-coated slide adds 13.5 %), smooth pool, worst over the T3 blanks with "
                    "and without ftctl's hatch rule; lean_change: the chief ray's extra lean on the bed against the "
                    "first case, mrad (+y: away from the lens axis over the blanks)",
               ghosts=ghosts())
    print(f"ghosts done [{time.time() - t0:.0f} s]", flush=True)
    if "--ghosts-only" not in sys.argv:
        res["pool"], res["design_basis"] = pool(jobs)
        res["design_basis"]["note"] = ("core: run_design.py's basis (1 mm grid over the blanks, 40 shapes, 8 "
                                       "directions, k 0.58/0.86); front: run_cladding.py's (its points, 600 rays, "
                                       "k 0.58/0.86), as its pool(); uncoated slide")
    res["field"] = wedge_field()
    path.write_text(json.dumps(res, indent=1) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
