#!/usr/bin/env python3
"""Merge the JSON outputs of the review scripts into one small results.json.

    python3 make_results.py --work DIR_WITH_JSON --out results.json
"""
import argparse
import json
import os


def load(d, name):
    p = os.path.join(d, name)
    return json.load(open(p)) if os.path.isfile(p) else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    net = load(a.work, "netlist_result.json")
    ras = load(a.work, "raster_result.json")
    pl = load(a.work, "planted.json")
    cl = load(a.work, "clearances.json")
    bc = load(a.work, "bom_cpl.json")
    inv = load(a.work, "inventory.json")
    cc = load(a.work, "crosscheck.json")
    ee = load(a.work, "easyeda.json")
    res = {}
    if inv:
        res["inventory"] = dict(order_files=inv["order_files"], same_names_as_gerber_dir=inv["same_names_as_gerber_dir"],
                                files={k: {kk: vv for kk, vv in v.items() if kk not in ("warnings", "macros", "header")}
                                       for k, v in inv["files"].items()})
    if net:
        fit = {r: dict(source=v.get("src"), rotations_that_fit=v.get("rots"), offset_mm=v.get("offset_mm"),
                       point_is=v.get("convention"), differs_from_library=v.get("differs_from_library"))
               for r, v in net["fit"].items()}
        res["netlist_from_copper"] = dict(
            counts=net["counts"], summary=net["summary"], opens=net["opens"], shorts=net["shorts"],
            missing_pins=net["missing_pins"], split_pins=net["split_pins"], problems=net["problems"],
            footprint_pads_not_in_schematic=net["extra_pads"] + net["unnumbered_pads"],
            unclaimed_pad_flashes=net["unclaimed_pad_flashes"],
            copper_without_schematic_pin=net["copper_without_named_pad"],
            parts_whose_pin_assignment_the_copper_cannot_tell=sorted(net["resolved_by_schematic"]),
            parts_where_both_assignments_match_the_schematic=net["wiring_symmetric"], fit=fit)
    if ras:
        res["netlist_from_raster"] = {k: ras[k] for k in ras if k != "split_pins"}
        for n in ("erode2", "erode4", "erode5", "dilate3", "dilate4"):
            r = load(a.work, f"raster_{n}.json")
            if r:
                res.setdefault("raster_neck_and_gap_tests", {})[n] = dict(
                    erode_px=r["erode_px"], dilate_px=r["dilate_px"], opens=len(r["opens"]), shorts=len(r["shorts"]),
                    copper_groups=r["copper_groups"])
    if pl:
        res["planted_faults"] = dict(all_caught_polygon=pl["all_caught"], all_caught_raster=pl["all_caught_raster"],
                                     sweep={k: v for k, v in pl["sweep"].items() if k != "examples_open"},
                                     cases=[dict(case=c["case"], planted=c["planted"], caught=c["caught"],
                                                 caught_raster=c.get("caught_raster"),
                                                 reported_opens=[o["net"] for o in c["polygon"]["opens"]],
                                                 reported_shorts=c["polygon"]["shorts"]) for c in pl["cases"]])
    if cl:
        res["clearances"] = cl
    if bc:
        res["bom_and_placement"] = {k: v for k, v in bc.items() if k not in ("rows", "paste_beyond_copper")}
        res["bom_and_placement"]["paste_openings_larger_than_their_pad"] = dict(
            count=len(bc.get("paste_beyond_copper", [])),
            parts=sorted({r for e in bc.get("paste_beyond_copper", []) for r in e["refs"]}))
        res["bom_and_placement"]["rows"] = [
            {k: e[k] for k in ("ref", "footprint", "x", "y", "rot", "kicad_rot", "delta_rot", "pads", "paste_openings",
                               "best_offset", "anchor_offset", "pad_box_center_offset", "paste_centroid_offset",
                               "paste_box_center_offset", "two_pad_axis_ok", "holes_missing") if k in e}
            for e in bc["rows"]]
    if cc:
        res["cross_check_with_board_file_pad_names"] = cc
    if ee:
        res["jlc_library_rotation_check"] = ee
    with open(a.out, "w") as fh:
        json.dump(res, fh, indent=1)
    print(a.out, os.path.getsize(a.out), "bytes")


if __name__ == "__main__":
    main()
