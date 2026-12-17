"""Apply the 2026-12-16 price audit to the CuDED-1 BOM (issue 469).

Run:  python custom-ded/design/audit/apply_audit.py      (standard library only, < 1 s)

Reads ../bom.csv (left untouched) and audit-2026-12-16.csv, writes bom_audited.csv (same columns as bom.csv) and
totals-audited.md (before / after totals, computed the way ../bom.py computes them: subsystem sums of ext_low_usd,
ext_price_usd and ext_high_usd; the machine is every subsystem but "Facility (apart)"; contingency is 10 % of the
machine; facility work is added last; prose amounts over $1,000 are rounded to the nearest $500).

Audit statuses:
  converted  the expected price is now a live read (price_type, unit and extended price, URL, read time, stock replaced)
  refreshed  the line already had a read; the price, URL, read time or stock is updated from today's read
  alt-read   a near miss, an alternative or only the low or high was read; the expected price stays as it was
             (usually an estimate)
  blocked    nothing usable could be read; the line is unchanged (the reason is in the audit's notes)
new_ext_low_usd / new_ext_high_usd, when given, replace the line's ext_low_usd / ext_high_usd.
"""
import csv
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOM = HERE.parent / "bom.csv"
AUDIT = HERE / "audit-2026-12-16.csv"
OUT_BOM = HERE / "bom_audited.csv"
OUT_MD = HERE / "totals-audited.md"
FIELDS = ["line", "subsystem", "item", "vendor", "part_number", "qty", "unit_price_usd", "ext_price_usd",
          "price_type", "url", "read_utc", "lead_time", "notes", "ext_low_usd", "ext_high_usd"]
FAC = "Facility (apart)"


def r500(x):
    return int(round(x / 500.0)) * 500


def usd(x):
    return f"${x:,.0f}" if x < 1000 else f"${r500(x):,}"


def totals(rows):
    tot = OrderedDict()
    for r in rows:
        t = tot.setdefault(r["subsystem"], [0.0, 0.0, 0.0, 0])
        t[0] += float(r["ext_low_usd"]); t[1] += float(r["ext_price_usd"]); t[2] += float(r["ext_high_usd"])
        t[3] += 1
    mach = [sum(v[i] for k, v in tot.items() if k != FAC) for i in range(3)]
    fac = tot[FAC][:3] if FAC in tot else [0.0, 0.0, 0.0]
    cont = [0.10 * m for m in mach]
    return tot, mach, cont, fac


AUDIT_DAYS = ("2026-12-16", "2026-12-17")  # the audit ran past midnight UTC


def counts(rows):
    # an estimate line with a partial read (one component priced live) counts as an estimate only
    priced = [r for r in rows if r["price_type"] != "estimate"]
    live = sum(1 for r in priced if r["read_utc"].startswith(AUDIT_DAYS))
    reused = sum(1 for r in priced if r["read_utc"] and not r["read_utc"].startswith(AUDIT_DAYS))
    est = sum(1 for r in rows if r["price_type"] == "estimate")
    return live, reused, est


def apply(bom, audit):
    rows = [dict(r) for r in bom]
    by_line = {r["line"]: r for r in rows}
    log = []
    for a in audit:
        r = by_line.get(a["line"])
        if r is None:
            raise SystemExit(f"audit line {a['line']} is not in bom.csv")
        st = a["status"]
        before = (r["price_type"], float(r["ext_low_usd"]), float(r["ext_price_usd"]), float(r["ext_high_usd"]))
        if st in ("converted", "refreshed"):
            qty = float(a["qty"]) if a["qty"] else float(r["qty"])
            unit = float(a["new_unit_price_usd"])
            ext = float(a["new_ext_usd"])
            if abs(qty * unit - ext) > 0.02 * max(1.0, ext):
                raise SystemExit(f"{a['line']}: qty x unit = {qty * unit:.2f} but new_ext_usd = {ext:.2f}")
            r["qty"] = a["qty"] or r["qty"]
            r["unit_price_usd"] = f"{unit:.2f}"
            r["ext_price_usd"] = f"{ext:.2f}"
            r["price_type"] = a["new_price_type"] or r["price_type"]
            for src, dst in (("new_vendor", "vendor"), ("new_part_number", "part_number"), ("url", "url"),
                             ("read_utc", "read_utc"), ("stock_or_lead_time", "lead_time")):
                if a.get(src):
                    r[dst] = a[src]
            r["notes"] = f"Audit 2026-12-16 ({a['method']}): {a['notes']}"
        elif st == "alt-read":
            r["notes"] = (r["notes"] + "; " if r["notes"] else "") + f"Audit 2026-12-16 ({a['method']}): {a['notes']}"
        elif st == "blocked":
            r["notes"] = (r["notes"] + "; " if r["notes"] else "") + f"Audit 2026-12-16: {a['notes']}"
        else:
            raise SystemExit(f"{a['line']}: unknown status {st!r}")
        if a.get("new_ext_low_usd"):
            r["ext_low_usd"] = f"{float(a['new_ext_low_usd']):.2f}"
        if a.get("new_ext_high_usd"):
            r["ext_high_usd"] = f"{float(a['new_ext_high_usd']):.2f}"
        lo, ex, hi = float(r["ext_low_usd"]), float(r["ext_price_usd"]), float(r["ext_high_usd"])
        if not lo <= ex <= hi:
            raise SystemExit(f"{a['line']}: low {lo} <= expected {ex} <= high {hi} does not hold")
        log.append((a["line"], st, before, (r["price_type"], lo, ex, hi)))
    return rows, log


