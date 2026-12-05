"""Bills of materials for B' (the build: turned adapter + welded pot), for repairing AMAZEMET's stock glass cup, and
for A (interim), from the public catalogue lookups in vendor-lookups.csv. Writes ../BOM.md, bom_Bprime.csv,
bom_repair.csv, bom_A.csv and parts_links.csv (the parts panels in cad/howto_anim.py).

    python bom/make_bom.py

The lines themselves are in bom_lines.py. Lookups: 2026-11-27 (PR #302) and 2026-12-05, every page fetched
through a lab Raspberry Pi's network (an SSH SOCKS tunnel), because McMaster-Carr and some other vendors block
datacenter addresses. Where a part was looked up more than once, the newest lookup is used. Prices are one unit as
listed, before shipping, tax and cut fees. Nothing was ordered or quoted and no vendor account was used.
B (PR #302's welded upper part: KF stub + 3x2 reducer) is no longer offered: with the 240 mm Gage measured under
the cone (2026-12-04) its pot is too shallow for an 816 g charge. Its two parts are listed at the end for reference.
"""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bom_lines import (A_LINES, B_OLD_LINES, BP_LINES, BP_NOTE, REPAIR_FALLBACK, REPAIR_LINES,  # noqa: E402
                       REPAIR_NOTE)

ROWS = list(csv.DictReader(open(HERE / "vendor-lookups.csv")))


def lookup(vendor, pn):
    """The lookup whose vendor starts with `vendor` and whose part number is `pn` (or else contains it), newest
    first."""
    hits = [r for r in ROWS if r["vendor"].lower().startswith(vendor.lower()) and pn in r["part_number"]]
    exact = [r for r in hits if r["part_number"].strip() == pn]
    hits = exact or hits
    return max(hits, key=lambda r: r.get("fetched_utc", "")) if hits else None


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def cents(x):
    """Round half up to the cent, so each line shows what it adds to the total."""
    return int(x * 100 + 0.5 + 1e-9) / 100


def short_vendor(v):
    return v.split()[0].split("-")[0].rstrip(",") if v else ""


def sources(priced):
    """'Brewers TC30F12 + McMaster 4464K642, 54225K216': part numbers grouped by vendor, in order."""
    by = {}
    for r in priced:
        by.setdefault(short_vendor(r["vendor"]), []).append(r["part_number"])
    return " + ".join(f"{v} {', '.join(pns)}" for v, pns in by.items())


def expand(lines):
    """-> (table rows: a header row per multi-part line, then one per component; panel rows: one per line; total)."""
    rows, panel, total = [], [], 0.0
    for lid, short, what, comps in lines:
        line_rows, ext_line, priced = [], 0.0, []
        for i, c in enumerate(comps):
            sub = lid if len(comps) == 1 else f"{lid}.{i + 1}"
            if isinstance(c, str):
                line_rows.append(dict(line=sub, item=what if len(comps) == 1 else c,
                                      vendor=c if len(comps) == 1 else "", part_number="", qty="", unit_usd="",
                                      ext_usd="", stock="", url="", fetched=""))
                continue
            vendor, pn, qty, factor, note = (list(c) + [""])[:5]
            r = lookup(vendor, pn)
            if r is None:
                raise SystemExit(f"{lid}: no lookup for {vendor} {pn}")
            p = num(r["price_usd"])
            ext = None if p is None else cents(p * qty * factor)
            ext_line += ext or 0.0
            line_rows.append(dict(line=sub, item=what if len(comps) == 1 else (note or r["item"]), vendor=r["vendor"],
                                  part_number=pn, qty=qty, unit_usd="" if p is None else f"{cents(p * factor):.2f}",
                                  ext_usd="" if ext is None else f"{ext:.2f}", stock=r["stock_or_lead_time"],
                                  url=r["url"], fetched=r["fetched_utc"]))
            if ext is not None:
                priced.append(line_rows[-1])
        if len(comps) > 1:
            rows.append(dict(line=lid, item=f"**{what}**", vendor="", part_number="", qty="", unit_usd="",
                             ext_usd=f"{ext_line:.2f}" if priced else "", stock="", url="", fetched=""))
        rows += line_rows
        total += ext_line
        first = line_rows[0]
        single = len(comps) == 1 and not isinstance(comps[0], str)
        unpriced = next((c for c in comps if isinstance(c, str)), "not priced")
        panel.append(dict(
            line=lid, item=short,
            vendor=first["vendor"] if single else sources(priced),
            part_number=first["part_number"] if single else "",
            qty=comps[0][2] if single else "",
            unit_usd=first["unit_usd"] if single else "",
            ext_usd=f"{ext_line:.2f}" if priced else "",
            url=priced[0]["url"] if priced else "",
            status="" if priced else unpriced.split(" (")[0][:24],
            note=""))
    return rows, panel, total


def md_rows(rows):
    out = []
    for r in rows:
        pn = f"[{r['part_number']}]({r['url']})" if r["url"] and r["part_number"] else r["part_number"]
        out.append(f"| {r['line']} | {r['item']} | {r['vendor']} | {pn} | {r['qty']} | {r['unit_usd']} | "
                   f"{r['ext_usd']} | {r['stock'][:40]} | {r['fetched'][:10]} |")
    return out


