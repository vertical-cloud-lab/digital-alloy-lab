#!/usr/bin/env python3
"""The levels behind one verdict: ARM and GATE_FINAL in the fault deck with R13 or R12 bridged (the optocoupler LEDs'
series resistors), for a scratch copy built by cc_scratch.py.

    python3 cc_levels.py <name>          # writes out/levels_<name>.json

With the resistor bridged the logic gate drives the LED directly, and the net sits at the LED's forward voltage. The
fault study calls a logic net between 0.8 V and 2.0 V indeterminate, so the LED model's forward voltage decides the
class of the R13 bridge. This prints the level itself, and the LED current that the deck's LED model gives at it.
Simulated (ngspice 45.2, the fault deck's behavioral models); the LED current is calculated from the simulated level.

Round 6: U20 is an isolated gate driver, so R12 feeds no LED. Its row is then "R12 bridged (GATE_FINAL onto GATE_IN)":
the levels of GATE_FINAL and of GATE_IN (new: gate_in_high_level_V), and no LED current. With R12 in place GATE_IN is
0.81 of GATE_FINAL (R12 2.2k over R39 10k and U20's 200 kohm); bridged, it is all of it.
"""
import json
import math
import pathlib
import re
import sys

import numpy as np

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def led_current(v, i_s, n, rs, vt=0.025865):
    """Current of the deck's LED model (is, n, rs) at a forward voltage v, by bisection."""
    lo, hi = 1e-9, 1.0
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if n * vt * math.log(mid / i_s) + mid * rs > v:
            hi = mid
        else:
            lo = mid
    return lo


def main(name):
    import cc_faults as C
    f = C.load(name)
    nom = C.SCRATCH / name / "faults_nominal.json"
    C.numerics.NOM = json.loads(nom.read_text()) if nom.exists() else f.evaluate(C.numerics.run_deck(None))
    m = re.search(r"\.model dled6 d is=(\S+) n=(\S+) rs=(\S+)", (C.SCRATCH / name / "sim" / "spice" / "faults_models.py").read_text())
    i_s, n, rs = (float(x) for x in m.groups())
    rows = {}
    r6 = "gin" in f.SAVE                                       # round 6: the fault deck saves GATE_IN
    for what, fault in (("no fault", None), ("R13 bridged (ARM onto U21's LED)", ("short", "R13:1", "R13:2")),
                        ("R12 bridged (GATE_FINAL onto GATE_IN)" if r6 else "R12 bridged (GATE_FINAL onto U20's LED)",
                         ("short", "R12:1", "R12:2"))):
        C.numerics.LOG.clear()
        d = f.run_deck(fault, None, "")
        row = {}
        if r6:
            y = d["gin"]
            row["GATE_IN"] = dict(gate_in_high_level_V=round(float(np.median(y[y > 1.0])), 3),
                                  share_of_the_run_between_0p8_and_2p0_V=round(float(np.mean((y > 0.8) & (y < 2.0))), 3))
        for k, net in (("arm", "ARM"), ("gfin", "GATE_FINAL")):
            y = d[k]
            hi = y[y > 1.0]
            row[net] = dict(high_level_V=round(float(np.median(hi)), 3),
                            share_of_the_run_between_0p8_and_2p0_V=round(float(np.mean((y > 0.8) & (y < 2.0))), 3))
        if fault and not (r6 and "R12" in what):
            v = row["ARM" if "R13" in what else "GATE_FINAL"]["high_level_V"]
            row["led_current_at_that_level_mA_calculated"] = round(led_current(v, i_s, n, rs) * 1e3, 1)
        rows[what] = row
        print(name, what, row, flush=True)
    out = dict(about=__doc__.split("\n\n")[2].replace("\n", " "), design=C.rel(json.loads((C.SCRATCH / name / "setup.json").read_text())["design"]),
               led_model=dict(i_s=i_s, n=n, rs_ohm=rs), label="simulated; the LED current is calculated from the simulated level",
               rows=rows)
    (HERE / "out" / f"levels_{name}.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
