"""The best outside route for every made piece, from options.csv (issue 391).

For each piece in out/inventory.csv: the cheapest row of options.csv that is a vendor's quote (status "quote"), passes
safety (safety_pass yes or na), covers the piece's quantity (a row's qty at least the inventory's) and arrives in time
(lead_days_exp at most the piece's need_days, from the Dec 14 order day). Simplified variants count for their base
piece (part_numbers). Rows made in the lab (H2D prints, Macor by hand) are left out: this is the all-outside case.
Order-level charges are added once per vendor and lead option used (OSH Cut's cart charge, JLCCNC's UPS).

    python desktop-lpbf/pareto/outsourced-parts/best.py   -> out/best.csv, out/best.md
"""
from __future__ import annotations

import collections
import json

from common import HERE, OUT, num, read_csv, write_csv

STATES = ("S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V")
BASE = ("S1", "S2", "FT-0", "FT-1")          # the machine that prints its first part; FT-1T3 and FT-1V are add-ons
LAB = ("lab", "lab (H2D)")


def money(x):
    return "" if x == "" else f"{x:.2f}"


def route_of(r):
    m = json.loads(r["function_metrics"] or "{}")
    v = r["vendor"]
    if v == "Xometry":
        t = m.get("xometry_tier") or m.get("xometry_card") or "?"
        return f"Xometry CNC, {t.replace('_', ' ')}"
    if v == "OSH Cut":
        return "OSH Cut flat, " + r["option_id"].rsplit("-flat-", 1)[-1].replace("-", " ")
    return f"{v}, " + r["option_id"].split("-", 2)[-1][:40]


