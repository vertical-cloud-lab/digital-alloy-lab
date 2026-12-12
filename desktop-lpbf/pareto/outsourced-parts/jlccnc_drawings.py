"""JLCCNC quotes with the drawings attached and the fits selected, for 13 machined pieces (issue 391).

The Dec 11 quotes request priced 19 pieces at JLCCNC from the model alone, with JLCCNC's defaults (bead blast and
natural anodize, ISO 2768-m, no threads, no drawing), so best.py counts those as floors. JLCCNC's own guidelines
(jlccnc.com/help/article/cnc-machining-ordering-guidelines) say the 2D drawing sets the tolerances, threads and
roughness, that the "tightest tolerance" picked on the page applies to the drawing's annotated features, and that the
page's picks win where they conflict with the drawing. So a JLCCNC price with the drawing attached and a tightest
tolerance at or under the drawing's tightest callout has the fits in front of the vendor, the same test best.py puts
to the other quotes.

Thirteen pieces pass that test (their callouts fit JLCCNC's ±0.10, ±0.05 or ±0.02 mm; out/jlccnc/jlccnc_dec12.json
has each one's tightest callout and settings):

- simplified (out/step, out/drawings): MK-22b-S (S1), MK-10c-S and MK-10a-S (S2), MK-15c-S (FT-1);
- as drawn (fab's STEP and drawing, the pair PR 379 quoted at Xometry): MK-07 (FT-0), the cube's MK-10d, MK-10b,
  MK-02f, MK-02h, MK-02i and MK-02j (FT-1V), and the T3 nozzle's MK-27a and MK-27c (FT-1T3).

MK-07's face-seal finish (Ra 0.4 um) is on its drawing only, where JLCCNC reads roughness from; its price most likely
leaves it out, so its row carries a wider high end. The rest stay as they were: H7 or 0/-0.021 to 0/-0.03 fits
(MK-03, MK-04, MK-24, MK-25, MK-29a, MK-29c), vacuum faces flat to 0.01-0.02 at Ra 0.4 um (MK-02g, MK-13, MK-14),
bores in Ideal Vacuum's bought plates (MK-13, MK-14, MK-21c), bought polished tube (the MK-06 rods), PEEK (MK-27b,
MK-27d: JLCCNC has none), and single-pointed SM1 or C-mount threads (MK-19b, MK-21a, MK-20c), which JLCCNC asks to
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
KEEP = ("variant", "stock_volume", "part_volume", "removed_volume", "removed_share", "setups", "setups_as_drawn",
        "mill_setups", "lathe_setups", "features", "holes", "tapped", "entry_dirs", "cam_min_freecad", "cam_min_recount",
        "lathe_min_est", "roughness", "threads", "byu_steps_min", "state", "need_by")


def main():
    rec = json.loads(REC.read_text())
    opts = read_csv(HERE / "options.csv")
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    rows = []
    for vid, p in rec["parts"].items():
        base = p["base"]
        simplified = vid != base
        xo = next(r for r in opts if r["option_id"].startswith(f"MP-{vid}-xometry-") and r["qty"] == "1")
        review = p.get("review_factor", REVIEW)
        extra_note = "; ".join(x for x in (p.get("drawing_only") and "drawing only: " + p["drawing_only"],
                                            p.get("note")) if x)
        fm_x = json.loads(xo["function_metrics"])
        need_days = int(float(inv[base]["need_days"]))
        s = p["settings"]
        for tier, t in p["tiers"].items():
            b = t["build_days"]
            lo, ex, hi = lead_from_bd(b + SHIP_BD[1], b + SHIP_BD[0], b + SHIP_BD[2] + SLIP_BD)
            fm = {k: fm_x[k] for k in KEEP if k in fm_x}
            fm.update({
                "route": "CNC, " + ("simplified, " if simplified else "as drawn, ") + "model and drawing",
                "fits_quoted": True,
                "tightest_tol_selected": s["tightest_tolerance"], "drawing_tightest": p["drawing_tightest"],
                "drawing_attached": p["files"]["drawing"], "threads_at_vendor": s["threads"],
                "surface_finish": s["surface_finish"], "jlccnc_tier": tier, "build_days": b,
                "ship": "UPS Express Saver DDP, 2-4 business days (MP-order-jlccnc-ups once per order)",
                "made": "China", "breakdown_usd": p["breakdown_usd"], "part_bbox_mm": p["bbox_mm"],
                "part_volume_mm3": p["volume_mm3"], "weight_kg": p["weight_kg"],
                "meets_need": ex <= need_days, "price_review": "pending (JLCCNC reviews each auto-quote)",
            })
            if p.get("drawing_only"):
                fm["drawing_only"] = p["drawing_only"]
            shots = "; ".join(f"{REL}out/jlccnc/{f}" for f in p["screenshots"])
            rows.append(row(
                option_id=f"MP-{vid}-jlccnc-{tier}-q1",
                description=(f"{vid} ({'simplified ' + base if simplified else 'as drawn'}): CNC at JLCCNC, "
                             f"{tier.capitalize()} build ({b} days), made in China, UPS Express Saver DDP, qty 1, "
                             f"drawing attached, {s['tightest_tolerance']}"),
                vendor="JLCCNC", part_numbers=base, qty=1, cost_low_usd=t["usd"], cost_exp_usd=t["usd"],
                cost_high_usd=round(t["usd"] * review, 2), lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
                byu_hours=xo["byu_hours"], safety_pass=xo["safety_pass"], safety_notes=xo["safety_notes"],
                function_metrics=json.dumps(fm, ensure_ascii=False), status="quote",
                source_url=(f"https://jlccnc.com/cnc-machining-quote (no account; nothing saved to a cart); "
                            f"{REL}out/jlccnc/jlccnc_dec12.json; {shots}; {p['files']['step']}; "
                            f"{p['files']['drawing']}"),
                read_utc=p["read_utc"],
                notes=(f"JLCCNC auto-quote with the drawing attached: {s['material']}, surface finish "
                       f"{s['surface_finish']}, tightest tolerance {s['tightest_tolerance']} (the drawing's tightest: "
                       f"{p['drawing_tightest']}), threads {s['threads']}, appearance {s['appearance']}; JLCCNC: "
                       "'Auto-quote is for reference only; final price is subject to manual review' (cost_high "
                       f"x{review} is an estimate for that); lead = the {b}-day build + UPS's 2-4 business days, Dec "
                       "24-25 and Jan 1 skipped (JLCCNC pauses the build if its engineers ask a question); add the "
                       "order's UPS row MP-order-jlccnc-ups once; Utah tax not included; BYU work as the Xometry "
                       f"row {xo['option_id']}" + (f"; {extra_note}" if extra_note else "")),
            ))
    write_csv(OUT / "jlccnc_options.csv", rows, COLS)
    for r in rows:
        print(f"{r['option_id']:34s} ${float(r['cost_exp_usd']):7.2f}  lead {r['lead_days_low']}/{r['lead_days_exp']}/"
              f"{r['lead_days_high']} d")
    print(len(rows), "rows -> out/jlccnc_options.csv")


if __name__ == "__main__":
    main()
