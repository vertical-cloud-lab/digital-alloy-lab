#!/usr/bin/env python3
"""Plugging J1 in with 24 V already on: the inrush through fuse F1 and the overshoot on the board's +24V.

The entry is J1 -> F1 (Littelfuse 0466001, 1 A very fast, 1206) -> D1 (SS210) -> +24V with C2 + C3 (2 x 2.2 uF
100 V ceramic), C1 (33 uF 100 V electrolytic) and D2 (SMBJ58A), from kicad/design.py. The supply is taken as stiff
(an HRP-600-24 or SDR-240-24 already running), the cable as the wiring plan's 2 m of 20 AWG pair.

SIMULATED with ngspice; the cable inductance, C1's ESR and the ceramics' loss of capacitance under bias are
ESTIMATES, swept below. The fuse figures are DATA SHEET (Littelfuse 466 series: 0.075 ohm cold, nominal melting
I2t 0.0423 A2s for the 1 A part). Run:  python hotplug.py     (needs ngspice; a few seconds)
"""
import json
import pathlib
import subprocess
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
I2T_MELT = 0.0423        # A2s, data sheet
R_FUSE = 0.075           # ohm, data sheet (cold)
# Littelfuse's pulse-derating guide (Fuseology): share of the nominal melting I2t a fuse survives for N pulses
PULSE_LIMIT = {100000: 0.22, 10000: 0.29, 1000: 0.38, 100: 0.48}


def run(l_cable, esr_c1, c_cer, v=24.0, r_cable=0.133):
    deck = f"""hot plug of J1
V1 src 0 PULSE(0 {v} 1u 20n 20n 1 2)
Rs src a 0.02
Lc a b {l_cable}
Rc b c {r_cable}
Rf c d {R_FUSE}
D1 d p DSS
Ccer p pc {c_cer}
Rcer pc 0 0.003
C1 p p1 33u
Resr p1 0 {esr_c1}
D2 0 p DTVS
Rload p 0 240
.model DSS D(Is=2e-6 Rs=0.04 N=1.1 Cjo=150p)
.model DTVS D(Is=1e-12 Rs=0.5 N=1 BV=64.4 IBV=1m)
.tran 20n 600u 0 20n uic
.control
set wr_singlescale
set wr_vecnames
run
wrdata OUTFILE i(V1) v(p) v(d)
.endc
.end
"""
    with tempfile.TemporaryDirectory() as td:
        f = pathlib.Path(td) / "d.cir"
        o = pathlib.Path(td) / "o.txt"
        f.write_text(deck.replace("OUTFILE", str(o)))
        subprocess.run(["ngspice", "-b", str(f)], capture_output=True, text=True, timeout=120)
        a = np.loadtxt(o, skiprows=1)
    t, i, vp = a[:, 0], -a[:, 1], a[:, 2]
    i2t = float(np.trapezoid(i * i, t))
    return dict(L_cable_uH=l_cable * 1e6, ESR_C1_ohm=esr_c1, C_ceramic_uF=c_cer * 1e6, I_peak_A=float(i.max()),
                I2t_A2s=i2t, share_of_melting_I2t=i2t / I2T_MELT, V_peak_on_24V=float(vp.max()))


def main():
    rows = []
    for l in (0.8e-6, 1.6e-6, 3.0e-6):                 # 1 m, 2 m of pair at ~0.8 uH/m, and a loose 2 m pair
        for esr in (0.5, 1.0, 2.0):                    # C1 at 100 kHz, warm to cold (estimate)
            for cc in (3.5e-6, 4.4e-6):                # the two ceramics under 24 V bias, and nominal
                rows.append(run(l, esr, cc))
    worst = max(rows, key=lambda r: r["I2t_A2s"])
    best = min(rows, key=lambda r: r["I2t_A2s"])
    nominal = run(1.6e-6, 1.0, 3.5e-6)

    def pulses(share):
        ok = [n for n, lim in PULSE_LIMIT.items() if share <= lim]
        return max(ok) if ok else 0
    out = dict(label="simulated (ngspice); cable inductance, ESR and bias loss are estimates; fuse figures are data sheet",
               fuse=dict(part="Littelfuse 0466001.NRHF", I2t_melting_A2s=I2T_MELT, R_cold_ohm=R_FUSE,
                         pulse_limit_share_by_count=PULSE_LIMIT),
               nominal=nominal, worst=worst, best=best, rows=rows,
               hot_plugs_survived=dict(nominal=pulses(nominal["share_of_melting_I2t"]),
                                       worst=pulses(worst["share_of_melting_I2t"]),
                                       best=pulses(best["share_of_melting_I2t"])))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "hotplug.json").write_text(json.dumps(out, indent=1) + "\n")
    for name, r in (("nominal", nominal), ("worst", worst), ("best", best)):
        print(f"{name:8s} L {r['L_cable_uH']:.1f} uH, ESR {r['ESR_C1_ohm']} ohm, Ccer {r['C_ceramic_uF']} uF: "
              f"peak {r['I_peak_A']:.1f} A, I2t {r['I2t_A2s'] * 1e3:.2f} mA2s = {100 * r['share_of_melting_I2t']:.0f} % "
              f"of melting, +24V peaks at {r['V_peak_on_24V']:.1f} V, good for at least {pulses(r['share_of_melting_I2t'])} hot plugs")


if __name__ == "__main__":
    main()
