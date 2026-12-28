#!/usr/bin/env python3
"""Where the process gas goes if the door-top purge vent is left open during a build.

Written for the Dec 26 audit (issue 663); imports nothing from the repo.

The vent (PR 506, wiring/GAS.md section 4, 2837a3a): a 3/8 in. tube bulkhead union through the door's top, a
3/8 in. ball valve (Cv 1.5 class) and a 50 mm stub that ends in the room. It is a hand valve with no switch.
The exhaust: collector, tube, HEPA, a check valve that cracks at about 0.10 psi (6.9 mbar), then the hood.

Two paths in parallel from the box; solve for the box pressure at which their flows add up to the feed.
"""
import math

RHO = 1.38            # kg/m3, argon at Provo's 85.6 kPa + box pressure, about 300 K
CV_VALVE = 1.5
BORE_D = 7.1e-3       # m, a 3/8 in. tube fitting's through-bore (Swagelok SS-600 class: 0.28 in.)
K_BORE = 1.5          # entrance 0.5 + exit to the room 1.0, on the bore's velocity
CRACK = 690.0         # Pa, the check valve's cracking pressure (0.10 psi)


def dp_vent(q_lpm):
    q = q_lpm / 60000.0
    # Cv: gpm of water at 1 psi. dp = 6895 Pa * (rho/998) * (Q / (Cv * 6.309e-5 m3/s))^2
    dp_valve = 6895.0 * (RHO / 998.0) * (q / (CV_VALVE * 6.309e-5)) ** 2
    v = q / (math.pi * BORE_D ** 2 / 4)
    return dp_valve + K_BORE * 0.5 * RHO * v ** 2


def q_exhaust(p_box, k_exh):
    """Flow (L/min) through the exhaust at box pressure p_box (Pa): shut below the crack, quadratic above."""
    if p_box <= CRACK:
        return 0.0
    return math.sqrt((p_box - CRACK) / k_exh)


def split(q_feed, exh_flow_dp_at_86):
    k_exh = exh_flow_dp_at_86 / 86.0 ** 2            # Pa per (L/min)^2 on top of the crack
    lo, hi = 0.0, 1e5
    for _ in range(200):
        mid = (lo + hi) / 2
        # vent flow at this pressure: invert dp_vent (quadratic in q)
        qv = q_feed * math.sqrt(mid / dp_vent(q_feed)) if mid > 0 else 0.0
        if qv + q_exhaust(mid, k_exh) > q_feed:
            hi = mid
        else:
            lo = mid
    p = (lo + hi) / 2
    qv = q_feed * math.sqrt(p / dp_vent(q_feed))
    return p, qv, q_feed - qv


print(f"vent alone: {dp_vent(20) / 100:.1f} mbar at the 20 L/min purge, {dp_vent(27) / 100:.1f} at 27, {dp_vent(86) / 100:.1f} at 86 L/min")
print(f"  (the repo counts the valve only: 1.2 mbar at 20 and 23 at 86; the fitting's 7.1 mm bore adds the rest)")
print()
print(f"{'bed and feed':<26}{'exhaust flow drop at 86 L/min':>32}{'box, mbar':>11}{'out of the vent':>18}{'through the HEPA':>18}")
for bed, q in (("O40 bed, 27 L/min", 27.0), ("T3 bed, 86 L/min", 86.0)):
    for dp86 in (800.0, 400.0, 1270.0):
        p, qv, qe = split(q, dp86)
        print(f"{bed:<26}{dp86 / 100:>26.1f} mbar{p / 100:>11.1f}{qv:>10.0f} L/min ({qv / q:>4.0%}){qe:>8.0f} L/min")
print()
print("normal running for comparison (vent shut): box = crack + flow drop:")
for bed, q in (("O40 bed, 27 L/min", 27.0), ("T3 bed, 86 L/min", 86.0)):
    for dp86 in (800.0, 400.0, 1270.0):
        print(f"  {bed}: {(CRACK + dp86 * (q / 86.0) ** 2) / 100:.1f} mbar")
