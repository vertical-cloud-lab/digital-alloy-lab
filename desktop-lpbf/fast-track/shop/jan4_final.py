"""The corrected Jan 4 order list: the committed list, then the eight Dec 26 audits' changes, line by line.

    python3 shop/jan4_final.py            (from desktop-lpbf/fast-track; or pass that folder's path)

Reads (nothing here is fetched from the network):
    shop/out/jan4.csv                         the Jan 4 list as committed at 499a3a4 (414 lines). It is the frozen base
                                              and is not rewritten. A line's number is its line in that file (the
                                              header is line 1), which is the number audit 8 uses.
    shop/jan4-final/in/audit8-changes.csv     audit 8's change file, copied from claude/audit-ft1-dec26-buying-schedule
                                              (a37b70f). A row that names 'list line N' changes that line; the others
                                              are new lines.
    shop/jan4-final/in/audit8-line-check.csv  audit 8's read of every line on Dec 28-29 (link, stock, lead, price).
    shop/jan4-final/ops.csv                   everything after audit 8, one operation a row, applied in file order
                                              (a later row overrides an earlier one): the other seven audits, the
                                              open PRs' parts, what the round 6 board needs around it, and the
                                              requester's drops and holds.
    shop/jan4-final/reads/*.csv               stock, price and lead re-read on Dec 29-30, keyed by line id (each file
                                              says how it was read).
    shop/jan4-final/cap.json                  what is paid, the charge model and the cut menu.

Writes shop/out/jan4-final.csv (every line with its status), jan4-carts.csv and jan4-carts.md (the lines to buy,
by vendor), jan4-cap.md (the $35,000 check) and jan4-final-totals.json.

Statuses: BUY (order it), ONLY IF (order only if the named condition holds), HOLD (do not order until what it waits
on is settled), PICK (needed, but no orderable part is named yet), DROP (not ordered), STOCK (from PSC stock, no
purchase).
"""
import csv
import datetime as dt
import json
import pathlib
import re
import sys
from collections import OrderedDict, defaultdict

FT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
IN = FT / "shop" / "jan4-final"
OUT = FT / "shop" / "out"
D = dt.date
JAN4 = D(2027, 1, 4)
HOLIDAYS = {D(2026, 12, 31), D(2027, 1, 1), D(2027, 1, 18)}
STATUSES = ("BUY", "ONLY IF", "HOLD", "PICK", "DROP", "STOCK")


def read_csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(s):
    try:
        return float(str(s).replace(",", "").replace("$", "").strip())
    except ValueError:
        return None


def bday_back(d, n):
    """n working days before d."""
    while n > 0:
        d -= dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n -= 1
    return d


# ---------------------------------------------------------------- vendors
VENDOR_RULES = [  # (regex on the vendor text, the cart's name)
    (r"digi-?key", "Digi-Key"), (r"mouser", "Mouser"), (r"mcmaster", "McMaster-Carr"),
    (r"automationdirect", "AutomationDirect"), (r"bolt depot", "Bolt Depot"), (r"speedy metals", "Speedy Metals"),
    (r"80/20", "80/20 Inc."), (r"msc", "MSC Industrial Supply"), (r"fastenal", "Fastenal"),
    (r"edmund", "Edmund Optics"), (r"thorlabs", "Thorlabs"), (r"sendcutsend", "SendCutSend"),
    (r"osh cut", "OSH Cut"), (r"xometry", "Xometry"), (r"omega", "DwyerOmega"), (r"amazon", "Amazon"),
    (r"boss laser", "Boss Laser"), (r"brennan", "Brennan Industries"), (r"harris", "Harris Products"),
    (r"unistrut", "Unistrut"), (r"global industrial", "Global Industrial"), (r"^rs\b|rs \(", "RS"),
    (r"l-com", "L-com"), (r"trc elec", "TRC Electronics"), (r"master elec", "Master Electronics"),
    (r"jlcpcb", "JLCPCB"), (r"uline", "Uline"), (r"zaber", "Zaber"), (r"tequipment", "TEquipment"),
    (r"117 eb|byu shop|stock; byu", "117 EB (made here)"), (r"local gas", "Local gas supplier"),
    (r"vendor to choose|not chosen|class part|^\(any\)|^\(various\)|^$", "No seller named yet"),
]


