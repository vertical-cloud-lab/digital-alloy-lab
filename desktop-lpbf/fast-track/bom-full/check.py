"""Check one or more line files: each line's quantity per configuration, its errors, and which of
the area's model parts no line claims yet. Every run also checks FT-1's hardware against the $35,000 cap
(issue 544, ../budget-35k/): it fails if the `now` total is over the cap, and reports the `later` total and
BYU's own shop time apart (bought services, such as an outside shop's EDM, count as hardware).

    python check.py lines/frame.csv [--area frame] [--quiet] [--no-cap]
    python check.py --cap          # the cap check alone
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import lines as L
import model

HERE = Path(__file__).resolve().parent
CAP_USD = 35000.0


def cap_check() -> int:
    """FT-1's hardware against the $35,000 cap (issue 544). Fails only if the `now` total is over the cap."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("budget35k", HERE.parent / "budget-35k" / "budget.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    _, t, *_ = b.compute()
    with open(HERE / "bom-full.csv", newline="") as fh:
        bom = list(csv.DictReader(fh))
    hw = sum(float(r["ext_FT-1"] or 0) for r in bom if r["subassembly"] != "Services")
    # BYU's own shop time is labor, outside the cap; a bought service (an outside shop's EDM) counts as hardware
    # (Sterling, Dec 17 07:52 UTC).
    byu = lambda r: (r["vendor"] or "").strip().lower().startswith("byu")
    sv = sum(float(r["ext_FT-1"] or 0) for r in bom if r["subassembly"] == "Services" and byu(r))
    bought = sum(float(r["ext_FT-1"] or 0) for r in bom if r["subassembly"] == "Services" and not byu(r))
    ok = t["now_total"] <= CAP_USD
    print("\nHardware cap (issue 544, budget-35k/):")
    print(f"  now (first working FT-1: the shallow Ø40, tall Ø40 and T3 modules): ${t['now_hardware']:,.0f} hardware + ${t['now_shipping_known']:,.0f} "
          f"known shipping + ${t['now_sales_tax']:,.0f} tax = ${t['now_total']:,.0f} against ${CAP_USD:,.0f}: "
          f"{'PASS' if ok else 'FAIL'} (headroom ${CAP_USD - t['now_total']:,.0f})")
    print(f"  later (deferred and upgrades): ${t['later_hardware']:,.0f}; full machine ${t['full_machine_hardware']:,.0f}; "
          f"+${t['later_if_owned_items_fail_checks']:,.0f} only if owned items fail their checks")
    print(f"  BYU shop time, outside the cap: ${t['services_order_rows']:,.0f} (order rows)")
    print(f"  bom-full.csv, all three beds, shop route: ${hw + bought:,.0f} hardware (with ${bought:,.0f} of bought "
          f"services) + ${sv:,.0f} BYU shop time")
    if not ok:
        print(f"  ERROR the now total ${t['now_total']:,.0f} is over the ${CAP_USD:,.0f} hardware cap")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--area", help="area whose coverage to report (default: the files' area column)")
    ap.add_argument("--quiet", action="store_true", help="only errors and coverage")
    ap.add_argument("--cap", action="store_true", help="only the $35,000 hardware-cap check")
    ap.add_argument("--no-cap", action="store_true", help="skip the hardware-cap check")
    a = ap.parse_args()
    if a.cap or not a.files:
        return cap_check()
    ctx = L.Context()
    rows = L.read_lines([Path(f) for f in a.files])
    nerr = 0
    claimed = set()
    for r in rows:
        q, errs, hit = L.evaluate(r, ctx)
        for cfg in model.CONFIGS:
            claimed |= set(hit.get(cfg, []))
        if errs:
            nerr += 1
        if errs or not a.quiet:
            qs = " ".join(f"{c}={q[c]:g}" for c in model.CONFIGS)
            print(f"{r['_file']}:{r['_row']} [{r.get('count_from')}] {r.get('part_number') or '-'} | "
                  f"{r.get('description', '')[:60]} | {qs} {r.get('unit', '')}")
            for e in errs:
                print(f"    ERROR {e}")
    areas = {a.area} if a.area else {r.get("area") for r in rows if r.get("area")}
    inv = [r for r in csv.DictReader(open(model.OUT / "inventory.csv")) if r["area"] in areas]
    left = [r for r in inv if r["name"] not in claimed]
    print(f"\n{len(rows)} lines, {nerr} with errors. Model parts in {sorted(areas)}: {len(inv)}, "
          f"claimed {len(inv) - len(left)}, unclaimed {len(left)}")
    for r in left:
        print(f"    UNCLAIMED {r['pid']} | {r['name'][:110]} | solids FT-1 {r['solids_FT-1']} | {r['solids_sizes'][:80]}")
    cap_fail = 0 if a.no_cap else cap_check()
    return 1 if (nerr or cap_fail) else 0


if __name__ == "__main__":
    raise SystemExit(main())
