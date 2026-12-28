"""FT-1 audit, Dec 26 (3/8): thermal lens of every transmitting element under the real scan patterns.

Written cold for the audit; it imports nothing from the design's scripts.

Model. An element absorbs P_abs from a Gaussian beam of local 1/e2 radius w. Heat flows sideways (the element is
thin against its width, or absorbs evenly through its thickness), so the optical path Phi(x, y, t), integrated
through the thickness, obeys

    dPhi/dt = D lap(Phi) + (chi / rho c) P_abs s(x, y, t),      s: the beam's irradiance, normalized to 1.

With psi = Phi kappa / (chi P_abs):  dpsi/dt = D lap(psi) + D s.  A lens of power -Phi_xx moves the focus by
dz = -Phi_xx h^2 where the beam is h above its focus, and pi w^2 / (M2 lambda) = h^2 / z_R there, so

    dz / z_R = C * G,    C = chi P_abs / (kappa M2 lambda),    G = -psi_xx * pi w^2.

G is pure geometry and time: G = 1 for the center curvature under a beam parked forever, and it does not depend on
where the element sits or on the beam's size. psi_xx is the beam-weighted mean second derivative, which is the
curvature of the beam-weighted least-squares quadratic (Stein's lemma), separately for x and y (astigmatism).

The equation is solved in Fourier space on a periodic square, exactly in time for each mode, with the beam's center
moving along the scan path. One pass over a layer from rest gives the layer's response; dividing each mode by
(1 - exp(-D k^2 T)) gives the periodic steady state of a long build; a second pass from there records G(t).

Run: python thermal_lens.py   (about 10 min; writes out/thermal_lens.json and out/thermal_lens.png)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

LAM = 1.070e-6
M2 = 1.1
F = 254.4            # mm
V_HATCH = 1250.0     # mm/s
HATCH = 0.10         # mm

# ---------------------------------------------------------------- scan paths on the plate (mm from the lens axis)


def bar_layer(bars, angle_deg, t_gap=0.0015):
    """Hatch rectangles (x0, x1, y0, y1) at `angle_deg` from x, meander, in the order given. Returns a function
    pos(t) -> (x, y, on) and the layer's scan time. Lines are grouped: the thermal model doesn't need each 0.1 mm
    line, only the right dwell, so a 'line' here stands for n_grp real lines laid one after another."""
    segs = []      # (t0, t1, xa, ya, xb, yb)
    t = 0.0
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    for (x0, x1, y0, y1) in bars:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
        # lines run along (ca, sa); they step along the normal (-sa, ca)
        half_n = abs(hx * sa) + abs(hy * ca)
        n_lines = int(2 * half_n / HATCH)
        flip = False
        for i in range(n_lines):
            off = -half_n + (i + 0.5) * HATCH
            # clip the line  p = c + off*n + u*d  to the rectangle
            lo, hi = -1e9, 1e9
            for (d, n, h) in ((ca, -sa, hx), (sa, ca, hy)):
                c0 = off * n
                if abs(d) < 1e-12:
                    if abs(c0) > h:
                        lo, hi = 1, -1
                    continue
                u1, u2 = (-h - c0) / d, (h - c0) / d
                lo, hi = max(lo, min(u1, u2)), min(hi, max(u1, u2))
            if hi - lo < 1e-6:
                continue
            pa = (cx + off * -sa + lo * ca, cy + off * ca + lo * sa)
            pb = (cx + off * -sa + hi * ca, cy + off * ca + hi * sa)
            if flip:
                pa, pb = pb, pa
            flip = not flip
            dt = (hi - lo) / V_HATCH
            segs.append((t, t + dt, pa[0], pa[1], pb[0], pb[1]))
            t += dt + t_gap
    segs = np.array(segs)
    return segs, t


def sample_path(segs, t_scan, dt):
    """Beam position every dt over the scan; `on` is 0 between vectors."""
    n = int(math.ceil(t_scan / dt))
    ts = (np.arange(n) + 0.5) * dt
    idx = np.searchsorted(segs[:, 0], ts, side="right") - 1
    idx = np.clip(idx, 0, len(segs) - 1)
    s = segs[idx]
    frac = (ts - s[:, 0]) / np.maximum(s[:, 1] - s[:, 0], 1e-12)
    on = (frac <= 1.0).astype(float)
    frac = np.clip(frac, 0, 1)
    x = s[:, 2] + frac * (s[:, 4] - s[:, 2])
    y = s[:, 3] + frac * (s[:, 5] - s[:, 3])
    return ts, x, y, on


# ---------------------------------------------------------------- the solver


def simulate(x, y, on, dt, t_idle, w, D, N=192, dx=None, sample_every=1):
    """x, y: beam center on the element (mm) every dt while scanning; then t_idle of laser off. w: local 1/e2
    radius (mm). D: diffusivity (mm2/s). Returns G_x(t), G_y(t) through the scan in the periodic steady state."""
    if dx is None:
        dx = w / 5.0
    k1 = 2 * np.pi * np.fft.fftfreq(N, d=dx)
    kx, ky = np.meshgrid(k1, k1, indexing="ij")
    k2 = kx ** 2 + ky ** 2
    E = np.exp(-D * k2 * dt)
    with np.errstate(divide="ignore", invalid="ignore"):
        phi1 = np.where(k2 > 0, (1 - E) / k2, 0.0)        # D * integral of exp(-D k2 tau) = (1 - E) / k2
    src = phi1 * np.exp(-k2 * w * w / 8)                   # the Gaussian beam's transform
    wgt_x = (kx ** 2) * np.exp(-k2 * w * w / 8) * (np.pi * w * w) / (N * dx) ** 2
    wgt_y = (ky ** 2) * np.exp(-k2 * w * w / 8) * (np.pi * w * w) / (N * dx) ** 2
    n = len(x)
    T = n * dt + t_idle
    E_idle = np.exp(-D * k2 * t_idle)

    def one_pass(psi, record):
        gx = np.zeros(n // sample_every + 1)
        gy = np.zeros_like(gx)
        j = 0
        for i in range(n):
            ex = np.exp(-1j * k1 * x[i])
            ey = np.exp(-1j * k1 * y[i])
            if record and i % sample_every == 0:
                ph = np.conj(ex)[:, None] * np.conj(ey)[None, :]
                gx[j] = np.real(np.sum(psi * wgt_x * ph))
                gy[j] = np.real(np.sum(psi * wgt_y * ph))
                j += 1
            psi *= E
            if on[i]:
                psi += src * (ex[:, None] * ey[None, :])
        psi *= E_idle
        return psi, gx[:j], gy[:j]

    psi = np.zeros((N, N), dtype=complex)
    psi, _, _ = one_pass(psi, False)                       # the response to one layer, at the layer's end
    with np.errstate(divide="ignore", invalid="ignore"):
        psi = np.where(k2 > 0, psi / (1 - np.exp(-D * k2 * T)), 0.0)    # periodic steady state at a layer boundary
    _, gx, gy = one_pass(psi.copy(), True)
    return gx, gy


def parked_check(w=2.5, D=0.52, N=192):
    """A beam parked for a long time: G at the center must come to the beam-weighted value of a parked beam."""
    dt = 0.02
    n = int(60 / dt)
    x = np.zeros(n)
    gx, gy = simulate(x, x, np.ones(n), dt, 0.0, w, D, N=N, sample_every=50)
    return float(gx[-1]), float(gy[-1])


# ---------------------------------------------------------------- the cases

# plate patterns, mm from the lens axis (the lens axis is 30 mm in front of the Ø40 bed's center)
T3_BARS = [(-52, 52, 48, 61), (-52, 52, 32, 45), (-52, 52, 16, 29)]            # flat blanks, downstream first
VERT_BARS = [(-20.5, -7.5, 26, 34), (-6.5, 6.5, 26, 34), (7.5, 20.5, 26, 34)]  # 13 x 8 upright blanks on the Ø40
COUPONS = [(-11, -1, 30.15, 40.15), (1, 11, 30.15, 40.15), (-5, 5, 18.1, 28.1)]  # three 10 mm cubes

# elements: (name, w mm, (sx, sy) pattern scale on the element, D mm2/s)
# inside the lens the beam is still about its collimated 5 mm; its center sits at (distance from that axis's
# mirror) x (scan angle). X mirror 48.5 mm and Y mirror 18.6 mm before the first surface (CAD, 499a3a4).
D_GLASS, D_FS = 0.52, 0.85      # N-BK7 1.114 / (2510 * 858); fused silica 1.38 / (2201 * 740), mm2/s
ELEMENTS = [
    ("f-theta, front element", 2.5, (48.5 / F, 18.6 / F), D_GLASS),
    ("f-theta, rear element or protective glass", 2.9, (0.42, 0.30), D_GLASS),
    ("window (z 152-157)", 1.52, (0.70, 0.63), D_FS),
    ("cover slide (z 130-131)", 1.28, (0.74, 0.69), D_FS),
]

CASES = [
    ("T3 flat bars, hatch along the bars (0 deg)", T3_BARS, 0.0, 5.6),
    ("T3 flat bars, hatch at 60 deg", T3_BARS, 60.0, 5.6),
    ("three upright bars on the tall Ø40 (hatch 23 deg)", VERT_BARS, 23.0, 7.6),
    ("three 10 mm cubes on the Ø40 (hatch 23 deg)", COUPONS, 23.0, 3.1),
]


def run(quick=False):
    out = dict(parked_G=parked_check(), cases=[])
    print("parked beam, 60 s: G_x, G_y =", out["parked_G"], flush=True)
    for cname, bars, ang, t_recoat in CASES:
        segs, t_scan = bar_layer(bars, ang)
        for ename, w, (sx, sy), D in ELEMENTS:
            v_el = V_HATCH * max(sx, sy)
            dt = min(0.004, w / (4 * v_el))
            if quick:
                dt *= 2
            ts, x, y, on = sample_path(segs, t_scan, dt)
            span = max(np.ptp(x * sx), np.ptp(y * sy)) + 12 * w
            dx = w / 4.0
            N = int(2 ** math.ceil(math.log2(span / dx)))
            N = max(N, 128)
            if N > 256:                       # keep the grid at 256: coarser cells, still 3 or more across w
                N = 256
                dx = span / N
                assert dx <= w / 2.9, (dx, w)
            every = max(1, int(0.02 / dt))
            gx, gy = simulate(x * sx, y * sy, on, dt, t_recoat, w, D, N=N, dx=dx, sample_every=every)
            # split by bar
            tt = ts[::every][:len(gx)]
            res = dict(case=cname, element=ename, w_mm=w, scale=(sx, sy), t_scan_s=t_scan, t_recoat_s=t_recoat,
                       duty=t_scan / (t_scan + t_recoat), grid=N,
                       Gx_mean=float(gx.mean()), Gx_max=float(gx.max()), Gx_min=float(gx.min()),
                       Gy_mean=float(gy.mean()), Gy_max=float(gy.max()), Gy_min=float(gy.min()),
                       t=[float(v) for v in tt[::max(1, len(tt) // 300)]],
                       Gx=[float(v) for v in gx[::max(1, len(tt) // 300)]],
                       Gy=[float(v) for v in gy[::max(1, len(tt) // 300)]])
            out["cases"].append(res)
            print(f"{cname:52s} | {ename:42s} | scan {t_scan:5.1f} s | Gx {gx.min():.3f}..{gx.max():.3f} "
                  f"(mean {gx.mean():.3f}) | Gy {gy.min():.3f}..{gy.max():.3f} (mean {gy.mean():.3f})", flush=True)
    return out


if __name__ == "__main__":
    quick = "--quick" in sys.argv
    out = run(quick)
    p = Path(__file__).with_name("out")
    p.mkdir(exist_ok=True)
    p.joinpath("thermal_lens_G.json").write_text(json.dumps(out, indent=1))
