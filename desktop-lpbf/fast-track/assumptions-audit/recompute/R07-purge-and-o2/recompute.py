"""R07 independent recompute: purge time, O2 floor, argon per build. Run: python recompute.py"""
import numpy as np
from scipy.integrate import solve_ivp

P = 85.6e3          # Pa, Provo
T = 295.0           # K, room (assumed; 15-30 C swing changes results < 5 %)
V = 23.5            # L gas in box
Q_PURGE, Q_CROSS = 20.0, 86.0   # L/min at box conditions
X_AIR = 0.2095
C0 = X_AIR * 1e6    # ppm
TARGETS = [1000, 500, 100]
P_STD, T_STD = 101325.0, 294.26    # CGA cylinder standard: 70 F, 1 atm
box_to_std = (P / P_STD) * (T_STD / T)
print(f"box L -> std L (CGA 70F,1atm): x{box_to_std:.4f}")

# ---------- 1a perfect mixing
print("\n== 1a perfect mixing (C = C0 exp(-Q t / V)), Q=20 L/min")
for c in TARGETS:
    n = np.log(C0 / c)
    print(f"  {c:5d} ppm: {n:.2f} volumes = {n*V:6.1f} L, {n*V/Q_PURGE:5.2f} min")
# cylinder floor in the argon: 2 ppm O2 -> mixing floor is 2 ppm, shifts time slightly
n = np.log((C0 - 2) / (100 - 2)); print(f"  100 ppm with 2 ppm O2 in supply: {n*V/Q_PURGE:.2f} min")

# ---------- 1b ideal displacement
print("\n== 1b ideal piston displacement: 1 box volume, same for every target")
print(f"  {V:.1f} L, {V/Q_PURGE:.2f} min; stratification check:")
rho_air = P*0.028965/(8.314*T); rho_ar = P*0.039948/(8.314*T)
gp = 9.81*(rho_ar-rho_air)/rho_air
H = 8*0.0254; A_d = 50e-4     # assume 50 cm2 sintered diffuser face (not given)
u = Q_PURGE/1000/60/A_d
print(f"  rho_air {rho_air:.3f}, rho_Ar {rho_ar:.3f} kg/m3, g'={gp:.2f} m/s2, diffuser u={u*100:.1f} cm/s, "
      f"Ri=g'H/u^2={gp*H/u**2:.0f} (>>1: stratified fill)")
# box-wide upflow velocity of the interface
A_box = 16*12*0.0254**2
print(f"  interface rise speed Q/A_floor = {Q_PURGE/1000/60/A_box*1000:.2f} mm/s; fill of 8 in takes {H/(Q_PURGE/1000/60/A_box)/60:.1f} min")
D_fuller = lambda Tk, Pa: 1e-3*Tk**1.75*np.sqrt(1/32.0+1/39.948)/((Pa/101325)*(16.6**(1/3)+16.1**(1/3))**2)  # cm2/s
D = D_fuller(T, P)*1e-4   # m2/s
print(f"  D(O2-Ar) Fuller = {D*1e4:.3f} cm2/s at Provo; diffusion mixing-zone width sqrt(2Dt) after 70 s = {np.sqrt(2*D*70)*100:.1f} cm")

# ---------- 1c practical: N tanks in series + stagnant (dead) zone exchanging with it
def practical(N, Vd, qx, Q=Q_PURGE, c_in=2.0, tmax=240):
    Vm = V - Vd; vi = Vm / N
    def f(t, y):
        dy = np.zeros(N+1)
        up = c_in
        for i in range(N):
            ex = qx/N*(y[N]-y[i])     # dead zone exchange spread over tanks
            dy[i] = (Q*(up-y[i]) + ex)/vi
            up = y[i]
        dy[N] = -qx*(y[N]-y[N-1] if False else (y[N]-np.mean(y[:N])))/Vd
        return dy
    ts = np.linspace(0, tmax, 24001)
    sol = solve_ivp(f, (0, tmax), np.full(N+1, C0), t_eval=ts, rtol=1e-8, atol=1e-6, method="LSODA")
    out = {}
    for c in TARGETS:
        idx = np.where(sol.y[N-1] <= c)[0]       # analyzer sees the vent-side tank
        out[c] = ts[idx[0]] if len(idx) else np.nan
    return out
cases = {"low (good displacement)": (6, 1.0, 0.5),
         "expected":               (3, 1.7, 0.3),
         "high (poor, slow nooks)": (1, 3.0, 0.1)}
print("\n== 1c practical purge, tanks-in-series (N) + dead zone (Vd L, exchange qx L/min); times in min, argon in L (box)")
prac = {}
for name, (N, Vd, qx) in cases.items():
    r = practical(N, Vd, qx); prac[name] = r
    print(f"  {name:26s} N={N} Vd={Vd} qx={qx}: " + "; ".join(f"{c} ppm {r[c]:5.1f} min / {r[c]*Q_PURGE:5.0f} L" for c in TARGETS))

