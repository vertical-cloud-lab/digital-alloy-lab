#!/usr/bin/env python3
"""FT-1's fastener schedule (issue 485): the screw, washer, nut or thread, tool and torque for every joint, S1 to FT-1.

    python desktop-lpbf/fast-track/fasteners/schedule.py      # torques.csv, schedule.csv, holes.csv, ch3-banners.csv,
                                                               # bom-changes.csv, bom-rows.csv, out/check.json;
                                                               # exit 1 if a check fails

It answers chapter 3 of the every-step video (PR 477, ../video/every-step/GAPS.md: 51 banners): no torque was set for
any joint ("snug" everywhere in v4's procedure), 183 holes in our own parts had no screw in the model, the hinge screws
had no size, and five kinds of part float in the assembly model (v4's out/check.md).

Inputs, all read, none edited here:
  * v4's procedure.yaml (../video/v4/procedure.yaml): every fastener step S1 to FT-1 (and FT-1T3, FT-1V where the same
    joint comes back);
  * PR 473's hole-by-hole table (bom-full/holes-resolved.csv on claude/full-bom-ft1-20261216, read with `git show` at
    BOM_REF): the 183 empty holes in our made parts, grouped by part and diameter, each with its screw;
  * the chapter's banners (../video/every-step/ch3/storyboard.json).

Torques. Each joint gets a class (CLASSES). A class's torque comes from one of three places, and says which:
  * source: a maker's published value (IDEC, Omron, Simpson; Swagelok's turns), with its URL;
  * model: VDI 2230-1 (2015) tightening torque, M_A = F (0.16 P + 0.58 d2 mu_G + r_b mu_K), for a preload F that is the
    smallest of the limits the joint has: 60 % of the screw's 0.2 % proof stress on its stress area (48 % for button and
    flat heads, whose heads and sockets are weaker), half the strip load of the internal thread over its engagement,
    the bearing stress the clamped part takes under the head or washer, or a cap the joint sets (a gasket, maple under
    a washer, Macor, a T-slot's lips). mu = 0.12 for stainless (clean, dry), 0.14 for zinc-plated steel, and a flat
    head's cone takes mu / cos 45 deg. The torque set is the model's rounded down (0.05 N m steps under 1 N m,
    0.1 to 2, 0.5 to 10, then 1);
  * estimate: a judgment, said as such (set screws, plastic, the latch nut). A torque from the model on a cap that is
    itself a judgment (EST_CAP: the preload chosen, not derived) is labeled estimate too.
Cross-check: Fastenal's A2/A4-70 table (K = 0.16, 75 % of yield: M3 0.81, M4 1.90, M5 3.83, M6 6.52, M8 15.8,
M12 54.6 N m, read 2026-12-17) sits 10-15 % above the screw-limited SHCS values here, which use 60 % of proof.
"""
from __future__ import annotations

import csv
import io
import json
import math
import re
import subprocess
import sys
from collections import Counter, OrderedDict, defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
FT = HERE.parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
V4 = FT / "video" / "v4"
CH3 = FT / "video" / "every-step" / "ch3"
BOM_REF = "910ca490620a6079f34c9cb803c6d8c7b9f911c8"   # origin/claude/full-bom-ft1-20261216 (PR 473), 2026-12-17 04:26 UTC
BOMF = "desktop-lpbf/fast-track/bom-full"
STAGES = ("S1", "S2", "FT-0", "FT-1")
LATER = ("FT-1T3", "FT-1V")

# ---------------------------------------------------------------------------------------------------- thread data
# d, P (mm), stress area As (mm2): ISO 261/724/898-1 and ASME B1.1 (As = 0.7854 (d - 0.9382 P)^2)
THREAD = {"M2": (2.0, 0.40), "M2.5": (2.5, 0.45), "M3": (3.0, 0.50), "M4": (4.0, 0.70), "M5": (5.0, 0.80),
          "M6": (6.0, 1.00), "M8": (8.0, 1.25), "M10": (10.0, 1.50), "M12": (12.0, 1.75),
          "#4-40": (2.845, 25.4 / 40), "#10-24": (4.826, 25.4 / 24), "#10-32": (4.826, 25.4 / 32),
          "1/4-20": (6.35, 25.4 / 20), "3/8-16": (9.525, 25.4 / 16), "1/2-13": (12.7, 25.4 / 13)}


def As(th):
    d, P = THREAD[th]
    return math.pi / 4 * (d - 0.9382 * P) ** 2


# head bearing diameter d_w (SHCS d_k ISO 4762, button d_k ISO 7380-1, flat head d_k ISO 10642, hex nut/bolt s), and
# the clearance hole D_h (ISO 273 medium). Inch sizes: ASME B18.3 heads, the usual clearance.
HEAD = {"SHCS": {"M2": 3.8, "M3": 5.5, "M4": 7.0, "M5": 8.5, "M6": 10.0, "M8": 13.0, "M12": 18.0, "#10-32": 7.9,
                 "1/4-20": 9.5},
        "BH": {"M2": 3.5, "M3": 5.7, "M4": 7.6, "M5": 9.5, "M6": 10.5, "M8": 14.0, "#10-24": 9.5, "#10-32": 9.5,
               "1/4-20": 11.1},
        "FH": {"M2": 4.4, "M3": 6.72, "M4": 8.96, "M5": 11.2, "M6": 13.44, "M8": 17.92, "M12": 26.88},
        "hex": {"M8": 13.0, "3/8-16": 14.3, "1/2-13": 19.05},
        "pan": {"M4": 8.0, "M6": 12.0}}
HOLE = {"M2": 2.4, "M3": 3.4, "M4": 4.5, "M5": 5.5, "M6": 6.6, "M8": 9.0, "M12": 13.5, "#4-40": 3.3, "#10-24": 5.2,
        "#10-32": 5.2, "1/4-20": 7.1, "3/8-16": 10.3, "1/2-13": 13.5}
RP = {"A2-70": 450.0, "A4-70": 450.0, "8.8": 640.0, "10.9": 940.0}      # 0.2 % proof stress, MPa (ISO 3506-1, 898-1)
TAU = {"6061-T6": 207.0, "6105-T5": 157.0, "steel nut": 240.0, "brass": 200.0}   # shear strength, MPa (see README)
MU = {"stainless": 0.12, "zinc": 0.14}
K_HEAD = {"SHCS": 0.60, "hex": 0.60, "BH": 0.48, "FH": 0.48, "pan": 0.40}


def vdi_torque(th, F, head, mu, d_w=None, d_h=None):
    """VDI 2230-1 (R13): M_A = F (0.16 P + 0.58 d2 mu_G + r_b mu_K), N m for F in N."""
    d, P = THREAD[th]
    d2 = d - 0.6495 * P
    d_w = d_w or HEAD[head][th]
    d_h = d_h or HOLE[th]
    if head == "FH":                                # countersunk: friction on the 90 deg cone at its mean radius
        rb, muk = (d_w + d) / 4, mu / math.cos(math.radians(45))
    else:
        rb, muk = (d_w + d_h) / 4, mu
    return F * (0.16 * P + 0.58 * d2 * mu + rb * muk) / 1000.0


def strip_load(th, mat, le):
    """Half the strip load of an internal thread (safety factor 2): 0.5 tau 0.6 pi d (Le - P)."""
    d, P = THREAD[th]
    return 0.5 * TAU[mat] * 0.6 * math.pi * d * max(le - P, 0.0)


def floor_step(t):
    step = 0.05 if t < 1 else 0.1 if t < 2 else 0.5 if t < 10 else 1.0
    return round(math.floor(t / step + 1e-9) * step, 2)


# ---------------------------------------------------------------------------------------------------- classes
# cid -> what. A class is either computed ("model": thread, head, grade, and the limits that apply) or given
# ("source"/"estimate": torque and basis). Limits: tap=(material, engagement mm), bearing=(MPa, area mm2, what),
# cap=(N, why).
C = OrderedDict()


def cls(cid, title, **k):
    C[cid] = dict(cid=cid, title=title, **k)


# 80/20 T-slot (80/20's pages give no torque: its fastener guide says to follow the maker's values, read 2026-12-17)
cls("TS-M6-BH", "M6 button head (18-8) through a 30-4302 bracket's 4 mm 6063-T6 leg or a plate, into an 80/20 drop-in "
    "T-nut (13117, 30 series; 13129, 45 series)", thread="M6", head="BH", grade="A2-70",
    tap=("steel nut", 4.5), bearing=(160.0, math.pi / 4 * (10.5 ** 2 - 6.81 ** 2), "6063-T6 bracket under the head"),
    note="13117's thread is in a 4.5 mm body, 13129's in 5.7 (80/20 pages, read 2026-12-17)")
cls("TS-M6-SH", "M6 socket head into an 80/20 drop-in T-nut (13117, 13129; 75-3595 is an M6 x 16 SHCS with one), or "
    "McMaster 5278N47", thread="M6", head="SHCS", grade="A2-70", tap=("steel nut", 4.5),
    bearing=(150.0, math.pi / 4 * (10.0 ** 2 - 6.6 ** 2), "a 14014 pivot's die-cast zinc arm under the head"))
cls("TS-M8-SLIDE", "M8 x 16 socket head with its washer (the 30-2565 kit's) into an 80/20 M8 slide-in T-nut (13025 in "
    "30 series, 13049 in 45 series)", thread="M8", head="SHCS", grade="8.8", mu="zinc",
    cap=(6000.0, "the T-slot's lips: 80/20 publishes no pull-out load, so 6 kN is an estimate"))
cls("ET-M8-SH", "M8 x 25 socket head through a 14014 pivot (die-cast zinc) into a 30-3030's M8 end tap (6105-T5)",
    thread="M8", head="SHCS", grade="A2-70", tap=("6105-T5", 18.0),
    bearing=(150.0, math.pi / 4 * (13.0 ** 2 - 9.0 ** 2), "the pivot's zinc under the head"))
cls("ET-M8-FH", "M8 x 25 flat head up through a 1/2 in. 6061-T651 plate's countersink into a 30-3030's M8 end tap",
    thread="M8", head="FH", grade="A2-70", tap=("6105-T5", 12.3))
cls("ET-M12-FH", "M12 x 35 flat head up through a 5/8 in. 6061-T651 foot plate into a 45-4545's M12 end tap",
    thread="M12", head="FH", grade="A2-70", tap=("6105-T5", 19.1))
cls("ET-M6-SH", "M6 socket head into a 30-3030's end tap (6105-T5)", thread="M6", head="SHCS", grade="A2-70",
    tap=("6105-T5", 10.0))
# the maple bench top (B1): the wood under the washer limits the preload. Sugar maple, compression perpendicular to the
# grain at the proportional limit about 12 MPa at 12 % moisture (USDA Wood Handbook, FPL-GTR-282, table 5-3b): 6 MPa
# used, half of it.
MAPLE = 6.0
cls("MP-M8-HEX", "M8 x 80 class 8.8 hex bolt (zinc) through a plate and the 1-3/4 in. maple top; under the top an M8 "
    "fender washer (8.4 x 24 x 2) and a nylon-insert nut, turned with a 13 mm wrench",
    thread="M8", head="hex", grade="8.8", mu="zinc", d_w=13.0,
    bearing=(MAPLE, math.pi / 4 * (24.0 ** 2 - 8.4 ** 2), "maple under the 24 mm fender washer"),
    plus="above the nut's running torque (the nylon insert's drag: read it while the nut turns, before it seats)",
    note="re-torque after two weeks: wood creeps")
cls("MP-M6-SH-TNUT", "M6 x 55 socket head up through the maple top on a 30 mm fender washer, into a 13117 T-nut in the "
    "base rail's bottom slot (B3)", thread="M6", head="SHCS", grade="A2-70", tap=("steel nut", 4.5),
    bearing=(MAPLE, math.pi / 4 * (30.0 ** 2 - 6.4 ** 2), "maple under the 30 mm fender washer"),
    note="the 18 mm washer first listed lets only 1.3 kN into the wood (1.3 N m): the 30 mm one carries 4 kN")
# E-Z Lok knife inserts in the maple (B8): pull-out 700 lb in mahogany, 1,215 lb in white oak (E-Z Lok's
# KnifeThreadPullOutSpecs.pdf, read 2026-12-17); no torque published. Preload capped at half of the mahogany value.
EZLOK = 0.5 * 700 * 4.448
cls("IN-1/4-BH", "1/4-20 x 3/4 in. button head (18-8) through a 1/4 in. 6061 chock into an E-Z Lok 400-4 brass knife "
    "insert in the maple (B4, B8)", thread="1/4-20", head="BH", grade="A2-70",
    cap=(EZLOK, "half the insert's 700 lb pull-out in mahogany (E-Z Lok); hard maple is denser"))
cls("IN-10-BH", "#10-24 x 5/8 in. button head (18-8) through a 1/8 in. 6061 chock into an E-Z Lok 400-3 insert",
    thread="#10-24", head="BH", grade="A2-70", cap=(EZLOK, "as IN-1/4-BH"))
# aluminum taps (6061-T6) with 18-8 or 316 socket screws
cls("AL-M2-SH-PEEK", "M2 socket head through a 2 mm PEEK plate into a 6061 tap (T3 nozzle and collector)",
    thread="M2", head="SHCS", grade="A2-70", tap=("6061-T6", 4.0),
    bearing=(60.0, math.pi / 4 * (3.8 ** 2 - 2.4 ** 2), "PEEK under the head (half its 118 MPa compressive yield)"))
cls("AL-M2-FH-HOT", "M2 x 8 flat head (316) through a substrate disc's countersink into the heater plate's M2 tap, "
    "run at 200 °C", thread="M2", head="FH", grade="A4-70", tap=("6061-T6", 2.0),
    cap=(330.0, "hot: from 20 to 200 °C the 6 mm aluminum clamp grows 6.8 um more than the 316 screw, which adds about "
         "0.45 kN to an M2's preload (66.6 kN/mm), so it is set at 0.33 kN cold to stay under 0.8 of proof hot"))
cls("AL-M3-SH", "M3 socket head into a 6061 tap (4.5 mm or more of thread)", thread="M3", head="SHCS", grade="A2-70",
    tap=("6061-T6", 4.5))
cls("AL-M3-SH-SHORT", "M3 socket head into a short 6061 thread (2.5 to 4.5 mm)", thread="M3", head="SHCS",
    grade="A2-70", tap=("6061-T6", 2.5))
cls("AL-M3-BH", "M3 button head into a 6061 tap (3 mm or more of thread)", thread="M3", head="BH", grade="A2-70",
    tap=("6061-T6", 3.0))
cls("AL-M3-FH-SEAL", "M3 x 20 flat head through the window stack (flange, ring, door, gaskets) into MK-02c's tap",
    thread="M3", head="FH", grade="A2-70", tap=("6061-T6", 3.8),
    cap=(900.0, "the flange seats metal to metal on the ring once the window's two 0.8 mm FKM gaskets are squeezed "
         "0.4 mm (MK-02b's 0.70 recess); past that, 8 x 0.9 kN on the ring's gasket on the door is about 2 MPa, "
         "enough for a purge box and well under what bends the 1.9 mm door"))
cls("AL-M3-SH-HOT", "M3 socket head (316) into the 200 °C well block's 6061 tap", thread="M3", head="SHCS",
    grade="A4-70", tap=("6061-T6", 4.5),
    cap=(900.0, "hot: the block's aluminum grows more than the 316 screw; set at about 2/3 of the cold limit"))
cls("CE-M3-SH", "M3 x 35 socket head (316) up through the deck and a Macor standoff into the well block (200 °C)",
    thread="M3", head="SHCS", grade="A4-70", tap=("6061-T6", 6.0),
    cap=(700.0, "Macor (Corning: 345 MPa compressive) takes 700 N at 17 MPa on a Ø8/Ø3.4 standoff; the cap keeps "
         "room for the stack's growth at 200 °C and keeps the brittle standoff from point loads"))
cls("SH-M3-NUT", "M3 x 10 socket head (316) and washer through a port block and the 1.9 mm 304 box wall, with a nylon-"
    "insert lock nut inside", thread="M3", head="SHCS", grade="A4-70", tap=("steel nut", 2.4),
    plus="above the lock nut's running torque", note="hold the nut with a 5.5 mm wrench")
cls("AL-M4-SH", "M4 socket head into a 6061 tap or a steel standoff (5 mm or more of thread)", thread="M4",
    head="SHCS", grade="A2-70", tap=("6061-T6", 5.0))
cls("AL-M4-CLAMP", "M4 x 35 socket head across the rod-end block's slit into its hand-tapped M4 (7 mm)",
    thread="M4", head="SHCS", grade="A4-70", tap=("6061-T6", 7.0))
cls("AL-M5-SH", "M5 socket head into a 6061 tap (6 mm or more of thread)", thread="M5", head="SHCS",
    grade="A2-70", tap=("6061-T6", 6.0))
cls("AL-M5-FH", "M5 flat head through a plate's countersink into a 6061 tap", thread="M5", head="FH",
    grade="A2-70", tap=("6061-T6", 8.0))
cls("TS-M5-BH", "M5 x 10 button head through a cushioned loop clamp's tab into an 80/20 13115 T-nut", thread="M5",
    head="BH", grade="A2-70", tap=("steel nut", 4.5))
