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

import csv
import datetime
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
from ftlib import LC  # noqa: E402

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

STAGE_PARTS_SRC = "desktop-lpbf/pareto/byu-built/research/stage_parts.csv"
BR_SRC = "desktop-lpbf/pareto/bed-recoater/options.csv"
CTL_SRC = "desktop-lpbf/pareto/controls/options.csv"


def _price(group, default):
    """(low, high) of a subassembly's bought parts from research/stage_parts.csv (the pricing sub-run of
    2026-12-14): each row's notes start with [both], [low], [high] or [option]; low = [both] + [low], high = [both] +
    [high], [option] left out. Else the default."""
    p = HERE / "research" / "stage_parts.csv"
    if not p.exists():
        return default
    lo = hi = 0.0
    found = False
    for r in csv.DictReader(open(p)):
        if r.get("group") != group or r.get("ext_usd") in (None, ""):
            continue
        tag = (r.get("notes") or "")[:8]
        x = float(r["ext_usd"])
        if tag.startswith("[both]"):
            lo, hi, found = lo + x, hi + x, True
        elif tag.startswith("[low]"):
            lo, found = lo + x, True
        elif tag.startswith("[high]"):
            hi, found = hi + x, True
    return (round(lo, 2), round(hi, 2)) if found else default


# ---------------------------------------------------------------------------------------------------------------
# Make-at-BYU levels
# ---------------------------------------------------------------------------------------------------------------
# Hours are a trained person's (low, expected, high); student_schedule() adds the learning penalty.
RC_BELT = _price("A1", (209.49, 235.24))
RC_BELT = (RC_BELT[0], RC_BELT[1] + 100.0)    # high: a HIWIN H-class MGN12 rail (11 um running parallelism) in place
                                              # of an unrated one (stage_notes.md, rail accuracy; estimate)
RC_SCREW = _price("A2", (218.44, 281.90))
PS_SCREW = _price("B", (290.01, 297.69))
PS_SCREW = (PS_SCREW[0] + 100.0, PS_SCREW[1] + 322.0)   # a dial test indicator and base for the step check (B extras)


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


E4_CUT = 278.0          # the bill's extrusion, cut to length and end-tapped by 80/20 (stage_notes.md, group C)
E4_UNCUT = (206.0, 486.0)   # the same as uncut distributor bars: before freight / with $75-140 oversize freight a bar


def frame_src_levels():
    e4 = S.PARTS["E4"]
    lo = float(e4["unit_low"]) - E4_CUT + E4_UNCUT[0]
    hi = float(e4["unit_high"]) - E4_CUT + E4_UNCUT[1]
    e4b = line("E4b", 1, "S1", "Scan-head frame from 80/20's uncut sticks, cut and end-tapped at BYU: 30-3030 and "
               "45-4545 sticks, 26 x 30-4302 brackets, T-nuts and screws, 2 x 30-2565; the 8 14014 pivots made at BYU "
               "from 1/2 in. 6061 (F1's stock)", "80/20 Inc. (uncut sticks)", lo, hi,
               "in place of E4 (cut to length by 80/20): the same sections, so the frame FEA holds; E4's price with "
               "its $278 of cut extrusion replaced by $206-486 of uncut bars (with oversize freight)",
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
    lo, hi = 4.0, 5.0      # a generic 24 V 50 W cartridge, Amazon 2- and 3-packs (stage_notes.md, group D)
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
                   "CTL-ILK-INCH, less S6's bimetal switches priced apart)", f"{CTL_SRC} CTL-ILK-INCH"),
            "S4": (481.90, 661.90, "Room O2 monitor: Macurco OX-6 fixed monitor (relays and 4-20 mA), its relay "
                   "closing the argon supply valve (controls run CTL-O2-ROOM-OX6)", f"{CTL_SRC} CTL-O2-ROOM-OX6"),
            "G5": (465.82, 865.82, "Trace O2 analyzer: Delta F FA31110A, used, as-is (controls run "
                   "CTL-O2-TRACE-DELTAF-USED)", f"{CTL_SRC} CTL-O2-TRACE-DELTAF-USED")}
# the right-sized supplies all on DIN rail (controls run EL-PSU-RIGHT-DIN) in place of EL-PSU-RIGHT, before tax
PSU_DIN = (266.70, 281.70, 352.12)


# The I/O node: as drawn (a Pi 5 with MCC HATs: C2, C3) or an Arduino Opta micro PLC (controls run CTL-IO-OPTA)
def io_levels():
    opta = line("C3", 1, "FT-0", "I/O node: Arduino Opta micro PLC with analog (thermocouple and 4-20 mA) and digital "
                "expansions, in place of the Pi 5 and its MCC HATs (controls run CTL-IO-OPTA)", "Digi-Key", 401.0, 751.0,
                "the controls run's cheaper I/O node (safety: yes); about 19 h more to set up",
                f"{CTL_SRC} CTL-IO-OPTA (estimate there)", status="estimate")
    return [Level("io", "pinode", "Pi I/O node as drawn (C2, C3)", (), (), dict(hours=(0.0, 0.0, 0.0)), "quote",
                  f"{CTL_SRC} CTL-IO-PINODE"),
            Level("io", "opta", "Arduino Opta micro PLC as the I/O node", ("C2", "C3"), (opta,),
                  dict(hours=(14.0, 18.7, 28.0)), "estimate", f"{CTL_SRC} CTL-IO-OPTA: 50.2 h against 31.5 h")]


