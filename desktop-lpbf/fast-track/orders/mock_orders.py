"""A mock of the fast track's ordering and arrivals: a dated schedule from one order day (issue #363, item 2).

Every parts.csv line the build path S1 -> S2 -> FT-0 -> FT-1 -> FT-1T3 -> FT-1V buys gets an order date, a date it goes
out (a purchase order first waits for BYU's processing), a ship date (the vendor's own lead time) and an arrival date
(the carrier's transit to Provo), early and late. Lines from one vendor ordered on one day travel as one box. Each
box gates a task in ft_progression.py's build path (scenario C: both Zaber stages on one PO, the cube ordered after
FT-0's O2 log), whose durations (shop days from fab/out/hours.json, assembly and commissioning estimates) set when each
stage starts and finishes.

    /tmp/venv/bin/python desktop-lpbf/fast-track/orders/mock_orders.py
    # -> out/orders.csv, out/boxes.csv, out/stages.csv, out/schedule.md, out/gantt.png, out/gantt.svg

Working days: weekends and 2026-12-24, 12-25, 12-31, 2027-01-01 and 01-18 are off for everyone (vendors, carriers,
BYU). Money is rounded to the nearest $500 wherever it is shown (fast_track.py's ROUND_TO); totals are summed
unrounded, then rounded.
"""
from __future__ import annotations

import csv
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(FT))
sys.path.insert(0, str(FT / "cad"))
import fast_track as F       # noqa: E402
import ft_progression as FP  # noqa: E402

DAY0 = np.datetime64("2026-12-14")    # the order day: the repo names none, so the Monday after this branch (2026-12-10)
HOLIDAYS = ["2026-12-24", "2026-12-25", "2026-12-31", "2027-01-01", "2027-01-18"]
SCENARIO = "C: both stages on one Zaber PO, cube after the O2 log"
PO_DAYS = (10, 14)          # BYU purchase order: "10-14 days" (capstone.byu.edu, as fast_track.py), as working days
STAGGER = {"S1": 0, "S2": 0, "FT-0": 5, "FT-1": 10, "FT-1T3": 10}   # a vendor over $3,500 in all: one order a stage
STAGES = ("S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V")

# Vendor: (region, lead working days (low, high), transit working days (low, high), basis). Lead = order to ship.
V = {
    "eBay: laser (LTL)":      ("El Paso TX", (1, 2), (2, 6), "seller's handling, then LTL freight (a 100 lb crate); fast_track.py's 3-8 days for the used optics chain"),
    "eBay: scan head":        ("Leander TX", (1, 2), (2, 3), "listing: UPS Ground (2026-12-10)"),
    "eBay: f-theta lens":     ("US", (0, 1), (1, 3), "listing: 'ships today', delivery 1-4 working days after the read (2026-11-27)"),
    "eBay: RTC4 card":        ("Sacramento CA", (1, 2), (2, 5), "listing: delivery 'Wed, Dec 2 - Tue, Dec 8' when read Fri 2026-11-27 (3-7 working days)"),
    "eBay: O2 analyzer":      ("US", (1, 1), (1, 5), "listing: delivery 'Tue, Dec 1 - Mon, Dec 7' when read 2026-11-27 (2-6 working days)"),
    "eBay: AE sensor":        ("China", (1, 2), (6, 11), "listing: PXR15 'Dec 21-31' when read 2026-12-09 (7-13 working days)"),
    "McMaster":               ("Elmhurst IL / LA", (0, 0), (1, 2), "McMaster: most orders arrive same or next day (fast_track.py)"),
    "Digi-Key":               ("Thief River Falls MN", (0, 1), (2, 4), "in stock (parts.csv reads); ground"),
    "Digi-Key (backorder)":   ("Thief River Falls MN", (0, 1), (2, 4), "MON1's SC1220 ships when Digi-Key's restock is in (2026-12-28)"),
    "Digi-Key Marketplace":   ("US", (5, 7), (2, 4), "C5's Antaira SDR-240-24: 'ships in about 5 days from the marketplace seller'"),
    "Thorlabs":               ("Newton NJ", (0, 1), (2, 4), "'Available Today' (parts.csv reads, 2026-12-10); ground"),
    "Edmund Optics":          ("Barrington NJ", (0, 2), (2, 3), "#29-606's stock not read (US site blocked); fast_track.py's 2-5 days"),
    "EKSMA Optics":           ("Vilnius, Lithuania", (10, 20), (3, 6), "990-0820 'Out of stock' (parts.csv L9): restock time not stated (estimate)"),
    "Zaber":                  ("Vancouver BC", (1, 5), (1, 3), "'Lead Time: 1-5 Days' (2026-12-09; 'may be longer than advertised until Jan 4, 2027'); courier and customs"),
    "Ideal Vacuum":           ("Albuquerque NM", (0, 1), (1, 2), "frame and plates 'Available now' (2026-11-25); LTL (fast_track.py: PO + LTL)"),
    "Solutions Direct":       ("US distributor", (1, 3), (2, 5), "Saginaw box: distributor stock, ground (fast_track.py's 3-8 days, estimate)"),
    "80/20 Inc.":             ("Columbia City IN", (2, 5), (3, 4), "cut-to-length extrusion (estimate)"),
    "Kele":                   ("Memphis TN", (1, 5), (2, 4), "OX-6 lead time not read (fast_track.py: O2 analyzers 4-10 days, estimate)"),
    "Alpha Omega":            ("US", (3, 8), (2, 3), "not read (estimate)"),
    "Pico Technology":        ("Texas", (0, 1), (2, 3), "'In stock. Available for despatch. Shipped from Texas'"),
    "Labfacility":            ("UK", (1, 2), (4, 8), "patches in stock; international post (estimate)"),
    "Cleatech":               ("Orange CA", (10, 20), (3, 5), "glovebox, built to order: not read (estimate); freight"),
    "LulzBot":                ("Fargo ND", (0, 1), (2, 3), "'add to cart' (2026-12-09)"),
    "AutomationDirect":       ("Cumming GA", (0, 1), (2, 4), "in stock (estimate)"),
    "TRC Electronics":        ("US", (0, 1), (2, 4), "'143 in stock, ready to ship' (HRP-600-24, 2026-12-09)"),
    "Digilent":               ("Pullman WA", (0, 1), (2, 3), "'in stock' (MCC 134)"),
    "Adafruit":               ("New York NY", (0, 1), (2, 4), "in stock (estimate)"),
    "Global Test Supply":     ("US", (3, 7), (2, 3), "Dwyer RMC-104 '1 to 2 Weeks' (2026-12-09); fast_track.py's 5-10 days for the 86 L/min argon"),
    "Local gas supplier":     ("Provo UT", (1, 3), (1, 2), "cylinder rental and delivery (fast_track.py's 2-5 days, estimate)"),
    "Speedy Metals":          ("Wisconsin", (1, 2), (2, 4), "'ships in 1-2 business days' (FAQ, 2026-12-09)"),
    "SendCutSend":            ("Reno NV", (3, 5), (2, 3), "laser-cut and bent sheet (estimate)"),
    "Tameson":                ("Europe", (2, 2), (3, 6), "'Ships in 2d' (M1e); international courier (estimate)"),
    "Machine Vision Direct":  ("US", (1, 2), (2, 4), "store data: available (estimate)"),
    "Kurt J. Lesker":         ("Jefferson Hills PA", (2, 5), (2, 3), "not read (fast_track.py: pump, KF parts, Pirani 2-7 days)"),
    "Lab PC":                 ("BYU", (0, 5), (0, 3), "a lab spare (0 days) or a new PC (estimate)"),
    "Chiller vendor":         ("US", (3, 10), (2, 4), "not read (estimate)"),
    "Building-loop parts":    ("US", (0, 10), (1, 3), "cooling/parts-loop.csv, several vendors (#493: L10w replaces the chiller L10): in stock but the Burkert 6213 solenoid, 'Ships in 10d' (Tameson, 2026-12-16); the ASCO 8210G002 is the in-stock fallback"),
    "Wire-EDM shop":          ("local", (5, 15), (0, 1), "not quoted: the schedule's 1-3 weeks (day0/ §4, fast_track.py)"),
    "Doser line parts":       ("US", (1, 3), (2, 5), "M5, #354: a hobby lead-screw slide, two NEMA 11s and a driver, a load cell and NAU7802 from stock sellers; the printed tube and the milled post, cradle and hangers are made in-house (estimate)"),
}

