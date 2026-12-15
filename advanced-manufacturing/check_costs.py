#!/usr/bin/env python3
"""Re-check the federal records behind costs.csv against their public APIs.

For every row whose source is a USAspending award or an NSF award, fetch the record and compare its
amount with the first USD figure in `as_given`, and its start year with `year`. Prints one line per
row and a summary; exits non-zero if any amount disagrees by more than 1 %.

    python check_costs.py            # needs network access to api.usaspending.gov and api.nsf.gov
"""

import csv
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "digital-alloy-lab cost check"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def first_usd(text):
    m = re.search(r"USD\s*([\d,]+(?:\.\d+)?)", text)
    return float(m.group(1).replace(",", "")) if m else None


def main():
    rows = list(csv.DictReader(open(HERE / "costs.csv", newline="")))
    bad = checked = 0
    for r in rows:
        url, want = r["url"], first_usd(r["as_given"])
        try:
            if "usaspending.gov/award/" in url:
                d = get("https://api.usaspending.gov/api/v2/awards/" + url.rsplit("/award/", 1)[1] + "/")
                got = d.get("total_obligation")
                year = ((d.get("period_of_performance") or {}).get("start_date") or "")[:4]
            elif "nsf.gov/awardsearch" in url:
                aid = url.rsplit("=", 1)[1]
                d = get(f"https://api.nsf.gov/services/v1/awards/{aid}.json?printFields=estimatedTotalAmt,startDate")
                a = d["response"]["award"][0]
                got = float(a["estimatedTotalAmt"])
                year = a["startDate"][-4:]
            else:
                continue
        except Exception as e:  # network or schema problems are reported, not fatal
            print(f"{r['id']:6s} ERROR {e}")
            bad += 1
            continue
        checked += 1
        ok = want is not None and got is not None and abs(got - want) <= 0.01 * want
        bad += not ok
        print(f"{r['id']:6s} {'ok ' if ok else 'BAD'} api {got:>14,.2f}  csv {want or 0:>14,.2f}  "
              f"year {year} (csv {r['year']})  {r['item'][:60]}")
        time.sleep(0.3)
    print(f"{checked} federal records checked, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