# Who does BYU's machining (a design whose route or T3 route is "byu_shop"):
#  - students: the lab's students in the ME Prototyping Lab (EB 117): no labor or machine fee, stock only; its
#    assistants program and run the CNC from a STEP file; the students run the manual machines after training.
#    Each piece as make_buy.csv decides (sealing faces and H7 bores outside, flat pieces laser-cut outside).
#  - pf: BYU Physical Facilities' Manufacturing Shop (108 CTB), staff machinists billed by the hour ($65/h for
#    academic departments when last published, 2021): the front's own byu_shop route, its shop time a purchase.
PF_RATE = 65.0
PF_QUEUE_WD = (5.0, 10.0, 20.0)        # from the work order to the shop starting (shops.csv: "1-4 weeks a job")
TA_H_PER_DAY = (4.0, 2.0, 1.0)         # the Prototyping Lab assistants' hours a day for the lab's CNC jobs (estimate)
TA_LEAD_WD = (3.0, 5.0, 10.0)          # the toolpathing appointment, then the machine appointment (estimate)


def shop_levels():
    return [Level("shop", "students", "students and the ME Prototyping Lab's assistants (no fee; make_buy.csv)", (),
                  (), {}, "estimate", "research/shops.csv: ME Prototyping Lab"),
            Level("shop", "pf", "PF Manufacturing Shop's machinists at $65/h", (), (), {}, "estimate",
                  "research/shops.csv: PF Manufacturing Shop (2021 rate)")]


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


# The SPI redPOWER QUBE AC 300, the third laser the lab now plans (issue 435): not a level of the front. Its numbers
# are the process run's (LO-LAS-05: $14,000 / 19,000 / 26,000 by quote, 63 / 98 / 133 days, air-cooled, 100-240 V,
# 10 A at 120 V) with its QBH collimator (LO-COL-04: $250 / 900 / 2,500) and a new ftctl backend (CTL-SW-SPI-QUBE-AC,
# 40.3 h). As the YLR-300-AC (L1v1), it brings the scan head's recirculator (L10a).
PROC_SRC = "desktop-lpbf/pareto/process/options.csv"
LASER_GATE_NEW = {"L1q": dict(power_w=300, interlock=True, fiber=True, amps=10.0, why="")}


def laser_levels():
    base = S.LEVELS["laser"]["L1v1"]
    vendor("SPI Lasers UK (QUBE AC 300, by quote)", (45, 95), (3, 6), f"{PROC_SRC} LO-LAS-05: 63-133 days (estimate)",
           "GB")
    vendor("QBH collimator seller", (7, 42), (2, 5), f"{PROC_SRC} LO-COL-04 (estimate)")
    q = line("L1q", 1, "S1", "300 W single-mode CW fiber laser, 1080 nm, air-cooled, 100-240 V: SPI redPOWER QUBE AC "
             "300 (TRUMPF TruFiber 300 P compact), new", "SPI Lasers UK (QUBE AC 300, by quote)", 14000.0, 26000.0,
             "the third laser the lab now plans; by quote", f"{PROC_SRC} LO-LAS-05 (estimate)", status="estimate")
    col = line("L1qc", 1, "S1", "QBH collimator, f 50-60 mm, 1080 nm AR, for the QUBE's plug (about a 5 mm beam)",
               "QBH collimator seller", 250.0, 2500.0, "the QUBE has no affixed collimator", f"{PROC_SRC} LO-COL-04",
               status="estimate")
    l10a = [a for a in base.add if a["id"] == "L10a"]
    meta = dict(base.meta, power_W=300.0, backend_h=40.3, risk_p=0.02, price_mid=19000.0,
                returns="new, warranty", risk_text="new, with SPI's warranty",
                time_text="63-133 days from the order (process run's estimate)")
    return [Level("laser", "L1q", "L1q: SPI redPOWER QUBE AC 300 (new, by quote)", base.remove, (q, col, *l10a), meta,
                  "estimate", f"{PROC_SRC} LO-LAS-05, LO-COL-04; controls/options.csv CTL-SW-SPI-QUBE-AC")]

# Two more build-at-BYU choices, added to close the E8 bars' gap (README):
# Plate heat. The bed-recoater run's one-zone option (BR-H-STOCK): the well block is left unheated and the plate's own
# cartridges heat it, so the second heater zone (H5: a SOLO controller, an SSR and a heat sink) goes. The bed-recoater
# run's two cheaper picks use it; by its thermal scaling the first three E8 bars take 4.1 h against 8.4 h with the
# block at set point, since the scan, not the plate's heat, then sets the pace. The cost: the plate outgrows its bore
# by 118 um end to end on the T3, so the bore is drawn 0.12 mm longer before it is cut; and a colder plate edge.
# Under the students' route the T3 heater plate (MK-25) becomes bar stock cut and drilled by the students (the
# bed-recoater run's 2 h), in place of the assistants' CNC job. The other routes keep MK-25 as quoted (conservative).
WELL_PLATE_H = (2.0, 3.0, 4.5)        # sawing, facing and drilling the plate from bar: 2 h trained, x 1.0-2.25
WELL_SRC = f"{BR_SRC} BR-H-STOCK-D40, BR-H-STOCK-T3; desktop-lpbf/pareto/bed-recoater/README.md answers 1 and 7"


