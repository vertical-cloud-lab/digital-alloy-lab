"""Audit 8 (buying, budget, schedule): read-only Digi-Key and Mouser reads for the Jan 4 list.

Uses the same two official APIs as scripts/vendor_api.py on main (Digi-Key Product Information v4,
Mouser Search v1), but written separately so the audit does not lean on that script, and with two
differences:

- the Digi-Key client id and secret are stripped of anything that is not a letter or a digit before
  use. On Dec 28 both secrets, as stored for the job, carried one stray leading character and
  Digi-Key's token endpoint answered 401 "Invalid clientId" until it was removed;
- each Digi-Key product is printed with every packaging variation (Digi-Key part number, package
  type, minimum order quantity, price breaks) and its status flags, so that a list line's price can
  be matched to the right variation. Each variation also carries Digi-Key's own `TariffActive` flag
  (a tariff charge is added at checkout for US delivery; the API gives the flag, not the amount).

    python dk_mouser_read.py digikey out.jsonl PART [PART ...]
    python dk_mouser_read.py mouser  out.jsonl PART [PART ...]
    python dk_mouser_read.py dkkeyword out.jsonl "words" ["words" ...]

Never prints a credential. Read-only: no cart, no order.
"""
import json
import os
import string
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

_OK = set(string.ascii_letters + string.digits)


def _clean(s):
    return "".join(c for c in s if c in _OK)


def _req(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method or ("POST" if data else "GET"))
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def _dk_headers():
    cid, sec = _clean(os.environ["DIGIKEY_CLIENT_ID"]), _clean(os.environ["DIGIKEY_CLIENT_SECRET"])
    tok = _req("https://api.digikey.com/v1/oauth2/token",
               urllib.parse.urlencode({"client_id": cid, "client_secret": sec,
                                       "grant_type": "client_credentials"}).encode(),
               {"Content-Type": "application/x-www-form-urlencoded"})["access_token"]
    return {"Authorization": f"Bearer {tok}", "X-DIGIKEY-Client-Id": cid, "X-DIGIKEY-Locale-Site": "US",
            "X-DIGIKEY-Locale-Currency": "USD", "Accept": "application/json", "Content-Type": "application/json"}


def _dk_product(d, query):
    out = {"vendor": "Digi-Key", "query": query, "mpn": d.get("ManufacturerProductNumber"),
           "maker": (d.get("Manufacturer") or {}).get("Name"),
           "desc": (d.get("Description") or {}).get("ProductDescription"),
           "detail": (d.get("Description") or {}).get("DetailedDescription"),
           "stock": d.get("QuantityAvailable"), "lead_weeks": d.get("ManufacturerLeadWeeks"),
           "status": (d.get("ProductStatus") or {}).get("Status"),
           "discontinued": d.get("Discontinued"), "end_of_life": d.get("EndOfLife"),
           "normally_stocking": d.get("NormallyStocking"), "unit_price": d.get("UnitPrice"),
           "htsus": (d.get("Classifications") or {}).get("HtsusCode"),
           "maker_public_qty": d.get("ManufacturerPublicQuantity"),
           "url": d.get("ProductUrl"), "variations": []}
    for v in d.get("ProductVariations", []) or []:
        out["variations"].append({
            "dk_pn": v.get("DigiKeyProductNumber"), "package": (v.get("PackageType") or {}).get("Name"),
            "moq": v.get("MinimumOrderQuantity"), "std_pack": v.get("StandardPackage"),
            "tariff_active": v.get("TariffActive"), "marketplace": v.get("MarketPlace"),
            "stock": v.get("QuantityAvailableforPackageType"),
            "breaks": [(b.get("BreakQuantity"), b.get("UnitPrice")) for b in (v.get("StandardPricing") or [])][:8]})
    return out


def digikey(parts, fh):
    h = _dk_headers()
    for p in parts:
        try:
            d = _req("https://api.digikey.com/products/v4/search/" + urllib.parse.quote(p, safe="")
                     + "/productdetails", headers=h)["Product"]
            rec = _dk_product(d, p)
        except urllib.error.HTTPError as e:
            rec = {"vendor": "Digi-Key", "query": p, "error": f"HTTP {e.code}", "body": e.read().decode(errors="replace")[:200]}
        except Exception as e:  # report and keep going
            rec = {"vendor": "Digi-Key", "query": p, "error": str(e)[:200]}
        rec["read_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        fh.write(json.dumps(rec) + "\n")
        time.sleep(0.4)


def dkkeyword(words, fh):
    h = _dk_headers()
    for w in words:
        try:
            d = _req("https://api.digikey.com/products/v4/search/keyword",
                     data=json.dumps({"Keywords": w, "Limit": 5, "Offset": 0}).encode(), headers=h)
            prods = d.get("Products") or []
            recs = [_dk_product(x, w) for x in prods[:5]]
            if not recs:
                recs = [{"vendor": "Digi-Key", "query": w, "error": "no products"}]
        except urllib.error.HTTPError as e:
            recs = [{"vendor": "Digi-Key", "query": w, "error": f"HTTP {e.code}", "body": e.read().decode(errors="replace")[:200]}]
        except Exception as e:
            recs = [{"vendor": "Digi-Key", "query": w, "error": str(e)[:200]}]
        for rec in recs:
            rec["read_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            rec["keyword_search"] = True
            fh.write(json.dumps(rec) + "\n")
        time.sleep(0.4)


def mouser(parts, fh):
    key = os.environ["MOUSER_API_KEY"].strip()
    for p in parts:
        try:
            d = _req("https://api.mouser.com/api/v1/search/partnumber?apiKey=" + urllib.parse.quote(key),
                     json.dumps({"SearchByPartRequest": {"mouserPartNumber": p,
                                                         "partSearchOptions": "Exact"}}).encode(),
                     {"Content-Type": "application/json", "Accept": "application/json"})
            parts_ = (d.get("SearchResults") or {}).get("Parts", []) or []
            recs = [{"vendor": "Mouser", "query": p, "mpn": a.get("ManufacturerPartNumber"),
                     "maker": a.get("Manufacturer"), "mouser_pn": a.get("MouserPartNumber"),
                     "desc": a.get("Description"), "stock": a.get("AvailabilityInStock"),
                     "availability": a.get("Availability"), "lead": a.get("LeadTime"),
                     "lifecycle": a.get("LifecycleStatus"), "min": a.get("Min"), "mult": a.get("Mult"),
                     "on_order": a.get("AvailabilityOnOrder"),
                     "breaks": [(b.get("Quantity"), b.get("Price")) for b in (a.get("PriceBreaks") or [])][:8],
                     "url": a.get("ProductDetailUrl")} for a in parts_[:4]]
            if not recs:
                recs = [{"vendor": "Mouser", "query": p, "error": "no parts", "errors": d.get("Errors")}]
        except urllib.error.HTTPError as e:
            recs = [{"vendor": "Mouser", "query": p, "error": f"HTTP {e.code}"}]
        except Exception as e:
            recs = [{"vendor": "Mouser", "query": p, "error": str(e)[:200].replace(key, "<key>")}]
        for rec in recs:
            rec["read_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            fh.write(json.dumps(rec) + "\n")
        time.sleep(2.2)  # Mouser's search API allows 30 calls a minute


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in ("digikey", "mouser", "dkkeyword"):
        sys.exit(__doc__)
    with open(sys.argv[2], "a") as fh:
        {"digikey": digikey, "mouser": mouser, "dkkeyword": dkkeyword}[sys.argv[1]](sys.argv[3:], fh)