HEADER = ["| Line | Item | Vendor | Part no. | Qty | Unit (USD) | Ext. (USD) | Stock / lead | Checked |",
          "|---|---|---|---|---:|---:|---:|---|---|"]


def write_csv(name, rows):
    with open(HERE / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    tbp, pbp, totbp = expand(BP_LINES)
    trep, prep, totrep = expand(REPAIR_LINES)
    tfb, _, _ = expand(REPAIR_FALLBACK)
    ta, _, tota = expand(A_LINES)
    tbo, _, totbo = expand(B_OLD_LINES)
    write_csv("bom_Bprime.csv", tbp)
    write_csv("bom_repair.csv", trep + tfb)
    write_csv("bom_A.csv", ta)
    with open(HERE / "parts_links.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["line", "list", "item", "vendor", "part_number", "qty", "unit_usd",
                                          "ext_usd", "url", "status", "note"])
        w.writeheader()
        for lst, rows in (("make", pbp), ("repair", prep)):
            for r in rows:
                w.writerow(dict(r, list=lst))
    md = ["# Bills of materials\n",
          "Public catalogue prices, one unit as listed, before shipping, tax and cut fees; the Checked column gives "
          "the date each price was read. The 2026-12-05 lookups went through a lab Raspberry Pi's network, because "
          "McMaster-Carr and some other vendors block datacenter addresses. Generated by `bom/make_bom.py` (lines in "
          "`bom/bom_lines.py`) from `bom/vendor-lookups.csv`; alternatives, stock levels and the KF over-pressure "
          "ratings are in `bom/README.md`. Nothing was ordered or quoted.\n",
          "Animations of both, with these parts and prices beside each step: "
          "[`cad/img/make_bprime.gif`](cad/img/make_bprime.gif) and "
          "[`cad/img/repair_stock.gif`](cad/img/repair_stock.gif).\n",
          f"## B': turned adapter + welded pot (the build), ${totbp:,.2f}\n", BP_NOTE + "\n"]
    md += HEADER + md_rows(tbp)
    md += [f"| | **Total** | | | | | **{totbp:,.2f}** | | |\n",
           f"## Repairing the stock glass cup: ${totrep:,.2f} in generic parts\n", REPAIR_NOTE + "\n"]
    md += HEADER + md_rows(trep)
    md += [f"| | **Total, generic parts** | | | | | **{totrep:,.2f}** | | |\n",
           "Only if the valve's seat isn't a standard size (not in the total):\n"]
    md += HEADER + md_rows(tfb)
    md += ["", f"## A: catalogue cup (interim, small charges only), ${tota:,.2f}\n"]
    md += HEADER + md_rows(ta)
    md += [f"| | **Total** | | | | | **{tota:,.2f}** | | |\n",
           f"## B's welded upper part (PR #302), no longer offered: ${totbo:,.2f}\n",
           "With 240 mm under the cone, B's 102 mm reducer leaves its pot too shallow for 816 g (the pile would reach "
           "10 mm above the gasket). These two parts were B's in place of B'1; B's 0.64 mm fixture shim (B19) goes "
           "with them.\n"]
    md += HEADER + md_rows(tbo)
    md += ["",
           "## Shop equipment and tooling assumed (usually in the shop)\n",
           "| For | Equipment / tools |", "|---|---|",
           "| Turning (the adapter, end cap, puck, liner, tube ends) | CNC or manual lathe with a 3-jaw chuck that holds "
           "4 in bar (the adapter), soft jaws, a tube spider; CNMG 432 and VNMG 331 inserts, a 16 mm boring bar (CCMT), "
           "a 3 mm parting blade, a 25 mm drill, and a 3 mm grooving-and-turning insert with 20 mm reach for the groove "
           "between the adapter's flanges |",
           "| Milling (fixture) | 3-axis mill or router that takes a 245 x 114 x 64 mm block; 50 mm face mill, 12 mm "
           "3-flute carbide end mill (36 mm flute), 1/2 in 90 deg chamfer mill, 6 mm end mill, 10 mm spot drill, "
           "5.0 mm drill, M6 x 1.0 tap |",
           "| Welding | TIG (pulsed DCEN, 5-60 A) with argon, a second argon line and tape or plugs for the back-purge, "
           "stainless-only brushes, pickling gel, a borescope to look at the inside of W2b and W3 |",
           "| Testing | water and the B13/B14b rig for the 1.2 bar hydro test of the pot; an argon regulator to +0.3 bar "
           "for the soap test of the assembled cup (B9 on the adapter's top); the atomizer's own pump and gauge for the "
           "rate-of-rise test |",
           "| Repairing the stock cup | a diamond saw or a glass shop to cut R1 and grind its ends; calipers for the "
           "measurements in `repair.md`; a compass cutter, waterjet or laser for the R2 rings |",
           "\nOptional extras priced in `bom/README.md` but left out: an isolation valve (not needed: the pot is capped "
           "with B27 after removal) and a separate vacuum gauge for bench rate-of-rise tests."]
    (HERE.parent / "BOM.md").write_text("\n".join(md) + "\n")
    print(f"B' {totbp:.2f}  repair {totrep:.2f}  A {tota:.2f}  (B's upper part {totbo:.2f})")


if __name__ == "__main__":
    main()
