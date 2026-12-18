"""Chapter 5 of the every-step video (issue 476), v2: Installation in CB 154.

v2 (2026-12-18, V2.md) updates v1's builder for the design as it now stands:
- the bench: the one already in CB 154 if it passes PR 562's eight checks, with a 141 x 117 mm opening cut for the
  BYU screw drive; the bought bench (B1, $769) only if it fails; the floor, not a fixed 60 Hz, sets the frame's target;
- PR 500's answers to v1's gaps: the bench's assembly, torques and level tolerance, B7's drilling data, the lift plan
  for the 50 kg laser, the laser's 208 V circuit A on a 20 A two-pole breaker (Facilities' Dec 17 walkthrough), the
  cord and plug, inrush, leakage and fault current, and the chiller's hookup and commissioning;
- the TEYU CW-6000DN chiller on its own circuit C in place of the building chilled-water loop (now later);
- one argon cylinder, the third in CB 154's booth, once-through (the recirculating loop is later): PRs 562, 517, 506;
- PR 561's assumptions audit (ranked risks on the cylinder rule, the chiller's pressure and circuit, the room O2),
  and PR 505's lockout procedure (the disconnect as the laser's lockout point; the O2 monitor's power).

Every number on screen is read here from its file: the base's (desktop-lpbf/fast-track/...) or an open PR's at the
head pinned in es.OPEN_PRS (es.pr_file). Numbers that live only in prose are pulled out of the Markdown with a regular
expression, so the build fails if the file stops saying them. A beat that rests on an open PR lists it in "prs".

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch5/make_assets.py         # the charts in assets/
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch5/build_storyboard.py    # storyboard.json
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[2]                                   # desktop-lpbf/fast-track
REL = "desktop-lpbf/fast-track"
A = f"{REL}/video/every-step/ch5/assets"
sys.path.insert(0, str(HERE.parent))
import es  # noqa: E402

B562 = "desktop-lpbf/fast-track/build-modules/"
I500 = "desktop-lpbf/fast-track/install/"


def prf(pr, rel):
    return es.pr_file(pr, rel)


def rx(text, pat, grp=1):
    """A group of a regex in a file's text; fails loudly if the file no longer says it."""
    m = re.search(pat, text, re.S)
    assert m, f"not found: {pat}"
    return m.group(grp)


def num(text, pat, grp=1):
    return float(rx(text, pat, grp).replace(",", ""))


# ------------------------------------------------------------------------------------------------ the sources
PARTS = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}
P562 = {r["id"]: r for r in csv.DictReader(open(prf(562, "desktop-lpbf/fast-track/parts.csv")))}
ADDS = {r["add_id"]: r for r in csv.DictReader(open(FT / "budget-35k/adds.csv"))}
ADDS500 = {r["add_id"]: r for r in csv.DictReader(open(prf(500, "desktop-lpbf/fast-track/budget-35k/adds.csv")))}
ADDS562 = {r["add_id"]: r for r in csv.DictReader(open(prf(562, "desktop-lpbf/fast-track/budget-35k/adds.csv")))}
STAB = json.load(open(FT / "analysis/out/fea/stability.json"))
SIZE = json.load(open(FT / "cooling/out/sizing.json"))
COOL = (FT / "cooling/README.md").read_text()
BUDGET = (FT / "budget-35k/README.md").read_text()
README = (FT / "README.md").read_text()
FAC = (FT / "day0/cb154-facility.md").read_text()
FIT = json.loads(prf(562, B562 + "cad/out/fit.json").read_text())
MOD = json.loads(prf(562, B562 + "out/modules.json").read_text())
R562 = prf(562, B562 + "README.md").read_text()
I5 = prf(500, I500 + "README.md").read_text()
POWER_MD = prf(500, I500 + "power.md").read_text()
PJ = json.loads(prf(500, I500 + "out/power.json").read_text())
CHW = prf(500, I500 + "chilled-water.md").read_text()
CHJ = json.loads(prf(500, I500 + "out/chiller.json").read_text())
LIFT = prf(500, I500 + "laser-lift.md").read_text()
BASM = prf(500, I500 + "bench-assembly.md").read_text()
MAST5 = json.loads(prf(500, "desktop-lpbf/fast-track/analysis/out/fea/struct-mast.json").read_text())
PB5 = {r["circuit"].split(":")[0]: r for r in csv.DictReader(open(prf(500, "desktop-lpbf/fast-track/control/power-budget.csv")))
       if r["circuit"].endswith("TOTAL")}
AUDR = prf(561, "desktop-lpbf/fast-track/assumptions-audit/README.md").read_text()
AUD = {r["id"]: r for r in csv.DictReader(open(prf(561, "desktop-lpbf/fast-track/assumptions-audit/assumptions.csv")))}
GAS506 = prf(506, "desktop-lpbf/fast-track/wiring/GAS.md").read_text()
GASMON = prf(517, "desktop-lpbf/fast-track/gas-monitoring/README.md").read_text()
SUPPLY = prf(517, "desktop-lpbf/fast-track/supply/README.md").read_text()
LOTO = prf(505, "desktop-lpbf/fast-track/procedures/06f-lockout-tagout.md").read_text()


def money(lo, hi=None, nd=0):
    """$769, or $110–180 (as parts.csv's unit_low and unit_high)."""
    lo = float(lo)
    hi = lo if hi is None else float(hi)
    f = (lambda x: f"{x:,.{nd}f}")
    return f"${f(lo)}" if abs(hi - lo) < 0.005 else f"${f(lo)}–{f(hi)}"


def part_cost(pid, nd=0, src=PARTS):
    r = src[pid]
    return money(r["unit_low"], r["unit_high"], nd)


def margin(item_start, check_start):
    for r in STAB["rows"]:
        if r["item"].startswith(item_start) and r["check"].startswith(check_start):
            return r
    raise KeyError((item_start, check_start))


def m(item_start, check_start):
    r = margin(item_start, check_start)
    return f"{r['margin']:.2f} ({r['verdict']})"


ASSY = STAB["extra"]["assembly"]
ITEMS = STAB["extra"]["items"]


def item_kg(start):
    for k, v in ITEMS.items():
        if k.startswith(start):
            return v["kg"]
    raise KeyError(start)


def mast_first(run):
    return MAST5["runs"][run]["freqs_hz"][0]


# ---- numbers pulled once, used in several beats
OPEN_W, OPEN_D = FIT["bench"]["fitted_opening"]["size_mm"]
MOTOR_MM = max(r["depth_below_bench_top"] for r in FIT["bench"]["below_bench_top"])
FRAME_CLR = FIT["bench"]["frame_clearance_below_top"]
RISER = FIT["bench"]["riser_needed_for_no_cut_mm"]
CLEAR_BELOW = num(R562, r"with about (\d+) mm clear below")
B0004 = num(R562, r"If the bench fails 1-5, buy B0004 \(\$(\d+)\)")
A44 = ADDS562["A44"]
BENCH_ROWS = {r["f_n"]: r for r in MOD["bench"]}
CA = PJ["circuit_a"]
MAINS = PJ["mains"]
FAC_COST = rx(POWER_MD, r"for about (\$[\d,]+) and a day of work")
LBL_LO = CA["laser"]["label_v"][0]
DROPS = {(r["branch_ft"], r["branch_awg"]): r for r in CA["voltage"]["drops"]}
P6 = CHJ["pumps"]["0.6 kW, 4 bar, 75 L/min"]
P37 = CHJ["pumps"]["0.37 kW, 2.7 bar, 75 L/min"]
GAUGE = CHJ["inputs"]["gauge_set_bar"]
BR = CHJ["inputs"]["branches_lpm"]
HEAD = CHJ["head_lpm_at_2.3_bar"]
FILL = CHJ["timed_fill"]
CHIL_KW = num(COOL, r"TEYU CW-6000DN\]\([^)]*\) \| ([\d.]+) kW")
CHIL_A = rx(COOL, r"\| ([\d.]+–[\d.]+ A), 110 V: a dedicated 20 A circuit")
ROOM_KW = rx(COOL, r"\*\*([\d.–]+) kW\*\*, [\d.–]+ kW at peak")
LOOP_KW = rx(COOL, r"\*\*([\d.]+) kW\*\* \(the pump\)")
A06, A21 = ADDS["A06"], ADDS["A21"]
LOOP_LATER = num(BUDGET, r"\| L10w \| \d+ \| \$([\d,]+) \|")
RWL = num(LIFT, r"Recommended weight limit per person\*\* \| \| \*\*([\d.]+) kg")
LI = num(LIFT, r"\*\*Lifting index\*\*, 25 kg each \| \| \*\*([\d.]+)\*\*")
CART = rx(LIFT, r"lists at about (\$\d+)")
PUSH = num(LIFT, r"That takes about (\d+) N")
LVL = rx(BASM, r"level within ([\d.]+) mm/m along and across")
TWIST = rx(BASM, r"corners in one plane within ([\d.]+) mm")
FLAT = rx(BASM, r"flat within ([\d.]+) mm under the machine")
REG = rx(GAS506, r"Set to (\d+) psig and \*\*locked\*\*")
RELIEF = rx(GAS506, r"A \*\*(\d+) psig line relief\*\*")
CAP_SLPM = rx(GAS506, r"([\d.]+) std L/min of argon at 30 psig in Provo, which is ([\d.]+) L/min in the box")
CAP_BOX = rx(GAS506, r"([\d.]+) std L/min of argon at 30 psig in Provo, which is ([\d.]+) L/min in the box", 2)
OX6 = rx(R562, r"The OX-6\s+\(S4, (\$[\d.,]+)\)")
EHS23 = AUD["EHS-23"]["value"]
BOOTH1 = float(re.findall(r"([\d.]+) \(", EHS23)[0])
GAS32 = AUD["GAS-32"]["value"].split(" ")[0]
O2H = AUD["GAS-29"]["value"]
BUILDS = {(b["module"], b["bars"], b["stage"]): b for b in MOD["builds"]}