def main():
    inv = {r["pid"]: r for r in read_csv(OUT / "inventory.csv")}
    rows = [r for r in read_csv(HERE / "options.csv") if r["part_numbers"] in inv]
    fees = {(r["vendor"], r["option_id"]): r for r in read_csv(HERE / "options.csv") if r["part_numbers"] == "order"}
    by = collections.defaultdict(list)
    for r in rows:
        by[r["part_numbers"]].append(r)
    out = []
    for pid, i in inv.items():
        need_q = int(num(i["qty"], 1))
        need_d = int(num(i["need_days"], 99))
        cands = [r for r in by.get(pid, []) if r["vendor"] not in LAB and r["safety_pass"] != "no"
                 and num(r["qty"], 0) >= need_q and num(r["cost_exp_usd"])]
        quotes_any = [r for r in cands if r["status"] == "quote"]
        # the drawing's fits were in front of the vendor (Xometry as drawn or simplified, the flat parts); the rest
        # (JLCCNC and SendCutSend CNC from the model alone, the prints) are floors
        quotes = [r for r in quotes_any if json.loads(r["function_metrics"] or "{}").get("fits_quoted") is True]
        in_time = [r for r in quotes if int(num(r["lead_days_exp"], 999)) <= need_d]
        floor_in_time = [r for r in quotes_any if int(num(r["lead_days_exp"], 999)) <= need_d]
        key = lambda r: (num(r["cost_exp_usd"]), num(r["lead_days_exp"]))      # noqa: E731
        best = min(in_time, key=key) if in_time else None
        floor = min(floor_in_time, key=key) if floor_in_time else None
        cheap = min(quotes, key=key) if quotes else None
        fast = min(quotes, key=lambda r: (num(r["lead_days_exp"]), num(r["cost_exp_usd"]))) if quotes else None
        asdrawn = [r for r in quotes if r["vendor"] == "Xometry" and r["option_id"] == f"MP-{pid}-xometry-standard"]
        lab = [r for r in by.get(pid, []) if r["vendor"] in LAB]
        rec = dict(pid=pid, name=i["name"][:80], state=i["state"], qty=need_q, need_by=i["need_by"], need_days=need_d,
                   n_options=len(by.get(pid, [])), n_quotes=len(quotes))
        for tag, r in (("best", best), ("floor", floor), ("cheapest", cheap), ("fastest", fast)):
            rec[f"{tag}_option"] = r["option_id"] if r else ""
            rec[f"{tag}_route"] = route_of(r) if r else ""
            rec[f"{tag}_usd"] = num(r["cost_exp_usd"]) if r else ""
            rec[f"{tag}_lead_days"] = int(num(r["lead_days_exp"])) if r else ""
            rec[f"{tag}_byu_h"] = num(r["byu_hours"], 0) if r else ""
        rec["best_is_variant"] = bool(best and "-S" in best["option_id"].split("-xometry")[0][len(f"MP-{pid}"):])
        rec["xometry_standard_as_drawn_usd"] = num(asdrawn[0]["cost_exp_usd"]) if asdrawn else ""
        rec["lab_alternative"] = "; ".join(f"{r['option_id']} (${num(r['cost_exp_usd'], 0):.0f}, "
                                           f"{num(r['byu_hours'], 0):g} h)" for r in lab)
        out.append(rec)
    write_csv(OUT / "best.csv", out)

    # the price of the schedule: every need date moved by `shift` days, picked on the expected lead (exp) or on the
    # late end (high: the vendor's date plus two business days)
    trade = []
    for lead_col in ("lead_days_exp", "lead_days_high"):
        for shift in (-7, -5, -3, 0, 3, 5, 7, 10, 14):
            usd = h = 0.0
            miss, latest, osh = [], 0, set()
            for pid, i in inv.items():
                if i["state"] not in BASE:
                    continue
                need_q = int(num(i["qty"], 1))
                need_d = int(num(i["need_days"], 99)) + shift
                c = [r for r in by.get(pid, []) if r["vendor"] not in LAB and r["safety_pass"] != "no"
                     and num(r["qty"], 0) >= need_q and num(r["cost_exp_usd"]) and r["status"] == "quote"
                     and json.loads(r["function_metrics"] or "{}").get("fits_quoted") is True
                     and int(num(r[lead_col], 999)) <= need_d]
                if not c:
                    miss.append(pid)
                    continue
                r = min(c, key=lambda r: (num(r["cost_exp_usd"]), num(r[lead_col])))
                usd += num(r["cost_exp_usd"])
                h += num(r["byu_hours"], 0)
                latest = max(latest, int(num(r[lead_col])))
                if "-oshcut-flat-" in r["option_id"]:
                    osh.add("MP-order-oshcut-" + r["option_id"].rsplit("-flat-", 1)[-1])
            fee = sum(num(fees[("OSH Cut", k)]["cost_exp_usd"], 0) for k in osh if ("OSH Cut", k) in fees)
            trade.append(dict(lead=lead_col.replace("lead_days_", ""), shift_days=shift,
                              ft1_need="2027-01-06 %+d d" % shift, total_usd=round(usd + fee, 2), byu_h=round(h, 2),
                              latest_in_hand_day=latest, no_in_time_quote=" ".join(miss)))
    write_csv(OUT / "best_tradeoff.csv", trade)

    # totals by state, with the order-level charges for the vendor options the picks use
    def total(states, tag="best"):
        picked = [r for r in out if r["state"] in states and r[f"{tag}_option"]]
        usd = sum(r[f"{tag}_usd"] for r in picked)
        h = sum(r[f"{tag}_byu_h"] for r in picked)
        lead = max((r[f"{tag}_lead_days"] for r in picked), default=0)
        used = collections.Counter()
        for r in picked:
            oid = r[f"{tag}_option"]
            if "-oshcut-flat-" in oid:
                used[("OSH Cut", "MP-order-oshcut-" + oid.rsplit("-flat-", 1)[-1])] += 1
            elif "-jlccnc" in oid:
                used[("JLCCNC", "MP-order-jlccnc-ups")] += 1
        fee = sum(num(fees[k]["cost_exp_usd"], 0) for k in used if k in fees)
        missing = [r["pid"] for r in out if r["state"] in states and not r[f"{tag}_option"]]
        return dict(n=len(picked), usd=round(usd, 2), order_fees=round(fee, 2), byu_h=round(h, 2), lead_days=lead,
                    missing=missing, orders=sorted(k[1] for k in used))

    md = ["# The best outside route for each piece (issue 391)", "",
          "From `options.csv`: per piece, the cheapest vendor quote made with the drawing's fits in front of the "
          "vendor (Xometry as drawn or simplified; OSH Cut and SendCutSend for the flat redesign) that passes safety, "
          "covers the quantity and arrives by the piece's need date (lean/README.md's early-end dates, from a Monday Dec 14 order). Simplified "
          "variants compete for their base piece. Lab-made rows are left out. Utah sales tax is not added "
          "(Xometry's quotes do not show it; OSH Cut's line prices exclude it).", "",
          "| scope | pieces with an in-time quote | parts $ | order charges $ | total $ | BYU hours | latest in hand "
          "(days after Dec 14) | no in-time quote |", "|---|---|---|---|---|---|---|---|"]
    tots = {}
    for label, sts in (("S1", ("S1",)), ("S1 + S2", ("S1", "S2")), ("through FT-0", BASE[:3]),
                       ("through FT-1 (first print)", BASE), ("FT-1T3 add-on", ("FT-1T3",)),
                       ("FT-1V add-on", ("FT-1V",)), ("all 79 pieces", STATES)):
        t = total(sts)
        tots[label] = t
        md.append(f"| {label} | {t['n']} | {t['usd']:,.2f} | {t['order_fees']:,.2f} | "
                  f"{t['usd'] + t['order_fees']:,.2f} | {t['byu_h']:.1f} | {t['lead_days']} | "
                  f"{', '.join(t['missing']) or '-'} |")
    md += ["", "Floors: the same, but also taking the quotes made from the model alone (JLCCNC and SendCutSend CNC, "
               "with no tolerances, threads or finish given; JLCCNC has a person review the price within 2-4 hours) "
               "and the prints (Craftcloud, JLC3DP):", "",
           "| scope | pieces | parts $ | order charges $ | total $ | BYU hours | latest in hand | no in-time quote |",
           "|---|---|---|---|---|---|---|---|"]
    for label, sts in (("through FT-1 (first print)", BASE), ("all 79 pieces", STATES)):
        t = total(sts, "floor")
        tots["floor: " + label] = t
        md.append(f"| {label} | {t['n']} | {t['usd']:,.2f} | {t['order_fees']:,.2f} | "
                  f"{t['usd'] + t['order_fees']:,.2f} | {t['byu_h']:.1f} | {t['lead_days']} | "
                  f"{', '.join(t['missing']) or '-'} |")
    md += ["", "The price of the schedule, through FT-1 (`best_tradeoff.csv`): every piece's need date moved by the same "
               "number of days, the cheapest in-time quote with the drawing's fits picked again. 'exp' is the vendor's "
               "date; 'high' adds two business days of slip.", "",
           "| need dates moved (days) | total $ (exp) | latest in hand (exp) | no quote in time (exp) | total $ (high) | "
           "latest in hand (high) | no quote in time (high) |", "|---|---|---|---|---|---|---|"]
    tt = {(t["lead"], t["shift_days"]): t for t in trade}
    for shift in sorted({t["shift_days"] for t in trade}):
        a, b = tt[("exp", shift)], tt[("high", shift)]
        md.append(f"| {shift:+d} | {a['total_usd']:,.2f} | {a['latest_in_hand_day']} | {a['no_in_time_quote'] or '-'} "
                  f"| {b['total_usd']:,.2f} | {b['latest_in_hand_day']} | {b['no_in_time_quote'] or '-'} |")
    t_any = total(BASE, "cheapest")
    md += ["", f"Through FT-1 with no need date (the cheapest quote of each piece, any lead): "
               f"${t_any['usd'] + t_any['order_fees']:,.2f} for {t_any['n']} pieces, latest in hand day "
               f"{t_any['lead_days']}.", ""]
    md += ["| piece | state | qty | need (days) | best in-time route | $ | days | BYU h | Xometry standard as drawn $ "
           "| cheapest any lead | floor in time |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(out, key=lambda r: (STATES.index(r["state"]) if r["state"] in STATES else 9, r["pid"])):
        md.append(f"| {r['pid']} | {r['state']} | {r['qty']} | {r['need_days']} | "
                  f"{r['best_route'] or 'none in time'}{' (simplified)' if r['best_is_variant'] else ''} | "
                  f"{money(r['best_usd'])} | "
                  f"{r['best_lead_days']} | {r['best_byu_h']} | {r['xometry_standard_as_drawn_usd']} | "
                  f"{r['cheapest_route']} ${r['cheapest_usd']}, {r['cheapest_lead_days']} d | "
                  f"{r['floor_route']} ${r['floor_usd']}, {r['floor_lead_days']} d |")
    (OUT / "best.md").write_text("\n".join(md) + "\n")
    json.dump(tots, open(OUT / "best_totals.json", "w"), indent=1)
    for k, t in tots.items():
        print(f"{k:28s} n {t['n']:3d} parts ${t['usd']:10,.2f} + fees ${t['order_fees']:7,.2f}  BYU {t['byu_h']:5.1f} h  "
              f"lead {t['lead_days']} d  missing {t['missing']}")
    print("cheapest any lead through FT-1:", t_any["usd"] + t_any["order_fees"], t_any["lead_days"])


if __name__ == "__main__":
    main()
