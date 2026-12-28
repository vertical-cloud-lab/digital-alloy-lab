"""FT-1 audit, Dec 26 (3/8): melt-pool size, lack of fusion and keyholing at the planned AlSi10Mg settings.

Written cold for the audit: its own Eagar-Tsai integral (a Gaussian source moving on a half-space), checked against
Rosenthal's point source, and nothing imported from the design's scripts.

    T - T0 = 2 A P / (pi rho c sqrt(4 pi a)) * Int_0^inf du / (2 a u^2 + s^2)
             * exp(-((x + v u^2)^2 + y^2) / (4 a u^2 + 2 s^2) - z^2 / (4 a u^2)),      u = sqrt(time), s = w0 / 2

Width is read on the surface, depth on the center plane. Latent heat is bracketed: the pool edge is taken at the
melting point (no latent heat, an upper bound on the pool) and at T_m + L_f / c (all the latent heat charged at the
edge, a lower bound).

Run: python melt.py   (about 1 min; writes out/melt.json)
"""
import json
import math
from pathlib import Path

import numpy as np

LAM, F, M2 = 1.070e-6, 0.2544, 1.1
W0 = M2 * LAM * F / (math.pi * 2.5e-3)          # 38.1 um, 5 mm collimated beam
ZR = math.pi * W0 ** 2 / (M2 * LAM)

# AlSi10Mg. Two property sets bracket the solid near its melting point.
PROPS = dict(
    tang=dict(k=110.0, c=915.0, rho=2670.0, Tm=849.0, Lf=3.9e5),      # the set the design uses (Tang's thesis)
    hot=dict(k=150.0, c=1000.0, rho=2600.0, Tm=849.0, Lf=3.9e5),      # a hotter-solid set (higher k and c)
)


def field(P, v, w0, A, pr, xs, ys, zs, u_max=None):
    """Temperature rise on the grid xs (along the scan), ys, zs (m). Returns an array [len(xs), len(ys), len(zs)].
    u = sqrt(time); u_max defaults to a reach set by the grid's length and the spot."""
    a = pr["k"] / (pr["rho"] * pr["c"])
    s2 = (w0 / 2) ** 2
    # u-grid: dense near zero (short times set the peak), reaching far enough for the trailing pool
    if u_max is None:
        u_max = math.sqrt(40 * (xs.max() - xs.min()) / v + 4 * w0 ** 2 / a)
    q = np.linspace(0, 1, 900)
    u = u_max * q ** 3
    du = np.gradient(u)
    pref = 2 * A * P / (math.pi * pr["rho"] * pr["c"] * math.sqrt(4 * math.pi * a))
    T = np.zeros((len(xs), len(ys), len(zs)))
    for ui, dui in zip(u[1:], du[1:]):
        den = 4 * a * ui * ui + 2 * s2
        gx = np.exp(-((xs + v * ui * ui) ** 2) / den)
        gy = np.exp(-(ys ** 2) / den)
        gz = np.exp(-(zs ** 2) / (4 * a * ui * ui))
        T += (dui / (2 * a * ui * ui + s2)) * gx[:, None, None] * gy[None, :, None] * gz[None, None, :]
    return pref * T


def pool(P, v, w0, A, T0, pr, latent=False):
    """Melt-pool width and depth (m), and length."""
    dT = pr["Tm"] - T0 + (pr["Lf"] / pr["c"] if latent else 0.0)
    xs = np.linspace(-1.2e-3, 0.25e-3, 580)
    ys = np.linspace(0, 0.30e-3, 121)
    zs = np.linspace(0, 0.30e-3, 121)
    Ts = field(P, v, w0, A, pr, xs, ys, np.array([0.0]))[:, :, 0]       # surface
    Tc = field(P, v, w0, A, pr, xs, np.array([0.0]), zs)[:, 0, :]       # center plane
    prof_y = Ts.max(axis=0)
    prof_z = Tc.max(axis=0)

    def cross(prof, grid):
        if prof[0] < dT:
            return 0.0
        i = np.argmax(prof < dT)
        if i == 0:
            return grid[-1]
        # linear interpolation between i-1 and i
        return grid[i - 1] + (prof[i - 1] - dT) / (prof[i - 1] - prof[i]) * (grid[i] - grid[i - 1])

    molten = xs[Ts[:, 0] >= dT]
    L = (molten.max() - molten.min()) if len(molten) else 0.0
    return 2 * cross(prof_y, ys), cross(prof_z, zs), L, float(Ts.max())