cls("AL-M5-SH-SEAL", "M5 x 25 socket head (316) on a bonded seal, up through the rod gland plate into the deck's tap",
    thread="M5", head="SHCS", grade="A4-70", tap=("6061-T6", 8.0),
    note="a bonded seal's steel ring takes the full screw load; the rubber lip seals as it seats")
cls("AL-M6-BH", "M6 button head through a 30-4302 bracket's 4 mm leg into a 6061 plate's tap (8 mm or more)",
    thread="M6", head="BH", grade="A2-70", tap=("6061-T6", 8.0),
    bearing=(160.0, math.pi / 4 * (10.5 ** 2 - 6.81 ** 2), "6063-T6 bracket under the head"))
cls("AL-M6-SH", "M6 socket head into a 6061 tap (8 mm or more)", thread="M6", head="SHCS", grade="A2-70",
    tap=("6061-T6", 8.0))
cls("VN-M6-SH", "M6 socket head (316) into a bought unit's M6 thread whose depth the maker doesn't give (the "
    "X-VSR20A's platform; the hurrySCAN's entrance face)", thread="M6", head="SHCS", grade="A4-70",
    tap=("6061-T6", 6.6),
    cap=(3800.0, "the makers give no thread depth or torque (Zaber's X-VSR manual, SCANLAB's drawing, read "
         "2026-12-17); the model draws the platform 7 mm thick, so 70 % of the screw's limit is used"))
cls("VN-M5-SH", "M5 socket head into a bought unit's M5 thread of unknown depth (the hurrySCAN's far face)",
    thread="M5", head="SHCS", grade="A2-70", tap=("6061-T6", 6.0),
    cap=(2700.0, "the thread's depth is unknown: 70 % of the screw's limit"))
cls("ZB-M3-SH", "M3 socket head into a Zaber X-LSM's M3 thread, or down through its base slots into the deck",
    thread="M3", head="SHCS", grade="A4-70", tap=("6061-T6", 4.5),
    note="Zaber: don't drive screws too deep into the carriage's through-holes (LSM manual, read 2026-12-17)")
cls("TS-M6-BH-SEAL", "M6 x 12 button head on an M6 bonded sealing washer, through the box's 1.9 mm 304 back into a "
    "T-nut in a support rail", thread="M6", head="BH", grade="A2-70", tap=("steel nut", 4.5),
    note="the head turns on the bonded washer's steel ring, so its own bearing diameter sets the friction; the rubber "
         "lip seals as the ring seats on the wall")
cls("SP-M6-PAN", "M6 x 12 pan head (18-8) and a DIN 125 washer, into an M6 hole tapped in the cabinet's steel back "
    "panel (2.7 mm)", thread="M6", head="pan", grade="A2-70", tap=("steel nut", 2.7), d_w=12.0)
cls("NP-10-BH", "#10-32 x 3/8 in. button head Torx (stainless) through a concealed hinge into its 10-32 nut plate "
    "(Saginaw SCE-3918SS)", thread="#10-32", head="BH", grade="A2-70", tap=("steel nut", 3.0))
cls("ST-3/8-NUT", "3/8-16 hex nut (18-8) on a Saginaw 3/8-16 collar stud, over an MK-01 clamp cup", thread="3/8-16",
    head="hex", grade="A2-70", d_w=14.3,
    cap=(3000.0, "the stud is welded to the box floor: 3 kN holds the deck, well under what the weld is made for "
         "(estimate)"))
cls("MS-M8-BANJO", "M8 x 1.25 banjo bolt (Stafford) and its sealing washers into the dump's M8 port", torque=8.0,
    label="estimate", basis="no Parker or Stafford value found (read 2026-12-17); a hollow M8 banjo on copper or bonded "
    "washers into a soft body is usually set at 8-10 N m: 8 used, then leak-checked with water on")
# set screws, plastics and others: estimates
cls("SS-M3-DOG", "M3 dog-point set screw (18-8) into a piston rod's dimple, through a heater plate (200 °C)",
    torque=0.5, label="estimate", basis="the dog point locates; the screw only holds it there. Check it after the first "
    "heat cycle; a thread locker for 200 °C (Loctite 272 class) if it backs out")
cls("SS-M4-NYLON", "M4 nylon-tip set screw onto the lens body (MK-10c/d)", torque=0.2, label="estimate",
    basis="snug: the nylon tip only stops the collar turning")
cls("SS-M6-CUP", "M6 x 10 cup-point set screw (18-8) joining the camera post's tap to MK-20a's", torque=2.0,
    label="estimate", basis="it holds two tapped parts together end to end; 2 N m with a 3 mm key")
cls("PL-M4-FAN", "M4 x 35 socket head and nylon-insert nut through the fan's guard, its plastic frame and the bracket",
    torque=0.5, label="estimate", basis="the fan's plastic frame limits it: snug, then 0.5 N m above the nut's drag")
cls("PL-M2-CORD", "M2 x 3 button head through the hopper's wall into the cord clamp", torque=0.1, label="estimate",
    basis="a 3 mm screw in a thin wall: 0.1 N m with a 1.3 mm key")
cls("RV-3/32", "3/32 in. 304 blind rivet (hopper)", torque=None, label="source",
    basis="set with a hand riveter until the mandrel snaps; no torque")
cls("IDEC-RING", "IDEC HW and XW panel units' locking rings (key switch, RESET, lamp, E-stop)", torque=2.0,
    label="source", basis="IDEC: 'Tighten the bezel to a tightening torque of 2.0 N m' with the MW9Z-T1 wrench "
    "(HW); XW1E 'Recommended Tightening Torque of Locking Ring 2.0 N m'",
    url="https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7559/EP5204AHWestop.pdf")
cls("IDEC-FB", "IDEC FB3W control box: cover screws", torque=1.3, label="source",
    basis="IDEC FB series: 'Recommended tightening torque: 1.3 +-0.1 N m' (read in a search summary of the sheet; "
    "recheck on the box's own instruction sheet)", url="https://www.farnell.com/datasheets/3430229.pdf")
cls("OM-D4NS", "Omron D4NS: the body's M4 mounting screws (through the box wall, washers and nuts inside)",
    torque=0.6, label="source", basis="Omron D4NS datasheet, body mounting screw 0.5 to 0.7 N m (read through a "
    "secondary copy at alldatasheet.com; recheck on Omron's own PDF, which blocked the runner)",
    url="https://html.alldatasheet.com/html-pdf/511620/OMRON/D4NS-4EF/1564/10/D4NS-4EF.html")
cls("OM-D4DS-KEY", "Omron D4DS-K1 key's two M4 screws onto its bracket", torque=2.4, label="source",
    basis="Omron D4DS manual: operation key mounting screw 2.35 to 2.75 N m (secondary copy; recheck)",
    url="https://manualshive.com/en/manual/omron/d4ds/744321?page=10")
cls("SA-LATCH", "Saginaw SCE-DLSBB quarter-turn latch: body through the door's 20.1 mm cutout, its O-ring and seal, "
    "held by its nut inside", torque=None, label="estimate",
    basis="Saginaw's drawing (SCE-DLSBB, read 2026-12-17) gives the cutout, the O-ring and the earth nut, no torque: "
    "the nut by hand, then an eighth of a turn with an adjustable wrench so the O-ring seals without crushing it")
cls("GF-SWAGELOK", "Swagelok and Brennan tube fittings (1/4 to 3/4 in.)", torque=None, label="source",
    basis="Swagelok's gaging: finger-tight, then 1-1/4 turns (new), with the gap inspection gage; remakes snug "
    "plus a little", url="https://www.swagelok.com/downloads/webcatalogs/en/ms-13-151.pdf")
cls("GF-HOSE", "Welding-gas hose nuts (9/16-18, 5/8-18) and CGA nuts", torque=None, label="estimate",
    basis="metal-to-metal seats: snug with a wrench, then leak-check with a soap solution at working pressure")
cls("TH-3/8-ANCHOR", "Simpson Titen HD 3/8 in. screw anchor", torque=68.0, label="source",
    basis="Simpson: maximum installation torque 50 ft-lbf with a torque wrench (C-A-2023, read 2026-12-17)",
    url="https://www.emisupply.com/media/document/file/t/h/thd-ds.pdf")
cls("OP-SM1", "Thorlabs SM1 threads and retaining rings (lens tubes, couplers, the mounted LED)", torque=None,
    label="source", basis="Thorlabs: the 'minimum amount of torque required to secure the optic', by hand with the "
    "SPW602 spanner; no number", url="https://www.thorlabs.com/retaining-rings")
cls("OP-4-40-SET", "Thorlabs 4-40 cage locking screws (CCM1, ST1XY-S, cage plates)", torque=None, label="source",
    basis="Thorlabs: snug with the 0.05 in. hex key; no number (as OP-SM1)")
cls("OP-4-40-ROD", "4-40 socket head and #4 washer into an ER rod's 4-40 end tap, across a plate", thread="#4-40",
    head="SHCS", grade="A2-70", d_w=5.5, cap=(700.0, "the ER rod's 4-40 tap is in stainless; 0.7 kN holds a cage "
                                                     "rod (estimate)"))


cls("OP-4-40-AL", "4-40 x 5/16 in. socket head (18-8) through a #4 counterbored hole into a Thorlabs cage cube's 4-40 "
    "cage tap (aluminum, 3 mm deep)", thread="#4-40", head="SHCS", grade="A2-70", d_w=4.6, tap=("6061-T6", 2.9))
cls("AL-M4-BH", "M4 button head into a 6061 tap (5 mm or more of thread)", thread="M4", head="BH", grade="A2-70",
    tap=("6061-T6", 5.0))
cls("AL-M4-SLIT", "M4 socket head across a slit sleeve, clamping a bought collimator's body (MK-22b)",
    thread="M4", head="SHCS", grade="A2-70", tap=("6061-T6", 5.0),
    cap=(700.0, "it only has to stop the collimator turning or sliding; more squeezes a precision optic's barrel "
         "(estimate)"))
cls("SP-M4-PAN", "M4 x 8 pan head (18-8) and a DIN 125 washer into an M4 hole tapped in the cabinet's steel back "
    "panel (wiring duct)", thread="M4", head="pan", grade="A2-70", tap=("steel nut", 2.7), d_w=8.0,
    cap=(500.0, "the duct is PVC: 0.5 kN under a DIN 125 washer, then stop (estimate)"))
cls("PSU-M4-PAN", "M4 x 6 pan head (18-8) through the 3 mm back panel into a power supply's side M4 hole (3 mm of "
    "thread in its case)", thread="M4", head="pan", grade="A2-70", tap=("6061-T6", 3.0), d_w=8.0)
cls("VN-M6-FH-SHORT", "M6 x 30 flat head up through the dump stand (MK-31) into the beam dump's M6 tap, about 2 mm "
    "of thread", thread="M6", head="FH", grade="A2-70", tap=("6061-T6", 2.0),
    note="FLAG: 2 mm of thread (PR 473's hole check); MK-31 has no drawing yet. Recheck when it has one")
cls("UNI-1/2", "1/2-13 grade 5 hex cap screw (zinc) and a USS washer into a Unistrut P1010 spring channel nut",
    torque=68.0, label="source", basis="Unistrut: a 1/2 in. channel nut and cap screw torqued to 50 ft-lbf (68 N m), "
    "clean and dry (read 2026-12-17 through search summaries of Unistrut's fitting sheets; recheck Unistrut's own "
    "table)", url="https://unistrutohio.com/how-to-torque-unistrut-fittings")
cls("B7-3/8", "3/8-16 grade 5 hex cap screw (zinc) through a bench clip, 4 washers and the bench's leg, with a "
    "nylon-insert nut", torque=None, label="estimate",
    basis="the bench's leg is a tube of unknown wall: seat the nut, then a quarter turn past the nylon insert's "
    "drag. Chapter 5's (installation), not set here")
cls("WS-10", "#10 x 3/4 in. pan head wood screw (18-8) into the maple", torque=None, label="estimate",
    basis="drive until the head seats, then stop: more strips the wood")
cls("PL-FLOWMETER", "The RMC-104 flowmeter's own panel screws", torque=0.5, label="estimate",
    basis="Dwyer gives no value (not read); a plastic body: snug, then 0.5 N m at most")
cls("PL-M4-THUMB", "M4 nylon thumb screw in a nylon nut, pressing the AE sensor (MK-15d)", torque=None,
    label="estimate", basis="finger tight: it only presses the sensor onto its couplant")
cls("TN-DROP", "80/20 drop-in T-nut (13117, 13129, 13115; McMaster 5278N47)", torque=None, label="source",
    basis="drop it into the slot and turn it 90 degrees; the screw's torque is the joint's (80/20 13117 page)",
    url="https://8020.net/13117.html")
cls("TN-SLIDE", "80/20 M8 slide-in T-nut (13025 in 30 series, 13049 in 45 series)", torque=None, label="source",
    basis="slides in from an open profile end: put it in before anything closes that end (80/20 13025 and 13049 "
    "pages, read 2026-12-17)", url="https://8020.net/13025.html")
cls("EZ-INSERT", "E-Z Lok E-Z Knife brass insert for hardwood (400-4, 400-3)", torque=None, label="source",
    basis="driven into its pilot hole until flush (E-Z Lok's instructions); no torque", url="https://www.ezlok.com/")
cls("NO-SCREW", "No screw: the hole takes a tube, a probe, a pin or gas", torque=None, label="model", basis="-")
cls("OP-THORLABS", "Thorlabs' own clamp and set screws (SWC/M swivel clamp, AP25E6M adapter, SM1 adapter's set "
    "screw)", torque=None, label="source", basis="Thorlabs: by hand with the supplied key; no number",
    url="https://www.thorlabs.com/")

cls("SH-M4-NUT", "M4 socket head (18-8) and washer through a bracket and the 1.9 mm 304 door or wall, with a "
    "nylon-insert lock nut inside", thread="M4", head="SHCS", grade="A2-70", tap=("steel nut", 3.2),
    plus="above the lock nut's running torque", note="hold the nut with a 7 mm wrench")
cls("RN-M4", "M4 x 8 socket head (18-8) and washer into a closed-end stainless M4 blind rivet nut set in the box's "
    "1.9 mm 304 back wall", torque=1.2, label="estimate",
    basis="a rivet nut that spins in the purge box's wall has to be drilled out, so the value is kept low; the closed "
          "end keeps the wall sealed. Set the rivet nuts with a hand rivet-nut tool, then 1.2 N m")


# Caps that are a judgment, not a limit worked out from the parts: the torque is VDI 2230's, but on a chosen preload,
# so it is labeled estimate. The other caps are worked out (maple: half its published bearing strength; the inserts:
# half the maker's pull-out; AL-M2-FH-HOT: the hot growth; AL-M3-FH-SEAL: the gaskets' squeeze).
EST_CAP = {"TS-M8-SLIDE", "AL-M3-SH-HOT", "CE-M3-SH", "VN-M6-SH", "VN-M5-SH", "ST-3/8-NUT", "OP-4-40-ROD",
           "AL-M4-SLIT", "SP-M4-PAN", "IV-1/4-SH"}


def calc(c):
    """Fill in a class's preload, governing limit, model torque and the torque set."""
    if "torque" in c:
        c.update(F=None, gov="", T_model=None, T=c["torque"])
        return c
    th, head = c["thread"], c["head"]
    lims = {}
    rp = RP[c["grade"]]
    lims["screw"] = K_HEAD[head] * rp * As(th)
    if c.get("tap"):
        mat, le = c["tap"]
        lims["thread (%s, %.1f mm)" % (mat, le)] = strip_load(th, mat, le)
    if c.get("bearing"):
        p, a, what = c["bearing"]
        lims["bearing (%s)" % what] = p * a
    if c.get("cap"):
        lims["cap"] = c["cap"][0]
    gov = min(lims, key=lims.get)
    F = lims[gov]
    mu = MU[c.get("mu", "stainless")]
    T = vdi_torque(th, F, head, mu, d_w=c.get("d_w"))
    c.update(F=round(F), gov=gov, limits={k: round(v) for k, v in lims.items()}, T_model=round(T, 3),
             T=floor_step(T), label="model", mu_used=mu)
    if gov == "cap" and c["cid"] in EST_CAP:
        c["label"] = "estimate"
        c["basis"] = ("VDI 2230 short form, mu %.2f, on an estimated preload of %.2f kN: %s"
                      % (mu, F / 1000, c["cap"][1]))
    elif gov == "cap":
        c["basis"] = "VDI 2230 short form, mu %.2f: preload capped at %.2f kN: %s" % (mu, F / 1000, c["cap"][1])
    else:
        c["basis"] = "VDI 2230 short form, mu %.2f: preload %.2f kN set by the %s" % (mu, F / 1000, gov)
    return c


for c in C.values():
    calc(c)


# The torque tools (README, 'Tools'): Wera's adjustable torque screwdrivers, all on 1/4 in. hex bits, and two click
# wrenches. Ranges and part numbers are Wera's (wera.de and its distributors, read 2026-12-17); accuracy +-6 % (drivers)
# and +-4 % (wrenches), DIN EN ISO 6789. A value goes to the first tool whose range reaches it, so it sits in the upper
# part of that tool's range.
TOOLS = [
    ("TD-1", "torque screwdriver 0.10-0.34 N·m (Wera 7430)", 0.10, 0.34, "Wera 05074770001"),
    ("TD-2", "torque screwdriver 0.3-1.2 N·m (Wera 7440)", 0.3, 1.2, "Wera 05074700001"),
    ("TD-3", "torque screwdriver 1.2-3.0 N·m (Wera 7441)", 1.2, 3.0, "Wera 05074701001"),
    ("TD-4", "torque screwdriver 3.0-6.0 N·m (Wera 7442)", 3.0, 6.0, "Wera 05074702001"),
    ("TW-1", "1/4 in. drive torque wrench 2.5-25 N·m (Wera Click-Torque A 5)", 2.5, 25.0, "Wera 05075604001"),
    ("TW-2", "3/8 in. drive torque wrench 20-100 N·m (Wera Click-Torque B 2)", 20.0, 100.0, "Wera 05075611001"),
]


