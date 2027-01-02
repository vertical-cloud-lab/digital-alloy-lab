#!/usr/bin/env python3
"""R02: absorptivity at 1070 nm and the AlSi10Mg / 316L process window.

Self-contained. Models: Drude estimate of flat-metal absorptivity, Eagar-Tsai moving
Gaussian source on a semi-infinite solid (constant properties), Rosenthal point source
(cross-check), King et al. normalized enthalpy (keyhole), Tang et al. lack-of-fusion criterion.
Run: python3 recompute.py
"""
import numpy as np
from functools import lru_cache

np.set_printoptions(linewidth=140)

# ------------------------------------------------------------------ 1. Drude absorptivity
def drude_absorptivity(wp_eV, gam_eV, lam_nm=1070.0, eps_inf=1.0):
    E = 1239.84 / lam_nm
    eps = eps_inf - wp_eV**2 / (E * (E + 1j * gam_eV))
    n = np.sqrt(eps)
    R = abs((n - 1) / (n + 1)) ** 2
    return 1 - R

print("== 1. Drude (free electron) flat-solid normal absorptivity at 1070 nm ==")
# Al: wp 14.7 eV, gamma 0.082 eV (Rakic 1998 Drude part); gamma raised for 200 C, As-built/alloy
for lab, gam in [("Al pure, 20 C", 0.082), ("Al at ~200 C (gamma x1.5)", 0.123),
                 ("AlSi10Mg alloy (gamma x3, Si/Mg scattering)", 0.25), ("Al near Tm (gamma x5)", 0.41)]:
    print(f"  {lab:48s} A_drude = {drude_absorptivity(14.7, gam):.3f}")
# Interband Al absorption peak at 0.8 eV (1.55 um .. 1.5 eV) adds ~+0.02 to +0.03 at 1.16 eV (literature R~0.92-0.94)
# Iron/316L: Drude with wp ~ 4-5 eV effective and large gamma is poor; use measured R ~0.63-0.70.
print("  Al measured/handbook reflectance at 1.06 um: 0.92-0.95 -> A = 0.05-0.08 (room T)")
print("  316L measured reflectance at 1.06 um: 0.60-0.70 -> A = 0.30-0.40 (room T)")

# ------------------------------------------------------------------ 2. Eagar-Tsai fields
MAT = {
    "AlSi10Mg": dict(rho=2670., cp=920., k=130., Tliq=595., T0=200., Lf=4.0e5),
    "316L":     dict(rho=7500., cp=700., k=24., Tliq=1450., T0=200., Lf=2.7e5),
}
# properties are effective at ~Tliq/2; k of AlSi10Mg as-built ~110-150; 316L ~ 20-28 at 600-1000 C

def alpha(m, kfac=1.0):
    p = MAT[m]
    return kfac * p["k"] / (p["rho"] * p["cp"])

_S = np.linspace(np.log(3e-9), np.log(2e-2), 700)   # ln t grid

def _et(x, y, z, v, sig, a, rhoc):
    """Temperature rise per watt absorbed, Eagar-Tsai (Gaussian flux, sigma = std dev), arrays broadcast on x,y,z."""
    t = np.exp(_S)
    s2 = 2 * a * t + sig**2
    # vectorize over t in chunks
    xx, yy, zz = [np.asarray(q)[..., None] for q in (x, y, z)]
    tt = t[None, :] if xx.ndim == 1 else t
    s2 = 2 * a * tt + sig**2
    f = (1 / (2 * np.pi * s2)) * np.exp(-((xx + v * tt) ** 2 + yy**2) / (2 * s2)) \
        * (1 / np.sqrt(np.pi * a * tt)) * np.exp(-zz**2 / (4 * a * tt)) * tt
    return np.trapezoid(f, _S, axis=-1) / rhoc