# ------------------------------------------------------------------------------------------------ helpers
def F(k, v, tag=None):
    d = {"k": k, "v": v}
    if tag:
        d["tag"] = tag
    return d


def L(text, value="", tag=None):
    d = {"text": text}
    if value:
        d["value"] = value
    if tag:
        d["tag"] = tag
    return d


def img(path, caption="", full=False):
    v = {"type": "image", "path": path}
    if caption:
        v["caption"] = caption
    if full:
        v["full"] = True
    return v


def a(name, caption="", full=False):
    return img(f"{A}/{name}", caption, full)


def lst(title, rows, full=False):
    v = {"type": "list", "title": title, "rows": rows}
    if full:
        v["full"] = True
    return v


def tbl(title, cols, rows, tags=None, full=False):
    v = {"type": "table", "title": title, "cols": cols, "rows": rows}
    if tags:
        v["tags"] = tags
    if full:
        v["full"] = True
    return v


def title(text, sub=""):
    return {"type": "title", "text": text, "sub": sub}


BEATS = []


def beat(section, heading, say, visual, facts=(), gap="", min_s=None, prs=()):
    b = {"id": f"5.{len(BEATS) + 1:04d}", "section": section, "heading": heading, "say": " ".join(say.split()),
         "visual": visual, "facts": list(facts), "gap": gap}
    if prs:
        b["prs"] = sorted(set(prs))
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)


# ================================================================================================ the beats
# --- opening ------------------------------------------------------------------------------------------------
S0 = "Opening"
beat(S0, "Installation in CB 154",
     "Chapter five: installation in CB 154. It ties FT-1 to the room and the building: the bench, the laser's lift, "
     "the circuits, the chiller and the argon cylinder. Anything still open with Facilities, EHS or the LSO shows "
     "as a red gap.",
     title("5 · Installation in CB 154",
           "The bench and its opening, anchoring, the lift, the 208 V circuit, the chiller, the cylinder. Every open "
           "question is shown as a gap."), min_s=8)

beat(S0, "What changed since v1",
     "Since the first version, almost every installation step changed. The bench is the room's own, if it passes, with an opening "
     "cut for the build drive. A chiller replaces the building water loop. The laser gets a 208 volt circuit that "
     "Facilities is adding, and FT-1 has one argon cylinder.",
     tbl("Installation, v1 against v2", ["", "v1 (Dec 13)", "v2 (now)"],
         [["Bench", "buy Global's 72 × 36 in. bench", "CB 154's own, if it passes 8 checks"],
          ["Bench top", "through-bolts only", f"+ a {OPEN_W:.0f} × {OPEN_D:.0f} mm opening for the drive"],
          ["Frame target", "60 Hz head-to-bed", "set by the floor: 25–40 Hz"],
          ["Laser circuit", "208/240 V, 15 A, requested", "208 V, 20 A two-pole, Facilities adding it"],
          ["Cooling", "building chilled-water loop", "TEYU CW-6000DN chiller; the loop later"],
          ["Argon", "two cylinders on a stand", "one cylinder, the booth's third spot"],
          ["Laser lift", "not planned", "a lift cart and three people"],
          ["Anchors, torques, level", "gaps", "answered (PR 500)"]],
         ["source"] * 8), min_s=11, prs=[562, 500, 517])

# PR 562's dates; PR 500's walkthrough; the budget's chiller line
beat(S0, "When these steps happen",
     "The order matters more than the dates. The bench and floor checks come first, because they decide the bench. "
     "Facilities expects the laser's circuit before the end of the year. The chiller and the room's oxygen monitor "
     "must be in before the laser first emits and the first cylinder arrives.",
     tbl("The installation's order (dates: PR 562's schedule and estimates)", ["Step", "When"],
         [["Bench and floor checks (PR 562 §D)", "now"],
          ["Facilities' walkthrough of CB 154", "Dec 17 (done)"],
          ["Circuits A (208 V) and C (the chiller)", "before the year's end (Facilities)"],
          ["BYU's shops closed", "Dec 18 – Jan 5"],
          ["Bench placed, opening cut, leveled, anchored", "before S1's first bolt"],
          ["Laser onto the bench, chocked", "S1"],
          ["Chiller hooked up and commissioned", "before the laser emits (S2)"],
          ["Room O₂ monitor mounted; then the cylinder", "before the first argon"],
          ["First tracks, shallow Ø40", "about Jan 14"]],
         ["source", "source", "estimate", "source", "estimate", "estimate", "estimate", "source", "estimate"]),
     min_s=10, prs=[562, 500])

beat(S0, "CB 154 as the design assumes it",
     "In plan: the laser at the bench's left end, the machine in the middle over the drive's opening, the cabinet "
     "on the right. The chiller stands on the floor, but where is not set yet, and neither is the wall behind the "
     "bench.",
     a("plan-v2.png"),
     [F("Room", "about 25.8 × 31.4 ft", "source"),
      F("Enclosure air", rx(FAC, r"supplies ([\d–]+ CFM)") + ", MERV 13", "source"),
      F("Bench top", "72 × 36 in., at 36 in.", "source"),
      F("Wall gap", "146 mm (assumed)", "estimate"),
      F("Opening", f"{OPEN_W:.0f} × {OPEN_D:.0f} mm, under the bed", "model"),
      F("Chiller's place", "not set", "gap")],
     "Not measured: the wall behind the bench, and where the chiller and the cylinder stand", prs=[562])

# --- the requests ---------------------------------------------------------------------------------------------
S1 = "Before it comes in"
beat(S1, "Facilities walked CB 154 on Dec 17",
     f"Facilities walked the room with the lab on December 17. A new 208 volt single-phase circuit is feasible "
     f"before the end of the year, through an existing conduit, for about {FAC_COST} and a day of work. 240 volts "
     f"would need a transformer, so 208 is the design voltage.",
     lst("Facilities' walkthrough (PR 500, power.md §2a)",
         [L("A new 208 V single-phase circuit: feasible", "before the year's end", "source"),
          L("It runs inside the enclosure, in an existing conduit"),
          L("Cost and time (Facilities' estimate)", f"about {FAC_COST}, a day", "estimate"),
          L("Outside the $35,000 hardware cap", "Facilities' work", "source"),
          L("220 or 240 V would need a transformer: 208 V it is"),
          L("Facilities picks the receptacle", "L6-20R suggested", "source"),
          L("The room's 208 V twist-lock: in the sink's backsplash")]),
     [F("Who", "Facilities, with the lab", "source"),
      F("When", "2026-12-17", "source"),
      F("Laser label", "1/N/PE 200–240 V, 10 A", "source"),
      F("Design voltage", "208 V", "source")], min_s=8, prs=[500])

beat(S1, "One work order, three things",
     "The request went on one work order: the laser's circuit on a 20 amp two-pole breaker, a lockable disconnect "
     "near the machine, and a dedicated 120 volt, 20 amp circuit for the chiller. This one-line shows every circuit "
     "and what it feeds.",
     a("pr500-one-line.png", "PR 500's power one-line (control/diagrams): circuits A, B, C, D and F (later)", full=True),
     prs=[500])

beat(S1, "The industrial hygienist's cylinder rule",
     "The College's industrial hygienist allows at most two argon cylinders in the booth, not manifolded, without "
     "asking first. The atomizer has two, so FT-1's is a third. Ask in writing, and mount the room's oxygen monitor "
     "before FT-1's cylinder comes in.",
     lst("Cylinders in CB 154 (PR 562 §C; PR 561 risk 1)",
         [L("The rule (Oct 8 email)", "≤ 2 cylinders, not manifolded", "source"),
          L("No dewar; no O₂ detection needed under that rule"),
          L("The atomizer's cylinders in the booth", "2", "source"),
          L("FT-1's one cylinder (B0247, qty 1 of 2)", "the third", "source"),
          L("Ask: a third cylinder, not manifolded, with an OX-6"),
          L("A fourth, on a header (T3, 3 bars)", "later", "source"),
          L("If EHS says no: no FT-1 argon until one leaves", "", "")]),
     [F("Status", "pending EHS, not answered", "gap"),
      F("Room O₂ monitor", f"OX-6 (S4), {OX6}, now", "source"),
      F("Asked by", "Sterling, Dec 17", "source")],
     "Open with EHS: a third argon cylinder in the booth", min_s=9, prs=[562, 561, 517])

