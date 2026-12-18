"""Build market/part_volumes.csv and market/nonaero_context.csv (issue 570, thread 1 of issue 568).

    python market/build_part_volumes.py          # writes both CSVs and market/sources.csv

Every number in the CSVs is typed in below next to the source keys it came from (see SOURCES), or is
computed here from those numbers, so the arithmetic behind each estimate can be rerun and checked.
Numbers marked "est." in a row's method are estimates, not quotes.

Columns that thread 5 (byu-vcl, the twin campaigns) uses to set the value of a campaign are on the
row whose customer_type is "all (total)": annual_spend_usd_mid, benefit_usd_per_yr_mid,
value_per_month_earlier_usd_mid and faster_qual_value_usd_mid. See market/README.md.
"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------------------------
# Value method shared by all parts (see README, "How the value columns are computed").
# ---------------------------------------------------------------------------------------------
# A faster, model- and data-driven route is taken to cut qualification calendar time by 40 % and its
# cost by 20 %: the goals of DARPA's Open Manufacturing rapid-qualification work (Peralta et al. 2016,
# source key peralta2016). The conventional time and cost per part come from thread 3
# (qualification/summary.csv of DAL issue 572's final PR 590; snapshot in THREAD3 below).
TIME_CUT = 0.40
COST_CUT = 0.20
DAYS_PER_MONTH = 30.44

# Thread 3's final matrix (DAL issue 572, PR 590), qualification/summary.csv at commit 0270678
# (2026-12-18 19:39 UTC): total cost (sum of all test rows; cost_low, cost_high) and calendar days
# (critical path; days_low, days_high), low and high, per part. At this commit P3's engine-level tests
# (row P3-T09) are left to the engine program, as P1's always were. History, both after the consistency
# check of DAL PR 629: a snapshot of PR 585's superseded draft (32523ee8) gave way to a92010e (C1), and
# a92010e, whose P3 row still counted the engine tests at $2.87M-$24.3M and 395-1,140 days, to 0270678 (C10).
THREAD3_COMMIT = "0270678da69721d73c7b0a1a928796b9d20801d1"
THREAD3 = {
    "P1-injector": (354100, 1847500, 293, 811),
    "P2-tank": (258060, 1192600, 178, 542),
    "P3-fuelnozzle": (869760, 4289400, 275, 775),
    "P4-pylonbracket": (120320, 843200, 157, 481),
    "P5-kickbracket": (83060, 497300, 510, 2680),
    "P6-horn": (51360, 188200, 75, 292),
}
THREAD3_REF = "thread 3 qualification/summary.csv @0270678 (final, PR 590)"


def check_thread3_snapshot():
    """Compare THREAD3 with thread 3's file at THREAD3_COMMIT, if this clone has that commit."""
    import subprocess
    try:
        text = subprocess.run(["git", "show", f"{THREAD3_COMMIT}:qualification/summary.csv"], cwd=HERE,
                              capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        print(f"thread 3 snapshot: commit {THREAD3_COMMIT[:7]} not in this clone, not checked")
        return
    rows = {r["part_id"]: r for r in csv.DictReader(text.splitlines())}
    for pid, vals in THREAD3.items():
        want = tuple(int(rows[pid][k]) for k in ("cost_low", "cost_high", "days_low", "days_high"))
        if want != vals:
            raise SystemExit(f"THREAD3[{pid}] = {vals}, but thread 3's summary.csv @{THREAD3_COMMIT[:7]} says {want}")
    print(f"thread 3 snapshot matches qualification/summary.csv @{THREAD3_COMMIT[:7]}")

COLUMNS = [
    "part_id", "part_short", "counted_short", "part", "market_family", "scope", "customer_type", "role", "counts_in_total",
    "example_buyers", "material", "incumbent_supplier_process", "unit_counted",
    "units_low", "units_mid", "units_high",
    "price_am_usd_low", "price_am_usd_mid", "price_am_usd_high",
    "price_conv_usd_low", "price_conv_usd_mid", "price_conv_usd_high",
    "lead_am_weeks_low", "lead_am_weeks_high", "lead_conv_weeks_low", "lead_conv_weeks_high",
    "annual_spend_usd_low", "annual_spend_usd_mid", "annual_spend_usd_high",
    "am_savings_vs_conv_usd_per_yr_mid",
    "qual_difficulty_1to5", "qual_route", "qual_cost_usd_low", "qual_cost_usd_high",
    "qual_time_months_low", "qual_time_months_high",
    "benefit_usd_per_yr_mid", "benefit_method",
    "value_per_month_earlier_usd_mid", "faster_qual_value_usd_mid", "faster_qual_value_method",
    "evidence", "status", "sources", "method", "notes",
]

NONAERO_COLUMNS = [
    "sector", "customer_types", "example_buyers", "typical_parts", "alloys",
    "units_per_yr_note", "price_note", "conventional_route_note", "qualification", "evidence",
    "sources",
]


def money(x):
    if x is None or x == "":
        return ""
    x = float(x)
    sign = "-" if x < 0 else ""
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(x) >= div:
            return f"{sign}${abs(x) / div:.3g}{suf}"
    return f"{sign}${abs(x):,.0f}"


def num(x):
    return f"{x:,.0f}" if isinstance(x, (int, float)) else str(x)


def derive(row):
    """Fill the computed columns of one row and append the arithmetic to its method."""
    notes = []
    for lvl in ("low", "mid", "high"):
        u, p = row.get(f"units_{lvl}"), row.get(f"price_am_usd_{lvl}")
        if isinstance(u, (int, float)) and isinstance(p, (int, float)):
            row[f"annual_spend_usd_{lvl}"] = round(u * p)
    if isinstance(row.get("annual_spend_usd_mid"), (int, float)):
        notes.append(f"annual spend mid = {num(row['units_mid'])} x {money(row['price_am_usd_mid'])}"
                     f" = {money(row['annual_spend_usd_mid'])}")
    pc, pa, um = row.get("price_conv_usd_mid"), row.get("price_am_usd_mid"), row.get("units_mid")
    if all(isinstance(v, (int, float)) for v in (pc, pa, um)):
        row["am_savings_vs_conv_usd_per_yr_mid"] = round(um * (pc - pa))
        notes.append(f"AM savings vs conventional mid = {num(um)} x ({money(pc)} - {money(pa)})"
                     f" = {money(row['am_savings_vs_conv_usd_per_yr_mid'])}/yr")
    if row.get("customer_type") == "all (total)":
        if row["part_id"] in THREAD3:
            c_lo, c_hi, d_lo, d_hi = THREAD3[row["part_id"]]
            row.setdefault("qual_cost_usd_low", c_lo)
            row.setdefault("qual_cost_usd_high", c_hi)
            row.setdefault("qual_time_months_low", round(d_lo / DAYS_PER_MONTH, 1))
            row.setdefault("qual_time_months_high", round(d_hi / DAYS_PER_MONTH, 1))
        benefit = row.get("benefit_usd_per_yr_mid")
        if isinstance(benefit, (int, float)):
            row["value_per_month_earlier_usd_mid"] = round(benefit / 12)
            c_lo, c_hi = row["qual_cost_usd_low"], row["qual_cost_usd_high"]
            t_lo, t_hi = row["qual_time_months_low"], row["qual_time_months_high"]
            c_mid, t_mid = (c_lo * c_hi) ** 0.5, (t_lo * t_hi) ** 0.5
            months_saved = TIME_CUT * t_mid
            row["faster_qual_value_usd_mid"] = round(months_saved * benefit / 12 + COST_CUT * c_mid)
            row["faster_qual_value_method"] = (
                f"est.: {TIME_CUT:.0%} of the qualification time ({TIME_CUT:.0%} x {t_mid:.1f} months, the geometric"
                f" mean of {t_lo:g} and {t_hi:g}) = {months_saved:.1f} months sooner x {money(benefit / 12)}/month"
                f" (benefit / 12) + {COST_CUT:.0%} of the qualification cost ({COST_CUT:.0%} x {money(c_mid)},"
                f" the geometric mean of {money(c_lo)} and {money(c_hi)}) = {money(row['faster_qual_value_usd_mid'])};"
                f" time and cost from {THREAD3_REF}, cuts from peralta2016")
            keys = [k for k in row.get("sources", "").split(";") if k]
            row["sources"] = ";".join(keys + [k for k in ("thread3_qual", "peralta2016") if k not in keys])
    if notes:
        row["method"] = (row.get("method", "") + " | " if row.get("method") else "") + "; ".join(notes)
    return row


# ---------------------------------------------------------------------------------------------
# Sources. Keys are cited in each row's "sources" column; README lists them with links.
# ---------------------------------------------------------------------------------------------
SOURCES = {}
ROWS = []
NONAERO = []


def write():
    out = HERE / "part_volumes.csv"
    rows = [derive(dict(r)) for r in ROWS]
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="raise")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLUMNS})
    with (HERE / "nonaero_context.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=NONAERO_COLUMNS, extrasaction="raise")
        w.writeheader()
        for r in NONAERO:
            w.writerow({k: r.get(k, "") for k in NONAERO_COLUMNS})
    with (HERE / "sources.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "title", "org", "date", "url", "used_for"])
        w.writeheader()
        for k, s in SOURCES.items():
            w.writerow({"key": k, **s})
    # Rows with counts_in_total = 1 must add up to the part's total row at every level.
    for tot in (r for r in rows if r["customer_type"] == "all (total)"):
        segs = [r for r in rows if r["part_id"] == tot["part_id"] and r.get("counts_in_total") == 1]
        for lvl in ("low", "mid", "high"):
            got = sum(r.get(f"units_{lvl}") or 0 for r in segs)
            if segs and got != tot.get(f"units_{lvl}"):
                raise SystemExit(f"{tot['part_id']} units_{lvl}: segments sum to {got}, total row says {tot.get(f'units_{lvl}')}")
    used = {k.strip() for r in ROWS + NONAERO for k in r.get("sources", "").split(";") if k.strip()}
    missing = sorted(used - set(SOURCES))
    if missing:
        raise SystemExit(f"rows cite unknown source keys: {missing}")
    print(f"wrote {out.name} ({len(rows)} rows), nonaero_context.csv ({len(NONAERO)} rows),"
          f" sources.csv ({len(SOURCES)} sources)")
    update_readme(rows)
    return rows


def rng(r, prefix, fmt):
    lo, mid, hi = (r.get(f"{prefix}_{lvl}") for lvl in ("low", "mid", "high"))
    if not isinstance(mid, (int, float)):
        return "n/a"
    if isinstance(lo, (int, float)) and isinstance(hi, (int, float)):
        return f"{fmt(lo)} / **{fmt(mid)}** / {fmt(hi)}"
    return f"**{fmt(mid)}**"


def weeks(r, prefix):
    lo, hi = r.get(f"{prefix}_low"), r.get(f"{prefix}_high")
    if isinstance(lo, (int, float)) and isinstance(hi, (int, float)):
        return f"{lo:g}-{hi:g} wk" if lo != hi else f"{lo:g} wk"
    return "n/a"


def update_readme(rows):
    """Rewrite the generated tables in README.md between their marker comments."""
    readme = HERE / "README.md"
    if not readme.exists():
        return
    totals = [r for r in rows if r["customer_type"] == "all (total)"]
    lines = ["| Part | Units/yr (low / **mid** / high) | Printed price per part | Conventional price | Lead time, printed vs conventional | Annual spend, mid | Qualification difficulty (1-5) | Yearly benefit of a qualified new alloy or process, mid | Value of a 40% faster qualification, mid |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in totals:
        lines.append(" | ".join([
            f"| `{r['part_id']}` {r['part_short']}<br>*counts {r.get('counted_short') or r['part_short']}*",
            rng(r, "units", num),
            rng(r, "price_am_usd", money),
            rng(r, "price_conv_usd", money),
            f"{weeks(r, 'lead_am_weeks')} vs {weeks(r, 'lead_conv_weeks')}",
            money(r.get("annual_spend_usd_mid")),
            str(r.get("qual_difficulty_1to5", "")),
            money(r.get("benefit_usd_per_yr_mid")) + "/yr" if r.get("benefit_usd_per_yr_mid") not in (None, "") else "n/a",
            money(r.get("faster_qual_value_usd_mid")),
        ]) + " |")
    seg = ["| Part | Scope | Customer type | Role | Units/yr (mid) | Example buyers | Evidence |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["customer_type"] == "all (total)":
            continue
        seg.append(f"| `{r['part_id']}` | {r['scope']} | {r['customer_type']} | {r['role']} | {num(r.get('units_mid', ''))} | {r.get('example_buyers', '')} | {r.get('evidence', '')} |")
    nonaero = ["| Sector | Who buys | Example buyers | Typical parts (alloys) | Volume | Price | Conventional route | Qualification | Sources |",
               "|---|---|---|---|---|---|---|---|---|"]
    for r in NONAERO:
        parts = r.get("typical_parts", "") + (f" ({r['alloys']})" if r.get("alloys") else "")
        nonaero.append("| " + " | ".join([
            f"**{r['sector']}**", r.get("customer_types", ""), r.get("example_buyers", ""), parts,
            r.get("units_per_yr_note", ""), r.get("price_note", ""), r.get("conventional_route_note", ""),
            r.get("qualification", ""), ", ".join(f"`{k}`" for k in r.get("sources", "").split(";") if k)]) + " |")
    srcs = []
    for k, s in sorted(SOURCES.items()):
        title = f"[{s['title']}]({s['url']})" if s.get("url") else s["title"]
        srcs.append(f"- `{k}`: {title}. {s.get('org', '')}, {s.get('date', '')}. *Used for:* {s.get('used_for', '')}")
    text = readme.read_text()
    for name, body in (("summary", lines), ("segments", seg), ("nonaero", nonaero), ("sources", srcs)):
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        if start in text and end in text:
            pre, rest = text.split(start, 1)
            _, post = rest.split(end, 1)
            text = pre + start + "\n" + "\n".join(body) + "\n" + end + post
    readme.write_text(text)


if __name__ == "__main__":
    from market_data import load  # noqa: E402  (the typed-in numbers live in market_data.py)
    load(SOURCES, ROWS, NONAERO)
    check_thread3_snapshot()
    write()
