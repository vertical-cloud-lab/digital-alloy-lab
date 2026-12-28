"""Audit 8: one row for every line of the Jan 4 list, with what this audit read for it on Dec 28.

Joins, by list line (the line of shop/out/jan4.csv at PR 294's head, header = line 1):
  - the list itself;
  - this audit's Digi-Key and Mouser API reads (out/dk-*.jsonl, out/mouser-*.jsonl; checks/dk_mouser_read.py);
  - the two helpers' vendor-page reads (out/vendor-reads-a.csv, out/vendor-reads-b.csv), one row a list line;
  - a third helper's reads through the lab's browser rig of pages that refuse the runner (out/vendor-reads-c.csv),
    which replace the first read of the same line (the first read is kept as the second source);
  - this audit's verdicts (checks/verdicts.csv), written by hand from the findings.

    python3 line_check.py <jan4.csv> <audit folder> > out/line-check.md      (writes out/line-check.csv too)

Standard library only.
"""
import csv
import json
import os
import sys

JAN4, HERE = sys.argv[1], sys.argv[2]
OUT = os.path.join(HERE, "out")
rows = list(csv.DictReader(open(JAN4, newline="")))


def f(x):
    try:
        return float(str(x).replace("$", "").replace(",", ""))
    except (TypeError, ValueError):
        return None


def jsonl(name):
    p = os.path.join(OUT, name)
    out = []
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


dk = [d for n in ("dk-list-rows.jsonl", "dk-cross.jsonl", "dk-keyword.jsonl", "dk-replacements.jsonl") for d in jsonl(n)
      if not d.get("error")]
mo = [d for n in ("mouser-cross.jsonl", "mouser-replacements.jsonl") for d in jsonl(n) if not d.get("error")]


def keys(d):
    ks = {str(d.get("query", "")), str(d.get("mpn", "")), str(d.get("mouser_pn", ""))}
    for v in d.get("variations", []) or []:
        ks.add(str(v.get("dk_pn", "")))
    return {k.lower() for k in ks if len(k) >= 5}


# list line -> the API part to use when the list's own part cell does not hold the maker's number
MANUAL = {384: "1568-16771-ND", 385: "AS5311-AB-ND", 249: "D4NS-2CF", 248: "D4DS-K1", 250: "67L075", 386: "LZ30-4",
          387: "4414F", 24: "15SQ045", 177: "SDR-240-24"}


def match(i, r, recs):
    part = r["part_number"].lower()
    want = MANUAL.get(i, "").lower()
    hits = []
    for d in recs:
        ks = keys(d)
        if any(k in part for k in ks) or (want and (want in ks or want == str(d.get("mpn", "")).lower())):
            hits.append(d)
    return hits


def dk_text(d):
    tar = any(v.get("tariff_active") for v in d.get("variations", []) or [])
    return (f"Digi-Key API: {d.get('stock')} in stock, ${d.get('unit_price')} each, maker's lead {d.get('lead_weeks')} wk, "
            f"{d.get('status')}" + (", tariff flag set" if tar else ""))


def mo_text(d):
    b = d.get("breaks") or []
    return f"Mouser API: {d.get('stock') or 0} in stock, {b[0][1] if b else 'no price'} each, lead {d.get('lead')}"


helpers = {}
for name in ("vendor-reads-a.csv", "vendor-reads-b.csv"):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        for h in csv.DictReader(open(p, newline="")):
            try:
                helpers[int(h["list_line"])] = (name, h)
            except (KeyError, ValueError):
                pass
# The rig reads have no list line of their own: (vendor starts with, part starts with) -> list line.
RIG = {("dwyeromega", "tc-t-npt-u-72"): 224, ("dwyeromega", "kmtxl-062u-6"): 303, ("gems", "173931 (ft-110)"): 223,
       ("global industrial", "wb606987bl"): 102, ("global industrial", "justrite 08496"): 368,
       ("idec us store", "hw1k-2pb11"): 252, ("idec us store", "xw1e-bv403m-r"): 254}