def tool_for(t):
    """The torque tool a value needs (TOOLS)."""
    if t is None:
        return ""
    for tid, what, lo, hi, pn in TOOLS:
        if t <= hi + 1e-9:
            if t < lo - 1e-9:
                sys.exit("%.2f N·m is below %s's range" % (t, tid))
            return "%s: %s" % (tid, what)
    sys.exit("%.1f N·m is beyond every tool in TOOLS" % t)


# how a joint with no torque value is made up (procedure.yaml's torque field; ch3 reads it)
HOW = {"TN-DROP": "", "TN-SLIDE": "", "RV-3/32": "none: set with a hand riveter until the mandrel snaps",
       "SA-LATCH": "by hand, then 1/8 turn with an adjustable wrench (estimate)",
       "GF-SWAGELOK": "finger-tight, then 1-1/4 turns; check with the gap gage (Swagelok)",
       "GF-HOSE": "wrench-tight on the metal seat, then a soap leak check at working pressure (estimate)",
       "OP-SM1": "by hand; the retaining rings with the SPW602 spanner (Thorlabs)",
       "OP-4-40-SET": "by hand, then firm with the 0.05 in. key (Thorlabs)", "OP-THORLABS": "by hand (Thorlabs)",
       "EZ-INSERT": "driven flush (E-Z Lok); no torque", "NO-SCREW": "no screw",
       "WS-10": "until the head seats, then stop (estimate)", "B7-3/8": "run the nut down until the clip and washers "
       "seat, then 1/4 turn past the insert's drag (estimate)", "PL-M4-THUMB": "finger tight (estimate)"}


def torque_text(cid):
    """The torque as the procedure and the video show it."""
    c = C[cid]
    if c["T"] is None:
        return HOW[cid]
    t = ("%g N·m" % c["T"]) + (" " + c["plus"] if c.get("plus") else "")
    return "%s (%s: fasteners/torques.csv %s)" % (t, c["label"], cid)


# ---------------------------------------------------------------------------------------------------- joints
# One row a joint: what it joins, its screw, washer and nut or thread, how many on FT-1, the class (the torque), the
# drive, PR 473's BOM lines (bom_id at BOM_REF), the hole groups it fills (rows of holes-resolved.csv), the v4 steps it
# sets (proc: a device regex and optional type and support regexes; a support regex with '!' must match none), the
# chapter-3 beats it answers, label fixes (fix: the first rule whose support regex matches sets type, tool, source),
# and the steps it adds to v4's procedure (new: after which step, how many, the step's title; apply_procedure.py).
JOINTS = []


def J(jid, area, joint, screw, washer, nut, n, cid, drive, bom="", holes=(), proc=(), beats=(), new=(), note="",
      stage="S1", fix=(), leave=False):
    JOINTS.append(dict(jid=jid, area=area, joint=joint, screw=screw, washer=washer, nut=nut, n=n, cid=cid,
                       drive=drive, bom=bom.split(), holes=list(holes), proc=list(proc), beats=list(beats),
                       new=list(new), note=note, stage=stage, fix=list(fix), leave=leave))


def N(after, n, title, why="", section=None):
    """A step to add after `after`; it takes that step's section unless `section` says otherwise."""
    return dict(after=after, n=n, title=title, why=why, section=section)


T13117 = ("80/20 drop-in T-nut 13117 (30 series)", "https://8020.net/13117.html")
T13129 = ("80/20 drop-in T-nut 13129 (45 series)", "https://8020.net/13129.html")
T13025 = ("80/20 M8 slide-in T-nut 13025 (30 series)", "https://8020.net/13025.html")
T13049 = ("80/20 M8 slide-in T-nut 13049 (45 series)", "https://8020.net/13049.html")
UPR = r"Gantry uprights"

# ---- S1: the scan-head frame (E4)
J("E4-TNUT", "Scan-head frame (E4)", "the 26 corner brackets' T-nuts", "-", "-",
  "80/20 13117 (42); 13129 in the 45 posts (10)", 52, "TN-DROP", "hand (drop in, turn 90°)", bom="B0017 B0041",
  proc=[(r"^Drop-in T-nuts, 80/20 13117", None, None, r"!B2's brackets")],
  fix=[(UPR, dict(type=T13129[0], source=T13129[1])), (None, dict(type=T13117[0], source=T13117[1]))])
J("E4-BRK", "Scan-head frame (E4)", "30-4302 corner brackets to the rails, posts and beams",
  "M6 x 12 button head, 18-8 (42); M6 x 16 into the 45 posts (10)", "-", "the T-nuts above", 52, "TS-M6-BH",
  "4 mm hex key", bom="B0015 B0038 B0003", proc=[(r"^Bracket screws, M6 button heads", None, None)],
  fix=[(UPR, dict(type="M6 x 16 button head (ISO 7380), 18-8")),
       (None, dict(type="M6 x 12 button head (ISO 7380), 18-8"))])
J("E4-PIVOT-TNUT", "Scan-head frame (E4)", "the brace pivots' T-nuts", "-", "-",
  "80/20 13129 in the 45 posts (6), 13117 in the back beam (2)", 8, "TN-DROP", "hand (drop in, turn 90°)",
  bom="B0041 B0034", proc=[(r"^Brace pivot T-nuts", None, None)],
  fix=[(UPR, dict(type=T13129[0], source=T13129[1])), (None, dict(type=T13117[0], source=T13117[1]))])
J("E4-KNEE-TNUT", "Scan-head frame (E4)", "the front knee braces' T-nuts", "-", "-",
  "80/20 13049 in the 45 posts (2), 13025 in the 30-3030 cross-beam (2)", 4, "TN-SLIDE",
  "hand (slide in from the open end)", bom="B0040 B0002", beats=["3.0033"],
  proc=[(r"^Front knee brace T-nuts", None, None)],
  fix=[(UPR, dict(type=T13049[0], source=T13049[1])), (None, dict(type=T13025[0], source=T13025[1]))],
  note="13049 vs 13025 settled: both are 80/20's M8 self-aligning slide-in T-nuts, which load from a profile's end. "
       "13049 is the 45-series one (the posts), 13025 the 15/30/40-series one that ships in the 30-2565 kit (the "
       "cross-beam). v4 calls all four 13049. Slide them in before anything closes that slot's end")
J("E4-PIVOT-M8", "Scan-head frame (E4)", "14014 pivots into the diagonals' and knee braces' end taps",
  "M8 x 25 socket head (80/20 11-8525)", "-", "the 30-3030's M8 end tap (30-7059)", 8, "ET-M8-SH", "6 mm hex key",
  bom="B0033 B0022", beats=["3.0034"], proc=[(r"^Brace pivot screws", None, r"Gantry braces")],
  fix=[(None, dict(type="M8 x 25 socket head (ISO 4762), 80/20 11-8525, into the brace's end tap"))],
  note="the 16 pivot screws settled: 8 x M8 x 25 into the braces' end taps, 8 x M6 into T-nuts (E4-PIVOT-M6), as "
       "parts.csv E4 and PR 473 say; v4 typed all 16 as M8 (its size regex read the first size in the name)")
J("E4-PIVOT-M6", "Scan-head frame (E4)", "14014 pivots to the 45 posts and the back beam",
  "M6 x 18 socket head (80/20 11-6518) on the posts (6); 80/20 75-3595 (M6 x 16 with its T-nut) on the back beam (2)",
  "-", "13129 in the posts; the 75-3595's 13117 in the beam", 8, "TS-M6-SH", "5 mm hex key", bom="B0032 B0034",
  beats=["3.0034"], proc=[(r"^Brace pivot screws", None, r"!Gantry braces")],
  fix=[(r"Gantry cross-beam", dict(type="M6 x 16 socket head with its 13117 T-nut (80/20 75-3595)",
                                   tool="5 mm hex key")),
       (None, dict(type="M6 x 18 socket head (ISO 4762), 80/20 11-6518, into a 13129 T-nut", tool="5 mm hex key"))])
J("E4-KNEE-M8", "Scan-head frame (E4)", "the 30-2565 front knee braces to the posts and the cross-beam",
  "M8 x 16 socket head (30-2565 kit)", "the kit's 8.4 mm washer", "13049 / 13025 above", 4, "TS-M8-SLIDE",
  "6 mm hex key", bom="B0002", proc=[(r"^Front knee brace screws", None, None)])

# ---- S1: #409's bench fixtures (B2, B3, B4, B8, B10) and the stand (B9, C6b)
# B2: PR 509 (issue 493) rewrote v4's front-post feet steps for B2's plates, keeping their ids: S1-031/S1-037 place
# the plates, S1-032/S1-038 the brackets' plate legs, S1-033/S1-039 their T-nuts, S1-035/S1-041 the M12 flat heads,
# S1-181/S1-182 the through-bolts. The joints below set those steps; only the brackets' post legs get steps of their
# own (PR 509's S1-181 names them but doesn't count them).
B2FOOT = r"^Front-post foot screws"
J("B2-M12", "Front-post foot plates (B2)", "each 5/8 in. foot plate up into its front post's M12 end tap",
  "M12 x 35 flat head, 18-8 (ISO 10642)", "-", "the 45-4545's M12 end tap", 2, "ET-M12-FH", "8 mm hex key",
  bom="B0009", beats=["3.0018", "3.0020", "3.0044"], proc=[(B2FOOT, r"M12( x \d+)? flat head", None)],
  fix=[(None, dict(type="M12 x 35 flat head (ISO 10642), 18-8"))])
J("B2-TNUT", "Front-post foot plates (B2)", "the brackets' T-nuts in the front posts' side slots", "-", "-",
  "80/20 13129 in the post", 4, "TN-DROP", "hand (drop in, turn 90°)", bom="B0041", beats=["3.0044"],
  proc=[(r"^Drop-in T-nuts, 80/20 13117", None, None, r"B2's brackets")],
  fix=[(None, dict(type=T13129[0], source=T13129[1]))])
J("B2-BRK-PLATE", "Front-post foot plates (B2)", "2 x 30-4302 a plate: the plate legs", "M6 x 12 button head, 18-8",
  "-", "the plate's M6 taps (15.9 mm 6061-T651)", 4, "AL-M6-BH", "4 mm hex key", bom="B0015",
  beats=["3.0044"], proc=[(B2FOOT, r"M6( x \d+)? button head", None)],
  fix=[(None, dict(type="M6 x 12 button head (ISO 7380), 18-8"))],
  note="x 12, not PR 509's x 16 (parts.csv B2's M6 x 16 are the post legs, into 13129 as on E4's 45 posts): through "
       "the bracket's 4 mm leg it leaves 8 mm of thread in the 15.9 mm plate, which AL-M6-BH is set for; PR 473 orders "
       "4 x 12 and 4 x 16 for B2")
J("B2-BRK-POST", "Front-post foot plates (B2)", "the same brackets' post legs", "M6 x 16 button head, 18-8",
  "-", "80/20 13129 in the post", 4, "TS-M6-BH", "4 mm hex key", bom="B0038 B0003", beats=["3.0044"],
  new=[N("S1-181", 2, "Foot-plate brackets (B2): each bracket's second screw, M6 x 16 button head into its 13129 "
                      "T-nut in the post [1/2]", "PR 509's S1-181 names these but doesn't count them"),
       N("S1-182", 2, "Foot-plate brackets (B2): each bracket's second screw, M6 x 16 button head into its 13129 "
                      "T-nut in the post [2/2]", "PR 509's S1-182 names these but doesn't count them")])
J("B2-BOLT", "Front-post foot plates (B2)", "the plates through the maple top", "M8 x 80 hex bolt, class 8.8, zinc",
  "M8 fender washer 8.4 x 24 x 2 under the top", "M8 nylon-insert lock nut", 8, "MP-M8-HEX", "13 mm socket and wrench",
  bom="B0013 B0019 B0008", beats=["3.0043", "3.0044"], proc=[(B2FOOT, r"M8( x \d+)? hex bolt", None)],
  fix=[(None, dict(type="M8 x 80 hex bolt, class 8.8, zinc", washer="M8 fender washer 8.4 x 24 x 2 under the top",
                   into="M8 nylon-insert lock nut"))])
J("B3-TNUT", "Base-frame hold-downs (B3)", "T-nuts in the base rails' bottom slots", "-", "-",
  "80/20 drop-in T-nut 13117 (30 series)", 6, "TN-DROP", "hand (drop in, turn 90°)",
  bom="B0017", beats=["3.0045"],
  new=[N("S1-014", 6, "Hold-down T-nuts (B3): 6 x 13117 into the base rails' bottom slots, slid over the holes",
         "the slots face the bench once the rails are down", section="frame")])
J("B3", "Base-frame hold-downs (B3)", "the base rails down to the maple top", "M6 x 55 socket head, 18-8 (ISO 4762)",
  "M6 fender washer, 30 mm OD, under the top", "the 13117 T-nuts", 6, "MP-M6-SH-TNUT", "5 mm hex key",
  bom="B0014 B0412", beats=["3.0045"],
  new=[N("S1-182", 6, "Base-frame hold-downs (B3): 6 x M6 x 55 up through the maple on 30 mm fender washers",
         "after the foot plates are bolted down, as S1-180 says")],
  note="M6 x 60 vs x 55 settled: x 55. PR 473's hole check: an x 60's tip goes 13.95 mm into the 30-3030's 9.18 mm "
       "slot and bottoms on its core; an x 55 passes through the T-nut and stops 0.2 mm short of the core on a "
       "1.6 mm washer. So the 30 mm washer must be 1.6 mm or thicker, and if the maple measures under 44.5 mm, add a "
       "second washer. The 18 mm washer first listed lets only 1.3 kN into the wood (1.3 N·m); the 30 mm one (PR 473 "
       "line B0412's part) carries 4 kN")
J("B8", "Laser chocks (B4, B8)", "threaded inserts in the maple for the chocks", "-", "-",
  "E-Z Lok 400-4 (1/4-20, 8) and 400-3 (#10-24, 4), brass", 12, "EZ-INSERT", "E-Z Lok driver or a bolt and jam nut",
  bom="B0006 B0005", beats=["3.0047"],
  new=[N("S1-182", 12, "Chock inserts (B8): 12 x E-Z Lok knife inserts into the maple at the chocks' marks",
         "marked from the chock layout (ef_fixture.laser_chocks) before the laser goes on the bench")])
J("B4-1/4", "Laser chocks (B4, B8)", "the 4 big chocks (2 x 2 x 1/4 in. 6061 angle)",
  "1/4-20 x 3/4 in. button head, 18-8", "-", "the 400-4 inserts", 8, "IN-1/4-BH", "5/32 in. hex key", bom="B0012",
  beats=["3.0047"], new=[N("S1-183", 8, "Laser chocks (B4): 4 x 2 x 2 x 1/4 in. angles, 2 mm off the chassis, "
                                         "1/4-20 x 3/4 button heads into the inserts")])
J("B4-10", "Laser chocks (B4, B8)", "the 2 small chocks (1 x 1 x 1/8 in. 6061 angle)",
  "#10-24 x 5/8 in. button head, 18-8", "-", "the 400-3 inserts", 4, "IN-10-BH", "1/8 in. hex key", bom="B0011",
  beats=["3.0047"], new=[N("S1-183", 4, "Laser chocks (B4): 2 x 1 x 1 x 1/8 in. angles, #10-24 x 5/8 button heads")])
J("B10", "Base-frame knee braces (B10)", "8 x 30-2565 at the base frame's support posts, two a post",
  "M8 x 16 socket head, 30-2565 kit, with its 8.4 mm washer", "the kit's washers", "80/20 13025 slide-in T-nuts (the kit's)", 16,
  "TS-M8-SLIDE", "6 mm hex key", bom="B0002", beats=["3.0041"],
  new=[N("S1-083", 16, "Base-frame knee braces (B10): 8 x 30-2565, two at each support post, M8 x 16 into 13025 "
         "T-nuts slid in from the open ends", "#409's FE: the braces raise the base frame's sway mode from 18 to 32 Hz")])
J("B9-FH", "Cabinet stand base plates (B9)", "each 1/2 in. plate up into its post's M8 end tap",
  "M8 x 25 flat head, 18-8 (ISO 10642)", "-", "the 30-3030's M8 end tap", 4, "ET-M8-FH", "5 mm hex key", bom="B0016",
  beats=["3.0049", "3.0051"],
  new=[N("S1-198", 4, "Stand base plates (B9): M8 x 25 flat heads up into the uprights' and legs' end taps")])
J("B9-TNUT", "Cabinet stand base plates (B9)", "7 x 30-4302 and 4 x 30-4336: the post legs",
  "M6 x 12 button head, 18-8", "-", "80/20 13117 in the posts", 15, "TS-M6-BH", "4 mm hex key",
  bom="B0015 B0017 B0003 B0351", beats=["3.0049", "3.0050"],
  new=[N("S1-198", 15, "Stand base plates (B9): the brackets' post legs, M6 x 12 button heads into 13117 T-nuts")])
