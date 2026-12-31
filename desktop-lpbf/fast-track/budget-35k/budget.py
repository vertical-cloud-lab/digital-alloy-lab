#!/usr/bin/env python3
"""FT-1 under the $35,000 hardware cap (issue 544): what is bought now, what waits.

Inputs (all in the repo):
  ../bom-full/order-rows.csv   the order rows for one FT-1 as Sterling would place them (PR 466's mix: made pieces
                               bought outside over the break). Sections A-C are hardware; D is shop time and services.
  decisions.csv                one row per decision: what waits (later), what the lab already has (lab), what PSC
                               stock covers (psc), what is trimmed (qty) or substituted (sub)
  adds.csv                     the lines bought now in place of the ones a decision takes out
  mcmaster-2026-12-17.csv,     live reads from Sterling's machine on Dec 17 (issue 544 follow-ups), laid over the
  digikey-2026-12-17.csv       order rows' prices
  reads-2026-12-17.csv         this run's second pass through the lab Pi rig; rows with a bom_id and use_price=yes
                               (in-stock distributors for parts Digi-Key quotes months out) are laid over last
  bought.csv                   what has been bought (the orders of Dec 18, in two rounds): each purchase's paid price,
                               which includes its shipping and tax, replaces the rows it covers, and those rows get no
                               further shipping or tax. A row with status "pending" is an order that was placed but not
                               confirmed: it is listed, and its rows stay at the plan's price until it is confirmed.
                               "backordered" (placed, charged when it ships), "re-order pending" (cancelled and
                               refunded, to be ordered again) and "submitted" (ordered again and in the maker's review,
                               paid when it ends: never order it a second time) are listed apart and also stay at the
                               plan's price

Outputs:
  out/plan-rows.csv    every order row and added line: phase (now, later, dropped), source, cost now, cost later
  out/cuts.csv         one row per decision: dollars saved now, risk, dollars per unit of risk, category, when
  out/later.csv        what waits, by decision, with when it would be bought
  out/order-now-cap.csv  each order-list row (shop/out/order-now.csv) with its status under the cap
  out/summary.json     the totals
  README.md            the tables between the BEGIN/END markers

  python3 budget.py          write everything
  python3 budget.py --check  also exit 1 if the now total (hardware, plus tax and shipping where known) is over the cap
  python3 budget.py --mark   also write the phase columns (phase, phase_when, phase_note, price_status) into
                             ../parts.csv and ../bom-full/bom-full.csv
"""
import csv
import json
import re
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
CAP = 35000.0
TAX = 0.0745  # Provo sales tax (lean/README.md); BYU's exemption covers ME Orders and POs, not card or eBay buys

ORDER_ROWS = FT / "bom-full" / "order-rows.csv"
ORDER_NOW = FT / "shop" / "out" / "order-now.csv"
BOM = FT / "bom-full" / "bom-full.csv"
DECISIONS = HERE / "decisions.csv"
ADDS = HERE / "adds.csv"
MCMASTER = HERE / "mcmaster-2026-12-17.csv"
DIGIKEY = HERE / "digikey-2026-12-17.csv"
READS = HERE / "reads-2026-12-17.csv"
BOUGHT = HERE / "bought.csv"  # Sterling's follow-ups of Dec 19: the FT-1 orders placed on Dec 18, in two rounds
BYU = HERE / "byu-built.csv"  # Sterling's follow-up of Dec 17 06:35 UTC: BYU-built options, like the screw piston

# Vendors whose pages refused the runner and the Pi (bom-full/README.md, "Blocked"). Their prices stand as read
# earlier and are marked "re-read pending" until a local or API read lands (Sterling's follow-up, Dec 17).
BLOCKED = ("mcmaster", "digi-key", "digikey", "mouser", "galco", "newark", "phoenix contact", "wolf automation",
           "albany county")

# Shipping that is known but not in a row's price (order list reads, parts.csv notes). An entry drops out once its row
# is bought (the paid price includes the shipping) or leaves the now list (L5b, Dec 19).
SHIPPING = [
    ("L1", "LTL freight for the laser: the row carries $300 of OCO's $300-600; the other $300 at the high end",
     300.00, "parts.csv L1: $2,099.99 + LTL freight $300-600"),
    ("L3", "Scan head delivery: $1,360.00 with delivery against the $1,286.29 listing", 73.71,
     "parts.csv L3 unit_high"),
    ("L5b", "RTC4 card shipping", 8.80, "parts.csv L5b: US $400.00 + US $8.80 shipping"),
    ("G5", "Trace O2 analyzer shipping", 27.65, "parts.csv G5: US $650.00 + US $27.65 shipping"),
]

MONEY = lambda x: float(x or 0)


def usd(x, cents=False):
    """Prices over $1,000 to the nearest $500 in prose; tables use usd_exact."""
    if cents:
        return f"${x:,.2f}"
    return f"${x:,.0f}"


def usd500(x):
    return f"${round(x / 500.0) * 500:,.0f}"


def read(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def is_byu_shop(r):
    """BYU's own shop time is labor, outside the cap. Every other service is a purchase and counts (Sterling, Dec 17
    07:52 UTC: 'Count outside EDM against the cap; only BYU's own shop time is excluded')."""
    return (r["vendor"] or "").strip().lower().startswith("byu") or r["description"].lower().startswith("byu shop time")


def is_blocked(vendor):
    v = (vendor or "").lower()
    return any(b in v for b in BLOCKED)


def overlay_prices(rows):
    """Lay the Dec 17 live reads over the order rows. Returns {bom_id: note}."""
    notes = {}
    for m in read(MCMASTER):
        if not m["price_usd"]:
            notes[m["bom_id"]] = "McMaster read live Dec 17 05:46-05:48 UTC: sold by length, earlier per-foot price kept"
            continue
        notes[m["bom_id"]] = (f"McMaster read live Dec 17 05:46-05:48 UTC: ${float(m['price_usd']):.2f} per "
                              f"{m['per']} ({m['delivery']})")
        for r in rows:
            if r["bom_id"] == m["bom_id"]:
                r["pack_usd_live"] = float(m["price_usd"])
                r["ext_live"] = round(MONEY(r["packs"]) * float(m["price_usd"]), 2)
    for d in read(DIGIKEY):
        api = d["read_utc"].startswith("2026-12-17T06:30")
        notes[d["bom_id"]] = (f"Digi-Key {'API Dec 17 ~06:30 UTC' if api else 'read live Dec 17 05:55-06:00 UTC'}: "
                              f"${float(d['price_usd_qty1']):.2f} at qty 1"
                              + (f", maker's lead {d['lead_time_mfr_std']}" if d["lead_time_mfr_std"] else "")
                              + (f", {d['stock_note']}" if d["stock_note"] else ""))
        for r in rows:
            if r["bom_id"] == d["bom_id"]:
                q = MONEY(r["qty_FT-1"]) + MONEY(r["spares"])
                r["pack_usd_live"] = float(d["price_usd_qty1"])
                r["ext_live"] = round(max(q, MONEY(r["packs"])) * float(d["price_usd_qty1"]), 2)
    for x in read(READS) if READS.exists() else []:
        if not x["bom_id"] or x["use_price"] != "yes":
            continue
        was = notes.get(x["bom_id"], "")
        notes[x["bom_id"]] = (f"in stock at {x['vendor']}: {x['stock']} at ${float(x['price_usd']):.2f}, read "
                              f"{x['read_utc']}" + (f"; earlier: {was}" if was else ""))
        for r in rows:
            if r["bom_id"] == x["bom_id"]:
                q = MONEY(r["qty_FT-1"]) + MONEY(r["spares"])
                r["pack_usd_live"] = float(x["price_usd"])
                r["ext_live"] = round(max(q, MONEY(r["packs"])) * float(x["price_usd"]), 2)
    return notes


# bought.csv's statuses. Only "bought" is laid over the plan (its paid price replaces the rows it covers). The others
# leave their rows at the plan's price: "pending" (placed, not confirmed; the what-if total lays its recorded price
# over the plan), and OPEN, the orders placed but not paid: "backordered" (charged when it ships), "re-order
# pending" (cancelled and refunded, to be ordered again) and "submitted" (ordered again and in the maker's review, paid
# when it ends). Sterling's update of Dec 22 added the first two; "submitted" is the scan board's re-order of Dec 29.
STATUSES = ("bought", "pending", "backordered", "re-order pending", "submitted")
OPEN = ("backordered", "re-order pending", "submitted")
OPEN_NOTE = {"backordered": "ordered {day}, backordered: charged when it ships",
             "re-order pending": "ordered {day}, cancelled and refunded: re-order pending",
             "submitted": "submitted {day}, in the maker's review: paid when it ends, so don't order it again"}


def status_of(b):
    """A bought.csv row's status (blank means bought); an unknown one stops the run rather than count as bought."""
    s = (b.get("status") or "bought").strip().lower()
    if s not in STATUSES:
        raise SystemExit(f"bought.csv {b.get('row')}: unknown status {s!r} (one of: {', '.join(STATUSES)})")
    return s


def is_pending(b):
    """A purchase that was placed but not confirmed (bought.csv, status 'pending')."""
    return status_of(b) == "pending"


def bought_rows(pending=False):
    """bought.csv's confirmed purchases, or its pending ones."""
    want = "pending" if pending else "bought"
    return [b for b in (read(BOUGHT) if BOUGHT.exists() else []) if status_of(b) == want]


def open_rows():
    """bought.csv's orders placed but not paid (OPEN): their rows stay at the plan's price, and the pending what-if
    leaves them out."""
    return [b for b in (read(BOUGHT) if BOUGHT.exists() else []) if status_of(b) in OPEN]


def read_bought(with_pending=False):
    """{plan key: (purchase, role)} from bought.csv. A purchase covers one or more plan rows (bom ids or added lines'
    ids): the first carries the paid price ('main'), the one named in due_row carries what is due on delivery ('due',
    an estimate until it's paid), and the rest are inside the paid price ('in', $0). Pending purchases are left out
    unless with_pending is set (the what-if total: every pending order went through at its recorded price)."""
    idx = {}
    for b in bought_rows() + (bought_rows(pending=True) if with_pending else []):
        keys = b["covers"].split()
        for k in keys:
            idx[k] = (b, "main" if k == keys[0] else ("due" if k == b["due_row"] else "in"))
    return idx


def bought_cost(b, role):
    return MONEY(b["paid_usd"]) if role == "main" else (MONEY(b["due_on_delivery_usd"]) if role == "due" else 0.0)


def day(iso):
    """'2026-12-18' -> 'Dec 18'."""
    if not iso:
        return "not confirmed"
    y, m, d = (int(x) for x in iso.split("-"))
    return ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m - 1] + f" {d}"