beat(S1, "What the LSO has asked for",
     "The LSO's email of December 16 asked for an emission light, signs, written alignment and maintenance "
     "procedures, training records, and lockout. PR 505 drafts them. Whether the closed machine counts as Class 1 "
     "is not ruled yet.",
     lst("The LSO's asks, Dec 16 (PR 561's audit; PR 505)",
         [L("An emission light", "the panel lamp", "source"),
          L("Signs", "S10, at the strip doors", "source"),
          L("Written alignment and maintenance procedures", "P-06b, P-06d", "source"),
          L("Alignment training and records", "P-06c", "source"),
          L("Lockout and tagout", "P-06f", "source"),
          L("Class 1 in operation", "not ruled", "gap"),
          L("Interlocks as drawn", "PL c, not PL d (PR 500)", "model")]),
     [F("Laser", "IPG YLR-400-SM-EOS, 400 W, 1070 nm", "source"),
      F("LSO review", "5 working days (PR 505); risk if > 3 weeks", "estimate"),
      F("Drafts", "PR 505, not approved", "source")],
     "Open with the LSO: Class 1 in operation, and PL c with a daily proof test", min_s=8, prs=[561, 505, 500])

beat(S1, "Measure the room before anything is cut",
     "Before anything is cut or drilled, measure the room: the wall behind the bench, the slab and what is buried "
     "in it, the chiller's spot, the booth's third cylinder spot, and the room's temperature and humidity.",
     lst("Measure on site (PR 500 §'Still open'; PR 562 §D; PR 561 day 0)",
         [L("The wall behind the bench", "146 mm assumed", "estimate"),
          L("The slab: thickness, grade, post-tension, buried lines", "", ""),
          L("Is CB 154 at grade? (anchor margin 3.15 or 1.04)", "not checked", "gap"),
          L("Where the chiller goes: floor space, airflow", "not set", "gap"),
          L("The booth's third spot: a restraint at two heights?", "not checked", "gap"),
          L("Where circuit A's receptacle and disconnect land", "Facilities", "gap"),
          L("Room temperature and humidity at the bench", "a $15 hygrometer", "estimate"),
          L("Floor vibration where the bench stands", "a phone, 60 s", "estimate")]),
     gap="Not measured: the slab, the wall, the chiller's spot, the booth's third spot", min_s=9,
     prs=[500, 562, 561])

# --- the bench --------------------------------------------------------------------------------------------------
S2 = "The bench and its opening"
beat(S2, "Which bench: CB 154's own, if it passes",
     f"FT-1 goes on the bench already in CB 154 if it passes eight checks. It must be free, big enough, stiff to a "
     f"knock, and able to take the drive's opening. If it fails the first five, buy the 72 by 36 inch bench, "
     f"${B0004:.0f}.",
     tbl("PR 562's checks on the CB 154 bench (§D; a phone and a tape, about 20 min)", ["#", "Check", "Pass if"],
         [["1", "Is it free?", "not the atomizer's (the inventory found it in use)"],
          ["2", "Top: material and thickness", "noted"],
          ["3", "Size", "at least 60 × 30 in."],
          ["4", "Frame and legs", "braced, leveling feet; anchored?"],
          ["5", "Knock test (a phone's spectrum)", "first peak ≥ 15 Hz, rings < 0.5 s, no racking"],
          ["6", "The floor, 60 s", "largest 20–60 Hz peak < 0.01 m/s²"],
          ["7", "Room under the bed", f"{OPEN_W:.0f} × {OPEN_D:.0f} mm opening, {CLEAR_BELOW:.0f} mm clear below"],
          ["8", "The cylinder spot", "a restraint at two heights"]],
         ["source"] * 8),
     [F("CB 154's bench", "already in the lab: $0", "source"),
      F("If 1–5 fail", f"buy B0004, ${B0004:.0f}", "source"),
      F("If 6 fails", "the frame, not the bench", "source"),
      F("Checks done", "not yet", "gap")],
     "Not done yet: the eight checks on CB 154's bench", min_s=10, prs=[562])

beat(S2, "The floor sets the frame's target",
     "The old 60 hertz minimum is gone. What matters is how much the floor shakes at the frame's mode. A frame at "
     "33.7 hertz, as drawn on this bench, is fine on a floor up to about 80 microns a second.",
     a("floor.png"),
     [F("Spot budget", "8–11 µm, 10 % of the spot", "model"),
      F("25 Hz frame", f"floor ≤ {BENCH_ROWS[25.0]['floor_max_um_s']} µm/s", "model"),
      F("33.7 Hz (as drawn)", f"floor ≤ {BENCH_ROWS[33.7]['floor_max_um_s']} µm/s", "model"),
      F("40 Hz frame", f"floor ≤ {BENCH_ROWS[40.0]['floor_max_um_s']} µm/s", "model"),
      F("The floor", "not measured", "gap")],
     "Not measured: the floor's vibration where the bench stands", prs=[562])

beat(S2, "The frame and the bench matter about equally",
     "The bench costs ten to fifteen hertz whatever the frame. Welded steel gains twenty or more. PR 561's audit "
     "notes three targets in three places; PR 562's floor-based one is the newest and most specific, so the video "
     "uses it.",
     a("frame-modes.png"),
     [F("As drawn, on this bench", "33.7 Hz", "model"),
      F("Welded steel, on this bench", "56.5 Hz", "model"),
      F("New target", "≥ 25 / 33 / 40 Hz by floor", "model"),
      F("Spread to scan", "≥ 0.3 s (0.5 s under 30 Hz)", "model"),
      F("Base; PR 500", "60 Hz (superseded)", "source")],
     min_s=8, prs=[562, 561, 500])

beat(S2, f"The drive needs a {OPEN_W:.0f} × {OPEN_D:.0f} mm opening",
     f"The new build drive hangs under the bench top. Its motor reaches {MOTOR_MM:.0f} millimeters below the top, "
     f"so the top needs a rectangular opening at least {OPEN_W:.0f} by {OPEN_D:.0f} millimeters, offset toward the "
     f"drive's side.",
     a("pr562-iso-below.png", "PR 562's CAD: FT-1 from below, the bench top translucent, cut for the drive"),
     [F("Opening", f"{OPEN_W:.1f} × {OPEN_D:.1f} mm", "model"),
      F("About the well's axis", "x −112 to +29, y ±59 mm", "model"),
      F("Motor below the top", f"{MOTOR_MM:.0f} mm", "model"),
      F("Clear below it", f"{CLEAR_BELOW:.0f} mm", "model"),
      F("Motor to the bench frame", f"{FRAME_CLR:.0f} mm", "model"),
      F("A Ø75 hole, or 60 mm risers", "clash", "model")],
     prs=[562])

beat(S2, "How deep each part of the drive hangs",
     "Part by part: the rails and their bases pass through the top itself. The supports, the coupler and the "
     "bracket go deeper, and the closed-loop motor deepest. Nothing may sit in the 160 millimeters below the "
     "opening: no drawer, shelf or cross rail.",
     a("drive-depth.png"),
     [F("Bench top", "1-3/4 in. (44.5 mm) maple", "source"),
      F("Deepest part", f"the motor, {MOTOR_MM:.0f} mm", "model"),
      F("Clear below", f"{CLEAR_BELOW:.0f} mm", "model"),
      F("Check", "no drawer, shelf or rail there", "source")],
     prs=[562])

beat(S2, "Cutting the opening",
     f"Mark the opening from the well's axis, with the machine's footprint taped on the top. If neither bench top "
     f"may be cut, the fallback is six risers, {RISER:.0f} millimeters tall, which lower the frame's mode, so they "
     f"come last.",
     a("pr562-section-drive.png", "PR 562's section through the screw: the drive below the bench top (tan)"),
     [F("Opening", f"{OPEN_W:.0f} × {OPEN_D:.0f} mm, through the top", "model"),
      F("Tools, method", "not written", "gap"),
      F("Fallback", f"6 risers, {RISER:.0f} mm (A44)", "model"),
      F("Risers' cost", f"${float(A44['ext_usd']):.0f}, later", "source"),
      F("Who decides", "the bench's owner (CB 154's)", "estimate")],
     "Not written: how the opening is laid out and cut, and who may cut CB 154's bench", prs=[562])

beat(S2, "If it's the bought bench: assembly",
     "If the bench is bought, PR 500 gives the order. Build it upside down on blankets, legs at the 36 inch hole, "
     "square it, turn it over with three people, place it, level it, anchor it, then torque and mark every bolt. "
     "Re-torque the bolts through the maple after a week and a month.",
     a("bench-b1.png"),
     [F("Upside down, legs at", "the 36 in. hole (914.4 mm)", "source"),
      F("Square", "diagonals within 3 mm", "source"),
      F("Turn it over", "top about 52 kg: 3 people", "model"),
      F("Then", "place, level, clip (B7), re-level, torque", "source"),
      F("Re-torque the maple bolts", "after 1 week and 1 month", "estimate"),
      F("Time", "about 1.5 h, 2 people, plus drilling", "estimate")],
     min_s=8, prs=[500])

