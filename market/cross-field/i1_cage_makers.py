"""Count the implants catalog's printed interbody and corpectomy cages by 510(k) holder and state (issue 636, I1).

    python market/cross-field/i1_cage_makers.py   # reads the catalog from PR 600's branch, queries openFDA

The medical-implants field thread (DAL issue 579, PR 600) cataloged 122 printed cage products; 120 carry FDA 510(k)
numbers. For each product this takes its own K numbers (those before any "predicate" note in the certification
column), looks every one up in FDA's 510(k) database through the openFDA API, and keeps the most recent clearance:
its applicant, city, state and country as filed with FDA. That is the holder's address when it filed, which can
differ from where the company is today or where the part is printed (many makers print through contract
manufacturers). Writes data/i1_cage_510k.csv (one row per product), data/i1_cage_by_state.csv and
data/i1_cage_clearances_by_year.csv (each product's first clearance, and all of its own clearances, by year).
"""

import csv
import json
import re
import subprocess
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRANCH = "origin/claude/retry-issue-579-20261218-0041"
CATALOG = "reference-parts/medical-implants/catalog.csv"
IMW = {"UT", "ID", "CO", "NV", "AZ", "NM", "WY", "MT"}
API = "https://api.fda.gov/device/510k.json?search={q}&limit=100"


def catalog_rows():
    text = subprocess.run(["git", "show", f"{BRANCH}:{CATALOG}"], cwd=HERE, capture_output=True, text=True,
                          check=True).stdout
    rows = list(csv.DictReader(text.splitlines()))
    pat = re.compile(r"interbody|corpectomy|cage|vertebral body|VBR", re.I)
    return [r for r in rows if r["system_category"] == "spine" and pat.search(r["subsystem"] + " " + r["part"])]


def own_k_numbers(cert):
    head = re.split(r"predicate", cert, flags=re.I)[0]
    return list(dict.fromkeys(re.findall(r"K\d{6}", head)))


def lookup(ks):
    out = {}
    for i in range(0, len(ks), 25):
        q = "+".join(f"k_number:{k}" for k in ks[i:i + 25])
        with urllib.request.urlopen(API.format(q=q), timeout=60) as f:
            data = json.load(f)
        for x in data.get("results", []):
            out[x["k_number"]] = x
        time.sleep(0.5)
    return out


def main():
    rows = catalog_rows()
    want = {r["id"]: own_k_numbers(r["certification"]) for r in rows}
    found = lookup(sorted({k for ks in want.values() for k in ks}))
    out = []
    for r in rows:
        recs = [found[k] for k in want[r["id"]] if k in found]
        rec = max(recs, key=lambda x: x.get("decision_date", "")) if recs else {}
        out.append({
            "catalog_id": r["id"], "slug": r["slug"], "part": r["part"], "catalog_oem": r["oem"],
            "k_numbers": ";".join(want[r["id"]]), "latest_k": rec.get("k_number", ""),
            "latest_decision": rec.get("decision_date", ""), "applicant": rec.get("applicant", ""),
            "city": rec.get("city", ""), "state": rec.get("state", ""), "country": rec.get("country_code", ""),
            "product_code": rec.get("product_code", ""),
            "first_decision": min((x.get("decision_date", "") for x in recs), default=""),
            "imw": int(rec.get("state", "") in IMW and rec.get("country_code") == "US"),
            "note": "" if rec else (r["certification"][:120] or "no 510(k)"),
        })
    data = HERE / "data"
    data.mkdir(exist_ok=True)
    with (data / "i1_cage_510k.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    by_state = defaultdict(lambda: {"products": 0, "holders": set()})
    for o in out:
        key = (o["state"] if o["country"] == "US" else (o["country"] or "no 510(k)")) or "no 510(k)"
        by_state[key]["products"] += 1
        by_state[key]["holders"].add(re.sub(r"[,.].*$", "", o["applicant"]).strip().lower() or o["catalog_oem"])
    with (data / "i1_cage_by_state.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["state_or_country", "products", "holders", "imw"])
        for k, v in sorted(by_state.items(), key=lambda kv: -kv[1]["products"]):
            w.writerow([k, v["products"], len(v["holders"]), int(k in IMW)])
    years = Counter(o["first_decision"][:4] for o in out if o["first_decision"])
    unique_ks = {k for ks in want.values() for k in ks if k in found}  # one 510(k) can cover two catalog products
    every = Counter(found[k].get("decision_date", "")[:4] for k in unique_ks)
    with (data / "i1_cage_clearances_by_year.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "products_first_cleared", "clearances_all"])
        for y in sorted(set(years) | set(every)):
            w.writerow([y, years.get(y, 0), every.get(y, 0)])
    print(f"{len(out)} products, {sum(1 for o in out if o['latest_k'])} found in openFDA,"
          f" {len({o['applicant'].lower() for o in out if o['applicant']})} distinct applicants")
    print("by first clearance year:", dict(sorted(years.items())))
    print("IMW products:", [(o["applicant"], o["city"], o["state"]) for o in out if o["imw"]])


if __name__ == "__main__":
    main()
