"""Desktop LPBF built mostly at BYU: what fits in $35,000 of purchases (issue 435).

The front's evaluator (../front/evaluate.py; PR 396, synthesis PR 423) with four changes:

- make-at-BYU levels: BYU-built recoater and piston stages, the frame cut and tapped at BYU, generic heater
  cartridges, lean controls from the controls run's own options, and the made parts and T3 pieces machined in BYU's
  shops (the front's own ``byu_shop`` routes);
- the lab's owned equipment (``inventory.csv``) at $0. An owned line stays in the bill, priced at $0, so the safety
  gate still sees it. An owned item that still needs a check (a nameplate, a fit test) also counts at $0 in the
  "checked" level, and its bought price moves to the high end: the design keeps the item either way (owned if the
  check passes, bought if not), so the gate's result does not depend on the check, only the price does;
- a purchases-only price: parts, material, outsourced work, shop charges, argon and powder for commissioning and the
  first print, sales tax where BYU pays it, and shipping. Labor is counted in hours, and weeks come from a schedule
  that runs on student hours (``student_schedule``);
- the safety gate (../safety/gate.py through ../front/gatelink.py) is called as it is on every design.

    python byu.py            # the knee of the front, then the same machine built at BYU, line by line
"""
from __future__ import annotations

import copy
import csv
import datetime
import json
import math
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FRONT = HERE.parent / "front"
sys.path.insert(0, str(FRONT))

import ftlib  # noqa: E402
import space as S  # noqa: E402
import evaluate as E  # noqa: E402
import gatelink as GLK  # noqa: E402
from space import Level, line, vendor  # noqa: E402
from ftlib import LC, MO  # noqa: E402

BUDGET = 35000.0
FIRST_PRINT_BUILDS = 1          # argon and powder: commissioning and the first print (the request), not five builds
TAX = E.TAX                     # 7.45 %, Provo
BYU_TAX_LIMIT = 1000.0          # BYU shows its exemption certificate on purchases of $1,000 or more (see README)
MOTION = "Motion parts (Amazon, StepperOnline, Misumi)"
OWNED_VENDOR = "lab (owned)"
vendor(MOTION, (0, 2), (2, 5), "in stock; ground shipping to Provo (estimate)")
vendor(OWNED_VENDOR, (0, 0), (0, 0), "already in the lab (inventory.csv)")
vendor("80/20 Inc. (uncut sticks)", (1, 3), (2, 5), "stock lengths ship from Indiana (estimate)")
vendor("Heater cartridges (generic)", (0, 2), (2, 5), "3D-printer heater cartridges, in stock (estimate)")
vendor("MISUMI (LX actuator)", (8, 12), (2, 4), "bed-recoater run: 14 days (estimate)")
LC.SHIP_EST.update({OWNED_VENDOR: (0, 0), MOTION: (0, 25), "80/20 Inc. (uncut sticks)": (40, 120),
                    "Heater cartridges (generic)": (0, 10), "MISUMI (LX actuator)": (15, 40)})

STAGE_PARTS_SRC = "byu-built/stage_parts.csv"
BR_SRC = "desktop-lpbf/pareto/bed-recoater/options.csv"
CTL_SRC = "desktop-lpbf/pareto/controls/options.csv"


def _price(group, default):
    """(low, high) of a subassembly's bought parts from stage_parts.csv (the pricing sub-run), else the default."""
    p = HERE / "stage_parts.csv"
    if not p.exists():
        return default
    lo = hi = 0.0
    found = False
    for r in csv.DictReader(open(p)):
        if r.get("group") == group and r.get("ext_low_usd") not in (None, ""):
            lo += float(r["ext_low_usd"])
            hi += float(r["ext_high_usd"])
            found = True
    return (lo, hi) if found else default


# ---------------------------------------------------------------------------------------------------------------
# Make-at-BYU levels
# ---------------------------------------------------------------------------------------------------------------
# Hours are a trained person's (low, expected, high); student_schedule() adds the learning penalty.
RC_BELT = _price("A1", (190.0, 330.0))
RC_SCREW = _price("A2", (220.0, 360.0))
PS_SCREW = _price("B", (230.0, 420.0))


