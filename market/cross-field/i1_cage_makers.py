"""Count the implants catalog's printed interbody and corpectomy cages by company and state (issue 636, I1).

    python market/cross-field/i1_cage_makers.py   # reads the catalog from PR 600's branch, queries openFDA

The medical-implants field thread (DAL issue 579, PR 600) cataloged 122 printed cage products; 120 carry FDA 510(k)
numbers. For each product this takes its own K numbers (those before any "predicate" note in the certification
column) and looks every one up in two openFDA endpoints:

- 510(k) decisions: the most recent clearance's applicant, city, state and country as filed with FDA (the clearance
  address). That is the holder's address when it filed, which can differ from where the company is today or where the
  part is printed (many makers print through contract manufacturers).
- Registration and listing: the establishments that list the product under its 510(k)s today. The current site is
  taken from the newest of the product's 510(k)s that a specification developer or a manufacturer lists: a
  specification developer if one lists it, else a manufacturer; among several, the holder's own company at the
  clearance address, then the holder's own company elsewhere, then the one company that lists it (a successor such as
  Highridge Medical for Zimmer Biomet Spine, or Xtant Medical for Paradigm Spine's TiPlus cages). A product with no
  such listing, or listed by several other companies, keeps its clearance address. Between two sites of one company,
  the one in the clearance's state and city wins.

Holders are counted by company: names are compared without punctuation, legal suffixes (Inc., LLC, GmbH and so on) or
the part before "DBA", and the ALIASES below join the variants left over. Writes data/i1_cage_510k.csv (one row per
product, with both addresses), data/i1_cage_by_state.csv (products and companies by state or country, on each
address) and data/i1_cage_clearances_by_year.csv (each product's first clearance, and all of its own clearances, by
year). Only firm names, cities, states, countries, roles and registration numbers are kept from the registration data,
never its contact names, e-mail addresses or phone numbers.
"""

import csv
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRANCH = "origin/claude/retry-issue-579-20261218-0041"
CATALOG = "reference-parts/medical-implants/catalog.csv"
IMW = {"UT", "ID", "CO", "NV", "AZ", "NM", "WY", "MT"}
API = "https://api.fda.gov/device/510k.json?search={q}&limit=100"
REG_API = "https://api.fda.gov/device/registrationlisting.json?search={q}&limit=1000"
SPEC = "Develop Specifications But Do Not Manufacture At This Facility"
MAKE = "Manufacture Medical Device"
SUFFIX = re.compile(r"[\s,.-]+(incorporated|inc|llc|l\.l\.c|ltd|limited|co|corp|corporation|company|gmbh|s\.?a\.?s|s\.?a|ag|"
                    r"b\.?v|aps|lp|spa|srl|plc|kg)\.?$", re.I)
# Names that still differ after that cleanup but are one company; each was checked against the 510(k) and listing records.
ALIASES = {
    "innoholdings": "innovasis",  # INNO Holdings Inc. DBA Innovasis (K262025) is Innovasis, Inc. (K231899), Salt Lake City
    "strykerspine": "stryker",  # Stryker Spine, Stryker and Stryker Corporation all file from Allendale, NJ
    "osseusfusionssystems": "osseusfusionsystems",  # a misspelling on one of Osseus Fusion Systems' clearances
    "4web": "4webmedical",  # 4Web Medical, Inc. files its 510(k)s; 4WEB INC. (Frisco, TX) lists them
    "orthofixus": "orthofix",  # Orthofix, Inc. files; Orthofix US (Lewisville, TX) lists
}
DISPLAY = {"innovasis": "Innovasis", "stryker": "Stryker", "osseusfusionsystems": "Osseus Fusion Systems",
           "4webmedical": "4Web Medical", "xtantmedicalholdings": "Xtant Medical", "spinepoint": "SpinePoint"}


def clean_name(name):
    """The company name without the part before "DBA", parentheses, legal suffixes or trailing punctuation."""
    name = re.split(r"\b(?:d\.?b\.?a\.?|d/b/a)\s", name, flags=re.I)[-1]
    name = re.sub(r"\(.*?\)", " ", name)
    name = re.sub(r"\s+", " ", name).strip(" ,.")
    while True:
        shorter = SUFFIX.sub("", name).strip(" ,.")
        if shorter == name:
            return name
        name = shorter


def company_key(name):
    key = re.sub(r"[^a-z0-9]", "", clean_name(name).lower())
    return ALIASES.get(key, key)


def place(state, country):
    return state if country == "US" else (country or "no 510(k)")


