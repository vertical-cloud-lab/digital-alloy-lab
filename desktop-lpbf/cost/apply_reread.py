"""Bring cost/used-options.csv and cost/cheaper-equivalents.csv up to a dated re-read of their listings (issue #260).

    python desktop-lpbf/cost/apply_reread.py desktop-lpbf/sourcing/reread-2026-12-05.csv

The re-read file has one row per listing URL: what it cost when first read, and its status, price and shipping today
(sourcing/README.md says how it is made). For each used-options.csv row this script finds the re-read row with the same
eBay item number (or the same URL, for dealer pages) and writes:

  status           listed | sold | ended | page gone | out of stock | not re-read
                   (cost_scenarios.py never counts a pick whose status is not "listed")
  reread_utc       when the page or search card was read
  price_before_usd the price before this re-read, only where it changed
  reread_note      one line: what changed
  price_usd, shipping_usd   today's, where the listing is still up and the re-read gives a number
  returns_warranty today's returns line, where the item page itself was read (a search card's badge is not copied over)

A row that adds up two listings (the power sensor's head and meter, both named in extra_note) moves by the sum of their
changes and is "listed" only while both are. A listing the seller ended and put up again under a new item number keeps its
row: the URL becomes the new one and the note names the old one. Picks are not changed here: clear or move a `pick` by hand,
with the reason in `verdict`, so that the choice stays a person's.

cheaper-equivalents.csv: a re-read row whose source is that file is matched by its page URL. Each row with that URL
and the unit price the re-read started from gets today's unit price, a new line price (unit price x the quantity bought)
and the re-read's time in `fetched_utc`; a change is also written at the end of its `equivalence_note`. A second row on the
same page (the glovebox without its airlock) only gets the new time, and only if the re-read's note quotes its price.
Only the rows in the re-read file are touched: the other rows keep the date they were read.

Re-running with the same file changes nothing.
"""
from __future__ import annotations

import csv
import io
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
USED = HERE / "used-options.csv"
CHEAPER = HERE / "cheaper-equivalents.csv"
NEW_COLS = ["status", "reread_utc", "price_before_usd", "reread_note"]
LIVE = {"listed", "listed, price changed", "relisted"}


def num(x):
    try:
        return float(str(x).replace(",", "").replace("$", ""))
    except (TypeError, ValueError):
        return None


def item_ids(text):
    return re.findall(r"/itm/(\d+)", text or "")


def key(url):
    ids = item_ids(url)
    return ids[0] if ids else (url or "").strip().rstrip("/")


def money(x):
    return f"{x:.2f}"


