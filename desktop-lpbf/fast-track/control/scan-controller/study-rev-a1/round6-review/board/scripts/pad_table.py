"""Write a flat pad table (CSV) from a board_dump.py JSON: one row per pad, absolute positions in board mm.

    python3 pad_table.py DUMP.json OUT.csv
"""
import csv
import json
import sys

d = json.load(open(sys.argv[1]))
with open(sys.argv[2], "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["ref", "value", "footprint", "fp_x", "fp_y", "fp_rot", "fp_layer", "dnp", "pad", "pad_type", "shape",
                "local_x", "local_y", "x", "y", "pad_rot", "w", "h", "drill_x", "drill_y", "layers", "net", "pinfunction"])
    for fp in sorted(d["footprints"], key=lambda f: f["ref"]):
        for p in fp["pads"]:
            dr = p.get("drill", ["", ""])
            w.writerow([fp["ref"], fp["value"], fp["lib"], fp["x"], fp["y"], fp["rot"], fp["layer"], int(fp["dnp"]), p["num"],
                        p["type"], p["shape"], p["lx"], p["ly"], round(p["x"], 4), round(p["y"], 4), p["rot"], p["w"], p["h"],
                        dr[0], dr[1], " ".join(p["layers"]), p["net"], p["pinfunction"]])
