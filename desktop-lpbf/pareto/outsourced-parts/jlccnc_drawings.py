"""JLCCNC quotes for four simplified pieces with their drawings attached and their fits selected (issue 391).

The Dec 11 quotes request priced 19 pieces at JLCCNC from the model alone, with JLCCNC's defaults (bead blast and
natural anodize, ISO 2768-m, no threads, no drawing), so best.py counts those as floors. JLCCNC's own guidelines
(jlccnc.com/help/article/cnc-machining-ordering-guidelines) say the 2D drawing sets the tolerances, threads and
roughness, that the "tightest tolerance" picked on the page applies to the drawing's annotated features, and that the
page's picks win where they conflict with the drawing. So a JLCCNC price with the drawing attached and a tightest
tolerance at or under the drawing's tightest callout has the fits in front of the vendor, the same test best.py puts
to the other quotes.

Four simplified pieces pass that test (their callouts fit JLCCNC's ±0.10, ±0.05 or ±0.02 mm):

- MK-22b-S (S1): plate face flat within 0.05, holes on Ø70 ±0.1: ±0.05 mm.
- MK-10c-S (S2): spigot OD 87 -0.10/0: ±0.05 mm.
- MK-10a-S (S2): length ±0.13 and the counterbore at ±.005 in.: ±0.10 mm, threads Yes (8 x M3, on the drawing).
- MK-15c-S (FT-1): rod bore 12.95 +0.05/0: ±0.02 mm (no Expedited build is offered at ±0.02).

The rest stay as they were: MK-03-S, MK-04-S, MK-24-S, MK-25-S and MK-29c-S carry H7 or 0/-0.021 to 0/-0.03 fits,
tighter than ±0.02; MK-19b-S, MK-21a-S and MK-20c-S have single-pointed SM1 or C-mount threads, which JLCCNC asks to
settle with its support (not done here).

The reads (out/jlccnc/jlccnc_dec12.json, screenshots beside it) were taken in headed Chrome on the runner through a
lab Pi's SOCKS tunnel, with no account. The specification dialog's Save keeps the settings on the quote page; nothing
went to a cart and no order button was pressed. JLCCNC: "Auto-quote is for reference only; final price is subject to
manual review."

    python desktop-lpbf/pareto/outsourced-parts/jlccnc_drawings.py     -> out/jlccnc_options.csv
"""
from __future__ import annotations

import json

from common import HERE, OUT, read_csv, write_csv
from options import COLS, SLIP_BD, lead_from_bd, row

REC = OUT / "jlccnc" / "jlccnc_dec12.json"
REL = "desktop-lpbf/pareto/outsourced-parts/"
REVIEW = 1.25           # estimate: cost_high for JLCCNC's review of the drawing (the page calls its price a reference)
SHIP_BD = (2, 3, 4)     # UPS Express Saver DDP, "2-4 business days" (low, expected, high before the slip)
KEEP = ("variant", "stock_volume", "removed_volume", "setups", "setups_as_drawn", "features", "cam_min_freecad",
        "byu_steps_min", "state", "need_by")


def main():
    rec = json.loads(REC.read_text())
    opts = read_csv(HERE / "options.csv")
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    rows = []
    for vid, p in rec["parts"].items():
        base = vid[:-2]
        xo = next(r for r in opts if r["option_id"].startswith(f"MP-{vid}-xometry-") and r["qty"] == "1")
        fm_x = json.loads(xo["function_metrics"])
        need_days = int(float(inv[base]["need_days"]))
        s = p["settings"]
        for tier, t in p["tiers"].items():
            b = t["build_days"]
            lo, ex, hi = lead_from_bd(b + SHIP_BD[1], b + SHIP_BD[0], b + SHIP_BD[2] + SLIP_BD)
            fm = {k: fm_x[k] for k in KEEP if k in fm_x}
            fm.update({
                "route": "CNC, simplified, model and drawing", "fits_quoted": True,
                "tightest_tol_selected": s["tightest_tolerance"], "drawing_tightest": p["drawing_tightest"],
                "drawing_attached": f"out/drawings/{vid}.pdf", "threads_at_vendor": s["threads"],
                "surface_finish": s["surface_finish"], "jlccnc_tier": tier, "build_days": b,
                "ship": "UPS Express Saver DDP, 2-4 business days (MP-order-jlccnc-ups once per order)",
                "made": "China", "breakdown_usd": p["breakdown_usd"], "part_bbox_mm": p["bbox_mm"],
                "part_volume_mm3": p["volume_mm3"], "weight_kg": p["weight_kg"],
                "meets_need": ex <= need_days, "price_review": "pending (JLCCNC reviews each auto-quote)",
            })
            shots = "; ".join(f"{REL}out/jlccnc/{f}" for f in p["screenshots"])
            rows.append(row(
                option_id=f"MP-{vid}-jlccnc-{tier}-q1",
                description=(f"{vid} (simplified {base}): CNC at JLCCNC, {tier.capitalize()} build ({b} days), made in "
                             f"China, UPS Express Saver DDP, qty 1, drawing attached, {s['tightest_tolerance']}"),
                vendor="JLCCNC", part_numbers=base, qty=1, cost_low_usd=t["usd"], cost_exp_usd=t["usd"],
                cost_high_usd=round(t["usd"] * REVIEW, 2), lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
                byu_hours=xo["byu_hours"], safety_pass=xo["safety_pass"], safety_notes=xo["safety_notes"],
                function_metrics=json.dumps(fm, ensure_ascii=False), status="quote",
                source_url=(f"https://jlccnc.com/cnc-machining-quote (no account; nothing saved to a cart); "
                            f"{REL}out/jlccnc/jlccnc_dec12.json; {shots}; {REL}out/step/{vid}.step; "
                            f"{REL}out/drawings/{vid}.pdf"),
                read_utc=p["read_utc"],
                notes=(f"JLCCNC auto-quote with the drawing attached: {s['material']}, surface finish "
                       f"{s['surface_finish']}, tightest tolerance {s['tightest_tolerance']} (the drawing's tightest: "
                       f"{p['drawing_tightest']}), threads {s['threads']}, appearance {s['appearance']}; JLCCNC: "
                       "'Auto-quote is for reference only; final price is subject to manual review' (cost_high "
                       f"x{REVIEW} is an estimate for that); lead = the {b}-day build + UPS's 2-4 business days, Dec "
                       "24-25 and Jan 1 skipped (JLCCNC pauses the build if its engineers ask a question); add the "
                       "order's UPS row MP-order-jlccnc-ups once; Utah tax not included; BYU work as the Xometry "
                       f"row {xo['option_id']}"),
            ))
    write_csv(OUT / "jlccnc_options.csv", rows, COLS)
    for r in rows:
        print(f"{r['option_id']:34s} ${float(r['cost_exp_usd']):7.2f}  lead {r['lead_days_low']}/{r['lead_days_exp']}/"
              f"{r['lead_days_high']} d")
    print(len(rows), "rows -> out/jlccnc_options.csv")


if __name__ == "__main__":
    main()
