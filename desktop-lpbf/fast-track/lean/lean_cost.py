"""A lean FT-1 under $35,000, all-in (PR 294, 2026-12-12).

The cheapest FT-1 that still makes first coupons on the Ø40 bed, costed for whoever pays for the build: everything
from an order on Mon 2026-12-14 to first coupons. Each of these is its own line:
  - the bought parts at their listing prices, with sales tax (the buyer is taken as not tax-exempt) and the shipping
    that shows, plus an allowance where it doesn't;
  - the made parts, by one of two variants (below);
  - the printed pieces (filament; the lab's H2D);
  - assembly and commissioning labor, at a placeholder rate (LABOR_RATE);
  - argon, powder and consumables for commissioning and BUILDS builds;
  - the glove bag the powder is loaded in;
  - a contingency (CONTINGENCY).
The CB 154 facility work (circuit, exhaust, argon plumbing, LSO, EHS) is listed in the README, outside the total.

The two made-parts variants:
  1  no BYU shop time: the flat parts from OSH Cut at Standard (one cart) and SendCutSend; each machined piece from
     the cheapest outside quote on this branch (Xometry, JLCCNC, SendCutSend CNC, and for the gas nozzle and
     collector JLC3DP's and Craftcloud's metal printing) that holds its drawing's tolerances and arrives by the
     lean network's need date; the Macor standoffs cut by hand in the lab;
  2  BYU's shop at $65/h for whatever isn't cut flat (the flat parts as in 1).
The variant-1 mix with no date rule (the cheapest that holds the tolerances) is reported as well.

Dates: the progression network (cad/ft_progression.py through orders/mock_orders.py: vendor lead times, card or PO,
the tasks each order holds), with this build's bought lines, and each state's made parts in hand on the day the
variant gives. "Expected" prices are the middle of each line's low-high range.

Inputs (re-run when any of them changes):
  ../parts.csv                   bought lines and their price ranges
  ../quotes/quotes.csv           OSH Cut (API), SendCutSend, JLCCNC, JLC3DP and Craftcloud reads
  ../fab/out/xometry-quotes.csv  Xometry's three tiers per piece, arrival dates for a Dec 14 order
  ../flat/out/hours_flat.json    the flat study's hours per piece (shop and hand work)
  ../printed/out/slice.csv       printer hours and filament per printed piece
  prices.csv                     public prices read for this request (tax, argon, powder, glove bag, filament,
                                 the Thorlabs stage bundle, a refurbished PC)

    /tmp/venv/bin/python desktop-lpbf/fast-track/lean/lean_cost.py
    # -> out/lean-bom.csv, out/made-parts.csv, out/orders.csv, out/summary.json, out/summary.md
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
for _p in (FT, FT / "cad", FT / "fab", FT / "orders", FT / "flat"):
    sys.path.insert(0, str(_p))
import fast_track as F        # noqa: E402
import ft_progression as FP   # noqa: E402
import mock_orders as MO      # noqa: E402
import plan as PL             # noqa: E402

ORDER_DAY = dt.date(2026, 12, 14)
HOLIDAYS = {dt.date(2026, 12, 24), dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1),
            dt.date(2027, 1, 18)}
TARGET = 35000.0
SHOP_RATE = 65.0          # $/h, BYU's shop (variant 2)
LABOR_RATE = 30.0         # $/h loaded: the request's placeholder. Change it here.
CREW = 1                  # people on each assembly and commissioning day (2 doubles the labor line)
HOURS_A_DAY = 8.0
CONTINGENCY = 0.10        # on everything but labor (why: README)
BUILDS = 5                # builds to first coupons, after commissioning
SHOP_PEOPLE = 2           # variant 2: two people in BYU's shop (fab/README.md's plan)
CARD_LIMIT = F.PO_LIMIT   # $3,500 a purchase on a card: the charge, so tax and shipping count (see PO_LIMIT below)
PO_DAYS = MO.PO_DAYS      # working days a purchase order waits (10-14)

# --------------------------------------------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------------------------------------------


def _csv(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


PARTS = {r["id"]: r for r in _csv(FT / "parts.csv")}
PRICES = {r["key"]: r for r in _csv(HERE / "prices.csv")}
QUOTES = _csv(FT / "quotes" / "quotes.csv")
XOM = {r["piece"]: r for r in _csv(FT / "fab" / "out" / "xometry-quotes.csv")}
HFLAT = {p["pid"]: p for p in json.loads((FT / "flat" / "out" / "hours_flat.json").read_text())["pieces"]}
SLICE = _csv(FT / "printed" / "out" / "slice.csv")


def price(key):
    r = PRICES[key]
    return float(r["low"]), float(r["high"])


TAX = price("tax_rate")[0]
# The buyer pays sales tax (the request), so a card's $3,500 covers the goods, the tax and the shipping: an order's
# goods at the high price stay under ($3,500 - $60 shipping) / (1 + tax) = $3,201. mock_orders' check uses this too.
CARD_SHIP_MARGIN = 60.0
PO_LIMIT = (CARD_LIMIT - CARD_SHIP_MARGIN) / (1 + TAX)
_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}
F.PO_LIMIT = PO_LIMIT
SHIP_TAXABLE = bool(price("ship_taxable")[0])


def num(x, default=None):
    try:
        return float(str(x).replace("$", "").replace(",", ""))
    except (TypeError, ValueError):
        return default


def wd(date):
    """BYU working days from the order day to date."""
    n, d = 0, ORDER_DAY
    while d < date:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n += 1
    return n


def wd_date(n):
    """The date of working day n after the order day (fractions round up)."""
    k, d = int(math.ceil(n - 1e-9)), ORDER_DAY
    while k > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            k -= 1
    return d


def add_wd(date, n):
    d = date
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n -= 1
    return d


def nice(d):
    return d.strftime("%a %b ") + str(d.day)


def r500(x):
    return int(round(x / 500.0)) * 500


def money(x):
    return f"${x:,.0f}"


# --------------------------------------------------------------------------------------------------------------
# 1. Bought parts
# --------------------------------------------------------------------------------------------------------------
# Every parts.csv line that FT-0 or FT-1 buys, and what the lean build does with it. KEEP: (quantity, why).
KEEP = {
    # S1: the optics bench
    "L1": (1, "the laser: rank 1 of PR 375's ranking (OCO's store, 30-day guarantee); the beam path, `process/` and "
              "`ftctl` were worked out for it. L1b (200 W) costs the same and fails the 400-500 W gate; rank 6 is "
              "cheaper with no returns (alternative lines)"),
    "L3": (1, "scan head (listing + delivery)"),
    "L4": (1, "f-theta lens: only if the head's own objective is the wrong focal length (measured at S1); "
              "expected = the middle of $0-540"),
    "L5b": (1, "RTC4 card"),
    "L6": (1, "+-15 V supply for the head"),
    "L7": (1, "XY2-100 and laser cables"),
    "L11": (1, "water-flow switch for the head's aperture cooling"),
    "L12": (1, "process fiber supports"),
    "C6": (1, "control cabinet"),
    "E4": (1, "scan-head frame (80/20)"),
    "S2": (2, "laser safety glasses"),
    "F1": (1, "6061 stock, seals and fasteners (variant 2's shop stock; variant 1 keeps the seals and fasteners)"),
    # S2: the box at full power into the dump
    "L8b": (1, "the box window as drawn (Ø100); the Ø50.8 option is a line below"),
    "L9": (1, "calorimetric power check: beam dump and flowmeter"),
    "E1": (1, "the box (Saginaw NEMA 4X)"),
    "S1": (1, "safety relay and interlock station"),
    "S5": (2, "tongue switches"),
    "S6": (1, "stray-beam thermostats"),
    "C2": (1, "Raspberry Pi 5 controller"),
    "C3": (1, "Pi I/O node (its MCC 134 has the spare thermocouple channels the monitoring uses later)"),
    "C4": (2, "signal relays"),
    # FT-0: heated plate, gas, oxygen
    "H1": (6, "the Ø40 bed's six cartridges (2 in the plate, 4 in the block); the T3 bed's 8 and the Ø25 platen's 1 "
              "come later"),
    "H3": (1, "thermocouples, glands, wire"),
    "H4": (1, "Macor rod (MK-03s), radiation shield, wiper"),
    "G1": (1, "argon regulator and flowmeter, 0-70 scfh: enough for the Ø40 bed's 27 L/min"),
    "G2": (1, "argon cylinder rental and first fill"),
    "G3": (1, "the 1/4 in. gas plumbing (FT-0's line, kept for FT-1 on the Ø40 bed)"),
    "G4": (1, "exhaust HEPA"),
    "G5": (1, "trace O2 analyzer (used)"),
    "G6": (1, "percent-range O2 transmitter on the exhaust"),
    "G7": (1, "three solenoid valves and the needle valve"),
    "G8": (1, "sample pump: only if the box's +5-10 mbar can't push the sample (expected = the middle of $0-791)"),
    "G9": (1, "purge diffuser and vent"),
    "G10": (1, "gas panel hardware"),
    "G10b": (1, "the cylinder stand (holds the one cylinder; the second slot is FT-1T3's)"),
    "G10d": (1, "CGA 032 inlet adapter for G1's hose"),
    "E6": (1, "door hold-down and relief"),
    "E8": (1, "dump water-line glands"),
    "M4": (1, "FT-0's hand spreader bar"),
    "S3": (1, "Class D extinguisher"),
    "S4": (1, "room O2-deficiency monitor"),
    # FT-1: recoater and piston
    "M1d": (1, "recoater stage X-LSM150B (the deck, shield and arm are drawn for it; the X-LSM100B saves $133 now "
               "and costs $3,004 at the T3 upgrade)"),
    "M1e": (1, "recoater cabling, less the field-wireable M8 male the X-VSR20A needed (8-week lead): low end without "
               "it, high end as listed"),
    "M3": (1, "hopper and blade"),
    "H5": (1, "second heater zone (plate and well block apart)"),
    "E7": (1, "box fan"),
}
# lines in place of another parts.csv line: lean line -> (the line it replaces, why)
SWAP = {
    "H2b": ("H2", "the 600 W heater supply from FT-0 on: with the LRS-350-24 the Ø40 bed's warm-up peaks at 15.3 A, "
                  "past the 15 A breaker (#364); bought once instead of H2 then H2b"),
    "L10p1": ("L10", "chiller: the cheapest listed unit sized for the laser (S&A two-loop, made in the PRC); L10 was "
                     "a $1,000-2,500 estimate"),
}
# every other line FT-0 or FT-1 buys, with the reason it is left out
DROP = {
    "L10": "replaced by L10p1",
    "L10w": "the building-water loop that replaced L10 in parts.csv (#493): the lean FT-1 keeps the cheapest chiller, "
            "L10p1, in its place",
    "H2": "replaced by H2b",
    "M2": "the Zaber X-VSR20A piston stage: replaced by Thorlabs' KMTS50E/M bundle (one O-ring in the gland)",
    "C5": "split: the PS14S 48 V supply goes on the Zaber order, the 24 V supply is Mean Well's at Mouser",
    "C7": "thermocouple extensions for MON6's patches: monitoring, later",
    "H4b": "the T3 block's standoffs: FT-1T3, later",
    "G1b": "86 L/min regulator and flowmeter: FT-1T3, later",
    "G2b": "second cylinder and header: FT-1T3, later",
    "G3b": "86 L/min plumbing: FT-1T3, later",
    "G10c": "86 L/min hose and adapters: FT-1T3, later",
    "F1t": "T3 stock: FT-1T3, later",
    "F1e": "the T3 block's wire EDM (MK-24): FT-1T3, later",
    "F2a": "BYU shop time: the variants' made parts instead",
    "F2b": "BYU shop time: the variants' made parts instead",
    "F2d": "FT-1T3's shop time: later",
    "P1": "glovebox: a glove bag instead (the glovebox is an alternative line)",
    "MON1": "layer camera: monitoring, later",
    "MON1b": "the T3 bed's camera lens: monitoring, later",
    "MON2": "raking lights: monitoring, later",
    "MON4": "coaxial photodiode: monitoring, later",
    "MON5": "acoustic emission: monitoring, later",
    "MON6": "extra thermocouples: monitoring, later",
    "MON8": "digitizer: monitoring, later",
    "MON8b": "digitizer cable: monitoring, later",
}

# lines ordered on day 0 with S1/S2's order from the same vendor, so that FT-0's McMaster order stays under the
# card limit (mock_orders.py orders a vendor over $3,500 one stage at a time; FT-0's McMaster lines come to $4,188 at
# the high end with S3, a purchase order that waits 10-14 working days): line -> (stage, the task it holds)
EARLY = {"S3": ("S2", "FT-0 assembled in the box"),         # so FT-0's McMaster order stays on a card
         "G10": ("S2", "FT-0 assembled in the box"),
         "H4": ("S2", "FT-0 assembled in the box")}         # and the Macor rod is in for the standoffs' hand work

# vendors mock_orders.py doesn't list: (region, lead working days, transit working days, basis)
V_EXTRA = {
    "Sign-In Global (chiller)": ("seller's location not read", (1, 5), (3, 10),
                                 "estimate: the listing gives no lead time; freight from a US or a PRC warehouse"),
    "Justrite": ("US", (2, 5), (3, 6), "estimate: a stocked stand, freight"),
    "Mouser": ("Mansfield TX", (0, 1), (2, 4), "in stock (2,744, parts.csv C5), ground"),
    "Glove bag seller": ("US", (0, 2), (2, 5), "estimate: a stocked catalog item, ground"),
    "Refurbished PC seller": ("US", (0, 2), (2, 5), "estimate: a stocked refurbished unit, ground"),
    "Powder seller": ("US", (1, 5), (2, 5), "estimate: a stocked bottle"),
    "Hopper bits seller": ("US", (1, 3), (2, 7), "estimate: the vibration motor's seller isn't read (parts.csv M3)"),
    # L1's eBay listing ended Dec 6; OCO Industrial's own store showed the unit in stock at $2,099.99 on Dec 11
    # (sourcing/2026-12-11-laser-and-used-parts.md section 1): the same seller and freight, paid by card
    "OCO Industrial (laser, LTL)": MO.V["eBay: laser (LTL)"],
}
MO.V.update(V_EXTRA)

# where each lean line ships from (mock_orders.VENDOR, plus the lines it doesn't name)
VENDOR = dict(MO.VENDOR)
VENDOR.update({"L10p1": "Sign-In Global (chiller)", "G10b": "Justrite", "G10d": "McMaster", "L12": "80/20 Inc.",
               "C1": "Refurbished PC seller", "H2b": "TRC Electronics", "M3": "Hopper bits seller",
               "L1": "OCO Industrial (laser, LTL)"})
# the task each line's arrival holds, beyond mock_orders.GATE
GATE = dict(MO.GATE)
GATE.update({"L10p1": "S2 FULL POWER INTO THE DUMP", "TH1": "stages arrive", "TH2": "stages arrive",
             "GB1": "FT-0 hand-spread layers and pads", "PWD": "FT-0 FIRST TRACKS"})

# shipping where the listing doesn't show it: an allowance a vendor order (estimate unless said)
SHIP_EST = {
    "McMaster": (10, 40), "Digi-Key": (0, 15), "Thorlabs": (15, 40), "SendCutSend": (0, 0), "Edmund Optics": (10, 30),
    "EKSMA Optics": (40, 90), "Zaber": (40, 120), "Solutions Direct": (0, 0), "80/20 Inc.": (0, 0),
    "Kele": (15, 40), "Alpha Omega": (15, 40), "LulzBot": (5, 15), "AutomationDirect": (0, 15),
    "TRC Electronics": (10, 25), "Digilent": (10, 20), "Adafruit": (10, 20), "Local gas supplier": (0, 50),
    "Tameson": (10, 25), "Mouser": (0, 10), "Justrite": (60, 150), "Sign-In Global (chiller)": (100, 250),
    "Glove bag seller": (10, 25), "Refurbished PC seller": (0, 30), "Powder seller": (15, 40),
    "eBay: laser (LTL)": (0, 0), "eBay: scan head": (0, 0), "eBay: f-theta lens": (0, 0), "eBay: RTC4 card": (8.80, 8.80),
    "eBay: O2 analyzer": (27.65, 27.65), "Chiller vendor": (100, 250), "Hopper bits seller": (5, 15),
    "OCO Industrial (laser, LTL)": (0, 0),
}
SHIP_NOTE = ("an allowance a vendor order where the listing shows none (estimate). Shown: L1's LTL freight and L3's "
             "delivery are in their prices; L5b's $8.80 and G5's $27.65 are as listed; E1's and E4's freight are in "
             "their high ends")


def line(i, qty, stage, item, vendor, lo, hi, why, source, gate=None, taxable=True, ship_in_price=False):
    return dict(id=i, item=item, vendor=vendor, stage=stage, gate=gate or MO.gate_of(i, stage), qty=qty, lo=lo,
                hi=hi, exp=(lo + hi) / 2.0, why=why, source=source, taxable=taxable, ship_in_price=ship_in_price,
                later=False, note="")


def bought_lines():
    out = []
    covered = set(DROP)
    for i, (q, why) in KEEP.items():
        r = PARTS[i]
        st = MO.stage_of(i, r)
        lo, hi = q * float(r["unit_low"]), q * float(r["unit_high"])
        if i == "M1e":     # the cordset ($19.82) and, at the high end, the field-wireable M8 male ($41.28, Digi-Key);
            lo, hi = 19.82, 19.82 + 41.28       # the X-USBDC ($46 of $107.10) goes on Zaber's order: ZU1
        item = r["item"]
        if i == "M3":           # less the hopper's made pieces (MK-08a-e), which the made-parts lines price
            lo, hi = 30.0, 80.0
            item = ("Moving hopper's bought parts: QFF-130DHVZ-12290 vibration motor, 4 x 3/32 in. blind rivets, "
                    "silicone cord for the blade, two 304 ties, the high-flex cable (the sheet pieces, arm and "
                    "bracket are made parts)")
        gate = None
        if i in EARLY:                                    # ordered on day 0 with S1/S2's order from the same vendor
            st, gate = EARLY[i]
        out.append(line(i, q, st, item, VENDOR.get(i, "McMaster"), lo, hi, why,
                        f"parts.csv {i}: {r['basis'][:120]}" + ("; $80-200 less the made pieces: $30-80 (estimate)"
                                                                 if i == "M3" else ""),
                        gate=gate, ship_in_price=i in ("L1", "L3", "E1", "E4")))
        covered.add(i)
    for i, (rep, why) in SWAP.items():
        r, rr = PARTS[i], PARTS[rep]
        st = MO.stage_of(rep, rr)
        out.append(line(i, 1, st, r["item"], VENDOR.get(i, VENDOR.get(rep, "McMaster")), float(r["unit_low"]),
                        float(r["unit_high"]), why, f"parts.csv {i}: {r['basis'][:120]}", gate=GATE.get(i)))
        covered |= {i, rep}
    # lines this build adds (prices.csv)
    lo, hi = price("kmts50e")
    out.append(line("TH1", 1, "FT-1", PRICES["kmts50e"]["item"], "Thorlabs", lo, hi,
                    "piston stage: 44 N vertical carries the rod with ONE O-ring at 10 % squeeze in the gland MK-07 "
                    "(36-47 % of the rating, analysis/out/fea/struct.md); two O-rings break out at 116 %",
                    "prices.csv kmts50e", gate="stages arrive"))
    lo, hi = price("paa701")
    out.append(line("TH2", 1, "FT-1", PRICES["paa701"]["item"], "Thorlabs", lo, hi, "if the 0.5 m cable is short",
                    "prices.csv paa701", gate="stages arrive"))
    out.append(line("C5a", 1, "FT-1", "Zaber PS14S-48V37 (48 V 3.75 A) for the X-LSM150B", "Zaber", 112.0, 112.0,
                    "C5's 48 V supply, on the Zaber order", "parts.csv C5 basis (Zaber $112)"))
    out.append(line("ZU1", 1, "FT-1", "Zaber X-USBDC (M8 female to USB-A, 2 m): the PC to the X-LSM150B", "Zaber",
                    46.0, 46.0, "M1e's Zaber part, bought from Zaber", "zaber.com/products/accessories/X-USBDC: $46, "
                    "lead time 1-5 days (read 2026-12-12 05:14 UTC)", gate="stages arrive"))
    lo, hi = price("c5_mouser")
    out.append(line("C5b", 1, "FT-1", "Mean Well SDR-240-24 (24 V 10 A DIN) and a DDR-30G-12 converter", "Mouser",
                    lo + 20.0, hi + 35.0, "C5's 24 V control supply at Mouser's price, and its 12 V converter",
                    "prices.csv c5_mouser + parts.csv C5 (DDR-30G-12 $20-35, estimate)"))
    lo, hi = price("recoater_jbox")
    out.append(line("JB1", 1, "FT-1", PRICES["recoater_jbox"]["item"], "Digi-Key", lo, hi,
                    "the X-VSR20A carried the recoater's power and USB; without it, a box outside the enclosure "
                    "does", "prices.csv recoater_jbox (estimate)"))
    lo, hi = price("spare_glands")
    out.append(line("FIT1", 1, "S2", PRICES["spare_glands"]["item"], "McMaster", lo, hi,
                    "monitoring, fit now: the cables come in without drilling a box that has seen powder",
                    "prices.csv spare_glands (estimate)"))
    lo, hi = price("refurb_pc")
    out.append(line("C1", 1, "S1", PRICES["refurb_pc"]["item"], "Refurbished PC seller", lo, hi,
                    "the RTC4's PC: none assumed free (C1 is $0-1,000 in parts.csv)", "prices.csv refurb_pc",
                    gate=MO.RTC_TASK))
    covered.add("C1")
    lo, hi = price("glove_bag")
    out.append(line("GB1", 1, "FT-0", PRICES["glove_bag"]["item"], "Glove bag seller", lo, hi,
                    "the cheapest workable powder handling: load the hopper and the dose cup under argon; none "
                    "assumed free", "prices.csv glove_bag", gate="FT-0 hand-spread layers and pads"))
    # every FT-0 / FT-1 line is accounted for
    need = {i for i, r in PARTS.items() if num(r["FT0"], 0) or num(r["FT1"], 0)}
    missing = sorted(need - covered)
    if missing:
        raise SystemExit(f"parts.csv lines FT-0 or FT-1 buys that lean_cost.py doesn't place: {missing}")
    return out


# --------------------------------------------------------------------------------------------------------------
# 2. Made parts
# --------------------------------------------------------------------------------------------------------------
MONITORING_PIECES = {
    "MK-19": "port rings (now MK-19b and MK-21a, the camera and light port blocks)",
    "MK-19b": "camera port blocks", "MK-21a": "light-port blocks", "MK-20a": "camera post foot",
    "MK-20c": "Scheimpflug wedges", "MK-22a": "coaxial photodiode's branch plate", "MK-15d": "AE sensor hold-down",
}
PRINTED = {"MK-18a": "S1 guide-laser target stand (PC, H2D)", "MK-17b": "FT-0 lead terminal bracket (PC, H2D)"}
SCS_SHEET = {"MK-08a", "MK-08b", "MK-08c-1", "MK-08c-2", "MK-08c-3"}   # SendCutSend: OSH Cut has no 0.031 in. 304
NOZZLE = ("MK-11a", "MK-11b")
FLAT_SET = "FT-1 flat set (S1..FT-1)"
TIGHT = re.compile(r"±\.000[0-9]|±\.001|±\.002")


def lean_pieces():
    """The flat study's pieces to FT-1 (states S1-FT-1), less the monitoring pieces and MK-17 (bought)."""
    out = []
    for pid, p in HFLAT.items():
        if p["state"] not in ("S1", "S2", "FT-0", "FT-1"):
            continue
        if pid in MONITORING_PIECES or p["disposition"] == "bought":
            continue
        out.append(pid)
    return out