beat(S2, "Torques for the bench and its fixings",
     "The torques are set by what gives first. In the thin steel tube, keep to two-thirds of the usual values. "
     "Through the maple, the washers bearing on the wood set the limit: about six newton meters for an M8.",
     tbl("Torques (PR 500, bench-assembly.md §2; estimates unless Global's sheet gives one)",
         ["Joint", "Fastener", "Torque"],
         [["Bench frame", "5/16-18; 3/8-16, Grade 5", "10–12; 18–20 ft-lb"],
          ["B7: clip to leg", "3/8-16 × 4 in.", "18–20 ft-lb"],
          ["B7: clip to slab", "Titen HD 3/8 × 3 in.", "≤ 50 ft-lb (Simpson)"],
          ["Glides' jam nuts", "1/2-13", "15–20 ft-lb"],
          ["B2: front-post plates", "8 × M8 × 80", "6 N·m"],
          ["B3: base-rail hold-downs", "6 × M6 × 60", "3–4 N·m"],
          ["B9: cabinet stand plates", "12 × M8 × 80", "6 N·m"],
          ["B4: laser chocks", "1/4-20; #10-24", "3; 2 N·m"]],
         ["estimate", "estimate", "source", "estimate", "estimate", "estimate", "estimate", "estimate"]),
     [F("Why so low", "the 14 ga tube dents first", "estimate"),
      F("Maple's limit", "≈ 5 MPa under the washer", "model"),
      F("Then", "re-torque after a week and a month", "estimate")],
     min_s=9, prs=[500])

beat(S2, "Level the top: three checks",
     f"Level the top within {LVL} millimeter per meter, along and across. Strings across the diagonals check that "
     f"the corners lie in one plane, within {TWIST}. Under the machine, a straightedge checks it is flat within "
     f"{FLAT} millimeters.",
     a("level.png"),
     [F("Level", f"within {LVL} mm/m", "estimate"),
      F("Twist (corners)", f"within {TWIST} mm", "estimate"),
      F("Flat under the machine", f"within {FLAT} mm", "estimate"),
      F("Tools", "level, strings, 1 m straightedge, feelers", "source"),
      F("Then", "the frame to 0.5 mm/m on shims (ch. 3)", "estimate")],
     prs=[500])

beat(S2, "Why the bench must be anchored",
     f"Provo is in seismic design category D. At about {ASSY['M'] / 0.45359237:.0f} pounds, the loaded bench is "
     f"over the code's 400 pound exemption, and unanchored it overturns in the design earthquake.",
     tbl("ft_stability.py: the loaded bench, unanchored", ["Check", "Margin"],
         [["10° tilt, doors closed", m("machine on its bench", "10 deg tilt, doors closed")],
          ["250 N push at 2 m (IEC 61010-1 7.4)", m("machine on its bench", "push 250 N")],
          ["Sliding under that push", m("machine on its bench", "sliding")],
          ["ASCE 7-22 13.1.4: 400 lb exemption", m("machine on its bench", "ASCE 7 13.1.4")],
          ["Design earthquake: overturning", m("machine on its bench", "earthquake, unanchored")]],
         ["model"] * 5),
     [F("Site", "Provo: SDS 1.05, category D", "source"),
      F("Loaded bench", f"{ASSY['M']:.0f} kg, CoM 1005 mm up", "model"),
      F("Seismic force", f"Fp {ASSY['Fp']:.0f} N", "model")], min_s=7)

beat(S2, "B7: four clips, anchored into the slab",
     "Four steel angle clips sit inside the legs. Use each clip as the drill template: a three-eighths inch carbide "
     "bit, a hole at least two and three-quarter inches deep, blown clean, and the anchor driven until its head "
     "seats.",
     a("clip-b7.png"),
     [F("Anchor", "Titen HD 3/8 × 3 in., 2-1/2 in. deep", "source"),
      F("Bit; hole", "3/8 in. carbide; ≥ 2-3/4 in.", "source"),
      F("Torque", "≤ 50 ft-lb, or impact ≤ 150 ft-lb", "source"),
      F("Edge; spacing; slab", "≥ 1-3/4 in.; ≥ 3 in.; ≥ 4 in.", "source"),
      F("Dust", "shroud on a HEPA vacuum", "source"),
      F("Cost", part_cost("B7"), "estimate")],
     "Open with EHS and Facilities: the slab, what's buried in it, and who drills", prs=[500])

beat(S2, "Anchored, the bench passes",
     "Anchored, the margin is about three at ground level. If the room were at roof level it would fall to 1.04, so "
     "check that CB 154 is at grade, and scan the slab before drilling if anyone is unsure.",
     tbl("ft_stability.py: the anchored bench (B7)", ["Check", "Margin"],
         [["Anchors, CB 154 at grade", m("machine on its bench", "earthquake, 4 x 3/8")],
          ["The same anchors at roof level", m("machine on its bench", "the same anchors")],
          ["The clip's floor leg, bending", m("machine on its bench", "the clips (B7)")],
          ["The clip's bolt, bearing on the leg", m("machine on its bench", "the clip's bolt")]],
         ["model"] * 4),
     [F("At grade?", "assumed, not checked", "gap"),
      F("Post-tensioned?", "not known", "gap"),
      F("Slab thickness", "≥ 4 in. needed; not measured", "gap")],
     "Not checked: whether CB 154 is at grade, and the slab's thickness")

# --- held to the bench ------------------------------------------------------------------------------------------
S3 = "Held to the bench"
beat(S3, "The frame's fixings, as the build reaches them",
     "These go in during chapter three, through the top: plates under the front posts, hold-downs for the base "
     "rails, knee braces, and plates under the cabinet's stand. Now each has a torque, from PR 500.",
     tbl("Issue 409's fixings (parts.csv; torques: PR 500)", ["Line", "What", "Cost", "Torque"],
         [["B2", "front-post foot plates", part_cost("B2"), "6 N·m"],
          ["B3", "base-rail hold-downs", part_cost("B3"), "3–4 N·m"],
          ["B10", "knee braces, two a post", part_cost("B10", 2), "snug"],
          ["B9", "cabinet stand and table plates", part_cost("B9"), "6 N·m"],
          ["B8", "threaded inserts in the maple", part_cost("B8"), "—"],
          ["B4", "laser chocks", part_cost("B4"), "3 / 2 N·m"],
          ["B5", "fiber mast base and wall tie", part_cost("B5"), "6 N·m"]],
         ["estimate", "estimate", "source", "estimate", "estimate", "estimate", "estimate"]),
     min_s=9, prs=[500])

beat(S3, "B9: plates under the cabinet's stand and table",
     "Four half-inch plates carry the cabinet's stand and table, bolted through the top. Fit them and build the "
     "table before the cabinet goes on: unbolted, a push would tip it.",
     a("plan-b9.png"),
     [F("Plates", "4 × 1/2 in. 6061-T651, 129 × 90 mm", "source"),
      F("Through-bolts", "12 × M8 × 80, class 8.8, 6 N·m", "estimate"),
      F("Unbolted, 86 N push", m("control cabinet on its stand", "push 86 N at its top, door open, not"), "model"),
      F("Cost", part_cost("B9"), "estimate")], prs=[500])

# --- the laser onto the bench -------------------------------------------------------------------------------------
S4 = "The laser onto the bench"
L1 = PARTS["L1"]
CH_DIM = " × ".join(re.search(r"\((\d+) x (\d+) x (\d+) mm body", L1["notes"]).groups())
L1_KG = rx(L1["notes"], r"(\d+) kg class")
CRATE_LB = rx(L1["notes"], r"(\d+) lb crate")
CRATE_IN = rx(L1["notes"], r"lb crate, ([\d x]+) in\.").replace(" x ", " × ")
beat(S4, "The laser and its crate",
     f"The laser is a 19 inch rack chassis, six units tall, of about {L1_KG} kilograms. The seller's listing gives "
     f"its crate as {CRATE_LB} pounds, too light for a {L1_KG} kilogram laser, so the plan takes the larger figure. "
     f"Weigh the crate when it comes.",
     img(f"{REL}/img/lo-laser.png", "The IPG YLR-400-SM-EOS (L1) as the CAD draws it"),
     [F("Chassis", f"{CH_DIM} mm, water-cooled", "source"),
      F("Mass", f"about {L1_KG} kg (6U class)", "source"),
      F("Crate (seller)", f"{CRATE_LB} lb, {CRATE_IN} in.", "source"),
      F("Its place", "the bench's left end, back to the wall", "model"),
      F("Real mass", "weigh it on arrival", "gap")], prs=[500])

beat(S4, "Why not a two-person carry",
     f"Carried straight from the crate, each of two people takes about 25 kilograms. The NIOSH equation allows "
     f"{RWL:g} for this lift, a lifting index of {LI:g}. So nobody lifts it more than a few inches: a lift cart does "
     f"the climb.",
     a("niosh.png"),
     [F("Limit per person", f"{RWL:g} kg", "model"),
      F("Each carries", "25 kg", "model"),
      F("Lifting index", f"{LI:g} (over 1: raised risk)", "model"),
      F("Team lifts", "NIOSH has no equation: an approximation", "source")], prs=[500])

beat(S4, "The lift plan, in elevation",
     f"A double-scissor cart, raised five to ten millimeters above the bench top, rolls against its front edge. "
     f"Two people push the chassis straight back across the maple, about {PUSH:.0f} newtons, while a third minds "
     f"the fiber.",
     a("lift.png"),
     [F("Cart", "double scissor, ≥ 500 lb, rises past 36 in.", "source"),
      F("Buy one", f"about {CART}, later; borrow one now", "source"),
      F("People", "3: two move, one minds the fiber", "source"),
      F("Push", f"about {PUSH:.0f} N", "model"),
      F("Time", "about 30 min", "estimate")],
     "Not arranged: borrowing a lift cart that reaches 36 in. from a BYU shop", prs=[500])

