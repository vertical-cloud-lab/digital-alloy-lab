"""A failed regulator seat venting at the line relief, in the 37 m3 enclosure, with and without fresh air.
Two flow laws: held at 950 std L/min until the cylinder is empty (the first figure in room_o2.py), and falling
with the cylinder's pressure (choked flow through a fixed seat is proportional to the upstream pressure).
Well mixed. Provo: one std L fills 1.178 room L. Checks the third re-read's row 5."""
import numpy as np
V = 37.0                      # m3
K = 1.178                     # room L per std L at 85.7 kPa
Q0 = 0.950 * K                # m3/min of argon at the start
CFM = 0.0283168
def run(qf_cfm, cyl_std_m3, decay, t_end=60.0, dt=0.001):
    qf = qf_cfm * CFM
    tau_c = cyl_std_m3 / 0.950            # min
    x, t = 0.209, 0.0                     # oxygen fraction
    xmin, tmin, t195, t_under, x10 = x, 0.0, None, 0.0, None
    while t < t_end:
        if decay:
            qa = Q0 * np.exp(-t / tau_c)
        else:
            qa = Q0 if t < tau_c else 0.0
        # air in at qf (20.9 %), argon in at qa, mixture out at qf + qa
        x += dt * (qf * 0.209 - (qf + qa) * x) / V
        t += dt
        if x < xmin: xmin, tmin = x, t
        if x < 0.195:
            t_under += dt
            if t195 is None: t195 = t
        if x10 is None and t >= 10.0: x10 = x
    return xmin * 100, tmin, t195, t_under, x10 * 100
print("| Fresh air, CFM | Cylinders behind the seat | Flow | Lowest oxygen, % | at minute | Under 19.5 % from minute | for, minutes | At minute 10, % |")
print("|---|---|---|---|---|---|---|---|")
for ncyl in (1, 2):
    for decay in (False, True):
        for qf in (0.0, 337.0, 391.0, 550.0):
            xm, tm, t195, tu, x10 = run(qf, 9.5 * ncyl, decay)
            print(f"| {qf:.0f} | {ncyl} | {'falls with the cylinder pressure' if decay else 'held at 950 std L/min'} | {xm:.2f} | {tm:.1f} | "
                  f"{'never' if t195 is None else f'{t195:.1f}'} | {tu:.1f} | {x10:.2f} |")
