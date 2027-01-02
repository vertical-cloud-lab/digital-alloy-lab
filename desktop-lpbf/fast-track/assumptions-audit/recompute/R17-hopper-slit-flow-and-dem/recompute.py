"""R17: slit flow (Beverloo), arching (Rumpf cohesion + Jenike-style B_c), Bond number, JKR scaling.
All inputs are listed in INPUTS with provenance. Run: python recompute.py"""
import numpy as np
g = 9.81
# ---------------- inputs ----------------
# (name: rho_true, rho_bulk apparent [low, mid, high], d50 [low, mid, high] um)
P = {
 "AlSi10Mg": dict(rt=2670, rb=(1410, 1450, 1650), d=(35, 40, 45)),   # rb: Marinucci 2022 Table 4 (apparent 1.41-1.45, tap 1.53-1.65 g/cm3)
 "316L":     dict(rt=7900, rb=(4080, 4450, 5040), d=(25, 30, 40)),   # rb: apparent 4.08-4.45, tap 4.88-5.04 g/cm3 (search-snippet of an ASTM B212/B213 study)
}
B = 1.5e-3               # slit width, m
PHI_SLOT_LEN = (0.030, 0.057)
# ---------------- 1. Beverloo ----------------
def bev_slot(rb, B, d, C, k=1.4):          # kg/s per m of slot length
    return C*rb*np.sqrt(g)*(B-k*d)**1.5
def bev_circ(rb, D, d, C, k=1.4):          # kg/s
    return C*rb*np.sqrt(g)*(D-k*d)**2.5
print("== Beverloo rate through the slit (free flow, no cohesion), g/s")
for n, p in P.items():
    for L in PHI_SLOT_LEN:
        lo = bev_slot(p['rb'][0], B, p['d'][2]*1e-6, 0.55)*L*1e3
        hi = bev_slot(p['rb'][2], B, p['d'][0]*1e-6, 0.65)*L*1e3
        mid = bev_slot(p['rb'][1], B, p['d'][1]*1e-6, 0.60)*L*1e3
        print(f"{n:9s} L={L*1e3:.0f} mm  low/exp/high = {lo:.2f} / {mid:.2f} / {hi:.2f} g/s   ({mid/L/1e3*1e3:.0f} g/s per m)")
print("   B/d (d=D90 ~60um): %.0f ; Beverloo jam cutoff k*d = %.2f mm" % (B/60e-6, 1.4*60e-3))
# Beverloo versus Hall/Carney data (AlSi7Mg powder A, D50 63 um, Muniz-Lerma 2018, Table 2: 50 g in 33.0 s Hall, 6.1 s Carney)
rbA = 1400.   # assumed apparent density (not reported in the table I opened)
for name, D, t in (("Hall 2.5 mm", 2.5e-3, 33.0), ("Carney 5.08 mm", 5.08e-3, 6.1)):
    W = 0.050/t
    Cfit = W/(rbA*np.sqrt(g)*(D-1.4*63e-6)**2.5)
    print(f"   powder A {name}: measured {W*1e3:.2f} g/s -> Beverloo C = {Cfit:.2f} (0.58 is the usual cone value)")
# ---------------- 2. Cohesion: Bond number and arching ----------------
def F_po(gam, d):          # JKR pull-off, equal spheres, gam = surface energy per surface (LAMMPS 'cohesion'); R*=d/4
    return 3*np.pi*gam*(d/4)
def weight(rt, d): return rt*np.pi/6*d**3*g
def Bo(gam, rt, d): return F_po(gam, d)/weight(rt, d)
def sigma_t(gam, d, eps=0.45):   # Rumpf tensile strength, k=1.1
    return 1.1*(1-eps)/eps*F_po(gam, d)/d**2
def Bc(gam, rb, d, H, f=2.0):    # outlet B_c = H*sigma_c/(rb g); sigma_c ~ f*sigma_t (f=2 assumed; bounded 1.5-3 below)
    return H*f*sigma_t(gam, d)/(rb*g)