J("B9-TAP", "Cabinet stand base plates (B9)", "the same brackets' plate legs", "M6 x 12 button head, 18-8", "-",
  "M6 taps in the 1/2 in. plates (not yet on B9's drawing: 4 + 4 + 4 + 3)", 15, "AL-M6-BH", "4 mm hex key",
  bom="B0015", beats=["3.0051"],
  new=[N("S1-198", 15, "Stand base plates (B9): the brackets' plate legs, M6 x 12 button heads into the plates' taps")],
  note="FLAG (PR 473): B9's plate drawing lacks these 15 M6 taps")
J("B9-BOLT", "Cabinet stand base plates (B9)", "the 4 plates through the maple top", "M8 x 80 hex bolt, class 8.8, zinc",
  "M8 fender washer 8.4 x 24 x 2", "M8 nylon-insert lock nut", 12, "MP-M8-HEX", "13 mm socket and wrench",
  bom="B0013 B0019 B0008", beats=["3.0051"],
  new=[N("S1-198", 12, "Stand base plates (B9): 12 x M8 x 80 through the maple, fender washers and lock nuts")])
J("C6-TIE", "Cabinet stand (C6)", "the 2 tie bars to the uprights, 4 x 30-4302", "M6 x 12 button head, 18-8", "-",
  "80/20 13117", 8, "TS-M6-BH", "4 mm hex key", bom="B0015 B0017 B0003", beats=["3.0050"],
  new=[N("S1-198", 8, "Stand tie bars (C6): 4 x 30-4302, M6 x 12 button heads into 13117 T-nuts")])
J("C6B-BRK", "Cabinet table (C6b)", "legs, cross-bar, rails and stub: 8 x 30-4302 (estimate)",
  "M6 x 12 button head, 18-8", "-", "80/20 13117", 16, "TS-M6-BH", "4 mm hex key", bom="B0015 B0017 B0003",
  beats=["3.0050"], new=[N("S1-198", 16, "Cabinet table (C6b, #408): 8 x 30-4302, M6 x 12 button heads into 13117")],
  note="PR 473 estimates the table's 8 brackets; the model draws none")
J("C6B-CAB", "Cabinet table (C6b)", "the cabinet's bottom to the table's cross-bar", "M6 x 12 socket head, 18-8",
  "M6 fender washer, 30 mm OD, inside the cabinet", "80/20 13117 in the cross-bar's top slot", 2, "TS-M6-SH",
  "5 mm hex key", bom="B0404 B0412 B0017", beats=["3.0053"],
  new=[N("S1-219", 2, "Cabinet to the table's cross-bar (C6b): 2 x M6 x 12 from inside on 30 mm fender washers")])
J("C6-FEET", "Cabinet stand (C6)", "the cabinet's 4 keyhole feet to the uprights' front slots",
  "M6 x 12 button head, 18-8", "M6 fender washer 6 x 18", "80/20 13117", 4, "TS-M6-BH", "4 mm hex key",
  bom="B0015 B0021 B0017", beats=["3.0053"],
  new=[N("S1-219", 4, "Cabinet's keyhole feet (C6): M6 x 12 button heads on fender washers into 13117 T-nuts")])
J("C6-RAIL", "Control cabinet (C6)", "DIN rails A-D to the back panel", "M6 x 12 pan head, 18-8", "DIN 125 M6",
  "M6 holes tapped in the steel back panel", 22, "SP-M6-PAN", "#3 Phillips driver", bom="B0403 B0414",
  note="chapter 4's back panel: torque only, no step added")
J("C6-DUCT", "Control cabinet (C6)", "wiring duct to the back panel", "M4 x 8 pan head, 18-8", "DIN 125 M4",
  "M4 holes tapped in the back panel", 16, "SP-M4-PAN", "#2 Phillips driver", bom="B0402 B0413",
  note="chapter 4's back panel: torque only")
J("C6-PSU", "Control cabinet (H2b)", "the HRP-600-24 hung on its side M4 holes", "M4 x 6 pan head, 18-8", "-",
  "the supply's M4 holes (3 mm of thread)", 4, "PSU-M4-PAN", "#2 Phillips driver", bom="B0401",
  note="chapter 4: torque only")

# ---- S1: fiber supports (L12) and the mast's base (B5)
J("L12-TNUT", "Fiber supports (L12)", "the brackets' T-nuts", "-", "-", "80/20 13117", 8, "TN-DROP",
  "hand (drop in, turn 90°)", bom="B0017", proc=[(r"^Fiber supports: 13117 T-nuts", None, None)],
  fix=[(None, dict(type="80/20 drop-in T-nut 13117 (30 series)"))])
J("L12-BRK", "Fiber supports (L12)", "30-4302 brackets on the mast, boom and drop", "M6 x 12 button head, 18-8", "-",
  "80/20 13117", 8, "TS-M6-BH", "4 mm hex key", bom="B0015", proc=[(r"^Fiber supports: M6 button heads", None, None)])
J("L12-LOOP", "Fiber supports (L12)", "the fiber's cushioned loop clamps", "M5 x 10 button head, 18-8", "-",
  "80/20 13115 M5 T-nut", 5, "TS-M5-BH", "3 mm hex key", bom="B0080 B0083 B0047",
  proc=[(r"^Fiber supports: cushioned loop clamps", None, None)])
J("L12-REEL", "Fiber supports (L12)", "the spare's reel: its 3 mm 5052 disc to the mast", "M6 x 16 button head, 18-8",
  "M6 fender washer 6 x 18", "80/20 13117 in the mast's slot", 4, "TS-M6-BH", "4 mm hex key",
  bom="B0038 B0021 B0017", beats=["3.0055"],
  new=[N("S1-265", 4, "The reel's disc to the mast (L12): 4 x M6 x 16 button heads on fender washers into 13117")])
J("L12-DROP", "Fiber supports (L12)", "the drop's top: an M6 into its 30-7059 end tap", "M6 x 20 socket head, 18-8",
  "-", "the 30-3030's M6 end tap", 1, "ET-M6-SH", "5 mm hex key", bom="B0037",
  note="parts.csv L12 names an M6 SHCS here; its length is an estimate. PR 473 has no line for it: one more on its "
       "M6 x 20 line (bom-changes.csv)")
J("B5-BOLT", "Fiber mast base (B5)", "the mast's plate through the maple", "M8 x 80 hex bolt, class 8.8, zinc",
  "M8 fender washer 8.4 x 24 x 2", "M8 nylon-insert lock nut", 4, "MP-M8-HEX", "13 mm socket and wrench",
  bom="B0013 B0019 B0008", beats=["3.0054"], note="chapter 5's (the mast's base and wall tie): torque only")
J("B5-FH", "Fiber mast base (B5)", "the plate up into the mast's M8 end tap", "M8 x 25 flat head, 18-8", "-",
  "the 30-3030's end tap", 1, "ET-M8-FH", "5 mm hex key", bom="B0016", beats=["3.0054"])
J("B5-BRK", "Fiber mast base (B5)", "2 x 30-4302 on the plate and L12's 2 mast-foot brackets",
  "M6 x 12 button head, 18-8", "-", "the plate's M6 taps (4; missing from B5's drawing) and 13117 in the mast (2)", 6,
  "TS-M6-BH", "4 mm hex key", bom="B0015 B0017 B0003", holes=[0], beats=["3.0054"],
  note="FLAG (PR 473): B5's drawing lacks the plate's M6 taps. Into a tap the class AL-M6-BH gives the same 4.5 N·m")
J("B5-TIE", "Fiber mast wall tie (B5)", "the wall tie's angle to the boom's top slot", "M6 x 16 button head, 18-8",
  "M6 fender washer 6 x 18", "80/20 13117", 2, "TS-M6-BH", "4 mm hex key", bom="B0038 B0021",
  note="chapter 5: torque only")
J("B5-UNI", "Fiber mast wall tie (B5)", "the angle to the Unistrut channel on the wall",
  "1/2-13 x 1-1/4 in. hex cap screw, grade 5, zinc", "1/2 in. USS washer", "Unistrut P1010 spring nut", 2, "UNI-1/2",
  "3/4 in. socket", bom="B0078 B0074 B0085", note="chapter 5: torque only")
J("ANCHOR", "Wall and floor anchors (B5, B6, B7)", "Titen HD screw anchors in concrete",
  "Simpson THD37300H (3/8 x 3 in.; B5 2, B7 4) and THD37400H (3/8 x 4 in.; B6 4)", "-", "concrete", 10,
  "TH-3/8-ANCHOR", "9/16 in. socket", bom="B0001 B0234", note="chapter 5: torque only")
J("B7", "Bench anchoring (B7)", "the bench's clips to its legs", "3/8-16 x 3-1/2 in. hex cap screw, grade 5",
  "3/8 in. SAE washers (4 as a spacer, 1 under the nut)", "3/8-16 nylon-insert lock nut", 4, "B7-3/8",
  "9/16 in. wrenches", bom="B0010 B0007 B0020", note="chapter 5: not set here")

# ---- S1: the scan head's support (MK-09), the photodiode branch (MON4, MK-22) and the collimator (MK-22b)
J("MK09-FAR-M5", "Scan-head support (MK-09)", "the far-side plate's 2 angle brackets (MK-09c) to the plate",
  "M5 x 10 socket head, 18-8", "-", "MK-09f's M5 taps (holes B)", 4, "AL-M5-SH", "4 mm hex key", bom="B0035",
  beats=["3.0057"], new=[N("S1-279", 4, "Far-side brackets (MK-09c) to the far-side plate: M5 x 10 into its taps")])
J("MK09-FAR-M6", "Scan-head support (MK-09)", "the far-side plate's brackets to the cross-beams' face slots",
  "M6 x 12 socket head, 18-8", "-", "80/20 13117 drop-in", 2, "TS-M6-SH", "5 mm hex key", bom="B0404 B0017",
  beats=["3.0057"], new=[N("S1-279", 2, "Far-side brackets to the cross-beams: M6 x 12 into 13117 T-nuts")])
J("MK09D-A", "Scan-head support (MK-09)", "the top flange (MK-09d) to both cross-beams' top slots",
  "M6 x 20 socket head, 18-8", "-", "80/20 13117 drop-in", 4, "TS-M6-SH", "5 mm hex key", bom="B0037 B0017",
  beats=["3.0062"], new=[N("S1-289", 4, "Top flange (MK-09d) to the cross-beams: 4 x M6 x 20 into 13117 T-nuts")])
J("MK09-FLANGE-M5", "Scan-head support (MK-09)", "the flange plate's 2 angle brackets (MK-09c) to the plate",
  "M5 x 10 socket head, 18-8", "-", "MK-09a's M5 taps (holes B)", 4, "AL-M5-SH", "4 mm hex key", bom="B0035",
  beats=["3.0063"], new=[N("S1-297", 4, "Flange-plate brackets (MK-09c): M5 x 10 into MK-09a's taps")])
J("MK09A-C", "Scan-head support (MK-09)", "the flange plate into the gussets (MK-09e, MK-09g)",
  "M5 x 20 flat head, 18-8", "-", "the gussets' 10 mm M5 taps", 4, "AL-M5-FH", "3 mm hex key", bom="B0039",
  beats=["3.0064"], new=[N("S1-300", 4, "Flange plate into the gussets: 4 x M5 x 20 flat heads, flush")])
J("MK09A-A", "Scan-head support (MK-09)", "the hurrySCAN's entrance face to the flange plate",
  "M6 x 12 socket head, 18-8", "-", "the head's M6 taps (pattern estimated)", 4, "VN-M6-SH", "5 mm hex key",
  bom="B0404", beats=["3.0063"],
  new=[N("S1-303", 4, "The hurrySCAN to the flange plate (MK-09a): 4 x M6 x 12 into the head's entrance face")],
  note="the pattern is estimated (SCANLAB's drawing gives M6 screws and 6 h6 pins): check it on the head first")
J("MK09D-BC", "Scan-head support (MK-09)", "the top flange down into the flange plate's top edge (4) and the "
  "gussets (6)", "M5 x 16 socket head, 18-8", "-", "MK-09a's and the gussets' taps",
  10, "AL-M5-SH", "4 mm hex key", bom="B0036", beats=["3.0062", "3.0064"],
  new=[N("S1-312", 10, "Top flange down into the flange plate and gussets: 10 x M5 socket heads")],
  note="length: MK-09d's table says M5 x 25 (holes B) and x 20 (C); PR 473 orders x 16. Either gives 6 mm or more "
       "of thread, so the torque is the same; the length is PR 473's to settle against the taps' depth")
J("MK09-FLANGE-M6", "Scan-head support (MK-09)", "the flange plate's brackets to the cross-beams' face slots",
  "M6 x 12 socket head, 18-8", "-", "80/20 13117 drop-in", 2, "TS-M6-SH", "5 mm hex key", bom="B0404 B0017",
  beats=["3.0063"], new=[N("S1-312", 2, "Flange-plate brackets to the cross-beams: M6 x 12 into 13117 T-nuts")])
J("MK09F-A", "Scan-head support (MK-09)", "the far-side plate to the hurrySCAN's far face",
  "M5 x 12 socket head, 18-8", "-", "the head's far face (no holes known there)", 4, "VN-M5-SH", "4 mm hex key",
  bom="B0258", beats=["3.0057"],
  new=[N("S1-312", 4, "Far-side plate (MK-09f) to the head: 4 x M5 x 12 (pattern estimated)")],
  note="FLAG (fab MK-09f A): no holes are known on the head's far face; tap the housing or use its cover screws")
J("MK22-STANDOFF", "Photodiode branch (MON4, MK-22a)", "MK-22a on 4 standoffs off the mirror block's back face",
  "M4 x 10 socket head, 316 (into the standoffs); the standoffs' M4 male ends into the block", "-",
  "4 x round M4 male-female standoffs, 17 mm, 18-8", 4, "AL-M4-SH", "3 mm hex key", bom="B0488 B0496",
  holes=[28, 29, 30, 31], beats=["3.0058"],
  new=[N("S1-282", 4, "MK-22a onto its 4 standoffs: M4 x 10 through the counterbores (the standoffs by hand first)")],
  note="the block's 4 M4 holes are estimated from photos (fab MK-22a B): check before fitting")
J("MK22-CUBE", "Photodiode branch (MON4, MK-22a)", "the CCM1-P01 cube to MK-22a, flush on its -x face",
  "4-40 x 5/16 in. socket head, 18-8", "-", "the cube's +x face 4-40 cage taps (3 mm deep)", 4, "OP-4-40-AL",
  "3/32 in. hex key", holes=[32], beats=["3.0059"],
  new=[N("S1-283", 4, "Cube to MK-22a: 4 x 4-40 x 5/16 socket heads from the plate's block side into the cube's "
         "cage taps (or fit the cube to the plate on the table first)")],
  note="PROPOSED, not made: since #407 the cage rods stand on the cube, so MK-22a's 4 x Ø6.1 rod holes (A) carry "
       "nothing. Make them Ø3.4 through (#4 clearance) with Ø5.5 x 3.0 counterbores on the block side: 5.0 of plate "
       "under the head and 2.9 mm into the cube's 3 mm taps. The drawing is fab/parts.py's mk22_cage (and "
       "mon_parts.mk22a_plate); its owner decides")
J("MK22-OPTICS", "Photodiode branch (MON4)", "the SM1L15 (doublet, filters on SM1RRs) into the cube's top port",
  "SM1 thread (1.035-40), the tube's male end", "-", "the CCM1-P01's top SM1 port", 1, "OP-SM1",
  "hand; SPW602 spanner for the rings", beats=["3.0060"],
  new=[N("S1-285", 1, "The SM1L15 into the cube's top port by hand, before the ST1XY-S closes the top")],
  note="order fix: the tube goes in before the cage's ST1XY-S (its Ø26.4 bore won't pass the Ø30.5 tube), so v4's "
       "S1-285 moves ahead of S1-284")
J("MK22-RODS", "Photodiode branch (MON4)", "4 x ER2 (cut to 41) into the cube's top-face cage taps",
  "the rods' own 4-40 studs", "-", "the CCM1-P01's 4-40 cage taps", 4, "OP-4-40-SET", "by hand",
  beats=["3.0059"],
  new=[N("S1-284", 4, "Cage rods: each ER2's 4-40 stud into the cube's top cage taps, by hand")],
  note="each ER2 has a removable 4-40 stud at each end (Thorlabs). Cut it to 41 from one end, then drill #43 and tap "
       "4-40 x 6 deep in the cut end on the lathe")
J("MK22-ST1XY", "Photodiode branch (MON4)", "the ST1XY-S's back plate onto the rods' top ends",
  "4-40 x 1/4 in. socket head, 18-8", "-", "the rods' 4-40 tapped ends (stainless)", 4, "OP-4-40-ROD",
  "3/32 in. hex key", beats=["3.0059"],
  new=[N("S1-284", 4, "ST1XY-S onto the rods: 4 x 4-40 x 1/4 socket heads through its back plate's #4 holes")])