rig = {}
p = os.path.join(OUT, "vendor-reads-c.csv")
if os.path.exists(p):
    for h in csv.DictReader(open(p, newline="")):
        for (v0, p0), line in RIG.items():
            if h["vendor"].lower().startswith(v0) and h["part_number"].lower().startswith(p0):
                rig[line] = h
verdicts = {int(v["list_line"]): v for v in csv.DictReader(open(os.path.join(HERE, "checks", "verdicts.csv"), newline=""))}

BAD_STOCK = ("backorder", "out of stock", "sold out", "outofstock", "not in stock", "unavailable", "discontinu",
             "made to order")
out = []
for i, r in enumerate(rows, start=2):
    pri = r["priority"]
    lp = f(r["price_each_usd"])
    qty = f(r["qty"]) or 0.0
    o = dict(list_line=i, priority=pri, row=r["row"], vendor=r["vendor"], part_number=r["part_number"], qty=r["qty"],
             item=r["item"][:160], list_price_each_usd=r["price_each_usd"], list_ext_usd=f"{(lp or 0) * qty:.2f}",
             read_by="", read_price_each_usd="", price_delta_ext_usd="", stock="", lead="", right_part="", read_note="",
             second_source="", url="", read_utc="", check="", verdict="", finding="", verdict_note="")
    d_hits, m_hits = match(i, r, dk), match(i, r, mo)
    own = r["vendor"].strip().lower()
    rp = None
    if own == "digi-key" and d_hits:
        d = d_hits[0]
        rp = f(d.get("unit_price"))
        o.update(read_by="this audit, Digi-Key API", stock=str(d.get("stock")), lead=f"maker's lead {d.get('lead_weeks')} wk",
                 right_part="yes", read_note=f"{d.get('maker')} {d.get('mpn')}: {d.get('desc')}; {d.get('status')}"
                 + ("; tariff flag set" if any(v.get("tariff_active") for v in d.get("variations", []) or []) else ""),
                 url=d.get("url", ""), read_utc=d.get("read_utc", ""))
        if m_hits:
            o["second_source"] = mo_text(m_hits[0])
    elif own == "mouser" and m_hits:
        d = m_hits[0]
        b = d.get("breaks") or []
        rp = f(b[0][1]) if b else None
        o.update(read_by="this audit, Mouser API", stock=str(d.get("stock") or 0), lead=str(d.get("lead")), right_part="yes",
                 read_note=f"{d.get('maker')} {d.get('mpn')}: {d.get('desc')}", url=d.get("url", ""),
                 read_utc=d.get("read_utc", ""))
        if d_hits:
            o["second_source"] = dk_text(d_hits[0])
    elif i in rig:
        h = rig[i]
        rp = f(h.get("read_price_each_usd"))
        o.update(read_by=f"helper, {h.get('source_kind', '')}", stock=h.get("stock_text", ""), lead=h.get("lead_text", ""),
                 right_part="yes", read_note=h.get("price_unit_note", "")[:400], url=h.get("url", ""),
                 read_utc=h.get("read_utc", ""))
        if i in helpers:
            h1 = helpers[i][1]
            o["second_source"] = (f"first read ({h1.get('source_kind', '')[:60]}): {h1.get('stock_text', '')[:80]}; "
                                  f"{h1.get('right_part_note', '')[:160]}")
    elif i in helpers:
        name, h = helpers[i]
        rp = f(h.get("read_price_each_usd"))
        o.update(read_by=f"helper, vendor page ({h.get('source_kind', '')})", stock=h.get("stock_text", ""),
                 lead=h.get("lead_text", ""), right_part=h.get("right_part", ""),
                 read_note=(h.get("right_part_note", "") + (" | " + h["price_unit_note"] if h.get("price_unit_note") else ""))[:400],
                 url=h.get("url", ""), read_utc=h.get("read_utc", ""))
        ss = [dk_text(d) for d in d_hits[:1]] + [mo_text(d) for d in m_hits[:1]]
        o["second_source"] = "; ".join(ss)
    else:
        ss = [dk_text(d) for d in d_hits[:1]] + [mo_text(d) for d in m_hits[:1]]
        o["second_source"] = "; ".join(ss)
        if ss:
            o["read_by"] = "this audit, distributor API (the list's vendor not read)"
    if rp is not None:
        o["read_price_each_usd"] = f"{rp:.2f}" if rp >= 1 else f"{rp:.4f}"
        if lp is not None:
            o["price_delta_ext_usd"] = f"{(rp - lp) * qty:.2f}"
    # the automatic check
    st = (o["stock"] or "").lower()
    if pri[0] == "D":
        chk = "list says drop"
    elif pri[0] == "S":
        chk = "from stock, no cost"
    elif not o["read_by"]:
        chk = "not read"
    elif (o["right_part"] or "").lower().startswith("no"):
        chk = "wrong part"
    elif any(b in st for b in BAD_STOCK) or st in ("0", "0.0"):
        chk = "no stock"
    elif (o["right_part"] or "").lower().startswith("unclear"):
        chk = "unclear"
    elif rp is not None and lp and (abs(rp - lp) / lp >= 0.10 and abs(rp - lp) * qty >= 5):
        chk = "price"
    elif rp is None and o["read_by"].startswith("helper"):
        chk = "no price shown"
    else:
        chk = "ok"
    o["check"] = chk
    if i in verdicts:
        v = verdicts[i]
        o.update(verdict=v["verdict"], finding=v["finding"], verdict_note=v["note"])
    elif pri[0] in "1234":
        o["verdict"] = {"ok": "keep", "price": "keep, new price", "no stock": "change", "wrong part": "change",
                        "unclear": "recheck", "not read": "keep (not read)", "no price shown": "keep (price not shown)"}[chk]
    out.append(o)