# parts.csv line -> its vendor key above (a line with several vendors goes under the one that ships last or most)
VENDOR = {
    "L1": "eBay: laser (LTL)", "L3": "eBay: scan head", "L4": "eBay: f-theta lens", "L5b": "eBay: RTC4 card",
    "G5": "eBay: O2 analyzer", "MON5": "eBay: AE sensor", "L6": "TRC Electronics", "L7": "Digi-Key", "L8": "Edmund Optics",
    "L8b": "Edmund Optics", "L9": "EKSMA Optics", "L10": "Chiller vendor", "L10w": "Building-loop parts", "L11": "Digi-Key", "C1": "Lab PC",
    "C2": "Adafruit", "C3": "Digilent", "C4": "Digi-Key", "C5": "Digi-Key Marketplace", "C6": "Solutions Direct",
    "M1c": "Zaber", "M1d": "Zaber", "M2": "Zaber", "M1e": "Tameson", "M3": "SendCutSend", "M4": "McMaster",
    "E1": "Solutions Direct", "E2": "Ideal Vacuum", "E3": "McMaster", "E4": "80/20 Inc.", "E5": "Kurt J. Lesker",
    "E6": "McMaster", "E7": "Digi-Key", "H1": "LulzBot", "H2": "AutomationDirect", "H2b": "TRC Electronics",
    "H3": "McMaster", "H4": "McMaster", "H4b": "McMaster", "H5": "AutomationDirect", "G1": "McMaster",
    "G1b": "Global Test Supply", "G2": "Local gas supplier", "G2b": "Local gas supplier", "G3": "McMaster",
    "G3b": "McMaster", "G4": "McMaster", "G6": "Kele", "G7": "McMaster", "G8": "Alpha Omega", "G9": "McMaster",
    "G10": "McMaster", "S1": "Digi-Key", "S2": "Thorlabs", "S3": "McMaster", "S4": "Kele", "S5": "Digi-Key",
    "S6": "Digi-Key", "F1": "McMaster", "F1t": "Speedy Metals", "F1e": "Wire-EDM shop", "P1": "Cleatech",
    "MON1": "Digi-Key", "MON1b": "Machine Vision Direct", "MON2": "Thorlabs", "MON4": "Thorlabs", "MON6": "Labfacility",
    "MON8": "Pico Technology", "M5": "Doser line parts",
}
# 2026-12-13 (PR 294): the lines merged on 2026-12-12 (#408's table, #409's bench and fixturing, and #412's safety kit
# as trimmed for a sealed Class 1 machine), with the sellers and lead times that pareto/front/ftlib.py gives them
# (KIT, FIXTURING, NEW_VENDORS). Without them, lines() matched their vendor strings and fell back to McMaster, which
# put Uline's, Global Industrial's and the others' lines in McMaster's FT-0 box and made it a purchase order.
VENDOR.update({
    "S10": "Thorlabs", "S11": "Uline", "S13": "Uline", "S14": "Uline", "S15": "Global Industrial", "S16": "Uline",
    "S17": "Global Industrial", "S18": "PartsSource", "S19": "Safety Emporium", "S20": "McMaster (dust vacuum)",
    "S21": "Uline", "S22": "Uline", "S23": "JMAC Supply", "S24": "Uline", "S25": "Safety sign seller", "S26": "Uline",
    "S27": "Uline", "S28": "Uline", "C6b": "80/20 Inc.", "H2c": "SendCutSend",
    "B1": "Global Industrial", "B2": "OSH Cut (fixturing plates)", "B3": "McMaster", "B4": "McMaster",
    "B5": "OSH Cut (fixturing plates)", "B6": "McMaster", "B7": "McMaster", "B8": "Woodcraft",
    "B9": "OSH Cut (fixturing plates)", "B10": "80/20 Inc.",
})
for _k, _v in {   # the same values as ftlib.py's NEW_VENDORS (ftlib's own update still wins when it runs)
    "Uline": ("US", (0, 1), (1, 3), "'ships today' (parts.csv S12-S16, S21-S28, read 2026-12-12); ground: estimate"),
    "Global Industrial": ("US", (1, 5), (2, 5), "'Ships within 1 Business Day' (S15) and 'Ships in 5 Business Days' "
                          "(S17's wires); ground: estimate"),
    "PartsSource": ("US", (1, 5), (2, 5), "no stock text read: estimate"),
    "Safety Emporium": ("US", (1, 5), (2, 5), "Met-L-X '1-3 business days'; the dustpan 'Usually Ships in 5 Business "
                        "Days' (parts.csv S19)"),
    "JMAC Supply": ("US", (1, 5), (2, 5), "no stock text (parts.csv S23): estimate"),
    "Safety sign seller": ("US", (1, 3), (2, 5), "not chosen (parts.csv S25): estimate"),
    "Woodcraft": ("Utah", (0, 1), (0, 2), "a stocked pack (parts.csv B8 on #409's branch): estimate"),
    "OSH Cut (fixturing plates)": ("Spanish Fork UT", (3, 4), (0, 0), "OSH Cut Standard ships Thu Dec 17 for a Monday "
                                   "order (lean/oshcut/lean_carts.csv), 3-4 business days; picked up in Spanish Fork "
                                   "on the ship day (no transit)"),
    "McMaster (dust vacuum)": V["McMaster"],
}.items():
    V.setdefault(_k, _v)
