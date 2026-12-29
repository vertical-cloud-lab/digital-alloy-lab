"""Audit 8 (buying, budget, schedule): an independent critical-path model of FT-1 from Dec 28 to first tracks,
first coupons and first tensile bars.

Written for the audit, not derived from shop/jan4_plan.py, jan4_v2.py, break_plan.py or byu_orders.py: it imports
none of them. It takes from the repo only the design's own inputs (which step needs which parts, the person-hours
of each step, each row's vendor lead as the Jan 4 list states it, BYU's holidays) and from Sterling's Dec 26 note
the facts the repo does not have yet (the Wiegmann box, round 6 not ordered, what was not bought, deliveries).

The model is a plain activity network:

- a purchase arrives `lead` working days after the day the office (or a card) places it, plus 2 working days if it
  is freight to the dock; an order is placed on the first ordering day (Mon Jan 4 by default), or later when the
  office cannot place every vendor's order in one day (`orders_per_day`);
- a step starts on the first working day on which every predecessor finished the day before, every part is in hand,
  every gate is open and its shop pieces are done; it takes ceil(person-hours / hours available a day) working days;
- gates (approvals, the scan controller's bench gate, Facilities' circuit) are dated inputs.

It prints the dates, the chain that sets first tracks (the critical path), each input's float, and a table of
what-ifs: each row changes one input and reports how many working days first tracks and first tensile bars move.

    python3 schedule_model.py            # tables on stdout
    python3 schedule_model.py --json out/schedule.json

Standard library only. Every number below is either read from a named file or labeled (assumed).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys

D = dt.date
HOLIDAYS = {D(2026, 12, 24), D(2026, 12, 25), D(2026, 12, 31), D(2027, 1, 1), D(2027, 1, 18),
            D(2027, 2, 15)}  # BYU HR's schedule: Christmas, New Year, Martin Luther King Jr. Day, Presidents' Day
TODAY = D(2026, 12, 28)


def workday(d):
    return d.weekday() < 5 and d not in HOLIDAYS


def on_or_after(d):
    while not workday(d):
        d += dt.timedelta(days=1)
    return d


def add_wd(d, n):
    """n working days after d (n = 0: d itself, moved to a working day)."""
    d = on_or_after(d)
    while n > 0:
        d += dt.timedelta(days=1)
        if workday(d):
            n -= 1
    return d


def wd_between(a, b):
    """Working days from a to b (b later: positive)."""
    if a is None or b is None:
        return None
    sign = 1
    if b < a:
        a, b, sign = b, a, -1
    n, d = 0, a
    while d < b:
        d += dt.timedelta(days=1)
        if workday(d):
            n += 1
    return sign * n


# ---------------------------------------------------------------------------------------------------------------
# Purchases. key -> vendor group and lead (low, high) in working days from the day the vendor has the order.
# Leads are the Jan 4 list's own (shop/out/jan4.csv, the slowest line of each row group, read from each note's
# "lead a-b working days"); `order` is the vendor's place in the list's own ordering sequence (jan4-summary.md).
# ---------------------------------------------------------------------------------------------------------------
PURCHASES = {
    # S1 frame
    "8020":      dict(what="80/20 frame (B2, B9, B10, E4, L12, C6 uprights)", lead=(5, 10), order=7),
    "bench":     dict(what="workbench B1 (freight to the dock)", lead=(3, 7), order=12, dock=True),
    "unistrut":  dict(what="Unistrut B5 and the boom's hardware", lead=(5, 10), order=8),
    "anchors":   dict(what="B7/B8 anchors, inserts, bench hardware", lead=(3, 6), order=24),
    # cabinet
    "ad_rails":  dict(what="AutomationDirect: DIN rails, terminals (C6 rails)", lead=(1, 2), order=2),
    "ad_cab":    dict(what="AutomationDirect: enclosure, breakers, wire, glands (C6)", lead=(1, 2), order=2),
    "c2":        dict(what="Pi node: Pi 5, DIN plate, HDR-60-5, SD card (C2)", lead=(3, 6), order=22),
    "c3c4":      dict(what="Digi-Key relays, MICROOPTO, DAQ HATs (C3, C4)", lead=(2, 4), order=17),
    "c5":        dict(what="24 V SDR-240-24 and DDR-30G-12 (C5)", lead=(2, 4), order=13),
    "c6b":       dict(what="C6b cabinet feet hardware on the 80/20 order", lead=(5, 10), order=7),
    # S1 optics
    "l6":        dict(what="two HDR-150-15 (the head's +-15 V), cable, diodes (L6)", lead=(2, 5), order=2),
    "l7":        dict(what="XY2-100 cable, D-subs, hoods (L7)", lead=(2, 5), order=30),
    "cord":      dict(what="the laser's cord (L1 new)", lead=(2, 4), order=1),
    "eyewear":   dict(what="three LG1 laser eyewear (S2)", lead=(2, 4), order=10),
    "a31":       dict(what="scan controller enclosure (A31)", lead=(2, 4), order=32),
    # S2
    "safety":    dict(what="interlock station, safety relay, door switches, tower (S1, S5, S6)", lead=(4, 7), order=17),
    "l8b":       dict(what="chamber window and cover slides (L8b)", lead=(3, 6), order=33),
    "dumpfit":   dict(what="dump lens and fittings (A33-A35, L9)", lead=(3, 10), order=33),
    # The list's own lead for L9's instruments (lines 223, 224: "3-10 working days (row (assumed))"). Read Dec 28: the
    # maker gives 4 weeks for the thermocouples (made to order) and 20 days for the flow sensor; see the what-ifs.
    "pwrchk":    dict(what="the power check's flow sensor and two thermocouples (L9, lines 223-224)", lead=(3, 10),
                      order=33),
    "cool":      dict(what="chiller (freight) and booster loop (A06, A21, A36-A41)", lead=(3, 7), order=16, dock=True),
    # FT-0
    "ft0box":    dict(what="heaters, leads, HEPA, relief, clamps (H1, H3, G4, E6, H4)", lead=(3, 6), order=14),
    "h2b":       dict(what="bed heat: SOLO, SSR, contactor, breaker (H2b)", lead=(2, 4), order=2),
    "g1b":       dict(what="86 L/min regulator and RMC-104 (G1b)", lead=(6, 12), order=41),
    "gaspanel":  dict(what="gas panel fittings and valves (G3, G7, G10, G10c)", lead=(3, 10), order=38),
    "argon":     dict(what="argon cylinder(s) (G2)", lead=(3, 10), order=44),
    "g9":        dict(what="bulkheads, vent valve, diffuser (G9)", lead=(3, 10), order=38),
    "o2room":    dict(what="room O2 monitor OX-6 and cylinder bracket (S4, S22)", lead=(2, 5), order=50),
    "powderkit": dict(what="powder safety kit (S15-S24, A01)", lead=(3, 10), order=52),
    "powder":    dict(what="build powder P2 (NOT on the Jan 4 list; PR 517)", lead=(3, 7), order=None),
    # shop stock and flat pieces
    "stock":     dict(what="117 EB's stock (Speedy Metals, Bolt Depot, MSC, McMaster)", lead=(4, 7), order=3),
    "flat":      dict(what="flat pieces (SendCutSend, OSH Cut)", lead=(4, 7), order=6),
    # FT-1 / T3
    "piston":    dict(what="BYU-built piston kit (A07-A16; A09/A14 from StepperOnline)", lead=(8, 12), order=46),
    "ft1parts":  dict(what="FT-1's other parts (G3b, E7, M3, F1t, M1e)", lead=(4, 10), order=38),
}

# In hand already, or ordered before Dec 28 (Sterling's note of Dec 26; budget-35k/bought.csv to Dec 22).
IN_HAND = {
    "laser":    (D(2026, 12, 28), "due Mon Dec 28 (Sterling)"),
    "head":     (D(2026, 12, 28), "due Mon Dec 28 (Sterling)"),
    "lens":     (D(2026, 12, 23), "in hand (Sterling)"),
    "o2trace":  (D(2026, 12, 28), "due Mon Dec 28 (Sterling)"),
    "stage":    (D(2026, 12, 28), "due Mon Dec 28 (Sterling)"),
    "dump":     (D(2026, 12, 30), "Kentek shipped Dec 22, about Dec 28-31 (bought.csv)"),
    "box":      (D(2026, 12, 30), "Wiegmann SSN4161208, due about Dec 30 (Sterling)"),
    "heat24":   (D(2026, 12, 28), "HRP-600-24 and CN708 shipped Dec 18-21 (bought.csv)"),
    "ioboard":  (D(2027, 1, 6), "eletechsup board, vendor estimate Dec 29 - Jan 6 (bought.csv)"),
    "zaberps":  (D(2027, 1, 4), "PS14S and X-USBDC, Dec 28 - Jan 4 (bought.csv)"),
    "t3block":  (D(2027, 1, 8), "Xometry MK-24-S, Jan 4-8 (bought.csv)"),
}

# ---------------------------------------------------------------------------------------------------------------
# Steps. hours = (low, middle, high) person-hours, from shop/break_plan.py's ASSEMBLY table (the design's own
# estimate). `parts`: purchase keys or IN_HAND keys. `gates`: dated inputs. `pieces`: the shop-piece group it needs.
# ---------------------------------------------------------------------------------------------------------------
STEPS = [
    dict(key="S1a", name="S1 frame: bench, 80/20 frame, fiber mast", hours=(8, 12, 18), after=[],
         parts=["8020", "bench", "unistrut", "anchors"], gates=[], pieces=None),
    dict(key="S1r", name="cabinet rails loaded on the bench", hours=(3, 5, 8), after=[],
         parts=["ad_rails"], gates=[], pieces=None),
    dict(key="S1w", name="cabinet wired and checked", hours=(6, 9, 14), after=["S1r"],
         parts=["ad_cab", "c2", "c3c4", "c5", "c6b", "ioboard"], gates=[], pieces=None),
    dict(key="F0g", name="gas panel built, ready to leak-check", hours=(4, 6, 10), after=[],
         parts=["gaspanel", "g1b"], gates=[], pieces="S1"),
    dict(key="S1b", name="S1 optics: laser, head, lens on the frame; cabinet connected", hours=(6, 10, 15),
         after=["S1a", "S1w"], parts=["laser", "head", "lens", "l6", "l7", "cord"], gates=["FAC-208V"], pieces="S1"),
    dict(key="S1c", name="S1 checks: guide beam and scanner", hours=(10, 14, 21), after=["S1b"],
         parts=["a31", "eyewear"], gates=["GATE-board", "GATE-LSO-guide"], pieces="S1"),
    dict(key="S2a", name="S2: box fitted, interlocks wired and proven", hours=(10, 14, 20), after=["S1b"],
         parts=["box", "safety", "c2", "c3c4", "c6b"], gates=[], pieces="S2"),
    dict(key="S2b", name="S2: full power into the dump", hours=(7, 7, 14), after=["S1c", "S2a"],
         parts=["l8b", "dump", "dumpfit", "pwrchk", "cool", "xometry"], gates=["GATE-LSO-power"], pieces="S2"),
    dict(key="F0a", name="FT-0 assembled in the box", hours=(7, 10, 14), after=["S2a"],
         parts=["ft0box", "xometry"], gates=[], pieces="FT-0"),
    dict(key="F0b", name="FT-0 purge and heat, with the O2 log", hours=(5, 7, 10), after=["F0a", "F0g"],
         parts=["g1b", "argon", "o2trace", "h2b", "heat24", "g9", "o2room"], gates=[], pieces="FT-0"),
    dict(key="F0c", name="FT-0 first tracks", hours=(7, 7, 14), after=["S2b", "F0b"],
         parts=["powderkit", "powder"], gates=["GATE-EHS"], pieces="FT-0"),
]
# After first tracks (shop/jan4_v2.py's own figures for the design's progression, used here as the design's input):
FT1_DAYS = (5, 7, 10)        # upgrade, re-commission, powder layers, coupons: working days after the latest input
PISTON_MAKE = 3              # working days to make and fit the BYU-built piston after its kit lands (estimate)
T3_DAYS = (2, 3, 5)          # bed swap, 86 L/min checks and the first bar build: budget-35k/t3.md's 0.4-1.0 weeks
T3_SHOP_DAYS = (6, 9, 14)    # T3's own pieces in 117 EB after FT-1's: 44-90 shop hours (t3.md) at about 7 h a day
SHOP_OPENS = D(2027, 1, 6)   # 117 EB's machines from Wed Jan 6 (Sterling: machining starts about Jan 4-6)
PIECES_DAYS = {"S1": (3, 4, 6), "S2": (3, 4, 6), "FT-0": (3, 4, 6), "FT-1": (6, 8, 12)}   # after stock is in (assumed
#                             from the repo's own result: stock in Thu Jan 7, S1-FT-0 pieces done Wed Jan 13)

BASE = dict(
    case=1,                        # 0 low leads and hours, 1 middle, 2 high
    first_order_day=D(2027, 1, 4), # the office's first ordering day (Sterling)
    orders_per_day=None,           # vendor orders the office places a day; None = all on the first day (the list's
                                   # own assumption); the list's lines to buy name 66 vendors
    card={},                       # purchase key -> date bought on a card before Jan 4
    hours_per_day=16.0,            # person-hours a working day on assembly (the repo: four people at 4 h)
    board_order=D(2027, 1, 4),     # round 6 ordered (Sterling: not ordered yet; next ordering day Jan 4)
    board_lead=(7, 9, 12),         # working days to in hand: bought.csv's "7-10 working days after the new order",
                                   # plus JLCPCB's placement and production-file confirmations (ORDER-FORM.md)
    board_bench=(1, 2, 4),         # working days for the bench list A-C on the boards (bring-up/CHECKLIST.md; assumed)
    gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 1, 14),
           "FAC-208V": D(2027, 1, 11)},      # the repo's assumed dates (jan4_plan.py GATES); FAC-208V assumed with them
    xometry_release=D(2027, 1, 4), # the day Xometry's five come off hold (on hold since Dec 20, bought.csv)
    xometry_lead=(5, 7, 10),       # working days from release to in hand (economy tier was "about Jan 6" from Dec 18)
    safety_lead=None,              # override for the safety chain (the IDEC key switch and E-stop: 27 weeks if
                                   # ordered as the list has them)
    powder_order=D(2027, 1, 4),    # the build powder, if it is added to the list
    powder_missing=False,          # True: nobody orders it until it is missed at first tracks' readiness check
    one_cylinder=True,             # T3 bars on single cylinders (PR 562), no wait for the industrial hygienist
    hygienist=None,                # the day the industrial hygienist allows a second, manifolded cylinder
    late={},                       # purchase key -> the date a backordered line of it lands
    cyl3_ok=None,                  # the day the industrial hygienist allows FT-1's cylinder as a third in the booth
                                   # (issue 190's rule: two, or ask first). None: not a gate, as the list has it
    respin=None,                   # round 6 fails its bench gate once: dict(fix=working days to fix and re-order,
                                   # held=True if the re-spin needs a part on pre-order, which the factory does
                                   # not take in around its new-year holiday)
    machines_from=None,            # the first day the students may run 117 EB's CNC machines (their Haas sign-offs:
                                   # shop/break-plan.md asks for them "in the first week of classes" and lists
                                   # "machine sign-off and training time" as not modeled). None: the day the shop opens
    blast_missing=None,            # the glass-bead blast of the MK-05 substrate discs' top faces (shop/README.md:
                                   # "a blast cabinet, not on the list") is found missing: "F0a" when FT-0 goes into
                                   # the box, "F0c" at first tracks' readiness check. A cabinet is ordered the next
                                   # working day at BLAST_LEAD, and the discs are blasted the day it lands
    pump_late=None,                # the trace analyzer's sample pump (budget-35k/decisions.csv row G8, deferred "only
                                   # if the box can't push the sample") is found necessary on the first day of the
                                   # purge step (F0b): (low, middle, high) working days for one to arrive, ordered the
                                   # next working day. None: the box's pressure is enough
)
BLAST_LEAD = (2, 3, 5)             # working days for a benchtop cabinet and beads to arrive (assumed)

# JLCPCB's new-year holiday. Its 2027 notice was not posted on Dec 29. Its 2026 notice (Jan 27, 2026; re-read Dec 29,
# out/jlcpcb-notices.md) stopped the production lines for four days around New Year's Day (Feb 16-19 around Feb 17),
# said "Build times may be extended by around 2 days", and made parts on pre-order unavailable for nine days
# (Feb 15-23). New Year's Day 2027 is Feb 6, so by analogy (assumed): lines stopped Feb 5-8, pre-order parts
# unavailable Feb 4-12 and available again on Mon Feb 15. Another board house's 2027 page (PCBWay, marked "TBD") gives
# Feb 4-7 for standard boards and assembly. (Until the fourth pass this model used the 2025 notice's longer dates,
# Jan 31 - Feb 12, for the lines as well.)
CNY = (D(2027, 2, 5), D(2027, 2, 8))            # the production lines' stop
CNY_PARTS = (D(2027, 2, 4), D(2027, 2, 12))     # parts on pre-order unavailable
CNY_BACK = D(2027, 2, 15)                       # the first working day they are available again
PREORDER_WD = 10                   # working days a pre-order part takes to reach the factory (assumed)
JLC_PRODUCTION = 5                 # working days of a 9-day order that are production, not shipping (assumed)


def run(**kw):
    p = dict(BASE)
    p.update(kw)
    c = p["case"]
    pick = lambda t: t[c] if len(t) == 3 else (t[0], math.ceil((t[0] + t[1]) / 2), t[1])[c]
    # --- when each vendor's order is placed
    seq = sorted({v["order"] for v in PURCHASES.values() if v["order"] is not None})
    placed = {}
    for k, v in PURCHASES.items():
        if k in p["card"]:
            placed[k] = p["card"][k]
            continue
        if k == "powder":
            placed[k] = p["powder_order"]
            continue
        d0 = on_or_after(p["first_order_day"])
        if p["orders_per_day"]:
            d0 = add_wd(d0, (v["order"] - 1) // p["orders_per_day"])
        placed[k] = d0
    arr, why = {}, {}
    for k, v in PURCHASES.items():
        lead = pick(v["lead"])
        if k == "safety" and p["safety_lead"] is not None:
            lead = p["safety_lead"]
        a = add_wd(placed[k], lead + (2 if v.get("dock") else 0))
        arr[k] = a
        why[k] = f"{v['what']}: placed {placed[k]:%b %-d}, lead {lead} wd" + (" + 2 at the dock" if v.get("dock") else "")
    for k, d in p.get("late", {}).items():
        if d > arr[k]:
            arr[k] = on_or_after(d)
            why[k] = f"{PURCHASES[k]['what']}: a backordered line, in hand {arr[k]:%b %-d}"
    if p["cyl3_ok"] is not None:
        d = add_wd(p["cyl3_ok"], 2)        # the supplier's next delivery after the OK (assumed 2 working days)
        if d > arr["argon"]:
            arr["argon"] = d
            why["argon"] = (f"argon cylinder: delivered 2 wd after the industrial hygienist allows a third cylinder "
                            f"in the booth ({p['cyl3_ok']:%b %-d})")
    for k, (d, note) in IN_HAND.items():
        arr[k] = on_or_after(d)
        why[k] = note
    arr["xometry"] = add_wd(p["xometry_release"], pick(p["xometry_lead"]))
    why["xometry"] = f"Xometry's five (window ring and flange, Ø40 bed): released {p['xometry_release']:%b %-d}"
    gates = dict(p["gates"])
    board_in = add_wd(p["board_order"], pick(p["board_lead"]))
    gates["GATE-board"] = add_wd(board_in, pick(p["board_bench"]))
    board_note = f"round 6 ordered {p['board_order']:%b %-d}, in hand {board_in:%b %-d}, bench list done"
    if p["respin"] and p["respin"].get("card"):
        # the cap plan's fallback in place of a re-spin (budget-35k/decisions.csv rows L5b and C1): a used RTC4 card
        # ordered the working day after the failed bench list, card=(low, middle, high) working days to find and
        # ship it, then setup working days to fit it to a PC and the program. Assumed; no listing was read
        order2 = add_wd(gates["GATE-board"], 1)
        card_in = add_wd(order2, p["respin"]["card"][c])
        gates["GATE-board"] = add_wd(card_in, p["respin"].get("setup", 2))
        board_note = (f"round 6 ordered {p['board_order']:%b %-d} fails its bench list; a used RTC4 card ordered "
                      f"{order2:%b %-d}, in hand {card_in:%b %-d}, fitted and driving the head")
    elif p["respin"]:
        order2 = add_wd(gates["GATE-board"], p["respin"].get("fix", 3))
        in_holiday = (add_wd(order2, JLC_PRODUCTION) >= on_or_after(CNY[0] - dt.timedelta(days=2))
                      and order2 <= CNY[1])
        # a part on pre-order ordered with the re-spin reaches the factory PREORDER_WD later; if that falls in the
        # days the factory takes none in, the build waits for the first day back
        part_held = (p["respin"].get("held") and order2 <= CNY_PARTS[1]
                     and add_wd(order2, PREORDER_WD) >= CNY_PARTS[0])
        if part_held:
            board_in = add_wd(CNY_BACK, pick(p["board_lead"]))
            how = f"waiting for a part on pre-order, built from the first day back ({CNY_BACK:%b %-d})"
        elif p["respin"].get("held"):
            board_in = add_wd(order2, PREORDER_WD + pick(p["board_lead"]))
            how = "waiting for a part on pre-order, clear of the holiday"
        elif in_holiday:
            board_in = add_wd(order2, pick(p["board_lead"]) + 2)
            how = "at the holiday pace (+2 wd)"
        else:
            board_in = add_wd(order2, pick(p["board_lead"]))
            how = "clear of the holiday"
        gates["GATE-board"] = add_wd(board_in, pick(p["board_bench"]))
        board_note = (f"round 6 ordered {p['board_order']:%b %-d} fails its bench list; re-spin ordered "
                      f"{order2:%b %-d}, {how}, in hand {board_in:%b %-d}")
    why_gate = {"GATE-board": board_note,
                "GATE-LSO-guide": "LSO's word on guide-beam work (assumed date)",
                "GATE-LSO-power": "LSO's registration and SOP (assumed date)",
                "GATE-EHS": "EHS's review of the powder work (assumed date)",
                "FAC-208V": "Facilities' 208 V receptacle for the laser (assumed date)"}
    stock_in = arr["stock"]
    opens = max(SHOP_OPENS, p["machines_from"] or SHOP_OPENS)
    pieces = {s: add_wd(max(stock_in, opens), pick(PIECES_DAYS[s])) for s in PIECES_DAYS}
    pieces = {s: max(d, arr["flat"]) if s in ("S1", "S2", "FT-0") else d for s, d in pieces.items()}
    # --- forward pass
    start, done, setby = {}, {}, {}
    hours = p["hours_per_day"]
    for s in STEPS:
        cands = [(TODAY, "today")]
        for a in s["after"]:
            cands.append((add_wd(done[a], 1), f"after {a}"))
        for part in s["parts"]:
            if part == "powder" and p["powder_missing"]:
                continue
            cands.append((arr[part], why[part]))
        for g in s["gates"]:
            cands.append((on_or_after(gates[g]), f"{g}: {why_gate[g]}"))
        if s["pieces"]:
            cands.append((pieces[s["pieces"]], f"{s['pieces']}'s shop pieces (stock in {stock_in:%b %-d})"))
        st, by = max(cands, key=lambda x: x[0])
        st = on_or_after(st)
        dur = max(1, math.ceil(s["hours"][c] / hours))
        start[s["key"]], done[s["key"]] = st, add_wd(st, dur - 1)
        setby[s["key"]] = sorted(cands, key=lambda x: x[0], reverse=True)[:3]
        if p["blast_missing"] == s["key"]:
            # found on the step's first day; ordered the next working day; the discs are blasted and fitted the day
            # the cabinet lands, and the step cannot end before that
            blasted = add_wd(st, 1 + BLAST_LEAD[c])
            if blasted > done[s["key"]]:
                done[s["key"]] = blasted
                setby[s["key"]].insert(0, (blasted, "the substrate discs' bead blast, found missing on the step's first day"))
        if p["pump_late"] and s["key"] == "F0b":
            fitted = add_wd(st, 1 + p["pump_late"][c])
            if fitted > done[s["key"]]:
                done[s["key"]] = fitted
                setby[s["key"]].insert(0, (fitted, "the trace analyzer's sample pump, found necessary at the first purge"))
    tracks = done["F0c"]
    if p["powder_missing"]:
        # found missing at the readiness check the day before first tracks; ordered the next working day
        late = add_wd(add_wd(start["F0c"], 0), 1 + pick(PURCHASES["powder"]["lead"]))
        tracks = add_wd(max(late, start["F0c"]), max(1, math.ceil(STEPS[-1]["hours"][c] / hours)) - 1)
    piston_in = add_wd(arr["piston"], PISTON_MAKE)
    ft1_in = max([(tracks, "first tracks"), (piston_in, "the BYU-built piston, kit in plus 3 wd"),
                  (arr["ft1parts"], "FT-1's other parts"), (pieces["FT-1"], "FT-1's shop pieces")], key=lambda x: x[0])
    coupons = add_wd(ft1_in[0], FT1_DAYS[c])
    t3_pieces = add_wd(pieces["FT-1"], T3_SHOP_DAYS[c])
    t3_c = [(coupons, "first coupons"), (t3_pieces, "T3's shop pieces"), (arr["t3block"], "Xometry's T3 block"),
            (arr["g1b"], "86 L/min regulator and flowmeter")]
    if not p["one_cylinder"]:
        # the two-cylinder header (G2b) and the second cylinder are ordered the working day after the College's
        # industrial hygienist allows a manifold (t3.md), at the gas panel rows' 3-10 working day lead
        t3_c.append((add_wd(add_wd(p["hygienist"], 1), pick((3, 10))),
                     "two-cylinder header and second cylinder, after the industrial hygienist's OK"))
    t3_in = max(t3_c, key=lambda x: x[0])
    bars = add_wd(t3_in[0], T3_DAYS[c])
    # Acceptance tests of the used parts that need less than the step they sit in:
    # - the head driven on the bench (the Dec 19 review's "lash-up"): the board through its bench list, the +-15 V
    #   supplies, the XY2-100 cable and the cabinet's 24 V supply; no frame, no laser, no 208 V circuit;
    # - the trace O2 analyzer read on argon: the box closed (F0a), the gas panel (F0g) and a cylinder; no bed heat.
    tests = {
        "head_bench": on_or_after(max(gates["GATE-board"], arr["l6"], arr["l7"], arr["c5"])),
        "o2_on_argon": on_or_after(max(add_wd(done["F0a"], 1), add_wd(done["F0g"], 1), arr["argon"], arr["g9"],
                                       arr["o2trace"])),
        "laser_boot": done["S1b"],
        "S1c": done["S1c"], "S2b": done["S2b"],
    }
    return dict(p=p, arr=arr, why=why, gates=gates, pieces=pieces, start=start, done=done, setby=setby,
                tracks=tracks, coupons=coupons, bars=bars, ft1_in=ft1_in, t3_in=t3_in, board_in=board_in,
                placed=placed, tests=tests)


def critical_chain(r):
    """Walk back from first tracks along whatever set each step's start."""
    chain, k = [], "F0c"
    while k:
        top = r["setby"][k][0]
        chain.append((k, r["start"][k], r["done"][k], top[1]))
        k = top[1][6:] if top[1].startswith("after ") else None
    return chain[::-1]


