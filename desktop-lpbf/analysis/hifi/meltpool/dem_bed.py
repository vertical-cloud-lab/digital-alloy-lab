"""DEM-made powder bed for the powder-resolved melt-pool runs (issue 503).

Rain deposition, as in laserbeamFoam's own LPBF tutorial (which uses LIGGGHTS for the same step): spheres drawn from the
repo's powder size distribution (`analysis/powder/deposit/dem.py`: a volume log-normal, D50 37 um, sigma_ln 0.32,
truncated to 20-75 um; D10/D50/D90 24.6/37.0/55.8 um) fall under gravity onto the plate, settle, and are then cut at the
blade height (any sphere whose top is above it is removed), as a recoater would. Lateral boundaries are periodic, so the
bed has no walls.

Contact model (soft-sphere DEM, explicit, numba):
  - normal: Hertz, E* softened to 20 MPa (estimate; it sets only the overlap, which stays < 0.1 % of a diameter under
    the bed's own weight) with viscous damping for a restitution of about 0.6;
  - cohesion: DMT pull-off 2 pi G R*, G = 1 mJ/m2 (the repo's calibrated value, `deposit/calib.py`);
  - tangential: Coulomb friction mu = 0.5 on a viscous regularization (no spring history);
  - rolling resistance: mu_r = 0.2 (the repo's value), as a torque mu_r R* |Fn| opposing the relative rolling.

Output: a LIGGGHTS-style dump (`ITEM: ATOMS v_x1 v_y1 v_z1 v_rad1`), the format laserbeamFoam's setSolidFraction reads,
in metres, with the plate's top at z = 0 (shifted by --z0 for the case), plus a JSON summary (count, packing fraction,
layer height, PSD of the kept spheres).

Run (light, ~1-3 min on a runner):
    python desktop-lpbf/analysis/hifi/meltpool/dem_bed.py --lx 1.2e-3 --ly 0.4e-3 --blade 55e-6 --out bed.dump
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
import time

import numpy as np
import numba as nb

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "powder" / "deposit"))
import dem as REPO_DEM  # noqa: E402  (the repo's PSD: sample_diameters)

G = 9.81


@nb.njit(cache=True)
def forces(x, v, w, r, m, I, lx, ly, estar, gamma_n, mu, mu_r, surf_e, cell, nc_x, nc_y, nc_z, zmax):
    n = x.shape[0]
    f = np.zeros((n, 3))
    t = np.zeros((n, 3))
    for i in range(n):
        f[i, 2] -= m[i] * G
    # cell list
    head = -np.ones(nc_x * nc_y * nc_z, dtype=np.int64)
    nxt = -np.ones(n, dtype=np.int64)
    cid = np.empty(n, dtype=np.int64)
    for i in range(n):
        cx = int(x[i, 0] / cell) % nc_x
        cy = int(x[i, 1] / cell) % nc_y
        cz = min(max(int(x[i, 2] / cell), 0), nc_z - 1)
        c = (cz * nc_y + cy) * nc_x + cx
        cid[i] = c
        nxt[i] = head[c]
        head[c] = i
    for i in range(n):
        cx = int(x[i, 0] / cell) % nc_x
        cy = int(x[i, 1] / cell) % nc_y
        cz = min(max(int(x[i, 2] / cell), 0), nc_z - 1)
        for dz in range(-1, 2):
            zz = cz + dz
            if zz < 0 or zz >= nc_z:
                continue
            for dy in range(-1, 2):
                yy = (cy + dy) % nc_y
                for dx in range(-1, 2):
                    xx = (cx + dx) % nc_x
                    j = head[(zz * nc_y + yy) * nc_x + xx]
                    while j >= 0:
                        if j > i:
                            d0 = x[i, 0] - x[j, 0]
                            d1 = x[i, 1] - x[j, 1]
                            d2 = x[i, 2] - x[j, 2]
                            d0 -= lx * round(d0 / lx)
                            d1 -= ly * round(d1 / ly)
                            dist = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
                            ov = r[i] + r[j] - dist
                            if ov > 0.0 and dist > 0.0:
                                nx_, ny_, nz_ = d0 / dist, d1 / dist, d2 / dist
                                rs = r[i] * r[j] / (r[i] + r[j])
                                ms = m[i] * m[j] / (m[i] + m[j])
                                kn = 4.0 / 3.0 * estar * math.sqrt(rs * ov)
                                vrel0 = v[i, 0] - v[j, 0]
                                vrel1 = v[i, 1] - v[j, 1]
                                vrel2 = v[i, 2] - v[j, 2]
                                vn = vrel0 * nx_ + vrel1 * ny_ + vrel2 * nz_
                                fn = kn * ov - gamma_n * math.sqrt(kn * ms) * vn - 2.0 * math.pi * surf_e * rs
                                fnc = max(kn * ov, 0.0)
                                # tangential velocity incl. rotation: v_t = vrel - vn n + (r_i w_i + r_j w_j) x n
                                wx = r[i] * w[i, 0] + r[j] * w[j, 0]
                                wy = r[i] * w[i, 1] + r[j] * w[j, 1]
                                wz = r[i] * w[i, 2] + r[j] * w[j, 2]
                                ct0 = wy * nz_ - wz * ny_
                                ct1 = wz * nx_ - wx * nz_
                                ct2 = wx * ny_ - wy * nx_
                                vt0 = vrel0 - vn * nx_ - ct0
                                vt1 = vrel1 - vn * ny_ - ct1
                                vt2 = vrel2 - vn * nz_ - ct2
                                vt = math.sqrt(vt0 * vt0 + vt1 * vt1 + vt2 * vt2)
                                ft0 = 0.0
                                ft1 = 0.0
                                ft2 = 0.0
                                if vt > 1e-12:
                                    ftm = min(mu * (fnc + 2.0 * math.pi * surf_e * rs), 2.0 * ms * vt / 1e-6)
                                    ft0 = -ftm * vt0 / vt
                                    ft1 = -ftm * vt1 / vt
                                    ft2 = -ftm * vt2 / vt
                                f0 = fn * nx_ + ft0
                                f1 = fn * ny_ + ft1
                                f2 = fn * nz_ + ft2
                                f[i, 0] += f0
                                f[i, 1] += f1
                                f[i, 2] += f2
                                f[j, 0] -= f0
                                f[j, 1] -= f1
                                f[j, 2] -= f2
                                # torques from friction: tau_i = (-r_i n) x F_t ; tau_j = (r_j n) x (-F_t)
                                t[i, 0] += -r[i] * (ny_ * ft2 - nz_ * ft1)
                                t[i, 1] += -r[i] * (nz_ * ft0 - nx_ * ft2)
                                t[i, 2] += -r[i] * (nx_ * ft1 - ny_ * ft0)
                                t[j, 0] += -r[j] * (ny_ * ft2 - nz_ * ft1)
                                t[j, 1] += -r[j] * (nz_ * ft0 - nx_ * ft2)
                                t[j, 2] += -r[j] * (nx_ * ft1 - ny_ * ft0)
                                # rolling resistance on the relative rolling
                                rw0 = w[i, 0] - w[j, 0]
                                rw1 = w[i, 1] - w[j, 1]
                                rw2 = w[i, 2] - w[j, 2]
                                rwm = math.sqrt(rw0 * rw0 + rw1 * rw1 + rw2 * rw2)
                                if rwm > 1e-9:
                                    tr = mu_r * rs * (fnc + 2.0 * math.pi * surf_e * rs)
                                    t[i, 0] -= tr * rw0 / rwm
                                    t[i, 1] -= tr * rw1 / rwm
                                    t[i, 2] -= tr * rw2 / rwm
                                    t[j, 0] += tr * rw0 / rwm
                                    t[j, 1] += tr * rw1 / rwm
                                    t[j, 2] += tr * rw2 / rwm
                        j = nxt[j]
        # plate at z = 0
        ov = r[i] - x[i, 2]
        if ov > 0.0:
            rs = r[i]
            kn = 4.0 / 3.0 * estar * math.sqrt(rs * ov)
            vn = -v[i, 2]
            fn = kn * ov + gamma_n * math.sqrt(kn * m[i]) * vn - 2.0 * math.pi * surf_e * rs
            fnc = max(kn * ov, 0.0)
            f[i, 2] += fn
            # friction and rolling resistance against the plate
            vt0 = v[i, 0] - r[i] * w[i, 1]
            vt1 = v[i, 1] + r[i] * w[i, 0]
            vt = math.sqrt(vt0 * vt0 + vt1 * vt1)
            if vt > 1e-12:
                ftm = min(mu * (fnc + 2.0 * math.pi * surf_e * rs), 2.0 * m[i] * vt / 1e-6)
                ft0 = -ftm * vt0 / vt
                ft1 = -ftm * vt1 / vt
                f[i, 0] += ft0
                f[i, 1] += ft1
                # contact point at -r z: tau = (-r e_z) x F_t
                t[i, 0] += r[i] * ft1
                t[i, 1] += -r[i] * ft0
            wm = math.sqrt(w[i, 0] ** 2 + w[i, 1] ** 2 + w[i, 2] ** 2)
            if wm > 1e-9:
                tr = mu_r * rs * (fnc + 2.0 * math.pi * surf_e * rs)
                for k in range(3):
                    t[i, k] -= tr * w[i, k] / wm
    return f, t


@nb.njit(cache=True)
def step(x, v, w, r, m, I, f, t, dt, lx, ly):
    n = x.shape[0]
    for i in range(n):
        for k in range(3):
            v[i, k] += dt * f[i, k] / m[i]
            w[i, k] += dt * t[i, k] / I[i]
            x[i, k] += dt * v[i, k]
        x[i, 0] %= lx
        x[i, 1] %= ly


def rsa(lx, ly, z0, z1, d, seed):
    """Random sequential addition of the spheres into a tall box above the plate (no overlaps)."""
    rng = np.random.default_rng(seed)
    pos = []
    rad = []
    for di in d:
        ri = di / 2
        for _ in range(2000):
            p = np.array([rng.uniform(0, lx), rng.uniform(0, ly), rng.uniform(z0 + ri, z1 - ri)])
            ok = True
            for q, rq in zip(pos, rad):
                dd = p - q
                dd[0] -= lx * round(dd[0] / lx)
                dd[1] -= ly * round(dd[1] / ly)
                if dd @ dd < (ri + rq) ** 2:
                    ok = False
                    break
            if ok:
                pos.append(p)
                rad.append(ri)
                break
    return np.array(pos), np.array(rad)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lx", type=float, default=1.2e-3)
    ap.add_argument("--ly", type=float, default=0.4e-3)
    ap.add_argument("--blade", type=float, default=55e-6, help="blade height above the plate, m (cut level)")
    ap.add_argument("--fill", type=float, default=2.2, help="rain this many blade-heights of solid-equivalent powder")
    ap.add_argument("--rho", type=float, default=2670.0)
    ap.add_argument("--estar", type=float, default=2e7)
    ap.add_argument("--surf-e", type=float, default=1e-3)
    ap.add_argument("--mu", type=float, default=0.5)
    ap.add_argument("--mu-r", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--t-end", type=float, default=0.02, help="settling time, s")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    # number of spheres: enough solid for `fill` blade heights at a packing of ~0.5
    vmean = REPO_DEM.mean_volume(1.0)
    n = int(a.fill * a.lx * a.ly * a.blade * 0.5 / vmean) + 1
    d = REPO_DEM.sample_diameters(n, 1.0, seed=a.seed)
    d = np.sort(d)[::-1]                              # place the big ones first (RSA packs better)
    h0 = a.fill * a.blade * 4.0
    x, r = rsa(a.lx, a.ly, 0.0, h0, d, a.seed)
    n = len(r)
    m = a.rho * 4 / 3 * np.pi * r ** 3
    inertia = 0.4 * m * r ** 2
    v = np.zeros_like(x)
    w = np.zeros_like(x)
    e = 0.6
    lne = math.log(e)
    gamma_n = -2 * math.sqrt(5 / 6) * lne / math.sqrt(lne ** 2 + math.pi ** 2) * math.sqrt(2.0)  # x sqrt(k m)
    rmin = r.min()
    mmin = a.rho * 4 / 3 * np.pi * rmin ** 3
    # time step from the stiffest contact at a 1 % overlap
    kmax = 4 / 3 * a.estar * math.sqrt(rmin * 0.01 * 2 * rmin)
    dt = 0.1 * math.sqrt(mmin / kmax)
    cell = 2.05 * r.max()
    ncx, ncy = max(3, int(a.lx / cell)), max(3, int(a.ly / cell))
    cellx = a.lx / ncx
    ncz = int((h0 + 4 * cell) / cellx) + 2
    nsteps = int(a.t_end / dt)
    print(f"{n} spheres (d {2e6 * r.min():.1f}-{2e6 * r.max():.1f} um), dt {dt:.2e} s, {nsteps} steps", flush=True)
    ke_hist = []
    for s in range(nsteps):
        f, t = forces(x, v, w, r, m, inertia, a.lx, a.ly, a.estar, gamma_n, a.mu, a.mu_r, a.surf_e, cellx, ncx, ncy, ncz, h0)
        step(x, v, w, r, m, inertia, f, t, dt, a.lx, a.ly)
        if s % 2000 == 0:
            ke = float(0.5 * np.sum(m[:, None] * v ** 2))
            ke_hist.append((s * dt, ke))
            if s % 20000 == 0:
                print(f"  t {s * dt * 1e3:7.3f} ms  KE {ke:.3e} J  zmax {1e6 * (x[:, 2] + r).max():.1f} um", flush=True)
            if s * dt > 0.004 and ke < 1e-16 * n:
                print(f"  settled at t = {s * dt * 1e3:.2f} ms", flush=True)
                break
    settled_top = float((x[:, 2] + r).max())
    keep = (x[:, 2] + r) <= a.blade
    xk, rk = x[keep], r[keep]
    vol_solid = float(np.sum(4 / 3 * np.pi * rk ** 3))
    packing = vol_solid / (a.lx * a.ly * a.blade)
    out = pathlib.Path(a.out)
    with open(out, "w") as fh:
        fh.write("ITEM: TIMESTEP\n0\nITEM: NUMBER OF ATOMS\n%d\nITEM: BOX BOUNDS m m m\n" % len(rk))
        fh.write(f"0 {a.lx:.6e}\n0 {a.ly:.6e}\n0 {a.blade:.6e}\n")
        fh.write("ITEM: ATOMS v_x1 v_y1 v_z1 v_rad1 \n")
        for p, ri in zip(xk, rk):
            fh.write(f"{p[0]:.6e} {p[1]:.6e} {p[2]:.6e} {ri:.6e} \n")
    dk = 2 * rk
    vv = dk ** 3
    order = np.argsort(dk)
    cdf = np.cumsum(vv[order]) / vv.sum()
    d10, d50, d90 = (float(np.interp(q, cdf, dk[order])) for q in (0.1, 0.5, 0.9))
    summ = dict(spheres_rained=int(n), spheres_kept=int(keep.sum()), lx_m=a.lx, ly_m=a.ly, blade_m=a.blade,
                packing_fraction_below_blade=round(packing, 4), settled_bed_top_m=settled_top,
                kept_d10_d50_d90_um=[round(1e6 * d10, 1), round(1e6 * d50, 1), round(1e6 * d90, 1)],
                model=dict(estar_Pa=a.estar, surface_energy_J_m2=a.surf_e, mu=a.mu, mu_r=a.mu_r, restitution=e,
                           rho=a.rho, dt_s=dt, seed=a.seed),
                psd="analysis/powder/deposit/dem.py: volume log-normal D50 37 um, sigma_ln 0.32, 20-75 um",
                wall_s=round(time.time() - t0, 1), kind="simulated (DEM, rain deposition, cut at the blade height)")
    out.with_suffix(".json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
