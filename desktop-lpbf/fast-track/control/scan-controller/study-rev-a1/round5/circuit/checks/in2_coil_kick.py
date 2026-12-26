"""What J4's IN2 sees when the trace-sample valve switches off.

PR 506 lands IN2 on X3:22, which is the + terminal of valve G-04's 24 VDC coil (ASCO 8262G022), switched by relay
KA4's contact. Its cable core tables name a suppressor for G-01's plug only. So when KA4 opens, the coil's current
has nowhere to go except its own capacitance, the relay's arc, and the board's input: R42 (4.7 kohm, 1206) in series
with D52 (the "reverse protection" 1N4148W across the two LEDs).

Three cases, ngspice transient:
  A. the contact opens cleanly (no arc): the upper bound for R42
  B. the contact arcs and holds 400 V across itself (a stand-in for a showering arc)
  C. a flyback diode across the coil: what the fix gives

The coil is an estimate: a 10 W-class DC coil at 24 V is 0.44 A and 54 ohm; its inductance is swept 0.1 to 1 H
because ASCO does not publish it. The peak voltage across R42 in case A does not depend on the inductance (it is
the coil current times 4.7 kohm); only the duration does. A closed form is checked against the simulation.

Run: python in2_coil_kick.py     (needs ngspice; writes out/in2_coil_kick.json)
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

I_COIL = 24.0 / 54.0
R42 = 4700.0


def run(case, L, c_node=600e-12):
    arc = "Darc coil p24 DARC" if case == "B" else ""
    fw = "Dfw 0 coil D4007" if case == "C" else ""
    deck = f"""* IN2 on the trace-sample valve's coil, case {case}
V1 p24 0 DC 24
S1 p24 coil ctrl 0 SWK
Vctrl ctrl 0 PULSE(1 0 1m 1u 1u 1 2)
.model SWK SW(Ron=0.05 Roff=1e10 Vt=0.5 Vh=0)
{arc}
{fw}
Lc coil n1 {L}
Rc n1 0 54
Cc coil 0 {c_node}
R42 coil fa {R42}
D52 0 fa D4148
Dled fa fl DLED
Dopto fl 0 DOPTO
.model D4148 D(Is=2.52n Rs=0.568 N=1.752 Cjo=4p Bv=100 Ibv=5u Tt=5n)
.model D4007 D(Is=7n Rs=0.034 N=1.8 Cjo=18p Bv=1000 Tt=5u)
.model DLED D(Is=1e-17 N=3.2 Rs=8 Bv=5 Ibv=10u)
.model DOPTO D(Is=1e-13 N=1.9 Rs=2 Bv=6 Ibv=10u)
.model DARC D(Is=1e-12 N=2 Rs=2 Bv=400 Ibv=1m)
.options reltol=1e-4 abstol=1e-9 vntol=1e-4 method=gear
.control
tran 0.05u 6m 0.9m 0.2u
let vr = v(coil)-v(fa)
let pr = vr*vr/{R42}
meas tran vmin min v(coil)
meas tran vrmax max vr
meas tran vrmin min vr
meas tran pmax max pr
meas tran er integ pr from=1m to=6m
meas tran iledmin min i(V1)
let over = vr lt -400
meas tran t400 integ over from=1m to=6m
let over2 = vr lt -200
meas tran t200 integ over2 from=1m to=6m
print vmin vrmin pmax er t400 t200
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "deck.cir")
        open(p, "w").write(deck)
        r = subprocess.run(["ngspice", "-b", p], capture_output=True, text=True, timeout=300)
    vals = {}
    for line in r.stdout.splitlines():
        for key in ("vmin", "vrmin", "pmax", "er", "t400", "t200"):
            if line.strip().startswith(key + " ="):
                vals[key] = float(line.split("=")[1].split()[0])
    if len(vals) < 6:
        raise RuntimeError(r.stdout[-1500:] + r.stderr[-1500:])
    return vals


res = []
for L in (0.1, 0.3, 0.7, 1.0):
    for case in "ABC":
        v = run(case, L)
        # closed form for case A: the current steps into R42 (the node capacitance charges in R42 x C = 2.8 us),
        # peak = I x R42, decay L / (R42 + 54), energy in R42 = 0.5 L I^2 x R42 / (R42 + 54)
        cf = dict(v_peak=I_COIL * R42, tau_us=1e6 * L / (R42 + 54), e_mJ=1e3 * 0.5 * L * I_COIL ** 2 * R42 / (R42 + 54)) if case == "A" else None
        res.append(dict(case=case, L_H=L, v_node_min_V=round(v["vmin"], 1), v_r42_peak_V=round(-v["vrmin"], 1),
                        p_r42_peak_W=round(v["pmax"], 2), e_r42_mJ=round(1e3 * v["er"], 2),
                        time_over_400V_us=round(1e6 * v["t400"], 1), time_over_200V_us=round(1e6 * v["t200"], 1), closed_form=cf))
        r = res[-1]
        print(f"case {case}  L {L:4.1f} H: node min {r['v_node_min_V']:8.1f} V, across R42 {r['v_r42_peak_V']:7.1f} V, "
              f"peak {r['p_r42_peak_W']:7.2f} W, energy in R42 {r['e_r42_mJ']:6.2f} mJ, over 200 V for {r['time_over_200V_us']:6.1f} us"
              + (f"   [closed form: {cf['v_peak']:.0f} V, {cf['e_mJ']:.1f} mJ]" if cf else ""))

a = [r for r in res if r["case"] == "A"]
agree = max(abs(r["e_r42_mJ"] - r["closed_form"]["e_mJ"]) / r["closed_form"]["e_mJ"] for r in a)
print(f"case A against its closed form: energy within {100 * agree:.1f} %, "
      f"peak within {100 * max(abs(r['v_r42_peak_V'] - r['closed_form']['v_peak']) / r['closed_form']['v_peak'] for r in a):.1f} %")
json.dump(dict(coil=dict(i_A=I_COIL, r_ohm=54, note="estimate: a 10 W-class 24 VDC coil; inductance swept"),
               r42=dict(ohm=R42, package="1206", working_V=200, overload_V=400, note="typical thick-film 1206 limits"),
               results=res, closed_form_agreement=agree), open(os.path.join(OUT, "in2_coil_kick.json"), "w"), indent=1)
