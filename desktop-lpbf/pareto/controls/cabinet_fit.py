"""Do the DIN-rail supplies get Mean Well's ventilation clearance in FT-1's cabinet? (issue #392)

A 2-D check on the back panel from the CAD's own numbers, without cadquery:
- the panel, rails and ducts: fast-track/cad/ft_electrical.py `cabinet()` (rails A-D at y 466 / 305 / 158 / 72 mm,
  ducts at the top, between A and B at 385 and between B and C at 226), the enclosure in
  cad/vendor/electronics/enclosures.py `wall_cabinet()` and catalog.py SPEC (the duct is 32 mm wide, its snap-on
  cover 1 mm wider each side);
- each device's height about its rail from catalog.py's profiles (the SDR-240-24's is the maker's drawing). The
  SDR-480-24 and SDR-120 are not in the catalog: Mean Well gives all of them the same 125.2 mm housing height
  (SDR-480-SPEC: 85.5 x 125.2 x 128.5 mm), so they take the SDR-240's extent;
- the rule: Mean Well's SDR installation manual, "Always allow good ventilation clearances, 5mm left and right, 40mm
  above and 20mm below, around the unit" (meanwell.com/Upload/PDF/SDR DIN rail.pdf, read 2026-12-12).

    python3 cabinet_fit.py      # -> out/cabinet-fit.md, out/cabinet-fit.json
"""
from __future__ import annotations

import importlib.util
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
CAT_PY = HERE.parents[1] / "cad" / "vendor" / "electronics" / "catalog.py"
_spec = importlib.util.spec_from_file_location("ft_catalog", CAT_PY)
CAT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(CAT)
SPEC = CAT.SPEC

CABW = SPEC["cabinet"]["W"]
PW, PH = SPEC["cabinet"]["panel"]
PX0 = PY0 = (CABW - PW) / 2
PANEL_TOP_EDGE = PY0 + PH
RAILS = dict(A=466.0, B=305.0, C=158.0, D=72.0)                        # ft_electrical.cabinet()
RAIL_LEN = (PX0 + PW - 46.0) - (PX0 + 6.0)                             # rails A-C
DUCT_HALF = SPEC["duct"]["w"] / 2 + 1.0                                # the cover's half-width
DUCTS = {"top": PY0 + PH - 20.0, "A-B": 385.0, "B-C": 226.0}
NEED = dict(above=40.0, below=20.0, side=5.0)                          # Mean Well SDR installation manual
USED = dict(A=443.0, B=327.0)                                          # electrical.json notes: "cabinet rails used"


def extent(key: str):
    """(below, above) the rail's centerline, mm, from the catalog's side profile (y, z) or its height."""
    s = SPEC[key]
    if "profile" in s:
        ys = [p[0] for p in s["profile"]]
        return -min(ys), max(ys)
    return s["H"] / 2, s["H"] / 2


SDR = extent("sdr240")                                                 # SDR-240, and the SDR-480/120 housings
TALLEST_BELOW = {"A": ("B", "G9SE-201", extent("g9se")[1]),            # the tallest device on the next rail down
                 "B": ("C", "SSR heat sink", max(extent("ssr_hs")[1], extent("contactor")[1]))}
LOWEST_ABOVE = {"B": [("HDR-150-15", extent("hdr150_15")[0]), ("Q1-Q4 breakers", extent("breaker_2p")[0]),
                      ("SDR-240-24 or SDR-120-24", SDR[0])]}


def box_clearances(rail: str, ext):
    lo, hi = RAILS[rail] - ext[0], RAILS[rail] + ext[1]
    above_duct = DUCTS["top"] if rail == "A" else DUCTS["A-B"] if rail == "B" else DUCTS["B-C"]
    below_duct = DUCTS["A-B"] if rail == "A" else DUCTS["B-C"] if rail == "B" else None
    up = (above_duct - DUCT_HALF) - hi
    down = lo - (below_duct + DUCT_HALF) if below_duct else None
    return dict(bottom_y=round(lo, 2), top_y=round(hi, 2), above_mm=round(up, 1),
                below_mm=None if down is None else round(down, 1))