def load(with_pending=False):
    rows = read(ORDER_ROWS)
    live = overlay_prices(rows)
    decisions = read(DECISIONS)
    adds = read(ADDS)
    bought = read_bought(with_pending)
    for a in adds:  # a bought added line carries what was paid (or is due on delivery), not its listing
        if a["add_id"] in bought:
            a["listed_usd"] = a["ext_usd"]
            a["ext_usd"] = f"{bought_cost(*bought[a['add_id']]):.2f}"
    return rows, live, decisions, adds, bought


def mark_bought(row, bought):
    """Lay a purchase over a plan row: what was paid replaces the row's cost, and it is no longer a later buy."""
    hit = bought.get(row["bom_id"])
    if not hit:
        return
    b, role = hit
    when = day(b["bought"])
    cost = bought_cost(b, role)
    src = {"main": f"bought {when} ({b['row']}: {usd(cost)} paid, shipping and tax included)",
           "in": f"bought {when}: inside {b['row']}'s paid price",
           "due": f"bought {when}: about {usd(cost)} due on delivery (estimate)"}[role]
    row.update(phase="now", source=src, cost_now=round(cost, 2), cost_later=0.0, cost_if_check_fails=0.0,
               bought=b["bought"], paid_usd=round(cost, 2) if role == "main" else 0.0,
               due_usd=round(cost, 2) if role == "due" else 0.0)


def decide(rows, decisions):
    by_bom = {d["key"]: d for d in decisions if d["match"] == "bom"}
    by_id = {d["key"]: d for d in decisions if d["match"] == "id"}
    by_token = {d["key"]: d for d in decisions if d["match"] == "token"}
    for r in rows:
        r["decision"] = None
        if r["bom_id"] in by_bom:
            r["decision"] = by_bom[r["bom_id"]]
        elif r["order_list_id"] in by_id:
            r["decision"] = by_id[r["order_list_id"]]
        else:
            toks = r["parts_csv_id"].split()
            hits = [by_token[t] for t in toks if t in by_token]
            # a token decision applies only when every token on the row is covered by one (mixed rows stay)
            if toks and len(hits) == len(toks):
                r["decision"] = hits[0]


def plan(rows, adds, live, bought=None):
    bought = bought or {}
    out = []
    for r in rows:
        sec = r["section"][:1]
        base = r.get("ext_live", MONEY(r["ext_usd"]))
        d = r["decision"]
        row = OrderedDict(
            kind="order row", bom_id=r["bom_id"], order_list_id=r["order_list_id"], parts_csv_id=r["parts_csv_id"],
            section=r["section"], group=r["group"], via=r["via"], subassembly=r["subassembly"],
            description=r["description"], vendor=r["vendor"], part_number=r["part_number"],
            qty=r["qty_FT-1"], packs=r["packs"], cost_listed=round(MONEY(r["ext_usd"]), 2), cost_base=round(base, 2),
            phase="", source="", cost_now=0.0, cost_later=0.0, cost_if_check_fails=0.0,
            decision=d["key"] if d else "", category=d["category"] if d else "", when=d["when"] if d else "",
            price_status="", bought="", paid_usd=0.0, due_usd=0.0)
        if r["bom_id"] in live:
            row["price_status"] = live[r["bom_id"]]
        elif is_blocked(r["vendor"]):
            row["price_status"] = "re-read pending (vendor blocks the runner; local or API read to come)"
        if sec == "D" and is_byu_shop(r):
            row.update(phase="services", source="BYU shop time (labor, outside the cap)", cost_now=0.0)
            row["cost_services"] = round(base, 2)
            out.append(row)
            continue
        row["cost_services"] = 0.0
        if d is None:
            row.update(phase="now", source="buy", cost_now=round(base, 2))
        elif d["action"] == "later":
            # later_usd: what the later buy costs when it isn't this row's own item (issue 549: C1's new Dell
            # becomes the refurbished tower, bought only if the XY2-100 controller's fallback is used)
            row.update(phase="later", source="buy later", cost_later=round(MONEY(d.get("later_usd")) or base, 2))
        elif d["action"] == "lab":
            row.update(phase="now", source="already in the lab", cost_if_check_fails=round(base, 2))
        elif d["action"] == "psc":
            row.update(phase="now", source="from PSC stock")
        elif d["action"] == "drop":
            row.update(phase="dropped", source="dropped")
        elif d["action"] == "qty":
            q_all = MONEY(r["qty_FT-1"]) + MONEY(r["spares"])
            q_now = float(d["new_qty"])
            unit = base / q_all if q_all else 0.0
            row.update(phase="now", source=f"buy {q_now:g} of {q_all:g}", cost_now=round(unit * q_now, 2),
                       cost_later=round(base - unit * q_now, 2))
        elif d["action"] == "trim":
            q_all = MONEY(r["qty_FT-1"]) + MONEY(r["spares"])
            q_now = float(d["new_qty"])
            unit = base / q_all if q_all else 0.0
            row.update(phase="now", source=f"buy {q_now:g} of {q_all:g} (the rest isn't needed)",
                       cost_now=round(unit * q_now, 2))
        elif d["action"] == "sub":
            if d["when"].lower().startswith("never"):
                row.update(phase="dropped", source="replaced (see the added line)")
            else:
                row.update(phase="later", source="replaced now; bought later as the upgrade", cost_later=round(base, 2))
        else:
            raise SystemExit(f"unknown action {d['action']!r} for {d['key']}")
        mark_bought(row, bought)
        out.append(row)
    for a in adds:
        out.append(OrderedDict(
            kind="added line", bom_id=a["add_id"], order_list_id="", parts_csv_id=a["replaces"], section="added",
            group="now", via=a["via"], subassembly="", description=a["item"], vendor=a["vendor"],
            part_number=a["part_number"], qty=a["qty"], packs="", cost_listed=0.0, cost_base=MONEY(a["ext_usd"]),
            phase="now", source=f"buy (in place of {a['replaces']})", cost_now=MONEY(a["ext_usd"]), cost_later=0.0,
            cost_if_check_fails=0.0, decision=a["replaces"], category="substitute", when="",
            price_status=a["price_basis"], bought="", paid_usd=0.0, due_usd=0.0, cost_services=0.0))
        mark_bought(out[-1], bought)
    return out


