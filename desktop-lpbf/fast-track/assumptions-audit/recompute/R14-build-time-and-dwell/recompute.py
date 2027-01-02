"""R14: build time and thermal dwell for three tensile bars. Self-contained; prints every number used in result.md."""
import numpy as np

# ---------- 1. scan and recoat time ----------
NL = 367
dz = 0.030                      # mm
bars, L_bar, W_bar = 3, 104.0, 13.0
hatch, v = 0.10, 1.25           # mm, m/s
n_vec = int(round(L_bar / hatch)) * bars        # hatch vectors/layer: stepped along the 104 mm length, each 13 mm long
L_hatch = n_vec * W_bar * 1e-3                    # m
L_cont = bars * 2 * (L_bar + W_bar) * 1e-3        # m (single contour, no offset)
t_hatch = L_hatch / v
t_cont = L_cont / v
# per-vector galvo penalty (jump delay + mark delay + polygon delay + turnaround): low / expected / high [s]
# hurrySCAN 25 (SCANLAB datasheet, via search snippet): tracking error ~0.5 ms, step response 0.9 ms (1% FS) / 3.2 ms (10% FS)
# for 0.1 mm hops the head is not in the step regime; delays are set parameters. Bidirectional (serpentine) hatch assumed.
pen = dict(low=0.2e-3, exp=0.5e-3, high=1.0e-3)
n_vec_total = n_vec + bars * 4    # hatch + contour segments
t_jump_geom = dict(low=n_vec*0.1e-3/5.0, exp=n_vec*0.1e-3/5.0, high=n_vec*13e-3/5.0)  # jump at 5 m/s positioning speed; high = unidirectional 13 mm returns
scan = {k: t_hatch + t_cont + n_vec_total*pen[k] + t_jump_geom[k] for k in pen}
# recoat: 2 x 150 mm at 26 mm/s plus piston step / settle / accel
recoat = dict(low=300/26.0, exp=300/26.0 + 1.0, high=300/26.0 + 3.0)
print(f"hatch vectors/layer {n_vec}, hatch length {L_hatch:.2f} m -> {t_hatch:.2f} s; contour {L_cont:.2f} m -> {t_cont:.2f} s")
for k in pen:
    print(f"{k}: scan {scan[k]:.1f} s, recoat {recoat[k]:.1f} s, layer {scan[k]+recoat[k]:.1f} s, "
          f"build no dwell {NL*(scan[k]+recoat[k])/3600:.2f} h")

# ---------- 2. heat input and lumped capacities ----------
rho, cp, k_al = 2700.0, 896.0, 167.0       # 6061 (MatWeb/AA typical)
V_sub = 112*51*6e-9; V_pl = 112*51*24e-9
C_sub, C_pl = rho*cp*V_sub, rho*cp*V_pl
def C_bars(i):   # bars grow: 3 mm base from layer 0 is already there (blank 11 mm total, base 3 mm) -> assume base + grown height
    h = 3e-3 + min(i, NL) * dz*1e-3 * (8/ (NL*dz-3) if False else 1.0)
    h = min(h, 11e-3)
    return rho*cp*bars*L_bar*1e-3*W_bar*1e-3*h
# the base's 3 mm = first 100 layers; bars add layers on top. Total layers 367 -> 11 mm.
def C_bars_layer(i):
    return rho*cp*bars*L_bar*1e-3*W_bar*1e-3*min((i+1)*dz*1e-3, 11e-3)
C_extra = dict(low=0.0, exp=0.0, high=0.0)
print(f"C substrate {C_sub:.0f} J/K, platen {C_pl:.0f} J/K, bars final {C_bars_layer(NL-1):.0f} J/K, "
      f"total start {C_sub+C_pl+C_bars_layer(0):.0f}, end {C_sub+C_pl+C_bars_layer(NL-1):.0f}")
P_laser, eta = 255.0, 0.87
def Q_layer(f, t_las): return f*eta*P_laser*t_las
for f in (0.3, 0.45, 0.6):
    Q = Q_layer(f, scan['exp'])
    print(f"f={f}: Q/layer {Q:.0f} J; dT first {Q/(C_sub+C_pl+C_bars_layer(0)):.2f} K, last {Q/(C_sub+C_pl+C_bars_layer(NL-1)):.2f} K, "
          f"mean power over scan {f*eta*P_laser:.0f} W")