def main():
    rows = []
    a = box_clearances("A", SDR)
    rows.append(dict(case="as drawn: SDR-240-24 on rail A, ducts full width", **a,
                     ok=a["above_mm"] >= NEED["above"] and a["below_mm"] >= NEED["below"]))
    h = box_clearances("A", extent("hdr150_15"))
    rows.append(dict(case="as drawn: HDR-150-15 / HDR-60-5 on rail A (their manual not read here)", **h, ok=None))
    b = box_clearances("B", SDR)
    rows.append(dict(case="right-sized: SDR-480-24 on rail B's free end, ducts full width", **b,
                     ok=b["above_mm"] >= NEED["above"] and b["below_mm"] >= NEED["below"]))
    # the fix: stop the horizontal ducts 5 mm short of each SDR supply, so the space above and below is open
    a_up = PANEL_TOP_EDGE - (RAILS["A"] + SDR[1])
    a_dn = (RAILS["A"] - SDR[0]) - (RAILS["B"] + TALLEST_BELOW["A"][2])
    rows.append(dict(case="ducts stopped short: SDR on rail A (above: the panel's top edge; below: rail B's tallest "
                          f"device, the {TALLEST_BELOW['A'][1]})", above_mm=round(a_up, 1), below_mm=round(a_dn, 1),
                     ok=a_up >= NEED["above"] and a_dn >= NEED["below"]))
    b_dn = (RAILS["B"] - SDR[0]) - (RAILS["C"] + TALLEST_BELOW["B"][2])
    for name, below_rail_a in LOWEST_ABOVE["B"]:
        b_up = (RAILS["A"] - below_rail_a) - (RAILS["B"] + SDR[1])
        rows.append(dict(case=f"ducts stopped short: SDR-480-24 on rail B under rail A's {name} (below: rail C's "
                              f"tallest device, the {TALLEST_BELOW['B'][1]})", above_mm=round(b_up, 1),
                         below_mm=round(b_dn, 1), ok=b_up >= NEED["above"] and b_dn >= NEED["below"]))
    free_b = RAIL_LEN - USED["B"]
    need_w = 85.5 + 40.0 + 3 * NEED["side"]                            # SDR-480-24 + SDR-120-48 with side gaps
    depth_front = SPEC["sdr240"]["profile"][0][1] + 128.5           # the clip offset (12.9) + SDR-480's depth
    door_inner = SPEC["cabinet"]["D"] - SPEC["cabinet"]["t"] - (SPEC["cabinet"]["panel_z"] + SPEC["cabinet"]["panel_t"])
    res = dict(rule="Mean Well SDR installation manual: 5 mm left and right, 40 mm above, 20 mm below",
               rows=rows, rail_b_free_mm=round(free_b, 1), rail_b_needed_mm=need_w,
               sdr480_front_above_panel_mm=round(depth_front, 1), panel_to_door_mm=round(door_inner, 1))
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    (out / "cabinet-fit.json").write_text(json.dumps(res, indent=1))
    L = ["# DIN-rail supplies: ventilation clearance in FT-1's cabinet (written by cabinet_fit.py)", "",
         f"Rule: {res['rule']} (`SDR DIN rail.pdf`, read 2026-12-12). Geometry: `fast-track/cad/ft_electrical.py` "
         "`cabinet()` and `cad/vendor/electronics/catalog.py`; a 2-D check, not a CAD run.", "",
         "| Case | Above (mm) | Below (mm) | Meets the manual |", "|---|---:|---:|---|"]
    for r in rows:
        okt = "n/a" if r["ok"] is None else ("yes" if r["ok"] else "**no**")
        L.append(f"| {r['case']} | {r['above_mm']} | {r['below_mm']} | {okt} |")
    L += ["", f"Rail B has {free_b:.0f} mm free at its right end; an SDR-480-24 and an SDR-120-48 with 5 mm gaps need "
          f"{need_w:.0f} mm. The SDR-480-24's front stands {depth_front:.0f} mm off the panel, inside the "
          f"{door_inner:.0f} mm to the door. Negative clearances mean the housing overlaps the duct's cover: the "
          "SDR-480-24 (125.2 mm tall) doesn't fit between rail B's ducts as drawn.", ""]
    (out / "cabinet-fit.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