beat(S4, "Steps 0 to 4: crate to cart",
     "Before delivery, the bench is anchored, the inserts are in and the laser's outline is taped. Photograph the "
     "crate before signing. Open it, secure the fiber, then slide the laser out onto the cart's table.",
     lst("The lift, steps 0–4 (PR 500, laser-lift.md §1)",
         [L("0. Bench anchored; B8 inserts in; outline taped; cart in"),
          L("1. Photograph the crate and its tip labels; sign", "LTL", "source"),
          L("   Bring it in on a pallet jack, to the bench's front"),
          L("2. Lid and top foam off; open a side panel if screwed"),
          L("3. Coil the fiber; strap it on foam to the chassis", "≥ 400 mm across", "source"),
          L("   Cap the water ports"),
          L("4. Cart's table to the crate floor; casters locked"),
          L("   Slide it out, or a short lift", "15–25 cm, two people", "source")]),
     [F("Hold it by", "the bottom edges, not the rack handles", "estimate"),
      F("Fiber radius", "≥ 200 mm under tension (IPG)", "source")], min_s=9, prs=[500])

beat(S4, "Steps 5 to 8: raise, slide, chock, route",
     "Raise the table just above the top, lock the casters, and slide the chassis back to its outline. Fit the six "
     "chocks two millimeters off it with shims as spacers, then route the fiber. No water and no power yet.",
     img(f"{REL}/img/lo-fiber-route.png", "Step 8: the process fiber's route, three bends at R145 (cad/out/checks.md)"),
     [F("5. Table above the top", "5–10 mm over 914 mm", "source"),
      F("6. Push it back", f"about {PUSH:.0f} N, a hand on the fiber", "model"),
      F("7. Chocks, 2 mm shims", "3 / 2 N·m; shims out", "estimate"),
      F("8. Fiber bends", "R145 (IPG: 100 mm slack)", "model"),
      F("Without a cart", "two stages; EHS agrees first", "source"),
      F("IPG's handling guide", "read it on arrival", "gap")], min_s=8, prs=[500])

beat(S4, "B4: six chocks around the laser",
     "Six angle chocks surround the chassis, two millimeters off it, screwed into the inserts in the maple. They "
     "don't clamp it, so it lifts straight out, but they stop it sliding in an earthquake.",
     a("plan-laser.png"),
     [F("Chocks", "4 × 2 in. and 2 × 1 in. 6061 angle", "source"),
      F("Screws", "8 × 1/4-20, 4 × #10-24, into B8", "source"),
      F("Torque", "3 N·m; 2 N·m", "estimate"),
      F("No chocks, earthquake", m("IPG laser", "earthquake, no chocks"), "model"),
      F("Chocked, upper bound", m("IPG laser", "earthquake, the six"), "model"),
      F("Cost", part_cost("B4"), "estimate")], prs=[500])

# --- the fiber mast -----------------------------------------------------------------------------------------------
S5 = "Fiber mast"
B5 = PARTS["B5"]
beat(S5, "B5: the mast's base plate and wall tie",
     "The fiber mast stands on a half-inch plate bolted through the top. A strut channel on the wall and a steel "
     "angle tie back the boom's end. The wall's material is still unknown, so its anchors aren't chosen.",
     img(f"{REL}/analysis/out/fea/struct-mast-fixed409-modes.png",
         "ft_mast.py's modes of the mast on B5's plate, tied to the wall (issue 409; model)"),
     [F("Plate", "1/2 in. 6061, 152 × 145, 4 × M8 × 80", "source"),
      F("Wall tie", "Unistrut, 300 mm; steel angle to the boom", "source"),
      F("Wall anchors, 3/8 in.", "type not chosen", "gap"),
      F("Reel", "162 mm inside radius (IPG: 100 / 200)", "model"),
      F("Wall", "146 mm behind the bench (assumed)", "estimate"),
      F("Cost, B5", money(B5["unit_low"], B5["unit_high"]), "estimate")],
     "Not known: the wall's material, so the wall anchors aren't chosen", min_s=8)

beat(S5, "The mast's modes, and the reel on the wall",
     f"With all four of issue 409's fixes, the mast's first mode is about {mast_first('fixed409_h8_6'):.0f} hertz: "
     f"the reel flapping, in the fans' band. With the reel on the wall it rises to about "
     f"{mast_first('reel_wall_h8_6'):.0f}. That fix went to the build-modules run, which doesn't take it up.",
     a("mast.png"),
     [F("As first drawn", f"{mast_first('drawn_h8_6'):.1f} Hz", "model"),
      F("All four fixes", f"{mast_first('fixed409_h8_6'):.1f} Hz", "model"),
      F("Reel on the wall", f"{mast_first('reel_wall_h8_6'):.0f} Hz", "model"),
      F("It carries", "fiber, not the beam", "source")],
     "Not decided: moving the reel to the wall (33.6 Hz, in the fans' band)", prs=[500, 562])

# --- power ----------------------------------------------------------------------------------------------------------
S6 = "Power"
beat(S6, "Each circuit's draw against its limit",
     "Circuit A is the laser's own, at 208 volts. B is the rest of FT-1, at 120. C is only the chiller. The chiller "
     f"can draw up to {PB5['C']['max_A_at_supply']} amps, over 80 percent of 20, so its nameplate decides whether "
     "20 amps is enough.",
     a("circuits.png"),
     [F("A: the laser", f"{CA['current_a']['typical']}–{CA['current_a']['max_estimate']} A at 208 V", "model"),
      F("B: FT-1, warm-up", f"{MAINS['peak']} A; {MAINS['held']} A held", "model"),
      F("C: the chiller", f"{CHIL_A} (TEYU)", "source"),
      F("D: a door sign", "not for FT-1 now", "source"),
      F("F: the loop's pump", "later, with the loop", "source"),
      F("Chiller nameplate", "MCA and MOP: read on arrival", "gap")],
     "Open with Facilities: which CB 154 circuits carry B and C", prs=[500, 561])

beat(S6, "Circuit A: 208 V on a 20 A two-pole breaker",
     "Circuit A: a 20 amp two-pole breaker, which IPG allows, on 12 gauge wire. Facilities picks the receptacle; a "
     "20 amp locking one was suggested. The laser's cord is 12 gauge with a matching plug, both booked.",
     lst("Circuit A (PR 500, power.md §2a; power.json)",
         [L("The laser's current at 208 V", f"{CA['current_a']['typical']} A typ, {CA['current_a']['max_estimate']} A max", "model"),
          L("Its label", "200–240 V, 10 A", "source"),
          L("Breaker: 20 A two-pole (IPG: ≤ 20 A)", "125 % of 10 A = 12.5 A", "source"),
          L("Branch", f"{CA['branch_min_awg']} AWG or larger", "source"),
          L("Receptacle: Facilities' pick", "L6-20R suggested", "source"),
          L("Not an L6-15R on a 20 A circuit (NEC 210.21(B)(1))"),
          L("Cord: 12/3 SJOOW, about 3 m, L6-20P", f"{CA['cord']['ampacity_a']:.0f} A cord", "source"),
          L("Cord and plug: booked (A494-7, A494-8)", "$24 + part of $41", "source")]),
     [F("Who", "Facilities' electrician", "source"),
      F("Disconnect", "lockable, near the machine", "source"),
      F("Receptacle", "Facilities' choice", "gap")], min_s=9, prs=[500])

beat(S6, "208 V leaves only 4 % of margin",
     f"208 volts is only 4 percent over the laser's 200 volt minimum. At a nominal 208, the laser sees about 204 to "
     f"207. If the building sits at the bottom of its band, it sees 193 to 197, under the label.",
     a("volts.png"),
     [F("At 208 V, 50 ft of 12 AWG", f"{DROPS[(50.0, 12)]['at_laser_nominal_v']} V", "model"),
      F("At 197.6 V service", f"{DROPS[(50.0, 12)]['at_laser_low_service_v']} V", "model"),
      F("Label minimum", f"{LBL_LO:.0f} V", "source"),
      F("Service band", "±5 % (as usually quoted)", "estimate"),
      F("If under 200 V", "ask IPG; or a buck-boost", "source")],
     "Not measured: circuit A's voltage under load (at commissioning)", prs=[500])

beat(S6, "The cord, the disconnect and the lockout",
     "On 208 volts, both of the laser's supply terminals are live, each at 120 volts to ground, and its own switch "
     "may open only one. So switch it off at the two-pole disconnect, never at its own switch. The disconnect is "
     "also its lockout point.",
     a("cord.png"),
     [F("Lockout device", "S26 padlock through a hasp", "source"),
      F("If no disconnect", "a twist-lock plug lockout", "gap"),
      F("Procedure", "P-06f, energy E1 (draft)", "source"),
      F("Discharge time", "IPG's manual, on arrival", "gap")],
     "Not bought: a plug lockout for the L6-20 plug, if Facilities fits no disconnect", prs=[500, 505])

