"""A price model for OSH Cut's laser-cut (and bent) parts, so the optimizer can price a flat variant nobody quoted
(issue 391): a bigger deck for a bigger plate, a thicker gusset, one more bend.

Data, all OSH Cut Standard lead, read 2026-12-11 by the flat study (fast-track/quotes/quotes.csv): "set", the line
price of each part in the one 45-file cart of the flat set (04:23 UTC; 04:34 at 2 of each), which is how the flat set
would be ordered; and "one-part", each part in a cart of its own through the public API (03:34-03:58 UTC), the cart's
Standard total with OSH Cut's $2.55 order charge in it. Only parts at quantity 1 are fitted; quantity is a separate
factor. Each part's geometry is OSH Cut's own read of the upload (fast-track/quotes/oshcut/<part>.json,
get_part_after): thickness and material, the box of the flat outline, the cut length (every contour and hole),
pierces, taps, countersinks and bends.

Model, in dollars, non-negative least squares weighted by 1/price (so it fits relative error):
    price = c0 + c_al (box area x t, in3, aluminum) + c_ss (the same, stainless) + c_cut_t (cut length x t, in2)
            + c_cut (cut length, in) + c_pierce pierces + c_tap taps + c_csk countersinks + c_bend bends
with its leave-one-out error. The one-part model is then checked against the five one-part carts this study read on
Dec 12 (oshcut_more.py, oshcut_cube.py), which it never saw.

    python desktop-lpbf/pareto/outsourced-parts/fit_flat.py            -> out/fit_flat.json, out/fit_flat.md
    python desktop-lpbf/pareto/outsourced-parts/fit_flat.py geometry   # first re-reads OSH Cut's geometry of the five
                                                                          Dec 12 uploads (draft carts, no quote)
"""
from __future__ import annotations

import csv
import json
import math
import sys

import numpy as np
from scipy.optimize import nnls

from common import FT, OUT

QUOTES = FT / "quotes"
TERMS = ("c0", "c_al", "c_ss", "c_cut_t", "c_cut", "c_pierce", "c_tap", "c_csk", "c_bend")
ORDER_CHARGE = 2.55       # OSH Cut's Standard order charge (options.csv MP-order-oshcut-standard)


def geometry(a):
    """the features from OSH Cut's read of one part (a get_part / summary record)"""
    t = a["material"]["thickness_in"]
    holes = a.get("holes") or []
    cont = a.get("other_contours") or []
    outer = [c for c in cont if c.get("shape") == "outer"]
    if not outer:
        return None
    bb = outer[0]["bbox_in"]
    area = (bb["max"]["x"] - bb["min"]["x"]) * (bb["max"]["y"] - bb["min"]["y"])
    cut = sum(c.get("length_in", 0.0) for c in cont) + sum(math.pi * h.get("diameter_in", 0.0) for h in holes)
    return dict(t_in=t, material=a["material"]["name"], area_in2=round(area, 3), cut_in=round(cut, 2),
                pierces=len(cont) + len(holes), n_tap=sum(h["hole_type"] == "HOLE_TYPE_TAP" for h in holes),
                n_csk=sum(h["hole_type"] == "HOLE_TYPE_COUNTERSINK" for h in holes), n_bend=len(a.get("bends") or []),
                stainless=int("Stainless" in a["material"]["name"]))


def x_of(g):
    v = g["area_in2"] * g["t_in"]
    return [1.0, v * (1 - g["stainless"]), v * g["stainless"], g["cut_in"] * g["t_in"], g["cut_in"], g["pierces"],
            g["n_tap"], g["n_csk"], g["n_bend"]]


def record_of(pid):
    p = QUOTES / "oshcut" / f"{pid}.json"
    if not p.exists():
        return None
    st = json.loads(p.read_text())["steps"]
    return geometry(st.get("get_part_after") or st["get_part"])


