"""Write README.md and the markdown views (by-subassembly.md, cart-by-vendor.md, reconcile.md,
holes.md) from bom_full.py's, reconcile.py's and holes.py's outputs.

    python report.py
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict

import lines as L
import model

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
            r["v"] = usd(fnum(r["value_FT-1"])) if r["value_FT-1"] != "" else "unpriced"
            r["src"] = r["count_source"]
        parts.append(md_table(rs, ["parts_csv_id", "category", "description", "vendor", "part_number", "qty", "qty_FT-0",
                                   "qty_FT-1V", "v", "src", "bom_id"],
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
    f1, f0, fv = summ["FT-1"], summ["FT-0"], summ["FT-1V"]
    t = summ["totals"]
    pc = summ["parts_csv"]
    head = [
        "# FT-1's full bill of materials, down to the screw",
        "",
        f"**FT-1 (with its three beds): {f1['unique_parts']} unique orderable parts, {f1['pieces']:,} pieces "
        f"({f1['pieces_with_spares']:,} with spares), {usd(t['FT-1']['shop'], False)} if the lab makes the made parts "
        f"(shop route) or {usd(t['FT-1']['outside'], False)} if they are ordered finished (outside route), against "
        f"parts.csv's {usd(pc['FT-1']['low'], False)}-{usd(pc['FT-1']['high'], False)} for FT-1.**",
        "",
        "| | FT-1 | FT-0 | FT-1V |",
        "|---|---|---|---|",
        f"| unique orderable parts | {f1['unique_parts']} | {f0['unique_parts']} | {fv['unique_parts']} |",
        f"| pieces (parts counted in each, pair or set) | {f1['pieces']:,} | {f0['pieces']:,} | {fv['pieces']:,} |",
        f"| pieces with spares | {f1['pieces_with_spares']:,} | {f0['pieces_with_spares']:,} | {fv['pieces_with_spares']:,} |",
        f"| parts bought by length (extrusion, tube, wire) | {f1['length_rows']} | {f0['length_rows']} | {fv['length_rows']} |",
        f"| cost, shop route | {usd(t['FT-1']['shop'])} | {usd(t['FT-0']['shop'])} | {usd(t['FT-1V']['shop'])} |",
        f"| cost, outside route | {usd(t['FT-1']['outside'])} | {usd(t['FT-0']['outside'])} | {usd(t['FT-1V']['outside'])} |",
        f"| parts.csv, low-high | {usd(pc['FT-1']['low'])}-{usd(pc['FT-1']['high'])} | {usd(pc['FT-0']['low'])}-{usd(pc['FT-0']['high'])} | "
        f"{usd(pc['FT-1V']['low'])}-{usd(pc['FT-1V']['high'])} |",
        f"| rows with no price yet | {t['FT-1']['unpriced_rows']} | {t['FT-0']['unpriced_rows']} | {t['FT-1V']['unpriced_rows']} |",
        "",
        "Built for [the request on PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294). "
        "Prices over $1,000 are rounded to the nearest $500 in prose; the tables give exact sums.",
        "",
        "## The 10 parts with the most pieces (FT-1)",
        "",
    ]
    for i, r in enumerate(summ["top10_FT-1"], 1):
        head.append(f"{i}. {r['description']} ({r['vendor']} {r['part_number']}): {fnum(r['qty']):,.0f}")
    head.append("")
    (HERE / "README.head.md").write_text("\n".join(head) + "\n")
    print("\n".join(head))


if __name__ == "__main__":
    main()
