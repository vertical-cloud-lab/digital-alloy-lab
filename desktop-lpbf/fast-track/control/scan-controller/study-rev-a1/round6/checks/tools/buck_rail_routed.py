#!/usr/bin/env python3
"""The layout review's ngspice model of the 5 V rail, fed with this board's routed copper.

    python3 buck_rail_routed.py <board dump json> <review/layout/scripts dir> <scratch dir> <out.json>

review/layout/buck/buck_rail.py (imported, never changed) models the LM5164 and the +5V rail as a ladder whose
segment lengths were typed in from rail_path.py on round 2. review/placement/scripts/buck_layout_model_fix.py added a
case for a board with C4 and C5 near L1, with that board's lengths typed in. This does both from the board itself:
rail_path.py (run as it is) gives the copper from L1.2 to C4.1, C5.1, D3.2, C33.1 and C18.1, split into outer and inner
layers, and the model gets those lengths.

  C4 farther from L1 than C33 (rev A, round 2):  the model's "as_routed" ladder L1 - C33 - C18 - C4/C5, measured.
  C4 nearer than C33 (round 2b with No. 1, round 4): the model's "caps_at_l1" case with the measured track put back
      between L1 and C4, C4 and C5, C5 and D3 (buck_layout_model_fix.py's way), and the measured ladder to C33 and C18.
      The stub beyond C18 keeps the model's own length: it only feeds the unfitted U2's place.
  "with_the_reviews_typed_lengths": the same case with the reviews' numbers, to show this run reproduces theirs.
The model's R and L per mm are for 0.4 mm track; other widths on the path are listed, not corrected for.
"""
import json
import subprocess
import sys
from pathlib import Path

dump, ls, tmp, outp = sys.argv[1:5]
sys.dont_write_bytecode = True
OUTER = ("F.Cu", "B.Cu")