def osh_parts(note):
    m = re.search(r"parts \(qty incl\. spares\): (.*?)(?: \||$)", note)
    return {a: int(b) for a, b in re.findall(r"(MK-[\w-]+?) x(\d+)", m.group(1))}


def osh_set():
    """OSH Cut's one-cart read of the FT-1 flat set at Standard, and each part's own Standard price at the cart's
    quantity (each part priced in a cart of its own, the same hour)."""
    cart = next(r for r in QUOTES if r["part"].startswith(FLAT_SET) and r["option"] == "Standard"
                and r["site"] == "OSH Cut")
    parts = osh_parts(cart["note"])
    each = {}
    for r in QUOTES:
        if r["site"] == "OSH Cut" and r.get("source") == "API" and r["option"] == "Standard" \
                and not r["part"].startswith("FT-1") and r["part"] in parts and int(num(r["qty"], 0)) == parts[r["part"]]:
            each[r["part"]] = num(r["price_usd"])
    miss = [p for p in parts if p not in each]
    if miss:
        raise SystemExit(f"OSH Cut per-part Standard prices missing for {miss}")
    return cart, parts, each


def scs_sheet():
    """SendCutSend's browser reads for the hopper walls (bent) and the clamp plates, qty 1 each."""
    best = {}
    for r in QUOTES:
        if r["site"] == "SendCutSend" and r["part"] in SCS_SHEET and num(r["qty"]) == 1 and num(r["price_usd"]):
            bent = "bent" in r["process"]
            if r["part"] in ("MK-08a", "MK-08b") and not bent:
                continue
            best[r["part"]] = min(best.get(r["part"], 1e9), num(r["price_usd"]))
    return best


