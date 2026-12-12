"""Price and lead-time fits against material removal and complexity (issue 391, task 2).

Data: PR 379's Xometry quotes (fab/out/xometry/results/*.json, each part's latest quote), one row per piece and tier,
quoted with the drawing's callouts. Pieces with an FT-1 quantity over 1 enter as their qty-1 card prices
(xometry-quotes.csv); sheet-metal pieces and the PEEK and 304 pieces are fitted with indicator terms.

Model, per tier (economy, domestic economy, standard, expedite), ordinary least squares on log price ("design", the
one predict() uses; "full" adds ln(1 + features), "small" keeps removed volume, setups, CAM minutes and tightness):
    ln(price) = b0 + b1 ln(1 + stock_cm3) + b2 ln(1 + removed_cm3) + b3 setups + b4 ln(1 + cam_min)
                + b5 threads/10 + b6 tight + b7 sheet + b8 non_aluminum
where tight = 1 for a callout of ±0.001 in or tighter (Xometry's "tighter than ±.005" bands; ±0.002 counts 0.5), and
cam_min is one piece's FreeCAD CAM cycle time for its posted mill setups plus the lathe and hand estimates
(inventory.csv, from fab/out/hours.csv, divided by the piece's quantity).
Production days are fitted the same way, linear. Leave-one-out errors are given for both, and a smaller model with
removed volume, setups, CAM minutes and tightness alone is fitted next to the full one to show how much each adds.

    python desktop-lpbf/pareto/outsourced-parts/fit.py   -> out/fit.json, out/fit.md, out/fit_data.csv
Use predict(features, tier) from another script to price an unquoted variant.
"""
from __future__ import annotations

import glob
import json
import math

import numpy as np

from common import FAB, OUT, num, read_csv, write_csv

TIERS = ("economy", "domestic_economy", "standard", "expedite")
FULL = ["ln_removed", "ln_stock", "setups", "ln_cam", "ln_features", "threads10", "tight", "sheet", "non_al"]
DESIGN = ["ln_stock", "ln_removed", "setups", "ln_cam", "threads10", "tight", "sheet", "non_al"]   # predict() default
SMALL = ["ln_removed", "setups", "ln_cam", "tight"]
MODELS = (("design", DESIGN), ("full", FULL), ("small", SMALL))


def feats(i: dict, *, tol_in=None, threads=None, setups=None, cam_min=None, removed=None, stock=None,
          features=None, sheet=None, non_al=None) -> dict:
    """the regressors for one piece (i: an inventory.csv row), with any of them overridden for a variant"""
    t = tol_in if tol_in is not None else num(i.get("tol_in"), 0.005)
    tight = 1.0 if t <= 0.001 + 1e-9 else (0.5 if t <= 0.002 + 1e-9 else 0.0)
    q = max(num(i.get("qty"), 1) or 1, 1)
    cm = cam_min if cam_min is not None else (num(i.get("cam_min_freecad_each"), 0) + num(i.get("lathe_min_each"), 0)
                                              + num(i.get("manual_min"), 0) / q)
    rem = removed if removed is not None else num(i.get("removed_cm3"), 0) or 0.0
    st = stock if stock is not None else num(i.get("stock_cm3"), 0) or num(i.get("part_cm3"), 0) or 0.0
    su = setups if setups is not None else num(i.get("setups"), 0)
    nf = features if features is not None else num(i.get("n_features"), 0) + num(i.get("n_holes"), 0)
    th = threads if threads is not None else num(i.get("threads"), 0)
    mat = (i.get("material") or "").lower()
    sh = sheet if sheet is not None else float("sheet" in (i.get("fab_route") or "").lower())
    na = non_al if non_al is not None else float(("304" in mat) or ("peek" in mat) or ("macor" in mat))
    return dict(ln_removed=math.log1p(max(rem, 0.0)), ln_stock=math.log1p(st), setups=su, ln_cam=math.log1p(cm),
                ln_features=math.log1p(nf), threads10=th / 10.0, tight=tight, sheet=sh, non_al=na)


def ols(X, y):
    A = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ beta
    H = A @ np.linalg.pinv(A.T @ A) @ A.T
    loo = (y - pred) / np.clip(1 - np.diag(H), 1e-6, None)
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return beta, pred, loo, 1 - ss_res / ss_tot


