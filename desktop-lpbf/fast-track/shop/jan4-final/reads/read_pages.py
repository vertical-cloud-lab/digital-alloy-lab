#!/usr/bin/env python3
"""Re-read price and stock for the lines whose seller's page can be read from a plain HTTP client.

    python3 shop/jan4-final/reads/read_pages.py            # writes reads/pages.csv

Two kinds of read, both without a login, a cart or a form:

- AutomationDirect: its public products API (`/rest/v1/products/<part number>`), which gives the price, the
  stock status and the shipping note.
- every other seller: the product page named in the line's `url`, and the `Product` block of structured data
  (JSON-LD) that the page carries for search engines: price and availability.

A page's price is taken only when the page is of the part the line names (the part number is in the page's SKU,
MPN, name or address) and the price is within 30 % of the list's; otherwise the line keeps its price and the
stock cell says what the page showed, for a person to check (a pack, a length or a variant can differ).

Sellers that refuse a plain client (Bolt Depot, Fastenal, MSC, Uline, Zoro and others answer 403 or a
JavaScript stub, and McMaster-Carr shows no price without a login) are written as "not read" here and are read
through the lab's browser rig instead (`reads/rig-*.csv`).
"""
import concurrent.futures as cf
import csv
import gzip
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[2]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
      "Accept-Language": "en-US,en;q=0.9", "Accept-Encoding": "gzip"}
SKIP = ("Digi-Key", "Mouser")


def now():
    return time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())


def get(url, tries=2):
    err = ""
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                b = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    b = gzip.decompress(b)
                return r.status, b.decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            err = f"{getattr(e, 'code', '')} {str(e)[:60]}".strip()
            if getattr(e, "code", 0) in (403, 404, 429):
                break
            time.sleep(1.5)
    return 0, err