# ---------- 3. heat removal ----------
def k_ar(T):  # K; argon, 17.7 mW/mK at 300 K, T^0.72 (kinetic-theory-like); ~26.6 at 500 K check
    return 0.0177*(T/300.0)**0.72
print(f"k_Ar(300)={k_ar(300)*1e3:.1f}, k_Ar(473)={k_ar(473)*1e3:.1f}, k_Ar(500)={k_ar(500)*1e3:.1f} mW/mK (NIST/Lemmon-Jacobsen ~26.6 at 500 K: from memory)")
perim = 2*(0.112+0.051)
def G_gap(gap_mm, T_mean, h_engaged=0.030, T_arg=None):
    return k_ar(T_mean)*perim*h_engaged/(gap_mm*1e-3)
# engaged height: platen 24 mm + substrate 6 mm in bore (substrate 112 x 51 also inside) -> 30 mm
for gap in (0.05, 0.1, 0.2):
    for Tb, lab in ((473.0, 'block at set'), (453.0, 'block -20 K')):
        Tm = (473.0+Tb)/2
        print(f"gap {gap} mm, {lab}: G_gap {G_gap(gap, Tm, 0.024):.2f} (24 mm) .. {G_gap(gap, Tm, 0.030):.2f} (30 mm) W/K")
# radiation across the gap, oxidized Al, eps~0.1 each => eps_eff ~0.05
h_rad = 4*5.67e-8*473**3*0.05
print(f"gap radiation G_rad ~ {h_rad*perim*0.030/1:.4f} W/K (area {perim*0.030*1e4:.0f} cm2) negligible vs gas")
# top surface: powder/part to gas and radiation to hot walls/ceiling
A_top = 0.112*0.051
G_top = {k: A_top*(h+h_rad_t) for k, (h, h_rad_t) in dict(low=(5, 0.5), exp=(10, 1.0), high=(25, 2.0)).items()}
print("top surface to gas/ambient W/K", {k: round(v, 3) for k, v in G_top.items()})
# rod: 304 stainless, dia 20 mm, 100 mm (assumed, not given); standoffs Macor 1.46 W/mK 4 x d12 x 15 mm (assumed)
G_rod = {k: 15.0*np.pi*(d/2)**2/L for k, (d, L) in dict(low=(0.010, 0.15), exp=(0.020, 0.10), high=(0.030, 0.08)).items()}
print("rod G W/K", {k: round(v, 3) for k, v in G_rod.items()})
G_stand = 4*1.46*np.pi*0.006**2/0.015
print(f"Macor standoffs (block to base, not plate): {G_stand:.3f} W/K")
G = dict(
    low = G_gap(0.2, 463, 0.024) + G_top['low'] + G_rod['low'],
    exp = G_gap(0.1, 463, 0.030) + G_top['exp'] + G_rod['exp'],
    high= G_gap(0.05, 463, 0.030)+ G_top['high']+ G_rod['high'])
# block at set-20: temperature-dependent k barely changes; add extra drive via theta_b
print("G effective (plate to block+surroundings), W/K:", {k: round(v, 2) for k, v in G.items()})
# block heater loading at -20: steady loss of plate while held at set
for k in G: print(f"  {k}: holding plate at set with block -20 K costs {20*G[k]:.0f} W of 200 W platen heaters")

# ---------- 4. dwell ----------
def build(f, band, G_, theta_b, scan_s, recoat_s, Cscale=1.0):
    """Layer cycle: heat Q added during scan (loss during scan, lumped), recoat cools, then dwell until theta<=band.
    Platen heaters hold theta>=0 (set point); heaters off during dwell. theta = T_plate_mean - T_set. Returns per-layer dwell."""
    theta = 0.0; dw = np.zeros(NL); thmax = 0.0
    for i in range(NL):
        C = (C_sub + C_pl + C_bars_layer(i))*Cscale
        Q = Q_layer(f, scan_s)
        tau = C/G_
        # during scan: constant power P=Q/scan_s, loss G(theta-theta_b): exact solution
        P = Q/scan_s
        th_inf = theta_b + P/G_
        theta = th_inf + (theta-th_inf)*np.exp(-scan_s/tau)
        thmax = max(thmax, theta)
        # recoat: no heat
        theta = theta_b + (theta-theta_b)*np.exp(-recoat_s/tau)
        if theta > band:
            dw[i] = tau*np.log((theta-theta_b)/(band-theta_b))
            theta = band
        theta = max(theta, 0.0)   # platen heaters hold the set point from below
        # (if theta < band the controller heaters bring it up to set point 0 during the next layer: ignored, conservative-low dwell)
    return dw, thmax
