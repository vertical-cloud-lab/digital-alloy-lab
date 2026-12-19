"""The BYU-built recoater's cost against FT-1's $35,000 cap, next to the used Zaber X-LSM150A it could replace.

Reads bom.csv (this folder) and the base branch's budget (budget-35k: out/summary.json, bought.csv, adds.csv and
out/plan-rows.csv). It changes nothing in budget-35k: the swap is an option for Sterling. Writes out/cost.md.

    python cost.py [--budget PATH_TO/budget-35k]

The default budget path is ../../budget-35k (where it sits once this PR's base is merged in). This PR's branch
predates budget-35k, so this run used a checkout of the base branch (claude/desktop-lpbf-fast-track at 8bca4e2b,
the Dec 18 purchases).
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAX = 0.0745                    # Provo sales tax on card and eBay buys (budget-35k/budget.py TAX)
RETURN_SHIP = (100.0, 200.0)    # the stage back to Israel, buyer pays (estimate: 2 kg boxed, USPS to UPS)
ITEM_TAXED = True               # eBay charged sales tax on the item (bought.csv: $1,270 = $999 + $199 + tax)


def usd(x):
    return f"${x:,.0f}"


def read_csv(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def bom_totals(rows):
    out = {}
    for r in rows:
        ph = r["phase"]
        t = out.setdefault(ph, dict(priced=0, pending=0, pre=0.0, ship=0.0, tax=0.0, lines=[]))
        if r["vendor"] == "pending" or not r["ext_usd"]:
            t["pending"] += 1
            t["lines"].append(r["id"])
            continue
        t["priced"] += 1
        ship = float(r["shipping_usd"] or 0)
        pre = float(r["ext_usd"]) - ship
        t["pre"] += pre
        t["ship"] += ship
        if r["taxable"] == "yes":
            t["tax"] += TAX * pre
    for t in out.values():
        t["total"] = t["pre"] + t["ship"] + t["tax"]
    return out


def base_budget(bdir: Path):
    s = json.loads((bdir / "out" / "summary.json").read_text())
    adds = {r["add_id"]: r for r in read_csv(bdir / "adds.csv")}
    bought = {r["row"]: r for r in read_csv(bdir / "bought.csv")}
    plan = read_csv(bdir / "out" / "plan-rows.csv")
    upgrade = next(r for r in plan if r["bom_id"] == "B0227")          # the X-LSM150B-E03, bought later
    try:
        commit = subprocess.run(["git", "-C", str(bdir), "rev-parse", "--short", "HEAD"], capture_output=True,
                                text=True, check=True).stdout.strip()
    except Exception:
        commit = "unknown"
    return dict(cap=s["cap"], now=s["now_total"], headroom=s["headroom"], later=s["later_hardware"],
                item=float(adds["A17"]["unit_usd"]), ship=float(adds["A18"]["unit_usd"]),
                import_fee=float(adds["A19"]["unit_usd"]), paid=float(bought["M1d"]["paid_usd"]),
                due=float(bought["M1d"]["due_on_delivery_usd"]), upgrade=float(upgrade["cost_listed"]),
                upgrade_desc=upgrade["description"], commit=commit)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", default=str(HERE.parent.parent / "budget-35k"))
    a = ap.parse_args()
    bdir = Path(a.budget)
    rows = read_csv(HERE / "bom.csv")
    bt = bom_totals(rows)
    b = base_budget(bdir)
    by_id = {r["id"]: r for r in rows}

    def line_total(i):
        r = by_id[i]
        ship = float(r["shipping_usd"] or 0)
        pre = float(r["ext_usd"]) - ship
        return pre * (1 + TAX) + ship

    now = bt.get("now", {}).get("total", 0.0)
    tools_full = sum(line_total(i) for i in ("T01", "T02", "T03", "T04") if by_id[i]["ext_usd"])
    igaging = 119.95 * (1 + TAX)
    tools_lean = igaging + sum(line_total(i) for i in ("T03", "T04") if by_id[i]["ext_usd"])   # the shop's stand
    tax_back = TAX * b["item"] if ITEM_TAXED else 0.0
    refund_lo = b["item"] + tax_back                       # the seller keeps the original shipping (allowed)
    refund_hi = refund_lo + b["ship"]                      # the seller refunds it too
    net_lo, net_hi = refund_lo - RETURN_SHIP[1], refund_hi - RETURN_SHIP[0]
    later_byu = bt.get("later", {}).get("total", 0.0)

    L = ["# Cost: the BYU-built recoater against the $35,000 cap", "",
         f"Written by [`../cost.py`](../cost.py) from [`../bom.csv`](../bom.csv) and the base branch's `budget-35k` "
         f"(commit {b['commit']}, the Dec 18 purchases). `budget-35k` is unchanged; its cap check passes as it "
         f"stands. Prices are before tax unless marked; tax is Provo's {TAX * 100:.2f} % on card and eBay buys "
         f"(ME Orders and POs are exempt but take until about Jan 4).", "",
         "## The BOM", "",
         "| phase | lines priced | lines still pending | parts | shipping | tax | total |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    for ph in ("now", "tool", "fallback", "later"):
        t = bt.get(ph)
        if not t:
            continue
        L.append(f"| {ph} | {t['priced']} | {t['pending']}{' (' + ', '.join(t['lines']) + ')' if t['pending'] else ''}"
                 f" | {usd(t['pre'])} | {usd(t['ship'])} | {usd(t['tax'])} | **{usd(t['total'])}** |")
    L += ["", "- **now:** what the January build and tests need, bought on Sterling's card by Mon Dec 21.",
          "- **tool:** the bench tests' indicator and stand, a current sensor and a humidity sensor. The indicator "
          "also serves the piston's layer check. The lean set is the iGaging 35-A67-25 ($119.95) on the shop's stand.",
          "- **fallback:** the SFU1204 kit, only if the SFU1610 hasn't shipped by Wed Dec 23.",
          "- **later:** the box version's upgrades (full-metal sensors, PTFE cordsets, Krytox LVP, a stainless braid, "
          "a rail-plate thermocouple); the THK high-temperature guides need a quote.", "",
          "## Against the cap", "",
          f"Today (base branch): **{usd(b['now'])} now, {usd(b['headroom'])} of headroom.** That already counts the "
          f"used Zaber: {usd(b['paid'])} paid (the {usd(b['item'])} stage, {usd(b['ship'])} shipping and tax) and "
          f"about {usd(b['due'])} of import fee due on delivery.", "",
          f"If the Zaber goes back, eBay refunds the stage and its tax ({usd(refund_lo)}). The seller may keep the "
          f"{usd(b['ship'])} shipping (eBay's policy allows it when shipping wasn't free). The import fee "
          f"({usd(b['import_fee'])}) doesn't come back, and FT-1 pays the return shipping to Israel "
          f"({usd(RETURN_SHIP[0])}-{RETURN_SHIP[1]:,.0f}, estimate). So a return brings back "
          f"**{usd(net_lo)}-{net_hi:,.0f}**, not the {usd(b['paid'] + b['due'])} it cost.", "",
          "| scenario | now total | headroom | notes |", "|---|---:|---:|---|"]

    def row(name, total, note):
        L.append(f"| {name} | {usd(total)} | {usd(b['cap'] - total)} | {note} |")

    row("Today: the Zaber bought, nothing else", b["now"], "base branch")
    row("January, both held (BYU parts + the lean tools)", b["now"] + now + tools_lean,
        "the overlap: the BYU parts bought Dec 21, the Zaber returnable to about Jan 29")
    row("January, both held (BYU parts + the Mitutoyo indicator and stand)", b["now"] + now + tools_full,
        "the same, with the dearer indicator set")
    row("BYU passes, the Zaber goes back (lean tools)", b["now"] + now + tools_lean - net_lo,
        f"the low refund ({usd(net_lo)})")
    row("BYU passes, the Zaber goes back (lean tools, full refund)", b["now"] + now + tools_lean - net_hi,
        f"the high refund ({usd(net_hi)})")
    row("BYU fails, the Zaber stays (lean tools)", b["now"] + now + tools_lean,
        "the BYU parts are sunk; the CL42T kit, sensors and bearings become the piston's spares")
    L += ["", "## Later (outside the cap's `now`)", "",
          f"- The base plan buys the {b['upgrade_desc'].split(',')[0]} later as the upgrade "
          f"(**{usd(b['upgrade'])}**, `plan-rows.csv` B0227): an encoder and 104 mm/s. The BYU stage has both "
          f"(the CL42T's encoder, 40/104 mm/s), so if it passes, that row goes. Its own later lines add "
          f"{usd(later_byu)} so far (priced lines only; the THK guides need a quote).",
          f"- Full machine, now + later: {usd(b['now'] + b['later'])} today; about "
          f"{usd(b['now'] + now + tools_lean - (net_lo + net_hi) / 2 + b['later'] - b['upgrade'] + later_byu)} "
          f"with the BYU stage (mid refund).", ""]
    (HERE / "out" / "cost.md").write_text("\n".join(L) + "\n")
    print("wrote", HERE / "out" / "cost.md")


if __name__ == "__main__":
    main()