def floats(r):
    """For each part and gate: working days it could slip before first tracks moves (by re-running)."""
    out = []
    base = r["tracks"]
    p = r["p"]
    for g in ("GATE-LSO-guide", "GATE-LSO-power", "GATE-EHS", "FAC-208V"):
        n = 0
        while n < 40:
            gg = dict(p["gates"])
            gg[g] = add_wd(p["gates"][g], n + 1)
            if run(**{**p, "gates": gg})["tracks"] > base:
                break
            n += 1
        out.append((g, p["gates"][g], n))
    n = 0
    while n < 40 and run(**{**p, "board_order": add_wd(p["board_order"], n + 1)})["tracks"] <= base:
        n += 1
    out.append(("round 6 order date", p["board_order"], n))
    n = 0
    while n < 40 and run(**{**p, "xometry_release": add_wd(p["xometry_release"], n + 1)})["tracks"] <= base:
        n += 1
    out.append(("Xometry release date", p["xometry_release"], n))
    return out


F = lambda d: d.strftime("%a %b %-d") if d else "-"

# L9's instruments at their makers' leads, read Dec 28 (out/vendor-reads-c.csv; Digi-Key's API gives the same
# "4 weeks" as the maker's lead for the thermocouple). Ordered Mon Jan 4, placed by the office Tue Jan 5:
# - Omega TC-T-NPT-U-72, "Units made to Order, Lead Time: 4 weeks": ships about Tue Feb 2, in hand about Thu Feb 4;
# - Gems 173931, "Lead time: 20 days": as calendar days it ships about Mon Jan 25, in hand about Thu Jan 28; as
#   working days it ships about Wed Feb 3.
PWR_TC_IN = D(2027, 2, 4)
PWR_FLOW_IN = D(2027, 1, 28)