def recoater_levels():
    drop = ("M1d", "M1e", "ZU1")
    belt = line("RC-B", 1, "FT-1", "BYU-built recoater stage, belt drive: MGN12H rail and block, NEMA 17 stepper, GT2 "
                "belt, pulleys and idler, Trinamic driver with stall detection, controller, inductive home switch, "
                "cable through JB1's gland (made pieces from F1's stock)", MOTION, *RC_BELT,
                "in place of the Zaber X-LSM150B (M1d): the hopper and spreader ride a carriage on one rail",
                f"{STAGE_PARTS_SRC} group A1", gate="stages arrive", status="quote")
    screw = line("RC-S", 1, "FT-1", "BYU-built recoater stage, ball screw: SFU1204 with BK10/BF10 supports, MGN12H "
                 "rail, NEMA 17, coupler, Trinamic driver with stall detection, controller, home switch, cable "
                 "(made pieces from F1's stock)", MOTION, *RC_SCREW,
                 "in place of the Zaber X-LSM150B (M1d)", f"{STAGE_PARTS_SRC} group A2", gate="stages arrive",
                 status="quote")
    lx = line("RC-LX", 1, "FT-1", "MISUMI LX ball-screw actuator, 150 mm, with an Oriental Motor class stepper, "
              "driver and controller (bed-recoater run BR-RS-LX)", "MISUMI (LX actuator)", 987.72, 1702.72,
              "a bought stage in place of the Zaber", f"{BR_SRC} BR-RS-LX (price an estimate there)",
              gate="stages arrive", status="estimate")
    return [
        Level("recoater", "zaber", "Zaber X-LSM150B (as drawn)", (), (), dict(hours=(0.0, 0.0, 0.0), byu_built=False),
              "quote", "desktop-lpbf/fast-track/parts.csv M1d"),
        Level("recoater", "byu_belt", "BYU-built belt stage on an MGN12 rail", drop, (belt,),
              dict(hours=(16.0, 26.0, 40.0), byu_built=True, repeat_um=(20, 50), speed_mm_s=(100, 300)), "estimate",
              f"{STAGE_PARTS_SRC} A1; hours: CAD 6-12, brackets 3-6, assembly 3-6, ftctl backend 4-16 "
              "(controls run CTL-SW-STAGE-LX: 12 h)"),
        Level("recoater", "byu_screw", "BYU-built ball-screw stage on an MGN12 rail", drop, (screw,),
              dict(hours=(18.0, 28.0, 42.0), byu_built=True, repeat_um=(5, 15), speed_mm_s=(50, 150)), "estimate",
              f"{STAGE_PARTS_SRC} A2; hours as the belt stage, plus 2 h for the screw's alignment"),
        Level("recoater", "misumi_lx", "MISUMI LX ball-screw actuator (bought)", drop, (lx,),
              dict(hours=(8.0, 14.0, 20.0), byu_built=False, repeat_um=(5, 5)), "estimate",
              f"{BR_SRC} BR-RS-LX: 14 h (wiring, switches, homing, firmware)"),
    ]


def piston_levels():
    screw = line("PS-S", 1, "FT-1", "BYU-built piston stage: SFU1204 ball screw with BK10/BF10 supports, two MGN12H "
                 "rails, NEMA 17 with a 5:1 gearbox, coupler, Trinamic driver with stall detection, home switch, a "
                 "0.001 mm indicator for the step check (plates from F1's stock)", MOTION, *PS_SCREW,
                 "in place of the Thorlabs KMTS50E/M (TH1, TH2)", f"{STAGE_PARTS_SRC} group B", gate="stages arrive",
                 status="quote")
    lx = line("PS-LX", 1, "FT-1", "MISUMI LX ball-screw actuator, 50 mm, vertical, with a stepper, driver and "
              "controller (bed-recoater run BR-Z-LX)", "MISUMI (LX actuator)", 1113.27, 1833.27,
              "a bought stage in place of the Thorlabs", f"{BR_SRC} BR-Z-LX (price an estimate there)",
              gate="stages arrive", status="estimate")
    return [
        Level("piston", "byu_screw", "BYU-built ball-screw piston stage", ("TH1", "TH2"), (screw,),
              dict(rating_N=300.0, load_pct=(7, 11), changes_h=(0.0, 0.0), hours=(18.0, 30.0, 45.0), byu_built=True),
              "estimate", f"{STAGE_PARTS_SRC} B; load from {BR_SRC} worst_load_N_by_plate (D40 20.3 N, T3 33.1 N)"),
        Level("piston", "misumi_lx", "MISUMI LX ball-screw actuator (bought)", ("TH1", "TH2"), (lx,),
              dict(rating_N=150.0, load_pct=(14, 22), changes_h=(0.0, 0.0), hours=(8.0, 14.0, 20.0), byu_built=False),
              "estimate", f"{BR_SRC} BR-Z-LX"),
    ]


