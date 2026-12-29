# Quick check (my estimate): enclosure O2 with fresh air and a failed-open regulator.
import math
V = 37.0                      # m3
CFM = 0.0283168               # m3/min per CFM
Qa0 = 1.119                   # m3/min of argon in the room (950 std L/min at Provo)
cyl = 11.2                    # m3 in the room per cylinder
def run(Qf_cfm, decay):
    Qf = Qf_cfm * CFM
    dt = 0.001
    t = 0.0; a = 0.0; used = 0.0
    amin = 0.0; t195 = None; tmin = 0
    while used < cyl * 0.999 and t < 120:
        Qa = Qa0 * math.exp(-t / (cyl / Qa0)) if decay else Qa0
        a += dt * (Qa * (1 - a) - Qf * a) / V
        used += Qa * dt
        t += dt
        o2 = 20.9 * (1 - a)
        if t195 is None and o2 <= 19.5: t195 = t
        if a > amin: amin = a; tmin = t
        if abs(t - 10) < dt / 2: o10 = o2
    return dict(Qf=Qf_cfm, decay=decay, t195=None if t195 is None else round(t195, 2),
                o2_min=round(20.9 * (1 - amin), 2), t_min=round(tmin, 1), t_end=round(t, 1))
for q in (0, 337, 391, 550):
    for d in (False, True):
        print(run(q, d))
print("steady 337:", round(20.9 * 337 * CFM / (337 * CFM + Qa0), 2), " steady 391:", round(20.9 * 391 * CFM / (391 * CFM + Qa0), 2))
# Swagelok choked-flow check
q = 0.471 * 22.67 * 0.042 * 2015 / math.sqrt((39.948 / 28.96) * 528)
print("choked scfm", round(q, 2), "std L/min", round(q * 28.317, 0))
print("lid force at 60 mbar, N:", round(6000 * 0.084), round(6000 * 0.4064 * 0.3048))
print("cooling:", round(857 * 40 / 333, 1), "mbar")
