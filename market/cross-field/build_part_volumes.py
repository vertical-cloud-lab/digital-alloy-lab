"""Build market/cross-field/part_volumes.csv and its tables (issue 636, thread 1 of the wave from issue 569).

    python market/cross-field/build_part_volumes.py

Writes part_volumes.csv, sources.csv, data/e1_us_h2_fleet.csv and data/n1_buyers.csv, and rewrites the generated
tables in README.md between their marker comments. The typed-in numbers and sources live in market_data.py; every
derived column is computed here so the arithmetic can be rerun. The columns are the same as the aerospace wave's
market/part_volumes.csv (issue 570, PR 591), so the two waves can be merged.

Thread 5 (byu-vcl issue 588) reads the rows whose customer_type is "all (total)": units, prices,
annual_spend_usd_*, benefit_usd_per_yr_mid, value_per_month_earlier_usd_mid and faster_qual_value_usd_mid.
"""

import csv
import subprocess
from pathlib import Path

from market_data import (BENEFIT, E1_US_H2_FLEET, N1_BUYERS, QUAL_PLACEHOLDER, QUAL_PLACEHOLDER_NOTE, load)

HERE = Path(__file__).resolve().parent

# Same value method as PR 591: a faster, model- and data-driven route cuts qualification time by 40 % and its cost by
# 20 % (the goals in Peralta et al. 2016). Qualification cost and time come from thread 3 (issue 638) when its file is
# readable from its branch, otherwise from QUAL_PLACEHOLDER (labeled in each row).
TIME_CUT = 0.40
COST_CUT = 0.20
DAYS_PER_MONTH = 30.44
THREAD3_BRANCH = "origin/claude/issue-638-20261223-0210"
THREAD3_FILES = ["qualification/cross-field/summary.csv", "qualification/cross-field/part_summary.csv"]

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


def sig3(x):
    """Round to three significant figures (prices)."""
    if not x:
        return x
    from math import floor, log10
    return int(round(x, -int(floor(log10(abs(x)))) + 2))