def frame_src_levels():
    lo, hi = _price("C", (560.0, 760.0))
    e4b = line("E4b", 1, "S1", "Scan-head frame from 80/20's uncut sticks, cut and end-tapped at BYU: 30-3030 and "
               "45-4545 sticks, 26 x 30-4302 brackets, T-nuts and screws, 2 x 30-2565; the 8 14014 pivots made at BYU "
               "from 1/2 in. 6061 (F1's stock)", "80/20 Inc. (uncut sticks)", lo, hi,
               "in place of E4 (cut to length by 80/20): the same sections, so the frame FEA holds",
               f"{STAGE_PARTS_SRC} group C; E4's own 80/20 list read 2026-12-10 (parts.csv E4)", gate="S1's bought parts in",
               status="quote")
    return [
        Level("frame_src", "cut_8020", "frame cut and tapped by 80/20 (as drawn)", (), (), dict(hours=(0.0, 0.0, 0.0)),
              "quote", "desktop-lpbf/fast-track/parts.csv E4"),
        Level("frame_src", "cut_byu", "frame cut and tapped at BYU from uncut sticks", ("E4",), (e4b,),
              dict(hours=(6.0, 10.0, 16.0)), "estimate", "20 saw cuts and deburrs, 8 end taps, 8 pivots milled "
              "from plate (estimate)"),
    ]


def heater_levels():
    lo, hi = _price("D", (3.0, 8.0))      # a cartridge
    out = [Level("heater", "lulzbot", "LulzBot 24 V 50 W cartridges (as drawn)", (), (), {}, "quote",
                 "desktop-lpbf/fast-track/parts.csv H1")]
    gen = []
    for i, q, g in (("H1", 6, None), ("H1t3", 8, "FT-1T3 bed in, 86 L/min commissioning")):
        gen.append(line(i, q, "FT-0" if i == "H1" else "FT-1T3", f"Generic 24 V 50 W Ø6 x 20 mm cartridge heaters "
                        f"({q}), bought with spares", "Heater cartridges (generic)", q * lo * 1.5, q * hi * 1.5,
                        "in place of LulzBot's: the same size and rating; 50 % spares", f"{STAGE_PARTS_SRC} group D",
                        gate=g, status="quote"))
    out.append(Level("heater", "generic", "generic 24 V 50 W cartridges with spares", (), tuple(gen),
                     dict(replace=("H1", "H1t3")), "quote", f"{STAGE_PARTS_SRC} group D"))
    return out


# Lean controls from the controls run (both its "safety run's cheaper pick"; the gate reads the same kinds of device):
# the Dold LG5925 safety relay in place of the G9SE-201, the IDEM INCH tongue switches in place of the D4NS-2CF.
LEAN_CTL = {"S1": (867.71, 884.71, "Safety relay (Dold LG5925, manual start) with the IDEC station, E-stop, key, "
                   "reset and stack light (controls run CTL-SAFE-LG5925)", f"{CTL_SRC} CTL-SAFE-LG5925"),
            "S5": (154.44 - 32.0, 184.44 - 32.0, "IDEM INCH-3-223001 tongue switches with keys (2) (controls run "
                   "CTL-ILK-INCH, less S6's bimetal switches priced apart)", f"{CTL_SRC} CTL-ILK-INCH")}


def cab_levels():
    return [Level("cab", "as_drawn", "G9SE-201 relay and D4NS-2CF switches (as drawn)", (), (), {}, "quote",
                  "desktop-lpbf/fast-track/parts.csv S1, S5"),
            Level("cab", "lean", "Dold LG5925 relay and IDEM INCH switches (the safety run's cheaper picks)", (), (),
                  dict(replace=LEAN_CTL), "quote", f"{CTL_SRC} CTL-SAFE-LG5925, CTL-ILK-INCH")]


def owned_levels():
    return [Level("owned", "none", "buy everything (as the front)", (), (), {}, "quote", ""),
            Level("owned", "fits", "owned equipment that fits as it is counts at $0", (), (), {}, "quote",
                  "inventory.csv"),
            Level("owned", "checked", "also owned equipment that needs a check (nameplate, fit test) at $0; its "
                  "bought price in the high end", (), (), {}, "estimate", "inventory.csv")]


def tax_levels():
    return [Level("tax", "paid", "7.45 % on every purchase (as the front)", (), (), {}, "quote", "lean/prices.csv"),
            Level("tax", "byu", "BYU's exemption: no tax on purchase orders and on orders of $1,000 or more; card "
                  "orders under $1,000 taxed", (), (), {}, "estimate", "BYU Financial Services, sales tax pages"),
            Level("tax", "exempt", "no tax on anything (every seller has BYU's certificate)", (), (), {}, "estimate",
                  "BYU Financial Services, sales tax pages")]


NEW_VARS = ["recoater", "frame_src", "heater", "cab", "owned", "tax"]


def install():
    """Add the make-at-BYU variables and levels to the front's space (idempotent)."""
    if "recoater" in S.LEVELS:
        return
    for lv_ in (recoater_levels() + frame_src_levels() + heater_levels() + cab_levels() + owned_levels()
                + tax_levels()):
        S.LEVELS.setdefault(lv_.var, {})[lv_.id] = lv_
    for lv_ in piston_levels():
        S.LEVELS["piston"][lv_.id] = lv_
    for v in NEW_VARS:
        if v not in S.ORDER:
            S.ORDER.append(v)