def cart_vendor(v):
    low = (v or "").strip().lower()
    for pat, name in VENDOR_RULES:
        if re.search(pat, low):
            return name
    return re.sub(r"\s*\(.*$", "", (v or "").strip()) or "No seller named yet"


URL_RULES = {  # a search link by part number where no page link was read
    "Digi-Key": "https://www.digikey.com/en/products/result?keywords={pn}",
    "Mouser": "https://www.mouser.com/c/?q={pn}",
    "McMaster-Carr": "https://www.mcmaster.com/{pn}",
    "AutomationDirect": "https://www.automationdirect.com/adc/search/search?searchquery={pn}",
    "Bolt Depot": "https://boltdepot.com/Product-Details?product={pn}",
    "MSC Industrial Supply": "https://www.mscdirect.com/product/details/{pn}",
    "Fastenal": "https://www.fastenal.com/product/details/{pn}",
    "Edmund Optics": "https://www.edmundoptics.com/search/?criteria={pn}",
    "Thorlabs": "https://www.thorlabs.com/thorproduct.cfm?partnumber={pn}",
    "80/20 Inc.": "https://8020.net/{pn}.html",
    "Amazon": "https://www.amazon.com/dp/{pn}",
}


def guess_url(vendor, pn):
    pat = URL_RULES.get(vendor)
    first = re.split(r"[\s(,;+]", (pn or "").strip())[0]
    if not pat or not first or not re.search(r"\d", first):
        return ""
    return pat.format(pn=first)


# ---------------------------------------------------------------- the base list
base = read_csv(OUT / "jan4.csv")
lines = OrderedDict()


def base_status(pri):
    if pri == "D":
        return "DROP"
    if pri == "S":
        return "STOCK"
    if pri.startswith("C"):
        return "ONLY IF"
    return "BUY"


def approve_by(note):
    m = re.search(r"can wait: approve by [A-Za-z]{3} ([A-Za-z]{3}) (\d+)", note or "")
    if not m:
        return None
    mon = {"Dec": (2026, 12), "Jan": (2027, 1), "Feb": (2027, 2)}.get(m.group(1))
    return D(mon[0], mon[1], int(m.group(2))) if mon else None


for n, r in enumerate(base, 2):
    ab = approve_by(r["note"])
    lines[f"L{n:03d}"] = dict(
        id=f"L{n:03d}", base_line=n, row=r["row"], status=base_status(r["priority"]), priority=r["priority"],
        vendor=r["vendor"], part_number=r["part_number"], qty=r["qty"], item=r["item"],
        price_each_usd=r["price_each_usd"], need_by=r["need_by"], need_for=r["need_for"],
        order_by=(ab or JAN4).isoformat(), waits_on="", changes=[], base_note=r["note"], url="", stock="", lead="",
        read_utc="", read_by="", part_changed=False)

# ---------------------------------------------------------------- audit 8's reads (Dec 28-29)
for r in read_csv(IN / "in" / "audit8-line-check.csv"):
    x = lines.get(f"L{int(r['list_line']):03d}")
    if not x:
        continue
    x.update(url=r["url"], stock=r["stock"], lead=r["lead"], read_utc=r["read_utc"],
             read_by="audit 8" if r["read_utc"] else "")
    x["a8_verdict"] = r["verdict"]

# ---------------------------------------------------------------- audit 8's change file
A8_STATUS = [("CHANGE to a firm line", "BUY"), ("CHANGE the price", None), ("CHANGE", "BUY"),
             ("HOLD until checked", "HOLD"), ("HOLD", "HOLD"), ("DROP", "DROP"), ("ONLY IF", "ONLY IF"),
             ("ADD", "BUY")]