def well_levels():
    return [Level("well", "heated", "well block heated as a second zone (H5, as drawn)", (), (),
                  dict(hours=(0.0, 0.0, 0.0)), "quote", "desktop-lpbf/fast-track/parts.csv H5"),
            Level("well", "cold", "well block left unheated: one heater zone, the bore drawn 0.12 mm longer "
                  "(bed-recoater BR-H-STOCK)", ("H5",), (), dict(hours=(0.5, 1.0, 2.0)), "estimate", WELL_SRC)]


# Wire EDM of the T3 bore (F1e). Outside, by estimate: 4.7-7.8 h of wire time, $350-1,250 (parts.csv F1e). At BYU:
# PF's Manufacturing Shop runs a wire EDM for campus departments by work order, last published at $65/h (2021);
# MFGEN 101's TA-run wire EDM is the other route (fee not published). Here PF bills the wire time plus 1-2 h of
# setup at $65/h, as an internal charge (no sales tax), on the outside shop's 1-3 week timing (its queue: 1-4 weeks).
PF_EDM_H = (4.7 + 1.0, (4.7 + 7.8) / 2 + 1.5, 7.8 + 2.0)
PF_EDM_SRC = ("desktop-lpbf/fast-track/parts.csv F1e (wire time); desktop-lpbf/pareto/byu-built/research/shops.csv "
              "(PF Manufacturing Shop: wire EDM, $65/h academic when last published)")


def edm_levels():
    return [Level("edm", "outside", "T3 bore by an outside wire-EDM shop (F1e, as drawn)", (), (), {}, "estimate",
                  "desktop-lpbf/fast-track/parts.csv F1e"),
            Level("edm", "pf", "T3 bore on PF Manufacturing Shop's wire EDM at $65/h", (), (),
                  dict(usd=tuple(PF_RATE * h for h in PF_EDM_H)), "estimate", PF_EDM_SRC)]


NEW_VARS = ["recoater", "frame_src", "heater", "cab", "io", "shop", "owned", "tax", "well", "edm"]


def install():
    """Add the make-at-BYU variables and levels to the front's space (idempotent)."""
    if "recoater" in S.LEVELS:
        return
    for lv_ in (recoater_levels() + frame_src_levels() + heater_levels() + cab_levels() + io_levels() + shop_levels()
                + owned_levels() + tax_levels() + well_levels() + edm_levels()):
        S.LEVELS.setdefault(lv_.var, {})[lv_.id] = lv_
    for lv_ in piston_levels():
        S.LEVELS["piston"][lv_.id] = lv_
    for lv_ in laser_levels():
        S.LEVELS["laser"][lv_.id] = lv_
    GLK.LASER_GATE.update(LASER_GATE_NEW)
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
    if E.route_of(d)[0].startswith("v1"):            # the front prices F1 at $100-250 when vendors supply the stock
        for x in L:                                   # (evaluate.allin); the lines say so too, for the order boxes'
            if x["id"] == "F1":                       # $1,000 test and the Monte Carlo
                x.update(lo=100.0, hi=250.0)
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
    if d.get("edm", "outside") == "pf":
        lo, ex, hi = S.LEVELS["edm"]["pf"].meta["usd"]
        for x in L:
            if x["id"] == "F1e":
                x.update(lo=lo, hi=hi, exp=ex, taxable=False, internal=True, ship_in_price=True, status="estimate",
                         source=PF_EDM_SRC,
                         item="Wire EDM of the T3 block's bore and overflow slot on PF Manufacturing Shop's wire EDM "
                              f"({PF_EDM_H[0]:.1f}-{PF_EDM_H[2]:.1f} h at ${PF_RATE:.0f}/h, an internal charge)")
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


def base_orders_ends(d):
    """The route's own outside orders for the made parts, as (vendor, (low, expected, high)), before the T3 pieces'.
    Route 1's vendor orders carry a range; route 2's are fixed quotes."""
    rkey, _ = E.route_of(d)
    v = E.ROUTES[rkey]
    if rkey.startswith("v1"):
        return [(vk, (o["lo"], (o["lo"] + o["hi"]) / 2, o["hi"])) for vk, o in (v.get("orders") or {}).items()]
    B = E.BASE["M"]
    osh = B["fresh"][2][0] if B["fresh"] else v["osh"]
    noz = sum(x["price"] for x in v["v1rows"] if x["kind"] == "nozzle" and not x["route"].startswith("flat"))
    scs = sum(B["scs"].values())
    return [("OSH Cut", (osh,) * 3), ("SendCutSend", (scs,) * 3), ("JLCCNC/JLC3DP (nozzle, collector)", (noz,) * 3)]


def base_orders(d):
    """base_orders_ends at the expected end: (vendor, usd)."""
    return [(vk, e[1]) for vk, e in base_orders_ends(d)]


def t3_orders(d):
    """The T3 pieces' outside orders (vendor, usd) when a vendor route makes them."""
    if d["bed"] in ("t3", "d40_then_t3") and d.get("t3_route") in S.T3_VENDOR_USD:
        return list(S.T3_VENDOR_USD[d["t3_route"]].items())
    return []