# ---------- 2 floor
print("\n== 2 O2 floor")
# 2a back-diffusion through vent: net inward flux = u C /(exp(Pe)-1)
def vent_floor(Q, d_mm, L_mm):
    A = np.pi*(d_mm/2e3)**2; u = Q/1000/60/A; Pe = u*L_mm/1e3/D
    ratio = 1/np.expm1(Pe) if Pe < 700 else 0.0
    return Pe, X_AIR*ratio*1e6*(A*u*60*1000)/Q   # ppm in box (inward O2 flow / flow)
for Q in (2, 5, 20, 86):
    for d, L in ((25, 10), (12.7, 50)):
        Pe, ppm = vent_floor(Q, d, L)
        print(f"  vent d={d} mm L={L} mm Q={Q:3d}: Pe={Pe:9.1f} -> {ppm:.3g} ppm")
print("  (vent open, flow outward -> back-diffusion is nil unless the vent flow reverses; a negative box pressure is the real risk)")

# 2b gasket permeation, steady state. P in Barrer = 1e-10 cm3(STP) cm /(cm2 s cmHg)
def perm_ppm(Pbar, per_m, h_mm, l_mm, Q):
    A = per_m*100*h_mm/10; l = l_mm/10
    dp = X_AIR*P/133.322
    q = Pbar*1e-10*A/l*dp*60           # cm3 STP/min of O2
    qbox = q/box_to_std/1000           # L at box conditions
    return q, qbox/Q*1e6
per = 1.42+1.42+0.314   # door + lid + window perimeter, m
print(f"\n  gasket perimeter assumed {per:.2f} m")
for name, Pb in (("FKM 5", 5), ("EPDM 25", 25), ("silicone 600", 600)):
    for (h, l) in ((2, 12), (3, 8), (4, 6)):
        row = [f"{perm_ppm(Pb, per, h, l, Q)[1]:.2f}" for Q in (2, 5, 86)]
        print(f"  {name:13s} h={h} mm l={l} mm: ppm at 2/5/86 L/min = {' / '.join(row)}")
# stored O2 in gasket
for name, Pb, Dg in (("EPDM", 25, 1e-5), ("silicone", 600, 2e-5)):
    S = Pb*1e-10/Dg; dpHg = X_AIR*P/133.322
    vol = per*100*(0.3*0.8)          # cm3 (3x8 mm section)
    store = S*dpHg*vol; lag = (0.8**2)/(6*Dg)/3600
    print(f"  {name}: O2 stored in gasket {store:.2f} cm3 STP (= {store/box_to_std/1000/V*1e6:.0f} ppm of box if dumped), time lag l^2/6D = {lag:.1f} h")

# 2c leaks. i) equivalent air ingress
print("\n  leak ingress as equivalent air inflow q (mL/min): ppm = 2.095e5 q/(Q+q)")
for q in (0.01, 0.1, 1.0):
    print(f"   q={q:5.2f} mL/min ({q/1000/60/ (V/1000)*3600 /1000*100:.3f} %box/h): " + ", ".join(f"Q={Q}: {C0*q/1000/(Q+q/1000):.2f}" for Q in (2, 5, 86)))
# ii) slot model with positive box pressure: advection out, diffusion in, Pe-suppressed
print("\n  slot-gap model (gap g um, seal width 8 mm, length 3.2 m, box overpressure dP Pa): leakage out L/min, Pe, floor ppm at Q=2 / 5 / 86")
mu = 2.2e-5; w = per; l = 0.008
for g in (5, 10, 20, 50):
    for dp in (20, 100, 500):
        gm = g*1e-6
        q = gm**3*w*dp/(12*mu*l)                 # m3/s
        uu = q/(gm*w); Pe = uu*l/D
        oin = q*C0*1e-6/np.expm1(Pe) if Pe < 700 else 0   # m3/s of O2 (X_AIR*1e6 ppm basis -> fraction)
        oin = q*X_AIR/np.expm1(Pe)
        row = [f"{oin*1000*60/Qd*1e6:.1f}" for Qd in (2, 5, 86)]
        print(f"   g={g:3d} dP={dp:3d}: out {q*1000*60:.4f} L/min Pe={Pe:7.2f} -> {' / '.join(row)} ppm")
# iii) negative box pressure: exhaust draw exceeds argon supply -> air in through leaks/vent
print("\n  if exhaust draw exceeds argon feed by x L/min, air is drawn in by x: floor ppm =")
for x in (0.01, 0.1, 1.0):
    print(f"   x={x} L/min: Q=2 -> {C0*x/(2+x):.0f}, Q=5 -> {C0*x/(5+x):.0f}, Q=86 -> {C0*x/(86+x):.0f} ppm")

# 2d cylinder O2 and supply-line permeation
print("\n  cylinder O2 (UHP 5.0 spec <= 2 ppm; real cert 0.5-2): 0.5 / 1 / 2 ppm independent of flow")
def tube_ppm(Pbar, L_m, od_mm, wall_mm, Q):
    r = (od_mm - 2*wall_mm)/2/10; A = 2*np.pi*r*L_m*100; q = Pbar*1e-10*A/(wall_mm/10)*(X_AIR*P/133.322)*60
    return q/box_to_std/1000/Q*1e6
