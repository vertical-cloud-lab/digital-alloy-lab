"""R15 recompute: motion precision for 30/20 um layers. Inputs are Zaber X-LSM manual values
(https://www.zaber.com/manuals/X-LSM, X-LSM150B column) and the design facts in the brief."""
import math
g = 9.81
# --- Zaber X-LSM150B spec (manual) ---
acc, rep, back = 65., 6., 16.            # um (accuracy unidirectional, repeatability <, backlash <)
ustep = 0.1905                            # um
lead = 2438.4                             # um per motor rev
thrust = 25.0                             # N continuous = peak
backdrive = (24., 0.30)                   # N, +-30 %
load_c = 250.                             # N centered
pitch, roll, yaw = 0.611e-3, 0.611e-3, 0.785e-3   # rad (max)
stiff = 116e-6                            # rad per N*m (150 N*m/deg)
straight = flat = 20.                     # um over 150 mm
travel = 150.                             # mm
print("== Step size ==")
print("full step um (200/rev):", round(lead/200, 3), " microstep um:", ustep, " microsteps/rev:", round(lead/ustep))
for L in (30, 20):
    print(f"layer {L} um: step rule 1/10 layer = {L/10} um; microsteps per layer = {L/ustep:.0f}; "
          f"full steps per layer = {L/(lead/200):.2f}")
print("\n== Layer-error budget (fractions of layer) ==")
for L in (30, 20):
    for f in (0.05, 0.10, 0.20):
        print(f"layer {L}: {f*100:.0f}% = {L*f:.1f} um")
print("spec repeatability 6 um as % of layer: 30 ->", round(100*6/30), "%, 20 ->", round(100*6/20), "%")
print("accuracy scale error: ", round(acc/(travel*1000)*1e6), "ppm ->", round(acc/(travel*1000)*30, 4), "um per 30 um layer;",
      " accumulated over 60 mm build:", round(acc/travel*60, 1), "um")
print("\n== Vertical load ==")
for m in (1.5, 2.0, 2.5):
    W = m*g
    lo, hi = backdrive[0]*(1-backdrive[1]), backdrive[0]*(1+backdrive[1])
    print(f"mass {m} kg: weight {W:.1f} N; backdrive {lo:.1f}-{hi:.1f} N; "
          f"holds unpowered at low end? {W<lo}; at nominal? {W<backdrive[0]}; "
          f"thrust margin up {thrust-W:.1f} N ({100*(thrust-W)/thrust:.0f}%); max up accel {(thrust-W)/m:.2f} m/s2")
print("weight / 250 N load rating at 2 kg:", round(2*g/load_c, 3))
print("counterbalance 80% of 2 kg:", round(0.8*2*g, 1), "N; residual", round(0.2*2*g, 1), "N (< lowest backdrive 16.8 N)")
print("\n== Moment on carriage from cantilevered platen ==")
for off in (0.03, 0.05, 0.08):
    M = 2.0*g*off
    th = M*stiff
    print(f"offset {off*1000:.0f} mm: M={M:.2f} N m, tilt {th*1e6:.0f} urad, across 112 mm {th*112e3:.1f} um, across 51 mm {th*51e3:.1f} um (constant offset; load change effect smaller)")
print("\n== Angular error of stage over travel -> platen tilt ==")
for name, a in (("pitch/roll", pitch), ("yaw", yaw)):
    for z in (150, 60, 30):
        print(f"{name} max {a*1e3:.3f} mrad over 150 mm; used build height {z} mm -> tilt change {a*z/150*1e6:.0f} urad -> {a*z/150*112e3:.1f} um across 112 mm, {a*z/150*51e3:.1f} um across 51 mm")
print("\n== Backlash ==")
print("backlash 16 um =", round(back/30*100), "% of a 30 um layer; handle by approaching every target from one direction (down overshoot >=100 um then up) or by unidirectional preload (counterbalance leaving net down load)")
print("\n== Recoater ==")
for L in (30, 20):
    print(f"layer {L}: gap accuracy +-{0.1*L:.0f} um (10%), parallelism over 112 mm: slope {0.1*L/112e3*1e6:.0f} urad = {0.1*L/112:.3f} um/mm")
print("recoater stage vertical error (if X-LSM class) flatness 20 um = ", round(100*flat/30), "% of 30 um layer")
print("pitch of recoater stage over 150 mm travel 0.611 mrad at blade offset 50 mm height: ", round(0.611e-3*50e3), "um")
for v in (20, 50, 100, 150):
    print(f"recoat speed {v} mm/s: 150 mm pass takes {150/v:.1f} s; X-LSM150B limit 104 mm/s")
print("\n== Powder / layer ratio ==")
for d in (20, 63):
    for L in (20, 30):
        print(f"d={d} um, layer {L} um: ratio d/L = {d/L:.1f}")
print("Sub-layer-thickness at 30 um: fines <30 um fit; D90 (~55-63) is ~2x layer, so layer is effectively set by blade-to-bed gap + particle jamming; expect denser effective layer height than nominal (powder-layer packing ~50%, so melted layer ~ 0.5-0.6 of dosed).")
print("\n== Dial test ==")
print("indicator 1 um resolution, 0.001 mm; feeler gauge 25-30 um leaf in 0.0005-inch (12.7 um) steps")
print("commanded 30 um x 10 steps = 300 um; expected indicator 300 +- (10*local nonlinearity), repeat 20x and compute sd; 3 sigma budget 9 um")
for n in (10,):
    print("sum of 10 steps with iid per-step sd 3 um:", round(3*math.sqrt(n),1), "um; with sd 6:", round(6*math.sqrt(n),1))
