#!/usr/bin/env python3
"""What R8 is for, in the fault deck: the Pico's GATE_REQ pad left as an input in the state erratum RP2350-E9 describes.

    python3 cc_e9.py <name>          # the scratch copy's name (cc_scratch.py); writes out/e9_<name>.json

The scratch copy's fault deck (sim/spice/faults.py, no solder fault), with one change: between requests the pad does
not drive GATE_REQ low. It is released, and while its voltage is between 0.8 V and 2.2 V it sources 120 uA (RP2350
data sheet, erratum E9: about 120 uA, the pad holds itself near 2.2 V, a pull of 8.2 kohm or less stops it; the
current against voltage is not in the data sheet, so the shape here is a model). Firmware, frames, heartbeat and
permits run as in the deck's timeline. R8 is tried at the design's value, at 100 k (rev A) and at 8.2 k.
A model result: it shows whether R8 can pull the released pad through the undefined region, not what a real pad does.
"""
import json
import os
import pathlib
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SCRATCH = pathlib.Path(os.environ.get("CIRCUIT_CHECKS_SCRATCH", "/tmp/r4-circuit-checks"))


def main(name):
    sys.path.insert(0, str(HERE))
    import cc_faults
    f = cc_faults.load(name)
    numerics = cc_faults.numerics
    nom = json.loads((SCRATCH / name / "faults_nominal.json").read_text()) if (SCRATCH / name / "faults_nominal.json").exists() \
        else f.evaluate(numerics.run_deck(None))
    numerics.NOM = nom
    base = f.build
    n = f.nodename("A1", "11")
    low = f"BA1o11l {n} 0 I = V(pen)*(1-V(lg_greq))*V({n})/{f.RP_RLO} + (1-V(pen))*V({n})/50k"
    e9 = (f"BA1o11l {n} 0 I = (1-V(pen))*V({n})/50k\n"
          f"BA1e9 n_p3V3 {n} I = V(pen)*(1-V(lg_greq))*120u/(1+exp(-(V({n})-0.8)/0.02))*min(1,max(0,(2.2-V({n}))/0.05))")
    r8_line = f.part_lines("R8", lambda p: f.nodename("R8", p), set())[0]
    rows = {}
    for r8 in (None, "100k", "8.2k"):
        def build(*a, _r8=r8, **k):
            d = base(*a, **k)
            assert d.count(low) == 1, low
            d = d.replace(low, e9)
            if _r8:
                assert d.count(r8_line) == 1
                d = d.replace(r8_line, " ".join(r8_line.split()[:3] + [_r8]))
            return d
        f.build = build
        numerics.LOG.clear()
        t0 = time.time()
        try:
            d = f.run_deck(None)
            r = f.evaluate(d)
            t = d["time"] * 1e6
            ends = [float(d["greq"][np.searchsorted(t, b - 0.5)]) for a, b in f.WIN["a"] if a > 400 and b - a > 3]
            c, viol, ind = f.classify(r, nom)
            rows[r8 or r8_line.split()[3] + " (as designed)"] = dict(
                gate_req_just_before_the_next_request_V=dict(min=round(min(ends), 3), max=round(max(ends), 3)),
                reads_as="high (above the deck's 1.5 V threshold)" if max(ends) > 1.5 else
                         ("not a valid low (above 0.8 V)" if max(ends) > 0.8 else "low"),
                verdict=c, hazards="".join(k for k in "abcde" if viol[k]), us={k: r[k] for k in "abcde"},
                on_fraction=r["on_fraction"], state_changes_with_no_cause=[q["events_per_try"] for q in numerics.LOG],
                run_time_s=round(time.time() - t0, 1))
        except Exception as e:                                # noqa: BLE001
            rows[r8 or "as designed"] = dict(not_run=str(e)[-300:])
        finally:
            f.build = base
        print(r8 or "as designed", rows[list(rows)[-1]], flush=True)
    out = dict(about=__doc__.split("\n\n")[2].replace("\n", " "), design=json.loads((SCRATCH / name / "setup.json").read_text())["design"].replace(str(HERE.parents[2]) + "/", ""),
               label="simulated (ngspice 45.2, the fault deck's behavioral models); the pad's leak is a model built on the "
                     "erratum's two numbers", r8=rows)
    (HERE / "out" / f"e9_{name}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
