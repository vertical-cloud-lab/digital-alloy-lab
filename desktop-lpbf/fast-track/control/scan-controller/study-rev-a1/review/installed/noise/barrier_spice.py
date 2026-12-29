#!/usr/bin/env python3
"""A circuit-level check of barrier_cases.py's hand formulas for a fast step between the laser's
chassis and the box (ngspice, lumped). Same inputs as barrier_cases.py; what it adds is the lead's
inductance in every case, so it shows where the hand figure (which lets the full 5 ns edge through)
is an upper bound. Run:  python barrier_spice.py   -> out/barrier_spice.json
"""
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np

import barrier_cases as B

HERE = Path(__file__).resolve().parent
V_STEP = 100.0
LEAD_M = B.L_LEAD[0]


def run(deck, tstop, tstep):
    with tempfile.TemporaryDirectory() as d:
        cir = Path(d) / "x.cir"; dat = Path(d) / "x.dat"
        cir.write_text(deck + f"""
.control
set wr_singlescale
tran {tstep} {tstop} 0 {tstep}
wrdata {dat} v(gl)
.endc
.end
""")
        subprocess.run(["ngspice", "-b", str(cir)], check=True, capture_output=True, timeout=300)
        a = np.loadtxt(dat)
    # ngspice writes its own uneven time steps: put the trace on an even grid before differentiating
    t = np.arange(0.0, tstop, tstep / 2)
    return t, np.interp(t, a[:, 0], a[:, 1])


STEP = f"Vs lc 0 PULSE(0 {V_STEP} 1n {B.T_RISE} {B.T_RISE} 1 2)"


def eft(v_test, r_source=50.0):
    """An IEC 61000-4-4 pulse (5 ns rise, 50 ns at half height) behind the generator's 50 ohm."""
    return (f"Vg g 0 EXP(0 {v_test * 1.08} 1n 2.3n 8n 65n)\n"      # 1.08: the two exponentials overlap at the peak
            f"Rg g lc {r_source}")


def deck(kind, tie, shield_at_box, source=STEP, r_lead=None):
    """Node 'lc' is the laser's chassis, driven against the box (node 0). Node 'gl' is GND_L.
    The barrier (and the tie) join gl to the box."""
    c_cab = B.C_CABLE_PER_M * LEAD_M
    l = B.L_LEAD_PER_M * LEAD_M
    r_lead = B.R_LEAD if r_lead is None else r_lead
    lines = [f"* {kind}, tie {tie}, shield at box {shield_at_box}",
             source,
             f"Cb gl 0 {B.C_BARRIER}"]
    if tie:
        lines += [f"Ct gl 0 {B.C_TIE}", "Rt gl 0 1meg"]
    else:
        lines += ["Rleak gl 0 1g"]
    if kind == "isolated":
        # the laser's isolated input group ('li') hangs on its chassis through its own capacitance;
        # the lead's conductors (L, R) join it to GND_L; the lead's capacitance goes to its shield,
        # which is the box if bonded there, else the laser's chassis
        lines += [f"Ci lc li {B.C_LASER_ISO}", "Rli li lc 1g", f"Ll li m {l}", f"Rl m gl {r_lead}"]
        if shield_at_box:
            lines += [f"Cc1 li 0 {c_cab / 2}", f"Cc2 gl 0 {c_cab / 2}"]
        else:
            lines += [f"Cc1 li lc {c_cab / 2}", f"Cc2 gl lc {c_cab / 2}"]
    else:  # commons tied to the laser's chassis, no both-ends shield
        lines += [f"Ll lc m {l}", f"Rl m gl {r_lead}"]
    return "\n".join(lines)


def measure(t, v):
    dv = np.gradient(v, t)
    peak = float(np.max(np.abs(v)))
    slope = float(np.max(np.abs(dv)))
    late = v[t > 0.75 * t[-1]]
    settled = float(np.mean(late))
    # ringing: dominant frequency of the part after the edge, mean removed
    m = t > 10e-9
    x = v[m] - np.mean(v[m])
    f = np.fft.rfftfreq(len(x), t[1] - t[0]); s = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    f_ring = float(f[np.argmax(s[1:]) + 1]) if len(s) > 2 else 0.0
    # how long the ringing lasts: the last time the trace is more than 10 % of the step away from where it settles
    off = np.abs(v - settled) > 0.1 * V_STEP
    ring_us = float(t[off][-1] - 1e-9) * 1e6 if off.any() else 0.0
    return dict(peak_V=peak, settled_V=settled, max_slope_kV_per_us=slope / 1e9, ring_MHz=f_ring / 1e6,
                within_10pct_after_us=ring_us)