def thread3():
    """Return ({part_id: (cost_low, cost_high, days_low, days_high)}, reference) from thread 3's branch, or ({}, None)."""
    for path in THREAD3_FILES:
        try:
            sha = subprocess.run(["git", "rev-parse", "--short=7", THREAD3_BRANCH], cwd=HERE, capture_output=True,
                                 text=True, check=True).stdout.strip()
            text = subprocess.run(["git", "show", f"{THREAD3_BRANCH}:{path}"], cwd=HERE, capture_output=True, text=True,
                                  check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            continue
        rows = list(csv.DictReader(text.splitlines()))
        need = {"part_id", "cost_low", "cost_high", "days_low", "days_high"}
        if not rows or not need <= set(rows[0]):
            continue
        out = {}
        for r in rows:
            try:
                vals = [int(float(r[k])) if r.get(k) not in (None, "") else None
                        for k in ("cost_low", "cost_mid", "cost_high", "days_low", "days_mid", "days_high")]
            except ValueError:
                continue
            if None not in (vals[0], vals[2], vals[3], vals[5]):
                out[r["part_id"]] = tuple(vals)
        if out:
            return out, f"thread 3 {path} @{sha} (issue 638)"
    return {}, None


def weighted_prices(total, segs):
    """Unit-weighted printed and conventional prices for a total row whose price is 'auto'."""
    notes = []
    for kind in ("price_am", "price_conv"):
        if total.get(f"{kind}_usd_mid") != "auto":
            continue
        parts = []
        for lvl in ("low", "mid", "high"):
            used = [s for s in segs if isinstance(s.get(f"{kind}_usd_{lvl}"), (int, float))]
            units = sum(s[f"units_{lvl}"] for s in used)
            if not units:
                total[f"{kind}_usd_{lvl}"] = ""
                continue
            value = sig3(sum(s[f"units_{lvl}"] * s[f"{kind}_usd_{lvl}"] for s in used) / units)
            total[f"{kind}_usd_{lvl}"] = value
            if lvl == "mid":
                terms = " + ".join(f"{num(s['units_mid'])} x {money(s[f'{kind}_usd_mid'])}" for s in used)
                parts.append(f"({terms}) / {num(units)} = {money(value)}")
        label = "printed" if kind == "price_am" else "conventional"
        if parts:
            notes.append(f"{label} price mid = {parts[0]} (unit-weighted over the counted rows; low and high the same way)")
    return notes


def derive(row, qual, qual_ref):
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
        pid = row["part_id"]
        if pid in qual:
            c_lo, c_md, c_hi, d_lo, d_md, d_hi = qual[pid]
            ref = qual_ref
        else:
            (c_lo, c_hi, d_lo, d_hi), c_md, d_md = QUAL_PLACEHOLDER[pid], None, None
            ref = f"placeholder est. until thread 3 (issue 638) lands: {QUAL_PLACEHOLDER_NOTE[pid]}"
        row["qual_cost_usd_low"], row["qual_cost_usd_high"] = c_lo, c_hi
        row["qual_time_months_low"] = round(d_lo / DAYS_PER_MONTH, 1)
        row["qual_time_months_high"] = round(d_hi / DAYS_PER_MONTH, 1)
        benefit, benefit_method = BENEFIT[pid]
        row["benefit_usd_per_yr_mid"], row["benefit_method"] = benefit, benefit_method
        row["value_per_month_earlier_usd_mid"] = round(benefit / 12)
        t_lo, t_hi = row["qual_time_months_low"], row["qual_time_months_high"]
        # thread 3's own mid when it gives one (its mid-duration critical path), else the geometric mean of low and high
        if c_md and d_md:
            c_mid, t_mid = c_md, d_md / DAYS_PER_MONTH
            how_t, how_c = f"thread 3's mid, {d_md:,} days", "thread 3's mid"
        else:
            c_mid, t_mid = (c_lo * c_hi) ** 0.5, (t_lo * t_hi) ** 0.5
            how_t, how_c = f"the geometric mean of {t_lo:g} and {t_hi:g}", f"the geometric mean of {money(c_lo)} and {money(c_hi)}"
        months_saved = TIME_CUT * t_mid
        row["faster_qual_value_usd_mid"] = round(months_saved * benefit / 12 + COST_CUT * c_mid)
        row["faster_qual_value_method"] = (
            f"est.: {TIME_CUT:.0%} of the qualification time ({TIME_CUT:.0%} x {t_mid:.2f} months, {how_t})"
            f" = {months_saved:.2f} months sooner x ${benefit / 12:,.0f}/month (benefit / 12) +"
            f" {COST_CUT:.0%} of the qualification cost ({COST_CUT:.0%} x ${c_mid:,.0f}, {how_c})"
            f" = ${row['faster_qual_value_usd_mid']:,.0f}; time and cost from {ref}; cuts from peralta2016")
        keys = [k for k in row.get("sources", "").split(";") if k]
        row["sources"] = ";".join(keys + [k for k in ("peralta2016",) if k not in keys])
    if notes:
        row["method"] = (row.get("method", "") + " | " if row.get("method") else "") + "; ".join(notes)
    return row


def write_tables():
    data = HERE / "data"
    data.mkdir(exist_ok=True)
    with (data / "e1_us_h2_fleet.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["plant", "owner", "state", "turbine", "units", "cans_or_burners_per_unit", "per_unit_source", "burners",
                    "hydrogen", "kind", "status", "sources"])
        for p in E1_US_H2_FLEET:
            plant, owner, st, tb, n, cans, csrc, h2, kind, status, srcs = p
            w.writerow([plant, owner, st, tb, n, cans if cans else "", csrc, n * cans if cans else "", h2, kind, status, srcs])
    with (data / "n1_buyers.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["plant", "operator", "state", "type", "nsss", "units", "core_assemblies_each", "assemblies_per_year_est",
                    "fuel_vendor", "vendor_sources", "region", "note"])
        for p in N1_BUYERS:
            plant, op, st, typ, nsss, n, core, vendor, vsrc, region, note = p
            rate = 0.282 if typ == "PWR" else 0.200
            w.writerow([plant, op, st, typ, nsss, n, core, round(n * core * rate), vendor, vsrc, region, note])


