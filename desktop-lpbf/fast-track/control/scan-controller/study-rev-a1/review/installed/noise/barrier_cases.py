#!/usr/bin/env python3
"""How much of a transient between the box and the laser lands across the board's LASER barrier,
how long an optocoupler upset can then last, what a static discharge does to each isolated ground,
and how the board's 24 V return current divides between its ground paths.

Hand formulas only (capacitive division, charge sharing, exponential slopes, resistive division),
so that the ngspice run in false_gate.py and the Dec 17 SI study have a second, independent check.
Every input is labeled with where it comes from. Run:  python barrier_cases.py
Writes out/barrier_cases.json. Explained in NOISE.md.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- inputs
C_BARRIER = 23.8e-12     # F, LOGIC|LASER: PS2 20 pF, U23 1.5 pF, U20+U21 1.2 pF, planes 1.1 pF
#                          (sim/si/README.md, "Capacitance and current" table; data sheet + simulated)
C_TIE = 4.7e-9           # F, the proposed GND_L to chassis capacitor (same value as C32 on the HEAD side)
C_CABLE_PER_M = 100e-12  # F/m, laser lead's conductors to its own shield (estimate: 2 pairs under a braid)
L_LEAD = (1.35, 3.0)     # m, laser lead: 1.35 m in the Dec 17 fields model; 3 m as an upper bound
C_LASER_ISO = 50e-12     # F, laser's isolated input group to its chassis (estimate; not in IPG's guide)

# IEC 61000-4-4 pulse: 5 ns rise, 50 ns wide at half height (standard). A double exponential with
# those two figures has a decay constant of about 50 ns / ln 2 minus the rise.
T_RISE = 5e-9
TAU_FALL = (50e-9 - T_RISE) / math.log(2.0)
T_RECOVER = 100e-9       # s, optocoupler output back to "high" after the upset ends: its propagation
#                          delay limit, 75 ns at 25 C and 100 ns over temperature (data sheets)
T_LASER = 20e-6          # s, IPG modulation input, "typical response time" (YLR guide, Table 2-6)

CMTI = {"1 kV/us (Vishay, Avago 6N137 minimum; Everlight gives none)": 1e9,
        "5 kV/us (EL2601 minimum)": 5e9,
        "10 kV/us (EL2611 minimum)": 10e9}

ESD_C = 150e-12          # F, IEC 61000-4-2 generator
ESD_V = (4e3, 8e3)       # V, contact discharge at the generic industrial level and at level 4
GAP_MM = 0.95            # mm, smallest copper gap across the barrier, at PS2's pins (sim/si/README.md)
# Breakdown of a 0.95 mm air gap between pads: about 3 kV/mm is the usual design figure for small gaps
# at sea level; the site is at 85.5 kPa, which lowers it by roughly the pressure ratio (estimate).
V_GAP = 3.0e3 * GAP_MM * 85.5 / 101.3


def barrier_fraction(shield_at_box, tie, laser_commons_earthed, lead_m):
    """Fraction of a fast voltage step between the laser's chassis and the box that appears between
    GND_L and the board's GND (which is the box, through R37). Capacitive division; inductance and
    the braid's transfer impedance are left out, so 0 means "small", not zero."""
    c_box = C_BARRIER + (C_TIE if tie else 0.0)          # GND_L to the box side
    c_cab = C_CABLE_PER_M * lead_m
    if laser_commons_earthed:
        return None        # not a capacitive divider: see lc_slope()
    # isolated inputs: GND_L floats between the laser (through its isolation capacitance, plus the
    # lead's capacitance to a shield bonded at the laser) and the box (barrier, tie, plus the lead's
    # capacitance to a shield bonded at the box)
    if shield_at_box:
        c_box += c_cab
        c_laser = C_LASER_ISO
    else:
        c_laser = C_LASER_ISO + c_cab
    return c_laser / (c_laser + c_box)


L_LEAD_PER_M = 1.0e-6    # H/m, one conductor of the lead against the box and the building's earth (estimate)
R_LEAD = 2.0             # ohm, lead plus the laser's source resistance at these frequencies (estimate)


