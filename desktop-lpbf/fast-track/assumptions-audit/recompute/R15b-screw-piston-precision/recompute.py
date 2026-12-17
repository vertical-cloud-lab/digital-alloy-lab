"""R15b: precision of the screw piston (SFU1204 + NEMA17 closed loop + 2x MGN12H). Prints every number."""
import math

lead = 4.0          # mm/rev
d0 = 12.0           # mm nominal screw diameter
steps = 200
enc_lines = 1000
layers_um = [30, 20]
build_mm = 15.0
Th = 52.0           # N.cm holding torque

print("== 1. Resolution ==")
full = lead / steps * 1000
print(f"full step = {full:.1f} um; encoder 4x = {lead/(enc_lines*4)*1000:.2f} um/count")
for L in layers_um:
    print(f"layer {L} um = {L/full:.2f} full steps; microstep m=2,4,8,16,32 -> um/microstep:",
          [round(full/m, 2) for m in (2, 4, 8, 16, 32)], " microsteps/layer (m=16):", L/(full/16))

# static torque-angle model: T = Th*sin(theta_e), 50 pole pairs, full step = 90 elec deg
def load_torque_Ncm(F, eta):
    return F * lead * 1e-3 / (2 * math.pi * eta) * 100
print("\nStatic deflection of the motor under axial load (sine torque-angle, ignores detent harmonics):")
for F in (33, 62):
    for eta in (0.8, 0.9):
        T = load_torque_Ncm(F, eta)
        th = math.degrees(math.asin(T / Th))
        print(f" F={F} N eta={eta}: load torque {T:.2f} N.cm = {T/Th*100:.1f}% of holding; "
              f"lag {th:.2f} elec deg = {th/90:.3f} full step = {th/90*full:.2f} um")
# lag changes with load change between layers: dF = 10..30 N
for dF in (5, 15, 30):
    T1 = load_torque_Ncm(33, 0.9); T2 = load_torque_Ncm(33 + dF, 0.9)
    d = (math.degrees(math.asin(T2 / Th)) - math.degrees(math.asin(T1 / Th))) / 90 * full
    print(f" load change {dF} N -> motor lag change {d:.2f} um (open loop)")

# microstep nonlinearity: assumed +-5% full-step accuracy (datasheet typical, from memory) + harmonic distortion
# error in microstep position as fraction of full step: low 0.03, exp 0.08, high 0.15 (judgment; TI SLOA293A, MPS)
for name, f in (("low", 0.03), ("exp", 0.08), ("high", 0.15)):
    pos = f * full
    print(f" microstep nonlinearity {name}: +-{f:.2f} full step = +-{pos:.2f} um position; layer-to-layer difference <= {2*pos:.2f} um (worst), RSS {math.sqrt(2)*pos:.2f}")

# axial stiffness of screw (root dia ~9.4 mm) over free length
E = 2.1e11
A = math.pi / 4 * 9.4e-3 ** 2
for Lf in (0.06, 0.12):
    k = A * E / Lf / 1e6  # N/um
    print(f" screw shaft axial stiffness over {Lf*1000:.0f} mm: {k:.0f} N/um")
for knut in (20, 50, 100):
    for dF in (10, 30):
        print(f" nut+bearing stiffness {knut} N/um (assumed), load change {dF} N -> {dF/knut:.2f} um")

print("\nLead error (travel error per 300 mm, THK: C7 +-50 um, C8 +-100, C10 +-210)")
for grade, v in (("C7", 50), ("C10", 210), ("2x C7 (real cheap)", 100)):
    cum = v * build_mm / 300
    per_layer = {L: v / 300 * L / 1000 for L in layers_um}
    print(f" {grade}: +-{v}/300 mm -> +-{cum:.1f} um over 15 mm (linear part); per 30 um layer {per_layer[30]*1000:.3f} nm trend;"
          f" (periodic part: see below)")
# periodic error: amplitude a, sin(2 pi z/lead); slope max = a*2pi/lead; per 30 um layer
for a in (0.5, 1.0, 2.0):
    print(f" periodic lead error amplitude {a} um/rev -> max layer thickness error {a*2*math.pi*0.030/4.0:.3f} um")

print("\n== 2. Backlash ==")
for bl in (0.02, 0.05, 0.10, 0.15):
    print(f" axial play {bl*1000:.0f} um = {bl*1000/30:.1f} layers of 30 um, {bl*1000/20:.1f} of 20 um, {bl/lead*360:.1f} deg of screw")

