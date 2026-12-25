"""Finding C3: does U27 (UCC27517) give a gate pulse while the laser side powers up or loses +5V_L with ARM true?

A behavioral model, stepped in time, of PS2's ramp, U22 (78L05), U21 (arm opto, LED lit), Q2, and U27's lockout and two
input Schmitt triggers. It is checked against a closed-form answer in the same file, written from the inequalities
alone. Every device number is from the data sheets noted in ../datasheets/LIMITS-logic-gate.md; what the data sheets
leave open (the match between U27's two input thresholds, the supply at which U21 starts to pull low, U22's drop while
it charges C36) is swept, not assumed.

Run: python u27_race.py            (writes out/u27_race.json and out/u27_race.png)
"""
from __future__ import annotations

import itertools
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

V12 = 12.3            # +12V_L at this load (estimate: B0512S near 55 % load)
C5L = 11.5e-6         # C36 10 uF + C38, C39, C40, C42, C47, C48 on +5V_L (design.py)
I_LIM = 0.10          # 78L05 can charge C36 with about 100 mA (data sheet output current)
RPD = 230e3           # UCC27517 IN+ pull-down, typical (data sheet block diagram; no tolerance)
HYS = 1.0             # UCC27517 input hysteresis, typical


def ratio(r33, rpd=RPD, r_gnd=None):
    """ARM_L / +5V_L with Q2 off: R33 against U27's pull-down, and an optional extra resistor to GND_L."""
    low = rpd if r_gnd is None else rpd * r_gnd / (rpd + r_gnd)
    return low / (low + r33)


def simulate(t_ramp, vdrop, v_on, vp, vn, v_op, k, vth_q2=1.2, direction="up", dt=0.2e-6):
    """Step the laser side through one supply ramp. Returns (pulse width in s, pulse amplitude in V).

    direction "up":   +12V_L ramps 0 -> V12 in t_ramp; +5V_L = clip(+12V_L - vdrop, 0, 5), slew-limited by C36.
    direction "5v_down": +12V_L stays at V12 (lockout released); +5V_L falls 5 -> 0 in t_ramp (U22 dropping out alone).
    vp, vn: rising thresholds of IN+ and IN-; the falling ones are HYS below. v_op: +5V_L at which U21 pulls NARM low.
    """
    n = int(t_ramp * 1.6 / dt)
    v5 = 0.0 if direction == "up" else 5.0
    uv = direction != "up"
    inp = direction != "up"         # IN+ reads high at the start of the falling case (armed)
    inn = direction != "up"         # IN- reads high (gate opto dark)
    width = 0.0
    amp = 0.0
    for i in range(n):
        t = i * dt
        if direction == "up":
            vdd = min(V12, V12 * t / t_ramp)
            target = min(5.0, max(0.0, vdd - vdrop))
            v5 = min(target, v5 + I_LIM / C5L * dt)
        else:
            vdd = V12
            v5 = max(0.0, 5.0 * (1 - t / t_ramp))
        if vdd >= v_on:
            uv = True
        elif vdd < v_on - 0.3:
            uv = False
        narm = 0.3 if v5 >= v_op else v5                 # U21's output: low once it works, else pulled to +5V_L
        arm_l = 0.0 if narm >= vth_q2 else k * v5         # Q2 inverts NARM; off -> R33 against the pull-down
        ngate = v5                                        # gate opto dark: R31 to +5V_L
        if arm_l >= vp:
            inp = True
        elif arm_l <= vp - HYS:
            inp = False
        if ngate >= vn:
            inn = True
        elif ngate <= vn - HYS:
            inn = False
        if uv and inp and not inn:
            width += dt
            amp = max(amp, vdd)
    return width, amp


def closed_form_up(t_ramp, vdrop, v_on, vp, vn, v_op, k, vth_q2=1.2):
    """The same answer for the rising case from the inequalities: the output is high while +5V_L is between
    a = max(vp / k, v_op, v_on - vdrop) and vn. (v_op above Q2's threshold, which holds for every case swept.)"""
    a = max(vp / k, v_op, v_on - vdrop)
    if a >= vn:
        return 0.0
    slope = min(V12 / t_ramp, I_LIM / C5L)
    return (vn - a) / slope


