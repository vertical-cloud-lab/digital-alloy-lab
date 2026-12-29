"""Runs round 3's own fault deck on round 3 plus the review's fixes (fixes_a1.py), to check the fixes end to end.

    python3 check_fixes.py                  # the fixes that need no Pico pin
    python3 check_fixes.py 9 7              # also: channel B's request on Pico pin 9, gate read-back on pin 7
                                            # (pins picked for the test only)
    writes out/check_fixes.json (or out/check_fixes_split.json)

It builds a scratch copy of kicad/ and sim/ with a circuit_a1.py that is round 3's file followed by fixes_a1.apply(),
so faults_a1.py sees the fixed part list. Nothing in round3/ or the ordered board's files is edited.
"""
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parents[2]
ARGS = sys.argv[1:]
GREQ_B_PIN = ARGS[0] if len(ARGS) > 0 else None
READBACK_PIN = ARGS[1] if len(ARGS) > 1 else None

root = pathlib.Path(os.environ.get("GATE_SCRATCH_FIXED") or (pathlib.Path(tempfile.gettempdir()) / "gate-review-fixed"))
if root.exists():
    shutil.rmtree(root)
root.mkdir(parents=True)
for d in ("kicad", "sim"):
    shutil.copytree(SC / d, root / d)
shutil.copy(SC / "study-rev-a1" / "round3" / "circuit_a1.py", root / "circuit_a1_orig.py")
shutil.copy(SC / "study-rev-a1" / "round3" / "faults_a1.py", root / "sim" / "spice" / "faults_a1.py")
shutil.copy(HERE / "fixes_a1.py", root / "fixes_a1.py")
(root / "sim" / "spice" / "out").mkdir(exist_ok=True)
(root / "circuit_a1.py").write_text(
    "import circuit_a1_orig as _o, fixes_a1\n"
    "D, P = _o.D, _o.P\n"
    "NEW_IC = dict(_o.NEW_IC)\n"
    f"NEW_PASSIVE = fixes_a1.apply(D, P, list(_o.NEW_PASSIVE), greq_b_pin={GREQ_B_PIN!r}, gate_readback_pin={READBACK_PIN!r})\n")
sys.path[:0] = [str(root / "sim" / "spice"), str(root)]
argv, sys.argv = sys.argv, ["x"]
A = importlib.import_module("faults_a1")
sys.argv = argv
f = A.f
if os.environ.get("GATE_CHECK"):              # numerics.py: check every state change, finer steps where one fails
    import numerics
    numerics.attach(f)

_pl = f.part_lines


def part_lines(ref, nd, opened):
    if ref == "Q3":                                   # the FET that replaces D12 (same model as Q2)
        return [f.M.nmos_inst("Q3", nd("3"), nd("1"), nd("2"), "typ")]
    if ref == "U62":
        return ["XU62 " + " ".join(nd(str(i)) for i in range(1, 5)) + " el357"]
    return _pl(ref, nd, opened)


f.part_lines = part_lines
if GREQ_B_PIN:
    f.PICO_OUT[GREQ_B_PIN] = "greq"                   # the firmware drives both request pins together in normal use
    f.PICO_IN.discard(GREQ_B_PIN)
if READBACK_PIN:
    f.PICO_IN.add(READBACK_PIN)
    f.PICO_OUT.pop(READBACK_PIN, None)

_pico = f.pico_lines
PAD = dict(pull="none")


def pico_lines(nd):
    L = _pico(nd)
    for pin in ("29", "31", "32", "34"):              # the pads that read IN1..IN4 through 100 k
        n = nd(pin)
        if PAD["pull"] == "down":
            L.append(f"RA1pd{pin} {n} 0 65k")
        elif PAD["pull"] == "low":
            L.append(f"RA1lo{pin} {n} 0 125")
    return L


f.pico_lines = pico_lines


def one(fault, opull, pad):
    PAD["pull"] = pad
    nom = f.evaluate(f.run_deck(None))
    if fault is None:
        return dict(pico_pad=pad, fault="none", hazards_us={k: round(nom[k], 1) for k in "abcde"},
                    requested_gate_delivered=round(nom["on_fraction"], 3))
    r = f.evaluate(f.run_deck(fault, opull))
    c, viol, ind = f.classify(r, nom)
    return dict(pico_pad=pad, fault=" ".join(fault), open_node_pulled=opull, verdict=c,
                hazards_us={k: round(r[k], 1) for k in "abcde"}, requested_gate_delivered=round(r["on_fraction"], 3))


if __name__ == "__main__":
    rows = []
    cases = [(None, None)] + [(("open", p), pull) for p in ("R51:2", "R52:2", "R85:2", "R86:2") for pull in ("up", "down")]
    for pad in ("none", "down", "low"):
        for fault, opull in cases:
            r = one(fault, opull, pad); rows.append(r); print(r, flush=True)
    PAD["pull"] = "none"
    name = "check_fixes_split.json" if GREQ_B_PIN else "check_fixes.json"
    (HERE / "out" / name).write_text(json.dumps(dict(
        about="Round 3 plus fixes_a1.py, through round 3's own deck (review/gate/check_fixes.py). Simulated. "
              "The clamp changes (Q3, C76) are checked in clamp.py and the Q2 change in supply.py, which model the "
              "analog side that this deck leaves out.",
        greq_b_pin=GREQ_B_PIN, gate_readback_pin=READBACK_PIN, rows=rows), indent=1) + "\n")
