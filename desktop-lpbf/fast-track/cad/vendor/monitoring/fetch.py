"""Fetch the vendor files the monitoring parts are drawn from (sources.csv) into /tmp/ft-vcad/monitoring/ and check
each one's sha256. The files are the makers' (Thorlabs, Raspberry Pi, Computar, Red Pitaya, Hammond, Finder, Pico,
Pomona, NorComp, Swagelok, Labfacility, and Comepi's drawings as AutomationDirect serves them); none grants
redistribution, so the repo keeps only this list and our own models (mon_parts.py).

    python3 fetch.py            # download what is missing, check every file
    python3 fetch.py --check    # check only

A mismatch means the maker changed the file: re-measure (verify.py) before trusting the builders' numbers.
"""
from __future__ import annotations

import csv
import hashlib
import pathlib
import sys
import urllib.request
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path("/tmp/ft-vcad/monitoring")
UA = {"User-Agent": "Mozilla/5.0 (fetch.py; desktop-lpbf monitoring parts)"}


def main():
    check_only = "--check" in sys.argv
    bad, missing = [], []
    rows = list(csv.DictReader(open(HERE / "sources.csv")))
    for r in rows:
        p = ROOT / r["file"]
        if not p.exists() and not check_only:
            p.parent.mkdir(parents=True, exist_ok=True)
            try:
                with urllib.request.urlopen(urllib.request.Request(r["url"], headers=UA), timeout=120) as f:
                    p.write_bytes(f.read())
            except Exception as e:            # noqa: BLE001  (reported, not hidden)
                print(f"FAILED  {r['file']}: {e}")
        if not p.exists():
            missing.append(r["file"])
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h != r["sha256"]:
            bad.append(r["file"])
            print(f"CHANGED {r['file']}: sha256 {h[:16]}..., expected {r['sha256'][:16]}...")
        if p.suffix == ".zip":
            with zipfile.ZipFile(p) as z:
                z.extractall(p.parent / "x")
    print(f"{len(rows) - len(bad) - len(missing)} of {len(rows)} files match; {len(bad)} changed, {len(missing)} missing")
    return 1 if (bad or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
