"""Are the parts that the install branch (PR 500) and the wiring branch (PR 506) call for on the Jan 4 order list?

The Jan 4 list is built on PR 294's branch (shop/out/jan4.csv, from budget-35k/out/plan-rows.csv plus the three
change files in shop/jan4-changes/). PR 500 and PR 506 keep their own rows on their own branches
(install/bom-rows.csv, wiring/out/bom-rows.csv). This check looks each 'now' part number of those two files up in
everything PR 294's head would order or has bought, and prints what is missing.

    python3 -I elec_orders_vs_design.py <PR 294 fast-track dir> <PR 500 fast-track dir> <PR 506 fast-track dir> [out.json]

Nothing is imported from the repo.
"""
import csv
import json
import pathlib
import re
import sys

base, p500, p506 = (pathlib.Path(a) for a in sys.argv[1:4])
out = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else None


def text_of(paths):
    return "\n".join(p.read_text(errors="replace") for p in paths if p.exists())


jan4 = text_of([base / "shop/out/jan4.csv"])
changes = text_of(sorted((base / "shop/jan4-changes").glob("*.csv")))
bought = text_of([base / "budget-35k/bought.csv"])
ordered_text = {"jan4.csv": jan4, "jan4-changes": changes, "bought.csv": bought}


def norm(s):
    return re.sub(r"[^A-Z0-9]", "", s.upper())


norm_text = {k: norm(v) for k, v in ordered_text.items()}


def where(pn):
    """The lists that hold this part number. Only its first token is used ('G9SE-201 (Newark 44AC2478)' -> G9SE-201)."""
    n = norm(re.split(r"[ (+]", pn.strip())[0])
    if len(n) < 4:
        return []
    return [k for k, v in norm_text.items() if n in v]


def old_row_on_list(replaces):
    """The base order rows a PR 506 line replaces (B0425 ...) that the Jan 4 list still carries."""
    return [b for b in re.findall(r"B\d{4}", replaces or "") if f"({b})" in jan4]


def rows_506():
    for r in csv.DictReader((p506 / "wiring/out/bom-rows.csv").open()):
        yield dict(src="PR 506 " + r["w_id"], phase=r["phase"], pn=r["part_number"], vendor=r["vendor"],
                   qty=r["qty"], usd=r["ext_usd"], what=r["what"], replaces=r.get("replaces", ""))


def rows_500():
    for r in csv.DictReader((p500 / "install/bom-rows.csv").open()):
        yield dict(src="PR 500 " + (r.get("parts_csv_id") or ""), phase=r.get("phase", ""), pn=r["part_number"],
                   vendor=r["vendor"], qty=r.get("qty_FT-1", ""), usd=r.get("pack_usd", ""), what=r["description"],
                   replaces="")


missing, found, skipped = [], [], []
for r in list(rows_506()) + list(rows_500()):
    if r["phase"].strip().lower() != "now":
        skipped.append(r)
        continue
    hit = where(r["pn"]) if r["pn"].strip() else []
    (found if hit else missing).append(dict(r, on=hit))

print(f"'now' rows: {len(found) + len(missing)}; on PR 294's lists by part number: {len(found)}; "
      f"not found: {len(missing)}; rows of another phase skipped: {len(skipped)}\n")
print("NOT on jan4.csv, the change files or bought.csv (by part number):")
tot = 0.0
for r in missing:
    try:
        tot += float(r["usd"] or 0)
    except ValueError:
        pass
    old = old_row_on_list(r["replaces"])
    r["old_rows_still_listed"] = old
    print(f"  {r['src']:<14} {r['vendor'][:18]:<18} {r['pn'][:26]:<26} qty {r['qty']:<5} ${r['usd'] or '?':<8} "
          f"{('[list still has ' + ', '.join(old) + '] ') if old else ''}{r['what'][:95]}")
print(f"\n  sum of the priced missing rows: about ${tot:,.0f}")
print("\nFound:")
for r in found:
    print(f"  {r['src']:<14} {r['pn'][:26]:<26} on {', '.join(r['on'])}")

# the main breaker: which part is on which list
print("\nQ1, the main breaker:")
for name, d in (("PR 294 jan4.csv", jan4), ("PR 500 install/bom-rows.csv", text_of([p500 / "install/bom-rows.csv"])),
                ("PR 506 wiring/out/bom-rows.csv", text_of([p506 / "wiring/out/bom-rows.csv"]))):
    print(f"  {name:<32} FAZ-C20-2: {'yes' if 'FAZ-C20-2' in d else 'no':<4} FAZ-C15-2: "
          f"{'yes' if 'FAZ-C15-2' in d else 'no':<4} FAZ-B20 (F1): {'yes' if 'FAZ-B20' in d else 'no'}")

if out:
    out.write_text(json.dumps(dict(missing=missing, found=found, skipped=len(skipped)), indent=1))
