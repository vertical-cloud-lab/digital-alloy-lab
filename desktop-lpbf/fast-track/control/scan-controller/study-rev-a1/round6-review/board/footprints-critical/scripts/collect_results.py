#!/usr/bin/env python3
"""Put the measured numbers of this review in one file, next to the values read from the makers' drawings.

Usage:
    python3 -I collect_results.py <board_pads.json> <jlc_landing.json> <identity.json> <jlc_stock.json>
                                  <pins_vs_board.json> <under_body.json> <results.json>

The first six are the outputs of board_pads.py, jlc_landing.py, identity.py, jlc_stock.py, pins_vs_board.py and
under_body.py. The drawing values in DRAWINGS below were read by eye from rendered pages of the makers' data sheets
(REPORT.md gives URL, sha256, revision and page for each), so they are typed in here, not parsed.
All lengths in mm. Board frame: origin top-left, +x right, +y down, connector edge y = 100.
"""
import json
import sys

BOARD_EDGE_Y = 100.0
BOARD_EDGE_X = 166.0

# values read from the makers' drawings (min, max) or nominal
DRAWINGS = {
    "U20": {"maker": "Texas Instruments", "doc": "SLUSDV5B, package DWV0008A, drawing 4218796/A 09/2013",
            "lead_span": (11.25, 11.75), "foot": (0.5, 1.0), "lead_width": (0.31, 0.51), "pitch": 1.27,
            "body": "7.4-7.6 x 5.75-5.95", "height_max": 2.8, "land": "8X 1.8 x 0.6 at 10.9 center to center",
            "package_creepage_min": 8.5},
    "U21": {"maker": "Lite-On", "doc": "DS70-2008-0035 Rev D", "lead_span": (9.86, 10.46), "foot": (0.75, 1.25),
            "lead_width": (1.1, 1.3), "pitch": 2.54, "body": "9.68 +-0.5 x 6.5 +-0.5", "height_max": 4.6,
            "land": "1.5 x 1.3 at 9.0 center to center"},
    "U23": {"maker": "Chipanalog", "doc": "CA-IS374x Version 1.05, SOIC16-WB", "lead_span": (10.10, 10.50),
            "pitch": 1.27, "body": "10.20-10.40 x 7.40-7.60", "height_max": 2.65,
            "land": "0.60 x 2.00 at 9.30 center to center"},
    "U31": {"maker": "Chipanalog", "doc": "CA-IS374x Version 1.05, SOIC16-WB", "lead_span": (10.10, 10.50),
            "pitch": 1.27, "body": "10.20-10.40 x 7.40-7.60", "height_max": 2.65,
            "land": "0.60 x 2.00 at 9.30 center to center"},
    "U32": {"maker": "Chipanalog", "doc": "CA-IS371x/2x revision C, SOIC8", "lead_span": (5.80, 6.20), "pitch": 1.27,
            "land": "0.6 x 2.0 at 5.40 center to center"},
    "U41": {"maker": "Everlight", "doc": "DPC-0000014 Rev. 10", "lead_span": (6.70, 7.30), "lead_width": (0.3, 0.5),
            "pitch": 2.54, "body": "4.40 x 4.10 +-0.20", "height_max": 2.0,
            "land": "1.5 x 0.6, inner 4.85, outer 7.85"},
    "U1": {"maker": "Texas Instruments", "doc": "SNVSAU4D, package DDA0008B, drawing 4214849/B 09/2025",
           "land": "8X 1.55 x 0.6 at 5.4 center to center, thermal pad opening 2.71 x 3.4",
           "exposed_pad": "2.11-2.71 x 2.8-3.4", "height_max": 1.7},
    "L1": {"maker": "Sunlord", "doc": "SWPA series catalog (JLCPCB's copy, PDF dated 2025-05-12), page 2",
           "body": "6.0 +-0.3 x 6.0 +-0.3", "height_max": 4.5, "terminal": "4.9 +-0.3 x 1.55 +-0.3",
           "land": "gap a 2.8, pad b 1.7 x c 5.7 (pads centered at +-2.25)"},
    "C1": {"maker": "Honor (HONORCAP)", "doc": "RVT series (RVT-VT.pdf, 2021-12), page 2, row D 10",
           "can_diameter": 10.0, "height": (9.7, 10.7), "base": "10.3 +-0.2 x 10.3 +-0.2", "lead_span_A": (10.9, 11.3),
           "lead_gap_E": 4.5, "lead_width_H": (0.8, 1.1),
           "polarity": "base corners cut on the positive side; negative marked on the can top"},
    "F1": {"maker": "Littelfuse", "doc": "466 series, revised 05/18/15, page 3",
           "body": "3.175 +-0.127 x 1.524 +-0.127", "height": (0.508, 0.660), "termination": (0.432, 0.686),
           "land_reflow": "pads 1.14 x 2.03, gap 1.52, outer 3.81"},
    "SW2": {"maker": "XKB", "doc": "TS-1187A-X-X-X drawing, revision A0",
            "body": "5.1 +-0.05 x 5.1 +-0.05", "lead_span": (6.25, 6.75), "lead_row_spacing": 3.7, "lead_width": 0.5,
            "land": "outer 7.0, inner 5.0 (pads 1.0 long at +-3.0); outer 4.5, inner 3.0 (0.75 wide at +-1.875)",
            "circuit": "A-B joined, C-D joined, switch between the two pairs; A, B on one long side, C, D on the other",
            "height_code_A": 1.5, "force_code_B_gf": 160},
    "J9": {"maker": "XFCN", "doc": "PZ254V-11-XX, revision A1 (2024.05.24)", "pin": "0.64 x 0.64 square (diagonal 0.905)",
           "pitch": 2.54, "hole": 1.02, "housing": "2.50 wide, 2.50 high", "pin_above_housing": 6.1, "tail": 3.0},
    "PS1": {"maker": "RLT", "doc": "B-S-1WR3 series, revision A1, page 3", "body": "11.60 x 6.00 x 9.50 (+0.50 standoff)",
            "pin": "0.50 x 0.30", "pitch": 2.54, "pin_from_face": 0.90, "hole": 1.00,
            "pins": "1 -Vin, 2 +Vin, 3 0V, 4 +Vo", "isolation_vdc": 1000},
    "PS2": {"maker": "EVISUN", "doc": "B_S-1WR3, V1.0, page 4", "body": "11.68 x 6.00 x 10.20",
            "pin": "0.50 x 0.30", "pitch": 2.54, "pin_from_face": 0.90, "hole": 1.00,
            "pins": "1 -Vin, 2 +Vin, 3 -Vout, 4 +Vout", "isolation_vdc": 1500},
    "J2": {"maker": "CONNFLY", "doc": "C-DS1037-XXXXXXXX-XXX-H (revision H)", "pitch": 2.77, "row_spacing": 2.84,
           "row_offset": 1.385, "hole": 1.00, "mount_hole": 3.20, "mount_spacing": (46.84, 47.24),
           "flange_face_to_front_row": 8.10, "flange_face_to_boardlock": 9.52, "flange_face_to_rear_row": 10.94,
           "shell_beyond_flange": 5.9, "overall_depth": 18.3, "jackscrew_height": 4.8, "flange_height": 12.5},
    "J1": {"maker": "KEFA", "doc": "KF2EDGR-5.08, revision A (21.03.13)", "pitch": 5.08, "hole": (1.60, 1.70),
           "pin": 1.00, "pin_length": (3.8, 4.4), "body_depth": 12.20, "height": 8.40, "pin_row_from_rear": 1.30},
    "J3": {"maker": "KEFA", "doc": "KF2EDGR-3.81, revision A (21.03.13)", "pitch": 3.81, "hole": (1.40, 1.50),
           "pin": 0.80, "pin_length": (3.4, 4.0), "body_depth": 9.20, "height": 7.00, "pin_row_from_rear": 1.30},
    "A1": {"maker": "Raspberry Pi", "doc": "Pico 2 data sheet, release 5 (build date 03/07/2026), figures 3, 5, 6",
           "module": "51 x 21, 1 mm thick", "pitch": 2.54, "row_spacing": 17.78, "usb_overhang": 1.3,
           "land": "1.6 x 3.2 pads, outer 22.58, inner 16.18 (centers +-9.69)", "paste": "3.80 x 2.20",
           "test_points": "TP1-TP6 1.5 x 1.5 under the module, TP7 (1V1) has no land"},
}
DRAWINGS["U42"] = DRAWINGS["U43"] = DRAWINGS["U44"] = DRAWINGS["U41"]
DRAWINGS["J4"] = DRAWINGS["J3"]
DRAWINGS["JP1"] = DRAWINGS["JP2"] = DRAWINGS["J9"]