def jlccnc():
    """JLCCNC per piece (Standard build, qty 1, 6061 by default) and the Expedited / Economic factors from batch 1."""
    each, batch = {}, {}
    for r in QUOTES:
        if r["site"] != "JLCCNC":
            continue
        if r["part"].startswith("JLCCNC batch 1") and num(r["qty"]) == 10:
            batch[r["option"].split()[0]] = num(r["price_usd"])
            batch["ship"] = num(r["shipping_usd"])
        elif r["option"].startswith("Standard") and num(r["qty"]) == 1 and num(r["price_usd"]):
            each[r["part"]] = num(r["price_usd"])
    f = {k: batch[k] / batch["Standard"] for k in ("Expedited", "Standard", "Economic")}
    return each, f, batch["ship"]


def jlc3dp_metal(pid):
    """Metal printing for the nozzle and collector: JLC3DP's Al 6061 SLM and Craftcloud's AlSi10Mg DMLS, cheapest and
    fastest, from printed/quotes (read 2026-12-11; arrival dates moved two working days for a Dec 14 order)."""
    out = []
    for r in QUOTES:
        if r["part"] != pid or r["site"] not in ("JLC3DP", "Craftcloud"):
            continue
        mat = r["material"]
        if not ("Al 6061" in mat or "AlSi10Mg" in mat):
            continue
        m = re.search(r"(\d{4}-\d{2}-\d{2})", r["ship_or_delivery_date"])
        if not m or not num(r["price_usd"]):
            continue
        arr = add_wd(dt.date.fromisoformat(m.group(1)), 2)
        out.append(dict(vendor=r["site"], route=f"{mat} ({r['option'].split(':')[0]})", price=num(r["price_usd"]),
                        arr=(wd(arr), wd(arr)), tol_ok=True, lab_h=1.0, note="about 1 h of finishing (printed/README.md)"))
    # Craftcloud AlSi10Mg rows are summarized in printed/quotes/summary.csv; add them if quotes.csv lacks them
    if not any("AlSi10Mg" in o["route"] for o in out):
        for r in _csv(FT / "printed" / "quotes" / "summary.csv"):
            if r["part"] == pid and r["material_class"].startswith("AlSi10Mg"):
                for k, d in (("cheapest", r["cheapest_arrives_by"]), ("fastest", r["fastest_arrives_by"])):
                    arr = add_wd(dt.date.fromisoformat(d), 2)
                    out.append(dict(vendor="Craftcloud", route=f"AlSi10Mg DMLS ({k})", price=num(r[f"{k}_usd"]),
                                    arr=(wd(arr), wd(arr)), tol_ok=True, lab_h=1.0,
                                    note="about 1 h of finishing (printed/README.md)"))
    return out


def outside_options(pid, jl, jf, osh_flat_price):
    """Every outside route this branch has a price for, for one machined (or metal-printed) piece."""
    x = XOM.get(pid, {})
    tol = x.get("callout_tolerance", "")
    tight = bool(TIGHT.search(tol))
    mat = x.get("material", "")
    is6061 = "6061" in mat
    opts = []
    for tier in ("least", "standard", "fastest"):
        p, a = num(x.get(f"xometry_ft1_{tier}_usd")), x.get(f"xometry_ft1_{tier}_own_arrives", "")
        if p and a:
            d = dt.date.fromisoformat(a[:10])
            opts.append(dict(vendor="Xometry", route=f"Xometry {tier}", price=p, arr=(wd(d), wd(d)), tol_ok=True,
                             lab_h=0.0, note=f"with the drawing's tolerances ({tol})"))
    if pid in jl and is6061:
        for tier, (lo, hi) in (("Expedited", (5, 7)), ("Standard", (8, 10)), ("Economic", (13, 15))):
            opts.append(dict(vendor="JLCCNC", route=f"JLCCNC {tier}", price=round(jl[pid] * jf[tier], 2),
                             arr=(lo, hi), tol_ok=not tight, lab_h=0.0,
                             note="ISO 2768-m, no fits; build days + UPS 2-4 business days (quotes/README.md)"))
    q = num(x.get("sendcutsend_usd_qty_ft1"))
    if q and x.get("sendcutsend_arrives"):
        d = add_wd(dt.date.fromisoformat(x["sendcutsend_arrives"][:10]), 2)     # read Dec 10-11: + 2 working days
        opts.append(dict(vendor="SendCutSend CNC", route="SendCutSend CNC", price=q, arr=(wd(d), wd(d) + 1),
                         tol_ok=not tight, lab_h=0.0, note="shapes without their fits"))
    if pid in NOZZLE:
        opts += jlc3dp_metal(pid)
        if osh_flat_price:
            h = HFLAT[pid]["flat"]
            opts.append(dict(vendor="OSH Cut", route="flat stack (OSH Cut cart)", price=osh_flat_price,
                             arr=(5, 6), tol_ok=True, lab_h=h["total_h"] - h["cam_h"],
                             note="the flat study's layered version, assembled in the lab"))
    return opts


def made_parts(need_wd):
    """Both variants' made parts: per piece, its route, price, arrival and hand hours."""
    pieces = lean_pieces()
    cart, set_parts, each = osh_set()
    ratio = num(cart["price_usd"]) / sum(each.values())          # the cart's price against its parts priced alone
    scs = scs_sheet()
    jl, jf, jl_ship = jlccnc()
    # the lean OSH Cut cart: the set's parts less those printed, deferred or sent to SendCutSend
    def lean_cart(include_nozzle):
        keep = {}
        for p, q in set_parts.items():
            base = re.sub(r"-(\d|blank)$", "", p)
            if base in PRINTED or base in MONITORING_PIECES or p in SCS_SHEET:
                continue
            if base in NOZZLE and not include_nozzle:
                continue
            keep[p] = q
        return keep
    ratio_dec11 = ratio
    fresh = fresh_osh()
    if fresh:               # scale the single-part prices to the fresh cart's total, so the pieces add up to it
        v1_cart = {p: q for p, q in lean_cart(False).items() if p not in ("MK-02a-blank", "MK-05")}
        ratio = fresh[1][0] / sum(each[p] for p in v1_cart)
    nozzle_flat = {pid: ratio * sum(v for p, v in each.items() if p.startswith(pid + "-")) for pid in NOZZLE}
    rows = []
    for pid in pieces:
        p = HFLAT[pid]
        disp = p["disposition"]
        fl = p["flat"]
        r = dict(pid=pid, state=p["state"], qty=p["qty"], name=p["name"], disposition=disp)
        if pid in PRINTED:
            r.update(kind="printed")
        elif pid == "MK-03s":
            r.update(kind="hand")                      # Macor: diamond saw, drill, lap (the flat study's simplest)
        elif pid in NOZZLE:
            r.update(kind="nozzle")
        elif disp in ("flat", "already sheet"):
            r.update(kind="flat")
        else:
            r.update(kind="machined")
        r["opts"] = outside_options(pid, jl, jf, nozzle_flat.get(pid)) if r["kind"] in ("machined", "nozzle") else []
        rows.append(r)
    return dict(rows=rows, cart=cart, set_parts=set_parts, each=each, ratio=ratio, lean_cart=lean_cart, scs=scs,
                jl_ship=jl_ship, nozzle_flat=nozzle_flat, ratio_dec11=ratio_dec11, fresh=fresh)


def choose(opts, need, rule):
    """rule 'need': the cheapest (price + hand hours at LABOR_RATE) that holds the tolerances and arrives by the need
    day, else the earliest; rule 'cheap': the cheapest that holds the tolerances."""
    ok = [o for o in opts if o["tol_ok"]]
    if not ok:
        return None
    cost = lambda o: o["price"] + o["lab_h"] * LABOR_RATE    # noqa: E731
    if rule == "need":
        on_time = [o for o in ok if o["arr"][0] <= need]
        if on_time:
            return min(on_time, key=cost)
        return min(ok, key=lambda o: (o["arr"][0], cost(o)))
    return min(ok, key=cost)


# --------------------------------------------------------------------------------------------------------------
# 3. The network: first coupons
# --------------------------------------------------------------------------------------------------------------
BUILD_TASKS = ["S1 optics bench assembled", "S1 guide-laser and scanner checks", "box cut and fitted",
               "S2 interlocks wired and proven", "S2 FULL POWER INTO THE DUMP", "FT-0 assembled in the box",
               "FT-0 purge and heat (O2 log)", "FT-0 FIRST TRACKS", "FT-0 hand-spread layers and pads",
               "FT-0 -> FT-1 upgrade", "FT-1 re-commission", "FT-1 powder layers: dose, spread, pads",
               "FT-1 FIRST COUPONS"]
GAS_TASKS = ["FT-0 purge and heat (O2 log)", "FT-0 FIRST TRACKS", "FT-0 hand-spread layers and pads",
             "FT-1 re-commission", "FT-1 powder layers: dose, spread, pads"]
GOAL = "FT-1 FIRST COUPONS"


def network(bought, done):
    """mock_orders.plan() with this build's bought lines, and each state's made-parts task replaced by the day (early,
    late) the variant has them in hand. Returns the plan's lines, boxes, tasks and the forward pass."""
    real_lines, real_tasks = MO.lines, FP.tasks_for
    real_gate, real_vendor = MO.GATE, MO.VENDOR

    def tasks_for(scn):
        t = real_tasks(scn)
        for s, n in PL.SHOP.items():
            if s in done:
                t[n] = (done[s], [], f"lean: made parts in hand on working day {done[s][0]:.1f}-{done[s][1]:.1f}",
                        t[n][3])
        return t
    MO.lines = lambda: [dict(x) for x in bought]
    FP.tasks_for = tasks_for
    MO.GATE, MO.VENDOR = GATE, VENDOR
    try:
        L, boxes, tasks, f = MO.plan()
    finally:
        MO.lines, FP.tasks_for, MO.GATE, MO.VENDOR = real_lines, real_tasks, real_gate, real_vendor
    return L, boxes, tasks, f


def need_days(bought):
    """For each state: the latest working day its made parts can be in hand without moving first coupons, at the
    early end, the other states' parts in hand on day 0."""
    base = {s: (0.0, 0.0) for s in ("S1", "S2", "FT-0", "FT-1")}
    f0 = network(bought, base)[3][GOAL][2]
    need = {}
    for s in base:
        lo, hi = 0.0, 40.0
        while hi - lo > 0.25:
            mid = (lo + hi) / 2
            d = dict(base)
            d[s] = (mid, mid)
            if network(bought, d)[3][GOAL][2] > f0 + 1e-6:
                hi = mid
            else:
                lo = mid
        need[s] = round(lo, 2)
    return need, f0


def critical_chain(tasks, f, end=0):
    chain, k = [], GOAL
    while k:
        chain.append((k, round(f[k][2 + end], 1)))
        deps = tasks[k][1]
        if not deps:
            break
        k = max(deps, key=lambda x: f[x][2 + end])
    return chain[::-1]


# --------------------------------------------------------------------------------------------------------------
# 4. Consumables, printing, labor
# --------------------------------------------------------------------------------------------------------------


def argon_powder():
    b = F.build_time_and_gas()                    # 10 and 15 mm builds on the Ø40 plate
    p = F.purge()[-1]                             # to 100 ppm
    nozzle_m3_h = b[0]["nozzle_L_min"] * 60 / 1000
    build_m3 = (BUILDS * b[0]["argon_m3_low"], BUILDS * b[1]["argon_m3_high"])
    days = [sum(FP_TASKS[t][0][j] for t in GAS_TASKS) for j in (0, 1)]
    flow_h = (1.5, 3.0)                           # hours of gas flow a commissioning day (estimate)
    com_m3 = (days[0] * (p["argon_L_low"] / 1000 + flow_h[0] * nozzle_m3_h),
              days[1] * (p["argon_L_high"] / 1000 + flow_h[1] * nozzle_m3_h))
    tot = (build_m3[0] + com_m3[0], build_m3[1] + com_m3[1])
    refill = price("argon_refill")
    rent = price("cylinder_rent")
    cyl = [t / F.CYLINDER_M3 for t in tot]
    refills = [max(0, math.ceil(c - 1e-9) - 1) for c in cyl]       # G2 includes the first fill
    months = (1, 2)                               # cylinder rental beyond G2's first month (estimate)
    argon = (refills[0] * refill[0] + months[0] * rent[0], refills[1] * refill[1] + months[1] * rent[1])
    # powder: the builds' doses, plus commissioning layers and the hopper's heel (estimate)
    g_build = (BUILDS * b[0]["powder_g"], BUILDS * b[1]["powder_g"])
    g_com = (150.0, 400.0)
    g_heel = (100.0, 200.0)
    g = (g_build[0] + g_com[0] + g_heel[0], g_build[1] + g_com[1] + g_heel[1])
    pack = price("powder_pack_kg")[0]
    kg = [max(pack, math.ceil(x / 1000 / pack) * pack) for x in g]
    pkg = price("powder_kg")
    powder = (kg[0] * pkg[0], kg[1] * pkg[1])
    return dict(build_m3=build_m3, com_days=days, com_m3=com_m3, total_m3=tot, cylinders=cyl, refills=refills,
                argon_usd=argon, powder_g=g, powder_kg=kg, powder_usd=powder, flow_h=flow_h)


