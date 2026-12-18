#!/usr/bin/env python3
"""The order rows for one FT-1: every BOM row joined to PR 466's shop plan and order list.

    python orders.py      -> order-rows.csv, order-rows.md, out/orders-summary.json

bom-full.csv prices two routes: the shop route (the lab makes every made piece from raw stock) and the outside
route (every made piece bought finished). The shop plan (../shop/, PR 466) decides piece by piece instead, so
this file follows it:

A. bought parts: every BOM row bought on both routes, except the made pieces and their stock, with the order
   list's group (now, soon, wait), route (ME Orders, Sterling's card, quote or PO) and dates for its parts.csv
   row (../shop/out/order-now.csv);
B. made pieces bought outside, as the shop plan calls and prices them (break_plan.pieces_and_hours with
   cnc_compare.py's calls, order_list.outside_rows() and cnc_rows()), plus the BOM's made items that have no
   fab drawing (priced by the BOM);
C. stock for the pieces made here: the BOM's stock rows, recounted for only the pieces the plan makes here
   (a row that only serves pieces bought outside drops out);
D. shop time: the plan's hours for the pieces made here and the bench work on the bought ones, at $65/h,
   and the outside services those pieces need.
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "shop"))

import bom_full as BF  # noqa: E402
import break_plan as B  # noqa: E402
import lines as L  # noqa: E402
import order_list as OL  # noqa: E402

CFG = "FT-1"
RATE = 65.0
GROUPS = ["now", "soon", "wait", "dropped", "not on the order list", "shop time (not an order)"]
MK = re.compile(r"MK-\d+[a-z]?")
STOCK_CATS = {"raw stock"}
# stock lines counted as a nest of several pieces (not per piece), where the plan buys most of the pieces outside
PLAN_QTY = {
    ("McMaster-Carr", "89155K135"): (1, "1 sheet, not the BOM's 3: of the pieces nested on these sheets only MK-27a, the "
                                        "T3 nozzle body (141 x 38), is made here; the rest are bought outside"),
}


def money(x: float) -> str:
    return f"${x:,.0f}" if abs(x) >= 1000 else f"${x:,.2f}"


def r500(x: float) -> str:
    return f"${round(x / 500) * 500:,.0f}" if x >= 1000 else f"${x:,.0f}"


def order_list() -> dict:
    return {r["id"]: r for r in csv.DictReader(open(HERE.parent / "shop/out/order-now.csv", newline=""))}


def join_order(ids: set, ol: dict, state: dict | None = None) -> dict:
    """The most urgent order-list row among a BOM row's parts.csv ids. A made piece's own hardware (parts_csv_id
    MK-nn) goes with the stock kit its piece is ordered under, as reconcile.py reconciles it: F1, or F1t for the
    T3 bed's pieces (state FT-1T3)."""
    state = state or {}

    def kit(i: str) -> str:
        pcs = [p for p in state if re.fullmatch(re.escape(i) + r"[a-z]?", p)]
        return "F1t" if pcs and all(state[p] == "FT-1T3" for p in pcs) else "F1"

    ids = {kit(i) if i.startswith("MK-") else i for i in ids}
    hits = [ol[i] for i in ids if i in ol]
    if not hits:
        return {"group": "not on the order list", "via": "", "approve_by": "", "need_by": "", "in_hand": "",
                "order_id": "", "all_ids": ""}
    # the id breaks ties, so the row picked doesn't depend on set order (which changes from run to run)
    o = min(hits, key=lambda r: (GROUPS.index(r["group"]) if r["group"] in GROUPS else 9, r["approve_by"] or "9",
                                 r["need_by"] or "9", r["id"]))
    return {"group": o["group"], "via": o["via"], "approve_by": o["approve_by"], "need_by": o["need_by"],
            "in_hand": o["in_hand_high"], "order_id": o["id"], "all_ids": " ".join(sorted(h["id"] for h in hits))}


