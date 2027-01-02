"""R11 laser-safety recompute. Self-contained; prints every number used in result.md."""
import numpy as np

lam = 1.07e-6; P = 400.0; M2 = 1.1
D_in = 5e-3; w_in = D_in/2; f = 0.254; Dap = 7e-3
Aap = np.pi*(Dap/2)**2
CA = 5.0   # ANSI 1050-1400 nm ; IEC C4 = 5 ; C7 = 1 at 1070 nm (IEC ed.2/3: C7=1 for 700-1150)

# ---- 1. MPE (W/m^2 for CW irradiance) ----
def eye_H(t):   # J/m^2 retinal-thermal, point source, 1e-5..10 s : 1.8*CA*t^0.75 mJ/cm2 = 18*CA*t^0.75 J/m2
    return 18*CA*t**0.75
def eye_E(t):
    return eye_H(t)/t if t <= 10 else 10*CA         # >10 s: 1.0*CA mW/cm2 = 10*CA W/m2 ... see note
def skin_E(t):
    return (1.1e4*CA*t**0.25)/t if t <= 10 else 2000*CA   # 1.1*CA*t^0.25 J/cm2 ; >10 s 0.2*CA W/cm2
print("== MPE ==")
for t in (0.25, 10, 100, 28800):
    print(f"t={t:>7} s eye {eye_E(t):8.2f} W/m2 = {eye_E(t)/10:7.3f} mW/cm2 | power thru 7 mm {eye_E(t)*Aap*1e3:6.3f} mW | skin {skin_E(t):8.1f} W/m2 = {skin_E(t)/1e4:6.3f} W/cm2")
print("eye 10 s >10 s step: 10 s formula", eye_E(10), " >10 s", eye_E(10.0001))
E_mpe = eye_E(10); AEL = E_mpe*Aap
print(f"Class 1 AEL(1070, >=10 s) = {AEL*1e3:.3f} mW  (IEC 3.9e-4*C4*C7 W = {3.9e-4*5*1e3:.3f} mW)")

# ---- 2. NOHD ----
print("== NOHD ==")
def nohd_gauss(P, w0, theta_half, E, z0=0.0):
    # peak irradiance 2P/(pi w^2) = E  -> w_req ; beam radius w(z)=sqrt(w0^2+(theta z)^2)
    w_req = np.sqrt(2*P/(np.pi*E))
    return np.sqrt(max(w_req**2-w0**2, 0))/theta_half
for name, E in (("low-MPE(x0.5)", E_mpe*0.5), ("expected", E_mpe), ("high-MPE(x2)", E_mpe*2)):
    # (a) collimated: 5 mm 1/e2 beam, divergence half angle = M2*lam/(pi*w0)
    th_c = M2*lam/(np.pi*w_in)
    a = nohd_gauss(P, w_in, th_c, E)
    # (b) from focus
    w0f = M2*lam*f/(np.pi*w_in); th_f = w_in/f
    b = nohd_gauss(P, w0f, th_f, E)
    print(f"{name}: (a) collimated {a:9.1f} m (theta_full {2*th_c*1e3:.3f} mrad)  (b) from focus {b:8.1f} m (w0={w0f*1e6:.1f} um, theta_full {2*th_f*1e3:.2f} mrad)")
# 7 mm aperture version for (a): power in 7 mm circle <= AEL
def frac(w, r=Dap/2): return 1-np.exp(-2*(r/w)**2)
from scipy.optimize import brentq
wreq = brentq(lambda w: P*frac(w)-AEL, 1e-3, 1e5)
print(f"(a) aperture form: need w={wreq:.3f} m -> NOHD {(wreq-w_in)/ (M2*lam/(np.pi*w_in)):.0f} m")
# (c) Lambertian diffuse, on-axis view: E = rho P cos/(pi r^2)
print("(c) diffuse NOHD, point-source, cos=1")
for rho in (0.05, 0.1, 0.3, 0.5, 1.0):
    print(f"   rho={rho:4}: NOHD {np.sqrt(rho*P/(np.pi*E_mpe)):.3f} m  (at 10 s MPE)")
# extended-source credit if the diffusing patch is large (CE = alpha/1.5 mrad), e.g. 10 mm patch at r
for rho in (0.5, 1.0):
    for patch in (0.0, 0.01, 0.05):
        r = np.sqrt(rho*P/(np.pi*E_mpe)); 
        if patch>0:
            for _ in range(50):
                alpha = patch/r; CE = min(max(alpha/1.5e-3,1),66.7)   # alpha_max 100 mrad cap -> approx
                r = np.sqrt(rho*P/(np.pi*E_mpe*CE))
            print(f"   rho={rho} patch {patch*1e3:.0f} mm: NOHD with CE {r:.3f} m (alpha {patch/r*1e3:.1f} mrad, CE {CE:.1f})")

