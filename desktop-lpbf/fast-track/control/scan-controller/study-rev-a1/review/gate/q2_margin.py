"""Finding 6, the exact condition: when +5V_L collapses alone, for which Q2 threshold does the gate come on?

    python3 q2_margin.py         # writes out/q2_margin.json (about 3 min)

supply.py tries Q2 thresholds of 1.0, 1.6, 2.0 and 2.5 V. This fills in 1.9 to 2.5 V against U27's IN+ threshold
(2.0, 2.2 and 2.4 V; the data sheet gives 2.2 V typical and 2.4 V maximum), with IN-'s thresholds 50, 100 and 200 mV
above IN+'s, for R33 of 1 k (round 3) and 10 k (rev A). Same deck and same checks as supply.py.
"""
import json
import os

import supply

HERE = os.path.dirname(os.path.abspath(__file__))
MS = 1e-3
VTH2 = (1.9, 2.0, 2.1, 2.2, 2.25, 2.3, 2.4, 2.5)


def main():
    rows = []
    for mis in (0.05, 0.1, 0.2):
        for vihp in (2.0, 2.2, 2.4):
            for r33 in ("1k", "10k"):
                on = {}
                for vth2 in VTH2:
                    kw = dict(vth2=vth2, vihp=vihp, vilp=vihp - 1.0, vihn=vihp + mis, viln=vihp - 1.0 + mis, von=4.2,
                              voff=3.9, drop=1.7, r33=r33, v5_kill_at=2 * MS, v5_kill_tau=0.5 * MS)
                    r = supply.run([(0, 12.4), (1, 12.4)], 3 * MS + 12 * 0.5 * MS, **kw)
                    assert not r["state_changes_with_no_cause"], (kw, r)
                    on[f"{vth2:g}"] = [r["gate_above_2V_us"], r["gate_peak_V"]]
                lowest = next((float(k) for k in on if on[k][0] > 0), None)
                rows.append(dict(in_minus_above_in_plus_mV=round(mis * 1e3), in_plus_threshold_V=vihp, r33=r33,
                                 lowest_q2_threshold_with_gate_on_V=lowest,
                                 gate_above_2V_us_and_peak_V_by_q2_threshold=on))
                print(rows[-1], flush=True)
    out = dict(about="Simulated (review/gate/q2_margin.py, supply.py's deck): +5V_L collapses alone with a 0.5 ms time "
                     "constant while +12V_L stays up, no request. For each Q2 threshold: how long the gate is above 2 V "
                     "(us) and its peak (V).", rows=rows)
    json.dump(out, open(os.path.join(HERE, "out", "q2_margin.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
