"""Read-only price, stock and lead time from Digi-Key (Product Information v4) and Mouser (Search v1).

    python scripts/vendor_api.py digikey 381-2530-ND G9SE-201 ...
    python scripts/vendor_api.py mouser 2966171 ...

Reads DIGIKEY_CLIENT_ID / DIGIKEY_CLIENT_SECRET and MOUSER_API_KEY from the environment and never prints them.
A leading byte-order mark (U+FEFF) and surrounding whitespace are stripped: the stored secrets carry one, and
Digi-Key answers "Invalid clientId" (HTTP 401) when it is sent.
Prints one JSON object per part: manufacturer part number, description, stock, lead time, price breaks, URL.
"""
import json
import os
import sys
import urllib.parse
import urllib.request


def _post(url, data, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _secret(name):
    """An environment secret without a byte-order mark or surrounding whitespace."""
    return os.environ[name].replace("\ufeff", "").strip()


def _get(url, headers):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def digikey(parts):
    cid, sec = _secret("DIGIKEY_CLIENT_ID"), _secret("DIGIKEY_CLIENT_SECRET")
    tok = _post("https://api.digikey.com/v1/oauth2/token",
                urllib.parse.urlencode({"client_id": cid, "client_secret": sec,
                                        "grant_type": "client_credentials"}).encode(),
                {"Content-Type": "application/x-www-form-urlencoded"})["access_token"]
    h = {"Authorization": f"Bearer {tok}", "X-DIGIKEY-Client-Id": cid,
         "X-DIGIKEY-Locale-Site": "US", "X-DIGIKEY-Locale-Currency": "USD", "Accept": "application/json"}
    for p in parts:
        try:
            d = _get("https://api.digikey.com/products/v4/search/"
                     + urllib.parse.quote(p, safe="") + "/productdetails", h)["Product"]
            breaks = [(b.get("BreakQuantity"), b.get("UnitPrice"))
                      for v in d.get("ProductVariations", []) for b in v.get("StandardPricing", [])][:6]
            print(json.dumps({"query": p, "mpn": d.get("ManufacturerProductNumber"),
                              "desc": (d.get("Description") or {}).get("ProductDescription"),
                              "stock": d.get("QuantityAvailable"),
                              "lead_weeks": d.get("ManufacturerLeadWeeks"),
                              "status": (d.get("ProductStatus") or {}).get("Status"),
                              "price_breaks": breaks, "url": d.get("ProductUrl")}))
        except Exception as e:  # keep going; report the failure for this part only
            print(json.dumps({"query": p, "error": str(e)[:200]}))


def mouser(parts):
    key = _secret("MOUSER_API_KEY")
    for p in parts:
        try:
            d = _post("https://api.mouser.com/api/v1/search/partnumber?apiKey=" + urllib.parse.quote(key),
                      json.dumps({"SearchByPartRequest": {"mouserPartNumber": p,
                                                          "partSearchOptions": "Exact"}}).encode(),
                      {"Content-Type": "application/json", "Accept": "application/json"})
            for a in (d.get("SearchResults") or {}).get("Parts", [])[:3]:
                print(json.dumps({"query": p, "mpn": a.get("ManufacturerPartNumber"),
                                  "mouser_pn": a.get("MouserPartNumber"), "desc": a.get("Description"),
                                  "stock": a.get("AvailabilityInStock") or a.get("Availability"),
                                  "lead": a.get("LeadTime"),
                                  "price_breaks": [(b.get("Quantity"), b.get("Price"))
                                                   for b in a.get("PriceBreaks", [])][:6],
                                  "url": a.get("ProductDetailUrl")}))
        except Exception as e:
            print(json.dumps({"query": p, "error": str(e)[:200]}))


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("digikey", "mouser"):
        sys.exit(__doc__)
    {"digikey": digikey, "mouser": mouser}[sys.argv[1]](sys.argv[2:])
