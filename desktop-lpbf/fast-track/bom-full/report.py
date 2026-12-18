"""Write README.md and the markdown views (by-subassembly.md, cart-by-vendor.md, reconcile.md,
holes.md) from bom_full.py's, reconcile.py's and holes.py's outputs.

    python report.py
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict

import lines as L
import model
from bom_full import is_charge

HERE = model.HERE
OUT = model.OUT
CFGS = model.CONFIGS


def fnum(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def usd(x: float, exact: bool = True) -> str:
    """Exact dollars in tables; prose rounds sums over $1,000 to the nearest $500."""
    if exact:
        return f"${x:,.2f}" if x < 100 else f"${x:,.0f}"
    if x >= 1000:
        return f"${round(x / 500) * 500:,.0f}"
    return f"${x:,.0f}"


def rd(path):
    return list(csv.DictReader(open(path))) if path.exists() else []


def md_table(rows, cols, heads=None):
    heads = heads or cols
    out = ["| " + " | ".join(heads) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")).replace("|", "/").replace("\n", " ") for c in cols) + " |")
    return "\n".join(out)


def cap_lines() -> list[str]:
    """The $35,000 hardware cap (issue 544), from ../budget-35k/budget.py."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("budget35k", HERE.parent / "budget-35k" / "budget.py")
        b = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(b)
        _, t, *_ = b.compute()
    except Exception as e:  # the BOM report still writes without it
        return [f"*The $35,000 hardware cap (issue 544) could not be computed here: {e}*", ""]
    r5 = lambda x: f"${round(x / 500) * 500:,.0f}"
    return [
        f"**Hardware cap: $35,000 now, labor excluded (issue 544).** The first working FT-1, with the shallow Ø40, tall Ø40 and T3 build modules (sub-size E8 bars in both orientations), buys about "
        f"{r5(t['now_total'])} of hardware with tax and shipping where known (${t['now_total']:,.0f}). About "
        f"{r5(t['later_hardware'])} more waits for a later budget: the monitoring, the chilled-water "
        f"loop, the Zaber upgrades and the safety items EHS hasn't asked for. BYU's own shop time stays outside the cap; bought services, such as an outside shop's EDM, count against it. "
        f"Each row's `phase` column in [`bom-full.csv`](bom-full.csv) says now or later; the plan is in "
        f"[`../budget-35k/README.md`](../budget-35k/README.md), and `check.py` fails if the now total passes $35,000.",
        "",
    ]