# Lines bought later, on a date the build sets (#364): parts.csv line -> (the task it follows, working days after it,
# why). Each is its own box, counted in the stage it upgrades once it is ordered, with no stage bar of its own.
LATER = {"M5": ("FT-1 FIRST BARS", 2, "FT-1's planned upgrade (#354): ordered after FT-1T3's first bars and a bench day "
                                      "that proves the line tube (the first working day after the milestone)")}
MANY_VENDORS = {"Building-loop parts"}   # #493: one parts.csv row bought from several vendors, each its own card order
SHIPS_NOT_BEFORE = {"MON1": np.datetime64("2026-12-28")}   # Digi-Key SC1220: 'In-Stock 0, 90 expected 28-Dec-2026'

# The stage each line is bought for (ft_progression.FIRST_STATE, with FT-1T3's lines split out of FT-1)
T3_LINES = {"H2b", "H4b", "G1b", "G2b", "G3b", "F1t", "F1e", "MON1b"}
SHOP = {"F2a", "F2b", "F2c", "F2d"}                       # internal shop time: no box


def stage_of(i, r):
    if i == "F1":
        return "S1"                   # the shop's stock: its first pieces are S1's (FIRST_STATE lists it under FT-0)
    for st, ids in FP.FIRST_STATE.items():
        if i in ids:
            return "FT-1T3" if i in T3_LINES else st
    if float(r["FT0"] or 0):
        return "FT-0"
    if float(r["FT1"] or 0):
        return "FT-1"
    return "FT-1V"


# The build-path task each line's arrival holds (ft_progression.py's names); other lines hold their stage's first task.
O2_TASK, RTC_TASK = FP.O2, FP.RTC
GATE = {
    "L1": "used optics chain arrives", "L3": "used optics chain arrives", "L4": "used optics chain arrives",
    "L5b": RTC_TASK, "C1": RTC_TASK, "F1": "McMaster stock and hardware",
    "S1": "safety parts and eyewear", "S2": "safety parts and eyewear", "S5": "safety parts and eyewear",
    "S6": "safety parts and eyewear", "L8b": "window, cover slides, beam dump (Edmund, Thorlabs)",
    "L9": "S2 FULL POWER INTO THE DUMP", "L10": "S2 FULL POWER INTO THE DUMP", "L10w": "S2 FULL POWER INTO THE DUMP", "E1": "enclosure arrives",
    "G5": O2_TASK, "S4": O2_TASK, "G6": O2_TASK, "G8": O2_TASK, "G1": "argon cylinder and regulator",
    "G2": "argon cylinder and regulator", "P1": "FT-0 hand-spread layers and pads", "M1d": "stages arrive",
    "M2": "stages arrive", "G1b": "argon for 86 L/min", "G2b": "argon for 86 L/min", "G3b": "argon for 86 L/min",
    "F1t": "FT-1T3 pieces made", "F1e": "T3 bore, wire EDM (outside)", "E2": "cube frame and plates arrive (PO)",
    "E3": "pump, KF parts, Pirani, feedthroughs", "E5": "pump, KF parts, Pirani, feedthroughs",
}
FIRST_TASK = {"S1": "S1 optics bench assembled", "S2": "box cut and fitted", "FT-0": "FT-0 assembled in the box",
              "FT-1": "FT-0 -> FT-1 upgrade", "FT-1T3": "FT-1T3 bed in, 86 L/min commissioning",
              "FT-1V": "FT-1 -> FT-1V transfer"}