beat(S6, "GFCI, leakage and fault current",
     "Three things only Facilities can settle. If the new receptacle falls under the GFCI rule, the laser must leak "
     "under about 4 milliamps. The panel's fault current is assumed under 2.8 kiloamps. And a short at the laser "
     "must trip the panel's breaker at once.",
     tbl("PR 500, power.md §3–6 (estimates until Facilities gives the panel's data)", ["Check", "Value"],
         [["GFCI: within 6 ft of a sink (NEC 210.8(B))", "may apply"],
          ["A Class A GFCI may trip at", "about 4 mA"],
          ["Leakage on circuit B", "about 2.4 mA"],
          ["The laser's, on 208 V vs 230 V", "about half"],
          ["Available fault current", "≤ 2.8 kA (breakers: 10 kA)"],
          ["A short at the laser, 100 ft of 12 AWG", "≥ 375 A"],
          ["Its panel breaker's instant trip", "about 200 A"],
          ["Inrush: power up one breaker at a time", "measure"]],
         ["source", "estimate", "estimate", "estimate", "estimate", "estimate", "estimate", "estimate"]),
     [F("Ask Facilities", "the panel's fault current", "gap"),
      F("Ask IPG", "the laser's leakage and inrush", "gap")],
     "Open with Facilities: the panel's fault current, and whether circuit A needs GFCI", min_s=9, prs=[500])

beat(S6, "Circuit B: the cabinet on a 15 A plug",
     f"FT-1 draws {MAINS['peak']} amps at its warm-up peak and {MAINS['held']} held. The cabinet's own plug carries "
     f"{MAINS['q1_peak']} of that. The PC and the stage supply plug into a second receptacle, because a 15 amp "
     f"receptacle on a shared circuit may carry only 12.",
     a("circuit-b.png"),
     [F("FT-1: peak; held", f"{MAINS['peak']} A; {MAINS['held']} A", "model"),
      F("Cabinet plug, Q1: peak; held", f"{MAINS['q1_peak']} A; {MAINS['q1_held']} A", "model"),
      F("Beside it: PC, Zaber supply", f"{MAINS['beside_q1']} A", "model"),
      F("15 A receptacle, shared", "12 A continuous", "source"),
      F("Q1", "2-pole 15 A, C curve (was 20 A)", "source"),
      F("E-stop", "doesn't cut mains", "source")],
     "Not settled: which CB 154 circuit carries B", min_s=8, prs=[500, 561])

beat(S6, "Commissioning the circuits",
     "At first power: read circuit A unloaded and again with the laser at full power, close one breaker at a time, "
     "measure the leakage, and clamp-meter circuit B at warm-up. Read the chiller's nameplate before it's plugged "
     "in.",
     lst("At first power (PR 500 §2a–4; PR 561's day-0 list)",
         [L("Circuit A at the receptacle, unloaded", "≥ 200 V", "source"),
          L("Circuit A with the laser at full power", "≥ 200 V", "source"),
          L("Under 200 V: ask IPG before running at full power"),
          L("Close one breaker at a time; watch each"),
          L("Leakage at first power-up", "B ≈ 2.4 mA", "estimate"),
          L("Circuit B at warm-up, clamp meter", "≤ 16 A", "source"),
          L("The chiller's nameplate full-load amps", "≤ 16 A", "source"),
          L("An electrician reviews the cabinet's power side")]),
     [F("Tools", "multimeter, clamp meter", "estimate"),
      F("Electrician's review", "not arranged", "gap")], min_s=8, prs=[500, 561])

S17 = PARTS["S17"]
beat(S6, "Bonding to ground",
     "For the aluminum powder, the box, stages and frame are bonded to building ground, at a tenth of an ohm or "
     "less. The building's ground point hasn't been found yet.",
     lst("Grounding and bonding (S17; control/README.md §3)",
         [L("Box, stages and laser bonded to PE"),
          L("Two 10 ft grounding wires: frame and box to ground", "2", "source"),
          L("Retracting 10 ft cable, two clamps: container to frame", "1", "source"),
          L("Bond resistance", "≤ 0.1 Ω", "source"),
          L("The building ground point", "not found", "gap")]),
     [F("Cost", money(S17["unit_low"], nd=2), "source"),
      F("Tool", "a low-resistance ohmmeter", "estimate"),
      F("Rule", "NFPA 660 bonding", "source")],
     "Not identified: the building ground point for the grounding wires")

# --- the chiller ------------------------------------------------------------------------------------------------------
S7 = "The chiller"
beat(S7, "A chiller now, the building loop later",
     f"The budget picked a TEYU chiller over the building water loop: about $1,000 with freight, against "
     f"$3,500 of loop parts plus a tie-in. It needs its own circuit and puts about two kilowatts into the room, "
     f"but nothing waits on chilled-water questions.",
     tbl("Chiller or loop (cooling/README.md §3.1; budget-35k)", ["", "CW-6000DN (now)", "Building loop (later)"],
         [["Cost", f"${float(A06['ext_usd']):,.0f} + ${float(A21['ext_usd']):,.0f} freight", f"${LOOP_LATER:,.0f} parts + tie-in"],
          ["Circuit", "C: 120 V, 20 A, dedicated", "none new"],
          ["Heat into the room", f"{ROOM_KW} kW", f"{LOOP_KW} kW"],
          ["If the building water stops", "no effect", "safe stop in 1.6–2.9 min"],
          ["Facilities' work", "an electrical work order", "a plumbing tie-in"],
          ["Water through the laser", "a closed loop", "a closed loop"],
          ["Once-through building water", "—", "not recommended: 5.5–10 °C"]],
         ["source", "source", "model", "model", "source", "source", "source"]),
     [F("Cloudray's listing", "not in stock: ask first", "source"),
      F("Freight", f"${float(A21['ext_usd']):.0f} assumed", "estimate"),
      F("Ship date", "not confirmed", "gap")],
     "Not confirmed: the chiller's stock, freight and ship date (Cloudray)", min_s=9)

beat(S7, "The datasheet against FT-1's heat",
     f"TEYU rates the CW-6000DN at {CHIL_KW:g} kilowatts. A typical build puts about one kilowatt into the water, "
     f"a hard one about two, and a power check into the beam dump about 2.3. So it has margin, if the laser's own "
     f"heat estimate holds.",
     a("capacity.png"),
     [F("Rated cooling", f"{CHIL_KW:g} kW", "source"),
      F("Laser to water", "1,060 / 1,790 W", "estimate"),
      F("Its draw", f"{CHIL_A} at 110 V", "source"),
      F("Laser inlet", "21–25 °C, ≥ 3.5 L/min", "source"),
      F("Laser pressure", "1.5–3.5 bar", "source"),
      F("Room heat", f"{ROOM_KW} kW", "model")], prs=[561])

beat(S7, "Placing the chiller",
     "The chiller stands on the floor, off the bench, within its two meter hoses of the machine. Its compressor "
     "hums at 57.5 hertz, which reaches the frame through the floor at about a tenth of a micron. Where exactly it "
     "goes isn't settled.",
     a("plan-v2.png", "The chiller's box is drawn where it might go: its place is not set"),
     [F("Hoses", "3/8 in. Push-Lok, 2 m each way", "source"),
      F("Its vibration at the spot", f"{BENCH_ROWS[33.7]['chiller_um']} µm at 33.7 Hz", "model"),
      F("Heat into the room", f"{ROOM_KW} kW", "model"),
      F("Airflow clearance", "TEYU's manual: not read", "gap"),
      F("Its place", "with EHS and whoever measures", "gap")],
     "Not settled: where the chiller stands, and its airflow clearance", prs=[562, 500])

beat(S7, "The hookup",
     f"At the chiller: adapters from its British threads to NPT, a tee on each port, and a ball valve across them "
     f"as a bypass. Two meters of 3/8 inch hose each way to the machine, then three branches: the laser, the scan "
     f"head, and the beam dump.",
     a("hookup.png"),
     [F("Ports", "Rp1/2 (BSPP): adapters, not NPT", "source"),
      F("Bypass", "3/4 in. ball valve (B0345), one of ten", "source"),
      F("Branches", f"laser {BR['laser']:g}, head {BR['head']:g}, dump {BR['dump']:g} L/min", "model"),
      F("Hose loss, 11.5 L/min", f"{CHJ['lines'][next(iter(CHJ['lines']))]['bar']} bar", "model"),
      F("Fittings, booked", "$65 (A494-5)", "estimate"),
      F("First fill", "5 gal distilled, $10 (A494-6)", "estimate")], prs=[500])

beat(S7, "Why the chiller needs its bypass",
     f"TEYU doesn't say which pump the DN has. If it is the 0.6 kilowatt one, our branches alone leave it near "
     f"shutoff, about {P6['no_bypass_bar_all_branches']} bar, over IPG's 3.5. The bypass passes about "
     f"{P6['bypass_lpm_at_gauge_set_dump_out']:.0f} liters a minute back and holds the gauge at {GAUGE:g} bar.",
     a("bypass.png"),
     [F("0.6 kW pump, no bypass", f"{P6['no_bypass_bar_all_branches']} bar", "model"),
      F("0.37 kW pump, no bypass", f"{P37['no_bypass_bar_all_branches']} bar", "model"),
      F("IPG's limit", "3.5 bar", "source"),
      F("Gauge set to", f"{GAUGE:g} bar (2.0–3.0 fine)", "model"),
      F("PR 561's recompute", "2.7 to 5.2 bar at shutoff", "model"),
      F("Day 0", "read it dead-headed: < 3.2 bar?", "source")],
     "Not measured: the chiller's dead-head pressure (no relief valve is in the now set)", prs=[500, 561])