def merged(items: list) -> list:
    """[(line, qty)] -> one row a part (bom_full.key_of), packs and price as bom_full buys them."""
    m = {}
    for r, q in items:
        e = m.setdefault(BF.key_of(r), {"lines": [], "q": 0.0})
        e["lines"].append(r)
        e["q"] += q
    out = []
    for k, e in m.items():
        r0 = e["lines"][0]
        best = max(e["lines"], key=lambda lr: (bool(lr.get("pack_usd")), lr.get("price_read_utc", "")))
        unit = r0.get("unit", "each")
        qty = e["q"]
        if unit in BF.COUNTABLE:
            qty = math.ceil(round(qty, 6))
        if qty <= 0:
            continue
        ov = max((lr.get("spares", "") for lr in e["lines"]), key=lambda s: BF.fnum(s, -1))
        sp = BF.spares_for(r0.get("category", ""), qty, ov)
        b = BF.buy(qty + sp, best)
        out.append({"key": k, "lines": e["lines"], "vendor": r0.get("vendor", ""), "part_number": r0.get("part_number", ""),
                    "description": r0.get("description", ""), "url": best.get("url", "") or r0.get("url", ""),
                    "category": r0.get("category", ""), "qty": round(qty, 3), "unit": unit, "spares": sp,
                    "pack_qty": b["pack_qty"], "packs": b["packs"], "pack_usd": b["pack_usd"],
                    "ext": b["ext"] if b["ext"] is not None else 0.0, "priced": b["ext"] is not None,
                    "parts_csv_id": " ".join(sorted({lr.get("parts_csv_id", "") for lr in e["lines"]
                                                     if lr.get("parts_csv_id") and lr.get("parts_csv_id") != "none"})),
                    "subassembly": " | ".join(sorted({lr.get("subassembly", "") for lr in e["lines"]})),
                    "count_source": "/".join(sorted({lr.get("count_source", "") for lr in e["lines"]}))})
    return out


def mk_ids(r: dict) -> set:
    return set(MK.findall(" ".join(r.get(k, "") for k in ("match", "count_basis", "description"))))


