"""Fresh Xometry instant quotes for the simplified pieces (issue 391), read 2026-12-12 through the lab Pi rig.

Turns the five quotes in out/xometry/results/391-*.json (xometry_batches.py staged them; PR 379's xometry_quote.py
ran them) into options.csv rows, checks the fit's predictions against them, and refits the price model with them
added.

    python desktop-lpbf/pareto/outsourced-parts/fresh.py
        -> out/fresh_options.csv, out/fresh_vs_predicted.csv, out/fresh_vs_predicted.md, out/fit_with_fresh.json

Lead days: where Xometry showed an "arrives by" date for the same price (its three cards), that date is used; an
order placed on the reading day (a Saturday) starts production on Monday Dec 14, the study's order day, so the date
holds for a Monday order before the cut-off. Other tiers use PR 379's rule (production days in Xometry's own record
plus the shipping days in options.XSHIP). High = two more business days (options.SLIP_BD).
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import math

import numpy as np

import fit
from common import FAB, OUT, ORDER_DAY, busday_add, cal_days, jdump, num, read_csv, write_csv
from options import COLS, SLIP_BD, XQUOTE_SPREAD, XSHIP, lead_from_bd, row, safety

REL = "desktop-lpbf/pareto/outsourced-parts/"
CARD_TIER = {"Least Expensive": "economy", "Fastest": "expedite"}   # the "Standard" card is not always the standard tier


def arrive_date(s: str) -> dt.date:
    """'Dec 31' or 'Jan 4' -> a date (December is 2026, January 2027)"""
    m, d = s.split()
    return dt.date(2026 if m == "Dec" else 2027, dt.datetime.strptime(m, "%b").month, int(d))


def leads_from_arrival(a: dt.date):
    ex = cal_days(ORDER_DAY, a)
    return ex, ex, cal_days(ORDER_DAY, busday_add(a, SLIP_BD))


def variant_feats(v, b, vr):
    """the fit's regressors for a variant, as variants.py computes them"""
    cfg = v["xometry"]
    t = cfg.get("tight")
    tol = num(t.replace("±", "").replace("″", ""), None) if t else 0.005
    qb = max(num(b["qty"], 1), 1)
    cam = num(vr["cam_min_freecad"], 0) + num(b["lathe_min_each"], 0) + num(b["manual_min"], 0) / qb
    return fit.feats(b, tol_in=tol, threads=cfg["threads"], setups=int(num(vr["setups"], 0)), cam_min=cam,
                     removed=num(vr["removed_cm3"]), stock=num(vr["stock_cm3"]))


