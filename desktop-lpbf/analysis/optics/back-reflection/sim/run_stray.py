#!/usr/bin/env python3
"""Where the light that doesn't go back into the fiber lands in the T3 box, and the ghosts of the window stack
(issue 451, second pass).

1. Scatter from the plate. Rays leave the beam's spot with the surface's far field about the specular direction
   (returns.Surface: Kirchhoff far field; powder Lambertian) and fly straight until they hit something: the slot
   nozzle, the collector or the parked hopper on the bed; the cover-slide holder (its underside, its outer wall, its
   bore); the window's clamp ring and seat; the flange and the beam tube; the lens collar; the lens's nose; the lid
   (the box door's underside) with the camera window; the box's walls; or the lens's clear aperture (what happens to
   that light is returns.py's job). The glass is treated as thin and clear here (its faces' ghosts are part 2).
   Geometry (machine frame, z up from the plate's top): cad/ft_model.py and fast-track/fab: holder MK-02d/e (6061,
   Ø92 bore about (0, -3), Ø120 outside, z 125.5-148.1), window ring and seat about (0, -6.5) (bores Ø90-Ø94),
   flange MK-02b and tube MK-10a (6061, Ø88 about (0, -10)), collar MK-10c (Ø80), lens exit Ø70 at z 298.06 about the
   axis (0, -30); nozzle MK-27 |x| <= 67.5, y -52..-24, 14 tall; collector |x| <= 67.5, y 41..60 (depth an
   estimate), 15 tall; hopper MK-28 parked at (-64, 76.5), 30 x 57 x 95; door underside z 148.12 with the camera port
   MK-19 (Ø23 bore at (-95, -50)); box interior x ±201.3, y ±150.5.
   Watts on each part at the worst bed point and averaged over the three blanks (a layer that covers them evenly),
   W/cm2 peak and averaged on the door, the holder and the tube, and the specular beam's peak W/cm2 where it lands.
2. Ghosts of the forward beam: the 4 glass faces (slide 130-131, window 152.0-157.0) reflect R of the converging beam
   back up; each ghost focuses at the mirror image of the plate's focus in its face. Where each ghost's chief ray
   lands, its radius there and its W/cm2, for the slide uncoated / V-coated and the window's NIR II coating, level or
   tilted (slide_tilt, win_tilt in beamline.Config).
-> out/stray.json, out/stray_map_{polished,blasted}.npz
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

Z_LID = 148.12
BOX = (-201.3, 201.3, -150.5, 150.5)
BOXES = {                     # (x0, x1, y0, y1, z0, z1)
    "slot nozzle (6061 on PEEK)": (-67.5, 67.5, -52.0, -24.0, 0.0, 14.0),
    "exhaust collector (6061 on PEEK)": (-67.5, 67.5, 41.0, 60.0, 0.0, 15.0),
    "hopper, parked (304)": (-79.0, -49.0, 48.0, 105.0, 0.0, 95.0),
}
HOLDER_C, HOLDER_R, HOLDER_OR, HOLDER_Z = np.array(B.SLIDE_C), 46.0, 60.0, (125.5, Z_LID)
CAM_C, CAM_R = np.array((-95.0, -50.0)), 11.5
# the column above the holder's bore: (z0, z1, center, radius, part)
COLUMN = [(125.5, 142.12, B.SLIDE_C, 46.0, "slide holder bore (6061)"),
          (142.12, 148.12, B.WIN_C, 45.0, "window clamp ring and seat (6061, FKM O-rings)"),
          (148.12, 150.025, B.WIN_C, 47.0, "window clamp ring and seat (6061, FKM O-rings)"),
          (150.025, 157.025, B.WIN_C, 45.0, "window clamp ring and seat (6061, FKM O-rings)"),
          (157.525, B.LENS_BOT - 13.0, B.TUBE_C, 44.0, "flange and beam tube (6061)"),
          (B.LENS_BOT - 13.0, B.LENS_BOT - 4.0, B.TUBE_C, 40.0, "lens collar (6061)")]
PARTS = (list(BOXES) + ["slide holder underside (6061)", "slide holder outer wall (6061)", "slide holder bore (6061)",
                        "window clamp ring and seat (6061, FKM O-rings)", "flange and beam tube (6061)",
                        "lens collar (6061)", "lens nose (outside the Ø70 exit)", "into the lens (returns.py)",
                        "door underside (steel)", "camera window (MK-19, FESH1000 behind it)", "box walls"])


def _cyl_exit(p, d, c, r):
    """t where a ray (inside the vertical cylinder of radius r about c) crosses its wall; inf if it never does."""
    ox, oy = p[:, 0] - c[0], p[:, 1] - c[1]
    a = d[:, 0] ** 2 + d[:, 1] ** 2
    b = 2 * (ox * d[:, 0] + oy * d[:, 1])
    cc = ox ** 2 + oy ** 2 - r ** 2
    disc = b * b - 4 * a * cc
    with np.errstate(invalid="ignore", divide="ignore"):
        t = (-b + np.sqrt(np.maximum(disc, 0))) / (2 * a)
    return np.where((a > 1e-12) & (disc >= 0), t, np.inf)


def _cyl_entry(p, d, c, r):
    """t where a ray outside the cylinder first meets it; inf if it misses."""
    ox, oy = p[:, 0] - c[0], p[:, 1] - c[1]
    a = d[:, 0] ** 2 + d[:, 1] ** 2
    b = 2 * (ox * d[:, 0] + oy * d[:, 1])
    cc = ox ** 2 + oy ** 2 - r ** 2
    disc = b * b - 4 * a * cc
    with np.errstate(invalid="ignore", divide="ignore"):
        t = (-b - np.sqrt(np.maximum(disc, 0))) / (2 * a)
    return np.where((a > 1e-12) & (disc >= 0) & (t > 0), t, np.inf)


def first_hit(p, d):
    """Part index (into PARTS) and hit point of rays leaving the plate (p at z ~ 0, d going up)."""
    n = len(p)
    best_t = np.full(n, np.inf)
    part = np.full(n, -1)
    # boxes on the bed (slab method)
    for i, (x0, x1, y0, y1, z0, z1) in enumerate(BOXES.values()):
        lo = np.array([x0, y0, z0])
        hi = np.array([x1, y1, z1])
        with np.errstate(divide="ignore", invalid="ignore"):
            t1 = (lo - p) / d
            t2 = (hi - p) / d
        tmin = np.nanmax(np.minimum(t1, t2), axis=1)
        tmax = np.nanmin(np.maximum(t1, t2), axis=1)
        hit = (tmax >= np.maximum(tmin, 1e-6)) & (tmin < best_t)
        best_t = np.where(hit, np.maximum(tmin, 0), best_t)
        part = np.where(hit, i, part)
    nb = len(BOXES)
    # the walls (before the lid)
    with np.errstate(divide="ignore"):
        tw = np.minimum.reduce([np.where(d[:, 0] > 0, (BOX[1] - p[:, 0]) / d[:, 0], np.inf),
                                np.where(d[:, 0] < 0, (BOX[0] - p[:, 0]) / d[:, 0], np.inf),
                                np.where(d[:, 1] > 0, (BOX[3] - p[:, 1]) / d[:, 1], np.inf),
                                np.where(d[:, 1] < 0, (BOX[2] - p[:, 1]) / d[:, 1], np.inf)])
    t_h = (HOLDER_Z[0] - p[:, 2]) / d[:, 2]
    t_lid = (Z_LID - p[:, 2]) / d[:, 2]
    q_h = p + t_h[:, None] * d
    r_h = np.hypot(q_h[:, 0] - HOLDER_C[0], q_h[:, 1] - HOLDER_C[1])
    # holder's outer wall from outside (rays heading in toward it, between its underside and the lid)
    t_ow = _cyl_entry(p, d, HOLDER_C, HOLDER_OR)
    z_ow = p[:, 2] + t_ow * d[:, 2]
    ow = np.isfinite(t_ow) & (z_ow > HOLDER_Z[0]) & (z_ow < HOLDER_Z[1]) & (r_h > HOLDER_OR)
    # candidates in order of height
    k_under = nb + 0
    k_ow = nb + 1
    k_col0 = nb + 2
    cand_t = np.full(n, np.inf)
    cand_k = np.full(n, -1)
    under = (r_h >= HOLDER_R) & (r_h <= HOLDER_OR)
    cand_t = np.where(under, t_h, cand_t)
    cand_k = np.where(under, k_under, cand_k)
    cand_t = np.where(ow, t_ow, cand_t)
    cand_k = np.where(ow, k_ow, cand_k)
    outside = (r_h > HOLDER_OR) & ~ow
    q_l = p + t_lid[:, None] * d
    cam = outside & (np.hypot(q_l[:, 0] - CAM_C[0], q_l[:, 1] - CAM_C[1]) < CAM_R)
    k_lid = len(PARTS) - 3
    cand_t = np.where(outside, t_lid, cand_t)
    cand_k = np.where(outside & ~cam, k_lid, cand_k)
    cand_k = np.where(cam, k_lid + 1, cand_k)
    # inside the bore: the column, segment by segment
    inside = r_h < HOLDER_R
    alive = inside.copy()
    for z0, z1, c, r, name in COLUMN:
        k = PARTS.index(name)
        te = _cyl_exit(p, d, np.array(c), r)
        ze = p[:, 2] + te * d[:, 2]
        # entering this segment outside its radius (a step in): hits the step's underside at z0
        t0 = (z0 - p[:, 2]) / d[:, 2]
        q0 = p + t0[:, None] * d
        step = alive & (np.hypot(q0[:, 0] - c[0], q0[:, 1] - c[1]) > r)
        cand_t = np.where(step, t0, cand_t)
        cand_k = np.where(step, k, cand_k)
        alive &= ~step
        wall = alive & (ze > z0) & (ze < z1)
        cand_t = np.where(wall, te, cand_t)
        cand_k = np.where(wall, k, cand_k)
        alive &= ~wall
    t_lb = (B.LENS_BOT - p[:, 2]) / d[:, 2]
    q_lb = p + t_lb[:, None] * d
    nose = alive & (np.hypot(q_lb[:, 0] - B.AXIS[0], q_lb[:, 1] - B.AXIS[1]) > 35.0)
    cand_t = np.where(alive, t_lb, cand_t)
    cand_k = np.where(nose, PARTS.index("lens nose (outside the Ø70 exit)"), cand_k)
    cand_k = np.where(alive & ~nose, PARTS.index("into the lens (returns.py)"), cand_k)
    # the walls come first if they're nearer
    wall_first = tw < cand_t
    cand_t = np.where(wall_first, tw, cand_t)
    cand_k = np.where(wall_first, len(PARTS) - 1, cand_k)
    # the bed's boxes come first if nearer
    box_first = (part >= 0) & (best_t < cand_t)
    cand_t = np.where(box_first, best_t, cand_t)
    cand_k = np.where(box_first, part, cand_k)
    return cand_k, p + cand_t[:, None] * d


def scatter(cfg, surf, xy, n_rays, rng, chunk=40):
    """Watts on each part for each bed point, plus hit points and weights (for the maps)."""
    geo = RT.geometry(cfg, xy)
    T = RT.stack_T(cfg)
    P_refl = RT.P_LASER * RT.T_LENS * T * surf.R
    W = np.zeros((len(xy), len(PARTS)))
    hits = []
    for i0 in range(0, len(xy), chunk):
        sl = slice(i0, min(i0 + chunk, len(xy)))
        m = sl.stop - sl.start
        if surf.diffuse:
            d = S.powder_dirs(m * n_rays, rng)
        else:
            off = surf.sample(m * n_rays, rng)
            base = np.repeat(geo["dr_h"][sl], n_rays, 0)
            bx, by = base[:, 0] + off[:, 0], base[:, 1] + off[:, 1]
            ok = bx ** 2 + by ** 2 < 1
            d = np.c_[bx, by, np.sqrt(np.clip(1 - bx ** 2 - by ** 2, 1e-9, 1))]
            d[~ok] = np.array([0.0, 0.0, 1.0])            # placeholder: these rays carry no weight (below)
        p = np.repeat(np.c_[xy[sl], np.full(m, 1e-3)], n_rays, 0)
        k, q = first_hit(p, B.unit(d))
        idx = np.repeat(np.arange(m), n_rays)
        if surf.diffuse:
            w = np.full(len(k), P_refl / n_rays)
        else:
            # Kirchhoff puts some of a steep surface's light beyond grazing (|beta| >= 1: a fifth of the blasted
            # plate's, none of the others'). Shadowing and multiple scattering send it back into real directions, so
            # it is dropped and the rest renormalized to the surface's total reflectance R (until 2026-12-15 these
            # rays went straight up, a false hot spot above each bed point).
            n_ok = np.bincount(idx, ok.astype(float), minlength=m)
            w = np.where(ok, P_refl / np.maximum(n_ok[idx], 1.0), 0.0)
        np.add.at(W, (idx + i0, k), w)
        hits.append((k, q, w, idx + i0))
    return W, hits, P_refl


def maps(hits, npts, kinds=("door underside (steel)", "slide holder underside (6061)"), bin_mm=4.0):
    """Average W/cm2 over the bed points on the door's underside and the holder's underside (x, y bins), and on the
    flange and tube wall (z, azimuth bins)."""
    xe = np.arange(BOX[0], BOX[1] + bin_mm, bin_mm)
    ye = np.arange(BOX[2], BOX[3] + bin_mm, bin_mm)
    H = np.zeros((len(ye) - 1, len(xe) - 1))
    kk = [PARTS.index(s) for s in kinds]
    for k, q, w, _ in hits:
        sel = np.isin(k, kk)
        H += np.histogram2d(q[sel, 1], q[sel, 0], bins=[ye, xe], weights=w[sel])[0]
    H /= npts * (bin_mm / 10) ** 2
    return xe, ye, H


def peak_wall(hits, part, bin_mm=4.0):
    """Peak W/cm2 on a part's surface (4 mm cells in 3D, whatever the surface's orientation), at a single bed point."""
    best = 0.0
    k_ = PARTS.index(part)
    for k, q, w, ip in hits:
        sel = k == k_
        if not sel.any():
            continue
        key = np.c_[ip[sel], np.floor(q[sel] / bin_mm).astype(int)]
        _, inv = np.unique(key, axis=0, return_inverse=True)
        best = max(best, float(np.bincount(inv.ravel(), w[sel]).max()) / (bin_mm / 10) ** 2)
    return best


def ghosts(cfg, xy):
    """Each glass face's ghost of the forward beam: power, where its chief ray lands, the ghost's radius there,
    W/cm2 there, and the coupling into the core (defocus and angle). Faces from beamline.plates (tilt and wedge)."""
    rows = []
    geo = RT.geometry(cfg, xy)
    faces = B.plates(cfg)                                     # bottom up: (name, z, center, normal, n_below, n_above, R)
    acc = RT.P_LASER * RT.T_LENS
    Tabove = {}
    for nm, z, c, nrm, nb, na, R in faces[::-1]:             # the forward beam meets the top face first
        Tabove[nm] = acc
        acc *= 1 - R
    u = geo["u"]
    dfw = B.unit(np.c_[u[:, 0], u[:, 1], -np.ones(len(u))])
    F = np.c_[xy, np.zeros(len(xy))]
    for nm, z, c, nrm, nb, na, R in faces:
        P = Tabove[nm] * R
        nrm = np.asarray(nrm, float)
        p0 = np.array([c[0], c[1], z])
        t = np.sum((p0 - F) * nrm, 1) / np.sum(-dfw * nrm, 1)    # back up the forward chief ray to the face
        pf = F - t[:, None] * dfw
        dg = dfw - 2 * np.sum(dfw * nrm, 1, keepdims=True) * nrm
        sd = np.sum((F - pf) * nrm, 1, keepdims=True)
        Fg = F - 2 * sd * nrm                                   # the ghost's focus: the plate's focus mirrored
        k, q = first_hit(pf + 1e-3 * dg, dg)
        L = np.linalg.norm(Fg - q, axis=1)
        w = B.W0 * np.sqrt(1 + (L / B.ZR) ** 2)
        Ipk = 2 * P / (math.pi * (w / 10) ** 2)                # W/cm2 at the beam's center (Gaussian)
        # coupling into the core: a mirror z above the focus returns the beam focused 2z above it (defocus factor
        # 1 / (1 + (z / zR)^2), first study), tilted by alpha (2u for a level face, plus twice the face's tilt)
        al = (dg + dfw)[:, :2]
        eta = 1 / (1 + (z / B.ZR) ** 2) * np.exp(-np.sum(al ** 2, 1) / B.TH0 ** 2)
        rows.append(dict(face=nm, z=z, R=R, P_W=P, parts=[PARTS[i] for i in k], L_mm=L, w_mm=w, I_Wcm2=Ipk,
                         core_W=P * RT.T_LENS * eta, focus=Fg))
    return rows


def main():
    t0 = time.time()
    quick = "--quick" in sys.argv
    rng = np.random.default_rng(3)
    fam = RT.families(n_real=4 if quick else 12, quick=quick)
    surfs = {k: fam[k] for k in ("polished", "milled_x", "ground_x", "blasted", "powder")}
    # a melt pool's dimple (liquid Al), 2 um deep, 40 wide, 20 um lag, scanning -y: toward the lens axis over the T3
    # blanks, as ftctl's direction rule has it. (stray.json was computed before surfaces.reflect_field's sign fix with
    # this pool scanning +y, which the old sign turned into exactly this case: its mirror image.)
    surfs["melt pool (2 um dimple)"] = RT.Surface("melt pool dimple", 0.88,
                                                  lambda g, r: S.pool_surface(g, 2.0, 40.0, 20.0, 270.0), 1)
    xs, ys, xy = RT.plate_grid(4.0 if not quick else 8.0)
    xy = xy[RT.in_blanks(xy)]
    out = dict(parts=PARTS, n_points=int(len(xy)), surfaces={})
    n_rays = 400 if quick else 2000
    for k2 in (0.58, 0.86):
        cfg = B.Config(k2=k2)
        for name, s in surfs.items():
            W, hits, P_refl = scatter(cfg, s, xy, n_rays, rng)
            iw = int(np.argmax(W[:, :-4].sum(1)))       # the point with the most on the stack, tube and lens nose
            xe, ye, H = maps(hits, len(xy))
            pk = {p: peak_wall(hits, p) for p in ("slide holder underside (6061)", "slide holder bore (6061)",
                                                    "window clamp ring and seat (6061, FKM O-rings)",
                                                    "flange and beam tube (6061)", "lens collar (6061)",
                                                    "door underside (steel)", "camera window (MK-19, FESH1000 behind it)")}
            entry = dict(R=s.R, P_refl_W=P_refl,
                         mean_W={p: float(W[:, i].mean()) for i, p in enumerate(PARTS)},
                         max_W={p: float(W[:, i].max()) for i, p in enumerate(PARTS)},
                         worst_point=xy[iw].tolist(), peak_Wcm2_4mm=pk,
                         door_holder_mean_Wcm2_max=float(H.max()))
            out["surfaces"][f"{name} k {k2}"] = entry
            if name in ("blasted", "polished") and k2 == 0.58:
                np.savez_compressed(HERE.parent / "out" / f"stray_map_{name}.npz", xe=xe, ye=ye, H=H)
            print(f"{name} k {k2}: " + ", ".join(f"{p.split(' (')[0]} {entry['mean_W'][p]:.1f}/{entry['max_W'][p]:.0f}"
                                                  for p in PARTS if entry['max_W'][p] > 0.5)
                  + f"  [{time.time() - t0:.0f} s]", flush=True)
    # specular beam's peak W/cm2 where it lands, polished plate (the specular share of the reflected light)
    cfg = B.Config(k2=0.58)
    geo = RT.geometry(cfg, xy)
    k, q = first_hit(np.c_[xy, np.full(len(xy), 1e-3)], geo["dr_h"])
    L = np.linalg.norm(q - np.c_[xy, np.zeros(len(xy))], axis=1)
    w = B.W0 * np.sqrt(1 + (L / B.ZR) ** 2)
    P_sp = RT.P_LASER * RT.T_LENS * RT.stack_T(cfg) * 0.90 * surfs["polished"].spec_share
    out["polished_specular"] = dict(P_W=P_sp, parts={p: int(np.sum(k == i)) for i, p in enumerate(PARTS)},
                                    peak_Wcm2_min=float((2 * P_sp / (math.pi * (w / 10) ** 2)).min()),
                                    peak_Wcm2_max=float((2 * P_sp / (math.pi * (w / 10) ** 2)).max()),
                                    xy=xy.tolist(), part_idx=k.tolist())
    # ghosts
    gh = {}
    for label, cfgg in (("uncoated slide, level", B.Config()),
                        ("V-coated slide, level", B.Config(slide_R=0.0025)),
                        ("uncoated slide, normal tilted 2 deg toward -y (the axis)", B.Config(slide_tilt=math.radians(2))),
                        ("uncoated slide, normal tilted 2 deg toward +y", B.Config(slide_tilt=math.radians(-2))),
                        ("V-coated slide 2 deg toward -y, window 1 deg toward +y",
                         B.Config(slide_R=0.0025, slide_tilt=math.radians(2), win_tilt=math.radians(-1)))):
        rows = ghosts(cfgg, xy)
        gh[label] = [dict(face=r["face"], P_W=r["P_W"],
                          parts={p: int(sum(1 for x in r["parts"] if x == p)) for p in set(r["parts"])},
                          worst_Wcm2=float(np.max(np.where([x != "into the lens (returns.py)" for x in r["parts"]],
                                                           r["I_Wcm2"], 0))),
                          worst_at=xy[int(np.argmax(np.where([x != "into the lens (returns.py)" for x in r["parts"]],
                                                             r["I_Wcm2"], 0)))].tolist(),
                          into_lens_share=float(np.mean([x == "into the lens (returns.py)" for x in r["parts"]])),
                          core_W_max=float(r["core_W"].max())) for r in rows]
        for r in gh[label]:
            print(f"ghost {label}: {r['face']}: {r['P_W']:.2f} W, worst {r['worst_Wcm2']:.3g} W/cm2 at {r['worst_at']}, "
                  f"into the lens {r['into_lens_share']:.2f}, core {r['core_W_max']:.2e} W; {r['parts']}", flush=True)
    out["ghosts"] = gh
    if not quick:
        (HERE.parent / "out" / "stray.json").write_text(json.dumps(out) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
