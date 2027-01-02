#!/usr/bin/env python3
"""R08 cross-flow: jet decay over the bed, spatter-removal need, powder-lift threshold, window.
Self-contained; numpy/scipy only. Prints every number used in result.md."""
import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import brentq

# ---------------- gas properties: argon, 85.6 kPa, 293 K ----------------
P, T, Rg, M = 85.6e3, 293.15, 8.314462, 39.948e-3
rho = P * M / (Rg * T)
mu = 2.125e-5 * (T / 293.15) ** 0.72 * 1.0   # argon ~2.2e-5 Pa s at 20 C (Sutherland/NIST); pressure independent
mu = 2.22e-5
nu = mu / rho
W, b = 0.120, 0.004            # slot width, height (m)
A = W * b
XG, XP = 0.007, 0.058          # plate leading / trailing edge from nozzle exit (m)
print(f"rho_Ar={rho:.3f} kg/m3  mu={mu:.3e}  nu={nu:.3e} m2/s")

# ---------------- Q1: exit velocity, flow-convention bounds ----------------
Q0 = 86.0
conv = {"actual (85.6 kPa, 20 C)": 1.0,
        "SLPM 20 C, 101.325 kPa": 101.325 / 85.6,
        "SLPM 0 C, 101.325 kPa": 101.325 / 85.6 * 293.15 / 273.15}
for k, f in conv.items():
    Qa = Q0 * f
    print(f"Q conv {k}: actual {Qa:.1f} L/min, U0 = {Qa/6e4/A:.2f} m/s, Re_b = {Qa/6e4/A*b/nu:.0f}, Re_Dh = {Qa/6e4/A*2*b*W/(b+W)*1/nu:.0f}")
U0 = Q0 / 6e4 / A
Qs = 45e-3  # small bed
print("small bed 45x4 mm at same velocity needs L/min =", U0 * 0.045 * 0.004 * 6e4)

# ---------------- laminar wall-jet parabolic march ----------------
def march(U0, dx=5e-5, dy=4e-5, Y=0.05, xmax=XP, nout=None):
    """2D boundary-layer eqs, wall at y=0, open top. Returns x array, u* (m/s), and u(y) at saved x."""
    N = int(Y / dy)
    y = np.arange(N + 1) * dy
    u = np.where(y < b, U0, 0.0)
    u = U0 * 0.5 * (1 - np.tanh((y - b) / 1e-4))
    u[0] = 0
    floor = 2e-3 * U0
    v = np.zeros(N + 1)
    nst = int(round(xmax / dx))
    xs, us = [], []
    prof = {}
    save = {round(XG, 4), round(0.03, 4), round(XP, 4), round(0.0325, 4)}
    dudx = np.zeros(N + 1)
    for n in range(1, nst + 1):
        # v from continuity, lagged du/dx
        v[1:] = -np.cumsum(0.5 * (dudx[1:] + dudx[:-1])) * dy
        uc = np.maximum(u, floor)
        a = uc / dx
        lo = -v / (2 * dy) - nu / dy**2
        up = v / (2 * dy) - nu / dy**2
        di = a + 2 * nu / dy**2
        ab = np.zeros((3, N + 1))
        ab[1] = di
        ab[0, 1:] = up[:-1]
        ab[2, :-1] = lo[1:]
        rhs = a * u
        ab[1, 0] = 1; ab[0, 1] = 0; rhs[0] = 0
        ab[1, N] = 1; ab[2, N - 1] = 0; rhs[N] = 0
        un = solve_banded((1, 1), ab, rhs)
        dudx = (un - u) / dx
        u = un
        x = n * dx
        tw = nu * (-3 * u[0] + 4 * u[1] - u[2]) / (2 * dy)
        xs.append(x); us.append(np.sqrt(max(tw, 0)))
        if round(x, 4) in save:
            prof[round(x, 4)] = u.copy()
    return np.array(xs), np.array(us), y, prof

def lam_results(U0):
    xs, us, y, prof = march(U0)
    out = {}
    for xe in (XG, 0.0325, XP):
        u = prof[round(xe, 4)]
        i = np.argmin(abs(xs - xe))
        m = (y >= 1e-3) & (y <= 2e-3)
        out[xe] = dict(ustar=us[i], Um=u.max(), U12=u[m].mean(), U1=np.interp(1e-3, y, u), U2=np.interp(2e-3, y, u),
                       ym=y[np.argmax(u)], yhalf=y[np.where(u > 0.5 * u.max())[0].max()])
    return out, xs, us

