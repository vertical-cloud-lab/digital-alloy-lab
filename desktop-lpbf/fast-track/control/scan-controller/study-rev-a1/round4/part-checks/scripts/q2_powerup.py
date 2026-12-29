#!/usr/bin/env python3
"""Q2's threshold at power-up, for the part picked in round 4: the gate review's supply cases rerun for Q2 thresholds
at and above 1.5 V, with R33 at 10 kohm (the value round 4 keeps).

    python3 q2_powerup.py <study-rev-a1/review/gate dir> <out.json>      # needs ngspice; about 3 minutes on 4 cores

Uses review/gate/supply.py unchanged (its deck, its waveforms, its grid of U27 thresholds, undervoltage levels and
78L05 dropouts) and only reads that folder. In that deck Q2 is a level-1 MOSFET with kp = 0.12 A/V2, so it carries
250 uA at vto + 0.065 V: vto 1.5 V stands for a part whose V_GS(th) at 250 uA is 1.565 V. Nexperia's BSS138P has
1.50 V maximum at 25 C, 1.57 V at 0 C and 1.68 V at -40 C (data sheet Fig. 12), so vto 1.5 V covers 0 C and
vto 1.6 V covers -40 C. 2.5 V is the 2N7002's maximum, run again as the control that must show the fault.
"""
import json
import sys
from multiprocessing import Pool

gate_dir, out_path = sys.argv[1], sys.argv[2]
sys.path.insert(0, gate_dir)
import supply  # noqa: E402

MS = 1e-3


def jobs_for(vth2):
    W = supply.ramps()
    base = [kw for kw in supply.grid() if kw["vth2"] == 2.5 and kw["r33"] == "10k"]
    jobs = [(n, pwl, t_end, dict(kw, vth2=vth2)) for n, (pwl, t_end) in W.items() for kw in base]
    jobs += [(f"+5V_L lost alone, tau {tau * 1e3:g} ms", [(0, 12.4), (1, 12.4)], 3 * MS + 12 * tau,
              dict(kw, vth2=vth2, v5_kill_at=2 * MS, v5_kill_tau=tau)) for tau in (0.05 * MS, 0.5 * MS, 5 * MS) for kw in base]
    return jobs


def main():
    out = {"what": "review/gate/supply.py's ramps, dips, stalls and +5V_L dropouts, no request, R33 = 10k, by Q2 threshold (vto)",
           "model_note": "level-1 MOSFET, kp 0.12 A/V2: 250 uA at vto + 0.065 V"}
    with Pool(4) as pool:
        for vth2 in (2.5, 1.5, 1.6, 1.7):
            rows = pool.map(supply._one, jobs_for(vth2), chunksize=8)
            s = supply.summarize(rows)
            out[f"vto {vth2:g} V"] = s
            print(f"vto {vth2:g} V:", json.dumps({k: v for k, v in s.items() if k != "worst"}), flush=True)
            json.dump(out, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