# ---------------------------------------------------------------------------------------------------------------
# The lab's owned equipment
# ---------------------------------------------------------------------------------------------------------------
def load_owned():
    """{line id: (counts_as, item, source, check)} from inventory.csv: "fits" if it is owned and fits as it is,
    "check" if it is owned but still needs a check before it counts (the check is given)."""
    p = HERE / "inventory.csv"
    out = {}
    if not p.exists():
        return out
    for r in csv.DictReader(open(p)):
        if r.get("status") != "owned":
            continue
        ids = [x.strip() for x in (r.get("bom_lines") or "").replace(";", ",").split(",") if x.strip()]
        scen = r.get("counts_as", "").strip()
        if scen not in ("fits", "check"):
            continue
        for i in ids:
            out[i] = (scen, r.get("item", ""), r.get("source", ""), r.get("check", ""))
    return out


OWNED = load_owned()


# ---------------------------------------------------------------------------------------------------------------
# Lines: the front's, with the BYU levels' replacements and the owned lines at $0
# ---------------------------------------------------------------------------------------------------------------
_REAL_LINES_FOR = E.lines_for


def lines_for(d):
    L = _REAL_LINES_FOR(d)
    # a level that replaces lines keeps their ids (the front's own safety rules look for S1 and S5 by id)
    cab = S.LEVELS["cab"][d.get("cab", "as_drawn")].meta.get("replace", {})
    for x in L:
        if x["id"] in cab:
            lo, hi, item, src = cab[x["id"]]
            x.update(lo=lo, hi=hi, exp=(lo + hi) / 2, item=item, source=src, group="cab")
    rep = S.LEVELS["heater"][d.get("heater", "lulzbot")].meta.get("replace", ())
    if rep:
        new = {x["id"]: x for x in L if x.get("group") == "heater"}
        L = [x for x in L if not (x["id"] in rep and x.get("group") != "heater")]
        if d.get("bed") not in ("t3", "d40_then_t3"):
            L = [x for x in L if x["id"] != "H1t3"]
        _ = new
    zaber_left = d.get("recoater", "zaber") == "zaber" or d.get("piston") == "zaber_vsr20a"
    if not zaber_left:
        L = [x for x in L if x["id"] not in ("C5a", "ZU1")]
    scen = d.get("owned", "none")
    for x in L:
        o = OWNED.get(x["id"])
        if o and (scen == "checked" or (scen == "fits" and o[0] == "fits")):
            x.update(bought=(x["lo"], x["hi"]), lo=0.0, hi=0.0, exp=0.0, vendor=OWNED_VENDOR, freight=(0.0, 0.0),
                     owned=o[0], source=f"owned: {o[2]}", status="owned")
    return L


E.lines_for = lines_for


def owned_checks(d, L):
    """The checks the "checked" level rests on, and the bought price (high) if they fail."""
    xs = [x for x in L if x.get("owned") == "check"]
    return [f"{x['id']}: {OWNED[x['id']][3]}" for x in xs], sum(x["bought"][1] for x in xs)


# ---------------------------------------------------------------------------------------------------------------
# Purchases only
# ---------------------------------------------------------------------------------------------------------------
PURCHASE_KEYS = ("Bought parts", "Freight inside", "Made parts", "Filament", "Argon", "AlSi10Mg powder",
                 "Powder's hazmat freight", "Consumables", "Shipping not in the listings", "Safety gate's fixes",
                 "Filter-change bag-out kit", "Cabinet power supplies")
TOOLING = (150.0, 300.0, 500.0)   # end mills, taps, inserts and saw blades for BYU's machining (estimate)


def _row(rows, key):
    for r in rows:
        if r[0].startswith(key):
            return r
    return None


def made_orders(d, r):
    """The made parts' outside orders as (vendor, usd): the route's own, then the T3 pieces'."""
    rkey, _ = E.route_of(d)
    v = E.ROUTES[rkey]
    out = []
    if rkey.startswith("v1"):
        for vk, o in (v.get("orders") or {}).items():
            out.append((vk, (o["lo"] + o["hi"]) / 2))
    else:
        B = E.BASE["M"]
        osh = B["fresh"][2][0] if B["fresh"] else v["osh"]
        out.append(("OSH Cut", osh))
        out.append(("SendCutSend", sum(B["scs"].values())))
        out.append(("JLCCNC/JLC3DP (nozzle, collector)", sum(x["price"] for x in v["v1rows"] if x["kind"] == "nozzle"
                                                              and not x["route"].startswith("flat"))))
    if d["bed"] in ("t3", "d40_then_t3") and d.get("t3_route") in S.T3_VENDOR_USD:
        merged = dict(out)
        for vk, usd in S.T3_VENDOR_USD[d["t3_route"]].items():
            merged[vk] = merged.get(vk, 0.0) + usd
        out = list(merged.items())
    return out


