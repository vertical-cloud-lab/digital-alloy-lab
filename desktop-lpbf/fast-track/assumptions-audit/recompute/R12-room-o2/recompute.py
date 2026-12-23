"""R12: room O2 after an argon release; leak times; choked flow; orifice sizing. Independent first-principles."""
import numpy as np
from scipy.optimize import brentq

X0 = 0.2095
ALT = 1387.0
P_amb = 101325*(1-2.25577e-5*ALT)**5.25588          # ISA, Pa
T = 294.0                                           # K (~21 C)
P_std, T_std = 101325.0, 294.26                     # cylinder "cubic feet" = 70 F, 1 atm
amb_factor = (P_std/P_amb)*(T/T_std)                # ambient m3 per standard m3
print(f"P_amb={P_amb/1e3:.2f} kPa  ambient-volume factor={amb_factor:.3f}")
print(f"pO2 of fresh air here = {X0*P_amb/1e3:.2f} kPa; sea-level 19.5% = {0.195*101.325:.2f} kPa; "
      f"19.5% here = {0.195*P_amb/1e3:.2f} kPa (= {0.195*P_amb/101325*100:.1f}% sea-level equiv.)")

Ve = 37.0  # m3 (1300 ft3 = 36.8)
cyl = {"low": 7.9, "expected": 8.5, "high": 9.5}   # m3 at 70F, 1 atm (280/300/336 ft3)
print("\n== Q1: O2 after instant release, well mixed ==")
for k, v in cyl.items():
    for n in (1, 2):
        Vg = n*v*amb_factor
        ov = X0*np.exp(-Vg/Ve)          # outflow of mixture through strip doors, no pressure rise
        cl = X0*Ve/(Ve+Vg)              # sealed, no outflow (upper bound on dilution, pressure rises)
        print(f"{k:9s} {n} cyl: gas at ambient {Vg:5.1f} m3  O2 overflow-mix {ov*100:5.2f}%  sealed {cl*100:5.2f}%")
# recovery with fresh-air exchange
for n in (1, 2):
    Vg = n*cyl['expected']*amb_factor; x0 = X0*np.exp(-Vg/Ve)
    for ach in (1, 2, 4):
        t = lambda target: np.log((X0-x0)/(X0-target))/ach*60 if target > x0 else 0
        print(f"{n} cyl, {ach} ACH: x0={x0*100:.1f}%  back to 19.5% in {t(0.195):.0f} min, to 20.5% in {t(0.205):.0f} min")
print("-- slow release, full cylinder emptied at q (L/min STP) into enclosure with Q=ACH*Ve fresh air")
def slow(q_std, ach, vcyl, ncyl=1, dt=0.05):
    q = q_std*amb_factor/1000; Q = ach*Ve/60   # m3/min
    x = X0; t = 0; xmin = x; Vtot = ncyl*vcyl*amb_factor; V = 0
    while V < Vtot:
        x += (-(x*q) + Q*(X0-x))/Ve*dt; V += q*dt; t += dt; xmin = min(xmin, x)
    return xmin, t, x
for q in (86, 200):
    for ach in (0, 1, 2, 4):
        xm, t, xe = slow(q, ach, cyl['expected'])
        print(f"q={q:3d} L/min ACH={ach}: min O2 {xm*100:5.2f}%  release lasts {t:5.0f} min  O2 at end {xe*100:5.2f}%")
    # steady state
for q in (86, 200):
    qa = q*amb_factor/1000
    print(f"q={q}: ACH needed to hold >=19.5% steady: {qa*0.195/(X0-0.195)/Ve*60:.2f}")

print("\n== Q2: time to 19.5% (overflow-mix, no exchange / with exchange) ==")
Vneed = Ve*np.log(X0/0.195)
print(f"argon needed (ambient) = {Vneed:.2f} m3 = {Vneed/amb_factor:.2f} m3 STP")
for q in (86, 200):
    for ach in (0, 1, 2, 4):
        qa = q*amb_factor/1000; Q = ach*Ve/60
        xss = X0*Q/(Q+qa) if ach else 0
        if ach == 0: t = Vneed/qa
        else:
            # X(t)=xss+(X0-xss)exp(-(q+Q)t/Ve)
            t = np.log((X0-xss)/(0.195-xss))*Ve/(qa+Q) if xss < 0.195 else np.inf
        print(f"q={q} L/min ACH={ach}: t={t:6.1f} min" if np.isfinite(t) else f"q={q} ACH={ach}: never (xss={xss*100:.2f}%)")
# sensitivity to enclosure volume
for ve in (30, 37, 45):
    print(f"Ve={ve}: t(86)={ve*np.log(X0/0.195)/(86*amb_factor/1000):.1f} min, t(200)={ve*np.log(X0/0.195)/(200*amb_factor/1000):.1f} min")