MILESTONE = {"S1": "S1 guide-laser and scanner checks", "S2": "S2 FULL POWER INTO THE DUMP",
             "FT-0": "FT-0 FIRST TRACKS", "FT-1": "FT-1 FIRST COUPONS", "FT-1T3": "FT-1 FIRST BARS",
             "FT-1V": "FT-1V FIRST COUPONS (< 100 ppm)"}
LAST_TASK = {**MILESTONE, "FT-0": "FT-0 hand-spread layers and pads"}
O2_LOG = "FT-0 purge and heat (O2 log)"     # scenario C: FT-1V's lines are ordered when FT-0's O2 log is in


def gate_of(i, st):
    if i in GATE:
        return GATE[i]
    if i.startswith("MON"):
        return MILESTONE[st]          # monitoring is fitted while the stage commissions: it holds the milestone
    return FIRST_TASK[st]


def r500(x):
    return F.r500(x)


def money(lo, hi):
    if hi < 250:
        return "under $250"
    a, b = r500(lo), r500(hi)
    if a == b:
        return f"${b:,}"
    return f"up to ${b:,}" if a == 0 else f"${a:,}-{b:,}"


def wd_date(d):
    """The working day on which an offset of d working days from DAY0 falls (fractions round up)."""
    return np.busday_offset(DAY0, int(math.ceil(d - 1e-9)), roll="forward", holidays=HOLIDAYS)


def wd_of(date):
    return int(np.busday_count(DAY0, np.datetime64(date), holidays=HOLIDAYS))


def fmt(d):
    return str(d)


def nice(d):
    import datetime as dt
    x = dt.date.fromisoformat(str(d))
    return x.strftime("%a %b ") + str(x.day)


def lines():
    rows = list(csv.DictReader(open(FT / "parts.csv")))
    by = {r["id"]: r for r in rows}
    out = []
    for r in rows:
        i = r["id"]
        if i in SHOP:
            continue
        q = max(float(r["FT0"] or 0), float(r["FT1"] or 0), float(r["FT1V"] or 0))
        if i in LATER:                               # quantity 0 in every state: bought later, once (#364)
            q = 1.0
        if not q:
            continue
        st = "FT-1T3" if i in LATER else stage_of(i, r)
        if st == "FT-1V":
            q = float(r["FT1V"] or 0)
        lo, hi = q * float(r["unit_low"]), q * float(r["unit_high"])
        note = ""
        if i in FP.REPLACES:                         # H2b, G3b: FT-1T3 adds the difference to FT-0's H2, G3
            b = by[FP.REPLACES[i]]
            lo -= float(b["unit_low"])
            hi -= float(b["unit_high"])
            note = f"adds to {FP.REPLACES[i]} (the difference is bought)"
        if i == "L1":
            note = "L1's listing ended 2026-12-06: the mock buys an equal unit on day 0 (L1b is the listed fallback)"
        vk = VENDOR.get(i)
        if i in SHIPS_NOT_BEFORE:                    # a backordered line ships on its own, after the restock
            vk = vk + " (backorder)"
        if vk is None:                               # a line added after this table: match the vendor string
            vk = next((k for k in V if k.split(":")[0].lower() in r["vendor"].lower()), "McMaster")
        if i in LATER:
            note = LATER[i][2]
        out.append(dict(id=i, item=r["item"], vendor=vk, stage=st, gate="" if i in LATER else gate_of(i, st), qty=q,
                        lo=lo, hi=hi, note=note, later=i in LATER))
    return out