def dataset():
    rows = list(csv.DictReader(open(QUOTES / "quotes.csv", newline="")))
    out = {"set": [], "set_qty2": [], "one_part": []}
    for r in rows:
        if r["site"] != "OSH Cut" or r["option"] != "Standard":
            continue
        when = r["date_read_utc"]
        if when.startswith("2026-12-11T04:23"):
            key = "set"
        elif when.startswith("2026-12-11T04:34"):
            key = "set_qty2"
        elif "re-run on flat_a files" in r["note"] or "flat_b" in r["note"]:
            key = "one_part"
        else:
            continue
        g = record_of(r["part"])
        if g is None:
            continue
        q = int(float(r["qty"] or 1))
        out[key].append(dict(pid=r["part"], qty=q, price=float(r["price_usd"]), unit=float(r["price_usd"]) / q, **g))
    return out


def fit(data, y_key):
    D = [d for d in data if d["qty"] == 1]
    X = np.array([x_of(d) for d in D])
    y = np.array([d[y_key] for d in D])
    w = 1.0 / y
    b, _ = nnls(X * w[:, None], y * w)
    loo = []
    for i in range(len(D)):
        m = np.ones(len(D), bool)
        m[i] = False
        bi, _ = nnls(X[m] * w[m][:, None], y[m] * w[m])
        loo.append(float(X[i] @ bi / y[i] - 1))
    a = np.abs(loo)
    return dict(coef=dict(zip(TERMS, [round(float(v), 4) for v in b])), n=len(D),
                price_range_usd=(round(float(y.min()), 2), round(float(y.max()), 2)),
                loo_median_abs_pct=round(100 * float(np.median(a)), 1),
                loo_p90_abs_pct=round(100 * float(np.percentile(a, 90)), 1),
                loo_median_signed_pct=round(100 * float(np.median(loo)), 1),
                loo=[dict(pid=d["pid"], price=d[y_key], loo_err_pct=round(100 * e, 1)) for d, e in zip(D, loo)])


def predict(coef, g):
    return float(np.array(x_of(g)) @ np.array([coef[k] for k in TERMS]))


def refresh_geometry():
    """OSH Cut's read of the five Dec 12 uploads, one at a time at quantity 1: a draft cart and its summary, nothing
    quoted or ordered. Saved into their records as osh_geometry; taps and countersinks are counted from the features
    the quote set"""
    sys.path.insert(0, str(FT / "lean"))
    import oshcut_lean_cart as L
    import oshcut_cube as OC
    import oshcut_more as OM
    files = {"MK-09g-F": (OUT / "flat" / "MK-09g-F.dxf", OM.SHEET_6061_375),
             "MK-15d": (OUT / "flat" / "MK-15d.step", OM.SHEET_5052_080)}
    for p in OC.build():
        files[p["vid"]] = (p["path"], p["mid"])
    for name in ("oshcut_more.json", "oshcut_cube.json"):
        path = OUT / "oshcut" / name
        rec = json.loads(path.read_text())
        for vid, o in rec["parts"].items():
            f, mid = files[vid]
            c = L.create([dict(pid=vid, file=f.name, path=f, mid=mid, qty=1)])
            g = geometry(L.summary(c["parts"][0]["part_id"]))
            app = (o.get("features") or {}).get("applied") or {}
            g["n_tap"] = sum(v for k, v in app.items() if k.startswith("tap"))
            g["n_csk"] = sum(v for k, v in app.items() if k.startswith("csk"))
            o["osh_geometry"] = g
        path.write_text(json.dumps(rec, indent=1))