WHATIFS = [
    ("base: everything placed Mon Jan 4, middle leads, 16 person-hours a day, approvals on the repo's dates", {}),
    ("low leads and hours", dict(case=0)),
    ("high leads and hours", dict(case=2)),
    ("office places 25 vendor orders a day, in the list's order (66 named vendors)", dict(orders_per_day=25)),
    ("office places 12 vendor orders a day", dict(orders_per_day=12)),
    ("office places 12 a day, high leads", dict(orders_per_day=12, case=2)),
    ("first ordering day slips to Tue Jan 5", dict(first_order_day=D(2027, 1, 5), board_order=D(2027, 1, 5),
                                                powder_order=D(2027, 1, 5))),
    ("8 person-hours a day on assembly (two people at 4 h)", dict(hours_per_day=8.0)),
    ("8 person-hours a day, high leads and hours", dict(hours_per_day=8.0, case=2)),
    ("round 6 board ordered on a card Tue Dec 29", dict(board_order=D(2026, 12, 29))),
    ("round 6 board ordered Mon Jan 11 (a week late)", dict(board_order=D(2027, 1, 11))),
    ("round 6 board ordered Jan 4, high lead and bench time", dict(board_lead=(12, 12, 12), board_bench=(4, 4, 4))),
    ("round 6 ordered Jan 4, and JLCPCB's notice of Dec 18 applies to it (standard multilayer orders 2 days longer)",
     dict(board_lead=(9, 11, 14))),
    ("round 6 on a card Dec 29, with the same 2 days", dict(board_order=D(2026, 12, 29), board_lead=(9, 11, 14))),
    ("round 6 (ordered Jan 4) fails its bench list once and is re-ordered three working days later",
     dict(respin=dict(fix=3))),
    ("round 6 on a card Dec 29 fails once and is re-ordered three working days later",
     dict(board_order=D(2026, 12, 29), respin=dict(fix=3))),
    ("round 6 ordered Jan 11 (a week late) fails once: the re-spin meets the factory's new-year stop",
     dict(board_order=D(2027, 1, 11), respin=dict(fix=3))),
    ("round 6 (ordered Jan 4) fails once, and the re-spin needs a part on pre-order",
     dict(respin=dict(fix=3, held=True))),
    ("round 6 fails its bench list once and the cap plan's fallback is taken in place of a re-spin: a used RTC4 card "
     "ordered the next working day (5-10 working days to find and ship, 2 to fit; assumed, no listing read)",
     dict(respin=dict(card=(5, 7, 10)))),
    ("round 6 on a card Dec 29 fails once, and the re-spin needs a part on pre-order",
     dict(board_order=D(2026, 12, 29), respin=dict(fix=3, held=True))),
    ("80/20 and Unistrut on a card Tue Dec 29", dict(card={"8020": D(2026, 12, 29), "c6b": D(2026, 12, 29),
                                                             "unistrut": D(2026, 12, 29)})),
    ("80/20, bench, cabinet (AutomationDirect, C2-C5) on a card Tue Dec 29",
     dict(card={k: D(2026, 12, 29) for k in ("8020", "c6b", "unistrut", "bench", "anchors", "ad_rails", "ad_cab",
                                             "c2", "c3c4", "c5", "l6", "l7", "cord")})),
    ("those, plus round 6, on a card Tue Dec 29",
     dict(board_order=D(2026, 12, 29),
          card={k: D(2026, 12, 29) for k in ("8020", "c6b", "unistrut", "bench", "anchors", "ad_rails", "ad_cab",
                                             "c2", "c3c4", "c5", "l6", "l7", "cord")})),
    ("safety chain ordered as the list has it (IDEC key switch and E-stop: 27 weeks = 135 wd)",
     dict(safety_lead=135)),
    ("LSO's two gates each 5 working days later than assumed",
     dict(gates={"GATE-LSO-guide": D(2027, 1, 19), "GATE-LSO-power": D(2027, 1, 21), "GATE-EHS": D(2027, 1, 14),
                 "FAC-208V": D(2027, 1, 11)})),
    ("LSO's two gates each 10 working days later",
     dict(gates={"GATE-LSO-guide": D(2027, 1, 26), "GATE-LSO-power": D(2027, 1, 28), "GATE-EHS": D(2027, 1, 14),
                 "FAC-208V": D(2027, 1, 11)})),
    ("EHS's powder review 10 working days later (Jan 29)",
     dict(gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 1, 29),
                 "FAC-208V": D(2027, 1, 11)})),
    ("Facilities' 208 V receptacle Mon Jan 25",
     dict(gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 1, 14),
                 "FAC-208V": D(2027, 1, 25)})),
    ("Facilities' 208 V receptacle Mon Feb 8",
     dict(gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 1, 14),
                 "FAC-208V": D(2027, 2, 8)})),
    ("Xometry's five still on hold until Mon Jan 11", dict(xometry_release=D(2027, 1, 11))),
    ("Xometry's five still on hold until Mon Jan 18 (released Tue Jan 19)", dict(xometry_release=D(2027, 1, 19))),
    ("Xometry's five released Tue Dec 29", dict(xometry_release=D(2026, 12, 29))),
    ("build powder never added to the list (found at the readiness check)", dict(powder_missing=True)),
    ("the students' sign-offs on 117 EB's CNC machines are done by Mon Jan 11 (the first week of classes)",
     dict(machines_from=D(2027, 1, 11))),
    ("the same sign-offs not until Fri Jan 15", dict(machines_from=D(2027, 1, 15))),
    ("the same sign-offs not until Fri Jan 22", dict(machines_from=D(2027, 1, 22))),
    ("the substrate discs' bead blast is found missing when FT-0 goes into the box (a cabinet ordered the next "
     "working day, 2-5 working days, assumed)", dict(blast_missing="F0a")),
    ("the same, found at first tracks' readiness check", dict(blast_missing="F0c")),
    ("the trace analyzer's sample pump is found necessary at the first purge; a pump from stock (1-5 working days, "
     "the cap plan's figure)", dict(pump_late=(1, 3, 5))),
    ("the same, with the maker's pump at the one seller's 'Usually ships in 6-8 weeks' (read Dec 29)",
     dict(pump_late=(30, 35, 40))),
    ("shop stock and flat pieces on a card Tue Dec 29", dict(card={"stock": D(2026, 12, 29),
                                                                  "flat": D(2026, 12, 29)})),
    ("stock, flat pieces, 80/20, Unistrut and round 6 on a card Tue Dec 29",
     dict(board_order=D(2026, 12, 29),
          card={k: D(2026, 12, 29) for k in ("stock", "flat", "8020", "c6b", "unistrut")})),
    ("the whole Dec 29 card basket: stock, flat pieces, frame, cabinet, +-15 V supplies, cables, round 6",
     dict(board_order=D(2026, 12, 29),
          card={k: D(2026, 12, 29) for k in ("stock", "flat", "8020", "c6b", "unistrut", "bench", "anchors",
                                             "ad_rails", "ad_cab", "c2", "c3c4", "c5", "l6", "l7", "cord")})),
    ("that basket, and Facilities' 208 V receptacle not until Mon Jan 25",
     dict(board_order=D(2026, 12, 29),
          gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 1, 14),
                 "FAC-208V": D(2027, 1, 25)},
          card={k: D(2026, 12, 29) for k in ("stock", "flat", "8020", "c6b", "unistrut", "bench", "anchors",
                                             "ad_rails", "ad_cab", "c2", "c3c4", "c5", "l6", "l7", "cord")})),
    ("the safety contactors K1 and K2 wait for AutomationDirect's backorder (read Dec 28: earliest Jan 29)",
     dict(late={"h2b": D(2027, 1, 29)})),
    ("AutomationDirect's backordered cabinet lines (cord, wire ferrules, glands: earliest Jan 20-29) hold the cabinet",
     dict(late={"ad_cab": D(2027, 1, 29)})),
    ("T3 bars wait for the two-cylinder header: the industrial hygienist answers Mon Feb 1, header ordered next day",
     dict(one_cylinder=False, hygienist=D(2027, 2, 1))),
    ("T3 bars wait for the header: the hygienist answers Mon Jan 11", dict(one_cylinder=False, hygienist=D(2027, 1, 11))),
    ("FT-1's own cylinder (a third in the booth) waits for the industrial hygienist: OK on Tue Jan 19",
     dict(cyl3_ok=D(2027, 1, 19))),
    ("the same OK on Mon Jan 25", dict(cyl3_ok=D(2027, 1, 25))),
    ("the same OK on Mon Feb 1", dict(cyl3_ok=D(2027, 2, 1))),
    ("the Laser Safety Officer answers both requests on Mon Feb 1 (four weeks after a request sent Jan 4)",
     dict(gates={"GATE-LSO-guide": D(2027, 2, 1), "GATE-LSO-power": D(2027, 2, 1), "GATE-EHS": D(2027, 1, 14),
                 "FAC-208V": D(2027, 1, 11)})),
    ("the Laser Safety Officer and EHS all answer on Mon Feb 1",
     dict(gates={"GATE-LSO-guide": D(2027, 2, 1), "GATE-LSO-power": D(2027, 2, 1), "GATE-EHS": D(2027, 2, 1),
                 "FAC-208V": D(2027, 1, 11)})),
    ("EHS or the Fire Marshal asks for a field evaluation or a dust hazard analysis before any powder work (the "
     "assumptions audit: 'weeks'): powder work allowed three weeks after the assumed date (Thu Feb 4)",
     dict(gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 2, 4),
                 "FAC-208V": D(2027, 1, 11)})),
    ("the same, six weeks after the assumed date (Thu Feb 25)",
     dict(gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 2, 25),
                 "FAC-208V": D(2027, 1, 11)})),
    ("the Laser Safety Officer asks for a barrier before first light (the assumptions audit: 4.6 weeks for the "
     "barrier, 23 working days after the assumed dates)",
     dict(gates={"GATE-LSO-guide": add_wd(D(2027, 1, 11), 23), "GATE-LSO-power": add_wd(D(2027, 1, 13), 23),
                 "GATE-EHS": D(2027, 1, 14), "FAC-208V": D(2027, 1, 11)})),
    ("the chamber window is ordered with no ship date and lands Mon Feb 8 (Edmund #29-606 showed no stock Dec 28)",
     dict(late={"l8b": D(2027, 2, 8)})),
    ("the interlock station's parts are caught a week late and re-ordered Mon Jan 11",
     dict(late={"safety": D(2027, 1, 20)})),
    ("the power check's thermocouples come at their maker's lead (made to order, 4 weeks: ordered Jan 4-5, in hand "
     "about Thu Feb 4) and full power waits for them", dict(late={"pwrchk": PWR_TC_IN})),
    ("the thermocouples are swapped for stocked ones but the flow sensor comes at its maker's 20 days, counted as "
     "calendar days (in hand about Thu Jan 28), and full power waits for it", dict(late={"pwrchk": PWR_FLOW_IN})),
    ("the same thermocouples ordered on a card Tue Dec 29 (4 weeks: in hand about Thu Jan 28)",
     dict(late={"pwrchk": D(2027, 1, 28)})),
    ("nothing changes before Jan 4: station parts re-ordered Jan 11, contactors Jan 29, the power check's "
     "thermocouples Feb 4, powder found missing, Facilities Jan 25, 12 vendor orders a day",
     dict(late={"safety": D(2027, 1, 20), "h2b": D(2027, 1, 29), "pwrchk": PWR_TC_IN}, powder_missing=True,
          orders_per_day=12,
          gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 1, 14),
                 "FAC-208V": D(2027, 1, 25)})),
    ("the same without the thermocouples' wait (as the first full report had it)",
     dict(late={"safety": D(2027, 1, 20), "h2b": D(2027, 1, 29)}, powder_missing=True, orders_per_day=12,
          gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13), "GATE-EHS": D(2027, 1, 14),
                 "FAC-208V": D(2027, 1, 25)})),
    ("nothing changes, and the approvals (Laser Safety Officer, EHS, the third cylinder) all come on Mon Feb 1",
     dict(late={"safety": D(2027, 1, 20), "h2b": D(2027, 1, 29), "pwrchk": PWR_TC_IN}, powder_missing=True,
          orders_per_day=12, cyl3_ok=D(2027, 2, 1),
          gates={"GATE-LSO-guide": D(2027, 2, 1), "GATE-LSO-power": D(2027, 2, 1), "GATE-EHS": D(2027, 2, 1),
                 "FAC-208V": D(2027, 1, 25)})),
]