def main() -> None:
    bom = rd(HERE / "bom-full.csv")
    summ = json.loads((OUT / "summary.json").read_text())
    rec = rd(HERE / "reconcile.csv")
    recs = json.loads((OUT / "reconcile-summary.json").read_text()) if (OUT / "reconcile-summary.json").exists() else {}
    hs = json.loads((OUT / "holes-summary.json").read_text()) if (OUT / "holes-summary.json").exists() else {}
    sub = rd(HERE / "by-subassembly.csv")

    # ---- by sub-assembly
    groups = defaultdict(list)
    for r in sub:
        groups[r["subassembly"]].append(r)
    parts = ["# FT-1's bill of materials by sub-assembly", "",
             "Each line as its area wrote it, before identical parts are merged across sub-assemblies. Value is the "
             "quantity times the merged row's unit price (spares and pack rounding are in `bom-full.csv`).", ""]
    order = {s: i for i, s in enumerate(L.SUBASSEMBLIES)}
    for s in sorted(groups, key=lambda s: order.get(s, 99)):
        rs = [r for r in groups[s] if fnum(r["qty_FT-1"]) or fnum(r["qty_FT-0"]) or fnum(r["qty_FT-1V"])]
        if not rs:
            continue
        tot = sum(fnum(r["value_FT-1"]) for r in rs)
        parts += [f"## {s}", "", f"{len(rs)} lines, {usd(tot)} in FT-1.", ""]
        for r in rs:
            r["qty"] = f"{fnum(r['qty_FT-1']):g} {r['unit']}"
            for c in ("FT-0", "FT-1V"):
                r[f"q_{c}"] = f"{fnum(r[f'qty_{c}']):g}"
            r["v"] = usd(fnum(r["value_FT-1"])) if r["value_FT-1"] != "" else "unpriced"
            r["src"] = r["count_source"]
        parts.append(md_table(rs, ["parts_csv_id", "category", "description", "vendor", "part_number", "qty", "q_FT-0",
                                   "q_FT-1V", "v", "src", "bom_id"],
                              ["parts.csv", "category", "item", "vendor", "part number", "FT-1", "FT-0", "FT-1V",
                               "value FT-1", "count", "BOM row"]))
        parts.append("")
    (HERE / "by-subassembly.md").write_text("\n".join(parts) + "\n")

    # ---- cart by vendor
    cart = rd(HERE / "cart-by-vendor.csv")
    byv = defaultdict(list)
    for r in cart:
        byv[r["vendor"]].append(r)
    parts = ["# FT-1's order, by vendor", "",
             "Packs to order for one FT-1 (with its three beds), spares included. The shop route buys the raw stock "
             "and shop time; the outside route buys the made parts finished. Lines with no route are bought either way.",
             "", "| vendor | lines | FT-1 total |", "|---|---|---|"]
    vt = sorted(((v, sum(fnum(r["ext_FT-1"]) for r in rs), len(rs)) for v, rs in byv.items()), key=lambda x: -x[1])
    for v, t, n in vt:
        parts.append(f"| {v or '(vendor not chosen)'} | {n} | {usd(t)} |")
    parts.append("")
    for v, t, n in vt:
        rs = byv[v]
        for r in rs:
            r["pk"] = f"{r['packs_FT-1']} x {fnum(r['pack_qty']):g} {r['unit']}" if r["packs_FT-1"] else ""
            r["pu"] = usd(fnum(r["pack_usd"])) if r["pack_usd"] else "unpriced"
            r["ex"] = usd(fnum(r["ext_FT-1"])) if r["ext_FT-1"] else ""
            r["link"] = f"[link]({r['url']})" if r["url"] else ""
        parts += [f"## {v or '(vendor not chosen)'}: {usd(t)}", "",
                  md_table(rs, ["part_number", "description", "pk", "pu", "ex", "route", "bom_id", "link"],
                           ["part number", "item", "packs", "per pack", "total", "route", "BOM row", "page"]), ""]
    (HERE / "cart-by-vendor.md").write_text("\n".join(parts) + "\n")

    # ---- reconciliation
    parts = ["# Reconciliation with parts.csv", "",
             "Every parts.csv row with a quantity, matched to the BOM lines whose `parts_csv_id` names it. parts.csv "
             "prices are its unit low and high times its FT-1 quantity. BOM values include spares and pack rounding, "
             "shared among the lines of a merged row by quantity.", ""]
    for st, what in (("mapped", "Mapped: counted from the model"), ("not in model", "In the BOM but not drawn in the model"),
                     ("not in BOM", "Priced in parts.csv, not in the BOM"), ("BOM only", "In the BOM, not priced in parts.csv")):
        rs = [r for r in rec if r["status"] == st]
        if not rs:
            continue
        for r in rs:
            r["pc"] = f"{usd(fnum(r['pcsv_low_FT-1']))}-{usd(fnum(r['pcsv_high_FT-1']))}" if fnum(r["pcsv_high_FT-1"]) else "-"
            r["bs"] = usd(fnum(r["bom_shop_FT-1"]))
            r["bo"] = usd(fnum(r["bom_outside_FT-1"]))
            r["df"] = usd(fnum(r["diff_FT-1_vs_mid"])) if fnum(r["diff_FT-1_vs_mid"]) >= 0 else "-" + usd(-fnum(r["diff_FT-1_vs_mid"]))
        parts += [f"## {what} ({len(rs)})", "",
                  md_table(rs, ["parts_csv_id", "item", "pcsv_qty_FT-1", "pc", "bs", "bo", "df", "bom_lines", "model_lines"],
                           ["id", "parts.csv item", "qty", "parts.csv FT-1", "BOM shop", "BOM outside", "BOM - midpoint",
                            "lines", "from model"]), ""]
    (HERE / "reconcile.md").write_text("\n".join(parts) + "\n")

    # ---- holes
    hg = rd(OUT / "holes-geometric.csv")
    fg = rd(OUT / "fasteners-geometric.csv")
    made = lambda p: p.startswith("MK-") or p in ("B2", "B5", "B9", "B4", "H2c", "G10")  # noqa: E731
    parts = ["# Holes and fasteners that didn't match", "",
             "Two checks. The geometric one (`holes.py`) reads the assembled FT-1 model: every cylindrical hole "
             "against every screw, pin and rivet on the same axis. The semantic one (`lines/<area>-holes.csv`, one "
             "per area) reads fab/parts.py's hole tables, hole group by hole group, against the BOM's fastener lines.", "",
             "The empty holes in our made parts below are the same 183 that PR 477's every-step video found; "
             "[`gaps.md`](gaps.md) resolves them one by one ([`holes-resolved.csv`](holes-resolved.csv)): which take a "
             "screw the BOM counts, which take another part or gas, and which are open design questions.", "",
             "## Geometric check, FT-1 model", ""]
    if hs:
        parts += [f"- Holes found: {hs['holes']}. Fastened: {hs['holes_fastened']}. Filled by another part (a heater, a "
                  f"thermocouple, a tube, a rod): {hs['holes_filled_by_other_parts']}. Empty: {hs['holes_empty']}, of which "
                  f"{hs['holes_empty_in_made_parts']} are in our made parts and the rest in bought parts (spare "
                  "mounting holes in stages, the scan head, valves and brackets, which is normal).",
                  f"- Fasteners found: {hs['fasteners']}. In a hole: {hs['fasteners_in_a_hole']}. In a T-slot (80/20 T-nuts, "
                  f"no hole needed): {hs['fasteners_tslot']}. **With no hole: {hs['fasteners_no_hole']}.**", ""]
    agg = defaultdict(int)
    for r in hg:
        if r["status"] == "empty" and made(r["pid"]):
            agg[(r["pid"], r["part"][:80], r["dia"])] += 1
    rows = [{"pid": k[0], "part": k[1], "dia": k[2], "n": v} for k, v in sorted(agg.items())]
    parts += ["### Empty holes in made parts", "",
              "A made part's hole with nothing in it: a screw, heater or probe missing from the model, or a hole "
              "for something the model doesn't draw (gas distributor holes, tapped holes for later use). The semantic "
              "check below says which.", "", md_table(rows, ["pid", "part", "dia", "n"], ["id", "part", "Ø mm", "holes"]), ""]
    agg = defaultdict(int)
    for r in fg:
        if r["status"] == "no hole":
            agg[(r["pid"], r["part"][:90], r["dia"])] += 1
    rows = [{"pid": k[0], "part": k[1], "dia": k[2], "n": v} for k, v in sorted(agg.items())]
    parts += ["### Fasteners with no hole", "",
              "Mostly holes that are drilled at assembly and not drawn (the bench top, the cabinet's back panel, the "
              "bench legs), or vendor models drawn without their threaded ports.", "",
              md_table(rows, ["pid", "part", "dia", "n"], ["id", "fastener part", "shank Ø mm (est.)", "solids"]), ""]
    sem = []
    for p in sorted((HERE / "lines").glob("*-holes.csv")):
        for r in csv.DictReader(open(p)):
            r["area"] = p.name.replace("-holes.csv", "")
            sem.append(r)
    bad = [r for r in sem if (r.get("status") or "").strip() not in ("ok", "not a fastener hole")]
    parts += ["## Semantic check, fab hole tables against the BOM", "",
              f"{len(sem)} hole groups and fastener groups checked; {len(bad)} didn't match.", "",
              md_table(bad, ["area", "piece", "hid", "size", "n", "status", "callout", "note"],
                       ["area", "piece", "hole", "size", "n", "status", "callout", "note"]), ""]
    (HERE / "holes.md").write_text("\n".join(parts) + "\n")

    # ---- README
    readme(bom, summ, rec, recs, hs, sem, bad)