def _merge(*lists):
    out = {}
    for xs in lists:
        for vk, usd in xs:
            out[vk] = out.get(vk, 0.0) + usd
    return list(out.items())


def made_orders(d, r):
    """The made parts' outside orders as (vendor, usd) as the front places them: the route's own, then the T3
    pieces' (a vendor that has both is one order)."""
    return _merge(base_orders(d), t3_orders(d))


def made_vendor_orders_ends(d, r):
    """The made parts' outside orders (vendor, (low, expected, high)) under the design's route: the pieces the
    students' route still sends out (make_buy.csv's best quotes), the front's T3 orders when a vendor makes the T3
    pieces, and the route's own orders when the students don't make the base pieces."""
    gs = student_groups(d)
    out = [] if BASE_GROUP in gs else list(base_orders_ends(d))
    out += [(vk, (u, u, u)) for vk, u in t3_orders(d)]
    for p in student_pieces(d):
        if p["decision"] in OUT_DECISIONS and p["outside_usd"]:
            u = float(p["outside_usd"])
            out.append((S.vendor_of_route(p["outside_best"]), (u, u, u)))
    m = {}
    for vk, e in out:
        a = m.setdefault(vk, [0.0, 0.0, 0.0])
        for i in range(3):
            a[i] += e[i]
    return [(vk, tuple(a)) for vk, a in m.items()]


def made_vendor_orders(d, r):
    """made_vendor_orders_ends at the expected end: (vendor, usd)."""
    return [(vk, e[1]) for vk, e in made_vendor_orders_ends(d, r)]


def _untaxed_internal(L):
    """Lines that are an internal BYU charge (PF's wire EDM): no sales tax on them under any level."""
    return [x for x in L if x.get("internal")]


def tax_of(d, r, extra=(0.0, 0.0, 0.0)):
    """Sales tax (low, expected, high) under the design's tax level, from the vendor orders. `extra` is the card
    purchases this model adds outside the front's rows (tooling)."""
    rows = r["rows"]
    lev = d.get("tax", "paid")
    if lev == "paid":
        t = _row(rows, "Sales tax")
        dm = sum(u for _, u in made_vendor_orders(d, r)) - sum(u for _, u in made_orders(d, r))
        # the front taxes the whole "Bought parts" row: take PF's internal charge back out
        il = _untaxed_internal(r["lines"])
        ilo, ihi = sum(x["lo"] for x in il), sum(x["hi"] for x in il)
        iexp = sum(x.get("exp", (x["lo"] + x["hi"]) / 2) for x in il)
        inn = (ilo, iexp, ihi)
        return (tuple(t[i + 1] + TAX * (dm + extra[i] - inn[i]) for i in range(3)),
                "7.45 % on every taxable line (the front's rule), none on PF's internal charge")
    if lev == "exempt":
        return (0.0, 0.0, 0.0), "none: every seller has BYU's exemption certificate on file"
    taxed = list(extra)
    for (vk, rel, grp), xs in r["sched"]["boxes"].items():
        if vk == OWNED_VENDOR:
            continue
        if xs[0].get("channel") == "PO":
            continue
        xs = [x for x in xs if not x.get("internal")]
        ends = [(x["lo"], x.get("exp", (x["lo"] + x["hi"]) / 2), x["hi"]) for x in xs]
        for i in range(3):                       # the $1,000 test on the order as it ends up at each end
            if sum(e[i] for e in ends) < BYU_TAX_LIMIT:
                taxed[i] += sum(e[i] for x, e in zip(xs, ends) if x.get("taxable", True))
    for vk, e in made_vendor_orders_ends(d, r):      # the same test, at each end
        for i in range(3):
            if e[i] < BYU_TAX_LIMIT:
                taxed[i] += e[i]
    for key in ("Filament", "Argon", "AlSi10Mg powder", "Consumables"):
        row = _row(rows, key)
        if row:
            taxed = [taxed[i] + row[i + 1] for i in range(3)]
    return tuple(TAX * t for t in taxed), (f"{TAX * 100:.2f} % on card orders under ${BYU_TAX_LIMIT:,.0f} (tested at "
                                           "each end), on tooling and on argon, powder, filament and consumables; "
                                           "none on purchase orders or orders of $1,000 or more (BYU's certificate)")


# ---------------------------------------------------------------------------------------------------------------
# Made pieces under the students' route (make_buy.csv)
# ---------------------------------------------------------------------------------------------------------------
def load_make_buy():
    p = HERE / "make_buy.csv"
    if not p.exists():
        return {}
    return {r["id"]: r for r in csv.DictReader(open(p)) if r["kind"] == "made piece"}


MB = load_make_buy()
BASE_GROUP, T3_GROUP = "every design (S1-FT-1)", "T3 bed (E8 bars)"
D25_GROUP, CUBE_GROUP = "Ø25 sleeve", "vacuum cube (FT-1V)"
# where each group's hours sit in the build: the Ø25 sleeve goes in at FT-1 (the front times its pieces with FT-1's),
# the cube's pieces before the FT-1 -> FT-1V transfer
GROUP_STATE = {D25_GROUP: "FT-1", CUBE_GROUP: "FT-1V"}
MADE_SHIP = (15.0, 25.0, 40.0)        # a made-part vendor's shipping, each vendor once (estimate)
OUT_DECISIONS = ("outsource", "outsource (flat)", "buy (catalog)")