print("\n== 3. Tilt (HIWIN MG manual GW-11-5-EN-2207-K Table 3.86 / 3.88) ==")
par = {"C": {100: 14, 150: 15}, "H": {100: 8, 150: 9}, "P": {100: 3.5, 150: 4.0}}
plate = 112.0
for cls in "CHP":
    for rl in (100, 150):
        P = par[cls][rl]
        print(f" class {cls}, rail {rl} mm: running parallelism <= {P} um p-p over full length")
def tilt(P, a, s, frac, corr):
    Pw = P * frac                       # error accumulated within the 15 mm build window
    diff_roll = (math.sqrt(2) * Pw) if corr == "rss" else 2 * Pw
    roll = diff_roll * plate / a        # um across the 112 mm plate (rails a apart; plate long axis across rails assumed)
    pitch = (math.sqrt(2) * Pw if corr == "rss" else 2 * Pw) * plate / s
    return roll, pitch
cases = {
 "low  (H class, P=9, rails 80 mm apart, blocks 60 mm apart, 25% of p-p in window, RSS)": (9, 80, 60, 0.25, "rss"),
 "exp  (C class, P=15, 60/45 mm, 50% of p-p in window, RSS)": (15, 60, 45, 0.50, "rss"),
 "high (unclassed ~2x C=30, 40/35 mm, 100% in window, worst opposing)": (30, 40, 35, 1.0, "worst"),
}
for n, a in cases.items():
    r, p = tilt(*a)
    print(f" {n}: roll change across plate {r:.1f} um, pitch change {p:.1f} um; worst-corner {r/2+p/2:.1f} um")
print(" (plate-tilt model assumes rail errors independent; correlated rails ground in the same setup would be smaller)")
print(" ZF clearance 4-10 um over block 45.4 mm length (MGN12H): rocking",
      [round(c / 45.4 * plate, 1) for c in (4, 10)], "um across plate if load direction reverses; Z0 0-3 um:", round(3 / 45.4 * plate, 1))
print(" mounting flatness MGN12 0.050/200 mm (ZF/Z0; halve for Z1 or >1 rail on a surface): over 112 mm =", 50 / 200 * 112, "um")
print(" height-tolerance coefficient K=1.0e-4 (ZF/Z0), rails 60 mm apart: S1 =", 1.0e-4 * 60 * 1000, "um allowed height difference between rails; Z1 K=0.24e-4:", 0.24e-4 * 60 * 1000)
for t in (5, 10, 20):
    print(f" tilt change {t} um over 112 mm = {t/112e3*1e3:.3f} mrad = {math.degrees(t/112e3)*3600:.0f} arcsec; ratio to 30 um layer {t/30:.2f}")

print("\n== 4. Back-driving ==")
lam = math.atan(lead / (math.pi * d0))
print(f"lead angle {math.degrees(lam):.2f} deg")
for mu in (0.003, 0.005, 0.01):
    # standard ball screw efficiency eta = tan(lam)/tan(lam+phi), phi=atan(mu); reverse = tan(lam-phi)/tan(lam)
    phi = math.atan(mu)
    eta = math.tan(lam) / math.tan(lam + phi)
    etar = math.tan(lam - phi) / math.tan(lam)
    print(f" mu={mu}: forward eta={eta:.3f} reverse eta={etar:.3f}  (catalogs: 0.9 fwd; 0.8-0.9 rev)")
detents = (1.5, 2.5, 4.0)   # N.cm NEMA17 detent (typical 2-3 N.cm, from memory unverified)
drag = (0.5, 1.0, 2.0)      # N.cm screw/nut preload drag + bearings (assumed)
for det in detents:
    for dr in drag:
        for etar in (0.8, 0.9):
            F = 2 * math.pi * (det + dr) / 100 * etar / (lead * 1e-3)  # N axial that back-drives (T = F*lead*etar/(2pi))
            print(f" detent {det} + drag {dr} N.cm, eta_rev {etar}: back-drives above {F:.0f} N axial")
for W in (10, 20, 33, 62):
    for etar in (0.8, 0.9):
        print(f" axial force {W} N: back-drive torque {W*lead*1e-3*etar/(2*math.pi)*100:.2f} N.cm (eta_rev {etar})")

print("\n== power loss: fall distance if screw back-drives at net force Fn above threshold ~ travel limited by drag; "
      "O-ring static friction supports piston up to its breakout (about 33-62 N incl. drag) ==")
print("\n== 5. Dial-indicator pass marks: see result.md ==")