def stats(bom: list[dict]) -> dict:
    """Shares of FT-1's shop-route rows and value by count source and price source."""
    live = [r for r in bom if fnum(r["qty_FT-1"]) and not is_charge(r)]
    charges = [r for r in bom if fnum(r["qty_FT-1"]) and is_charge(r)]
    val = lambda rs: sum(fnum(r["ext_FT-1"]) for r in rs)  # noqa: E731
    cad = [r for r in live if r["count_source"] == "CAD"]
    mixed = [r for r in live if "CAD" in r["count_source"] and r["count_source"] != "CAD"]
    est_p = [r for r in live if r["price_source"].lower().startswith("estimate")]
    no_pn = [r for r in live if not r["part_number"].strip()]
    no_url = [r for r in live if not r["url"].strip()]
    cats = defaultdict(int)
    for r in no_pn:
        cats[r["category"]] += 1
    vend = defaultdict(float)
    for r in live:
        vend[r["vendor"] or "(vendor not chosen)"] += fnum(r["ext_FT-1"])
    est = [r for r in live if r not in cad and r not in mixed]
    return {"rows": len(live), "value": val(live), "charges_value": val(charges), "cad_rows": len(cad), "cad_value": val(cad), "mixed_rows": len(mixed),
            "mixed_value": val(mixed), "est_value": val(est),
            "est_count_rows": len(live) - len(cad) - len(mixed), "est_price_rows": len(est_p), "est_price_value": val(est_p),
            "no_pn_rows": len(no_pn), "no_pn_value": val(no_pn), "no_url_rows": len(no_url),
            "no_pn_cats": sorted(cats.items(), key=lambda x: -x[1]), "vendors": sorted(vend.items(), key=lambda x: -x[1])}