def printing():
    """The printed pieces and fixtures on the lab's H2D (printed/out/slice.csv), and the service-bureau price of the
    four pieces (printed/quotes/summary.csv). Returns rows (piece, use, grade, hours, grams, service quote)."""
    sl = {r["piece"]: r for r in SLICE}
    q = {}
    for r in _csv(FT / "printed" / "quotes" / "summary.csv"):
        if r["material_class"].startswith("PLA"):
            q[r["part"]] = (float(r["cheapest_usd"]), r["cheapest_arrives_by"])
    use = [("MK-18a", "lean: S1 guide-laser target stand", "PC"), ("MK-17b", "lean: FT-0 lead terminal bracket", "PC"),
           ("MK-20a", "deferred with monitoring: camera post foot", "PC"),
           ("MK-20c", "deferred with monitoring: Scheimpflug wedges (3)", "PC, 0.2 mm nozzle"),
           ("MK-02a", "fixture: window ring, fit-check copy", "PETG"),
           ("MK-02d", "fixture: slide holder base, fit-check copy", "PETG"),
           ("MK-02e", "fixture: slide holder cover, fit-check copy", "PETG"),
           ("MK-10a", "fixture: beam tube half-shells, fit-check copy", "PETG"),
           ("MK-01", "fixture: deck, fit-check copy and drill template", "PETG")]
    rows = []
    for pid, u, g in use:
        r = sl[pid]
        rows.append(dict(piece=pid, use=u, grade=g, hours=float(r["hours_total"]), grams=float(r["filament_g_total"]),
                         quote=q.get(pid)))
    return rows


# --------------------------------------------------------------------------------------------------------------
# 5. The variants
# --------------------------------------------------------------------------------------------------------------
FP_TASKS = FP.tasks_for(MO.SCENARIO)
JLCCNC_SHIP = 36.20            # UPS on the smaller JLCCNC batch (quotes.csv): charged once an order
FLAT_ARRIVE = (5, 6)           # OSH Cut Standard: 'Ships in 4 business days', + 1 day in transit (plan_flat.py)
FRESH = HERE / "oshcut" / "lean_carts.csv"      # oshcut_lean_cart.py's re-quote of the lean carts, if it has run


def fresh_osh():
    """The lean carts' Standard totals from oshcut_lean_cart.py: {1: (total, ship date), 2: ..., 'valid': ...}."""
    if not FRESH.exists():
        return None
    out = {}
    for r in _csv(FRESH):
        if r["lead"] == "Standard":
            out[1 if r["cart"] == "variant 1" else 2] = (float(r["total_usd"]), r["ship_date"])
            out["valid"], out["read"] = r["prices_valid_until"], r["read_utc"]
    return out if 1 in out and 2 in out else None


FRESH_OSH = fresh_osh()
if FRESH_OSH:                  # ships Thu Dec 17 for a Monday order (read 2026-12-12), in 1-2 days
    FLAT_ARRIVE = (wd(dt.date.fromisoformat(FRESH_OSH[1][1])) + 1, wd(dt.date.fromisoformat(FRESH_OSH[1][1])) + 2)
SCS_ARRIVE = (3, 4)            # SendCutSend: 'as soon as Dec 15-16' read Dec 10-11, + 2 working days
PRINT_DONE = (1, 2)            # the H2D, same or next day
HAND_DONE = (2, 3)             # the Macor standoffs: H4's rod in on day 1-2, then a morning's hand work


def cart_price(M, parts):
    return M["ratio"] * sum(M["each"][p] for p in parts)


def cart_parts(M, variant, nozzle_flat):
    keep = {}
    for p, q in M["set_parts"].items():
        base = re.sub(r"-(\d|blank)$", "", p)
        if base in PRINTED or base in MONITORING_PIECES or p in SCS_SHEET:
            continue
        if base in NOZZLE and not nozzle_flat:
            continue
        if variant == 1 and p in ("MK-02a-blank", "MK-05"):     # bought finished outside in variant 1
            continue
        keep[p] = q
    return keep


def opt_cost(o):
    """What an option costs the buyer: its price, the lab's hand hours on it, and JLCCNC's shipping for its order."""
    return o["price"] + o["lab_h"] * LABOR_RATE + (JLCCNC_SHIP if o["vendor"] == "JLCCNC" else 0.0)


def outside_rows(M):
    return [r for r in M["rows"] if r["kind"] in ("machined", "nozzle")]


def cheapest_choice(M):
    ch = {}
    for r in outside_rows(M):
        ok = [o for o in r["opts"] if o["tol_ok"]]
        if not ok:
            raise SystemExit(f"no outside route holds {r['pid']}'s tolerances")
        ch[r["pid"]] = min(ok, key=opt_cost)
    return ch


def channel_of(total):
    return "PO" if total >= PO_LIMIT else "card"


def first_coupons(bought, v):
    f = network(bought, v["done"])[3]
    return f[GOAL][2], f[GOAL][3]


def optimize(M, bought, target):
    """Variant 1's mix: start from the cheapest outside route for every piece, then, while first coupons (early end)
    come after `target`, buy the cheapest change that brings them forward: for one state, every piece of it moved to
    its cheapest route that arrives by a given day. Card limits are inside variant1() (a vendor over $3,500 waits for a
    purchase order), so a change that pushes a vendor over the limit doesn't pay. Returns the mix and its log."""
    ch = cheapest_choice(M)
    v = variant1(M, ch)
    fc = first_coupons(bought, v)
    log = [("cheapest route for every piece", 0.0, fc[0])]
    for _ in range(12):
        if fc[0] <= target + 1e-9:
            break
        best = None
        for s in ("S1", "S2", "FT-0", "FT-1"):
            rows = [r for r in outside_rows(M) if r["state"] == s]
            days = sorted({o["arr"][0] for r in rows for o in r["opts"] if o["tol_ok"]})
            for T in days:
                new, extra = dict(ch), 0.0
                for r in rows:
                    cur = ch[r["pid"]]
                    if cur["arr"][0] <= T:
                        continue
                    ok = [o for o in r["opts"] if o["tol_ok"] and o["arr"][0] <= T]
                    if not ok:
                        new = None
                        break
                    o = min(ok, key=opt_cost)
                    new[r["pid"]] = o
                    extra += opt_cost(o) - opt_cost(cur)
                if new is None or new == ch:
                    continue
                f2 = first_coupons(bought, variant1(M, new))
                gain = fc[0] - f2[0]
                if gain > 1e-9:
                    score = (extra / gain, extra)
                    if best is None or score < best[0]:
                        best = (score, new, f2, f"{s}: every piece in hand by working day {T}", extra)
        if best is None:
            break
        ch, fc = best[1], best[2]
        log.append((best[3], best[4], fc[0]))
    return ch, log


def variant1(M, ch):
    """Variant 1 for a given mix (piece -> outside option): per piece its route, price, arrival and hand hours; the
    made-parts orders (card or PO); and the day each state's made parts are in hand (early, late)."""
    nozzle_flat = all(ch[p]["route"].startswith("flat") for p in NOZZLE)
    cart = cart_parts(M, 1, nozzle_flat)
    rows, orders = [], {}

    def add(vendor, amount, ship=(0.0, 0.0), note=""):
        o = orders.setdefault(vendor, dict(vendor=vendor, lo=0.0, hi=0.0, ship=(0.0, 0.0), note=note))
        o["lo"] += amount[0]
        o["hi"] += amount[1]
        o["ship"] = (max(o["ship"][0], ship[0]), max(o["ship"][1], ship[1]))
    osh = cart_price(M, cart)
    if M["fresh"] and not nozzle_flat:
        add("OSH Cut", (M["fresh"][1][0],) * 2, (20.0, 60.0), f"one cart at Standard, re-quoted {M['fresh']['read']} "
            f"(oshcut_lean_cart.py), prices valid until {M['fresh']['valid']}")
    else:
        add("OSH Cut", (osh, osh * 1.10), (20.0, 60.0), "one cart at Standard, priced from the 2026-12-11 set cart "
            "(the parts this build keeps, at the cart's ratio to their single-part prices); high end +10 % until "
            "re-quoted")
    add("SendCutSend", (sum(M["scs"].values()),) * 2, (0.0, 0.0),
        "hopper walls (bent) and the cord clamp's three plates; shipping free at set size")
    for r in M["rows"]:
        s, pid, k = r["state"], r["pid"], r["kind"]
        fl = HFLAT[pid]["flat"]
        if k == "flat":
            v = "SendCutSend" if pid in ("MK-08a", "MK-08b", "MK-08c") else "OSH Cut"
            a = SCS_ARRIVE if v == "SendCutSend" else FLAT_ARRIVE
            parts = [p for p in M["set_parts"] if re.sub(r"-(\d|blank)$", "", p) == pid]
            if v == "SendCutSend":
                pr = M["scs"].get(pid, 0.0) + sum(M["scs"].get(p, 0.0) for p in parts if p != pid)
            else:
                pr = cart_price(M, {p: 1 for p in parts if p in cart})
            row = dict(route=f"flat: {v}", vendor=v, price=pr, arr=a, lab_h=max(fl["total_h"] - fl["cam_h"], 0.0))
        elif k == "printed":
            row = dict(route="printed on the H2D (PC)", vendor="lab H2D", price=0.0, arr=PRINT_DONE,
                       lab_h={"MK-18a": 0.3, "MK-17b": 0.2}[pid])
        elif k == "hand":
            row = dict(route="hand: diamond saw, drill, lap (H4's Macor rod)", vendor="lab", price=0.0, arr=HAND_DONE,
                       lab_h=fl["total_h"])
        else:
            o = ch[pid]
            row = dict(route=o["route"], vendor=o["vendor"], price=o["price"], arr=o["arr"], lab_h=o["lab_h"] + 0.25,
                       note=o.get("note", ""))
            if o["route"].startswith("flat"):
                row.update(price=M["nozzle_flat"][pid], vendor="OSH Cut")
            else:
                add(o["vendor"], (o["price"], o["price"]),
                    (JLCCNC_SHIP, JLCCNC_SHIP) if o["vendor"] == "JLCCNC" else (0.0, 0.0))
        row.update(pid=pid, state=s, qty=r["qty"], name=r["name"], kind=k)
        rows.append(row)
    for o in orders.values():
        o["channel"] = channel_of(o["hi"])
    done = {s: [0.0, 0.0] for s in ("S1", "S2", "FT-0", "FT-1")}
    for row in rows:
        o = orders.get(row["vendor"])
        a = list(row["arr"])
        if o and o["channel"] == "PO":                 # a purchase order waits 10-14 working days first
            a = [a[0] + PO_DAYS[0], a[1] + PO_DAYS[1]]
        row["arr_eff"] = a
        h = math.floor(row["lab_h"] / (HOURS_A_DAY * CREW) + 0.5)    # its hand work once it is in, in whole days
        done[row["state"]][0] = max(done[row["state"]][0], a[0] + h)
        done[row["state"]][1] = max(done[row["state"]][1], a[1] + h)
    done = {s: (round(d[0], 2), round(d[1], 2)) for s, d in done.items()}
    return dict(rows=rows, orders=orders, done=done, lab_h=sum(r["lab_h"] for r in rows), nozzle_flat=nozzle_flat,
                choice=ch)


