#!/usr/bin/env python3
"""Landed and all-in cost of Tianhong Laser's own small LPBF machines, bought from the maker (or another reseller), on
commercial.py's basis, beside the Mastrex MX100. Writes
  out/landed.md     the tables tianhong/README.md quotes
  out/landed.csv    every cost line and time step, low / expected / high, by air and by ocean

Every Tianhong option is evaluated by commercial.evaluate(), the function that writes options.csv, so the totals here
are the totals in options.csv. commercial.py costs a new machine from abroad by air only; this script also runs
ocean, which options.csv doesn't carry. The duty split comes from listings_tianhong.DUTY (read 2026-12-13).
Run: python3 tianhong/landed.py   (from desktop-lpbf/pareto/commercial)
"""
import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import commercial as c  # noqa: E402
from listings import LISTINGS  # noqa: E402
from tianhong.fx import CNY_PER_USD, ECB_DATE  # noqa: E402
from tianhong.listings_tianhong import DUTY, EXTRAS, LISTINGS_TH, MASTREX  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
BY_ID = {r["id"]: r for r in LISTINGS}
LINES = ["machine", "freight", "imp", "rigging", "electrical", "install", "software", "gas_hookup", "lab_safety",
         "consumables", "tax", "contingency", "labor", "total"]
NAMES = {"machine": "Machine (price as listed, x the price-basis factor)",
         "freight": "Freight, door to CB 154's dock",
         "imp": "Duty, MPF, HMF (ocean) and the customs broker",
         "rigging": "Rigging into CB 154",
         "electrical": "Facilities electrical",
         "install": "Install and commissioning visit",
         "software": "Build-preparation software",
         "gas_hookup": "Argon regulator and flowmeter",
         "lab_safety": "Lab-side safety items the gate assumes",
         "consumables": "Argon, powder, plates and filters for the first builds",
         "tax": "Provo sales and use tax (7.45 %) on goods",
         "contingency": "Contingency",
         "labor": "BYU labor at $30/h",
         "total": "All-in (commercial.py's total)"}


def money(x):
    return f"${x:,.0f}"


def r500(x):
    return c.r500(x)


def rows_for(r, mode):
    e = c.evaluate(r, mode)
    return e


