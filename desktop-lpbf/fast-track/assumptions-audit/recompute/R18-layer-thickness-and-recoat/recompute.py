"""R18: effective layer thickness, start-up transient, recoat time. Self-contained."""
import numpy as np
h = 30.0  # um piston step
# packing of the spread LAYER (not the bulk): arXiv 2507.23422 Table 1: P0 (unsieved, D50 44) layer 0.432, volume 0.542
cases = {"low-eff (phi 0.55)": 0.55, "expected (phi 0.50)": 0.50, "high-eff (phi 0.43)": 0.43}
print("steady-state effective powder layer H = h/phi")
for k, phi in cases.items():
    print(f"  {k}: H = {h/phi:.1f} um  (ratio {1/phi:.2f})")
# start-up: H_{n+1} = h + (1-phi) H_n, H_1 = h (bare plate, no deficit)
def run(phi, n=20):
    H = [h]
    for _ in range(n - 1):
        H.append(h + (1 - phi) * H[-1])
    return np.array(H)
print("start-up transient H_n (um) and layers to within 5% of steady state")
for k, phi in cases.items():
    H = run(phi); Hs = h / phi
    n95 = int(np.argmax(np.abs(H - Hs) / Hs < 0.05)) + 1
    print(f"  {k}: H1..H6 = {np.round(H[:6],1)}  n(5%) = {n95}")
# Rough: Wischeropp 4-5.5x nominal -> 120-165 um (cited, not modeled)
# Melt depth requirement: depth >= H_eff + remelt margin (~ 20-30% of H for bonding)
print("melt depth needed (um) = H_eff * (1 + margin), margin 0.2")
for k, phi in cases.items():
    print(f"  {k}: {h/phi*1.2:.0f} um vs 30*1.2 = {h*1.2:.0f} um nominal-based; factor {1/phi:.2f}")
# Gap vs particle size
for name, d in {"D50 37": 37, "D50 45": 45, "D90 55": 55, "D90 60": 60, "max 63": 63}.items():
    print(f"  piston step 30 / {name} = {h/d:.2f}; H_eff(0.5) / {name} = {h/0.5/d:.2f}")
# recoat time
L = 112 + 51 + 0  # blade stroke assumption: plate length 112 mm plus margin; both pass lengths
for v in (26, 50, 80, 100):
    for stroke in (112 + 20, 2 * (112 + 20)):
        print(f"  v {v} mm/s stroke {stroke} mm: {stroke/v:.1f} s")
print("26 mm/s is", 26/80, "of the 80 mm/s DEM/X-ray upper bound; commercial recoaters ~100-300 mm/s (from memory)")