def i1_tables():
    """README tables from i1_cage_makers.py's output: cage products and companies by state on both addresses, and the
    Intermountain West companies by their current site."""
    by_state, cages = HERE / "data" / "i1_cage_by_state.csv", HERE / "data" / "i1_cage_510k.csv"
    if not (by_state.exists() and cages.exists()):
        return [], []
    srows, crows = list(csv.DictReader(by_state.open())), list(csv.DictReader(cages.open()))
    shown = [s for s in srows if max(int(s["products"]), int(s["products_current"])) >= 4 or s["imw"] == "1"]
    rest = [s for s in srows if s not in shown]
    states = ["| State or country | Products, clearance address | Companies, clearance address | Products, current site | "
              "Companies, current site | Intermountain West |", "|---|---:|---:|---:|---:|---|"]
    for s in shown:
        states.append(f"| {s['state_or_country']} | {s['products']} | {s['companies']} | {s['products_current']} | "
                      f"{s['companies_current']} | {'yes' if s['imw'] == '1' else ''} |")
    tot = lambda k: sum(int(s[k]) for s in rest)  # noqa: E731
    states.append(f"| {len(rest)} others | {tot('products')} | {tot('companies')} | {tot('products_current')} | "
                  f"{tot('companies_current')} | |")
    states.append(f"| **All** (each company once; with the makers of the 2 products that have no 510(k)) | {len(crows)} | {len({c['company'] for c in crows})} | {len(crows)} | "
                  f"{len({c['site_company'] for c in crows})} | |")
    order = ["UT", "AZ", "CO", "NV", "MT", "ID", "NM", "WY"]
    groups = {}
    for c in crows:
        if c["site_imw"] == "1":
            groups.setdefault((c["site_state"], c["site_company"]), []).append(c)
    imw = ["| Company | Current site | Products (catalog rows) | Where the current site comes from | Holder and address on the latest clearance |",
           "|---|---|---:|---|---|"]
    for (st, co), cs in sorted(groups.items(), key=lambda kv: (order.index(kv[0][0]), kv[0][1])):
        sites = sorted({f"{c['site_city']}, {c['site_state']}" for c in cs})
        regs = {}
        for c in cs:
            if c["site_registration"]:
                regs.setdefault((c["site_registration"], c["site_role"]), []).append(f"{c['site_k']} (since {c['site_listed'][:4]})")
        basis = [f"FDA registration {reg}, {role}: lists {', '.join(sorted(ks))}" for (reg, role), ks in sorted(regs.items())]
        if any(not c["site_registration"] for c in cs):
            basis.append("the clearance address (no listing found)")
        held = sorted({f"{c['applicant']}, {c['city']}, {c['state'] or c['country']} ({c['latest_k']}, {c['latest_decision'][:4]})"
                       for c in cs})
        imw.append(f"| {co} | {'; '.join(sites)} | {len(cs)} ({', '.join(c['catalog_id'] for c in cs)}) | {'; '.join(basis)} | "
                   f"{'; '.join(held)} |")
    states_n = {}
    for (st, co) in groups:
        states_n[st] = states_n.get(st, 0) + 1
    imw.append("")
    imw.append(f"By current site the region has **{len(groups)} companies** with "
               f"{sum(len(v) for v in groups.values())} cleared printed cage products: "
               + ", ".join(f"{st} {states_n[st]}" for st in order if st in states_n) + ".")
    held_imw = [c for c in crows if c["imw"] == "1"]
    imw.append(f"By the address on each product's latest clearance it has {len({c['company'] for c in held_imw})} companies "
               f"with {len(held_imw)} products.")
    extra = []
    counted = {co for (_, co) in groups}
    for c in crows:
        for o in filter(None, c["other_listers"].split(" | ")):
            name, _, rest_ = o.partition(" (")
            st = rest_.split(";")[0].split(", ")[-1]
            if st in order and name not in counted:
                extra.append(f"{o.rstrip(')')}, for {c['catalog_id']}, held by {c['company']})")
    if extra:
        imw.append("Also listed in the region but not counted (the holder also lists the product, at its own site): "
                   + "; ".join(sorted(set(extra))) + ".")
    return states, imw