def tax_of(d, r):
    """Sales tax (low, expected, high) under the design's tax level, from the vendor orders."""
    rows = r["rows"]
    if d.get("tax", "paid") == "paid":
        t = _row(rows, "Sales tax")
        return (t[1], t[2], t[3]), "7.45 % on every taxable line (the front's rule)"
    if d["tax"] == "exempt":
        return (0.0, 0.0, 0.0), "none: every seller has BYU's exemption certificate on file"
    taxed = [0.0, 0.0, 0.0]
    for (vk, rel, grp), xs in r["sched"]["boxes"].items():
        if vk == OWNED_VENDOR:
            continue
        hi = sum(x["hi"] for x in xs)
        ch = xs[0].get("channel")
        if ch != "PO" and hi < BYU_TAX_LIMIT:
            for i, k in enumerate(("lo", "exp", "hi")):
                taxed[i] += sum(x[k] if k != "exp" else (x["lo"] + x["hi"]) / 2 for x in xs if x.get("taxable", True))
    for vk, usd in made_orders(d, r):
        if usd < BYU_TAX_LIMIT:
            taxed = [t + usd for t in taxed]
    for key in ("Filament", "Argon", "AlSi10Mg powder", "Consumables"):
        row = _row(rows, key)
        if row:
            taxed = [taxed[i] + row[i + 1] for i in range(3)]
    return tuple(TAX * t for t in taxed), (f"{TAX * 100:.2f} % on card orders under ${BYU_TAX_LIMIT:,.0f} and on "
                                           "argon, powder, filament and consumables; none on purchase orders or orders "
                                           "of $1,000 or more (BYU's certificate)")


def byu_route(d):
    return d.get("route", "outside").startswith("byu") or d.get("t3_route") == "byu_shop"


def purchases(d, r):
    """Rows (name, low, expected, high, note) of the purchases-only total, and the rows left out of it."""
    rows = r["rows"]
    out, apart = [], []
    for row in rows:
        name = row[0]
        if name.startswith("Sales tax"):
            continue
        if any(name.startswith(k) for k in PURCHASE_KEYS):
            out.append((name, row[1], row[2], row[3], row[5]))
        else:
            apart.append((name, row[1], row[2], row[3], row[5]))
    if byu_route(d):
        out.append(("Tooling for BYU's machining: end mills, taps, inserts, saw blades (estimate)", *TOOLING,
                    "the shops' own tools for the rest; stock is in F1 and F1t"))
    checks, at_risk = owned_checks(d, r["lines"])
    if at_risk:
        out.append(("Owned items bought after all (a check fails): high end only", 0.0, 0.0, at_risk,
                    "; ".join(c.split(":")[0] for c in checks)))
    t, note = tax_of(d, r)
    out.append((f"Sales tax ({ {'paid': 'paid on all', 'byu': 'as BYU pays it', 'exempt': 'none'}[d.get('tax', 'paid')] })",
                *t, note))
    tot = tuple(sum(x[i + 1] for x in out) for i in range(3))
    return out, apart, tot


# ---------------------------------------------------------------------------------------------------------------
# The evaluation
# ---------------------------------------------------------------------------------------------------------------
def evaluate(d, detail=False):
    """The front's evaluation of a BYU-built design, priced as purchases only, with student-hour weeks."""
    install()
    real_b, real_lb = E.BUILDS, LC.BUILDS
    E.BUILDS = LC.BUILDS = FIRST_PRINT_BUILDS
    try:
        r = E.evaluate(d, detail=True)
    finally:
        E.BUILDS, LC.BUILDS = real_b, real_lb
    rows, apart, tot = purchases(d, r)
    checks, _ = owned_checks(d, r["lines"])
    out = dict(design=d, function=r["function"], sub=r["sub"], safety=r["safety"],
               safety_if_confirmed=r["safety_if_confirmed"], safety_fails=r["safety_fails"],
               safety_conditions=list(r["safety_conditions"]), owned_checks=checks,
               purchases=tot, front_weeks=r["weeks"], price_facility=r["price_facility"],
               milestone=r["milestone"])
    sched = student_schedule(d, r)
    out.update(weeks=sched["weeks"], hours=sched["hours"], hours_split=sched["split"], date=sched["date"])
    if detail:
        out.update(rows=rows, apart=apart, lines=r["lines"], front=r, sched=sched)
    return out


