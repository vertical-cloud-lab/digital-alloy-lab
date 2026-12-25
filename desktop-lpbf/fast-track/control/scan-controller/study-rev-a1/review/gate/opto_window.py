"""Finding 6's open question on round 4's parts: what if the gate isolators' outputs conduct below their specified supply?

Round 4 keeps rev A's gate circuit (R33 10 kohm) and changes two parts on it:
  Q2       a BSS138: first onsemi's BSS138LT1G (0.85 to 1.5 V at 1 mA, data sheet BSS138LT1/D), then Nexperia's
           BSS138P (0.9 to 1.5 V at 250 uA, round4/part-checks/REPORT.md). 0.85 and 1.5 V, run here, bracket both.
  U20, U21 Lite-On 6N137S-TA1-L, specified at 2.7 to 3.6 V and 4.5 to 5.5 V (data sheet DS70-2008-0035 rev. D);
           rev A's Everlight 6N137 is specified at 4.5 to 5.5 V only.
Neither data sheet says what the output does below the specified supply with the LED dark. supply.py's what-if
takes the bad answer (both outputs conduct) below 4 V on round 3's circuit. This script asks the same on round 4's
circuit, with the limit at 4.0 V (as before) and at 2.7 V (Lite-On's lower limit), over supply.py's ramps, dips and
stalls and U27's threshold ranges, and again with +5V_L dropping out alone while +12V_L stays up. A what-if, not a prediction: it shows how much of the power-up window is left
to the bench check, not what the parts do.

    python3 opto_window.py        -> out/opto_window.json (about 4 min)
"""
import itertools
import json
import os
from multiprocessing import Pool

import supply

HERE = os.path.dirname(os.path.abspath(__file__))


def grid():
    g = []
    for vth2, (vihp, vihn), (von, voff), drop in itertools.product(
            (0.85, 1.5), ((2.2, 2.2), (2.18, 2.22), (2.15, 2.25), (2.0, 2.4), (2.4, 2.0)),
            ((3.7, 3.45), (4.2, 3.9), (4.65, 4.35)), (1.0, 1.7, 2.0)):
        g.append(dict(vth2=vth2, vihp=vihp, vilp=vihp - 1.0, vihn=vihn, viln=vihn - 1.0, von=von, voff=voff,
                      drop=drop, r33="10k"))
    return g


def main():
    W = supply.ramps()
    out = dict(about="What-if on round 4's gate circuit (R33 10 kohm, Q2 threshold 0.85 or 1.5 V): both isolator "
                     "outputs conduct while +5V_L is below the stated level, LED dark, no request. supply.py's "
                     "waveforms and U27 ranges. 'drop' is the 78L05's dropout, so +5V_L = +12V_L - drop on the way up.")
    with Pool(4) as pool:
        for label, below in (("outputs conduct below 4.0 V (as supply.py's what-if)", 4.0),
                             ("outputs conduct below 2.7 V (Lite-On's lower limit)", 2.7),
                             ("outputs never conduct with the LED dark (the data sheets' answer in range)", None)):
            jobs = [(n, pwl, t_end, dict(kw, opto_low_below=below)) for n, (pwl, t_end) in W.items() for kw in grid()]
            rows = pool.map(supply._one, jobs, chunksize=8)
            s = supply.summarize(rows)
            bad = [(n, kw, r) for n, kw, r in rows if r.get("gate_above_2V_us", 0) > 0]
            s["by_u27_start_threshold"] = {}
            s["by_78l05_dropout"] = {}
            for n, kw, r in bad:
                k = f"{kw['von']:g} V"
                s["by_u27_start_threshold"][k] = s["by_u27_start_threshold"].get(k, 0) + 1
                k = f"{kw['drop']:g} V"
                s["by_78l05_dropout"][k] = s["by_78l05_dropout"].get(k, 0) + 1
            out[label] = s
            print(label, json.dumps({k: v for k, v in s.items() if k != "worst"}), flush=True)
            # the same question when +5V_L drops out alone and +12V_L stays up (78L05 shuts down, or the rail is shorted)
            jobs = [(f"+5V_L lost alone, tau {tau * 1e3:g} ms", [(0, 12.4), (1, 12.4)], 3 * supply.MS + 12 * tau,
                     dict(kw, opto_low_below=below, v5_kill_at=2 * supply.MS, v5_kill_tau=tau))
                    for tau in (0.05 * supply.MS, 0.5 * supply.MS, 5 * supply.MS) for kw in grid()]
            rows = pool.map(supply._one, jobs, chunksize=8)
            s = supply.summarize(rows)
            out["+5V_L lost alone: " + label] = s
            print("+5V_L lost alone:", label, json.dumps({k: v for k, v in s.items() if k != "worst"}), flush=True)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "out", "opto_window.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
