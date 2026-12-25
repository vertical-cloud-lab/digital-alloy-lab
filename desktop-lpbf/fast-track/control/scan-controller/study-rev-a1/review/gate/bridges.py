"""A solder bridge between the same net of the two channels, in the logic model (PR 653, item 2).

    python3 bridges.py          # writes out/cross_channel_bridges.json

Round 3 is not laid out, so which of these nets end up as neighbors is still open. The question here is what such a
bridge does and whether anything could show it. "low wins" is the right reading for the two open-collector isolator
outputs (NGATE, NARM); for push-pull outputs both readings are tried.
"""
import json
import pathlib

import cutsets as c

HERE = pathlib.Path(__file__).resolve().parent
CASES = (("rev-a", [("NGATE", "NARM"), ("GATE_FINAL", "GATE_B")]),
         ("one-gate", [("NGATE", "NARM"), ("GATE_FINAL", "GATE_B")]),
         ("round3", [("NGATE", "NARM"), ("GATE_FINAL", "GATE_B"), ("PERMIT", "PERMIT_B"), ("PERMITS_OK", "PERMITS_B"),
                     ("P1_OK", "P1_OK_B"), ("GREQ_A", "GREQ_B"), ("IN1_A", "IN1_B")]),
         ("one-gate-split", [("NGATE", "NARM"), ("GATE_FINAL", "GATE_B"), ("GATE_REQ", "GATE_REQ_B")]),
         ("round3-split", [("NGATE", "NARM"), ("GATE_FINAL", "GATE_B"), ("PERMIT", "PERMIT_B"), ("GREQ_A", "GREQ_B"),
                           ("GATE_REQ", "GATE_REQ_B")]))

if __name__ == "__main__":
    rows = []
    for variant, pairs in CASES:
        for a, b in pairs:
            for mode in ("and", "or"):
                f = ("bridge", a, b, mode)
                r1, r2 = c.check(variant, (f,), c.READ_PLANNED), c.check(variant, (f,), c.READ_FULL)
                row = dict(circuit=variant, fault=c.name(f), hazards_alone=r1["haz"],
                           shows_in_ordinary_use=r1["shows_in_ordinary_use"],
                           a_test_sees_it_with_planned_readbacks=r1["a_test_could_see_it_on_readbacks"],
                           a_test_sees_it_with_fuller_readbacks=r2["a_test_could_see_it_on_readbacks"],
                           a_test_sees_it_at_the_gate=r1["a_test_could_see_it_at_the_gate"])
                rows.append(row)
                print(row, flush=True)
    (HERE / "out" / "cross_channel_bridges.json").write_text(json.dumps(dict(
        about="Bridges between like nets of the two channels, in the logic model (review/gate/bridges.py). A model, "
              "not a measurement.", rows=rows), indent=1) + "\n")
