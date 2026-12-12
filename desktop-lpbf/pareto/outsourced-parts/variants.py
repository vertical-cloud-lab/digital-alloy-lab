"""Metrics and predicted Xometry prices for the simplified pieces (issue 391, tasks 1-2).

For each variant in out/simplified.json: stock, finished and removed volume, setups, features, holes and taps from its
parts.py record; one piece's FreeCAD CAM cycle time from out/cam_variants.json (cam_variants.py); the lathe and hand
estimates of its base piece; its callouts as they will be entered at Xometry. Then, per tier, fit.py's "design" model
gives the price and production days of the variant and of its base piece, and the variant's estimate is the base's
own PR 379 quote times the model's ratio (variant / base): the ratio carries the piece's own residual over.

Quantities over 1 use a volume curve, total(q) = price(1) x q^b, with b fitted per tier on PR 379's multi-quantity
pieces (their qty-1 and FT-1 cards).

    python desktop-lpbf/pareto/outsourced-parts/variants.py   -> out/variants.csv, out/predicted_options.csv
"""
from __future__ import annotations

import collections
import json
import math

import fit
from common import FAB, OUT, busday_add, cal_days, ORDER_DAY, jdump, num, read_csv, write_csv
from options import COLS, XSHIP, row, safety, lead_from_bd

TIERS = ("economy", "domestic_economy", "standard", "expedite")


def tol_of(cfg):
    t = cfg.get("tight")
    if not t:
        return 0.005
    return float(t.replace("±", "").replace("″", "").replace('"', ""))


