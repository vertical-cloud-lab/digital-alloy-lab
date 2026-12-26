"""First bending modes of the scan board on its standoffs (estimate).

Method: Rayleigh-Ritz for a thin (Kirchhoff) plate with free edges, Legendre polynomials in x and y,
point supports as exact constraints (w = 0), parts as point masses. It is an estimate: the board's
stiffness (FR-4 with four copper layers) and the parts' masses are handbook values, not measured.

Check built in: a square plate on four corner points must give the textbook value
omega * a^2 * sqrt(rho*h/D) = 7.11 (Leissa, "Vibration of Plates", NASA SP-160, corner-supported square).

Run: python board_modes.py   (numpy and scipy; writes out/board_modes.json)
"""
import json
import pathlib

import numpy as np
from numpy.polynomial import legendre as L
from scipy.linalg import eigh, null_space

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[3]                      # .../scan-controller


def basis(n, s):
    """Legendre P_0..P_{n-1} and first and second derivatives at s in [-1, 1]."""
    v = np.zeros((n, len(s))); d1 = np.zeros_like(v); d2 = np.zeros_like(v)
    for k in range(n):
        c = np.zeros(k + 1); c[k] = 1.0
        v[k] = L.legval(s, c)
        d1[k] = L.legval(s, L.legder(c, 1)) if k >= 1 else 0.0
        d2[k] = L.legval(s, L.legder(c, 2)) if k >= 2 else 0.0
    return v, d1, d2


def assemble(a, b, h, E, nu, rho_area, masses=(), n=11, nq=28):
    """Stiffness and mass matrices of a free plate in a Legendre basis, and the row of basis values at a point."""
    D = E * h ** 3 / (12 * (1 - nu ** 2))
    gs, gw = L.leggauss(nq)
    px, dpx, ddpx = basis(n, gs); py, dpy, ddpy = basis(n, gs)
    jx, jy = 2.0 / a, 2.0 / b                      # d/dx = jx d/ds
    W = np.outer(gw, gw) * (a / 2) * (b / 2)

    def field(fx, fy):                             # (n*n, nq, nq)
        return np.einsum("iq,jr->ijqr", fx, fy).reshape(n * n, nq, nq)
    w = field(px, py)
    wxx = field(ddpx, py) * jx ** 2
    wyy = field(px, ddpy) * jy ** 2
    wxy = field(dpx, dpy) * jx * jy

    def gram(f, g):
        return np.einsum("aqr,bqr,qr->ab", f, g, W)
    K = D * (gram(wxx, wxx) + gram(wyy, wyy) + nu * (gram(wxx, wyy) + gram(wyy, wxx)) + 2 * (1 - nu) * gram(wxy, wxy))
    M = rho_area * gram(w, w)

    def row(x, y):
        sx = np.array([2 * x / a - 1.0]); sy = np.array([2 * y / b - 1.0])
        vx, _, _ = basis(n, sx); vy, _, _ = basis(n, sy)
        return np.outer(vx[:, 0], vy[:, 0]).reshape(-1)
    for (x, y, m) in masses:
        r = row(x, y); M = M + m * np.outer(r, r)
    return K, M, row, D


def modes(a, b, h, E, nu, rho_area, supports, masses=(), nmodes=3):
    """a, b, h in m; supports (x, y) and masses (x, y, kg) in m from the plate's corner. Frequencies in Hz."""
    K, M, row, D = assemble(a, b, h, E, nu, rho_area, masses)
    N = null_space(np.array([row(x, y) for (x, y) in supports]))
    vals = eigh(N.T @ K @ N, N.T @ M @ N, eigvals_only=True, subset_by_index=[0, nmodes - 1])
    return np.sqrt(np.clip(vals, 0, None)) / (2 * np.pi), D


def press(a, b, h, E, nu, supports, at, force):
    """Deflection in m under a point force (N) at `at`, plate held at the support points."""
    K, _, row, _ = assemble(a, b, h, E, nu, 1.0)
    N = null_space(np.array([row(x, y) for (x, y) in supports]))
    r = row(*at)
    q = np.linalg.solve(N.T @ K @ N, N.T @ r * force)
    return float(r @ (N @ q))