def taxable(row):
    v = (row["via"] or "").lower()
    return ("card" in v) or ("ebay" in v)


def totals(prow, adds):
    hw_before = sum(r["cost_base"] for r in prow if r["kind"] == "order row" and r["phase"] != "services")
    listed_before = sum(r["cost_listed"] for r in prow if r["kind"] == "order row" and r["phase"] != "services")
    services = sum(r["cost_services"] for r in prow)
    now_hw = sum(r["cost_now"] for r in prow)
    later_hw = sum(r["cost_later"] for r in prow)
    contingent = sum(r["cost_if_check_fails"] for r in prow)
    # known shipping counts only for rows still to buy: a bought row's paid price includes its shipping
    open_ids = {r["order_list_id"] for r in prow
                if r["kind"] == "order row" and r["phase"] == "now" and r["cost_now"] > 0 and not r["bought"]}
    ship_rows = [s for s in SHIPPING if s[0] in open_ids]
    ship = sum(s[2] for s in ship_rows)
    spent = sum(r["paid_usd"] for r in prow)
    due = sum(r["due_usd"] for r in prow)
    add_tax = {a["add_id"]: a["taxable"] == "yes" for a in adds}
    taxed = 0.0
    for r in prow:
        if r["cost_now"] <= 0 or r["bought"]:  # what was paid includes its tax; an import fee isn't taxed
            continue
        if r["kind"] == "added line":
            if add_tax.get(r["bom_id"]):
                taxed += r["cost_now"]
        elif taxable(r):
            taxed += r["cost_now"]
    tax = round(TAX * taxed, 2)
    now_total = now_hw + ship + tax
    tax_all = round(TAX * (now_hw - spent - due), 2)
    return OrderedDict(
        cap=CAP,
        before_hardware_order_rows=round(listed_before, 2),
        before_hardware_with_dec17_reads=round(hw_before, 2),
        services_order_rows=round(services, 2),
        now_hardware=round(now_hw, 2),
        now_shipping_known=round(ship, 2),
        now_taxed_purchases=round(taxed, 2),
        now_sales_tax=tax,
        now_total=round(now_total, 2),
        headroom=round(CAP - now_total, 2),
        bought_paid=round(spent, 2),
        bought_due_on_delivery=round(due, 2),
        left_to_buy_hardware=round(now_hw - spent - due, 2),
        left_to_buy_total=round(now_total - spent - due, 2),
        shipping_counted=[s[0] for s in ship_rows],
        now_total_if_tax_on_everything=round(now_hw + ship + tax_all, 2),
        later_hardware=round(later_hw, 2),
        later_if_owned_items_fail_checks=round(contingent, 2),
        full_machine_hardware=round(now_hw + later_hw, 2),
        passes=bool(now_total <= CAP),
    )


def cuts(prow, decisions, adds):
    add_cost = defaultdict(float)
    for a in adds:
        add_cost[a["replaces"]] += MONEY(a["ext_usd"])
    res = []
    for d in decisions:
        mine = [r for r in prow if r["kind"] == "order row" and r["decision"] == d["key"]]
        base = sum(r["cost_base"] for r in mine)
        now = sum(r["cost_now"] for r in mine) + add_cost.get(d["key"], 0.0)
        saved = base - now
        risk = int(d["risk"])
        res.append(OrderedDict(
            key=d["key"], category=d["category"], action=d["action"], rows=len(mine), cost_before=round(base, 2),
            cost_now=round(now, 2), saved_now=round(saved, 2), risk=risk, saved_per_risk=round(saved / risk, 2),
            when=d["when"], gives_up=d["gives_up"], evidence=d["evidence"],
            items="; ".join(sorted({r["description"][:70] for r in mine}))[:300]))
    # adds whose key is a token-matched G-line etc. are attributed to the decision named in `replaces`
    res.sort(key=lambda c: -c["saved_per_risk"])
    return res


def area_table(prow):
    a = defaultdict(lambda: [0.0, 0.0, 0.0])
    for r in prow:
        if r["phase"] == "services":
            continue
        sub = r["subassembly"].split(" | ")[0] if r["subassembly"] else "Added lines (substitutes)"
        if r["kind"] == "order row":
            a[sub][0] += r["cost_base"]
        a[sub][1] += r["cost_now"]
        a[sub][2] += r["cost_later"]
    return sorted(a.items(), key=lambda kv: -kv[1][0])


NOT_FT1 = {
    "H2": "FT-0's heater supply; FT-1 uses H2b",
    "H2c": "FT-0's shelf for H2",
    "M4": "FT-0's spreader bar",
    "H5": "counted in H2b's rows (the second zone's controller, SSR and heat sink)",
    "H4b": "covered by H4's rod: one 5/16 x 6 in. Macor rod makes both blocks' standoffs (bom-full B0181)",
    "G1": "G1b (the 86 L/min regulator and RMC-104 flowmeter) serves the Ø40 bed too, so FT-0's 27 L/min line isn't "
          "bought again for FT-1 (t3.md)",
    "G10d": "G10c (the RMC-104's hose and CGA 022 adapter) replaces it (t3.md)",
}

# Order-list groups under the cap that differ from Dec 16's (t3.md, the T3 bed in the now build):
GROUP_CAP = {
    "G3b": "now",    # FT-1's gas line: the argon main valve G-01 and the exhaust path, needed for FT-0's purge (Jan 12)
    "F1t": "soon",   # the T3 bed's stock and hardware, for BYU's January shop time
    "F1e": "soon",   # Xometry's T3 block (A22), bore included: order by Fri Dec 18, or on the card by Jan 4
}


