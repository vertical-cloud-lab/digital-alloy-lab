#!/usr/bin/env python3
"""Can the $35,000 `now` build make sub-size tensile bars? (issue 544, Sterling's question of Dec 17 07:52 UTC)

Prices three variants of the first working FT-1 against the $35,000 hardware cap, starting from the merged plan
(budget.py, PR 547) and correcting it first:

  (a) the T3 bed (three sub-size E8 bars a build) instead of the Ø40 bed;
  (b) the T3 bed and the Ø40 bed: first coupons on the Ø40, then the T3 bed by hand;
  (c) the Ø40 bed now, the T3 bed as the first upgrade (the merged plan, corrected).

Corrections to the merged plan, applied to every variant:

  1. The FT-1 gas line. budget.py deferred all of G3b ("the T3 bed's 3/8-3/4 in. plumbing") on the grounds that the
     Ø40 bed uses FT-0's line G3. But parts.csv G3 is FT-0's and FT-1V's row (FT1 = 0), and FT-1's order rows carry
     the shared line in G3b: the argon main valve G-01 (McMaster 8077K237), the two 1/2 in. exhaust bulkheads, the
     3/4 in. tee, the CB75 check valve and its connector, the tube and the sealant. bom-full counts the same lines for
     FT-0, which has only the Ø40 bed. So FT-0's count of G3b is bought now in every variant; only the difference
     (two reducing unions at the T3 collector's ports and a second pack of 3/8 and 1/2 in. tube) is the T3 bed's.
  2. Purchased services count against the cap. Only BYU's own shop time is labor. The merged plan put F1e, the outside
     wire EDM of the T3 block's bore ($800 in the order rows, estimated $350-1,250), with shop time outside the cap.
     It is counted here wherever the T3 bed is bought, and in the later list otherwise.

  python3 t3.py          print the variants and write out/t3-variants.json and t3.md's tables
"""
import csv
import json
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import budget  # noqa: E402

FT = HERE.parent
BOM = FT / "bom-full" / "bom-full.csv"
T3_MD = HERE / "t3.md"
CAP = budget.CAP

# The T3 bed's own rows in the merged plan's later list (decision keys), and the Ø25 set's stock inside F1t.
T3_DECISIONS = ("G1b", "G10c", "G2b", "F1t", "MK-28")
NOT_T3_IN_F1T = {"B0553": "1 in. round bar: the Ø25 platen and substrates (the Ø25 set, not the T3 bed)"}
# Lines bought now for the Ø40 bed's 27 L/min line in place of G1b and G10c, and the extra G7 connector FT-0's count
# needs (adds.csv). With the T3 bed bought, FT-1 runs every bed on G1b as drawn, so these go.
O40_GAS_ADDS = ("A02", "A03", "A04")
# The Ø40 bed's own bought lines (variant a drops them): its Xometry well block, heater plate and discs, its sheet
# nozzle, collector, cup and hopper set, the Ø25 inserts (they sit in the Ø40 hopper), the screws only it uses, the
# cap on bulkhead 2 (with the Ø40 bed that bulkhead is unused) and the reducer for its 1/4 in. feed.
O40_ROWS = ("B0156", "B0157", "B0158", "B0282", "B0283", "B0153", "B0213", "B0214", "B0216", "B0217", "B0218",
            "B0171", "B0188", "B0290", "B0189", "B0293", "B0281", "B0277")
CARTRIDGE = ("B0149", 20.00)   # LulzBot 24 V 50 W, $20.00 each in the order rows
EDM = OrderedDict(id="F1e", bom_id="B0567", usd=800.00, low=350.00, high=1250.00,
                  what="outside wire EDM of the T3 block's bore and overflow slot (order rows' $800; estimated "
                       "$350-1,250, not quoted)")


# (key, what, change to the now total, variants it applies to, risk 1-5 as in the cut plan)
OPTIONS = [
    ("xometry_block", "the T3 block from Xometry with its bore in the price (MK-24-S, $256.99 economy, quote "
     "Q23-3973-3309 of Dec 12, to be re-quoted) in place of BYU's milling and the outside EDM ($800), and the 6 in. "
     "of 2 x 4 in. bar the block would have been milled from ($52.26)", 256.99 - 800.00 - 52.26, "ab", 2),
    ("byu_edm", "the bore on BYU's own wire EDM (PF Manufacturing Shop, CTB 108, or the MFGEN lab's, CTB 101): BYU "
     "shop time, outside the cap, in place of the outside EDM ($800)", -800.00, "ab", 2),
    ("t3_early", "(a) only, to hold FT-0's first tracks on Jan 14: the T3 heater plate and substrates bought outside "
     "too (Xometry MK-25 $235.37, OSH Cut MK-26 $54.02, Dec 12), with the Xometry block",
     256.99 - 800.00 - 52.26 + 289.39, "a", 3),
    ("bench", "an existing lab bench in place of the new workbench (B0004, $769; byu-built.csv)", -769.00, "abc", 3),
    ("xy2", "issue 549's Pico 2 XY2-100 controller in place of the RTC4 card and the refurbished PC (that thread's "
     "estimate: $650-850 saved; low end used)", -650.00, "abc", 3),
    ("cabinet", "a BYU-built control cabinet enclosure in place of the Saginaw (byu-built.csv: $172-292; low end)",
     -172.00, "abc", 2),
    ("tax", "card and eBay buys without Utah sales tax (Financial Services and a seller exemption)", -570.77, "abc", 2),
]
REC = ("b", ("xometry_block",))   # the recommendation: T3 and Ø40, the T3 block bought with its bore