def dec12_checks(coef, qty2_ratio):
    """the five one-part carts read on Dec 12; MK-09g's cart was 2 of it: c0 + 2 x the set cart's quantity-2 unit
    ratio x the rest"""
    out = []
    for name in ("oshcut_more.json", "oshcut_cube.json"):
        rec = json.loads((OUT / "oshcut" / name).read_text())
        for vid, o in rec["parts"].items():
            q = o.get("quote") or {}
            std = next((x["total_usd"] for x in q.get("lead_options", []) if x["name"] == "Standard"), None)
            g = o.get("osh_geometry")
            if std is None or g is None:
                out.append(dict(part=vid, standard_usd=std, note="no OSH Cut geometry saved with this record"))
                continue
            one = predict(coef, g)
            n = o.get("qty") or 1
            pr = one if n == 1 else coef["c0"] + n * qty2_ratio * (one - coef["c0"])
            out.append(dict(part=vid, qty=n, standard_usd=std, predicted_usd=round(pr, 2),
                            err_pct=round(100 * (pr / std - 1), 1), geometry=g))
    return out


def main():
    if "geometry" in sys.argv[1:]:
        refresh_geometry()
    data = dataset()
    res = dict(note=" ".join(__doc__.split("\n\n")[1:3]).replace("\n", " "), terms=TERMS)
    res["set"] = fit(data["set"], "unit")
    res["one_part"] = fit(data["one_part"], "price")
    one = {d["pid"]: d["unit"] for d in data["set"] if d["qty"] == 1}
    r2 = [d["unit"] / one[d["pid"]] for d in data["set_qty2"] if d["pid"] in one and d["qty"] == 2]
    res["set_qty2_unit_ratio"] = dict(n=len(r2), median=round(float(np.median(r2)), 3),
                                      range=(round(min(r2), 3), round(max(r2), 3)))
    op = {d["pid"]: d["price"] - ORDER_CHARGE for d in data["one_part"] if d["qty"] == 1}
    prem = [op[d["pid"]] / d["unit"] for d in data["set"] if d["pid"] in op and d["qty"] == 1]
    res["one_part_over_set_line"] = dict(n=len(prem), median=round(float(np.median(prem)), 3),
                                         range=(round(min(prem), 3), round(max(prem), 3)))
    res["dec12_one_part_checks"] = dec12_checks(res["one_part"]["coef"], res["set_qty2_unit_ratio"]["median"])
    (OUT / "fit_flat.json").write_text(json.dumps(res, indent=1))
    md = ["# OSH Cut price model for laser-cut parts (issue 391)", "", res["note"], "",
          "| model | parts at qty 1 | c0 ($) | aluminum ($/in3) | stainless ($/in3) | cut x t ($/in2) | cut ($/in) "
          "| pierce ($) | tap ($) | countersink ($) | bend ($) | leave-one-out median error | 90th percentile |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, lab in (("set", "line price in the set cart"), ("one_part", "one-part cart, total")):
        c = res[k]["coef"]
        md.append(f"| {lab} | {res[k]['n']} | " + " | ".join(f"{c[x]:.2f}" for x in TERMS) +
                  f" | {res[k]['loo_median_abs_pct']} % | {res[k]['loo_p90_abs_pct']} % |")
    q2, pr = res["set_qty2_unit_ratio"], res["one_part_over_set_line"]
    md += ["", f"Quantity: at 2 of each, the set cart's unit price is ×{q2['median']} of the same part at 1 (median of "
               f"{q2['n']} parts, {q2['range'][0]} to {q2['range'][1]}).",
           f"A part in a cart of its own, less the order charge, costs ×{pr['median']} its line in the set cart (median "
           f"of {pr['n']}, {pr['range'][0]} to {pr['range'][1]}). OSH Cut prices a cart as a whole, so a part added to "
           "the set's order costs less than it does alone.", "",
           "## Out of sample: the one-part carts read on Dec 12", "",
           "| part | qty | OSH Cut Standard | predicted | error |", "|---|---:|---:|---:|---:|"]
    for c in res["dec12_one_part_checks"]:
        if "predicted_usd" in c:
            md.append(f"| {c['part']} | {c['qty']} | ${c['standard_usd']:.2f} | ${c['predicted_usd']:.2f} | "
                      f"{c['err_pct']:+.0f} % |")
        else:
            md.append(f"| {c['part']} | | {c['standard_usd']} | | {c['note']} |")
    (OUT / "fit_flat.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[4:]))


if __name__ == "__main__":
    main()