def lc_slope(v_step, tie, lead_m):
    """Laser commons tied to the laser's chassis, and no shield bonded at both ends to shunt the two
    chassis together: the step drives GND_L through the lead's inductance into the barrier (and tie)
    capacitance. An LC low-pass hit by a step slews at up to V * w0 and rings at f0 with Q."""
    c = C_BARRIER + (C_TIE if tie else 0.0)
    l = L_LEAD_PER_M * lead_m
    w0 = 1.0 / math.sqrt(l * c)
    slope = min(v_step * w0, v_step / T_RISE)
    return dict(slope_kV_per_us=slope / 1e9, f0_MHz=w0 / (2 * math.pi) / 1e6,
                Q=math.sqrt(l / c) / R_LEAD, ring_us=(math.sqrt(l / c) / R_LEAD) / (math.pi * w0 / (2 * math.pi)) * 1e6)


def upset_time(v_step, frac, cmti):
    """Longest time one fast-transient pulse of height v_step can hold the optocoupler's output
    wrong: the rise, plus the part of the fall whose slope is above the part's limit, plus recovery.
    Returns 0 if the slope never exceeds the limit."""
    v = v_step * frac
    t = 0.0
    if v / T_RISE > cmti:
        t += T_RISE
    s0 = v / TAU_FALL                 # slope at the start of the fall
    if s0 > cmti:
        t += TAU_FALL * math.log(s0 / cmti)
    return t + T_RECOVER if t > 0 else 0.0


