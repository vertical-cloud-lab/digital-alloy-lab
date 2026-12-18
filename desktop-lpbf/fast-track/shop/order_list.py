"""The order list for the winter break (issue 455, Sterling's follow-ups of 2026-12-16): order now, order soon, wait.

Every FT-0 and FT-1 line of ../parts.csv (L10's chiller dropped for building chilled water, the shop-labor lines left
out), the outside-cut pieces and the stock for the pieces made in the shop (route.py's recommended mix, as
break_plan.py lays it out), and the gauges for the shop's measurement gates. Each row gets its group, the build state
that first needs it and the date the break plan needs it by, the stock, price and lead time read live on 2026-12-16
(out/live-reads-2026-12-16.csv: headed Chrome on the runner, its traffic through a lab Pi on BYU's network, every
entry checked by hand against the page text), and the date the order has to reach the vendor.

Since Sterling's comment of 2026-12-17 00:22 UTC, every date counts BYU's own ordering lag (byu_orders.py): each row's
route ("via": ME Orders, quote or PO, or Sterling's card), the day the office places it (the vendor's clock starts then,
not at approval), and the day it is in hand at 350 EB. "Approve by" is the last day Sterling can approve a row and
still have it in hand, at the high end of its lead, by the day the schedule first needs it (expected case: the office
places nothing approved after Fri Dec 18 before Mon Jan 4, and 350 EB receives on the break's working days). A row whose
lead no page showed gets an assumed one (McMaster 1-2 business days, anything else 3-10) and says so. Nothing is
ordered by this script or by the run that wrote it; ME Orders and approvals are Sterling's.

    python3 desktop-lpbf/fast-track/shop/order_list.py

Writes order-now.md (next to this script) and out/order-now.csv; with --json, also /tmp/order-rows.json for checking.
out/live-reads-2026-12-16.csv is the input: the reads, curated by hand. out/live-reads-2026-12-17.csv re-reads the
critical-path rows that could be read without the Pi, and its lines replace the Dec 16 ones.
out/live-reads-2026-12-17-pi.csv re-reads, through the lab Pi, the rows that blocked the runner (OCO's laser, the eBay
one-offs, Global Industrial's bench, Dell's PC; McMaster refused the Pi), and its lines replace both.
Standard library only.
"""
from __future__ import annotations

import re
import csv
import datetime as dt
import json
import pathlib
import sys
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import break_plan as B  # noqa: E402
import route as R  # noqa: E402
import cnc_compare as C  # noqa: E402
import byu_orders as O  # noqa: E402

FT = HERE.parent
OUT = HERE / "out"
D = dt.date
FIRST_ORDER_DAY = D(2026, 12, 17)
BREAK_END = D(2027, 1, 6)
HOLIDAYS = {D(2026, 12, 24), D(2026, 12, 25), D(2026, 12, 31), D(2027, 1, 1)}
STATES = ["S1", "S2", "FT-0", "FT-1"]

# The state that first needs each parts.csv line: cad/out/progression.md ("Spend by the state that first needs each
# parts.csv line"); lines added after it (the safety kit #412, the bench #409, #408's cabinet fixes, the cooling loop)
# are placed here.
STATE_OF = {}
for _st, _ids in {
    "S1": "L1 L2 L3 L4 L5 L5b L6 L7 L10 L11 C1 C6 E4 S2 MON4 L12 B1 B2 B3 B4 B5 B7 B8 B9 B10 S27",
    "S2": "L8b L9 E1 S1 S5 S6 C2 C3 C4 MON6 C6b S10 S11 S25 S26 E8 L10w",
    "FT-0": "H1 H2 H3 H4 G1 G2 G3 G4 G5 G6 G7 G8 G9 E6 M4 S3 S4 F1 P1 MON1 MON2 MON8 G10 G10b G10d MON8b C7 H2c "
            "S13 S14 S15 S16 S17 S18 S19 S20 S21 S22 S23 S24 S28 B6",
    "FT-1": "M1d M2 M3 H5 C5 E7 MON5 M1e G10c H2b H4b G1b G2b G3b F1t F1e MON1b",
}.items():
    for _i in _ids.split():
        STATE_OF[_i] = _st
# Need-by: the earliest date the break plan could use each state's parts. S1's (Mon Dec 28) is kept from the plan
# before the shops closed, so the frame and bench can go up in the break as soon as they land; S2's box is cut on
# Jan 6 and its cabinet parts are wired from Jan 4; FT-0's pieces are done about Jan 7; FT-1's a working week later.
# A part that one of break_plan.py's assembly steps uses earlier is due by that step's first day (first_use()). The
# approvals will likely set later dates.
NEED_BY = {"S1": D(2026, 12, 28), "S2": D(2027, 1, 4), "FT-0": D(2027, 1, 7), "FT-1": D(2027, 1, 11)}
FIRST_USE = {}
FIRST_USE_STEP = {}


def first_use():
    """parts.csv id -> the first day break_plan.py's plan (scenario C, expected hours) assembles it."""
    _, _, _, asm, _, _ = B.plan(B.pieces_and_hours(B.outsource_from_csv()), "C", 1, False)
    start = {}
    for a in asm:
        start[a["key"]] = min(start.get(a["key"], a["date"]), a["date"])
    out = {}
    for a in B.ASSEMBLY:
        if a["key"] in start:
            for pid in a["parts"]:
                pid = pid.split("-rails")[0]
                if pid not in out or start[a["key"]] < out[pid]:
                    out[pid] = start[a["key"]]
                    FIRST_USE_STEP[pid] = a["short"]
    return out

ONE_OFFS = ["L1", "L3", "L4", "L5b", "G5"]
FLAGGED_BY_STERLING = ["MON1", "L9", "S19", "G1b", "L8b", "M1d", "M2", "S17"]
# Order now: Sterling's list (follow-up, 2026-12-16 21:53 UTC), then what today's reads added
NOW = {
    "L1": "used one-off (OCO has 1)", "L3": "used one-off (a single unit)", "L4": "used one-off",
    "L5b": "used one-off", "G5": "used one-off ('LAST ITEM AVAILABLE')",
    "MON1": "out of stock: Digi-Key 0 (90 due Dec 28), Adafruit out", "L9": "out of stock at EKSMA",
    "S19": "flagged on Dec 12; the agent is in stock today (the sold-out item was the dustpan)",
    "G1b": "1-2 weeks", "L8b": "Edmund: 'CONTACT US' (not stocked)", "M1d": "Zaber's holiday closures",
    "M2": "Zaber's holiday closures", "S17": "DENIOS: 'Ships In: On request'",
    "C5": "the 24 V supply through ME Orders; Zaber's 48 V supply goes on the Zaber requisition with M1d and M2", "E1": "'In Stock' (Dec 17) but no ship date shown; the box is cut on the VF-4 Jan 6",
    "H2": "AutomationDirect had 4 SL4848-VR-D on Dec 16 and 3 on Dec 17; H2, H2b and H5 need all 3", "H2b": "as H2", "H5": "as H2",
    "M1e": "one cordset: 0 at Digi-Key until Jan 18", "MON2": "MCWHL7 on lead time; SM1T2 3-4 weeks",
    "G10b": "60 business days: order now or use a stand-in",
    "S1": "IDEC's FB3W-413Z box: 27-week factory lead at Digi-Key (or an in-stock box); the tower light ~15 days",
    "MON4": "ST1XY-S and SM1T2: Thorlabs' overseas stock, 3-4 weeks; PDA36A2 on lead time, no date shown",
}
WAIT = {
    "M3": "the feed piston (issue 422): a rising piston may replace the hopper",
    "H4b": "the T3 bed", "G2b": "the T3 bed", "G3b": "the T3 bed", "F1t": "the T3 bed", "F1e": "the T3 bed",
    "MON1b": "the T3 bed",
    "L10w": "Facilities' answers on the chilled-water tie-in (spare flow, tap point, PEX or copper, backflow)",
    "S3": "what CB 154 already has (EHS)", "S4": "what CB 154 already has (EHS)",
    "S20": "what CB 154 already has (EHS)", "S27": "what CB 154 already has (EHS)",
    "S28": "what CB 154 already has (EHS)", "P1": "a glovebox free in the lab",
    "G8": "the sample-flow test on G5 (box pressure alone may be enough)",
    "MON5": "acoustic emission: not needed for first coupons", "C1": "a spare PC with a free PCIe slot in the lab",
    # #495 (supply/README.md): the changeover is FT-1T3's; the powder waits on EHS (NFPA 660's 5 lb), the oven and the
    # blast cabinet on what the lab and 117 EB already have
    "G2c": "the T3 bed", "P2": "EHS: where 22 lb of aluminum powder may be kept (NFPA 660's notice and written plan "
                                 "from 5 lb); in stock, ships the next day",
    "P3": "a vacuum oven to 200 C in the lab already (MTI shows 1 left)", "P6": "a blast cabinet in 117 EB already",
}
DROPPED = {"L10": "dropped: the laser is cooled from the building's chilled water (Sterling, 2026-12-16), so the "
                  "L10w loop replaces it"}
SKIP = {"F2a", "F2b", "F2c", "F2d"}     # shop labor, not orders
# How each row is bought (Sterling's comment of 2026-12-17 00:22 UTC): ME Orders unless listed here.
VIA = {
    # quote or PO: over the card's $3,500 per-transaction limit, a vendor that needs a quote first, or one not set up
    "M1d": "quote or PO", "M2": "quote or PO",   # one Zaber order, with C5's 48 V supply: about $6,000, so a requisition
    "F1e": "quote or PO",    # wire EDM: a quote
    # Sterling's card: the used one-offs, which can sell out (and eBay may be closed to ME Orders)
    "L1": "Sterling's card", "L3": "Sterling's card", "L4": "Sterling's card", "L5b": "Sterling's card",
    "G5": "Sterling's card",
    # EKSMA is out of stock and Standa sells by quote; the other runs advise deciding by Tue Dec 22, and after Fri Dec 18
    # only the card places an order before Jan 4
    "L9": "Sterling's card",
}
VIA_WHY = {
    "M1d": "over $3,500 (with M2 and C5's 48 V supply); don't split it", "M2": "as M1d",
    "L8b": "#29-606 says 'CONTACT US' (no stock): if Edmund gives no date on Thursday, its in-stock #29-605 (NIR I, "
           "1 in stock) or #17-561 (uncoated, 17 in stock); a quote for #29-606 would land about Jan 20-25",
    "L9": "out of stock: email EKSMA and Standa on Thursday, decide by Tue Dec 22; after Fri Dec 18 only the card places "
          "it before Jan 4",
    "E1": "'In Stock' on Dec 17 but no ship time shown: ask Solutions Direct for a ship date with the order",
    "S17": "DENIOS: 'Ships In: On request' (McMaster's bonding reel, $295, ships in 1-3 days)",
    "G2": "a call to the gas supplier the lab's argon already comes from; a new rental agreement would be a quote, "
          "1-3 weeks", "G2b": "as G2",
    "L10w": "several vendors' parts (cooling/parts-loop.csv), each its own order, once Facilities answers; "
            "Facilities' own work order is separate",
    "F1e": "a wire-EDM quote",
    "C1": "only if the lab has no spare: ME Orders if BYU lets the office buy a PC on the card; through BYU's computer "
          "purchasing it would be a requisition, 1-3 weeks more",
    "L1": "one in stock at OCO; the card holds it a day sooner (ME Orders can buy from OCO's own store)",
    "L3": "eBay, a single unit; through ME Orders eBay carries 'special purchasing requirements'",
    "L4": "eBay; as L3", "L5b": "eBay; as L3", "G5": "eBay, 'LAST ITEM AVAILABLE'; as L3",
}
HEAVY = {"L1": "100 lb, LTL freight", "B1": "a 72 x 36 in. maple bench, freight", "G10b": "a steel cylinder stand",
         "P1": "a glovebox, freight", "P6": "a blast cabinet on its stand, freight"}   # over 70 lb: to BYU's freight dock at the ELLB, then 350 EB
VIA_ORDER = {"quote or PO": 0, "Sterling's card": 1, "ME Orders": 2}
# the made pieces' outside cuts (route.py's recommended mix): what waits, and on what
OUTSIDE_WAIT = {"MK-08a": "the feed piston (issue 422)", "MK-08b": "the feed piston (issue 422)",
                "MK-08c": "the feed piston (issue 422)", "MK-08d": "the feed piston (issue 422)",
                "MK-08e": "the feed piston (issue 422)", "MK-15d": "MON5 (acoustic emission)"}
