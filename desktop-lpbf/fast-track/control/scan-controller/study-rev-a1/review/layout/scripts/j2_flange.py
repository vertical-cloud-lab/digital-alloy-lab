#!/usr/bin/env python3
"""Where the DB-25's flange lands, from the order's drill file and the maker's drawing.

    j2_flange.py name=<gerbers.zip> ... <out.json>

J2's footprint is KiCad's D-sub variant "EdgePinOffset9.90mm": its model has the flange's front face 10.30 mm in
front of the pin row nearest the board edge (9.90 mm to the flange's back, plus a 0.40 mm flange). CONNFLY's drawing
for the fitted part, DS1037-25FNAKT74-0CC ("Right Angle (7.2 mm) Type"), gives 8.10 mm from the flange's front face
to the near pin row, 9.52 mm to the board locks and 10.94 mm to the far row, and 5.9 mm of D shell in front of the
flange (read from the drawing in this review; the Dec 23 review read the same). The hole pattern is the same in
both. This reads the pin rows from the plated-drill file in the zip and says where each flange lands.
"""
import json
import re
import sys
import zipfile

EDGE_Y = 100.0            # connector edge of the board, KiCad y
MAKER_FRONT_TO_NEAR_ROW = 8.10
FOOTPRINT_FRONT_TO_NEAR_ROW = 9.90 + 0.40
MAKER_SHELL = 5.9


def drill_hits(zip_path):
    z = zipfile.ZipFile(zip_path)
    name = [n for n in z.namelist() if n.endswith("-PTH.drl")][0]
    tools, cur, hits = {}, None, []
    for line in z.read(name).decode().splitlines():
        line = line.strip()
        m = re.match(r"^T(\d+)C([0-9.]+)", line)
        if m:
            tools[m.group(1)] = float(m.group(2))
            continue
        m = re.match(r"^T(\d+)$", line)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"^X(-?[0-9.]+)Y(-?[0-9.]+)", line)
        if m and cur:
            hits.append((float(m.group(1)), -float(m.group(2)), tools[cur]))
    return hits


def measure(zip_path):
    hits = drill_hits(zip_path)
    pins = [(x, y) for x, y, d in hits if 10 < x < 62 and 84 < y < 92 and abs(d - 1.0) < 1e-6]
    locks = sorted((x, y) for x, y, d in hits if 10 < x < 62 and 84 < y < 92 and abs(d - 3.2) < 1e-6)
    rows = sorted({round(y, 3) for _, y in pins})
    near = max(rows)                       # nearest the edge at y = 100
    out = {"pin_holes": len(pins), "pin_rows_y": rows, "row_pitch_mm": round(rows[-1] - rows[0], 3),
           "board_lock_holes": locks, "board_lock_spacing_mm": round(locks[1][0] - locks[0][0], 3),
           "near_row_to_board_edge_mm": round(EDGE_Y - near, 3),
           "board_locks_to_board_edge_mm": round(EDGE_Y - locks[0][1], 3)}
    for label, dist in (("fitted_part", MAKER_FRONT_TO_NEAR_ROW), ("footprint_model", FOOTPRINT_FRONT_TO_NEAR_ROW)):
        face = near + dist
        out[label] = {"flange_front_to_near_row_mm": dist, "flange_front_face_y": round(face, 3),
                      "beyond_board_edge_mm": round(face - EDGE_Y, 3)}
    out["fitted_part"]["shell_tip_beyond_board_edge_mm"] = round(near + MAKER_FRONT_TO_NEAR_ROW + MAKER_SHELL - EDGE_Y, 3)
    out["flange_lands_short_of_the_model_by_mm"] = round(FOOTPRINT_FRONT_TO_NEAR_ROW - MAKER_FRONT_TO_NEAR_ROW, 3)
    return out


def main():
    *boards, out = sys.argv[1:]
    result = {}
    for item in boards:
        name, path = item.split("=", 1)
        result[name] = measure(path)
        r = result[name]
        print(f"{name}: near row {r['near_row_to_board_edge_mm']} mm from the edge; fitted part's flange face "
              f"{r['fitted_part']['beyond_board_edge_mm']:+.2f} mm from the edge (+ is beyond it); "
              f"the footprint's model {r['footprint_model']['beyond_board_edge_mm']:+.2f} mm")
    json.dump(result, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
