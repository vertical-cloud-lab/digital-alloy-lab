"""Ready-made replacements for the made pieces that are really bought items (issue 391, task 1).

Five pieces in fab/parts.py are a catalogue item, or are cut by hand from bought stock: MK-17 (a clamp collar), MK-27f
(a dowel pin), MK-27e (wire-cloth screens), MK-03s and MK-24s (Macor standoffs cut from a rod). No machine shop quotes
them; the catalogue price is the route. Prices are the vendor's own page: Ruland's read here through the lab Pi rig
(the runner gets a 403), the rest read by earlier runs and recorded in fab/parts.py or parts.csv. Shipping and
lead time were not shown before checkout, so lead days are estimates (ground from the vendor's state) and shipping is
left out; notes say which.

    python desktop-lpbf/pareto/outsourced-parts/catalog.py   -> out/catalog_options.csv (options.py merges it)
"""
from __future__ import annotations

from common import OUT, jdump, num, read_csv, write_csv
from options import COLS, row, safety

READ_RIG = "2026-12-12T08:10Z"


def main():
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    out = []

    def add(pid, oid, desc, vendor, pn, qty, lo, ex, hi, lead, byu_h, status, src, read, notes, extra=None):
        i = inv[pid]
        sp, sn = safety(pid, True, "catalogue part")
        m = {"route": "catalog", "fits_quoted": True, "catalog_pn": pn, "state": i["state"], "need_by": i["need_by"],
             "meets_need": bool(lead[1] <= int(num(i["need_days"], 99))), "removed_volume": "0 cm3 (bought)",
             "setups": 0}
        m.update(extra or {})
        out.append(row(option_id=f"MP-{pid}-{oid}", description=desc, vendor=vendor, part_numbers=pid, qty=qty,
                       cost_low_usd=lo, cost_exp_usd=ex, cost_high_usd=hi, lead_days_low=lead[0],
                       lead_days_exp=lead[1], lead_days_high=lead[2], byu_hours=byu_h, safety_pass=sp,
                       safety_notes=sn, function_metrics=jdump(m), status=status, source_url=src, read_utc=read,
                       notes=notes))

    add("MK-17", "ruland-cl-8-a", "MK-17 FT-0 rod collar: Ruland CL-8-A one-piece clamp collar, 2024 aluminum, 1/2 in. "
        "bore (fab/parts.py names it)", "Ruland", "CL-8-A", 1, 6.26, 6.26, 6.26 * 1.5, (5, 7, 10), 0.1, "quote",
        "https://www.ruland.com/cl-8-a.html (read through the lab Pi rig; the runner gets a 403)", READ_RIG,
        "list price $6.26 at qty 1 ($5.69 at 20); shipping not shown before checkout, not included; lead an "
        "estimate: ships from Massachusetts, ground to Utah 3-5 business days; cost_high x1.5 for shipping")
    add("MK-27f", "zoro-dowel-4x12", "MK-27f deflector pin: 4 x 12 mm 416 stainless dowel pin, hardened, m6, pack of 10 "
        "(fab/parts.py)", "Zoro", "G0851855", 1, 8.99, 8.99, 8.99 * 1.5, (4, 6, 9), 0.1, "quote",
        "https://www.zoro.com/i/G0851855/ (read 2026-12-09 by an earlier run; fab/parts.py MK-27f stock_pn)",
        "2026-12-09", "pack of 10 for $8.99; shipping and lead not shown; lead an estimate")
    add("MK-27e", "wire-cloth", "MK-27e T3 slot screen pack: 100 mesh 304 wire cloth (Motion 11743702, 12 x 12 in.) "
        "and 12 mesh 304 (TWP, 12 x 12 in.), cut and stacked at BYU", "Motion + TWP", "11743702; TWP 12X12T304 .023",
        1, 15.40 + 10.0, 15.40 + 20.0, 15.40 + 35.0, (4, 6, 9), num(inv["MK-27e"]["shop_h_exp"], 0.83), "estimate",
        "https://www.motion.com (SKU 11743702, $15.40, read 2026-12-09); TWP's 12 mesh price not read "
        "(fab/parts.py MK-27e)", "2026-12-09",
        "100 mesh $15.40 read; the 12 mesh sheet is an estimate ($10-35); BYU cuts 5 strips and stacks them (35 min, "
        "fab/parts.py manual ops)")
    for pid in ("MK-03s", "MK-24s"):
        add(pid, "mcmaster-macor-rod", f"{pid} {inv[pid]['name']}: cut by hand at BYU from a McMaster 8489K75 Macor rod, "
            "5/16 in. x 6 in. (diamond saw, drill)", "McMaster", "8489K75", 4, 68.59, 68.59, 68.59 * 1.1, (2, 3, 5),
            num(inv[pid]["shop_h_exp"], 2.18), "quote",
            "https://www.mcmaster.com/8489K75/ ($68.59, 'Delivers Monday', read 2026-12-11; parts.csv H4b)",
            "2026-12-11T15:36Z",
            "one rod makes about 11 standoffs of 12.7 mm (parts.csv H4b); parts.csv already carries a rod for FT-0 "
            "(H4) and one for T3 (H4b): don't count it twice with the purchased-parts area. BYU hours: fab hours.csv "
            "(lathe with carbide, or diamond saw and drill)",
            extra={"note": "no shop on the instant-quote list machines Macor from a model"})
    write_csv(OUT / "catalog_options.csv", out, COLS)
    print(len(out), "catalog rows")


if __name__ == "__main__":
    main()