def catalog_rows():
    text = subprocess.run(["git", "show", f"{BRANCH}:{CATALOG}"], cwd=HERE, capture_output=True, text=True,
                          check=True).stdout
    rows = list(csv.DictReader(text.splitlines()))
    pat = re.compile(r"interbody|corpectomy|cage|vertebral body|VBR", re.I)
    return [r for r in rows if r["system_category"] == "spine" and pat.search(r["subsystem"] + " " + r["part"])]


def own_k_numbers(cert):
    head = re.split(r"predicate", cert, flags=re.I)[0]
    return list(dict.fromkeys(re.findall(r"K\d{6}", head)))


def fetch(url):
    try:
        with urllib.request.urlopen(url, timeout=60) as f:
            return json.load(f)
    except urllib.error.HTTPError as e:
        if e.code == 404:  # openFDA answers 404 when nothing matches
            return {"results": [], "meta": {"results": {"total": 0}}}
        raise


def lookup(ks):
    out = {}
    for i in range(0, len(ks), 25):
        data = fetch(API.format(q="+".join(f"k_number:{k}" for k in ks[i:i + 25])))
        for x in data.get("results", []):
            out[x["k_number"]] = x
        time.sleep(0.5)
    return out


def listings(ks):
    """{k_number: [establishment, ...]} from FDA's registration and listing data: firm names and places only."""
    out = defaultdict(list)
    for i in range(0, len(ks), 25):
        data = fetch(REG_API.format(q="+".join(f"k_number:{k}" for k in ks[i:i + 25])))
        got = data.get("results", [])
        if data["meta"]["results"]["total"] > len(got):
            raise SystemExit(f"registration listing truncated at {len(got)} of {data['meta']['results']['total']} records")
        for x in got:
            reg, types = x.get("registration", {}), x.get("establishment_type") or []
            out[x["k_number"]].append({
                "firm": reg.get("owner_operator", {}).get("firm_name") or reg.get("name", ""),
                "establishment": reg.get("name") or "", "city": (reg.get("city") or "").strip(), "state": reg.get("state_code") or "",
                "country": reg.get("iso_country_code") or "", "registration": reg.get("registration_number") or "",
                "role": "specification developer" if SPEC in types else ("manufacturer" if MAKE in types else "other"),
                "listed": min((p.get("created_date") or "" for p in x.get("products", [])), default=""),
            })
        time.sleep(0.5)
    return out


def current_site(ks_newest_first, lst, company, here, here_city):
    """(establishment or None, K number, basis) by the rule in the module docstring."""
    for k in ks_newest_first:
        recs = lst.get(k, [])
        cands = ([e for e in recs if e["role"] == "specification developer"]
                 or [e for e in recs if e["role"] == "manufacturer"])
        if not cands:
            continue
        own = [e for e in cands if company in (company_key(e["firm"]), company_key(e["establishment"]))]
        pick = ([e for e in own if place(e["state"], e["country"]) == here] or own
                or (cands if len({company_key(e["firm"]) for e in cands}) == 1 else []))
        if not pick:
            return None, k, "clearance address (several other companies list it)"
        pick.sort(key=lambda e: (place(e["state"], e["country"]) != here, e["city"].lower() != here_city.lower(),
                                 e["listed"] == "", e["city"]))
        return pick[0], k, "FDA registration and listing"
    return None, "", "clearance address (no listing found for its 510(k)s)"