def update_readme(rows, sources):
    readme = HERE / "README.md"
    if not readme.exists():
        return
    totals = [r for r in rows if r["customer_type"] == "all (total)"]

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

    summary = ["| Part | Units/yr (low / **mid** / high) | Printed price per part | Conventional price | Lead time, printed vs conventional | Annual spend, mid | Qualification difficulty (1-5) | Yearly benefit of a qualified new alloy or process, mid | Value of a 40% faster qualification, mid |",
               "|---|---|---|---|---|---|---|---|---|"]
    for r in totals:
        summary.append(" | ".join([
            f"| `{r['part_id']}` {r['part_short']}<br>*counts {r.get('counted_short') or r['part_short']}*",
            rng(r, "units", num), rng(r, "price_am_usd", money), rng(r, "price_conv_usd", money),
            f"{weeks(r, 'lead_am_weeks')} vs {weeks(r, 'lead_conv_weeks')}",
            money(r.get("annual_spend_usd_mid")), str(r.get("qual_difficulty_1to5", "")),
            money(r.get("benefit_usd_per_yr_mid")) + "/yr", money(r.get("faster_qual_value_usd_mid"))]) + " |")
    parts = []
    for tot in totals:
        pid = tot["part_id"]
        parts += [f"### `{pid}`: {tot['part_short']}", "",
                  f"**Stand-in and family.** {tot['part']}. *Counts:* {tot['unit_counted']}.", "",
                  "| Customer type | Role | Added to total? | Units a year (low / **mid** / high) | Printed price (low / **mid** / high) | "
                  "Conventional price | Example buyers |",
                  "|---|---|---|---|---|---|---|"]
        for r in [tot] + [x for x in rows if x["part_id"] == pid and x["customer_type"] != "all (total)"]:
            added = "total" if r is tot else ("yes" if r.get("counts_in_total") == 1 else "no (subset)")
            buyers = r.get("example_buyers", "") if r is not tot else "see the rows below"
            parts.append(f"| {r['customer_type']} | {r['role']} | {added} | {rng(r, 'units', num)} | "
                         f"{rng(r, 'price_am_usd', money)} | {rng(r, 'price_conv_usd', money)} | {buyers} |")
        parts += ["",
                  f"- **Incumbent supplier and process:** {tot.get('incumbent_supplier_process', '')}",
                  f"- **Material:** {tot.get('material', '')}",
                  f"- **Lead time:** printed {weeks(tot, 'lead_am_weeks')}, conventional {weeks(tot, 'lead_conv_weeks')}.",
                  f"- **Qualification (difficulty {tot.get('qual_difficulty_1to5', '')} of 5):** {tot.get('qual_route', '').rstrip('.')}. "
                  f"Cost {money(tot.get('qual_cost_usd_low'))}-{money(tot.get('qual_cost_usd_high'))}, "
                  f"{tot.get('qual_time_months_low')}-{tot.get('qual_time_months_high')} months (thread 3).",
                  f"- **What a new alloy or process is worth:** {money(tot.get('benefit_usd_per_yr_mid'))} a year. {tot.get('benefit_method', '')}",
                  f"- **What 40 % faster qualification is worth:** {money(tot.get('faster_qual_value_usd_mid'))}. "
                  f"{tot.get('faster_qual_value_method', '')}",
                  f"- **Evidence:** {tot.get('evidence', '')}.", ""]
    if parts and parts[-1] == "":
        parts.pop()
    states, imw = i1_tables()
    fleet = ["| Plant | Owner | State | Turbine | Units | Cans or burners per unit | Burners | Hydrogen | Kind | Status |",
             "|---|---|---|---|---:|---|---:|---|---|---|"]
    for p in E1_US_H2_FLEET:
        plant, owner, st, tb, n, cans, csrc, h2, kind, status, _ = p
        per = f"{cans} ({csrc})" if cans else "not found"
        fleet.append(f"| {plant} | {owner} | {st} | {tb} | {n} | {per} | {n * cans if cans else ''} | {h2} | {kind} | {status} |")
    buyers = ["| Plant | Operator | State | Type (NSSS) | Units x core | Assemblies a year (est.) | Fuel vendor | Region |",
              "|---|---|---|---|---|---:|---|---|"]
    for p in N1_BUYERS:
        plant, op, st, typ, nsss, n, core, vendor, vsrc, region, note = p
        rate = 0.282 if typ == "PWR" else 0.200
        cite = f" (`{vsrc.replace(';', '`, `')}`)" if vsrc else ""
        buyers.append(f"| {plant} | {op} | {st} | {typ} ({nsss}) | {n} x {core} | {round(n * core * rate)} | {vendor}{cite} | {region} |")
    srcs = []
    for k, s in sorted(sources.items()):
        title = f"[{s['title']}]({s['url']})" if s.get("url") else s["title"]
        srcs.append(f"- `{k}`: {title}. {s.get('org', '')}, {s.get('date', '')}. *Used for:* {s.get('used_for', '')}")
    text = readme.read_text()
    for name, body in (("summary", summary), ("parts", parts), ("imw", imw), ("states", states), ("fleet", fleet),
                       ("buyers", buyers), ("sources", srcs)):
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        if start in text and end in text:
            pre, rest = text.split(start, 1)
            _, post = rest.split(end, 1)
            text = pre + start + "\n" + "\n".join(body) + "\n" + end + post
    readme.write_text(text)