print("\n== Choked flow, argon, from 15.2 MPa (2200 psig), 21 C ==")
g = 1.667; R = 208.13; rho_std = 1.634  # kg/m3 at 70F 1 atm
Pc = 2200*6894.76 + 101325
ch = np.sqrt(g/(R*T))*(2/(g+1))**((g+1)/(2*(g-1)))
mc = 0.5*cyl['expected']*rho_std*1.0  # placeholder
m0 = cyl['expected']*rho_std
print(f"cylinder mass {m0:.1f} kg ({cyl['expected']} m3 STP, {rho_std} kg/m3)")
Vc = m0*R*T/Pc*1.0
print(f"implied water volume ~{Vc*1000:.0f} L (ideal gas, Z=1)")
def fanno_G(P0, D, L, f=0.015):
    """choked mass flux for a tube of Darcy f, length L, diameter D."""
    K = f*L/D
    fn = lambda M: (1-M*M)/(g*M*M)+(g+1)/(2*g)*np.log((g+1)*M*M/(2+(g-1)*M*M)) - K
    if K < 1e-6: M = 1
    else: M = brentq(fn, 1e-4, 0.9999)
    return P0*M*np.sqrt(g/(R*T))*(1+(g-1)/2*M*M)**(-(g+1)/(2*(g-1))), M
need = X0 and Vneed/amb_factor*rho_std
for tag, D in (("0.152 in ID (0.25x0.049)", 0.152*0.0254), ("0.180 in ID (0.25x0.035)", 0.180*0.0254)):
    A = np.pi*D*D/4
    for L, lab in ((0, "orifice/short"), (0.3, "0.3 m"), (1, "1 m"), (3, "3 m"), (10, "10 m")):
        for Cd in ((0.8,) if L == 0 else (1.0,)):
            if L == 0: G = Cd*Pc*ch
            else: G, M = fanno_G(Pc, D, L)
            md = G*A
            Lmin = md/rho_std*1000*60
            tau = m0/md
            tfull = -tau*np.log(1-0.0001) if False else None
            t195 = -tau*np.log(1-need/m0)
            t_empty90 = -tau*np.log(0.1)
            print(f"{tag:26s} {lab:13s} mdot0={md*1000:7.1f} g/s  {Lmin/1000:6.1f} m3/min STP  tau={tau:5.1f} s  t(19.5%)={t195:5.1f} s  90% emptied {t_empty90:5.0f} s")

print("\n== Q4: flow-limiting orifice (Cd 0.8) ==")
def orifice_flow_Lmin(d_mm, P):
    A = np.pi*(d_mm*1e-3)**2/4
    return 0.8*A*P*ch/rho_std*1000*60
# downstream of regulator at 50 psig set, passing needed 86 and, failed-regulator, 2200 psig
for d in (0.25, 0.3, 0.4, 0.5, 0.6):
    print(f"d={d} mm ({d/0.0254:.3f} in): at 50 psig {orifice_flow_Lmin(d, 50*6894.76+101325):6.0f} L/min; "
          f"at 2200 psig {orifice_flow_Lmin(d, Pc):7.0f}; at 500 psig {orifice_flow_Lmin(d, 500*6894.76+101325):6.0f}; at 100 psig {orifice_flow_Lmin(d, 100*6894.76+101325):6.0f}")
# diameter for given flow at P
for q, P_psig in ((200, 2200), (200, 100), (150, 50), (100, 50), (86, 50)):
    P = P_psig*6894.76+101325
    A = q/60/1000*rho_std/(0.8*P*ch)
    print(f"orifice for {q} L/min at {P_psig} psig: d={np.sqrt(4*A/np.pi)*1000:.3f} mm ({np.sqrt(4*A/np.pi)/0.0254*1000:.1f} mil)")
# time to 19.5% at orifice flow with failed-regulator pressure
for d in (0.3, 0.5):
    qf = orifice_flow_Lmin(d, Pc); print(f"d={d} mm full-pressure flow {qf:.0f} L/min -> t(19.5%) {Vneed/amb_factor*1000/qf*60:.0f} s (initial)")

print("\n== Stratification: pooled depth if argon settles (no mixing) ==")
for H in (2.4, 2.5, 3.0):
    A = Ve/H
    for n in (1, 2):
        for k, v in cyl.items():
            if k != "expected": continue
            Vg = n*v*amb_factor
            print(f"H={H} m floor {A:.1f} m2: {n} cyl pure-argon layer depth {Vg/A:.2f} m")
# argon-air mixture density ratio for 19.5% O2 vs air
M_air = 28.96; M_ar = 39.948
for x in (0.195, 0.15, 0.10):
    fa = x/X0; M = fa*M_air+(1-fa)*M_ar
    print(f"O2={x*100:.1f}%: mixture density / air = {M/M_air:.3f}")
# a cylinder out of the room: only line volume
print("\nline volume 15 m of 0.152 in ID: %.2f L" % (np.pi*(0.152*0.0254)**2/4*15*1000))
print("\nOX-6 alarm margin: 20.9% fresh-air reading; drop to 19.5 is 1.4 pts (6.7% relative); +/-0.5 pt sensor drift alone consumes a third")

print("\n== orifice at the cylinder (upstream of regulator), sized to pass 86 L/min down to a cylinder pressure Pmin ==")
for Pmin in (100, 200, 300, 500):
    P = Pmin*6894.76+101325
    A = 86/60/1000*rho_std/(0.8*P*ch); d = np.sqrt(4*A/np.pi)*1000
    qf = orifice_flow_Lmin(d, Pc)
    # blowdown through orifice: tau = Vc/(Cd A k R T)
    mdot0 = qf/60/1000*rho_std; tau = m0/mdot0
    print(f"Pmin={Pmin} psig: d={d:.2f} mm, full-pressure flow {qf:.0f} L/min, t(19.5%) {Vneed/amb_factor*1000/qf:.1f} min (initial rate), "
          f"emptying tau {tau/60:.1f} min; cylinder fraction usable {(Pmin*6894.76+101325)/Pc*100:.0f}% unusable")