def main():
    rows = catalog_rows()
    want = {r["id"]: own_k_numbers(r["certification"]) for r in rows}
    all_ks = sorted({k for ks in want.values() for k in ks})
    found = lookup(all_ks)
    lst = listings(all_ks)
    names = dict(DISPLAY)  # company key -> display name; holders' names first, then the listing firms'
    for r in rows:
        recs = [found[k] for k in want[r["id"]] if k in found]
        if recs:
            a = max(recs, key=lambda x: x.get("decision_date", ""))["applicant"]
            names.setdefault(company_key(a), clean_name(a))
    out = []
    for r in rows:
        recs = [found[k] for k in want[r["id"]] if k in found]
        rec = max(recs, key=lambda x: x.get("decision_date", "")) if recs else {}
        company = company_key(rec["applicant"]) if rec else company_key(r["oem"])
        here = place(rec.get("state", ""), rec.get("country_code", "")) if rec else "no 510(k)"
        newest = [x["k_number"] for x in sorted(recs, key=lambda x: x.get("decision_date", ""), reverse=True)]
        est, site_k, basis = current_site(newest, lst, company, here, rec.get("city", "")) if recs else (None, "", "no 510(k)")
        if est:  # the holder's own establishment keeps the holder's name when a parent company owns it
            site_company = company if company == company_key(est["establishment"]) else company_key(est["firm"])
            names.setdefault(site_company, clean_name(est["firm"]))
            city, state, country = est["city"], est["state"] if est["country"] == "US" else "", est["country"]
        else:
            site_company = company
            city, state, country = rec.get("city", ""), rec.get("state", ""), rec.get("country_code", "")
        others = sorted({f"{clean_name(e['establishment'] or e['firm'])} ({e['city']}, {place(e['state'], e['country'])}; "
                         f"{e['role']}; {k})" for k in want[r["id"]] for e in lst.get(k, []) if e["role"] != "other"
                         and not {company_key(e["firm"]), company_key(e["establishment"])} & {site_company, company}})
        out.append({
            "catalog_id": r["id"], "slug": r["slug"], "part": r["part"], "catalog_oem": r["oem"],
            "k_numbers": ";".join(want[r["id"]]), "latest_k": rec.get("k_number", ""),
            "latest_decision": rec.get("decision_date", ""), "applicant": rec.get("applicant", ""),
            "city": rec.get("city", ""), "state": rec.get("state", ""), "country": rec.get("country_code", ""),
            "product_code": rec.get("product_code", ""),
            "first_decision": min((x.get("decision_date", "") for x in recs), default=""),
            "imw": int(rec.get("state", "") in IMW and rec.get("country_code") == "US"),
            "company": names.get(company, clean_name(r["oem"])),
            "site_company": names.get(site_company, clean_name(r["oem"])), "site_city": city, "site_state": state, "site_country": country,
            "site_role": est["role"] if est else "", "site_k": site_k,
            "site_registration": est["registration"] if est else "", "site_listed": est["listed"] if est else "",
            "site_basis": basis, "site_imw": int(state in IMW and country == "US"),
            "other_listers": " | ".join(others),
            "note": "" if rec else (r["certification"][:120] or "no 510(k)"),
        })
    data = HERE / "data"
    data.mkdir(exist_ok=True)
    with (data / "i1_cage_510k.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    by = defaultdict(lambda: {"products": 0, "companies": set(), "products_current": 0, "companies_current": set()})
    for o in out:
        a = by[place(o["state"], o["country"]) if o["latest_k"] else "no 510(k)"]
        a["products"] += 1
        a["companies"].add(company_key(o["company"]))
        b = by[place(o["site_state"], o["site_country"]) if o["latest_k"] else "no 510(k)"]
        b["products_current"] += 1
        b["companies_current"].add(company_key(o["site_company"] or o["company"]))
    with (data / "i1_cage_by_state.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["state_or_country", "products", "companies", "products_current", "companies_current", "imw"])
        for k, v in sorted(by.items(), key=lambda kv: (-max(kv[1]["products"], kv[1]["products_current"]), kv[0])):
            w.writerow([k, v["products"], len(v["companies"]), v["products_current"], len(v["companies_current"]),
                        int(k in IMW)])
    years = Counter(o["first_decision"][:4] for o in out if o["first_decision"])
    unique_ks = {k for ks in want.values() for k in ks if k in found}  # one 510(k) can cover two catalog products
    every = Counter(found[k].get("decision_date", "")[:4] for k in unique_ks)
    with (data / "i1_cage_clearances_by_year.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "products_first_cleared", "clearances_all"])
        for y in sorted(set(years) | set(every)):
            w.writerow([y, years.get(y, 0), every.get(y, 0)])
    cleared = [o for o in out if o["latest_k"]]
    print(f"{len(out)} products, {len(cleared)} found in openFDA, "
          f"{len({o['applicant'].lower() for o in cleared})} distinct applicant names, "
          f"{len({company_key(o['company']) for o in cleared})} companies at clearance, "
          f"{len({company_key(o['site_company']) for o in cleared})} at the current site")
    print("current site from:", dict(Counter(o["site_basis"] for o in cleared)))
    print("by first clearance year:", dict(sorted(years.items())))
    for basis, st, co in (("clearance address", "state", "company"), ("current site", "site_state", "site_company")):
        imw = [o for o in cleared if o[st] in IMW and o[("site_" if st == "site_state" else "") + "country"] == "US"]
        per = defaultdict(set)
        for o in imw:
            per[o[st]].add(company_key(o[co]))
        print(f"IMW by {basis}: {len(imw)} products, {sum(len(v) for v in per.values())} companies,",
              {s: len(v) for s, v in sorted(per.items())})


if __name__ == "__main__":
    main()