def qty_exponent():
    """b in total(q) = p1 q^b, per card, from PR 379's pieces with an FT-1 quantity over 1"""
    xq = read_csv(FAB / "out" / "xometry-quotes.csv")
    out = {}
    for card, tier_col in (("least", "xometry_least_tier"), ("standard", "xometry_standard_tier"),
                           ("fastest", "xometry_fastest_tier")):
        bs = []
        for r in xq:
            q = num(r["qty_ft1"], 1)
            p1, pq = num(r.get(f"xometry_qty1_{card}_usd")), num(r.get(f"xometry_ft1_{card}_usd"))
            if q and q > 1 and p1 and pq:
                bs.append(math.log(pq / p1) / math.log(q))
        out[card] = sorted(bs)[len(bs) // 2] if bs else 0.5
    # tiers: economy is the least card, standard the fastest card on the big quotes, domestic economy the standard card
    return {"economy": out["least"], "domestic_economy": out["standard"], "standard": out["fastest"],
            "expedite": out["fastest"]}, out


def main():
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    sim = json.load(open(OUT / "simplified.json"))
    cam = json.load(open(OUT / "cam_variants.json"))["setups"]
    fits = json.load(open(OUT / "fit.json"))["fits"]
    xres = {}
    import glob
    for f in glob.glob(str(FAB / "out" / "xometry" / "results" / "*.json")):
        own = (json.load(open(f)).get("own") or {})
        for part, rec in (own.get("parts") or {}).items():
            xres.setdefault(part.replace(".step", ""), {})[own.get("quote")] = rec
    xq = {r["piece"]: r for r in read_csv(FAB / "out" / "xometry-quotes.csv")}
    qexp, qexp_cards = qty_exponent()
    camby = collections.defaultdict(lambda: dict(fc=0.0, rc=0.0, n=0))
    for s in cam:
        c = camby[s["pid"]]
        c["fc"] += (s.get("freecad_cycle_min") or 0) * s.get("repeat", 1)
        c["rc"] += (s.get("total_min") or 0) * s.get("repeat", 1)
        c["n"] += 1
    vrows, opt = [], []
    for v in sim:
        b = inv[v["base"]]
        rec = v["record"]
        cfg = v["xometry"]
        qb = max(num(b["qty"], 1), 1)
        mill = len(rec["setups"]) + v.get("manual_setups", 0)     # + a kept manual setup (the sine plate)
        lathe = int(num(b["lathe_setups"], 0))
        tapped = sum(h["n"] for h in rec["holes"] if h["kind"] == "tap")
        part = rec["volume_cm3"]
        stock = num(b["stock_cm3"])
        cam_each = camby[v["vid"]]["fc"]
        lathe_each = num(b["lathe_min_each"], 0)
        manual = num(b["manual_min"], 0) / qb
        thr = cfg.get("threads") if cfg.get("threads") is not None else int(num(b["threads"], 0))
        fv = fit.feats(b, tol_in=tol_of(cfg), threads=thr, setups=mill + lathe, cam_min=cam_each + lathe_each + manual,
                       removed=stock - part, stock=stock)
        fb = fit.feats(b)
        m = dict(vid=v["vid"], base=v["base"], state=b["state"], qty_quote=v["qty"], stock_cm3=round(stock, 2),
                 part_cm3=part, removed_cm3=round(stock - part, 2), mill_setups=mill, lathe_setups=lathe,
                 setups=mill + lathe, base_setups=int(num(b["setups"], 0)), features=len(rec["features"]),
                 base_features=int(num(b["n_features"], 0)), holes=rec["n_holes"], tapped_at_vendor=thr,
                 base_threads=int(num(b["threads"], 0)), cam_min_freecad=round(cam_each, 2),
                 base_cam_min_freecad=num(b["cam_min_freecad_each"]), cam_min_recount=round(camby[v["vid"]]["rc"], 2),
                 tol_in=tol_of(cfg), base_tol_in=num(b["tol_in"]), byu_min=v["byu_min"],
                 byu_steps=" | ".join(f"{s[0]} ({s[1]} min)" for s in v["byu"]))
        quote = xq.get(v["base"], {}).get("xometry_quote")
        own = (xres.get(v["base"], {}).get(quote) or {}).get("tiers", {})
        for tier in TIERS:
            pv, pb = fit.predict(fv, tier, fits=fits), fit.predict(fb, tier, fits=fits)
            ratio = pv["price"] / pb["price"]
            base_t = own.get(tier) or {}
            base_p = base_t.get("price")
            if base_p and qb > 1:
                base_p = base_p / qb ** qexp[tier]          # back to one piece
            est1 = base_p * ratio if base_p else pv["price"]
            days = (base_t.get("lead_days") or pb["prod_days"]) + (pv["prod_days"] - pb["prod_days"])
            m[f"{tier}_model_ratio"] = round(ratio, 3)
            m[f"{tier}_est_each_usd"] = round(est1, 2)
            m[f"{tier}_est_prod_days"] = round(days, 1)
            for q in v["qty"]:
                tot = est1 * q ** qexp[tier]
                s_log = fits[tier]["design"]["loo_rmse_log"]
                lo, ex, hi = lead_from_bd(round(days) + XSHIP[tier], round(days) + XSHIP[tier],
                                          round(days + fits[tier]["design"]["days_loo_rmse"]) + XSHIP[tier] + 2)
                sp, sn = safety(v["base"], True, "simplified: " + v["why"][:160])
                opt.append(row(
                    option_id=f"MP-{v['vid']}-xometry-{tier}-q{q}-predicted",
                    description=f"{v['vid']} (simplified {v['base']}): CNC at Xometry, {tier.replace('_', ' ')} tier, "
                                f"predicted from the fit (fit.py) and {v['base']}'s own quote",
                    vendor="Xometry", part_numbers=v["base"], qty=q,
                    cost_low_usd=tot * math.exp(-s_log), cost_exp_usd=tot, cost_high_usd=tot * math.exp(s_log),
                    lead_days_low=lo, lead_days_exp=ex, lead_days_high=hi,
                    byu_hours=round(0.25 + (0.25 if b.get("seal") == "True" else 0) + v["byu_min"] / 60, 2),
                    safety_pass=sp, safety_notes=sn,
                    function_metrics=jdump({"variant": v["vid"], "route": "CNC, simplified, as drawn (predicted)",
                                            "fits_quoted": True, "xometry_tier": tier,
                                            "stock_volume": f"{stock:.1f} cm3",
                                            "removed_volume": f"{stock - part:.1f} cm3", "setups": mill + lathe,
                                            "setups_as_drawn": m["base_setups"], "features": m["features"],
                                            "cam_min_freecad": f"{cam_each:.1f} min",
                                            "tightest_tol": f"±{tol_of(cfg):g} in", "threads_at_vendor": thr,
                                            "byu_steps_min": v["byu_min"], "state": b["state"],
                                            "need_by": b["need_by"],
                                            "meets_need": bool(ex <= int(num(b["need_days"], 99)))}),
                    status="estimate",
                    source_url=f"desktop-lpbf/pareto/outsourced-parts/out/variants.csv; out/fit.json; "
                               f"out/step/{v['vid']}.step; out/drawings/{v['vid']}.pdf",
                    read_utc="2026-12-12",
                    notes=f"model ratio {ratio:.2f} on {v['base']}'s {quote} {tier} price"
                          + (f"; quantity curve q^{qexp[tier]:.2f}" if q > 1 else "")
                          + f"; BYU: {m['byu_steps'][:300]}"))
        vrows.append(m)
    write_csv(OUT / "variants.csv", vrows)
    write_csv(OUT / "predicted_options.csv", opt, COLS)
    json.dump(dict(qty_exponent=qexp, by_card=qexp_cards), open(OUT / "qty_curve.json", "w"), indent=1)
    for m in vrows:
        print(f"{m['vid']:10s} setups {m['base_setups']}->{m['setups']} cam {m['base_cam_min_freecad']}->"
              f"{m['cam_min_freecad']} tol {m['base_tol_in']}->{m['tol_in']} thr {m['base_threads']}->"
              f"{m['tapped_at_vendor']} | econ {m['economy_est_each_usd']} std {m['standard_est_each_usd']} "
              f"exp {m['expedite_est_each_usd']} | ratios {m['economy_model_ratio']} {m['standard_model_ratio']} "
              f"{m['expedite_model_ratio']}")
    print("qty exponents", qexp)


if __name__ == "__main__":
    main()