print("\n== Meier 2018 check (Ti-6Al-4V, 34 um, 0.1 mJ/m2): F_po, F/W")
print("   F_po = %.2e N (paper ~1e-8), F/W = %.1f (paper Table 1: 13)" % (F_po(1e-4, 34e-6), Bo(1e-4, 4430, 34e-6)))
print("\n== Bond number F_po/W at d50, by surface energy (mJ/m2)")
gams = [0.01e-3, 0.1e-3, 0.3e-3, 1e-3, 3e-3]
for n, p in P.items():
    print(n, "  d=%d um:" % p['d'][1], "  ".join("%.2g mJ/m2 -> Bo %.0f" % (gm*1e3, Bo(gm, p['rt'], p['d'][1]*1e-6)) for gm in gams))
print("\n== critical outlet B_c (mm) = H*sigma_c/(rho_b g); slot H=1.0-2.0 (plane flow), cone H=2.0-2.5 (assumed Jenike-chart range, unverified)")
for n, p in P.items():
    for gm in (0.03e-3, 0.1e-3, 0.3e-3, 1e-3):
        d = p['d'][1]*1e-6; rb = p['rb'][1]
        s = (Bc(gm, rb, d, 1.0, 1.5)*1e3, Bc(gm, rb, d, 1.5, 2.0)*1e3, Bc(gm, rb, d, 2.0, 3.0)*1e3)
        c = (Bc(gm, rb, d, 2.0, 1.5)*1e3, Bc(gm, rb, d, 2.25, 2.0)*1e3, Bc(gm, rb, d, 2.5, 3.0)*1e3)
        print(f"{n:9s} gamma={gm*1e3:5.2f} mJ/m2: slot B_c {s[0]:.2f}/{s[1]:.2f}/{s[2]:.2f}   cone(Hall 2.5, Carney 5) B_c {c[0]:.2f}/{c[1]:.2f}/{c[2]:.2f}")
# gamma that makes the cone B_c equal Hall (2.5 mm) and Carney (5 mm) for AlSi10Mg
print("\n== implied gamma (mJ/m2) from AlSi10Mg no-flow in Hall (B_c>2.5 mm) and Carney (B_c>5.08 mm), cone H*f = 4.5 (range 3..7.5)")
p = P["AlSi10Mg"]; d = p['d'][1]*1e-6; rb = p['rb'][1]
for tag, Bcrit in (("Hall", 2.5e-3), ("Carney", 5.08e-3)):
    out = []
    for Hf in (3.0, 4.5, 7.5):
        # B_c = Hf*sigma_t/(rb g) ; sigma_t linear in gamma
        s1 = sigma_t(1e-3, d)           # per 1 mJ/m2
        gam = Bcrit*rb*g/(Hf*s1)*1e-3
        out.append(gam*1e3)
    print(f"   {tag}: gamma >= {out[0]:.3f} / {out[1]:.3f} / {out[2]:.3f} mJ/m2 (Hf=3 / 4.5 / 7.5)")
# slot at those gammas
print("   slot (Hf=3 H=1.5,f=2) B_c at gamma = 0.1, 0.3, 1 mJ/m2 for AlSi10Mg d=40: %s mm" %
      ", ".join("%.2f" % (Bc(x*1e-3, rb, d, 1.5)*1e3) for x in (0.1, 0.3, 1.0)))
# gamma at which slot B_c = 1.5 mm (arch threshold), both powders
print("\n== gamma (mJ/m2) at which the 1.5 mm slot just arches (slot H*f=3; 1.5..6)")
for n, p in P.items():
    d = p['d'][1]*1e-6; rb = p['rb'][1]; s1 = sigma_t(1e-3, d)
    print(f"   {n:9s} d={d*1e6:.0f} um: " + " / ".join("%.3f" % (B*rb*g/(Hf*s1)) for Hf in (1.5, 3.0, 6.0)))

