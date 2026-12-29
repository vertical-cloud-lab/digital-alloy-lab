#!/usr/bin/env python3
"""Finding No. 1's routed fix in the layout review's buck model: a second, independent ripple figure.

    python3 buck_layout_model_fix.py out/fix_no1/buck_layout_model_round2b_no1.json

Imports review/layout/buck/buck_rail.py (the layout review's ngspice model of the LM5164 and the 5 V rail as a
ladder; never changed) and adds one case to its two. "routed_fix": its "caps_at_l1" case with the copper of the
rerouted candidate (out/fix_no1/round2b_no1/) put back between L1's pad and the parts. C4 sits 3.9 mm of top-layer
0.4 mm track from L1, C5 2.2 mm beyond C4, and D3's anode 2.3 mm beyond C5. Those are 3.9, 6.1 and 8.4 mm from L1,
as the gate and the layout review's rail_path.py measure on that board. The model's own R and L per mm are used.
It runs ngspice in a temporary folder and writes the three cases' ripple to the JSON.
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
TMP = tempfile.mkdtemp(prefix="buck_layout_model_")
out_json = Path(sys.argv[1]) if len(sys.argv) > 1 else None
sys.argv = ["buck_rail.py", TMP]                       # buck_rail.py takes its output folder from argv
sys.path.insert(0, str(HERE.parents[1] / "layout" / "buck"))
import buck_rail as B                                  # noqa: E402

ROUTED = {"L1_to_C4": (3.9, 0.0), "C4_to_C5": (2.2, 0.0), "C5_to_D3": (2.3, 0.0)}    # mm outer, mm inner
_deck = B.deck


def deck(case, scale=1.0, loads=B.LOADS):
    if case != "routed_fix":
        return _deck(case, scale, loads)
    s = _deck("caps_at_l1", scale, loads).replace("caps_at_l1", "routed_fix")
    (r4, l4), (r5, l5), (rd, ld) = (B.rl(ROUTED[k]) for k in ("L1_to_C4", "C4_to_C5", "C5_to_D3"))
    for old in ("Rc4 vo1 c4a 0.005", "Rc5 vo1 c5a 0.005", "D3 vo1 vsys dsch", ".ic v(vo1)=5"):
        assert old in s, old
    s = s.replace("Rc4 vo1 c4a 0.005", f"Rf4 vo1 f4x {r4:.5g}\nLf4 f4x f4 {l4:.5g}\nRc4 f4 c4a 0.005")
    s = s.replace("Rc5 vo1 c5a 0.005", f"Rf5 f4 f5x {r5:.5g}\nLf5 f5x f5 {l5:.5g}\nRc5 f5 c5a 0.005")
    s = s.replace("D3 vo1 vsys dsch", f"Rfd f5 fdx {rd:.5g}\nLfd fdx fd {ld:.5g}\nD3 fd vsys dsch")
    return s.replace(".ic v(vo1)=5", ".ic v(vo1)=5 v(f4)=5 v(f5)=5 v(fd)=5")


B.deck = deck
res = {"what": __doc__.split("\n\n")[2].replace("\n", " "), "routed_fix_segments_mm_outer_inner": ROUTED, "cases": {}}
for case in ("as_routed", "caps_at_l1", "routed_fix"):
    r, _, _ = B.run(case)
    res["cases"][case] = r
    print(f"{case:11s} f {r['f_sw_kHz']} kHz | ripple at L1 {r['vo1']['ripple_pp_mV']} mV | PS2 node {r['n33']['ripple_pp_mV']} mV"
          f" | PS1 node {r['n18']['ripple_pp_mV']} mV | VSYS {r['vsys']['ripple_pp_mV']} mV")
if out_json:
    out_json.write_text(json.dumps(res, indent=1))