def main():
    out_rows, md = [], []
    mx = BY_ID["N-MX100"]
    e_mx = c.evaluate(mx)
    cases = [("N-MX100", "Mastrex MX100, bought in the US", mx, "domestic", e_mx),
             ("N-MX120", "Mastrex MX120, bought in the US", BY_ID["N-MX120"], "domestic", c.evaluate(BY_ID["N-MX120"]))]
    for r in LISTINGS_TH:
        for mode in ("air", "ocean"):
            cases.append((f"{r['id']}-{mode}", f"{r['make']} {r['model']}, {r['seller_short']}, by {mode}", r, mode,
                          c.evaluate(r, mode)))
    for oid, label, r, mode, e in cases:
        for k in LINES + ["field_eval", "exhaust"]:
            out_rows.append(dict(case=oid, line=k, low=round(e[k][0]), exp=round(e[k][1]), high=round(e[k][2])))
        for k in ("po", "seller", "transit", "in_hand", "el_days", "ready", "first"):
            out_rows.append(dict(case=oid, line=k + "_days", low=round(e[k][0]), exp=round(e[k][1]), high=round(e[k][2])))
        out_rows.append(dict(case=oid, line="first_print_weeks", low=round(e["first_wk"][0], 1),
                             exp=round(e["first_wk"][1], 1), high=round(e["first_wk"][2], 1)))

    # ---- the landed-cost table: price to dock, then the all-in, expected values with the low-high range
    head = "| Line | " + " | ".join(f"`{oid}`" for oid, *_ in cases) + " |"
    md += ["Expected values; the low-high range is in `landed.csv`. Exact dollars here (the README rounds to $500).", "",
           head, "|---|" + "---|" * len(cases)]
    for k in LINES:
        md.append(f"| {NAMES[k]} | " + " | ".join(money(e[k][1]) for *_, e in cases) + " |")
    md.append("| Landed at CB 154's dock (machine, freight, duty and fees), low-high | " +
              " | ".join(f"{money(sum(e[k][0] for k in ('machine', 'freight', 'imp')))}-"
                         f"{money(sum(e[k][2] for k in ('machine', 'freight', 'imp')))}" for *_, e in cases) + " |")
    md.append("| Landed at CB 154's dock, expected | " +
              " | ".join(money(sum(e[k][1] for k in ("machine", "freight", "imp"))) for *_, e in cases) + " |")
    md.append("| All-in, low-high | " + " | ".join(f"{money(e['total'][0])}-{money(e['total'][2])}" for *_, e in cases)
              + " |")
    md.append("| Outside the total: field evaluation, exhaust run | " +
              " | ".join(f"{money(e['field_eval'][1])} + {money(e['exhaust'][1])}" for *_, e in cases) + " |")
    md.append("| Machine in hand, days from the order (exp.) | " + " | ".join(f"{e['in_hand'][1]:.0f}" for *_, e in cases)
              + " |")
    md.append("| First print, weeks (low / exp / high, holidays not counted) | " +
              " | ".join(f"{e['first_wk'][0]:.1f} / {e['first_wk'][1]:.1f} / {e['first_wk'][2]:.1f}" for *_, e in cases)
              + " |")

    # ---- duty split on each direct import's expected machine value
    md += ["", "Duty on a China-origin machine under HTS " + DUTY["hts"] + ", expected rate split (read 2026-12-13; "
           "sources in the README):", "", "| Part | Rate | On the LM-M100D Lite at its expected value |", "|---|---|---|"]
    first = next(e for oid, label, r, mode, e in cases if r in LISTINGS_TH)
    for name, rate, src in DUTY["parts"]:
        md.append(f"| {name} | {rate:.1%} | {money(first['machine'][1] * rate)} |")
    md.append(f"| Total in commercial.py (low / exp / high) | {c.IMPORT_RATE['CN'][0]:.1%} / {c.IMPORT_RATE['CN'][1]:.1%} / "
              f"{c.IMPORT_RATE['CN'][2]:.1%} | {money(first['machine'][1] * c.IMPORT_RATE['CN'][1])} |")

    # ---- what a direct import costs beyond commercial.py's basis (this study's estimates, not in options.csv)
    md += ["", "Direct-import items commercial.py's basis doesn't carry (this study's estimates; not in `options.csv`):", "",
           "| Item | Low | Expected | High | Why |", "|---|---|---|---|---|"]
    tot = [0, 0, 0]
    for name, lo, ex, hi, why in EXTRAS:
        md.append(f"| {name} | {money(lo)} | {money(ex)} | {money(hi)} | {why} |")
        tot = [tot[0] + lo, tot[1] + ex, tot[2] + hi]
    md.append(f"| Sum | {money(tot[0])} | {money(tot[1])} | {money(tot[2])} | |")
    adjusted = {}
    for oid, label, r, mode, e in cases:
        if r in LISTINGS_TH:
            adj = [e["total"][i] + tot[i] * (1 + e["cont_k"]) for i in range(3)]
            adjusted[oid] = adj
            out_rows.append(dict(case=oid, line="total_with_extras", low=round(adj[0]), exp=round(adj[1]),
                                 high=round(adj[2])))
            tw = MASTREX[r["mastrex_twin"]]
            if mode == "air" and tw["id"]:
                et = c.evaluate(BY_ID[tw["id"]])
                md.append(f"\n`{oid}` with these items (and {e['cont_k']:.0%} contingency on them): {money(adj[0])} / "
                          f"{money(adj[1])} / {money(adj[2])}; the Mastrex {r['mastrex_twin']} (`{tw['id']}`) is "
                          f"{money(et['total'][0])} / {money(et['total'][1])} / {money(et['total'][2])}.")

    # ---- markup: Mastrex's list price against the maker's price and against landed cost
    md += ["", "Mastrex's list price against the maker's own price for the same machine (expected values):", ""]
    for oid, label, r, mode, e in cases:
        if r in LISTINGS_TH and mode == "air" and r.get("mastrex_twin"):
            tw = MASTREX[r["mastrex_twin"]]
            p = r["price"]
            duty = p * c.IMPORT_RATE["CN"][1]
            fees = min(max(p * c.MPF[0], c.MPF[1]), c.MPF[2]) + c.BROKER[1]
            landed = p + duty + fees + e["freight"][1]
            left = tw["price"] - landed
            head = (f"- `{r['id']}` ({r['model']}) against the Mastrex {r['mastrex_twin']} (${tw['price']:,.0f} list): "
                    f"the maker asks {money(p)} FOB ({p * CNY_PER_USD:,.0f} CNY at the ECB rate of {ECB_DATE}), so "
                    f"Mastrex's list is {tw['price'] / p:.2f} times it. Landed at CB 154's dock by air (40 % duty, MPF, "
                    f"broker, freight) the maker's one-unit price comes to about {money(landed)}, ")
            if left >= 0:
                md.append(head + f"which leaves {money(left)} ({left / tw['price']:.0%} of Mastrex's list) for "
                          "Mastrex's US freight, install, training, warranty, support and margin, if Mastrex pays the "
                          "maker's one-unit price and the same duty.")
            else:
                md.append(head + f"{money(-left)} more than Mastrex's list, so Mastrex must pay the maker less than its "
                          "one-unit price (the maker's own ladder goes down for larger orders).")
    # ---- sensitivity: a lower ask for the LM-M100D Lite on the maker's Made-in-China showroom (prices 116, 117)
    base = next(r for r in LISTINGS_TH if r["id"] == "N-TH-M100DL")
    low_ask = dict(base, price=15000)
    ev_b, ev_l = c.evaluate(base), c.evaluate(low_ask)
    md += ["", "Sensitivity: the maker's Made-in-China showroom asks US$15,000 for an LM-M100D Lite listing that it "
           "describes with a 200 W laser (prices 116, 117). Costed the same way, by air:", "",
           "| Price used | All-in, low / expected / high | Change, expected | With the direct-import items, expected |",
           "|---|---|---|---|",
           f"| $18,000 (Alibaba, 300 W; `options.csv`) | {money(ev_b['total'][0])} / {money(ev_b['total'][1])} / "
           f"{money(ev_b['total'][2])} | | {money(ev_b['total'][1] + tot[1] * (1 + ev_b['cont_k']))} |",
           f"| $15,000 (Made-in-China, 200 W) | {money(ev_l['total'][0])} / {money(ev_l['total'][1])} / "
           f"{money(ev_l['total'][2])} | -{money(ev_b['total'][1] - ev_l['total'][1])} | "
           f"{money(ev_l['total'][1] + tot[1] * (1 + ev_l['cont_k']))} |"]
    out_rows.append(dict(case="N-TH-M100DL-air-at-15000", line="total", low=round(ev_l["total"][0]),
                         exp=round(ev_l["total"][1]), high=round(ev_l["total"][2])))
    with open(OUT / "landed.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["case", "line", "low", "exp", "high"])
        w.writeheader()
        w.writerows(out_rows)
    (OUT / "landed.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