def key(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def first_token(pn):
    pn = pn.strip()
    m = re.match(r"[^\s(;,+]+", pn)
    return m.group(0) if m else ""


def products(obj):
    """Every dict of @type Product in a JSON-LD value."""
    out = []
    if isinstance(obj, list):
        for o in obj:
            out += products(o)
    elif isinstance(obj, dict):
        t = obj.get("@type")
        if t == "Product" or (isinstance(t, list) and "Product" in t):
            out.append(obj)
        for k in ("@graph", "mainEntity", "hasVariant"):
            if k in obj:
                out += products(obj[k])
    return out


def offers(p):
    o = p.get("offers")
    if isinstance(o, dict):
        if o.get("@type") == "AggregateOffer" and isinstance(o.get("offers"), list):
            return o["offers"]
        return [o]
    return o if isinstance(o, list) else []


def fnum(v):
    try:
        return float(str(v).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def read_ad(pn):
    code, text = get("https://www.automationdirect.com/rest/v1/products/" + urllib.parse.quote(pn, safe=""))
    if code != 200:
        return dict(how="not read", note=f"AutomationDirect's products API: {text or code}")
    d = json.loads(text)
    price = (d.get("pricing", {}).get("unit_price") or {}).get("amount")
    av = d.get("availability", {})
    stock = (av.get("stock_status") or "").replace("_", " ")
    if av.get("backorder_note"):
        stock += "; " + av["backorder_note"]
    if d.get("status") and d["status"] != "active":
        stock += f"; status {d['status']}"
    return dict(how="AutomationDirect's products API", price=price, stock=stock, lead=av.get("shipping_note", ""),
                note=json.dumps(av)[:200])


def read_page(url, pn):
    if "country=" not in url and any(h in url for h in ("bosslaser.com", "lulzbot.com", "escooptics.com",
                                                        "sustainablesupply.com", "jahnda.com")):
        url += ("&" if "?" in url else "?") + "country=US"
    code, html = get(url)
    if code != 200:
        return dict(how="not read", note=f"the page answered {html or code}")
    blocks = re.findall(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", html, re.S | re.I)
    prods = []
    for b in blocks:
        try:
            prods += products(json.loads(b.strip()))
        except ValueError:
            continue
    if not prods:
        return dict(how="not read", note=f"no product data on the page ({len(html)} bytes)")
    tok = key(first_token(pn))
    best = None
    for p in prods:
        ident = key(" ".join(str(p.get(k, "")) for k in ("sku", "mpn", "name", "productID", "model")))
        offs = offers(p)
        match = bool(tok) and len(tok) >= 4 and (tok in ident or tok in key(url))
        # a variant's own SKU can carry the part number
        hit = [o for o in offs if tok and len(tok) >= 4 and tok in key(str(o.get("sku", "")) + str(o.get("mpn", "")))]
        if hit:
            offs, match = hit, True
        if best is None or (match and not best[2]):
            best = (p, offs, match)
    p, offs, match = best
    prices = sorted({fnum(o.get("price") or o.get("lowPrice")) for o in offs} - {None})
    avail = sorted({str(o.get("availability", "")).split("/")[-1] for o in offs} - {""})
    return dict(how="the seller's page (structured data)", prices=prices, stock=", ".join(avail), match=match,
                name=str(p.get("name", ""))[:80], note="")


def main():
    rows = list(csv.DictReader(open(FT / "shop/out/jan4-final.csv", newline="", encoding="utf-8")))
    todo = [r for r in rows if r["status"] not in ("DROP", "STOCK") and r["vendor_cart"] not in SKIP]

    def one(r):
        pn = r["part_number"]
        out = dict(id=r["id"], part_number=pn, read_utc=now(), how="not read", price_each_usd="", stock="", lead="",
                   url="", note="")
        try:
            if r["vendor_cart"] == "AutomationDirect" and first_token(pn):
                d = read_ad(first_token(pn))
                out.update(how=d["how"], note=d.get("note", ""))
                if d["how"] != "not read":
                    out.update(stock=d["stock"], lead=d.get("lead", ""))
                    old = fnum(r["price_each_usd"])
                    if d.get("price") is not None and old and abs(d["price"] - old) <= 0.30 * old:
                        out["price_each_usd"] = f"{d['price']:.2f}"
                    elif d.get("price") is not None and old:
                        # cable and wire are priced by the foot there; the list prices the cut
                        out["stock"] += f"; the API's unit price is ${d['price']:,.2f} against the list's ${old:,.2f} (by the foot or a pack: check)"
            elif r["url"].startswith("http"):
                d = read_page(r["url"], pn)
                out.update(how=d["how"], note=d.get("note", ""))
                if d["how"] != "not read":
                    old = fnum(r["price_each_usd"])
                    ps = d["prices"]
                    near = [p for p in ps if old and abs(p - old) <= 0.30 * old]
                    if old and any(abs(p - old) <= 0.005 * old for p in ps):
                        d["match"] = True      # the same price to the cent: the same item
                    stock = d["stock"] or "the page gives no stock flag"
                    if d["match"] and near:
                        out["price_each_usd"] = f"{min(near, key=lambda p: abs(p - old)):.2f}"
                    elif ps:
                        shown = ", ".join(f"${p:,.2f}" for p in ps[:4])
                        why = "the page's part number was not matched" if not d["match"] else "a pack, length or variant may differ"
                        stock += f"; the page shows {shown} against the list's ${old:,.2f} ({why}: check)" if old else f"; the page shows {shown}"
                    out.update(stock=stock, note=d["name"])
            else:
                out["note"] = "no product link on the line"
        except Exception as e:  # noqa: BLE001
            out["note"] = f"error: {str(e)[:80]}"
        return out

    with cf.ThreadPoolExecutor(10) as ex:
        res = list(ex.map(one, todo))
    f = ["id", "part_number", "read_utc", "how", "price_each_usd", "stock", "lead", "url", "note"]
    with open(HERE / "pages.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=f, lineterminator="\n")
        w.writeheader()
        w.writerows(res)
    ok = [r for r in res if r["how"] != "not read"]
    print(f"{len(res)} lines: {len(ok)} read, {len(res) - len(ok)} not read")


if __name__ == "__main__":
    main()
