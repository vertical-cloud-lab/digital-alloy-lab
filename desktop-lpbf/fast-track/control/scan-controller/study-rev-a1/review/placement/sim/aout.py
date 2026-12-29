#!/usr/bin/env python3
"""Item 3: the 0-10 V output stage (U26 OPA197, gain 4.01) with its copper as routed: loop gain, phase margin,
closed-loop peaking, and the DC drops in the copper.

    python3 aout.py [round2|revA|all] [--model PATH]        # writes ../out/aout_<board>.json

Op-amp: TI's OPAx197 PSpice model (Green-Williams-Lis, "Final 1.3", 23 Jun 2022, from https://www.ti.com/lit/zip/
sboma34d; not committed: download it and pass --model, default /tmp/dl_opa197/x34/OPAx197.LIB), run in ngspice
with PSpice compatibility. Without it the script falls back to sim/spice/analog.py's two-pole model (GBW 10 MHz,
second pole 30 MHz, 375 ohm open-loop output resistance) and says so in the JSON.

Loop gain: Tian's method (a voltage injection and a current injection at the same point, two AC runs), at the break
between U26's inverting input pin and the OPA_FB copper, so the op-amp's own input capacitance loads the network as
it does in the circuit; checked against a loop with a known gain (matches to the printed digits).
Circuit (kicad/design.py): DAC_OUT (1.25 V, mid-scale, 1 ohm) -> copper -> R26 1.00 k -> OPA_IN (C43 1 nF C0G, Q1 off:
5 pF drain capacitance) -> U26 IN+; feedback R27 30.1 k / C44 22 pF from OPA_OUT to OPA_FB, R28 10.0 k to GND_L;
OPA_OUT -> R29 49.9 ohm -> AOUT (D10 SMAJ12A: 1.2 nF at 0 V, about 380 pF at 10 V, estimate; R30 100 k) -> J3.3 ->
cable 1 or 2 nF (sim/spice/analog.py's range, estimate) -> laser 10 kohm. Supply: +12V_L from simlib (routed or
ideal with the rest). Nets as copper in the routed case: DAC_OUT, OPA_IN, OPA_FB, OPA_OUT, AOUT, +12V_L.
"""
from __future__ import annotations

import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import simlib as S  # noqa: E402

TI_DEFAULT = "/tmp/dl_opa197/x34/OPAx197.LIB"

TWO_POLE = """
.subckt opa2p inp inn vcc vee out
G1 0 oa inp inn 1e-3
R1 oa 0 1e9
C1 oa 0 15.915p
E2 p2i 0 oa 0 1
Rp2 p2i p2 1k
Cp2 p2 0 5.305p
E3 ooi 0 p2 0 1
Ro ooi out 375
.ends
"""


def deck(bname, case, cable_c, inj, model, planes=S.PLANES):
    """inj: "v" (1 V AC in series at IN-) or "i" (1 A AC into IN-), Tian's two runs; "cl" closed loop, 1 V AC at the
    DAC."""
    b = S.board(bname, planes)
    nets = {n: S.CuNet(b, n, case) for n in ("DAC_OUT", "OPA_IN", "OPA_FB", "OPA_OUT", "AOUT", "+12V_L")}
    g26, gl = S.gnd_node(case, "U26")
    s = f"* 0-10 V stage, {bname}, {case}, cable {cable_c * 1e9:g} nF, injection {inj}\n" + gl
    if model:
        s += f".include {model}\n"
        amp = "OPAx197"
    else:
        s += TWO_POLE
        amp = "opa2p"
    s += S.rail_text("+12V_L", case, nets["+12V_L"])
    for n in ("DAC_OUT", "OPA_IN", "OPA_FB", "OPA_OUT", "AOUT"):
        s += nets[n].text
    d, i_, fb, o, a = (nets[n] for n in ("DAC_OUT", "OPA_IN", "OPA_FB", "OPA_OUT", "AOUT"))
    s += f"Vdac dsrc 0 DC 1.25 AC {1 if inj == 'cl' else 0}\nRdac dsrc {d.node('U24.3')} 1\n"
    if case != "ideal":
        s += f"Rdac2 dsrc {d.node('U24.4')} 1\n"
    s += f"R26 {d.node('R26.1')} {i_.node('R26.2')} 1.00k\n"
    s += S.cap("C43", i_.node("C43.1"), 1e-9, 0.05, 0.6e-9)
    s += f"CQ1 {i_.node('Q1.3')} 0 5p\n"
    x, y = "inm", fb.node("U26.2")
    s += f"XU26 {i_.node('U26.3')} {x} {nets['+12V_L'].node('U26.7')} {g26} {o.node('U26.6')} {amp}\n"
    s += (f"Vi {x} {y} DC 0 AC {1 if inj == 'v' else 0}\n"
          f"Ii 0 {x} DC 0 AC {1 if inj == 'i' else 0}\n")
    s += f"R27 {o.node('R27.1')} {fb.node('R27.2')} 30.1k\nR28 {fb.node('R28.1')} 0 10.0k\n"
    s += f"C44 {o.node('C44.1')} c44m 22p\nRc44 c44m {fb.node('C44.2')} 0.05\n"
    s += f"R29 {o.node('R29.1')} {a.node('R29.2')} 49.9\n"
    s += f"D10 0 {a.node('D10.1')} dtvs\n.model dtvs d is=1e-12 n=1.1 cjo=1.2n vj=0.7 m=0.4 bv=13.3 ibv=1m\n"
    s += f"R30 {a.node('R30.1')} 0 100k\nCcab {a.node('J3.3')} 0 {cable_c:g}\nRlas {a.node('J3.3')} 0 10k\n"
    # the bias point the stage must sit at (1.25 V in, 5.01 V out): without these hints ngspice's operating point
    # search fails and settles on a false one with the model's output-limit switch set
    s += (f".nodeset v({o.node('U26.6')})=5.01 v({fb.node('U26.2')})=1.25 v({x})=1.25 v({i_.node('U26.3')})=1.25 "
          f"v({a.node('J3.3')})=4.96\n")
    probe = f"v({x}) i(Vi)" if inj in ("v", "i") else f"v({a.node('J3.3')}) v({o.node('U26.6')})"
    s += (".control\nset wr_singlescale\nset wr_vecnames\nop\n"
          f"let vout_dc = v({o.node('U26.6')})\nlet vlaser_dc = v({a.node('J3.3')})\nprint vout_dc vlaser_dc\n"
          f"ac dec 50 1k 100meg\nwrdata w.dat {probe}\n.endc\n.end\n")
    return s


