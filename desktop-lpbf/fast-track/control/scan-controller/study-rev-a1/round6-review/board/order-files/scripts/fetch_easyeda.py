#!/usr/bin/env python3
"""Download the public EasyEDA record (symbol + footprint of JLCPCB's assembly library) for every LCSC number in the
BOM, one JSON file per number, for easyeda_check.py.

    python3 fetch_easyeda.py --bom bom.csv --out-dir DIR [--delay 20] [--first C477928,C135085] [--limit N]

No sign-in: the endpoint is the public one that EasyEDA's editor itself reads,
https://easyeda.com/api/products/<LCSC>/components . One request every --delay seconds; the numbers given with
--first come first, then parts whose orientation matters (anything that is not a chip resistor or chip capacitor),
then the rest. It stops at the first answer that is not HTTP 200 and never retries: on 2026-12-26 the site answered
403 "Request blocked" after 16 requests sent 4 s apart, and later the same hour answered 17 requests sent 20 s
apart (then the run was stopped). Files that already exist are skipped. The records are data: nothing in them is
executed.
"""
from __future__ import annotations

import os
import site
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if not site.ENABLE_USER_SITE:
    site.addsitedir(site.getusersitepackages())

import argparse
import json
import re
import time
import urllib.error
import urllib.request

import orderlib as O

URL = "https://easyeda.com/api/products/{}/components?version=6.4.19.5"
UA = "pcb-review-script/1.0 (footprint orientation lookup)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bom", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--delay", type=float, default=20.0)
    ap.add_argument("--first", default="", help="comma-separated LCSC numbers to ask for first")
    ap.add_argument("--limit", type=int, default=0, help="stop after this many new records (0: no limit)")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    bom = O.load_bom(args.bom)
    seen = {}
    for row in bom:
        pn = row["lcsc"]
        if not re.fullmatch(r"C\d+", pn or ""):
            continue
        chip = bool(re.match(r"(R|C)_\d{4}_", row["footprint"]))
        seen.setdefault(pn, chip)
    first = [p for p in args.first.split(",") if p in seen]
    order = first + sorted((p for p in seen if p not in first), key=lambda p: (seen[p], int(p[1:])))
    got = skipped = 0
    for pn in order:
        path = os.path.join(args.out_dir, pn + ".json")
        if os.path.exists(path):
            skipped += 1
            continue
        req = urllib.request.Request(URL.format(pn), headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
                code = r.status
        except urllib.error.HTTPError as e:
            print(f"{pn}: HTTP {e.code}; stopping ({got} new, {skipped} already there, {len(order) - got - skipped} left)", flush=True)
            return 2
        except Exception as e:  # network trouble: stop as well
            print(f"{pn}: {type(e).__name__}; stopping", flush=True)
            return 2
        try:
            d = json.loads(body)
            ok = code == 200 and d.get("success") is True and "packageDetail" in d.get("result", {})
        except Exception:
            ok = False
        if not ok:
            print(f"{pn}: no usable record (not saved)", flush=True)
        else:
            with open(path, "wb") as f:
                f.write(body)
            got += 1
            print(f"{pn}: ok {len(body)} bytes", flush=True)
        if args.limit and got >= args.limit:
            break
        time.sleep(args.delay)
    print(f"done: {got} new, {skipped} already there, {len(order)} part numbers", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