def main():
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    sim = {v["vid"]: v for v in json.load(open(OUT / "simplified.json"))}
    vrows = {r["vid"]: r for r in read_csv(OUT / "variants.csv")}
    pred = {r["option_id"]: r for r in read_csv(OUT / "predicted_options.csv")}
    man = {m["pid"]: m for m in json.load(open(OUT / "xometry" / "manifest.json"))}
    fits = json.load(open(OUT / "fit.json"))["fits"]
    xq = {r["piece"]: r for r in read_csv(FAB / "out" / "xometry-quotes.csv")}
    opts, cmp_rows, fresh_fit = [], [], []
    for f in sorted(glob.glob(str(OUT / "xometry" / "results" / "391-*.json"))):
        R = json.load(open(f))
        own = R["own"]
        q, read = own["quote"], own["read_utc"]
        src = (f"https://www.xometry.com/quoting/quote/{q}/ (signed-in account only); "
               f"{REL}out/xometry/results/{f.split('/')[-1]}")
        for part, rec in own["parts"].items():
            vid = part[:-5]
            v = sim.get(vid)
            base = v["base"] if v else vid
            b = inv[base]
            vr = vrows.get(vid)
            qty = rec["qty"]
            m = man[vid]
            # the three cards Xometry showed at this quantity, by price
            cards = {}
            for key in ("qty_ft1", "qty1"):
                o = (R.get(key) or {}).get(part)
                if o and o.get("qty") == qty:
                    for lab, x in o["options"].items():
                        cards[round(x["total"], 2)] = (lab, arrive_date(x["arrives"]), x.get("list"))
            settings = ((R.get("qty_ft1") or {}).get(part) or {}).get("settings", {})
            if v:
                byu_h = round(0.25 + (0.25 if b.get("seal") == "True" else 0) + v["byu_min"] / 60, 2)
                sp, sn = safety(base, True, "simplified: " + v["why"][:160])
                fv = variant_feats(v, b, vr)
                fm_base = {"variant": vid, "stock_volume": f"{num(vr['stock_cm3']):.1f} cm3",
                           "removed_volume": f"{num(vr['removed_cm3']):.1f} cm3", "setups": int(num(vr["setups"])),
                           "setups_as_drawn": int(num(vr["base_setups"])), "features": int(num(vr["features"])),
                           "cam_min_freecad": f"{num(vr['cam_min_freecad']):.1f} min",
                           "tightest_tol": f"±{num(vr['tol_in']):g} in", "threads_at_vendor": m["threads"],
                           "byu_steps_min": v["byu_min"]}
                desc = f"{vid} (simplified {base}): CNC at Xometry"
                note_byu = "; BYU: " + vr["byu_steps"][:300]
            else:
                byu_h = round(0.25 + (0.25 if b.get("seal") == "True" else 0), 2)
                sp, sn = safety(base, True)
                fv = fit.feats(b)
                fm_base = {"variant": f"{vid} as drawn (control)", "stock_volume": f"{num(b['stock_cm3']):.1f} cm3",
                           "removed_volume": f"{num(b['removed_cm3']):.1f} cm3", "setups": int(num(b["setups"])),
                           "features": int(num(b["n_features"])),
                           "cam_min_freecad": f"{num(b['cam_min_freecad_each']):.1f} min",
                           "tightest_tol": f"±{num(b['tol_in']):g} in", "threads_at_vendor": m["threads"]}
                desc = f"{vid} as drawn (control for the simplified MK-22b-S): CNC at Xometry"
                note_byu = ""
            for tier, t in rec["tiers"].items():
                price = t.get("price")
                if not price or (tier == "super_expedite" and not t.get("selectable")):
                    continue        # super expedite: never selectable here, and listed below expedite
                card = cards.get(round(price, 2))
                if card:
                    lo, ex, hi = leads_from_arrival(card[1])
                else:
                    lo, ex, hi = lead_from_bd(t["lead_days"] + XSHIP[tier])
                status = "quote" if t.get("selectable") else "estimate"
                # the fit's prediction at this tier and quantity (variants: predicted_options; control: the fit)
                p_id = f"MP-{vid}-xometry-{tier}-q{qty}-predicted"
                p_tot = num(pred[p_id]["cost_exp_usd"]) if p_id in pred else (
                    fit.predict(fv, tier, fits=fits)["price"] if tier in fit.TIERS and qty == 1 else None)
                fm = dict(fm_base, route="CNC, simplified, as drawn" if v else "CNC, as drawn", fits_quoted=True,
                          xometry_tier=tier, selectable_on_quote=bool(t.get("selectable")),
                          production_bd=t["lead_days"], made=t.get("made"), state=b["state"], need_by=b["need_by"],
                          meets_need=bool(ex <= int(num(b["need_days"], 99))))
                if p_tot:
                    fm["predicted_usd"] = round(p_tot, 2)
                    fm["quote_over_predicted"] = round(price / p_tot, 3)
                opts.append(row(
                    option_id=f"MP-{vid}-xometry-{tier}-q{qty}" + ("" if v else "-control-dec12"),
                    description=f"{desc}, {tier.replace('_', ' ')} tier ({t.get('made', '')}), qty {qty}",
                    vendor="Xometry", part_numbers=base, qty=qty,
                    cost_low_usd=float(price), cost_exp_usd=float(price), cost_high_usd=price * XQUOTE_SPREAD,
                    lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi, byu_hours=byu_h,
                    safety_pass=sp, safety_notes=sn, function_metrics=jdump(fm), status=status,
                    source_url=src + (f"; {REL}out/step/{vid}.step; {REL}out/drawings/{vid}.pdf" if v else ""),
                    read_utc=read,
                    notes=(f"Xometry's card '{card[0]}' arrives {card[1].isoformat()}" if card else
                           f"{t['lead_days']} production days + {XSHIP[tier]} shipping (PR 379's rule)")
                          + ("; tier not selectable on this quote (listed in Xometry's own record)"
                             if status == "estimate" else "")
                          + f"; settings read back: {settings.get('Precision Tolerance', 'standard')}, threads "
                            f"{settings.get('Threads and Tapped Holes', '?')}, material "
                            f"{settings.get('Material', '?')}; Utah tax not included" + note_byu))
                if p_tot:
                    cmp_rows.append(dict(vid=vid, base=base, tier=tier, qty=qty, quote=q,
                                         quoted_usd=round(price, 2), predicted_usd=round(p_tot, 2),
                                         ratio=round(price / p_tot, 3), method="ratio" if p_id in pred else "fit",
                                         selectable=bool(t.get("selectable"))))
                if qty == 1 and tier in fit.TIERS:
                    fresh_fit.append(dict(pid=vid, tier=tier, price=price, prod_days=t["lead_days"], qty_ft1=1,
                                          selectable=t.get("selectable"), quote=q, **fv))
            # the qty-1 cards of a piece quoted at a larger quantity (the rods at 2, MK-05-S at 20)
            if qty != 1:
                o = (R.get("qty1") or {}).get(part)
                for lab, x in (o or {}).get("options", {}).items():
                    a = arrive_date(x["arrives"])
                    lo, ex, hi = leads_from_arrival(a)
                    tier = CARD_TIER.get(lab)
                    p_id = f"MP-{vid}-xometry-{tier}-q1-predicted"
                    p1 = num(pred[p_id]["cost_exp_usd"]) if p_id in pred else None
                    fm = dict(fm_base, route="CNC, simplified, as drawn", fits_quoted=True, xometry_card=lab,
                              xometry_tier=tier or "", state=b["state"], need_by=b["need_by"],
                              meets_need=bool(ex <= int(num(b["need_days"], 99))))
                    if p1:
                        fm["predicted_usd"] = round(p1, 2)
                        fm["quote_over_predicted"] = round(x["total"] / p1, 3)
                        cmp_rows.append(dict(vid=vid, base=base, tier=tier, qty=1, quote=q,
                                             quoted_usd=round(x["total"], 2), predicted_usd=round(p1, 2),
                                             ratio=round(x["total"] / p1, 3), method="ratio", selectable=True))
                    opts.append(row(
                        option_id=(f"MP-{vid}-xometry-{tier}-q1" if tier else
                                   f"MP-{vid}-xometry-q1-{lab.lower().replace(' ', '-')}-card"),
                        description=f"{desc}, Xometry's '{lab}' card at qty 1",
                        vendor="Xometry", part_numbers=base, qty=1,
                        cost_low_usd=float(x["total"]), cost_exp_usd=float(x["total"]),
                        cost_high_usd=x["total"] * XQUOTE_SPREAD,
                        lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi, byu_hours=byu_h,
                        safety_pass=sp, safety_notes=sn, function_metrics=jdump(fm), status="quote",
                        source_url=src, read_utc=R.get("finished_utc") or read,
                        notes=f"read with the part at qty 1 before it was set to {qty}; arrives {a.isoformat()}; "
                              f"Utah tax not included" + note_byu))
    write_csv(OUT / "fresh_options.csv", opts, COLS)
    write_csv(OUT / "fresh_vs_predicted.csv", cmp_rows)

    # ---- the check, and a refit with the fresh qty-1 quotes added -------------------------------------------
    lines = ["# Fresh quotes against the fit's predictions (issue 391)", "",
             "Five Xometry instant quotes read 2026-12-12 (07:17 to 07:40 UTC) through the lab Pi rig, signed in as "
             "PR 379 did: the 12 simplified pieces and the as-drawn MK-22b as a control. Prices are each quote's own "
             "record (`out/xometry/results/391-*.json`). Predictions are `out/predicted_options.csv` (variants: the "
             "fit's ratio on the base piece's own Dec 11 quote) or the fit alone (the control), made before the "
             "quotes were run.", "",
             "| tier | n | median quote / predicted | median abs error | within the fit's LOO band |",
             "|---|---|---|---|---|"]
    summary = {}
    for tier in ("economy", "domestic_economy", "standard", "expedite"):
        rs = [r for r in cmp_rows if r["tier"] == tier]
        if not rs:
            continue
        ratios = np.array([r["ratio"] for r in rs])
        band = math.exp(fits[tier]["design"]["loo_rmse_log"])
        inside = sum(1 for x in ratios if 1 / band <= x <= band)
        summary[tier] = dict(n=len(rs), median_ratio=round(float(np.median(ratios)), 3),
                             median_abs_err_pct=round(float(np.median(np.abs(ratios - 1))) * 100, 1),
                             within_band=inside, band=round(band, 3))
        lines.append(f"| {tier.replace('_', ' ')} | {len(rs)} | {np.median(ratios):.2f} | "
                     f"{np.median(np.abs(ratios - 1)) * 100:.0f}% | {inside} of {len(rs)} (×/÷ {band:.2f}) |")
    lines += ["", "| piece | qty | tier | quoted $ | predicted $ | quote / predicted |", "|---|---|---|---|---|---|"]
    for r in sorted(cmp_rows, key=lambda r: (r["vid"], r["qty"], r["tier"])):
        lines.append(f"| {r['vid']} | {r['qty']} | {r['tier'].replace('_', ' ')} | {r['quoted_usd']:.2f} | "
                     f"{r['predicted_usd']:.2f} | {r['ratio']:.2f} |")
    # simplified against as drawn: the same tier at the same quantity, both selectable
    lines += ["", "## Simplified against as drawn", "",
              "Each simplified piece's fresh price against its base piece's own quote (PR 379, Dec 11; the control "
              "shows the day-to-day drift is nil at economy and standard), same tier, same quantity, both tiers "
              "selectable. `simplified_vs_as_drawn.csv`.", "",
              "| piece | qty | economy as drawn → simplified | standard as drawn → simplified | expedite as drawn → "
              "simplified |", "|---|---|---|---|---|"]
    xres = {}
    for f in glob.glob(str(FAB / "out" / "xometry" / "results" / "*.json")):
        o = json.load(open(f)).get("own") or {}
        for part, rec in (o.get("parts") or {}).items():
            xres.setdefault(part.replace(".step", ""), {})[o.get("quote")] = rec
    sav = []
    for f in sorted(glob.glob(str(OUT / "xometry" / "results" / "391-*.json"))):
        own = json.load(open(f))["own"]
        for part, rec in own["parts"].items():
            vid = part[:-5]
            v = sim.get(vid)
            if not v:
                continue
            bq = xq.get(v["base"], {}).get("xometry_quote")
            brec = (xres.get(v["base"], {}).get(bq) or {})
            if brec.get("qty") != rec["qty"]:
                continue
            cells = {}
            for tier in ("economy", "standard", "expedite"):
                a, b = (brec.get("tiers") or {}).get(tier, {}), rec["tiers"].get(tier, {})
                if a.get("price") and b.get("price") and a.get("selectable") and b.get("selectable"):
                    sav.append(dict(vid=vid, base=v["base"], qty=rec["qty"], tier=tier, as_drawn_usd=a["price"],
                                    as_drawn_quote=bq, simplified_usd=b["price"], simplified_quote=own["quote"],
                                    ratio=round(b["price"] / a["price"], 3)))
                    cells[tier] = f"{a['price']:.2f} → {b['price']:.2f} ({b['price'] / a['price'] - 1:+.0%})"
                else:
                    cells[tier] = "not both selectable"
            lines.append(f"| {vid} | {rec['qty']} | {cells['economy']} | {cells['standard']} | {cells['expedite']} |")
    write_csv(OUT / "simplified_vs_as_drawn.csv", sav)
    for tier in ("economy", "standard", "expedite"):
        rr = sorted(r["ratio"] for r in sav if r["tier"] == tier)
        if rr:
            lines.append(f"\n{tier}: {len(rr)} pieces, median {np.median(rr) - 1:+.0%}, range {rr[0] - 1:+.0%} to "
                         f"{rr[-1] - 1:+.0%}")
    # drift: the as-drawn control against its own Dec 11 quote
    x = xq.get("MK-22b", {})
    ctl = {r["tier"]: r["quoted_usd"] for r in cmp_rows if r["vid"] == "MK-22b"}
    lines += ["", "## Day-to-day drift (the control)", "",
              f"MK-22b as drawn, same STEP geometry, drawing and settings as PR 379's {x.get('xometry_quote')} "
              f"({x.get('xometry_date')}):", "",
              "| tier | Dec 11 | Dec 12 |", "|---|---|---|"]
    for tier, k in (("economy", "least"), ("standard", "standard"), ("expedite", "fastest")):
        lines.append(f"| {tier} | {num(x.get(f'xometry_qty1_{k}_usd'), 0):.2f} | {ctl.get(tier, float('nan')):.2f} |")
    # refit, with a flag for a tier the quote could not select (Xometry's own record still prices it)
    rows = fit.data() + fresh_fit
    for r in rows:
        r["nonsel"] = 0.0 if r.get("selectable") in (True, "True") else 1.0
    refit = fit.fit_all(rows)
    for tier in fit.TIERS:
        rs = [r for r in rows if r["tier"] == tier]
        if tier not in refit or len({r["nonsel"] for r in rs}) < 2:
            continue
        cols = list(fit.DESIGN) + ["nonsel"]
        X = np.array([[r[c] for c in cols] for r in rs])
        y = np.log(np.array([r["price"] for r in rs]))
        yd = np.array([float(r["prod_days"]) for r in rs])
        beta, _, loo, r2 = fit.ols(X, y)
        bd, _, lood, r2d = fit.ols(X, yd)
        refit[tier]["design_nonsel"] = dict(
            cols=cols, beta=[round(float(b), 5) for b in beta], r2=round(r2, 3),
            loo_rmse_log=round(float(np.sqrt((loo ** 2).mean())), 4),
            loo_median_abs_pct=round(float(np.median(np.abs(np.expm1(loo)))) * 100, 1),
            days_beta=[round(float(b), 4) for b in bd], days_r2=round(r2d, 3),
            days_loo_rmse=round(float(np.sqrt((lood ** 2).mean())), 2),
            nonsel_factor=round(float(math.exp(beta[-1])), 3),
            n_nonsel=int(sum(r["nonsel"] for r in rs)))
    lines += ["", "## Refit with the fresh quotes", "",
              f"`fit_with_fresh.json`: the design model refitted on PR 379's quotes plus the {len(fresh_fit)} fresh "
              "piece-tier prices at qty 1 (the 10 simplified pieces quoted at 1, and the control).", "",
              "| tier | n before | R² before | LOO median abs before | n after | R² after | LOO median abs after |",
              "|---|---|---|---|---|---|---|"]
    for tier in fit.TIERS:
        a, bft = fits.get(tier), refit.get(tier)
        if not a or not bft:
            continue
        lines.append(f"| {tier.replace('_', ' ')} | {a['n']} | {a['design']['r2']} | "
                     f"{a['design']['loo_median_abs_pct']}% | {bft['n']} | {bft['design']['r2']} | "
                     f"{bft['design']['loo_median_abs_pct']}% |")
    lines += ["", "A price Xometry lists for a tier the quote could not select (its own record has one for every tier) "
              "is not the price that tier would cost. Adding a flag for it (`design_nonsel`, predict with "
              "`nonsel` = 0):", "", "| tier | n not selectable | factor on the price when not selectable | R² | "
              "LOO median abs |", "|---|---|---|---|---|"]
    for tier in fit.TIERS:
        d = (refit.get(tier) or {}).get("design_nonsel")
        if d:
            lines.append(f"| {tier.replace('_', ' ')} | {d['n_nonsel']} | {d['nonsel_factor']:.2f} | {d['r2']} | "
                         f"{d['loo_median_abs_pct']}% |")
    json.dump(dict(note="fit.py's models refitted with the fresh issue-391 quotes added (fresh.py)", fits=refit,
                   added=len(fresh_fit), summary_vs_predicted=summary),
              open(OUT / "fit_with_fresh.json", "w"), indent=1)
    (OUT / "fresh_vs_predicted.md").write_text("\n".join(lines) + "\n")

    # out/simplified.md: what each variant changes, what BYU does instead, and what it saved
    sv = {(r["vid"], r["tier"]): r for r in sav}
    sm = ["# The simplified pieces (issue 391)", "",
          "Built by `simplify.py` from fab/parts.py's own builders with the listed features left out; STEP in `step/`, "
          "drawings in `drawings/`, records in `simplified.json`, FreeCAD CAM in `cam_variants.json`. Prices: "
          "`simplified_vs_as_drawn.csv` (same tier, same quantity as the base piece's Dec 11 quote).", "",
          "| variant | qty | setups as drawn → simplified | tightest callout | at BYU instead (min) | economy | "
          "standard | why |", "|---|---|---|---|---|---|---|---|"]
    for vid, v in sim.items():
        vr = vrows.get(vid, {})
        cell = {}
        for tier in ("economy", "standard"):
            r = sv.get((vid, tier))
            cell[tier] = (f"{r['as_drawn_usd']:.0f} → {r['simplified_usd']:.0f}" if r else "quoted at another qty")
        tol = v["xometry"].get("tight") or "standard (±.005″)"
        sm.append(f"| {vid} | {', '.join(str(q) for q in v['qty'])} | {vr.get('base_setups', '?')} → "
                  f"{vr.get('setups', '?')} | {tol} | {'; '.join(b[0] for b in v['byu']) or '-'} ({v['byu_min']}) | "
                  f"{cell['economy']} | {cell['standard']} | {v['why']} |")
    (OUT / "simplified.md").write_text("\n".join(sm) + "\n")
    print(f"{len(opts)} fresh option rows; {len(cmp_rows)} compared")
    for tier, s in summary.items():
        print(tier, s)
    print("refit:", {t: (r["n"], r["design"]["r2"], r["design"]["loo_median_abs_pct"]) for t, r in refit.items()})
    print("nonsel:", {t: (r["design_nonsel"]["nonsel_factor"], r["design_nonsel"]["n_nonsel"],
                          r["design_nonsel"]["loo_median_abs_pct"]) for t, r in refit.items() if "design_nonsel" in r})


if __name__ == "__main__":
    main()