def variant2_mix(M, bought, ch):
    """Variant 2 takes the flat, printed and nozzle pieces from variant 1's routes; the nozzle and collector, though,
    are picked again here (the shop is quicker than Xometry, so they may now set FT-0's date): the cheapest pair that
    gives the earliest first coupons."""
    rows = {r["pid"]: r for r in outside_rows(M)}
    days = sorted({o["arr"][0] for p in NOZZLE for o in rows[p]["opts"] if o["tol_ok"]})
    best, log = None, []
    for T in days:
        new = dict(ch)
        ok = True
        for p in NOZZLE:
            opts = [o for o in rows[p]["opts"] if o["tol_ok"] and o["arr"][0] <= T and not o["vendor"] == "Xometry"]
            if not opts:
                ok = False
                break
            new[p] = min(opts, key=opt_cost)
        if not ok:
            continue
        v1x = variant1(M, new)
        v2 = variant2(M, v1x)
        v2["v1rows"] = v1x["rows"]
        v2["v1nozzle_flat"] = v1x["nozzle_flat"]
        fc = first_coupons(bought, v2)
        cost = sum(opt_cost(new[p]) for p in NOZZLE)
        log.append((T, " + ".join(new[p]["route"] for p in NOZZLE), cost, fc))
        if best is None or (fc[0], cost) < (best[0][0], best[1]):
            best = (fc, cost, v2)
    return best[2], log


def variant2(M, v1):
    """BYU's shop for whatever isn't cut flat; the flat parts, printed pieces and the nozzle/collector as variant 1."""
    shop_pids = [r["pid"] for r in M["rows"] if r["kind"] in ("machined", "hand")]
    rows_f = []
    for pid in shop_pids:
        f = HFLAT[pid]["flat"]
        rows_f.append(dict(pid=pid, state=HFLAT[pid]["state"], route=f["route"], cam_h=f["cam_h"], total_h=f["total_h"],
                           low_h=f["low_h"], high_h=f["high_h"], byu_h_split=f["total_h"]))
    outs = {pid for pid in shop_pids if HFLAT[pid].get("outsourced") and HFLAT[pid]["disposition"].startswith("machined, simplified")}
    need = PL.need_dates()
    cube_day = int(need["_cube_arrives"][0])
    PL.SCS_DAY = FLAT_ARRIVE[0]
    PL.IN_HOUSE_SHEET = set()
    res = {}
    for case in ("low", "exp", "high"):
        tasks = PL.piece_tasks(rows_f, case, "", cube_day)
        tasks = [(t[0], t[1], t[2], t[3], max(t[4], FLAT_ARRIVE[0] * PL.DAY) if t[0] in outs else t[4]) for t in tasks]
        bys, _ = PL.simulate(tasks, SHOP_PEOPLE)
        res[case] = {s: round(bys.get(s, 0.0) / PL.DAY, 2) for s in ("S1", "S2", "FT-0", "FT-1")}
    hours = [sum(HFLAT[p]["flat"][k] for p in shop_pids) for k in ("low_h", "total_h", "high_h")]
    # the flat, printed and nozzle pieces arrive as in variant 1; the shop's pieces on the simulated days
    done = {}
    for s in ("S1", "S2", "FT-0", "FT-1"):
        other = [r for r in v1["rows"] if r["state"] == s and r["kind"] not in ("machined", "hand")]
        h = HOURS_A_DAY * CREW
        lo = max([res["exp"][s]] + [r["arr_eff"][0] + math.floor(r["lab_h"] / h + 0.5) for r in other])
        hi = max([res["high"][s]] + [r["arr_eff"][1] + math.floor(r["lab_h"] / h + 0.5) for r in other])
        done[s] = (round(lo, 2), round(hi, 2))
    cart = cart_parts(M, 2, v1["nozzle_flat"])
    lab = sum(r["lab_h"] for r in v1["rows"] if r["kind"] not in ("machined", "hand"))
    return dict(shop_pids=shop_pids, hours=hours, shop_usd=[h * SHOP_RATE for h in hours], done=done, sim=res,
                osh=cart_price(M, cart), lab_h=lab)


# --------------------------------------------------------------------------------------------------------------
# 6. Costs, dates and outputs
# --------------------------------------------------------------------------------------------------------------


def labor_hours(lab_h):
    days = [sum(FP_TASKS[t][0][j] for t in BUILD_TASKS) for j in (0, 1)]
    asm = [d * HOURS_A_DAY * CREW for d in days]
    changes = (8.0, 24.0)       # the Thorlabs layout's drawings, the one-O-ring gland, ftctl's KDC101 backend (estimate)
    orders = (0.25, 0.5)        # a vendor order: placing, receiving, checking (estimate)
    return dict(days=days, asm=asm, changes=changes, per_order=orders, made=lab_h)


def tri(lo, hi):
    return (lo, (lo + hi) / 2.0, hi)


FREIGHT = {"L1": (300.0, 600.0), "L3": (53.73, 53.73)}    # freight inside a line's price: stated apart, not taxed


def costs(bought, v, M, made_lo_exp_hi, made_lab_h, n_orders, ap, variant_key):
    """All-in lines for one variant: (name, low, expected, high, taxable, note)."""
    L = []
    goods = [0.0, 0.0, 0.0]
    for x in bought:
        if x["id"] == "F1" and variant_key == 1:
            lo, hi = 100.0, 250.0                 # variant 1: the seals and fasteners only (estimate)
        else:
            lo, hi = x["lo"], x["hi"]
        t = tri(lo, hi)
        for i in range(3):
            goods[i] += t[i]
    fr = [sum(tri(*FREIGHT[x["id"]])[i] for x in bought if x["id"] in FREIGHT) for i in range(3)]
    L.append(("Bought parts (listing prices)", *[goods[i] - fr[i] for i in range(3)], True,
              f"{len(bought)} lines: out/lean-bom.csv"))
    L.append(("Freight inside the laser's and scan head's prices (not taxed)", *fr, False, "L1's LTL, L3's UPS"))
    L.append(("Made parts (outside vendors)", *made_lo_exp_hi, True, "out/made-parts.csv"))
    pc, petg = price("filament_pc"), price("filament_petg")
    fil = (pc[0] + petg[0], (pc[0] + pc[1]) / 2 + petg[0], pc[1] + petg[1])
    L.append(("Filament: 1 kg PC, 1 kg PETG (the H2D's pieces and fixtures)", *fil, True, "prices.csv"))
    L.append(("Argon refills and cylinder rental", *tri(*ap["argon_usd"]), True,
              f"{ap['total_m3'][0]:.0f}-{ap['total_m3'][1]:.0f} std m3: commissioning and {BUILDS} builds"))
    pk = price("powder_freight")
    L.append(("AlSi10Mg powder", *tri(*ap["powder_usd"]), True,
              f"{ap['powder_kg'][0]:g} kg ({ap['powder_g'][0]:.0f}-{ap['powder_g'][1]:.0f} g used)"))
    L.append(("Powder's hazmat freight (not taxed)", *tri(*pk), False, "prices.csv powder_freight (estimate)"))
    L.append(("Consumables", *tri(*price("consumables")), True, "prices.csv (estimate)"))
    ship = [0.0, 0.0, 0.0]
    for vk, (a, b) in v["ship"].items():
        t = tri(a, b)
        for i in range(3):
            ship[i] += t[i]
    L.append(("Shipping not in the listings (allowance)", *ship, SHIP_TAXABLE, SHIP_NOTE))
    taxable = [sum(l[i + 1] for l in L if l[4]) for i in range(3)]
    tax = [TAX * t for t in taxable]
    L.append((f"Sales tax, {TAX * 100:.2f} % (Provo)", *tax, False, "on goods; shipping stated apart is not taxed"))
    if variant_key == 2:
        L.append((f"BYU shop time at ${SHOP_RATE:.0f}/h", *v["shop"], False, "variant 2: the pieces that aren't cut flat"))
    sub = [sum(l[i + 1] for l in L) for i in range(3)]
    cont = [CONTINGENCY * s for s in sub]
    L.append((f"Contingency, {CONTINGENCY * 100:.0f} %", *cont, False, "on everything above (not on labor)"))
    lab = v["labor"]
    L.append((f"Assembly and commissioning labor at ${LABOR_RATE:.0f}/h", *lab, False, v["labor_note"]))
    total = [sum(l[i + 1] for l in L) for i in range(3)]
    return L, total


def run_variant(bought, M, v, key):
    """Dates and all-in lines for one variant."""
    Lb, boxes, tasks, f = network(bought, v["done"])
    fc = (wd_date(f[GOAL][2]), wd_date(f[GOAL][3]))
    ship = {}
    for (vk, rel, grp), xs in boxes.items():
        if all(x.get("ship_in_price") for x in xs):
            continue
        a, b = SHIP_EST.get(vk, (10.0, 40.0))
        ship[f"{vk} #{grp}"] = (a, b)
    made_orders = v.get("orders", {})
    for vk, o in made_orders.items():
        ship[f"{vk} (made)"] = o["ship"]
    if key == 2:
        ship["OSH Cut (made)"] = (20.0, 60.0)
        ship["SendCutSend (made)"] = (0.0, 0.0)
        if any(r["kind"] == "nozzle" and r["vendor"] == "JLCCNC" for r in v["v1rows"]):
            ship["JLCCNC (made)"] = (JLCCNC_SHIP, JLCCNC_SHIP)
    n_orders = len(ship) + 2
    lab = labor_hours(v["lab_h"])
    hrs = [lab["asm"][0] + lab["changes"][0] + n_orders * lab["per_order"][0] + v["lab_h"],
           (lab["asm"][0] + lab["asm"][1]) / 2 + sum(lab["changes"]) / 2 + n_orders * sum(lab["per_order"]) / 2 + v["lab_h"],
           lab["asm"][1] + lab["changes"][1] + n_orders * lab["per_order"][1] + v["lab_h"]]
    v["labor_hours"] = hrs
    v["labor"] = [h * LABOR_RATE for h in hrs]
    v["labor_note"] = (f"{lab['days'][0]:g}-{lab['days'][1]:g} assembly and commissioning days x {HOURS_A_DAY:g} h x "
                       f"{CREW} person, {v['lab_h']:.0f} h of hand work on made parts, {lab['changes'][0]:g}-"
                       f"{lab['changes'][1]:g} h for the stage swap's drawings and code, {n_orders} orders at "
                       f"{lab['per_order'][0]:g}-{lab['per_order'][1]:g} h")
    v["ship"] = ship
    if key == 1:
        made = [sum(o["lo"] for o in made_orders.values()), 0.0, sum(o["hi"] for o in made_orders.values())]
        made[1] = (made[0] + made[2]) / 2
    else:
        osh = v["osh"]
        scs = sum(M["scs"].values())
        noz = sum(r["price"] for r in v["v1rows"] if r["kind"] == "nozzle" and not r["route"].startswith("flat"))
        if M["fresh"] and not v["v1nozzle_flat"]:
            osh = M["fresh"][2][0]
            made = [osh + scs + noz] * 3
            v["osh_used"] = [osh] * 3
        else:
            made = [osh + scs + noz, osh * 1.05 + scs + noz, osh * 1.10 + scs + noz]
            v["osh_used"] = [osh, osh * 1.05, osh * 1.10]
        v["shop"] = tri(v["hours"][0] * SHOP_RATE, v["hours"][2] * SHOP_RATE)   # expected: the middle, as elsewhere
    ap = argon_powder()
    lines_, total = costs(bought, v, M, made, v["lab_h"], n_orders, ap, key)
    return dict(lines=lines_, total=total, fc=fc, f=f, tasks=tasks, boxes=boxes, bought_plan=Lb, ap=ap,
                chain_early=critical_chain(tasks, f, 0), chain_late=critical_chain(tasks, f, 1))


