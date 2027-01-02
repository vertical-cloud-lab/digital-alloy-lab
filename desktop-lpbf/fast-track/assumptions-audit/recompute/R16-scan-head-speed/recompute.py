"""R16: hurrySCAN 25 at f=254.4 mm. Datasheet inputs from scanlab.de print-product/609 (f=160 mm basis)."""
import math
f0, f = 160.0, 254.4
trk, s1, s10 = 0.50e-3, 0.90e-3, 3.20e-3      # s (tracking error; 1%/10% step to 1/1000 FS)
v_mark0, v_pos0 = 0.8, 5.0                      # m/s at f0
sc = f/f0
print(f"scale f/f0 = {sc:.3f}")
print(f"marking speed @ {f} mm = {v_mark0*sc:.3f} m/s; positioning = {v_pos0*sc:.2f} m/s")
print(f"angular marking speed = {v_mark0/(f0*1e-3):.2f} rad/s optical")
# Full-scale optical angle: not on the page I could open; bound it
for name, FS in (("low(0.25 rad total)",0.25),("exp(0.70 rad total, +-0.35)",0.70),("high(0.72)",0.72)):
    print(name, "10% step =", round(0.1*FS*f,1), "mm; 1% step =", round(0.01*FS*f,2), "mm at f")
# Acceleration: triangular-profile upper bound from the 10% step (settling ignored)
FS = 0.70
th10 = 0.1*FS
alpha_hi = th10/((s10/2)**2)      # rad/s^2 optical, upper bound
accs = {"high": alpha_hi*f*1e-3, "exp": alpha_hi*f*1e-3/2, "low": alpha_hi*f*1e-3/5}
print("lin accel at f (m/s^2):", {k: round(v) for k,v in accs.items()})
tracking_lag = {v: v*trk*1e3 for v in (0.8,1.0,1.25)}
print("steady-state lag v*tau (mm):", tracking_lag)
# per-vector overhead (s): turnaround+settle on 0.1 mm hop, laser/mark/poly delays; no-skywrite
ovh = {"low":0.4e-3, "exp":0.8e-3, "high":1.5e-3}
print("overhead assumed (ms):", {k:v*1e3 for k,v in ovh.items()})
for v in (1.25,1.0,0.8):
    print(f"-- v={v} m/s")
    for k,a in accs.items():
        d = v*v/(2*a)*1e3
        extra_e = v/(2*a)       # s of extra laser-on time per ramp end (P*extra) if laser gated on during ramp
        print(f"  accel {k}: ramp distance {d:.3f} mm, extra energy per end = {extra_e*1e3*v:.3f} mm-equivalent of nominal dwell")
    for L in (13.0,104.0):
        t = L*1e-3/v
        print(f"  L={L} mm: t_mark={t*1e3:.2f} ms; overhead frac low/exp/high =",
              [round(100*o/(t+o),1) for o in ovh.values()], "%")
# layer time for a fully scanned 104x45 field, h=0.1 mm
A, h = 104*45, 0.1
tot = A/h  # mm of hatch
for v in (1.25,1.0,0.8):
    for L in (13.0,104.0):
        n = tot/L
        res = {k: (tot*1e-3/v + n*o) for k,o in ovh.items()}
        print(f"layer v={v} L={L}: n={n:.0f} vectors; time low/exp/high (s) =", [round(x,1) for x in res.values()])
# energy: line energy P/v at fixed P, relative to 1.25
for v in (1.0,0.8):
    print(f"v={v}: line energy at same P = {1.25/v:.2f}x; power to hold P/v = {v/1.25:.2f}x")
# per-vector ramp energy fraction (both ends), exp accel, 13 mm
for k,a in accs.items():
    print(k, "ramp excess energy frac of 13 mm vector at 1.25 =", round(2*(1.25/(2*a))/(13e-3/1.25)*100,2), "%")
