"""Do the three leak-test pass marks agree? (finding C-11)

PR 506 (2837a3a) wiring/GAS.md section 7: +5.0 -> +3.0 in. w.c. in at least 83 s (leak 0.1 L/min at +10 mbar).
PR 510 (bda5bdc) control/README.md monthly checks: from +10 mbar, closed, 10 min: decay <= 5 mbar.
Own model, no repo code: an isothermal box of volume V leaking through a fixed opening, flow ~ sqrt(dp):
    d(dp)/dt = -(p_room / V) * Q10 * sqrt(dp / 10 mbar)
"""
import json
import math

V_L = 23.5          # box gas volume (PR 506 wiring/out/gas-calc.md line 4)
P_ROOM = 860.0      # mbar, Provo
INWC = 2.4884       # mbar per in. w.c.


def t_fall(p0, p1, q10_lpm):
    """seconds to fall from p0 to p1 mbar with a leak of q10 L/min at +10 mbar"""
    k = P_ROOM / V_L * q10_lpm / 60.0 / math.sqrt(10.0)      # d(dp)/dt = -k sqrt(dp)
    return 2.0 * (math.sqrt(p0) - math.sqrt(p1)) / k


def q10_for(p0, p1, t_s):
    return 2.0 * (math.sqrt(p0) - math.sqrt(p1)) / t_s * math.sqrt(10.0) * 60.0 * V_L / P_ROOM


out = {
    "PR506_mark_s_at_0.1_Lpm": round(t_fall(5 * INWC, 3 * INWC, 0.1), 1),
    "box_at_PR506_limit_10_to_5_mbar_s": round(t_fall(10, 5, 0.1), 1),
    "box_at_PR506_limit_10_to_0_mbar_s": round(t_fall(10, 0, 0.1), 1),
    "PR510_mark_as_leak_Lpm_at_10mbar": round(q10_for(10, 5, 600), 4),
    "ratio_PR506_to_PR510_leak": round(0.1 / q10_for(10, 5, 600), 1),
}
print(json.dumps(out, indent=1))