# ---------------------------------------------------------------------------------------------------------------
# Weeks with student hours: a resource-constrained schedule on the front's order network
# ---------------------------------------------------------------------------------------------------------------
# Who builds it: two students. Per person, hours a working day (low = the optimistic end, high = the slow end):
#   finals week (Dec 14-18), the break between semesters (Dec 21 - Jan 5), the semester (from Jan 6).
# BYU caps student employees at 20 h a week in the semester (graduate students 28 h; more is allowed in breaks with
# a supervisor's approval; international students 20 h, strictly): low = one graduate student at 28 h and one
# undergraduate at 20 h (4.8 h a day each on average), expected = 20 h each, high = 15 h each (exams, classes).
# In the break, low = full days, expected = 3 h a day (travel, holidays), high = nothing.
CREW = 2
PERSON_H = {"finals": (4.0, 2.0, 0.0), "break": (8.0, 3.0, 0.0), "semester": (4.8, 4.0, 3.0)}
SHOP_BOOK_WD = (2.0, 5.0, 10.0)      # from asking to the first training slot (estimate; see shops.md)
SHOP_TRAIN_H = (6.0, 10.0, 16.0)     # the two students' shop trainings: mill, lathe, saw (person-hours, estimate)
LEARN = (1.15, 1.35, 1.7)            # a first-time student's hours over a trained person's: assembly and wiring
LEARN_SHOP = (1.3, 1.6, 2.2)         # the same for machining (CAM, setups, first-article checks)
SEMESTER_START = datetime.date(2027, 1, 6)
FINALS_END = datetime.date(2026, 12, 18)
SHOP_CLOSED = (datetime.date(2026, 12, 19), datetime.date(2027, 1, 5))   # student shops between semesters (estimate)


def period_of(wd):
    dt = ftlib.date_of_wd(int(wd))
    if dt <= FINALS_END:
        return "finals"
    if dt < SEMESTER_START:
        return "break"
    return "semester"


def shop_open(wd):
    dt = ftlib.date_of_wd(int(wd))
    return not (SHOP_CLOSED[0] <= dt <= SHOP_CLOSED[1])


SHOP_TASK = {"S1": "deck plate and target stand made", "S2": "window stack and beam tube made",
             "FT-0": "FT-0 parts made", "FT-1": "FT-1 parts made", "FT-1T3": "FT-1T3 pieces made"}


def shop_jobs(d):
    """BYU's machining, per state, in a trained person's hours (low, expected, high), from the front's own routes:
    variant 2's per-piece shop hours (lean/out/made-parts.csv) and the T3 pieces' in-house hours."""
    jobs = {}
    if d.get("route", "outside").startswith("byu"):
        for row in csv.DictReader(open(LC.FT / "lean" / "out" / "made-parts.csv")):
            if row["v2_shop_h_expected"]:
                h = (float(row["v2_shop_h_low"]), float(row["v2_shop_h_expected"]), float(row["v2_shop_h_high"]))
                st = row["state"]
                a = jobs.setdefault(st, [0.0, 0.0, 0.0])
                for i in range(3):
                    a[i] += h[i]
    if d["bed"] in ("t3", "d40_then_t3") and d.get("t3_route") == "byu_shop":
        h = S.LEVELS["t3_route"]["byu_shop"].meta["shop_h"]
        a = jobs.setdefault("FT-1T3", [0.0, 0.0, 0.0])
        for i in range(3):
            a[i] += h[i]
    return {k: tuple(v) for k, v in jobs.items()}


def build_jobs(d):
    """BYU-built subassemblies: (task name, hours, deps it waits on, task it holds)."""
    out = []
    rc = S.LEVELS["recoater"][d.get("recoater", "zaber")].meta.get("hours", (0, 0, 0))
    ps = S.LEVELS["piston"][d["piston"]].meta.get("hours", (0, 0, 0))
    if any(rc) or any(ps):
        h = tuple(rc[i] + ps[i] for i in range(3))
        if any(rc) and any(ps):                       # one firmware and backend for both stages
            h = tuple(x - s for x, s in zip(h, (4.0, 6.0, 8.0)))
        out.append(("recoater and piston stages built at BYU", h, ["stages arrive"], "FT-0 -> FT-1 upgrade"))
    fh = S.LEVELS["frame_src"][d.get("frame_src", "cut_8020")].meta.get("hours", (0, 0, 0))
    if any(fh):
        out.append(("frame cut and tapped at BYU", fh, ["S1's bought parts in"], "S1 optics bench assembled"))
    las = E.lv(d, "laser").meta
    if las["cooling"] == "water" and d.get("cooling") == "loop":
        out.append(("chilled-water loop skid plumbed and leak-tested at BYU", (8.0, 14.0, 24.0),
                    ["S2 FULL POWER INTO THE DUMP: parts in"], "S2 FULL POWER INTO THE DUMP"))
    return out