def cols(txt):
    rows = [ln.split() for ln in txt.splitlines()[1:] if ln.strip()]
    return [[float(v) for v in r] for r in rows]


def loop(bname, case, cable_c, model):
    r1 = S.run(deck(bname, case, cable_c, "v", model), psa=bool(model))
    r2 = S.run(deck(bname, case, cable_c, "i", model), psa=bool(model))
    a1, a2 = cols(r1["_files"]["w.dat"]), cols(r2["_files"]["w.dat"])
    f, T = [], []
    for p, q in zip(a1, a2):
        vx1, ix1 = complex(p[1], p[2]), complex(p[3], p[4])
        vx2, ix2 = complex(q[1], q[2]), complex(q[3], q[4])
        f.append(p[0])
        T.append(-1 / (1 - 1 / (2 * (ix1 * vx2 - vx1 * ix2) + vx1 + ix2)))
    res = {}
    k = next((k for k in range(1, len(f)) if abs(T[k - 1]) >= 1 > abs(T[k])), None)
    if k is not None:
        fc = f[k - 1] * (f[k] / f[k - 1]) ** (math.log(abs(T[k - 1])) / math.log(abs(T[k - 1]) / abs(T[k])))
        ph = math.degrees(cmath.phase(T[k]))
        res["f_cross_Hz"], res["phase_margin_deg"] = fc, 180 + ph if ph < 0 else ph - 180 + 360 if ph > 0 else 180
        res["phase_margin_deg"] = (ph + 360) % 360 - 180 + 180 if False else 180 + math.degrees(cmath.phase(T[k]))
    # gain margin: |T| where the phase crosses -180
    gm = None
    for j in range(1, len(f)):
        p0, p1 = math.degrees(cmath.phase(T[j - 1])), math.degrees(cmath.phase(T[j]))
        if p0 < 0 < p1 and abs(T[j]) < 1:          # wraps from -180 to +180
            gm = -20 * math.log10(abs(T[j]))
            res["f_180_Hz"] = f[j]
            break
    res["gain_margin_dB"] = gm
    res["T_10k"] = abs(T[min(range(len(f)), key=lambda q: abs(f[q] - 1e4))])
    # closed loop at the laser
    r3 = S.run(deck(bname, case, cable_c, "cl", model), psa=bool(model))
    a3 = cols(r3["_files"]["w.dat"])
    g = [abs(complex(p[1], p[2])) for p in a3]
    g0 = g[0]
    res["cl_gain_dc"] = g0
    res["cl_peaking_dB"] = 20 * math.log10(max(g) / g0)
    k3 = next((k for k in range(len(g)) if g[k] < g0 / math.sqrt(2)), None)
    res["cl_f3db_Hz"] = a3[k3][0] if k3 is not None else None
    res["v_out_dc"], res["v_laser_dc"] = r3.get("vout_dc"), r3.get("vlaser_dc")
    return res


def main():
    S.init()
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    which = args[0] if args else "round2"
    model = TI_DEFAULT
    if "--model" in sys.argv:
        model = sys.argv[sys.argv.index("--model") + 1]
    if not os.path.exists(model):
        print("TI model not found: using the two-pole model", flush=True)
        model = None
    for bname in (["round2", "revA"] if which == "all" else [which]):
        out = dict(board=bname, model=("TI OPAx197 PSpice model, Final 1.3 (sboma34d)" if model else
                                       "two-pole model (GBW 10 MHz, p2 30 MHz, Ro 375 ohm)"), cases={})
        b = S.board(bname)
        cu = {n: S.CuNet(b, n, "routed") for n in ("OPA_FB", "OPA_OUT", "AOUT", "OPA_IN", "DAC_OUT")}
        out["copper"] = {n: dict(len_mm=c.len_total, r_mohm=c.r_total * 1e3, l_nH=c.l_total * 1e9, c_pF=c.c_total * 1e12)
                         for n, c in cu.items()}
        for cable in (1e-9, 2e-9):
            for case in ("ideal", "routed"):
                r = loop(bname, case, cable, model)
                out["cases"][f"{case}_{cable * 1e9:g}nF"] = r
                print(f"[{bname}] {case:6s} cable {cable * 1e9:g} nF: crossover {r.get('f_cross_Hz', 0) / 1e6:.2f} MHz, "
                      f"phase margin {r.get('phase_margin_deg', float('nan')):.1f} deg, gain margin "
                      f"{r['gain_margin_dB'] if r['gain_margin_dB'] is not None else float('nan'):.1f} dB; closed loop "
                      f"{r['cl_gain_dc']:.4f} V/V, peaking {r['cl_peaking_dB']:.2f} dB, -3 dB {(r['cl_f3db_Hz'] or 0) / 1e3:.0f} kHz; "
                      f"DC out {r['v_out_dc']}, at laser {r['v_laser_dc']}",
                      flush=True)
        print("wrote", S.save(f"aout_{bname}.json", out))


if __name__ == "__main__":
    main()