def a8_action(note):
    for k, st in A8_STATUS:
        if note.startswith(k):
            return k, st
    raise SystemExit("audit 8 change row with no action: " + note[:80])


def a8_text(note):
    """The note without its 'ACTION (list line N, Bn): ' head."""
    return re.sub(r"^[A-Z][A-Za-z ]*?(\([^)]*\))?:\s*", "", note, count=1).strip()


a8_new = 0
for r in read_csv(IN / "in" / "audit8-changes.csv"):
    act, st = a8_action(r["note"])
    m = re.search(r"list line (\d+)", r["note"].split(":")[0])
    if m:
        x = lines[f"L{int(m.group(1)):03d}"]
        if ((r["part_number"] or "").strip() != (x["part_number"] or "").strip()
                or (r["vendor"].strip() and cart_vendor(r["vendor"]) != cart_vendor(x["vendor"]))):
            # the Dec 28 page read was of the old part or seller: what audit 8 read of the new one is in its note
            x["part_changed"] = True
            x.update(url="", stock="see the change note", lead="", read_by="audit 8")
        for k in ("vendor", "part_number", "qty", "price_each_usd", "need_by", "need_for"):
            if r[k].strip():
                x[k] = r[k].strip()
        if r["item"].strip() and r["item"].strip() != x["item"]:
            x["item"] = r["item"].strip()
        if st and not (act == "CHANGE" and x["status"] in ("ONLY IF", "DROP", "STOCK")):
            x["status"] = st
        if st in ("HOLD", "ONLY IF"):
            x["waits_on"] = a8_text(r["note"])
        x["changes"].append(f"audit 8 {act}: {a8_text(r['note'])}")
    else:
        a8_new += 1
        rid = "A8-" + re.sub(r"[^A-Za-z0-9]+", "-", r["row"]).strip("-")
        while rid in lines:
            rid += "x"
        hold = "HOLD the order" in r["note"]
        lines[rid] = dict(
            id=rid, base_line="", row=r["row"], status="HOLD" if hold else st, priority=r["priority"],
            vendor=r["vendor"], part_number=r["part_number"], qty=r["qty"], item=r["item"],
            price_each_usd=r["price_each_usd"], need_by=r["need_by"], need_for=r["need_for"], order_by="",
            waits_on=a8_text(r["note"]) if (hold or st == "ONLY IF") else "",
            changes=[f"audit 8 {act}: {a8_text(r['note'])}"], base_note="", url="", stock="", lead="",
            read_utc="", read_by="", part_changed=False)

# ---------------------------------------------------------------- everything after audit 8
OPS_FIELDS = ("vendor", "part_number", "qty", "price_each_usd", "url", "item", "need_by", "need_for", "order_by")
ops = read_csv(IN / "ops.csv")
for o in ops:
    t = o["target"].strip()
    st = o["status"].strip()
    if st and st not in STATUSES:
        raise SystemExit(f"ops.csv {o['op']}: unknown status {st!r}")
    if re.fullmatch(r"L\d+", t):
        t = f"L{int(t[1:]):03d}"
    x = lines.get(t)
    if x is None:
        if not st:
            raise SystemExit(f"ops.csv {o['op']}: new line {t} needs a status")
        x = lines[t] = dict(id=t, base_line="", row=o.get("row", "") or t, status=st, priority="", vendor="",
                            part_number="", qty="1", item="", price_each_usd="", need_by="", need_for="",
                            order_by="", waits_on="", changes=[], base_note="", url="", stock="", lead="",
                            read_utc="", read_by="", part_changed=False)
    if o["part_number"].strip() and o["part_number"].strip() != (x["part_number"] or "").strip():
        x["part_changed"] = True
        x.update(url="", stock="", lead="", read_utc="", read_by="")
    for k in OPS_FIELDS:
        if o[k].strip():
            x[k] = "" if o[k].strip() == "-" else o[k].strip()      # a lone "-" clears the cell
    if st:
        x["status"] = st
        x["waits_on"] = o["waits_on"].strip() if st in ("HOLD", "ONLY IF", "PICK") else ""
    elif o["waits_on"].strip():
        x["waits_on"] = o["waits_on"].strip()
    x["changes"].append(f"{o['source'].strip()}: {o['note'].strip()}")

