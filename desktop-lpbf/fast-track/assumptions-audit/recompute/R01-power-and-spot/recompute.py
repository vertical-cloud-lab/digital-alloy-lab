"""R01: power and spot at the plate. Self-contained; prints every number used in result.md."""
import numpy as np

lam = 1.07e-3          # mm
n = 1.4496             # fused silica at 1064-1070 nm (Corning 7980: 1.449633 at 1064 nm)
f = 254.4              # mm
D_in = 5.0             # mm 1/e^2
P = 400.0

def fres(n):
    R = ((n-1)/(n+1))**2
    return R
R_unc = fres(n)
def plate_T(Rs, alpha_cm, t_mm):
    """incoherent multiple reflection, two surfaces of reflectance Rs, bulk absorption alpha (1/cm)"""
    a = np.exp(-alpha_cm*t_mm/10)
    return (1-Rs)**2*a/(1-Rs**2*a**2)

print("== 1. Power ==")
print("uncoated surface R = %.4f; uncoated plate T (no absorption) = %.4f" % (R_unc, plate_T(R_unc,0,5)))
# element transmissions: (low, expected, high)
el = {
 "collimator (set power taken at laser output; fiber-to-collimator loss)": (0.98, 0.995, 1.00),
 "galvo mirror 1 (R)": (0.97, 0.985, 0.995),
 "galvo mirror 2 (R)": (0.97, 0.985, 0.995),
 "f-theta (datasheet >96 %)": (0.94, 0.96, 0.98),
 "window (NIR II BBAR, R/surface 0.5/0.25/0.1 %)": (plate_T(0.005,2e-5,5), plate_T(0.0025,2e-5,5), plate_T(0.001,2e-5,5)),
 "slide clean, uncoated": (plate_T(R_unc,2e-5,1),)*3,
 "slide clean, AR coated (R 0.5/0.25/0.1 %)": (plate_T(0.005,2e-5,1), plate_T(0.0025,2e-5,1), plate_T(0.001,2e-5,1)),
}
for k,v in el.items(): print("%-72s %s" % (k, " / ".join("%.4f"%x for x in v)))
base = [el[k] for k in list(el)[:5]]
slide_clean = el["slide clean, uncoated"]
soot = (0.70, 0.90, 0.97)   # extra transmission of the soot film (low, expected, high)
def chain(i, slide, sootT=1.0):
    t = 1.0
    for e in base: t *= e[i]
    return t*slide[i]*(sootT if np.isscalar(sootT) else sootT[i])
cases = {}
for name, sl, st in [("clean, uncoated slide", slide_clean, 1.0),
                     ("clean, AR-coated slide", el["slide clean, AR coated (R 0.5/0.25/0.1 %)"], 1.0),
                     ("sooted, uncoated slide", slide_clean, soot)]:
    tr = [chain(i, sl, st) for i in range(3)]
    cases[name] = tr
    print("%-26s T = %s  -> W at plate = %s" % (name, " / ".join("%.3f"%x for x in tr), " / ".join("%.0f"%(P*x) for x in tr)))
# sooted bounds: low = all low, 30 % soot loss; high = all high, 3 % soot loss
print("window+slide only (clean uncoated): %.3f ; optics upstream of window: %.3f" %
      (np.prod([e[1] for e in base[:4]]), np.prod([e[1] for e in base[:4]])))
print("ghost: uncoated slide reflects %.1f W of 400 W back toward the lens" % (P*R_unc))

print("\n== 2. Spot and depth of focus ==")
def spot(M2, Din, f=f):
    w_in = Din/2
    w0 = M2*lam*f/(np.pi*w_in)
    zR = np.pi*w0**2/(M2*lam)
    return 2*w0, zR
for lab, M2, Din in [("best (M2 1.05, D 5.25)", 1.05, 5.25), ("expected (M2 1.05, D 5.0)", 1.05, 5.0),
                     ("max-spec (M2 1.10, D 5.0)", 1.10, 5.0), ("worn (M2 1.3, D 4.75)", 1.3, 4.75)]:
    d, zR = spot(M2, Din)
    z5 = zR*np.sqrt(1.05**2-1); z10 = zR*np.sqrt(1.10**2-1)
    print("%-28s d0 = %.1f um, zR = %.2f mm, +5%% at +-%.2f mm, +10%% at +-%.2f mm" % (lab, d*1e3, zR, z5, z10))
d0, zR0 = spot(1.1, 5.0)
print("half-angle divergence (M2 1.1): %.5f rad" % (1.1*lam/(np.pi*d0/2)))
print("same lens at its 20 mm design beam: d0 = %.1f um, zR = %.3f mm, +5%% at +-%.3f mm" %
      (spot(1.1,20)[0]*1e3, spot(1.1,20)[1], spot(1.1,20)[1]*np.sqrt(1.05**2-1)))
# field geometry
rmax = np.hypot(61,52); rmin = 16
for r in (rmin, rmax):
    th = r/f
    print("field radius %.1f mm: scan angle %.2f deg, footprint elongation 1/cos = %.3f (radial spot %.1f um at M2 1.1)" %
          (r, np.degrees(th), 1/np.cos(th), d0*1e3/np.cos(th)))