XG = np.linspace(-4e-3, 4e-4, 1400)
ZG = np.concatenate([np.linspace(0, 150e-6, 31), np.linspace(160e-6, 600e-6, 45)])
YG = np.concatenate([np.linspace(0, 150e-6, 31), np.linspace(160e-6, 500e-6, 35)])

@lru_cache(maxsize=None)
def fields(m, v, D1e2, kfac=1.0):
    """per-watt-absorbed profiles: gz(z), gy(y), centerline gx(x)  (max over x)."""
    p = MAT[m]
    a = alpha(m, kfac)
    rhoc = p["rho"] * p["cp"]
    sig = D1e2 / 4.0
    X = XG[:, None]
    gz = np.array([_et(XG, 0.0, z, v, sig, a, rhoc).max() for z in ZG])
    gy = np.array([_et(XG, y, 0.0, v, sig, a, rhoc).max() for y in YG])
    gx = _et(XG, 0.0, 0.0, v, sig, a, rhoc)
    return gz, gy, gx

LATENT = False   # if True, melting needs cp*dT + Lf (crude: raise the isotherm to dT + Lf/cp)

def pool(m, Pabs, v, D1e2, kfac=1.0):
    """melt pool depth, width, length (m) for absorbed power Pabs, v (m/s)."""
    p = MAT[m]
    dT = p["Tliq"] - p["T0"] + (p["Lf"] / p["cp"] if LATENT else 0.0)
    gz, gy, gx = fields(m, v, D1e2, kfac)
    thr = dT / Pabs
    def cross(g, grid):
        if g[0] < thr:
            return 0.0
        idx = np.where(g < thr)[0]
        if len(idx) == 0:
            return grid[-1]
        j = idx[0]
        return np.interp(thr, [g[j], g[j - 1]], [grid[j], grid[j - 1]])
    depth = cross(gz, ZG)
    halfw = cross(gy, YG)
    above = XG[gx >= thr]
    length = (above.max() - above.min()) if len(above) else 0.0
    return depth, 2 * halfw, length

def rosenthal(m, Pabs, v, kfac=1.0):
    """Point-source Rosenthal: max depth, max width, length behind source (m)."""
    p = MAT[m]
    a = alpha(m, kfac)
    k = p["k"] * kfac
    dT = p["Tliq"] - p["T0"]
    x = np.linspace(-6e-3, 3e-4, 3000)
    def prof(y, z):
        R = np.sqrt(x**2 + y**2 + z**2)
        return Pabs / (2 * np.pi * k * R) * np.exp(-v * (R + x) / (2 * a))
    W = D = 0
    for y in np.linspace(0, 500e-6, 200):
        if prof(y, 0).max() >= dT: W = y
    for z in np.linspace(0, 500e-6, 200):
        if prof(0, z).max() >= dT: D = z
    Lx = x[prof(0, 0) >= dT]
    return D, 2 * W, (Lx.max() - Lx.min()) if len(Lx) else 0

# ------------------------------------------------------------------ King normalized enthalpy
def king_dH(m, A, Pplate, v, D1e2, radius_def="r"):
    p = MAT[m]
    a = alpha(m)
    hs = p["cp"] * (p["Tliq"] - p["T0"])          # sensible enthalpy at melting above preheat
    sigma = D1e2 / 2 if radius_def == "r" else D1e2 / 4
    return A * Pplate / (p["rho"] * hs * np.sqrt(np.pi * a * v * sigma**3))

def king_vmin(m, A, Pplate, D1e2, thr=30.0, radius_def="r"):
    """scan speed below which normalized enthalpy exceeds thr."""
    p = MAT[m]; a = alpha(m)
    hs = p["cp"] * (p["Tliq"] - p["T0"])
    sigma = D1e2 / 2 if radius_def == "r" else D1e2 / 4
    return (A * Pplate / (thr * p["rho"] * hs)) ** 2 / (np.pi * a * sigma**3)

# ------------------------------------------------------------------ window search
VGRID = np.array([0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0])  # m/s

