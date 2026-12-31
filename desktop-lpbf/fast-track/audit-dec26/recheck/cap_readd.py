#!/usr/bin/env python3
"""The $35,000 check, re-added from the lines (Dec 30 re-check). Independent of shop/jan4_cap.py: it reads only
budget-35k/bought.csv, shop/out/jan4-final.csv and the few rules in shop/jan4-final/cap.json (what is committed,
which ONLY IF lines the plan takes, which held lines are alternatives, the cut menu's line ids), and adds them up
itself. Shipping, tax and tariffs are taken as jan4-cap.md states them (low, high); they are not re-modeled.

    python3 audit-dec26/recheck/cap_readd.py            # prints the table; writes cap_readd.json beside this file
"""
import csv
import json
import pathlib
import sys

FT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
CAP = json.loads((FT / "shop/jan4-final/cap.json").read_text())


def num(s):
    try:
        return float(str(s).replace("$", "").replace(",", ""))
    except ValueError:
        return None


bought = list(csv.DictReader(open(FT / "budget-35k/bought.csv")))
paid = sum((num(r["paid_usd"]) or 0) + (num(r["due_on_delivery_usd"]) or 0) for r in bought)
committed = sum(c["usd"] for c in CAP["committed"])
lines = list(csv.DictReader(open(FT / "shop/out/jan4-final.csv")))
by = {}
for x in lines:
    by.setdefault(x["status"], []).append(x)


def ext(x):
    if x["id"] in CAP.get("price_override", {}):
        return CAP["price_override"][x["id"]] * (num(x["qty"]) or 1)
    e = num(x["ext_usd"])
    if e is None:
        q, p = num(x["qty"]), num(x["price_each_usd"])
        e = (q or 0) * (p or 0)
    return e


no_price = [x["id"] for x in lines if x["status"] in ("BUY", "HOLD", "PICK") and not ext(x)]
buy = sum(ext(x) for x in by.get("BUY", []))
hold_ids = [x["id"] for x in by.get("HOLD", []) if x["id"] not in CAP["hold_out"]]
hold = sum(ext(x) for x in by.get("HOLD", []) if x["id"] not in CAP["hold_out"])
pick = sum(ext(x) for x in by.get("PICK", []))
only_in = sum(ext(x) for x in by.get("ONLY IF", []) if x["id"] in CAP["only_if_in"])
only_out = sum(ext(x) for x in by.get("ONLY IF", []) if x["id"] not in CAP["only_if_in"])
plan = paid + committed + buy + hold + pick + only_in
supplies = sum(ext(x) for x in lines if x["id"] in CAP["supplies"]["ids"] and x["status"] in ("BUY", "HOLD", "PICK")
               or x["id"] in CAP["supplies"]["ids"] and x["id"] in CAP["only_if_in"])
cuts = []
idx = {x["id"]: x for x in lines}
for c in CAP["cuts"]:
    got = [(i, idx[i]["status"], ext(idx[i]) if i in idx else None) for i in c["ids"]]
    save = sum(e or 0 for i, s, e in got if s in ("BUY", "HOLD", "PICK") or i in CAP["only_if_in"])
    cuts.append(dict(key=c["key"], title=c["title"], recommend=c.get("recommend", False), lines=got,
                     saves_goods=round(save, 2), saves_stated=c.get("usd"), ship=c.get("ship")))
out = dict(paid=round(paid, 2), committed=committed, buy=round(buy, 2), n_buy=len(by.get("BUY", [])),
           hold=round(hold, 2), n_hold=len(hold_ids), pick=round(pick, 2), n_pick=len(by.get("PICK", [])),
           only_if_taken=round(only_in, 2), only_if_not_taken=round(only_out, 2), plan_before_extras=round(plan, 2),
           supplies=round(supplies, 2), lines_with_no_price=no_price, cuts=cuts)
(HERE / "cap_readd.json").write_text(json.dumps(out, indent=1) + "\n")
for k in ("paid", "committed", "buy", "n_buy", "hold", "n_hold", "pick", "n_pick", "only_if_taken", "only_if_not_taken",
          "plan_before_extras", "supplies"):
    print("%-22s %s" % (k, out[k]))
print("no price:", no_price)
for c in cuts:
    print("cut %-8s rec=%-5s saves %8.2f  %s" % (c["key"], c["recommend"], c["saves_goods"],
                                                  " ".join("%s:%s:%s" % (i, s, e) for i, s, e in c["lines"])))
