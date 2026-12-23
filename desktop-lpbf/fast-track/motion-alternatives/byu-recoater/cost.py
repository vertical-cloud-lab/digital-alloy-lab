"""The BYU-built recoater's cost against FT-1's $35,000 cap, next to the used Zaber X-LSM150A it could replace.

Reads bom.csv (this folder) and the base branch's budget (budget-35k: out/summary.json, bought.csv, adds.csv and
out/plan-rows.csv). It changes nothing in budget-35k: the swap is an option for Sterling. Writes out/cost.md.

    python cost.py [--budget PATH_TO/budget-35k]

The default budget path is ../../budget-35k (where it sits once this PR's base is merged in). This PR's branch
predates budget-35k, so this run used a checkout of the base branch (claude/desktop-lpbf-fast-track at 0605bf17,
Dec 19: the Dec 18 purchases, the rows added after them and the pending orders).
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
    return f"-${-x:,.0f}" if x < -0.5 else f"${abs(x):,.0f}"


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


def remedies(by_id, line_total):
    """Ways to bring January's overlap under the cap: (what, saves with tax, basis, counted in the total). Estimates
    are marked. Venting is the alternative to the brass purge branch, and it may fail T3, so it isn't counted."""
    pre = lambda i: float(by_id[i]["ext_usd"]) - float(by_id[i]["shipping_usd"] or 0)
    brass = (pre("B20") - 90.0) * (1 + TAX)
    out = [
        ("Brass compression fittings and copper tube for the purge branch: metal, so allowed inside; the sweep stays",
         brass, "B20 at about $90 with the same valve (estimate, not read)", True),
        ("(Or) vent the pocket instead of sweeping it: a 5 mm gap under the back cover, no purge branch or Ø12 wall "
         "hole. The buoyant model gives 3.7-4.4 min to 1000 ppm against T3's 3.94 min mark, set by the top cover's "
         "lips, so it may fail T3",
         line_total("B20"), f"B20, all of it, so {usd(line_total('B20') - brass)} more than the brass branch; "
         "`out/purge_model.md`, the vent, buoyant", False),
        ("Take the 6061 from the shop's own stock, if it has it (ask Ronnie)", line_total("S04"), "S04, all of it",
         True),
        ("A one-piece beam coupling, all metal, in place of the bellows", (pre("B06") - 50.0) * (1 + TAX),
         "B06 at about $50 (estimate, not read)", True),
        ("Screws, washers and nuts from the shop's stock", line_total("B21"), "B21 (itself an estimate)", True),
        ("SMT's all-440C S6000ZZ bearings", (pre("B07") - 3 * 18.34) * (1 + TAX),
         "B07 at $18.34 each (search snippet, reads 9-alt)", True),
        ("3/8 in. 416 sheet (1323T202), with MK-41 redrawn at 9 mm", (pre("S01") - 192.06) * (1 + TAX),
         "S01 at $192.06 (read)", True),
    ]
    # the non-stock lines that can wait for ME Orders on Jan 4 (tax exempt) and still be in hand for the Jan 12
    # assembly. On the card on Dec 21 stay: the eBay screw kit (its journals set the end plates' drawing, made Jan 8),
    # the GT2 drive (VXB takes 5-10 business days), and the seat's magnets, balls, pins, grease and ground braid (the
    # seat check is Fri Jan 8 and fits the jumper)
    card = {"B01", "B10", "B12", "B13", "B14", "B15", "B16"}
    cut = {"B06": 50.0, "B07": 3 * 18.34, "B20": 90.0, "B21": 0.0}   # the remedies above: brass branch, stock screws
    nonstock = sum(cut.get(i, pre(i)) for i, r in by_id.items() if r["phase"] == "now" and not i.startswith("S")
                   and i not in card and r["ext_usd"])
    out.append(("Order the parts that can wait through ME Orders on Jan 4 (tax exempt; in hand about Jan 6-11, before "
                "the Jan 12 assembly). The stock, the eBay screw kit (its journals set the end plates' drawing), the "
                "GT2 drive (VXB ships in 5-10 business days) and the seat's magnets, balls, pins, grease and ground braid "
                "(the seat check is Fri Jan 8) still go on the card on Dec 21", TAX * nonstock,
                "the tax on " + ", ".join(sorted(i for i, r in by_id.items() if r["phase"] == "now"
                                                 and not i.startswith("S") and i not in card and r["ext_usd"])), True))
    return out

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
    igaging = 119.95 * (1 + TAX)                           # the Zaber's own T0 and T1 need only this (shop's stand)
    tools_byu = sum(line_total(i) for i in ("T03", "T04") if by_id[i]["ext_usd"])   # T2's current, T3's humidity
    tools_byu_pre = sum(float(by_id[i]["ext_usd"]) for i in ("T03", "T04") if by_id[i]["ext_usd"])
    tools_lean = igaging + tools_byu
    tax_back = TAX * b["item"] if ITEM_TAXED else 0.0
    refund_lo = b["item"] + tax_back                       # the seller keeps the original shipping (allowed)
    refund_hi = refund_lo + b["ship"]                      # the seller refunds it too
    net_lo, net_hi = refund_lo - RETURN_SHIP[1], refund_hi - RETURN_SHIP[0]
    later_byu = bt.get("later", {}).get("total", 0.0)

    L = ["# Cost: the BYU-built recoater against the $35,000 cap", "",
         f"Written by [`../cost.py`](../cost.py) from [`../bom.csv`](../bom.csv) and the base branch's `budget-35k` "
         f"(commit {b['commit']}). `budget-35k` is unchanged; its cap check passes as it "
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
          "also serves the piston's layer check. The lean set is the iGaging 35-A67-25 ($119.95) on the shop's stand, "
          "plus the two sensors (T2 and T3 only). The Zaber's own T0 and T1 need only the indicator.",
          "- **fallback:** the SFU1204 kit, only if the SFU1610 hasn't shipped by Wed Dec 23.",
          "- **later:** the box version's upgrades (full-metal sensors, PTFE cordsets, Krytox LVP, a stainless braid, "
          "a rail-plate thermocouple); the THK high-temperature guides need a quote.", "",
          "## Against the cap", "",
          f"Today (base branch): **{usd(b['now'])} now, {usd(b['headroom'])} of headroom.** That already counts the "
          f"used Zaber: {usd(b['paid'])} paid (the {usd(b['item'])} stage, {usd(b['ship'])} shipping and tax) and "
          f"about {usd(b['due'])} of import fee due on delivery. The base branch's Dec 19 review expects the fee nearer "
          f"$150 (Zaber's 15 %, estimate), which would take about $30 more off every row's headroom below.", "",
          f"If the Zaber goes back, eBay refunds the stage and its tax ({usd(refund_lo)}). The seller may keep the "
          f"{usd(b['ship'])} shipping (eBay's policy allows it when shipping wasn't free). The import fee "
          f"({usd(b['import_fee'])}) doesn't come back, and FT-1 pays the return shipping to Israel "
          f"({usd(RETURN_SHIP[0])}-{RETURN_SHIP[1]:,.0f}, estimate). So a return brings back "
          f"**{usd(net_lo)}-{net_hi:,.0f}**, not the {usd(b['paid'] + b['due'])} it cost.", "",
          "| scenario | now total | headroom | notes |", "|---|---:|---:|---|"]

    def row(name, total, note):
        L.append(f"| {name} | {usd(total)} | {usd(b['cap'] - total)} | {note} |")

    zaber_only = b["now"] + igaging
    both = b["now"] + now + tools_lean
    rem = remedies(by_id, line_total)
    rem_total = sum(x[1] for x in rem if x[3])
    row("Today: the Zaber bought, nothing else", b["now"], "base branch")
    row("The Zaber only, with the indicator for its own T0 and T1 (iGaging, on the shop's stand)", zaber_only,
        "the used stage has no encoder, so T1 is its acceptance test before the window closes, whichever way FT-1 goes")
    row("January, both held (BYU parts + the lean tools)", both,
        "the overlap: the BYU parts bought Dec 21, the Zaber returnable to about Jan 29")
    row("January, both held (BYU parts + the Mitutoyo indicator and stand)", b["now"] + now + tools_full,
        "the same, with the more expensive indicator set")
    row("January, both held, with every remedy below (lean tools)", both - rem_total,
        "the remedies are estimates, so this is the margin they would buy, not a promise")
    row("BYU passes, the Zaber goes back (lean tools)", both - net_lo, f"the low refund ({usd(net_lo)})")
    row("BYU passes, the Zaber goes back (lean tools, full refund)", both - net_hi, f"the high refund ({usd(net_hi)})")
    row("BYU fails, the Zaber stays (lean tools)", both,
        "the BYU parts are spent; the CL42T kit, sensors and bearings become the piston's spares")
    over = both - b["cap"]
    L += ["", f"So the brief's \"about $1,300 of headroom\" after a return doesn't hold. The BYU parts cost {usd(now)} "
          f"and a return brings back {usd(net_lo)}-{net_hi:,.0f}, so a pass and a return leave "
          f"{usd(b['cap'] - both + net_lo)} to {usd(b['cap'] - both + net_hi)} of headroom. Holding both through "
          f"January is {usd(over)} over the cap with the lean tools, and stays over if the BYU stage fails. Every "
          f"remedy below together takes off about {usd(rem_total)}"
          + (f", which leaves January {usd(over - rem_total)} over: the rest would have to come out of the base "
             f"plan's now list." if rem_total < over else f", which leaves {usd(rem_total - over)} to spare.") , "",
          "### Remedies for January's overlap (Sterling's choice; none is in `bom.csv`)", "",
          "| remedy | saves | basis |", "|---|---:|---|"]
    for name, save, basis, counted in rem:
        L.append(f"| {name} | {usd(save)}{'' if counted else ' (not in the total)'} | {basis} |")
    L += [f"| **All of them (the brass branch, not venting)** | **{usd(rem_total)}** | against "
          f"{usd(both - b['cap'])} over |", ""]

    # the whole machine: now (card, taxed) plus later (ME Orders, untaxed), against the base plan
    byu_pre = bt["now"]["pre"] + bt["now"]["ship"]
    later_pre = bt.get("later", {}).get("pre", 0.0)
    routes = [
        ("A. Base plan: the Zaber now and kept, the X-LSM150B later", zaber_only, b["later"]),
        ("B. The Zaber now and kept; the BYU stage built after first coupons, in place of the X-LSM150B",
         zaber_only, b["later"] - b["upgrade"] + byu_pre + tools_byu_pre + later_pre),
        ("C. The BYU stage in January passes; the Zaber goes back (low refund)", both - net_lo,
         b["later"] - b["upgrade"] + later_pre),
        ("C'. The same, full refund", both - net_hi, b["later"] - b["upgrade"] + later_pre),
        ("D. The BYU stage in January fails; the Zaber stays, the X-LSM150B later", both, b["later"]),
    ]
    base_total = routes[0][1] + routes[0][2]
    L += ["## The whole machine: now plus later", "",
          f"`now` is on the card with tax; `later` is the base plan's later hardware ({usd(b['later'])}, before tax), "
          f"bought through ME Orders. The base plan buys the {b['upgrade_desc'].split(',')[0]} later as the upgrade "
          f"(**{usd(b['upgrade'])}**, `plan-rows.csv` B0227) for an encoder and 104 mm/s, which the BYU stage has. "
          f"The BYU stage's own later lines add {usd(later_pre)} before tax (priced lines only: the THK guides and "
          f"the PTFE cordsets need quotes).", "",
          "| route | now | headroom | later | now + later | against A |", "|---|---:|---:|---:|---:|---:|"]
    for name, n, lt in routes:
        d = n + lt - base_total
        L.append(f"| {name} | {usd(n)} | {usd(b['cap'] - n)} | {usd(lt)} | {usd(n + lt)} | "
                 f"{'+' if d > 0 else ('-' if d < 0 else '')}{usd(abs(d))} |")
    L += ["", "- **B** leaves January's cap as it is and still replaces the X-LSM150B, but it keeps the Zaber, so "
          f"its {usd(net_lo)}-{net_hi:,.0f} refund is forgone.",
          ("- **C** saves the most, but January's overlap stays over the cap even with every remedy, so it needs "
           f"about {usd(over - rem_total)} from the base plan's now list as well as a pass." if rem_total < over else
           "- **C** saves the most, but it needs January's overlap under the cap first (the remedies), and a pass."),
          "- **D** is C's downside. The parts aren't wasted: a stage that fails a January test can still be fixed "
          "and become B's later upgrade.", ""]
    (HERE / "out" / "cost.md").write_text("\n".join(L) + "\n")
    print("wrote", HERE / "out" / "cost.md")


if __name__ == "__main__":
    main()