def main():
    OUT.mkdir(exist_ok=True)
    bought = bought_lines()
    need, f0 = need_days(bought)
    M = made_parts(need)
    ch, log = optimize(M, bought, f0)
    mixes = {"on time": (variant1(M, ch), None), "cheapest": (variant1(M, cheapest_choice(M)), None)}
    for k, (v, _) in list(mixes.items()):
        mixes[k] = (v, run_variant(bought, M, v, 1))
    key1, other = "on time", "cheapest"
    v1, r1 = mixes[key1]
    v1["log"] = log
    v2, v2_log = variant2_mix(M, bought, ch)
    r2 = run_variant(bought, M, v2, 2)
    v2["log"] = v2_log
    # the out-of-stock beam dump (L9) sets the dates: the same plans with it shipped from stock
    real = MO.V["EKSMA Optics"]
    MO.V["EKSMA Optics"] = (real[0], (0, 2), real[2], "if it ships from stock")
    try:
        dump = {k: tuple(str(wd_date(x)) for x in first_coupons(bought, v)) for k, v in (("1", v1), ("2", v2))}
    finally:
        MO.V["EKSMA Optics"] = real
    # McMaster is two orders a week apart (S1/S2's and FT-0's, as orders/mock_orders.py staggers a vendor over the
    # card limit). If purchasing counts that as a split, everything from McMaster goes on one purchase order.
    # The Macor standoffs (MK-03s, FT-0) are cut from H4's rod, which then comes on that purchase order too.
    real_st = dict(MO.STAGGER)
    MO.STAGGER.update({k: 0 for k in MO.STAGGER})
    try:
        one_po = {}
        for k, v in (("1", v1), ("2", v2)):
            h4 = next(x for x in network(bought, v["done"])[0] if x["id"] == "H4")
            d = dict(v["done"])
            d["FT-0"] = (max(d["FT-0"][0], h4["arr_lo"] + 1), max(d["FT-0"][1], h4["arr_hi"] + 1))
            f = network(bought, d)[3]
            one_po[k] = (str(wd_date(f[GOAL][2])), str(wd_date(f[GOAL][3])))
    finally:
        MO.STAGGER.update(real_st)
    paths = {"1": path(bought, r1, v1, 1), "2": path(bought, r2, v2, 2)}
    # Zaber's order is the largest card order: with tax it leaves ~$100 for shipping. If it goes on a PO instead:
    zab = sum(x["hi"] for x in bought if VENDOR.get(x["id"], x["vendor"]) == "Zaber" or x["vendor"] == "Zaber")
    real_lim = F.PO_LIMIT
    F.PO_LIMIT = zab - 1.0
    try:
        zab_po = {k: tuple(str(wd_date(x)) for x in first_coupons(bought, v)) for k, v in (("1", v1), ("2", v2))}
    finally:
        F.PO_LIMIT = real_lim
    zab_ship = CARD_LIMIT - zab * (1 + TAX)
    paths["zaber_po"], paths["zaber_goods"], paths["zaber_ship_room"] = zab_po, zab, zab_ship
    write(bought, need, f0, M, v1, r1, v2, r2, mixes, key1, other, levers(bought), dump, paths, one_po)


def recost(r, d_goods=(0.0, 0.0, 0.0), zero=(), tax=None, cont=None, labor=True):
    """A variant's all-in total (low, exp, high) with changes: d_goods added to the taxable goods, lines named in
    `zero` taken out, a different tax rate or contingency, labor on or off."""
    tax = TAX if tax is None else tax
    cont = CONTINGENCY if cont is None else cont
    skip = ("Sales tax", "Contingency", "Assembly")
    base = [l for l in r["lines"] if not l[0].startswith(skip) and l[0] not in zero]
    lab = [l for l in r["lines"] if l[0].startswith("Assembly")][0]
    out = []
    for i in range(3):
        taxable = sum(l[i + 1] for l in base if l[4]) + d_goods[i]
        other = sum(l[i + 1] for l in base if not l[4])
        t = (taxable * (1 + tax) + other) * (1 + cont)
        out.append(t + (lab[i + 1] if labor else 0.0))
    return out


# Utah Code 59-12-104.1(2)(b) (effective 2026-05-06, read 2026-12-12): a religious or charitable institution's
# exemption applies at the till to sales of $1,000 or more; below that, the tax is paid and refunded on application to
# the Tax Commission (4)(a). The cut path's tax step counts the refund; `till` is the same total without it.
TILL_MIN = 1000.0


def small_goods(r, v, key, items, zero):
    """Taxable goods (low, exp, high) bought in purchases under TILL_MIN, which BYU's exemption doesn't cover at the
    till: bought orders under it after the cut path's changes so far, the small made-parts orders, and the filament,
    argon, powder and consumables bought along the way."""
    new = {it[1]: ((0.0, 0.0) if it[0] == "drop" else it[2]) for it in items}
    pr = v1_price if key == 1 else (lambda x: (x["lo"], x["hi"]))         # noqa: E731
    fr = {k: tri(*FREIGHT[k]) for k in FREIGHT}
    out = [0.0, 0.0, 0.0]
    for xs in r["boxes"].values():
        for i in range(3):
            g = 0.0
            for x in xs:
                lo, hi = new.get(x["id"], pr(x))
                g += (lo, (lo + hi) / 2, hi)[i] - (fr[x["id"]][i] if x["id"] in fr and x["id"] not in new else 0.0)
            if g < TILL_MIN:
                out[i] += g
    made = [l for l in r["lines"] if l[0].startswith("Made parts")][0][1:4]
    if key == 1:
        big = [sum(o[k] for o in v["orders"].values() if o["hi"] >= TILL_MIN) for k in ("lo", "hi")]
        big = [big[0], sum(big) / 2, big[1]]
    else:
        big = [o if o >= TILL_MIN else 0.0 for o in v["osh_used"]]
    for i in range(3):
        out[i] += made[i] - big[i]
    for l in r["lines"]:
        if l[0].startswith(("Filament", "Argon", "AlSi10Mg", "Consumables")) and l[0] not in zero:
            for i in range(3):
                out[i] += l[i + 1]
    return out


def path(bought, r, v, key):
    """What would have to give: cuts in turn, the ones that give up least first, with the running all-in total.
    From the tax-exempt step on, `till` is the same total if the tax paid on purchases under $1,000 isn't claimed
    back."""
    by = {x["id"]: x for x in bought}
    P = lambda i: (float(PARTS[i]["unit_low"]), float(PARTS[i]["unit_high"]))            # noqa: E731

    def d(*items):        # change to the goods (low, exp, high): ("drop", id) or ("swap", id, (lo, hi))
        g = [0.0, 0.0, 0.0]
        for it in items:
            x = by[it[1]]
            new = (0.0, 0.0) if it[0] == "drop" else it[2]
            for j, (a, b) in enumerate(((x["lo"], new[0]), (x["exp"], sum(new) / 2), (x["hi"], new[1]))):
                g[j] += b - a
        return g
    steps = [
        ("The lean FT-1 as costed", "", [], (), None, True),
        ("CB 154's own Class D extinguisher and room O2 monitor cover the bench (S3, S4)",
         "nothing, if EHS agrees they reach the bench", [("drop", "S3"), ("drop", "S4")], (), None, True),
        ("A lab PC with a free PCIe slot (C1) and 1 kg of the lab's own AlSi10Mg",
         "nothing, if both exist", [("drop", "C1")], ("AlSi10Mg powder", "Powder's hazmat freight (not taxed)"), None,
         True),
        ("Purchases through BYU, tax-exempt (at the till from $1,000, by refund below that)",
         "nothing, if the exemption applies; the request assumes it doesn't", [], (), 0.0, True),
        ("Assembly and commissioning by people not charged to the build",
         "the funder doesn't pay the ~255 h; someone else does", [], (), 0.0, False),
        ("No sample pump (G8); a wall bracket and chain for the one cylinder in place of the stand (G10b)",
         "the trace analyzer relies on the box's 5-10 mbar to push its sample", [("drop", "G8"),
                                                                                  ("swap", "G10b", (60.0, 120.0))],
         (), None, True),
        ("The Ø50.8 window (L8) in place of the Ø100 (L8b)",
         "the window stack goes back to the pre-T3 drawings, re-quoted; the T3 bed later needs the Ø100 anyway",
         [("swap", "L8b", P("L8"))], (), None, True),
        ("The rank-6 laser (L1g, 500 W, $1,300 OBO + freight) in place of L1",
         "returns: L1 has OCO's 30-day guarantee, L1g none, no label, fiber end not shown", [("swap", "L1", P("L1g"))],
         (), None, True),
    ]
    out, g, zero, tax, labor, done = [], [0.0, 0.0, 0.0], (), None, True, []
    for name, gives, items, z, t, lab in steps:
        dg = d(*items) if items else [0.0, 0.0, 0.0]
        g = [g[j] + dg[j] for j in range(3)]
        done += items
        zero = tuple(zero) + tuple(z)
        tax = t if t is not None else tax
        labor = labor and lab
        tot = recost(r, g, zero, tax, None, labor)
        noc = recost(r, g, zero, tax, 0.0, labor)
        if tax == 0.0:
            sm = small_goods(r, v, key, done, zero)
            till = [tot[i] + TAX * sm[i] * (1 + CONTINGENCY) for i in range(3)]
            till_noc = [noc[i] + TAX * sm[i] for i in range(3)]
        else:
            till, till_noc = tot, noc
        out.append(dict(step=name, gives=gives, total=tot, without_contingency=noc, till=till,
                        till_without_contingency=till_noc))
    return out


def levers(bought):
    """Alternative lines and savings, as the change to the expected all-in total (with tax and contingency)."""
    k = (1 + TAX) * (1 + CONTINGENCY)
    mid = lambda i: (float(PARTS[i]["unit_low"]) + float(PARTS[i]["unit_high"])) / 2      # noqa: E731
    by = {x["id"]: x for x in bought}
    gb = price("glove_bag")
    out = [
        ("alt", "Laser: L1b, the refurbished 200 W YLR-200-SM-EOS (30-day returns; fails PR 375's 400-500 W gate)",
         (mid("L1b") - by["L1"]["exp"]) * k),
        ("alt", "Laser: rank 6, the Vallejo YLR-500-WC at $1,300 OBO + $500 freight (no returns, no label, fiber end "
                "not shown; a collimator may be needed, unpriced)", (mid("L1g") - by["L1"]["exp"]) * k),
        ("alt", "Laser: rank 3, a second YLR-400-SM-EOS in Houston, $3,995 OBO (14-day returns; no fiber in its photos)",
         (mid("L1d") - by["L1"]["exp"]) * k),
        ("alt", "Window: Ø50.8 (L8) in place of the Ø100 (L8b); the box's window stack and the flat parts MK-02a-e "
                "are redrawn for it", (mid("L8") - by["L8b"]["exp"]) * k),
        ("alt", "Glovebox: Cleatech 2200-2-A acrylic ($1,210 + $120 gas port and relief valve) in place of the glove "
                "bag", (price("glovebox")[0] - (gb[0] + gb[1]) / 2) * k),
        ("alt", "Piston stage: the Zaber X-VSR20A (M2) in place of the Thorlabs bundle and the recoater's junction box; "
                "both Zaber stages then pass $3,500 together (a purchase order, 10-14 working days)",
         (3025.0 - by["TH1"]["exp"] - by["TH2"]["exp"] - by["JB1"]["exp"]) * k),
        ("cut", "CB 154 already has a Class D extinguisher within reach of the bench (S3)", -by["S3"]["exp"] * k),
        ("cut", "CB 154's room O2-deficiency monitor covers the bench (S4)", -by["S4"]["exp"] * k),
        ("cut", "A lab PC with a free PCIe slot (C1)", -by["C1"]["exp"] * k),
        ("cut", "No sample pump (G8): the box's 5-10 mbar pushes the trace analyzer's sample (control/README.md section "
                "10 says 'maybe')", -by["G8"]["exp"] * k),
        ("cut", "A wall bracket and chain for the one cylinder in place of the Justrite stand (G10b), estimate "
                "$60-120", (90.0 - by["G10b"]["exp"]) * k),
        ("cut", "The lab's own AlSi10Mg powder, if it has 1 kg", None),
    ]
    return out



def v1_price(x):
    """A bought line's price in variant 1: F1 is the seals and fasteners only (the made parts come with their stock)."""
    return (100.0, 250.0) if x["id"] == "F1" else (x["lo"], x["hi"])


def dates(span):
    a, b = span.split(" to ")
    a, b = nice(dt.date.fromisoformat(a)), nice(dt.date.fromisoformat(b))
    return a if a == b else f"{a} to {b}"


def usd(lo, hi, cents=False):
    if abs(lo - hi) < 0.005:
        return f"${lo:,.2f}" if cents else f"${lo:,.0f}"
    return f"${lo:,.0f}-{hi:,.0f}"


def short(t, n=78):
    t = " ".join(t.split())
    return t if len(t) <= n else t[:t.rfind(" ", 0, n)].rstrip(",;:") + " …"


def r100(x):
    """A line's dollars: to the nearest $100, or $10 under $1,000, or $1 under $100."""
    step = 1.0 if abs(x) < 100 else (10.0 if abs(x) < 1000 else 100.0)
    return f"${round(x / step) * step:,.0f}"


def readme_block(name, body, indent=""):
    """Replace the README's text between <!-- BEGIN name ... --> and <!-- END name --> with body (indented to sit
    inside a list item when the markers are)."""
    readme = HERE / "README.md"
    if not readme.exists():
        return
    t = readme.read_text()
    a = re.search(r"<!-- BEGIN " + re.escape(name) + r"[^>]*-->", t)
    b = t.find("<!-- END " + name + " -->")
    if a and b > a.end():
        body = "\n".join((indent + x) if x else x for x in body.strip().split("\n"))
        readme.write_text(t[:a.end()] + "\n\n" + body + "\n\n" + indent + t[b:])