Ar_las, Ar_dwell = 86.0, dict(low=2.0, exp=3.5, high=5.0)   # L/min
def summary(f, band, Gk, sk, rk, theta_b=0.0, ark='exp'):
    dw, thmax = build(f, band, G[Gk], theta_b, scan[sk], recoat[rk])
    tot = NL*(scan[sk]+recoat[rk]) + dw.sum()
    Ar = (NL*scan[sk]*Ar_las + (NL*recoat[rk] + dw.sum())*Ar_dwell[ark])/60.0   # L
    return dict(dwell_mean=dw.mean(), dwell_sum_h=dw.sum()/3600, total_h=tot/3600, Ar_m3=Ar/1000, peak=thmax, dw0=dw[0], dwN=dw[-1])
print("\nDwell grid (expected G, scan, recoat), controller as written (block at set):")
print(" f   band  dwell/layer mean [s] first/last  total h   Ar m3")
for band in (5, 10):
    for f in (0.3, 0.45, 0.6):
        s = summary(f, band, 'exp', 'exp', 'exp')
        print(f" {f:.2f} +{band:2d}  {s['dwell_mean']:7.1f}  {s['dw0']:6.1f}/{s['dwN']:6.1f}   {s['total_h']:6.2f}  {s['Ar_m3']:6.1f}")
print("\nBlock 20 K below set:")
for band in (5, 10):
    for f in (0.3, 0.45, 0.6):
        s = summary(f, band, 'exp', 'exp', 'exp', theta_b=-20.0)
        print(f" {f:.2f} +{band:2d}  {s['dwell_mean']:7.1f}  {s['dw0']:6.1f}/{s['dwN']:6.1f}   {s['total_h']:6.2f}  {s['Ar_m3']:6.1f}")
print("\nTotal-build envelopes (block at set; low = f 0.3, high G, fast scan; high = f 0.6, low G, slow scan):")
for band in (5, 10):
    for th, lab in ((0.0, 'block at set'), (-20.0, 'block -20')):
        lo = summary(0.3, band, 'high', 'low', 'low', th, 'low')
        ex = summary(0.45, band, 'exp', 'exp', 'exp', th, 'exp')
        hi = summary(0.6, band, 'low', 'high', 'high', th, 'high')
        print(f" band +{band} {lab}: total h {lo['total_h']:.1f} / {ex['total_h']:.1f} / {hi['total_h']:.1f}; "
              f"Ar m3 {lo['Ar_m3']:.1f} / {ex['Ar_m3']:.1f} / {hi['Ar_m3']:.1f}; "
              f"dwell mean s {lo['dwell_mean']:.0f} / {ex['dwell_mean']:.0f} / {hi['dwell_mean']:.0f}")
# Sensitivity: G-only, f=0.45, band +5
print("\nSensitivity f=0.45 band +5 (block at set), expected scan/recoat:")
for Gk in ('low', 'exp', 'high'):
    s = summary(0.45, 5, Gk, 'exp', 'exp'); print(f" G={G[Gk]:.2f} W/K: dwell mean {s['dwell_mean']:.0f} s, total {s['total_h']:.1f} h, peak theta {s['peak']:.1f} K")
# no-dwell drift: steady-state excess temperature
for f in (0.3, 0.45, 0.6):
    P = f*eta*P_laser*scan['exp']/(scan['exp']+recoat['exp'])
    print(f"f={f}: no-dwell average heating {P:.0f} W -> steady plate rise {P/G['exp']:.0f} K above block (G exp)")
# Argon, cylinders
Ar_cyl = 8.5   # m3 per size-200 (300 cf) cylinder, from memory unverified
for tag in ('low','exp','high'):
    pass
print(f"laser-only argon {NL*scan['exp']*Ar_las/60/1000:.1f} m3; scan-only high {NL*scan['high']*Ar_las/60/1000:.1f} m3; cylinders at {Ar_cyl} m3: see totals")
# working day 8 h; overnight