# ---------------------------------------------------------------- today's reads
live = []
for p in sorted((IN / "reads").glob("*.csv")):
    live += [dict(r, _file=p.name) for r in read_csv(p) if r.get("how", "") != "not read"]
# Dec 30 re-check: apply the reads oldest first, so the newest read of a line's part wins (by file name, a Dec 29
# read in pages.csv or rig.csv was applied after a Dec 30 read in dec30-*.csv). A read with no time goes first.
live.sort(key=lambda r: (r.get("read_utc") or "").strip().replace(" ", "T"))
stale = []
for r in live:
    t = r["id"].strip()
    if re.fullmatch(r"L\d+", t):
        t = f"L{int(t[1:]):03d}"
    x = lines.get(t)
    if x is None:
        raise SystemExit(f"{r['_file']}: no line {t}")
    if r.get("part_number", "").strip() and r["part_number"].strip() != (x["part_number"] or "").strip():
        # the read is of another part than the line now names: it must not be shown as this line's read
        stale.append(f"{r['_file']} {t}: read of {r['part_number']!r}, the line now names {x['part_number']!r}")
        continue
    for k in ("url", "stock", "lead"):
        if r.get(k, "").strip():
            x[k] = r[k].strip()
    if r.get("price_each_usd", "").strip():
        old = num(x["price_each_usd"])
        new = num(r["price_each_usd"])
        if old is not None and new is not None and abs(old - new) > 0.005 * max(old, 1):
            x["changes"].append(f"re-read {r['read_utc'][:10]}: ${new:,.2f} each, was ${old:,.2f}")
        x["price_each_usd"] = r["price_each_usd"].strip()
    x["read_utc"] = r["read_utc"].strip()
    x["read_by"] = r.get("how", "").strip() or "re-read"

# ---------------------------------------------------------------- order-by dates, links, totals
FAST = {"Digi-Key", "Mouser", "McMaster-Carr", "AutomationDirect", "Amazon"}
for x in lines.values():
    x["cart"] = cart_vendor(x["vendor"])
    if not x["order_by"]:
        nb = None
        try:
            nb = D.fromisoformat(x["need_by"])
        except ValueError:
            pass
        ob = bday_back(nb, 5 if x["cart"] in FAST else 9) if nb else JAN4
        x["order_by"] = max(ob, JAN4).isoformat() if x["priority"] != "NOW" else ob.isoformat()
    if not x["url"]:
        x["url"] = guess_url(x["cart"], x["part_number"])
        x["url_kind"] = "search" if x["url"] else ""
    else:
        x["url_kind"] = "page"
    q, p = num(x["qty"]), num(x["price_each_usd"])
    x["ext"] = round(q * p, 2) if q is not None and p is not None else None

ORDER = {s: i for i, s in enumerate(STATUSES)}
rows = sorted(lines.values(), key=lambda x: (ORDER[x["status"]], x["cart"].lower(), x["order_by"], x["id"]))

FIELDS = ["id", "status", "vendor_cart", "vendor", "part_number", "qty", "item", "price_each_usd", "ext_usd",
          "order_by", "need_by", "holds_up", "url", "stock", "lead", "read_utc", "read_by", "waits_on", "changes",
          "list_line", "row"]