def bom_rows():
    with open(BOM, newline="") as fh:
        return {r["bom_id"]: r for r in csv.DictReader(fh)}


def g3b_split(bom):
    """FT-0's count of G3b (what the Ø40 bed needs on the FT-1 box) and the T3 bed's remainder, from bom-full."""
    shared, t3 = [], []
    for b, r in bom.items():
        if "G3b" not in (r["parts_csv_id"] or "").split() or b == "B0271":   # B0271 is already bought now (G9)
            continue
        e0, e1 = float(r["ext_FT-0"] or 0), float(r["ext_FT-1"] or 0)
        shared.append((b, r["description"], e0))
        if e1 - e0 > 0.005:
            t3.append((b, r["description"], round(e1 - e0, 2)))
    return shared, t3


MERGED = HERE / "merged"   # PR 547's decisions.csv and adds.csv as merged into claude/desktop-lpbf-fast-track
# ... and the order rows these tables were computed from (bom-full/order-rows.csv at 5c0722c5, Dec 17 08:24 UTC).
# PR 547's decisions never saw the rows added after that (issue 495's gas-monitoring, powder and lab-tool lines,
# most of them later or already in the lab), so read against today's order rows they would all count as bought now.


def merged_plan():
    """The merged plan (PR 547) as it stood: its decisions, added lines and order rows, every service outside the cap."""
    saved = (budget.DECISIONS, budget.ADDS, budget.ORDER_ROWS, budget.is_byu_shop)
    budget.DECISIONS, budget.ADDS = MERGED / "decisions.csv", MERGED / "adds.csv"
    budget.ORDER_ROWS = MERGED / "order-rows.csv"
    budget.is_byu_shop = lambda r: r["section"].startswith("D")
    try:
        return budget.compute()
    finally:
        budget.DECISIONS, budget.ADDS, budget.ORDER_ROWS, budget.is_byu_shop = saved