def main():
    out = dict(label="simulated (ngspice, lumped), per 100 V of step with a 5 ns rise", lead_m=LEAD_M, cases=[])
    print(f"{'case':58s} {'hand':>22s} {'ngspice':>40s}")
    for kind, shield in (("isolated", True), ("isolated", False), ("commons tied", False)):
        for tie in (False, True):
            tstop, tstep = (4e-6, 0.2e-9) if (kind == "commons tied" and tie) else (1.0e-6, 0.05e-9)
            t, v = run(deck(kind, tie, shield), tstop, tstep)
            m = measure(t, v)
            if kind == "isolated":
                frac = B.barrier_fraction(shield, tie, False, LEAD_M)
                hand = dict(fraction=frac, slope_kV_per_us=frac * V_STEP / B.T_RISE / 1e9)
                hand_txt = f"{100 * frac:5.1f} %, {hand['slope_kV_per_us']:5.2f} kV/us"
            else:
                d = B.lc_slope(V_STEP, tie, LEAD_M)
                hand = dict(slope_kV_per_us=d["slope_kV_per_us"], ring_MHz=d["f0_MHz"], ring_us=d["ring_us"])
                hand_txt = f"{d['slope_kV_per_us']:5.2f} kV/us, {d['f0_MHz']:4.1f} MHz"
            label = f"{kind}, shield at {'box' if shield else 'laser only / none'}, tie {'yes' if tie else 'no'}"
            print(f"{label:58s} {hand_txt:>22s}   settles {m['settled_V']:5.1f} V, peak {m['peak_V']:5.1f} V, "
                  f"{m['max_slope_kV_per_us']:5.2f} kV/us, rings {m['ring_MHz']:4.1f} MHz, "
                  f"within 10 % after {m['within_10pct_after_us']:.2f} us")
            out["cases"].append(dict(case=label, hand=hand, ngspice=m))
    # ---- how long can the slope across the barrier stay above an optocoupler's rating?
    print("\nLast moment the slope across the barrier is above the rating, after the pulse starts (us)")
    print(f"{'case':58s} {'source':>26s} {'peak V':>8s} {'> 1 kV/us':>10s} {'> 10 kV/us':>11s}")
    out["upset_window"] = []
    sources = (("IEC pulse, 2 kV, 50 ohm", eft(2000.0), 1.0),
               ("IEC pulse, 4 kV, 50 ohm", eft(4000.0), 1.0),
               ("stiff 2 kV step, 2 ohm lead", STEP, 2000.0 / V_STEP))
    for kind, shield in (("isolated", True), ("isolated", False), ("commons tied", False)):
        for tie in (False, True):
            for sname, src, scale in sources:
                slow = kind == "commons tied" and tie
                tstop, tstep = (12e-6, 0.5e-9) if slow else (12e-6 if "stiff" in sname else 4e-6, 0.1e-9)
                t, v = run(deck(kind, tie, shield, src), tstop, tstep)
                v = v * scale
                dv = np.abs(np.gradient(v, t))
                last = {}
                for k in (1, 10):
                    idx = np.nonzero(dv > k * 1e9)[0]
                    last[k] = float(t[idx[-1]] - 1e-9) * 1e6 if len(idx) else 0.0
                label = f"{kind}, shield at {'box' if shield else 'laser only / none'}, tie {'yes' if tie else 'no'}"
                print(f"{label:58s} {sname:>26s} {np.max(np.abs(v)):8.0f} {last[1]:10.2f} {last[10]:11.2f}")
                out["upset_window"].append(dict(case=label, source=sname, peak_V=float(np.max(np.abs(v))),
                                                last_above_1kV_per_us_us=last[1], last_above_10kV_per_us_us=last[10]))
    # ---- how much does the answer depend on the lead's damping (an estimate)?
    print("\nSame, IEC pulse of 4 kV, against the lead's series resistance (the damping is an estimate)")
    print(f"{'case':58s} {'R lead':>8s} {'> 1 kV/us':>10s} {'> 10 kV/us':>11s}")
    out["damping"] = []
    for kind, shield, tie in (("isolated", True, False), ("isolated", False, False), ("commons tied", False, False),
                              ("isolated", False, True), ("commons tied", False, True)):
        for r in (2.0, 10.0, 50.0):
            t, v = run(deck(kind, tie, shield, eft(4000.0), r_lead=r), 4e-6, 0.1e-9)
            dv = np.abs(np.gradient(v, t))
            last = {}
            for k in (1, 10):
                idx = np.nonzero(dv > k * 1e9)[0]
                last[k] = float(t[idx[-1]] - 1e-9) * 1e6 if len(idx) else 0.0
            label = f"{kind}, shield at {'box' if shield else 'laser only / none'}, tie {'yes' if tie else 'no'}"
            print(f"{label:58s} {r:8.0f} {last[1]:10.2f} {last[10]:11.2f}")
            out["damping"].append(dict(case=label, R_lead_ohm=r, last_above_1kV_per_us_us=last[1],
                                       last_above_10kV_per_us_us=last[10]))
    (HERE / "out" / "barrier_spice.json").write_text(json.dumps(out, indent=1) + "\n")
    print("wrote out/barrier_spice.json")


if __name__ == "__main__":
    main()