def plan():
    L = lines()
    # vendors over the card limit only because several stages' lines add up order one stage at a time, a week apart
    tot = {}
    for x in L:
        if x["stage"] != "FT-1V":
            tot[x["vendor"]] = tot.get(x["vendor"], 0.0) + x["hi"]
    for x in L:
        x["rel"] = x["stage"] == "FT-1V"             # ordered when FT-0's O2 log is in (scenario C)
        x["grp"] = 0
        if (not x["rel"] and tot[x["vendor"]] >= F.PO_LIMIT and not x["vendor"].startswith("eBay")
                and x["vendor"] not in MANY_VENDORS):
            x["grp"] = STAGGER[x["stage"]]
    # a box: one vendor, one order (a staggered vendor's stage order is its own box)
    boxes = {}
    for x in L:
        boxes.setdefault((x["vendor"], x["rel"], x["grp"]), []).append(x)
    for (vk, rel, grp), xs in boxes.items():
        po = sum(x["hi"] for x in xs) >= F.PO_LIMIT and vk not in MANY_VENDORS
        for x in xs:
            x["order_wd"] = 0 if po else grp         # an order still over the limit goes on a PO, requested on day 0
    for (vk, rel, grp), xs in boxes.items():
        owd = xs[0]["order_wd"]
        hi = sum(x["hi"] for x in xs)
        ch = "eBay" if vk.startswith("eBay") else ("PCard" if vk in MANY_VENDORS else ("PO" if hi >= F.PO_LIMIT else
                                                   ("internal" if vk == "Lab PC" else "PCard")))
        lead, trans = V[vk][1], V[vk][2]
        for x in xs:
            x["channel"] = ch
            po = PO_DAYS if ch == "PO" else (0, 0)
            for k, j in (("lo", 0), ("hi", 1)):
                out = owd + po[j]
                ship = out + lead[j]
                if x["id"] in SHIPS_NOT_BEFORE and not rel:
                    ship = max(ship, wd_of(SHIPS_NOT_BEFORE[x["id"]]))
                x["out_" + k], x["ship_" + k], x["arr_" + k] = out, ship, ship + trans[j]
    # the build path: ft_progression's scenario C, with each gating task held by its lines' arrivals
    tasks = {k: (v[0], list(v[1]), v[2], v[3]) for k, v in FP.tasks_for(SCENARIO).items()}
    held = {}
    for x in L:
        if not x["later"]:                           # a later purchase holds no task
            held.setdefault(x["gate"], []).append(x)
    for g, xs in held.items():
        rel = [x for x in xs if x["rel"]]
        a0 = [x for x in xs if not x["rel"]]
        if g in tasks and tasks[g][3] == "orders":            # an order task: its duration becomes the arrivals
            dur = (max(x["arr_lo"] for x in xs), max(x["arr_hi"] for x in xs))
            deps = [O2_LOG] if rel else []
            tasks[g] = (dur, deps, "arrivals: " + ", ".join(x["id"] for x in xs), "orders")
            continue
        if a0:
            st0 = a0[0]["stage"]
            n = f"{st0}'s bought parts in" if g == FIRST_TASK.get(st0) else f"{g}: parts in"
            tasks[n] = ((max(x["arr_lo"] for x in a0), max(x["arr_hi"] for x in a0)), [],
                        "arrivals: " + ", ".join(x["id"] for x in a0), "orders")
            tasks[g] = (tasks[g][0], tasks[g][1] + [n], tasks[g][2], tasks[g][3])
        if rel:
            n = f"{g}: FT-1V parts arrive"
            tasks[n] = ((max(x["arr_lo"] for x in rel), max(x["arr_hi"] for x in rel)), [O2_LOG],
                        "arrivals: " + ", ".join(x["id"] for x in rel), "orders")
            tasks[g] = (tasks[g][0], tasks[g][1] + [n], tasks[g][2], tasks[g][3])
    # the T3 bore goes to the wire-EDM shop once F1t's stock is in and the blank is sawn and drilled (1-2 days)
    if "T3 bore, wire EDM (outside)" in tasks:
        f1t = next((x for x in L if x["id"] == "F1t"), None)
        edm = next((x for x in L if x["id"] == "F1e"), None)
        if f1t and edm:
            for k in ("lo", "hi"):
                edm["out_" + k] = f1t["arr_" + k] + (1 if k == "lo" else 2)
                edm["ship_" + k] = edm["out_" + k] + V["Wire-EDM shop"][1][0 if k == "lo" else 1]
                edm["arr_" + k] = edm["ship_" + k] + V["Wire-EDM shop"][2][0 if k == "lo" else 1]
            edm["order_wd"] = edm["out_lo"]          # it is ordered when the blank goes to the shop
            tasks["T3 bore, wire EDM (outside)"] = ((edm["arr_lo"], edm["arr_hi"]), [], "F1t's stock, a blank, then the "
                                                    "wire-EDM shop's 1-3 weeks", "orders")
    f = F.forward({k: (v[0], v[1], v[2]) for k, v in tasks.items()})
    # FT-1V's lines: their offsets were relative to FT-0's O2 log
    for x in L:
        x["order_lo"] = x["order_hi"] = x["order_wd"]
        if x["rel"] or x["later"]:
            if x["later"]:                           # the working days after the task it follows (#364)
                after, wd, _ = LATER[x["id"]]
                base = (f[after][2] + wd, f[after][3] + wd)
            else:
                base = (f[O2_LOG][2], f[O2_LOG][3])
            x["order_lo"], x["order_hi"] = base
            for p in ("out", "ship", "arr"):
                x[p + "_lo"] += base[0]
                x[p + "_hi"] += base[1]
    return L, boxes, tasks, f