# Return and guarantee windows of the used parts (budget-35k/bought.csv's `returns` column and the Jan 4 list's
# notes; the laser's runs 30 days from its delivery, Dec 28 by Sterling's note).
WINDOWS = [
    ("scan head: eBay's 30-day return. The list has 'closes Jan 21-25' (from the Dec 24 delivery estimate); from a "
     "Dec 28 delivery (Sterling's note) it would be about Jan 27", D(2027, 1, 21), "head_bench",
     "the head driven by the board on the bench (board through its bench list, supplies and cable in hand)"),
    ("f-theta lens: eBay's 30-day return (in hand Dec 23)", D(2027, 1, 22), "S1c",
     "the scan field checked with the guide beam, in the frame (S1 checks done)"),
    ("laser: the seller's 30-day guarantee from delivery (Dec 28 + 30 days): first power-up", D(2027, 1, 27),
     "laser_boot", "the laser on its 208 V circuit and its water, guide beam on (S1 optics done)"),
    ("laser: the same guarantee: full power", D(2027, 1, 27), "S2b", "full power into the dump (S2b done)"),
    ("trace O2 analyzer: eBay's 30-day return (due Dec 28)", D(2027, 1, 27), "o2_on_argon",
     "its reading on argon: box closed, gas panel built, a cylinder in the room"),
]


