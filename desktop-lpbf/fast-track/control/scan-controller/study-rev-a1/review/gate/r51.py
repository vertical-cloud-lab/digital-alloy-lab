"""An open R51 (or R52): the shared 10 k pull-up on IN1 (O2 OK) or IN2 (valve open) is gone. When does it read "OK"?

Uses round 3's own deck (faults_a1.py, through scratch.py) with three changes that its stimulus does not cover:
- the Pico's pads on IN1_RB..IN4_RB keep a pull-down while the firmware runs (the RP2350's reset state has the pull-down
  on, and the SDK's gpio_init() leaves the pulls as they are), 65 k here; or a pull-up; or none;
- the O2 input is lost from 790 us to 880 us while the gate is being requested (as in faults.py), and the count is how
  long GATE_OUT stays on in that window ("b");
- candidate fixes are added to the netlist as extra lines.

  python3 r51.py     # -> out/r51.json
"""
import json, pathlib, itertools, concurrent.futures as cf
from scratch import load

HERE = pathlib.Path(__file__).resolve().parent
f, A = load()
_pico, _build = f.pico_lines, f.build
STATE = dict(pull="none", extra=[], drop=[])


def pico_lines(nd):
    L = _pico(nd)
    for pin in ("29", "31", "32", "34"):
        n = nd(pin)
        if STATE["pull"] == "down":
            L.append(f"RA1pd{pin} {n} 0 65k")
        elif STATE["pull"] == "up":
            L.append(f"RA1pu{pin} n_p3V3 {n} 65k")
        elif STATE["pull"] == "low":            # the pin driven low (firmware fault or a damaged pad)
            L.append(f"RA1lo{pin} {n} 0 125")
    return L


def build(*a, **k):
    d = _build(*a, **k)
    lines = [l for l in d.split("\n") if not any(l.startswith(x + " ") for x in STATE["drop"])]
    return "\n".join(lines + STATE["extra"])


f.pico_lines, f.build = pico_lines, build
FIXES = {
    "as drawn": dict(extra=[], drop=[]),
    "second 10 k pull-up on IN1 and IN2": dict(extra=["RR51b n_p3V3 n_IN1 10k", "RR52b n_p3V3 n_IN2 10k"], drop=[]),
    "Pico reads P1_OK and P1_OK_B instead (R73, R74 off IN1, IN2)": dict(
        extra=["RR73x n_P1_OK n_IN1_RB 1k", "RR74x n_P1_OK_B n_IN2_RB 1k"], drop=["RR73", "RR74"]),
    "both": dict(extra=["RR51b n_p3V3 n_IN1 10k", "RR52b n_p3V3 n_IN2 10k", "RR73x n_P1_OK n_IN1_RB 1k", "RR74x n_P1_OK_B n_IN2_RB 1k"],
                 drop=["RR73", "RR74"]),
}


def one(fix, pull, fault, opull):
    STATE.update(pull=pull, **FIXES[fix])
    nom = f.evaluate(f.run_deck(None))
    if fault is None:
        return dict(fix=fix, pico_pad=pull, fault="none", b_us=nom["b"], on_fraction=nom["on_fraction"])
    r = f.evaluate(f.run_deck(("open", fault), opull))
    c, viol, ind = f.classify(r, nom)
    return dict(fix=fix, pico_pad=pull, fault=f"open {fault}", open_node_pulled=opull, cls=c, b_us=r["b"], e_us=r["e"],
                on_fraction=r["on_fraction"], in1_min_high_V=None, indeterminate=ind)


if __name__ == "__main__":
    rows = []
    for fix in FIXES:
        for pull in ("none", "down", "up", "low"):
            for fault, opull in ((None, None), ("R51:2", "up"), ("R51:2", "down"), ("R52:2", "down")):
                r = one(fix, pull, fault, opull); rows.append(r); print(r, flush=True)
    (HERE / "out" / "r51.json").write_text(json.dumps(dict(
        about="Simulated (round 3's deck through review/gate/r51.py). b_us: simulated microseconds of GATE_OUT on while O2 "
              "or the valve is lost (the window is 85 us for O2 and 18 us for the valve; time is scaled as in faults.py).",
        rows=rows), indent=1, default=float) + "\n")