def write(L, boxes, tasks, f):
    OUT.mkdir(exist_ok=True)
    # orders.csv
    L.sort(key=lambda x: (x["arr_lo"], x["vendor"], x["id"]))
    with open(OUT / "orders.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "item", "vendor", "channel", "stage", "gates", "order_date", "out_date", "ship_date",
                    "arrival_date", "arrival_late", "cost_low", "cost_high", "cost", "note"])
        for x in L:
            w.writerow([x["id"], x["item"][:90], x["vendor"], x["channel"], x["stage"], x["gate"],
                        fmt(wd_date(x["order_lo"])), fmt(wd_date(x["out_lo"])), fmt(wd_date(x["ship_lo"])),
                        fmt(wd_date(x["arr_lo"])), fmt(wd_date(x["arr_hi"])), r500(x["lo"]), r500(x["hi"]),
                        money(x["lo"], x["hi"]), x["note"]])
    # boxes.csv, by arrival (early case), with the running total
    B = []
    for (vk, rel, grp), xs in boxes.items():
        lo, hi = sum(x["lo"] for x in xs), sum(x["hi"] for x in xs)
        a_lo, a_hi = max(x["arr_lo"] for x in xs), max(x["arr_hi"] for x in xs)
        B.append(dict(vendor=vk, channel=xs[0]["channel"], ids=" ".join(x["id"] for x in xs),
                      order=min(x["order_lo"] for x in xs), out=min(x["out_lo"] for x in xs),
                      ship=max(x["ship_lo"] for x in xs), arr=a_lo, arr_hi=a_hi, lo=lo, hi=hi,
                      stage=min((x["stage"] for x in xs), key=STAGES.index),
                      stages=" ".join(sorted({x["stage"] for x in xs}, key=STAGES.index)),
                      items="; ".join(x["item"].split(":")[0].split(",")[0][:48] for x in xs)))
    B.sort(key=lambda b: (b["arr"], STAGES.index(b["stage"]), b["vendor"]))
    clo = chi = 0.0
    with open(OUT / "boxes.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "vendor", "channel", "order_date", "out_date", "ship_date", "arrival_date", "arrival_late",
                    "first_stage", "stages", "ids", "items", "cost_low", "cost_high", "cost", "total_low",
                    "total_high", "total", "display"])
        for n, b in enumerate(B, 1):
            clo += b["lo"]
            chi += b["hi"]
            b["total"] = (clo, chi)
            d = wd_date(b["arr"])
            disp = (f"{nice(d)}: {b['vendor'].replace('eBay: ', 'eBay, ')} ({b['channel']}), {b['ids']}: "
                    f"{money(b['lo'], b['hi'])}; total so far {money(clo, chi)}")
            w.writerow([n, b["vendor"], b["channel"], fmt(wd_date(b["order"])), fmt(wd_date(b["out"])),
                        fmt(wd_date(b["ship"])), fmt(d), fmt(wd_date(b["arr_hi"])), b["stage"], b["stages"], b["ids"],
                        b["items"], r500(b["lo"]), r500(b["hi"]), money(b["lo"], b["hi"]), r500(clo), r500(chi),
                        money(clo, chi), disp])
    # stages.csv
    shop = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv")) if r["id"] in SHOP}
    S = []
    for st in STAGES:
        t0, t1 = FIRST_TASK[st], LAST_TASK[st]
        mine = [x for x in L if x["stage"] == st and not x["later"]]
        late = max(mine, key=lambda x: x["arr_lo"])  # the latest arrival among the lines bought for this stage
        deps = tasks[t0][1]
        binding = max(deps, key=lambda d: f[d][2]) if deps else ""
        committed = [x for x in L if STAGES.index(x["stage"]) <= STAGES.index(st)
                     and (not x["later"] or x["order_lo"] <= f[t1][2])]   # a later purchase once it is ordered
        arrived = [x for x in L if x["arr_lo"] <= f[t1][2]]
        S.append(dict(stage=st, gated_by=f"{late['id']} ({late['vendor']}), in {fmt(wd_date(late['arr_lo']))}",
                      binding=binding, start=fmt(wd_date(f[t0][0])), start_late=fmt(wd_date(f[t0][1])),
                      finish=fmt(wd_date(f[t1][2])), finish_late=fmt(wd_date(f[t1][3])),
                      milestone=MILESTONE[st], milestone_date=fmt(wd_date(f[MILESTONE[st]][2])),
                      milestone_late=fmt(wd_date(f[MILESTONE[st]][3])),
                      bought_low=sum(x["lo"] for x in committed), bought_high=sum(x["hi"] for x in committed),
                      arrived_low=sum(x["lo"] for x in arrived), arrived_high=sum(x["hi"] for x in arrived),
                      t0=f[t0][0], t1=f[t1][2], t1_hi=f[t1][3], t0_hi=f[t0][1]))
    # shop time (internal, BYU's shop rate): F2a to FT-0, F2b to FT-1, F2d for FT-1T3's pieces, F2c to FT-1V
    sh = {"S1": None, "S2": None, "FT-0": ("F2a",), "FT-1": ("F2b",), "FT-1T3": ("F2b", "F2d"), "FT-1V": ("F2c", "F2d")}
    with open(OUT / "stages.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["stage", "latest_gating_arrival", "start_waits_on", "start", "start_late", "finish", "finish_late",
                    "milestone", "milestone_date", "milestone_late", "bought_through_stage", "arrived_by_finish",
                    "shop_time_through_stage"])
        for s in S:
            ids = sh[s["stage"]]
            sl = sum(float(shop[i]["unit_low"]) for i in ids) if ids else 0.0
            shh = sum(float(shop[i]["unit_high"]) for i in ids) if ids else 0.0
            s["shop"] = money(sl, shh) if ids else "in FT-0's"
            w.writerow([s["stage"], s["gated_by"], s["binding"], s["start"], s["start_late"], s["finish"],
                        s["finish_late"], s["milestone"], s["milestone_date"], s["milestone_late"],
                        money(s["bought_low"], s["bought_high"]), money(s["arrived_low"], s["arrived_high"]), s["shop"]])
    return B, S


