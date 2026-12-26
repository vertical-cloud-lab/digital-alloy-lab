#!/usr/bin/env python3
"""Round 6 circuit checks (issue 551; round 4's runner, PR 653): the repo's gate simulations, the gate review's supply cases and the
solder-fault study, run on any design folder from a scratch copy under /tmp.

    python3 circuit_checks.py <design folder> --name <name> [--board <file.kicad_pcb>] [--steps a,b,...]
                              [--workers 3] [--until HH:MM] [--extra A:1,B:2;...]

<design folder> holds design.py and scan-controller.kicad_pcb (--board names another board file). Examples:

    python3 circuit_checks.py ../../../kicad --name revA --steps setup,gate,permit,supply      # the ordered board
    python3 circuit_checks.py .. --name round6                                                 # round 6, every step
    python3 circuit_checks.py /path/to/variant --name variant1 --until 14:30                   # a variant of round 6

Steps, in this order (default: all):
    setup    cc_scratch.py   the scratch copy, the substitutions, the bridge candidates from the design's board
    boards   cc_boards.py    bridge candidates against rev A's and round 2's boards
    gate     cc_gate.py      sim/spice/gate.py
    permit   cc_gate.py      sim/spice/permit.py
    analog   cc_gate.py      sim/spice/analog.py (its arm path uses the same optocoupler model)
    supply   cc_supply.py    review/gate/supply.py and q2_margin.py for the design's Q2; for a design with no Q2
                             (round 6), supply.py's waveforms on cc_supply6.py's deck
    supply6  cc_supply6.py   round 6's supply study (U20 an isolated gate driver, the two dividers); skipped for a
                             design that is not that circuit. Before faults: three bridge verdicts come from its group L
    faults   cc_faults.py    sim/spice/faults.py with review/gate/numerics.py attached, and the Pico pins 10-11 cases
    e9       cc_e9.py        the Pico's request pad left as an input (erratum RP2350-E9) against R8
    levels   cc_levels.py    ARM and GATE_FINAL with R13 or R12 bridged (the level behind one verdict)
    table    cc_table.py     out/compare_<name>.json, out/table_<name>.csv, out/faults_compare_<name>.csv
                             (rev A, round 2 and this design side by side)

--workers is the number of ngspice processes at once in the supply, supply6 and faults steps (the others run one).
--extra adds pad pairs to the fault list as bridges (as cc_faults.py --extra): pairs the board list does not hold.
--until (UTC) stops the faults step from starting new decks after that time; what was not reached is "not run".
The setup step builds the scratch copy from nothing: it deletes what an earlier run of that name left in the scratch
folder, the fault study's finished decks included (nothing in out/). To carry on a fault study that was stopped,
leave setup out: --steps faults,e9,table.
Nothing under kicad/, sim/, production/, round2/, round3/ or review/ is written: every deck runs from
$CIRCUIT_CHECKS_SCRATCH/<name> (default /tmp/r6-circuit-checks/<name>). Needs ngspice 45, numpy, and KiCad 9's
pcbnew with shapely for the setup step. Run times of each step go to out/run_times_<name>.json.
"""
import json
import os
import pathlib
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
STEPS = ["setup", "boards", "gate", "permit", "analog", "supply", "supply6", "faults", "e9", "levels", "table"]


def round6_circuit(design):
    """True for a design folder whose gate circuit is the one cc_supply6.py holds (no Q2, U20 an isolated driver, R39)."""
    sys.path.insert(0, str(HERE))
    import cc_scratch
    D = cc_scratch.load_design(pathlib.Path(design).resolve() / "design.py", "circuit_checks_design")
    P = {q.ref: q for q in D.PARTS}
    return "Q2" not in P and "R39" in P and P["U20"].value in cc_scratch.ISOLATORS


def main(argv):
    if not argv or argv[0].startswith("-"):
        raise SystemExit(__doc__)
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d        # noqa: E731
    design = argv[0]
    name = opt("--name") or pathlib.Path(design).resolve().name
    steps = (opt("--steps") or ",".join(STEPS)).split(",")
    bad = [s for s in steps if s not in STEPS]
    if bad:
        raise SystemExit(f"unknown step {bad}; steps are {STEPS}")
    workers = opt("--workers", "3")
    py = [sys.executable, "-B"]
    cmds = dict(
        setup=py + ["cc_scratch.py", name, design] + (["--board", opt("--board")] if opt("--board") else []),
        boards=py + ["cc_boards.py", name],
        gate=py + ["cc_gate.py", name, "gate"],
        permit=py + ["cc_gate.py", name, "permit"],
        analog=py + ["cc_gate.py", name, "analog"],
        levels=py + ["cc_levels.py", name],
        supply=py + ["cc_supply.py", name, "--workers", workers],
        supply6=py + ["cc_supply6.py", name, "--workers", workers, "--design", design],
        faults=py + ["cc_faults.py", name, "--workers", workers, "--pico"] + (["--until", opt("--until")] if opt("--until") else [])
        + (["--extra", opt("--extra")] if opt("--extra") else []),
        e9=py + ["cc_e9.py", name],
        table=py + ["cc_table.py", name])
    (HERE / "out").mkdir(exist_ok=True)
    tp = HERE / "out" / f"run_times_{name}.json"
    times = json.loads(tp.read_text()) if tp.exists() else {}
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for s in STEPS:
        if s not in steps:
            continue
        if s == "supply6" and not round6_circuit(design):
            print("== supply6: skipped (this design is not round 6's gate circuit)", flush=True)
            continue
        t0 = time.time()
        print(f"== {s}: {' '.join(cmds[s][2:])}", flush=True)
        r = subprocess.run(cmds[s], cwd=HERE, env=env)
        times[s] = dict(seconds=round(time.time() - t0, 1), workers=int(workers) if s in ("supply", "supply6", "faults") else 1,
                        ok=r.returncode == 0, command="python3 " + " ".join(cmds[s][2:]),
                        at_utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
        tp.write_text(json.dumps(times, indent=1) + "\n")
        if r.returncode != 0:
            raise SystemExit(f"step {s} failed (exit {r.returncode}): the steps after it were not run")


if __name__ == "__main__":
    main(sys.argv[1:])