# sanity check of the march against Blasius at the start (flat plate, 332/sqrt(Re_x)) at small x
xs, us, y, _ = march(3.0, xmax=0.003)
xc = 0.002; i = np.argmin(abs(xs - xc))
bl = 3.0 * np.sqrt(0.332 / np.sqrt(3.0 * xc / nu))
print(f"check march vs Blasius at x=2 mm, U=3: u* march {us[i]:.4f}  Blasius {bl:.4f}")

# ---------------- turbulent correlations ----------------
def turb(U0, x, L0=0.0, kfree=3.5):
    """Mean speed model for a turbulent wall jet (Um=U0*min(1,kfree*sqrt(b/x))) and u* from
    flat-plate BL in the core / 1/7-power wall-jet BL beyond. L0 = run-up of nozzle-floor BL inside the
    nozzle (m). kfree 3.5 (wall jet, Verhoff/Launder-Rodi) or 2.4 (free plane jet-like, faster decay)."""
    Um = U0 * min(1.0, kfree * np.sqrt(b / x))
    yh = b + 0.073 * x
    ym = 0.16 * yh
    if Um >= U0 * 0.999:   # potential core: flat-plate BL started at -L0
        xe = x + L0
        Re = U0 * xe / nu
        cf = 0.0576 * Re ** -0.2
        us = U0 * np.sqrt(cf / 2)
    else:
        Re = Um * ym / nu
        tw_over = 0.0225 * Um**2 * Re ** -0.25   # tau_w/rho, 1/7-power profile
        us = np.sqrt(tw_over)
        # do not let it fall below the core-end value scaled -- fine
    yy = np.linspace(1e-3, 2e-3, 51)
    prof = np.where(yy < ym, (yy / ym) ** (1 / 7), np.exp(-np.log(2) * ((yy - ym) / (yh - ym)) ** 2)) * Um
    return dict(Um=Um, ustar=us, U12=prof.mean())

# ---------------- Q2: removal requirement, literature ----------------
print("\nQ2 literature (see result.md for sources): removal need 0.5 (CFD optimum, IN718) / 2.0 (pores eliminated, AlSi10Mg) / "
      "3.5 m/s (upper bound before bed pickup, Anwar & Pham)")

# ---------------- Q3: entrainment threshold, Shao & Lu 2000 ----------------
def ustar_t(d, rp, gam, AN=0.0123):
    return np.sqrt(AN * ((rp - rho) / rho * 9.81 * d + gam / (rho * d)))
print("\nu*_t (m/s) Shao-Lu: AN=0.0123, gamma in {0, 1.65e-4, 3e-4} N/m")
ds = np.array([20, 30, 45, 63]) * 1e-6
thr = {}
for name, rp in (("AlSi10Mg 2670", 2670.), ("316L 7900", 7900.)):
    for g in (0.0, 1.65e-4, 3e-4):
        v = [ustar_t(d, rp, g) for d in ds]
        dd = np.linspace(20e-6, 63e-6, 200)
        mn = min(ustar_t(d, rp, g) for d in dd)
        thr[(name, g)] = mn
        print(f"{name:14s} gam={g:.2e}: " + "  ".join(f"d={d*1e6:.0f}um {x:.3f}" for d, x in zip(ds, v)) + f"  | min over 20-63 um {mn:.3f}")
# Bagnold A=0.1 for reference
print("Bagnold A=0.1, 30 um Al:", 0.1 * np.sqrt((2670 - rho) / rho * 9.81 * 30e-6))

# ---------------- evaluate jets at 86 L/min ----------------
print("\n--- laminar march (no turbulence, BL starts at nozzle exit) ---")
res, xs, us = lam_results(U0)
for xe, r in res.items():
    print(f"x={xe*1e3:5.1f} mm: u*={r['ustar']:.3f}  Um={r['Um']:.2f}  U(1mm)={r['U1']:.2f} U(2mm)={r['U2']:.2f} mean1-2={r['U12']:.2f} y_m={r['ym']*1e3:.2f} mm y_half={r['yhalf']*1e3:.2f} mm")
imax = np.argmax(us[(xs >= XG)]); print(f"max u* on plate {us[xs>=XG].max():.3f} at x={xs[xs>=XG][imax]*1e3:.1f} mm")
# laminar bounds with nozzle run-up L0 (flat-plate scaling)
for L0 in (0, 0.03, 0.1):
    Re = U0 * (XG + L0) / nu
    print(f"laminar flat-plate u* at x=7 mm with L0={L0*1e3:.0f} mm: {U0*np.sqrt(0.332/np.sqrt(Re)):.3f}")