def student_schedule(d, r, crew=None, person_h=None):
    """Weeks to first print with student hours: the front's network, with every task that needs hands done by a crew
    of CREW students at PERSON_H hours a working day (LEARN penalty), machining only while the shops are open, and the
    rest (orders, approvals, Facilities, the field evaluation) on the calendar as the front times them."""
    tasks = r["sched"]["tasks"]
    tf = E.task_patch(dict(d, _kit_missing=GLK.kit_missing([x["id"] for x in r["lines"]])))
    exp_of = getattr(tf, "exp", {})
    ms = r["milestone"]
    labor = set(E._labor_tasks(d)) | {E.CAB_T0, E.CAB_T1}
    crew_front = int(d["crew"])
    jobs = shop_jobs(d)
    bjobs = build_jobs(d)
    # the front's other hours (redraws, orders, hand work, the safety and circuit rows): its labor total less the
    # network's assembly days and the cabinet build
    asm = [sum(tasks[t][0][j] for t in E._labor_tasks(d) if t in tasks) for j in (0, 1)]
    asm_h = (asm[0], (asm[0] + asm[1]) / 2, asm[1])
    cab_h = tuple(E.CAB_H["ft0"][i] + E.CAB_H["rest"][i] for i in range(3))
    extras = tuple(max(0.0, r["labor_h"][i] - asm_h[i] * E.HOURS_A_DAY * crew_front - cab_h[i]) for i in range(3))
    res = []
    for end in range(3):                               # 0 low, 1 expected, 2 high
        T = {}
        for k, ((a, b), deps, basis, st) in tasks.items():
            dur = (a, exp_of.get(k, (a + b) / 2), b)[end]
            T[k] = dict(deps=list(deps), dur=dur, hours=0.0, kind="calendar", shop=False)
            if k in labor:
                if k == E.CAB_T0:
                    h = E.CAB_H["ft0"][end]
                elif k == E.CAB_T1:
                    h = E.CAB_H["rest"][end]
                else:
                    h = dur * E.HOURS_A_DAY * crew_front
                T[k].update(kind="labor", hours=h * LEARN[end], dur=0.0)
        for st, h in jobs.items():
            name = SHOP_TASK[st]
            if name not in T:
                continue
            T["shop booked"] = dict(deps=[], dur=SHOP_BOOK_WD[end], hours=0.0, kind="calendar", shop=False)
            T["shop training and sign-off"] = dict(deps=["shop booked"], dur=0.0, hours=SHOP_TRAIN_H[end],
                                                   kind="labor", shop=True)
            T[name] = dict(deps=["shop training and sign-off", "McMaster stock and hardware"]
                           + (["FT-1T3's bought parts in"] if st == "FT-1T3" and "FT-1T3's bought parts in" in T else []),
                           dur=0.0, hours=h[end] * LEARN_SHOP[end], kind="labor", shop=True)
        for name, h, deps, holds in bjobs:
            T[name] = dict(deps=[x for x in deps if x in T], dur=0.0, hours=h[end] * LEARN[end], kind="labor",
                           shop=False)
            if holds in T:
                T[holds]["deps"].append(name)
        if extras[end] > 0:
            T["orders, redraws, hand work, safety paperwork"] = dict(deps=[], dur=0.0, hours=extras[end] * LEARN[end],
                                                                    kind="labor", shop=False)
            T[ms]["deps"].append("orders, redraws, hand work, safety paperwork")
        res.append(_simulate(T, ms, end, crew=crew, person_h=person_h))
    las = E.lv(d, "laser").meta
    rw = S.RISK_WEEKS * 5
    wd = (res[0]["finish"], res[1]["finish"] + las["risk_p"] * rw, res[2]["finish"] + (rw if las["risk_p"] >= 0.1 else 0))
    hours = tuple(res[i]["hours_total"] for i in range(3))
    split = res[1]["split"]
    return dict(weeks=tuple(x / 5 for x in wd), hours=hours, split=split,
                hours_after=tuple(res[i]["hours_after"] for i in range(3)),
                date=tuple(str(ftlib.date_of_wd(x)) for x in wd), chain=res[1]["chain"], tasks=res[1]["T"])