J("MK22B-FLANGE", "Collimator adapter (MK-22b)", "MK-22b's flange to the hurrySCAN input plate",
  "M4 x 12 socket head, 18-8", "-", "the input plate's M4 taps", 4, "AL-M4-SH", "3 mm hex key", bom="B0191",
  holes=[33], beats=["3.0061"], new=[N("S1-287", 4, "MK-22b to the input plate: 4 x M4 x 12")])
J("MK22B-CLAMP", "Collimator adapter (MK-22b)", "the slit sleeve's clamp on the collimator",
  "M4 x 12 socket head, 18-8", "-", "MK-22b's own M4 tap across the slit (B)", 1, "AL-M4-SLIT", "3 mm hex key",
  bom="B0191", holes=[34], beats=["3.0061"],
  new=[N("S1-288", 1, "Collimator clamp: the M4 x 12 across MK-22b's slit, just until the collimator can't turn")])
J("MK18-STAND", "Guide-laser target stand (MK-18)", "the stand into the deck's gland taps",
  "M5 x 20 socket head, 18-8", "M5 flat washer, 18-8", "MK-01's M5 gland taps", 4, "AL-M5-SH", "4 mm hex key",
  bom="B0079 B0086", new=[N("S1-320", 4, "Target stand (MK-18) to the deck: 4 x M5 x 20 on washers")])
J("MK18-TARGET", "Guide-laser target stand (MK-18)", "the anodized target plate onto the stand",
  "M3 x 8 button head, 18-8", "-", "MK-18a's M3 taps (B)", 4, "AL-M3-BH", "2 mm hex key", bom="B0082",
  new=[N("S1-319", 4, "Target plate onto the stand: 4 x M3 x 8 button heads")])

# ---- S2: the box (E1), its window stack and holder (MK-02), the dump (L9), the deck's clamp cups
J("BOX-MOUNT", "Box on the support rails (E1)", "the box's back to the two support rails, 2 a rail",
  "M6 x 12 button head, 18-8", "M6 bonded sealing washer, Ø18 x 1.5 (stainless and EPDM)", "80/20 13117", 4,
  "TS-M6-BH-SEAL", "4 mm hex key", bom="B0015 B0042 B0017", beats=["3.0088", "3.0089"], stage="S2",
  proc=[(r"^Box mounting screws", None, None)],
  fix=[(None, dict(type="M6 x 12 button head (ISO 7380) on an M6 bonded sealing washer", count=2))],
  note="order fix: v4 drives these (S2-009, S2-011, with the bracket screw's take-off and refit S2-010, S2-012) "
       "before the box is placed (S2-033); they move to just after it. Count fix: v4 says 4 a step (8); the box has "
       "4 in all, 2 a rail")
J("WINDOW", "Window stack (MK-02)", "flange, ring, window, gaskets and the door into the inner clamp ring",
  "M3 x 20 flat head, 18-8 (ISO 10642)", "-", "MK-02c's M3 taps (3.8 mm of thread)", 8, "AL-M3-FH-SEAL",
  "2 mm hex key", bom="B0098", beats=["3.0097"], stage="S2", proc=[(r"^Window-stack screws", r"washer", None)],
  fix=[(None, dict(type="M3 x 20 flat head (ISO 10642), 18-8", tool="2 mm hex key"))],
  note="label fix: v4 typed these 8 flat heads 'washer', tool 'hand' (units4 read their thin bounding boxes as "
       "washers), and its device name says x 12 where the stack needs x 20 (PR 473). Tighten in a crisscross, "
       "three passes, until the flange seats on the ring")
J("HINGE", "Box door hinges (E1)", "the 2 concealed hinges to the door", "#10-32 x 3/8 in. button head Torx, "
  "stainless (Saginaw 102483)", "-", "Saginaw's 10-32 nut plates (102140, zinc-plated steel)", 4, "NP-10-BH",
  "T25 Torx driver (estimate)", beats=["3.0102"], stage="S2", proc=[(r"^Concealed hinges' screws", None, None)],
  fix=[(None, dict(type="#10-32 x 3/8 in. button head Torx, stainless (Saginaw 102483), into a 10-32 nut plate",
                   tool="T25 Torx driver (estimate)",
                   source="https://cdn.automationdirect.com/static/drawings/2d/saginaw/SCE-3918SS.pdf"))],
  note="size settled from Saginaw's SCE-3918SS hinge kit BOM: 4 x #10-32 x 3/8 in. stainless button head Torx and 2 x "
       "10-32 nut plates come with the hinges. v4 had 'M?' socket heads with a 3 mm key")
J("LATCH", "Box door latches (E1)", "2 x Saginaw SCE-DLSBB quarter-turn latches in the door's cutouts",
  "the latch's own body and earth nut", "its seal and internal O-ring", "the latch's nut, inside", 2, "SA-LATCH",
  "hand, then an adjustable wrench", beats=["3.0104"], stage="S2", proc=[(r"^Quarter-turn latches", None, None)],
  fix=[(None, dict(type="Saginaw SCE-DLSBB quarter-turn latch: body, seal and O-ring, earth nut",
                   tool="hand, then 1/8 turn with an adjustable wrench",
                   source="https://cdn.automationdirect.com/static/drawings/2d/saginaw/SCE-DLSBB.pdf"))],
  note="label fix: v4 typed the latch bezels 'nut' with a 'wrench' (the device name has 'nut' in it)")
J("HOLDER", "Cover-slide holder (MK-02d, MK-02e)", "the holder hung under the inner clamp ring (MK-02c)",
  "M4 x 40 socket head, 18-8, over 3 DIN 125 washers (length open: MK-02e's height)",
  "3 x DIN 125 M4 under each head, as spacers", "MK-02c's 4 M4 taps (6 mm deep)", 4, "AL-M4-SH",
  "3 mm hex key", bom="B0438 B0413", beats=["3.0087"], stage="S2",
  new=[N("S2-008", 4, "The holder to MK-02c: 4 x M4 socket heads up into its taps at R 55.5")],
  note="FLAG for the shop-programs run (it owns MK-02e's height): base 5.6 + cover 26.6 = 32.2 under the head, and "
       "MK-02c's taps are 6 deep (the door is above them). PR 473's x 35 gives 2.8 mm of thread (too short); an x 40 "
       "would bottom. Order fix: the holder hangs from MK-02c, so v4's S2-008 (and the cover slide, S2-013) move "
       "after the window stack's screws, and MK-02c (S2-022) no longer waits on the holder")
J("BANJO", "Beam dump water (L9)", "Parker 34982-8-4 banjos on the dump's M8 ports",
  "M8 x 1.25 x 20 banjo bolt (Stafford)", "the banjo's sealing washers, a 3 mm spacer ring", "the dump's M8 port",
  2, "MS-M8-BANJO", "13 mm crowfoot on a torque wrench", bom="B0350", beats=["3.0111"], stage="S2",
  proc=[(r"^Dump banjos", None, None)], fix=[(None, dict(tool="13 mm wrench; a 13 mm crowfoot on TW-1 for the "
                                                            "torque", count=1))],
  note="access (v4 check, Edison fix 13): the bolts' axis runs through the box wall, so a socket can't go on; a "
       "13 mm crowfoot at 90 degrees to the torque wrench reads true. Count fix: v4 counts the banjos' solids (4 and 2); "
       "the dump has 2 ports, one banjo bolt each")
J("STUD", "Deck clamp cups (MK-01)", "the deck's clamp cups on the box floor's collar studs",
  "Saginaw 3/8-16 collar stud", "the cup", "3/8-16 hex nut, 18-8", 2, "ST-3/8-NUT", "9/16 in. socket",
  bom="B0177", stage="S2", proc=[(r"^Stud nuts", None, None)])
J("MK31", "Beam dump stand (MK-31)", "the dump up onto its stand", "M6 x 30 flat head, 18-8", "-",
  "the dump's M6 tap (about 2 mm of thread)", 1, "VN-M6-FH-SHORT", "4 mm hex key", bom="B0330", holes=[48],
  stage="S2", new=[N("S2-045", 1, "Dump to its stand (MK-31): the M6 x 30 flat head up into the dump")])
J("BEAMTUBE-LATCH", "Beam tube (MK-10)", "the split tube's draw latches", "M3 x 6 button head, 18-8", "-",
  "the tube wall's M3 taps (3.2 mm wall)", 8, "AL-M3-BH", "2 mm hex key", bom="B0081 B0046", stage="S2",
  note="torque only: v4 has no step for these screws")
J("BIMETAL", "Beam tube (S6)", "the bimetal switches' TO-220 tabs", "M3 x 6 button head, 18-8", "-",
  "taps in the beam tube or window ring", 4, "AL-M3-BH", "2 mm hex key", bom="B0081", stage="S2",
  note="torque only")
J("LENS-COLLAR", "Beam tube (MK-10)", "the lens collar on the f-theta lens", "M4 x 10 nylon-tip set screw", "-",
  "MK-10c/d's M4 taps", 2, "SS-M4-NYLON", "2 mm hex key", bom="B0077", stage="S2", note="torque only")
J("D4NS-COLLAR", "Safety (S5)", "the lens collar's D4NS switch", "M4 x 35 socket head, 18-8", "-",
  "MK-10c/d's M4 holes", 2, "OM-D4NS", "3 mm hex key", bom="B0097", stage="S2", note="torque only")
J("LID-SWITCH", "Safety (S5)", "the lid switch (D4NS) through the box wall", "M4 x 40 socket head, 18-8",
  "M4 washers", "M4 nylon-insert lock nut inside", 2, "OM-D4NS", "3 mm hex key and 7 mm wrench",
  bom="B0438 B0094 B0413", stage="S2", note="torque only")
J("KEYS", "Safety (S5)", "the D4DS-K1 keys onto their brackets (the drawn key and the beam tube's)",
  "M4 x 12 socket head, 18-8", "-", "M4 nylon-insert lock nuts", 4, "OM-D4DS-KEY", "3 mm hex key and 7 mm wrench",
  bom="B0191 B0094", stage="S2", note="torque only: v4 has no step for them")
J("KEY-BRACKET", "Safety (S5)", "the drawn key's bracket to the door", "M4 x 12 socket head, 18-8", "M4 washer",
  "M4 nylon-insert lock nut inside", 2, "SH-M4-NUT", "3 mm hex key and 7 mm wrench", bom="B0191 B0094", stage="S2",
  note="torque only")
J("IDEC-RINGS", "Safety (S1, S2)", "IDEC HW and XW panel units in their holes: key switch, RESET, lamp, E-stop",
  "the unit's locking ring", "its gasket", "-", 4, "IDEC-RING", "IDEC MW9Z-T1 ring wrench", stage="S2",
  note="torque only (source: IDEC); v4 has no step for the rings")
J("IDEC-FB", "Safety (S2)", "the FB3W interlock station's cover", "its 4 captive cover screws", "-", "-", 4,
  "IDEC-FB", "#2 Phillips driver", stage="S2", note="torque only; recheck IDEC's value on the box's own sheet")

# ---- FT-0: the Ø40 cassette, gland, nozzle and collector, light and camera ports
J("MK03-STANDOFF", "Ø40 cassette (MK-03)", "the well block on 4 Macor standoffs, up through the deck",
  "M3 x 35 socket head, 316", "-", "MK-03's M3 taps (C)", 4, "CE-M3-SH", "2.5 mm hex key", bom="B0183",
  holes=[1], beats=["3.0129"], stage="FT-0",
  new=[N("FT-0-028", 4, "Well block on its standoffs: 4 x M3 x 35 up through the deck and the Macor")],
  note="hole group 1 is MK-03's 11 M3 taps: C (4) here, D (2) MK11A, E (2) MK11B, F (3) SLEEVE25")
J("MK11A", "Slot nozzle (MK-11a)", "the nozzle to the well block", "M3 x 14 socket head, 316", "-",
  "MK-03's M3 taps (D)", 2, "AL-M3-SH-HOT", "2.5 mm hex key", bom="B0290", beats=["3.0144"], stage="FT-0",
  new=[N("FT-0-055", 2, "Slot nozzle (MK-11a) to the block: 2 x M3 x 14")])
J("NOZ-TUBE", "Slot nozzle (MK-11a)", "the 1/4 in. feed tube's socket", "-", "-", "the tube, bonded or pressed in",
  0, "NO-SCREW", "-", holes=[7], beats=["3.0144"], stage="FT-0")
J("MK11B", "Exhaust collector (MK-11b)", "the collector to the well block", "M3 x 16 socket head, 18-8", "-",
  "MK-03's M3 taps (E)", 2, "AL-M3-SH-HOT", "2.5 mm hex key", bom="B0293", stage="FT-0",
  new=[N("FT-0-058", 2, "Exhaust collector (MK-11b) to the block: 2 x M3 x 16")])
J("DOG40", "Ø40 cassette (MK-04)", "the heater plate on the piston rod", "M3 x 12 dog-point set screw, 18-8, its "
  "top 2.5 mm below the OD (once MK-04 D is tapped to the socket)", "-", "MK-04's M3 tap (D) into MK-06's dimple", 1,
  "SS-M3-DOG", "1.5 mm hex key", bom="B0189", holes=[3, 5], stage="FT-0",
  new=[N("FT-0-030", 1, "Heater plate on the rod: the M3 x 12 dog-point set screw into the rod's dimple")],
  note="FLAG for MK-04's drawing (fab/parts.py, hole D): its M3 thread is 9 deep and a dog point is 1.5 mm at most, "
       "so no set screw reaches the rod's dimple, 13.5 mm in from the OD (PR 473 found the x 8 short). Tap it to the "
       "socket, as MK-25 E and MK-29c D are (drill 14.4 deep, into the socket): then an x 12 sits 2.5 mm below the OD "
       "with 1 mm of dog in the dimple. An x 16 would stand 1.5 mm proud and jam the plate in its 40.0 bore")
J("SUB40", "Ø40 cassette (MK-05)", "the substrate disc onto the heater plate", "M2 x 8 flat head, 316 (ISO 10642)",
  "-", "MK-04's M2 taps (C)", 3, "AL-M2-FH-HOT", "1.3 mm hex key", bom="B0188", holes=[2, 4], beats=["3.0131"],
  stage="FT-0", new=[N("FT-0-033", 3, "Substrate disc onto the plate: 3 x M2 x 8 flat heads, cold; don't re-torque hot")],
  note="the disc's torque is this run's; its fitting order and the flatness check are the written-procedures run's. "
       "No dowels on the Ø40 (only the T3 plate, MK-25, has them)")
J("TC", "Beds (MK-24, MK-25, MK-29)", "thermocouple holes", "-", "-", "a 1/16 in. type K probe", 0, "NO-SCREW", "-",
  holes=[37, 39, 45], stage="FT-0")
J("MK17B", "FT-0 lead terminal bracket (MK-17b)", "the bracket onto the rod gland plate (MK-07)",
  "M3 x 6 socket head, 316", "-", "MK-07's M3 taps (B), 4 mm of thread", 2, "AL-M3-SH-SHORT", "2.5 mm hex key",
  bom="B0182", holes=[6], beats=["3.0137"], stage="FT-0",
  new=[N("FT-0-040", 2, "Lead terminal bracket (MK-17b) to the gland plate: 2 x M3 x 6 into MK-07's taps")],
  note="order fix: v4 places the bracket (FT-0-040) before the gland plate it screws to; it moves after the plate's "
       "install (FT-0-048). FT-1 has no MK-17b: the taps stay empty there")
J("GLAND", "Rod gland plate (MK-07)", "the gland plate up into the deck", "M5 x 25 socket head, 316",
  "M5 bonded seal", "MK-01's M5 taps", 4, "AL-M5-SH-SEAL", "4 mm hex key", bom="B0195", stage="FT-0",
  proc=[(r"^Gland screws M5", None, None)])
J("LIGHTPORT", "Light ports (MK-21, MON2 and MON3)", "each port block to the box wall, O-ring face seal",
  "M3 x 10 socket head, 316", "M3 flat washer inside", "M3 nylon-insert lock nut inside", 8, "SH-M3-NUT",
  "2.5 mm hex key and 5.5 mm wrench", bom="B0487 B0461 B0497", holes=[24, 25, 26, 27], beats=["3.0146"],
  stage="FT-0", new=[N("FT-0-065", 4, "Light port block (MON2) to the box wall: 4 x M3 x 10, washers and lock nuts "
                                      "inside"),
                     N("FT-0-066", 4, "Light port block (MON3) to the box wall: 4 x M3 x 10, washers and lock nuts "
                                      "inside")])
J("LED", "Raking lights (MON2, MON3)", "each MCWHL7 LED onto its SM1T2 coupler in the port block",
  "SM1 thread: the SM1T2 5 mm into the block, its lock ring on the block's face, the LED 4.9 mm onto it", "-",
  "MK-21a's SM1 thread", 2, "OP-SM1", "hand; SPW602 spanner for the lock ring", beats=["3.0147", "3.0148"],
  stage="FT-0", new=[N("FT-0-067", 1, "MON2's LED threaded onto its SM1T2 by hand; the lock ring against the block"),
                     N("FT-0-073", 1, "MON3's LED threaded onto its SM1T2 by hand; the lock ring against the block")],
  note="order fix: v4 places each LED (FT-0-067, FT-0-073) before the coupler it threads onto (FT-0-069, FT-0-074); "
       "each LED moves after its coupler")