def main():
    out = {}
    # --- check: square plate on four corner points, nu = 0.3 -> 7.11
    a = 0.2; h = 0.002; E = 70e9; nu = 0.3; rho = 2700.0
    f, D = modes(a, a, h, E, nu, rho * h, [(0, 0), (a, 0), (0, a), (a, a)])
    lam = 2 * np.pi * f[0] * a ** 2 * np.sqrt(rho * h / D)
    out["check_corner_supported_square"] = {"lambda": round(float(lam), 3), "textbook": 7.11}
    print(f"check: corner-supported square plate lambda = {lam:.3f} (textbook 7.11)")

    # --- the board
    place = json.loads((SC / "kicad/out/placement.json").read_text())["parts"]
    pos = {p["ref"]: p for p in place}
    a, b, h, nu = 0.166, 0.100, 0.0016, 0.14
    # KiCad's x and y are used as they are (the plate has no preferred up).
    mh = [(pos[r]["x"] / 1000, pos[r]["y"] / 1000) for r in ("MH1", "MH2", "MH3", "MH4")]
    # Lumped parts (grams): estimates for typical parts of each kind, at the middle of each part's outline.
    lumps_g = {"J2": 11.0, "A1": 3.5, "J1": 2.5, "J3": 2.0, "J4": 2.5, "PS1": 2.1, "PS2": 2.1, "C1": 1.3, "L1": 1.0}
    masses = []
    for ref, g in lumps_g.items():
        x0, y0, x1, y1 = pos[ref]["bbox"]
        cx = min(max((x0 + x1) / 2, 0.5), 165.5) / 1000; cy = min(max((y0 + y1) / 2, 0.5), 99.5) / 1000
        masses.append((cx, cy, g / 1000))
    j2 = pos["J2"]["bbox"]
    jack = [(j2[0] / 1000 + 0.003, 0.0985), (j2[2] / 1000 - 0.003, 0.0985)]   # J2's two jack screws, held by the wall
    post_corner, post_center = (0.160, 0.030), (0.083, 0.050)
    setups = {"four standoffs (as designed)": mh,
              "J2 also held by the box wall": mh + jack,
              "a support post under (160, 30)": mh + [post_corner],
              "posts under (160, 30) and the center": mh + [post_corner, post_center],
              "J2 held and both posts": mh + jack + [post_corner, post_center]}
    cases = {}
    # E: FR-4 with four copper layers; small parts: everything not lumped above, spread evenly (grams)
    for label, E, small_g in (("nominal", 22e9, 9.0), ("soft and heavy", 17e9, 14.0), ("stiff and light", 26e9, 5.0)):
        rho_area = 1850 * h + (8.0 + small_g) / 1000 / (a * b)       # FR-4, about 8 g of copper, small parts
        cases[label] = {k: [round(float(x), 1) for x in modes(a, b, h, E, nu, rho_area, sup, masses)[0]]
                        for k, sup in setups.items()}
        print(label, cases[label])
    bootsel = (0.1527, 0.0120)
    d_press = {k: round(press(a, b, h, 22e9, nu, sup, bootsel, 3.0) * 1000, 3) for k, sup in setups.items()}
    print("3 N on BOOTSEL, deflection mm:", d_press)
    out["board"] = {"size_mm": [166, 100, 1.6],
                    "standoffs_mm": [[round(x * 1000, 1), round(y * 1000, 1)] for x, y in mh],
                    "lumped_parts_g": lumps_g, "first_three_modes_Hz": cases,
                    "deflection_mm_under_3N_on_BOOTSEL": d_press}
    out["sources_Hz"] = {"fans": 33, "gantry first mode": 33.7, "chiller and pump motors": 57.5,
                         "twice the motor line": 115.0}
    # response at resonance, for scale: Q = 30, 0.05 g at the first mode
    f1 = cases["nominal"]["four standoffs (as designed)"][0]
    out["at_resonance_Q30_0p05g_um"] = round(30 * 0.05 * 9.81 / (2 * np.pi * f1) ** 2 * 1e6, 1)
    print("relative deflection at resonance, Q 30, 0.05 g:", out["at_resonance_Q30_0p05g_um"], "um")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out/board_modes.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