# upper bound from a powder that flowed: AlSi7Mg powder A (D50 63 um, rho_b 1400 assumed) flowed in Hall (2.5 mm) and Carney (5.08 mm)
print("\n== upper bound on gamma from powder A flowing in Hall (B_c<2.5 mm), d=63 um")
s1 = sigma_t(1e-3, 63e-6)
print("   gamma <= " + " / ".join("%.3f" % (2.5e-3*1400*g/(Hf*s1)*1e-3*1e3) for Hf in (3.0, 4.5, 7.5)) + " mJ/m2 (Hf=3 / 4.5 / 7.5)")
# ---------------- 3. JKR with softened E ----------------
def jkr_contact(E, nu, R, gam):
    Es = E/(2*(1-nu**2)); Rs = R/2; W = 2*gam; K = 4*Es/3
    a0 = (6*np.pi*W*Rs**2/K)**(1/3)
    ac = (Rs/K*(1.5*np.pi*W*Rs))**(1/3)
    dlt = lambda a: a**2/Rs - (2/3)*np.sqrt(6*np.pi*W*a/K)  # JKR overlap
    return a0, dlt(ac), 3*np.pi*gam*Rs
print("\n== JKR contact: pull-off force, contact radius and overlap at pull-off vs modulus (R=20 um particle, gamma=1 mJ/m2)")
for n, E, nu in (("AlSi10Mg real", 70e9, 0.33), ("316L real", 193e9, 0.30), ("soft 5 MPa", 5e6, 0.3), ("soft 1 MPa", 1e6, 0.3)):
    a0, dc, f = jkr_contact(E, nu, 20e-6, 1e-3)
    print(f"   {n:14s} E={E:.1e}: F_po={f:.2e} N, a0={a0*1e9:.0f} nm, overlap at pull-off={dc*1e9:.1f} nm  ({dc/20e-6*100:.3f}% of R)")
print("   Hertz contact time ~ E^(-2/5): softening 200 GPa -> 2 MPa lengthens it by %.0fx; overlap at fixed force ~E^(-2/3): %.0fx" % (1e5**0.4, 1e5**(2/3)))
# Tabor parameter (z0 = 0.3 nm)
for n, E, nu in (("316L real", 193e9, .30), ("soft 1 MPa", 1e6, .3)):
    Es = E/(2*(1-nu**2)); R = 10e-6; W = 2e-3
    print(f"   Tabor mu_T {n}: {(R*W**2/(Es**2*(0.3e-9)**3))**(1/3):.3g}")
# overlap under hydrostatic load: force on contact ~ rho_b g H d^2 * 3 (chain amplification assumption)
print("\n== Hertz overlap of soft contacts under bed weight (d=40 um, H=20 mm column; contact force = 3*rho_b*g*H*d^2)")
for E in (1e6, 5e6):
    Es = E/(2*(1-0.3**2)); R = 10e-6
    F = 3*1450*g*0.02*(40e-6)**2
    dl = (9*F**2/(16*Es**2*R))**(1/3)
    print(f"   E={E:.0e}: F={F:.1e} N, overlap {dl*1e9:.0f} nm = {dl/20e-6*100:.2f}% of radius")
# size scaling: keep Bo with enlarged particles
print("\n== keeping Bo with enlarged particles: gamma_sim = gamma_real*(d_sim/d_real)^2 (rho fixed)")
for s in (1, 2, 3):
    print(f"   d x{s}: gamma_sim = {s**2} x gamma_real; Bo check (AlSi10Mg 40um real, 0.3 mJ/m2): {Bo(0.3e-3*s**2, 2670, 40e-6*s):.1f}")
# ---------------- 4. Vibrator off ----------------
print("\n== stop when vibrator stops? compare gamma_threshold (arch) with plausible range 0.1-1 mJ/m2")
print("   arch if gamma > threshold above. See result.md for the reading.")