def order_now_status(prow, adds):
    """Each row of the order list (shop/out/order-now.csv) with its status under the cap."""
    on = read(ORDER_NOW)
    by_id = defaultdict(list)
    for r in prow:
        if r["kind"] == "order row" and r["phase"] != "services":
            by_id[r["order_list_id"]].append(r)
    adds_by = defaultdict(list)
    for a in adds:
        adds_by[a["order_list_id"]].append(a)
    ap = {r["bom_id"]: r for r in prow if r["kind"] == "added line"}
    res = []
    for o in on:
        rs = by_id.get(o["id"], [])
        subs = adds_by.get(o["id"], [])
        now = sum(r["cost_now"] for r in rs) + sum(MONEY(a["ext_usd"]) for a in subs)
        later = sum(r["cost_later"] for r in rs)
        base = sum(r["cost_base"] for r in rs)
        sources = {r["source"] for r in rs}
        acts = {r["decision"] and r["category"] for r in rs}
        main = max(rs, key=lambda r: r["cost_base"]) if rs else None
        if o["group"] == "dropped" and subs:
            status = "back in, as the substitute for " + ", ".join(sorted({a["replaces"] for a in subs}))
        elif o["group"] == "dropped":
            status = "dropped (Dec 16)"
        elif not rs and subs:
            status = "buy now: added line (in place of " + ", ".join(sorted({a["replaces"] for a in subs})) + ")"
        elif not rs:
            status = "not ordered for FT-1: " + NOT_FT1.get(o["id"], "not in FT-1's order rows")
        elif main["source"].startswith("replaced"):
            status = ("substitute now: " + "; ".join(sorted({a["item"].split(":")[0][:48] for a in subs})) if subs
                      else "substitute now (see the added lines)") + (
                      "; this row later" if main["phase"] == "later" else "; this row dropped")
        elif all(r["phase"] == "later" for r in rs):
            status = "later"
        elif all(r["source"] == "already in the lab" for r in rs):
            status = "already in the lab"
        elif main["source"] == "already in the lab":
            status = "buy now, trimmed (part in the lab)"
        elif later > 0 or any(r["source"] == "already in the lab" for r in rs):
            status = "buy now, trimmed" + (" (part in the lab)" if any(r["source"] == "already in the lab" for r in rs) else " (rest later)")
        elif "from PSC stock" in sources:
            status = "buy now (bulk wire from PSC stock)"
        else:
            status = "buy now"
        if subs and status.startswith("buy now") and not status.startswith("buy now: added line"):
            status += " + " + "; ".join(sorted({a["item"].split(":")[0][:48] for a in subs}))
        got = [r for r in rs if r["bought"]] + [ap[a["add_id"]] for a in subs if ap[a["add_id"]]["bought"]]
        if got:  # bought (Dec 18): what was paid, and what of the row is left
            paid = sum(r["paid_usd"] for r in got)
            due = sum(r["due_usd"] for r in got)
            named = sorted({r["description"].split(":")[0].split(",")[0][:60] for r in got
                            if r["kind"] == "added line" and r["paid_usd"]})
            status = (f"bought {day(got[0]['bought'])}" + (": " + "; ".join(named) if named else "")
                      + f" ({usd(paid)} paid" + (f", about {usd(due)} due on delivery" if due else "") + ")")
            orig = [r for r in rs if r["source"].startswith("replaced")]
            if orig:
                status += ("; the part it replaces waits for later" if any(r["phase"] == "later" for r in orig)
                           else "; in place of the row's own part")
            if any(r["phase"] == "now" and r["cost_now"] > 0 and not r["bought"] for r in rs) or any(
                    not ap[a["add_id"]]["bought"] for a in subs):
                status += "; the rest still to buy"
        pend_here = sorted({b["row"] for b in bought_rows(pending=True)
                            if set(b["covers"].split()) & ({r["bom_id"] for r in rs} | {a["add_id"] for a in subs})})
        if pend_here:
            status += "; an order placed Dec 18 is pending (confirm in bought.csv)"
        for b in open_rows():  # placed but not paid: backordered, or cancelled for a re-order
            if set(b["covers"].split()) & ({r["bom_id"] for r in rs} | {a["add_id"] for a in subs}):
                status += f"; {OPEN_NOTE[status_of(b)].format(day=day(b['bought']))} (bought.csv {b['row']})"
        d = next((r for r in rs if r["decision"]), None)
        grp = o["group"] if o["group"] != "dropped" else (subs[0]["group"] if subs else "dropped")
        grp = GROUP_CAP.get(o["id"], grp)
        res.append(OrderedDict(
            id=o["id"], item=o["item"], group_dec16=o["group"], group_cap=grp, via=o["via"], approve_by=o["approve_by"],
            price_dec16=o["price_today_usd"], cost_order_rows=round(base, 2), status=status,
            bought=got[0]["bought"] if got else "", paid_usd=round(sum(r["paid_usd"] for r in got), 2),
            cost_now=round(now, 2), cost_later=round(later, 2),
            substitute="; ".join(f"{a['add_id']} {a['item'][:60]} ({usd(MONEY(a['ext_usd']), True)})" for a in subs),
            when=d["when"] if d else ""))
    return res


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def byu_totals():
    """Sums over byu-built.csv: what the recommended BYU builds take off the later list, and their hours."""
    rows = read(BYU) if BYU.exists() else []
    later = [r for r in rows if r["take"] == "later"]
    opts = [r for r in rows if r["take"] in ("option", "fallback")]
    return dict(
        later_saves_low=sum(MONEY(r["later_saves_low"]) for r in later),
        later_saves_high=sum(MONEY(r["later_saves_high"]) for r in later),
        later_hours_low=sum(MONEY(r["hours_low"]) for r in later),
        later_hours_high=sum(MONEY(r["hours_high"]) for r in later),
        later_items=[r["short"] for r in later],
        options=[(r["short"], MONEY(r["now_saves_low"]), MONEY(r["now_saves_high"]), r["take"]) for r in opts],
    ), rows


def md_byu():
    b, rows = byu_totals()
    if not rows:
        return ""
    def rng(lo, hi, money=True):
        f = (lambda x: usd(x)) if money else (lambda x: f"{x:g}")
        return f(float(lo)) if float(lo) == float(hi) else f"{f(float(lo))}-{f(float(hi)).lstrip('$')}"
    out = ["| option | BOM rows | bought | BYU-built | parts | build hours (labor, outside the cap) | risk (1-5) | "
           "does a safety review need the bought one? | verdict |",
           "|---|---|---:|---|---:|---:|---:|---|---|"]
    for r in rows:
        parts = rng(r["parts_low"], r["parts_high"]) if r["parts_basis"] else "n/a"
        hours = rng(r["hours_low"], r["hours_high"], money=False) if MONEY(r["hours_high"]) else "n/a"
        out.append(f"| {r['item']} | {r['bom_ids']} | {usd(MONEY(r['bought_usd']))} | {r['byu_built']} | {parts} | "
                   f"{hours} | {r['risk'] or 'n/a'} | {r['safety_review_needs_bought']} | **{r['verdict']}** |")
    out.append("")
    out.append(f"Building {', '.join(b['later_items'][:-1])} and {b['later_items'][-1]} later takes "
               f"**{usd(b['later_saves_low'])}-{usd(b['later_saves_high']).lstrip('$')} off the later "
               f"list** for {b['later_hours_low']:g}-{b['later_hours_high']:g} hours of BYU labor, which doesn't count against "
               f"the cap. Nothing on the now list changes. If the now list needs headroom (the vacuum check, say), the options "
               f"are " + "; ".join(f"{i} ({rng(lo, hi)})" for i, lo, hi, _ in b["options"]) + ".")
    return "\n".join(out)


def md_summary(t, prow):
    lines = [
        "| | hardware | shop time and services (labor, outside the cap) |",
        "|---|---:|---:|",
        f"| **Before:** the order rows as they stood (`bom-full/order-rows.csv`, PR 466's mix) | "
        f"{usd(t['before_hardware_order_rows'])} | {usd(t['services_order_rows'])} |",
        f"| Before, with the Dec 17 reads (McMaster, Digi-Key, in-stock distributors) | {usd(t['before_hardware_with_dec17_reads'])} | |",
        f"| **Now:** the first working FT-1 (the Ø40 and T3 beds), with the Dec 18 buys at what was paid | "
        f"**{usd(t['now_hardware'])}** | |",
        f"| + shipping known but not in the prices (rows still to buy) | {usd(t['now_shipping_known'])} | |",
        f"| + Utah sales tax, 7.45 %, on the card and eBay buys still to make ({usd(t['now_taxed_purchases'])}; ME Orders "
        f"and POs are exempt) | {usd(t['now_sales_tax'])} | |",
        f"| **Now, total against the $35,000 cap** | **{usd(t['now_total'])}** | |",
        f"| Headroom under the cap | {usd(t['headroom'])} | |",
        f"| of which bought on Dec 18 ([`bought.csv`](bought.csv); paid, shipping and tax included) | "
        f"{usd(t['bought_paid'])} | |",
        f"| of which due on delivery (the used Zaber's import fee, estimate) | {usd(t['bought_due_on_delivery'])} | |",
        f"| **of which left to buy now**, with its tax and known shipping | **{usd(t['left_to_buy_total'])}** | |",
        f"| Now, if tax were charged on everything still to buy | {usd(t['now_total_if_tax_on_everything'])} | |",
        f"| **Later:** deferred and upgrade rows (with when each is bought, [below](#later-what-waits-and-when)) | "
        f"**{usd(t['later_hardware'])}** | |",
        f"| Later, only if an owned item fails its check (the Nilfisk vacuum, the Class D, the respirators, the powder cabinet) | "
        f"{usd(t['later_if_owned_items_fail_checks'])} | |",
        f"| **Full machine, now + later** | **{usd(t['full_machine_hardware'])}** | |",
    ]
    b, rows = byu_totals()
    if rows:
        lines.insert(-1, f"| Later, if {', '.join(b['later_items'][:-1])} and {b['later_items'][-1]} are BYU-built "
                         f"([below](#byu-built-options); estimates) | "
                         f"{usd(t['later_hardware'] - b['later_saves_high'])}-"
                         f"{usd(t['later_hardware'] - b['later_saves_low']).lstrip('$')} | |")
    return "\n".join(lines)


