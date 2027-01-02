"""R06: spot-to-plate motion vs mount first natural frequency. Self-contained; prints every number."""
import numpy as np

# ---------- 1. acceptable motion ----------
spot, hatch = 75e-6, 100e-6
melt_w = {"low": 100e-6, "exp": 120e-6, "high": 150e-6}   # assumed melt pool widths (1.3-2x spot)
print("== 1. Acceptable relative motion (peak, um) ==")
for k, w in melt_w.items():
    print(f" melt width {w*1e6:.0f} um -> overlap w-h = {(w-hatch)*1e6:.0f} um")
# Criteria: (a) keep adjacent-track overlap: placement error <= ~half the overlap margin w-h (lower bound),
# (b) 10 % of hatch = 10 um, (c) 10 % of spot = 7.5 um.
acc = {"low": 5e-6, "exp": 10e-6, "high": 20e-6}
print(" adopted peak limits um:", {k: v*1e6 for k, v in acc.items()})
# frequency-dependence: wavelength of waviness along a track = v/f
for v in (0.5, 1.0, 1.5):
    for f in (20, 60, 200):
        print(f" v={v} m/s f={f} Hz -> waviness wavelength {v/f*1e3:.1f} mm")
# adjacent hatch lines are a vector time apart: tv = L/v
for L in (2e-3, 10e-3, 30e-3):
    print(f" vector {L*1e3:.0f} mm at 1 m/s lasts {L/1*1e3:.0f} ms (neighbor decorrelates for f > {1/(L/1):.0f} Hz)")

# ---------- common mount model ----------
M_modal = {"low": 11.0, "exp": 12.5, "high": 14.0}   # kg, ~head 10.37 kg + share of frame
G_geo = {"low": 1.0, "exp": 1.75, "high": 3.0}       # spot motion / head translation
# G = 1 + L_arm*kappa; cantilever tip rotation = 1.5 x/H -> kappa=1.5/0.6=2.5 /m ; L_arm=0.3 m -> 1.75
print("\nGeometric factor expected: ", 1 + 0.3*1.5/0.6)
zetas = (0.02, 0.035, 0.05)
fns = [30, 34, 40, 46, 60, 80, 100, 150]

def daf(r, z): return 1/np.sqrt((1-r**2)**2 + (2*z*r)**2)

# ---------- 2a. rotating unbalance (fans) ----------
def unbal_force(m_rot, G_mm_s, rpm):
    w = 2*np.pi*rpm/60
    return m_rot*(G_mm_s*1e-3)*w, rpm/60
print("\n== 2a. Fan unbalance forces ==")
fans = {
 "NF-F12 24V 2000rpm (rotor 0.07 kg)": (0.07, 2000),
 "ebm-papst 4414F 2900rpm (rotor 0.10 kg)": (0.10, 2900),
}
for name, (m, rpm) in fans.items():
    for G in (2.5, 6.3):
        F, f = unbal_force(m, G, rpm)
        print(f" {name} G{G}: F={F:.3f} N at {f:.1f} Hz")
# pump
for G in (2.5, 6.3):
    F, f = unbal_force(1.5, G, 1725)
    print(f" Procon motor rotor 1.5 kg G{G}: F={F:.2f} N at {f:.2f} Hz (2x line elec. 120 Hz)")

def spot_from_force(F, fn, f, zeta, M, G, coupling):
    k = M*(2*np.pi*fn)**2
    return F*coupling/k*daf(f/fn, zeta)*G

print("\n== Spot peak motion (um) from fan forces applied at the frame, coupling c ==")
print(" columns: fn Hz | zeta | NF-F12 (G6.3,c=1 head-mounted) | 4414F (G6.3,c=1) | both c=0.2 (on bench)")
for fn in fns:
    for z in (0.02, 0.05):
        a = spot_from_force(*unbal_force(0.07, 6.3, 2000)[:1], fn, 2000/60, z, 12.5, 1.75, 1.0)
        b = spot_from_force(*unbal_force(0.10, 6.3, 2900)[:1], fn, 2900/60, z, 12.5, 1.75, 1.0)
        a2 = spot_from_force(*unbal_force(0.07, 6.3, 2000)[:1], fn, 2000/60, z, 12.5, 1.75, 0.2)
        b2 = spot_from_force(*unbal_force(0.10, 6.3, 2900)[:1], fn, 2900/60, z, 12.5, 1.75, 0.2)
        print(f" fn={fn:4d} z={z:.2f} | {a*1e6:7.2f} | {b*1e6:7.2f} | {(a2+b2)*1e6:7.2f}")