def main():
    bom = list(csv.DictReader(BOM.open()))
    audit = list(csv.DictReader(AUDIT.open()))
    rows, log = apply(bom, audit)
    with OUT_BOM.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows({k: r[k] for k in FIELDS} for r in rows)
    t0, m0, c0, f0 = totals(bom)
    t1, m1, c1, f1 = totals(rows)
    n0, n1 = counts(bom), counts(rows)
    L = ["# CuDED-1 BOM totals before and after the 2026-12-16 audit (generated by `apply_audit.py`; do not edit)\n",
         f"Before: {len(bom)} lines, {n0[0]} read on 2026-12-16/17, {n0[1]} reused reads, {n0[2]} estimates. "
         f"After: {n1[0]} read on 2026-12-16/17, {n1[1]} reused reads, {n1[2]} estimates. "
         f"{sum(1 for x in log if x[1] == 'converted')} lines converted, "
         f"{sum(1 for x in log if x[1] == 'refreshed')} refreshed, "
         f"{sum(1 for x in log if x[1] == 'alt-read')} alt-read (a near miss or an alternative; expected unchanged), "
         f"{sum(1 for x in log if x[1] == 'blocked')} blocked.\n",
         "| Subsystem | Low before | Low after | Expected before | Expected after | High before | High after |",
         "|---|---|---|---|---|---|---|"]
    for k in t0:
        a, b = t0[k], t1[k]
        L.append(f"| {k} | {a[0]:,.0f} | {b[0]:,.0f} | {a[1]:,.0f} | {b[1]:,.0f} | {a[2]:,.0f} | {b[2]:,.0f} |")
    L.append(f"| **Machine, first month included** | {m0[0]:,.0f} | {m1[0]:,.0f} | {m0[1]:,.0f} | {m1[1]:,.0f} | "
             f"{m0[2]:,.0f} | {m1[2]:,.0f} |")
    L.append(f"| **Machine with 10 % contingency** | {m0[0] + c0[0]:,.0f} | {m1[0] + c1[0]:,.0f} | {m0[1] + c0[1]:,.0f} | "
             f"{m1[1] + c1[1]:,.0f} | {m0[2] + c0[2]:,.0f} | {m1[2] + c1[2]:,.0f} |")
    L.append(f"| **With facility work** | {m0[0] + c0[0] + f0[0]:,.0f} | {m1[0] + c1[0] + f1[0]:,.0f} | "
             f"{m0[1] + c0[1] + f0[1]:,.0f} | {m1[1] + c1[1] + f1[1]:,.0f} | {m0[2] + c0[2] + f0[2]:,.0f} | "
             f"{m1[2] + c1[2] + f1[2]:,.0f} |\n")
    L.append(f"Rounded to the nearest $500, machine with contingency (low / expected / high): before "
             f"{usd(m0[0] + c0[0])} / {usd(m0[1] + c0[1])} / {usd(m0[2] + c0[2])}, after "
             f"{usd(m1[0] + c1[0])} / {usd(m1[1] + c1[1])} / {usd(m1[2] + c1[2])}.\n")
    L.append("| Line | Status | Type before -> after | Low before -> after | Expected before -> after | "
             "High before -> after |")
    L.append("|---|---|---|---|---|---|")
    for line, st, b, a in log:
        L.append(f"| {line} | {st} | {b[0]} -> {a[0]} | {b[1]:,.2f} -> {a[1]:,.2f} | {b[2]:,.2f} -> {a[2]:,.2f} | "
                 f"{b[3]:,.2f} -> {a[3]:,.2f} |")
    OUT_MD.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
