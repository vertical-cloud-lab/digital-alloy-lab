"""The $35,000 check for the corrected Jan 4 list: called by jan4_final.py, writes shop/out/jan4-cap.md and .json.

The plan it adds up is: what is already paid (budget-35k/bought.csv), what is committed, every line to buy, every
line on hold (it is bought when its hold clears), every line that still needs a part named (at its estimate), and
the conditional lines `cap.json` names as part of the plan (one chiller, one window). Shipping, sales tax and
tariffs are modeled per vendor order, low and high; `cap.json` holds the model's classes, rates and notes, the menu
of cuts and the buys that are outside the plan.
"""
import csv
import json


def money(v):
    return f"${v:,.0f}"


def rng(lo, hi):
    return money(lo) if round(lo) == round(hi) else f"{money(lo)} to {money(hi)}"


def over(v, cap):
    d = v - cap
    return f"over by {money(d)}" if d > 0.5 else f"under by {money(-d)}"


def write(FT, rows, totals, cfg):
    cap = cfg["cap_usd"]
    by = {x["id"]: x for x in rows}
    paid = 0.0
    for r in csv.DictReader(open(FT / "budget-35k/bought.csv", newline="", encoding="utf-8")):
        if r["status"].strip() == "bought":
            paid += float(r["paid_usd"] or 0) + float(r["due_on_delivery_usd"] or 0)
    committed = sum(c["usd"] for c in cfg["committed"])

    def ext(x):
        if x["id"] in cfg.get("price_override", {}):
            return float(cfg["price_override"][x["id"]])
        return x["ext"] or 0.0

    plan = []
    for x in rows:
        st = x["status"]
        if st == "BUY" or st == "PICK":
            plan.append(x)
        elif st == "HOLD" and x["id"] not in cfg["hold_out"]:
            plan.append(x)
        elif st == "ONLY IF" and x["id"] in cfg["only_if_in"]:
            plan.append(x)
    for k in list(cfg["hold_out"]) + list(cfg["only_if_in"]):
        if k not in by:
            raise SystemExit(f"cap.json names {k}, which is not a line")

    def goods(sel):
        return sum(ext(x) for x in sel)

    def charges(sel):
        """(ship_lo, ship_hi, tax_hi, tariff_lo, tariff_hi, n_orders, flagged_goods) for a set of lines."""
        carts = {}
        for x in sel:
            carts.setdefault(x["cart"], []).append(x)
        s_lo = s_hi = tax = 0.0
        n = 0
        sh = cfg["ship"]
        for c, xs in carts.items():
            low = c.lower()
            if any(low.startswith(k) for k in sh["free"]):
                k = "free"
            elif any(low.startswith(k) for k in sh["freight"]):
                k = "freight"
            elif any(low.startswith(k) for k in sh["heavy"]):
                k = "heavy"
            else:
                k = "small"
            if k != "free":
                n += 1
            s_lo += sh["rate"][k][0]
            s_hi += sh["rate"][k][1]
            if any(low.startswith(k2) for k2 in cfg["tax"]["carts"]):
                tax += cfg["tax"]["rate"] * goods(xs)
        flagged = [x for x in sel if "tariff" in (x.get("lead") or "").lower()
                   or any(x["cart"].lower().startswith(k) for k in cfg["tariff"]["extra_carts"])]
        fg = goods(flagged)
        return s_lo, s_hi, tax, cfg["tariff"]["rate"][0] * fg, cfg["tariff"]["rate"][1] * fg, n, fg

    g_buy = goods([x for x in plan if x["status"] == "BUY"])
    g_hold = goods([x for x in plan if x["status"] == "HOLD"])
    g_pick = goods([x for x in plan if x["status"] == "PICK"])
    g_if = goods([x for x in plan if x["status"] == "ONLY IF"])
    s_lo, s_hi, tax, t_lo, t_hi, n_orders, fg = charges(plan)
    before = paid + committed + g_buy + g_hold + g_pick + g_if
    tot_lo = before + s_lo + t_lo
    tot_hi = before + s_hi + tax + t_hi

    sup_ids = [k for k in cfg["supplies"]["ids"] if k in by and by[k] in plan]
    g_sup = goods([by[k] for k in sup_ids])

    L = []
    P = L.append
    P("# FT-1: the Jan 4 list against the $35,000 cap\n")
    P("Written by `shop/jan4_cap.py` from `shop/out/jan4-final.csv` and `shop/jan4-final/cap.json`. Prices are rounded. "
      "Nothing here has been ordered, and the cuts are for Sterling to choose.\n")
    P("## Where the plan stands\n")
    P("| | amount | running total |\n|---|---:|---|")
    run = 0.0

    def row(label, v, note=""):
        nonlocal run
        run += v
        P(f"| {label} | {money(v)} | {money(run)} ({over(run, cap)}) {note}|")

    row("paid, or due on delivery, through Dec 22 (`budget-35k/bought.csv`)", paid)
    for c in cfg["committed"]:
        row(f"{c['what']} ({c['basis']})", c["usd"])
    n_buy = sum(1 for x in plan if x["status"] == "BUY")
    n_hold = sum(1 for x in plan if x["status"] == "HOLD")
    n_pick = sum(1 for x in plan if x["status"] == "PICK")
    row(f"to buy now: {n_buy} lines in the carts (`jan4-carts.md`)", g_buy)
    row(f"on hold, bought when each hold clears: {n_hold} lines", g_hold)
    row(f"needed, no part named yet: {n_pick} lines at their estimates", g_pick)
    row("one chiller (CW-5200) with its freight, and one chamber window", g_if)
    P(f"| **the plan, before shipping, tax and tariffs** | | **{money(before)} ({over(before, cap)})** |")
    P(f"| shipping on {n_orders} vendor orders | {rng(s_lo, s_hi)} | |")
    P(f"| sales tax on local and card purchases (7.45 %) | {rng(0, tax)} | |")
    P(f"| tariffs: an allowance on {money(fg)} of flagged goods | {rng(t_lo, t_hi)} | |")
    P(f"| **the plan, all in** | | **{rng(tot_lo, tot_hi)} ({over(tot_lo, cap)} to {over(tot_hi, cap).replace('over by ', '')})** |")
    P("")
    P(f"- Shipping: {cfg['ship']['note']}")
    P(f"- Tax: {cfg['tax']['note']}")
    P(f"- Tariffs: {cfg['tariff']['note']}")
    P(f"- Held lines left out because each is the alternative to another line: "
      + "; ".join(f"`{k}` ({v})" for k, v in cfg["hold_out"].items()) + ".")
    P(f"- Of the plan, {money(g_sup)} is {cfg['supplies']['title']}: the powder and its freight, the argon cylinder, "
      "glove bags, the Class D agent, coats, glasses and gloves, non-sparking tools, lockout parts, signs, greases "
      "and sealants. **Whether those count as hardware under the cap is the first thing to settle**: without them "
      f"the plan is {rng(tot_lo - g_sup, tot_hi - g_sup)}.\n")

    P("## A menu of cuts\n")
    P("Each saving is the goods' price; where a cut removes a whole vendor order its shipping is shown with it. "
      "**Recommended** marks the set Sterling took on Dec 30 (decision 1). The bench is applied to the list (`L102` "
      "dropped by decision 3), so it saves only its freight here; the rest of the set is held on the list (bought later, "
      "or only if EHS or a supplier can't help), so it still counts in the plan above and comes off here.\n")
    P("| cut | saves | what it costs us | recommended |\n|---|---:|---|---|")
    rec_lo = rec_hi = rest = 0.0
    cut_rows = []
    for c in cfg["cuts"]:
        for k in c["ids"]:
            if k not in by:
                raise SystemExit(f"cap.json cut {c['key']}: no line {k}")
        v = c.get("saving", goods([by[k] for k in c["ids"] if by[k] in plan]))
        sh = c.get("ship", [0, 0])
        txt = money(v) + (f" and {rng(sh[0], sh[1])} of freight" if sh[1] else "")
        lines = ", ".join(f"`{k}`" for k in c["ids"])
        P(f"| {c['title']}{' (' + lines + ')' if lines else ''} | {txt} | {c['costs']} | {'**yes**' if c['recommend'] else 'no'} |")
        if c["recommend"]:
            rec_lo += v + sh[0]
            rec_hi += v + sh[1]
        else:
            rest += v
        cut_rows.append(dict(key=c["key"], saves=round(v), recommend=c["recommend"]))
    a_lo, a_hi = tot_lo - rec_hi, tot_hi - rec_lo
    P("")
    both = goods([by[k] for c in cfg["cuts"] if c["recommend"] for k in c["ids"] if k in sup_ids])
    P(f"**With the recommended set** ({rng(rec_lo, rec_hi)}): {rng(a_lo, a_hi)} all in, "
      f"{over(a_lo, cap)} to {over(a_hi, cap).replace('over by ', '')}. So the recommended set alone does not reach "
      "the cap once shipping, tax and tariffs are in.\n")
    P("Two ways to close the rest. **Sterling took the first on Dec 30 (decision 1)**, accepting what is still over:\n")
    P(f"1. **Count the powder, gas and safety supplies outside the hardware cap.** Then the plan with the recommended "
      f"set is {rng(a_lo - g_sup + both, a_hi - g_sup + both)} ({over(a_lo - g_sup + both, cap)} to "
      f"{over(a_hi - g_sup + both, cap)}); the supplies in the recommended cuts are counted once.")
    P(f"2. **Take the cuts marked no as well** (about {money(rest)} more): {rng(a_lo - rest, a_hi - rest)} "
      f"({over(a_lo - rest, cap)} to {over(a_hi - rest, cap)}). I would not: each of them gives up something the "
      "audits asked for, as its row says.\n")
    P("The decision sheet (`audit-dec26/fixes/decisions.md`) carries the cuts as one decision with a date.\n")
    P("## Outside the plan: each needs its own yes\n")
    P("| buy | about | note |\n|---|---:|---|")
    for a in cfg["adds"]:
        P(f"| {a['title']} | {money(a['usd'])} | {a['note']} |")
    P("")
    (FT / "shop/out/jan4-cap.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    out = dict(cap_usd=cap, paid_usd=round(paid), committed_usd=round(committed), buy_usd=round(g_buy),
               hold_usd=round(g_hold), pick_usd=round(g_pick), only_if_in_plan_usd=round(g_if),
               plan_before_charges_usd=round(before), shipping_usd=[round(s_lo), round(s_hi)],
               tax_usd=[0, round(tax)], tariff_usd=[round(t_lo), round(t_hi)], tariff_flagged_goods_usd=round(fg),
               plan_all_in_usd=[round(tot_lo), round(tot_hi)], supplies_usd=round(g_sup), cuts=cut_rows,
               recommended_cuts_usd=[round(rec_lo), round(rec_hi)], after_recommended_usd=[round(a_lo), round(a_hi)])
    (FT / "shop/out/jan4-cap.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"cap: plan {money(before)} before charges; all in {rng(tot_lo, tot_hi)}; recommended cuts "
          f"{rng(rec_lo, rec_hi)}; after them {rng(a_lo, a_hi)}; supplies {money(g_sup)}")
