#!/usr/bin/env python3
"""Pin functions against the board: design.py's pin -> net table against the net on each pad of the board.

Usage:
    python3 -I pins_vs_board.py <design.py> <board_pads.json from board_pads.py> <out.json>

For every part in design.py: the footprint name on the board, the DNP flag, and for every pin number the net design.py
gives against the net(s) on the board pad(s) with that number. An empty net in design.py means "not connected": on the
board that is an empty net name or KiCad's "unconnected-(...)" name. Pads the board has and design.py does not list
(mounting holes, shell pads, test pads on a module) are listed with their nets, not counted as mismatches.
Reads only.
"""
import importlib.util
import json
import sys


def load_design(path):
    spec = importlib.util.spec_from_file_location("design_r6", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["design_r6"] = mod          # dataclasses looks the module up by name
    spec.loader.exec_module(mod)
    return mod


def is_nc(net):
    return net == "" or net.startswith("unconnected-")


def main():
    design_path, pads_path, out_path = sys.argv[1:4]
    design = load_design(design_path)
    board = {k: v for k, v in json.load(open(pads_path)).items() if not k.startswith("_")}   # "_..." = notes
    out = {"parts": {}, "summary": {}}
    n_pins = n_bad = 0
    in_design = set()
    for p in design.PARTS:
        in_design.add(p.ref)
        rec = {"design_footprint": p.footprint, "design_dnp": p.dnp, "design_lcsc": p.lcsc, "mismatches": [],
               "extra_board_pads": []}
        fp = board.get(p.ref)
        if fp is None:
            rec["on_board"] = False
            out["parts"][p.ref] = rec
            continue
        rec["on_board"] = True
        rec["board_fpid"] = fp["fpid"]
        rec["footprint_same"] = (fp["fpid"] == p.footprint)
        rec["board_dnp"] = fp["dnp"]
        by_num = {}
        for pad in fp["pads"]:
            by_num.setdefault(pad["num"], set()).add(pad["net"])
        for num, net in p.pins.items():
            n_pins += 1
            got = by_num.get(str(num))
            if got is None:
                rec["mismatches"].append({"pin": str(num), "design": net, "board": None, "why": "no pad with this number"})
                n_bad += 1
                continue
            ok = all(is_nc(g) for g in got) if net == "" else (got == {net})
            if not ok:
                rec["mismatches"].append({"pin": str(num), "design": net, "board": sorted(got)})
                n_bad += 1
        listed = {str(k) for k in p.pins}
        for num, got in sorted(by_num.items()):
            if num not in listed:
                rec["extra_board_pads"].append({"pad": num, "nets": sorted(got)})
        out["parts"][p.ref] = rec
    not_in_design = sorted(set(board) - in_design)
    missing = sorted(r for r, v in out["parts"].items() if not v["on_board"])
    fp_diff = {r: (v["design_footprint"], v["board_fpid"]) for r, v in out["parts"].items()
               if v["on_board"] and not v["footprint_same"]}
    dnp_diff = {r: (v["design_dnp"], v["board_dnp"]) for r, v in out["parts"].items()
                if v["on_board"] and v["design_dnp"] != v["board_dnp"]}
    out["summary"] = {"design_parts": len(design.PARTS), "board_footprints": len(board), "pins_compared": n_pins,
                      "pin_mismatches": n_bad, "design_parts_not_on_board": missing,
                      "board_footprints_not_in_design": not_in_design, "footprint_name_differs": fp_diff,
                      "dnp_flag_differs": dnp_diff}
    json.dump(out, open(out_path, "w"), indent=1)
    print("design parts", len(design.PARTS), "| board footprints", len(board), "| pins compared", n_pins,
          "| pin mismatches", n_bad)
    print("design parts not on the board:", missing)
    print("board footprints not in design.py:", not_in_design)
    print("footprint name differs:", fp_diff)
    print("DNP flag differs:", dnp_diff)
    for r, v in out["parts"].items():
        for m in v["mismatches"]:
            print("  MISMATCH", r, m)
    for r in sys.argv[4:]:
        v = out["parts"].get(r)
        if v:
            print(r, "extra board pads:", v["extra_board_pads"])


if __name__ == "__main__":
    main()