def main():
    prow, t, cs, gc, at, on, adds, decisions = merged_plan()
    bom = bom_rows()
    by_bom = {r["bom_id"]: r for r in prow}
    shared, g3b_t3 = g3b_split(bom)

    base = OrderedDict(hardware=t["now_hardware"], shipping=t["now_shipping_known"], tax=t["now_sales_tax"])
    lines = []   # (variant set, group, item, delta now, delta later, note)

    def add(variants, group, item, now, later, note=""):
        lines.append(OrderedDict(variants=variants, group=group, item=item, now=round(now, 2), later=round(later, 2),
                                 note=note))

    # 1. the FT-1 gas line, in every variant
    g3b_shared = sum(e for _, _, e in shared)
    add("abc", "correction", "FT-1's gas line at FT-0's count (G3b's shared lines: argon main valve G-01, two 1/2 in. "
        "exhaust bulkheads, 3/4 in. tee and reducers, CB75 check valve and connector, tube, sealant)",
        g3b_shared, -g3b_shared, "the merged plan deferred all of G3b; the Ø40 bed needs these too (bom-full's FT-0 count)")

    # 2. the outside EDM is a purchase: later in (c), now in (a) and (b)
    add("c", "correction", "F1e: " + EDM["what"] + ", counted in the later list", 0.0, EDM["usd"],
        "was with shop time and services, outside the cap")

    # 3. the T3 bed's own lines (a, b)
    for key in T3_DECISIONS:
        rows = [r for r in prow if r["decision"] == key and r["bom_id"] not in NOT_T3_IN_F1T]
        amt = sum(r["cost_later"] for r in rows)
        label = {"G1b": "G1b: 86 L/min regulator (Harris 25GX) and Dwyer RMC-104 flowmeter",
                 "G10c": "G10c: the 25GX-to-RMC-104 hose and adapters",
                 "G2b": "G2b: two-cylinder header, pigtails, station valve (needs EHS's OK to manifold)",
                 "F1t": "F1t: the T3 bed's stock (PEEK sheet, wire cloth, bar) and its plate and nozzle hardware",
                 "MK-28": "MK-28: the T3 hopper's sheet pieces and carriage bracket (SendCutSend, OSH Cut)"}[key]
        add("ab", "T3 bed", label, amt, -amt)
    o25 = [r for r in prow if r["bom_id"] in NOT_T3_IN_F1T]
    amt = sum(r["cost_later"] for r in o25)
    add("b", "Ø25 set", "B0553: the Ø25 set's 1 in. round bar (F1t; the Ø25 sleeve sits in the Ø40 well)", amt, -amt,
        "(a) has no Ø40 well, so no Ø25 set")
    t3_g3b = sum(e for _, _, e in g3b_t3)
    add("ab", "T3 bed", "G3b's T3 remainder: two more 1/2 x 3/8 in. reducing unions at the collector's ports and a "
        "second length each of 3/8 and 1/2 in. tube", t3_g3b, -t3_g3b, "in (c) it stays in the later list")
    add("ab", "T3 bed", "B0247: the second size-300 argon cylinder (rental and first fill)", 200.00, -200.00,
        "a T3 build takes 14.9-15.3 std m3, 1.6 cylinders (fast_track.py argon_t3())")
    add("b", "T3 bed", "B0149: 7 more heater cartridges (15, as bom-full counts them: the T3 bed's 8, the Ø40's 6, the Ø25 platen's 1)",
        7 * CARTRIDGE[1], -7 * CARTRIDGE[1])
    add("a", "T3 bed", "B0149: 2 more heater cartridges (10: the T3 bed's 8 and 2 spares)", 2 * CARTRIDGE[1],
        -7 * CARTRIDGE[1], "the other 5 aren't needed without the Ø40 and Ø25 beds")
    add("ab", "T3 bed", "F1e: " + EDM["what"], EDM["usd"], 0.0, "a purchase: counted against the cap")
    gas_adds = [a for a in adds if a["add_id"] in O40_GAS_ADDS]
    amt = sum(float(a["ext_usd"]) for a in gas_adds)
    add("ab", "T3 bed", "less the Ø40 bed's 27 L/min line (A02 G1 flowmeter-regulator, A03 adapter) and A04's "
        "extra connector: FT-1 runs every bed on G1b, as drawn", -amt, 0.0)

    # 4. the Ø40 bed's own lines (a only)
    o40 = [by_bom[b] for b in O40_ROWS if b in by_bom]
    amt = sum(r["cost_now"] for r in o40)
    add("a", "Ø40 bed", "less the Ø40 bed's own lines: Xometry well block, heater plate and 10 discs (MK-03, MK-04, "
        "MK-05: $741), its nozzle, collector, cup and hopper set, the Ø25 inserts, its screws, bulkhead 2's cap and "
        "the 1/4 in. feed reducer", -amt, 0.0)

    res = OrderedDict()
    for v in "abc":
        mine = [x for x in lines if v in x["variants"]]
        hw = base["hardware"] + sum(x["now"] for x in mine)
        tot = hw + base["shipping"] + base["tax"]   # every moved line is an ME Orders line: no sales tax
        later = t["later_hardware"] + sum(x["later"] for x in mine)
        res[v] = OrderedDict(now_hardware=round(hw, 2), shipping=base["shipping"], tax=base["tax"],
                             now_total=round(tot, 2), headroom=round(CAP - tot, 2), later_hardware=round(later, 2),
                             full_machine=round(hw + later, 2), lines=mine)
    # Routes for the T3 block and offsets that keep a variant under the cap (each one alone, on top of the variant)
    opts = OrderedDict()
    for key, item, usd, vs, risk in OPTIONS:
        opts[key] = OrderedDict(item=item, usd=usd, variants=vs, risk=risk,
                                totals={v: round(res[v]["now_total"] + usd, 2) for v in vs})
    rec = res[REC[0]]["now_total"] + sum(opts[k]["usd"] for k in REC[1])
    out = OrderedDict(
        recommended=OrderedDict(variant=REC[0], with_options=list(REC[1]), now_total=round(rec, 2),
                                headroom=round(CAP - rec, 2)),
        options=opts,
        merged_plan=OrderedDict(now_total=t["now_total"], headroom=t["headroom"], later_hardware=t["later_hardware"]),
        g3b_shared=[OrderedDict(bom_id=b, item=d[:90], usd=e) for b, d, e in shared],
        g3b_t3=[OrderedDict(bom_id=b, item=d[:90], usd=e) for b, d, e in g3b_t3],
        o40_rows=[OrderedDict(bom_id=r["bom_id"], item=r["description"][:90], usd=r["cost_now"]) for r in o40],
        variants=res)
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "t3-variants.json").write_text(json.dumps(out, indent=2) + "\n")
    cur = budget.compute()[1]   # the plan as re-marked for the recommendation (budget.py, decisions.csv, adds.csv)
    out["current_plan"] = OrderedDict(now_total=cur["now_total"], headroom=cur["headroom"],
                                      later_hardware=cur["later_hardware"], matches_recommended=bool(
                                          abs(cur["now_total"] - rec) < 0.5))
    write_md(out)
    for k, o in opts.items():
        print(f"option {k}: {o['usd']:+.2f} -> " + ", ".join(f"({v}) {budget.usd(x)}" for v, x in o["totals"].items()))
    print(f"recommended: ({REC[0]}) with {', '.join(REC[1])}: {budget.usd(rec)}, headroom {budget.usd(CAP - rec)}; "
          f"budget.py as re-marked: {budget.usd(cur['now_total'])} "
          f"({'matches' if out['current_plan']['matches_recommended'] else 'DOES NOT MATCH'})")
    for v, r in res.items():
        print(f"({v}) now {budget.usd(r['now_hardware'])} + ship {budget.usd(r['shipping'])} + tax "
              f"{budget.usd(r['tax'])} = {budget.usd(r['now_total'])}; headroom {budget.usd(r['headroom'])}; "
              f"later {budget.usd(r['later_hardware'])}; full {budget.usd(r['full_machine'])}")
        for x in r["lines"]:
            print(f"      {x['now']:+10.2f} now {x['later']:+10.2f} later  {x['item'][:110]}")
    return out


