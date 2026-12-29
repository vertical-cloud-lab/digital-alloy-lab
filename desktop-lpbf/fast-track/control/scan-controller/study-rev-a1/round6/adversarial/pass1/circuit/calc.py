"""Hand calculations for the round 6 gate chain (adversarial pass 1, circuit). Every number printed is calculated
from data-sheet values and the resistor values in round6/design.py. 1 % resistors; the ICs' internal resistors
(U20 IN 200 k typical, U27 IN+ 230 k typical) have no stated tolerance, so 0.7x to infinity is swept."""
def par(*r):
    r = [x for x in r if x != float("inf")]
    return 1 / sum(1 / x for x in r)

INF = float("inf")
tol = 0.01
# input divider: R12 2.2k top, R39 10k bottom, U20 IN pull-down 200k typ
ratios_in = []
for r12 in (2200 * (1 - tol), 2200 * (1 + tol)):
    for r39 in (10000 * (1 - tol), 10000 * (1 + tol)):
        for rint in (140e3, 200e3, INF):
            lo = par(r39, rint)
            ratios_in.append(lo / (lo + r12))
print(f"GATE_IN/GATE_FINAL: {min(ratios_in):.4f} to {max(ratios_in):.4f} (nominal {par(10000,200e3)/(par(10000,200e3)+2200):.4f})")
print(f"  from a 1.65 V rail, worst: {1.65*max(ratios_in):.3f} V against U20 VINH min 1.6 V")
print(f"  request at 3.135 V (U57 high ~3.10 V at ~1.6 mA), worst low ratio: {3.10*min(ratios_in):.3f} V against VINH max 2.0 V")
# output divider: R31 10k top, R33 4.7k bottom, U27 IN+ pull-down 230k typ
ratios_out = []
for r31 in (10000 * (1 - tol), 10000 * (1 + tol)):
    for r33 in (4700 * (1 - tol), 4700 * (1 + tol)):
        for rint in (161e3, 230e3, INF):
            lo = par(r33, rint)
            ratios_out.append(lo / (lo + r31))
print(f"GATE_L/U20 OUT: {min(ratios_out):.4f} to {max(ratios_out):.4f}")
print(f"  2.1 V clamp worst: {2.1*max(ratios_out):.3f} V against U27 VIN_L min 1.0 V")
print(f"  11.0 V request worst: {11.0*min(ratios_out):.3f} V against U27 VIN_H max 2.4 V")
# step 7b: 470 ohm from +3V3 to GATE_IN with U57 driving low
for v in (3.3, 3.135):
    load = par(2200, 10000, 200e3)
    g = v * load / (470 + load)
    print(f"step 7b GATE_IN at +3V3 {v} V with U57 low: {g:.3f} V")
# step 8 instrument error: two scope channels, each +/-3 % of a reading taken near 1/2 of full scale -> about +/-6 %
lo, hi = min(ratios_out), max(ratios_out)
for e in (0.03, 0.06):
    print(f"GATE_L ratio as measured with +/-{e*100:.0f} % ratio error: {lo*(1-e):.3f} to {hi*(1+e):.3f} (window 0.30-0.33)")
lo, hi = min(ratios_in), max(ratios_in)
for e in (0.03, 0.06):
    print(f"GATE_IN ratio as measured with +/-{e*100:.0f} % ratio error: {lo*(1-e):.3f} to {hi*(1+e):.3f} (window 0.78-0.84)")
# step 8 with a meter during the 1 kHz, 50 % train of bring-up step 5: GATE_L averages half its top, +12V_L is DC
print(f"GATE_L/+12V_L read as DC averages during a 50 % pulse train: {0.5*0.3153:.3f}")
# faults step 8 must separate
print("fault ratios: R12 bridged 1.000; R39 open", round(200e3/(200e3+2200),3), "; R31 bridged 1.000; R33 open",
      round(230e3/(230e3+10000),3))
# U20 pins 7-8 bridged: clamp carries PS2's current
for i in (0.2, 0.4, 0.62):
    v = 2.1 + max(0, i - 0.2) * 1.5
    print(f"U20 7-8 bridged, {i:.2f} A from PS2: clamp about {v:.2f} V, {v*i:.2f} W in U20 (theta_JA 108.5 C/W -> +{v*i*108.5:.0f} K)")
# AOUT with Q1 on, DAC at full scale 2.5 V, gain 1 + 30.1/10
for rds in (7.5, 10.0, 13.5):
    print(f"AOUT with Q1 at {rds} ohm: {2.5*rds/(1000+rds)*(1+30.1/10):.3f} V")