def group_cuts(cs, decisions):
    """Decisions grouped by their `cut` label: one line a cut in the README, ranked by dollars saved per unit of risk."""
    label = {d["key"]: d["cut"] for d in decisions}
    g = OrderedDict()
    for c in cs:
        k = label[c["key"]]
        e = g.setdefault(k, OrderedDict(cut=k, keys=[], categories=[], saved_now=0.0, cost_before=0.0, cost_now=0.0,
                                        risk=0, when=[], gives_up=[]))
        e["keys"].append(c["key"])
        if c["category"] not in e["categories"]:
            e["categories"].append(c["category"])
        e["saved_now"] += c["saved_now"]
        e["cost_before"] += c["cost_before"]
        e["cost_now"] += c["cost_now"]
        e["risk"] = max(e["risk"], c["risk"])
        if c["when"] and c["when"] not in e["when"]:
            e["when"].append(c["when"])
        if c["saved_now"] > 0.5 and c["gives_up"] not in e["gives_up"]:
            e["gives_up"].append(c["gives_up"])
    out = [e for e in g.values() if e["saved_now"] > 0.5]
    for e in out:
        e["saved_per_risk"] = e["saved_now"] / e["risk"]
    out.sort(key=lambda e: -e["saved_per_risk"])
    return out


def md_cuts(gc):
    lines = ["| rank | cut | category | saved now | risk (1-5) | saved per unit of risk | bought later, if at all |",
             "|---:|---|---|---:|---:|---:|---|"]
    for k, e in enumerate(gc, 1):
        when = "; ".join(e["when"]) if e["when"] else ""
        lines.append(f"| {k} | {e['cut']} | {', '.join(e['categories'])} | {usd(e['saved_now'])} | {e['risk']} | "
                     f"{usd(e['saved_per_risk'])} | {when} |")
    tot = sum(e["saved_now"] for e in gc)
    lines.append(f"| | **all cuts** | | **{usd(tot)}** | | | |")
    return "\n".join(lines)


def md_gives_up(gc):
    lines = []
    for k, e in enumerate(gc, 1):
        lines.append(f"{k}. **{e['cut']}** ({usd(e['saved_now'])}, risk {e['risk']}): " + " ".join(
            g[0].upper() + g[1:] + ("" if g.endswith(".") else ".") for g in e["gives_up"]))
    return "\n".join(lines)


def md_later(cs):
    lines = ["| decision | rows | cost later | when |", "|---|---:|---:|---|"]
    for c in sorted(cs, key=lambda c: -c["cost_before"]):
        if c["action"] not in ("later", "sub", "qty") or c["cost_before"] <= 0:
            continue
        later = c["cost_before"] if c["action"] != "qty" else c["cost_before"] - c["cost_now"]
        if c["action"] == "sub" and c["when"].lower().startswith("never"):
            continue
        lines.append(f"| {c['key']} | {c['rows']} | {usd(later)} | {c['when']} |")
    return "\n".join(lines)


def md_areas(at):
    lines = ["| sub-assembly | before | now | later |", "|---|---:|---:|---:|"]
    for k, (b, n, l) in at:
        lines.append(f"| {k} | {usd(b)} | {usd(n)} | {usd(l)} |")
    tb = sum(v[0] for _, v in at)
    tn = sum(v[1] for _, v in at)
    tl = sum(v[2] for _, v in at)
    lines.append(f"| **total** | **{usd(tb)}** | **{usd(tn)}** | **{usd(tl)}** |")
    return "\n".join(lines)


def md_psc(prow):
    lines = ["| row | wire | length in the BOM | pull from PSC (with 20 % extra) |", "|---|---|---:|---:|"]
    for r in prow:
        if r["source"] == "from PSC stock":
            q = MONEY(r["qty"])
            lines.append(f"| {r['bom_id']} | {r['description'][:80]} | {q:g} m | {q * 1.2:.1f} m |")
    return "\n".join(lines)


def md_order_now(on, adds):
    g = defaultdict(lambda: [0.0, 0.0, 0])
    for o in on:
        g[o["group_dec16"]][0] += o["cost_order_rows"]
        g[o["group_cap"]][1] += o["cost_now"]
        g[o["group_dec16"]][2] += 1
    lines = ["| group | rows | before (order rows) | under the cap, bought now |", "|---|---:|---:|---:|"]
    for k in ("now", "soon", "wait", "dropped"):
        if k in g:
            lines.append(f"| {k} | {g[k][2]} | {usd(g[k][0])} | {usd(g[k][1])} |")
    tb = sum(v[0] for v in g.values())
    tn = sum(v[1] for v in g.values())
    lines.append(f"| **total** | **{sum(v[2] for v in g.values())}** | **{usd(tb)}** | **{usd(tn)}** |")
    return "\n".join(lines)


def md_order_rows(on):
    order = {"now": 0, "soon": 1, "wait": 2, "dropped": 3}
    lines = ["| id | item | Dec 16 group | under the cap | now | later | when |",
             "|---|---|---|---|---:|---:|---|"]
    for o in sorted(on, key=lambda o: (order.get(o["group_dec16"], 9), o["id"])):
        item = o["item"].split(":")[0][:60].replace("|", "/")
        lines.append(f"| {o['id']} | {item} | {o['group_dec16']} | {o['status']} | {usd(o['cost_now'])} | "
                     f"{usd(o['cost_later'])} | {o['when']} |")
    return "\n".join(lines)


ORDER_NOW_MD = FT / "shop" / "order-now.md"


COUNT_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
               "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


def count_word(n):
    return COUNT_WORDS[n] if 0 <= n < len(COUNT_WORDS) else str(n)