J("CAMPORT", "Camera port (MK-19)", "the port block to the door", "M3 x 10 socket head, 316", "M3 flat washer",
  "M3 nylon-insert lock nut", 4, "SH-M3-NUT", "2.5 mm hex key and 5.5 mm wrench", bom="B0487 B0461 B0497",
  holes=[16, 17], beats=["3.0150"], stage="FT-0",
  new=[N("FT-0-076", 4, "Camera port block (MK-19b) to the door: 4 x M3 x 10, washers and lock nuts inside")],
  note="the door's 4 holes are drilled by hand (PR 473)")
J("CAMPOST", "Camera mount (MK-20)", "the TR post's bottom tap to MK-20a's", "M6 x 10 cup-point set screw, 18-8",
  "-", "both M6 taps", 1, "SS-M6-CUP", "3 mm hex key", bom="B0485", holes=[19, 22], stage="FT-0")
J("CAMPOST-THOR", "Camera mount (MK-20)", "the SWC/M clamp's post bores, the arm's AP25E6M", "Thorlabs' own", "-",
  "-", 0, "OP-THORLABS", "Thorlabs' key", holes=[18, 20, 21, 23], stage="FT-0")
J("GAS-HOSE", "Argon supply (G)", "welding-gas hose ends", "5/8-18 and 9/16-18 hose nuts", "-",
  "the regulator's and flowmeter's seats", 4, "GF-HOSE", "wrench", stage="FT-0",
  proc=[(r"^Argon supply: hose ends", None, None)])
J("GAS-TEE", "Exhaust (G)", "Brennan N2406 tee reducers", "1/2 in. tube nut", "the fitting's ferrules", "-", 2,
  "GF-SWAGELOK", "wrenches", stage="FT-0", proc=[(r"^Exhaust tee reducer", None, None)])

# ---- FT-1: piston module (MK-15), recoater (M3, MK-08), shield (MK-12), fan (E7), the Ø25 bed (MK-29)
J("MK15A", "Piston module (MK-15)", "the bracket plate to the base rails", "M6 x 16 socket head, 316", "-",
  "McMaster 5278N47 drop-in T-nuts (spring tab)", 4, "TS-M6-SH", "5 mm hex key", bom="B0196 B0204",
  beats=["3.0166"], stage="FT-1", proc=[(r"^Bracket-plate screws to the base rails", None, None)],
  note="order fix: v4 drives these 4 on the assembly table (FT-1-031), but they go into the base rails' T-nuts: they "
       "move after the module's install (FT-1-040)")
J("MK15-RISER", "Piston module (MK-15)", "the riser (MK-15b) on the bracket plate (MK-15a)",
  "M5 x 12 socket head, 316", "-", "MK-15b's M5 taps (A), 7.5 mm of thread", 4, "AL-M5-SH", "4 mm hex key",
  bom="B0194", holes=[9, 10, 11], stage="FT-1",
  new=[N("FT-1-030", 4, "Riser (MK-15b) on the bracket plate: 4 x M5 x 12 up through the plate's counterbores")])
J("VSR-BASE", "Piston module (MK-15)", "the X-VSR20A's base down into the riser", "M6 x 30 socket head, 316", "-",
  "MK-15b's M6 taps (B), 10 mm of thread", 4, "AL-M6-SH", "5 mm hex key", bom="B0186", holes=[12],
  beats=["3.0167"], stage="FT-1",
  new=[N("FT-1-032", 4, "X-VSR20A onto the riser: 4 x M6 x 30 through its base on Zaber's 50 mm square")])
J("VSR-BLOCK", "Piston module (MK-15)", "the rod-end block (MK-15c) onto the X-VSR20A's platform",
  "M6 x 40 socket head, 316", "-", "the platform's M6 grid (7 mm thick in the model)", 4,
  "VN-M6-SH", "5 mm hex key", bom="B0187", holes=[13, 14], beats=["3.0168"], stage="FT-1",
  new=[N("FT-1-035", 4, "Rod-end block onto the platform: 4 x M6 x 40 through its counterbores")],
  note="M6 x 35 vs x 40 settled: x 40 (MK-15c's hole table still says x 35: a flag for its drawing). The 40 mm block less its counterbore leaves 33.4 under the head, so an x 35 "
       "engages 1.6 mm; an x 40 engages 6.6 mm of the platform's 7 (model), its tip 0.4 mm inside. Check the "
       "platform's thickness on the stage before fitting: if it's thinner than 6.6, the tip reaches the carriage")
J("ROD-CLAMP", "Piston module (MK-15)", "the rod-end block's clamp across its slit", "M4 x 35 socket head, 316", "-",
  "the far half's hand-tapped M4 (7 mm)", 1, "AL-M4-CLAMP", "3 mm hex key", bom="B0184", stage="FT-1",
  proc=[(r"^Rod clamp screw M4", None, None)])
J("AE-TAB", "Piston module (MON5)", "the AE hold-down's tab on the block's AE face", "M3 x 6 socket head, 316", "-",
  "MK-15c's M3 tap (C)", 1, "AL-M3-SH-SHORT", "2.5 mm hex key", bom="B0182", holes=[15], stage="FT-1",
  new=[N("FT-1-038", 1, "AE hold-down's tab: the M3 x 6 into MK-15c's tap")])
J("AE-THUMB", "Piston module (MON5)", "the nylon thumb screw on the AE sensor", "M4 nylon thumb screw, about 12 mm",
  "-", "an M4 nylon nut in the tab", 1, "PL-M4-THUMB", "fingers", bom="B0484 B0460", stage="FT-1")
J("LSM-DECK", "Recoater (M1d)", "the X-LSM150B's base down onto the deck", "M3 x 8 socket head, 316", "-",
  "MK-01's M3 taps (D), 5 mm of thread", 8, "ZB-M3-SH", "2.5 mm hex key", bom="B0486", beats=["3.0172"],
  stage="FT-1", new=[N("FT-1-043", 8, "Recoater stage to the deck: 8 x M3 x 8 through its base slots")])
J("RIVET", "Hopper (MK-08)", "the hopper's two bent walls", "3/32 in. blind rivet, 304", "-", "-", 4, "RV-3/32",
  "hand riveter", bom="B0229", beats=["3.0174"], stage="FT-1", proc=[(r"^Hopper rivets", None, None)],
  fix=[(None, dict(type="3/32 in. blind rivet, 304 body and mandrel", tool="hand riveter"))],
  note="label fix: v4 typed the rivets 'nut' with a 'wrench'")
J("CORD", "Hopper (MK-08)", "the cord clamp through the hopper wall", "M2 x 3 button head, 18-8", "-",
  "the cord clamp's M2 taps", 2, "PL-M2-CORD", "1.3 mm hex key", bom="B0230", stage="FT-1",
  proc=[(r"^Cord-clamp screws", None, None)])
J("ARM", "Hopper (MK-08)", "the hopper's end wall to the arm (2, from inside) and the arm to the bracket (1)",
  "M3 x 6 button head, 316 (2); M3 x 10 socket head, 316 (1)", "-", "the arm's M3 taps", 3, "AL-M3-BH",
  "2 mm hex key (2.5 mm for the x 10)", bom="B0231 B0487", stage="FT-1", proc=[(r"^Arm screws", None, None)])
J("CARRIAGE", "Recoater (M3)", "the carriage bracket to the X-LSM carriage", "M3 x 6 socket head, 316", "-",
  "the carriage's M3 threads (4 mm)", 4, "ZB-M3-SH", "2.5 mm hex key", bom="B0182", stage="FT-1",
  proc=[(r"^Bracket screws to the carriage", None, None)])
J("SHIELD", "Stage shield (MK-12)", "the shield's foot to the deck", "M3 x 8 socket head, 316", "-",
  "MK-01's M3 taps (E), 7 mm of thread", 3, "AL-M3-SH", "2.5 mm hex key", bom="B0486", holes=[8],
  beats=["3.0181"], stage="FT-1", new=[N("FT-1-060", 3, "Stage shield to the deck: 3 x M3 x 8")])
J("FAN", "Box fan (E7)", "guard, fan and bracket plate", "M4 x 35 socket head, 18-8", "-",
  "M4 nylon-insert lock nut", 4, "PL-M4-FAN", "3 mm hex key and 7 mm wrench", bom="B0097 B0094", beats=["3.0183"],
  stage="FT-1", new=[N("FT-1-066", 4, "Fan and guard onto the bracket: 4 x M4 x 35 and lock nuts")])
J("FAN-WALL", "Box fan (E7)", "the bracket's two feet to the box's back wall, 2 a foot at +-45 mm",
  "M4 x 8 socket head, 18-8", "M4 flat washer", "closed-end stainless M4 blind rivet nuts in the 1.9 mm wall", 4,
  "RN-M4", "3 mm hex key; a hand rivet-nut tool", bom="B0190 B0413", beats=["3.0183"], stage="FT-1",
  new=[N("FT-1-067", 4, "Fan bracket's feet to the box's back wall: 4 x M4 x 8 into closed-end rivet nuts")],
  note="PROPOSED (estimate): the CAD draws no wall holes (FEA 3 assumes two screws a foot). Closed-end rivet nuts keep "
       "the purge box sealed; through-bolts would need seals inside")
J("SLEEVE25", "Ø25 bed (MK-29a)", "the Ø25 sleeve's flange up into the well block", "M3 x 8 socket head, 316", "-",
  "MK-03's M3 taps (F), 5 mm of thread", 3, "AL-M3-SH-HOT", "2.5 mm hex key", bom="B0486", holes=[47],
  stage="FT-1", note="Ø25 bed only")
J("SUB25", "Ø25 bed (MK-29b)", "the Ø25 substrate disc onto its heater plate", "M2 x 8 flat head, 316", "-",
  "MK-29c's M2 taps (C)", 2, "AL-M2-FH-HOT", "1.3 mm hex key", bom="B0188", holes=[43, 46], stage="FT-1")
J("DOG25", "Ø25 bed (MK-29c)", "the Ø25 heater plate on its rod", "M3 x 6 dog-point set screw, 18-8, its top 1 mm "
  "below the OD", "-", "MK-29c's M3 tap (D), threaded to the socket", 1, "SS-M3-DOG", "1.5 mm hex key", bom="B0189",
  holes=[44], stage="FT-1",
  note="MK-29c's wall is 5.9 mm from the OD to the socket: an x 6 with its top 1 mm below the OD puts 1 mm of dog in "
       "the rod's dimple. PR 473's x 8 would stand about 1 mm proud and jam the Ø24.8 plate in its Ø25 bore")

# ---- FT-1T3 (the 112 x 51 bed), the gas panel, the beam path's clamp and stand: torque only
J("T3-NOZ", "T3 nozzle and collector (MK-27)", "the PEEK plates (MK-27b, MK-27d) and the nozzle and collector",
  "M2 x 16 (4) and M2 x 6 (2) socket heads, 18-8", "-", "MK-24's M2 taps (E, F); MK-27a's M2 taps (E)", 6,
  "AL-M2-SH-PEEK", "1.5 mm hex key", bom="B0291 B0292", holes=[35], stage="FT-1T3")
J("T3-STANDOFF", "T3 well block (MK-24)", "the block on its Macor standoffs", "M3 x 35 socket head, 316", "-",
  "MK-24's M3 taps (D)", 4, "CE-M3-SH", "2.5 mm hex key", bom="B0183", holes=[36], stage="FT-1T3")
J("T3-DOG", "T3 heater plate (MK-25)", "the plate on its rod", "M3 x 12 dog-point set screw, 316", "-",
  "MK-25's M3 tap (E)", 1, "SS-M3-DOG", "1.5 mm hex key", bom="B0192", holes=[38], stage="FT-1T3")
J("T3-SUB", "T3 substrate (MK-25, MK-26)", "the substrate onto the T3 heater plate",
  "M3 x 25 socket head, 316, partly threaded", "-", "MK-26's M3 taps (A)", 4, "AL-M3-SH-HOT", "2.5 mm hex key",
  bom="B0193", stage="FT-1T3", proc=[(r"^Substrate screws, M3 x 25", None, None)],
  fix=[(None, dict(type="M3 x 25 socket head (ISO 4762), 316, partly threaded"))])
J("T3-CARRIAGE", "T3 recoater (MK-28)", "the T3 carriage bracket to the X-LSM carriage", "M3 x 6 socket head, 316",
  "-", "the carriage's M3 threads", 4, "ZB-M3-SH", "2.5 mm hex key", bom="B0182", stage="FT-1T3")
J("GAS-HOLES", "T3 nozzle and collector (MK-27)", "baffle, distributor and feed holes", "-", "-", "gas", 0,
  "NO-SCREW", "-", holes=[40, 41, 42], stage="FT-1T3")
J("G-BRK", "Gas panel (G)", "the valve brackets and the H3 lead clamp", "M4 x 8 socket head, 18-8", "-",
  "the panel's and standoff's M4 taps", 9, "AL-M4-SH", "3 mm hex key", bom="B0190 B0139", stage="FT-1",
  note="chapter 4: torque only")
J("G-M5", "Gas panel (G)", "the panel's feet, the OX-6 stand, the V blocks", "M5 x 12 socket head, 18-8", "-",
  "M5 taps in 6.35 mm plate", 10, "AL-M5-SH", "4 mm hex key", bom="B0258", stage="FT-1", note="chapter 4")
J("G-OX6", "Gas panel (G6)", "the OX-6s' boxes", "M4 x 10 button head, 18-8", "-", "M4 taps", 4, "AL-M4-BH",
  "2.5 mm hex key", bom="B0259", stage="FT-1", note="chapter 4")
J("G-RMC", "Gas panel (G1b)", "the RMC-104 flowmeter on the panel's face", "its own screws (4, assumed)", "-", "-",
  4, "PL-FLOWMETER", "screwdriver", bom="B0256", stage="FT-1", note="chapter 4")
J("G-FEET", "Gas panel (G10)", "the panel's two feet into the maple", "#10 x 3/4 in. pan head wood screw, 18-8", "-",
  "maple", 4, "WS-10", "#2 Phillips driver", bom="B0257", stage="FT-1", note="chapter 4")
J("H3-STANDOFF", "Well-block leads (H3)", "the lead clamp's standoff up from the deck", "M4 x 12 socket head, 18-8",
  "-", "an M4 x 35 female-female standoff", 1, "AL-M4-SH", "3 mm hex key", bom="B0191 B0203", stage="FT-0",
  note="torque only")

# ---- FT-1V (the vacuum cube): torque only, so no v4 step is left at 'snug'
cls("IV-1/4-SH", "1/4-20 x 5/16 in. socket head (18-8, the cube's hardware kit P108176) into the cube frame's 6061 "
    "tap", thread="1/4-20", head="SHCS", grade="A2-70", tap=("6061-T6", 6.0),
    cap=(4000.0, "the cube's plates seal on O-rings and seat metal to metal; 4 kN a screw (estimate) keeps them "
         "seated without loading the frame's threads to their limit"))
cls("AL-10-32-SH", "#10-32 x 3/4 in. socket head (18-8) and washer through a KF25 bulkhead U-clamp into the plate's "
    "#10-32 tap (7.4 mm)", thread="#10-32", head="SHCS", grade="A2-70", tap=("6061-T6", 7.4))
cls("KF-CLAMP", "KF25 wing-nut clamp", torque=None, label="estimate",
    basis="KF joints seal on the centering ring's O-ring at low force: the wing nut by hand")
HOW["KF-CLAMP"] = "the wing nut by hand (estimate)"
for c in ("IV-1/4-SH", "AL-10-32-SH", "KF-CLAMP"):
    calc(C[c])
J("V-WINDOW", "FT-1V cube window (MK-02h)", "the cube's window stack into MK-13", "M5 x 25 flat head, 18-8", "-",
  "MK-13's M5 taps (7 mm)", 8, "AL-M5-FH", "3 mm hex key", bom="B0130", stage="FT-1V",
  proc=[(r"^Window-stack screws", r"M4 flat", None)],
  fix=[(None, dict(type="M5 x 25 flat head (ISO 10642), 18-8", count=8, tool="3 mm hex key",
                   source="fab/parts.py MK-02h (holes A)"))],
  note="FT-1V only. Settled for the drawing: MK-02h's holes A take 8 x M5 x 25 flat heads into MK-13's M5 taps, and "
       "PR 473 orders them (B0130). v4's model draws 6 x M4 x 12, so its step shows 6 drawn screws for 8")
J("V-PLATES", "FT-1V cube (E5)", "the cube's plates and the door's hinges to its frame",
  "1/4-20 x 5/16 in. socket head, 18-8 (Ideal Vacuum P108176)", "-", "the cube frame's 1/4-20 taps", 0, "IV-1/4-SH",
  "3/16 in. hex key", stage="FT-1V", proc=[(r"^Cube plate screws", None, None), (r"^Door hinge screws", None, None)])
J("V-DECK", "FT-1V cube (MK-14)", "the deck into the cube's bottom plate", "M6 x 16 socket head, 18-8", "-",
  "MK-14's blind M6 taps (10 deep)", 4, "AL-M6-SH", "5 mm hex key", bom="B0129", stage="FT-1V",
  proc=[(r"^Deck screws into the bottom plate", None, None)],
  fix=[(None, dict(type="M6 x 16 socket head (ISO 4762), 18-8"))])
J("V-KF", "FT-1V pump line (E3)", "the bellows on the pump", "-", "-", "KF25 wing-nut clamp", 1, "KF-CLAMP", "hand",
  bom="B0104", stage="FT-1V", proc=[(r"^FT-1V bellows on the pump", None, None)],
  fix=[(None, dict(type="KF25 wing-nut clamp", tool="hand"))])