with open(OUT / "jan4-final.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(FIELDS)
    for x in rows:
        w.writerow([x["id"], x["status"], x["cart"], x["vendor"], x["part_number"], x["qty"], x["item"],
                    x["price_each_usd"], "" if x["ext"] is None else f"{x['ext']:.2f}", x["order_by"], x["need_by"],
                    x["need_for"], x["url"], x["stock"], x["lead"], x["read_utc"], x["read_by"], x["waits_on"],
                    " | ".join(x["changes"]), x["base_line"], x["row"]])


def money(v, nd=0):
    return f"${v:,.{nd}f}"


def about(p):
    """A price rounded for the page."""
    if p is None:
        return ""
    if p >= 20:
        return f"${p:,.0f}"
    if p >= 1:
        return f"${p:,.1f}0".replace(".00", "") if abs(p - round(p)) < 0.05 else f"${round(p, 1):,.2f}"
    return f"${p:.2f}"


def short_date(s):
    try:
        d = D.fromisoformat(s)
    except ValueError:
        return s
    return f"{d:%b} {d.day}"


def cell(s, n=None):
    s = re.sub(r"\s+", " ", str(s or "")).replace("|", "/").strip()
    if n and len(s) > n:
        s = s[: n - 1].rstrip() + "…"
    return s


def link(x):
    pn = cell(x["part_number"], 44) or "(no number)"
    return f"[{pn}]({x['url']})" if x["url"] else pn


by_status = defaultdict(list)
for x in rows:
    by_status[x["status"]].append(x)
tot = {s: round(sum(x["ext"] or 0 for x in v), 2) for s, v in by_status.items()}
cnt = {s: len(v) for s, v in by_status.items()}
carts = defaultdict(list)
for x in by_status["BUY"]:
    carts[x["cart"]].append(x)
others = defaultdict(list)
for s in ("ONLY IF", "HOLD", "PICK"):
    for x in by_status[s]:
        others[x["cart"]].append(x)

with open(OUT / "jan4-carts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["vendor", "id", "part_number", "link", "qty", "price_each_usd_rounded", "line_usd_rounded",
                "order_by", "holds_up", "item", "stock_and_lead", "read"])
    for v in sorted(carts, key=str.lower):
        for x in carts[v]:
            p = num(x["price_each_usd"])
            w.writerow([v, x["id"], x["part_number"], x["url"], x["qty"], about(p).replace("$", "").replace(",", ""),
                        "" if x["ext"] is None else f"{x['ext']:.0f}", x["order_by"], x["need_for"], x["item"],
                        cell("; ".join(t for t in (x["stock"], x["lead"]) if t), 200),
                        (x["read_by"] + " " + x["read_utc"][:10]).strip()])

reads_today = sum(1 for x in by_status["BUY"] if x["read_utc"][:10] >= "2026-12-29" and x["read_by"] != "audit 8")
reads_a8 = sum(1 for x in by_status["BUY"] if x["read_by"] == "audit 8")
no_read = cnt.get("BUY", 0) - reads_today - reads_a8
no_seller = [x for x in by_status["BUY"] if x["cart"] == "No seller named yet"]

md = []
A = md.append
A("# FT-1: the Jan 4 order list, corrected, by vendor")
A("")
A("Built by `shop/jan4_final.py` from the list as committed (`shop/out/jan4.csv`, 414 lines), audit 8's change file "
  "and the operations in `shop/jan4-final/ops.csv`. Every line and its status is in `jan4-final.csv`; this page is "
  "the lines to buy. Nothing here has been ordered.")
A("")
A(f"- **To buy: {cnt.get('BUY', 0)} lines, about {money(round(tot.get('BUY', 0), -1))} of goods**, in "
  f"{len(carts)} vendor carts. Shipping, tax and tariffs are in `jan4-cap.md`.")
A(f"- Not in the carts: {cnt.get('ONLY IF', 0)} conditional lines ({money(round(tot.get('ONLY IF', 0), -1))}), "
  f"{cnt.get('HOLD', 0)} on hold ({money(round(tot.get('HOLD', 0), -1))}), {cnt.get('PICK', 0)} with no orderable "
  f"part yet ({money(round(tot.get('PICK', 0), -1))}, estimates), {cnt.get('DROP', 0)} dropped and "
  f"{cnt.get('STOCK', 0)} from PSC stock. Each vendor's section lists its own below the cart.")
A(f"- Stock, price and lead: {reads_today} of the lines to buy were re-read on Dec 29-30; {reads_a8} carry audit 8's "
  f"read of Dec 28-29; {no_read} have no read (made pieces, estimates and lines with no seller).")
