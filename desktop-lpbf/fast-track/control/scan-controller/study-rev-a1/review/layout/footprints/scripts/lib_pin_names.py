#!/usr/bin/env python3
"""A third source for every multi-pin part: the pin names in JLC's own library symbol.

    python3 lib_pin_names.py scan-controller-bom.csv <dir with EasyEDA JSON> sch_pins.json out_dir

JLC's library pad N lands on our pad N (landing.py). This lists, for one part of each LCSC number with three or more
pads, the name JLC's symbol gives pin N beside our symbol's pin name, our net and the name typed from the maker's data
sheet (datasheet_pins.py). "same" means the names match after dropping case and punctuation; "wording" rows need a
look by eye (GP0 against GPIO0, A1 against VIA, and so on).
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasheet_pins as DS  # noqa: E402
import landing as LD  # noqa: E402


def norm(s):
    return re.sub(r"[^A-Z0-9+]", "", (s or "").upper())


def main():
    lib_dir, out = Path(sys.argv[2]), Path(sys.argv[4])
    sch = json.load(open(sys.argv[3]))["pins"]
    out.mkdir(parents=True, exist_ok=True)
    rows, seen = [], set()
    for r in csv.DictReader(open(sys.argv[1])):
        ref, c = r["Designator"].split(",")[0].strip(), r["LCSC Part #"].strip()
        lib = LD.lib_part(lib_dir / f"{c}.json")
        if len(lib["pads"]) < 3 or c in seen:
            continue
        seen.add(c)
        sheet = DS.PINS.get(c, {}).get("pins", {})
        for num, name in sorted(lib["sym"].items(), key=lambda kv: (len(kv[0]), kv[0])):
            ours = sch.get(ref, {}).get(num, {})
            d = sheet.get(num, ("", ""))[0]
            a, b, e = norm(name), norm(ours.get("func", "")), norm(d)
            same = bool(a == b or (e and a == e) or (a and b and (a in b or b in a)))
            rows.append({"ref": ref, "lcsc": c, "maker_part": lib["mpn"], "pad": num, "jlc_symbol_name": name, "our_symbol_name": ours.get("func", ""),
                         "our_net": ours.get("net", ""), "data_sheet_name": d, "match": "same" if same else "wording"})
    with open(out / "lib_pin_names.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(seen), "part types,", len(rows), "pins:", sum(r["match"] == "same" for r in rows), "same,",
          sum(r["match"] == "wording" for r in rows), "to read by eye")


if __name__ == "__main__":
    main()