VENDOR_LEAD = {"OSH Cut": (2, 4, "standard: 'about 3 business days'; will-call pickup in Spanish Fork"),
               "SendCutSend": (4, 7, "standard: 'ships in 2-4 business days', then free 2-3 day shipping"),
               "Ruland": (2, 4, "stock part")}
GAUGES = [  # tooling-bom.csv's K section: bought for this job, or on hand in most prototyping shops
    ("K1", "Dial bore gauge 35-60 mm (Mitutoyo 511-722)", "20685A14", "buy", "MK-03's Ø40 H7 bore", "FT-0"),
    ("K5", "Thread plug gauge M3x0.5 6H", "23585A111", "buy", "M3 tapped holes", "S1"),
    ("K6", "Thread plug gauge M4x0.7 6H", "23585A115", "buy", "M4 tapped holes", "S1"),
    ("K8", "Thread plug gauge M6x1 6H", "23585A121", "buy", "M6 tapped holes", "S1"),
    ("K11", "Surface roughness comparator plate", "8555T12", "buy", "seal faces' Ra (MK-02a)", "S2"),
    ("K2", "Outside micrometer set 0-4 in.", "5698N12", "only if 117 EB has none", "general", "S1"),
    ("K3", "Telescoping gauge set 5/16-6 in.", "6743A38", "only if 117 EB has none", "bores", "S2"),
    ("K12", "Test indicator 0.0001 in. (Interapid 313B-3)", "19515A53", "only if 117 EB has none", "setups", "S1"),
]


LATE_NAME = {"G10b": "the gas-cylinder process stand", "MON1": "the layer camera", "MON2": "the raking lights",
             "G1b": "FT-1's argon regulator and flowmeter", "M1e": "the recoater chain's cordsets",
             "S1": "the interlock station", "MON4": "the coaxial photodiode", "M1d": "the recoater stage",
             "M2": "the piston stage", "E4": "the scan-head frame's 80/20", "B10": "80/20 knee braces",
             "L12": "the fiber mast's 80/20", "C6b": "the cabinet table's 80/20", "B5": "the fiber mast base",
             "B2": "the front-post foot plates", "B9": "the cabinet stand's base plates", "MON6": "extra thermocouples",
             "C7": "thermocouple extensions", "G5b": "the O2 analyzer's span gas",
             "G2d": "the cylinder pressure transducers"}
LATE_NOTE = {
    "G10b": "Justrite says 'Usually ships in 60 business days'. Until it comes, S22's wall brackets (or a plain McMaster "
            "stand) hold the cylinders and the gas panel goes on the wall.",
    "MON1": "Digi-Key has 0 and expects 90 on Dec 28. If it hasn't come by FT-0, photograph the tracks off the machine.",
    "MON2": "The LED (MCWHL7) is on lead time and SM1T2 ships from overseas. If they haven't come by FT-0, a bench lamp "
            "can stand in for the raking light.",
    "G1b": "Not late for FT-1 (Jan 11), but it lands after the break.",
    "M1e": "One cordset (7000-08101) is out until Jan 18. Ask Digi-Key for another length or maker.",
    "S1": "IDEC's FB3W-413Z box isn't stocked at Digi-Key (27-week factory lead). Any in-stock 4-hole box for 22 mm "
          "operators takes the same switches. The PATLITE tower light ships in about 15 days. The E-stop, key switch, "
          "pushbutton and indicator were priced from Digi-Key's results list, which shows no stock.",
    "M1d": "A requisition (with M2 and C5's 48 V supply, about $6,000): Zaber has it about Jan 14, then 3-10 business "
           "days with customs. FT-1 waits for it.",
    "M2": "As M1d.",
    "E4": "80/20 cuts to length in 2-5 processing days, plus ground shipping. Order it cut only; tap the ends by hand.",
    "C3": "Its 16-channel opto input board (eletechsup 24DIA16) comes from eletechsup's own store, whose banner says "
          "'Ready Stock to Worldwide 6-10 days'. The rest of the row is in stock and comes about Dec 23 (Waveshare's "
          "adapter shows no ship time). The cabinet wiring (Jan 5) can go ahead without the board, and S2's "
          "interlocks (Jan 11) need it.",
    "MON6": "From the UK (Labfacility), 5-10 business days.", "C7": "From the UK, as MON6.",
    "G5b": "Darley says the GASCO regulator 'Typically ships in 2 weeks'. Ask Darley or another GASCO distributor for "
           "one in stock: the cylinder is no use without it.",
    "G2d": "AutomationDirect shows the transducer 'Backordered', with 45 more by Dec 30. Not late for FT-1 (Jan 11).",
    "MON4": "The XY mount (ST1XY-S) and SM1T2 ship from Thorlabs' overseas stock, 3-4 weeks, and the photodiode "
            "(PDA36A2) is on lead time with no date shown. The rest is in stock. Fit the coaxial branch after S1's "
            "checks, and ask Thorlabs for dates.",
}


def bdays_back(d, n):
    """The date n BYU receiving days before d."""
    while n > 0:
        d -= dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n -= 1
    return d


def bdays_fwd(d, n):
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n -= 1
    return d


def fmt(d):
    return d.strftime("%a %b %-d") if d else ""


def money(x, est=False):
    if x is None:
        return ""
    s = f"${x:,.0f}" if x >= 1000 else f"${x:,.2f}"
    return s + (" (est.)" if est else "")


def round500(x):
    return f"${int(round(x / 500.0)) * 500:,}"