beat(S7, "Keep the scan head's tube short",
     f"The scan head's 6 millimeter tube has a 4 millimeter bore and loses about 1.4 bar a meter at 5 liters a "
     f"minute. With 2 meters of it the head gets about {HEAD['2 m of 6 mm tube in and out together']:g} liters a "
     f"minute; with 4 meters, only {HEAD['4 m of 6 mm tube in and out together']:g}. Run the larger hose to within a "
     f"meter.",
     a("headtube.png"),
     [F("6 mm tube, 5 L/min", "1.4 bar a meter", "model"),
      F("2 m of tube", f"{HEAD['2 m of 6 mm tube in and out together']:g} L/min", "model"),
      F("4 m of tube", f"{HEAD['4 m of 6 mm tube in and out together']:g} L/min", "model"),
      F("SCANLAB", "5 L/min typical", "source")], prs=[500])

beat(S7, "Fill, then find the alarm contact",
     "Fill the tank with distilled water to the green band. Before the machine's hoses go on, cap the tee outlets, "
     "start the chiller, and close the bypass for a few seconds: the contact that opens on its flow alarm is the "
     "one for the cooling string.",
     lst("Commissioning, steps 1–2 (PR 500, chilled-water.md §0.3)",
         [L("1. Distilled water into the fill port, slowly", "to the green band", "source"),
          L("   Tank and lines", f"{FILL['tank_liters']} L tank, about 14 L in all", "estimate"),
          L("2. Adapters, tees and bypass on; tee outlets capped"),
          L("   Bypass open; start the chiller"),
          L("   Close the bypass: the flow alarm sounds"),
          L("   The contact that opens goes in the string"),
          L("   Open the bypass at once", "seconds, not minutes", "estimate"),
          L("Capped outlets keep shutoff pressure off the laser", "3.9 bar", "model")]),
     [F("Coolant", "distilled water", "source"),
      F("Contacts", "< 5 A, < 300 V (TEYU)", "source"),
      F("Time", "about an hour, laser off", "estimate")], min_s=9, prs=[500])

beat(S7, "Connect, bleed the air, set 2.5 bar",
     f"Connect the machine's hoses with the bypass fully open, start, and check every joint at once. The first run "
     f"carries the air back to the tank, so top it up. Then close the bypass slowly until the front gauge reads "
     f"{GAUGE:g} bar. Never close it fully.",
     a("hookup.png"),
     [F("Run", "10 min; top up as the level drops", "source"),
      F("Air", "back to the tank at ≥ 1 m/s", "model"),
      F("Gauge", f"{GAUGE:g} bar (2.0–3.0)", "model"),
      F("Laser inlet", "0.2–0.4 bar below the gauge", "model"),
      F("Bypass fully shut", "about 3.9 bar: never", "model")], prs=[500])

beat(S7, "Measure the laser's flow with a bucket",
     f"The laser branch has no flow switch for now, so measure its flow by hand. Stop the chiller, put the laser's "
     f"return hose in a graduated bucket, and run {FILL['seconds']} seconds: {FILL['liters_at_4.5_lpm']} liters is "
     f"4.5 liters a minute, the pass mark.",
     a("bucket.png"),
     [F("Pass", "≥ 4.5 L/min", "source"),
      F("IPG's minimum", "3.5 L/min", "source"),
      F("If under", "close the bypass toward 3.0 bar", "source"),
      F("Repeat", "after any hose or bypass change", "source"),
      F("Flow switch (FS-150)", "later, $137", "source")], prs=[500])

beat(S7, "The cooling string",
     "The scan head's flow switch and the chiller's alarm contact go in series on the Pi's water OK input, so any "
     "fault stops the laser. The laser branch's own flow switch waits; until then, the laser's overheat status is "
     "the backstop.",
     a("string.png"),
     [F("In series", "the head's switch, the chiller's alarm", "source"),
      F("Fault", "COOLING_FAULT, as now", "source"),
      F("Later", "the laser branch's flow switch", "source"),
      F("Backstop", "the laser's own overheat status", "source"),
      F("Kind", "machine protection, not safety", "source")], prs=[500])

beat(S7, "22 °C, constant mode, above the dew point",
     "Set the chiller to constant temperature at 22 degrees, inside IPG's window. Its intelligent mode tracks the "
     "room, which can take the water out of that window. At 26 degrees and 70 percent humidity the dew point is "
     "20.1, too close.",
     a("dew.png"),
     [F("Set point", "22 °C, constant mode", "source"),
      F("IPG's window", "21–25 °C, above the dew point", "source"),
      F("Dew point, 24 °C, 70 %", f"{SIZE['dew_point']['table'][2]['rh70']} °C", "model"),
      F("Dew point, 26 °C, 70 %", f"{SIZE['dew_point']['table'][3]['rh70']} °C", "model"),
      F("Room sensor", "none in the now set", "gap")],
     "Not in the now set: a room humidity sensor (a hygrometer reading before arming)", prs=[500, 561])

# --- argon ----------------------------------------------------------------------------------------------------------
S8 = "Argon"
v40 = BUILDS[("v40", 3, "A")]
t31 = BUILDS[("t3", 1, "A")]
t33 = BUILDS[("t3", 3, "A")]
beat(S8, "Argon a build, against one cylinder",
     f"Once-through, a build's argon goes out the exhaust. On one cylinder, the coupons and a single flat bar fit. "
     f"The tall module's three vertical bars fit only with the low flow between scans, about "
     f"{v40['cylinders_low'][0]:g} of a cylinder, against {v40['cylinders_full'][0]:g} without it.",
     a("argon.png"),
     [F("Tall Ø40, 3 bars", f"{v40['cylinders_low'][0]:g} / {v40['cylinders_full'][0]:g} cylinder", "model"),
      F("T3, 1 bar", f"{t31['cylinders_low'][0]:g} / {t31['cylinders_full'][0]:g}", "model"),
      F("T3, 3 bars", f"{t33['cylinders_low'][0]:g} / {t33['cylinders_full'][0]:g}", "model"),
      F("Low flow", "off in ftctl until a build proves it", "source"),
      F("Recirculating loop", "later (issue 426)", "source")],
     prs=[562, 561])

beat(S8, "The cylinder in the booth's third spot",
     "FT-1's one size 300 cylinder stands in the booth's third spot, strapped to the wall twice, at a third and two "
     "thirds of its height. The cap stays on whenever the regulator is off, and it moves only on a cylinder cart.",
     a("cylinder.png"),
     [F("Cylinder", "1 × size 300, UHP (G2, B0247)", "source"),
      F("Restraint", "S22 wall bracket, 2 straps", "source"),
      F("If the spot has its own", "skip S22 (−$134)", "source"),
      F("Tags", "FULL, IN USE, EMPTY", "estimate"),
      F("Stand (G10b)", "later; wall brackets now", "source"),
      F("Rental and fill", part_cost("G2"), "estimate")], prs=[517, 562])

beat(S8, "The regulator and the line to the gas panel",
     f"The regulator is set to {REG} psig and locked, with a {RELIEF} psig line relief after it. A hose runs to the "
     f"gas panel, where a fixed orifice caps the flow at about {float(CAP_BOX):.0f} liters a minute in the box. "
     f"Read the inlet gauge before every build.",
     img(f"{REL}/img/gas-vacuum/before-after-supply-ft-1.png",
         "Drawn (#351) with two cylinders and the header; FT-1 now has one, the header later"),
     [F("Regulator", f"{REG} psig, locked (tamper cap)", "estimate"),
      F("Line relief", f"{RELIEF} psig", "estimate"),
      F("Flow cap", f"No. 81 orifice: {CAP_SLPM} std L/min", "model"),
      F("In the box", f"{CAP_BOX} L/min", "model"),
      F("Before each build", "read the inlet gauge (PR 517)", "source"),
      F("Changeover, transducers", "later", "source")], prs=[506, 517])

beat(S8, "If the cylinder empties into the booth",
     f"PR 561's audit checks the worst case. One size 300 cylinder emptied into the booth takes it to about "
     f"{BOOTH1:g} percent oxygen, and a broken line gets it under 19.5 percent in {GAS32} seconds. In the open room "
     f"it would barely move.",
     a("o2dump.png"),
     [F("Booth volume", "about 37 m³", "model"),
      F("One cylinder, full dump", f"{BOOTH1:g} % O₂", "model"),
      F("A broken 1/4 in. line", f"under 19.5 % in {GAS32} s", "model"),
      F("EHS's 'no detection'", "assumed the open room", "source")],
     "Open with EHS: the O₂ monitor in the booth, not only the open room", prs=[561])