def student_groups(d):
    """The piece groups the students' route makes at BYU in this design."""
    if d.get("shop", "students") != "students":
        return []
    g = []
    if d.get("route", "outside").startswith("byu"):
        g.append(BASE_GROUP)
        if d["bed"] == "d25":                    # the front's route 2 makes these in BYU's shop too
            g.append(D25_GROUP)
        if d["chamber"] == "cube":
            g.append(CUBE_GROUP)
    if d["bed"] in ("t3", "d40_then_t3") and d.get("t3_route") == "byu_shop":
        g.append(T3_GROUP)
    return g


def student_pieces(d):
    gs = student_groups(d)
    return [r for r in MB.values() if r["used_by"] in gs]


def student_outside(d):
    """(usd, vendors) of the pieces the students' route still buys or sends out (make_buy.csv's best quotes)."""
    usd, vend = 0.0, set()
    for r in student_pieces(d):
        if r["decision"] in OUT_DECISIONS and r["outside_usd"]:
            usd += float(r["outside_usd"])
            vend.add(S.vendor_of_route(r["outside_best"]))
    return usd, vend


def student_stock(d):
    """Stock for the pieces the students make in the Ø25 and cube groups (make_buy.csv stock_usd; the base and T3
    pieces' stock is in the F1 and F1t lines)."""
    return sum(float(r["stock_usd"] or 0.0) for r in student_pieces(d)
               if r["used_by"] in GROUP_STATE and r["decision"].startswith("make at BYU"))


