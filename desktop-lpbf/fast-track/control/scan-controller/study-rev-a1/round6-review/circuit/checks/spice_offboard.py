#!/usr/bin/env python3
"""A second way for two of the off-board findings: ngspice instead of the closed forms in offboard.py.

  S3  valve G-04's coil on IN2 with no diode: the kick across R42 when the relay opens
  S1  the gate output into three guesses at the laser's input: current, and power in R34

Part values and pin connections are read from round6/design.py (and asserted); the diode models are generic ones
typed in here. The coil's current and inductance, the cable's capacitance and the laser's input are estimates:
no file gives them. Needs ngspice on the PATH.

    python3 checks/spice_offboard.py [--md out/spice_offboard.md]
"""
import importlib.util
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
R6 = os.path.normpath(os.path.join(HERE, "..", "..", "..", "round6", "design.py"))


def load_parts():
    spec = importlib.util.spec_from_file_location("design_r6_spice", R6)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return {p.ref: p for p in mod.PARTS}


def ohms(text):
    m = re.fullmatch(r"([0-9.]+)([RkM]?)", text)
    return float(m.group(1)) * {"": 1.0, "R": 1.0, "k": 1e3, "M": 1e6}[m.group(2)]


def run(deck):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "deck.cir")
        with open(path, "w") as f:
            f.write(deck)
        out = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, timeout=300).stdout
    got = {}
    for line in out.splitlines():
        m = re.match(r"\s*([a-z0-9_]+)\s*=\s*([-+0-9.eE]+)", line)
        if m:
            got[m.group(1)] = float(m.group(2))
    return got, out


MODELS = """
.model D4148 D(Is=2.52n Rs=0.568 N=1.752 Cjo=4p M=0.4 tt=20n BV=100 IBV=100u)
.model DLEDG D(Is=1e-18 N=2.6 Rs=8 BV=5 IBV=10u)
.model DOPTO D(Is=1e-13 N=1.7 Rs=3 BV=6 IBV=10u)
.model DCLAMP D(Is=1e-14 N=1.0 Rs=1)
.model DTVS15 D(Is=1e-12 N=1.5 Rs=0.5 BV=16.7 IBV=1m)
.model SWR SW(Ron=0.05 Roff=1e10 Vt=0.5 Vh=0.1)
"""


def coil_deck(r42, i_coil, l_coil, c_cable):
    r_coil = 24.0 / i_coil
    t_end = max(6.0 * l_coil / (r42 + r_coil), 20e-6) + 1e-3
    return f"""* G-04's coil on IN2, no diode: relay opens at 1 ms
V24 p24 0 DC 24
S1 p24 fin2 ctl 0 SWR
Vctl ctl 0 PWL(0 1 1m 1 1.0002m 0)
Lcoil fin2 lx {l_coil} ic={i_coil}
Rcoil lx 0 {r_coil}
Ccab fin2 0 {c_cable}
* the board: J4 pin 2 -> R42 -> FA2 -> green LED -> FL2 -> optocoupler LED -> 0V_F; D52 from 0V_F to FA2
R42 fin2 fa2 {r42}
D42 fa2 fl2 DLEDG
DU42 fl2 0 DOPTO
D52 0 fa2 D4148
{MODELS}
.tran 0.1u {t_end} 0.9995m 0.1u uic
Bvr vr 0 V=v(fin2)-v(fa2)
Rvr vr 0 1meg
.meas tran vr42_min MIN v(vr)
.meas tran e_r42 INTEG par('v(vr)*v(vr)/{r42}') from=1m to={t_end}
.meas tran t_back WHEN v(vr)={-0.5 * i_coil * r42} RISE=1
.end
"""


def gate_deck(v12, roh, r34, r35, load):
    return f"""* GATE_OUT high into a guess at the laser's input
V12 vdd 0 DC {v12}
Roh vdd drv {roh}
R34 drv gout {r34}
R35 gout 0 {r35}
D11 0 gout DTVS15
{load}
{MODELS}
.op
.control
op
let vg = v(gout)
let i34 = (v(drv)-v(gout))/{r34}
let p34 = i34*i34*{r34}
print vg i34 p34
.endc
.end
"""


