"""Finding 6 in the armed state: ARM on, no request, and the laser-side supply ramps, dips or loses +5V_L.

supply.py and opto_window.py hold both channels off (no light in U20 or U21). Armed with no request is different:
U21's LED is lit, NARM is low, Q2 is off by intent and IN+ rides +5V_L through R33. Only IN- (NGATE, pulled up to
+5V_L) holds the gate off, so Q2's threshold no longer matters and what is left is the race between U27's two input
thresholds. This script runs round 4's gate circuit (R33 10 kohm, Q2 0.85 or 1.5 V) in that state over supply.py's
waveforms and opto_window.py's grid, for two answers to what U21's output does as its own supply falls:
  - it keeps conducting while its LED is lit, whatever its supply (the worst case here);
  - it opens below 2.7 V (Lite-On's lower limit), which lets Q2 pull IN+ low before the thresholds are reached.
U20's output is open throughout (LED dark).

By hand (R33 10 k against U27's 230 k pull-down, 200 k pull-up to +12V_L on IN-): IN+ = 0.958 x +5V_L and
IN- = +5V_L + about 0.06 V, so the gate can come on only if the IN- threshold is above the IN+ threshold by about
0.1 V or more. In the grid that is the 2.0 / 2.4 V pair only.

    python3 armed_supply.py        -> out/armed_supply.json (about 3 min)
    python3 armed_supply.py steps  -> only the threshold steps between 0.1 and 0.4 V, added to that file (seconds)
"""
import json
import math
import os
import sys
from multiprocessing import Pool

import opto_window
import supply

HERE = os.path.dirname(os.path.abspath(__file__))
_deck = supply.deck


def deck(v12_pwl, u21_open_below=None, **kw):
    lines = _deck(v12_pwl, **kw).splitlines()
    i = [k for k, l in enumerate(lines) if l.startswith("Bu21 ")]
    j = [k for k, l in enumerate(lines) if l.startswith(".ic ")]
    assert len(i) == 1 and len(j) == 1
    on = "1" if u21_open_below is None else f"(V(v5) < {u21_open_below:g} ? 0 : 1)"
    lines[i[0]] = f"Bu21 narm 0 I = {on} * 25m * tanh(max(V(narm), 0) / 0.5)"       # U21's LED is lit
    if v12_pwl[0][1] > 6:                                     # starts powered: the armed, settled state
        ic = lines[j[0]]
        for old, new in (("v(ipm)=0", "v(ipm)=1"), ("v(narm)=5", "v(narm)=0.1"), ("v(arml)=0", "v(arml)=4.79")):
            assert old in ic
            ic = ic.replace(old, new)
        lines[j[0]] = ic
    return "\n".join(lines) + "\n"


supply.deck = deck                                            # supply.run() looks the name up when it is called


def one(job):                                                 # defined here so that each worker imports this module
    return supply._one(job)


def steps(tau=0.5 * supply.MS):
    """+5V_L lost alone, armed, U21 conducting: IN- above IN+ in steps between the grid's 0.1 and 0.4 V, with the
    hand formula beside each (gate on from IN- reading low to IN+ reading low, +12V_L at 12.2 V)."""
    rows = []
    for vihp, vihn in ((2.0, 2.1), (2.0, 2.15), (2.0, 2.2), (2.0, 2.3), (2.2, 2.3), (2.2, 2.35), (2.2, 2.4)):
        kw = dict(vth2=1.5, von=4.2, voff=3.9, drop=1.7, r33="10k", vihp=vihp, vilp=vihp - 1.0, vihn=vihn,
                  viln=vihn - 1.0)
        r = supply.run([(0, 12.4), (1, 12.4)], 3 * supply.MS + 12 * tau, v5_kill_at=2 * supply.MS, v5_kill_tau=tau, **kw)
        a, b = ((vihn - 1.0) * 201 - 12.2) / 200, (vihp - 1.0) / (230 / 240)
        rows.append(dict(in_plus_threshold_V=vihp, in_minus_threshold_V=vihn, in_minus_above_in_plus_mV=round((vihn - vihp) * 1e3),
                         gate_above_2V_us=r["gate_above_2V_us"], by_hand_us=round(tau * 1e6 * math.log(a / b), 1) if a > b else 0.0,
                         state_changes_with_no_cause=r["state_changes_with_no_cause"]))
    return rows


def main():
    key = "+5V_L lost alone, time constant 0.5 ms: threshold steps between 0.1 and 0.4 V (U21 conducts whatever its supply)"
    path = os.path.join(HERE, "out", "armed_supply.json")
    if sys.argv[1:] == ["steps"]:
        out = json.load(open(path))
        out[key] = steps()
        json.dump(out, open(path, "w"), indent=1)
        print(json.dumps(out[key], indent=1))
        return
    W = supply.ramps()
    out = dict(about="Round 4's gate circuit (R33 10 kohm, Q2 threshold 0.85 or 1.5 V) armed with no request: U21's "
                     "LED lit, U20's dark. supply.py's waveforms and U27 ranges; 'drop' is the 78L05's dropout.")
    with Pool(4) as pool:
        for label, below in (("U21 conducts whatever its supply", None), ("U21's output opens below 2.7 V", 2.7)):
            jobs = [(n, pwl, t_end, dict(kw, u21_open_below=below)) for n, (pwl, t_end) in W.items()
                    for kw in opto_window.grid()]
            rows = pool.map(one, jobs, chunksize=8)
            s = supply.summarize(rows)
            s["by_u27_start_threshold_and_dropout"] = {}
            for n, kw, r in rows:
                if r.get("gate_above_2V_us", 0) > 0:
                    k = f"starts at {kw['von']:g} V, dropout {kw['drop']:g} V"
                    s["by_u27_start_threshold_and_dropout"][k] = s["by_u27_start_threshold_and_dropout"].get(k, 0) + 1
            out["ramps, dips and stalls: " + label] = s
            print(label, json.dumps({k: v for k, v in s.items() if k != "worst"}), flush=True)
            jobs = [(f"+5V_L lost alone, tau {tau * 1e3:g} ms", [(0, 12.4), (1, 12.4)], 3 * supply.MS + 12 * tau,
                     dict(kw, u21_open_below=below, v5_kill_at=2 * supply.MS, v5_kill_tau=tau))
                    for tau in (0.05 * supply.MS, 0.5 * supply.MS, 5 * supply.MS) for kw in opto_window.grid()]
            rows = pool.map(one, jobs, chunksize=8)
            s = supply.summarize(rows)
            s["longest_us_by_time_constant"] = {}
            for n, kw, r in rows:
                if r.get("gate_above_2V_us", 0) > 0:
                    s["longest_us_by_time_constant"][n] = max(s["longest_us_by_time_constant"].get(n, 0),
                                                              r["gate_above_2V_us"])
            out["+5V_L lost alone: " + label] = s
            print("+5V_L lost alone:", label, json.dumps({k: v for k, v in s.items() if k != "worst"}), flush=True)
    out[key] = steps()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(path, "w"), indent=1)


if __name__ == "__main__":
    main()