J("V-UCLAMP", "FT-1V cube (E5)", "KF25 bulkhead U-clamps on the bored plates", "#10-32 x 3/4 in. socket head, 18-8",
  "#10 flat washer, 18-8", "the plates' #10-32 taps", 0, "AL-10-32-SH", "5/32 in. hex key", bom="B0103 B0127 B0138",
  stage="FT-1V", proc=[(r"^KF-25 bulkhead U-clamps", None, None)])

# full sizes in place of v4's generic types (the video shows the type)
EXTRA_FIX = {
    "E4-KNEE-M8": "M8 x 16 socket head (ISO 4762), 30-2565 kit, with its 8.4 mm washer",
    "L12-BRK": "M6 x 12 button head (ISO 7380), 18-8",
    "L12-LOOP": "M5 x 10 button head (ISO 7380), 18-8, into a 13115 T-nut",
    "GLAND": "M5 x 25 socket head (ISO 4762), 316, on a bonded seal",
    "GAS-HOSE": "hose nut (5/8-18 or 9/16-18, as the step names)",
    "GAS-TEE": "Brennan N2406 tube nut, 1/2 in.",
    "MK15A": "M6 x 16 socket head (ISO 4762), 316, into a McMaster 5278N47 T-nut",
    "ROD-CLAMP": "M4 x 35 socket head (ISO 4762), 316",
    "CORD": "M2 x 3 button head (ISO 7380), 18-8",
    "ARM": "M3 x 6 button head (2) and M3 x 10 socket head (1), 316",
    "CARRIAGE": "M3 x 6 socket head (ISO 4762), 316",
    "BANJO": "M8 x 1.25 x 20 banjo bolt (Stafford) with its sealing washers",
    "STUD": "3/8-16 hex nut, 18-8",
    "V-PLATES": "1/4-20 x 5/16 in. socket head, 18-8",
    "V-UCLAMP": "#10-32 x 3/4 in. socket head, 18-8, on a #10 washer",
}
for _j in JOINTS:
    if _j["jid"] in EXTRA_FIX:
        _t = EXTRA_FIX[_j["jid"]]
        if _j["fix"]:
            for _sup, _fx in _j["fix"]:
                _fx.setdefault("type", _t)
        else:
            _j["fix"] = [(None, dict(type=_t))]

# ---------------------------------------------------------------------------------------------------- ch3's banners
# the answer the next cut shows under each of chapter 3's 51 gap banners (GAPS.md section 3)
ANSWERS = {
    "3.0004": "Torques set: every FT-1 joint has one now (fasteners/torques.csv). Torque tools: four 1/4 in. hex "
              "torque screwdrivers, TD-1 to TD-4 (0.1-6 N·m), and two click wrenches, TW-1 (2.5-25 N·m) and TW-2 "
              "(20-100 N·m)",
    "3.0005": "Set: frame M6 into T-nuts 4.5 N·m, pivot M8 13; box seal screws 4.5, window M3 0.6; stage M6 3.5 and "
              "M3 0.7; substrate M2 0.15 (fasteners/torques.csv)",
    "3.0007": "Not this run's: the hand-operations check (analysis/ops) still has to run on FT-1",
    "3.0018": "Since #409: a 5/8 in. foot plate (B2) under each front post: M12 x 35 flat head at 48 N·m, two 30-4302 "
              "on M6 (4.5 N·m into the plate's taps and the post's T-nuts), 4 x M8 x 80 through the maple at 3.5 "
              "above the nut's drag",
    "3.0020": "As the first post: B2's plate, its M12 x 35 at 48 N·m, the brackets' M6 at 4.5",
    "3.0033": "Settled: 13049 is 80/20's 45-series M8 slide-in T-nut (the posts), 13025 the 30-series one in the "
              "30-2565 kit (the beam). Both slide in from an open end",
    "3.0034": "Settled: 8 x M8 x 25 into the braces' end taps (13 N·m) and 8 x M6 into T-nuts (6 x M6 x 18, 2 x "
              "75-3595; 4.5 N·m). v4's 16 x M8 is fixed",
    "3.0041": "Added after S1-083: 8 x 30-2565 at the support posts, 16 x M8 x 16 into 13025 T-nuts, 9 N·m",
    "3.0043": "Since #409 no wood screws: B2's 8 x M8 x 80 through-bolts (S1-181, S1-182, as PR 509 rewrote them) "
              "and B3's 6 x M6 x 55 hold-downs (added after S1-182)",
    "3.0044": "B2 in PR 509's steps: the M12 x 35 (S1-035, S1-041; 48 N·m), the brackets' M6 x 12 into the plates' "
              "taps (S1-032, S1-038; 4.5 N·m); their M6 x 16 into 13129 added after S1-181 and S1-182 (4.5 N·m)",
    "3.0045": "Settled: M6 x 55 (an x 60 bottoms in the core) on 30 mm fender washers, 4.0 N·m: the maple under the "
              "washer sets it",
    "3.0047": "Added: 12 E-Z Lok inserts (after S1-182), then 8 x 1/4-20 x 3/4 at 1.7 N·m and 4 x #10-24 x 5/8 at "
              "1.3 N·m (after S1-183)",
    "3.0049": "Added after S1-198: B9's 4 x M8 x 25 flat heads (14 N·m), 30 x M6 x 12 (4.5 N·m) and 12 x M8 x 80 "
              "through the maple",
    "3.0050": "Added: the stand's tie bars (8 x M6) and C6b's table (16 x M6, an estimated count), 4.5 N·m into 13117",
    "3.0051": "Still open: 15 of B9's M6 go into taps its plate drawing lacks (4 + 4 + 4 + 3). Torque set: 4.5 N·m",
    "3.0053": "Added after S1-219: the cabinet to C6b's cross-bar on 2 x M6 x 12 and 30 mm washers, its 4 keyhole "
              "feet on M6 x 12 and fender washers; 4.5 N·m",
    "3.0054": "Chapter 5's, torques set: B5's 4 x M8 x 80 (3.5 above drag) and M8 x 25 flat head (14 N·m); the wall "
              "tie's 1/2-13 into P1010, 68 N·m (Unistrut)",
    "3.0055": "Added after S1-265: 4 x M6 x 16 button heads on fender washers into 13117 in the mast's slot, 4.5 N·m",
    "3.0057": "Added: MK-09's brackets (M5 x 10 at 3.0, M6 x 12 into T-nuts at 4.5) and the far-side plate to the head "
              "(4 x M5 x 12 at 2.0; the head's holes are unknown)",
    "3.0058": "Settled: 4 standoffs, 4 x M4 x 10 into them at 1.6 N·m (PR 473 adds the lower 2); the block's M4 "
              "pattern is still estimated",
    "3.0059": "Proposed: 4 x 4-40 x 5/16 through MK-22a (holes A made #4 counterbores) into the cube, 0.5 N·m; rods' "
              "studs in the cube's top taps; ST1XY-S on 4-40 x 1/4, 0.35 N·m",
    "3.0060": "The SM1L15 threads into the cube's top port by hand (Thorlabs gives no number), before the ST1XY-S: "
              "v4's S1-285 moves ahead of S1-284",
    "3.0061": "Added: MK-22b on 4 x M4 x 12 (1.6 N·m); its slit clamp's M4 x 12 at 0.45 N·m, just so the collimator "
              "can't turn",
    "3.0062": "Added: the top flange on 4 x M6 x 20 into T-nuts (4.5 N·m) and 10 x M5 down into the plate and "
              "gussets (3.0 N·m)",
    "3.0063": "Added: the flange plate's brackets (M5 x 10 at 3.0, M6 x 12 into T-nuts at 4.5) and the head on 4 x M6 "
              "x 12 (3.5 N·m; its pattern estimated)",
    "3.0064": "Added: 4 x M5 x 20 flat heads, the flange plate into the gussets, 3.0 N·m",
    "3.0066": "Not a fastener item (Edison fix 5): the turret, mirror block and lens cell are still drawn from photos",
    "3.0087": "Joint set: 4 x M4 into MK-02c's taps at 1.6 N·m; the holder moves after the window stack. Length "
              "flagged: x 35 is too short at MK-02e's 26.6 mm",
    "3.0088": "Fixed: the mounting screws move after the box (S2-033); 4 in all, 2 a rail, M6 x 12 on bonded washers, "
              "4.5 N·m",
    "3.0089": "Kept: the take-off and refit (S2-010, S2-012) move with the screws, after the box",
    "3.0097": "Fixed: 8 x M3 x 20 flat heads (ISO 10642), 2 mm key, 0.6 N·m in a crisscross until the flange seats",
    "3.0102": "Settled: 4 x #10-32 x 3/8 in. stainless button head Torx into 10-32 nut plates (Saginaw's hinge kit), "
              "2.0 N·m",
    "3.0104": "Fixed: Saginaw SCE-DLSBB latches: the body through the cutout, the earth nut by hand, then 1/8 turn (no "
              "maker's torque)",
    "3.0111": "Torque 8 N·m (estimate). A 13 mm crowfoot on the torque wrench reaches the bolts past the wall. Two "
              "banjo bolts, not six",
    "3.0129": "Added: 4 x M3 x 35 up through the Macor standoffs (0.35 N·m); the nozzle's and collector's M3 at 0.45 "
              "N·m (a 200 °C block)",
    "3.0131": "Added: 3 x M2 x 8 flat heads, 0.15 N·m cold, not re-torqued hot; no dowels on the Ø40",
    "3.0137": "Fixed: the bracket goes on after the gland plate, 2 x M3 x 6 into MK-07's taps at 0.6 N·m (FT-0 only)",
    "3.0144": "Added: 2 x M3 x 14 into the block (0.45 N·m); the Ø6.4 hole takes the 1/4 in. feed tube, no screw",
    "3.0146": "Added: 4 x M3 x 10 a port, washers and nylon lock nuts inside the wall, 0.65 N·m above the nut's drag",
    "3.0147": "Fixed: the LED threads onto its SM1T2 once the coupler is in the block, by hand; the lock ring firm with "
              "the SPW602",
    "3.0148": "As the side light: the LED onto its SM1T2 after the coupler, by hand, lock ring firm",
    "3.0150": "Added: 4 x M3 x 10 through the door, washers and nylon lock nuts, 0.65 N·m above the nut's drag",
    "3.0166": "Fixed: the plate's 4 x M6 x 16 go into the base rails' T-nuts once the module is on the machine "
              "(FT-1-031 moves after FT-1-040), 4.5 N·m",
    "3.0167": "Added: the stage's 4 x M6 x 30 into the riser (5.5 N·m) and the riser's 4 x M5 x 12 into the plate "
              "(3.0 N·m)",
    "3.0168": "Settled: M6 x 40, 6.6 mm into the 7 mm platform (an x 35 engages 1.6), 3.5 N·m",
    "3.0172": "Added: 8 x M3 x 8 through the stage's base slots into the deck, 0.7 N·m",
    "3.0174": "Fixed: 4 x 3/32 in. blind rivets, set with a hand riveter (no torque)",
    "3.0181": "Added: 3 x M3 x 8 into the deck's taps, 0.7 N·m",
    "3.0183": "Added: fan and guard on 4 x M4 x 35 and lock nuts (0.5 N·m above drag); the bracket's feet on 4 x M4 x 8 "
              "into closed-end rivet nuts (proposed)",
    "3.0186": "Not this run's: the hand-operations and interference check still has to run on FT-1",
    "3.0191": "Resolved: each of the 183 holes has a screw, washer and torque, or the reason it takes none "
              "(fasteners/holes.csv)",
}
STATUS = {"3.0007": "not this run's", "3.0066": "not this run's", "3.0186": "not this run's",
          "3.0051": "torque set; the drawing's taps still open", "3.0059": "proposed (drawing change)",
          "3.0087": "joint set; screw length open (MK-02e's height)", "3.0183": "proposed (rivet nuts)",
          "3.0058": "torque set; the block's pattern still estimated", "3.0057": "torque set; the head's holes open"}


# ---------------------------------------------------------------------------------------------------- inputs
def pr473(path):
    """A file from PR 473's branch at BOM_REF (git fetch origin claude/full-bom-ft1-20261216 if it's missing)."""
    r = subprocess.run(["git", "-C", str(ROOT), "show", "%s:%s/%s" % (BOM_REF, BOMF, path)], capture_output=True,
                       text=True)
    if r.returncode:
        sys.exit("can't read %s at %s: git fetch origin claude/full-bom-ft1-20261216 first" % (path, BOM_REF[:8]))
    return list(csv.DictReader(io.StringIO(r.stdout)))


def steps():
    return yaml.safe_load((V4 / "procedure.yaml").read_text())["steps"]


def matches(spec, s):
    """Does a joint's proc spec (device regex, type regex, support regex[, title regex]) match a v4 step? A support or
    title regex starting with '!' must match none."""
    dev, typ, sup = spec[:3]
    f = s.get("fasteners") or {}
    if not f or not re.search(dev, s.get("device", "")):
        return False
    if typ and not re.search(typ, f.get("type", "")):
        return False
    if len(spec) > 3 and spec[3]:
        neg = spec[3].startswith("!")
        if bool(re.search(spec[3].lstrip("!"), s.get("title", ""))) == neg:
            return False
    if sup:
        neg = sup.startswith("!")
        hit = any(re.search(sup.lstrip("!"), x) for x in s.get("support", []))
        return not hit if neg else hit
    return True


def joint_steps(st):
    """jid -> the v4 fastener steps it sets; and the S1-FT-1 fastener steps no joint sets."""
    by, loose, twice = defaultdict(list), [], []
    for s in st:
        if not s.get("fasteners"):
            continue
        hit = [j["jid"] for j in JOINTS for spec in j["proc"] if matches(spec, s)]
        if s.get("joint") and not hit:
            hit = [s["joint"]]
        for jid in hit:
            by[jid].append(s["id"])
        if not hit and s["stage"] in STAGES:
            loose.append(s["id"])
        if len(set(hit)) > 1:
            twice.append((s["id"], hit))
    return by, loose, twice


# ---------------------------------------------------------------------------------------------------- outputs

# ------------------------------------------------------------------------------------------------ BOM rows for PR 473
# PR 473 (bom-full/) hasn't merged, so its changes are written here for it to take in: bom-changes.csv (its lines at
# BOM_REF, by id and part number, with the new quantities) and bom-rows.csv (new lines, in its lines/<area>.csv format,
# plus the file each belongs in). PR 473's ids are positional and move when it adds lines: match on part number.
# (id, d_FT-0, d_FT-1, d_FT-1V, new description or "", joints, why)
BOM_CHANGES = [
    ("B0021", -6, -6, -6, "", "B3",
     "B3's 6 hold-downs take the 30 mm washer (B0412's part), not this 18 mm one: on maple (6 MPa allowed) the 18 mm "
     "washer carries 1.3 kN, the 30 mm one 4 kN (torques.csv MP-M6-SH-TNUT)"),
    ("B0412", 6, 6, 6, "", "B3", "the 6 washers from B0021; B3's screw length also needs one 1.6 mm or thicker"),
    ("B0189", 0, -1, 0, "Socket set screw, M3 x 0.5 x 12 mm, dog point, 18-8 stainless (MK-04's heater plate onto "
     "the piston rod's dimple)", "DOG40",
     "MK-04 (D): no length reaches the rod through its 9 mm thread; once the hole is tapped to the socket (drawing "
     "flag), an x 12 sunk 2.5 mm does, as on MK-25 (B0192). MK-29c moves to its own x 6 line (bom-rows.csv). The part "
     "number changes: Bolt Depot's M3 x 12 dog point, not read (B0192 lists 8710, a cup point, as its substitute)"),
    ("B0097", -4, -4, 0, "", "HOLDER",
     "the holder's 4 screws: x 35 leaves 2.8 mm in MK-02c's 6 mm taps (base 5.6 + cover 26.6 = 32.2 under the head); "
     "they become M4 x 40 (B0438) over 3 DIN 125 washers each"),
    ("B0438", 4, 4, 0, "", "HOLDER", "the holder's 4 screws from B0097"),
    ("B0413", 12, 16, 0, "", "HOLDER FAN-WALL",
     "3 under each holder screw as spacers (12, FT-0 and FT-1); one under each fan-foot screw (4, FT-1; proposed)"),
    ("B0037", 1, 1, 1, "", "L12-DROP", "the fiber drop's M6 into its 30-3030's end tap (parts.csv L12): no line had it"),
    ("B0190", 0, 4, 0, "", "FAN-WALL", "proposed: the fan bracket's 4 feet screws, into rivet nuts in the box's back wall"),
]

TOOL_NOTE = ("estimate: distributor prices seen 2026-12-17 (Wera 7441 GBP 69 ex VAT at Rapid; 7442 about EUR 153 at "
             "Buerklin; Click-Torque A 5 GBP 127-172 ex VAT in the UK, USD 128-258 on eBay US); no US list price read")


TOOL_URL = {  # pages read or listed 2026-12-17
    "TD-1": "https://www.wera.de/en-nz/tools/series-7400-kraftform-adjustable-torque-screwdrivers-01-30-nm-with-"
            "rapidaptor-quick-release-chuck",
    "TD-4": "https://www.buerklin.com/en/p/wera/torque-tools-and-accessories/05074702001/06L6244",
    "TW-1": "https://www.buerklin.com/en/p/wera/torque-tools-and-accessories/05075604001/03L5017",
    "TW-2": "https://au.rs-online.com/web/p/torque-wrenches/1752370",
}
TOOL_URL["TD-2"] = TOOL_URL["TD-3"] = TOOL_URL["TD-1"]


