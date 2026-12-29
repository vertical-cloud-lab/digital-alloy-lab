"""Audit 8: each line's lead as the Jan 4 list assumes it, against the lead its vendor's page showed on Dec 28.

The list's note carries "lead a-b working days (source)" and its slack; out/line-check.csv carries the stock and
lead text read from the vendor. This script turns the read text into working days where it can (weeks, days, a
date) and prints every line to buy whose read lead is longer than the list's high lead.

    python3 lead_check.py <shop/out/jan4.csv> out/line-check.csv > out/lead-check.md

Reading free text is rough: a line that is not printed was either inside the list's lead or gave no lead that
could be read. A plain "N days" is counted as N working days, the longer reading (the schedule model's what-if
for the Gems flow sensor takes its "20 days" as calendar days, the shorter one). Standard library only.
"""
import csv
import datetime as dt
import re
import sys

jan4 = {i: r for i, r in enumerate(csv.DictReader(open(sys.argv[1], newline="")), start=2)}
lc = {int(r["list_line"]): r for r in csv.DictReader(open(sys.argv[2], newline=""))}
PLACED = dt.date(2027, 1, 5)            # the office places an approved line one office day after Mon Jan 4
HOL = {dt.date(2027, 1, 18), dt.date(2027, 2, 15)}   # BYU's holidays after Jan 5: Jan 18 and Presidents' Day
MON = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}


def wd_between(a, b):
    n, d = 0, a
    while d < b:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOL:
            n += 1
    return n


def read_lead(text):
    """Working days from an order placed Jan 5, and how it was read; None if the text gives no lead."""
    t = text.lower()
    best = None

    def take(n, how):
        nonlocal best
        if best is None or n > best[0]:
            best = (n, how)
    for a, b in re.findall(r"(\d+)\s*(?:-|to|–)\s*(\d+)\s*weeks?", t):
        take(int(b) * 5, f"{a}-{b} weeks")
    for a in re.findall(r"(?<![-\d])(\d+)[ -]?weeks?", t):
        take(int(a) * 5, f"{a} weeks")
    for a, b in re.findall(r"(\d+)\s*(?:-|to|–)\s*(\d+)\s*(?:business |working )?days", t):
        take(int(b), f"{a}-{b} days")
    for a in re.findall(r"(?<![-\d])(\d+)\s*(?:business |working )?days?\b", t):
        take(int(a), f"{a} days")
    for m, d, y in re.findall(r"(\d{1,2})/(\d{1,2})/(20\d\d)", t):
        day = dt.date(int(y), int(m), int(d))
        if day > PLACED:
            take(wd_between(PLACED, day), f"dated {day:%b %-d}")
    for mon, d in re.findall(r"\b(jan|feb|mar)[a-z]*\.? (\d{1,2})\b", t):
        day = dt.date(2027, MON[mon], int(d))
        if day > PLACED:
            take(wd_between(PLACED, day), f"dated {day:%b %-d}")
    return best


rows = []
for i, v in lc.items():
    r = jan4[i]
    if r["priority"][:1] not in "1234":
        continue
    m = re.search(r"lead (\d+)(?:-(\d+))? working days? \(([^;]*?)\);", r["note"] + ";")
    if not m:
        continue
    lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
    text = " ".join((v["stock"], v["lead"]))
    if v["read_by"].startswith("this audit") and re.match(r"\d+$", v["stock"].strip() or "x") and int(v["stock"]) > 0:
        continue                      # a distributor's API: in stock, and the lead it gives is the factory's
    got = read_lead(text)
    if not got or got[0] <= hi:
        continue
    s = re.search(r"slack (-?\d+) working days middle, (-?\d+) high", r["note"])
    slack_hi = int(s.group(2)) if s else None
    rows.append((got[0] - hi - (slack_hi or 0), i, r, lo, hi, m.group(3), got, slack_hi, text))

print("## Leads the list assumes against the leads the vendors' pages showed on Dec 28\n")
print(f"{len(rows)} lines to buy showed a lead longer than the list's high lead. 'Past its slack' is the read lead less "
      f"the list's high lead and the list's own high-case slack: above zero, the line is late for the step it is "
      f"needed for, on the list's own dates.\n")
print("| line | vendor | part | needed for | the list's lead (its source) | read on Dec 28 | working days past its slack | verdict |")
print("|---|---|---|---|---|---|---|---|")
for over, i, r, lo, hi, src, got, slack_hi, text in sorted(rows, key=lambda x: -x[0]):
    print(f"| {i} | {r['vendor'][:24]} | {r['part_number'][:22]} | {r['need_for'][:26]} | {lo}-{hi} wd ({src[:40]}) | "
          f"{got[1]} = {got[0]} wd: {text[:90].replace('|', '/')} | {over if slack_hi is not None else 'no slack given'} | "
          f"{lc[i]['verdict']} {lc[i]['finding']} |")
