"""R04: laser cooling water, dew point, loop set point. Self-contained; prints every number used in result.md."""
import math

def psat(T):  # Magnus, kPa, over water (Alduchov & Eskridge 1996: a=17.625, b=243.04 C)
    return 0.61094 * math.exp(17.625 * T / (T + 243.04))
def dew(T, RH):
    g = math.log(RH / 100) + 17.625 * T / (T + 243.04)
    return 243.04 * g / (17.625 - g)

print("== Pressure at 1390 m (ISA barometric formula)")
P = 101.325 * (1 - 2.25577e-5 * 1390) ** 5.25588
print(f"P = {P:.1f} kPa  (dew point from RH does not depend on P; humidity ratio does)")
for T, RH in [(26, 70), (26, 60), (26, 50), (24, 50), (22, 50), (22, 40), (20, 70), (20, 40), (20, 30)]:
    w = 0.622 * RH / 100 * psat(T) / (P - RH / 100 * psat(T))
    print(f"T={T} C RH={RH}%  dew={dew(T, RH):5.1f} C  w={w*1000:.1f} g/kg")

print("\n== Heat load (power balance; IPG label: 200-240 VAC 10 A)")
# IPG YLR-1000-K spec G22-29704: max 2500 W typ/3000 W max electrical for 1 kW (wall-plug ~ 33-40%); chiller 2 kW
print("YLR-1000-K: chiller capacity 2 kW for 1 kW laser; max elec 3.0 kW -> heat max = 3.0-1.0 = 2.0 kW (matches)")
for name, eta in [("low heat (eta 40%)", 0.40), ("expected (eta 30%)", 0.30), ("high heat (eta 20%)", 0.20)]:
    pel = 400 / eta
    heat = pel - 400
    print(f"{name}: elec {pel:.0f} W, heat {heat:.0f} W, to water (90%) {0.9*heat:.0f} W")
print("Label cap: 230 V x 10 A = 2300 VA max -> heat <= ~1900 W (upper bound)")
# idle: emitters off, electronics, pump diode drivers standby
idle = {"low": 100, "expected": 200, "high": 350}
print("idle heat to water (W):", idle, "(estimate; no IPG number found)")
rho, cp = 998.0, 4182.0  # water ~22 C
def flow_lpm(Q, dT): return Q / (rho * cp * dT) * 1000 * 60
print("\n== Flow needed (L/min) for dT")
for Q in [200, 800, 1200, 1900, 2000]:
    print(f"Q={Q:5d} W: " + "  ".join(f"dT={d}K -> {flow_lpm(Q, d):.2f}" for d in (1, 2, 3, 5)))
print("YLR-1000-K rated 8 L/min, 2 kW -> dT =", round(2000 / (rho * cp * 8 / 60000), 1), "K")
print("Scan head aperture water: assume <= 50 W, ~0.5-1 L/min (unverified)")
print("Pump heat adds ~50-100 W to the loop, not the laser.")

print("\n== Heat exchanger check, building water 5.5-10 C, secondary 22 C setpoint")
for Tb in (5.5, 10, 14):
    for Q in (800, 1900):
        mb = Q / (cp * 3) # building flow at 3 K rise
        print(f"Tb={Tb} C Q={Q} W: LMTD ok if approach>=? building flow at 3K rise = {mb*60/rho*1000:.1f} L/min; secondary-in minus building-in = {22-Tb:.1f} K")

print("\n== Lowest safe inlet water temperature = max dew + margin, never below IPG min 21 C")
cases = {
 "no dehumidifier, hot humid summer room 26 C / 70% (atomizer maker limit)": (26, 70),
 "uncontrolled room 24 C / 60%": (24, 60),
 "enclosure dehumidified 26 C / 50%": (26, 50),
 "enclosure dehumidified 22 C / 40%": (22, 40),
}
for k, (T, RH) in cases.items():
    d = dew(T, RH)
    print(f"{k}: dew {d:.1f} C; +3 K margin -> {d+3:.1f} C; +5 K -> {d+5:.1f} C")
print("Provo outdoor dew points: winter -10..0 C, summer typically 2..12 C, monsoon peaks ~15-17 C (climatology, approximate).")
print("Outdoor air at 15 C dew point brought to 22 C room -> RH =", round(100 * psat(15) / psat(22)), "%")
print("Condensation safety line (RH at which dew = 21 C): T=26 ->", round(100 * psat(21) / psat(26)), "% ; T=24 ->", round(100 * psat(21) / psat(24)), "%")
print("RH at which dew = 18 C (inlet 21 minus 3 K margin?) T=26 ->", round(100 * psat(18) / psat(26)), "%; T=22 ->", round(100 * psat(18) / psat(22)), "%")
print("\n== Loop trips")
print("setpoint 22 C (IPG typ), control band 21-25 C")
print("low alarm 20.5 C, low trip (laser off) 19.5 C; high alarm 25.5, high trip 27 C")
print("Dew trip: low trip must exceed room dew point + 2 K; with 26 C/70% dew 20.0 -> low trip 22 would be needed; so keep enclosure <= 60% RH or interlock on dew point")