with open(os.path.join(OUT, "line-check.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

buy = [o for o in out if o["priority"][0] in "1234"]
print(f"## Line check: {len(out)} lines, {len(buy)} to buy\n")
from collections import Counter
c = Counter(o["check"] for o in buy)
ext = Counter()
for o in buy:
    ext[o["check"]] += f(o["list_ext_usd"]) or 0
print("| automatic check | lines | list value |")
print("|---|---|---|")
for k, n in c.most_common():
    print(f"| {k} | {n} | ${ext[k]:,.2f} |")
read = [o for o in buy if o["read_by"]]
print(f"\nRead on Dec 28: {len(read)} of {len(buy)} lines to buy (${sum(f(o['list_ext_usd']) or 0 for o in read):,.2f} of "
      f"${sum(f(o['list_ext_usd']) or 0 for o in buy):,.2f}).")
delta = sum(f(o["price_delta_ext_usd"]) or 0 for o in buy)
up = sum(max(f(o["price_delta_ext_usd"]) or 0, 0) for o in buy)
dn = sum(min(f(o["price_delta_ext_usd"]) or 0, 0) for o in buy)
print(f"Prices read against the list's, over the lines with both: net ${delta:+,.2f} (up ${up:,.2f}, down ${-dn:,.2f}).")
v = Counter(o["verdict"] for o in buy)
print("\n| verdict | lines |")
print("|---|---|")
for k, n in v.most_common():
    print(f"| {k} | {n} |")
for title, test in (("No stock or backordered", lambda o: o["check"] == "no stock"),
                    ("Wrong part", lambda o: o["check"] == "wrong part"),
                    ("Price moved by 10 % and $5 or more", lambda o: o["check"] == "price"),
                    ("Unclear", lambda o: o["check"] == "unclear")):
    sel = [o for o in buy if test(o)]
    print(f"\n### {title}: {len(sel)} lines\n")
    print("| line | vendor | part | list | read | stock and lead | note |")
    print("|---|---|---|---|---|---|---|")
    for o in sel:
        print(f"| {o['list_line']} | {o['vendor'][:28]} | {o['part_number'][:30]} | ${o['list_price_each_usd']} x {o['qty']} | "
              f"{('$' + o['read_price_each_usd']) if o['read_price_each_usd'] else '-'} | {(o['stock'] + '; ' + o['lead'])[:110]} | "
              f"{(o['verdict_note'] or o['read_note'])[:220].replace('|', '/')} |")
