"""Independent check of the CPL (issue 551): put JLC's own footprint for each part's LCSC number where the CPL says
(Mid X, Mid Y, Rotation) and measure how far each JLC pad lands from the nearest KiCad pad of that part, and whether
JLC's pin 1 lands on KiCad's pad 1. This is what JLC's placement preview shows.

    python3 check_cpl_landing.py [cache dir]     # default cache: /tmp/dl/easyeda (jlc_footprint_check.py --fetch fills it)

Writes out/jlc_footprint_check/cpl_landing.json and prints the worst parts.
"""
import csv
import json
import math
import pathlib
import sys

import pcbnew

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import jlc_footprint_check as J  # noqa: E402

CACHE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/dl/easyeda")
OUT = HERE / "out"


def main():
    board = pcbnew.LoadBoard(str(HERE / "scan-controller.kicad_pcb"))
    lcsc = {}
    with open(OUT / "jlc" / "scan-controller-bom.csv") as f:
        for row in csv.DictReader(f):
            for ref in row["Designator"].split(","):
                lcsc[ref.strip()] = row["LCSC Part #"].strip()
    fit = json.loads((OUT / "jlc_footprint_check" / "result.json").read_text())["parts"]
    rows, worst = {}, []
    with open(OUT / "jlc" / "scan-controller-cpl.csv") as f:
        for row in csv.DictReader(f):
            ref = row["Designator"]
            mx, my = float(row["Mid X"].rstrip("m")), float(row["Mid Y"].rstrip("m"))
            r = int(row["Rotation"]) % 360
            ox, oy = mx, -my  # JLC origin in KiCad's frame (+y down); the CPL is in the Gerbers' frame, y = -KiCad y
            jfp = J.parse_easyeda(CACHE / f"{lcsc[ref]}.json")
            kpads = [(p.GetNumber(), pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y))
                     for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber()]
            dmax, pin1 = 0.0, None
            for jp in jfp["pads"]:
                x, y = J.rot(jp["x"], jp["y"], r)
                x, y = x + ox, y + oy
                num, d = min(((k[0], math.hypot(k[1] - x, k[2] - y)) for k in kpads), key=lambda t: t[1])
                dmax = max(dmax, d)
                if jp["num"] == "1":
                    pin1 = num
            mapping = (fit.get(ref) or {}).get("pin_mapping") or ""
            ok1 = pin1 is None or pin1 == "1" or "function" in mapping or "geometric" in mapping or "none" in mapping
            rows[ref] = dict(lcsc=lcsc[ref], rotation=r, max_pad_miss_mm=round(dmax, 3), jlc_pin1_on_kicad_pad=pin1,
                             pin_mapping=mapping, pin1_ok=ok1)
            worst.append((dmax, ref, pin1, mapping))
    worst.sort(reverse=True)
    (OUT / "jlc_footprint_check" / "cpl_landing.json").write_text(json.dumps(rows, indent=1) + "\n")
    print("parts:", len(rows), "| worst pad miss (mm):", [(w[1], round(w[0], 3)) for w in worst[:8]])
    bad1 = [(ref, v["jlc_pin1_on_kicad_pad"], v["pin_mapping"]) for ref, v in rows.items() if not v["pin1_ok"]]
    print("JLC pin 1 not on KiCad pad 1 (numbered fits only):", bad1)


if __name__ == "__main__":
    main()