def paths(src):
    f = f"{tmp}/rail_from_{src}.json"
    r = subprocess.run([sys.executable, f"{ls}/rail_path.py", dump, "+5V", src, f], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("rail_path.py failed from %s: %s" % (src, r.stderr[-400:]))
    return {q["pad"]: q for q in json.load(open(f))["rows"]}


def oi(row):
    """(mm on outer layers, mm on inner layers) of a rail_path row."""
    o = sum(v for k, v in row["by_layer_width_mm"].items() if k.split()[0] in OUTER)
    i = sum(v for k, v in row["by_layer_width_mm"].items() if k.split()[0] not in OUTER)
    return round(o, 1), round(i, 1)


def minus(a, b):
    return max(round(a[0] - b[0], 1), 0.0), max(round(a[1] - b[1], 1), 0.0)


L = paths("L1.2")
need = ["C4.1", "C5.1", "D3.2", "C33.1", "C18.1"]
missing = [p for p in need if p not in L or L[p]["path_mm"] is None]
if missing:
    raise SystemExit("no copper path on +5V from L1.2 to %s: the model's ladder does not fit this board" % missing)
widths = sorted({k.split()[1] for p in need for k in L[p]["by_layer_width_mm"]})
measured = {p: {"path_mm": L[p]["path_mm"], "outer_inner_mm": oi(L[p]), "layer_changes": L[p]["layer_changes"]} for p in need}

sys.argv = ["buck_rail.py", tmp]                          # buck_rail.py takes its output folder from argv
sys.path.insert(0, str(Path(ls).resolve().parent / "buck"))
import buck_rail as B                                     # noqa: E402

REVIEW_SEG = dict(B.SEG)
res = {"model": "review/layout/buck/buck_rail.py (ngspice)", "measured_from_L1.2": measured, "track_widths_on_the_paths_mm": widths,
       "cases": {}}
near = L["C4.1"]["path_mm"] < L["C33.1"]["path_mm"]
seg = {"L1_to_C33": oi(L["C33.1"]), "C33_to_C18": minus(oi(L["C18.1"]), oi(L["C33.1"]))}
if not near:
    res["topology"] = "C4 and C5 beyond C33 and C18: ladder L1 - C33 - C18 - C4/C5"
    far = (L["C4.1"]["path_mm"] + L["C5.1"]["path_mm"]) / 2
    c4 = oi(L["C4.1"])
    seg["C18_to_C4C5"] = minus(c4, oi(L["C18.1"]))
    B.SEG = seg
    r, _, _ = B.run("as_routed")
    res["cases"]["routed"] = dict(r, segments_mm_outer_inner=seg)
    B.SEG = REVIEW_SEG
    r, _, _ = B.run("as_routed")
    res["cases"]["with_the_reviews_typed_lengths"] = dict(r, segments_mm_outer_inner=REVIEW_SEG, note="round 2's lengths as typed in buck_rail.py")
else:
    res["topology"] = "C4 and C5 between L1 and C33: L1 - C4 - C5 - D3, then the ladder to C33 and C18"
    from_c4, from_c5 = paths("C4.1"), paths("C5.1")
    c4 = oi(L["C4.1"])
    c45 = oi(from_c4["C5.1"])
    c5d = oi(from_c5["D3.2"])
    chain = {"L1_to_C4": c4, "C4_to_C5": c45, "C5_to_D3": c5d}
    res["chain_holds"] = {"C5": abs(L["C5.1"]["path_mm"] - (L["C4.1"]["path_mm"] + from_c4["C5.1"]["path_mm"])) < 0.3,
                          "D3": abs(L["D3.2"]["path_mm"] - (L["C5.1"]["path_mm"] + from_c5["D3.2"]["path_mm"])) < 0.3}
    seg["C18_to_C4C5"] = REVIEW_SEG["C18_to_C4C5"]
    _deck = B.deck

    def make(routed):
        def deck(case, scale=1.0, loads=B.LOADS):
            if case != "routed_fix":
                return _deck(case, scale, loads)
            s = _deck("caps_at_l1", scale, loads).replace("caps_at_l1", "routed_fix")
            (r4, l4), (r5, l5), (rd, ld) = (B.rl(routed[k]) for k in ("L1_to_C4", "C4_to_C5", "C5_to_D3"))
            for old in ("Rc4 vo1 c4a 0.005", "Rc5 vo1 c5a 0.005", "D3 vo1 vsys dsch", ".ic v(vo1)=5"):
                assert old in s, old
            s = s.replace("Rc4 vo1 c4a 0.005", f"Rf4 vo1 f4x {r4:.5g}\nLf4 f4x f4 {l4:.5g}\nRc4 f4 c4a 0.005")
            s = s.replace("Rc5 vo1 c5a 0.005", f"Rf5 f4 f5x {r5:.5g}\nLf5 f5x f5 {l5:.5g}\nRc5 f5 c5a 0.005")
            s = s.replace("D3 vo1 vsys dsch", f"Rfd f5 fdx {rd:.5g}\nLfd fdx fd {ld:.5g}\nD3 fd vsys dsch")
            return s.replace(".ic v(vo1)=5", ".ic v(vo1)=5 v(f4)=5 v(f5)=5 v(fd)=5")
        return deck

    B.SEG = seg
    B.deck = make(chain)
    r, _, _ = B.run("routed_fix")
    res["cases"]["routed"] = dict(r, segments_mm_outer_inner=dict(chain, **seg))
    typed = {"L1_to_C4": (3.9, 0.0), "C4_to_C5": (2.2, 0.0), "C5_to_D3": (2.3, 0.0)}
    B.SEG = REVIEW_SEG
    B.deck = make(typed)
    r, _, _ = B.run("routed_fix")
    res["cases"]["with_the_reviews_typed_lengths"] = dict(r, segments_mm_outer_inner=dict(typed, **REVIEW_SEG),
                                                         note="the lengths typed in buck_layout_model_fix.py and buck_rail.py")
    B.deck = _deck
json.dump(res, open(outp, "w"), indent=1)
print(res["topology"])
for k, r in res["cases"].items():
    print(f"{k}: f {r['f_sw_kHz']} kHz, jitter {r['period_jitter_pct']} % | ripple at L1 {r['vo1']['ripple_pp_mV']} mV | PS2 {r['n33']['ripple_pp_mV']} mV"
          f" | PS1 {r['n18']['ripple_pp_mV']} mV | VSYS {r['vsys']['ripple_pp_mV']} mV | {r['segments_mm_outer_inner']}")