VNAME = {"a": "(a) T3 instead of Ø40", "b": "(b) T3 plus Ø40", "c": "(c) Ø40 now, T3 the first upgrade"}


def md_variants(out):
    u = budget.usd
    res, opts = out["variants"], out["options"]
    xb, be = opts["xometry_block"], opts["byu_edm"]
    rows = ["| variant | now: hardware + known shipping + tax | under the $35,000 cap? | with the T3 block from "
            "Xometry (bore in its price) | with the bore on BYU's own wire EDM | later | full machine |",
            "|---|---:|---|---:|---:|---:|---:|"]
    for v in "abc":
        r = res[v]
        ok = "yes, " + u(r["headroom"]) + " left" if r["headroom"] >= 0 else "**no, " + u(-r["headroom"]) + " over**"
        x = u(xb["totals"][v]) if v in xb["totals"] else "n/a (T3 later)"
        b = u(be["totals"][v]) if v in be["totals"] else "n/a (T3 later)"
        rec = out["recommended"]
        if v == rec["variant"] and rec["with_options"] == ["xometry_block"]:
            x = f"**{x}: recommended, {u(rec['headroom'])} left**"
        elif v == rec["variant"] and not rec["with_options"]:
            ok += " (recommended)"
        rows.append(f"| {VNAME[v]} | **{u(r['now_total'])}** | {ok} | {x} | {b} | {u(r['later_hardware'])} | "
                    f"{u(r['full_machine'])} |")
    m = out["merged_plan"]
    rows.append(f"| *merged plan (PR 547), before the two corrections* | *{u(m['now_total'])}* | *{u(m['headroom'])} "
                f"left* | | | *{u(m['later_hardware'])}* | |")
    return "\n".join(rows)


def md_lines(out):
    u = budget.usd
    rows = ["| change from the merged plan | (a) | (b) | (c) | note |", "|---|---:|---:|---:|---|"]
    seen = OrderedDict()
    for v in "abc":
        for x in out["variants"][v]["lines"]:
            k = x["item"]
            e = seen.setdefault(k, OrderedDict(item=k, note=x["note"], a="", b="", c=""))
            amt = x["now"] if (x["now"] or not x["later"]) else 0.0
            e[v] = (f"{'+' if amt >= 0 else '-'}{u(abs(amt))}" if x["now"] else
                    (f"later +{u(x['later'])}" if x["later"] > 0 else ""))
    for e in seen.values():
        rows.append(f"| {e['item']} | {e['a']} | {e['b']} | {e['c']} | {e['note']} |")
    return "\n".join(rows)


def md_options(out):
    u = budget.usd
    rows = ["| option | change to now | risk (1-5) | (a) | (b) | (c) |", "|---|---:|---:|---:|---:|---:|"]
    for k, o in out["options"].items():
        cells = [u(o["totals"][v]) if v in o["totals"] else "" for v in "abc"]
        rows.append(f"| {o['item']} | {'+' if o['usd'] >= 0 else '-'}{u(abs(o['usd']))} | {o['risk']} | "
                    + " | ".join(cells) + " |")
    return "\n".join(rows)


def write_md(out):
    if not T3_MD.exists():
        return
    txt = T3_MD.read_text()
    txt = budget.replace_block(txt, "t3-variants", md_variants(out))
    txt = budget.replace_block(txt, "t3-lines", md_lines(out))
    txt = budget.replace_block(txt, "t3-options", md_options(out))
    T3_MD.write_text(txt)


if __name__ == "__main__":
    main()
