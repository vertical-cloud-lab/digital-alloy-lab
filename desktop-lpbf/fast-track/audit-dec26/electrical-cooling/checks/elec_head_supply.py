#!/usr/bin/env python3
"""The scan head's +-15 V: voltage window, ripple against SCANLAB's limit, and a filter that fits.

Run:  python elec_head_supply.py <out.json>

Makers' numbers used (each read for this audit, 2026-12-28):
  SCANLAB, hurrySCAN 10 Installation & Operation manual, Rev. 2.6 e, section 4.5 (p. 23): a balanced source of
    +-(15 + 1.5) V; "residual ripple should not exceed 10 mV" peak to peak; a supply with soft start; the supply's
    GND connected to the mains protective earth. (The 25 mm head's own manual was not found; SCANLAB's series
    data sheet gives the same +-(15 + 1.5) V for every hurrySCAN and at most 6 A for the 20-30 mm heads.)
  SCANLAB, "hurrySCAN 20, 25, 30: Standard-Steckerpositionen und -Pinbelegungen" (2021): XY2-100 POWER IN, 9-pin
    male D-sub: -15 V on 1, 2, 6; GND on 3, 7, 8; +15 V on 4, 5, 9.
  Mean Well HDR-150 spec sheet (file dated 2026-10-09): HDR-150-15 gives 8.55 A at 115 VAC (9.5 A at 230 VAC);
    ripple and noise 120 mVp-p max (20 MHz, with 0.1 uF and 47 uF at the probe); adjust 13.5-18 V; tolerance,
    line and load regulation +-1 % each; overload 105-135 %, hiccup below half voltage.
  Mean Well HDR-150-15 test report: ripple and noise measured 84 mVp-p; dynamic load (full to 50 % load, 50 % duty)
    560 mVp-p at 120 Hz and 450 mVp-p at 1 kHz.
"""
import cmath, json, math, sys

OUT = sys.argv[1]
res = {}

# ---- 1. the voltage window at the head -------------------------------------------------------------------------
V_MIN, V_MAX = 15.0, 16.5          # SCANLAB: +-(15 + 1.5) V
I_PEAK = 6.0                       # A a rail, SCANLAB's maximum for the 20-30 mm heads
R20AWG = 0.0333                    # ohm/m, 20 AWG copper at 20 C
L_CABLE = 2.4                      # m (shop/jan4-changes/power.csv: "2.4 m out and back" is its figure for the run)
r_rail = R20AWG * L_CABLE / 3      # three cores a rail (pins 4, 5, 9 or 1, 2, 6)
r_gnd = R20AWG * L_CABLE / 3       # three cores for GND (pins 3, 7, 8)
drop = I_PEAK * (r_rail + r_gnd)
# dynamic excursion: Mean Well's report, 4.75 A step at 230 VAC -> 450-560 mVp-p, i.e. about -225 to -280 mV on
# the load step up. Scaled linearly to a 6 A step (an estimate; the galvos' own capacitors take the first part).
dyn_dip = 0.280 * I_PEAK / 4.75
dyn_over = 0.280 * I_PEAK / 4.75
window = {}
for vset in (15.0, 15.31, 15.6, 15.9, 16.0, 16.2):
    tol = 0.01 * vset                                # setting drift, line and load regulation: take 1 %
    v_low = vset - tol - drop - dyn_dip              # peak current, on the dip
    v_high = vset + tol + dyn_over                   # load thrown off
    window["%.2f" % vset] = dict(head_min_V=round(v_low, 2), head_max_V=round(v_high, 2),
                                 below_15=v_low < V_MIN, above_16_5=v_high > V_MAX)
res["window"] = dict(cable_ohm_per_rail_and_return=round(r_rail + r_gnd, 4), drop_at_6A_V=round(drop, 3),
                     dynamic_dip_V=round(dyn_dip, 3), by_set_point=window)

# The cable's real length. 2.4 m is the change list's figure. PR 506's field-cables.csv routes the cable at 2.53 m
# and cuts 3.0 m, and its wire list adds 14 AWG panel wires from each supply to the terminal strip (900-1 1.14 m,
# 901-1 1.12 m for the +15 V rail). The same worst-case sum (1 % each way, the cable's drop, the supply's dip)
# for each, as the lowest and highest set point that keeps the head between 15.0 and 16.5 V.
# The cable is the one the Jan 4 list buys (row L6 B0044: AutomationDirect A3092012-1, 12 x 20 AWG, three cores a
# rail and three for GND). PR 506's field-cables.csv row pm15 still names "3 x 1.5 mm2 + shield", with no core map;
# one 1.5 mm2 core a conductor would be about 13.3 mohm/m (class 5), so worse again, and it does not fit a D-sub's
# solder cup, which is why the change list replaced the 16 AWG cable.
R14AWG, PANEL_M = 0.00828, 1.14 + 1.12
by_cable = {}
for name, r_loop in (("change list: 2.4 m of cable", 2 * R20AWG * 2.4 / 3),
                     ("PR 506 as routed: 2.53 m of cable + 2.26 m of 14 AWG in the panel", 2 * R20AWG * 2.53 / 3 + R14AWG * PANEL_M),
                     ("PR 506's cut length used whole: 3.0 m + the panel wires", 2 * R20AWG * 3.0 / 3 + R14AWG * PANEL_M)):
    d = I_PEAK * r_loop
    lo = (V_MIN + d + dyn_dip) / 0.99
    hi = (V_MAX - dyn_over) / 1.01
    by_cable[name] = dict(loop_mohm=round(1e3 * r_loop, 1), drop_at_6A_V=round(d, 3),
                          head_min_at_15p90_V=round(15.90 * 0.99 - d - dyn_dip, 2),
                          head_max_at_15p90_V=round(15.90 * 1.01 + dyn_over, 2),
                          set_point_min_V=round(lo, 2), set_point_max_V=round(hi, 2),
                          window_open=lo <= hi)