def fnum(x, d=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


READS = ("live-reads-2026-12-16.csv", "live-reads-2026-12-17.csv",   # Dec 17: the critical-path rows, read again
         "live-reads-2026-12-17-pi.csv",   # Dec 17, 03:14-03:33 UTC: the rows that blocked the runner, read through the Pi
         "live-reads-2026-12-17-supply.csv",   # Dec 17: #495's gas, powder and tool rows and the shop's stock
         "live-reads-2026-12-18-supply.csv")   # Dec 18: #495's vendor reconciliation (S4 from JMAC, the BOM's vendor)


def load_live():
    """Every page read, by parts.csv id. A later file's line replaces the earlier one with the same id, role and part
    number, so each line shows its latest read."""
    lines = {}
    for name in READS:
        if (OUT / name).exists():
            for r in csv.DictReader(open(OUT / name, newline="")):
                lines[(r["id"], r["role"], r["part_number"])] = r   # dicts keep the first file's order
    live = defaultdict(list)
    for (pid, _, _), r in lines.items():
        live[pid].append(r)
    return live


def lead_of(lines):
    """(lo, hi, unknown) over the lines that make up a row: the slowest line sets the row's lead."""
    los, his, unknown = [], [], False
    for x in lines:
        lo, hi = fnum(x["lead_bd_lo"]), fnum(x["lead_bd_hi"])
        if hi is None:
            unknown = True
        else:
            los.append(lo if lo is not None else hi)
            his.append(hi)
    return (max(los) if los else None), (max(his) if his else None), unknown


def build_rows(parts, live):
    rows = []
    for pid, r in parts.items():
        if pid in SKIP:
            continue
        ft0 = r["FT0"].strip() not in ("", "0")
        ft1 = r["FT1"].strip() not in ("", "0")
        if not (ft0 or ft1) and pid != "L10w" and pid not in DROPPED:   # #493: L10 is at 0, still listed as dropped
            continue
        if pid in DROPPED:
            rows.append(dict(id=pid, group="dropped", item=r["item"], why=DROPPED[pid], state=STATE_OF.get(pid, "S1")))
            continue
        group = "now" if pid in NOW else ("wait" if pid in WAIT else "soon")
        state = STATE_OF.get(pid, "FT-0" if ft0 else "FT-1")
        qty = r["FT1"] if ft1 else (r["FT0"] if ft0 else "1")
        lines = [x for x in live.get(pid, []) if x["counts"] == "1"]
        alts = [x for x in live.get(pid, []) if x["counts"] != "1"]
        # A row read only in part: the rest is parts.csv's estimate, with no lead time (so it is due Dec 17).
        low = (fnum(r["unit_low"], 0) or 0) * (fnum(qty, 1) or 1)
        read = sum(fnum(x["line_usd"], 0) for x in lines)
        if lines and low - read > 15 and read < 0.75 * low:
            lines = lines + [dict(id=pid, role="rest", vendor="parts.csv", part_number="the rest of the row (not read today)",
                                  url="", qty="1", unit_usd="", line_usd=f"{low - read:.2f}", lead_bd_lo="", lead_bd_hi="",
                                  status=f"not read today: parts.csv's estimate for the rest, {money(low - read)}",
                                  read_utc="", counts="1", note="(est.)")]
        # C5's 48 V supply (PS14S) rides on the Zaber requisition; the row's dates are its 24 V supply's
        # S1's IDEC FB3W-413Z box (27 weeks) gives way to an in-stock 4-hole box, and its tower light (about 15 days)
        # is needed for full power, not to prove the interlocks (TOWER below)
        lead_lines = [x for x in lines if not (pid == "C5" and x["vendor"] == "Zaber")
                      and not (pid == "S1" and ("FB3W-413Z" in x["part_number"] or "LR4-302" in x["part_number"]))]
        lo, hi, unknown = lead_of(lead_lines)
        priced = [fnum(x["line_usd"]) for x in lines if fnum(x["line_usd"]) is not None]
        est = not priced or any(fnum(x["line_usd"]) is None for x in lines) or any(
            "(est.)" in x["note"] or "parts.csv" in x["status"] for x in lines)
        price = sum(priced) if priced else (fnum(r["unit_low"], 0) or 0) * (fnum(qty, 1) or 1)
        need = min(NEED_BY[state], FIRST_USE.get(pid, NEED_BY[state]))
        via = VIA.get(pid, "ME Orders")
        heavy = pid in HEAVY
        a_lo, a_hi, assumed = lo, hi, False
        if hi is None:      # no page showed a lead time: McMaster's usual 1-2 business days, else 3-10 (assumed)
            vend = "; ".join(x["vendor"] for x in lines) or r["vendor"]
            a_lo, a_hi = (1, 2) if vend.startswith("McMaster") and "+" not in vend and ";" not in vend else (3, 10)
            assumed = True
        w = O.when(via, a_lo, a_hi, heavy=heavy)
        if group == "now" or unknown or hi is None:
            order_by = FIRST_ORDER_DAY
        else:
            order_by = O.latest_approval(via, a_hi, need, heavy) or FIRST_ORDER_DAY
        arrive = w["hi"]
        rows.append(dict(id=pid, group=group, why=NOW.get(pid, ""), wait_on=WAIT.get(pid, ""), item=r["item"],
                         vendor=r["vendor"], pn=r["part_number"], url=r["url"], qty=qty, state=state, need_by=need,
                         lead_lo=lo, lead_hi=hi, lead_unknown=unknown, order_by=order_by, arrive_if_dec17=arrive,
                         late=bool(arrive and arrive > need), after_break=bool(arrive and arrive > BREAK_END),
                         price=price, price_est=est, lines=lines, alts=alts, via=via, heavy=heavy, assumed=assumed,
                         a_lo=a_lo, a_hi=a_hi, placed=w["placed"], placed_best=w["placed_best"], in_lo=w["lo"],
                         in_mid=w["mid"], in_hi=w["hi"], in_best=w["best"], in_closed=w["closed"],
                         in_closed_mid=w["closed_mid"], card_hi=w["card_hi"], card_mid=w["card_mid"],
                         placed_slow=w["placed_slow"], in_slow=w["slow"]))
    order = {s: i for i, s in enumerate(STATES)}
    rows.sort(key=lambda x: (order.get(x["state"], 9), x["id"]))
    return rows


def outside_rows():
    P = B.pieces_and_hours()
    byu = {r["id"]: r for r in R.load_csv(FT.parent / "pareto/byu-built/make_buy.csv") if r["id"].startswith("MK-")}
    out = []
    for pid, p in P.items():
        if p["kind"] == "here" or pid not in byu:
            continue
        b = byu[pid]
        vend = p.get("vendor") or b.get("outside_best", "").split(",")[0]
        lo, hi, basis = VENDOR_LEAD.get(vend, (3, 7, ""))
        st = p["state"]
        wait = OUTSIDE_WAIT.get(pid, "the T3 bed" if st == "FT-1T3" else ("after the break (FT-1V)" if st == "FT-1V"
                                                                           else ""))
        placed = O.placed(O.APPROVE, "ME Orders")
        # OSH Cut is will-call in Spanish Fork (picked up on a working day, not through 350 EB)
        arr = O.bd_fwd(placed, hi) if vend == "OSH Cut" else O.in_hand(placed, hi)
        out.append(dict(pid=pid, name=p["name"], state=st, vendor=vend or "?", usd=fnum(b.get("outside_usd"), 0),
                        lo=lo, hi=hi, basis=basis, wait=wait, order_by=None if wait else FIRST_ORDER_DAY,
                        placed=None if wait else placed, arrive=None if wait else arr,
                        closed=None if wait else (arr if vend == "OSH Cut" else O.in_hand(placed, hi, "closed"))))
    order = {s: i for i, s in enumerate(B.STATES)}
    out.sort(key=lambda x: (order.get(x["state"], 9), x["vendor"], x["pid"]))
    return out


def cnc_rows():
    """cnc_compare.py's buy-or-make calls for the CNC pieces on the path to FT-1 (out/cnc-compare.csv)."""
    path = OUT / "cnc-compare.csv"
    return list(csv.DictReader(open(path, newline=""))) if path.exists() else []


def stock_rows():
    P = B.pieces_and_hours(B.outsource_from_csv())   # the CNC pieces bought outside need no stock
    hours = {r["pid"]: r for r in R.load_csv(FT / "fab/out/hours.csv")}
    groups = defaultdict(list)
    for pid, p in P.items():
        if p["kind"] != "here" or p["state"] not in STATES or pid not in hours:
            continue
        if all(m in ("H2D", "hand") for m, _ in p["steps"]):   # printed on the lab's H2D: no metal stock
            continue
        h = hours[pid]
        groups[h["stock_pn"] or h["stock"]].append((pid, p["state"], h["stock"]))
    order = {s: i for i, s in enumerate(STATES)}
    out = []
    for k, v in groups.items():
        first = min(v, key=lambda x: order[x[1]])
        out.append(dict(stock=v[0][2], pn=k, pieces=[x[0] for x in v], state=first[1]))
    out.sort(key=lambda x: (order[x["state"]], x["pieces"][0]))
    return out


def us(s):
    """US spelling for parts.csv's own text (vendors' quotes stay as written)."""
    for a, b in (("fibreglass", "fiberglass"), ("Fibreglass", "Fiberglass"), ("anodised", "anodized"),
                 ("Anodised", "Anodized")):
        s = s.replace(a, b)
    return s


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


def lead_cell(r):
    if r["lead_hi"] is None:
        return "not shown"
    lo, hi = int(r["lead_lo"]), int(r["lead_hi"])
    s = f"{lo}-{hi}" if lo != hi else f"{hi}"
    return s + (" (+ a line not shown)" if r["lead_unknown"] else "")


def what_cell(r, n=2):
    """vendor, part number and link for each line read (first n), else parts.csv's."""
    if not r["lines"]:
        return esc(f"{r['vendor']}: {r['pn']}")
    out = []
    for x in r["lines"][:n]:
        t = esc(f"{x['vendor']}: {x['part_number']}")
        out.append(f"[{t}]({x['url']})" if x["url"] else t)
    if len(r["lines"]) > n:
        out.append(f"+{len(r['lines']) - n} more")
    return "<br>".join(out)


def clip(s, n=150):
    s = esc(s)
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def status_cell(r, n=2):
    if not r["lines"]:
        return "not read"
    out = [clip(x["status"]) for x in r["lines"][:n]]
    rest = [x for x in r["lines"][n:] if x["role"] == "rest"]
    if len(r["lines"]) - len(rest) > n:
        out.append("(more lines in the CSV)")
    out += [clip(x["status"]) for x in rest]
    return "<br>".join(out)


def via_cell(r, why=True):
    v = r["via"]
    if why and VIA_WHY.get(r["id"]):
        v += f": {VIA_WHY[r['id']]}"
    return esc(v)


def placed_cell(r):
    if r["via"] == "quote or PO":
        return (f"about {fmt(r['placed'])} ({fmt(r['placed_best'])} at best, {fmt(r['placed_slow'])} if it takes 3 "
                f"weeks)")
    return fmt(r["placed"])


def inhand_cell(r):
    """In hand at 350 EB for an approval on Thu Dec 17 (expected case), and if 350 EB is closed Dec 19 - Jan 3."""
    s_ = O.span(r["in_lo"], r["in_hi"])
    notes = []
    if r["in_closed"] > r["in_hi"]:
        notes.append(f"{r['in_closed']:%b %-d} if 350 EB is closed")
    if r["in_slow"] > r["in_hi"]:
        notes.append(f"{r['in_slow']:%b %-d} if the requisition takes 3 weeks")
    if r["assumed"]:
        notes.append("lead assumed")
    if r["heavy"]:
        notes.append("freight, through the ELLB dock")
    return s_ + (f" ({'; '.join(notes)})" if notes else "")


def tables(rows, outside, stock, live):
    """The document's tables, by section."""
    T = {}
    by = defaultdict(list)
    for r in rows:
        by[r["group"]].append(r)
    hdr = ("| id | item | via | vendor: part number (link) | qty | price today | stock and lead today (quoted) | lead, bd "
           "| approve by | placed | in hand | first needed | why now |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    md = [hdr]
    for r in sorted(by["now"], key=lambda x: (VIA_ORDER[x["via"]], STATES.index(x["state"]), x["id"])):
        late = " **late**" if r["late"] else ""
        md.append(f"| {r['id']} | {esc(us(r['item'])[:70])} | {via_cell(r)} | {what_cell(r)} | {r['qty']} | "
                  f"{money(r['price'], r['price_est'])} | {status_cell(r)} | {lead_cell(r)} | {fmt(r['order_by'])} | "
                  f"{placed_cell(r)} | {inhand_cell(r)} | {r['state']}, {fmt(r['need_by'])}{late} | {esc(r['why'])} |")
    T["now"] = "\n".join(md)
    hdr2 = ("| id | item | via | vendor: part number (link) | qty | price today | stock and lead today (quoted) | lead, bd "
            "| approve by | placed | in hand | first needed |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    md = [hdr2]
    for r in sorted(by["soon"], key=lambda x: (x["order_by"], VIA_ORDER[x["via"]], STATES.index(x["state"]), x["id"])):
        late = " **late**" if r["late"] else ""
        md.append(f"| {r['id']} | {esc(us(r['item'])[:70])} | {via_cell(r)} | {what_cell(r)} | {r['qty']} | "
                  f"{money(r['price'], r['price_est'])} | {status_cell(r)} | {lead_cell(r)} | {fmt(r['order_by'])} | "
                  f"{placed_cell(r)} | {inhand_cell(r)} | {r['state']}, {fmt(r['need_by'])}{late} |")
    T["soon"] = "\n".join(md)
    md = ["| decision | id | item | via | vendor: part number (link) | price today | stock and lead today | lead, bd | "
          "first needed | decide by | in hand if approved Dec 17 |\n|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(by["wait"], key=lambda x: (x["order_by"], x["wait_on"], x["id"])):
        late = " (too late for the break if bought)" if r["after_break"] else ""
        md.append(f"| {esc(r['wait_on'])} | {r['id']} | {esc(us(r['item'])[:60])} | {via_cell(r)} | {what_cell(r)} | "
                  f"{money(r['price'], r['price_est'])} | {status_cell(r)} | {lead_cell(r)} | "
                  f"{r['state']}, {fmt(r['need_by'])} | {fmt(r['order_by'])}{late} | {inhand_cell(r)} |")
    T["wait"] = "\n".join(md)
    md = ["| for | role | vendor: part number (link) | price | stock and lead today (quoted) | lead, bd | note |"
          "\n|---|---|---|---|---|---|---|"]
    for r in rows:
        for x in r.get("alts", []):
            t = esc(f"{x['vendor']}: {x['part_number']}")
            lead = (f"{x['lead_bd_lo']}-{x['lead_bd_hi']}" if x["lead_bd_hi"] else "not shown")
            md.append(f"| {r['id']} | {x['role']} | [{t}]({x['url']}) | {money(fnum(x['line_usd']))} | "
                      f"{clip(x['status'], 200)} | {lead} | {esc(x['note'])} |")
    T["alts"] = "\n".join(md)
    md = ["| piece | state | vendor | price | lead, bd | approve | placed | in hand by | waits on |\n"
          "|---|---|---|---|---|---|---|---|---|"]
    for o in outside:
        ih = fmt(o["arrive"]) or "-"
        if o.get("closed") and o["closed"] > o["arrive"]:
            ih += f" ({o['closed']:%b %-d} if 350 EB is closed)"
        md.append(f"| {o['pid']} {esc(us(o['name'])[:55])} | {o['state']} | {o['vendor']} | {money(o['usd'])} | "
                  f"{o['lo']}-{o['hi']} | {fmt(o['order_by']) or '-'} | {fmt(o.get('placed')) or '-'} | {ih} | "
                  f"{o['wait'] or ''} |")
    T["outside"] = "\n".join(md)
    md = ["| stock | part number | pieces | first needed | read today |\n|---|---|---|---|---|"]
    for s_ in stock:
        lv = [x for x in live.get("STOCK", []) if x["part_number"] and x["part_number"] in s_["pn"]]
        if not lv:   # the same McMaster number read for a parts.csv row (e.g. 8489K75 for H4)
            lv = [x for v in live.values() for x in v if x["vendor"] == "McMaster" and x["unit_usd"]
                  and x["part_number"].split(" ")[0] in s_["pn"]][:1]
        rd = "; ".join(f"{x['part_number']}: {x['status']}" for x in lv) or "not read (no part number chosen)"
        md.append(f"| {esc(s_['stock'][:80])} | {esc(s_['pn'][:70])} | {', '.join(s_['pieces'])} | {s_['state']} | "
                  f"{esc(rd)} |")
    T["stock"] = "\n".join(md)
    md = ["| id | gauge | McMaster | buy | for | first needed | price, stock and lead today |\n|---|---|---|---|---|---|---|"]
    for g in GAUGES:
        lv = live.get(g[0], [])
        st = "; ".join(x["status"] for x in lv) or "not read"
        md.append(f"| {g[0]} | {g[1]} | [{g[2]}](https://www.mcmaster.com/{g[2]}/) | {g[3]} | {g[4]} | {g[5]} | "
                  f"{esc(st)} |")
    T["gauges"] = "\n".join(md)
    md = ["| id | item | group | why a quote or PO | price | the vendor has it | in hand | first needed |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sorted([r for r in rows if r.get("via") == "quote or PO"],
                    key=lambda x: (["now", "soon", "wait"].index(x["group"]), x["need_by"], x["id"])):
        md.append(f"| {r['id']} | {esc(us(r['item'])[:60])} | {r['group']} | {esc(VIA_WHY.get(r['id'], ''))} | "
                  f"{money(r['price'], r['price_est'])} | {placed_cell(r)} | {inhand_cell(r)} | "
                  f"{r['state']}, {fmt(r['need_by'])} |")
    T["po"] = "\n".join(md)
    return T


HOLIDAY_TABLE = """| who | closed | cut-offs and lead times (as the page says) | source (read UTC, Dec 16) |
|---|---|---|---|
| ME office (350 EB) | unknown over the break: the question in section 0 | places approved orders during office hours, often the next business day; packages are picked up there | Sterling's comment of Dec 17 (00:22 UTC) |
| BYU | Dec 24-25 and Dec 31 - Jan 1, and Mon Jan 18 (HR holiday schedule); Mail Services (parcels; Mon-Fri 8:15-5:15) closed the same days; LTL and freight over 70 lb go to the ELLB dock, 2350 N Freedom Blvd | Purchasing: Workday requisitions "approximately 10 days"; P-card "Per-transaction limit: Up to $3,500" | [HR](https://hrs.byu.edu/holiday-schedule), [Purchasing](https://purchasing.byu.edu/encumbrances), [P-cards](https://purchasing.byu.edu/purchasing-cards), [Mail](https://print-mail.byu.edu/mail) (21:53-22:02) |
| OSH Cut (Spanish Fork) | not stated; shop 8 AM-4 PM MT, Mon-Fri | standard "about 3 business days", "as quick as 1 business day"; Priority Rush next day; will-call pickup | [oshcut.com](https://www.oshcut.com/), [FAQ](https://www.oshcut.com/faq) (21:54-22:01) |
| SendCutSend | not stated | "Cutoff time: 12:00 PM PT, Monday-Friday"; Standard ships in 2-4 business days, Fast 1-3, Faster 1-2 + overnight, Fastest within 24 h; free 2-3 day shipping up to 19 lb | [processing](https://sendcutsend.com/sendcutsend-processing-times/), [shipping](https://sendcutsend.com/shipping/) (21:54-22:02) |
| Xometry | not stated | to receive by 12/31: CNC and sheet metal order by 12/9 (passed), metal 3D printing 12/10, sheet cutting 12/16, plastic 3D printing 12/18 | [holiday page](https://www.xometry.com/holiday-promotion/) (21:53) |
| Zaber | Dec 25, Dec 28, Jan 1; "limited service from Dec 24 - Jan 1" | "lead times may be longer than advertised until Jan 4, 2027"; product pages "Lead Time: 1-5 Days" | [zaber.com/products](https://www.zaber.com/products) (21:56; on every Zaber page read at 22:05) |
| Uline | Dec 24 and Dec 25 (the 2026 list) | ships the same day if ordered by 6 PM local branch time, Mon-Fri; "No orders will be shipped or delivered on closed days" | [FAQ 91](https://www.uline.com/CustomerService/ULINE_FAQ_Ans?FAQ_ID=91), [FAQ 18](https://www.uline.com/CustomerService/ULINE_FAQ_Ans?FAQ_ID=18) (21:55-22:01) |
| 80/20 | not stated | cut-to-length 2-5 processing days; 7-10 with end taps, counterbores or other machining; black anodize adds 6-8 | [shipping information](https://8020.net/shipping-information) (third pass, 22:40) |
| UPS | no pickup or delivery Dec 25 and Jan 1; Dec 31 Air delivery only | for delivery by Dec 24: 3 Day Select ship by Dec 21, 2nd Day Air Dec 22, Next Day Air Dec 23; Ground: "check ups.com/ctc" | [year-end schedule (PDF)](https://assets.ups.com/adobe/assets/urn:aaid:aem:e8548535-8096-4fa9-9cef-2b81aef7c26c/original/as/year-end-holiday-schedule-us-en.pdf) (21:56) |
| USPS | Dec 25 and Jan 1 | for delivery before Dec 25: Ground Advantage send by Dec 17, Priority Mail Dec 18, Priority Mail Express Dec 19 | [holiday shipping dates](https://www.usps.com/holiday/holiday-shipping-dates.htm) (21:56) |
| not readable today | FedEx (access denied), Thorlabs, Digi-Key and McMaster (no holiday page found), Global Industrial (403) | | |"""


def cnc_table(cnc):
    md = ["| piece | state | buy from | qty | price | approve | in hand through ME Orders (placed Fri Dec 18) | "
          "on the card (placed Thu Dec 17) | then, at the bench | why |",
          "|---|---|---|---:|---:|---|---|---|---|---|"]
    for c in cnc:
        if c["recommendation"] == "make in January":
            continue
        scs = c["recommendation"].startswith("SendCutSend")
        rq = c.get("xom_note", "").startswith("Dec 17")   # on the Dec 17 re-quote
        price = money(float(c["usd"])) + ("" if scs else " (Dec 17)" if rq else " (Dec 11)")
        tier = "" if scs else f", {c['xom_tier'].replace('_', ' ')}"
        when = (" (the office places it by 12:00 PM PT Friday)" if scs else
                f", on quote {c['xom_quote']}" if rq else ", after a fresh quote")
        bench = (f"deburr, tap {c['threads']} holes by hand, check" if scs and int(c["threads"]) else "deburr and check")
        card = (f"{'' if scs else 'about '}{fmt(D.fromisoformat(c['arrives_on_card']))}"
                + ("" if scs or not c.get("card_tier") or c["card_tier"] == c["xom_tier"] else
                   f" ({c['card_tier'].replace('_', ' ')}, {money(float(c['usd_on_card']))})")) if c.get("arrives_on_card") else "-"
        md.append(f"| {c['pid']} {esc(C.short(c['name'], 44))} | {c['state']} | {c['recommendation'].replace(' now', '')}{tier} | "
                  f"{c['qty']} | {price} | {fmt(D.fromisoformat(c['order_by']))}"
                  f"{when} | "
                  f"{'' if scs else 'about '}{fmt(D.fromisoformat(c['arrives']))} | {card} | {bench} | {esc(c['why'])} |")
    keep = [c for c in cnc if c["recommendation"] == "make in January"]
    md += ["", "Kept for the shop in January (117 EB from Wed Jan 6):", ""]
    md += [f"- **{c['pid']}** {esc(C.short(c['name'], 60))} ({c['state']}, {c['make_hours_expected']} h expected): "
           f"{esc(c['why'])}." for c in keep]
    return "\n".join(md)


CRITICAL_STEPS = ("S1a", "S1r", "S1w", "F0g", "S1b", "S1c", "S2a", "S2b", "F0a", "F0b")
BENCH_STEPS = ("S1 frame", "cabinet rails", "cabinet wiring", "gas panel")   # the break's bench steps


def critical_ids():
    """parts.csv ids on the path to first tracks (break_plan.py's assembly steps), and FT-1's stages."""
    ids = []
    for a in B.ASSEMBLY:
        if a["key"] in CRITICAL_STEPS:
            for pid in a["parts"]:
                pid = pid.split("-rails")[0]
                if pid not in ids:
                    ids.append(pid)
    return ids + [x for x in ("M1d", "M2", "C5") if x not in ids]


def slow_vendor(r):
    """The vendor of the row's slowest line (its order is the one the card would have to carry)."""
    ln = [x for x in r["lines"] if x.get("vendor") and x["vendor"] != "parts.csv"]
    if not ln:
        return r["vendor"].split(" (")[0].split(" + ")[0].split(" / ")[0]
    x = max(ln, key=lambda x: fnum(x["lead_bd_hi"], 0) or 0)
    return x["vendor"].split(" (")[0]


def step_ready(rows, on_card=()):
    """Assembly step -> the day its last part is in hand (the middle of the lead, expected case), with the rows in
    on_card bought on Sterling's card instead."""
    by_id = {r["id"]: r for r in rows if r["group"] != "dropped"}
    out = {}
    for a in B.ASSEMBLY:
        if a["key"] not in CRITICAL_STEPS:
            continue
        ds = []
        for pid in a["parts"]:
            r = by_id.get(pid.split("-rails")[0])
            if r is None or r["via"] == "quote or PO" and pid not in on_card:
                continue
            ds.append(r["card_mid"] if r["id"] in on_card else r["in_mid"])
        out[a["key"]] = (a["short"], max(ds) if ds else None)
    return out


def card_rows(rows):
    """Per vendor with a critical-path row: the whole Thursday order from that vendor (no splitting), its price, and how
    much sooner its slowest critical row is in hand on Sterling's card than through ME Orders."""
    crit = set(critical_ids())
    by_v = defaultdict(list)
    for r in rows:
        if r["group"] in ("now", "soon"):
            by_v[slow_vendor(r)].append(r)
    out = []
    for v, rs in by_v.items():
        cr = [r for r in rs if r["id"] in crit and r["via"] != "quote or PO"]
        if not cr:
            continue
        me = max(r["in_hi"] for r in cr)
        card = max(r["card_hi"] for r in cr)
        tot = sum(r["price"] or 0 for r in rs if r["via"] != "quote or PO")
        r0 = step_ready(rows)
        r1 = step_ready(rows, on_card={r["id"] for r in rs})
        moves = [(r0[k][0], r0[k][1], r1[k][1]) for k in r0 if r0[k][1] and r1[k][1] and r1[k][1] < r0[k][1]]
        out.append(dict(vendor=v, ids=[r["id"] for r in rs if r["via"] != "quote or PO"], crit=[r["id"] for r in cr],
                        usd=tot, me=me, card=card, saved=(me - card).days, under=tot <= O.CARD_LIMIT, moves=moves,
                        already=all(r["via"] == "Sterling's card" for r in cr)))
    out.sort(key=lambda x: (-x["saved"], x["me"], x["vendor"]))
    return out


ME_OFFICE_LINE = ("Over the winter break, will the ME office place orders and receive packages on Dec 21-23 and "
                  "Dec 28-30? And what is the latest time on Thu Dec 17 and Fri Dec 18 for an approved order to be "
                  "placed the same day?")


def card_by_row(rows):
    """Every critical-path row, in hand through ME Orders and on Sterling's card (the high end of each lead)."""
    by_id = {r["id"]: r for r in rows if r["group"] != "dropped"}
    step = {}
    for a in B.ASSEMBLY:
        if a["key"] in CRITICAL_STEPS:
            for pid in a["parts"]:
                step.setdefault(pid.split("-rails")[0], a["short"])
    md = ["| id | item | first step | via | in hand, ME Orders | in hand, card | the card's gain |", "|---|---|---|---|---|---|---|"]
    for pid in critical_ids():
        r = by_id.get(pid)
        if r is None:
            continue
        st = step.get(pid, "FT-1" if pid in ("M1d", "M2") else "cabinet wiring")
        if r["via"] == "quote or PO":
            gain = "none: the order is over $3,500, and it can't be split or the limit raised"
            me, cd = fmt(r["in_hi"]), "-"
        elif r["via"] == "Sterling's card":
            gain = "already on the card"
            me, cd = "-", fmt(r["card_hi"])
        else:
            d = (r["in_hi"] - r["card_hi"]).days
            gain = f"{d} day{'s' if d != 1 else ''} sooner" + (" (across a holiday weekend)" if d > 3 else "")
            me, cd = fmt(r["in_hi"]), fmt(r["card_hi"])
        md.append(f"| {pid} | {esc(clip(r['item'], 60))} | {st} | {r['via']} | {me} | {cd} | {gain} |")
    return "\n".join(md)


def card_section(rows):
    """Sterling's card against ME Orders, for the orders on the path to first tracks."""
    cnc = cnc_rows()
    scs = [c for c in cnc if c["recommendation"] == "SendCutSend now"]
    xom = [c for c in cnc if c["recommendation"] == "Xometry now"]
    md = ["| order | rows | price | through ME Orders (placed Fri Dec 18) | on Sterling's card (placed Thu Dec 17) | "
          "what the card changes |", "|---|---|---:|---|---|---|"]
    if scs:
        me = max(D.fromisoformat(c["arrives"]) for c in scs)
        cd = max(D.fromisoformat(c["arrives_on_card"]) for c in scs)
        late = O.in_hand(O.bd_fwd(cd, 2), 0)
        md.append(f"| **SendCutSend CNC** | {', '.join(c['pid'] for c in scs)} | "
                  f"{money(sum(float(c['usd']) for c in scs))} | in hand {fmt(me)} if the office places it by 12:00 PM "
                  f"PT (1 pm Mountain) Friday; {fmt(late)} after that | in hand {fmt(cd)}, if paid by 1 pm Mountain "
                  f"Thursday | {(me - cd).days} day sooner, or {(late - cd).days} if the office misses Friday's "
                  f"cut-off. The S1 frame's brackets and gussets: bench work over the break |")
    if xom:
        me_usd = sum(float(c["usd"]) for c in xom)
        cd_usd = sum(float(c["usd_on_card"] or c["usd"]) for c in xom)
        a = sorted(D.fromisoformat(c["arrives"]) for c in xom)
        b = sorted(D.fromisoformat(c["arrives_on_card"]) for c in xom)
        same = abs(me_usd - cd_usd) < 1
        md.append(f"| **Xometry CNC** (quote Q45-2968-7519, Dec 17) | {', '.join(c['pid'] for c in xom)} | "
                  f"{money(me_usd) if same else round500(cd_usd) + '-' + round500(me_usd)} | the cheapest tiers still "
                  f"in time: {money(me_usd)}, in hand {O.span(a[0], a[-1])} | the cheapest tiers in time: {money(cd_usd)}, "
                  f"in hand {O.span(b[0], b[-1])} | "
                  + ("A day sooner, at the same price: each piece's cheapest tier (economy, made outside the US; customs "
                     "not counted) is in time either way. The quote is in Sterling's Xometry account with every callout "
                     "set; set MK-05's quantity to 10 before checkout (the quote ended at 1) |" if same else
                     f"About ${me_usd - cd_usd:,.0f} less, on slower tiers that still make the need dates |"))
    md.append("| **101 CTB's stock and tooling** (only if TJ opens it on Mon Dec 21) | MK-06a's 304 tube, MK-10a's 6061 "
              "tube, and the tools [break-plan.md](break-plan.md#101-ctb-on-mon-dec-21-if-the-favor-session-happens) "
              "lists | the tubes are under $100 at McMaster | placed Friday: McMaster delivers Mon Dec 21 at the "
              "earliest, after a 7:30 am start | in hand Fri Dec 18, if each tube's page says 'Delivers tomorrow' (neither was read) | The session "
              "can only happen with the card. Without it, skip the session: it moves no date |")
    for c in card_rows(rows):
        if c["already"]:
            continue
        # only the steps the break's bench days do, where a part's arrival sets the date (later steps wait on the
        # shop, the box or the approvals)
        mvs = [m for m in c["moves"] if m[0] in BENCH_STEPS]
        if not mvs or c["saved"] <= 0:
            continue
        mv = "; ".join(f"the {m[0]} step's parts in {fmt(m[2])}, not {fmt(m[1])}" for m in mvs)
        ids_txt, usd_txt = ', '.join(c['ids']), money(c['usd'])
        if c["vendor"] == "AutomationDirect":   # its lines sit in several rows: C6, C6b, and H2, H2b and H5's SOLOs
            ad = [x for r in rows if r["group"] in ("now", "soon") for x in r["lines"]
                  if x["vendor"].startswith("AutomationDirect")]
            solo = next(float(x["unit_usd"]) for x in ad if x["vendor"] == "AutomationDirect" and "SL4848" in x["part_number"])
            usd = sum(float(x["line_usd"] or 0) for x in ad if x["vendor"] == "AutomationDirect") + solo * sum(
                1 for x in ad if x["vendor"] != "AutomationDirect" and "SL4848" in x["part_number"])
            ids_txt, usd_txt = "C6's rail parts, C6b's rail, and the SOLO controllers of H2, H2b and H5", f"about {round500(usd)}"
        md.append(f"| {esc(c['vendor'])} (the whole Thursday order) | {ids_txt} | {usd_txt} | "
                  f"its slowest row on the path in hand {fmt(c['me'])} | {fmt(c['card'])} | "
                  f"{c['saved']} day{'s' if c['saved'] > 1 else ''} sooner: {mv}"
                  f"{'' if c['under'] else '; over the $3,500 limit'} |")
    one = [r for r in rows if r["group"] != "dropped" and r["via"] == "Sterling's card"]
    md.append(f"| **The used one-offs and L9** (one seller each) | {', '.join(r['id'] for r in one)} | "
              f"{money(sum(r['price'] for r in one))} in all; each under $3,500 | ME Orders can buy from OCO's own store "
              f"(L1), a day later; for eBay, 'special purchasing requirements will apply' | on the card Thursday | "
              f"Holds each one-off a day sooner (each can sell), with no eBay paperwork in the office's queue. L9 is "
              f"decided by Tue Dec 22, when only the card can place it before Jan 4 |")
    md.append("| **Anything approved after Fri Dec 18** (a missed part, L9's fallback, a broken tool) | - | under $3,500 "
              "each | placed Mon Jan 4 at the earliest | placed the day it is approved | About two weeks sooner: over "
              "the break the card is the only way to place a new order |")
    return "\n".join(md)


def write_doc(rows, outside, live, T):
    by = defaultdict(list)
    for r in rows:
        by[r["group"]].append(r)
    tot = {g: sum(r.get("price") or 0 for r in v) for g, v in by.items()}
    oneoff = sum(r["price"] for r in by["now"] if r["id"] in ONE_OFFS)
    late = [r for r in rows if r["group"] in ("now", "soon") and r["after_break"] and not r["assumed"]]
    late_assumed = [r for r in rows if r["group"] in ("now", "soon") and r["after_break"] and r["assumed"]]
    out_break = sum(o["usd"] for o in outside if not o["wait"])
    out_wait = sum(o["usd"] for o in outside if o["wait"])
    tight = defaultdict(list)
    for r in rows:
        if r["group"] in ("now", "soon") and r["late"] and not r["after_break"]:
            tight[r["state"]].append(r)
    tight_lines = "\n".join(
        f"  - {st} ({fmt(NEED_BY[st])}): " + ", ".join(
            f"{r['id']} ({fmt(r['arrive_if_dec17'])}"
            + (f"; the {FIRST_USE_STEP.get(r['id'], 'assembly')} wants it {fmt(r['need_by'])}"
               if r["need_by"] != NEED_BY[st] else "") + ")"
            for r in sorted(v, key=lambda x: (x["arrive_if_dec17"], x["id"])))
        for st, v in sorted(tight.items(), key=lambda kv: STATES.index(kv[0])))
    soon_dates = defaultdict(list)
    for r in by["soon"]:
        soon_dates[r["order_by"]].append(r["id"])
    soon_lines = "\n".join(f"  - **{fmt(d)}:** {', '.join(v)}" for d, v in sorted(soon_dates.items()))
    late_lines = "\n".join(f"  - **{r['id']}** ({LATE_NAME.get(r['id'], esc(r['item'][:50]))}): in hand about "
                           f"{fmt(r['arrive_if_dec17'])} at the high end of the lead, against {r['state']}'s "
                           f"{fmt(r['need_by'])}. {LATE_NOTE.get(r['id'], '')}".rstrip() for r in late)
    if late_assumed:
        late_lines += (f"\n  - Rows whose pages showed no lead time, or that have no part chosen yet "
                       f"({', '.join(r['id'] for r in late_assumed)}), are assumed at 3-10 business days, so in hand "
                       f"{fmt(max(r['in_hi'] for r in late_assumed))} at worst. Choose the parts on Thursday and the "
                       f"dates firm up.")
    utc = sorted(x["read_utc"][11:16] for v in live.values() for x in v if x["read_utc"].startswith("2026-12-16"))
    t0, t1 = utc[0], utc[-1]
    is17 = lambda x: x["read_utc"].startswith("2026-12-17") and x["read_utc"] < "2026-12-17T03"   # 00:56-02:07 UTC
    # the Pi re-read, 03:14-03:33 UTC; #495's supply reads followed (03:46-04:48 UTC, their own file), and Dec 18's
    # reads are apart from both
    isPi = lambda x: "2026-12-17T03" <= x["read_utc"] < "2026-12-17T03:40"
    is495 = lambda x: "2026-12-17T03:40" <= x["read_utc"] < "2026-12-18"
    re495 = sorted(x["read_utc"][11:16] for v in live.values() for x in v if is495(x))
    re495_ids = sorted({x["id"] for v in live.values() for x in v if is495(x)})
    re17 = sorted(x["read_utc"][11:16] for v in live.values() for x in v if is17(x))
    re17_ids = {x["id"] for v in live.values() for x in v if is17(x)}
    rePi = sorted(x["read_utc"][11:16] for v in live.values() for x in v if isPi(x))
    rePi_ids = sorted({x["id"] for v in live.values() for x in v if isPi(x)}, key=lambda i: (ONE_OFFS.index(i) if i in ONE_OFFS else 9, i))
    mt17 = lambda t: f"{(int(t[:2]) + 24 - 7) % 24 - 12}:{t[3:]}"   # UTC 19:00-06:59 to Mountain (pm)
    mt = lambda t: f"{int(t[:2]) - 7 - 12}:{t[3:]}"   # UTC to Mountain (pm), for 19:00-23:59 UTC
    partial = [r["id"] for r in rows if any(x["role"] == "rest" for x in r.get("lines", []))]
    cnc = cnc_rows()
    cnc_scs = [c for c in cnc if c["recommendation"] == "SendCutSend now"]
    cnc_xom = [c for c in cnc if c["recommendation"] == "Xometry now"]
    cnc_keep = [c for c in cnc if c["recommendation"] == "make in January"]
    def span(cs):
        ds = sorted(dt.date.fromisoformat(c["arrives"]) for c in cs if c["arrives"])
        if not ds:
            return "-"
        a, b = ds[0], ds[-1]
        return (f"{a:%b %-d}" if a == b else f"{a:%b %-d}-{b:%-d}" if a.month == b.month
                else f"{a:%b %-d} - {b:%b %-d}")
    cnc_line = (f"- **CNC pieces bought outside, since the shops are closed Dec 18 - Jan 5** (section 5b):\n"
                f"  - {', '.join(c['pid'] for c in cnc_scs)} from SendCutSend "
                f"({money(sum(float(c['usd']) for c in cnc_scs))}): in hand {span(cnc_scs)} if the office places it by "
                f"12:00 PM PT (1 pm Mountain) Friday, or Tue Dec 22 on the card by 1 pm Mountain Thursday.\n"
                f"  - {', '.join(c['pid'] for c in cnc_xom)} from Xometry, quote Q45-2968-7519 (Dec 17): "
                f"about {round500(sum(float(c['usd']) for c in cnc_xom))} on the cheapest tier, economy (made outside the US), "
                f"in hand about {span(cnc_xom)} through the office or a day sooner on the card, at the same price. Set "
                f"MK-05's quantity to 10 on the quote before checkout.\n"
                f"  - The shop keeps {', '.join(c['pid'] for c in cnc_keep)} for January.") if cnc else ""
    unread = [r["id"] for r in rows if r["group"] != "dropped" and (
        not r["lines"] or all(x["status"].lower().startswith("not read") for x in r["lines"]))]
    byid = {r["id"]: r for r in rows}
    zab = byid["M1d"]
    zab_usd = sum(float(x["line_usd"] or 0) for i in ("M1d", "M2", "C5") for x in byid[i]["lines"]
                  if x["vendor"] == "Zaber" and x["counts"] == "1")   # the requisition: the stages and their 48 V supply
    l1, e4 = byid["L1"], byid["E4"]
    w12, w24 = O.when("ME Orders", 1, 2), O.when("ME Orders", 2, 4)
    me_rows = [r for r in rows if r["group"] in ("now", "soon") and r["via"] == "ME Orders"]
    po_rows = [r for r in rows if r["group"] in ("now", "soon") and r["via"] == "quote or PO"]
    po_wait = [r for r in rows if r["group"] == "wait" and r["via"] == "quote or PO"]
    later = sorted({r["order_by"] for r in by["soon"] if r["order_by"] > FIRST_ORDER_DAY})
    md = f"""# Order list for the winter break: order now, order soon, wait

Issue 455, from Sterling's follow-ups of 2026-12-16 and his comment of 2026-12-17 00:22 UTC, which adds BYU's own
ordering lag to every date. The rows were read live on Wed Dec 16, 2026, between {t0} and {t1} UTC ({mt(t0)}-{mt(t1)} pm
Mountain), through a lab Pi on BYU's network, and each read was checked by hand against the page. Some rows were read
only in part; section 9 lists them. The critical-path pages that could be read without the Pi were read again at
{re17[0]}-{re17[-1]} UTC on Dec 17 ({mt17(re17[0])}-{mt17(re17[-1])} pm Mountain on Wed Dec 16): {len(re17)} lines of
{len(re17_ids)} rows. No lead time read on Dec 16 changed, but C3's opto input board, read for the first time, ships in
6-10 days (section 9). The rows that blocked the runner then were read through the lab Pi at {rePi[0]}-{rePi[-1]} UTC
({mt17(rePi[0])}-{mt17(rePi[-1])} pm Mountain on Wed Dec 16): {len(rePi)} lines of {', '.join(rePi_ids)}. **Every first
choice is still listed, at Dec 16's price and delivery**; McMaster refused the Pi, so its Dec 16 reads stand (section 9).
Issue 495's supply rows were read after that, at {re495[0]}-{re495[-1]} UTC: {len(re495)} lines of {', '.join(re495_ids)}
([`out/live-reads-2026-12-17-supply.csv`](out/live-reads-2026-12-17-supply.csv)).
**Nothing has been ordered. ME Orders and approvals are Sterling's.** The tables give each page's own price; the prose
rounds anything over $1,000 to the nearest $500.

- Files: [`out/order-now.csv`](out/order-now.csv) has one line per `parts.csv` row, with its route, approve-by,
  placement and in-hand dates. [`out/live-reads-2026-12-16.csv`](out/live-reads-2026-12-16.csv) has every page read,
  with the quote, price, lead time and read time, and
  [`out/live-reads-2026-12-17.csv`](out/live-reads-2026-12-17.csv) the critical-path lines read again on Dec 17, and
  [`out/live-reads-2026-12-17-pi.csv`](out/live-reads-2026-12-17-pi.csv) the one-offs, B1 and C1 read through the Pi.
  [`order_list.py`](order_list.py) writes the order CSV and this file;
  [`byu_orders.py`](byu_orders.py) holds the ordering lag.
- The need dates come from the break schedule, [`break-plan.md`](break-plan.md).
- **How to read the dates:**
  - "via" is the route: ME Orders, a quote or PO, or Sterling's card.
  - "Placed" is the day the ME office places the order. The vendor's clock starts then, not at approval.
  - "bd" means business days from that day to delivery at BYU.
  - "In hand" is at 350 EB, for an approval on Thu Dec 17, from the low to the high end of the vendor's lead. The date
    in brackets is the in-hand date if 350 EB takes in no packages from Dec 19 to Jan 3.
  - "Approve by" is the last day Sterling can approve the row and still have it by the day the schedule first needs it.

## Short answer

- **BYU's ordering lag moves every date** ([`byu_orders.py`](byu_orders.py), section 9).
  - Sterling approves on Thu Dec 17, and the ME office places most orders on Fri Dec 18. The vendor's clock starts
    then.
  - In-stock orders from US vendors are in hand {O.span(w12['lo'], w24['hi'])}, if 350 EB takes in packages over the
    break. If it doesn't, they are in hand on Mon Jan 4.
  - Anything approved after Fri Dec 18 may not be placed until Mon Jan 4, when the office also has the break's queue.
    **So approve every row in sections 1 and 2 on Thursday**, including those whose approve-by date is later.
- **Thursday morning, in this order** (section 0):
  1. Send the ME office one line about its break staffing and Thursday's and Friday's order cut-off.
  2. Start the slowest orders to place: the quotes, requisitions and POs. The Zaber requisition (M1d, M2 and C5's 48 V
     supply, about {round500(zab_usd)}) reaches Zaber about {fmt(zab['placed'])} ({fmt(zab['placed_best'])} at best). The stages
     are then in hand about {O.span(zab['in_lo'], zab['in_hi'])}, after FT-1's Jan 11, so FT-1 waits for them.
  3. Use the card where it helps (section 0a):
     - SendCutSend's CNC pieces, by 1 pm Mountain;
     - the used one-offs;
     - 101 CTB's stock, only if that session happens.

     Xometry's six pieces don't need the card any more: the Dec 17 re-quote (Q45-2968-7519) has each one's cheapest
     tier in time through the office too, at the same price (section 0a).
  4. Approve everything else through ME Orders: {len(me_rows)} rows, about {round500(sum(r['price'] for r in me_rows))}.
- **What moved since the Dec 16 list,** which counted each lead time from approval:
  - **In-stock US orders:** in hand Mon Dec 21 to Mon Dec 28, where the Dec 16 list had Fri Dec 18 to Wed Dec 23.
  - **SendCutSend's CNC pieces:** in hand Wed Dec 23 through ME Orders (Mon Dec 28 if the office misses Friday's
    cut-off), or Tue Dec 22 on the card.
  - **The 80/20 lengths:** in hand {O.span(e4['in_lo'], e4['in_hi'])}.
  - **The laser (L1):** in hand {O.span(l1['in_lo'], l1['in_hi'])}. It is 100 lb on LTL freight, so it goes to BYU's
    freight dock at the ELLB (2350 N Freedom Blvd) first.
  - **The Zaber stages:** in hand about {O.span(zab['in_lo'], zab['in_hi'])}, or about {fmt(zab['in_slow'])} if the
    requisition takes 3 weeks to reach Zaber.
  - **Approve-by dates:** the dates after Thursday ({', '.join(fmt(d) for d in later) or 'none'}) assume the office
    places orders again from Jan 4. Approving on Thursday costs nothing and removes that risk.
- **Order now: {len(by['now'])} rows, about {round500(tot['now'])}.**
  - The five used one-offs (L1, L3, L4, L5b, G5), about {round500(oneoff)} in all. All five were still listed on Dec 16. None could be
    read again on Dec 17 without the Pi, so check each one is still for sale as you pay.
    The execution plan (section 1.4) also buys a backup of each on day 0, which costs about $5,500 more (section 1a).
  - The eight rows flagged on Dec 11-13 (MON1, L9, S19, G1b, L8b, M1d, M2, S17).
  - Ten rows the Dec 16 reads added: C5, E1, H2, H2b, H5, M1e, MON2, G10b, S1 and MON4 (section 1 says why).
- **Order soon: {len(by['soon'])} rows, about {round500(tot['soon'])},** each by the date in section 2:
{soon_lines}
- **Wait: {len(by['wait'])} rows, about {round500(tot['wait'])},** each on one decision (section 3). The biggest
  decisions are Facilities' answers on the chilled-water tie-in (L10w, about $3,500 of parts) and the T3 bed. When
  they're made after Fri Dec 18, the card is the only way to place them before Jan 4.
- **Dropped:** L10, the chiller. The laser is cooled from the building's chilled water, so L10w replaces it.
- **Outside-cut pieces:** {money(out_break)} at OSH Cut and SendCutSend for the S1-to-FT-1 pieces, approved Dec 17
  (section 5). Another {money(out_wait)} waits on the feed-piston study (issue 422), MON5 and the T3 bed.
{cnc_line}
- **Can't be in hand by Wed Jan 6, even if approved on Dec 17:**
{late_lines}
  - The 80/20 cut lengths, and the brackets that ship with them, are the slowest of S1's parts. Order them cut only,
    and tap the ends by hand at the bench (no shop until Jan 6). The schedule assembles the bench and frame as the
    parts land.
  - L8b's window (#29-606) and L9's dump (EKSMA): neither page gives a date. Ask both, or buy the in-stock
    alternatives in section 1a.
- **In hand by Jan 6, but after the date the schedule first wants them** (marked late in sections 1 and 2; dates are
  the high end of the lead):
{tight_lines}
- **Paying:**
  - A BYU P-card covers up to $3,500 per transaction. The laser fits on one at about $2,000, plus $300-600 of freight.
  - The Zaber order is about {round500(zab_usd)}, over that limit, and BYU Purchasing says a request to raise the limit "will not
    be approved". So it is a requisition (a Workday PO), and over the break that makes the stages the slowest part of
    FT-1: start it on Thursday. It is also past the $5,000 at which Purchasing recommends competitive bids, and Zaber
    may need setting up as a vendor; ask the office about both.
  - Don't split one purchase to fit under the limit: "Do not split a single purchase into multiple transactions to
    bypass spending limits" (BYU Purchasing).
  - eBay (L3, L4, L5b, G5): through ME Orders, "special purchasing requirements will apply" to eBay or a private
    seller (BYU engineering's Capstone office). No BYU rule found bars eBay on the card; ask the office which it
    prefers.

## 0. Thursday morning, Dec 17: in this order

1. **First, send the ME office one line:**

   > {ME_OFFICE_LINE}

   Until it answers, this list assumes the office places orders on Dec 17-18 and again from Jan 4, and that 350 EB
   takes in packages on Dec 21-23 and Dec 28-30. The bracketed dates in the tables are the in-hand dates if it
   doesn't.
2. **Start the slowest to place: quotes, requisitions and POs.** Each takes 1-3 weeks (5-15 office days) before the
   vendor has the order, and longer over the break. The office's last PO, sent Dec 8, was still going back and forth on
   Dec 16.

{T['po']}

   For the Zaber stages, request Zaber's quote online first thing (the "Buy / Quote" button on each stage's page).
   A requisition needs a written quote anyway, and Zaber's holiday banner says it "will continue to provide accurate
   lead times on RFQs and order confirmations". Zaber is closed Dec 25, Dec 28 and Jan 1, with limited service from
   Dec 24 to Jan 1.

3. **Use Sterling's card where it changes something** (section 0a). The card is the only route that skips the
   office's queue, and it has the same $3,500 per-transaction limit.
4. **Everything else goes through ME Orders today: {len(me_rows)} rows, about {round500(sum(r['price'] for r in me_rows))}.**
   That is sections 1 and 2, less the quotes above and the card rows in 0a. The office places them Friday (Thursday at
   best).

### 0a. Card candidates

These are the orders on the path to first tracks, compared both ways. In-stock orders through ME Orders come a day
later than on the card, or 3-5 days later across the Christmas weekend. That moves no assembly step much, because the
steps wait for the 80/20, the box or the approvals. The card counts where a cut-off, a one-off, scarce stock or the
office's closure is involved.

{card_section(rows)}

Each row is one vendor's whole order, so nothing is split to fit the limit.

<details><summary>Every critical-path row, through ME Orders and on the card (the high end of each lead)</summary>

{card_by_row(rows)}

A row on the card is in hand sooner, but its assembly step moves only when the step's last part does. The table above
gives the steps that move.

</details>

**Stock that is running out.** AutomationDirect had 4 SOLO SL4848-VR-D temperature controllers on Dec 16 and 3 on
Dec 17, and H2, H2b and H5 need all 3. On the card on Thursday, AutomationDirect's whole order (about $1,000: C6's and
C6b's rail parts and the three controllers) is held a day sooner than the office can place it.

## 1. Order now (Thu Dec 17)

Sorted by route: quotes and POs first, then the card, then ME Orders. "Late" means the high end of the lead lands after
the date the schedule first needs the part.

{T['now']}

### 1a. The used one-offs: fallbacks, and what must match

| one-off | first choice (today) | next-best fallback (today) | after that |
|---|---|---|---|
| L1 laser | OCO M6860, $2,099.99, 1 in stock, LTL from El Paso | Houston YLR-200-SM-EOS (eBay 257041174571), $2,450 + freight, a single unit, manufacturer-refurbished, 200 W | Laser Resale YLR-500-AC-Y11, $14,000 (air-cooled); a new IPG is 10-12 weeks. OCO's M6861 ($1,299.99) has a cut fiber |
| L3 scan head | eBay 358291508540, $1,286.29 + $53.73, a single unit, Dec 18-22 | eBay 403846449609, $1,200, free delivery "before Christmas" (Dec 16; eBay refused every read on Dec 17) | eBay 178238338055, $1,571.87 + $71.49, "4 available", Dec 18-21; its 15% sale ends about Sun Dec 20 |
| L4 f-theta lens | eBay 298724791756, $539.99, Dec 19-23, 30-day warranty | eBay 267580930595 (the same LINOS lens), $299.99, "LAST ONE" (Dec 16; not readable on Dec 17) | Edmund #15-182 (new, M85 x 1, f = 254 mm), $856.95, "CLEARANCE 2 In Stock"; Digi-Key's new LINOS, $1,821.92, last-time buy Dec 23, due Jan 13 |
| L5b RTC4 card | eBay 366737163447, now $340, Dec 21-29 | eBay 157071393653, RTC4 V1.1, $605.50, "More than 10 available"; check PCIe before buying (Dec 16; not readable on Dec 17) | eBay 358030746607, RTC5 PCIe, $1,499.99 + $20.56, "Last one"; needs SCANLAB's XY2-100 converter (quote) |
| G5 trace O2 analyzer | eBay 327057111430, $650 + $27.65, "LAST ITEM AVAILABLE", by Dec 26 | eBay 267812014705, Teledyne 3190, $779, "Last one", Dec 21-29 (Dec 16; not readable on Dec 17) | OCO's Teledyne 316RAI20-2, $2,637.45, "1 in stock" (read through the Pi on Dec 17); a new Series 3000, $5,620 |

All five first choices were read again through the lab Pi at 03:14-03:22 UTC on Dec 17 (8:14-8:22 pm Mountain on Dec 16)
and are still listed at Dec 16's prices and delivery dates. None has sold, so no fallback moves up. L3's listing no
longer says "LAST ONE", but it shows no quantity, so it is a single unit. A cell marked "Dec 16" couldn't be read again.

**What must match:**

- **The scan chain: L3, L5b, L7, L6 and C1.**
  - The hurrySCAN 25 (L3) takes XY2-100 commands. The RTC4 PCIe (L5b) drives XY2-100 natively, over L7's DB-25 cable.
  - The head runs on L6's ±15 V.
  - The card needs a Windows PC with a free PCIe slot (C1).
  - The RTC5 fallback has an SL2-100 head port, so it needs SCANLAB's XY2-100 converter. The RTC4 V1.1 fallback may be a
    PCI card, which needs a PCI slot.
  - Buy the head and the card together, and test them as a pair inside both return windows.
- **The lens and the head: L4 and L3.**
  - L4 screws onto the head's M85 x 1 thread, and its f = 254 mm sets the field and the spot.
  - Every fallback listed (the second LINOS, Edmund #15-182 and Thorlabs FTH254-1064) is M85 x 1, f = 254 mm, 1064 nm.
  - Measure the head's own objective with the guide laser first: if it is near 254 mm, the lens is the spare.
- **The laser and its services: L1, L10w and the circuit.**
  - M6860's photos show a collimator on the fiber, and IPG ships its single-mode lasers up to 400 W with a 5 mm one
    fixed to the fiber. The 25 mm head takes that beam. Read the label on arrival.
  - The 200 W backup must come with its own collimator; otherwise IPG's D25 is quote-only, 2-6 weeks.
  - L1 is water-cooled, so it needs the L10w loop, and it needs a 200-240 V circuit. Both are Facilities' work.
  - OCO's 30-day guarantee runs from delivery. If the laser arrives about {O.span(l1['in_lo'], l1['in_hi'])}, it has to
    be fired by about {O.span(l1['in_lo'] + dt.timedelta(days=30), l1['in_hi'] + dt.timedelta(days=30))}.
- **The O2 analyzer and its pump: G5 and G8.** The PMP-24 (G8) is an Alpha Omega accessory for the Series 3000 (G5).
  With the Teledyne fallback, G8 doesn't apply.

The execution plan (section 1.4) buys the backup of each single point of failure on day 0, since calendar time is the
constraint:

| one-off | backup | price |
|---|---|---|
| L1 | YLR-200-SM-EOS | $2,450 |
| L3 | second head | $1,200 |
| L4 | second lens | $299.99 |
| L5b | second card, once confirmed PCIe | $605.50 |
| G5 | Teledyne 3190 | $779 |

At today's prices that adds about $5,500.

The other rows' fallbacks and alternatives read today:

{T['alts']}

## 2. Order soon

Sorted by approve-by date, then route. "Late" means the high end of the lead lands after the schedule first needs the
part. Approve them all on Thursday: an approval after Fri Dec 18 may not be placed until Mon Jan 4.

{T['soon']}

## 3. Wait: each row hangs on one decision

{T['wait']}

The 208/240 V circuit for the laser is still open with Facilities. It isn't an order, but it gates L1's first emission
inside its 30-day guarantee.

## 4. Dropped

- **L10, the recirculating chiller.** The laser is cooled from the building's chilled water (Sterling, 2026-12-16).
  The L10w loop (`cooling/parts-loop.csv`) replaces it and waits on Facilities (section 3).

## 5. Outside-cut pieces

These are the pieces the shop plan (PR 466's recommended mix) sends out. Prices are the standard-lead quotes in
`../../pareto/byu-built/make_buy.csv`. Approve them with the S1 parts on Dec 17; the office places them Friday, and
the shops' clocks start then. OSH Cut is in Spanish Fork, and its will-call pickup saves the shipping days and skips
350 EB. Xometry's holiday dates for CNC and sheet metal (order by 12/9) have passed. Even so, on the Dec 17 re-quote
(section 5b) its standard tier still has the six CNC pieces in by Dec 28, for about $2,500; the plan takes economy,
in by Jan 4.

{T['outside']}

## 5b. CNC pieces bought outside (follow-up of Dec 16: no shop access Dec 18 - Jan 5)

Josh heard on Dec 16 that neither 101 CTB nor 117 EB will have staff over the break, so the CNC pieces on the path to
FT-1 can't be made before Wed Jan 6. [`cnc_compare.py`](cnc_compare.py) weighs each one three ways
([`out/cnc-compare.md`](out/cnc-compare.md)): SendCutSend CNC ordered now (today's price and date, read live with no
login: [`out/sendcutsend-cnc-2026-12-16.csv`](out/sendcutsend-cnc-2026-12-16.csv)); Xometry ordered now; or made in
117 EB from Jan 6. SendCutSend machines 6061-T6 only, from the model, to ±.005″ overall, and doesn't tap unless asked: it
suits the pieces with no tighter callout.

The six pieces Xometry makes were quoted again at 01:46-01:54 UTC on Dec 17, through the lab's Pi rig, as one quote
(Q45-2968-7519) with each piece's drawing and callouts
([`out/xometry-requote-2026-12-17.csv`](out/xometry-requote-2026-12-17.csv), from
[`../fab/out/xometry/results/10-dec17-requote.json`](../fab/out/xometry/results/10-dec17-requote.json)). For an order
placed Dec 17, Xometry's own estimate is Jan 4 for its economy and domestic economy tiers and Dec 28 for standard. The
table takes those dates, a working day later for the office's Friday order. The cheapest tier, economy, is in time
either way: about $1,500 for all six. It is made outside the US, so allow for customs; US-made domestic economy is
about $2,000 with the same date. The quote is in Sterling's Xometry account with every callout set, and nothing was
ordered. Set MK-05's quantity to 10 before checkout: the quote ended at 1, though its prices at 10 were read. Xometry
showed every price as 30-43 % off a list price ("Save $82.04" on MK-02a's economy). No promo code was entered, so
check the total at checkout. The other pieces keep their Dec 11 quotes.

{cnc_table(cnc)}

## 6. Stock for the pieces made in the shop

Approve this on Dec 17. The part numbers are Speedy Metals' cut-to-length bars, as `bom-full`'s stock rows have them
and the $35,000 cap counts them; McMaster's, read in the last column, are the fallback and cost more (issue 495,
[`../supply/README.md`](../supply/README.md) §6-7). It is needed by Wed Jan 6, when 117 EB opens. Speedy's lead wasn't
read: check it at checkout, and order McMaster's number for any size that can't make Jan 6. From McMaster, an order the
office places Friday is in hand Mon Dec 21 - Tue Dec 22 (Mon Jan 4 if 350 EB is closed). If 101 CTB's Dec 21 session
happens, MK-06a's 304 tube and MK-10a's 6061 tube must be in hand on Fri Dec 18, and only McMaster on Sterling's card on
Thursday can get them there. Neither tube's delivery date was read, so check that the page says "Delivers tomorrow"
before paying. The pieces now bought outside (section 5b) and those printed on the lab's H2D need no stock. Every
McMaster page that was read on Dec 16 said "Delivers tomorrow". Under the cap, the camera's and the lights' port blocks
(MK-19b, MK-21a) are made later, with the camera and the lights (`../lean/README.md`), so p-2464 waits and p-2467 is
cut 3 in. long now, for MK-29a's sleeve ([`../budget-35k/decisions.csv`](../budget-35k/decisions.csv)).

{T['stock']}

## 7. Gauges for the shop's checks

From `../../tooling-bom.csv`. The thread gauges are needed from the first holes tapped in the shop (117 EB, from
Jan 6), and the bore gauge for MK-03 (FT-0). The first tapped holes of all are MK-09g's three M5 holes, tapped by hand
at the bench on Wed Dec 23. The M5 gauge (K7, McMaster 23585A119, $144.43) is set to 0 in `tooling-bom.csv`, so check
those holes with an M5 screw, or add K7 to the order.

{T['gauges']}

## 8. Holiday closures and shipping cut-offs

The days that are both BYU workdays and carrier delivery days are Dec 17-18, Dec 21-23, Dec 28-30 and Jan 4-6.

{HOLIDAY_TABLE}

## 8b. Receiving and storage (issue 495)

Where each delivery goes and where it waits, from [`../supply/README.md`](../supply/README.md) §8-9 (BYU's receiving
rules: `byu_orders.py`). The receiving procedure itself (packing slips, counts, damage checks, the log) is the
written-procedures run's.

| what | ship to | then store it |
|---|---|---|
| parcels: most rows | Department of Mechanical Engineering, 350 Engineering Building (350 EB), Brigham Young University, Provo, UT 84602; "Attn:" whoever placed the order, and "for CB 154, desktop LPBF". Carriers deliver through BYU Mail Services (closed Dec 24-25 and Dec 31 - Jan 1) | CB 154: optics boxed, with desiccant, away from the powder; electronics in their antistatic bags; fasteners in labeled bags; the used one-offs (L1, L3, L4, L5b, G5) boxed until their 30-day checks pass |
| freight over 70 lb, and LTL: the laser (L1) and the bench (B1) | the ELLB freight dock, 2350 N. Freedom Blvd, Provo, with the same attention line | CB 154 |
| argon (G2) | the gas supplier delivers to CB 154 on the lab's account. FT-1's one cylinder is a third in CB 154, beside the atomizer's two, pending EHS (Sterling, Dec 17); the second (G2b) is `later` | upright on S22's wall bracket, strapped twice, capped whenever no regulator is on, tagged FULL, IN USE or EMPTY |
| build powder (P2): a hazmat parcel, UN 1309 or UN 1396 as its SDS says | ask EHS first: through Mail Services to 350 EB, or straight to CB 154 | sealed, in the atomizer's powder storage in CB 154 (S21's own cabinet is bought only if EHS asks for one); opened only under argon in the glove bag, bonded to ground; reused powder in S21's steel cans, one lot a can; each opening logged in [`../supply/powder-lot-record.md`](../supply/powder-lot-record.md) |
| metal stock, Macor and the gauges | parcels, as above | 117 EB's stock rack, tagged with the piece ids (section 6) |

Ask EHS, with the day-0 questions: where 22 lb of aluminum powder may be kept (NFPA 660's notice and written plan from
5 lb), whether a hazmat parcel may come through Mail Services, and whether FT-1's cylinder may be CB 154's third.

## 9. Method and caveats

- **How the pages were read.**
  - Through a lab Pi on BYU's network: headed Chrome on the runner, its traffic sent through the Pi, and the page text
    read over DevTools. No account was signed in anywhere, and nothing was bought.
  - The passes until 22:37 UTC typed each URL into the address bar. On McMaster pages that were still loading, the
    address bar sometimes didn't take the keystrokes, and the typed URL went into the page's quantity box instead.
    That put items on McMaster's anonymous order pad 11 times (G1, G4, G10c twice, S1, S5, K2, K5, K8, K12 and a
    stock tube). No account was signed in and checkout was never opened, so nothing was ordered. The reader was
    stopped, McMaster's site data was cleared, and the last two passes (22:38-22:41 and 23:00-23:05 UTC) loaded pages
    over DevTools only, with no typing and no clicks.
  - Mouser's page showed a bot check ("Access to this page has been denied") and Digi-Key showed one once ("Just a
    moment..."). Neither was retried. MKS Ophir's page failed through the Pi ("Privacy error").
- **Read again at {re17[0]}-{re17[-1]} UTC on Dec 17 ({mt17(re17[0])}-{mt17(re17[-1])} pm Mountain on Dec 16)**
  ([`out/live-reads-2026-12-17.csv`](out/live-reads-2026-12-17.csv)): the critical-path pages that could be read
  without the Pi. The repo keeps the Pi's browser for Onshape and Xometry, and the
  "through the Pi where blocked" of Dec 16 was for that day's reads. The Digi-Key pages, which refuse a plain request
  from the runner, were read through a page fetcher. Each line replaces its Dec 16 line in the tables.
  - **No lead time read on Dec 16 changed.** Zaber still says 1-5 days, with its holiday banner, and 80/20's processing
    times are the same. AutomationDirect still has C6's rail parts and C6b's rail in stock. Digi-Key still has S1's
    relay, S5's and S6's switches, L6's supply, L7's two hoods, C2's 5 V supply, C5's 24 V supply and the solid-state
    relay of H2, H2b and H5 (Crydom D1D20, "In-Stock: 1,265"), and PATLITE's tower light (S1) still ships in about 15
    days. EKSMA's dump (L9) is still out of stock and Edmund's #29-606 (L8b) still says "Contact Us". Edmund's in-stock
    windows are unchanged: #17-561 (17), #22-070 (5) and #29-605 (1). Digilent still has C3's MCC 134, Digi-Key C3's
    Weidmüller modules and the Phoenix relays of C3 and C4 ("In-Stock: 12,183"), LulzBot H1's heater cartridges,
    Unistrut Ohio B5's strut, and 80/20 the brackets and T-nuts of B2, B5 and B9 (their plates are OSH Cut's, quoted Dec
    16).
  - **What changed:**
    - E1's box now reads "Availability: In Stock", still with no ship time, so it stays at the assumed 3-10 business
      days.
    - B7's anchors read "In Stock" and usually ship within 24 business hours.
    - G5's new-unit fallback (Process Insights) is sold out, and SOLO's controller (H2) is down to 3 in stock.
    - The Dec 16 file's links to Edmund's #17-561 and #22-070 were cut short, and its link for S5's D4NS-2CF went to
      the D4DS-K1 page. They are fixed in the Dec 17 file; the D4NS-2CF is still $96.91, "In-Stock: 353".
    - The Dec 16 address for C3's MCC 128 was wrong. Digilent sells it as an option on its MCC 118/128 page: $199.00,
      in stock.
    - C3's 16-channel opto input board (eletechsup 24DIA16), left to `parts.csv`'s estimate on Dec 16, was read for
      the first time: $17.99 with its DIN-rail mount, "1000 in stock", and the store's banner says "Ready Stock to
      Worldwide 6-10 days". Counted as 6-10 working days, C3 is in hand about Dec 30 - Jan 7, not Dec 22-28. No step
      moves: the cabinet wiring (Jan 5) can go ahead without the board, and S2's interlocks need it on Jan 11. C3 is
      now read in full.
  - **Not read again in that pass** (read through the Pi at 03:14-03:33 UTC instead; next bullet). Each was tried
    once from the runner, with a plain request and then a browser, and none was retried:
    - OCO's laser page (L1): HTTP 429, then a "Vercel Security Checkpoint";
    - the eBay listings (L3, L4, L5b, G5): HTTP 403, then eBay's error page;
    - Global Industrial's bench (B1): HTTP 403, then an empty page;
    - McMaster: its stock and delivery text needs the page's scripts, and the browser got "To continue browsing,
      please log in";
    - Dell's PC (C1): its text without scripts gives no delivery date, and shows "Sold Out" and a "technical issue"
      note by the buy buttons, so check it before ordering. The browser got "Access Denied".

    Check each used one-off on Thursday before paying: any of them can sell at any time.
- **Read again through the lab Pi at {rePi[0]}-{rePi[-1]} UTC on Dec 17 ({mt17(rePi[0])}-{mt17(rePi[-1])} pm Mountain on Dec 16)**
  ([`out/live-reads-2026-12-17-pi.csv`](out/live-reads-2026-12-17-pi.csv)), at Sterling's request: the rows that blocked
  the runner. As on Dec 16: headed Chrome on the runner, its traffic through a lab Pi on BYU's network (AS6510), and
  each page loaded over DevTools, with no typing, clicks, sign-in, cart or forms. Each line replaces its earlier one.
  - **Unchanged:**
    - every first choice: OCO's M6860 laser (L1), the hurrySCAN 25 (L3), the LINOS lens (L4), the RTC4 PCIe (L5b),
      the Alpha Omega analyzer (G5), Global Industrial's bench (B1, $769.00, "Ships within 1 Business Day") and Dell's
      PC (C1, $980.00, "Get it free by Friday, Jan 8"), all at Dec 16's prices and dates;
    - the fallbacks that loaded: OCO's M6861 and Laser Resale's YLR-500 (L1), the Houston YLR-200 on eBay (L1),
      Thorlabs' FTH254-1064 (L4, "In Stock Overseas"), and Digi-Key's new LINOS (L4: last-time buy Dec 23, one due
      Jan 13; no price in the page text this time).
  - **What changed:**
    - L3's hurrySCAN and the Houston YLR-200 no longer say "LAST ONE". Neither shows a quantity, so each is a single
      unit, as before.
    - Dell's page, with its scripts, has "Add to Cart" and no "Sold Out". The "Sold Out" in the pass before came from
      the page's text without scripts.
    - The third hurrySCAN (eBay 178238338055) now delivers Dec 18-21, and its 15% sale ends about Sun Dec 20.
    - G5's third fallback, OCO's Teledyne 316RAI20-2, was read for the first time since Dec 12: $2,637.45, "1 in
      stock", unchanged.
  - **Not readable:**
    - McMaster answered "403 - Forbidden: Access is denied" three times in a row at 03:25 UTC, so the reader stopped
      there and didn't retry. The Dec 16 McMaster reads stand.
    - eBay returned its error page ("Something went wrong on our end", HTTP 403) on about half the loads. Five
      fallbacks never loaded, after two to four tries each and one plain page fetch: eBay 403846449609 (L3),
      267580930595 (L4), 157071393653 and 358030746607 (L5b), and the Teledyne 3190, 267812014705 (G5). Their Dec 16
      reads stand. Each matters only if its first choice sells.
    - Global Industrial's first load returned HTTP 403; the second, 13 minutes later, loaded.
- **Every read was checked by hand against the page text.** That check caught four false readings:
  - Thorlabs pages carry a hidden "3-4 weeks" transfer note on every item. LG1 and LSS10N say "Available Today".
  - AutomationDirect's breaker page lists backordered busbars. The breaker itself has "122 Available".
  - Edmund's window page lists an in-stock clamp. The window itself says "CONTACT US".
  - S19's "Sold out" on Dec 12 was the kit's dustpan, not the Class D agent, which is "1-3 business days" today.
- **How lead times are counted** (business days from the day the order is placed to delivery at BYU; BYU receiving days skip
  weekends and Dec 24-25 and Dec 31 - Jan 1):
  - McMaster "Delivers tomorrow" and AutomationDirect's "FREE Delivery Fri, Dec 18": 1-2 bd.
  - In stock at Digi-Key, Thorlabs ("Available Today"), Uline ("SHIPS TODAY"), TRC, L-com or Kele: 2-4 bd.
  - eBay: the page's own delivery window.
  - Zaber: 1-5 days plus customs from Canada and the holiday closures, so 3-10 bd.
  - 80/20: 2-5 processing days for cut-to-length, plus ground shipping, so 5-10 bd. Order the lengths cut only and tap
    the ends by hand at the bench: end taps put an order on the 7-10 day machining schedule.
  - Thorlabs "In Stock Overseas": 17-25 bd.
  - Pages with no stock or lead text: "not shown", and the row is due Dec 17.
- **How BYU's ordering lag is counted** ([`byu_orders.py`](byu_orders.py), from Sterling's comment of Dec 17):
  - **ME Orders:** the office places the order one office day after approval (the same day at best), then the
    vendor's lead runs. Our own orders took about 1-4 business days from approval to in hand when the vendor had
    stock (the argon regulator, the Al rod, the sieves, the filament, the OT-2 camera parts).
  - **Quote or PO:** over $3,500, a vendor not set up, or anything that needs a quote. 5-15 office days before the
    vendor has the order (10 expected, 15 slow), counted only on days the office places orders. The office's last PO,
    sent Dec 8, was still going back and forth on Dec 16. The bracketed "350 EB closed" dates keep the expected 10.
  - **Sterling's card:** placed the day it is approved; the only route that skips the office's queue.
  - **The office's calendar (assumed until it answers):** it places orders on Dec 17-18 and again from Mon Jan 4, and
    350 EB takes in packages on every BYU working day. The bracketed dates assume 350 EB takes in nothing from Dec 19 to
    Jan 3. BYU's holidays: Dec 24-25, Dec 31 - Jan 1, and Mon Jan 18 (Martin Luther King Jr. Day).
  - **Over 70 lb** (L1, B1, G10b, P1): freight goes to BYU's dock at the ELLB (2350 N Freedom Blvd), not to 350 EB:
    two working days more (assumed). Parcels come through BYU Mail Services (open Mon-Fri, closed Dec 24-25 and Dec 31
    - Jan 1).
  - **BYU's rules,** read on Dec 17 (`byu_orders.py` quotes them): the card's $3,500 per-transaction limit can't be
    raised for a purchase; over $3,500 is a Workday PO, with bids recommended from $5,000; Purchasing allows "approximately
    10 days" to source a requisition, and the Capstone office "ten days to two weeks", then shipping.
  - **Made to order** (SendCutSend, OSH Cut, Xometry): the vendor's clock starts when the office places the order.
    SendCutSend's cut-off is 12:00 PM PT (1 pm Mountain), so a Friday placement after that is Monday's batch.
- **Need-by dates are the shop's, not the approvals'.**
  - They are the earliest dates the break plan could use each state's parts: S1 on Mon Dec 28, S2 on Mon Jan 4, FT-0
    on Thu Jan 7 and FT-1 on Mon Jan 11. S1's is kept from the plan before the shops closed, so the frame and bench go
    up as soon as they land. The re-flowed plan puts S1's frame up on Tue Jan 5, so a row marked late against Dec 28
    may still be in time for it.
  - The approvals (the LSO, EHS, and Facilities' circuit and tie-in) will likely set later dates for the laser work.
  - Ordering to the shop's dates keeps parts from being what holds the build up.
- **Rows read only in part ({len(partial)}):** {", ".join(partial)}. The part not read is priced at `parts.csv`'s
  estimate, marked "(est.)", and has no lead time, so these rows are due Dec 17.
- **Rows not read at all ({len(unread)}):** {", ".join(unread) or "none"}. Most have no part chosen yet (B3, B4 and
  M4 are McMaster hardware or stock, which delivers in a day or two). G2 and G2b are calls to the gas supplier, F1e
  is a wire-EDM quote, and M3 waits on the feed-piston decision. Their prices are `parts.csv`'s estimates.
"""
    # Keep the "Under the $35,000 cap" section that budget-35k/budget.py writes (issue 544) when this file is rebuilt.
    path = HERE / "order-now.md"
    if path.exists():
        m = re.search(r"<!-- BEGIN budget-35k -->.*?<!-- END budget-35k -->\n", path.read_text(), re.S)
        if m:
            title, rest = md.split("\n", 1)
            md = title + "\n\n" + m.group(0) + rest
    path.write_text(md)


def main():
    OUT.mkdir(exist_ok=True)
    parts = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}
    live = load_live()
    FIRST_USE.update(first_use())
    rows = build_rows(parts, live)
    outside, stock = outside_rows(), stock_rows()
    if "--json" in sys.argv:   # every row with its lines, for checking (not committed)
        json.dump([{k: (v.isoformat() if isinstance(v, D) else v) for k, v in r.items()} for r in rows],
                  open("/tmp/order-rows.json", "w"), indent=1, default=str)
    with open(OUT / "order-now.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "id", "item", "vendor", "part_number", "url", "qty", "price_today_usd", "price_is_estimate",
                    "stock_and_lead_today", "lead_bd_low", "lead_bd_high", "read_utc", "first_needed_state", "need_by",
                    "approve_by", "in_hand_high", "late_for_need_by", "after_jan6", "why_now", "wait_on",
                    "via", "via_why", "placed", "placed_best_case", "in_hand_low", "in_hand_mid", "in_hand_best_case",
                    "in_hand_if_350eb_closed", "in_hand_mid_if_350eb_closed", "card_in_hand_mid", "card_in_hand_high",
                    "lead_assumed_bd", "over_70_lb"])
        for r in rows:
            if r["group"] == "dropped":
                w.writerow(["dropped", r["id"], r["item"]] + [""] * 6 + [r["why"]] + [""] * 24)
                continue
            ln = r["lines"]
            w.writerow([r["group"], r["id"], r["item"],
                        "; ".join(dict.fromkeys(x["vendor"] for x in ln)) or r["vendor"],
                        "; ".join(x["part_number"] for x in ln) or r["pn"],
                        "; ".join(x["url"] for x in ln if x["url"]) or r["url"], r["qty"], f"{r['price']:.2f}",
                        "yes" if r["price_est"] else "", " / ".join(x["status"] for x in ln),
                        "" if r["lead_lo"] is None else int(r["lead_lo"]),
                        "" if r["lead_hi"] is None else int(r["lead_hi"]),
                        "; ".join(dict.fromkeys(x["read_utc"] for x in ln)), r["state"], r["need_by"].isoformat(),
                        r["order_by"].isoformat(), r["arrive_if_dec17"].isoformat() if r["arrive_if_dec17"] else "",
                        "yes" if r["late"] else "", "yes" if r["after_break"] else "", r["why"], r["wait_on"],
                        r["via"], VIA_WHY.get(r["id"], ""), r["placed"].isoformat(), r["placed_best"].isoformat(),
                        r["in_lo"].isoformat(), r["in_mid"].isoformat(), r["in_best"].isoformat(),
                        r["in_closed"].isoformat(), r["in_closed_mid"].isoformat(), r["card_mid"].isoformat(),
                        r["card_hi"].isoformat(), f"{r['a_lo']}-{r['a_hi']}" if r["assumed"] else "",
                        HEAVY.get(r["id"], "")])
    T = tables(rows, outside, stock, live)
    write_doc(rows, outside, live, T)
    n, tot = defaultdict(int), defaultdict(float)
    for r in rows:
        n[r["group"]] += 1
        tot[r["group"]] += r.get("price") or 0
    print("rows:", dict(n), "totals:", {k: round(v) for k, v in tot.items()})
    print("outside (break):", round(sum(o["usd"] for o in outside if not o["wait"]), 2),
          "waiting:", round(sum(o["usd"] for o in outside if o["wait"]), 2))
    for r in rows:
        if r["group"] != "dropped" and (r["late"] or r["after_break"]):
            print(f"late: {r['id']:5} {r['group']:4} {r['via'][:10]:10} in hand {r['arrive_if_dec17']} need {r['need_by']} "
                  f"after-break={r['after_break']}")
        if r["group"] != "dropped" and not r["lines"]:
            print("no live line:", r["id"])


if __name__ == "__main__":
    main()
