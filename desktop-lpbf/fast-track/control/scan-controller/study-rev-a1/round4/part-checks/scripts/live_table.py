#!/usr/bin/env python3
"""The live reads behind REPORT.md's part choices, as one table.

    python3 -I live_table.py <raw dir> <out.csv>

<raw dir> holds what the reads saved outside the repository: jlc/<LCSC>.json and lcsc/<LCSC>.json (one part record
each, with the UTC time it was read), page/<LCSC>.json (assembly type and PCBA type parsed from the part's page) and
search/<keyword>.json (JLCPCB keyword searches). A part read only in a search gets the search's time.
"""
import csv
import glob
import json
import os
import sys

ROLE = {
    "C2859595": "U50: the pick", "C16360": "U50: today's part",
    "C92651": "U20, U21: the pick", "C16496": "U20, U21: today's part",
    "C188741": "U20, U21: backup rated 15 kV/us", "C6612676": "optocoupler alternate", "C6190234": "optocoupler alternate",
    "C559568": "optocoupler alternate", "C899515": "optocoupler alternate", "C15825": "optocoupler alternate",
    "C75547": "Q2: the pick", "C82045": "Q2 candidate", "C40912": "Q2 candidate", "C52895": "Q2 candidate",
    "C255592": "Q2 candidate", "C94638": "Q2 candidate", "C83790": "Q2 candidate", "C3289984": "Q2 candidate",
    "C282529": "Q2 candidate", "C549756": "Q2 candidate", "C28355062": "Q2 candidate",
    "C8545": "Q1 (stays); Q2: today's part", "C23162": "R8, R9: the pick (R36's line)", "C57112": "C79 (not fitted)",
    "C441186": "J4 with 6 pins, if item 6 is kept", "C441185": "J4: today's part",
    "C359074": "reused if item 6 is kept", "C17936": "reused if item 6 is kept", "C12624": "reused if item 6 is kept",
    "C81598": "reused if item 6 is kept",
}


def row(code, rec, read_utc, source, lcsc=None, page=None):
    lib = rec.get("componentLibraryType")
    return {
        "role": ROLE.get(code, ""), "lcsc": code, "maker": rec.get("componentBrandEn", ""), "mpn_jlc": rec.get("componentModelEn", ""),
        "package_jlc": rec.get("componentSpecificationEn", ""), "jlc_stock": rec.get("stockCount", ""),
        "lcsc_stock": (lcsc or {}).get("record", {}).get("stockNumber", "") if lcsc and lcsc.get("record") else "",
        "jlc_type": "basic" if lib == "base" else "preferred extended" if rec.get("preferredComponentFlag") else "extended",
        "jlc_minimum": rec.get("leastPatchNumber", ""), "jlc_attrition": rec.get("lossNumber", ""),
        "can_be_bought": "yes" if str(rec.get("isBuyComponent")) == "1" else "no",
        "assembly_type": (page or {}).get("assembly_type", ""), "pcba_type": (page or {}).get("pcba_type", ""),
        "read_utc": read_utc, "lcsc_read_utc": (lcsc or {}).get("read_utc", ""), "read_from": source,
    }


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def main():
    raw, out_path = sys.argv[1], sys.argv[2]
    rows = {}
    for f in sorted(glob.glob(os.path.join(raw, "jlc", "*.json"))):
        code = os.path.basename(f)[:-5]
        j = load(f)
        if not j or not j.get("record"):
            continue
        rows[code] = row(code, j["record"], j["read_utc"], "part record", load(os.path.join(raw, "lcsc", code + ".json")),
                         load(os.path.join(raw, "page", code + ".json")))
    for f in sorted(glob.glob(os.path.join(raw, "search", "*.json"))):
        s = load(f)
        for rec in (s or {}).get("list", []):
            code = rec.get("componentCode")
            if code in ROLE and code not in rows:
                rows[code] = row(code, rec, s["read_utc"], "search for " + s.get("keyword", ""))
    order = list(ROLE)
    out = [rows[c] for c in order if c in rows]
    with open(out_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print("%-36s %-10s %-22s %-26s jlc %9s lcsc %9s %-8s min %2s loss %2s %s %s" % (
            r["role"][:36], r["lcsc"], r["maker"][:22], r["mpn_jlc"][:26], r["jlc_stock"], r["lcsc_stock"], r["jlc_type"],
            r["jlc_minimum"], r["jlc_attrition"], r["read_utc"], r["assembly_type"]))
    print(len(out), "rows ->", out_path, "; not found:", [c for c in order if c not in rows])


if __name__ == "__main__":
    main()