# fan speed sweep: a speed-controlled fan crosses the mode; worst-case amplitude at r=1
print("\n Fan at resonance (r=1), G6.3, head-mounted, sum of both fan types worst case, vs fn:")
for fn in (34, 46, 60, 80):
    for z in (0.02, 0.05):
        k = 12.5*(2*np.pi*fn)**2
        # force at the fan's own freq amplitude scales as f^2: fan at speed f=fn
        tot = 0
        for m in (0.07, 0.10):
            w = 2*np.pi*fn
            F = m*6.3e-3*w
            tot += F/k/(2*z)*1.75
        print(f" fn={fn} z={z}: {tot*1e6:.2f} um (needs a fan able to run at {fn} Hz = {fn*60} rpm)")

# ---------- 2b. pump and vibrator via the floor / bench ----------
print("\n== 2b. Pump via slab ==")
F_pump = unbal_force(1.5, 6.3, 1725)[0]
for Y in (1e-6, 5e-6, 2e-5):       # slab point mobility m/s per N
    for att in (0.1, 0.3, 1.0):
        v = F_pump*Y*att
        print(f" mobility {Y:.0e} atten {att}: floor velocity at bench {v*1e6:.2f} um/s rms (VC-A = 50)")
print(" pump on the bench itself, c=0.3 into frame:")
for fn in (34, 46, 60):
    for z in (0.02, 0.05):
        print(f" fn={fn} z={z}: {spot_from_force(F_pump, fn, 1725/60, z, 12.5, 1.75, 0.3)*1e6:.2f} um")

print("\n== Hopper vibrator (assumed ERM me=2e-6 kg m at 100-200 Hz, or electromagnetic ~5 N at 60/120 Hz), c=0.1 ==")
for name, F, f in (("ERM 100 Hz", 2e-6*(2*np.pi*100)**2, 100), ("ERM 200 Hz", 2e-6*(2*np.pi*200)**2, 200),
                   ("EM 60 Hz 5 N", 5.0, 60), ("EM 120 Hz 5 N", 5.0, 120)):
    for fn in (34, 46, 60):
        for z in (0.02, 0.05):
            print(f" {name} F={F:.1f} N fn={fn} z={z}: {spot_from_force(F, fn, f, z, 12.5, 1.75, 0.1)*1e6:.2f} um")

# ---------- 2c. floor vibration (VC curves) ----------
print("\n== 2c. Floor vibration, relative head/plate motion ==")
def floor_rel(fn, zeta, vband, G=1.75, Tb=1.0, fmax=400.0):
    f = np.logspace(np.log10(4), np.log10(fmax), 20000)
    # 1/3 octave band PSD: flat velocity per band, 8-80 Hz, extended flat to fmax (assumption); below 8 Hz same
    fc = 1000*2**(np.arange(-20, 3)/3.0)  # 1/3-octave centers
    Sv = np.zeros_like(f)
    for c in fc:
        lo, hi = c/2**(1/6), c*2**(1/6)
        m = (f >= lo) & (f < hi)
        Sv[m] = vband**2/(hi-lo)
    Sx = Sv/(2*np.pi*f)**2
    r = f/fn
    H = r**2*daf(r, zeta)       # relative disp / base disp
    var = np.trapezoid(Sx*(H*Tb)**2, f)
    return np.sqrt(var)*G       # rms spot um-> m
for name, v in (("VC-C 12.5", 12.5e-6), ("VC-A 50", 50e-6), ("ISO-office 400", 400e-6)):
    for fn in (34, 46, 60, 100):
        row = []
        for z in (0.02, 0.05):
            rms = floor_rel(fn, z, v)
            row.append(f"z={z}: rms {rms*1e6:.3f} um, 3sigma {3*rms*1e6:.3f} um")
        print(f" {name} um/s fn={fn}: " + " | ".join(row))
print(" (Tb = bench amplification 1-3 multiplies these)")