CRITICAL = ["A1", "U20", "U21", "U23", "U31", "U32", "U41", "U42", "U43", "U44", "PS1", "PS2", "U1", "L1", "J2", "J1",
            "J3", "J4", "J9", "JP1", "JP2", "SW2", "C1", "F1"]


def pad_box(p):
    """Board-axis box of a pad at a multiple of 90 degrees."""
    w, h = (p["h"], p["w"]) if round(p["rot"]) % 180 == 90 else (p["w"], p["h"])
    return p["x"] - w / 2, p["y"] - h / 2, p["x"] + w / 2, p["y"] + h / 2


def rows(pads):
    """Split numbered pads in two rows along the axis with the largest step; return axis, inner gap, outer span."""
    xs = sorted({round(p["x"], 3) for p in pads})
    ys = sorted({round(p["y"], 3) for p in pads})
    gx = max(((b - a, a, b) for a, b in zip(xs, xs[1:])), default=(0, 0, 0))
    gy = max(((b - a, a, b) for a, b in zip(ys, ys[1:])), default=(0, 0, 0))
    along_y = gy[0] >= gx[0]
    lo, hi = (gy[1], gy[2]) if along_y else (gx[1], gx[2])
    i0, i1 = (1, 3) if along_y else (0, 2)
    a = [pad_box(p) for p in pads if (p["y"] if along_y else p["x"]) <= lo + 1e-6]
    b = [pad_box(p) for p in pads if (p["y"] if along_y else p["x"]) >= hi - 1e-6]
    inner = min(q[i0] for q in b) - max(q[i1] for q in a)
    outer = max(q[i1] for q in b) - min(q[i0] for q in a)
    return ("y" if along_y else "x"), round(inner, 3), round(outer, 3), round(hi - lo, 3)