def best_at(m, Pset, v, A, eta, D1e2, t, thr=30.0, margin=0.8, kfac=1.0, hmin=50e-6, rd="r"):
    """Return dict for max-hatch point at (Pset, v) obeying keyhole + LOF margins, or None."""
    Pp = eta * Pset
    dH = king_dH(m, A, Pp, v, D1e2, rd)
    if dH > thr:
        return dict(ok=False, why="keyhole", dH=dH)
    D, W, L = pool(m, A * Pp, v, D1e2, kfac)
    if D <= 0 or W <= 0:
        return dict(ok=False, why="no melt", dH=dH, D=D, W=W)
    q = margin - (t / D) ** 2
    if q <= 0:
        return dict(ok=False, why="LOF depth", dH=dH, D=D, W=W)
    h = W * np.sqrt(q)
    if h < hmin:
        return dict(ok=False, why="hatch<min", dH=dH, D=D, W=W)
    # balling / instability (Plateau-Rayleigh): L/W > ~2.3 => risk
    ved = Pp / (v * h * t) / 1e9  # J/mm3 (using plate power)
    return dict(ok=True, h=h, D=D, W=W, L=L, dH=dH, ved=Pp / (v * h * t) * 1e-9, rate=v * h * t * 1e9,
                ball=L / W)

def max_rate(m, Pset, A, eta, D1e2, t, vmax=3.0, **kw):
    best = None
    for v in VGRID[VGRID <= vmax + 1e-9]:
        r = best_at(m, Pset, v, A, eta, D1e2, t, **kw)
        if r["ok"] and (best is None or r["rate"] > best["rate"]):
            best = dict(r, v=v)
    return best

def fmt(r):
    if r is None:
        return "no window"
    return (f"v={r['v']*1e3:5.0f} mm/s h={r['h']*1e6:4.0f} um D={r['D']*1e6:4.0f} W={r['W']*1e6:4.0f} "
            f"VED={r['ved']:5.1f} J/mm3 rate={r['rate']:5.2f} mm3/s dH/hs={r['dH']:4.1f}")

def min_power_for_v(m, v, A, eta, D1e2, t, **kw):
    for P in np.arange(40, 1001, 10):
        r = best_at(m, P, v, A, eta, D1e2, t, **kw)
        if r["ok"]:
            return P, r
    return None, None

def max_power_for_v(m, v, A, eta, D1e2, thr=30.0, rd="r"):
    """keyhole-limited maximum set power at speed v (analytic from King)."""
    p = MAT[m]; a = alpha(m); hs = p["cp"] * (p["Tliq"] - p["T0"])
    sigma = D1e2 / 2 if rd == "r" else D1e2 / 4
    return thr * p["rho"] * hs * np.sqrt(np.pi * a * v * sigma**3) / (A * eta)