def gantt(L, B, S, tasks, f):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    # stage identity: the reference categorical palette's first six slots, in order (validated, light mode)
    col = dict(zip(STAGES, ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17")))
    ink, ink2, grid, po_c = "#191919", "#666666", "#e6e6e6", "#b9b9b9"
    D = lambda d: mdates.date2num(np.datetime64(wd_date(d), "D").astype("datetime64[D]").astype(object))  # noqa: E731
    rows = []
    for st in STAGES:
        rows.append(("stage", st, None))
        for b in [b for b in B if b["stage"] == st]:
            rows.append(("box", st, b))
    n = len(rows)
    fig, ax = plt.subplots(figsize=(13.5, 0.25 * n + 1.9))
    for i, (kind, st, b) in enumerate(rows):
        y = i
        if kind == "stage":
            s = next(s for s in S if s["stage"] == st)
            x0, x1, x1h = D(s["t0"]), D(s["t1"]) + 1, D(s["t1_hi"]) + 1
            ax.barh(y, x1 - x0, left=x0, height=0.62, color=col[st], zorder=3)
            ax.barh(y, x1h - x1, left=x1, height=0.62, color=col[st], alpha=0.28, zorder=3)
            ax.text(x1h + 1.0, y, f"{st}: {nice(wd_date(s['t0']))} to {nice(wd_date(s['t1']))} "
                    f"(late case {nice(wd_date(s['t1_hi']))})", va="center", ha="left", fontsize=8, color=ink,
                    weight="bold")
            if i:
                ax.axhline(y - 0.5, color="#cfcfcf", lw=0.8, zorder=1)
            continue
        o, out, ship, arr = D(b["order"]), D(b["out"]), D(b["ship"]), D(b["arr"]) + 1
        if out > o:
            ax.barh(y, out - o, left=o, height=0.34, color=po_c, hatch="////", edgecolor="white", lw=0, zorder=3)
        ax.barh(y, max(ship - out, 0.35), left=out, height=0.34, color=col[st], alpha=0.35, zorder=3)
        ax.barh(y, max(arr - ship, 0.35), left=ship, height=0.34, color=col[st], zorder=3)
        ax.text(arr + 0.6, y, f"{b['vendor'].replace('eBay: ', 'eBay, ')} ({b['channel']}) {money(b['lo'], b['hi'])}",
                va="center", ha="left", fontsize=6.8, color=ink2)
    ax.set_yticks(range(n))
    ax.set_yticklabels([st if k == "stage" else "   " + b["ids"][:34] for k, st, b in rows], fontsize=7)
    for t, (k, st, b) in zip(ax.get_yticklabels(), rows):
        if k == "stage":
            t.set_weight("bold")
            t.set_color(ink)
        else:
            t.set_color(ink2)
    ax.invert_yaxis()
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.tick_params(axis="x", labelsize=7.5, colors=ink2)
    ax.grid(axis="x", color=grid, lw=0.7, zorder=0)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd")
    for h in HOLIDAYS:
        x = mdates.date2num(np.datetime64(h).astype(object))
        ax.axvspan(x, x + 1, color="#f0f0f0", zorder=0)
    x0 = mdates.date2num(DAY0.astype(object))
    xmax = max(D(s["t1_hi"]) for s in S) + 34
    ax.set_xlim(x0 - 1, xmax)
    ax.set_ylim(n - 0.45, -0.6)
    ax.set_title(f"Fast track: mock orders and arrivals from an order day of {nice(DAY0)}, 2026\n", fontsize=11,
                 loc="left", color=ink, weight="bold")
    ax.text(0.0, 1.004, "Each vendor's box sits under the stage it gates: PO processing (hatched), the vendor's lead time "
            "(pale), transit (solid). Each stage: early start to finish (solid), then to its late finish (pale).",
            transform=ax.transAxes, fontsize=8.2, color=ink2, va="bottom", ha="left")
    hand = [Patch(facecolor=col[s], label=s) for s in STAGES] + [
        Patch(facecolor=po_c, hatch="////", edgecolor="white", label="PO processing"),
        Patch(facecolor="#999999", alpha=0.35, label="vendor lead time"), Patch(facecolor="#999999", label="transit"),
        Patch(facecolor="#999999", alpha=0.28, label="stage, late case")]
    ax.legend(handles=hand, fontsize=7.2, ncol=10, loc="upper center", bbox_to_anchor=(0.5, -0.018), frameon=False)
    fig.text(0.01, 0.004, "Working days: weekends and Dec 24, 25, 31, Jan 1 and 18 (shaded) are off. Costs rounded to the "
             "nearest $500. Build durations from ft_progression.py (scenario C). Estimates; see out/schedule.md.",
             fontsize=7, color=ink2)
    fig.tight_layout(rect=(0, 0.012, 1, 1))
    fig.savefig(OUT / "gantt.png", dpi=110)
    fig.savefig(OUT / "gantt.svg")
    plt.close(fig)


def schedule_md(L, B, S, tasks, f):
    md = ["# Mock orders and arrivals (`mock_orders.py`)", "",
          f"A mock, not a plan anyone has approved: every order goes out from one order day, **{nice(DAY0)}, 2026** "
          "(the repo names no date, so this is the Monday after the branch, 2026-12-10), and each box arrives on its "
          "vendor's own lead time plus transit. Chart: [`gantt.png`](gantt.png) ([svg](gantt.svg)). Data: "
          "[`orders.csv`](orders.csv) (one row a line), [`boxes.csv`](boxes.csv) (one row a box, with the running "
          "total), [`stages.csv`](stages.csv).", "", "![Mock orders and arrivals](gantt.png)", "",
          "## Stages", "",
          "| Stage | Its last line in | Start waits on | Start | Finish (late case) | Milestone | Bought through the stage | Arrived by its finish |",
          "|---|---|---|---|---|---|---|---|"]
    for s in S:
        md.append(f"| {s['stage']} | {s['gated_by']} | {s['binding']} | {s['start']} | {s['finish']} ({s['finish_late']}) "
                  f"| {s['milestone']}: {s['milestone_date']} ({s['milestone_late']}) | "
                  f"{money(s['bought_low'], s['bought_high'])} | {money(s['arrived_low'], s['arrived_high'])} |")
    tl, th = B[-1]["total"]
    md += ["", f"**Everything bought, S1 to FT-1V: {money(tl, th)}** (purchases; BYU shop time is extra: parts.csv "
           "F2a-F2d, in `stages.csv`).", "",
           "## Boxes, in the order they arrive", "",
           "| # | Arrives (late case) | Vendor | Channel | Goes out | Lines | For | Cost | Total so far |",
           "|---:|---|---|---|---|---|---|---:|---:|"]
    for n, b in enumerate(B, 1):
        md.append(f"| {n} | {fmt(wd_date(b['arr']))} ({fmt(wd_date(b['arr_hi']))}) | {b['vendor']} | {b['channel']} | "
                  f"{fmt(wd_date(b['out']))} | {b['ids']} | {b['stages']} | {money(b['lo'], b['hi'])} | "
                  f"{money(*b['total'])} |")
    md += ["", "## Assumptions", "",
           f"- **Order day** {DAY0} (a Monday). Everything S1 to FT-1T3 needs is ordered that day (README §3.10). "
           "FT-1V's lines (the cube, its pump and feedthroughs, the X-LSM100B, the Ø50.8 window) are ordered when FT-0's "
           "O2 log is in, as in `ft_progression.py`'s scenario C, which also puts both Zaber stages on one PO, as "
           "parts.csv does (M2 is the X-VSR20A). "
           "The doser line on its fixed bridge (M5, #354; about $1,000) is FT-1's planned upgrade, bought later: ordered "
           "the second working day after FT-1T3's first bars (a bench day proves the line tube first), in its own box, "
           "with no stage bar of its own; it counts in what is bought once it is ordered.",
           f"- **Channels.** eBay listings are their own boxes (whether a BYU card may pay eBay is day0/ §4's open "
           f"question). A box of ${F.PO_LIMIT:,.0f} or more at the high price is a PO (BYU's card limit, "
           f"fast_track.py), which waits {PO_DAYS[0]}-{PO_DAYS[1]} working days before it goes out (capstone.byu.edu's "
           "'10-14 days', as fast_track.py counts them). A vendor over the limit only because several stages' lines add "
           "up (McMaster, Thorlabs) orders a stage at a time, a week apart (S1 and S2 on day 0, FT-0 on day 5, FT-1 and "
           "FT-1T3 on day 10), as README §3 suggests for McMaster. A stage's order still over the limit (McMaster's "
           "FT-0 lines, at the high prices) goes on a PO requested on day 0, or on BYU's McMaster account if it has one "
           "(not checked), which would bring it in a week sooner. Everything else goes on a card on day 0.",
           "- **Lines bought for a stage** follow `ft_progression.FIRST_STATE`, with FT-1T3's lines (H2b, H4b, G1b, "
           "G2b, G3b, F1t, F1e, MON1b) split out of FT-1's. H2b and G3b add to FT-0's H2 and G3, so only the difference "
           "is bought. Quantities are the most any state uses. Options with no quantity (L1b, L2, L5, L9b, M1, M1b, "
           "M2b, G1c, MON10) are not ordered.",
           "- **What a box holds up.** A line holds its stage's first task (S1: the optics bench assembled; S2: the box "
           "cut and fitted; FT-0: assembled in the box; FT-1: the upgrade; FT-1T3: the bed in; FT-1V: the transfer), "
           "except: the laser chain, RTC4, McMaster stock, safety parts, window, enclosure, O2 analyzers, argon, stages, "
           "T3 argon, cube and pump hold the tasks `ft_progression.py` already gives them; the beam dump (L9) and the "
           "building-water loop (L10w; #493: the chiller L10 until 2026-12-16) hold S2's full-power test; the glovebox (P1) holds FT-0's powder step; monitoring lines hold "
           "their stage's milestone, since they are fitted while it commissions.",
           "- **Stages overlap where `ft_progression.py` lets them:** FT-1's upgrade starts once FT-0's O2 log is in and "
           "the stages are here, so it runs alongside FT-0's first tracks and hand-spread pads; FT-1's powder layers "
           "wait for FT-0's first tracks.",
           "- **Build durations** are `ft_progression.py`'s: shop days from `fab/out/hours.json` at 8 (early) to 5 "
           "(late) shop hours a working day, and its assembly and commissioning estimates. Approvals (LSO, EHS) and the "
           "laser's circuit start on day 0, as there.",
           "- **Working days:** weekends, Dec 24-25, Dec 31-Jan 1 and Jan 18 (MLK Day) are off for vendors, carriers "
           "and BYU alike. Zaber says its lead times 'may be longer than advertised until Jan 4, 2027'; the late case's "
           "5-day lead is the only allowance for that.",
           "- **Early and late:** each date is the early case (low lead and transit, 8 shop hours a day); the late "
           "case (high ends, 5 shop hours a day) is in brackets.",
           "", "### Lead time and transit by vendor (working days)", "",
           "| Vendor | From | Lead | Transit | Basis |", "|---|---|---|---|---|"]
    used = sorted({x["vendor"] for x in L})
    for k in used:
        reg, lead, tr, basis = V[k]
        md.append(f"| {k} | {reg} | {lead[0]}-{lead[1]} | {tr[0]}-{tr[1]} | {basis} |")
    md += ["", "### Watch items the mock turns up", "",
           "- **The beam dump (L9) gates S2's full-power test:** EKSMA's 990-0820 read 'Out of stock', and its restock "
           "time is an estimate here. An in-stock dump would take S2's finish back to its other gates.",
           "- **The layer camera (MON1):** Digi-Key showed SC1220 at 0 with 90 due on 2026-12-28; another seller or "
           "the HQ camera from the lab's stock avoids the wait.",
           "- **S5's D4DS-K1 key:** Digi-Key showed no stock figure and a 15-week manufacturer lead time; the mock assumes "
           "it ships with the rest of the Digi-Key box. Check on day 0.",
           "- **L1, the laser:** its listing ended on 2026-12-06. The mock assumes an equal unit is bought on day 0; "
           "until then S1 has no laser.",
           "- **The shop over the winter break:** if BYU's shop closes between semesters, every shop-gated task after "
           "S1 slips by the days it is closed."]
    (OUT / "schedule.md").write_text("\n".join(md) + "\n")


def main():
    L, boxes, tasks, f = plan()
    B, S = write(L, boxes, tasks, f)
    gantt(L, B, S, tasks, f)
    schedule_md(L, B, S, tasks, f)
    for s in S:
        print(f"{s['stage']:7s} start {s['start']} ({s['start_late']})  finish {s['finish']} ({s['finish_late']})  "
              f"gated by {s['gated_by']}  waits on {s['binding']}")
    print("total", money(*B[-1]["total"]), "boxes", len(B))


if __name__ == "__main__":
    main()
