#!/usr/bin/env python3
"""The melt pool's and the keyhole's return into the fiber (issue 451, second pass).

Whatever the plate's finish, the melt pool is liquid metal: a smooth, curved mirror under the beam. This asks whether
its shape can send light back along the beam at field points where a level plate can't.

1. Conduction mode (Kirchhoff, surfaces.core_map): the pool's surface under the beam is a Gaussian dimple (depth
   0.5-10 um, 1/e half-width 40 or 60 um), its center `lag` behind the beam along the scan direction, so the beam
   rides the front wall. Depth: recoil pressure depresses the surface by a few um in conduction mode and 10-30 um near
   the keyhole threshold (estimate from the X-ray studies in edison/sim-brdf/answer.md §3: Cunningham 2019 (doi:
   10.1126/science.aav4687), Simonds 2024, Martin 2019 (doi:10.1038/s41467-019-10009-2)). Width: the pool's half-width
   at 100-400 W is 40-80 um (estimate). Scan directions every 45 deg. Liquid Al's reflectance 0.88 (Drude estimate
   from its resistivity; the first study), up to 0.96 (estimate). Core watts over the T3 plate for k 0.58-0.86.
2. Keyhole (geometric Monte Carlo, surfaces.keyhole_rays): a paraboloid vapor cavity (rim radius 35 um, depth 35-280
   um, its axis leaning back 0-30 deg against the scan as the front wall tilts: tan(lean) ~ v_scan / v_drill,
   Cunningham 2019), walls of liquid Al with Fresnel reflectance at each hit, the pool's top around the rim flat.
   The cavity's own return is symmetric about the beam, so it stays retro wherever the beam lands on the plate (the
   "cat's eye" of edison/sim-brdf); the flat top's return moves off by 2u like a level plate. The Wigner estimate
   gives the share into the fiber's mode for each part. Geometric optics: the hole is 65 wavelengths wide and 30-260
   deep, so rays are a fair model (diffraction at the rim is left out).
-> out/pool.json; with --direction, the hatch-direction table out/pool_direction.json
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
import surfaces as S  # noqa: E402

R_LIQ = 0.88          # liquid Al at 1.07 um (Drude estimate, first study); 0.96 upper (estimate)
R_LIQ_HI = 0.96
KS = (0.58, 0.72, 0.86)


def conduction(quick=False):
    g = S.Grid(1024, 0.5)
    xs, ys, xy = RT.plate_grid(2.0)
    blank = RT.in_blanks(xy)
    axis = np.array(B.Config().axis)
    r = np.hypot(*(xy - axis).T)
    geos = {k: RT.geometry(B.Config(k2=k), xy) for k in KS}
    Ts = RT.stack_T(B.Config())
    scale = RT.P_LASER * RT.T_LENS * Ts * R_LIQ * Ts * RT.T_LENS
    depths = (0.5, 1.0, 2.0, 5.0, 10.0, 20.0) if not quick else (2.0, 10.0)
    widths = (40.0, 60.0) if not quick else (40.0,)
    lags = (0.0, 10.0, 20.0, 40.0) if not quick else (0.0, 20.0)
    dirs = tuple(range(0, 360, 45))
    rows = []
    worst_map = {k: np.zeros(len(xy)) for k in KS}        # worst over every pool shape and direction, per point
    best_dir_map = {k: np.full(len(xy), np.inf) for k in KS}  # the same with the best scan direction at each point
    axis_W = 0.0
    for d in depths:
        for w in widths:
            for L in lags:
                per_dir = {k: [] for k in KS}
                for sd in dirs:
                    h = S.pool_surface(g, d, w, L, sd)
                    a, eta = S.core_map(g, h)
                    for k in KS:
                        al = geos[k]["alpha"]
                        W = scale * S.eta_at(a, eta, al[:, 0], al[:, 1])
                        per_dir[k].append(W)
                    axis_W = max(axis_W, float(scale * S.eta_at(a, eta, np.array([0.0]), np.array([0.0]))[0]))
                for k in KS:
                    Wd = np.array(per_dir[k])                   # (dirs, points)
                    worst = Wd.max(0)
                    best = Wd.min(0)
                    worst_map[k] = np.maximum(worst_map[k], worst)
                    # the best direction, but the pool shape is not ours to choose: worst over shapes of the best direction
                    best_dir_map[k] = np.where(np.isinf(best_dir_map[k]), best, np.maximum(best_dir_map[k], best))
                    wb = np.where(blank, worst, 0)
                    i = int(np.argmax(wb))
                    dir_at = int(dirs[int(np.argmax(Wd[:, i]))])
                    # the scan direction relative to the axis at the worst point: outward = away from the lens axis
                    out = math.degrees(math.atan2(*(xy[i] - axis)[::-1]))
                    rows.append(dict(depth_um=d, width_um=w, lag_um=L, k=k, worst_blanks_W=float(wb.max()),
                                     at=xy[i].tolist(), r_mm=float(r[i]), scan_deg_there=dir_at,
                                     outward_deg_there=round(out, 1),
                                     mean_blanks_W=float(worst[blank].mean()),
                                     best_direction_worst_blanks_W=float(np.where(blank, best, 0).max())))
                print(f"pool d {d} w {w} lag {L}: worst {max(r_['worst_blanks_W'] for r_ in rows[-3:]):.3g} W", flush=True)
    maps = {f"k {k}": dict(worst=worst_map[k].tolist(), best_direction=best_dir_map[k].tolist()) for k in KS}
    by_r = []
    for k in KS:
        for r0, r1 in ((0, 5), (5, 10), (10, 16), (16, 20), (20, 25), (25, 30), (30, 40), (40, 50), (50, 70)):
            m = (r >= r0) & (r < r1)
            if m.any():
                by_r.append(dict(k=k, r_mm=[r0, r1], worst_W=float(worst_map[k][m].max()),
                                 best_direction_W=float(best_dir_map[k][m].max())))
    return dict(rows=rows, axis_worst_W=axis_W, by_radius=by_r, maps=maps, xs=xs.tolist(), ys=ys.tolist(),
                R_liquid=R_LIQ, note="watts into the core at 400 W, T stack uncoated slide; x R_LIQ_HI/R_LIQ for the "
                                     "upper reflectance")


def keyhole(quick=False):
    n = 8000 if quick else 300000
    chunk = 4000
    w0, th0 = S.W0_UM, B.TH0
    rows = []
    cases = [(d, l, 0.0) for d in (35.0, 70.0, 140.0, 280.0) for l in (0.0, 5.0, 10.0, 20.0, 30.0)]
    cases += [(d, 0.0, sr) for d in (35.0, 140.0) for sr in (0.03, 0.1)]
    for depth, lean, srms in cases:
        if True:
            tot = dict(R=0.0, core_cavity=0.0, core_flat=0.0, R_flat=0.0, s2=0.0, cone50=0.0, cone100=0.0,
                       absorbed=0.0, bounces=0.0)
            hist = np.zeros(18)
            rng = np.random.default_rng(int(depth) * 7 + int(lean) + int(srms * 1000))
            for c0 in range(0, n, chunk):
                m = min(chunk, n - c0)
                res = S.keyhole_rays(m, rng, depth, 35.0, lean, wall_slope_rms=srms)
                e = res["escaped"]
                P, D, Wt, F = res["p"][e], res["d"][e], res["w"][e], res["flat"][e]
                s = 4 * np.exp(-2 * np.sum(P[:, :2] ** 2, 1) / w0 ** 2
                               - 2 * np.sum((D[:, :2] / D[:, 2:3]) ** 2, 1) / th0 ** 2)
                ang = np.arccos(np.clip(D[:, 2], -1, 1))
                tot["R"] += Wt.sum()
                tot["R_flat"] += Wt[F].sum()
                tot["core_cavity"] += np.sum((Wt * s)[~F])
                tot["core_flat"] += np.sum((Wt * s)[F])
                tot["s2"] += np.sum(((Wt * s)[~F]) ** 2)
                tot["cone50"] += Wt[(ang < 0.05) & ~F].sum()
                tot["cone100"] += Wt[(ang < 0.10) & ~F].sum()
                tot["absorbed"] += res["absorbed"].sum()
                tot["bounces"] += res["bounces"].sum()
                hist += np.histogram(np.degrees(ang[~F]), bins=18, range=(0, 90), weights=Wt[~F])[0]
            out = {k_: v / n for k_, v in tot.items()}
            out["core_cavity_n_eff"] = float(tot["core_cavity"] ** 2 / tot["s2"]) if tot["s2"] > 0 else 0.0
            R_cav = out["R"] - out["R_flat"]
            # a Lambertian emitter of the cavity's escaping power, for scale (first study's formula R th0^2)
            out["lambertian_core_share"] = R_cav * th0 ** 2
            out["cavity_enhancement"] = out["core_cavity"] / out["lambertian_core_share"] if R_cav > 0 else None
            out["hist_polar_deg_cavity"] = (hist / n).tolist()
            Ts = RT.stack_T(B.Config())
            out["core_cavity_W"] = RT.P_LASER * RT.T_LENS * Ts * out["core_cavity"] * Ts * RT.T_LENS
            rows.append(dict(depth_um=depth, radius_um=35.0, lean_deg=lean, wall_slope_rms=srms, **out))
            print(f"keyhole depth {depth} lean {lean} ripple {srms}: A {out['absorbed']:.2f}, R {out['R']:.2f} (flat {out['R_flat']:.2f}), "
                  f"core from the cavity {out['core_cavity']:.2e} = {out['core_cavity_W']:.2f} W (n_eff "
                  f"{out['core_cavity_n_eff']:.0f}, x{out['cavity_enhancement']:.1f} Lambertian), "
                  f"flat top {out['core_flat']:.2e}", flush=True)
    return dict(rows=rows, n_rays=n, note="cavity part retro at any field point; flat-top part only on the axis")


def direction_rule():
    """Worst core watts over every pool shape, by the angle between the scan direction and the outward radial
    direction at the bed point (0 = scanning straight away from the lens axis, 180 = straight toward it), in bands of
    distance from the axis: over the T3 blanks (2 mm grid) and near the axis (1 mm grid, r <= 22 mm, for the Ø40 and
    Ø25 beds and the keep-out). Scan directions every 15 deg. -> out/pool_direction.json"""
    g = S.Grid(1024, 0.5)
    axis = np.array(B.Config().axis)
    Ts = RT.stack_T(B.Config())
    scale = RT.P_LASER * RT.T_LENS * Ts * R_LIQ * Ts * RT.T_LENS
    _, _, xy_t3 = RT.plate_grid(2.0, rect=(-52.0, 52.0, -14.0, 31.0))   # from the blanks' front edge, r 16 mm
    xy_t3 = xy_t3[RT.in_blanks(xy_t3)]
    _, _, xy_ax = RT.plate_grid(1.0, rect=(axis[0] - 22.0, axis[0] + 22.0, axis[1] - 22.0, axis[1] + 22.0))
    xy_ax = xy_ax[np.hypot(*(xy_ax - axis).T) <= 22.0]
    regions = {"t3": (xy_t3, ((16, 20), (20, 25), (25, 30), (30, 40), (40, 50), (50, 81))),
               "near_axis": (xy_ax, ((0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 12), (12, 14), (14, 16), (16, 18),
                                     (18, 22)))}
    angs = np.arange(0, 181, 15)
    pre = {}
    for name, (xy, bands) in regions.items():
        rel = xy - axis
        pre[name] = dict(r=np.hypot(*rel.T), out_dir=np.degrees(np.arctan2(rel[:, 1], rel[:, 0])),
                         geos={k: RT.geometry(B.Config(k2=k), xy)["alpha"] for k in KS},
                         worst=np.zeros((len(bands), len(angs))), bands=bands)
    for d in (1.0, 2.0, 5.0, 10.0, 20.0):
        for w in (40.0, 60.0):
            for L in (0.0, 10.0, 20.0, 40.0):
                for sd in range(0, 360, 15):
                    a, eta = S.core_map(g, S.pool_surface(g, d, w, L, sd))
                    for e in pre.values():
                        rel_ang = np.abs((sd - e["out_dir"] + 180) % 360 - 180)        # 0..180
                        ia = np.clip(np.round(rel_ang / 15).astype(int), 0, len(angs) - 1)
                        for k in KS:
                            W = scale * S.eta_at(a, eta, e["geos"][k][:, 0], e["geos"][k][:, 1])
                            for ib, (r0, r1) in enumerate(e["bands"]):
                                m = (e["r"] >= r0) & (e["r"] < r1)
                                if m.any():
                                    np.maximum.at(e["worst"][ib], ia[m], W[m])
    note = "worst over depth 1-20 um, width 40-60 um, lag 0-40 um, k 0.58-0.86; R liquid 0.88"
    t3, na = pre["t3"], pre["near_axis"]
    res = dict(bands_mm=t3["bands"], angle_from_outward_deg=angs.tolist(), worst_W=t3["worst"].tolist(), note=note,
               near_axis=dict(bands_mm=na["bands"], angle_from_outward_deg=angs.tolist(), worst_W=na["worst"].tolist(),
                              note="near the axis (1 mm grid, r <= 22 mm): " + note))
    (HERE.parent / "out" / "pool_direction.json").write_text(json.dumps(res, indent=1) + "\n")
    for e in (t3, na):
        for ib, b in enumerate(e["bands"]):
            print(b, " ".join(f"{v:7.3f}" for v in e["worst"][ib]))


def main():
    t0 = time.time()
    quick = "--quick" in sys.argv
    if "--direction" in sys.argv:
        direction_rule()
        print(f"direction rule done in {time.time() - t0:.0f} s")
        return
    res = dict(conduction=conduction(quick))
    print(f"conduction done {time.time() - t0:.0f} s", flush=True)
    res["keyhole"] = keyhole(quick)
    print(f"keyhole done {time.time() - t0:.0f} s", flush=True)
    if not quick:
        (HERE.parent / "out" / "pool.json").write_text(json.dumps(res) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