def data():
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    xq = {r["piece"]: r for r in read_csv(FAB / "out" / "xometry-quotes.csv")}
    rows = []
    for f in sorted(glob.glob(str(FAB / "out" / "xometry" / "results" / "*.json"))):
        res = json.load(open(f))
        own = res.get("own") or {}
        q = own.get("quote")
        for part, rec in (own.get("parts") or {}).items():
            pid = part.replace(".step", "")
            x = xq.get(pid)
            if not x or x["xometry_quote"] != q or pid not in inv:
                continue
            qty = rec.get("qty") or 1
            for tier, t in (rec.get("tiers") or {}).items():
                if tier not in TIERS or not t.get("price"):
                    continue
                price = t["price"]
                if qty > 1:
                    # use the qty-1 card where this tier was a card; otherwise skip the multi-quantity piece
                    card = {x["xometry_least_tier"]: "least", x["xometry_standard_tier"]: "standard",
                            x["xometry_fastest_tier"]: "fastest"}.get(tier)
                    p1 = num(x.get(f"xometry_qty1_{card}_usd")) if card else None
                    if not p1:
                        continue
                    price = p1
                rows.append(dict(pid=pid, tier=tier, price=price, prod_days=t["lead_days"], qty_ft1=qty,
                                 selectable=t.get("selectable"), quote=q, **feats(inv[pid])))
    return rows


def fit_all(rows):
    out = {}
    for tier in TIERS:
        rs = [r for r in rows if r["tier"] == tier]
        if len(rs) < 15:
            continue
        y = np.log(np.array([r["price"] for r in rs]))
        yd = np.array([float(r["prod_days"]) for r in rs])
        res = {"n": len(rs)}
        for name, cols in MODELS:
            X = np.array([[r[c] for c in cols] for r in rs])
            beta, pred, loo, r2 = ols(X, y)
            bd, pd_, lood, r2d = ols(X, yd)
            res[name] = dict(cols=cols, beta=[round(float(b), 5) for b in beta], r2=round(r2, 3),
                             loo_rmse_log=round(float(np.sqrt((loo ** 2).mean())), 4),
                             loo_median_abs_pct=round(float(np.median(np.abs(np.expm1(loo)))) * 100, 1),
                             days_beta=[round(float(b), 4) for b in bd], days_r2=round(r2d, 3),
                             days_loo_rmse=round(float(np.sqrt((lood ** 2).mean())), 2))
        res["price_min"], res["price_median"], res["price_max"] = (round(float(np.exp(y).min()), 2),
                                                                   round(float(np.median(np.exp(y))), 2),
                                                                   round(float(np.exp(y).max()), 2))
        res["days_median"] = float(np.median(yd))
        out[tier] = res
    return out


def predict(f: dict, tier: str, model: str = "design", fits: dict | None = None):
    """price ($) and production business days for regressors f (from feats())"""
    fits = fits or json.load(open(OUT / "fit.json"))["fits"]
    m = fits[tier][model]
    x = [1.0] + [f[c] for c in m["cols"]]
    price = math.exp(sum(b * v for b, v in zip(m["beta"], x)))
    days = sum(b * v for b, v in zip(m["days_beta"], x))
    s = m["loo_rmse_log"]
    return dict(price=price, price_low=price * math.exp(-s), price_high=price * math.exp(s),
                prod_days=max(1.0, days), prod_days_high=max(1.0, days + m["days_loo_rmse"]))


def main():
    rows = data()
    write_csv(OUT / "fit_data.csv", rows)
    fits = fit_all(rows)
    json.dump(dict(model=__doc__.split("Model,")[1].split("Use predict")[0].strip(), fits=fits), open(OUT / "fit.json", "w"),
              indent=1)
    lines = ["# Xometry price and lead fits (fit.py)", "",
             f"{len({r['pid'] for r in rows})} pieces, {len(rows)} piece-tier prices from PR 379's quotes.", "",
             "| Tier | n | Model | R² (ln price) | LOO RMSE (ln) | LOO median abs. error | Days R² | Days LOO RMSE |",
             "|---|---:|---|---:|---:|---:|---:|---:|"]
    for tier, res in fits.items():
        for name, _ in MODELS:
            m = res[name]
            lines.append(f"| {tier} | {res['n']} | {name} | {m['r2']} | {m['loo_rmse_log']} | "
                         f"{m['loo_median_abs_pct']} % | {m['days_r2']} | {m['days_loo_rmse']} |")
    lines += ["", "Coefficients (ln price; intercept first):", ""]
    for tier, res in fits.items():
        for name, _ in MODELS:
            m = res[name]
            lines.append(f"- {tier}, {name}: " + ", ".join(f"{c} {b:+.3f}" for c, b in
                                                           zip(["const"] + m["cols"], m["beta"])))
    open(OUT / "fit.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
