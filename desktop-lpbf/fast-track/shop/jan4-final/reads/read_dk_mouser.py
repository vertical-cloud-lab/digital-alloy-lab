"""Re-read every Digi-Key and Mouser line of the corrected Jan 4 list through the two sellers' own APIs.

    python3 shop/jan4-final/reads/read_dk_mouser.py            (from desktop-lpbf/fast-track)

Reads shop/out/jan4-final.csv, asks Digi-Key's Product Information v4 API or Mouser's Search v1 API for each line
that is not dropped, and writes shop/jan4-final/reads/dk-mouser.csv (one row a line) and dk-mouser.jsonl (every
answer as received, trimmed). The API calls follow audit 8's checks/dk_mouser_read.py, including its trimming of
the stored Digi-Key client id and secret. Read-only: no cart, no order. Never prints a credential.

A line that names a set ("A + B + C") is read part by part: the row's price is the set's sum at the line's
quantity, and its stock is the scarcest part's. A line whose part cell is not a part number is left unread and
says so.
"""
import csv
import json
import os
import pathlib
import re
import string
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

FT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
_OK = set(string.ascii_letters + string.digits)


def _clean(s):
    return "".join(c for c in s if c in _OK)


def _req(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


_dk = {}


def dk_headers():
    if not _dk:
        cid, sec = _clean(os.environ["DIGIKEY_CLIENT_ID"]), _clean(os.environ["DIGIKEY_CLIENT_SECRET"])
        tok = _req("https://api.digikey.com/v1/oauth2/token",
                   urllib.parse.urlencode({"client_id": cid, "client_secret": sec,
                                           "grant_type": "client_credentials"}).encode(),
                   {"Content-Type": "application/x-www-form-urlencoded"})["access_token"]
        _dk.update({"Authorization": f"Bearer {tok}", "X-DIGIKEY-Client-Id": cid, "X-DIGIKEY-Locale-Site": "US",
                    "X-DIGIKEY-Locale-Currency": "USD", "Accept": "application/json",
                    "Content-Type": "application/json"})
    return _dk


def dk_read(pn, qty):
    """One Digi-Key part: price at qty, stock, lead, flags."""
    try:
        d = _req("https://api.digikey.com/products/v4/search/" + urllib.parse.quote(pn, safe="") + "/productdetails",
                 headers=dk_headers())["Product"]
    except urllib.error.HTTPError as e:
        return dict(query=pn, error=f"HTTP {e.code}")
    except Exception as e:  # report and keep going
        return dict(query=pn, error=str(e)[:120])
    vs = d.get("ProductVariations") or []
    want = [v for v in vs if (v.get("DigiKeyProductNumber") or "").upper() == pn.upper()]
    pool = want or [v for v in vs if (v.get("MinimumOrderQuantity") or 1) <= max(qty, 1)] or vs
    pool = sorted(pool, key=lambda v: (bool(v.get("MarketPlace")), v.get("MinimumOrderQuantity") or 1))
    v = pool[0] if pool else {}
    price = None
    for b in v.get("StandardPricing") or []:
        if (b.get("BreakQuantity") or 1) <= max(qty, 1):
            price = b.get("UnitPrice")
    if price is None and (v.get("StandardPricing") or []):
        price = v["StandardPricing"][0].get("UnitPrice")
    return dict(query=pn, mpn=d.get("ManufacturerProductNumber"), maker=(d.get("Manufacturer") or {}).get("Name"),
                desc=(d.get("Description") or {}).get("ProductDescription"), dk_pn=v.get("DigiKeyProductNumber"),
                stock=v.get("QuantityAvailableforPackageType", d.get("QuantityAvailable")),
                stock_all=d.get("QuantityAvailable"), moq=v.get("MinimumOrderQuantity"), price=price,
                lead_weeks=d.get("ManufacturerLeadWeeks"), status=(d.get("ProductStatus") or {}).get("Status"),
                marketplace=bool(v.get("MarketPlace")), tariff=bool(v.get("TariffActive")), url=d.get("ProductUrl"))


def mouser_read(pn, qty):
    key = os.environ["MOUSER_API_KEY"].strip()
    try:
        d = _req("https://api.mouser.com/api/v1/search/partnumber?apiKey=" + urllib.parse.quote(key),
                 json.dumps({"SearchByPartRequest": {"mouserPartNumber": pn, "partSearchOptions": "Exact"}}).encode(),
                 {"Content-Type": "application/json", "Accept": "application/json"})
    except urllib.error.HTTPError as e:
        return dict(query=pn, error=f"HTTP {e.code}")
    except Exception as e:
        return dict(query=pn, error=str(e)[:120].replace(key, "<key>"))
    finally:
        time.sleep(2.2)          # Mouser allows 30 calls a minute
    parts = (d.get("SearchResults") or {}).get("Parts") or []
    if not parts:
        return dict(query=pn, error="no parts")
    exact = [a for a in parts if pn.upper() in ((a.get("MouserPartNumber") or "").upper(),
                                                (a.get("ManufacturerPartNumber") or "").upper())]
    a = (exact or parts)[0]
    price = None
    for b in a.get("PriceBreaks") or []:
        if (b.get("Quantity") or 1) <= max(qty, 1):
            price = float(str(b.get("Price", "")).replace("$", "").replace(",", "") or 0) or None
    stock = a.get("AvailabilityInStock")
    return dict(query=pn, mpn=a.get("ManufacturerPartNumber"), maker=a.get("Manufacturer"),
                desc=a.get("Description"), mouser_pn=a.get("MouserPartNumber"),
                stock=int(stock) if str(stock or "").isdigit() else 0, price=price, lead=a.get("LeadTime"),
                status=a.get("LifecycleStatus") or "", url=(a.get("ProductDetailUrl") or "").split("?")[0])


def tokens(cart, part):
    """[(part number, how many of it a set holds)] for a line's part cell, or [] if it names no number."""
    s = re.sub(r"\(x(\d+)\)", r"<<\1>>", part).split(" (")[0]      # drop the trailing description, keep (x2)
    if cart == "Digi-Key":
        pat = r"([A-Za-z0-9][A-Za-z0-9.\-/*]*-ND)(?:\s*<<(\d+)>>)?"
        nd = re.findall(pat, s) or re.findall(pat, part)       # "Maker 123 (Digi-Key 281-3809-ND)"
        if nd:
            return [(p, int(m or 1)) for p, m in nd]
    if " + " in s or "," in s or ";" in s:
        return []
    first = s.strip().split()[0] if s.strip() else ""
    return [(first, 1)] if re.search(r"\d", first) else []


def main():
    rows = [r for r in csv.DictReader(open(FT / "shop" / "out" / "jan4-final.csv", encoding="utf-8"))
            if r["vendor_cart"] in ("Digi-Key", "Mouser") and r["status"] != "DROP"]
    out, raw = [], []
    for r in rows:
        q = int(float(r["qty"] or 1))
        toks = tokens(r["vendor_cart"], r["part_number"])
        if not toks:
            out.append(dict(id=r["id"], part_number=r["part_number"], read_utc=now(), how="not read",
                            price_each_usd="", stock="", lead="", url="",
                            note="the part cell names no single part number"))
            continue
        recs = []
        for pn, mult in toks:
            rec = (dk_read if r["vendor_cart"] == "Digi-Key" else mouser_read)(pn, q * mult)
            rec.update(line=r["id"], mult=mult, read_utc=now())
            recs.append(rec)
            raw.append(rec)
            time.sleep(0.35)
        bad = [x for x in recs if x.get("error")]
        if bad:
            out.append(dict(id=r["id"], part_number=r["part_number"], read_utc=now(), how="not read",
                            price_each_usd="", stock="", lead="", url="",
                            note="; ".join(f"{x['query']}: {x['error']}" for x in bad)))
            continue
        price = sum((x["price"] or 0) * x["mult"] for x in recs) if all(x.get("price") for x in recs) else None
        short = [x for x in recs if (x.get("stock") or 0) < q * x["mult"]]
        stock = "; ".join(f"{x['stock'] or 0:,} in stock" + (f" ({x['query']})" if len(recs) > 1 else "")
                          for x in recs)
        if r["vendor_cart"] == "Digi-Key":
            lead = "; ".join(sorted({f"maker lead {x['lead_weeks']} weeks" for x in recs if x.get("lead_weeks")}))
            flags = []
            if any(x.get("marketplace") for x in recs):
                flags.append("marketplace item, ships from its seller")
            if any(x.get("tariff") for x in recs):
                flags.append("tariff charge added at checkout")
            if any((x.get("status") or "Active") != "Active" for x in recs):
                flags.append("status: " + ", ".join(sorted({x["status"] for x in recs if x.get("status")})))
            if any((x.get("moq") or 1) > q * x["mult"] for x in recs):
                flags.append("minimum order above the line's quantity")
            how = "Digi-Key API"
        else:
            lead = "; ".join(sorted({f"maker lead {x['lead']}" for x in recs if x.get("lead")}))
            flags = [f"status: {x['status']}" for x in recs if x.get("status") and x["status"] not in ("", "New Product")]
            how = "Mouser API"
        if short:
            flags.insert(0, "SHORT: " + ", ".join(f"{x['query']} has {x['stock'] or 0}" for x in short))
        out.append(dict(id=r["id"], part_number=r["part_number"], read_utc=recs[-1]["read_utc"], how=how,
                        price_each_usd="" if price is None else f"{price:.5f}".rstrip("0").rstrip("."),
                        stock=stock, lead="; ".join(t for t in [lead] + flags if t),
                        url=recs[0].get("url") or "" if len(recs) == 1 else "",
                        note="; ".join(f"{x['query']} = {x.get('maker')} {x.get('mpn')}: {x.get('desc')}"
                                       for x in recs)))
    with open(HERE / "dk-mouser.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "part_number", "read_utc", "how", "price_each_usd", "stock", "lead",
                                          "url", "note"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    with open(HERE / "dk-mouser.jsonl", "w", encoding="utf-8") as f:
        for rec in raw:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    n_read = sum(1 for o in out if o["how"] != "not read")
    print(f"{len(out)} lines: {n_read} read, {len(out) - n_read} not read, "
          f"{sum(1 for o in out if 'SHORT' in o['lead'])} short of stock")


if __name__ == "__main__":
    sys.exit(main())