for name, Pb in (("PTFE 4", 4), ("LDPE 2", 2), ("PU 10", 10), ("SS 0", 0)):
    print(f"  3 m 6x1 mm {name:7s} tube: " + ", ".join(f"Q={Q}: {tube_ppm(Pb,3,6,1,Q):.2f}" for Q in (2, 5, 86)) + " ppm")

# totals
print("\n== floor totals (ppm), low / expected / high; sum of independent contributions")
cyl = (0.5, 1.0, 2.0)
for Q in (2, 5, 86):
    gk_lo = perm_ppm(5, per, 2, 12, Q)[1]; gk_ex = perm_ppm(25, per, 3, 8, Q)[1]; gk_hi = perm_ppm(600, per, 4, 6, Q)[1]
    lk = [C0*q/1000/(Q+q/1000) for q in (0.01, 0.1, 1.0)]
    tb = (0.0, tube_ppm(2, 3, 6, 1, Q), tube_ppm(10, 3, 6, 1, Q))
    tot = [cyl[i] + (gk_lo, gk_ex, gk_hi)[i] + lk[i] + tb[i] for i in range(3)]
    print(f"  Q={Q:3d}: cyl {cyl} gasket {gk_lo:.2f}/{gk_ex:.2f}/{gk_hi:.2f} leak {lk[0]:.2f}/{lk[1]:.2f}/{lk[2]:.2f} tube {tb[0]:.2f}/{tb[1]:.2f}/{tb[2]:.2f}  => {tot[0]:.1f} / {tot[1]:.1f} / {tot[2]:.1f}")

# ---------- 3 oxygen supplied to the melt vs metal melted
print("\n== 3 O2 carried past the melt by the cross-flow vs metal built (AlSi10Mg), per minute of full flow")
n_gas = P/(8.314*T)/1000   # mol/L
for rate in (10, 20, 40):   # cm3/h build rate, ASSUMED
    m = rate*2.67/60        # g/min
    for ppm in (100, 1000, 5000):
        o2 = Q_CROSS*ppm*1e-6*n_gas*32.0
        print(f"  build rate {rate} cm3/h ({m:.2f} g/min), {ppm:4d} ppm: O2 passing {o2:.3f} g/min = {o2/m*100:.1f} % of metal mass; "
              f"1 % captured -> +{o2*0.01/m*100:.3f} wt% O")
print(f"  pO2 at 100 ppm, Provo: {100e-6*P:.1f} Pa (sea level {100e-6*P_STD:.1f} Pa); 1000 ppm {1000e-6*P:.0f} Pa")
extra = np.log(1000/100)*V
print(f"  extra purge from 1000 to 100 ppm (perfect mixing): {extra:.0f} L, {extra/Q_PURGE:.1f} min")

# ---------- 4 argon per build
print("\n== 4 argon per build")
cyl_std = {"low": 8.5e3*0.95, "expected": 8.5e3*0.90, "high": 8.2e3*0.85}   # std L usable
names = ["low", "expected", "high"]
sc = {"low": dict(T=4.0, f=0.5, ql=2.0, purge=prac["low (good displacement)"][100]*Q_PURGE, n_purge=1, cool=0.0, cool_q=2.0),
      "expected": dict(T=7.5, f=0.7, ql=3.5, purge=prac["expected"][100]*Q_PURGE, n_purge=1, cool=0.5, cool_q=3.5),
      "high": dict(T=11.0, f=0.8, ql=5.0, purge=prac["high (poor, slow nooks)"][100]*Q_PURGE, n_purge=2, cool=1.0, cool_q=20.0)}
for nm in names:
    s = sc[nm]
    run = s["T"]*60*(s["f"]*Q_CROSS + (1-s["f"])*s["ql"])
    pur = s["purge"]*s["n_purge"]; cd = s["cool"]*60*s["cool_q"]
    tot = run + pur + cd; std = tot*box_to_std
    print(f"  {nm:8s}: build {s['T']} h f={s['f']} low-flow {s['ql']}: run {run:7.0f} + purge {pur:5.0f} + cooldown {cd:5.0f} = {tot:7.0f} L box = {std:7.0f} std L = {std/cyl_std[nm]:.2f} cylinders (usable {cyl_std[nm]:.0f} std L)")
    t_empty = cyl_std[nm]/ (Q_CROSS*box_to_std)
    print(f"           one cylinder lasts {t_empty:.0f} min at full cross-flow; build full-flow minutes = {s['T']*60*s['f']:.0f}")
print("  sensitivity: if '86 L/min' were standard L/min, box-condition flow = %.0f L/min (x%.2f)" % (86/box_to_std, 1/box_to_std))
# cross-flow recirculated alternative (not the design as stated)
print("  if instead the loop recirculated and only 3 L/min make-up were used: 7.5 h =", f"{7.5*60*3*box_to_std:.0f} std L")
# sample draw
print("  analyzer sample draw (assume 0.5-1 L/min, vented outside): extra over 7.5 h =", f"{0.5*450:.0f}-{1.0*450:.0f} L")
