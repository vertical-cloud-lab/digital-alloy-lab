"""R03 back reflection into the fiber: independent recompute (paraxial Gaussian-mode overlap)."""
import numpy as np

lam = 1.070e-3          # mm
P = 400.0               # W
F = 254.4               # mm
Ks = (0.58, 0.86)       # chief-ray angle factor
W0 = {"low": 0.0347, "expected": 0.0375, "high": 0.0400}   # 1/e^2 waist radius, mm
k = 2*np.pi/lam

def theta0(w0): return lam/(np.pi*w0)          # far-field 1/e^2 half angle (rad)
def zR(w0): return np.pi*w0**2/lam

def overlap(w0, x1, z1, kappa):
    """Normalized power overlap of two identical-waist Gaussian beams (angular-spectrum, closed form).
    Reference beam: waist at origin, axis z. Second: waist at (x1,z1) [mm], tilted by kappa/k rad in x."""
    ax = w0**2/2 - 1j*z1/(2*k)
    b = w0**2*kappa/2 - 1j*x1
    c = -w0**2*kappa**2/4 - 1j*k*z1
    Ix = np.sqrt(np.pi/ax)*np.exp(b**2/(4*ax)+c)
    Iy = np.sqrt(np.pi/ax)
    N = 2*np.pi/w0**2
    return abs(Ix*Iy)**2/N**2

print("== Basic Gaussian numbers ==")
for n, w in W0.items():
    print(f"w0 {n}: {w*1e3:.1f} um radius, theta0={theta0(w)*1e3:.2f} mrad, zR={zR(w):.2f} mm, "
          f"peak intensity={2*P/(np.pi*(w*0.1)**2):.2e} W/cm2")

print("\n== 2a flat specular surface at focus: coupled fraction of the reflected beam vs distance from lens axis ==")
w = W0["expected"]; t0 = theta0(w)
for r in (0, 1, 2, 3, 4, 5, 6, 8, 10, 15, 16, 30, 61, 80):
    row = []
    for kk in Ks:
        u = kk*r/F
        row.append(np.exp(-(2*u/t0)**2))
    print(f"r={r:3d} mm  u(k=.58)={Ks[0]*r/F*1e3:6.1f} mrad  eta(k=.58)={row[0]:.3e}  eta(k=.86)={row[1]:.3e}")
print("check numeric overlap vs closed form, r=5 mm k=.58:")
u = Ks[0]*5/F
print(" closed", np.exp(-(2*u/t0)**2), " numeric", overlap(w, 0, 0, k*2*u))
for thr in (1e-2, 1e-3, 1e-4):
    for kk in Ks:
        for wn in ("low", "expected", "high"):
            tt = theta0(W0[wn])
            u = 0.5*tt*np.sqrt(np.log(1/thr))
            print(f"eta<{thr:g}: need r>={u*F/kk:.2f} mm (k={kk}, w0 {wn})")
# defocus of a flat plate on axis
print("on-axis flat plate with plate defocus dz (return waist shifted 2 dz):")
for dz in (0, 0.5, 1, 2, 3.5, 5, 10):
    print(f" dz={dz} mm eta={overlap(w, 0, 2*dz, 0):.3f}  (1/(1+(dz/zR)^2)={1/(1+(dz/zR(w))**2):.3f})")
print("off-axis flat plate WITH defocus (worst case over dz in +-5 mm) at r=15,k=.86 and r=16,k=.58:")
for r, kk in ((15, .86), (15, .58), (16, .58)):
    u = kk*r/F
    best = max(overlap(w, 2*dz*np.sin(u), 2*dz*np.cos(u), k*np.sin(2*u)) for dz in np.linspace(-5, 5, 2001))
    print(f" r={r} k={kk} max eta={best:.2e}")

print("\n== 2b tilted flat pool: fraction coupled = exp(-(2|phi-u|/theta0)^2)  (reflectivity R applies on top) ==")
for wn in ("low", "expected", "high"):
    print(f" w0 {wn}: full coupling window |phi-u| < {0.5*theta0(W0[wn])*1e3:.1f} mrad = {np.degrees(0.5*theta0(W0[wn])):.2f} deg")
Rs = {"low": 0.70, "expected": 0.85, "high": 0.92}   # molten/machined Al 6061 at 1070 nm
print(" Reflectivity assumption (R):", Rs)
print(" Worst case, a pool tilted exactly to the beam angle: P_back = R*P =", {n: R*P for n, R in Rs.items()}, "W")
print(" Gaussian-distributed 2D slopes (rms sigma): f = theta0^2/(8 sigma^2) * exp(-u^2/(2 sigma^2))")
print(f" {'sigma(rad)':>10} {'r(mm)':>6} {'k':>5} {'f':>10} {'P_back W (R=.85)':>17}")
for sg in (0.03, 0.05, 0.1, 0.2, 0.3):
    for r in (0, 15, 61, 80):
        for kk in Ks:
            u = kk*r/F
            f = t0**2/(8*sg**2)*np.exp(-u**2/(2*sg**2))
            f = min(f, 1.0)
            if r == 0 and kk == Ks[1]: continue
            print(f" {sg:10.2f} {r:6d} {kk:5.2f} {f:10.2e} {P*0.85*f:17.3f}")