def orders_phrase(t):
    """bought.csv's orders by status: 'thirteen bought in two rounds, one pending, one backordered and one cancelled
    for a re-order'."""
    parts = [f"{count_word(t['bought_orders'])} bought in two rounds"]
    if t["pending_orders"]:
        parts.append(f"{count_word(t['pending_orders'])} pending")
    words = {"backordered": "backordered", "re-order pending": "cancelled for a re-order",
             "submitted": "submitted and in the maker's review"}
    parts += [f"{count_word(n)} {words[s]}" for s, n in t["open_by_status"].items() if n]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def md_bought(t, link="bought.csv"):
    """The Dec 18 purchases (bought.csv), for the README and the top of shop/order-now.md: the confirmed orders, then
    the pending ones with a place to confirm each, then the ones placed but not paid (backordered, or cancelled for a
    re-order)."""
    rows, pend, opn = bought_rows(), bought_rows(pending=True), open_rows()
    if not rows and not pend and not opn:
        return ""
    out = ["| row | bought | item | vendor | paid, shipping and tax included | arrives | needed by |",
           "|---|---|---|---|---:|---|---|"]
    for b in rows:
        paid = f"about {usd(MONEY(b['paid_usd']))}" + (f" + about {usd(MONEY(b['due_on_delivery_usd']))} due on delivery"
                                                       if MONEY(b["due_on_delivery_usd"]) else "")
        out.append(f"| {b['row']} | {day(b['bought'])} | {b['item']} | {b['vendor']} | {paid} | {b['arrives_note']} | "
                   f"{day(b['need_by'])}: {b['need_for']} |")
    out.append(f"| | | **all {count_word(len(rows))}** | | **about {usd(t['bought_paid'])}** + about "
               f"{usd(t['bought_due_on_delivery'])} due on delivery | | |")
    if pend:
        one = len(pend) == 1
        it = "it" if one else "one"
        out += ["",
                f"**Pending: {count_word(len(pend))} order{'' if one else 's'} placed on the evening of Dec 18 that "
                f"{'was' if one else 'were'} not confirmed when this was written.** Sterling: to confirm {it}, change its "
                "`status` in [`bought.csv`](" + link + ") "
                "from `pending` to `bought`, fill in `bought` (the date), correct `paid_usd` and the arrival columns, and "
                f"run `python3 budget.py`. If {it} did not go through, delete its row: the plan already carries it at the "
                "plan price, and it joins the Jan 4 list.",
                "",
                "| row | item | vendor | about, if it went through | plan price | needed by | confirmed? |",
                "|---|---|---|---:|---:|---|---|"]
        for b in pend:
            note = b["arrives_note"].strip()
            out.append(f"| {b['row']} | {b['item']} | {b['vendor']} | about {usd(MONEY(b['paid_usd']))} | "
                       f"{usd(t['pending_plan_by_row'].get(b['row'], 0.0), True)} | {day(b['need_by'])}: {b['need_for']} | "
                       f"not yet{': ' + note if note else ''} |")
        if not one:
            out.append(f"| | **all {count_word(len(pend))}** | | **about {usd(t['pending_recorded'])}** | "
                       f"**{usd(t['pending_plan'], True)}** | | |")
    if opn:
        one = len(opn) == 1
        out += ["",
                f"**Placed but not paid: {count_word(len(opn))} order{'' if one else 's'}.** "
                f"{'It stays' if one else 'Each stays'} in the plan at the plan's price until it is paid; then change its "
                "`status` in [`bought.csv`](" + link + ") to `bought` and fill in `paid_usd` and the arrival columns.",
                "",
                "| row | ordered | status | item | vendor | plan price | where it stands | needed by |",
                "|---|---|---|---|---|---:|---|---|"]
        for b in opn:
            out.append(f"| {b['row']} | {day(b['bought'])} | {status_of(b)} | {b['item']} | {b['vendor']} | "
                       f"{usd(t['open_plan_by_row'].get(b['row'], 0.0), True)} | {b['arrives_note']} | "
                       f"{day(b['need_by'])}: {b['need_for']} |")
    if pend or opn:
        held = " and ".join(x for x in (
            ("the pending order" + ("s" if len(pend) > 1 else "")) if pend else "",
            f"the {count_word(len(opn))} order{'' if len(opn) == 1 else 's'} placed but not paid" if opn else "") if x)
        s = (f"The now total, {usd(t['now_total'])} (headroom {usd(t['headroom'])}), carries {held} at the plan's "
             "prices.")
        if pend:
            who = "the pending order" if len(pend) == 1 else f"all {count_word(len(pend))} pending orders"
            s += (f" If {who} went through as recorded, it is {usd(t['now_total_if_pending_bought'])} (headroom "
                  f"{usd(t['headroom_if_pending_bought'])}).")
        out += ["", s]
    return "\n".join(out)


# The chiller under the cap (L10 in place of the loop, L10w): Sterling's follow-up of Dec 19 asked for a fresh pick.
CHILLER_NOTE = ("changed by the Dec 19 rubber-duck ([`rubber-duck-dec18.md`](rubber-duck-dec18.md) §5). Boss's shop "
                "lists no CW-5300: its $747 item is the CW-5200 110 V (SKU 400018), rated 1.43 kW. Buy Boss's CW-6000 "
                "($1,395) if Boss confirms a 110 V DH or DI and Sterling accepts about $400 over the cap, else the "
                "CW-5200; either way with the Procon booster, its relief at 35 psi, on loop R (the laser alone on the "
                "chiller line, the head on a needle-valved branch, the dump on tap water). Order it through ME Orders on "
                "Mon Jan 4, by Thu Jan 7 at the latest. The pick before the review was a CW-5300DH with the booster in a "
                "series loop ([`../cooling/series.md`](../cooling/series.md))")