def fillets(span, foot, inner, outer):
    """Toe and heel solder fillet (min, max) of a gull-wing lead on a pad pair: lead span and foot length ranges."""
    toe = [(outer - s) / 2 for s in (span[1], span[0])]
    heel = [((span[0] - 2 * foot[1]) - inner) / 2, ((span[1] - 2 * foot[0]) - inner) / 2]
    return {"toe": [round(v, 3) for v in toe], "heel": [round(v, 3) for v in heel]}


def main():
    pads_p, land_p, ident_p, stock_p, pins_p, under_p, out_p = sys.argv[1:8]
    board = json.load(open(pads_p))
    landing = json.load(open(land_p))
    ident = json.load(open(ident_p))
    stock = json.load(open(stock_p))
    pins = json.load(open(pins_p))
    under = json.load(open(under_p))
    ident_by_ref = {r: rec for rec in ident for r in rec["refs"]}
    stock_by_c = {s["lcsc"]: s for s in stock}
    res = {"units": "mm", "board_frame": "origin top-left, +x right, +y down; connector edge y = 100, right edge x = 166",
           "cpl_convention": "JLCPCB library footprint as drawn in its editor, its canvas origin placed at "
                             "(Mid X, -Mid Y), turned counterclockwise by Rotation seen from the top",
           "pad_table_crosscheck": board.get("_csv_crosscheck"), "pins_vs_board": pins["summary"],
           "parts": {}, "all_cpl_rows": {}, "jlc_stock": {}, "copper_under_isolators": {}}
    for ref in CRITICAL:
        fp = board[ref]
        numbered = [p for p in fp["pads"] if p["num"] not in ("",) and not p["num"].startswith(("TP", "D", "MH"))
                    and not (ref == "U1" and p["num"] == "9")]          # U1's pad 9 is the thermal pad, not a row
        rec = {"footprint": fp["fpid"], "position": [fp["x"], fp["y"]], "rotation": fp["rot"],
               "stock_footprint_pad_diffs": fp["stock"].get("pad_diffs"), "courtyard_bbox": fp["courtyard_bbox"],
               "fab_bbox": fp["fab_bbox"],
               "pads": [{"num": p["num"], "x": p["x"], "y": p["y"], "w": p["w"], "h": p["h"], "drill": p["drill_x"],
                         "net": p["net"]} for p in fp["pads"]],
               "drawing": DRAWINGS.get(ref)}
        if len(numbered) >= 2 and ref not in ("J2",):
            axis, inner, outer, cc = rows(numbered)
            rec["rows"] = {"apart_along": axis, "inner_gap": inner, "outer_span": outer, "center_to_center": cc}
            d = DRAWINGS.get(ref, {})
            if "lead_span" in d and "foot" in d:
                rec["fillet"] = fillets(d["lead_span"], d["foot"], inner, outer)
            elif "lead_span" in d:
                rec["fillet"] = {"toe": [round((outer - d["lead_span"][1]) / 2, 3), round((outer - d["lead_span"][0]) / 2, 3)]}
        p1 = [p for p in fp["pads"] if p["num"] == "1"]
        if p1:
            rec["pin1_at"] = [[p["x"], p["y"]] for p in p1]
        la = landing.get(ref)
        if la:
            co = la["landing"]["canvas_origin"]
            rec["jlc"] = {"lcsc": la["lcsc"], "library_footprint": la["jlc_footprint"], "cpl": la["cpl"],
                          "library_pads": la["n_lib_pads"], "board_pads": la["n_board_pads"],
                          "max_distance_library_pad_to_same_numbered_board_pad": co["max_d_same"],
                          "library_pads_with_no_same_numbered_board_pad": co["n_no_same"],
                          "library_pads_nearest_to_a_different_number": co["n_wrong_nearest"],
                          "library_origin_minus_pad_bbox_center": la["lib_origin_minus_pad_center_bbox"],
                          "library_pad1_lands_at": [r["at"] for r in co["rows"] if r["lib_pad"] == "1"],
                          "symbol_pins": la["symbol_pins"]}
            if ref == "SW2":
                rec["jlc"]["note"] = ("the board numbers its four pads 1, 1, 2, 2 and the library 1, 2, 3, 4, so the "
                                      "same-number distance is not a landing error; by position the four library pads "
                                      "land within " + str(max(r["d_nearest"] for r in co["rows"])) + " mm of a board pad")
        idr = ident_by_ref.get(ref)
        if idr:
            rec["identity"] = {k: idr.get(k) for k in ("lcsc", "bom_comment", "design_mpn", "lcsc_brand", "lcsc_mpn",
                                                       "lcsc_package", "jlc_mfr", "jlc_mpn", "jlc_package", "jlc_class",
                                                       "lcsc_matches_design")}
            st = stock_by_c.get(idr["lcsc"])
            if st:
                rec["jlcpcb_page"] = {k: st.get(k) for k in ("componentBrandEn", "componentModelEn", "componentLibraryType",
                                                             "assemblyMode", "overseasStockCount", "canPresaleNumber")}
        pr = pins["parts"].get(ref)
        if pr:
            rec["pin_nets_vs_design"] = {"mismatches": pr["mismatches"], "extra_board_pads": pr["extra_board_pads"]}
        res["parts"][ref] = rec

    # derived positions that the report quotes
    j2 = board["J2"]
    row_y = sorted({round(p["y"], 3) for p in j2["pads"] if p["num"].isdigit() and p["drill_x"] < 2})
    mh = [p for p in j2["pads"] if p["drill_x"] > 2]
    d = DRAWINGS["J2"]
    front, rear = max(row_y), min(row_y)
    flange = front + d["flange_face_to_front_row"]
    res["parts"]["J2"]["derived"] = {
        "front_row_y": front, "rear_row_y": rear, "mount_holes": [[p["x"], p["y"], p["drill_x"]] for p in mh],
        "mount_hole_spacing": round(abs(mh[0]["x"] - mh[1]["x"]), 3) if len(mh) == 2 else None,
        "real_flange_face_y": round(flange, 3), "real_flange_face_inside_board_edge": round(BOARD_EDGE_Y - flange, 3),
        "real_flange_face_y_from_boardlocks": round(mh[0]["y"] + d["flange_face_to_boardlock"], 3) if mh else None,
        "real_shell_front_y": round(flange + d["shell_beyond_flange"], 3),
        "real_shell_front_beyond_board_edge": round(flange + d["shell_beyond_flange"] - BOARD_EDGE_Y, 3),
        "real_housing_rear_y": round(flange + d["shell_beyond_flange"] - d["overall_depth"], 3),
        "real_jackscrew_top_y": round(flange + d["jackscrew_height"], 3),
        "kicad_fab_bbox": j2["fab_bbox"], "kicad_courtyard_bbox": j2["courtyard_bbox"]}
    for ref in ("J1", "J3", "J4"):
        fp = board[ref]
        d = DRAWINGS[ref]
        y = fp["pads"][0]["y"]
        res["parts"][ref]["derived"] = {
            "pin_row_y": y, "real_rear_face_y": round(y - d["pin_row_from_rear"], 3),
            "real_front_face_y": round(y - d["pin_row_from_rear"] + d["body_depth"], 3),
            "real_front_beyond_board_edge": round(y - d["pin_row_from_rear"] + d["body_depth"] - BOARD_EDGE_Y, 3),
            "kicad_fab_front_y": fp["fab_bbox"][3]}
    a1 = board["A1"]
    res["parts"]["A1"]["derived"] = {
        "kicad_fab_bbox": a1["fab_bbox"], "usb_front_x_from_fab": a1["fab_bbox"][2],
        "usb_front_beyond_right_edge": round(a1["fab_bbox"][2] - BOARD_EDGE_X, 3),
        "module_pcb_usb_end_x": round(a1["x"] + 25.5, 3),
        "unnumbered_or_test_pads": [{"num": p["num"], "x": p["x"], "y": p["y"], "w": p["w"], "h": p["h"], "net": p["net"],
                                     "paste": "F.Paste" in p["layers"]} for p in a1["pads"]
                                    if not p["num"].isdigit() and p["layers"] != ["F.Paste"]]}
    for ref in ("PS1", "PS2"):
        fp = board[ref]
        ys = sorted(p["y"] for p in fp["pads"])
        res["parts"][ref]["derived"] = {
            "pad2_to_pad3_copper_gap": round(ys[2] - ys[1] - fp["pads"][0]["w"], 3),
            "hole2_to_hole3_gap": round(ys[2] - ys[1] - fp["pads"][0]["drill_x"], 3),
            "kicad_fab_bbox": fp["fab_bbox"]}
    c1 = board["C1"]
    plus = [p for p in c1["pads"] if p["num"] == "1"][0]
    res["parts"]["C1"]["derived"] = {
        "kicad_pad1_positive_at": [plus["x"], plus["y"]], "kicad_pad1_net": plus["net"],
        "jlc_library_pad1_is": "positive (library '+' silk mark and cut base corners on the pad 1 side; symbol '+' at pin 1)",
        "jlc_library_pad1_lands_at": res["parts"]["C1"].get("jlc", {}).get("library_pad1_lands_at")}

    for ref, la in sorted(landing.items()):
        co = la["landing"]["canvas_origin"]
        res["all_cpl_rows"][ref] = {"lcsc": la["lcsc"], "cpl": la["cpl"], "max_d_same": co["max_d_same"],
                                    "n_no_same": co["n_no_same"], "n_wrong_nearest": co["n_wrong_nearest"]}
    for s in stock:
        res["jlc_stock"][s["lcsc"]] = {"refs": s["refs"], "part": s.get("componentModelEn"), "brand": s.get("componentBrandEn"),
                                       "type": s.get("componentLibraryType"), "assembly": s.get("assemblyMode"),
                                       "stock": s.get("overseasStockCount"), "can_presale": s.get("canPresaleNumber")}
    for ref, u in under.items():
        if u:
            res["copper_under_isolators"][ref] = {k: u[k] for k in ("rows_apart_along", "pad_to_pad_gap_mm", "row_a_nets",
                                                                    "row_b_nets", "net_extent_along",
                                                                    "nets_crossing_the_middle", "copper_gap_under_body_mm",
                                                                    "rule_areas_over_rect")}
    gaps = {ref: (u["copper_gap_under_body_mm"] if u["copper_gap_under_body_mm"] is not None else u["pad_to_pad_gap_mm"])
            for ref, u in under.items() if u}
    res["smallest_copper_distance_across_the_barrier_at_each_isolating_part"] = gaps
    j2d = res["parts"]["J2"]["derived"]
    res["findings"] = [
        {"n": 1, "place": "J2", "consequence": "assembles and works; marginal at the enclosure until the wall is checked",
         "numbers": {"real_flange_face_y": j2d["real_flange_face_y"], "inside_board_edge": j2d["real_flange_face_inside_board_edge"],
                     "real_shell_front_y": j2d["real_shell_front_y"], "kicad_fab_front_y": j2d["kicad_fab_bbox"][3],
                     "kicad_flange_y": [100.64, 101.04], "kicad_shell_front_y": 107.21}},
        {"n": 2, "place": "PS1", "consequence": "works; isolation test voltage 1 kV, design note says 1.5 kV",
         "numbers": {"PS1_isolation_vdc": DRAWINGS["PS1"]["isolation_vdc"], "PS2_isolation_vdc": DRAWINGS["PS2"]["isolation_vdc"]}},
        {"n": 3, "place": "PS1, PS2 pads 2 and 3 (and U32)", "consequence": "works; the barrier's smallest copper distance",
         "numbers": gaps},
        {"n": 4, "place": "U20 stock", "consequence": "could be stopped at the assembler if stock runs out before ordering",
         "numbers": {c: res["jlc_stock"][c] for c in ("C2878299", "C77838", "C2859595", "C83451", "C41407547")
                     if c in res["jlc_stock"]}},
        {"n": 5, "place": "J1", "consequence": "cosmetic unless a wall or panel rail is within 0.9 mm of the edge",
         "numbers": res["parts"]["J1"]["derived"]},
    ]
    json.dump(res, open(out_p, "w"), indent=1, ensure_ascii=False)
    for ref in CRITICAL:
        r = res["parts"][ref]
        print(ref, r.get("rows"), r.get("fillet"), "| jlc max d", r.get("jlc", {}).get("max_distance_library_pad_to_same_numbered_board_pad"),
              "| derived", r.get("derived"))


if __name__ == "__main__":
    main()