def rosenthal_check():
    """Point source at rest on a half-space: T = A P / (2 pi k r). The integral must give it for a tiny spot."""
    pr = PROPS["tang"]
    r = 100e-6
    T = field(100.0, 1e-9, 1e-7, 1.0, pr, np.array([r]), np.array([0.0]), np.array([0.0]), u_max=10.0)[0, 0, 0]
    return float(T), 100.0 / (2 * math.pi * pr["k"] * r)


def king(P, v, w0, A, pr):
    """King et al. 2014's normalized enthalpy, with sigma = w0 / 2."""
    a = pr["k"] / (pr["rho"] * pr["c"])
    hs = pr["rho"] * pr["c"] * pr["Tm"]
    return A * P / (hs * math.sqrt(math.pi * a * v * (w0 / 2) ** 3))


def tang(W, D, hatch, layer):
    """Tang et al. 2017: full melting needs (h / W)^2 + (t / D)^2 <= 1."""
    if W <= 0 or D <= 0:
        return float("inf")
    return (hatch / W) ** 2 + (layer / D) ** 2


def main():
    out = dict(w0_um=W0 * 1e6, zR_mm=ZR * 1e3, rosenthal_check=rosenthal_check(), rows=[])
    print("Rosenthal check (integral, exact):", out["rosenthal_check"])
    v, hatch, layer = 1.25, 100e-6, 30e-6
    cases = [
        ("as planned: 255 W at the plate, in focus, plate 200 C", 255.0, 0.0, 473.0),
        ("244 W at the plate (best optics), in focus, 200 C", 244.0, 0.0, 473.0),
        ("221 W at the plate (uncoated slide, lens at 96 %), in focus, 200 C", 221.0, 0.0, 473.0),
        ("221 W, focus 1 z_R off, 200 C", 221.0, 1.0, 473.0),
        ("221 W, focus 2 z_R off, 200 C", 221.0, 2.0, 473.0),
        ("244 W, focus 1 z_R off, 200 C", 244.0, 1.0, 473.0),
        ("221 W, in focus, cold plate 25 C", 221.0, 0.0, 298.0),
        ("221 W, focus 1 z_R off, cold plate 25 C", 221.0, 1.0, 298.0),
        ("244 W, in focus, 290 C (top of an upright bar)", 244.0, 0.0, 563.0),
        ("contour: 150 W x 0.87 at the plate, 0.8 m/s, in focus, 200 C", 130.0, 0.0, 473.0),
    ]
    for name, P, nz, T0 in cases:
        w = W0 * math.sqrt(1 + nz ** 2)
        vv = 0.8 if name.startswith("contour") else v
        for pname, pr in PROPS.items():
            for A in (0.20, 0.30, 0.40):
                row = dict(case=name, props=pname, A=A, P=P, v=vv, spot_um=2e6 * w, T0=T0)
                for lat in (False, True):
                    W, D, L, Tpk = pool(P, vv, w, A, T0, pr, latent=lat)
                    tag = "lat" if lat else "nolat"
                    row[f"W_{tag}_um"], row[f"D_{tag}_um"], row[f"L_{tag}_um"] = W * 1e6, D * 1e6, L * 1e6
                    row[f"tang_{tag}"] = tang(W, D, hatch, layer)
                    row[f"tang60_{tag}"] = tang(W, D, hatch, 2 * layer)
                    row[f"area_{tag}_um2"] = math.pi * W * D / 4 * 1e12
                row["king"] = king(P, vv, w, A, pr)
                row["peak_MW_cm2"] = 2 * P / (math.pi * (w * 100) ** 2) / 1e6
                out["rows"].append(row)
                print(f"{name[:58]:58s} {pname:5s} A {A:.2f} | no latent: W {row['W_nolat_um']:5.0f} D {row['D_nolat_um']:5.0f} "
                      f"Tang {row['tang_nolat']:.2f} | latent: W {row['W_lat_um']:5.0f} D {row['D_lat_um']:5.0f} "
                      f"Tang {row['tang_lat']:.2f} | King {row['king']:.1f}", flush=True)
    Path(__file__).with_name("out").mkdir(exist_ok=True)
    Path(__file__).with_name("out").joinpath("melt.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