def main() -> None:
    ctx = L.Context()
    ol = order_list()
    bom = list(csv.DictReader(open(HERE / "bom-full.csv", newline="")))
    bom_id = {BF.key_of(r): r["bom_id"] for r in bom}

    # the shop plan's call for each of FT-1's made pieces
    P = B.pieces_and_hours(B.outsource_from_csv())
    cnc = {r["pid"]: r for r in OL.cnc_rows()}
    outs = {x["pid"]: x for x in OL.outside_rows()}
    ft1 = ctx.fab_in[CFG]
    here = {p for p in ft1 if P.get(p, {}).get("kind") == "here"}
    bought = {p for p in ft1 if p not in here}
    state = {p: v["state"] for p, v in P.items()}

    lines = [r for r in L.read_lines() if not r["_file"].endswith("-holes.csv") and r.get("count_from") != "part-of"]
    full = {}
    for r in lines:
        q, errs, _ = L.evaluate(r, ctx)
        full[id(r)] = q[CFG]
    # the same lines recounted with only the pieces made here
    keep = ctx.fab_in
    ctx.fab_in = {**keep, CFG: {p: v for p, v in keep[CFG].items() if p in here}}
    only_here = {id(r): L.evaluate(r, ctx)[0][CFG] for r in lines if r.get("count_from") == "fab"}
    ctx.fab_in = keep

    A, Bm, C, D, notes = [], [], [], [], []
    made_lines = defaultdict(list)   # pid -> [(line, qty)] of the BOM's made-part lines
    for r in lines:
        cat, rt, q = r.get("category", ""), r.get("route", ""), full[id(r)]
        if q <= 0:
            continue
        if cat == "made part (outside)":
            if r.get("count_from") == "fab":
                for p in set(re.split(r"\s*\|\|\s*", r.get("match", ""))) & set(ft1):
                    made_lines[p].append((r, q))
            elif rt in ("", "outside"):
                Bm.append((r, q))   # made items with no fab drawing (reel disc, brackets, plates)
            continue
        if cat == "service" and rt == "shop":
            D.append((r, q))
            continue
        if rt == "shop" or (cat in STOCK_CATS) or (rt == "outside" and cat in STOCK_CATS):
            ids = mk_ids(r)
            if r.get("count_from") == "fab":
                qh = only_here.get(id(r), 0.0)
                if qh > 0:
                    C.append((r, qh))
                elif ids:
                    notes.append(f"{r['_file']}:{r['_row']} {r.get('part_number') or r.get('description', '')[:40]}: "
                                 f"only for pieces bought outside ({', '.join(sorted(ids))})")
            elif not ids or ids & here:
                C.append((r, q))
            elif ids <= set(bought) | (ids - set(ft1)):
                notes.append(f"{r['_file']}:{r['_row']} {r.get('part_number') or r.get('description', '')[:40]}: "
                             f"only for pieces bought outside or not in FT-1 ({', '.join(sorted(ids))})")
            else:
                C.append((r, q))
            continue
        if rt == "outside":
            continue   # outside-route only and not stock: the made pieces' finished versions (section B)
        A.append((r, q))

    rows = []

    def add(section, m, join=None, **kw):
        j = join or join_order(set(m.get("parts_csv_id", "").split()), ol, state)
        rows.append({"section": section, "group": j["group"], "via": j["via"], "approve_by": j["approve_by"],
                     "need_by": j["need_by"], "in_hand": j["in_hand"], "order_list_id": j["order_id"],
                     "order_list_ids": j.get("all_ids", j["order_id"]),
                     "vendor": m.get("vendor", ""), "part_number": m.get("part_number", ""),
                     "description": m.get("description", ""), "url": m.get("url", ""),
                     "qty_FT-1": m.get("qty", ""), "unit": m.get("unit", ""), "spares": m.get("spares", ""),
                     "pack_qty": m.get("pack_qty", ""), "packs": m.get("packs", ""), "pack_usd": m.get("pack_usd", ""),
                     "ext_usd": round(m.get("ext", 0.0) or 0.0, 2), "bom_id": bom_id.get(m.get("key"), m.get("bom_id", "")),
                     "parts_csv_id": m.get("parts_csv_id", ""), "subassembly": m.get("subassembly", ""),
                     "count_source": m.get("count_source", ""), "note": kw.get("note", "")})

    for m in merged(A):
        add("A bought parts", m)

    # B: the made pieces the plan buys outside
    plan_out_usd = bom_out_usd = 0.0
    for p in sorted(bought, key=lambda s: (int(re.search(r"\d+", s).group()), s)):
        if P[p].get("kind") == "buy":
            notes.append(f"{p} ({P[p].get('name', '')}): the plan buys it as a catalog part, which is section A's row")
            continue
        qty = int(ft1[p].get("qty") or 1)
        bl = made_lines.get(p, [])
        b_usd = sum((BF.buy(q, r)["ext"] or 0.0) for r, q in bl if r.get("route", "") in ("", "outside"))
        c = cnc.get(p)
        o = outs.get(p)
        if c and c.get("recommendation") in ("SendCutSend now", "Xometry now"):
            vend = c["recommendation"].replace(" now", "")
            usd = BF.fnum(c.get("usd"), 0.0)
            j = {"group": "now", "via": "ME Orders", "approve_by": c["order_by"],
                 "need_by": c.get("need_by", ""), "in_hand": c.get("arrives", ""), "order_id": "cnc-compare"}
            note = (f"shop plan: {c['recommendation']}" + (f", quote {c['xom_quote']}" if vend == "Xometry" and c.get("xom_quote") else "")
                    + (f"; on Sterling's card instead, in hand {c['arrives_on_card']}" if c.get("arrives_on_card") else ""))
        elif o:
            vend, usd = o["vendor"], float(o["usd"] or 0.0)
            j = {"group": "wait" if o["wait"] else "now", "via": "ME Orders",
                 "approve_by": str(o["order_by"] or ""), "need_by": "", "in_hand": str(o["arrive"] or ""),
                 "order_id": "outside pieces"}
            note = "shop plan: " + (f"waits for {o['wait']}" if o["wait"] else "cut outside") + f", {o['basis']}".rstrip(", ")
        else:
            vend, usd = P[p].get("vendor") or "?", b_usd
            j = {"group": "not on the order list", "via": "", "approve_by": "", "need_by": "", "in_hand": "", "order_id": ""}
            note = f"shop plan: {P[p].get('kind')}, not priced there; the BOM's outside price"
        if not usd:
            usd, note = b_usd, note + "; priced by the BOM"
        plan_out_usd += usd
        bom_out_usd += b_usd
        r0 = bl[0][0] if bl else {}
        add("B made pieces bought outside",
            {"vendor": vend, "part_number": p, "description": OL.us(P[p].get("name", "")), "url": r0.get("url", ""),
             "qty": qty, "unit": "each", "ext": usd, "parts_csv_id": " ".join(sorted({r.get("parts_csv_id", "") for r, _ in bl})),
             "subassembly": r0.get("subassembly", ""), "count_source": "CAD", "key": BF.key_of(r0) if r0 else None},
            join=j, note=note + (f"; the BOM's outside price {money(b_usd)}" if b_usd and abs(b_usd - usd) > 0.5 else ""))
    for m in merged(Bm):
        add("B made pieces bought outside", m, note="no fab drawing: the BOM's own estimate")

    # pieces the plan makes here although the BOM buys them outside on both routes
    for p in sorted(here):
        bl = [(r, q) for r, q in made_lines.get(p, []) if r.get("route", "") == ""]
        usd = sum((BF.buy(q, r)["ext"] or 0.0) for r, q in bl)
        if usd > 0:
            notes.append(f"{p}: the plan makes it here, the BOM buys it outside on both routes ({money(usd)}); "
                         "kept as bought here")
            for m in merged(bl):
                add("B made pieces bought outside", m, note="the shop plan makes it here; the BOM buys it, so it is kept")

    for m in merged(C):
        k = (m["vendor"], m["part_number"])
        if k in PLAN_QTY:
            qty, why = PLAN_QTY[k]
            ids = set().union(*(mk_ids(r) for r in m["lines"]))
            if not ids & here - {"MK-01c"} or len(ids & here) > 1:
                notes.append(f"check PLAN_QTY for {k}: the pieces made here changed ({sorted(ids & here)})")
            b = BF.buy(qty, m["lines"][0])
            m.update(qty=qty, packs=b["packs"], ext=b["ext"] or 0.0)
            add("C stock for pieces made here", m, note=why)
            continue
        add("C stock for pieces made here", m)

    # D: shop time from the plan, and the outside services for pieces made here
    h_here = sum(h for p in here for _, h in P[p]["steps"])
    h_bench = sum(h for p in bought for _, h in P[p]["steps"])
    bom_shop = 0.0
    for m in merged(D):
        txt = m["description"].lower()
        if "shop time" in txt:
            bom_shop += m["ext"]
            continue
        if "mk-24" in txt and "MK-24" not in here:
            notes.append("the wire EDM is for MK-24, which the plan buys outside: dropped")
            continue
        add("D shop time and services", m)
    add("D shop time and services",
        {"vendor": "BYU shop", "part_number": "", "qty": round(h_here + h_bench, 1), "unit": "h", "pack_qty": 1,
         "packs": round(h_here + h_bench, 1), "pack_usd": RATE, "ext": round((h_here + h_bench) * RATE, 2),
         "description": f"BYU shop time for FT-1's made pieces, as the shop plan routes them: {len(here)} pieces made here "
                        f"({h_here:.1f} h) and the bench work on the {len(bought)} bought outside ({h_bench:.1f} h), at $65/h",
         "parts_csv_id": "F2b F2d", "count_source": "estimate"},
        join={"group": "shop time (not an order)", "via": "", "approve_by": "", "need_by": "", "in_hand": "", "order_id": ""},
        note=f"replaces the BOM's shop-route shop time ({money(bom_shop)}, parts.csv F2b + F2d): routes.csv's hours "
             "(break_plan.pieces_and_hours with cnc_compare.py's calls)")

    order = {g: i for i, g in enumerate(GROUPS)}
    rows.sort(key=lambda r: (r["section"], order.get(r["group"], 9), r["vendor"], r["part_number"], r["description"]))
    cols = list(rows[0].keys())
    with open(HERE / "order-rows.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    tot = defaultdict(float)
    cnt = defaultdict(int)
    for r in rows:
        tot[(r["section"], r["group"])] += r["ext_usd"]
        cnt[(r["section"], r["group"])] += 1
    sections = sorted({r["section"] for r in rows})
    S = json.load(open(HERE / "out/summary.json"))
    summ = {
        "rows": len(rows),
        "order_list_rows": len(ol),
        "by_section": {s: {"rows": sum(cnt[(s, g)] for g in GROUPS), "usd": round(sum(tot[(s, g)] for g in GROUPS), 2)}
                       for s in sections},
        "by_group": {g: {"rows": sum(cnt[(s, g)] for s in sections), "usd": round(sum(tot[(s, g)] for s in sections), 2)}
                     for g in GROUPS},
        "total_usd": round(sum(r["ext_usd"] for r in rows if r["group"] != "dropped"), 2),
        "made_pieces_FT-1": len(ft1), "made_here": len(here), "bought_outside": len(bought),
        "hours_here": round(h_here, 1), "hours_bench_on_bought": round(h_bench, 1),
        "bom_shop_route_usd": S["totals"][CFG]["shop"], "bom_outside_route_usd": S["totals"][CFG]["outside"],
        "plan_outside_pieces_usd": round(plan_out_usd, 2), "bom_outside_price_same_pieces_usd": round(bom_out_usd, 2),
        "bom_shop_time_usd": round(bom_shop, 2), "notes": notes,
    }
    per = defaultdict(lambda: [0, 0.0])
    for r in rows:
        ids = [i for i in r["order_list_ids"].split() if i in ol]
        for i in ids:   # a row naming several order-list rows splits its cost evenly, as reconcile.py does
            per[i][0] += 1
            per[i][1] += r["ext_usd"] / len(ids)
    summ["by_order_list_row"] = [
        {"id": i, "item": OL.us(o["item"])[:110], "group": o["group"], "via": o["via"],
         "order_list_usd": BF.fnum(o["price_today_usd"], 0.0), "estimate": o.get("price_is_estimate", ""),
         "bom_rows": per[i][0], "bom_usd": round(per[i][1], 2)}
        for i, o in sorted(ol.items(), key=lambda kv: (GROUPS.index(kv[1]["group"]) if kv[1]["group"] in GROUPS else 9, kv[0]))]
    json.dump(summ, open(HERE / "out/orders-summary.json", "w"), indent=1)
    write_md(rows, summ, sections)
    print(json.dumps({k: summ[k] for k in ("rows", "total_usd", "made_here", "bought_outside", "hours_here",
                                            "hours_bench_on_bought")}, indent=1))
    for s in sections:
        print(s, summ["by_section"][s])
    for g in GROUPS:
        print(g, summ["by_group"][g])
    for n in notes:
        print("note:", n)


def write_md(rows: list, s: dict, sections: list) -> None:
    def cell(x, n=90):
        x = str(x).replace("|", "/").replace("\n", " ")
        return x if len(x) <= n else x[: n - 1] + "…"

    o = ["# The order rows: what to order for one FT-1, and when", "",
         f"{s['rows']} rows, **{r500(s['total_usd'])}** in all, generated by `orders.py` from `bom-full.csv` and PR 466's "
         "shop plan (`../shop/`). The BOM prices two extremes, every made piece made in the lab "
         f"({r500(s['bom_shop_route_usd'])}) and every made piece bought finished ({r500(s['bom_outside_route_usd'])}). "
         f"The shop plan picks per piece: of FT-1's {s['made_pieces_FT-1']} made pieces, {s['made_here']} are made here "
         f"and {s['bought_outside']} are bought outside, so this is the mix that will actually be ordered.", "",
         "| section | rows | cost |", "|---|---:|---:|"]
    for sec in sections:
        o.append(f"| {sec} | {s['by_section'][sec]['rows']} | {money(s['by_section'][sec]['usd'])} |")
    o += ["", "By the order list's groups (`../shop/out/order-now.md`; a BOM row takes the group of its parts.csv row):", "",
          "| group | rows | cost |", "|---|---:|---:|"]
    for g in GROUPS:
        if s["by_group"][g]["rows"]:
            o.append(f"| {g} | {s['by_group'][g]['rows']} | {money(s['by_group'][g]['usd'])} |")
    o += ["", "Notes:", "",
          f"- Shop time follows the plan's hours: {s['hours_here']} h for the pieces made here and "
          f"{s['hours_bench_on_bought']} h of bench work on the pieces bought outside, at $65/h. The BOM's shop route "
          f"carries parts.csv's F2b + F2d instead ({money(s['bom_shop_time_usd'])}), which assume every piece is made here.",
          f"- The plan's prices for the {s['bought_outside']} pieces bought outside total {money(s['plan_outside_pieces_usd'])}; "
          f"the BOM's outside route prices the same pieces at {money(s['bom_outside_price_same_pieces_usd'])}.",
          f"- \"not on the order list\" means the row's parts.csv id isn't one of the order list's {s['order_list_rows']} rows: mostly the "
          "hardware the model adds beyond parts.csv's kits (`reconcile.md`), and shop time.",
          ]
    for n in s["notes"]:
        o.append(f"- {n}")
    o += ["", "## By the order list's rows", "",
          f"Each of the order list's {s['order_list_rows']} rows, with the BOM rows that now fill it. The order list prices a kit row as one "
          "line; the BOM's rows give its contents (a BOM row that fills several order-list rows splits its cost evenly "
          "between them, and is listed above under the most urgent). The order list carries FT-0's own rows too (H2, G1, "
          "G10d, H2c, M4), which FT-1 doesn't order, and H4b, whose second Macor rod FT-1 doesn't need (one rod makes "
          "all 8 standoffs).", "",
          "| id | item | group | via | order list | BOM rows | BOM |", "|---|---|---|---|---:|---:|---:|"]
    for r in s["by_order_list_row"]:
        ol_usd = money(r["order_list_usd"]) if r["order_list_usd"] else ""
        o.append(f"| {r['id']} | {cell(r['item'], 80)} | {r['group']} | {cell(r['via'], 20)} | {ol_usd} | "
                 f"{r['bom_rows'] or ''} | {money(r['bom_usd']) if r['bom_rows'] else ''} |")
    o.append("")
    for sec in sections:
        o += [f"## {sec}", "", "| group | via | approve by | vendor | part number | what | qty | packs | cost | BOM row |",
              "|---|---|---|---|---|---|---:|---:|---:|---|"]
        for r in rows:
            if r["section"] != sec:
                continue
            qty = r["qty_FT-1"]
            qty = f"{qty:g} {r['unit']}" if isinstance(qty, (int, float)) else qty
            pn = cell(r["part_number"], 40)
            if r["url"].startswith("http") and pn:
                pn = f"[{pn}]({r['url']})"
            o.append(f"| {r['group']} | {r['via']} | {r['approve_by']} | {cell(r['vendor'], 30)} | {pn} | "
                     f"{cell(r['description'])} | {qty} | {r['packs']} | {money(r['ext_usd'])} | {r['bom_id']} |")
        o.append("")
    (HERE / "order-rows.md").write_text("\n".join(o))


if __name__ == "__main__":
    main()
