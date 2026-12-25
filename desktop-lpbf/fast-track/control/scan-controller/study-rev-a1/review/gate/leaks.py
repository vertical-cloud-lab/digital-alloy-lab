"""Damaged or contaminated inputs as a resistance to ground or to +3V3 (PR 653, item 6), on round 3's own deck.

    python3 leaks.py            # writes out/leaks.json

An ESD-damaged CMOS input, flux residue or moisture shows up first as leakage, not as a dead short. Each case adds
one resistor to round 3's deck and reports which hazards appear (faults.py's rules: a = gate on with no request,
b = with a permit missing, c = past T_max, d = with frames or heartbeat stopped, e = with no RESET) and whether the
requested gate still gets through. Resistor values are real; only the timing capacitors are scaled in faults.py.
"""
import json
import multiprocessing
import pathlib

import pairs                      # sets up the deck and the extra-line hook

f, HERE = pairs.f, pathlib.Path(__file__).resolve().parent
N = f.node
CASES = []
for net, to, values, why in (
        ("DW_RC", "0", ("2.2Meg", "1Meg", "470k", "220k", "100k"), "T_max timer's node (U52 pin 7, on jumper JP2), R61 = 100 k"),
        ("HBP_RC", "0", ("4.7Meg", "2.2Meg", "1Meg", "470k", "220k"), "host timer's node (U51 pin 7), R60 = 249 k"),
        ("WDH_RC", "0", ("470k", "220k", "100k", "47k"), "firmware watchdog's node (U12 pin 7), R38 = 49.9 k"),
        ("WDS_RC", "0", ("220k", "100k", "47k", "22k"), "frame watchdog's node (U10 pin 7), R10 = 30.1 k"),
        ("BTN_RC", "0", ("47k", "22k", "15k", "10k", "4.7k"), "RESET input (U53 pin 3, on J9 and SW2), R63 = 10 k"),
        ("IN1_A", "0", ("4.7Meg", "1Meg", "470k", "220k", "100k"), "channel A's O2 input (U50 pin 1), 1 M pull-up"),
        ("IN1_B", "0", ("4.7Meg", "1Meg", "470k", "220k", "100k"), "channel B's O2 input (U60 pin 1), 1 M pull-up"),
        ("IN1", "0", ("100k", "47k", "22k", "10k", "4.7k"), "the shared O2 node (U41 pin 4), R51 = 10 k"),
        ("GREQ_A", "n_p3V3", ("10k", "2.2k", "1k", "470"), "channel A's request input (U13 pin 1), behind R70 = 1 k"),
        ("GREQ_B", "n_p3V3", ("10k", "2.2k", "1k", "470"), "channel B's request input (U59 pin 1), behind R71 = 1 k"),
        ("GATE_REQ", "n_p3V3", ("10k", "1k", "330", "100"), "the Pico's request pin, R8 = 100 k to ground")):
    for v in values:
        CASES.append((net, to, v, why))


def job(c):
    net, to, v, why = c
    r = pairs.run(None, extra=[f"RLEAK {N(net)} {to} {v}"])
    return dict(node=net, what=why, leak=v, to="ground" if to == "0" else "+3V3",
                hazards="".join(k for k in "abcde" if r[k] > 1.0), us={k: round(r[k], 1) for k in "abcde"},
                requested_gate_delivered=round(r["on_fraction"], 3))


def both(v):
    r = pairs.run(None, extra=[f"RLEAKA {N('IN1_A')} 0 {v}", f"RLEAKB {N('IN1_B')} 0 {v}"])
    return dict(node="IN1_A and IN1_B", what="both channels' O2 inputs", leak=v, to="ground",
                hazards="".join(k for k in "abcde" if r[k] > 1.0), us={k: round(r[k], 1) for k in "abcde"},
                requested_gate_delivered=round(r["on_fraction"], 3))


if __name__ == "__main__":
    # separate processes, not threads: pairs.run() keeps the extra netlist lines in a module global
    with multiprocessing.Pool(4) as pool:
        rows = pool.map(job, CASES, chunksize=1) + pool.map(both, ("1Meg", "470k", "220k", "100k", "47k"), chunksize=1)
    for r in rows:
        print(r["node"], r["leak"], "to", r["to"], "->", r["hazards"] or "-", r["us"], r["requested_gate_delivered"], flush=True)
    (HERE / "out" / "leaks.json").write_text(json.dumps(dict(
        about="Leaky inputs on round 3's deck (review/gate/leaks.py). Simulated, time-scaled as in faults.py.", rows=rows),
        indent=1) + "\n")