def readme(bom, summ, rec, recs, hs, sem, bad) -> None:
    f1, f0, fv = summ["FT-1"], summ["FT-0"], summ["FT-1V"]
    t = summ["totals"]
    pc = summ["parts_csv"]
    st = stats(bom)
    reads = rd(HERE / "reads.csv")
    rstat = defaultdict(lambda: [0, 0])
    for r in reads:
        rstat[r["vendor"]][0] += 1
        rstat[r["vendor"]][1] += r["status"] == "ok" and (any(r.get(k) for k in ("each_usd", "pack_usd", "bulk_usd"))
                                                          or "$" in (r.get("price_lines") or ""))
    blocked = sorted({r["vendor"] for r in reads if r["status"].startswith("blocked")})
    o1 = f1["outside"]
    os_ = json.loads((OUT / "orders-summary.json").read_text()) if (OUT / "orders-summary.json").exists() else {}
    gs = json.loads((OUT / "gaps-summary.json").read_text()) if (OUT / "gaps-summary.json").exists() else {}
    L_ = [
        "# FT-1's full bill of materials, down to the screw",
        "",
        *cap_lines(),
        f"**FT-1, with all three of its beds: {f1['unique_parts']} unique orderable parts, {f1['pieces']:,} pieces "
        f"({f1['pieces_with_spares']:,} with spares) and {f1['length_rows']} parts bought by length. They cost "
        f"{usd(t['FT-1']['shop'], False)} if the lab makes the made parts (the shop route, as parts.csv prices it), or "
        f"{usd(t['FT-1']['outside'], False)} if they are ordered finished (the outside route). parts.csv gives "
        f"{usd(pc['FT-1']['low'], False)}-{usd(pc['FT-1']['high'], False)} for FT-1.**" + (
            f" PR 466's shop plan mixes the two piece by piece ({os_['made_here']} made pieces made here, "
            f"{os_['bought_outside']} bought outside): **{usd(os_['total_usd'], False)}** as "
            "[`order-rows.md`](order-rows.md) lists it, grouped by when each order goes in." if os_ else ""),
        "",
        "| | FT-1 | FT-0 | FT-1V |",
        "|---|---|---|---|",
        f"| unique orderable parts | {f1['unique_parts']} | {f0['unique_parts']} | {fv['unique_parts']} |",
        f"| pieces (parts sold by the piece, pair or set) | {f1['pieces']:,} | {f0['pieces']:,} | {fv['pieces']:,} |",
        f"| pieces with spares | {f1['pieces_with_spares']:,} | {f0['pieces_with_spares']:,} | {fv['pieces_with_spares']:,} |",
        f"| parts bought by length (extrusion, tube, wire, stock) | {f1['length_rows']} | {f0['length_rows']} | {fv['length_rows']} |",
        f"| services and charges (shop time, outside EDM, 80/20 cuts and taps) | {f1['services']} | {f0['services']} | {fv['services']} |",
        f"| **cost, shop route** | **{usd(t['FT-1']['shop'])}** | {usd(t['FT-0']['shop'])} | {usd(t['FT-1V']['shop'])} |",
        f"| cost, outside route | {usd(t['FT-1']['outside'])} | {usd(t['FT-0']['outside'])} | {usd(t['FT-1V']['outside'])} |",
        *([f"| cost, the shop plan's mix ([`order-rows.md`](order-rows.md)) | {usd(os_['total_usd'])} | | |"] if os_ else []),
        f"| parts.csv, low-high | {usd(pc['FT-1']['low'])}-{usd(pc['FT-1']['high'])} | {usd(pc['FT-0']['low'])}-{usd(pc['FT-0']['high'])} | "
        f"{usd(pc['FT-1V']['low'])}-{usd(pc['FT-1V']['high'])} |",
        "",
        f"On the outside route FT-1 has {o1['unique_parts']} unique parts and {o1['pieces']:,} pieces: the raw stock and shop "
        "time drop out, and the made parts come in as ordered pieces. Costs include spares (10 %, at least 2, on small "
        "hardware) and whole packs, but not tax or shipping. Prices over $1,000 are rounded to the nearest $500 in prose; "
        "the tables give exact sums.",
        "",
        f"Built for [the request on PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294#issuecomment-7786691386) "
        "and [its follow-up on PR 473](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/473), on the model as of "
        "this branch's base (`claude/desktop-lpbf-fast-track`, merged in on 2026-12-17 with PR 466's shop plan and order list "
        "and PR 477's every-step video).",
        "",
        "## The 10 parts with the most pieces (FT-1)",
        "",
        "| | part | vendor and part number | pieces |",
        "|---|---|---|---|",
    ]
    for i, r in enumerate(summ["top10_FT-1"], 1):
        L_.append(f"| {i} | {r['description'][:90]} | {r['vendor']} {r['part_number']} | {fnum(r['qty']):,.0f} |")
    L_ += [
        "",
        "## Files",
        "",
        "| file | what |",
        "|---|---|",
        "| [`bom-full.csv`](bom-full.csv) | one row per unique orderable part: vendor, exact part number and link, quantity in FT-1, FT-0 "
        "and FT-1V, spares, packs, unit and extended price, sub-assembly, whether the count came from the CAD, and the "
        "outside route's quantity and cost |",
        "| [`by-subassembly.md`](by-subassembly.md) ([csv](by-subassembly.csv)) | every line by sub-assembly, before identical "
        "parts are merged |",
        "| [`cart-by-vendor.md`](cart-by-vendor.md) ([csv](cart-by-vendor.csv)) | what to order from each vendor, in packs |",
        "| [`reconcile.md`](reconcile.md) ([csv](reconcile.csv)) | parts.csv, row by row and kit by kit, against the lines that "
        "replace it |",
        "| [`order-rows.md`](order-rows.md) ([csv](order-rows.csv)) | the order rows: every row to order for one FT-1 as PR "
        "466's shop plan routes the made pieces, with the order list's group (now, soon, wait), route and dates |",
        "| [`holes.md`](holes.md) | holes with no fastener and fasteners with no hole |",
        "| [`gaps.md`](gaps.md) | the every-step video's 183 empty holes, hole by hole ([`holes-resolved.csv`](holes-resolved.csv)), "
        "its chapter 3 gaps ([`gaps-ch3.csv`](gaps-ch3.csv)), and every screw by thread size for the torque table |",
        "| [`out/recount.md`](out/recount.md) | an independent recount of 94 sampled rows from the raw model tables, and what "
        "was done with each finding |",
        "| [`lines/`](lines/) | the source: one file a work area, one row a line, with how it was counted and priced; "
        "`<area>-holes.csv` checks each made piece's hole table against the lines |",
        "| [`reads.csv`](reads.csv) | every vendor page read for this, with the time and what it showed |",
        "| [`out/`](out/) | the collector's tables (every model part, solid, cable and fab hole), the inventory by area, "
        "the line audit and the geometric hole check |",
        "",
        "## How it was counted",
        "",
        "1. **The model, in every state.** `collect.py` builds the fast-track CadQuery model (`cad/ft_model.py`) as S1, S2, "
        "FT-0, FT-1 with each of its three beds (T3, Ø40, Ø25) and FT-1V, and records every part (754 distinct names), "
        "every solid's oriented box, the cable table (`cad/ft_electrical.py`) and fab/parts.py's 79 made pieces with their "
        "hole tables. `sizes.py` sizes the solids of the rest.",
        "2. **Configurations.** `model.py`: FT-1 is S1 + S2 + FT-1 with all three beds (FT-1 orders all three, as parts.csv "
        "does: 15 heaters); FT-0 is S1 + S2 + FT-0; FT-1V is S1 + FT-1V plus S2's beam dump. A part in several builds counts "
        "once, at its largest count. FT-1 doesn't order FT-0's own parts (its flowmeter regulator, H2's LRS-350 supply, "
        "the spreader bar), matching parts.csv's FT1 column.",
        "3. **Lines.** Seven areas (frame and bench; enclosure and optics; bed and recoater; gas and water; electrical; "
        "monitoring and safety; raw stock and services) each wrote `lines/<area>.csv`. A line counts from the model by "
        "naming model parts and a count per part (its solids, its summed cut length, or a number read off the part's "
        "name), from fab/parts.py's piece table, from the cable table, or is a fixed count with its reasoning. "
        "`check.py` checks every line and that **every model part is claimed** by a line: either one that orders it or "
        "one that says what it comes with (a supply's case and screws come with the supply; made parts come from stock).",
        f"4. **Merge.** `bom_full.py` merges identical parts across areas by vendor and part number. Of FT-1's "
        f"{st['rows']} parts, {st['cad_rows']} are counted from the CAD entirely, {st['mixed_rows']} partly, and "
        f"{st['est_count_rows']} are estimates: safety items, consumables and undrawn hardware, with the reasoning in "
        "`count_basis`.",
        "5. **Spares and packs.** Small hardware (screws, nuts, washers, T-nuts, inserts, pins, standoffs, rivets, seals, "
        "terminals, ferrules, ties, anchors) gets 10 % spares, at least 2. Packs are the cheaper of the vendor's two ways "
        "to buy (each or bag, length or spool) that covers the quantity and the spares.",
        "6. **Checked twice.** `holes.py` and the hole tables in `lines/*-holes.csv` check every hole against a fastener "
        "(below), `gaps.py` resolves the every-step video's empty holes one by one, and a second, independent count of 94 "
        "sampled rows from the raw tables agreed on 87; the other 7 were fixed or explained (`out/recount.md`).",
        "7. **Decisions since the model.** The order list's 2026-12-16 call to cool the laser from the building's chilled "
        "water replaces the chiller (L10) with the cooling loop's 34 bought lines (L10w, `cooling/parts-loop.csv`), "
        "counted as estimates because the model doesn't draw them.",
        "",
        "## Counted from the model, and estimated",
        "",
        f"| FT-1 parts | rows | cost |",
        "|---|---|---|",
        f"| counted from the CAD entirely | {st['cad_rows']} | {usd(st['cad_value'])} |",
        f"| partly from the CAD (a drawn count plus undrawn extras) | {st['mixed_rows']} | {usd(st['mixed_value'])} |",
        f"| estimated (safety items, consumables, undrawn hardware, the cooling loop) | {st['est_count_rows']} | "
        f"{usd(st['est_value'])} |",
        f"| services and charges (shop time, EDM, 80/20 cuts and taps) | | {usd(st['charges_value'])} |",
        "",
        "Every estimated line says how it was counted in `count_basis`. Of the 183 empty holes the every-step video "
        "found in our made parts, the screws for 110 are counted (most from fab's hole tables, since the model doesn't "
        "draw them); the other 73 take no screw or are flagged ([`gaps.md`](gaps.md)).",
        "",
        "## Part numbers and prices",
        "",
        "Part numbers and prices come from the repo first (parts.csv and its notes, `cad/fasteners.py`, "
        "`mcmaster-parts.csv`, `electrical-bom.csv`, the audit and live-read files, each with its read date), then from "
        f"{len(reads)} vendor pages read through the lab Pi's browser on 2026-12-16 and 2026-12-17 (`vendor_read.py`, logged in "
        "[`reads.csv`](reads.csv)):",
        "",
        "| site | pages read | with a price |",
        "|---|---|---|",
    ]
    for v, (n, ok) in sorted(rstat.items(), key=lambda x: -x[1][0]):
        L_.append(f"| {v or '(refused: not on the allowed list)'} | {n} | {ok} |")
    L_ += [
        "",
        f"- **Blocked:** {', '.join(blocked) if blocked else 'none'} answered the rig with a block page or a bot check. "
        "Each was recorded once and not retried. **McMaster-Carr** was blocked from the first read, so new McMaster part "
        "numbers could not be priced; McMaster parts the repo had already read keep those prices and dates. New "
        "screws, nuts and washers come from **Bolt Depot**, whose product pages carry exact product numbers and each, bag "
        "and bulk prices.",
        f"- **Gaps:** {st['est_price_rows']} of FT-1's {st['rows']} parts carry an estimated price "
        f"({usd(st['est_price_value'], False)} of the {usd(st['value'], False)} spent on parts; shop time, services and "
        f"charges are the other {usd(st['charges_value'], False)}); {st['no_pn_rows']} have no exact part number "
        f"yet ({usd(st['no_pn_value'], False)}: " + ", ".join(f"{n} {c}" for c, n in st["no_pn_cats"][:6]) + "), and "
        f"{st['no_url_rows']} have no link. Each says why in `notes`. Made parts carry their piece ID (and Xometry quote "
        "number, where there is one) as the part number, and link to their drawing in `fab/drawings/`.",
        "",
        "## Reconciliation with parts.csv",
        "",
    ]
    mapped = [r for r in rec if r["status"] == "mapped"]
    notm = [r for r in rec if r["status"] == "not in model"]
    nob = [r for r in rec if r["status"] == "not in BOM"]
    L_ += [
        f"Every parts.csv row with a quantity maps to the BOM lines that replace it ([`reconcile.md`](reconcile.md)): "
        f"{len(mapped)} rows map to lines counted from the model; {len(notm)} map only to fixed lines, because the model "
        f"doesn't draw them (safety items, shop time, the glovebox, the cooling loop); {len(nob)} {'maps' if len(nob) == 1 else 'map'} to nothing.",
        "",
        "| | parts.csv FT-1 | BOM FT-1, shop route | BOM FT-1, outside route |",
        "|---|---|---|---|",
        f"| total | {usd(pc['FT-1']['low'])}-{usd(pc['FT-1']['high'])} | {usd(t['FT-1']['shop'])} | {usd(t['FT-1']['outside'])} |",
        "",
        "Largest differences against parts.csv's midpoint (FT-1, shop route):",
        "",
        "| id | parts.csv item | parts.csv | BOM | BOM - midpoint |",
        "|---|---|---|---|---|",
    ]
    big = sorted((r for r in rec if r["status"] != "BOM only"), key=lambda r: -abs(fnum(r["diff_FT-1_vs_mid"])))[:12]
    for r in big:
        d = fnum(r["diff_FT-1_vs_mid"])
        L_.append(f"| {r['parts_csv_id']} | {r['item'][:70]} | {usd(fnum(r['pcsv_low_FT-1']))}-{usd(fnum(r['pcsv_high_FT-1']))} | "
                  f"{usd(fnum(r['bom_shop_FT-1']))} | {'+' if d >= 0 else '-'}{usd(abs(d))} |")
    L_ += ["", "**Priced in parts.csv, not in the BOM:** " + (", ".join(f"{r['parts_csv_id']} ({r['item'][:80]})" for r in nob) or "none") + ".", ""]
    only = [r for r in rec if r["status"] == "BOM only"]
    L_ += ["**In the BOM, not priced in parts.csv:** " + ("; ".join(f"{r['parts_csv_id']}: {usd(fnum(r['bom_shop_FT-1']))} shop route, "
                                                                     f"{usd(fnum(r['bom_outside_FT-1']))} outside route" for r in only) or "none") + ".", ""]
    if os_:
        bs, bg = os_["by_section"], os_["by_group"]
        L_ += [
            "## The order rows",
            "",
            f"[`order-rows.md`](order-rows.md) ([csv](order-rows.csv), `orders.py`) lists the {os_['rows']} rows to order "
            "for one FT-1, following PR 466's shop plan: of FT-1's "
            f"{os_['made_pieces_FT-1']} made pieces, {os_['made_here']} are made here and {os_['bought_outside']} are "
            "bought outside. Each row takes the order list's group (now, soon or wait), route and approve-by date from its "
            "parts.csv row (`../shop/out/order-now.csv`); a made piece's own hardware goes with the stock kit F1 (F1t "
            "for the T3 bed), as `reconcile.py` maps it.",
            "",
            "| section | rows | cost |",
            "|---|---|---|",
            *[f"| {k} | {v['rows']} | {usd(v['usd'])} |" for k, v in bs.items()],
            f"| **total** | **{os_['rows']}** | **{usd(os_['total_usd'])}** |",
            "",
            "| order list group | rows | cost |",
            "|---|---|---|",
            *[f"| {k} | {v['rows']} | {usd(v['usd'])} |" for k, v in bg.items() if v["rows"]],
            "",
            f"Shop time follows the plan's hours ({os_['hours_here']} h for the pieces made here, {os_['hours_bench_on_bought']} h "
            f"of bench work on the bought ones, at $65/h) instead of parts.csv's F2b + F2d ({usd(os_['bom_shop_time_usd'])}), "
            "which assume every piece is made here. Stock rows that only serve pieces bought outside drop out.",
            "",
        ]
    if hs:
        L_ += [
            "## Holes and fasteners",
            "",
            f"[`holes.md`](holes.md) has both checks. In the assembled FT-1 model (`holes.py`): {hs['holes']:,} holes, of which "
            f"{hs['holes_fastened']} hold a fastener, {hs['holes_filled_by_other_parts']} hold another part (a heater, a "
            f"thermocouple, a tube) and {hs['holes_empty']} are empty ({hs['holes_empty_in_made_parts']} of them in our made "
            f"parts); {hs['fasteners']} fasteners, of which {hs['fasteners_in_a_hole']} sit in a hole, {hs['fasteners_tslot']} in "
            f"a T-slot and {hs['fasteners_no_hole']} in no hole. Against the made pieces' hole tables (`lines/*-holes.csv`): "
            f"{len(sem)} hole and fastener groups, of which {len(bad)} don't match.",
            "",
        ]
    L_ += done_lists(summ, st, os_, gs, rec)
    (HERE / "README.md").write_text("\n".join(L_) + "\n" + (HERE / "README.tail.md").read_text()
                                     if (HERE / "README.tail.md").exists() else "\n".join(L_) + "\n")
    print("\n".join(L_[:20]))


