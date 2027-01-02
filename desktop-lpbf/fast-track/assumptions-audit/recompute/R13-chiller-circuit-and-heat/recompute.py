"""R13 recompute: chiller circuit, pump pressure, room heat. Inputs cited in result.md."""
import math
RHO, CP = 1.18, 1005.0          # air at ~25 C, J/kg/K
CFM = 0.000471947               # m3/s per CFM
V = 37.0                        # enclosure m3 (given)

print("== 1/2 electrical (TEYU CW-6000 family table, 110 V 60 Hz DN column) ==")
V_N = 110.0
Imax_tbl = 17.4                 # top of 'Current 7.5~17.4 A'
P_max = 1690.0                  # 'Max. power consumption 1.69 kW'
I_from_P = P_max / V_N
print(f"I at max power, 110 V, PF=1: {I_from_P:.1f} A ; PF 0.9: {I_from_P/0.9:.1f} A")
for breaker in (15, 20):
    print(f"{breaker} A circuit: 80% limit = {0.8*breaker:.0f} A (NEC 210.23(A)(1)/440.54 style cord-and-plug limit)")
for name, I in (("table low 7.5", 7.5), ("max-power/110V", I_from_P), ("table top", Imax_tbl)):
    print(f"  load {name} = {I:.1f} A -> {I/20*100:.0f}% of a 20 A breaker; <=16 A? {I<=16}")
# 240 V alternative (BN column 2.8-8.8 A at 60 Hz, 220-240 V; max power 1.54 kW)
print(f"BN 240 V: 1.54 kW/230 V = {1540/230:.1f} A ; table top 8.8 A -> {8.8/16*100:.0f}% of 16 A on a 20 A")
print(f"Compressor 0.97 kW at 110 V alone: {970/110:.1f} A (PF1)")

print("\n== 3 pump pressure ==")
for lift in (28, 53):
    print(f"older manual DN max lift {lift} m = {lift*9.80665e3*1000/1e5/1000:.2f} bar")  # rho g h
for p in (2.7, 2.8, 4.0):
    print(f"current web table candidate {p} bar; margin to 3.5 bar = {3.5-p:+.1f} bar")
# Dead-head: pump shut-off head ~ max pressure. Inlet pressure at laser = P_shutoff - line loss; with
# branch closed no flow so no loss.
for P in (2.7, 4.0, 5.2):
    print(f"shut-off {P} bar vs 3.5: exceed by {P-3.5:+.1f} bar -> relief/regulator set ~3.0 bar needed: {P>3.0}")

print("\n== 4 heat and enclosure temperature ==")
def dewpoint(T, RH):
    a,b=17.62,243.12
    g=math.log(RH/100)+a*T/(b+T); return b*g/(a-g)
# laser: wall-plug efficiency unverified: 400 W out at 25-40% (from memory) -> electrical 1.0-1.6 kW.
cases = {
 "low":      dict(laser_el=1000, out=400, chiller_el=1000, air_frac=0.05),
 "expected": dict(laser_el=1300, out=400, chiller_el=1300, air_frac=0.05),
 "high":     dict(laser_el=1600, out=400, chiller_el=1690, air_frac=0.10),
}
print("Heat into enclosure if chiller INSIDE: all laser electrical (output ends in beam dump/part, all as heat) + chiller electrical")
for k,c in cases.items():
    q_in = c["laser_el"] + c["chiller_el"]
    # chiller OUTSIDE: only convective/radiated fraction of laser + head heat to air
    q_out = c["air_frac"]*c["laser_el"]
    # warm-water loads: laser waste (el-out)+ dump(out)=el to water ; chiller sheds that + its compressor
    print(f"  {k}: chiller inside {q_in/1e3:.2f} kW ; chiller outside {q_out:.0f} W")
    c["q_in"],c["q_out"]=q_in,q_out
print("Steady dT = Q/(rho cp Vdot + UA)")
UAs = {"UA=0 (adiabatic)":0.0,"UA=100 W/K (50 m2,U 2)":100.0,"UA=250 W/K (50 m2,U 5)":250.0}
for flow in (50,100,300,600,1000):
    Vd = flow*CFM
    ventW = RHO*CP*Vd
    print(f" fresh air {flow} CFM = {Vd*1000:.0f} L/s, {ventW:.0f} W/K")
    for ua_name,UA in UAs.items():
        row=[]
        for k,c in cases.items():
            row.append(f"{k} in {c['q_in']/(ventW+UA):5.1f} K/ out {c['q_out']/(ventW+UA):4.1f} K")
        print(f"    {ua_name}: "+"; ".join(row))
# airflow needed to hold chiller-inside rise to 3 K (room 23 -> 26)
for k,c in cases.items():
    need = c["q_in"]/3/(RHO*CP)/CFM
    need_ua = max(0,(c["q_in"]/3-100)/(RHO*CP))/CFM
    print(f" {k}: air to hold +3 K, UA=0: {need:.0f} CFM ; with UA=100 W/K: {need_ua:.0f} CFM")
# thermal time constant, adiabatic, air only (+ say 5x mass of contents)
m=RHO*V
for k,c in cases.items():
    print(f" {k}: adiabatic air-only heating rate {c['q_in']/(m*CP)*60:.1f} K/min ; (x5 thermal mass) {c['q_in']/(5*m*CP)*60:.2f} K/min")
# dehumidifier recirculation 337-391 CFM: air changes
for f in (337,391):
    print(f" recirc {f} CFM = {f*CFM*3600/V:.1f} air changes/h")
print("\nDew point (Magnus) vs laser water ~21-25 C (YLR-500 sheet; from-memory for -SM)")
for T in (20,23,26):
    print(" T=%d C: "%T + ", ".join(f"RH {rh}% dp {dewpoint(T,rh):.1f}" for rh in (40,50,60,70,80)))
for tw in (20,21,25):
    # RH at which dew point equals water temp for room 26 C
    rh=100*math.exp(17.62*tw/(243.12+tw)-17.62*26/(243.12+26))
    print(f" water {tw} C: condensation on cold lines if room 26 C RH >= {rh:.0f}%")
print("\nChiller capacity check: 3.14 kW nominal (at 20-25 C? vs loads) ; load 0.9-2.0 kW:")
for L in (1000,1700,2000):
    print(f"  load {L} W = {L/3140*100:.0f}% of capacity")