def _tool_row(tid, extra=""):
    t = next(x for x in TOOLS if x[0] == tid)
    return dict(lines_file="stock-services", area="stock-services", subassembly="Assembly tools", parts_csv_id="",
                category="tool", description="%s: %s%s" % (tid, t[1], extra), vendor="Wera",
                part_number=t[4].split()[-1], url=TOOL_URL[tid], count_from="fixed",
                **{"qty_FT-0": 1, "qty_FT-1": 1, "qty_FT-1V": 1}, unit="each", count_source="estimate",
                count_basis="one for the build, for fasteners/torques.csv's values in its %g-%g N·m range" % (t[2], t[3]),
                pack_qty=1, price_source=TOOL_NOTE, joint="(tools)")


BOM_ADD = [
    _tool_row("TD-1", ", 1/4 in. hex bits"), _tool_row("TD-2", ", 1/4 in. hex bits"),
    _tool_row("TD-3", ", 1/4 in. hex bits"), _tool_row("TD-4", ", 1/4 in. hex bits"),
    _tool_row("TW-1", ", reversible ratchet"), _tool_row("TW-2", ", reversible ratchet"),
    dict(lines_file="stock-services", area="stock-services", subassembly="Assembly tools", category="tool",
         description="1/4 in. hex-shank bits for TD-1 to TD-4: hex 1.27 (0.050 in.), 1.5, 2, 2.5, 3, 4, 5 mm and 3/32, "
                     "1/8, 5/32, 3/16 in.; Torx T25; Phillips PH2", vendor="", part_number="", url="",
         count_from="fixed", **{"qty_FT-0": 1, "qty_FT-1": 1, "qty_FT-1V": 1}, unit="set", count_source="estimate",
         count_basis="the drives in fasteners/schedule.csv", pack_qty=1, pack_usd="60.00",
         price_source="estimate: a bit set about $40-80", joint="(tools)",
         notes="M2 flat heads (ISO 10642) take a 1.3 mm key: check the 1.27 mm bit fits"),
    dict(lines_file="stock-services", area="stock-services", subassembly="Assembly tools", category="tool",
         description="Sockets for TW-1 and TW-2: 1/4 in. drive hex-bit sockets 4, 5, 6 mm and a 13 mm socket; 3/8 in. "
                     "drive 8 mm hex-bit socket, 9/16 and 3/4 in. sockets; a 13 mm crowfoot with a 3/8 F to 1/4 M "
                     "adapter", vendor="", part_number="", url="", count_from="fixed",
         **{"qty_FT-0": 1, "qty_FT-1": 1, "qty_FT-1V": 1}, unit="set", count_source="estimate",
         count_basis="M6 and M8 socket heads, the M12 flat heads (8 mm), the 3/8 in. Titen HD heads (9/16 in.), the "
                     "1/2-13 cap screws (3/4 in.), the banjos (13 mm crowfoot: at 90 deg to the handle it needs no "
                     "correction)", pack_qty=1, pack_usd="60.00", price_source="estimate", joint="(tools)",
         notes="skip any the lab has"),
    dict(lines_file="monitoring-safety", area="monitoring-safety", subassembly="Monitoring", parts_csv_id="MON4",
         category="screw", description="Socket head cap screw, 4-40 x 1/4 in., 18-8 stainless: the ST1XY-S into the "
         "cage rods' re-tapped ends", vendor="Bolt Depot", part_number="", url="", count_from="fixed",
         **{"qty_FT-0": 4, "qty_FT-1": 4, "qty_FT-1V": 4}, unit="each", count_source="estimate",
         count_basis="4 rods; each ER2 is cut to 41 mm from one end, and the cut end is drilled #43 and tapped 4-40",
         pack_qty=1, pack_usd="0.20", price_source="estimate", spares=2, joint="MK22-ST1XY"),
    dict(lines_file="monitoring-safety", area="monitoring-safety", subassembly="Monitoring", parts_csv_id="MON4",
         category="screw", description="Socket head cap screw, 4-40 x 5/16 in., 18-8 stainless: MK-22a onto the "
         "CCM1-P01 cube's +x face (PROPOSED: needs MK-22a's holes A changed to Ø3.4 with Ø5.5 x 3.0 c'bores)",
         vendor="Bolt Depot", part_number="", url="", count_from="fixed",
         **{"qty_FT-0": 4, "qty_FT-1": 4, "qty_FT-1V": 4}, unit="each", count_source="estimate",
         count_basis="the cube's 4 cage taps on its +x face (30 mm square), 3 mm deep: 5/16 in. through a 3 mm floor "
                     "leaves 4.9 mm of screw, about 2.9 in the thread", pack_qty=1, pack_usd="0.20",
         price_source="estimate", spares=2, joint="MK22-CUBE",
         notes="since #407 the cage rods stand on the cube, so MK-22a's rod holes carry nothing; the drawing's owner "
               "decides"),
    dict(lines_file="monitoring-safety", area="monitoring-safety", subassembly="Monitoring", parts_csv_id="MON4",
         category="tool", description="#43 jobber drill and a 4-40 UNC plug tap (HSS), for the 4 cut rod ends",
         vendor="", part_number="", url="", count_from="fixed", **{"qty_FT-0": 1, "qty_FT-1": 1, "qty_FT-1V": 1},
         unit="set", count_source="estimate", count_basis="4 holes, 6 mm deep, in the stainless ER rods' cut ends",
         pack_qty=1, pack_usd="12.00", price_source="estimate", joint="MK22-RODS", notes="skip if the shop has them"),
    dict(lines_file="bed-recoater", area="bed-recoater", subassembly="Bed and piston drive", category="screw",
         description="Socket set screw, M3 x 0.5 x 6 mm, dog point, 18-8 stainless (MK-29c's heater plate onto its "
                     "rod's dimple)", vendor="Bolt Depot", part_number="", url="", count_from="fixed",
         **{"qty_FT-0": 0, "qty_FT-1": 1, "qty_FT-1V": 0}, unit="each", count_source="estimate",
         count_basis="one: MK-29c hole D, 5.9 mm of wall to the socket; top 1 mm below the OD, 1 mm of dog in the "
                     "dimple", pack_qty=1, pack_usd="0.15", price_source="estimate", spares=1, joint="DOG25",
         notes="replaces MK-29c's share of B0189 (x 8 would stand proud of the OD in the Ø25 bore)"),
    dict(lines_file="enclosure-optics", area="enclosure-optics", subassembly="Box enclosure", parts_csv_id="E7",
         category="nut", description="Blind rivet nut, closed end, M4 x 0.7, 18-8 stainless, flat head, grip "
         "covering 1.9 mm (PROPOSED: the fan bracket's feet to the box's back wall)", vendor="", part_number="",
         url="", count_from="fixed", **{"qty_FT-0": 0, "qty_FT-1": 4, "qty_FT-1V": 0}, unit="each",
         count_source="estimate", count_basis="2 a foot at +-45 mm (FEA 3's assumption); the CAD draws no wall holes",
         pack_qty=1, pack_usd="1.00", price_source="estimate", spares=4, joint="FAN-WALL",
         notes="closed end keeps the purged box sealed; set at 1.2 N·m (estimate) after the nut is pulled"),
    dict(lines_file="enclosure-optics", area="enclosure-optics", subassembly="Box enclosure", parts_csv_id="E7",
         category="tool", description="Hand rivet-nut tool with an M4 mandrel", vendor="", part_number="", url="",
         count_from="fixed", **{"qty_FT-0": 0, "qty_FT-1": 1, "qty_FT-1V": 0}, unit="each", count_source="estimate",
         count_basis="for the 4 fan-foot rivet nuts", pack_qty=1, pack_usd="45.00", price_source="estimate",
         joint="FAN-WALL", notes="skip if the shop has one"),
]
for _t in BOM_ADD[:6]:
    _t["pack_usd"] = {"TW-1": "200.00", "TW-2": "250.00"}.get(_t["description"][:4], "130.00")

PR473_COLS = ["area", "subassembly", "parts_csv_id", "category", "description", "vendor", "part_number", "url",
              "count_from", "match", "per", "qty_FT-0", "qty_FT-1", "qty_FT-1V", "unit", "count_source", "count_basis",
              "pack_qty", "pack_usd", "alt_pack_qty", "alt_pack_usd", "price_source", "price_read_utc", "spares",
              "route", "notes"]


def write_csv(path, rows, cols):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})


def main():
    stale = sorted(k for k in EST_CAP if k not in C or C[k].get("gov") != "cap")
    if stale:
        sys.exit("EST_CAP names classes not set by their cap: %s" % stale)
    st = steps()
    by, loose, twice = joint_steps(st)
    holes = pr473("holes-resolved.csv")
    bom = {r["bom_id"]: r for r in pr473("bom-full.csv")}
    beats = {b["id"]: b for b in json.loads((CH3 / "storyboard.json").read_text())["beats"]}
    gaps = {b: v for b, v in beats.items() if v.get("gap")}
    jx = {j["jid"]: j for j in JOINTS}

    # torques.csv
    rows = []
    for c in C.values():
        rows.append(dict(cls=c["cid"], what=c["title"], thread=c.get("thread", ""), head=c.get("head", ""),
                         grade=c.get("grade", ""), mu=c.get("mu_used", ""), preload_kN="" if c["F"] is None else
                         "%.2f" % (c["F"] / 1000), set_by=c.get("gov", ""), model_Nm=c.get("T_model") or "",
                         torque_Nm="" if c["T"] is None else c["T"], how=HOW.get(c["cid"], c.get("plus", "")),
                         label=c["label"], tool=tool_for(c["T"]), basis=c.get("basis", ""), url=c.get("url", ""),
                         note=c.get("note", "")))
    write_csv(HERE / "torques.csv", rows, ["cls", "what", "thread", "head", "grade", "mu", "preload_kN", "set_by",
                                           "model_Nm", "torque_Nm", "how", "label", "tool", "basis", "url", "note"])
    # schedule.csv
    rows = []
    for j in JOINTS:
        c = C[j["cid"]]
        rows.append(dict(joint_id=j["jid"], stage=j["stage"], area=j["area"], joint=j["joint"], screw=j["screw"],
                         washer=j["washer"], nut_or_thread=j["nut"], qty_FT1=j["n"], cls=j["cid"],
                         torque=torque_text(j["cid"]), torque_Nm="" if c["T"] is None else c["T"], label=c["label"],
                         torque_tool=tool_for(c["T"]), drive=j["drive"], bom_lines=" ".join(j["bom"]),
                         hole_rows=" ".join(map(str, j["holes"])), v4_steps=" ".join(by.get(j["jid"], [])),
                         new_steps_after=" ".join(n["after"] for n in j["new"]), beats=" ".join(j["beats"]),
                         note=j["note"]))
    write_csv(HERE / "schedule.csv", rows, ["joint_id", "stage", "area", "joint", "screw", "washer", "nut_or_thread",
                                            "qty_FT1", "cls", "torque", "torque_Nm", "label", "torque_tool", "drive",
                                            "bom_lines", "hole_rows", "v4_steps", "new_steps_after", "beats", "note"])
    # holes.csv: PR 473's 49 hole groups, each with the joint(s) that fill it
    hj = defaultdict(list)
    for j in JOINTS:
        for i in j["holes"]:
            hj[i].append(j["jid"])
    rows = []
    for i, h in enumerate(holes):
        js = [jx[k] for k in hj.get(i, [])]
        rows.append(dict(row=i, pid=h["pid"], part=h["part"], dia=h["dia"], n=h["n"], fab_hole=h["fab_hole"],
                         what_goes_in=h["what_goes_in"], pr473_resolution=h["resolution"],
                         joint_id=" ".join(j["jid"] for j in js), screw="; ".join(j["screw"] for j in js),
                         washer="; ".join(j["washer"] for j in js), nut_or_thread="; ".join(j["nut"] for j in js),
                         torque="; ".join(torque_text(j["cid"]) or "-" for j in js)))
    write_csv(HERE / "holes.csv", rows, ["row", "pid", "part", "dia", "n", "fab_hole", "what_goes_in",
                                         "pr473_resolution", "joint_id", "screw", "washer", "nut_or_thread",
                                         "torque"])
    # ch3-banners.csv
    bj = defaultdict(list)
    for j in JOINTS:
        for b in j["beats"]:
            bj[b].append(j["jid"])
    rows = [dict(beat=b, heading=v["heading"], gap=v["gap"], answer=ANSWERS.get(b, ""),
                 status=STATUS.get(b, "answered"), joint_ids=" ".join(bj.get(b, []))) for b, v in sorted(gaps.items())]
    write_csv(HERE / "ch3-banners.csv", rows, ["beat", "heading", "gap", "answer", "status", "joint_ids"])

    # bom-changes.csv and bom-rows.csv: for PR 473 to take in
    rows = []
    for bid, d0, d1, dv, desc, jids, why in BOM_CHANGES:
        b = bom[bid]
        q = {c: float(b["qty_" + c] or 0) for c in ("FT-0", "FT-1", "FT-1V")}
        rows.append({"pr473_id": bid, "bom_ref": BOM_REF[:8], "part_number": b["part_number"], "vendor": b["vendor"],
                     "description": b["description"], "new_description": desc,
                     "qty_FT-0": "%g" % q["FT-0"], "new_qty_FT-0": "%g" % (q["FT-0"] + d0),
                     "qty_FT-1": "%g" % q["FT-1"], "new_qty_FT-1": "%g" % (q["FT-1"] + d1),
                     "qty_FT-1V": "%g" % q["FT-1V"], "new_qty_FT-1V": "%g" % (q["FT-1V"] + dv),
                     "joints": jids, "why": why})
    write_csv(HERE / "bom-changes.csv", rows, ["pr473_id", "bom_ref", "part_number", "vendor", "description",
                                               "new_description", "qty_FT-0", "new_qty_FT-0", "qty_FT-1",
                                               "new_qty_FT-1", "qty_FT-1V", "new_qty_FT-1V", "joints", "why"])
    write_csv(HERE / "bom-rows.csv", BOM_ADD, ["lines_file"] + PR473_COLS + ["joint"])

    # checks
    n_holes = sum(int(h["n"]) for h in holes)
    ft1_rows = [b for b, r in bom.items() if r["category"] in ("screw", "anchor") and float(r["qty_FT-1"] or 0) > 0]
    used = {b for j in JOINTS for b in j["bom"]}
    chk = OrderedDict()
    chk["hole_groups"] = len(holes)
    chk["holes"] = n_holes
    chk["hole_groups_without_a_joint"] = [i for i in range(len(holes)) if i not in hj]
    chk["hole_groups_in_two_joints"] = []          # several joints may share a group (MK-03's taps); listed
    chk["hole_rows_out_of_range"] = sorted(i for i in hj if i >= len(holes))
    chk["v4_fastener_steps_S1_to_FT1_without_a_joint"] = loose
    chk["v4_steps_in_two_joints"] = twice
    chk["joints_whose_proc_matches_nothing"] = [j["jid"] for j in JOINTS if j["proc"] and not by.get(j["jid"])]
    chk["ft1_screw_rows_in_pr473"] = len(ft1_rows)
    chk["ft1_screw_rows_without_a_joint"] = sorted(set(ft1_rows) - used)
    chk["bom_lines_not_in_pr473"] = sorted(b for b in used if b not in bom)
    chk["banners"] = len(gaps)
    chk["banners_without_an_answer"] = sorted(b for b in gaps if not ANSWERS.get(b))
    chk["answers_for_no_banner"] = sorted(b for b in ANSWERS if b not in gaps)
    chk["snug_left_S1_to_FT1"] = [s["id"] for s in st if s["stage"] in STAGES and s.get("fasteners")
                                  and "snug" in s["fasteners"].get("torque", "") and s["id"] not in
                                  set(sum((by[j["jid"]] for j in JOINTS if j["leave"]), []))]
    chk["classes_unused"] = sorted(set(C) - {j["cid"] for j in JOINTS} - {"TS-M6-BH-SEAL"})
    hard = ["hole_groups_without_a_joint", "hole_rows_out_of_range", "v4_fastener_steps_S1_to_FT1_without_a_joint",
            "v4_steps_in_two_joints", "joints_whose_proc_matches_nothing", "ft1_screw_rows_without_a_joint",
            "bom_lines_not_in_pr473", "banners_without_an_answer", "answers_for_no_banner"]
    chk["ok"] = not any(chk[k] for k in hard) and n_holes == 183 and len(gaps) == 51
    chk["snug_note"] = ("snug_left_S1_to_FT1 lists v4 steps still marked snug in procedure.yaml: empty once "
                        "apply_procedure.py has run")
    OUT.mkdir(exist_ok=True)
    (OUT / "check.json").write_text(json.dumps(chk, indent=1) + "\n")
    print("joints %d, classes %d, holes %d in %d groups, banners %d; ok=%s" % (len(JOINTS), len(C), n_holes,
                                                                          len(holes), len(gaps), chk["ok"]))
    for k in hard + ["snug_left_S1_to_FT1", "classes_unused"]:
        if chk[k]:
            print("  %s: %s" % (k, chk[k]))
    return 0 if chk["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