def order_now_section(t, on, adds):
    """The 'Under the $35,000 cap' section at the top of shop/order-now.md."""
    g = t["order_list_under_cap_by_group"]
    was = defaultdict(float)
    for o in read(ORDER_NOW):
        was[o["group"]] += MONEY(o["price_today_usd"])
    by = {o["id"]: o for o in on}
    def ids(pred):
        return ", ".join(o["id"] for o in sorted(on, key=lambda o: o["id"]) if pred(o))
    later_now = ids(lambda o: o["group_dec16"] == "now" and o["status"].startswith("later"))
    later_soon = ids(lambda o: o["group_dec16"] == "soon" and o["status"].startswith("later"))
    lab = ids(lambda o: o["status"] == "already in the lab")
    part_lab = ids(lambda o: o["status"] == "buy now, trimmed (part in the lab)")
    subs = ids(lambda o: o["status"].startswith("substitute"))
    head = f"""## Under the $35,000 cap (issue 544)

**Re-marked Thu Dec 17 for Sterling's $35,000 hardware budget (labor excluded), and on Sat Dec 19 for the orders
placed Fri Dec 18, updated Tue Dec 22 ({orders_phrase(t)}).** Every row keeps its line below, and the table here says whether it's bought, still to buy now,
bought in part, substituted, already in the lab, or waits for a later budget. The plan and its reasons are in [`../budget-35k/README.md`](../budget-35k/README.md); costs here are the BOM's
order rows ([`../bom-full/order-rows.csv`](../bom-full/order-rows.csv)), so they include packs and spares and can differ
a little from the single prices in the sections below. Prose rounds to the nearest $500.

**Bought Fri Dec 18** ([`../budget-35k/bought.csv`](../budget-35k/bought.csv); rounded, shipping and tax included; no
order numbers or card details here):

{md_bought(t, "../budget-35k/bought.csv")}

- **Spent: about {usd(t['bought_paid'])}** on {count_word(t['bought_orders'])} orders, plus about
  {usd(t['bought_due_on_delivery'])} of import fee on the used Zaber at delivery. **Left to buy now:
  {usd(t['left_to_buy_total'])}** with its tax and known shipping (the unconfirmed and unpaid orders included, at the plan's
  prices), for a now total of {usd(t['now_total'])} against $35,000.
- **Round 2 (the evening of Dec 18):** Zaber's 48 V supply and X-USBDC cable, the CN708 limit controller with the M8
  plug, the HRP-600-24, the eletechsup input board with a USB to RS485 adapter, Xometry's T3 block (MK-24-S) and five
  of Xometry's six CNC pieces. The Saginaw box (E1), ordered the same night, is backordered (above). **MK-07, the rod gland plate, was
  left out on purpose** (PR 562 plans a redrawn port plate S), so its row stays in the plan at $203.46 until that
  lands. What was checked about each buy, and what to do before the parts arrive, is in
  [`rubber-duck-dec18.md`](rubber-duck-dec18.md). Its corrected ME Orders list for Mon Jan 4 is
  [`out/jan4.csv`](out/jan4.csv), with the vendor orders in the order to place them in
  [`out/jan4-doc.md`](out/jan4-doc.md).
- **Not bought: the RTC4 card (L5b).** It is the fallback only if the scan controller board (A30) misses its Jan 12
  bench gate, so it waits with C1's Windows PC.
- **The used Zaber (M1d) is a hedge.** Its acceptance test is by Fri Jan 8 (Wed Jan 13 at the latest). PR 484 picks
  between it and its custom recoater on Wed Jan 20 (route C), and any return is opened by Fri Jan 22, before the
  30-day window closes about Jan 29 ([`rubber-duck-dec18.md`](rubber-duck-dec18.md) §7; PR 484 has taken these
  dates).
- **The beam dump (L9) is Kentek's ABD-2CNP**, in place of EKSMA's (out of stock). EKSMA's banjos, bolts, washers,
  spacers, 1/4 in. hose and reducers drop out; AutomationDirect's 10 mm push-to-connect fittings (MS10M-14N-B),
  Parker 126HBL-6-4 barbs and a diverging lens (Edmund #21-027) come in. The Kentek takes under 150 W/cm², so at 400 W
  the beam must be at least about 19 mm across on its target, which the f-theta can't give inside the box: the lens on
  the dump's stand does ([`../README.md`](../README.md) §3.2, item 4). The copper cone dump stays a recorded fallback.
- **The chiller (L10) is not bought yet:** {CHILLER_NOTE}.

- **New order-now total: about {usd500(t['order_now_total'])}** (the Dec 16 list said about {usd500(was['now'])}).
  Order soon: about {usd500(t['order_soon_total'])} (was about {usd500(was['soon'])}). Wait: about
  {usd500(t['order_wait_total'])} (was about {usd500(was['wait'])}).
- **Also bought now, outside these rows:** about {usd500(t['not_on_order_list_now'])} of made pieces bought outside
  (sections 5 and 5b) and build consumables.
- **All of it: {usd(t['now_hardware'])} of hardware, {usd(t['now_total'])} with known shipping and the tax on card and
  eBay buys, against $35,000.** The rest of FT-1's hardware, {usd(t['later_hardware'])}, waits for a later budget.
- **Thursday morning changes** (section 0):
  - **Don't send the Zaber requisition.** The recoater is the used X-LSM150A from eBay (257294464067), bought
    Dec 18 (above). Zaber's 48 V supply (C5) and the X-USBDC (M1e, added line A70) were bought with it on Dec 18.
    The piston is the BYU-built screw stage (issue 435): its parts are on the card (Amazon,
    StepperOnline) and through ME Orders (AutomationDirect, Digi-Key). The X-VSR20A and X-LSM150B-E03 wait.
  - **The used one-offs:** L1, L3, L4 and G5 were bought Dec 18 (above); L5b, the RTC4 card, waits as the fallback.
    Their backups (section 1a, about $5,500) are not under the cap.
  - **Don't order now; these wait** (the table says until when): {later_now} from "now"; {later_soon} from
    "soon". Most are the in-situ monitoring.
  - **Already in the lab, don't order:** {lab}. Each has a check first (the Nilfisk's nameplate and Nilfisk's
    written OK for AlSi10Mg; the Amerex B570 on the wall within 75 ft; the operators' fit tests). In {part_lab}, buy
    only what the lab doesn't have (S21: the steel cans, not the cabinet).
  - **Substituted:** {subs}: see the table.
  - **The T3 bed (three sub-size E8 bars) is in the now build, with the Ø40 bed** ([`../budget-35k/t3.md`](../budget-35k/t3.md),
    Sterling's question of 07:52 UTC). It adds about $1,500 to the now list:
    - **Order now:** G1b and G10c (the 86 L/min regulator, the RMC-104 flowmeter and its hose) in place of FT-0's G1
      and G10d. They serve both beds, for about $25 more. And G3b, the box's gas line, moves up from "wait": its argon
      main valve (G-01), feed and exhaust bulkheads, tee, reducers and check valve are FT-0's purge path on Jan 12,
      not only the T3 bed's.
    - **Order soon:** F1t (the T3 pieces' stock and hardware, for BYU's January shop time) and F1e, which is now
      Xometry's whole MK-24-S block with the bore (A22, $256.99 on quote Q23-3973-3309 of Dec 12; re-quote before
      ordering) in place of an outside shop's wire EDM ($800). Bought Dec 18 on the card, re-priced at $271 (above). The T3 hopper set (MK-28, $58.64) joins the outside pieces.
    - **Wait:** G2b (the two-cylinder header) and G2's second cylinder, until the College industrial hygienist clears
      a second cylinder on a manifold (issue 190, Oct 8: at most two cylinders in the booth, not manifolded), and until the
      Nilfisk check passes. If either fails, the T3 lines move to later and the now build is the Ø40 bed alone
      (variant (c) in t3.md, about $33,500).
  - **Bulk hookup wire** in C6 and H2b comes from PSC stock (the pull list is in the budget README).
  - **Interlock parts:** the Omron G9SE-201 safety relay stays on the Digi-Key order: Digi-Key's API shows 215 in
    stock (Sterling's follow-up, ~06:30 UTC; the 17 weeks is the maker's lead). Master Electronics /
    Onlinecomponents.com has 30 at $217.00 if the lower price matters. The IDEC FB3W-413Z control box has none at
    Digi-Key (27 weeks): buy it from RS, formerly Allied (17 in stock, $54.61, Findchips, Dec 17 06:12 UTC), or
    another in-stock 4-hole 22 mm box. Confirm RS's count at checkout: its page refused the rig.
  - **Low stock:** the Omega CN708 limit controller (H2b) had only 6 at Digi-Key (12 weeks after that); it was
    bought Dec 18 (above).
  - **BYU-built options** (Sterling's follow-up of 06:35 UTC): nothing on this list changes. The workbench, the beam
    dump and both boxes stay bought. The glovebox, the cylinder stand and the lights get built later. The beam dump is
    Kentek's, bought Dec 18; the copper cone dump stays a recorded fallback (the budget README's BYU-built table).
  - **Chiller (L10, wait):** the CW-6000DN of Dec 17 is ruled out (up to 16.3 A on the 120 V / 20 A circuit, and not
    in stock); {CHILLER_NOTE}.

"""
    return head + md_order_now(on, adds) + "\n\n" + md_order_rows(on) + "\n"


def write_order_now_md(t, on, adds):
    if not ORDER_NOW_MD.exists():
        return
    txt = ORDER_NOW_MD.read_text()
    block = "<!-- BEGIN budget-35k -->\n" + order_now_section(t, on, adds).rstrip() + "\n<!-- END budget-35k -->\n"
    pat = re.compile(r"<!-- BEGIN budget-35k -->.*?<!-- END budget-35k -->\n", re.S)
    if pat.search(txt):
        txt = pat.sub(lambda m: block, txt)
    else:
        title, rest = txt.split("\n", 1)
        txt = title + "\n\n" + block + rest
    ORDER_NOW_MD.write_text(txt)


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- BEGIN {name} -->\n)(.*?)(<!-- END {name} -->)", re.S)
    if not pat.search(text):
        return text
    return pat.sub(lambda m: m.group(1) + body.rstrip() + "\n" + m.group(3), text)


def compute():
    """Everything the plan needs, with nothing written: (plan rows, totals, cuts, grouped cuts, areas, order list, adds,
    decisions). bom-full/check.py calls this for its cap check."""
    rows, live, decisions, adds, bought = load()
    decide(rows, decisions)
    prow = plan(rows, adds, live, bought)
    t = totals(prow, adds)
    cs = cuts(prow, decisions, adds)
    gc = group_cuts(cs, decisions)
    at = area_table(prow)
    on = order_now_status(prow, adds)
    on_groups = defaultdict(float)
    for o in on:
        on_groups[o["group_cap"]] += o["cost_now"]
    for a in adds:
        if a["order_list_id"] not in {o["id"] for o in on}:
            on_groups[a["group"]] += MONEY(a["ext_usd"])
    t["order_list_under_cap_by_group"] = {k: round(v, 2) for k, v in on_groups.items()}
    t["order_now_total"] = round(on_groups.get("now", 0), 2)
    t["order_soon_total"] = round(on_groups.get("soon", 0), 2)
    t["order_wait_total"] = round(on_groups.get("wait", 0), 2)
    t["order_list_total_now"] = round(sum(on_groups.values()), 2)
    t["not_on_order_list_now"] = round(t["now_hardware"] - t["order_list_total_now"], 2)
    # the pending orders (bought.csv, status "pending"): what the plan carries for them, and the total if every one
    # went through at its recorded price
    pend = bought_rows(pending=True)
    by_key = {r["bom_id"]: r for r in prow}
    add_tax = {a["add_id"]: a["taxable"] == "yes" for a in adds}

    def plan_price(b):
        """What the plan carries for an order that isn't paid: its rows' cost now, with the tax where it applies."""
        c = 0.0
        for k in b["covers"].split():
            r = by_key.get(k)
            if r is None:
                raise SystemExit(f"bought.csv {b['row']}: {k} is not an order row or an added line")
            taxed = add_tax.get(k, False) if r["kind"] == "added line" else taxable(r)
            c += r["cost_now"] * (1 + TAX if taxed else 1)
        return round(c, 2)

    plan_by_row = {b["row"]: plan_price(b) for b in pend}
    # the orders placed but not paid (backordered, or cancelled for a re-order): at the plan's price, like a pending
    # order's, but not in the what-if below
    opn = open_rows()
    t["open_orders"] = len(opn)
    t["open_by_status"] = {s: sum(1 for b in opn if status_of(b) == s) for s in OPEN}
    t["open_plan_by_row"] = {b["row"]: plan_price(b) for b in opn}
    t["open_plan"] = round(sum(t["open_plan_by_row"].values()), 2)
    t["pending_orders"] = len(pend)
    t["pending_recorded"] = round(sum(MONEY(b["paid_usd"]) + MONEY(b["due_on_delivery_usd"]) for b in pend), 2)
    t["pending_plan_by_row"] = plan_by_row
    t["pending_plan"] = round(sum(plan_by_row.values()), 2)
    if pend:
        rows2, live2, decisions2, adds2, bought2 = load(with_pending=True)
        decide(rows2, decisions2)
        t2 = totals(plan(rows2, adds2, live2, bought2), adds2)
        t["now_total_if_pending_bought"] = t2["now_total"]
        t["headroom_if_pending_bought"] = t2["headroom"]
    else:
        t["now_total_if_pending_bought"] = t["now_total"]
        t["headroom_if_pending_bought"] = t["headroom"]
    t["bought_orders"] = len(bought_rows())
    b, brows = byu_totals()
    if brows:
        t["byu_later_saves"] = [round(b["later_saves_low"], 2), round(b["later_saves_high"], 2)]
        t["byu_later_hours"] = [b["later_hours_low"], b["later_hours_high"]]
        t["later_hardware_if_byu_built"] = [round(t["later_hardware"] - b["later_saves_high"], 2),
                                            round(t["later_hardware"] - b["later_saves_low"], 2)]
    return prow, t, cs, gc, at, on, adds, decisions