def main():
    base = run()
    out = {"today": str(TODAY), "base": {}, "whatifs": [], "floats": [], "critical_chain": []}
    print("## Base case (assumptions in BASE; every date is a working day)\n")
    print("| step | starts | done | what sets its start (latest first) |")
    print("|---|---|---|---|")
    for s in STEPS:
        k = s["key"]
        sb = "; ".join(f"{F(d)}: {w}" for d, w in base["setby"][k])
        print(f"| {k} {s['name']} | {F(base['start'][k])} | {F(base['done'][k])} | {sb} |")
        out["base"][k] = dict(start=str(base["start"][k]), done=str(base["done"][k]),
                              setby=[(str(d), w) for d, w in base["setby"][k]])
    print(f"| first tracks | | **{F(base['tracks'])}** | |")
    print(f"| FT-1 first coupons | | **{F(base['coupons'])}** | {FT1_DAYS[1]} wd after {base['ft1_in'][1]} ({F(base['ft1_in'][0])}) |")
    print(f"| first tensile bars (T3 bed) | | **{F(base['bars'])}** | {T3_DAYS[1]} wd after {base['t3_in'][1]} ({F(base['t3_in'][0])}) |")
    out["base"].update(tracks=str(base["tracks"]), coupons=str(base["coupons"]), bars=str(base["bars"]),
                       board_in=str(base["board_in"]), gate_board=str(base["gates"]["GATE-board"]))
    print("\n## The chain that sets first tracks (base case)\n")
    for k, st, dn, by in critical_chain(base):
        print(f"- {k}: {F(st)} to {F(dn)}; start set by: {by}")
        out["critical_chain"].append(dict(step=k, start=str(st), done=str(dn), setby=by))
    print("\n## Float: working days each input can slip before first tracks moves (base case)\n")
    print("| input | assumed | float (working days) |")
    print("|---|---|---|")
    for name, d, n in floats(base):
        print(f"| {name} | {F(d)} | {n if n < 40 else '40+'} |")
        out["floats"].append(dict(input=name, assumed=str(d), float_wd=n))
    print("\n## Arrivals (base case)\n")
    for k in sorted(base["arr"], key=lambda x: base["arr"][x]):
        print(f"- {F(base['arr'][k])}: {base['why'][k]}")
    print(f"- shop pieces done: " + ", ".join(f"{s} {F(d)}" for s, d in base["pieces"].items()))
    print("\n## What-ifs: one change each, against the base case (working days; + is later)\n")
    print("| change | first tracks | first coupons | first tensile bars |")
    print("|---|---|---|---|")
    for name, kw in WHATIFS:
        r = run(**kw)
        dt_, dc, db = (wd_between(base[x], r[x]) for x in ("tracks", "coupons", "bars"))
        print(f"| {name} | {F(r['tracks'])} ({dt_:+d}) | {F(r['coupons'])} ({dc:+d}) | {F(r['bars'])} ({db:+d}) |")
        out["whatifs"].append(dict(change=name, tracks=str(r["tracks"]), coupons=str(r["coupons"]),
                                   bars=str(r["bars"]), d_tracks=dt_, d_coupons=dc, d_bars=db))
    print("\n## Float of each purchase (working days its arrival can slip before first tracks moves; base case)\n")
    print("| purchase | placed | in hand | float (wd) |")
    print("|---|---|---|---|")
    pf = []
    for k in PURCHASES:
        n = 0
        while n < 40:
            late = {k: add_wd(base["arr"][k], n + 1)}
            if run(late=late)["tracks"] > base["tracks"]:
                break
            n += 1
        pf.append((n, k))
    out["purchase_floats"] = []
    for n, k in sorted(pf):
        print(f"| {PURCHASES[k]['what']} | {F(base['placed'][k])} | {F(base['arr'][k])} | {n if n < 40 else '40+'} |")
        out["purchase_floats"].append(dict(key=k, what=PURCHASES[k]["what"], placed=str(base["placed"][k]),
                                           in_hand=str(base["arr"][k]), float_wd=n))
    print("\n## Return and guarantee windows against the first real test of each used part\n")
    print("| window | closes | first test | base | high case | round 6 on a card Dec 29 | Dec 29 card basket | "
          "third-cylinder OK on Feb 1 | Facilities on Jan 25 | the power check's thermocouples at 4 weeks |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    basket = dict(board_order=D(2026, 12, 29),
                  card={k: D(2026, 12, 29) for k in ("stock", "flat", "8020", "c6b", "unistrut", "bench", "anchors",
                                                     "ad_rails", "ad_cab", "c2", "c3c4", "c5", "l6", "l7", "cord")})
    out["windows"] = []
    for name, closes, step, test in WINDOWS:
        cells = []
        fac25 = dict(gates={"GATE-LSO-guide": D(2027, 1, 11), "GATE-LSO-power": D(2027, 1, 13),
                            "GATE-EHS": D(2027, 1, 14), "FAC-208V": D(2027, 1, 25)})
        for kw in ({}, dict(case=2), dict(board_order=D(2026, 12, 29)), basket, dict(cyl3_ok=D(2027, 2, 1)), fac25,
                   dict(late={"pwrchk": PWR_TC_IN})):
            d = run(**kw)["tests"][step]
            cells.append(f"{F(d)} ({wd_between(d, closes):+d} wd)")
        print(f"| {name} | {F(closes)} | {test} | " + " | ".join(cells) + " |")
        out["windows"].append(dict(window=name, closes=str(closes), test=test, cells=cells))
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