def main():
    sources, raw = {}, []
    load(sources, raw)
    qual, qual_ref = thread3()
    print(f"qualification inputs: {qual_ref or 'placeholders (thread 3 file not found on its branch)'}")
    rows = [dict(r) for r in raw]
    # unit-weighted prices for total rows marked "auto"
    for tot in (r for r in rows if r["customer_type"] == "all (total)"):
        segs = [r for r in rows if r["part_id"] == tot["part_id"] and r.get("counts_in_total") == 1]
        extra = weighted_prices(tot, segs)
        if extra:
            tot["method"] = tot.get("method", "") + " | " + "; ".join(extra)
    rows = [derive(r, qual, qual_ref) for r in rows]
    # counted rows must add up to the total at every level
    for tot in (r for r in rows if r["customer_type"] == "all (total)"):
        segs = [r for r in rows if r["part_id"] == tot["part_id"] and r.get("counts_in_total") == 1]
        for lvl in ("low", "mid", "high"):
            got = sum(r.get(f"units_{lvl}") or 0 for r in segs)
            if got != tot.get(f"units_{lvl}"):
                raise SystemExit(f"{tot['part_id']} units_{lvl}: segments sum to {got}, total row says {tot.get(f'units_{lvl}')}")
    used = {k.strip() for r in rows for k in r.get("sources", "").split(";") if k.strip()}
    used |= {k for p in E1_US_H2_FLEET for k in p[-1].split(";") if k} | {k for p in N1_BUYERS for k in p[8].split(";") if k}
    missing = sorted(used - set(sources))
    if missing:
        raise SystemExit(f"rows cite unknown source keys: {missing}")
    unused = sorted(set(sources) - used)
    with (HERE / "part_volumes.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="raise")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLUMNS})
    with (HERE / "sources.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "title", "org", "date", "url", "used_for"])
        w.writeheader()
        for k, s in sources.items():
            w.writerow({"key": k, **s})
    write_tables()
    update_readme(rows, sources)
    print(f"wrote part_volumes.csv ({len(rows)} rows), sources.csv ({len(sources)} sources), data/e1_us_h2_fleet.csv,"
          f" data/n1_buyers.csv; sources listed but not cited by a row: {unused or 'none'}")
    for r in rows:
        if r["customer_type"] == "all (total)":
            print(f"  {r['part_id']:24s} units {r['units_low']:>7,} / {r['units_mid']:>7,} / {r['units_high']:>7,}"
                  f"  price {money(r['price_am_usd_mid']):>7s}  spend {money(r['annual_spend_usd_mid']):>7s}"
                  f"  benefit {money(r['benefit_usd_per_yr_mid']):>7s}/yr  faster-qual {money(r['faster_qual_value_usd_mid']):>7s}")
    return rows


if __name__ == "__main__":
    main()