A("- **Order by** is the last day an approved line still arrives in time (the list's schedule, middle case, high "
  "lead). Everything can go in on Jan 4; a date after Jan 4 only says how long that line can wait.")
A("- Prices are the vendors' public prices, rounded. A link marked (search) opens the vendor's search for the part "
  "number, because no product page was read.")
A("")
A("| vendor | lines | goods | earliest order-by |")
A("|---|---:|---:|---|")
for v in sorted(carts, key=lambda v: -sum(x["ext"] or 0 for x in carts[v])):
    xs = carts[v]
    A(f"| [{v}](#{re.sub(r'[^a-z0-9 -]', '', v.lower()).replace(' ', '-')}) | {len(xs)} | "
      f"{money(sum(x['ext'] or 0 for x in xs))} | {short_date(min(x['order_by'] for x in xs))} |")
A("")
for v in sorted(set(carts) | set(others), key=str.lower):
    xs = carts.get(v, [])
    A(f"## {v}")
    A("")
    if xs:
        A(f"{len(xs)} lines, about {money(sum(x['ext'] or 0 for x in xs))}.")
        A("")
        A("| part number | qty | each | line | order by | holds up | item | stock and lead (read) |")
        A("|---|---:|---:|---:|---|---|---|---|")
        for x in xs:
            p = num(x["price_each_usd"])
            rd = cell("; ".join(t for t in (x["stock"], x["lead"]) if t), 70)
            when = f" ({x['read_by']}, {short_date(x['read_utc'][:10])})" if x["read_utc"] else ""
            srch = " (search)" if x.get("url_kind") == "search" else ""
            A(f"| {link(x)}{srch} | {cell(x['qty'])} | {about(p)} | "
              f"{'' if x['ext'] is None else money(x['ext'])} | {short_date(x['order_by'])} | "
              f"{cell(x['need_for'], 34)} | {cell(x['item'], 90)} `{x['id']}` | {rd}{when} |")
        A("")
    if others.get(v):
        A("Not in this cart yet:" if xs else "Nothing to buy here yet:")
        A("")
        for x in others[v]:
            p = num(x["price_each_usd"])
            A(f"- **{x['status']}** `{x['id']}` {cell(x['part_number'], 40)} x {cell(x['qty'])}"
              f"{' (about ' + money(x['ext']) + ')' if x['ext'] else ''}: {cell(x['item'], 80)}. "
              f"{cell(x['waits_on'], 260)}")
        A("")
(OUT / "jan4-carts.md").write_text("\n".join(md) + "\n", encoding="utf-8")

totals = dict(lines=len(rows), count=cnt, goods_usd=tot, carts=len(carts), a8_new_lines=a8_new, ops=len(ops),
              live_reads=len(live), buy_reread_today=reads_today, buy_read_by_audit8=reads_a8, buy_no_read=no_read,
              buy_no_seller=len(no_seller),
              by_vendor={v: round(sum(x["ext"] or 0 for x in xs), 2) for v, xs in sorted(carts.items())})
(OUT / "jan4-final-totals.json").write_text(json.dumps(totals, indent=1) + "\n", encoding="utf-8")

# ---------------------------------------------------------------- the cap
cap_path = IN / "cap.json"
if cap_path.exists():
    import jan4_cap
    jan4_cap.write(FT, rows, totals, json.loads(cap_path.read_text(encoding="utf-8")))

print(f"{len(rows)} lines: " + ", ".join(f"{s} {cnt.get(s, 0)} (${tot.get(s, 0):,.0f})" for s in STATUSES))
print(f"carts {len(carts)}; BUY lines with no seller {len(no_seller)}; re-read today {reads_today}, "
      f"audit 8 reads {reads_a8}, none {no_read}")
# Dec 30 re-check: say which reads were skipped because the line now names another part (they used to be dropped
# without a word).
print(f"stale reads skipped: {len(stale)}")
for msg in stale:
    print("  " + msg)