def _simulate(T, ms, end, step=0.125, crew=None, person_h=None):
    """List scheduling in steps of `step` working days over the tasks the milestone waits on. Labor tasks take
    person-hours: each ready task gets one person first (most remaining path first), then any free person joins the
    top tasks (at most two on a task); machining only while the shops are open. Calendar tasks just take their time
    once their inputs are done."""
    crew = crew or CREW
    person_h = person_h or PERSON_H
    anc, todo = set(), [ms]
    while todo:
        k = todo.pop()
        if k in anc or k not in T:
            continue
        anc.add(k)
        todo.extend(T[k]["deps"])
    after = sum(t["hours"] for k, t in T.items() if t["kind"] == "labor" and k not in anc)
    T = {k: dict(T[k], deps=[x for x in T[k]["deps"] if x in anc]) for k in anc}
    pace = crew * person_h["semester"][1]
    succ = {k: [] for k in T}
    for k, t in T.items():
        for dd in t["deps"]:
            succ[dd].append(k)
    memo = {}

    def tail(k):
        if k in memo:
            return memo[k]
        t = T[k]
        own = t["dur"] + (t["hours"] / pace if t["kind"] == "labor" else 0.0)
        memo[k] = own + max([tail(x) for x in succ[k]] or [0.0])
        return memo[k]
    for k in T:
        tail(k)
    start, finish = {}, {}
    left = {k: t["hours"] for k, t in T.items()}
    time, done_set, n = 0.0, set(), 0
    while ms not in done_set and n < 60000:
        n += 1
        ready = [k for k in T if k not in done_set and all(dd in done_set for dd in T[k]["deps"])]
        for k in ready:
            start.setdefault(k, time)
            t = T[k]
            if t["kind"] == "calendar" and time >= start[k] + t["dur"] - 1e-9:
                finish[k] = start[k] + t["dur"]
                done_set.add(k)
        lab = sorted([k for k in ready if T[k]["kind"] == "labor" and k not in done_set
                      and not (T[k]["shop"] and not shop_open(time))], key=lambda k: -memo[k])
        per = person_h[period_of(time)][end] * step
        if per > 0 and lab:
            give, free = {}, crew
            for k in lab:
                if free <= 0:
                    break
                give[k], free = 1, free - 1
            for k in lab:
                if free <= 0:
                    break
                if give.get(k) == 1:
                    give[k], free = 2, free - 1
            for k, g in give.items():
                left[k] -= g * per
                if left[k] <= 1e-9:
                    finish[k] = time + step
                    done_set.add(k)
        if not lab:
            for k in ready:
                if T[k]["kind"] == "labor" and T[k]["hours"] <= 0 and k not in done_set:
                    finish[k] = time
                    done_set.add(k)
        time += step
        for k in [k for k in ready if T[k]["kind"] == "calendar" and k not in done_set]:
            if time >= start[k] + T[k]["dur"] - 1e-9:
                finish[k] = start[k] + T[k]["dur"]
                done_set.add(k)
    split = {}
    for k, t in T.items():
        if t["kind"] == "labor":
            grp = ("machining" if t["shop"] else "BYU builds" if "BYU" in k else
                   "cabinet" if k in (E.CAB_T0, E.CAB_T1) else
                   "orders, redraws, paperwork" if k.startswith("orders, redraws") else "assembly")
            split[grp] = split.get(grp, 0.0) + t["hours"]
    chain, k = [], ms
    while k in T:
        chain.append((k, round(finish.get(k, float("nan")), 1)))
        deps = [x for x in T[k]["deps"] if x in finish]
        if not deps:
            break
        k = max(deps, key=lambda x: finish[x])
    return dict(finish=finish.get(ms, float("inf")), hours_total=sum(split.values()), split=split,
                hours_after=after, chain=chain[::-1],
                T={k: (start.get(k), finish.get(k), T[k]["kind"], T[k]["hours"]) for k in T})


# ---------------------------------------------------------------------------------------------------------------
KNEE = dict(family="diy", laser="L1", cooling="loop", chamber="box", bed="d40_then_t3", t3_route="mix_cheap",
            t3_gas="bo", d40_gas="na", piston="thorlabs", powder="slit15", frame="g4b", route="outside", dump="eksma",
            window="d100", circuits="C", field_eval="prebooked", site="buy", handling="glove_bag", cylinder="wall",
            pump="yes", controls="rtc4_refurb_pc", monitoring="deferred", crew="2", recoater="zaber",
            frame_src="cut_8020", heater="lulzbot", cab="as_drawn", owned="none", tax="paid")


def money(x):
    return f"${round(x / 500.0) * 500:,.0f}"


if __name__ == "__main__":
    install()
    for name, dd in (("the front's knee, as the front prices it but purchases only", KNEE),
                     ("the same machine with BYU's machining and builds", dict(KNEE, route="byu_shop", t3_route="byu_shop",
                                                                               recoater="byu_belt", piston="byu_screw",
                                                                               frame_src="cut_byu", cab="lean",
                                                                               owned="fits", tax="byu"))):
        o = evaluate(dd, detail=True)
        print(f"== {name}")
        for row in o["rows"]:
            print(f"   {row[0][:95]:95s} {row[1]:9.0f} {row[2]:9.0f} {row[3]:9.0f}")
        print(f"   purchases {o['purchases'][0]:,.0f} / {o['purchases'][1]:,.0f} / {o['purchases'][2]:,.0f}; "
              f"weeks {o['weeks'][0]:.1f} / {o['weeks'][1]:.1f} / {o['weeks'][2]:.1f} (front, full-time: "
              f"{o['front_weeks'][1]:.1f}); hours {o['hours'][1]:.0f} {o['hours_split']} (+{o['sched']['hours_after'][1]:.0f} "
              f"after first print); safety {o['safety']}; "
              f"function {o['function']:.3f}")
        print("   chain:", o["sched"]["chain"])
