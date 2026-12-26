#!/usr/bin/env python3
"""Each fitted capacitor's rated voltage against the supply rail it sits on.

    cap_ratings.py <dump.json> <stock/bom_stock.csv> <out.json>

The rated voltage is the "Voltage Rating" attribute of JLC's record for the BOM line's part number, as saved in
the stock table. The rail voltage is read from the net's name (+24V, +12V_L, +5V, +3V3 and so on). A capacitor
between two signal nets is listed with the highest rail of its domain as an upper bound: 24 V for nets of the buck
converter, 12 V for the LASER domain, 5 V elsewhere.
"""
import csv
import json
import re
import sys

GROUNDS = {"GND", "GND_H", "GND_L", "0V_F", "CHASSIS", "CHASSIS_E"}
RAILS = (("+24V", 24.0), ("+12V", 12.0), ("+5V", 5.0), ("+3V3", 3.3), ("VSYS", 5.0), ("VREF_2V5", 2.5))


def rail_voltage(net):
    name = net.upper()
    if name in GROUNDS:
        return 0.0
    for key, volts in RAILS:
        if name.startswith(key):
            return volts
    return None


def bound(nets):
    """Upper bound on the voltage across a capacitor whose nets are not both rails."""
    if any(n.startswith("BUCK_") for n in nets):
        return 24.0, "a buck converter node: at most the 24 V input"
    if any(n.endswith("_L") or n.startswith("OPA_") or n.startswith("VREF") for n in nets):
        return 12.0, "a LASER-domain signal: at most the 12 V rail"
    return 5.0, "a logic signal: at most the 5 V rail"


def main():
    dump, stock, out = sys.argv[1:4]
    board = json.load(open(dump))
    rating = {}
    for row in csv.DictReader(open(stock)):
        m = re.search(r"Voltage Rating=([0-9.]+)\s*(k?)V", row.get("jlc_attributes") or "")
        volts = float(m.group(1)) * (1000 if m and m.group(2) == "k" else 1) if m else None
        for ref in row["designators"].replace('"', "").split(","):
            rating[ref.strip()] = {"rated_V": volts, "lcsc": row["lcsc"], "bom_text": row["comment"]}
    rows = []
    for fp in board["footprints"]:
        ref = fp["ref"]
        if not re.fullmatch(r"C\d+", ref) or fp["dnp"]:
            continue
        nets = sorted({p["net"] for p in fp["pads"] if p["num"]})
        volts = [rail_voltage(n) for n in nets]
        if all(v is not None for v in volts):
            across, how = max(volts) - min(volts), "rail to rail or ground, from the net names"
        else:
            across, how = bound(nets)
        r = rating.get(ref, {})
        rated = r.get("rated_V")
        rows.append({"ref": ref, "nets": nets, "bom_text": r.get("bom_text"), "lcsc": r.get("lcsc"),
                     "rated_V": rated, "at_most_V": across, "how": how,
                     "rated_over_voltage": round(rated / across, 2) if rated and across else None})
    rows.sort(key=lambda r: int(r["ref"][1:]))
    with_ratio = [r for r in rows if r["rated_over_voltage"] is not None]
    lowest = min(with_ratio, key=lambda r: r["rated_over_voltage"])
    result = {"board": board.get("file"), "fitted_capacitors": len(rows),
              "no_rating_found": [r["ref"] for r in rows if r["rated_V"] is None],
              "no_voltage_across": [r["ref"] for r in rows if not r["at_most_V"]],
              "under_2x": [r["ref"] for r in with_ratio if r["rated_over_voltage"] < 2.0],
              "lowest": {k: lowest[k] for k in ("ref", "nets", "rated_V", "at_most_V", "rated_over_voltage")},
              "rows": rows}
    json.dump(result, open(out, "w"), indent=1)
    print(f"{len(rows)} fitted capacitors; no rating found: {result['no_rating_found']}; "
          f"rated under 2x the voltage: {result['under_2x']}; lowest: {result['lowest']}")


if __name__ == "__main__":
    main()