print("\n--- turbulent model ---")
for kf in (3.5, 2.4):
    for L0 in (0.0, 0.05):
        for xe in (XG, 0.0325, XP):
            t = turb(U0, xe, L0, kf)
            print(f"k={kf} L0={L0*1e3:.0f}mm x={xe*1e3:5.1f}: Um={t['Um']:.2f} U1-2={t['U12']:.2f} u*={t['ustar']:.3f}")

# ---------------- Q4: window vs flow rate ----------------
def lam_fun(Q):                       # Q = actual L/min
    U = Q / 6e4 / A
    r, _, _ = lam_results(U)
    return r
Uneed = {"low 0.5": 0.5, "expected 2.0": 2.0, "high 3.5": 3.5}
def Q_for_speed(model, Uv, where):
    """actual L/min giving mean 1-2 mm speed Uv at x=where"""
    if model == "lam":
        f = lambda Q: lam_fun(Q)[where]["U12"] - Uv
    else:
        kf, L0 = model
        f = lambda Q: turb(Q / 6e4 / A, where, L0, kf)["U12"] - Uv
    return brentq(f, 2, 400, xtol=0.05)
def Q_for_ustar(model, ut):
    """actual L/min at which max u* over the plate reaches ut (worst place is the leading edge x=7 mm)"""
    if model == "lam":
        f = lambda Q: lam_fun(Q)[XG]["ustar"] - ut
    else:
        kf, L0 = model
        f = lambda Q: turb(Q / 6e4 / A, XG, L0, kf)["ustar"] - ut
    return brentq(f, 2, 600, xtol=0.05)

models = {"laminar march": "lam", "turb wall jet, L0=0": (3.5, 0.0), "turb wall jet, L0=50mm": (3.5, 0.05),
          "turb free-jet decay, L0=0": (2.4, 0.0)}
print("\n--- Q needed for U(1-2 mm) at the plate's trailing edge (x=58) to reach the removal need ---")
Qneed = {}
for mn, m in models.items():
    for un, uv in Uneed.items():
        Qneed[(mn, un)] = Q_for_speed(m, uv, XP)
    print(f"{mn:28s}: " + "  ".join(f"{un}: {Qneed[(mn,un)]:.1f} L/min" for un in Uneed))
print("--- same, but at the plate's leading edge (x=7) ---")
for mn, m in models.items():
    print(f"{mn:28s}: " + "  ".join(f"{un}: {Q_for_speed(m, uv, XG):.1f}" for un, uv in Uneed.items()))
print("--- Q at which the leading-edge u* reaches the lift threshold ---")
Qlift = {}
for mn, m in models.items():
    for (pn, g), ut in thr.items():
        if g == 0.0: continue
        Qlift[(mn, pn, g)] = Q_for_ustar(m, ut)
    print(f"{mn:28s}: " + "  ".join(f"{pn.split()[0]} g={g:.2e}: {Qlift[(mn,pn,g)]:.1f}" for (m2, pn, g) in Qlift if m2 == mn))
print("--- zero-cohesion (weight only) threshold, lower bound ---")
for mn, m in models.items():
    print(mn, {pn.split()[0]: round(Q_for_ustar(m, thr[(pn, 0.0)]), 1) for pn in ("AlSi10Mg 2670", "316L 7900")})

# free-stream speed equivalents at 86 L/min
print("\nfree-stream (Um at the plate's leading edge = U0 in core) needed to lift, i.e. U0 at u*=u*_t:")
for mn, m in models.items():
    for pn in ("AlSi10Mg 2670", "316L 7900"):
        Q = Q_for_ustar(m, thr[(pn, 1.65e-4)])
        print(f"  {mn:28s} {pn.split()[0]:9s} U0={Q/6e4/A:.2f} m/s")
# ratio u*/U0 at the leading edge, laminar vs turbulent
print("u*/U0 at x=7:", res[XG]['ustar'] / U0, turb(U0, XG)['ustar'] / U0, turb(U0, XG, 0.05)['ustar'] / U0)

# ---------------- argon use ----------------
print("\nArgon use at 86 L/min actual:", 86 * 60 / 1000, "m3/h actual;  standard (20C,1atm):", 86 * 60 / 1000 * 85.6 / 101.325, "m3/h")
for Q in (20, 30, 40, 60, 86):
    print(f"Q={Q} L/min actual: U0={Q/6e4/A:.2f} m/s; laminar trailing-edge U1-2={lam_fun(Q)[XP]['U12']:.2f}; leading-edge u*={lam_fun(Q)[XG]['ustar']:.3f}; turb(L0=0) u*={turb(Q/6e4/A,XG)['ustar']:.3f}")
