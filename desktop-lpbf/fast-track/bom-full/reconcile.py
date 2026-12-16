"""Reconcile the full bill of materials with parts.csv, row by row.

    python reconcile.py      # after bom_full.py; writes reconcile.csv and out/reconcile-summary.json

Every parts.csv row with a quantity in FT-0, FT-1 or FT-1V is matched to the BOM lines whose
parts_csv_id names it (a line naming several rows splits its value evenly between them). Made parts
(MK-nn) have no parts.csv rows: parts.csv prices them through F1 and F1t (stock, and F1's "seals,
fasteners") and F2b and F2d (shop time). So a made part's hardware is reconciled against F1, and the
made parts ordered finished (the outside route) against a "made parts, ordered finished" row.

status:
  mapped           the row has BOM lines, at least one counted from the model
  not in model     the row has BOM lines, but none counted from the model (fixed lines only)
  not in BOM       no BOM line names the row
  BOM only         BOM lines whose parts_csv_id is not a parts.csv row with a quantity
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict

import model

CFGS = model.CONFIGS


def fnum(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def kit_of(pid: str, category: str) -> str:
    """The parts.csv row a BOM line is reconciled against. A made part's own hardware (its screws, seals,
    pins) belongs to F1, the kit row whose item reads "... plates, rod tube, seals, fasteners"; the made
    parts ordered finished are the outside route, which parts.csv does not price."""
    if pid.startswith("MK-"):
        return "made parts, ordered finished" if category == "made part (outside)" else "F1"
    if pid.lower() in ("none", "(none)", "-"):
        return "build consumables"
    return pid


def main() -> None:
    pc = model.parts_csv()
    lv = list(csv.DictReader(open(model.OUT / "line-values.csv")))
    by = defaultdict(list)
    for r in lv:
        ids = [kit_of(i, r["category"]) for i in re.split(r"[\s,;/+]+", r["parts_csv_id"]) if i] or ["build consumables"]
        for i in ids:
            by[i].append((r, 1.0 / len(ids)))
    out = []
    seen = set()
    for pid, p in pc.items():
        if not any(fnum(p[model.PCOL[c]]) for c in CFGS):
            continue
        seen.add(pid)
        ls = by.get(pid, [])
        d = {"parts_csv_id": pid, "group": p["group"], "item": p["item"][:120], "vendor": p["vendor"][:60],
             "part_number": p["part_number"][:60]}
        for c in CFGS:
            q = fnum(p[model.PCOL[c]])
            d[f"pcsv_qty_{c}"] = q
            d[f"pcsv_low_{c}"] = round(q * fnum(p["unit_low"]), 2)
            d[f"pcsv_high_{c}"] = round(q * fnum(p["unit_high"]), 2)
            for route in ("shop", "outside"):
                col = f"value_{c}" if route == "shop" else f"value_{c}_outside"
                d[f"bom_{route}_{c}"] = round(sum(fnum(r[col]) * w for r, w in ls), 2)
        d["bom_lines"] = len(ls)
        d["bom_ids"] = " ".join(sorted({r["bom_id"] for r, _ in ls}))[:400]
        d["model_lines"] = sum(1 for r, _ in ls if r["count_from"] in ("model", "fab", "cable"))
        if not ls:
            d["status"] = "not in BOM"
        elif d["model_lines"]:
            d["status"] = "mapped"
        else:
            d["status"] = "not in model"
        mid = (d["pcsv_low_FT-1"] + d["pcsv_high_FT-1"]) / 2
        d["diff_FT-1_vs_mid"] = round(d["bom_shop_FT-1"] - mid, 2)
        out.append(d)
    # made parts and anything else the BOM names that parts.csv doesn't price
    other = defaultdict(list)
    for i, ls in by.items():
        if i in seen:
            continue
        other[i].extend(ls)
    for key, ls in sorted(other.items()):
        d = {"parts_csv_id": key, "group": "", "item": "BOM lines with no parts.csv row of that id", "vendor": "", "part_number": ""}
        for c in CFGS:
            d[f"pcsv_qty_{c}"] = 0
            d[f"pcsv_low_{c}"] = d[f"pcsv_high_{c}"] = 0
            for route in ("shop", "outside"):
                col = f"value_{c}" if route == "shop" else f"value_{c}_outside"
                d[f"bom_{route}_{c}"] = round(sum(fnum(r[col]) * w for r, w in ls), 2)
        d["bom_lines"] = len(ls)
        d["bom_ids"] = " ".join(sorted({r["bom_id"] for r, _ in ls}))[:400]
        d["model_lines"] = sum(1 for r, _ in ls if r["count_from"] in ("model", "fab", "cable"))
        d["status"] = "BOM only"
        d["diff_FT-1_vs_mid"] = d["bom_shop_FT-1"]
        out.append(d)
    fields = list(out[0])
    with open(model.HERE / "reconcile.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    s = {"rows": len(out)}
    for st in ("mapped", "not in model", "not in BOM", "BOM only"):
        s[st] = [d["parts_csv_id"] for d in out if d["status"] == st]
    for c in CFGS:
        s[f"pcsv_{c}"] = [round(sum(d[f"pcsv_low_{c}"] for d in out), 2), round(sum(d[f"pcsv_high_{c}"] for d in out), 2)]
        s[f"bom_shop_{c}"] = round(sum(d[f"bom_shop_{c}"] for d in out), 2)
        s[f"bom_outside_{c}"] = round(sum(d[f"bom_outside_{c}"] for d in out), 2)
    (model.OUT / "reconcile-summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 8 else f"{len(v)} rows") for k, v in s.items()}, indent=1))


if __name__ == "__main__":
    main()