print(" Depression (paraboloid, curvature radius Rc) bowl, spot w=37.5 um: f = (th0 Rc/w)^2/2 * exp(-2 (u Rc/w)^2)")
for Rc in (0.1, 0.28, 0.5, 1.0):
    for r in (15, 61):
        u = 0.58*r/F
        x = Rc/w
        f = t0**2*x**2/2*np.exp(-2*u**2*x**2)
        print(f"  Rc={Rc} mm r={r} f={f:.2e}  P_back(R=.85)={P*.85*f:.3f} W")
print(" Envelope maximum over Rc: f_max = theta0^2/(2 e u^2):")
for r in (15, 30, 61):
    for kk in Ks:
        u = kk*r/F
        fm = min(1, t0**2/(2*np.e*u**2))
        print(f"  r={r} k={kk}: u={u*1e3:.1f} mrad f_max={fm:.2e} -> {P*.85*fm:.2f} W")

print("\n== 2c rough surface / powder / keyhole ==")
pol = 2
for wn in ("low", "expected", "high"):
    ww = W0[wn]
    f = pol*lam**2/(np.pi*np.pi*ww**2)
    print(f" Lambertian emitter coupling fraction (2 pol): {f:.2e}  w0 {wn}")
fL = 2*lam**2/(np.pi*np.pi*W0['expected']**2)
print(f" bead-blast/powder diffuse return, diffuse fraction of reflect 0.5*R=.85 -> {P*0.85*0.5*fL*1e3:.1f} mW (upper, all diffuse)")
for A in (0.5, 0.7, 0.9):
    for fr in (fL, 4e-4, 1e-2):
        print(f" keyhole absorptivity A={A}: reflected {P*(1-A):.0f} W, coupled fraction {fr:.1e} -> {P*(1-A)*fr:.3f} W")
print(" Uniform wall slopes over +-45 deg (2D, 0.785 rad): f =", np.pi*t0**2/4/(np.pi*0.785**2))

print("\n== 2d ghosts ==")
R_ar = {"low": 0.001, "expected": 0.0025, "high": 0.005}
n = 1.449; R_unc = ((n-1)/(n+1))**2
print(f" uncoated fused silica Fresnel R (n=1.449 @1070): {R_unc:.4f} per surface")
def ghost(h, r, kk, R, w0=w):
    u = kk*r/F
    return R*P*overlap(w0, 2*h*np.sin(u), 2*h*np.cos(u), k*np.sin(2*u))
print(" ghost eta (overlap only) vs height h above the plate, on axis (u=0) and r=15,k=.86:")
for h in (1, 2, 5, 10, 20, 50, 100, 152, 157):
    e0 = overlap(w, 0, 2*h, 0)
    e1 = overlap(w, 2*h*np.sin(.86*15/F), 2*h*np.cos(.86*15/F), k*np.sin(2*.86*15/F))
    print(f"  h={h:4d} mm: eta(on axis)={e0:.2e}  eta(r=15)={e1:.2e}")
print(" window surfaces (h=152 and 157 mm), coating R per surface, on axis, W:")
for nm, R in R_ar.items():
    tot = sum(ghost(h, 0, .58, R) for h in (152, 157))
    print(f"  R={R}: {tot*1e3:.3f} mW")
print(" slide (1 mm thick), R uncoated vs AR, both faces, power W on axis vs slide height h (lower face h):")
for h in (1, 3, 10, 20, 50, 100, 150):
    for nm, R in (("uncoated", R_unc), ("AR 0.25%", 0.0025)):
        tot = sum(ghost(hh, 0, .58, R) for hh in (h, h+1))
        tot15 = sum(ghost(hh, 15, .86, R) for hh in (h, h+1))
        print(f"  h={h:3d} mm {nm:9s}: on-axis {tot:.3e} W, r=15 mm {tot15:.2e} W")
print(" slide at 16..80 mm, k=.58..0.86, tiny-h worst: h=1 mm uncoated")
for r in (5, 10, 15, 16, 30, 61, 80):
    for kk in Ks:
        tot = sum(ghost(hh, r, kk, R_unc) for hh in (1, 2))
        print(f"  r={r} k={kk}: {tot:.2e} W")
print(" Lens surfaces: cannot compute without prescription. Bound: coupled <= R*P per surface that is concentric with the focus")
for nm, R in R_ar.items():
    print(f"  R={R}: {R*P:.2f} W per concentric surface")
print(" Concentric ghost still needs the chief ray to retrace: tilted by 2u -> same exp(-(2u/theta0)^2) suppression off axis for any surface normal to axis; curved surface centered on the lens axis point do not retrace for off-axis focus.")
