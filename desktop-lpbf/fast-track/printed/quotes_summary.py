"""Summarize the instant quotes (#260, PR 294, 2026-12-11): quotes/quotes-all.csv.gz -> quotes/summary.csv, .md.

The quotes were read on 2026-12-11 between 02:55 and 03:30 UTC from the two services whose public pages price an
uploaded STL without an account or e-mail: Craftcloud (a marketplace of vendors; US ship-to, USD) and JLC3DP (ships
from China). Xometry asks for a business e-mail before showing a price and Protolabs opens on a sign-in form, so
neither was quoted. Nothing was ordered. quotes/README.md says how the rows were read.

For each part and material class this gives the cheapest offer (part + shipping, as the page shows them) and the
offer that arrives first. Craftcloud gives a dated delivery estimate; for JLC3DP the arrival is estimated here as the
build time plus the carrier's business days, from Friday 2026-12-11.

    python3 desktop-lpbf/fast-track/printed/quotes_summary.py
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
import io
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
Q = HERE / "quotes"
DAY0 = dt.date(2026, 12, 11)


def klass(site, process, material):
    m, p = material.lower(), process.lower()
    if "binder" in p or "bj-" in m:
        return "316L, binder jet"
    if "aluminum 6061" in m:                     # JLC3DP's "Aluminum 6061 (no AlSi10Mg offered)"
        return "Al 6061, SLM (JLC3DP)"
    if "alsi10mg" in m:
        return "AlSi10Mg, DMLS"
    if "316l" in m:
        return "316L, DMLS/SLM"
    if "ultem" in m:
        return "ULTEM 9085, FDM"
    if "carbon" in m or "-cf" in m:
        return "CF nylon, FDM" if ("fdm" in p or site == "jlc3dp" and "fdm" in p) else "CF nylon PA12, SLS"
    if "glass" in m:
        return "PA12 glass-filled, MJF/SLS"
    if "pla" in m:
        return "PLA, FDM"
    if "resin" in m:
        return "resin, SLA/DLP"
    if "nylon" in m or "pa12" in m:
        return "PA12, MJF/SLS"
    return material


def busday_add(d, n):
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def arrival(r):
    """latest date of the delivery estimate"""
    m = re.findall(r"(\d{4}-\d{2}-\d{2})", r["ship_time_text"])
    if m:
        return max(dt.date.fromisoformat(x) for x in m)
    if r["site"] == "jlc3dp":
        b = re.search(r"(\d+)\s*h", r["lead_time_text"])
        build = int(b.group(1)) // 24 if b else 5
        s = re.findall(r"(\d+)-(\d+) business days", r["ship_time_text"])
        ship = int(s[0][1]) if s else 10
        return busday_add(DAY0, build + ship)
    return None


def main():
    with gzip.open(Q / "quotes-all.csv.gz", "rt", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["price_usd"] not in ("", None)]
    groups = {}
    for r in rows:
        try:
            tot = float(r["price_usd"]) + float(r["shipping_usd"] or 0)
        except ValueError:
            continue
        a = arrival(r)
        if a is None:
            continue
        k = (r["part"], klass(r["site"], r["process"], r["material"]))
        groups.setdefault(k, []).append((tot, a, r))
    out = []
    for (part, kl), g in sorted(groups.items()):
        cheap = min(g, key=lambda x: (x[0], x[1]))
        fast = min(g, key=lambda x: (x[1], x[0]))
        out.append(dict(part=part, material_class=kl, offers=len(g),
                        cheapest_usd=round(cheap[0], 2), cheapest_arrives_by=cheap[1].isoformat(),
                        cheapest_from=f"{cheap[2]['site']}: {cheap[2]['vendor_or_option']} ({cheap[2]['option']})",
                        fastest_arrives_by=fast[1].isoformat(), fastest_usd=round(fast[0], 2),
                        fastest_from=f"{fast[2]['site']}: {fast[2]['vendor_or_option']} ({fast[2]['option']})"))
    with open(Q / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    md = ["| Part | Material | Offers | Cheapest, part + shipping | Arrives by | Fastest arrives by | Its price |",
          "|---|---|---:|---:|---|---|---:|"]
    for o in out:
        md.append(f"| {o['part']} | {o['material_class']} | {o['offers']} | ${o['cheapest_usd']:,.2f} | "
                  f"{o['cheapest_arrives_by'][5:]} | {o['fastest_arrives_by'][5:]} | ${o['fastest_usd']:,.2f} |")
    (Q / "summary.md").write_text("\n".join(md) + "\n")
    print(len(rows), "offers;", len(out), "part x material rows")


if __name__ == "__main__":
    main()