N23 = PARTS["S23"]["notes"]
O2_UP, O2_ARG = rx(N23, r"mounts it about (\d+ ft) up"), rx(N23, r"argon sensors at ([\d-]+ in\.)")
AR_DENSE = rx((FT / "analysis/out/cfd/results.md").read_text(), r"Argon \(39\.95 g/mol\) is ([\d.]+)× as dense as air")
beat(S8, "The room O₂ monitor: height and power",
     "The room oxygen monitor goes where the argon is, at a height EHS sets. Its relay closes the argon. It runs off "
     "the cabinet's 24 volts, so locking out the cabinet turns it off. PR 505 asks EHS for a supply no lockout "
     "touches.",
     lst("The room O₂ monitor (S4; PR 505 P-06f, energy E6; PR 561)",
         [L("Macurco OX-6, now (PR 562's price)", OX6, "source"),
          L(f"Height: {O2_UP} (the manual) or {O2_ARG.replace('-', '–')} for argon?", "EHS", "gap"),
          L("Its relay closes the argon through K4"),
          L("ftctl: a room O₂ alarm stops the build"),
          L("Power: the cabinet's 24 V", "off in a cabinet lockout", "source"),
          L("A supply no FT-1 lockout touches (EHS-O8)", "asked", "gap"),
          L("Bump-test kit (S23)", "later, first month", "source"),
          L("Mount it before FT-1's cylinder comes in")]),
     [F("Alarm", "19.5 % O₂", "source"),
      F("Argon vs air", f"{AR_DENSE} × as dense: pools low", "source"),
      F("S4 in parts.csv (older)", part_cost("S4"), "source"),
      F("Who bump-tests", "not set", "gap")],
     "Open with EHS: the O₂ sensor's height, and a supply no lockout cuts", min_s=9, prs=[505, 561, 562])

beat(S8, "The exhaust to the building exhaust",
     "Once-through, the box's exhaust passes the HEPA filter and a check valve to the building exhaust. CB 154 "
     "has exhaust close by, but it still has to be run to the machine, and where it connects isn't settled.",
     img(f"{REL}/img/gas-vacuum/before-after-exhaust-ft-1.png",
         "The exhaust tee, check valve, HEPA on its cradle and the O₂ analyzer (#351)"),
     [F("Path", "HEPA, check valve, building exhaust", "source"),
      F("HEPA", "McMaster 5169K72 + 9179K14", "source"),
      F("The room", "exhaust nearby, not run (R4939)", "source"),
      F("The filter", "a fire hazard: change it under argon", "source"),
      F("Tie-in point", "not settled", "gap")],
     "Open with Facilities: where FT-1's exhaust joins the building exhaust")

# --- the signs and the safety kit -------------------------------------------------------------------------------------
S9 = "Signs and safety kit"
beat(S9, "Outside the strip doors",
     "Outside the strip doors go the notice sign and a holder for the posted procedures and the list of trained "
     "users. The lit danger sign is now the LSO's option, not in FT-1's order, and the eyewash waits until EHS asks.",
     img(f"{REL}/img/cad-safety-door.png", "The strip doors as the CAD draws them, with the notice sign"),
     [F("Notice sign (S10)", "Thorlabs LSS10N, 10 × 14 in.", "source"),
      F("Its price", part_cost("S10", 2), "source"),
      F("Procedures holder (S11)", part_cost("S11") + ", not chosen", "estimate"),
      F("Lit DANGER sign (S7)", "the LSO's pick; not in the order", "source"),
      F("Eyewash (S28)", part_cost("S28") + ", if EHS asks", "source")],
     "Open with the LSO: the sign's wording; a sign on CB 154's own door too?")

beat(S9, "Inside, by the doors",
     "Inside: three pairs of eyewear, a Class D extinguisher unless EHS has one within 75 feet, the lockout kit, "
     "heat gloves and hot-surface labels, and the steel powder cabinet. The first-aid kit waits until EHS asks, "
     "and the bump-test kit until the oxygen monitor's first test.",
     img(f"{REL}/img/cad-safety-inside.png", "Inside the strip doors as the CAD draws it"),
     [F("Eyewear (S2)", "3 × Thorlabs LG1, " + part_cost("S2", 2) + " each", "source"),
      F("Class D extinguisher (S3)", part_cost("S3") + "; $0 if one is within 75 ft", "source"),
      F("Lockout kit (S26)", "3 padlocks, 2 plug lockouts, " + part_cost("S26"), "source"),
      F("Heat (S24)", "gloves to 500 °F, labels, " + part_cost("S24", 2), "source"),
      F("Powder cabinet (S21)", "double-wall steel, " + part_cost("S21"), "source"),
      F("Later: first aid (S27), bump kit (S23)", part_cost("S27") + "; " + part_cost("S23"), "source")],
     "Open with EHS: a Class D extinguisher within 75 ft? Where the powder is stored")

# --- hand-over ------------------------------------------------------------------------------------------------------
S10 = "Hand-over"
beat(S10, "Still open with Facilities, EHS and the LSO",
     "Still open: the receptacle, the panel's data and the chiller's circuit with Facilities; the third cylinder, "
     "the slab and the oxygen monitor with EHS; Class 1 with the LSO; and the room itself, which nobody has measured "
     "yet.",
     tbl("The chapter's open items", ["Who", "Open"],
         [["Facilities", "circuit A's receptacle, length, voltage under load"],
          ["Facilities", "which circuits carry B and C; the panel's fault current"],
          ["Facilities", "the exhaust's tie-in; GFCI on circuit A"],
          ["EHS", "a third cylinder in the booth; the O₂ sensor's height and supply"],
          ["EHS, Facilities", "the slab: grade, thickness, what's buried; who drills"],
          ["LSO", "Class 1 in operation; PL c with a daily proof test"],
          ["On site", "the 8 bench checks; the floor; the wall; the chiller's spot"],
          ["Vendors", "the chiller's ship date; IPG's handling and leakage data"],
          ["The design", "how the opening is cut; the reel on the wall"],
          ["The budget", "a lift cart (borrow); a relief on the chiller path"]],
         ["gap"] * 10), min_s=11, prs=[500, 561, 562])

beat(S10, "Ready for chapter 6: the checklist",
     "Before chapter six powers up: the bench checked, cut, leveled and anchored; the machine, laser and mast held; "
     "the circuits live and lockable; the chiller filled and set; the oxygen monitor mounted; then the cylinder.",
     lst("Installed (this chapter)",
         [L("Bench checked, opening cut, level, anchored"),
          L("Frame on B2, B3, B10; cabinet on B9; laser chocked (B4)"),
          L("Mast on its plate; boom tied to the wall (B5)"),
          L("Circuit A: 208 V, disconnect lockable", "≥ 200 V", "source"),
          L("Circuit B on its receptacles; circuit C for the chiller"),
          L("Chiller filled, gauge at 2.5 bar, laser ≥ 4.5 L/min", "2.5 bar", "model"),
          L("Cooling string trips on each contact"),
          L("Box, stages and frame bonded", "≤ 0.1 Ω", "source"),
          L("O₂ monitor mounted; then the cylinder, strapped twice")]),
     min_s=10, prs=[500, 562])

beat(S10, "Chapter 6 picks up from here",
     "Chapter six picks up from here: first power-on, the interlock proof, the tap test on the bench, the laser's "
     "first light into the dump, and the LSO's Class 1 check.",
     title("Next: chapter 6, testing and commissioning",
           "First power-on · the interlock proof · the tap test on the bench and the floor reading · first light "
           "into the dump · the LSO's Class 1 check"), min_s=7)


# ================================================================================================ checks, write
def validate(beats):
    probs = []
    for b in beats:
        if len(b["heading"]) > 52:
            probs.append(f"{b['id']}: heading {len(b['heading'])} chars: {b['heading']}")
        if len(b["facts"]) > 6:
            probs.append(f"{b['id']}: {len(b['facts'])} facts")
        for f in b["facts"]:
            if re.search(r"\d", f["v"]) and not f.get("tag"):
                probs.append(f"{b['id']}: untagged number in facts: {f}")
        v = b["visual"]
        if v["type"] == "list":
            if len(v["rows"]) > 9:
                probs.append(f"{b['id']}: {len(v['rows'])} list rows")
            for r in v["rows"]:
                if re.search(r"\d", r.get("value", "")) and not r.get("tag"):
                    probs.append(f"{b['id']}: untagged list value: {r}")
        if v["type"] == "table":
            if len(v["rows"]) > 10:
                probs.append(f"{b['id']}: {len(v['rows'])} table rows")
            if v.get("tags") and len(v["tags"]) != len(v["rows"]):
                probs.append(f"{b['id']}: {len(v['tags'])} tags for {len(v['rows'])} rows")
        if re.search(r"\$\d{1,3},\d{3}", b["say"]):
            for mm in re.finditer(r"\$(\d{1,3}(?:,\d{3})+)", b["say"]):
                if int(mm.group(1).replace(",", "")) % 500:
                    probs.append(f"{b['id']}: price not rounded to $500 in say: {mm.group(0)}")
    return probs


if __name__ == "__main__":
    probs = validate(BEATS)
    for p in probs:
        print("PROBLEM", p)
    story = {"chapter": 5, "title": "Installation in CB 154", "beats": BEATS}
    out = HERE / "storyboard.json"
    out.write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    words = sum(len(b["say"].split()) for b in BEATS)
    pics = sum(1 for b in BEATS if b["visual"]["type"] in ("image", "clip"))
    gaps = sum(1 for b in BEATS if b.get("gap"))
    print(f"{out}: {len(BEATS)} beats, {words} words (about {words / 2.55 / 60:.1f} min of speech), "
          f"{pics} image beats ({100 * pics / len(BEATS):.0f} %), {gaps} gap banners")
    if probs:
        raise SystemExit(1)