PHASE_COLS = ["phase", "phase_when", "phase_note", "price_status"]


def _with_cols(fields):
    return [f for f in fields if f not in PHASE_COLS] + PHASE_COLS


def mark_bom_full(prow, adds, path=BOM):
    """Add or refresh bom-full.csv's phase columns from the plan (rows are never deleted)."""
    with open(path, newline="") as fh:
        rd = csv.DictReader(fh)
        fields, rows = _with_cols(rd.fieldnames), list(rd)
    plan_by = {r["bom_id"]: r for r in prow if r["kind"] == "order row"}
    added = {}
    for a in adds:  # added lines that are bom-full rows ordered for FT-0 or another configuration
        m = re.search(r"bom-full (B\d{4})", a["price_basis"])
        if m:
            added[m.group(1)] = a
    for r in rows:
        pr = plan_by.get(r["bom_id"])
        if r["subassembly"] == "Services":
            r["phase"], r["phase_when"] = "services", ""
            r["phase_note"] = "shop time or an outside service: labor, outside the cap"
            r["price_status"] = ""
            continue
        if pr is not None:
            if pr["phase"] == "services":
                r["phase"], r["phase_note"] = "services", "shop time or an outside service: labor, outside the cap"
            elif pr["phase"] == "dropped":
                r["phase"], r["phase_note"] = "dropped", pr["source"]
            else:
                r["phase"] = pr["phase"]
                r["phase_note"] = pr["source"] if pr["source"] != "buy" else ""
            r["phase_when"] = pr["when"] if pr["phase"] == "later" or pr["cost_later"] else ""
            r["price_status"] = pr["price_status"]
        elif r["bom_id"] in added:
            a = added[r["bom_id"]]
            r["phase"], r["phase_when"] = "now", ""
            r["phase_note"] = f"bought for FT-1 in place of {a['replaces']} (budget-35k/adds.csv {a['add_id']})"
            r["price_status"] = "re-read pending (vendor blocks the runner)" if is_blocked(r["vendor"]) else ""
        else:
            r["phase"], r["phase_when"] = "not for FT-1", ""
            r["phase_note"] = "not in FT-1's order rows (another configuration, or not chosen)"
            r["price_status"] = "re-read pending (vendor blocks the runner)" if is_blocked(r["vendor"]) else ""
    with open(path, "w", newline="") as fh:  # bom_full.py writes CRLF (csv's default); keep it
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def mark_parts_csv(on, adds, path=FT / "parts.csv"):
    """Add or refresh parts.csv's phase columns from the order list's status under the cap."""
    with open(path, newline="") as fh:
        rd = csv.DictReader(fh)
        fields, rows = _with_cols(rd.fieldnames), list(rd)
    st = {o["id"]: o for o in on}
    add_ids = defaultdict(list)
    for a in adds:
        add_ids[a["order_list_id"]].append(a)
    for r in rows:
        o = st.get(r["id"])
        r["price_status"] = ""
        if o is None or o["status"].startswith("not ordered for FT-1"):
            if r["id"] in add_ids:
                r["phase"], r["phase_when"] = "now", ""
                r["phase_note"] = "bought for FT-1 in place of " + ", ".join(
                    sorted({a["replaces"] for a in add_ids[r["id"]]}))
            else:
                r["phase"], r["phase_when"] = "not for FT-1", ""
                r["phase_note"] = (o["status"].replace("not ordered for FT-1: ", "") if o else
                                   "not in FT-1's order list (another configuration or an alternative)")
            continue
        s_ = o["status"]
        if s_.startswith("later"):
            r["phase"] = "later"
        elif s_.startswith("substitute"):
            r["phase"] = "later" if s_.endswith("this row later") else "dropped"
        elif s_.startswith("dropped"):
            r["phase"] = "dropped"
        else:
            r["phase"] = "now"
        r["phase_when"] = o["when"] if (r["phase"] == "later" or o["cost_later"]) else ""
        r["phase_note"] = s_ if s_ != "buy now" else ""
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(argv):
    prow, t, cs, gc, at, on, adds, decisions = compute()
    OUT.mkdir(exist_ok=True)
    write_csv(OUT / "plan-rows.csv", prow)
    write_csv(OUT / "cuts.csv", cs)
    write_csv(OUT / "order-now-cap.csv", on)
    write_csv(OUT / "later.csv", [c for c in cs if c["action"] in ("later", "sub", "qty")])
    t["by_area"] = {k: {"before": round(v[0], 2), "now": round(v[1], 2), "later": round(v[2], 2)} for k, v in at}
    t["shipping_known"] = [{"id": s[0], "what": s[1], "usd": s[2], "source": s[3]} for s in SHIPPING]
    t["cuts"] = [{"cut": e["cut"], "saved_now": round(e["saved_now"], 2), "risk": e["risk"],
                  "categories": e["categories"]} for e in gc]
    (OUT / "summary.json").write_text(json.dumps(t, indent=2) + "\n")
    readme = HERE / "README.md"
    if readme.exists():
        txt = readme.read_text()
        txt = replace_block(txt, "summary", md_summary(t, prow))
        txt = replace_block(txt, "bought", md_bought(t))
        txt = replace_block(txt, "cuts", md_cuts(gc))
        txt = replace_block(txt, "gives-up", md_gives_up(gc))
        txt = replace_block(txt, "later", md_later(cs))
        txt = replace_block(txt, "areas", md_areas(at))
        txt = replace_block(txt, "psc", md_psc(prow))
        txt = replace_block(txt, "byu", md_byu())
        txt = replace_block(txt, "order-now", md_order_now(on, adds))
        txt = replace_block(txt, "order-rows", md_order_rows(on))
        readme.write_text(txt)
    write_order_now_md(t, on, adds)
    if "--mark" in argv:
        mark_bom_full(prow, adds)
        mark_parts_csv(on, adds)
    print(f"now: hardware {usd(t['now_hardware'])} + shipping {usd(t['now_shipping_known'])} + tax "
          f"{usd(t['now_sales_tax'])} = {usd(t['now_total'])} against {usd(CAP)} "
          f"({'PASS' if t['passes'] else 'FAIL'}, headroom {usd(t['headroom'])})")
    print(f"later: {usd(t['later_hardware'])} (+{usd(t['later_if_owned_items_fail_checks'])} if owned items fail); "
          f"full machine {usd(t['full_machine_hardware'])}; shop time and services apart: {usd(t['services_order_rows'])}")
    print(f"before: {usd(t['before_hardware_order_rows'])} hardware (order rows)")
    if "--check" in argv and not t["passes"]:
        print(f"FAIL: the now total {usd(t['now_total'])} is over the {usd(CAP)} hardware cap", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