def main():
    reread = pathlib.Path(sys.argv[1])
    rr = {}
    for r in csv.DictReader(open(reread, newline="")):
        rr.setdefault(key(r["url"]), r)
    raw = USED.read_bytes().decode()
    rows = list(csv.DictReader(io.StringIO(raw, newline="")))
    fields = list(rows[0].keys()) + [c for c in NEW_COLS if c not in rows[0]]
    counts = {}
    for u in rows:
        for c in NEW_COLS:
            u.setdefault(c, "")
        main_row = rr.get(key(u["url"]))
        if main_row is None:
            # a row already moved to its relisted URL on an earlier run: the re-read file still lists it under the old one
            old = re.search(r"was item (\d+)", u["reread_note"])
            main_row = rr.get(old.group(1)) if old else None
            if main_row is None:
                u["status"] = "not re-read"
                counts["not re-read"] = counts.get("not re-read", 0) + 1
                continue
        st = main_row["status_today"].strip()
        parts = [main_row]
        price = num(u["price_before_usd"]) if u["price_before_usd"] else num(u["price_usd"])   # the price before this re-read
        before = num(main_row["price_usd_before"])
        # a second listing named in extra_note that makes up the rest of this row's price
        for i in item_ids(u["extra_note"]):
            p = rr.get(i)
            if p is not None and p is not main_row and before is not None and price is not None \
                    and abs((price - before) - (num(p["price_usd_before"]) or -1)) < 0.011:
                parts.append(p)
        live = all(p["status_today"].strip() in LIVE for p in parts)
        note = []
        if live:
            delta = 0.0
            for p in parts:
                a, b = num(p["price_usd_before"]), num(p["price_usd_today"])
                if a is not None and b is not None:
                    delta += b - a
            if price is not None and abs(delta) > 0.004:
                u["price_before_usd"] = money(price)
                u["price_usd"] = money(price + delta)
                note.append(f"price {'down' if delta < 0 else 'up'} from {price:,.2f} to {price + delta:,.2f}")
            ship = num(main_row["shipping_usd_today"])
            if ship is not None and num(u["shipping_usd"]) is not None and abs(ship - num(u["shipping_usd"])) > 0.004:
                note.append(f"shipping {num(u['shipping_usd']):,.2f} to {ship:,.2f}")
                u["shipping_usd"] = money(ship)
            if st == "relisted":
                new = [i for i in item_ids(main_row["note"]) if i != key(u["url"])]
                if new:
                    note.append(f"relisted: was item {key(u['url'])}")
                    u["url"] = f"https://www.ebay.com/itm/{new[0]}"
            u["status"] = "listed"
            if main_row["evidence"].strip() == "item page" and main_row["returns_today"].strip():
                u["returns_warranty"] = main_row["returns_today"].strip()      # the item page's own returns line
        else:
            gone = next(p for p in parts if p["status_today"].strip() not in LIVE)
            s = gone["status_today"].strip()
            u["status"] = s if s in ("sold", "ended", "page gone", "out of stock") else "not re-read"
            if u["status"] != "not re-read":
                note.append(gone["note"][:160].rsplit(" ", 1)[0])
        u["reread_utc"] = max((p["fetched_utc"] for p in parts if p["fetched_utc"]), default="")
        if not u["reread_note"] or (note and not all(n in u["reread_note"] for n in note)):   # keep an earlier run's fuller note
            u["reread_note"] = "; ".join(note) if note else ("unchanged" if u["status"] == "listed" else "")
        counts[u["status"]] = counts.get(u["status"], 0) + 1
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\r\n")
    w.writeheader()
    w.writerows(rows)
    USED.write_bytes(buf.getvalue().encode())
    print(f"{USED.name}: {len(rows)} rows against {reread.name}: " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    for u in rows:
        if u["pick"].strip() and u["status"] != "listed":
            print(f"  PICK NOT LISTED: {u['bom_line']} {u['replaces']} ({u['pick']}): {u['item_as_listed'][:60]}: {u['status']}")
        elif u["pick"].strip() and u["reread_note"] not in ("", "unchanged"):
            print(f"  pick changed: {u['bom_line']} {u['replaces']} ({u['pick']}): {u['reread_note']}")


def cheaper(reread):
    raw = CHEAPER.read_bytes().decode()
    rows = list(csv.DictReader(io.StringIO(raw, newline="")))
    fields = list(rows[0].keys())
    seen, changed = 0, []
    for r in csv.DictReader(open(reread, newline="")):
        if "cheaper" not in r["source_files"] or r["status_today"].strip() not in LIVE:
            continue
        before, today = num(r["price_usd_before"]), num(r["price_usd_today"])
        day = r["fetched_utc"][:10]
        for c in rows:
            if c["alt_url"].strip().rstrip("/") != r["url"].strip().rstrip("/"):
                continue
            unit = num(c["alt_unit_usd"])
            if unit is None or before is None or today is None:
                continue
            tag = f"Re-read {day}: unit price {before:.2f} to {today:.2f}."
            if abs(unit - before) < 0.006 or (tag in c["equivalence_note"] and abs(unit - today) < 0.006):
                seen += 1
                c["fetched_utc"] = r["fetched_utc"]
                if abs(today - before) > 0.004 and tag not in c["equivalence_note"]:
                    n = round(num(c["alt_line_usd"]) / unit)          # how many are bought (packs, for a pack price)
                    c["alt_unit_usd"] = money(today)
                    c["alt_line_usd"] = money(n * today)
                    c["equivalence_note"] = (c["equivalence_note"].rstrip() + " " + tag).strip()
                    changed.append(f"{c['replaces']}: {before:.2f} to {today:.2f} each, line {n} x = {n * today:,.2f}")
            elif f"{unit:.2f}" in r["note"]:
                seen += 1
                c["fetched_utc"] = r["fetched_utc"]
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\r\n")
    w.writeheader()
    w.writerows(rows)
    CHEAPER.write_bytes(buf.getvalue().encode())
    print(f"{CHEAPER.name}: {seen} of {len(rows)} rows re-read against {reread.name}; {len(changed)} price changes")
    for c in changed:
        print("  price changed:", c)


if __name__ == "__main__":
    main()
    cheaper(pathlib.Path(sys.argv[1]))
