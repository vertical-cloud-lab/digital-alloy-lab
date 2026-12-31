#!/usr/bin/env python3
"""Reference numbers for the pressure-reactor-check grader notes (not part of files/)."""
T = [20,100,150,180,200,220,240,250,260,270,280,290,300]
P = [0.023,1.014,4.76,10.03,15.55,23.20,33.47,39.76,46.92,55.03,64.17,74.42,85.88]
RHO = [998.2,958.4,917.0,887.0,864.7,840.2,813.6,799.1,783.6,767.9,750.3,732.1,712.1]
def lin(x, xs, ys):
    for (x0,y0),(x1,y1) in zip(zip(xs,ys), list(zip(xs,ys))[1:]):
        if x0 <= x <= x1: return y0 + (y1-y0)*(x-x0)/(x1-x0)
def T_full(mass_g, vfree):
    rho = mass_g/vfree*1000
    for (t0,r0),(t1,r1) in zip(zip(T,RHO), list(zip(T,RHO))[1:]):
        if r1 <= rho <= r0: return t0 + (t1-t0)*(r0-rho)/(r0-r1)
def r2(vfree, vliq=50.0, pc=40.0, Th=200.0, expand=True):
    m = vliq*0.9982
    vl = m/(lin(Th,T,RHO)/1000) if expand else vliq
    ph2 = pc*(vfree-vliq)/(vfree-vl)*(Th+273.15)/293.15
    return ph2, ph2 + lin(Th,T,P), vl
for vf in (94,100):
    ph2, pt, vl = r2(vf); print(f"R2 vfree {vf}: liquid {vl:.1f} mL, P_H2 {ph2:.1f}, total {pt:.1f} bar")
ph2, pt, _ = r2(94, expand=False); print(f"R2 no expansion: P_H2 {ph2:.1f}, total {pt:.1f}")
ph2, pt, _ = r2(94, pc=41.0); print(f"R2 40 barg (41 abs): total {pt:.1f}")
for vf in (94, 82, 100):
    print(f"R1 75 mL fill liquid-full at {T_full(75*0.9982, vf):.0f} C (free {vf} mL)")
for frac in (0.85, 0.90):
    for vf, Tm in ((94,280),(82,250),(82,280)):
        vl = frac*vf; m = vl*lin(Tm,T,RHO)/1000; print(f"max fill {frac:.0%} liquid at {Tm} C, free {vf}: {m/0.9982:.1f} mL")
for fill in (55, 60):
    vl = fill*0.9982/(lin(280,T,RHO)/1000); hs = 94-vl
    pa = 1.013*(94-fill)/hs*(553.15/293.15); print(f"R1 fill {fill} mL at 280 C: liquid {vl:.1f}, air {pa:.1f}, total {pa+64.17:.1f} bar")
FT = [22,100,150,200,250,300]; FF = [1.00,0.95,0.93,0.90,0.88,0.86]
for disc in (100,138,172):
    for th in (100,135,150,185):
        b = disc*lin(th,FT,FF); print(f"disc {disc} at {th} C: burst {b:.1f}; 60% {0.6*b:.1f}; 70% {0.7*b:.1f}; R2 94 -> {94/b:.0%}; R1 69 -> {69/b:.0%}")
b = 138*lin(135,FT,FF)
pmax = 0.6*b - 15.55; print(f"RD-18-2000 at 135 C, 60%: max total {0.6*b:.1f}, max H2 at T {pmax:.1f}, max charge {pmax/((44/36.28)*(473.15/293.15)):.1f} bar")
pmax = 0.7*b - 15.55; print(f"  70%: max charge {pmax/((44/36.28)*(473.15/293.15)):.1f} bar")
print("upper bound 172*1.05 =", 172*1.05, "; 207*? ok")
for g in (100,160,250): print(f"gauge 0-{g}: R2 94 bar = {94/g:.0%}, R1 69 bar = {69/g:.0%}")