# ---- 3. Eyewear OD ----
print("== OD ==")
E_a_peak = 2*P/(np.pi*w_in**2)
E_a_ap = P*frac(w_in)/Aap
w0f = M2*lam*f/(np.pi*w_in); th_f = w_in/f
E_focus = 2*P/(np.pi*w0f**2)
print(f"(a) collimated: peak E {E_a_peak:.3e} W/m2 -> OD {np.log10(E_a_peak/E_mpe):.2f}; aperture-averaged {E_a_ap:.3e} -> OD {np.log10(E_a_ap/E_mpe):.2f} (=log10(400 W/AEL) {np.log10(P/AEL):.2f})")
print(f"(b) focus: peak E {E_focus:.3e} W/m2 -> OD {np.log10(E_focus/E_mpe):.2f}")
for z in (0.05, 0.1, 0.3, 1.0, 3.0):
    w = np.hypot(w0f, th_f*z); E = 2*P/(np.pi*w**2)
    print(f"    {z*1e3:6.0f} mm from focus: w={w*1e3:.2f} mm E={E:.3e} OD {np.log10(E/E_mpe):.2f}")
for rho in (0.1, 0.5, 1.0):
    for r in (0.3, 0.5, 1.0):
        E = rho*P/(np.pi*r**2); print(f"(c) rho={rho} r={r} m: E={E:.1f} W/m2 OD {max(np.log10(E/E_mpe),0):.2f}")
# EN 207 D rating: LBn = 1e(n+2) W/m2 (1 mm test beam, 10 s)
for n in (5,6,7,8): print(f"LB{n}: D {10**(n+2):.1e} W/m2 -> 1 mm 1/e2 beam power {10**(n+2)*np.pi*0.5e-3**2:.0f} W")
print("LG1 OD7+ at 950-1070; D LB6 -> 1e8 W/m2 vs collimated peak", f"{E_a_peak:.2e}", "margin", 1e8/E_a_peak, " vs focus", E_focus/1e8, "x over")
# eyewear adiabatic bound (absorbing filter ~2 mm, heat to 500 K rise uniformly)
rho_g, c_g, th = 2500, 800, 2e-3
print("adiabatic bulk heating time to +500 K, 5 mm beam peak:", rho_g*c_g*th*500/E_a_peak, "s;",
      " at focus (surface layer 50 um):", rho_g*c_g*50e-6*500/E_focus, "s")

# ---- 4. Burn-through of 1.9 mm 304 ----
print("== burn-through ==")
rho, cp, Lf, Tm, T0, d, kap = 7900, 650, 2.7e5, 1723, 293, 1.9e-3, 25.0
e_vol = rho*(cp*(Tm-T0)+Lf)
print(f"energy to melt per volume {e_vol:.3e} J/m3")
for label, A, hole_d, loss in (("low", 0.9, 2*w0f, 1), ("expected", 0.5, 2*w0f*2, 3), ("high", 0.3, 2*w0f*4, 10)):
    V = np.pi*(hole_d/2)**2*d
    t = loss*e_vol*V/(A*P)
    print(f"focus drill {label}: A={A} hole {hole_d*1e6:.0f} um, loss x{loss}: {t*1e3:.2f} ms")
# defocused: lumped with spreading loss
print("defocused wall (A=0.4, lumped with steady conduction loss G=2*sqrt(pi)*kappa*r_e):")
Teff = (Tm-T0)+Lf/cp
for dz in (0, 0.05, 0.1, 0.2, 0.25, 0.3, 0.5):
    w = np.hypot(w0f, th_f*dz); re = w/np.sqrt(2); A = 0.4
    G = 2*np.sqrt(np.pi)*kap*re; Tss = A*P/G
    C = rho*cp*np.pi*w**2*d
    if Tss <= Teff: print(f"   dz={dz*1e3:4.0f} mm w={w*1e3:.2f} mm: steady rise {Tss:.0f} K < {Teff:.0f} K needed: no burn-through (lumped)"); continue
    t = -C/G*np.log(1-Teff/Tss)
    print(f"   dz={dz*1e3:4.0f} mm w={w*1e3:.2f} mm: t={t:.3f} s")
w_crit = A*P/(2*np.sqrt(np.pi)*kap*Teff)*np.sqrt(2)
print(f"critical 1/e2 radius {w_crit*1e3:.2f} mm -> defocus {w_crit/th_f*1e3:.0f} mm")
# power and irradiance leaking after burn-through: unattenuated 400 W for ~ time of thermal switch (unknown)
print("Window: fused silica 5 mm, absorption ~ <1e-3 per cm at 1070 (bulk), assume 0.1% abs ->", 0.4, "W absorbed")
