"""F1 (0466001.NRHF, 1 A very fast, melting I2t 0.0423 A2s) when J1 is plugged in live: ngspice transient.

The 24 V source steps on behind the feed's resistance and inductance; the charge goes through F1 and D1 into C2 + C3
(ceramic) and C1 (electrolytic, with its ESR). The buck is off during the first 100 us (its EN pin has not risen and
soft start takes milliseconds), so it is left out. Swept: the feed (PR 506's 1.41 m of 20 AWG, and 0.5 m bench leads)
and C1's ESR, which its data sheet gives only as a loss factor.

Checked against the closed form for charging C through R from a stiff source: integral of i2 dt = C V2 / (2 R).

Run: python f1_hotplug.py     (needs ngspice; writes out/f1_hotplug.json)
"""
import json
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
I2T_MELT = 0.0423          # A2s, Littelfuse 466 series data sheet, 1.00 A item
R_F1 = 0.075               # ohm, nominal cold resistance, same table
C_CER = 2 * 2.2e-6 * 0.85  # C2 + C3, 2.2 uF 100 V X7R 1210 each, about -15 % at 24 V bias (estimate)

DECK = """* J1 hot plug
V1 src 0 PWL(0 0 1u 24)
Rfeed src a {rfeed}
Lfeed a b {lfeed}
Rf1 b c {rf1}
D1 c p DSS210
.model DSS210 D(Is=2u N=1.1 Rs=0.12 Cjo=250p Bv=100)
Ccer p 0 {ccer} ic=0
Rcer p 0 1e9
C1 p e 33u ic=0
Resr e 0 {esr}
.tran 20n 600u uic
.control
set noaskquit
run
let i = i(Lfeed)
meas tran ipk max i
meas tran vpk max v(p)
let i2 = i*i
meas tran i2t integ i2 from=0 to=600u
print ipk vpk i2t
quit
.endc
.end
"""


def run(rfeed, lfeed, esr):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "deck.cir")
        with open(p, "w") as f:
            f.write(DECK.format(rfeed=rfeed, lfeed=lfeed, rf1=R_F1, ccer=C_CER, esr=esr))
        out = subprocess.run(["ngspice", "-b", p], capture_output=True, text=True, timeout=300).stdout
    vals = {}
    for line in out.splitlines():
        for k in ("ipk", "vpk", "i2t"):
            if line.strip().startswith(k + " ="):
                vals[k] = float(line.split("=")[1].split()[0])
    return vals


def main():
    res = []
    feeds = {"PR 506 feed: 2 x 1.41 m of 20 AWG": (2 * 1.41 * 0.0333, 1.41e-6),
             "bench leads: 2 x 0.5 m of 18 AWG": (2 * 0.5 * 0.021, 0.5e-6)}
    print(f"{'feed':38s} {'C1 ESR':>7s} {'peak A':>7s} {'peak V':>7s} {'I2t A2s':>9s} {'% of melt':>9s} {'closed form':>11s}")
    for name, (rf, lf) in feeds.items():
        for esr in (0.3, 1.0, 3.0):
            v = run(rf, lf, esr)
            # closed form, ignoring the inductance and the diode's drop: two capacitors charged through their own R
            cf = C_CER * 24 ** 2 / (2 * (rf + R_F1 + 0.12)) + 33e-6 * 24 ** 2 / (2 * (rf + R_F1 + 0.12 + esr))
            res.append(dict(feed=name, esr=esr, peak_a=round(v["ipk"], 1), peak_v=round(v["vpk"], 1),
                            i2t=round(v["i2t"], 5), pct_of_melt=round(100 * v["i2t"] / I2T_MELT, 1),
                            closed_form_i2t=round(cf, 5)))
            print(f"{name:38s} {esr:7.1f} {v['ipk']:7.1f} {v['vpk']:7.1f} {v['i2t']:9.5f} {100*v['i2t']/I2T_MELT:9.1f} {cf:11.5f}")
    with open(os.path.join(HERE, "out", "f1_hotplug.json"), "w") as f:
        json.dump(dict(i2t_melt=I2T_MELT, pulse_rule="Littelfuse Fuseology guide: 48 % of melting I2t for 100 pulses, "
                       "38 % for 1,000, 22 % for 100,000", rows=res), f, indent=1)


if __name__ == "__main__":
    main()