# ---------- 2d. galvo reaction torque ----------
print("\n== 2d. Galvo reaction torque (alternating reversal impulses) ==")
fl = 0.254
def galvo(fn, zeta, v, L, tj, J, I_head, arm=0.3, T=1.5):
    wm = v/(2*fl)                 # mirror mech. rate for scan speed v
    dH = 2*J*wm                   # angular impulse per reversal
    Tv = L/v + tj
    wn = 2*np.pi*fn; wd = wn*np.sqrt(1-zeta**2)
    dt = 1e-5; t = np.arange(0, T, dt)
    th = np.zeros_like(t)
    n = 0
    while n*Tv < T:
        t0 = n*Tv; s = (-1)**n
        m = t >= t0
        th[m] += s*dH/(I_head*wd)*np.exp(-zeta*wn*(t[m]-t0))*np.sin(wd*(t[m]-t0))
        n += 1
    return np.max(np.abs(th[len(t)//2:]))*arm, dH, Tv
print(" J=2e-6 kg m2, I_head=0.3 kg m2, jump 0.3 ms, arm 0.3 m (peak spot um); rows by vector length L at v=1 m/s")
for L in (2e-3, 5e-3, 10e-3, 30e-3):
    out = []
    for fn in (34, 46, 60, 100):
        s, dH, Tv = galvo(fn, 0.02, 1.0, L, 0.3e-3, 2e-6, 0.3)
        out.append(f"fn={fn}:{s*1e6:.3f}")
    print(f" L={L*1e3:.0f} mm (forcing fundamental {1/(2*Tv):.0f} Hz, dH={dH:.1e}): " + " ".join(out))
print(" worst case: J=4e-6, I=0.2, zeta 0.02, arm 0.5, scan the vector length 2-30 mm, v 0.5-1.5")
for fn in (34, 46, 60):
    worst = 0
    for v in (0.5, 1.0, 1.5):
        for L in np.linspace(2e-3, 30e-3, 57):
            s, _, _ = galvo(fn, 0.02, v, L, 0.3e-3, 4e-6, 0.2, arm=0.5, T=0.8)
            worst = max(worst, s)
    print(f" fn={fn}: worst galvo-driven spot motion {worst*1e6:.3f} um")

# ---------- 3. required fn ----------
print("\n== 3. Totals (peak um), head-mounted fans at c=1, G6.3, zeta 0.035, M 12.5 kg, VC-A floor 3 sigma ==")
print(" fn | fans-at-own-speed(sum) | fans-at-resonance | floor VC-A 3sig | galvo worst L")
for fn in (30, 34, 40, 46, 60, 80, 100):
    z = 0.035
    f_own = (spot_from_force(unbal_force(0.07, 6.3, 2000)[0], fn, 2000/60, z, 12.5, 1.75, 1.0)
             + spot_from_force(unbal_force(0.10, 6.3, 2900)[0], fn, 2900/60, z, 12.5, 1.75, 1.0))
    k = 12.5*(2*np.pi*fn)**2
    f_res = sum(m*6.3e-3*2*np.pi*fn/k/(2*z)*1.75 for m in (0.07, 0.10))
    fl3 = 3*floor_rel(fn, z, 50e-6)
    g = max(galvo(fn, z, 1.0, L, 0.3e-3, 2e-6, 0.3, T=0.8)[0] for L in np.linspace(2e-3, 30e-3, 29))
    print(f" {fn:4d} | {f_own*1e6:7.2f} | {f_res*1e6:7.2f} | {fl3*1e6:6.3f} | {g*1e6:6.3f}")
print(" mount static stiffness at fn (12.5 kg):", {fn: f"{12.5*(2*np.pi*fn)**2/1e6:.2f} MN/m" for fn in (34, 46, 60)})
# stiffness needed for a 1 N force quasi-static below 10 um at spot (G 1.75)
print(" static k for 1 N -> 10 um spot:", f"{1/(10e-6/1.75)/1e6:.2f} MN/m ->  fn {np.sqrt(1/(10e-6/1.75)/12.5)/2/np.pi:.0f} Hz")
# forcing-frequency separation: avoid +/-r where DAF > 2 for zeta .035
for z in (0.02, 0.05):
    rs = np.linspace(0.3, 2, 100000); d = daf(rs, z)
    band = rs[d > 2]; print(f" zeta {z}: DAF>2 for r in [{band.min():.2f},{band.max():.2f}]")
# line frequencies
print(" forcing lines Hz: NF-F12 33.3 (max), 4414F 48.3, Procon 28.75, line 60 and 120, blade pass NF-F12 (7 blades?) ~233")