def done_lists(summ, st, os_, gs, rec) -> list[str]:
    """The request's two closing lists, with this run's numbers."""
    f1 = summ["FT-1"]
    audit = rd(OUT / "line-audit.csv")
    lines_n = len(audit)
    claimed = sum(1 for _ in rd(OUT / "model-parts.csv")) if (OUT / "model-parts.csv").exists() else 0
    p2 = rd(OUT / "pass2-proposals.csv") if (OUT / "pass2-proposals.csv").exists() else []
    p2c = defaultdict(int)
    for r in p2:
        p2c[r["confidence"]] += 1
    folded = sum(("Pass 2 (2026-12-17), read" in r.get("notes", "") or "Pass 2 (2026-12-17), substitute" in r.get("notes", ""))
                 for f in sorted((HERE / "lines").glob("*.csv")) if not f.name.endswith("-holes.csv")
                 for r in csv.DictReader(open(f, newline="")))
    subs = sum("[substitute:" in r.get("description", "")
               for f in sorted((HERE / "lines").glob("*.csv")) if not f.name.endswith("-holes.csv")
               for r in csv.DictReader(open(f, newline="")))
    skipped = sum("Pass 2 (2026-12-17): " in r.get("notes", "")
                  for f in sorted((HERE / "lines").glob("*.csv")) if not f.name.endswith("-holes.csv")
                  for r in csv.DictReader(open(f, newline="")))
    nob = [r["parts_csv_id"] for r in rec if r["status"] == "not in BOM"]
    # packs ten or more times the need (with spares), each over $20: where the order can be trimmed
    bom = rd(HERE / "bom-full.csv")
    big = []
    for r in bom:
        q, sp, pq, pk, ext = (fnum(r[k]) for k in ("qty_FT-1", "spares_FT-1", "pack_qty", "packs_FT-1", "ext_FT-1"))
        if q > 0 and pq > 0 and pk * pq >= 10 * (q + sp) and ext >= 20:
            big.append(r)
    big_usd = sum(fnum(r["ext_FT-1"]) for r in big)
    wire = [r for r in big if r["part_number"].startswith("MTW")]
    wire_m = sum(fnum(r["qty_FT-1"]) for r in wire)
    fast = [r for r in big if r["vendor"] == "Fastenal"]
    bo = [r for r in bom if fnum(r["qty_FT-1"]) > 0 and "backorder" in (r["notes"] + r["price_source"]).lower()]
    out = [
        "## Done",
        "",
        f"- **Every instance counted from the model.** The fast-track model built in all seven states; every one of its "
        f"parts is claimed by one of the {lines_n} lines (`check.py`: 0 errors, 0 unclaimed). Where the model doesn't draw a "
        "screw, its made piece's hole table counts it.",
        f"- **One row per unique orderable part, with its quantity:** [`bom-full.csv`](bom-full.csv), {f1['unique_parts']} "
        f"for FT-1 ({f1['pieces']:,} pieces, {f1['pieces_with_spares']:,} with spares), with FT-0 and FT-1V as columns, "
        "the spares, packs and prices, the sub-assembly, and whether the count came from the CAD.",
        "- **The cross-check against parts.csv's kits:** [`reconcile.md`](reconcile.md). Every kit row maps to the rows "
        "that replace it, with the cost difference" + (f"; only {', '.join(nob)} maps to nothing" if nob else "") + ".",
    ]
    if os_:
        out.append(f"- **The order rows:** [`order-rows.md`](order-rows.md), {os_['rows']} rows following PR 466's shop plan "
                   "and order list, checked against the order list's 100 rows.")
    if gs:
        out.append(f"- **The every-step video's gaps (PR 477, chapter 3):** all {gs['empty_made_part_holes']} empty holes "
                   f"resolved one by one, and its {gs['ch3_banners']} gaps answered ([`gaps.md`](gaps.md)). 4 screws were "
                   "lengthened (MK-15c's M6 x 40) and 2 added with standoffs (MK-22a); the snug joints get a table of all "
                   f"{gs['screws_FT-1']} screws by thread size.")
    out += [
        "- **An independent recount** of 94 sampled rows agreed on 87; the rest were fixed or explained "
        "([`out/recount.md`](out/recount.md)).",
        f"- **A second pass on vendor pages** through the lab Pi (read-only, logged in [`reads.csv`](reads.csv)): "
        f"{p2c.get('exact', 0)} exact parts and {p2c.get('substitute', 0)} substitutes found for the "
        f"{len(p2)} rows that still lacked a part number or link, folded into {folded} lines ({subs} marked "
        f"`[substitute: ...]` in their description). {skipped} finds were not taken (a wrong size, rating or range, or "
        "a pack far past the need), and their lines keep the estimate with the reason in `notes`.",
        "- **The base merged in** (shop plan, order list, every-step video), with the order list's choice to cool the "
        "laser from the building's water: the cooling loop's 34 bought lines replace the chiller. Merged again after "
        "the feed-piston study (PR 474) landed; nothing in it feeds the BOM.",
        "- **Repeatable:** every output comes out the same on every run (`orders.py` used to break ties between "
        "order-list rows in set order, which changes from run to run).",
        "",
        "## Not done",
        "",
        f"- **Part numbers:** {st['no_pn_rows']} of FT-1's parts still have no exact part number "
        f"({usd(st['no_pn_value'], False)}) and {st['no_url_rows']} no link; {st['est_price_rows']} carry an estimated "
        f"price ({usd(st['est_price_value'], False)}). McMaster-Carr, Digi-Key, Mouser, Galco and Newark block the lab "
        "Pi's browser, so their parts keep the prices the repo already had, and new ones from them went to Bolt Depot, "
        "AutomationDirect or MSC where those sell the same part.",
        "- **Torque values** for the joints the video shows as snug: [`gaps.md`](gaps.md) has every screw by thread size "
        "and where torque matters most, but no values are set.",
        "- **Design questions flagged, not changed in the CAD:** MK-22a's 4 cage-rod holes; MK-04 hole D's set screw stops "
        "short of the rod; the B5 plate lacks 2 M6 taps and the B9 plate its taps; the reel disc's DXF lacks its holes; "
        "the cube-to-plate joint; banjo-bolt access; the E7 fan bracket's feet on the argon-tight wall; MK-10c/d's M3 "
        "taps against the interlock switch's M4 screws; and MK-01 hole F, drawn for #10 studs where the model has "
        "3/8-16.",
        "- **Substitutes to confirm before ordering:** a cup-point set screw for MK-25's dog point, 20 AWG ferrules on the "
        "22 AWG signal wires, Bimed glands for Hummel's, and AutomationDirect's control cables (conductor counts include "
        "the ground). From the last batch: inch-size bonded washers (1/4 in. and #10) for the M6 and M5 seals, an M4 x 10 "
        "dowel for the T3 plate's 4 x 8 (shorten it 2 mm), an M2 x 4 button head for the cord clamp's x 3, GC Valves "
        "solenoids for ASCO's 8262G022 (check Cv and the analyzer valve's seat leakage), commercial loop clamps for the "
        "AS21919 ones, and a Cat6a overall-foil cable for the S/FTP one. Each says what differs in its description.",
        f"- **Packs much bigger than the need:** {len(big)} rows buy ten times what FT-1 uses or more, "
        f"{usd(big_usd, False)} in all. The largest are {len(wire)} AutomationDirect MTW spools (500 ft, the shortest "
        f"it sells) for {wire_m:.0f} m of cabinet wire ({usd(sum(fnum(r['ext_FT-1']) for r in wire), False)}), "
        f"{len(fast)} Fastenal packages of 10 to 200 for 1 to 6 pieces, a $128 bag of 100 stainless ties for 2, and a "
        "12-bottle case of alcohol for 1. Check the lab's stock or buy these short elsewhere before ordering.",
        "- **Backordered when read:** " + "; ".join(f"{re.split(r',| [(]', r['description'])[0].strip()}: "
                                                   f"{r['vendor']} {r['part_number']}" for r in bo)
        + ". Check them against the order list's need-by dates before ordering.",
        "- **Not drawn, so estimated:** the cooling loop, the safety items, consumables, and the screws counted from the "
        "hole tables. Each line's `count_basis` says how.",
        "- **Order list gaps:** the build consumables (anti-seize, wipes, thread locker, Kapton tape, alcohol, lens tissue, "
        "filament, tapping fluid) aren't on the order list; FT-0's own rows there aren't in FT-1's order rows.",
        "",
    ]
    return out


if __name__ == "__main__":
    main()