if __name__ == "__main__":
    # ---- 2a. sanity checks against published melt pools
    print("\n== 2a. Model sanity check: Eagar-Tsai vs Rosenthal, AlSi10Mg, 75 um spot, eta=0.93 ==")
    print("  (set P W, v mm/s, A) -> ET depth/width/length um | Rosenthal depth/width/length um")
    for P, v, A in [(200, 0.5, 0.35), (300, 1.0, 0.35), (370, 1.3, 0.35), (400, 1.0, 0.35), (400, 2.0, 0.35)]:
        d, w, l = pool("AlSi10Mg", A * 0.93 * P, v, 75e-6)
        rd, rw, rl = rosenthal("AlSi10Mg", A * 0.93 * P, v)
        print(f"  {P:4d} W {v*1e3:5.0f} mm/s A={A}: ET {d*1e6:4.0f}/{w*1e6:4.0f}/{l*1e6:5.0f} | Ros {rd*1e6:4.0f}/{rw*1e6:4.0f}/{rl*1e6:5.0f}")
    print("  King dH/hs at 400 W, 75 um, A=0.35, eta 0.93: v=0.5:%.1f 1.0:%.1f 2.0:%.1f" %
          tuple(king_dH("AlSi10Mg", .35, .93 * 400, v, 75e-6) for v in (.5, 1., 2.)))
    for A in (0.25, 0.35, 0.5):
        print(f"  keyhole-onset (dH/hs=30) speed at 400 W set, A={A}: r-def {king_vmin('AlSi10Mg',A,.93*400,75e-6)*1e3:5.0f} mm/s,"
              f" D/4-def {king_vmin('AlSi10Mg',A,.93*400,75e-6,radius_def='q')*1e3:5.0f} mm/s")

    # ---- 2b. window map at baseline
    print("\n== 2b. AlSi10Mg baseline map (75 um spot, 30 um layer, A=0.35, eta=0.93, thr=30, margin 0.8) ==")
    print("  P_set  best build-rate point")
    for P in (150, 200, 250, 300, 350, 400):
        print(f"  {P:4d} W  {fmt(max_rate('AlSi10Mg', P, .35, .93, 75e-6, 30e-6))}")
    print("  Same, edge-of-criterion (margin 1.0):")
    for P in (200, 300, 400):
        print(f"  {P:4d} W  {fmt(max_rate('AlSi10Mg', P, .35, .93, 75e-6, 30e-6, margin=1.0))}")

    print("\n  Window slice at 400 W set (hatch limit by Tang, margin 0.8):")
    for v in VGRID:
        r = best_at("AlSi10Mg", 400, v, .35, .93, 75e-6, 30e-6)
        print(f"   v={v*1e3:5.0f} mm/s: " + (f"hatch<= {r['h']*1e6:4.0f} um, D={r['D']*1e6:4.0f}, W={r['W']*1e6:4.0f}, "
              f"VED@hmax={r['ved']:5.1f}, L/W={r['ball']:.1f}" if r["ok"] else f"x ({r['why']}, dH/hs={r['dH']:.1f})"))

    # ---- 3. sensitivity and min power
    print("\n== 3. Minimum set power for a window at v >= 0.5 m/s (30 um layer, 75 um spot) ==")
    cases = {
        "expected (A .35, eta .93, k x1, thr 30)": dict(A=.35, eta=.93, D=75e-6, t=30e-6, kfac=1.0, thr=30.),
        "low-absorb (A .25, eta .90)":  dict(A=.25, eta=.90, D=75e-6, t=30e-6, kfac=1.0, thr=30.),
        "high-absorb (A .50, eta .97)": dict(A=.50, eta=.97, D=75e-6, t=30e-6, kfac=1.0, thr=30.),
        "k x0.7 (powder/as-built)":     dict(A=.35, eta=.93, D=75e-6, t=30e-6, kfac=0.7, thr=30.),
        "k x1.2":                       dict(A=.35, eta=.93, D=75e-6, t=30e-6, kfac=1.2, thr=30.),
        "spot 65 um":                   dict(A=.35, eta=.93, D=65e-6, t=30e-6, kfac=1.0, thr=30.),
        "spot 90 um":                   dict(A=.35, eta=.93, D=90e-6, t=30e-6, kfac=1.0, thr=30.),
        "layer 20 um":                  dict(A=.35, eta=.93, D=75e-6, t=20e-6, kfac=1.0, thr=30.),
        "layer 40 um":                  dict(A=.35, eta=.93, D=75e-6, t=40e-6, kfac=1.0, thr=30.),
        "keyhole thr 20 (strict)":      dict(A=.35, eta=.93, D=75e-6, t=30e-6, kfac=1.0, thr=20.),
        "keyhole thr 40 (loose)":       dict(A=.35, eta=.93, D=75e-6, t=30e-6, kfac=1.0, thr=40.),
    }
    table = {}
    for name, c in cases.items():
        res = []
        for v in (0.5, 1.0, 1.5):
            P, r = min_power_for_v("AlSi10Mg", v, c["A"], c["eta"], c["D"], c["t"], thr=c["thr"], kfac=c["kfac"])
            res.append((P, r))
        table[name] = res
        s = "; ".join(f"v={v:.1f}: Pmin={P} W (h<={r['h']*1e6:.0f} um)" if P else f"v={v:.1f}: none<=1 kW"
                      for v, (P, r) in zip((0.5, 1.0, 1.5), res))
        print(f"  {name:42s} {s}")

    print("\n  Max build rate vs set power (expected / low-absorb / high-absorb):")
    for P in (200, 300, 400):
        rows = []
        for nm in ("expected (A .35, eta .93, k x1, thr 30)", "low-absorb (A .25, eta .90)", "high-absorb (A .50, eta .97)"):
            c = cases[nm]
            r = max_rate("AlSi10Mg", P, c["A"], c["eta"], c["D"], c["t"], thr=c["thr"], kfac=c["kfac"])
            rows.append(f"{r['rate']:.2f} mm3/s @ {r['v']*1e3:.0f} mm/s" if r else "none")
        print(f"   {P} W: " + " | ".join(rows))
    print("  Layer effect on max build rate at 400 W / 300 W / 200 W (expected):")
    for t in (20e-6, 30e-6, 40e-6):
        out = []
        for P in (400, 300, 200):
            r = max_rate("AlSi10Mg", P, .35, .93, 75e-6, t)
            out.append(f"{P}W: " + (f"{r['rate']:.2f} mm3/s v={r['v']*1e3:.0f} h={r['h']*1e6:.0f}" if r else "none"))
        print(f"   t={t*1e6:.0f} um: " + " ; ".join(out))


    print("\n== 3a. Window in power at fixed speed (set W): [P_min (LOF, margin .8, hatch>=50 um), P_max (King dH/hs=30)] ==")
    scen = {"expected": dict(A=.35, eta=.93, kf=1.0, lat=False),
            "pessimistic-LOF (A .25, eta .90, k x1.2, +latent)": dict(A=.25, eta=.90, kf=1.2, lat=True),
            "optimistic (A .50, eta .97)": dict(A=.50, eta=.97, kf=1.0, lat=False)}
    for nm, c in scen.items():
        LATENT = c["lat"]
        for v in (0.5, 1.0, 1.5, 2.0, 3.0):
            Pm, r = min_power_for_v("AlSi10Mg", v, c["A"], c["eta"], 75e-6, 30e-6, kfac=c["kf"])
            Px = max_power_for_v("AlSi10Mg", v, c["A"], c["eta"], 75e-6)
            print(f"  {nm:52s} v={v:.1f} m/s: Pmin={Pm} W (h<={(r['h']*1e6 if r else 0):.0f} um), Pmax={Px:.0f} W (D/4 convention: {max_power_for_v('AlSi10Mg', v, c['A'], c['eta'], 75e-6, rd='q'):.0f} W)")
    LATENT = False
    print("\n  Max build rate with speed caps (expected scenario; max over hatch at margin .8):")
    for vmax in (1.0, 2.0, 3.0):
        print(f"   v<={vmax:.0f} m/s: " + " | ".join(
            f"{P} W: " + (f"{r['rate']:.1f} mm3/s (v={r['v']*1e3:.0f}, h={r['h']*1e6:.0f})" if (r := max_rate('AlSi10Mg', P, .35, .93, 75e-6, 30e-6, vmax=vmax)) else "none")
            for P in (200, 300, 400)))
    LATENT = True
    print("  Same with latent heat + low absorption (pessimistic):")
    for vmax in (1.0, 2.0, 3.0):
        print(f"   v<={vmax:.0f} m/s: " + " | ".join(
            f"{P} W: " + (f"{r['rate']:.1f} mm3/s (v={r['v']*1e3:.0f}, h={r['h']*1e6:.0f})" if (r := max_rate('AlSi10Mg', P, .25, .90, 75e-6, 30e-6, vmax=vmax, kfac=1.2)) else "none")
            for P in (200, 300, 400)))
    LATENT = False

    # ---- starting set
    print("\n== 3b. Starting set candidates, AlSi10Mg, 30 um, 75 um spot (mid-window picks) ==")
    for P, v, h in [(200, 0.8, 60e-6), (250, 1.0, 70e-6), (300, 1.5, 80e-6), (350, 2.0, 90e-6), (400, 2.5, 120e-6)]:
        for A in (0.25, 0.35, 0.5):
            Pp = .93 * P
            D, W, L = pool("AlSi10Mg", A * Pp, v, 75e-6)
            lof = (h / W) ** 2 + (30e-6 / D) ** 2 if W > 0 and D > 0 else 9
            dH = king_dH("AlSi10Mg", A, Pp, v, 75e-6)
            print(f"  P={P} v={v*1e3:.0f} h={h*1e6:.0f}: VED={Pp/(v*h*30e-6)*1e-9:5.1f} J/mm3, A={A}: D={D*1e6:4.0f} W={W*1e6:4.0f} "
                  f"LOF idx={lof:.2f} (<1 ok) dH/hs={dH:4.1f}")
        print()

    # ---- 4. 316L
    print("== 4. 316L (75 um, 30 um layer; A_conduction .35, range .30-.45; eta .93) ==")
    for P in (150, 200, 300, 400):
        print(f"  {P:4d} W  exp  : {fmt(max_rate('316L', P, .35, .93, 75e-6, 30e-6, thr=30.))}")
    for P in (200, 300, 400):
        print(f"  {P:4d} W  A=.30: {fmt(max_rate('316L', P, .30, .90, 75e-6, 30e-6, thr=30.))}")
        print(f"  {P:4d} W  A=.45: {fmt(max_rate('316L', P, .45, .97, 75e-6, 30e-6, thr=30.))}")
    for v in (0.5, 0.8, 1.0):
        P, r = min_power_for_v("316L", v, .35, .93, 75e-6, 30e-6)
        P2, _ = min_power_for_v("316L", v, .30, .90, 75e-6, 30e-6)
        P3, _ = min_power_for_v("316L", v, .45, .97, 75e-6, 30e-6)
        print(f"  316L min set power at v={v:.1f} m/s: {P} W (h<={r['h']*1e6:.0f} um)  [A=.30: {P2} W; A=.45: {P3} W]" if P else f"  none at v={v}")
    print("  316L D/4-sigma convention keyhole speed at 400 W, A=.35: %.0f mm/s (r-def %.0f)" %
          (king_vmin('316L', .35, .93*400, 75e-6, radius_def='q')*1e3, king_vmin('316L', .35, .93*400, 75e-6)*1e3))
    print("  316L starting-set check (P=200, v=0.8, h=80): ", end="")
    D, W, L = pool("316L", .35 * .93 * 200, 0.8, 75e-6)
    print(f"D={D*1e6:.0f} W={W*1e6:.0f} LOF idx={(80e-6/W)**2+(30e-6/D)**2:.2f} VED={.93*200/(.8*80e-6*30e-6)*1e-9:.0f} J/mm3")

    # ---- keyhole vs conduction absorptivity: self-consistent A(dH/hs) rough check
    print("\n== 5. Powder/melt-pool absorptivity bookkeeping (values used; sources in result.md) ==")
    print("  AlSi10Mg: flat solid 0.06-0.10 (polished), 0.10-0.20 (as-built/oxidized); powder bed (static) 0.35-0.65;")
    print("            melt pool conduction 0.25-0.50 (use 0.35); keyhole 0.6-0.9 (0.75).")
    print("  316L:     flat solid 0.30-0.40 (polished), 0.35-0.50 (as-built); powder bed 0.55-0.75;")
    print("            conduction 0.35-0.45; keyhole 0.7-0.9.")
    print("  6061:     polished 0.06-0.10, machined/blasted 0.10-0.25, oxidized after preheat to 200C up to 0.3.")
