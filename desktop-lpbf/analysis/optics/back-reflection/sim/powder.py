#!/usr/bin/env python3
"""Particle-resolved ray trace of a spread AlSi10Mg powder layer (issue 451, second pass): how much of the reflected
light leaves back along the beam, the direction that couples into the fiber.

No measured exit-angle distribution exists for metal powder beds at 1.06 um (edison/sim-brdf/answer.md §2: the
ray-tracing studies, Boley 2015 and Yang 2018, report only the absorbed total). Edison's recommendation is a
particle-resolved Monte Carlo; this is one, after Boley et al. 2015 (doi:10.1364/ao.54.002477):
  - the bed: spheres dropped one at a time at random positions onto a flat Al plate until they touch the plate or a
    sphere already there (ballistic deposition: a loose, rough layer, packing ~0.35-0.45), diameters drawn from 20-63 um
    (log-normal, the usual LPBF cut), in a 700 x 700 um cell, periodic sideways, about two particles deep;
  - the rays: the focused beam's Wigner distribution (positions N(0, w0/2), directions N(0, theta0/2) about the
    vertical), specular reflection with the Fresnel reflectance of Al at 1.07 um at each hit, until they leave upward;
  - Al's optical constants: n + ik = 1.21 + 10.3i (Palik/Smith via Boley 2015: R 0.953 flat). The measured AlSi10Mg
    powder absorptance (0.41-0.61: Leis 2020, Brandau 2022) is higher than this gives (0.15-0.22) because of oxide
    and Si; a second run scales each bounce's absorption to land on the measured value. The exit directions are
    mostly geometric, so the share returned near the beam changes little.
Outputs: the reflected total, the exit-angle histogram against a Lambertian one, the backscatter enhancement within
10-100 mrad of the reversed beam, and the Wigner estimate of the power into the fiber core for the whole bed (on the
lens axis and at the T3 blanks' nearest point) -> out/powder.json, img/powder_bed.png.
Geometric optics only: the coherent backscatter peak (width ~lam / (2 pi l*) ~ 6 mrad, up to x2 on the multiply
scattered share) is a wave effect this cannot show; the README applies it as a factor.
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
import surfaces as S  # noqa: E402

N_AL = 1.21 + 10.3j
CELL = 700.0           # um, periodic in x and y
W0 = S.W0_UM
TH0 = 2.5e3 / 254.4e3


def deposit(rng, depth=None, coverage=None, d_lo=20.0, d_hi=63.0, tries=10):
    """Spheres dropped onto a flat plate in the periodic cell. Each sphere is dropped at `tries` random spots and kept
    at the one where it comes to rest lowest (a cheap stand-in for rolling into hollows, as a recoater leaves the
    layer). Stops when the mean top of the layer reaches `depth` um (a deep bed) or when the spheres' footprint covers
    `coverage` of the plate (a first layer on a bare plate)."""
    cs, rs = [], []
    mu, sig = math.log(36.0), 0.33          # log-normal diameters, D10 ~ 23, D90 ~ 55 um (a 20-63 um cut)
    gx = np.linspace(0, CELL, 141)[:-1] + CELL / 280
    GX, GY = np.meshgrid(gx, gx)
    covered = np.zeros(GX.shape, bool)
    top = np.zeros(GX.shape)
    while True:
        dd = float(np.clip(rng.lognormal(mu, sig), d_lo, d_hi))
        r = dd / 2
        best = None
        for _ in range(tries):
            x, y = rng.uniform(0, CELL, 2)
            z = r
            if cs:
                C = np.asarray(cs)
                Rr = np.asarray(rs)
                dx = (C[:, 0] - x + CELL / 2) % CELL - CELL / 2
                dy = (C[:, 1] - y + CELL / 2) % CELL - CELL / 2
                lat = np.hypot(dx, dy)
                touch = lat < Rr + r
                if touch.any():
                    z = max(z, float((C[touch, 2] + np.sqrt((Rr[touch] + r) ** 2 - lat[touch] ** 2)).max()))
            if best is None or z < best[2]:
                best = (x, y, z)
        cs.append(best)
        rs.append(r)
        x, y, z = best
        ddx = (GX - x + CELL / 2) % CELL - CELL / 2
        ddy = (GY - y + CELL / 2) % CELL - CELL / 2
        inside = ddx ** 2 + ddy ** 2 < r * r
        covered |= inside
        top = np.where(inside, np.maximum(top, z + np.sqrt(np.maximum(r * r - ddx ** 2 - ddy ** 2, 0))), top)
        if coverage is not None and covered.mean() >= coverage:
            break
        if depth is not None and covered.mean() > 0.98 and top.mean() >= depth:
            break
    return np.array(cs), np.array(rs), float(covered.mean()), float(top.mean())


def trace(C, Rr, n, rng, absorb_scale=1.0, u=0.0, max_bounce=40, chunk=4000, half=450.0):
    """Trace n rays of the focused beam (chief ray leaning u rad toward +y as it goes down) into the bed, centered in
    the cell. Returns exit points (projected back to z = 0), exit directions, weights, and the absorbed share.
    The spheres are tiled periodically and kept within `half` um of the beam sideways (rays that wander further
    before leaving are rare: the bed is two to three particles deep)."""
    ctr = np.array([CELL / 2, CELL / 2])
    reps = [(i * CELL, j * CELL) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    CC = np.vstack([C + np.array([a, b, 0.0]) for a, b in reps])
    RR = np.tile(Rr, len(reps))
    keep = (np.abs(CC[:, 0] - ctr[0]) < half + RR) & (np.abs(CC[:, 1] - ctr[1]) < half + RR)
    CC, RR = CC[keep], RR[keep]
    top = float((C[:, 2] + Rr).max()) + 1.0
    out_p, out_d, out_w, out_k = [], [], [], []
    absorbed = 0.0
    for c0 in range(0, n, chunk):
        m = min(chunk, n - c0)
        xy = ctr + rng.normal(0, W0 / 2, (m, 2))
        ang = rng.normal(0, TH0 / 2, (m, 2))
        ang[:, 1] += u
        d = np.c_[ang, -np.ones(m)]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        # start on the plane z = top, placed so that each ray passes its point xy at z = 0 (focus on the plate's top)
        p = np.c_[xy + d[:, :2] / d[:, 2:3] * top, np.full(m, top)]
        w = np.ones(m)
        alive = np.ones(m, bool)
        plate = np.zeros(m, bool)
        for _ in range(max_bounce):
            idx = np.flatnonzero(alive)
            if len(idx) == 0:
                break
            q, e = p[idx], d[idx]
            # nearest sphere hit: |q + t e - c|^2 = r^2
            best_t = np.full(len(idx), np.inf)
            best_j = np.full(len(idx), -1)
            for s0 in range(0, len(CC), 1500):
                cc, rr = CC[s0:s0 + 1500], RR[s0:s0 + 1500]
                oc = q[:, None, :] - cc[None, :, :]
                b = np.einsum("ij,ikj->ik", e, oc)
                cterm = np.einsum("ikj,ikj->ik", oc, oc) - rr[None, :] ** 2
                disc = b * b - cterm
                with np.errstate(invalid="ignore"):
                    t = -b - np.sqrt(disc)
                t = np.where((disc > 0) & (t > 1e-6), t, np.inf)
                j = np.argmin(t, axis=1)
                tj = t[np.arange(len(idx)), j]
                better = tj < best_t
                best_t[better] = tj[better]
                best_j[better] = j[better] + s0
            # the plate (z = 0) for rays going down
            tp = np.where(e[:, 2] < 0, -q[:, 2] / e[:, 2], np.inf)
            hit_plate = tp < best_t
            hit_sph = np.isfinite(best_t) & ~hit_plate
            escape = ~hit_plate & ~hit_sph
            # escapes (must be going up)
            ie = idx[escape]
            if len(ie):
                pe, de = p[ie], d[ie]
                tz = (0.0 - pe[:, 2]) / de[:, 2]
                out_p.append(pe[:, :2] + tz[:, None] * de[:, :2] - ctr)    # projected back to z = 0
                out_d.append(de.copy())
                out_w.append(w[ie].copy())
                out_k.append(plate[ie].copy())
                alive[ie] = False
            for mask, kind in ((hit_plate, "plate"), (hit_sph, "sphere")):
                ii = idx[mask]
                if len(ii) == 0:
                    continue
                if kind == "plate":
                    plate[ii] = True
                    t = tp[mask]
                    hp = p[ii] + t[:, None] * d[ii]
                    nn = np.tile([0.0, 0.0, 1.0], (len(ii), 1))
                else:
                    t = best_t[mask]
                    hp = p[ii] + t[:, None] * d[ii]
                    nn = hp - CC[best_j[mask]]
                    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
                cosi = -np.sum(d[ii] * nn, 1)
                Rf = S.fresnel_metal(cosi, N_AL)
                A = np.clip((1 - Rf) * absorb_scale, 0, 1)
                absorbed += float(np.sum(w[ii] * A))
                w[ii] *= 1 - A
                d[ii] = d[ii] - 2 * np.sum(d[ii] * nn, 1)[:, None] * nn
                p[ii] = hp + 1e-4 * nn
        absorbed += float(np.sum(w[alive]))          # rays still bouncing: counted as absorbed
    return np.vstack(out_p), np.vstack(out_d), np.concatenate(out_w), absorbed / n, np.concatenate(out_k)


def analyse(P, D, W, K, n, u=0.0):
    """Shares near the reversed beam (the beam came down with its chief ray leaning u rad toward +y, so the fiber
    looks back along (0, -u, 1)), against a Lambertian reflector of the same total; and the Wigner estimate of the
    coupling into the fiber's mode, split by whether the ray reached the plate."""
    ret = np.array([0.0, -u, 1.0])
    ret /= np.linalg.norm(ret)
    ang = np.arccos(np.clip(D @ ret, -1, 1))
    Rtot = W.sum() / n
    rows = []
    for c in (0.01, 0.02, 0.05, 0.1, 0.2):
        got = W[ang < c].sum() / n
        lam = Rtot * math.sin(c) ** 2
        rows.append(dict(cone_mrad=c * 1e3, share=got, lambertian_share=lam, enhancement=got / lam if lam else None))
    bx = D[:, 0] / D[:, 2] - ret[0] / ret[2]
    by = D[:, 1] / D[:, 2] - ret[1] / ret[2]
    s = 4 * np.exp(-2 * np.sum(P ** 2, 1) / W0 ** 2 - 2 * (bx ** 2 + by ** 2) / TH0 ** 2)
    core = float(np.sum(W * s) / n)
    core_plate = float(np.sum((W * s)[K]) / n)
    core_lam = Rtot * TH0 ** 2                     # the first study's Lambertian formula, R_d theta0^2
    ws = W * s
    n_eff = float(ws.sum() ** 2 / np.sum(ws ** 2)) if ws.sum() > 0 else 0.0   # rays the core estimate rests on
    return dict(R_total=Rtot, R_via_plate=float(W[K].sum() / n), cones=rows, core_share=core, core_n_eff=n_eff,
                core_share_via_plate=core_plate, lambertian_core_share=core_lam,
                core_enhancement=core / core_lam if core_lam else None,
                core_enhancement_powder_only=(core - core_plate) / core_lam if core_lam else None)


