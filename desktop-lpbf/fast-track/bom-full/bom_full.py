"""Merge the area line files into FT-1's full bill of materials, with FT-0 and FT-1V as columns.

    python bom_full.py            # writes bom-full.csv, by-subassembly.csv, cart-by-vendor.csv,
                                  # reconcile.csv, out/line-audit.csv and out/summary.json

Each line in lines/<area>.csv is counted per configuration (lines.py). Lines for the same item (same
vendor and part number, or the same description when there is no part number) are merged into one
row, their quantities summed. Small hardware gets spares (SPARE_RULE). Packs are the cheaper of the
line's two ways to buy (each or bag, a length or a spool), enough for the quantity plus spares.

Two totals: the shop route (raw stock and shop time, the made parts made in the lab) and the outside
route (the made parts ordered finished). Lines with a blank route count in both.
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import lines as L
import model

HERE = model.HERE
CFGS = model.CONFIGS
SPARE_RULE = "small hardware (screws, nuts, washers, T-nuts, inserts, pins, standoffs, rivets, seals, terminals, " \
             "ferrules, ties, anchors): 10 % of the quantity, at least 2; nothing on anything else"
COUNTABLE = {"each", "pair", "set", "pack", "kit", "roll", "box", "bottle", "tube", "can", "spool", "bag"}


def spares_for(cat: str, qty: float, override: str) -> float:
    if override not in ("", None):
        try:
            return float(override)
        except ValueError:
            pass
    if cat in L.SMALL and qty > 0:
        return float(max(2, math.ceil(0.1 * qty)))
    return 0.0


def fnum(v, default=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def is_charge(r: dict) -> bool:
    """Services and fabrication charges (shop time, 80/20's cuts and end taps): ordered and paid for, but not parts."""
    return r["category"] == "service" or (r["category"] == "extrusion cut" and r["unit"] in COUNTABLE)


def buy(need: float, r: dict) -> dict:
    """The cheaper way to buy `need` units: packs of pack_qty at pack_usd, or the alternative."""
    opts = []
    for qk, pk in (("pack_qty", "pack_usd"), ("alt_pack_qty", "alt_pack_usd")):
        q, p = fnum(r.get(qk)), fnum(r.get(pk))
        if q and q > 0 and p is not None:
            n = math.ceil(round(need / q, 6)) if need > 0 else 0
            opts.append({"packs": n, "pack_qty": q, "pack_usd": p, "ext": round(n * p, 2)})
    if not opts:
        return {"packs": "", "pack_qty": "", "pack_usd": "", "ext": None}
    return min(opts, key=lambda o: (o["ext"], o["packs"]))


def route_of(routes: set) -> str:
    """A merged row's route: blank if any of its lines is bought either way or it has both kinds."""
    if "" in routes or {"shop", "outside"} <= routes:
        return ""
    return routes.pop() if routes else ""


def key_of(r: dict) -> tuple:
    pn = re.sub(r"\s+", "", r.get("part_number", "")).upper()
    v = r.get("vendor", "").strip().lower()
    if pn:
        return (v, pn)
    return (v, "", r.get("description", "").strip().lower())


def main() -> None:
    ctx = L.Context()
    rows = [r for r in L.read_lines() if not r["_file"].endswith("-holes.csv")]
    audit, merged = [], {}
    errors = 0
    for r in rows:
        q, errs, hit = L.evaluate(r, ctx)
        errors += bool(errs)
        audit.append({"file": r["_file"], "row": r["_row"], "count_from": r.get("count_from"), "match": r.get("match", "")[:200],
                      "per": r.get("per", ""), **{f"qty_{c}": round(q[c], 3) for c in CFGS},
                      "matched_FT-1": len(hit.get("FT-1", [])), "errors": "; ".join(errs)})
        if r.get("count_from") == "part-of":
            continue
        k = key_of(r)
        m = merged.get(k)
        if m is None:
            m = merged[k] = {"lines": [], "q": defaultdict(float), "qo": defaultdict(float)}
        m["lines"].append((r, q))
        rt = r.get("route", "")
        for c in CFGS:
            if rt in ("", "shop"):
                m["q"][c] += q[c]
            if rt in ("", "outside"):
                m["qo"][c] += q[c]
    out = []
    for k, m in merged.items():
        r0 = m["lines"][0][0]
        # the most recently read price among the merged lines
        best = max((lr for lr, _ in m["lines"]), key=lambda lr: (bool(lr.get("pack_usd")), lr.get("price_read_utc", "")))
        cat = r0.get("category", "")
        row = {
            "vendor": r0.get("vendor", ""), "part_number": r0.get("part_number", ""),
            "description": r0.get("description", ""), "category": cat, "unit": r0.get("unit", "each"),
            "subassembly": " | ".join(sorted({lr.get("subassembly", "") for lr, _ in m["lines"]})),
            "parts_csv_id": " ".join(sorted({lr.get("parts_csv_id", "") for lr, _ in m["lines"] if lr.get("parts_csv_id")})),
            "area": " ".join(sorted({lr.get("area", "") for lr, _ in m["lines"]})),
            "route": route_of({lr.get("route", "") for lr, _ in m["lines"]}),
            "count_source": "/".join(sorted({lr.get("count_source", "") for lr, _ in m["lines"]})),
            "count_basis": " || ".join(lr.get("count_basis", "") for lr, _ in m["lines"] if lr.get("count_basis"))[:600],
            "url": best.get("url", "") or r0.get("url", ""), "price_source": best.get("price_source", ""),
            "price_read_utc": best.get("price_read_utc", ""),
            "notes": " || ".join(sorted({lr.get("notes", "") for lr, _ in m["lines"] if lr.get("notes")}))[:600],
            "n_lines": len(m["lines"]),
        }
        ov = max((lr.get("spares", "") for lr, _ in m["lines"]), key=lambda s: fnum(s, -1))
        for c in CFGS:
            for qk, sfx in (("q", ""), ("qo", "_outside")):
                qty = m[qk][c]
                if row["unit"] in COUNTABLE:
                    qty = math.ceil(round(qty, 6))
                sp = spares_for(cat, qty, ov) if qty > 0 else 0.0
                b = buy(qty + sp, best)
                row[f"qty_{c}{sfx}"] = round(qty, 3)
                row[f"spares_{c}{sfx}"] = sp
                row[f"packs_{c}{sfx}"] = b["packs"]
                row[f"ext_{c}{sfx}"] = b["ext"]
                if c == "FT-1" and (b["pack_qty"] or not row.get("pack_qty")):
                    row["pack_qty"], row["pack_usd"] = b["pack_qty"], b["pack_usd"]
                    row["unit_usd"] = round(b["pack_usd"] / b["pack_qty"], 4) if b["pack_qty"] else ""
        out.append(row)
    SUB = {s: i for i, s in enumerate(L.SUBASSEMBLIES)}
    out.sort(key=lambda r: (SUB.get(r["subassembly"].split(" | ")[0], 99), r["category"], r["vendor"], r["part_number"],
                            r["description"]))
    for i, r in enumerate(out, 1):
        r["bom_id"] = f"B{i:04d}"
    write(out, rows, audit, ctx)
    print(f"{len(rows)} lines ({errors} with errors) -> {len(out)} merged rows")


FIELDS = ["bom_id", "subassembly", "category", "description", "vendor", "part_number", "url",
          "qty_FT-1", "unit", "spares_FT-1", "pack_qty", "packs_FT-1", "pack_usd", "unit_usd", "ext_FT-1",
          "qty_FT-0", "spares_FT-0", "packs_FT-0", "ext_FT-0", "qty_FT-1V", "spares_FT-1V", "packs_FT-1V", "ext_FT-1V",
          "route", "qty_FT-1_outside", "packs_FT-1_outside", "ext_FT-1_outside", "qty_FT-0_outside", "ext_FT-0_outside",
          "qty_FT-1V_outside", "ext_FT-1V_outside",
          "count_source", "count_basis", "parts_csv_id", "area", "n_lines", "price_source", "price_read_utc",
          "notes"]


def totals(out: list[dict], cfg: str) -> dict:
    t = {"shop": 0.0, "outside": 0.0, "unpriced_rows": 0, "unpriced_rows_outside": 0}
    for r in out:
        for sfx, key in (("", "shop"), ("_outside", "outside")):
            if not fnum(r[f"qty_{cfg}{sfx}"], 0):
                continue
            e = r[f"ext_{cfg}{sfx}"]
            if e is None:
                t["unpriced_rows" + sfx] += 1
                continue
            t[key] += e
    return {k: (round(v, 2) if isinstance(v, float) else v) for k, v in t.items()}


def parts_csv_totals(pc: dict) -> dict:
    t = {}
    for c in CFGS:
        lo = hi = 0.0
        for r in pc.values():
            q = fnum(r[model.PCOL[c]], 0) or 0
            lo += q * (fnum(r["unit_low"], 0) or 0)
            hi += q * (fnum(r["unit_high"], 0) or 0)
        t[c] = {"low": round(lo, 2), "high": round(hi, 2)}
    return t


def write(out: list[dict], rows: list[dict], audit: list[dict], ctx: L.Context) -> None:
    def dump(path: Path, fields, data):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            for d in data:
                w.writerow({k: ("" if d.get(k) is None else d.get(k)) for k in fields})

    dump(HERE / "bom-full.csv", FIELDS, out)
    print("bom-full.csv rewritten without its phase columns: after orders.py, run "
          "../budget-35k/budget.py --mark to put them back (issue 544)")
    dump(model.OUT / "line-audit.csv", list(audit[0]) if audit else ["file"], audit)

    # by sub-assembly: the unmerged lines, priced at their merged row's unit price
    byk = {key_of({"vendor": r["vendor"], "part_number": r["part_number"], "description": r["description"]}): r for r in out}
    sub_rows = []
    for r in rows:
        if r.get("count_from") == "part-of":
            continue
        q, _, _ = L.evaluate(r, ctx)
        m = byk.get(key_of(r))
        up = fnum(m.get("unit_usd")) if m else None
        sub_rows.append({"subassembly": r.get("subassembly"), "parts_csv_id": r.get("parts_csv_id"), "bom_id": m["bom_id"] if m else "",
                         "category": r.get("category"), "description": r.get("description"), "vendor": r.get("vendor"),
                         "part_number": r.get("part_number"), "unit": r.get("unit"),
                         **{f"qty_{c}": round(q[c], 3) for c in CFGS},
                         "unit_usd": up if up is not None else "",
                         "value_FT-1": round(q["FT-1"] * up, 2) if up is not None else "",
                         "count_source": r.get("count_source"), "route": r.get("route", "")})
    SUB = {s: i for i, s in enumerate(L.SUBASSEMBLIES)}
    sub_rows.sort(key=lambda r: (SUB.get(r["subassembly"], 99), r["category"] or "", r["description"] or ""))
    dump(HERE / "by-subassembly.csv", list(sub_rows[0]) if sub_rows else ["subassembly"], sub_rows)

    # each line's share of its merged row's cost (spares and pack rounding included), by quantity
    shares = []
    for r in rows:
        if r.get("count_from") == "part-of":
            continue
        q, _, _ = L.evaluate(r, ctx)
        m = byk.get(key_of(r))
        d = {"file": r["_file"], "row": r["_row"], "bom_id": m["bom_id"] if m else "", "parts_csv_id": r.get("parts_csv_id", ""),
             "count_from": r.get("count_from"), "route": r.get("route", ""), "category": r.get("category", ""),
             "description": r.get("description", ""), "subassembly": r.get("subassembly", "")}
        rt = r.get("route", "")
        for c in CFGS:
            d[f"qty_{c}"] = round(q[c], 3)
            for sfx, ok in (("", rt in ("", "shop")), ("_outside", rt in ("", "outside"))):
                tot = fnum(m.get(f"qty_{c}{sfx}"), 0) if m else 0
                ext = m.get(f"ext_{c}{sfx}") if m else None
                d[f"value_{c}{sfx}"] = 0.0 if not ok else ("" if ext is None else (round(ext * q[c] / tot, 2) if tot else 0.0))
        shares.append(d)
    dump(model.OUT / "line-values.csv", list(shares[0]) if shares else ["file"], shares)

    # cart by vendor (FT-1)
    cart = [r for r in out if fnum(r["qty_FT-1"], 0) or fnum(r["qty_FT-1_outside"], 0)]
    cart.sort(key=lambda r: (r["vendor"].lower(), r["part_number"], r["description"]))
    cf = ["vendor", "part_number", "description", "url", "packs_FT-1", "pack_qty", "unit", "pack_usd", "ext_FT-1",
          "qty_FT-1", "spares_FT-1", "route", "packs_FT-1_outside", "ext_FT-1_outside", "bom_id", "price_source",
          "price_read_utc"]
    dump(HERE / "cart-by-vendor.csv", cf, cart)

    pc = model.parts_csv()
    summary = {"rows": len(out), "lines": len(rows), "totals": {c: totals(out, c) for c in CFGS},
               "parts_csv": parts_csv_totals(pc), "spare_rule": SPARE_RULE}
    for c in CFGS:
        summary[c] = {}
        for sfx, key in (("", "shop"), ("_outside", "outside")):
            live = [r for r in out if fnum(r[f"qty_{c}{sfx}"], 0) and not is_charge(r)]
            each = [r for r in live if r["unit"] in COUNTABLE]
            d = {"unique_parts": len(live), "pieces": int(sum(fnum(r[f"qty_{c}{sfx}"], 0) for r in each)),
                 "pieces_with_spares": int(sum(fnum(r[f"qty_{c}{sfx}"], 0) + fnum(r[f"spares_{c}{sfx}"], 0) for r in each)),
                 "length_rows": len(live) - len(each),
                 "services": sum(1 for r in out if fnum(r[f"qty_{c}{sfx}"], 0) and is_charge(r))}
            if key == "shop":
                summary[c].update(d)
            else:
                summary[c]["outside"] = d
    top = sorted((r for r in out if r["unit"] in COUNTABLE and not is_charge(r)), key=lambda r: -fnum(r["qty_FT-1"], 0))[:10]
    summary["top10_FT-1"] = [{"bom_id": r["bom_id"], "description": r["description"], "vendor": r["vendor"],
                              "part_number": r["part_number"], "qty": r["qty_FT-1"]} for r in top]
    (model.OUT / "summary.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