def write_readme_tables(r1, r2, v2, paths, S):
    """The README's two-variant table and its cut-path table (lines to the nearest $100, totals to $500)."""
    def get(r, *names):
        xs = [l for l in r["lines"] if l[0].startswith(names)]
        return [sum(l[i] for l in xs) for i in (1, 2, 3)] if xs else None

    def cell(v, tot=False):
        if v is None:
            return "–"
        f = money if not tot else (lambda x: money(r500(x)))
        return " / ".join((r100(x) if not tot else f(x)) for x in v)
    rows = [("Bought parts at listing prices (with the laser's and scan head's freight)",
             ("Bought parts", "Freight inside")),
            ("Made parts from outside vendors", ("Made parts",)),
            ("BYU shop time at $65/h", ("BYU shop",)),
            ("Filament: 1 kg PC, 1 kg PETG", ("Filament",)),
            ("Argon refills and cylinder rental", ("Argon",)),
            ("AlSi10Mg powder, 1 kg, with hazmat freight", ("AlSi10Mg powder", "Powder's hazmat")),
            ("Consumables", ("Consumables",)),
            ("Shipping not in the listings", ("Shipping",)),
            (f"Sales tax, {TAX * 100:.2f} % (Provo)", ("Sales tax",)),
            (f"Contingency, {CONTINGENCY * 100:.0f} %", ("Contingency",)),
            (f"Assembly and commissioning labor at ${LABOR_RATE:.0f}/h", ("Assembly",))]
    md = ["| | Variant 1: no BYU shop time (recommended) | Variant 2: BYU shop at $65/h |", "|---|---|---|"]
    for lab, names in rows:
        a, b = get(r1, *names), get(r2, *names)
        extra1 = extra2 = ""
        if names[0] == "Assembly":
            extra1 = " (" + " / ".join(f"{h:.0f}" for h in S["variant1"]["labor_hours"]) + " h)"
            extra2 = " (" + " / ".join(f"{h:.0f}" for h in S["variant2"]["labor_hours"]) + " h)"
        if names[0] == "BYU shop":
            hs = v2["hours"]
            extra2 = f" ({hs[0]:.1f} / {(hs[0] + hs[2]) / 2:.1f} / {hs[2]:.1f} h)"
        md.append(f"| {lab} | {cell(a)}{extra1} | {cell(b)}{extra2} |")
    nl = lambda r: [r["total"][i] - [l for l in r["lines"] if l[0].startswith("Assembly")][0][i + 1] for i in range(3)]  # noqa: E731
    md.append(f"| **All-in, low / expected / high** | **{cell(r1['total'], True)}** | **{cell(r2['total'], True)}** |")
    md.append(f"| All-in without labor | {cell(nl(r1), True)} | {cell(nl(r2), True)} |")
    vb = S["video_basis"]
    md.append(f"| On the video's basis (parts and shop time only) | {money(r500(vb['v1'][0]))}–{money(r500(vb['v1'][1]))[1:]}"
              f" | {money(r500(vb['v2'][0]))}–{money(r500(vb['v2'][1]))[1:]} |")
    md.append(f"| First coupons, Dec 14 order | {nice(r1['fc'][0])} to {nice(r1['fc'][1])} | {nice(r2['fc'][0])} to "
              f"{nice(r2['fc'][1])} |")
    readme_block("variants-table", "\n".join(md))
    pm = ["| Change (each keeps the ones above it) | What it gives up | All-in, expected | All-in, high |",
          "|---|---|---:|---:|"]
    for x in paths["1"]:
        pm.append(f"| {x['step']} | {x['gives']} | {r100(x['total'][1])} | {r100(x['total'][2])} |")
    readme_block("cut-path", "\n".join(pm), indent="   ")


def write_vendor_list(bought, v1, r1, orders):
    """out/parts-by-vendor.md: the recommended variant's purchases, one block per order, with card or PO."""
    by = {}
    for (vk, rel, grp), xs in r1["boxes"].items():
        by[(vk, xs[0]["order_lo"])] = xs
    pay = {"PCard": "card", "card": "card", "PO": "purchase order",
           "eBay": "eBay (a card, if BYU's card may pay eBay: day0/README.md section 4's open question)"}
    md = ["# Lean FT-1, variant 1: what to buy, by vendor (generated by lean_cost.py)", "",
          f"Every order placed {nice(ORDER_DAY)} unless shown. A card takes $3,500 a purchase with tax and "
          f"shipping, so each order's goods stay under ${PO_LIMIT:,.0f} at the high price. Prices are listing prices "
          f"before tax; the high end with {TAX * 100:.2f} % tax is in parentheses.", ""]
    card_total = [0.0, 0.0]
    n = 0
    for o in orders:
        made = o["stage"] == "made"
        vk = o["vendor"].replace(" (made parts)", "")
        ch = pay.get(o["channel"], o["channel"])
        if o["channel"] in ("PCard", "card"):
            card_total[0] += o["lo"] * (1 + TAX)
            card_total[1] += o["hi"] * (1 + TAX)
        n += 1
        head = (f"**{n}. {vk}{' (made parts)' if made else ''}**: {ch}; ordered {nice(dt.date.fromisoformat(o['order']))}"
                f", arrives {dates(o['arrives'])}; {usd(o['lo'], o['hi'])} (${o['hi'] * (1 + TAX):,.0f} with tax)")
        md += [head, ""]
        if made:
            for r in [r for r in v1["rows"] if r["vendor"] == vk]:
                md.append(f"- {r['pid']} ×{r['qty']}, ${r['price']:,.2f}: {short(r['name'], 70)} ({r['route']})")
            if vk == "OSH Cut":
                md.append("- one cart at Standard; the prices are the 2026-12-11 set cart's, the high end +10 % until "
                          "re-quoted")
        else:
            xs = [x for (k, d), xx in by.items() if k == vk and str(wd_date(d)) == o["order"] for x in xx]
            for x in xs:
                b = next(y for y in bought if y["id"] == x["id"])
                item = ("Seals, O-rings and fasteners (variant 1: the made parts come with their own stock)"
                        if b["id"] == "F1" else b["item"])
                md.append(f"- {b['id']} ×{b['qty']:g}, {usd(*v1_price(b), cents=True)}: {short(item)}")
        md.append("")
    made_lab = [r for r in v1["rows"] if r["vendor"] in ("lab", "lab H2D")]
    md += ["**Made in the lab (no order)**", ""]
    for r in made_lab:
        md.append(f"- {r['pid']} ×{r['qty']}: {short(r['name'], 70)} ({r['route']}, {r['lab_h']:.1f} h)")
    pc, petg = price("filament_pc"), price("filament_petg")
    ap = r1["ap"]
    md += ["", "**Other purchases (in the all-in lines, not parts.csv)**", "",
           f"- Bambu Lab: 1 kg PC (${pc[0]:.2f}-{pc[1]:.2f}) and 1 kg PETG Basic (${petg[0]:.2f}), card",
           f"- Local gas supplier: {ap['refills'][0]}-{ap['refills'][1]} argon refills and cylinder rental, "
           f"card, as needed",
           f"- Powder seller: {ap['powder_kg'][0]:g} kg AlSi10Mg (hazmat freight), card",
           "- Consumables (wipes, gloves, IPA, filters, spare seals), card, as needed", "",
           f"Cards: the orders above that go on a card come to ${card_total[0]:,.0f}-{card_total[1]:,.0f} with tax, "
           "all in December. BYU's cards take $10,000 a month each ($20,000 on a department card; "
           "../README.md's purchasing row), so December's orders need "
           f"{_WORDS.get(math.ceil(card_total[1] / 20000), '?')} department cards or "
           f"{_WORDS.get(math.ceil(card_total[1] / 10000), '?')} individual ones at the high end. "
           "The eBay purchases are on top.", ""]
    (OUT / "parts-by-vendor.md").write_text("\n".join(md) + "\n")
    readme_block("parts-by-vendor", "\n".join(md[2:]))      # the README carries the same list


def fmt_range(lo, hi):
    return f"${lo:,.0f}-{hi:,.0f}" if abs(hi - lo) > 0.5 else f"${lo:,.0f}"