res["window"]["by_cable_length"] = by_cable

# ---- 2. ripple at the head ---------------------------------------------------------------------------------------
RIPPLE_SPEC, RIPPLE_MEAS, LIMIT = 0.120, 0.084, 0.010      # Vp-p
res["ripple"] = dict(supply_spec_mVpp=120, supply_measured_mVpp=84, scanlab_limit_mVpp=10,
                     over_limit_spec=RIPPLE_SPEC / LIMIT, over_limit_measured=RIPPLE_MEAS / LIMIT)

def par(*z):
    return 1 / sum(1 / x for x in z)

def atten(f, L_add=0.0, R_add=0.0, C_add=0.0, esr_add=0.03, C_head=0.0, esr_head=0.05, i_load=2.0):
    """|V_head / V_supply| at frequency f for: supply -> (L_add, R_add) -> C_add to GND -> cable -> head.
    The head is its (unknown) input capacitance in parallel with a resistive load of 15 V / i_load."""
    w = 2 * math.pi * f
    l_cable = 0.7e-6 * L_CABLE                     # loop inductance of a multicore, about 0.7 uH/m (estimate)
    z_cable = (r_rail + r_gnd) + 1j * w * l_cable
    z_load = 15.0 / i_load
    z_head = z_load if C_head == 0 else par(z_load, esr_head + 1 / (1j * w * C_head))
    z_after = z_cable + z_head
    if C_add > 0:
        z_c = esr_add + 1 / (1j * w * C_add)
        z_node = par(z_c, z_after)
    else:
        z_node = z_after
    z_ser = R_add + 1j * w * L_add
    v_node = z_node / (z_node + z_ser) if (L_add or R_add) else 1.0
    return abs(v_node * z_head / z_after)

cases = {
    "as designed: cable only, head capacitance unknown (taken as 0)": dict(),
    "as designed, if the head has 470 uF a rail inside": dict(C_head=470e-6),
    "as designed, if the head has 2200 uF a rail inside": dict(C_head=2200e-6),
    "filter A at the cabinet: 4.7 uH (10 A) + 4700 uF low-ESR (20 mohm)": dict(L_add=4.7e-6, R_add=0.005, C_add=4700e-6, esr_add=0.02),
    "filter A, head with 470 uF inside": dict(L_add=4.7e-6, R_add=0.005, C_add=4700e-6, esr_add=0.02, C_head=470e-6),
    "filter B at the cabinet: 22 uH + 2200 uF (30 mohm)": dict(L_add=22e-6, R_add=0.010, C_add=2200e-6, esr_add=0.03),
    # added in the retry run: E3's fix as ordered, at the head's end of the cable (the time-domain models' ESR)
    "fix: one 2200 uF (30 mohm) a rail at the head's end": dict(C_head=2200e-6, esr_head=0.030),
    "fix: two 2200 uF (30 mohm each) a rail at the head's end": dict(C_head=4400e-6, esr_head=0.015),
}
freqs = (120.0, 1e3, 65e3, 130e3)
rip = {}
for name, kw in cases.items():
    row = {}
    for f in freqs:
        a = atten(f, **kw)
        row["%g Hz" % f] = dict(gain=round(a, 4), at_head_mVpp_from_84=round(1e3 * RIPPLE_MEAS * a, 2),
                                at_head_mVpp_from_120=round(1e3 * RIPPLE_SPEC * a, 2))
    # resonance of the added LC and its Q (a ringing filter in the servo's band is worse than ripple)
    if kw.get("L_add") and kw.get("C_add"):
        f0 = 1 / (2 * math.pi * math.sqrt(kw["L_add"] * kw["C_add"]))
        z0 = math.sqrt(kw["L_add"] / kw["C_add"])
        q = z0 / (kw["R_add"] + kw["esr_add"])
        row["LC"] = dict(f0_Hz=round(f0), Z0_mohm=round(1e3 * z0, 1), Q=round(q, 2),
                         ring_on_a_5A_step_mV=round(1e3 * 5.0 * z0, 0))
    rip[name] = row
res["ripple"]["cases"] = rip
res["ripple"]["note"] = ("Switching ripple sits at the supply's switching frequency (tens of kHz and up; not published "
                         "for the HDR-150). The 120 Hz column is line ripple, which no small LC removes: the supply's "
                         "regulation has to, and the 84 mVp-p measured is the sum of both.")
json.dump(res, open(OUT, "w"), indent=1)

print("cable: %.1f mohm out and back a rail; drop at 6 A %.2f V; dynamic dip taken as %.2f V" % (1e3 * (r_rail + r_gnd), drop, dyn_dip))
for k, v in window.items():
    print("  set %s V -> head sees %.2f to %.2f V %s%s" % (k, v["head_min_V"], v["head_max_V"],
          "BELOW 15.0 " if v["below_15"] else "", "ABOVE 16.5" if v["above_16_5"] else ""))
print("ripple: supply 84 mVp-p measured, 120 max; SCANLAB's limit 10: %.0f to %.0f times over" % (RIPPLE_MEAS / LIMIT, RIPPLE_SPEC / LIMIT))
for name, row in rip.items():
    print(" ", name)
    print("     at the head, from 120 mVp-p at the supply:", ", ".join("%s: %s mV" % (f, row[f]["at_head_mVpp_from_120"]) for f in row if f != "LC"))
    if "LC" in row: print("     LC:", row["LC"])
