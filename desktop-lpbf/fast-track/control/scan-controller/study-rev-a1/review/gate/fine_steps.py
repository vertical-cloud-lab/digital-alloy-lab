"""Finding 7, a third check of the two verdicts that changed, which does not lean on numerics.py's detector.

    python3 fine_steps.py           # writes out/fine_steps.json

The ordered board's own deck (sim/spice/faults.py, unchanged), the study's own evaluate() and classify(), and one
change only: the largest time step, 200 ns in the study, is cut to 20 ns and to 5 ns over the whole run. No state
check and no step windows are involved. The two faults are run with the low input thresholds ("hi" in the study),
the variant in which the verdict changed.
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import time

import numerics

HERE = pathlib.Path(__file__).resolve().parent
FAULTS = [("short", "U53:1", "U53:2"), ("short", "U11:1", "U11:2")]
HI = dict(vth=0.81, ift=1e-3, uvh=1.3, uvl=1.0)
STEPS_NS = (200, 20, 5)


def run(f, deck, step_ns):
    with tempfile.TemporaryDirectory(prefix="fine_") as td:
        raw = pathlib.Path(td) / "out.raw"
        ctl = f.control(raw)
        assert " 0 200n\n" in ctl
        (pathlib.Path(td) / "deck.cir").write_text(deck + "\n" + ctl.replace(" 0 200n\n", f" 0 {step_ns:g}n\n"))
        t0 = time.time()
        r = subprocess.run(["ngspice", "-b", "deck.cir"], capture_output=True, text=True, timeout=3000, cwd=td)
        if not raw.exists():
            raise RuntimeError("ngspice failed\n" + (r.stdout + r.stderr)[-2000:])
        d = f.read_raw(raw)
    d["_runtime_s"] = time.time() - t0
    return d


def main():
    numerics.study(True)                     # the ordered board's faults module, from the scratch copy
    f = numerics.f
    nom = f.evaluate(run(f, f.build(None), 200))
    assert not any(nom[k] for k in "abcde"), nom
    rows = []
    for flt in FAULTS:
        deck = f.build(flt, None, **HI)
        for step in (STEPS_NS if len(sys.argv) < 2 else [float(x) for x in sys.argv[1:]]):
            r = f.evaluate(run(f, deck, step))
            c, viol, _ = f.classify(r, nom)
            rows.append(dict(fault=f.fault_id(flt, None, "hi"), largest_step_ns=step, verdict=c,
                             hazards="".join(k for k in "abcde" if viol[k]), violation_us={k: r[k] for k in "abcde"},
                             gate_on_fraction_of_nominal=r["on_fraction"], runtime_s=round(r["runtime_s"], 1)))
            print(rows[-1], flush=True)
    (HERE / "out" / "fine_steps.json").write_text(json.dumps(dict(
        about="Simulated (review/gate/fine_steps.py): the ordered board's fault deck and the study's own evaluation, "
              "with only the largest time step changed (the study uses 200 ns). Low input thresholds.",
        rows=rows), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