def write(bought, need, f0, M, v1, r1, v2, r2, mixes, key1, other, lev, dump, paths, one_po):
    # ---- lean-bom.csv: one row per line item, with its source
    plan = {x["id"]: x for x in r1["bought_plan"]}
    with open(OUT / "lean-bom.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["section", "variant", "id", "item", "vendor", "order", "stage", "qty", "low_usd", "expected_usd",
                    "high_usd", "taxable", "arrives_early", "arrives_late", "source", "why"])
        for x in bought:
            p = plan.get(x["id"], {})
            lo, hi = x["lo"], x["hi"]
            rows = [("both", lo, hi)]
            if x["id"] == "F1":
                rows = [("2", lo, hi), ("1", 100.0, 250.0)]
            for var, a, b in rows:
                w.writerow(["bought", var, x["id"], x["item"][:160], x["vendor"], p.get("channel", ""), x["stage"],
                            f"{x['qty']:g}", f"{a:.2f}", f"{(a + b) / 2:.2f}", f"{b:.2f}", "yes" if x["taxable"] else "no",
                            str(wd_date(p.get("arr_lo", 0))), str(wd_date(p.get("arr_hi", 0))),
                            x["source"] if var != "1" or x["id"] != "F1" else "estimate: seals and fasteners only",
                            x["why"][:300]])
        for r in v1["rows"]:
            w.writerow(["made", "1", r["pid"], r["name"][:120], r["vendor"], "", r["state"], r["qty"],
                        f"{r['price']:.2f}", f"{r['price']:.2f}", f"{r['price']:.2f}", "yes" if r["price"] else "no",
                        str(wd_date(r["arr_eff"][0])), str(wd_date(r["arr_eff"][1])), r["route"],
                        f"{r['lab_h']:.2f} h of lab hand work"])
        for pid in v2["shop_pids"]:
            f = HFLAT[pid]["flat"]
            w.writerow(["made", "2", pid, HFLAT[pid]["name"][:120], "BYU shop", "internal", HFLAT[pid]["state"],
                        HFLAT[pid]["qty"], f"{f['low_h'] * SHOP_RATE:.2f}", f"{f['total_h'] * SHOP_RATE:.2f}",
                        f"{f['high_h'] * SHOP_RATE:.2f}", "no", "", "", f"flat/out/hours_flat.json: {f['route']}",
                        f"{f['low_h']:.2f}/{f['total_h']:.2f}/{f['high_h']:.2f} h at ${SHOP_RATE:.0f}/h"])
        for name, r in (("1", r1), ("2", r2)):
            for l in r["lines"]:
                if l[0].startswith(("Bought parts", "Made parts")):
                    continue
                w.writerow(["all-in", name, "", l[0], "", "", "", "", f"{l[1]:.2f}", f"{l[2]:.2f}", f"{l[3]:.2f}",
                            "yes" if l[4] else "no", "", "", l[5][:300], ""])
    # ---- made-parts.csv: both variants per piece
    with open(OUT / "made-parts.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["piece", "state", "qty", "name", "v1_route", "v1_vendor", "v1_usd", "v1_arrives", "v1_lab_h",
                    "v2_route", "v2_shop_h_low", "v2_shop_h_expected", "v2_shop_h_high", "v1_options"])
        for r in v1["rows"]:
            src = next(x for x in M["rows"] if x["pid"] == r["pid"])
            opts = "; ".join(f"{o['route']} ${o['price']:,.2f} wd{o['arr'][0]}{'' if o['tol_ok'] else ' (no fits)'}"
                             for o in src["opts"])
            f = HFLAT[r["pid"]]["flat"]
            in2 = r["pid"] in v2["shop_pids"]
            w.writerow([r["pid"], r["state"], r["qty"], r["name"][:100], r["route"], r["vendor"], f"{r['price']:.2f}",
                        str(wd_date(r["arr_eff"][0])), f"{r['lab_h']:.2f}",
                        f["route"] if in2 else r["route"], f"{f['low_h']:.2f}" if in2 else "",
                        f"{f['total_h']:.2f}" if in2 else "", f"{f['high_h']:.2f}" if in2 else "", opts])
    # ---- orders.csv: the recommended variant's orders by vendor
    rec = r1
    orders = []
    for (vk, rel, grp), xs in rec["boxes"].items():
        lo, hi = sum(v1_price(x)[0] for x in xs), sum(v1_price(x)[1] for x in xs)
        orders.append(dict(vendor=vk, channel=xs[0]["channel"], order=str(wd_date(xs[0]["order_lo"])),
                           arrives=f"{wd_date(max(x['arr_lo'] for x in xs))} to {wd_date(max(x['arr_hi'] for x in xs))}",
                           lines=" ".join(x["id"] for x in xs), lo=lo, hi=hi, stage=xs[0]["stage"]))
    for vk, o in v1["orders"].items():
        rows = [r for r in v1["rows"] if r["vendor"] == vk]
        orders.append(dict(vendor=vk + " (made parts)", channel=o["channel"], order=str(ORDER_DAY),
                           arrives=f"{wd_date(max(r['arr_eff'][0] for r in rows))} to {wd_date(max(r['arr_eff'][1] for r in rows))}" if rows else "",
                           lines=" ".join(r["pid"] for r in rows), lo=o["lo"], hi=o["hi"], stage="made"))
    orders.sort(key=lambda o: (o["order"], -o["hi"]))
    with open(OUT / "orders.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["vendor", "card_or_po", "order_date", "arrives", "stage", "lines", "low_usd", "high_usd",
                    "high_with_tax_usd"])
        for o in orders:
            w.writerow([o["vendor"], o["channel"], o["order"], o["arrives"], o["stage"], o["lines"], f"{o['lo']:.2f}",
                        f"{o['hi']:.2f}", f"{o['hi'] * (1 + TAX):.2f}"])
    write_vendor_list(bought, v1, r1, orders)
    # ---- summary
    S = dict(order_day=str(ORDER_DAY), target=TARGET, tax=TAX, labor_rate=LABOR_RATE, crew=CREW,
             contingency=CONTINGENCY, builds=BUILDS, need_wd=need, first_coupons_all_made_day0=str(wd_date(f0)),
             variant1=dict(rule=key1, total=r1["total"], fc=[str(d) for d in r1["fc"]],
                           lines=[list(l[:4]) for l in r1["lines"]], done=v1["done"], labor_hours=v1["labor_hours"],
                           orders={k: dict(lo=o["lo"], hi=o["hi"], channel=o["channel"]) for k, o in v1["orders"].items()},
                           chain_early=r1["chain_early"], chain_late=r1["chain_late"]),
             variant1_other=dict(rule=other, total=mixes[other][1]["total"],
                                 fc=[str(d) for d in mixes[other][1]["fc"]], done=mixes[other][0]["done"],
                                 orders={k: dict(lo=o["lo"], hi=o["hi"], channel=o["channel"])
                                         for k, o in mixes[other][0]["orders"].items()}),
             variant2=dict(total=r2["total"], fc=[str(d) for d in r2["fc"]], lines=[list(l[:4]) for l in r2["lines"]],
                           done=v2["done"], shop_hours=v2["hours"], sim=v2["sim"], labor_hours=v2["labor_hours"],
                           chain_early=r2["chain_early"], chain_late=r2["chain_late"]),
             argon_powder={k: v for k, v in r1["ap"].items()})
    (OUT / "summary.json").write_text(json.dumps(S, indent=1, default=str))
    md = ["# Lean FT-1: all-in cost (generated by lean_cost.py)", "",
          f"Order day {nice(ORDER_DAY)}; tax {TAX * 100:.2f} %; labor ${LABOR_RATE:.0f}/h, {CREW} person; contingency "
          f"{CONTINGENCY * 100:.0f} %; {BUILDS} builds after commissioning.", "",
          "| Line | Variant 1: no BYU shop time | Variant 2: BYU shop at $65/h |", "|---|---|---|"]
    names = [l[0] for l in r1["lines"]] + [l[0] for l in r2["lines"] if l[0] not in [m[0] for m in r1["lines"]]]
    d1 = {l[0]: l for l in r1["lines"]}
    d2 = {l[0]: l for l in r2["lines"]}
    for n in names:
        a = d1.get(n)
        b = d2.get(n)
        c1 = f"{money(a[1])} / {money(a[2])} / {money(a[3])}" if a else "-"
        c2 = f"{money(b[1])} / {money(b[2])} / {money(b[3])}" if b else "-"
        md.append(f"| {n} | {c1} | {c2} |")
    md.append(f"| **Total, low / expected / high** | **{money(r1['total'][0])} / {money(r1['total'][1])} / "
              f"{money(r1['total'][2])}** | **{money(r2['total'][0])} / {money(r2['total'][1])} / {money(r2['total'][2])}** |")
    lab1, lab2 = d1[[n for n in d1 if n.startswith("Assembly")][0]], d2[[n for n in d2 if n.startswith("Assembly")][0]]
    md.append(f"| Total without labor | {money(r1['total'][0] - lab1[1])} / {money(r1['total'][1] - lab1[2])} / "
              f"{money(r1['total'][2] - lab1[3])} | {money(r2['total'][0] - lab2[1])} / {money(r2['total'][1] - lab2[2])} / "
              f"{money(r2['total'][2] - lab2[3])} |")
    md.append(f"| First coupons, early to late | {nice(r1['fc'][0])} to {nice(r1['fc'][1])} | {nice(r2['fc'][0])} to "
              f"{nice(r2['fc'][1])} |")
    md += ["", f"Variant 1's mix: '{key1}' rule. The '{other}' rule: total {money(mixes[other][1]['total'][1])} expected, "
           f"first coupons {nice(mixes[other][1]['fc'][0])} to {nice(mixes[other][1]['fc'][1])}.", "",
           "Need days (working days after the order by which each state's made parts must be in hand, early end): "
           + ", ".join(f"{s} {d:g} ({nice(wd_date(d))})" for s, d in need.items()), "",
           "Critical chain, variant 1, early: " + " -> ".join(f"{k} ({nice(wd_date(d))})" for k, d in r1["chain_early"]),
           "", "Critical chain, variant 1, late: " + " -> ".join(f"{k} ({nice(wd_date(d))})" for k, d in r1["chain_late"]),
           "", "Critical chain, variant 2, early: " + " -> ".join(f"{k} ({nice(wd_date(d))})" for k, d in r2["chain_early"]),
           "", "Critical chain, variant 2, late: " + " -> ".join(f"{k} ({nice(wd_date(d))})" for k, d in r2["chain_late"]),
           ""]
    md += ["## Alternative lines and savings (change to the expected all-in total, tax and contingency included)", "",
           "| Kind | Change | Expected total changes by |", "|---|---|---:|"]
    for kind, txt, d in lev:
        if d is None and "powder" in txt:
            pw = [l for l in r1["lines"] if l[0] in ("AlSi10Mg powder", "Powder's hazmat freight (not taxed)")]
            d = -sum(l[2] * ((1 + TAX) if l[4] else 1.0) for l in pw) * (1 + CONTINGENCY)
        md.append(f"| {kind} | {txt} | {'+' if d >= 0 else '-'}{money(abs(d))} |")
    md += ["", f"With the beam dump (L9) shipped from stock: first coupons {dump['1'][0]} to {dump['1'][1]} (variant 1), "
           f"{dump['2'][0]} to {dump['2'][1]} (variant 2).", ""]
    vid = ("Bought parts", "Freight inside", "Made parts", "BYU shop")
    bas = [sum(l[i] for l in r1["lines"] if l[0].startswith(vid)) for i in (1, 3)]
    bas2 = [sum(l[i] for l in r2["lines"] if l[0].startswith(vid)) for i in (1, 3)]
    md += [f"On the decision video's basis (bought parts, made parts and shop time; no tax, shipping, labor, "
           f"consumables or contingency): variant 1 {money(bas[0])}-{money(bas[1])}, variant 2 {money(bas2[0])}-"
           f"{money(bas2[1])}.", ""]
    for k in ("1", "2"):
        md += [f"## What would have to give, variant {k} (each step keeps the ones above it)", "",
               "| Step | What it gives up | All-in, low / expected / high | Without contingency |", "|---|---|---|---|"]
        for x in paths[k]:
            md.append(f"| {x['step']} | {x['gives']} | {' / '.join(money(t) for t in x['total'])} | "
                      f"{' / '.join(money(t) for t in x['without_contingency'])} |")
        md += ["", f"From the tax-exempt step on, if the tax paid on purchases under ${TILL_MIN:,.0f} isn't claimed back "
                   "(Utah Code 59-12-104.1(2)(b): the exemption applies at the till from $1,000, and by a refund from "
                   "the Tax Commission below that):", "",
               "| Step | All-in, low / expected / high | Without contingency |", "|---|---|---|"]
        for x in paths[k]:
            if x["till"] != x["total"]:
                md.append(f"| {x['step']} | {' / '.join(money(t) for t in x['till'])} | "
                          f"{' / '.join(money(t) for t in x['till_without_contingency'])} |")
        md.append("")
    mon_ids = ("MON1", "MON2", "MON4", "MON5", "MON6", "MON8", "MON8b", "C7")
    mon = [sum(num(PARTS[i]["FT1"], 1) * float(PARTS[i][c]) for i in mon_ids) for c in ("unit_low", "unit_high")]
    S["monitoring_deferred"] = dict(ids=mon_ids, usd=mon)
    md += [f"Monitoring deferred ({', '.join(mon_ids)}, at FT-1's quantities): ${mon[0]:,.0f}-{mon[1]:,.0f} of bought "
           "parts, before tax.", "",
           f"Zaber's order: ${paths['zaber_goods']:,.2f} before tax, ${paths['zaber_goods'] * (1 + TAX):,.2f} with "
           f"it, so it stays on a card if shipping is under ${paths['zaber_ship_room']:,.2f}. On a purchase order "
           f"instead, first coupons {paths['zaber_po']['1'][0]} to {paths['zaber_po']['1'][1]} (variant 1), "
           f"{paths['zaber_po']['2'][0]} to {paths['zaber_po']['2'][1]} (variant 2).", ""]
    md += [f"If McMaster's two orders count as a split and go on one purchase order: first coupons {one_po['1'][0]} to "
           f"{one_po['1'][1]} (variant 1), {one_po['2'][0]} to {one_po['2'][1]} (variant 2).", ""]
    best = min(v2["log"], key=lambda x: (x[3][0], x[2]))
    md += [f"Variant 2's nozzle and collector: {best[1]} (${best[2]:,.2f} with hand hours at the labor rate), the "
           f"cheapest pair that gives its earliest first coupons ({nice(wd_date(best[3][0]))}).", ""]
    S["variant2"]["nozzle"] = best[1]
    pr = printing()
    md += ["## Printed on the lab's H2D (printed/out/slice.csv) and the service-bureau price of the four pieces", "",
           "| Piece | Use | Grade | Printer h | Filament g | Cheapest service quote (PLA, JLC3DP) |", "|---|---|---|---:|---:|---|"]
    for x in pr:
        qq = f"${x['quote'][0]:.2f}, arrives {x['quote'][1]}" if x["quote"] else ("not quoted" if x["grade"].startswith("PC") else "")
        md.append(f"| {x['piece']} | {x['use']} | {x['grade']} | {x['hours']:.2f} | {x['grams']:.0f} | {qq} |")
    for lab, sel in (("Lean pieces (PC)", lambda x: x["use"].startswith("lean")),
                     ("Deferred pieces (PC)", lambda x: x["use"].startswith("deferred")),
                     ("Fixtures (PETG)", lambda x: x["use"].startswith("fixture"))):
        xs = [x for x in pr if sel(x)]
        md.append(f"| {lab} | | | {sum(x['hours'] for x in xs):.2f} | {sum(x['grams'] for x in xs):.0f} | |")
    md.append("")
    S["printing"] = pr
    S["paths"] = paths
    S["mcmaster_one_po"] = one_po
    S["levers"] = [dict(kind=a, change=b, delta=c) for a, b, c in lev]
    S["dump_in_stock"] = dump
    S["video_basis"] = dict(v1=bas, v2=bas2)
    write_readme_tables(r1, r2, v2, paths, S)
    (OUT / "summary.json").write_text(json.dumps(S, indent=1, default=str))
    (OUT / "summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    # 2026-12-13 (PR 294): parts.csv now carries lines this file predates and doesn't place: the safety kit (#412, as
    # trimmed for a sealed Class 1 machine on 2026-12-13), #408's braced table (C6b) and shelf supply (H2c, dropped
    # here as before), and #409's bench and fixturing (B1-B10). bought_lines() stops on them. The Pareto synthesis
    # places each on the task its arrival holds (../../pareto/front/ftlib.py), so the lean run goes through it: ftlib
    # imports this file as the module lean_cost, places the lines there, and main() runs.
    # This module is registered as lean_cost first, so ftlib's import doesn't run the file a second time: a second run
    # would read F.PO_LIMIT after line 101 lowered it, and take the card limit as $3,201 instead of $3,500.
    # FRONT_OSH_PICKUP=0 keeps this file's own OSH Cut timing (shipped, not picked up in Spanish Fork).
    import os
    os.environ.setdefault("FRONT_OSH_PICKUP", "0")
    sys.modules.setdefault("lean_cost", sys.modules[__name__])
    sys.path.insert(0, str(FT.parent / "pareto" / "front"))
    import ftlib  # noqa: E402
    assert ftlib.LC is sys.modules[__name__] and CARD_LIMIT == 3500.0, "lean_cost ran twice"
    ftlib.LC.main()