print("lateral error per 0.1 mm plate height error at r=%.0f mm: %.1f um" % (rmax, 100*rmax/f))
z5 = zR0*np.sqrt(1.05**2-1); z10 = zR0*np.sqrt(1.10**2-1)
# field curvature bound: lens keeps focus within a fraction of its own design DOF (unknown); scale
dz_design = spot(1.1,20)[1]*np.sqrt(1.05**2-1)
print("design-beam +5%% DOF of the lens = +-%.3f mm; field curvature assumed +-(0.1 / 0.2 / 0.5) mm (low/expected/high)" % dz_design)

print("\n== 3. Focus shift from plates ==")
def plate_shift(t, n, na):
    par = t*(1-1/n)
    th = np.arcsin(na); thp = np.arcsin(na/n)
    marg = t*(1-np.tan(thp)/np.tan(th))
    return par, marg
na = 1.1*lam/(np.pi*d0/2)
tot = 0
for nm, t in (("window", 5.0), ("slide", 1.0)):
    par, marg = plate_shift(t, n, na)
    print("%s t=%.1f: paraxial shift %.3f mm away from lens; marginal ray %.3f mm; LSA %.4f mm (NA %.4f)" % (nm, t, par, marg, par-marg, na))
    tot += par
print("total paraxial shift: %.3f mm" % tot)
# oblique incidence at max field (chief ray angle ~ scan angle at plate; use window angle approx = scan angle at pupil side)
th = rmax/f; thp = np.arcsin(np.sin(th)/n)
for nm, t in (("window", 5.0), ("slide", 1.0)):
    L = t/np.cos(thp)
    sag = L*(1-1/n)
    tan_ = L*(1-np.cos(th)**2/(n*np.cos(thp)**2))
    lat = t*(np.tan(th)-np.tan(thp))
    print("%s at %.1f deg: sagittal shift %.3f, tangential %.3f along ray (astigmatism %.3f mm), lateral displacement %.3f mm" %
          (nm, np.degrees(th), sag, tan_, tan_-sag, lat))
# window clear aperture vs ray footprint, H = pupil-to-plate distance unknown
for H in (300, 350, 400, 450):
    print("H=%d mm: chief-ray offset at window for r=%.0f mm: %.1f mm (+ lens-axis 30 mm offset of plate center already in r)" % (H, rmax, rmax*(1-152/H)))

print("\n== 4. Thermal lens ==")
k = 1.38e0*1e-3*1e3  # W/m/K  (use SI below)
k = 1.38
dndT = 9.6e-6; nu = 0.17; CTE = 0.52e-6
dndT_eff = dndT + (1+nu)*(n-1)*CTE
w = 1.5e-3
d = 0.152   # window/slide to plate distance, m (slide a few mm lower, ignored)
print("dn/dT_eff = %.2e /K" % dndT_eff)
def fth(Pabs, dn=dndT_eff): return np.pi*k*w**2/(dn*Pabs)
def dz(Pabs):
    fl = fth(Pabs); return d**2/(d+fl)*1e3   # mm, toward lens
Pabs_5 = None
# tolerable absorbed power for focus shift z: shift = d^2/(d+f) -> f = d^2/z - d
for z in (z5, z10, 0.5*z5):
    fl = d**2/(z*1e-3) - d
    Pa = np.pi*k*w**2/(dndT_eff*fl)
    print("focus shift %.2f mm needs f_th = %.1f m, i.e. absorbed power %.0f mW (%.0f ppm of 400 W)" % (z, fl, Pa*1e3, Pa/P*1e6))
print("thermal time constant w^2 rho c/(4k): %.2f s" % (w**2*2201*740/(4*k)))
print("window bulk: alpha ppm/cm (2/20/200) x 5 mm, surfaces ppm each (5/30/200) x2")
rows = {}
for lab, a_ppm, s_ppm in (("low", 2, 5), ("expected", 20, 30), ("high", 200, 200)):
    Pw = P*(a_ppm*1e-6*0.5 + 2*s_ppm*1e-6)           # window
    Ps = P*(a_ppm*1e-6*0.1 + 2*s_ppm*1e-6*0.5)       # clean slide: bare silica surfaces, half the coating-grade figure
    for nm, Pa in (("window", Pw), ("clean slide", Ps), ("both", Pw+Ps)):
        print("  clean %-8s %-11s Pabs = %6.1f mW  f_th = %8.1f m  focus shift = %.2f mm" % (lab, nm, Pa*1e3, fth(Pa), dz(Pa)))
print("sooted slide: absorbed fraction of 400 W")
for fr in (1e-4, 1e-3, 1e-2, 5e-2, 0.15):
    Pa = P*fr
    # slide temperature rise at the center, thin slab, edge at R=50 mm, no surface loss
    dT = Pa/(4*np.pi*k*1e-3)*(np.log(50/1.5)+0.5)
    print("  absorbed %.2f%% = %.2f W: f_th = %.2f m, focus shift = %.1f mm, center dT (no surface loss) ~ %.0f K" % (fr*100, Pa, fth(Pa), dz(Pa), dT))
print("break-even: soot absorption giving the 5%% growth shift: %.3f %%" % (100*np.pi*k*w**2/(dndT_eff*(d**2/(z5*1e-3)-d))/P))