def main():
    res = {"assumptions": dict(V12=V12, C5L=C5L, I_LIM=I_LIM, RPD=RPD, HYS=HYS)}
    variants = {
        "round 4: R33 10k": ratio(10e3),
        "R33 47k": ratio(47e3),
        "R33 100k": ratio(100e3),
        "R33 10k + 22k to GND_L": ratio(10e3, r_gnd=22e3),
    }
    res["ratio"] = {k: round(v, 4) for k, v in variants.items()}

    # 1. rising case: pulse width against the mismatch between the two thresholds, at the corner that lets it happen
    #    (lockout released early: v_on 3.7 V, the data sheet's minimum; U21 working from 1.8 V; U22 dropping 1.9 V)
    mism = np.arange(-0.10, 0.2001, 0.01)
    vn = 2.2
    rows = {}
    worst_err = 0.0
    for name, k in variants.items():
        ws = []
        for m in mism:
            vp = vn * (1 - m)
            w, amp = simulate(3e-3, 1.9, 3.7, vp, vn, 1.8, k)
            cf = closed_form_up(3e-3, 1.9, 3.7, vp, vn, 1.8, k)
            worst_err = max(worst_err, abs(w - cf))
            ws.append(w * 1e6)
        rows[name] = [round(x, 2) for x in ws]
    res["rising_pulse_us_vs_mismatch"] = {"mismatch": [round(float(m), 2) for m in mism], "width_us": rows,
                                          "corner": "v_on 3.7 V, U22 drop 1.9 V, U21 works from 1.8 V, ramp 3 ms"}
    res["time_step_vs_closed_form_worst_difference_us"] = round(worst_err * 1e6, 3)

    # 2. rising case: over the data sheet ranges, which share of corners gives a pulse, for each variant
    grid = dict(t_ramp=[1.75e-3, 3e-3, 4.75e-3], vdrop=[1.5, 1.7, 1.9, 2.1], v_on=[3.7, 3.91, 4.2, 4.5, 4.65],
                vn=[2.0, 2.2, 2.4], m=[-0.05, 0.0, 0.03, 0.05, 0.08, 0.12], v_op=[1.6, 2.0, 2.4, 2.7])
    keys = list(grid)
    table = {}
    for name, k in variants.items():
        n = hit = 0
        wmax = 0.0
        amax = 0.0
        for combo in itertools.product(*grid.values()):
            c = dict(zip(keys, combo))
            vp = c["vn"] * (1 - c["m"])
            w = closed_form_up(c["t_ramp"], c["vdrop"], c["v_on"], vp, c["vn"], c["v_op"], k)
            n += 1
            if w > 0:
                hit += 1
                if w > wmax:
                    wmax = w
                    amax = c["v_on"]            # +12V_L at the lockout's release is the least the pulse reaches
        table[name] = dict(corners=n, with_pulse=hit, longest_us=round(wmax * 1e6, 1), amplitude_v_at_least=amax)
    res["rising_grid"] = dict(grid={k: v for k, v in grid.items()}, result=table,
                              note="a count of corners, not a probability: the data sheets give no distributions")

    # 3. +5V_L dropping out alone with +12V_L up: the falling thresholds decide, 12 V amplitude
    fall = {}
    for name, k in variants.items():
        ws = []
        for m in mism:
            vn_f = 1.2                                   # falling threshold of IN-, typical
            vp_f = vn_f * (1 - m)                        # falling threshold of IN+ (m > 0: IN+ lets go later)
            w, amp = simulate(2e-3, 0.0, 3.7, vp_f + HYS, vn_f + HYS, 0.0, k, direction="5v_down")
            ws.append(round(w * 1e6, 2))
        fall[name] = ws
    res["falling_5v_pulse_us_vs_mismatch"] = {"mismatch": [round(float(m), 2) for m in mism], "width_us": fall,
                                              "corner": "+5V_L falls 5 -> 0 V in 2 ms, +12V_L up, U21 still pulling low"}

    # 4. what each variant costs: ARM_L when armed, against the 2.4 V that IN+ needs, with Q2 leaking
    arm = {}
    for name, (r33, rg) in {"round 4: R33 10k": (10e3, None), "R33 47k": (47e3, None), "R33 100k": (100e3, None),
                            "R33 10k + 22k to GND_L": (10e3, 22e3)}.items():
        out = {}
        for rpd in (RPD * 0.7, RPD, RPD * 1.3):
            low = rpd if rg is None else rpd * rg / (rpd + rg)
            k = low / (low + r33)
            rth = low * r33 / (low + r33)
            for leak_ua in (0.0, 6.0, 17.0, 80.0):
                out[f"rpd {rpd/1e3:.0f}k, Q2 leak {leak_ua:g} uA"] = round(k * 4.75 - leak_ua * 1e-6 * rth, 2)
        arm[name] = out
    res["arm_l_when_armed_at_4V75"] = dict(values=arm, needs="2.4 V (VIN_H maximum)",
                                           leak="Q2 sub-threshold current with NARM at U21's VOL: 6 uA = 0.45 V at 85 C, "
                                                "17 uA = 0.6 V at 57 C, 80 uA = 0.6 V at 85 C, lowest-threshold part "
                                                "(read from BSS138P Fig. 7 and Fig. 12)")

    with open(os.path.join(OUT, "u27_race.json"), "w") as f:
        json.dump(res, f, indent=1)

    print("ARM_L / +5V_L:", res["ratio"])
    print("time-stepped model against the closed form, worst difference: %.3f us" % res["time_step_vs_closed_form_worst_difference_us"])
    print("\nrising case, pulse width (us) against threshold mismatch (IN+ below IN-):")
    print("  mismatch  " + "  ".join(f"{m:+.2f}" for m in mism[::3]))
    for name in variants:
        print(f"  {name:24s}" + "  ".join(f"{w:5.1f}" for w in rows[name][::3]))
    print("\nrising case over the grid of data sheet corners:")
    for name, r in table.items():
        print(f"  {name:24s} {r['with_pulse']:5d} of {r['corners']} corners give a pulse; longest {r['longest_us']} us")
    print("\n+5V_L dropping alone, pulse width (us) at 12 V against mismatch of the falling thresholds:")
    for name in variants:
        print(f"  {name:24s}" + "  ".join(f"{w:5.1f}" for w in fall[name][::3]))
    print("\nARM_L when armed, +5V_L 4.75 V (needs 2.4 V):")
    for name, o in arm.items():
        vals = list(o.values())
        print(f"  {name:24s} min {min(vals):.2f} V, no leak nominal {o['rpd 230k, Q2 leak 0 uA']:.2f} V")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), dpi=130)
        for name in variants:
            ax[0].plot(mism * 100, rows[name], marker="o", ms=3, label=name)
            ax[1].plot(mism * 100, fall[name], marker="o", ms=3, label=name)
        ax[0].set_title("Laser side powering up with ARM true:\npulse on U27's output (about 4 V)")
        ax[1].set_title("+5V_L dropping out alone with ARM true:\npulse on U27's output (12 V)")
        for a in ax:
            a.set_xlabel("IN+ threshold below IN- threshold (%)")
            a.set_ylabel("pulse width (us)")
            a.grid(alpha=0.3)
            a.axvline(4.2, color="gray", lw=0.8, ls="--")
        ax[0].legend(fontsize=8)
        fig.suptitle("Behavioral model, corner that allows a pulse (lockout released at 3.7 V, U21 working from 1.8 V)",
                     fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, "u27_race.png"))
    except Exception as e:                                # the numbers above do not depend on the plot
        print("plot skipped:", e)


if __name__ == "__main__":
    main()
