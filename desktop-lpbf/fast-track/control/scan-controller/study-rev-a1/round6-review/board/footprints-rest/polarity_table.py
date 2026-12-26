#!/usr/bin/env python3
"""Round 6 fresh board review, "the rest of the semiconductors": for every two-terminal polarized part, the board pad
the cathode has to sit on (pad 1 of KiCad's diode and LED footprints), where that pad is, on which side the board's
silkscreen bar is, and which pad the JLCPCB library's cathode pad meets with the CPL row's rotation.
Adds a "polarity" list to the results file.

usage: python3 -I polarity_table.py <board dump json> <jlc_pins_vs_board json> <results json>
"""
import json
import math
import sys

REFS = "D1 D2 D3 D10 D11 D51 D52 D53 D54 D4 D7 D8 D41 D42 D43 D60 D61 D62 D5 D9 D6".split()
CATHODE_NAMES = {"K", "C", "-"}
# C113958's library symbol has no pin names; its drawn diode points at pin 1 and it shares C113957's footprint
CATHODE_BY_SYMBOL_DRAWING = {"D11": "1"}


def side(dx, dy):
    if abs(dx) > abs(dy):
        return "east (+x)" if dx > 0 else "west (-x)"
    return "south (+y)" if dy > 0 else "north (-y)"


def main(dump, landing, results):
    board = {f["ref"]: f for f in json.load(open(dump))["footprints"]}
    land = json.load(open(landing))
    out = []
    for ref in REFS:
        f = board[ref]
        p1 = next(p for p in f["pads"] if p["num"] == "1")
        p2 = next(p for p in f["pads"] if p["num"] == "2")
        ux, uy = p1["x"] - p2["x"], p1["y"] - p2["y"]
        n = math.hypot(ux, uy)
        ux, uy = ux / n, uy / n
        # silkscreen: the line across the part's axis that lies beyond pad 1 (the closed end of the outline)
        bar = None
        for g in f["graphics"]:
            if g["layer"] != "F.SilkS" or g["kind"] != "fp_line":
                continue
            (x1, y1), (x2, y2) = g["start"], g["end"]
            s1 = (x1 - f["x"]) * ux + (y1 - f["y"]) * uy
            s2 = (x2 - f["x"]) * ux + (y2 - f["y"]) * uy
            if abs(s1 - s2) < 1e-6 and math.hypot(x2 - x1, y2 - y1) > 0.5:
                bar = round(s1, 3)
        lib_k = None
        for l in land[ref]["lands"]:
            if l["lib_name"] in CATHODE_NAMES or l["lib_pad"] == CATHODE_BY_SYMBOL_DRAWING.get(ref):
                lib_k = l
        out.append(dict(ref=ref, lcsc=f["props"]["LCSC"], footprint=f["lib"].split(":")[1], board_rot=f["rot"],
                        cpl_rot=land[ref]["cpl"][2], cathode_pad="1", cathode_pad_at=[round(p1["x"], 3), round(p1["y"], 3)],
                        cathode_end=side(p1["x"] - p2["x"], p1["y"] - p2["y"]), cathode_net=p1["net"], anode_net=p2["net"],
                        silk_bar_beyond_pad1_mm=bar,
                        jlc_library_cathode=dict(lib_pad=lib_k["lib_pad"], lib_name=lib_k["lib_name"],
                                                 lands_on_board_pad=lib_k["board_pad"], miss_mm=lib_k["miss"])))
    res = json.load(open(results))
    res["polarity"] = out
    json.dump(res, open(results, "w"), indent=1)
    for o in out:
        k = o["jlc_library_cathode"]
        print(f"{o['ref']:4s} {o['lcsc']:8s} {o['footprint']:20s} rot {o['board_rot']:5.0f} cpl {o['cpl_rot']:4.0f}  cathode pad 1 at "
              f"({o['cathode_pad_at'][0]:7.3f},{o['cathode_pad_at'][1]:6.3f}) {o['cathode_end']:11s} net {o['cathode_net']:9s} "
              f"anode net {o['anode_net']:11s} silk bar {o['silk_bar_beyond_pad1_mm']} mm from center toward pad 1; "
              f"library pad {k['lib_pad']} ({k['lib_name']}) -> board pad {k['lands_on_board_pad']}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