def student_jobs(d):
    """{state: (student hours (lo, exp, hi), assistants' hours (lo, exp, hi))} for the students' route: the students'
    own hours already carry make_buy.csv's learning penalty; the assistants' are a trained person's."""
    out = {}
    cold = d.get("well", "heated") == "cold"
    for r in student_pieces(d):
        st = GROUP_STATE.get(r["used_by"], r["state"])
        a = out.setdefault(st, [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
        if cold and r["id"] == "MK-25":             # the plate from bar stock, cut and drilled by the students
            for i in range(3):
                a[0][i] += WELL_PLATE_H[i]
            continue
        for i, k in enumerate(("low", "exp", "high")):
            a[0][i] += float(r[f"student_h_{k}"] or 0.0)
            a[1][i] += float(r[f"assistant_h_{k}"] or 0.0)
    return {k: (tuple(v[0]), tuple(v[1])) for k, v in out.items()}


def student_outside_lead(d):
    """{state: latest calendar lead (days from the Dec 14 order) of the pieces the students' route sends out or buys}
    (make_buy.csv outside_lead_days, from the outsourced-parts run's best quotes)."""
    out = {}
    for r in student_pieces(d):
        if r["decision"] in OUT_DECISIONS and r["outside_lead_days"]:
            st = GROUP_STATE.get(r["used_by"], r["state"])
            out[st] = max(out.get(st, 0.0), float(r["outside_lead_days"]))
    return out


def byu_route(d):
    return d.get("route", "outside").startswith("byu") or d.get("t3_route") == "byu_shop"


def purchases(d, r):
    """Rows (name, low, expected, high, note) of the purchases-only total, and the rows left out of it."""
    rows = r["rows"]
    out, apart = [], []
    gs = student_groups(d)
    lev = d.get("tax", "paid")
    stock = student_stock(d)
    for row in rows:
        name = row[0]
        if name.startswith("Sales tax"):
            continue
        if name.startswith("Made parts") and gs:
            # the front's row less the route's own orders (the students make those pieces) plus what they still send
            # out; the T3 vendors' share stays in the row when a vendor route makes the T3 pieces
            rkey, _ = E.route_of(d)
            base_front = 0.0
            if BASE_GROUP in gs:                        # with the rush premium, which was for those orders
                base_front = sum(u for _, u in base_orders(d)) + \
                    (E.RUSH_USD["v1" if rkey.startswith("v1") else "v2"] if rkey.endswith("_rush") else 0.0)
            usd, vend = student_outside(d)
            new = [row[i] - base_front + usd + stock + MADE_SHIP[i - 1] * len(vend) for i in (1, 2, 3)]
            out.append((f"Made parts outside (make_buy.csv: flat pieces, sealing faces and H7 bores; "
                        f"{len(vend)} vendors)" + (f", and ${stock:,.0f} of stock for the Ø25 or cube pieces" if stock
                                                   else ""), *new,
                        "desktop-lpbf/pareto/outsourced-parts/out/best.csv quotes, shipping allowance; "
                        "desktop-lpbf/pareto/byu-built/make_buy.csv stock_usd"))
            continue
        if name.startswith("BYU shop time"):
            if d.get("shop", "students") == "pf" and byu_route(d):
                out.append((f"PF Manufacturing Shop time (staff machinists, ${PF_RATE:.0f}/h)", row[1], row[2], row[3],
                            row[5]))
            continue                       # the students' route: no labor or machine fee (stock is in F1, F1t)
        if name.startswith("Cabinet power supplies"):
            if d.get("cab") == "lean":
                k = 1.0 + (TAX if lev in ("paid", "byu") else 0.0)
                out.append(("Cabinet power supplies, right-sized, all on DIN rail (EL-PSU-RIGHT-DIN)"
                            + (", with tax" if k > 1 else ""), *[u * k for u in PSU_DIN],
                            f"{CTL_SRC} EL-PSU-RIGHT-DIN"))
            elif lev == "exempt":           # the front's row carries the tax
                out.append((name.replace(", with tax", ""), *[u / (1.0 + TAX) for u in row[1:4]], row[5]))
            else:
                out.append((name, row[1], row[2], row[3], row[5]))
            continue
        if name.startswith("Safety gate's fixes") and ", with tax" in name and lev == "exempt":
            # the safety run's prices carry tax and shipping; taking 7.45 % off the whole row also takes it off the
            # shipping (an approximation, a few dollars)
            out.append((name.replace(", with tax and shipping", ", with shipping, no tax"),
                        *[u / (1.0 + TAX) for u in row[1:4]], row[5]))
            continue
        if any(name.startswith(k) for k in PURCHASE_KEYS):
            out.append((name, row[1], row[2], row[3], row[5]))
        else:
            apart.append((name, row[1], row[2], row[3], row[5]))
    tool = tuple(TOOLING[i] + stock for i in range(3)) if gs else (0.0, 0.0, 0.0)   # card orders, taxed
    if gs:
        out.append(("Tooling for BYU's machining: end mills, taps, inserts, saw blades (estimate)", *TOOLING,
                    "the shops' own tools for the rest; stock is in F1 and F1t"))
    checks, at_risk = owned_checks(d, r["lines"])
    if at_risk:
        out.append(("Owned items bought after all (a check fails): high end only", 0.0, 0.0, at_risk,
                    "; ".join(c.split(":")[0] for c in checks)))
    t, note = tax_of(d, r, extra=tool)
    out.append((f"Sales tax ({ {'paid': 'paid on all', 'byu': 'as BYU pays it', 'exempt': 'none'}[lev] })",
                *t, note))
    tot = tuple(sum(x[i + 1] for x in out) for i in range(3))
    # the contingency, kept apart: 10 % of this study's purchases and facility work, not on labor (the front's row is
    # 10 % of its own all-in rows, which price the owned items, the tax and the made parts differently)
    fac = facility_of(apart)
    k = E.CONTINGENCY
    apart = [(f"Contingency, {k * 100:.0f} % of the purchases and the facility work", *[k * (tot[i] + fac[i])
              for i in range(3)], "kept apart, not on labor") if a[0].startswith("Contingency") else a for a in apart]
    return out, apart, tot


def facility_of(apart):
    """CB 154's facility work as the bill's own rows add up (the front's price_facility also carries its 10 %
    contingency, which this study keeps apart)."""
    return tuple(sum(a[i + 1] for a in apart if any(k in a[0] for k in E.FACILITY_ROW_KEYS)) for i in range(3))


# ---------------------------------------------------------------------------------------------------------------
# The evaluation
# ---------------------------------------------------------------------------------------------------------------
def evaluate(d, detail=False, schedule=True):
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
    fac = facility_of(apart)
    out = dict(design=d, function=r["function"], sub=r["sub"], safety=r["safety"],
               safety_if_confirmed=r["safety_if_confirmed"], safety_fails=r["safety_fails"],
               safety_conditions=list(r["safety_conditions"]), owned_checks=checks,
               purchases=tot, front_weeks=r["weeks"], price_facility=fac,
               milestone=r["milestone"])
    if schedule:
        sched = student_schedule(d, r)
        out.update(weeks=sched["weeks"], hours=sched["hours"], hours_split=sched["split"], date=sched["date"])
    else:
        sched = None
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
# machining: make_buy.py's LEARN_SHOP (1.4 / 1.9 / 2.8), already in make_buy.csv's student hours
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
             "FT-0": "FT-0 parts made", "FT-1": "FT-1 parts made", "FT-1T3": "FT-1T3 pieces made",
             "FT-1V": "cube plates machined"}        # the fast track's own names (fast-track/fab/plan.py)
OUT_SLACK_WD = (0.0, 0.0, 2.0)                       # the outsourced-parts run's high end: two business days late
BASE_TASKS = ("S1", "S2", "FT-0", "FT-1")
# Two people on one task: the front's CREW_FACTOR (two people take 0.65 of one person's days) as a rate, so a pair
# works 1/0.65 = 1.54 times as fast as one person and spends 1.3 times the person-hours. Machining, training and the
# cabinet split into separate pieces, trainings and harnesses, so a pair there works twice as fast (the front times
# the cabinet the same way: its hours over two people).
PAIR = 1.0 / E.CREW_FACTOR[2]
PAIR_SPLIT = 2.0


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
    wh = S.LEVELS["well"][d.get("well", "heated")].meta.get("hours", (0, 0, 0))
    if any(wh):
        out.append(("one heater zone: the bore redrawn 0.12 mm longer, the plate's wiring changed", wh, [],
                    "FT-0 -> FT-1 upgrade"))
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
    k_front = E.CREW_FACTOR[crew_front]
    sj = student_jobs(d)
    pf = d.get("shop", "students") == "pf" and byu_route(d)
    bjobs = build_jobs(d)
    io_h = S.LEVELS["io"][d.get("io", "pinode")].meta.get("hours", (0.0, 0.0, 0.0))
    # the front's other hours (redraws, orders, hand work, the safety and circuit rows): its labor total less the
    # network's assembly days and the cabinet build
    asm = [sum(tasks[t][0][j] for t in E._labor_tasks(d) if t in tasks) for j in (0, 1)]
    asm_h = (asm[0], (asm[0] + asm[1]) / 2, asm[1])
    cab_h = tuple(E.CAB_H["ft0"][i] + E.CAB_H["rest"][i] for i in range(3))
    # the students' route counts the flat pieces' hand work in make_buy.csv: take the front's own out of the extras
    rkey, _ = E.route_of(d)
    hand_front = (E.ROUTES[rkey]["lab_h"] if BASE_GROUP in student_groups(d) else 0.0) + \
        (S.LEVELS["t3_route"]["byu_shop"].meta["hand_h"] if T3_GROUP in student_groups(d) else 0.0)
    extras = tuple(max(0.0, r["labor_h"][i] - asm_h[i] * E.HOURS_A_DAY * crew_front - cab_h[i] - hand_front)
                   for i in range(3))
    res = []
    for end in range(3):                               # 0 low, 1 expected, 2 high
        T = {}
        for k, ((a, b), deps, basis, st) in tasks.items():
            dur = (a, exp_of.get(k, (a + b) / 2), b)[end]
            T[k] = dict(deps=list(deps), dur=dur, hours=0.0, kind="calendar", shop=False, pair=PAIR)
            if k in labor:
                if k == E.CAB_T0:
                    h, pr = E.CAB_H["ft0"][end] + io_h[end], PAIR_SPLIT
                elif k == E.CAB_T1:
                    h, pr = E.CAB_H["rest"][end], PAIR_SPLIT
                else:                                   # one person's hours: the front's days are a crew's
                    h, pr = dur / k_front * E.HOURS_A_DAY, PAIR
                T[k].update(kind="labor", hours=h * LEARN[end], dur=0.0, pair=pr)
        shop_names = set(SHOP_TASK.values())
        for st, (h, ta) in sj.items():                  # the students' route (make_buy.csv)
            name = SHOP_TASK.get(st)
            if name not in T:
                continue
            # the front's task becomes the students' work; it keeps what it waited on (its stock's arrival, the
            # cube's purchase order) but not the shop's own order of jobs
            kept = [x for x in T[name]["deps"] if x not in shop_names]
            T["shop booked"] = dict(deps=[], dur=SHOP_BOOK_WD[end], hours=0.0, kind="calendar", shop=False, pair=PAIR)
            T["shop training and sign-off"] = dict(deps=["shop booked"], dur=0.0, hours=SHOP_TRAIN_H[end],
                                                   kind="labor", shop=True, pair=PAIR_SPLIT)
            deps = ["shop training and sign-off", "McMaster stock and hardware"] + kept + \
                (["FT-1T3's bought parts in"] if st == "FT-1T3" and "FT-1T3's bought parts in" in T else [])
            T[name] = dict(deps=list(dict.fromkeys(deps)), dur=0.0, hours=h[end], kind="labor", shop=True,
                           pair=PAIR_SPLIT)
            if ta[end] > 0:
                tn = f"{name}: the assistants' CNC"
                T[tn] = dict(deps=["shop booked", "McMaster stock and hardware"] + kept, kind="calendar", shop=True,
                             dur=TA_LEAD_WD[end] + ta[end] / TA_H_PER_DAY[end], hours=0.0, pair=PAIR)
                T[name]["deps"].append(tn)
        # the pieces the students' route sends out arrive on their quotes' dates (ordered Dec 14): whatever waits on
        # a stage's made parts waits on them too (the students' own work doesn't)
        for st, lead in student_outside_lead(d).items():
            name = SHOP_TASK.get(st)
            if name not in T or st not in sj:
                continue
            an = f"{name}: outside pieces in hand"
            T[an] = dict(deps=[], dur=ftlib.wd_from_calendar(lead) + OUT_SLACK_WD[end], hours=0.0, kind="calendar",
                         shop=False, pair=PAIR)
            for k2, t2 in T.items():
                if name in t2["deps"] and k2 != an:
                    t2["deps"].append(an)
        # the T3 block is cut on the Prototyping Lab's CNC before its bore goes to the wire EDM
        tb = "FT-1T3 pieces made: the assistants' CNC"
        if T3_GROUP in student_groups(d) and tb in T and "T3 bore, wire EDM (outside)" in T:
            T["T3 bore, wire EDM (outside)"]["deps"].append(tb)
        if pf:                                          # PF's machinists: the front's shop days, after PF's queue,
            T["PF work order and queue"] = dict(deps=[], dur=PF_QUEUE_WD[end], hours=0.0, kind="calendar",
                                                shop=False, pair=PAIR)   # on the pieces PF makes, not on arrivals
            pf_states = (list(BASE_TASKS) if d.get("route", "outside").startswith("byu") else []) + \
                (["FT-1T3"] if d["bed"] in ("t3", "d40_then_t3") and d.get("t3_route") == "byu_shop" else [])
            for st in pf_states:
                if SHOP_TASK[st] in T:
                    T[SHOP_TASK[st]]["deps"].append("PF work order and queue")
        for name, h, deps, holds in bjobs:
            T[name] = dict(deps=[x for x in deps if x in T], dur=0.0, hours=h[end] * LEARN[end], kind="labor",
                           shop=False, pair=PAIR)
            if holds in T:
                T[holds]["deps"].append(name)
        if extras[end] > 0:
            T["orders, redraws, hand work, safety paperwork"] = dict(deps=[], dur=0.0, hours=extras[end] * LEARN[end],
                                                                    kind="labor", shop=False, pair=PAIR)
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


def _simulate(T, ms, end, crew=None, person_h=None):
    """Event-driven list scheduling over the tasks the milestone waits on, in working days. Labor tasks take one
    person's hours: each ready task gets one person first (most remaining path first), then any free person joins the
    top tasks (at most two on a task, at the task's pair rate); machining only while the shops are open. Calendar
    tasks just take their time once their inputs are done. Time moves to the next task finishing or the next day,
    whichever is first, so a task ends when it ends and a chain of zero-length tasks takes no time."""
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
    # keep the network's own order (not the set's): ties in priority then break the same way in every process
    T = {k: dict(t, deps=[x for x in t["deps"] if x in anc]) for k, t in T.items() if k in anc}
    pace = max(crew * person_h["semester"][1], 1e-6)   # for the priorities only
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
    left = {k: (t["hours"] if t["kind"] == "labor" else t["dur"]) for k, t in T.items()}
    used = {k: 0.0 for k in T}
    time, done_set, n = 0.0, set(), 0
    eps = 1e-9
    while ms not in done_set and n < 200000:
        n += 1
        changed = True
        while changed:                                 # finish whatever is ready with nothing left, at this time
            changed = False
            for k in T:
                if k in done_set or not all(dd in done_set for dd in T[k]["deps"]):
                    continue
                start.setdefault(k, time)
                if left[k] <= eps:
                    finish[k] = time
                    done_set.add(k)
                    changed = True
        if ms in done_set:
            break
        ready = [k for k in T if k not in done_set and all(dd in done_set for dd in T[k]["deps"])]
        day = int(time + eps)
        is_open = shop_open(day)
        horizon = (day + 1) - time
        rate = {}                                      # per working day: days for calendar, one-person hours for labor
        for k in ready:
            if T[k]["kind"] == "calendar" and (not T[k]["shop"] or is_open):
                rate[k] = 1.0
        lab = sorted([k for k in ready if T[k]["kind"] == "labor" and not (T[k]["shop"] and not is_open)],
                     key=lambda k: -memo[k])
        ph = person_h[period_of(day)][end]
        give = {}
        if ph > 0 and lab:
            free = crew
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
                rate[k] = ph * (1.0 if g == 1 else T[k]["pair"])
        dt = horizon
        for k, r_ in rate.items():
            if r_ > 0:
                dt = min(dt, left[k] / r_)
        dt = max(dt, 1e-7)
        for k, r_ in rate.items():
            left[k] -= r_ * dt
            if k in give:
                used[k] += give[k] * ph * dt
        time += dt
        if abs(time - round(time)) < 1e-7:
            time = float(round(time))
    split = {}
    for k, t in T.items():
        if t["kind"] == "labor":
            grp = ("machining" if t["shop"] else "BYU builds" if "BYU" in k else
                   "cabinet" if k in (E.CAB_T0, E.CAB_T1) else
                   "orders, redraws, paperwork" if k.startswith("orders, redraws") else "assembly")
            split[grp] = split.get(grp, 0.0) + used[k]
    chain, k = [], ms
    while k in T:
        chain.append((k, round(finish.get(k, float("nan")), 1)))
        deps = [x for x in T[k]["deps"] if x in finish]
        if not deps:
            break
        k = max(deps, key=lambda x: finish[x])
    return dict(finish=finish.get(ms, float("inf")), hours_total=sum(split.values()), split=split,
                hours_after=after, chain=chain[::-1],
                T={k: (start.get(k), finish.get(k), T[k]["kind"], used[k] if T[k]["kind"] == "labor" else 0.0)
                   for k in T})


# ---------------------------------------------------------------------------------------------------------------
KNEE = dict(family="diy", laser="L1", cooling="loop", chamber="box", bed="d40_then_t3", t3_route="mix_cheap",
            t3_gas="bo", d40_gas="na", piston="thorlabs", powder="slit15", frame="g4b", route="outside", dump="eksma",
            window="d100", circuits="C", field_eval="prebooked", site="buy", handling="glove_bag", cylinder="wall",
            pump="yes", controls="rtc4_refurb_pc", monitoring="deferred", crew="2", recoater="zaber",
            frame_src="cut_8020", heater="lulzbot", cab="as_drawn", io="pinode", shop="students", owned="none",
            tax="paid", well="heated", edm="outside")


def money(x):
    return f"${round(x / 500.0) * 500:,.0f}"


if __name__ == "__main__":
    install()
    for name, dd in (("the front's knee, as the front prices it but purchases only", KNEE),
                     ("the same machine with BYU's machining and builds", dict(KNEE, route="byu_shop", t3_route="byu_shop",
                                                                               recoater="byu_belt", piston="byu_screw",
                                                                               frame_src="cut_byu", cab="lean",
                                                                               heater="generic", io="opta",
                                                                               owned="checked", tax="byu"))):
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