def main():
    parts = load_parts()

    def pins(ref):
        return parts[ref].pins

    def val(ref):
        return parts[ref].value.split()[0]

    # the wiring this rests on
    assert set(pins("R42").values()) == {"FIN2", "FA2"}, pins("R42")
    assert pins("D52") == {"1": "FA2", "2": "0V_F"}, pins("D52")          # pin 1 is the cathode
    assert set(pins("R34").values()) == {"GATE_DRV_L", "GATE_OUT"}, pins("R34")
    assert set(pins("R35").values()) == {"GATE_OUT", "GND_L"}, pins("R35")
    assert pins("D11") == {"1": "GATE_OUT", "2": "GND_L"}, pins("D11")
    r42, r34, r35 = ohms(val("R42")), ohms(val("R34")), ohms(val("R35"))
    assert (r42, r34, r35) == (4700.0, 100.0, 10000.0), (r42, r34, r35)

    lines = ["# Two off-board findings a second way: ngspice", "",
             "Written by `checks/spice_offboard.py`. Part values and connections are read from `round6/design.py`;",
             "the diode models are generic. The coil's current and inductance, the cable's capacitance and the",
             "laser's input are estimates.", ""]

    # ---- S3 ----
    lines += ["## S3. Valve G-04's coil on IN2 with no diode", "",
              "The relay opens at 1 ms with the coil's full current flowing. No arc is modeled at the relay's",
              "contact, so this is the most the board could see. R42 is a 1206 part rated 200 V.", "",
              "| Coil current | Inductance | Cable | Peak across R42, simulated | Closed form (I x R42) | "
              "Time to half | Energy in R42, simulated | Closed form (L I^2 / 2, R42's share) |",
              "|---|---|---|---|---|---|---|---|"]
    worst = 0.0
    least = 1e9
    for i_coil in (0.25, 0.44):
        for l_coil in (0.1, 0.3, 1.0):
            for c_cable in (0.3e-9, 3e-9):
                got, raw = run(coil_deck(r42, i_coil, l_coil, c_cable))
                if "vr42_min" not in got:
                    sys.stderr.write(raw[-2000:])
                    raise SystemExit("ngspice gave no result")
                peak = -got["vr42_min"]
                worst, least = max(worst, peak), min(least, peak)
                r_coil = 24.0 / i_coil
                e_closed = 0.5 * l_coil * i_coil ** 2 * r42 / (r42 + r_coil)
                lines.append(f"| {i_coil:.2f} A | {l_coil:.1f} H | {c_cable * 1e9:.1f} nF | {peak:,.0f} V | "
                             f"{i_coil * r42:,.0f} V | {(got.get('t_back', float('nan')) - 1e-3) * 1e6:.0f} us | "
                             f"{got.get('e_r42', float('nan')) * 1e3:.1f} mJ | {e_closed * 1e3:.1f} mJ |")
    lines += ["", f"Simulated peaks: {least:,.0f} to {worst:,.0f} V across a 200 V part. "
              "The closed form in `offboard.py` gave 1,175 and 2,068 V.", ""]
    ok_s3 = least > 200.0

    # ---- S1 ----
    lines += ["## S1. The gate output into three guesses at the laser's input", "",
              "U27's output high is modeled as `+12V_L` behind its pull-up resistance (0 to 7.5 ohm). PS2's own",
              "limit (84 mA rated) is not modeled, so the 50 ohm rows are an upper bound. R34 is rated 0.1 W.", "",
              "| Laser input (a guess) | `+12V_L` | U27 pull-up | At the input | Current in R34 | Power in R34 |",
              "|---|---|---|---|---|---|"]
    loads = [("10 kohm to ground", "RL gout 0 10k"),
             ("50 ohm to ground", "RL gout 0 50"),
             ("5 V logic with a clamp diode to its 5.0 V rail", "DCL gout v5 DCLAMP\nV5 v5 0 DC 5.0\nRL gout 0 10k")]
    over = 0
    for name, load in loads:
        for v12 in (11.03, 13.57):                 # limits.py's +12V_L range
            for roh in (0.0, 7.5):
                got, raw = run(gate_deck(v12, roh, r34, r35, load))
                if "p34" not in got:
                    sys.stderr.write(raw[-2000:])
                    raise SystemExit("ngspice gave no result")
                flag = " **over**" if got["p34"] > 0.1 else ""
                over += got["p34"] > 0.1
                lines.append(f"| {name} | {v12:.2f} V | {roh:.1f} ohm | {got['vg']:.2f} V | "
                             f"{got['i34'] * 1e3:.1f} mA | {got['p34']:.3f} W{flag} |")
    lines += ["", "Into 10 kohm nothing is near a limit. Into 50 ohm or into a clamped 5 V input, R34 is over its "
              "rating and the laser's input carries tens of milliamps: the same result as `offboard.py`.", ""]

    text = "\n".join(lines)
    if "--md" in sys.argv:
        with open(sys.argv[sys.argv.index("--md") + 1], "w") as f:
            f.write(text + "\n")
    print(text)
    print(f"\nS3 confirmed: {ok_s3}; S1 rows over R34's rating: {over} of 12")
    return 0 if (ok_s3 and over >= 8) else 1


if __name__ == "__main__":
    sys.exit(main())