def main():
    out = dict(label="model (hand formulas); inputs labeled in barrier_cases.py",
               inputs=dict(C_barrier_pF=C_BARRIER * 1e12, C_tie_nF=C_TIE * 1e9,
                           C_cable_pF_per_m=C_CABLE_PER_M * 1e12, C_laser_iso_pF=C_LASER_ISO * 1e12,
                           t_rise_ns=T_RISE * 1e9, tau_fall_ns=TAU_FALL * 1e9,
                           t_recover_ns=T_RECOVER * 1e9, t_laser_us=T_LASER * 1e6,
                           esd_C_pF=ESD_C * 1e12, gap_mm=GAP_MM, V_gap_V=V_GAP))

    # ---- 1. fraction across the barrier
    rows = []
    print("1. Fraction of a fast step between the laser and the box that lands across the barrier")
    for earthed in (False, True):
        for shield in (True, False):
            for tie in (False, True):
                for lm in L_LEAD:
                    f = barrier_fraction(shield, tie, earthed, lm)
                    rows.append(dict(laser_inputs="commons tied to the laser's chassis" if earthed
                                     else "isolated (IPG guide)",
                                     shield_bonded_at="box (and laser)" if shield else "laser end only, or no shield",
                                     tie_fitted=tie, lead_m=lm, fraction=f))
    for r in rows:
        if r["lead_m"] == L_LEAD[0] and r["fraction"] is not None:
            print(f"   {r['laser_inputs']:36s} shield at {r['shield_bonded_at']:30s} "
                  f"tie {'yes' if r['tie_fitted'] else 'no ':3s}: {100 * r['fraction']:6.2f} %  "
                  f"-> {r['fraction'] * 100.0 / T_RISE / 1e9:6.2f} kV/us per 100 V")
    rows = [r for r in rows if r["fraction"] is not None]
    for r in rows:
        r["slope_kV_per_us_per_100V"] = r["fraction"] * 100.0 / T_RISE / 1e9
    print("   laser commons tied to its chassis, no shield bonded at both ends (LC, per 100 V of step):")
    lc = []
    for tie in (False, True):
        for lm in L_LEAD:
            d = lc_slope(100.0, tie, lm)
            d.update(tie_fitted=tie, lead_m=lm)
            lc.append(d)
            print(f"     lead {lm:4.2f} m, tie {'yes' if tie else 'no '}: {d['slope_kV_per_us']:6.2f} kV/us, "
                  f"rings at {d['f0_MHz']:5.1f} MHz, Q about {d['Q']:4.1f} (decays in about {d['ring_us']:.1f} us)")
    out["earthed_commons_lc_per_100V"] = lc
    out["barrier_fraction"] = rows

    # ---- 2. upset time per pulse
    print("\n2. Longest optocoupler upset from one 5/50 ns pulse fully between the two grounds")
    ups = []
    for v in (500.0, 1000.0, 2000.0, 4000.0):
        for frac, name in ((1.0, "no tie, worst wiring"), (0.91, "no tie (Dec 17 SI: 91 %)"),
                           (0.005, "tie fitted (Dec 17 SI: 0.5 %)")):
            for cname, c in CMTI.items():
                t = upset_time(v, frac, c)
                ups.append(dict(V_step=v, case=name, fraction=frac, cmti=cname, upset_ns=t * 1e9,
                                times_shorter_than_laser=None if t == 0 else T_LASER / t))
    for u in ups:
        if u["V_step"] in (2000.0, 4000.0):
            x = "no upset" if u["upset_ns"] == 0 else f"{u['upset_ns']:5.0f} ns ({u['times_shorter_than_laser']:.0f}x under 20 us)"
            print(f"   {u['V_step']:6.0f} V, {u['case']:30s} {u['cmti'][:9]:9s}: {x}")
    out["upset_per_pulse"] = ups

    # ---- 3. duty of pulse trains
    print("\n3. Duty cycle of false gate during a pulse train (upset per pulse / period)")
    duty = []
    for name, period, upset in (("IEC burst at 5 kHz, 2 kV, 1 kV/us part", 200e-6, upset_time(2000, 1.0, 1e9)),
                                ("IEC burst at 100 kHz, 2 kV, 1 kV/us part", 10e-6, upset_time(2000, 1.0, 1e9)),
                                ("IEC burst at 100 kHz, 4 kV, 1 kV/us part", 10e-6, upset_time(4000, 1.0, 1e9)),
                                ("showering arc, 1 MHz, 100 ns upsets", 1e-6, 100e-9),
                                ("showering arc, 2 MHz, 200 ns upsets", 0.5e-6, 200e-9)):
            d = min(1.0, upset / period)
            duty.append(dict(case=name, period_us=period * 1e6, upset_ns=upset * 1e9, duty=d,
                             mean_gate_V=12.0 * d * 0.93))   # 12 V through R34 into the laser input model
            print(f"   {name:44s} upset {upset * 1e9:5.0f} ns, duty {100 * d:5.1f} %, "
                  f"mean gate {12.0 * d * 0.93:5.2f} V")
    out["train_duty"] = duty

    # ---- 4. static discharge onto each isolated ground
    print("\n4. Static discharge straight onto an isolated ground (charge sharing with 150 pF)")
    esd = []
    islands = [("GND_L, lead unplugged, no tie", C_BARRIER),
               ("GND_L, lead on (1.35 m, shield at the box), no tie", C_BARRIER + C_CABLE_PER_M * 1.35),
               ("GND_L with the 4.7 nF tie", C_BARRIER + C_TIE),
               ("GND_H as built (C32 4.7 nF, R23 1 M)", 25.1e-12 + 4.7e-9)]
    for name, c in islands:
        for v in ESD_V:
            vi = v * ESD_C / (ESD_C + c)
            esd.append(dict(island=name, C_island_pF=c * 1e12, V_esd=v, V_island=vi,
                            exceeds_gap=vi > V_GAP))
            print(f"   {name:52s} {v / 1e3:.0f} kV -> {vi:6.0f} V  "
                  f"{'ABOVE' if vi > V_GAP else 'below'} the {V_GAP:.0f} V a 0.95 mm gap holds (estimate)")
    out["esd_islands"] = esd

    # ---- 5. where the board's 24 V return current flows
    print("\n5. Share of the board's 24 V return current in each ground path (DC, resistive)")
    rho20 = 0.0333           # ohm/m, 20 AWG copper (table value)
    r_0v = rho20 * 2.0       # scan_24v's 0 V core, 2.0 m cut length (wiring plan)
    r_strap = 0.0044 * 1.0 + 0.005   # 1 m of 4 mm2 (0.0044 ohm/m) plus two lug joints (estimate)
    r_usb = 0.23 * 2.0 / 2 + 0.03    # 2 m: 28 AWG ground (0.23 ohm/m) in parallel with a braid of
    #                                  similar resistance, plus contacts (estimate)
    paths = {"0 V core of scan_24v": r_0v, "PE strap through R37 (0 ohm)": r_strap,
             "USB ground and shield, if the Pi's ground is bonded to 0 V": r_usb}
    g = {k: 1 / v for k, v in paths.items()}
    for label, keys in (("R37 = 0 ohm, USB host grounded", list(paths)),
                        ("R37 = 0 ohm, USB host floating", list(paths)[:2]),
                        ("R37 = 1 Mohm, USB host grounded", [list(paths)[0], list(paths)[2]])):
        tot = sum(g[k] for k in keys)
        share = {k: g[k] / tot for k in keys}
        out.setdefault("return_current_share", []).append(dict(case=label, resistance_ohm={k: paths[k] for k in keys},
                                                               share=share))
        print(f"   {label}: " + ", ".join(f"{k}: {100 * s:.0f} %" for k, s in share.items()))

    # ---- 6. a floating +-15 V system: voltage on GND_H from supply leakage
    print("\n6. GND_H against the chassis if the head's 0 V is earthed nowhere (60 Hz, estimate)")
    c_y = 2 * 1e-9           # F, two Class II supplies, 1 nF primary to secondary each (estimate)
    v_open = 60.0            # V rms, half of 120 V for a balanced capacitive divider (estimate)
    w = 2 * math.pi * 60
    zs = 1 / (1j * w * c_y)                              # the supplies' leakage capacitance
    zt = 1 / (1 / 1e6 + 1j * w * 4.7e-9)                 # R23 1 M in parallel with C32 4.7 nF
    v = abs(v_open * zt / (zs + zt))
    z_src, z_par = abs(zs), abs(zt)
    i_leak = v_open / z_src
    out["floating_head_supply"] = dict(C_y_nF=c_y * 1e9, V_open_rms=v_open, Z_source_Mohm=z_src / 1e6,
                                       Z_tie_Mohm=z_par / 1e6, V_GND_H_rms=v, I_leak_uA=i_leak * 1e6)
    print(f"   source {z_src / 1e6:.2f} Mohm, R23 || C32 {z_par / 1e6:.2f} Mohm -> about {v:.0f} V rms "
          f"on GND_H, {i_leak * 1e6:.0f} uA available")

    # ---- 7. R37 as 1 Mohm with C51 10 nF in place of 0 ohm: what one fast-transient pulse does
    print("\n7. One IEC 61000-4-4 pulse into the 24 V port: GND against the box, by what joins them")
    c51 = 10e-9              # F, C51 as drawn (10 nF, 100 V, 0805, not fitted on rev A)
    l_wire = 2.0e-6          # H, the 2 m 0 V wire back to the cabinet's bond (estimate, 1 uH/m)
    l_bond = 10e-9           # H, R37, its vias and the standoff (estimate)
    t_rise, t_half = 5e-9, 50e-9
    tau = (t_half - t_rise / 2) / math.log(2)            # decay constant of a 5/50 ns pulse
    rows7 = {}
    for kv in (1.0, 2.0):
        i_pk = kv * 1e3 / 50.0                           # A, the generator's short-circuit current (50 ohm source)
        q = i_pk * (tau + t_rise / 2)                    # C, charge in one pulse
        v_c51 = q / c51                                  # V, if all of it lands on C51 before the 0 V wire can carry it
        f_ring = 1 / (2 * math.pi * math.sqrt(l_wire * c51))
        v_0ohm = l_bond * i_pk / t_rise                  # V, for the rise time only, across a solid bond
        rows7[f"{kv:.0f} kV"] = dict(I_peak_A=i_pk, charge_uC=q * 1e6, V_on_C51=v_c51, rings_at_MHz=f_ring / 1e6,
                                     V_spike_with_0_ohm=v_0ohm, spike_lasts_ns=t_rise * 1e9)
        print(f"   {kv:.0f} kV: {i_pk:.0f} A peak, {q * 1e6:.1f} uC -> {v_c51:.0f} V on a 10 nF C51 (100 V part), "
              f"ringing at {f_ring / 1e6:.1f} MHz with the 0 V wire; with 0 ohm: {v_0ohm:.0f} V for {t_rise * 1e9:.0f} ns")
    out["r37_option_one_eft_pulse"] = rows7

    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "barrier_cases.json").write_text(json.dumps(out, indent=1))
    print("\nwrote out/barrier_cases.json")


if __name__ == "__main__":
    main()
