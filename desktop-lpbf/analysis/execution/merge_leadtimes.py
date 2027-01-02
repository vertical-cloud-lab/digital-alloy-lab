"""Merge the lead-time reads of 2026-12-11 into one table.

The reads were made by hand (web pages, each with its URL and read time) into three CSVs with the same columns:
laser path, gas and powder, and controls. Two of them number their rows by research group instead of by BOM line;
this script maps those groups to BOM lines (keeping the group in `group`), concatenates the three, sorts them by BOM
line and writes `analysis/out/execution/lead-times-2026-12-11.csv`. Run from desktop-lpbf/ with the three files'
paths as arguments, as `python analysis/execution/merge_leadtimes.py laser_path.csv gas_powder.csv controls.csv`.
"""
import csv
import pathlib
import sys

COLS = ["line", "item", "vendor", "part_number", "lead_time_as_stated", "stock_status", "price_usd_seen",
        "country_of_manufacture", "new_or_used", "url", "read_utc", "basis", "notes", "group", "source_file"]

# Research groups -> BOM lines (README's BOM table). A few groups span lines; those rows are split by part number.
LASER_GROUPS = {"1": "L1", "2": "L3", "3": "L4", "4": "L5", "5": "C1", "6": "L6", "7": "L7", "8": "T1", "9": "T2",
                "10": "M6"}
LASER_PARTS = {"29-621": "A2", "36-299": "A2", "LW1P1/M": "S5", "LG1": "S6", "VRC2": "T3", "57-983": "T3"}
CONTROLS_GROUPS = {"1": "M3", "2": "M1/M4", "3": "M2/C3", "4": "B3", "5": "S1", "6": "S2", "7": "S3", "8": "E1",
                   "9": "H2", "10": "C5", "11": "C4", "12": "D2", "13": "H1", "14": "B4", "15": "H1/E3/A1",
                   "16": "C2"}
CONTROLS_PARTS = {"CWBS9-33-30C03": "S1", "CWBS12-33-30C03": "H2", "SE3-SW8U": "E2", "LRS-350-24": "H2",
                  "SDR-480-24": "H2", "ALLUE3": "A1", "3714N36": "H1", "BIM-M12E-AP4X-H1141": "E3",
                  "CDRQ2BS20": "A3", "CDQ2B20": "A3", "SY3140": "A3", "SS5Y3": "A3"}
ORDER = ["L", "C", "A", "T", "S", "G", "P", "M", "B", "H", "R", "D", "E", "F", "X"]


def key(row):
    line = (row.get("line") or "").strip()
    head = line[:1].upper()
    return (ORDER.index(head) if head in ORDER else len(ORDER), line)


def main(paths):
    rows = []
    for p in paths:
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
                if "basis" not in r:
                    for k in list(r):
                        if k.startswith("basis"):
                            r["basis"] = r.pop(k)
                name = pathlib.Path(p).name
                r["group"], r["source_file"] = "", name
                groups, parts = ((LASER_GROUPS, LASER_PARTS) if name.startswith("laser") else
                                 (CONTROLS_GROUPS, CONTROLS_PARTS) if name.startswith("controls") else ({}, {}))
                if r.get("line") in groups:
                    r["group"] = r["line"]
                    part = next((k for k in parts if r.get("part_number", "").startswith(k)), None)
                    r["line"] = parts[part] if part else groups[r["line"]]
                rows.append({c: r.get(c, "") for c in COLS})
    rows.sort(key=key)
    out = pathlib.Path(__file__).resolve().parents[1] / "out/execution/lead-times-2026-12-11.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in COLS})
    print(f"{len(rows)} rows -> {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