def solve_scale(C, Rr, target=0.50):
    """Absorption scale that brings the bed's absorptance to `target` (bisection in log scale, 20 000 rays a step)."""
    lo, hi = 1.0, 30.0
    for _ in range(7):
        mid = math.sqrt(lo * hi)
        a = trace(C, Rr, 20000, np.random.default_rng(1), absorb_scale=mid)[3]
        lo, hi = (mid, hi) if a < target else (lo, mid)
    return math.sqrt(lo * hi)


def main():
    t0 = time.time()
    quick = "--quick" in sys.argv
    n = 40000 if quick else 200000
    res = {"method": "spheres on a flat Al plate, Fresnel Al 1.21+10.3i at each hit, Wigner coupling estimate; "
                     "geometric optics (no coherent backscatter)", "n_rays": n}
    beds = {"deep bed (mean top 100 um)": dict(depth=100.0),
            "first layer on a bare plate (55 % coverage, d <= 45 um)": dict(coverage=0.55, d_hi=45.0)}
    angles = {"vertical (on the lens axis)": 0.0, "16 mm from the axis, k 0.58 (0.036 rad)": 0.58 * 16 / 254.4,
              "60 mm, k 0.86 (0.20 rad)": 0.86 * 60 / 254.4}
    for bname, kw in beds.items():
        C, Rr, cov, mtop = deposit(np.random.default_rng(7), **kw)
        phi = float(np.sum(4 / 3 * math.pi * Rr ** 3) / (CELL ** 2 * mtop))
        print(f"{bname}: {len(C)} spheres, coverage {cov:.2f}, mean top {mtop:.0f} um, packing {phi:.2f}", flush=True)
        entry = dict(n_spheres=int(len(C)), coverage=cov, mean_top_um=mtop, packing=phi)
        for lname, sc in (("Al optical constants (Boley 2015)", 1.0), ("absorption scaled to A ~0.5 (AlSi10Mg)", None)):
            if sc is None:
                sc = solve_scale(C, Rr)
            sub = dict(absorb_scale=sc)
            for aname, u in angles.items():
                P, D, W, A, K = trace(C, Rr, n, np.random.default_rng(11), absorb_scale=sc, u=u)
                a = analyse(P, D, W, K, n, u=u)
                a["absorbed"] = A
                sub[aname] = a
                print(f"  {lname[:28]:28s} {aname[:22]:22s} A {A:.3f} R {a['R_total']:.3f} (plate {a['R_via_plate']:.3f}) "
                      f"core {a['core_share']:.2e} (plate {a['core_share_via_plate']:.2e}); x Lambertian "
                      f"{a['core_enhancement']:.2f}, powder only {a['core_enhancement_powder_only']:.2f} "
                      f"(n_eff {a['core_n_eff']:.0f}); 50 mrad cone x{a['cones'][2]['enhancement']:.2f}, "
                      f"100 mrad x{a['cones'][3]['enhancement']:.2f}; "
                      f"{time.time() - t0:.0f} s", flush=True)
                if u == 0.0:
                    sub["hist_polar_deg"] = np.histogram(np.degrees(np.arccos(np.clip(D[:, 2], -1, 1))), bins=36,
                                                         range=(0, 90), weights=W / n)[0].tolist()
            entry[lname] = sub
        res[bname] = entry
        np.savez_compressed(f"/tmp/powder_bed_{'deep' if 'deep' in bname else 'first'}.npz", C=C, R=Rr)
    out = HERE.parent / "out"
    out.mkdir(exist_ok=True)
    if not quick:
        (out / "powder.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
