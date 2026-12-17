"""Chapter 5 of the every-step video (issue 476): Installation in CB 154.

Writes storyboard.json next to this file. The numbers on screen are read from the repo's own files where they live
in a CSV or JSON (parts.csv, cooling/parts-loop.csv, analysis/out/fea/stability.json, cooling/out/sizing.json,
cad/out/cooling-route.json, control/power-budget.csv); numbers that live only in prose are quoted from the Markdown
file named in the beat's comment and in README.md. Each fact carries its tag (source, model, estimate, gap).

    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch5/build_storyboard.py
    /tmp/venv/bin/python desktop-lpbf/fast-track/video/every-step/ch5/make_assets.py      # the stills in assets/
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[2]                                   # desktop-lpbf/fast-track
REL = "desktop-lpbf/fast-track"
A = f"{REL}/video/every-step/ch5/assets"

# ------------------------------------------------------------------------------------------------ the sources
PARTS = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}
LOOP = {r["id"]: r for r in csv.DictReader(open(FT / "cooling/parts-loop.csv"))}
STAB = json.load(open(FT / "analysis/out/fea/stability.json"))
SIZE = json.load(open(FT / "cooling/out/sizing.json"))
ROUTE = json.load(open(FT / "cad/out/cooling-route.json"))
POWER = list(csv.DictReader(open(FT / "control/power-budget.csv")))
MAST = json.load(open(FT / "analysis/out/fea/struct-mast.json"))


def money(lo, hi=None, nd=0):
    """$769, or $110–180 (as parts.csv's unit_low and unit_high)."""
    lo = float(lo)
    hi = lo if hi is None else float(hi)
    f = (lambda x: f"{x:,.{nd}f}")
    return f"${f(lo)}" if abs(hi - lo) < 0.005 else f"${f(lo)}–{f(hi)}"


def part_cost(pid, nd=0):
    r = PARTS[pid]
    return money(r["unit_low"], r["unit_high"], nd)


def loop_cost(wid, nd=0):
    r = LOOP[wid]
    return money(float(r["unit_usd"]) * float(r["qty"] or 1), nd=nd)


def margin(item_start, check_start):
    """A row of stability.json (ft_stability.py): its margin and verdict."""
    for r in STAB["rows"]:
        if r["item"].startswith(item_start) and r["check"].startswith(check_start):
            return r
    raise KeyError((item_start, check_start))


def m(item_start, check_start):
    r = margin(item_start, check_start)
    return f"{r['margin']:.2f} ({r['verdict']})"


ITEMS = STAB["extra"]["items"]
ASSY = STAB["extra"]["assembly"]


def item_kg(start):
    for k, v in ITEMS.items():
        if k.startswith(start):
            return v["kg"]
    raise KeyError(start)


SEC = SIZE["secondary"]["water_cooled"]
DES = SIZE["design"]
ATOM = SIZE["atomizer"]
RIDE = {r["case"]: r for r in SIZE["ride_through"]}
PRIM = SIZE["primary"]
INS = SIZE["insulation"]
DEW = SIZE["dew_point"]


def power_total(circ):
    for r in POWER:
        if r["circuit"] == f"{circ}: TOTAL":
            return r
    raise KeyError(circ)


def mast_first(run):
    return MAST["runs"][run]["freqs_hz"][0]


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


def beat(section, heading, say, visual, facts=(), gap="", min_s=None):
    b = {"id": f"5.{len(BEATS) + 1:04d}", "section": section, "heading": heading, "say": say, "visual": visual,
         "facts": list(facts), "gap": gap}
    if min_s:
        b["min_s"] = min_s
    BEATS.append(b)


# ================================================================================================ the beats
# --- opening ------------------------------------------------------------------------------------------------
S0 = "Opening"
beat(S0, "Installation in CB 154",
     (('Chapter 5: installation in CB 154. It connects FT-1 to the room and the building. Anything still '
     'open with Facilities, the LSO or EHS shows as a gap.')),
     title("Installation in CB 154",
           "The bench and its anchors, the fiber mast, building chilled water, the circuits and the room's safety "
           "kit. Every open question is shown as a gap."), min_s=8)

beat(S0, "When these steps happen, against the build",
     ((("FT-1 is built on this bench, in this room, so these steps weave through chapter 3's build. The bench"
     ' is anchored first; power and water come before the laser first emits.'))),
     tbl("Installation steps and when they happen (mock schedule)", ["Step", "When"],
         [["Requests to the LSO, EHS, Facilities", "day 0"],
          ["Measure the room; the electrician's visit", "week 0–1"],
          ["Bench in, leveled, anchored (B1, B7)", "before S1's first bolt"],
          ["Frame held to the bench (B2, B3, B10)", "S1, once the frame is level"],
          ["Laser on the bench and chocked (B4, B8)", "S1"],
          ["Cabinet stand plates and table (B9)", "S1, before the cabinet hangs"],
          ["Fiber mast: base plate, wall tie (B5)", "S1"],
          ["Circuit A live; LSO approval", "end of week 2"],
          ["Water: loop (or chiller) running", "before the laser emits, S2"],
          ["Signs and safety kit; argon; powder", "S2; week 3; week 4"]],
         ["estimate"] * 10), min_s=11)

# cb154-facility.md: room size from the public floor plan, R4939, the enclosure air; the atomizer's needs
beat(S0, "CB 154: the lab's powder room",
     (("CB 154 is the lab's powder room, with a 2026 enclosure and the gas atomizer inside. The floor plan "
     'places no equipment, so every position here is assumed.')),
     img(f"{REL}/img/cad-cooling.png", "The room as the CAD assumes it: the atomizer (gray), the bench, the skid"),
     [F("Room", "about 25.8 × 31.4 ft", "source"),
      F("Renovation", "work order R4939 (2026)", "source"),
      F("Enclosure air", "337–391 CFM, 15–18.5 changes an hour", "source"),
      F("Atomizer", "400 V 3-phase, 32 A; about 300 kg", "source"),
      F("Layout", "assumed: the plan places no equipment", "gap")],
     "Not measured: the room's layout. The public floor plan places no equipment")

# --- before the machine comes in ---------------------------------------------------------------------------
S1 = "Before it comes in"
beat(S1, "Four requests go out on day 0",
     ('Four requests go out on day 0, from a BYU account: to the LSO, to EHS and the Fire Marshal, to '
     'Facilities, and to Purchasing. None has been sent yet.'),
     lst("The day-0 requests (day0/README.md)",
         [L("Laser safety (BYU Risk Management and Safety)", "the LSO"),
          L("Aluminum powder and argon", "EHS, Fire Marshal"),
          L("The laser's circuit; chilled water", "Facilities"),
          L("Can eBay listings go on a purchasing card?", "Purchasing"),
          L("Status: drafted in the repo, not sent", "gap", "gap")]),
     [F("Who sends", "a person the lab names, from a BYU account", "source"),
      F("When", "day 0", "estimate"),
      F("Sent so far", "none", "gap")],
     "Not sent yet: the LSO, EHS and Facilities requests (day0/README.md)")

beat(S1, "The LSO's request",
     (('The LSO gets the laser data, the interlocks and the hazard numbers. We ask whether the closed '
     'machine counts as Class 1, with open-box service on the guide laser only.')),
     lst("Send, and ask (day0/README.md §1)",
         [L("Send: the description, laser data, interlocks"),
          L("Send: the hazard numbers (lso-numbers.md)"),
          L("Ask: registration, SOP template, training"),
          L("Ask: Class 1 in operation? which measurement?"),
          L("Ask: open-box service on the guide laser only?"),
          L("Ask: eyewear; is the room a controlled area?"),
          L("Ask: NOTICE sign, or the lit door sign?")]),
     [F("Laser", "IPG YLR-400-SM-EOS, used (L1)", "source"),
      F("Output", "400 W CW at 1070 nm", "source"),
      F("Class", "4, in a closed, interlocked box", "source"),
      F("Needed by", "end of week 2", "estimate")],
     min_s=8)

beat(S1, "The hazard numbers the LSO will check",
     ((('The bare beam is hazardous out to about 10 km, and through the lens to over 100 m. So it stays '
     'enclosed from fiber to plate, and eyewear needs optical density 5.3 or more.'))),
     tbl("lso_numbers.py: 400 W, 1070 nm, M² 1.1, f = 254 mm", ["Quantity", "Value"],
         [["Eye exposure limit, 10 s or more", "5.0 mW/cm²"],
          ["Focused spot", "76 µm"],
          ["Peak irradiance at focus", "1.8 × 10⁷ W/cm²"],
          ["Hazard distance, collimated beam", "10.6 km"],
          ["Hazard distance, through the f-theta lens", "162 m"],
          ["Hazard distance, diffuse off powder (ρ 0.5)", "1.13 m"],
          ["Eyewear optical density, direct 400 W", "≥ 5.3"],
          ["Energy before the beam stops, 20 ms relay", "8.0 J"]],
         ["model"] * 8), min_s=9)

beat(S1, "EHS and the Fire Marshal",
     (("EHS has approved the lab's aluminum work; we ask them to confirm it covers FT-1's powder. We also "
     'ask about the oxygen monitor, the cylinders, lockout, and a field evaluation.')),
     lst("Ask EHS and the Fire Marshal (day0/README.md §2)",
         [L("Confirm the approval covers FT-1's powder steps"),
          L("The dust hazard analysis (NFPA 660, 2025)"),
          L("Does the lab's powder reach the 5 lb notice line?", "5 lb", "source"),
          L("A UL 2011 field evaluation before powder?"),
          L("Respirators: required or voluntary; fit tests"),
          L("O₂ sensor height for argon; who bump-tests it"),
          L("Cylinders: does 'double fastened' mean two straps?"),
          L("Lockout: is a locked plug enough?"),
          L("A hot-work permit for laser melting?")]),
     [F("Approval so far", "the lab's aluminum work", "source"),
      F("Powder", "AlSi10Mg first, 20–63 µm", "source"),
      F("Argon needed by", "week 3", "estimate"),
      F("Powder needed by", "week 4", "estimate")],
     "Open with EHS: field evaluation, O₂ sensor height, lockout rule, cylinder restraint", min_s=9)

beat(S1, "Facilities: the laser's own circuit",
     ((('Facilities gets the circuit request: a dedicated 208 or 240 V, 15 A two-pole circuit at the bench, '
     "with a lockable disconnect. The electrician matches the receptacle to the laser's cord."))),
     lst("The request (day0/README.md §3; control/README.md §3)",
         [L("A dedicated two-pole circuit at the bench", "208/240 V, 15 A", "source"),
          L("Breaker no larger than IPG asks", "≤ 20 A", "source"),
          L("Lockable disconnect within reach, marked as the laser's"),
          L("Receptacle: from the laser's cord, on arrival", "gap", "gap"),
          L("Send the chilled-water questions with it")]),
     [F("Laser label", "1/N/PE 200–240 V AC, 10 A, 50/60 Hz", "source"),
      F("Typical draw", "about 1.4 kW", "estimate"),
      F("Needed by", "end of week 2", "estimate"),
      F("In R4939", "no such circuit planned", "source")],
     "Open with Facilities: the laser's 208/240 V two-pole circuit (none planned in R4939)")

# cb154-facility.md, "Power planned in the renovation"; sourcing/2026-12-11-120v-lasers.md (the six NEMA 5-20)
beat(S1, "What the renovation planned in CB 154",
     ("The renovation planned the atomizer's 400 V supply and seven 120 V circuits. Nothing at 208 or 240 V"
     ' for a laser, and all six 20 A instrument circuits are already assigned.'),
     tbl("R4939's electrical sheet E1.0 (cb154-facility.md)", ["Equipment", "Supply", "Circuit"],
         [["Atomizer (induction)", "400 V 3-phase, 32 A", "30 kVA transformer"],
          ["Atomizer's heat exchanger", "230 V, 10 A, Type F", "1PA-3,5 (two-pole)"],
          ["Planned 120 V metal printer", "120 V, NEMA 5-20", "1PA-12"],
          ["Particle sizer", "120 V, NEMA 5-20", "1PA-14"],
          ["Tensile tester", "120 V, NEMA 5-20", "1PA-10"],
          ["Glovebox", "120 V, NEMA 5-20", "1PA-16"],
          ["Explosion-proof vacuum", "120 V, NEMA 5-20", "1PA-4"],
          ["Dehumidifier", "120 V, NEMA 5-20", "1PA-18"],
          ["Counter", "120 V, GFCI", "1PA-20"],
          ["FT-1's laser", "none planned", "—"]],
         ["source"] * 9 + ["gap"]), min_s=11)

beat(S1, "Three ways to get the laser's circuit",
     (("Three ways: reuse the atomizer heat exchanger's two-pole circuit, which may be unused; add a new one"
     " from the same panel; or a small panel off the atomizer's transformer, Facilities' call.")),
     lst("Options (cb154-facility.md)",
         [L("1. Reuse 1PA-3,5 if its Type F receptacle is unused"),
          L("   change the receptacle, confirm the breaker"),
          L("2. A new two-pole circuit from panel 1PA"),
          L("3. A small panel on the transformer's secondary", "400Y/231 V", "source"),
          L("   about 8 kVA spare of its 30 kVA", "8 kVA", "estimate")]),
     [F("Panel 1PA", "most likely 208Y/120 V", "estimate"),
      F("Across two poles", "208 V", "estimate"),
      F("Atomizer's share", "about 22 of 30 kVA", "estimate"),
      F("Who decides", "Facilities (a revision to R4939)", "source")],
     "Open with Facilities: is 1PA-3,5 unused? 1PA's voltage, spare spaces, the breaker on 3,5")

beat(S1, "Chilled water: the questions that decide it",
     ('The chilled-water questions go with it. The first seven decide between a building-water loop and a '
     'chiller: spare flow, supply temperature, pressure, shutdowns, the tap point, and who makes the '
     'tie-in.'),
     lst("Questions 1–7 (day0/chilled-water-questions.md)",
         [L("1. Spare flow while the atomizer runs", "3–8 L/min", "source"),
          L("2. Supply temperature, summer and winter"),
          L("3. Minimum return temperature or ΔT"),
          L("4. Supply-to-return pressure at the branch", "≥ 0.1 bar", "source"),
          L("5. Plant shutdowns, notice, winter operation"),
          L("6. The tap point: upstream of the atomizer's valves?"),
          L("7. Who makes the tie-in; work order, time, cost")]),
     [F("Atomizer draws", "15 L/min, 10 kW", "source"),
      F("Laser loop, full load", "up to 2.5 kW", "model"),
      F("Questions 8–12", "materials, treatment, metering, HVAC", "source"),
      F("Answered", "none", "gap")],
     "Open with Facilities: chilled-water questions 1–7, none answered", min_s=8)

beat(S1, "Measure the room before ordering",
     ((('Then measure the room, because the design assumes it: the wall behind the bench, the slab, whether '
     "it's at grade, the doorway, and where the atomizer stands."))),
     lst("Measure on site (cb154-facility.md; fixturing.md §7)",
         [L("The receptacle, the wall space beside it, the route"),
          L("The wall behind the bench", "146 mm assumed", "estimate"),
          L("What the enclosure's walls are made of", "gap", "gap"),
          L("The slab's thickness and strength", "2,500 psi assumed", "estimate"),
          L("Is CB 154 at grade? (sets the earthquake load)", "gap", "gap"),
          L("The strip doors' size", "4 × 7 ft drawn", "estimate"),
          L("The atomizer's place and its valves' height", "gap", "gap"),
          L("Floor space under the bench", "gap", "gap")]),
     gap="Not measured: wall, slab, grade, doorway, atomizer position (all assumed)", min_s=9)

beat(S1, "The gates, and when each must close",
     ((('In the mock schedule, the LSO and circuit A close by week 2, so the laser is checked inside its '
     '30-day return window. Argon needs EHS by week 3, powder by week 4.'))),
     tbl("execution-plan.md §4.5 (mock schedule)", ["Gate", "Needed for", "By"],
         [["LSO: registration, SOP, Class 1 plan", "the laser's first emission (S2)", "end of week 2"],
          ["Facilities: circuit A, 208/240 V", "the laser's emission check", "end of week 2"],
          ["Water: loop or chiller", "the laser's first emission", "before S2"],
          ["EHS: O₂ alarm, argon, cylinders", "the first argon flow", "week 3"],
          ["EHS, Fire Marshal: dust analysis, permit", "the first powder", "week 4"],
          ["The laser's return window", "closes 30 days after delivery", "about week 6"]],
         ["estimate"] * 6), min_s=8)

# --- moving in ---------------------------------------------------------------------------------------------
S2 = "Moving in"
L1 = PARTS["L1"]
beat(S2, "What comes into the room",
     (f"Loaded, the bench carries about {ASSY['M']:.0f} kg. The heaviest single piece is the laser, about 50"
     f" kg, which arrives by freight in a 100 lb crate."),
     tbl("On the bench (stability.json, ft_stability.py)", ["Item", "Mass"],
         [["Bench, with a lower shelf (est.)", f"{item_kg('bench'):.1f} kg"],
          ["IPG laser, 6U chassis; crate 26 × 30 × 16 in.", f"{item_kg('IPG laser'):.0f} kg"],
          ["Machine: gantry, base frame, box, head, stages", f"{item_kg('machine'):.0f} kg"],
          ["Control cabinet on its stand and table", f"{item_kg('control cabinet'):.1f} kg"],
          ["PC", f"{item_kg('PC'):.0f} kg"],
          ["Gas panel", f"{item_kg('gas panel'):.0f} kg"],
          ["Trace O₂ analyzer", f"{item_kg('trace O2'):.0f} kg"],
          ["Fiber mast, boom, drop and reel", f"{item_kg('fiber mast'):.1f} kg"],
          ["All of it", f"{ASSY['M']:.1f} kg ({ASSY['M'] / 0.45359237:.0f} lb)"]],
         ["estimate", "source", "estimate", "model", "estimate", "estimate", "estimate", "model", "model"]),
     [F("Laser crate", "100 lb, 26 × 30 × 16 in.", "source"),
      F("Laser freight", "LTL, $300–600", "estimate"),
      F("Heaviest lift", "the laser, about 50 kg", "source"),
      F("Lift plan", "none in the repo", "gap")],
     "Not planned: how the 50 kg laser is lifted onto the 36 in. bench", min_s=10)

beat(S2, "Where everything stands",
     ((('In plan: the bench 146 mm off the wall, the laser at the left, the machine in the middle, the '
     'cabinet and PC at the right, and the cooling skid below the laser.'))),
     img(f"{A}/plan-overview.png"),
     [F("Bench top", "72 × 36 in. (1829 × 914 mm)", "source"),
      F("Top height", "36 in. (914 mm)", "source"),
      F("Wall gap", "146 mm (WALL_Y 700, assumed)", "estimate"),
      F("Skid tray", "24 × 36 in., on the floor", "source"),
      F("Positions", "centers of mass, ft_stability.py", "model")],
     "Not measured: the wall's position behind the bench")

# --- the bench and its anchors -----------------------------------------------------------------------------
S3 = "Bench and anchors"
B1 = PARTS["B1"]
beat(S3, "The bench: a 72 × 36 in. maple-top bench",
     (('The bench is a 72 by 36 inch production bench: a maple top on bolted steel legs, with leveling '
     'glides and anchoring listed. The legs are set at 36 inches.')),
     img(f"{A}/bench-b1.png"),
     [F("Bench", f"Global Industrial 606987BL (B1)", "source"),
      F("Top", "1-3/4 in. maple butcher block", "source"),
      F("Legs", "2 in. square, 14 ga, bolted", "source"),
      F("Height", "30–42 in.; set at 36 in.", "source"),
      F("Rating", "5,000 lb, evenly spread", "source"),
      F("Cost", money(B1["unit_low"]) + " (read 2026-12-12)", "source")])

beat(S3, "Assemble and level the bench",
     ("Assemble it by the maker's sheet, which the repository doesn't have yet. The gas lines are drawn to the "
      "36 inch height. Then level the top on its four glides, along and across."),
     lst("B1, step by step", [
         L("Unbox; count the legs, rails and bolts", "maker's list", "gap"),
         L("Bolt the legs to the top rails and lower rails"),
         L("Set every leg at the same hole", "36 in.", "source"),
         L("Top on, screwed to the frame by the maker's sheet"),
         L("Lower shelf (B3781742): only if the floor allows", "not counted", "source"),
         L("Stand it in place, back edge to the wall", "146 mm", "estimate"),
         L("Level along and across on the glides, 24 in. level", "tolerance not set", "gap"),
         L("Chapter 3 levels the frame on top", "about 0.5 mm/m", "estimate")]),
     [F("Height", "914.4 mm, the gas lines' floor drop", "source"),
      F("Glides", "1/2-13 stud, Ø2 in. pad", "source"),
      F("Tools", "per the maker's sheet", "gap"),
      F("Who", "two people", "estimate"),
      F("Time", "about 1.5 h", "estimate")],
     "Not in the repo: the bench's assembly sheet and torques, and a level tolerance for its top")

beat(S3, "Why the bench must be anchored",
     (f"Provo is in seismic design category D. At about {ASSY['M'] / 0.45359237:.0f} pounds, the loaded "
     f"bench is over the code's 400 pound exemption, and unanchored it overturns in the design earthquake."),
     tbl("ft_stability.py: the loaded bench, unanchored", ["Check", "Margin"],
         [["10° tilt, doors closed", m("machine on its bench", "10 deg tilt, doors closed")],
          ["10° tilt, doors and lid open", m("machine on its bench", "10 deg tilt, doors and lid")],
          ["250 N push at 2 m (IEC 61010-1 7.4)", m("machine on its bench", "push 250 N")],
          ["Sliding under that push", m("machine on its bench", "sliding")],
          ["ASCE 7-22 13.1.4: 400 lb exemption", m("machine on its bench", "ASCE 7 13.1.4")],
          ["Design earthquake: overturning", m("machine on its bench", "earthquake, unanchored")]],
         ["model"] * 6),
     [F("Site", "Provo: SDS 1.05, category D", "source"),
      F("Loaded bench", f"{ASSY['M']:.0f} kg, CoM 1005 mm up", "model"),
      F("Seismic force", f"Fp {ASSY['Fp']:.0f} N (0.315 W)", "model"),
      F("Friction", "may not count (ASCE 7 13.4)", "source")],
     min_s=8)

B7 = PARTS["B7"]
beat(S3, "B7: four anchor clips into the slab",
     (('Four steel angle clips sit under the bench, one inside each leg. A bolt goes through the leg and the'
     ' clip, and an anchor goes through the clip into the slab.')),
     img(f"{A}/clip-b7.png"),
     [F("Clips", "4 × 3 × 3 × 3/8 in. A36 angle, 2-1/2 in. wide", "source"),
      F("Leg bolts", "4 × 3/8-16 × 4 in., nylon-insert nuts", "source"),
      F("Anchors", "4 × Titen HD 3/8 × 3 in., 2-1/2 in. deep", "source"),
      F("Tools", "hammer drill; 9/16 in. socket", "estimate"),
      F("Torque", "not given in the repo", "gap"),
      F("Cost", money(B7["unit_low"], B7["unit_high"]), "estimate")],
     "Open with EHS: confirm the anchoring. Drill size and depth are not in the repo")

beat(S3, "B7, step by step",
     (('With the bench level in place: clip to the leg, mark, drill the leg and the slab, set the anchor, '
     "bolt the leg. The maker's drilling and torque figures are a gap.")),
     lst("Fitting B7 (ef_fixture.bench_floor_anchors)", [
         L("Bench level, in its final place"),
         L("Clip on the floor, against the leg's inner face"),
         L("Mark the leg bolt through the slot", "55 mm up", "model"),
         L("Mark the anchor hole", "47.5 mm from the face", "model"),
         L("Drill the leg; is it pre-drilled?", "gap", "gap"),
         L("Drill the slab per Simpson's instructions", "gap", "gap"),
         L("Drive the anchor through the clip", "2-1/2 in. deep", "source"),
         L("Bolt through the leg: spacers, nylon-insert nut"),
         L("Check: still level; anchors snug", "no torque given", "gap")]),
     [F("Anchors", "Titen HD THD37300H", "source"),
      F("Concrete", "cracked, 2,500 psi (assumed)", "estimate"),
      F("Who", "per EHS and Facilities", "gap"),
      F("Time", "about 1.5 h", "estimate")],
     min_s=9)

beat(S3, "Anchored, the bench passes",
     ('Anchored, the margin is about 3 at ground level. If the room were at roof level it would fall to '
     '1.04, so check that CB 154 is at grade.'),
     tbl("ft_stability.py: the anchored bench (B7)", ["Check", "Demand", "Margin"],
         [["Anchors at grade, each", "T 467 N, V 305 N", m("machine on its bench", "earthquake, 4 x 3/8")],
          ["Anchors if at roof level", "T 1553 N, V 731 N", m("machine on its bench", "the same anchors")],
          ["The clip's floor leg, bending", "61 MPa", m("machine on its bench", "the clips (B7)")],
          ["The clip's bolt, bearing on the leg", "1716 N", m("machine on its bench", "the clip's bolt")]],
         ["model"] * 4),
     [F("Anchor, seismic", "1868 N allowable, each", "source"),
      F("At grade?", "assumed, not checked", "gap"),
      F("Slab thickness", "not measured", "gap")],
     "Not checked: whether CB 154 is at grade, and the slab's thickness")

B8 = PARTS["B8"]
beat(S3, "B8: threaded inserts in the maple top",
     ("Brass threaded inserts go into the maple where the laser's chocks will screw down, rated with the "
     "maker's lower, mahogany pull-out figure."),
     lst("B8 (parts.csv)", [
         L("E-Z Lok E-Z Knife 400-4: 1/4-20, brass", "25-pack", "source"),
         L("A pack for #10-24", "estimate", "estimate"),
         L("Pull-out in mahogany", "700 lb", "source"),
         L("Pull-out in white oak", "1,215 lb", "source"),
         L("Where: around the laser's footprint (B4's screws)")]),
     [F("Cost", money(B8["unit_low"], B8["unit_high"]), "estimate"),
      F("Inserts", "8 × 1/4-20, 4 × #10-24 (B4's screws)", "source"),
      F("Tool", "per E-Z Lok's instructions", "gap"),
      F("Time", "20 min", "estimate")])

# --- holding the machine to the bench ----------------------------------------------------------------------
S4 = "Held to the bench"
beat(S4, "The frame's fixings, as the build reaches them",
     (("These fixings go in during chapter 3. One to catch: version 4's procedure still screws the front "
     'posts down with wood screws. Issue 409 replaced those with thick plates.')),
     tbl("Issue 409's fixings (parts.csv B2–B10)", ["Line", "What", "Cost"],
         [["B2", "front-post foot plates", part_cost("B2")],
          ["B3", "base-frame hold-downs", part_cost("B3")],
          ["B4", "laser chocks", part_cost("B4")],
          ["B5", "fiber mast base and wall tie", part_cost("B5")],
          ["B6", "argon stand anchors, second restraint", part_cost("B6")],
          ["B9", "cabinet stand and table plates", part_cost("B9")],
          ["B10", "base-frame knee braces", part_cost("B10", 2)],
          ["B1–B10", "all, a machine", "$1,707–2,162"]],
         ["estimate", "estimate", "estimate", "estimate", "estimate", "estimate", "source", "source"]),
     gap="Conflict: v4's procedure (S1-031, S1-181) still has round 3's L feet on #10 wood screws", min_s=9)

beat(S4, "B2: front-post foot plates",
     (('Each front post stands on a five-eighths inch aluminum plate, bolted through the top. A flat-head '
     'screw pulls the post down, and two brackets tie its sides.')),
     lst("B2, a post", [
         L("Plate: 5/8 in. 6061-T651, 150 × 130 mm", "1 a post", "source"),
         L("Drill the top through the plate's 4 holes", "9 mm", "model"),
         L("M8 × 80 class 8.8 bolts, fender washers, lock nuts", "4", "source"),
         L("M12 × 35 flat head up into the post's end tap", "1", "source"),
         L("30-4302 brackets on the post's sides, M6 × 16", "2", "source"),
         L("Torque", "snug; none given", "estimate")]),
     [F("Tools", "13 mm wrench and socket; 8 mm hex key", "source"),
      F("Bracket screws", "4 mm hex key (M6 button head)", "estimate"),
      F("Cost", part_cost("B2"), "estimate"),
      F("Time", "about 40 min for both", "estimate")])

beat(S4, "B3: the base rails held down",
     ('Six M6 screws come up through the top into T-nuts in the base rails, three a rail. Before this, the '
     'base frame stood loose on the bench.'),
     lst("B3 (ef_fixture.base_rail_bolts)", [
         L("Drill 6 holes through the 44 mm top at the rails", "6.6 mm", "estimate"),
         L("Drop a 13117 T-nut into each rail's bottom slot", "6", "source"),
         L("M6 × 60 socket head up through the top, fender washer", "6", "source"),
         L("Positions along each rail from the frame's center", "−250, 0, +250 mm", "model"),
         L("Torque", "snug; none given", "estimate")]),
     [F("Tool", "5 mm hex key (M6 socket head)", "source"),
      F("Access", "from under the top", "source"),
      F("Cost", part_cost("B3"), "estimate"),
      F("Time", "30 min", "estimate")])

beat(S4, "B10: knee braces on the support posts",
     ((("Two knee braces go on each short support post. They stiffen the frame's sway from 18 to 32 Hz, but "
     'not the mode where the head moves against the bed.'))),
     lst("B10 (parts.csv; ft_fixture.py)", [
         L("80/20 30-2565 45° supports, 2 a post", "8", "source"),
         L("Each: 2 × M8 × 16 socket head, washers, 13025 T-nuts", "16 screws", "source"),
         L("Upper frame's sway on its base, rigid bench", "18 → 32 Hz", "model"),
         L("First head-against-bed mode, rigid bench", "48.3 → 46.5 Hz", "model")]),
     [F("Tool", "6 mm hex key (M8 socket head)", "source"),
      F("Cost", part_cost("B10", 2), "source"),
      F("Torque", "snug; none given", "estimate"),
      F("Time", "30 min", "estimate")])

B9 = PARTS["B9"]
beat(S4, "B9: plates under the cabinet's stand and table",
     ("Four half-inch plates carry the cabinet's stand and table, bolted through the top. Fit them and "
     'build the table before the cabinet goes on: unbolted, a push would tip it.'),
     img(f"{A}/plan-b9.png"),
     [F("Plates", "4 × 1/2 in. 6061-T651, 129 × 90 mm", "source"),
      F("Through-bolts", "12 × M8 × 80, class 8.8", "source"),
      F("Brackets", "7 × 30-4302, 4 × 30-4336", "source"),
      F("Unbolted, 86 N push", m("control cabinet on its stand", "push 86 N at its top, door open, not"), "model"),
      F("Bolted, far bolt", "10 N, margin 748", "model"),
      F("Cost", money(B9["unit_low"], B9["unit_high"]), "estimate")])

beat(S4, "The laser onto the bench",
     (("The laser goes at the left end, its back to the wall, where its lines leave. At about 50 kg it's a "
     "two-person lift, and there's no lifting plan yet.")),
     img(f"{A}/plan-laser.png"),
     [F("Laser", "6U 19 in. chassis, water-cooled", "source"),
      F("Body", "448 × 497 × 266 mm", "source"),
      F("Mass", "about 50 kg", "source"),
      F("Place", "left end, 11 mm in from the edge", "model"),
      F("Lift", "two people or a lift table", "estimate")],
     "Not planned: lifting the 50 kg laser onto the bench")

beat(S4, "B4: six chocks around the laser",
     (("Six angle chocks surround the chassis, 2 mm off it, screwed into the inserts. They don't clamp it, "
     'so it lifts straight out, but they stop it sliding in an earthquake.')),
     lst("B4 (ef_fixture.laser_chocks)", [
         L("6061 angle, 2 × 2 × 1/4 in., 80 mm long", "4", "source"),
         L("6061 angle, 1 × 1 × 1/8 in., 80 mm long", "2", "source"),
         L("1/4-20 × 3/4 button heads into B8", "8", "source"),
         L("#10-24 × 5/8 button heads into B8", "4", "source"),
         L("Gap to the chassis, each chock", "2 mm", "source"),
         L("Check: the chassis lifts straight out")]),
     [F("Tools", "5/32 in. and 1/8 in. hex keys", "source"),
      F("No chocks, earthquake", m("IPG laser", "earthquake, no chocks"), "model"),
      F("Chocked, upper bound", m("IPG laser", "earthquake, the six"), "model"),
      F("Cost", part_cost("B4"), "estimate"),
      F("Time", "30 min", "estimate")])

beat(S4, "Stiffness on this bench: under 60 Hz",
     (('One result fails: on this bench, the head-against-bed mode is about 34 Hz, against a 60 Hz minimum. '
     'We build as drawn for the first coupons, and tap-test it in chapter 6.')),
     img(f"{REL}/analysis/out/fea/struct-fixture-summary.png"),
     [F("Minimum", "60 Hz, head against bed", "source"),
      F("As drawn, anchored bench", "33.7 Hz", "model"),
      F("As drawn, rigid base", "46.5 Hz", "model"),
      F("Best on this bench", "56.5 Hz: welded steel, 2 in. plate", "model"),
      F("Passes", "welded steel on a rigid stand, 70.1 Hz", "model"),
      F("Fans' and pump's band", "23–40 Hz", "source")],
     "Below the 60 Hz minimum on this bench (33.7 Hz). Decision 9's fix isn't priced", min_s=10)

# --- the fiber mast ----------------------------------------------------------------------------------------
S5 = "Fiber mast"
beat(S5, "The fiber mast, as first drawn",
     (('The mast carries the fiber up and over to the head, with the spare on a reel. As first drawn it '
     'stood on two wood screws, and swayed at about 2 Hz.')),
     lst("L12 as drawn before issue 409", [
         L("80/20 30-3030 mast, boom and drop", "L12", "source"),
         L("The fiber's high run above the bench", "1139.7 mm", "model"),
         L("The fiber's route, laser to collimator", "1869.3 mm", "model"),
         L("Spare on the reel, slack", "3.1 m of 5 m", "model"),
         L("Foot: 2 brackets, one #10 wood screw each", "", "source"),
         L("250 N push at 2 m, a screw", "5430 vs 1530 N", "model"),
         L("First mode", f"{mast_first('drawn_h8_6'):.1f} Hz", "model")]),
     [F("Push margin", m("fiber mast, as drawn", "250 N push"), "model"),
      F("Mast mass", f"{item_kg('fiber mast'):.1f} kg with the reel", "model"),
      F("Cost, L12", part_cost("L12"), "estimate")])

B5 = PARTS["B5"]
beat(S5, "B5: the mast's base plate",
     ('Now it stands on a half-inch plate bolted through the top, with a flat head pulling the mast down '
     'and two more brackets on its sides.'),
     lst("B5, the foot (ef_fixture.mast_base)", [
         L("Plate: 1/2 in. 6061-T651, 152 × 145 mm, tapped", "1", "source"),
         L("M8 × 80 through the top, washers, lock nuts", "4", "source"),
         L("M8 × 25 flat head up into the mast's end", "1", "source"),
         L("30-4302 brackets with 13117 T-nuts", "2 more", "source"),
         L("Torque", "snug; none given", "estimate")]),
     [F("Tools", "13 mm wrench; 5 mm hex key", "source"),
      F("Push, a bolt", m("fiber mast on its base plate", "the same push"), "model"),
      F("Mast bending at its foot", m("fiber mast on its base plate", "the same push: the mast"), "model"),
      F("Time", "30 min", "estimate")])

beat(S5, "B5: the wall tie, the drop tie and the reel disc",
     (("A strut channel on the wall and a steel angle tie back the boom's end; two screws stop it twisting. "
     'A drop tie and a thicker reel disc close the frame.')),
     lst("B5's wall tie (ef_fixture.boom_wall_tie), and L12 as fixed by issue 409", [
         L("Unistrut P1000 channel on the wall", "300 mm", "source"),
         L("Wall anchors, 3/8 in.: type not chosen", "2", "gap"),
         L("Steel angle, 2 × 2 × 1/4 in., to the boom's end", "60 mm wide", "source"),
         L("1/2-13 bolts into P1010 spring nuts", "2", "source"),
         L("M6 screws into the boom's top slot (holds yaw)", "2", "source"),
         L("Drop tie: 30-3030, one bracket an end", "1", "source"),
         L("Reel disc: 1/4 in. 5052, on 4 × M6", "was 3 mm", "source"),
         L("Spare fiber's inside radius on the reel", "162 mm", "model"),
         L("IPG's bend radius: slack / under tension", "100 / 200 mm", "source")]),
     [F("Wall", "146 mm behind the bench (assumed)", "estimate"),
      F("No wall there", "a floor post takes the channel", "source"),
      F("Without the yaw hold", f"{mast_first('fixed409_noyaw_h8_6'):.1f} Hz first mode", "model"),
      F("Tools", "3/4 in. wrench; 4 and 3 mm hex keys", "estimate"),
      F("Cost, B5", money(B5["unit_low"], B5["unit_high"]), "estimate"),
      F("Time", "about 45 min", "estimate")],
     "Not known: the enclosure wall's material, so the wall anchors aren't chosen", min_s=9)

beat(S5, "The mast's modes, fixed",
     (f"With all four changes, the first mode rises from about 2 Hz to about "
     f"{mast_first('fixed409_h8_6'):.0f}. It's the reel flapping, in the fans' band, which matters little: "
     f"the mast carries fiber, not the beam."),
     img(f"{REL}/analysis/out/fea/struct-mast-fixed409-modes.png",
         "First mode 2.3 Hz as drawn; 5.9 on the plate alone; 14.1 tied at the top; 33.6 Hz with all four (model)",
         full=True),
     gap="Not done: damping the reel or moving it to the wall (33.6 Hz, in the fans' band)")

# --- the argon stand ---------------------------------------------------------------------------------------
S6 = "Argon stand"
B6 = PARTS["B6"]
beat(S6, "B6: the argon stand anchored",
     (('The argon stand stood loose and tipped under a push. Four anchors, set three and a quarter inches '
     'deep, now hold it, and chains restrain each cylinder. Chapter 4 connects the gas.')),
     tbl("ft_stability.py: the argon stand", ["Case", "Margin"],
         [["Loose: 10° tilt", m("argon cylinder stand, loose", "10 deg tilt")],
          ["Loose: 250 N push at its top", m("argon cylinder stand, loose", "push 250 N")],
          ["Anchored: the same push", m("argon cylinder stand, 4 x", "the same push")],
          ["Earthquake at grade", m("argon cylinder stand, 4 x", "earthquake, at grade")],
          ["Upper bound, 2-1/2 in. embedment", m("argon cylinder stand, 4 x", "earthquake, upper bound, 2-1/2")],
          ["Upper bound, 3-1/4 in. (specified)", m("argon cylinder stand, 4 x", "earthquake, upper bound, 3-1/4")],
          ["BYU: each cylinder double fastened", m("argon cylinders", "BYU, fixed")]],
         ["model"] * 7),
     [F("Anchors", "4 × Titen HD 3/8 × 4 in., 3-1/4 in. deep", "source"),
      F("Stand's holes", "0.406 in. drilled out to 1/2 in.", "source"),
      F("Second restraint", "3/16 in. chain, 2 snap hooks a cylinder", "source"),
      F("Cost", money(B6["unit_low"], B6["unit_high"]), "estimate")],
     "Open with EHS: the stand (B6), wall brackets (S22) or R4939's racks?", min_s=9)

# --- building chilled water --------------------------------------------------------------------------------
S7 = "Chilled water"
beat(S7, "Building chilled water for the laser",
     ('Next, the water.'),
     title("Building chilled water for the laser",
           "A closed loop of its own, on the chilled water that feeds the atomizer, if Facilities agrees"))

beat(S7, "Why the laser needs water",
     ((("FT-1's listed laser is water-cooled. It sheds up to one and a half kilowatts into water at 21 to 25 "
     '°C, and the scan head and beam dump need water too.'))),
     lst("The water loads (cooling/README.md §1; parts.csv L1)", [
         L("Laser: water in and out on its rear block", "1.0–1.6 kW", "estimate"),
         L("Laser inlet, above the dew point", "21–25 °C", "source"),
         L("Laser: pressure; flow", "1.5–3.5 bar; ≥ 3.5 L/min", "source"),
         L("Scan head (hurrySCAN 25)", "60–190 W, 5 L/min", "estimate"),
         L("Beam dump, power checks only", "400–500 W, 2 L/min", "estimate"),
         L("Loop sized for", "2.5 kW at 11.5 L/min", "model")]),
     [F("Laser", "YLR-400-SM-EOS (L1), 6U", "source"),
      F("Cooling", "water: no fans or vents", "source"),
      F("cooling.py's FT-1", "the air-cooled 300 W laser", "source")],
     "Conflict: cooling.py sizes FT-1 for the air-cooled 300 W laser; parts.csv's FT-1 has the water-cooled L1")

beat(S7, "Loop or chiller: the decision",
     (('A loop on building chilled water costs about $4,000 to $5,500 and needs no new circuit. A chiller '
     'costs about $2,000 to $4,500 and needs one. The parts list still counts the chiller.')),
     tbl("cooling/README.md §3.1 (with the Facilities work each needs)", ["", "Building loop", "Chiller (CW-6000DN)"],
         [["Cost", "$4,000–5,500", "$2,000–4,500"],
          ["New circuit", "none", "120 V, 20 A, dedicated"],
          ["Heat into the room", "0.3 kW", "1.9–2.5 kW"],
          ["Lead time", "days, plus Facilities' tie-in", "days, plus the circuit"],
          ["If the building water stops", "safe stop in 1.6–2.9 min", "no effect"],
          ["In parts.csv for FT-1", "L10w, quantity 0", "L10, $1,000–2,500"]],
         ["estimate", "source", "model", "estimate", "model", "source"]),
     gap="Open with Facilities: the loop or the chiller (parts.csv counts L10; the loop L10w is at 0)", min_s=9)

beat(S7, "Why not the atomizer's own loop",
     (("Why not share the atomizer's loop? It runs only with the atomizer, a leak on our side would trip it,"
     " and it's the maker's system. So FT-1 gets its own tee.")),
     lst("cooling/README.md §2.1", [
         L("Runs only while the atomizer runs: its SOP shuts it"),
         L("Low level shuts the whole atomizer down"),
         L("Its flow sensor trips under 2 L/min", "2 L/min", "source"),
         L("The maker's system, under its warranty"),
         L("Set for the atomizer, not IPG's 21–25 °C", "21–25 °C", "source"),
         L("So: our own tee, upstream of the atomizer's valves")]))

beat(S7, "The loop, end to end",
     (('Building water passes a strainer, valves and a plate heat exchanger. On the other side, a pump '
     'drives distilled water through the exchanger to the laser, the head and the dump.')),
     img(f"{A}/loop-overview.png"),
     [F("Loop held at", "22 °C", "source"),
      F("Design load", "2.5 kW", "model"),
      F("Loop flow", f"{SEC['flow_lpm']} L/min", "model"),
      F("Building water, full load", f"{DES['prim_lpm']} L/min at 7 °C", "model"),
      F("Parts", f"{sum(1 for r in LOOP.values() if float(r['qty'] or 0) > 0)} bought lines, about $3,500", "source"),
      F("Building water", "never enters the laser", "source")])

beat(S7, "Step 1: Facilities' tie-in",
     ("Facilities makes the tie-in: a tee with two ball valves on each line, upstream of the atomizer's own"
     " valves, so closing those after a run leaves the laser's water on."),
     img(f"{A}/loop-tie.png"),
     [F("Tee", "3/4 in., 2 ball valves each line", "source"),
      F("Where", "upstream of the atomizer's valves", "source"),
      F("Atomizer's valves", "hand-set 20–30° open: untouched", "source"),
      F("Who", "Facilities, or the lab from their valves", "gap"),
      F("Cost", "$500–2,000 allowance", "estimate")],
     "Open with Facilities: who makes the tie-in, the work order, time and cost (question 7)")

beat(S7, "Step 2: the line to the skid",
     (('About 9 meters of three-quarter inch line runs each way to the skid. The water can be 5.5 °C, so 13 '
     'mm of foam keeps the surface dry up to 70 percent humidity.')),
     img(f"{REL}/img/cad-cooling.png", "Route from the atomizer's valves to the skid (layout assumed)"),
     [F("Length", f"{ROUTE['supply_m']} m supply, {ROUTE['return_m']} m return", "model"),
      F("Pipe", "3/4 in. PEX, or copper if required", "estimate"),
      F("Insulation", "13 mm elastomeric foam, about 60 ft", "source"),
      F("Surface, 5.5 °C water", "20.0 °C with 13 mm (bare: sweats)", "model"),
      F("Line loss", "0.02 bar over 17 m", "model")],
     "Open with Facilities: PEX or copper, backflow, insulation (question 8). PEX fittings not chosen")

beat(S7, "Step 3: the skid on its drip tray",
     ("The skid stands on a drip tray on the floor under the laser, off the bench, so the pump doesn't "
     'shake the machine. A leak probe lies in the tray.'),
     img(f"{REL}/img/cad-cooling-skid.png", "The skid (cad/ft_cooling.py): tank, pump, filter, exchanger, valve train"),
     [F("Tray", "24 × 36 × 4.75 in., 18 gal", "source"),
      F("Leak detector", "24 V, two contacts", "source"),
      F("Base", "HDPE or plywood board", "estimate"),
      F("Place", "on the floor, off the bench", "source"),
      F("Cost", f"tray {loop_cost('W26')}, detector {loop_cost('W27')}", "source")])

beat(S7, "Building side 1: valve, strainer, solenoid",
     ('In fitting order: a ball valve, a strainer, then a normally closed solenoid that shuts whenever the '
     'loop stops or the leak probe trips. Every thread gets PTFE tape.'),
     img(f"{A}/loop-b1.png"),
     [F("Ball valves", "3/4 in. full port, lead-free brass", "source"),
      F("Strainer", "Watts LF777SI, 3/4 in., 20 mesh", "source"),
      F("Solenoid", "Burkert 6213, 1/2 in., NC, 24 V DC", "source"),
      F("Solenoid lead time", "made to order: weeks", "source"),
      F("In-stock fallback", "ASCO 8210G002, if the tap gives 0.35–0.5 bar", "source"),
      F("Sealant", "PTFE tape", "source")],
     "Conflict: the ASCO fallback needs 0.35 bar (README) or 0.5 bar (parts-loop.csv)")

beat(S7, "Building side 2: the flow cap and control valve",
     ('Next, a globe valve set once to cap our draw at 8 L/min, so the atomizer keeps its share. Then the '
     'control valve, which holds the loop at 22 °C.'),
     img(f"{A}/loop-b2.png"),
     [F("Globe valve", "1/2 in. brass: caps the draw at 8 L/min", "estimate"),
      F("Control valve", "Belimo B209, 1/2 in., Cv 0.8", "source"),
      F("Actuator", "Belimo CQB24-SR-R, 24 V, 0–10 V", "source"),
      F("Opening at design", f"{PRIM[2]['valve_kv_pct']:.0f}–{PRIM[0]['valve_kv_pct']:.0f} % of its Kv", "model"),
      F("Least tap pressure", f"{PRIM[0]['min_tap_bar']:.2f} bar ({PRIM[3]['min_tap_bar']:.2f} at half U)", "model")])

beat(S7, "Building side 3: exchanger, rotameter, check valve",
     (('Then the plate heat exchanger, a rotameter for the building flow, and a check valve on the return. '
     'Two ball valves allow back-flushing. Wrap it all in foam.')),
     img(f"{A}/loop-b3.png"),
     [F("Exchanger", "Duda B3-12A, 40 plates, 0.48 m²", "source"),
      F("Ports; rating", "3/4 in. NPT; 10 bar", "source"),
      F("Plates", "304 (parts-loop.csv) or 316 (README)?", "gap"),
      F("Rotameter", "Dwyer VFB, 0.6–5 gpm", "source"),
      F("Check valve", "3/4 in. brass spring check", "estimate"),
      F("Back-flush", "2 ball valves around the exchanger", "source")],
     "Conflict: the plates are 304 stainless in parts-loop.csv, 316 in the README and the Facilities letter")

beat(S7, "Loop side 1: tank, level switch, pump",
     ('On the loop side, a 5 gallon tank with a low-level float switch feeds a rotary-vane pump, which '
     'makes about 12 L/min at a little over 2 bar.'),
     img(f"{A}/loop-l1.png"),
     [F("Tank", "5 gal closed-top HDPE, 2 × 1/2 in. bulkheads", "source"),
      F("Bulkheads", "not confirmed with the tank", "gap"),
      F("Level switch", "Madison M5600 float, 316 stainless", "source"),
      F("Pump", "Procon rotary vane, 190 gph", "source"),
      F("Motor", "1/4 hp, 115 V, 5.0 A, V-band clamp", "source"),
      F("Pump output", f"{SEC['pump_bar']} bar, {SEC['pump_lpm_at_p']} L/min", "model")])

beat(S7, "Loop side 2: bypass, relief, gauges",
     ('A bypass valve returns the surplus to the tank and sets the pressure, and a relief valve at 3.1 bar '
     "keeps it under the laser's and the head's limits."),
     img(f"{A}/loop-l2.png"),
     [F("Bypass", "Procon 10820, back to the tank", "source"),
      F("Its range", "not read: must reach 30 psi", "gap"),
      F("Relief", f"Watts 530C, set {SEC['relief_set_bar']} bar (45 psi)", "estimate"),
      F("Limits", "laser 3.5 bar, head 4 bar", "source"),
      F("Gauges", "2 × 0–100 psi, liquid-filled", "source")],
     "Not checked: the bypass valve's range (it must reach down to 30 psi)")

beat(S7, "Loop side 3: filter, sensor, controller",
     ('Then a 5 micron filter, covered against algae, the exchanger, and a platinum sensor feeding the '
     'controller: 22 °C, with fail-safe alarms at 20.5 and 25.5 °C.'),
     img(f"{A}/loop-l3.png"),
     [F("Filter", "10 in. housing, 5 µm cartridge, covered", "source"),
      F("Sensor", "Pt100, 1/4 in. NPT, after the exchanger", "estimate"),
      F("Controller", "SOLO SL4848-LR PID", "source"),
      F("Set point", "22 °C", "source"),
      F("Alarm 1, low", "20.5 °C, fail-safe", "source"),
      F("Alarm 2, high", "25.5 °C, fail-safe", "source")])

beat(S7, "Loop side 4: the manifold and three branches",
     ("The manifold feeds three branches. The laser's and the head's each have a flow switch and a "
     "rotameter; the dump's has a needle valve and its own meter."),
     tbl("The branches (cooling.py; cooling-route.json)", ["Branch", "Flow", "Switch", "Hose, each way"],
         [["Laser", f"{SEC['laser_branch_lpm']} L/min", "Gems FS-150, 1.0 gpm",
           f"{ROUTE['loop_hoses_m']['Loop hose to the laser (supply)']} / "
           f"{ROUTE['loop_hoses_m']['Loop hose from the laser (return)']} m"],
          ["Scan head", f"{SEC['head_branch_lpm']} L/min", "Gems FS-150, 1.0 gpm",
           f"{ROUTE['loop_hoses_m']['Loop hose to the scan head (supply)']} / "
           f"{ROUTE['loop_hoses_m']['Loop hose from the scan head (return)']} m"],
          ["Beam dump (power checks)", f"{SEC['dump_branch_lpm']} L/min", "none (L9's flow meter)", "S2's lines"]],
         ["model", "model", "model"]),
     [F("Manifold", f"{SEC['manifold_bar']} bar", "model"),
      F("Laser inlet", f"{SEC['laser_inlet_bar']} bar (IPG: 1.5–3.5)", "model"),
      F("Hose", "1/2 in. ID EPDM, 30 ft", "source"),
      F("Trim", "3 needle valves, 3/8 in. brass", "estimate")],
     "Check: the 1.0 gpm switch acts at 3.8 L/min rising; confirm it opens above 3.5 L/min falling")

beat(S7, "The trip string: water faults stop the laser",
     (('The flow switches, the level switch, both alarms and the leak probe hold one relay in series. Any '
     'break opens both laser interlock loops. Chapter 4 wires it; chapter 6 tests it.')),
     img(f"{A}/loop-trip.png"),
     [F("Relay", "Omron G7SA, 2 NO + 1 NC (named K5)", "estimate"),
      F("NO contacts", "in both of the G9SE's channels", "source"),
      F("NC contact", "to the Pi's WATER_OK input", "source"),
      F("Leak, 2nd contact", "drops the solenoid and the pump", "source"),
      F("Air-cooled laser", "flow switch 1 jumpered", "source")],
     "Not in ftctl or io-list.csv yet: this relay (K5 is the door sign's there), the pump's contactor")

beat(S7, "Leak check: pressure-test the skid",
     (('Pressure-test the skid with water at 5 bar for 30 minutes, the laser and head off the loop. But 5 '
     'bar is above the relief setting, and no pass figure is given.')),
     lst("Pressure test (cooling/README.md §2.7, step 1)", [
         L("Facilities tests its side of the tie-in", "their method", "gap"),
         L("Laser and head off the loop; ends capped"),
         L("Skid: water at 5 bar", "30 min", "source"),
         L("Relief opens at", f"{SEC['relief_set_bar']} bar", "estimate"),
         L("Laser's limit; head's limit", "3.5; 4 bar", "source"),
         L("Exchanger's rating", "10 bar", "source"),
         L("Pass: no leak, no gauge drop", "not stated", "gap")]),
     [F("Tool", "hand test pump and gauge", "estimate"),
      F("Time", "30 min hold, 1 h in all", "estimate")],
     "Not resolved: the 5 bar test is above the relief's 3.1 bar; no pass criterion given", min_s=8)

beat(S7, "Fill, bleed and flush",
     (('Fill with distilled water and inhibitor through the filter, about 16.6 liters, and run on the bypass'
     ' to purge air. Flush, change the cartridge, then connect the laser and the head.')),
     img(f"{A}/loop-fill.png"),
     [F("Water", "distilled, 5 gal", "source"),
      F("Inhibitor", "OptiShield II; dose by its label", "estimate"),
      F("Loop volume", f"{RIDE['design 2.5 kW']['loop_kg']} L", "model"),
      F("Bleed point; tank vent", "none in the parts list", "gap"),
      F("Flush", "on the bypass, then a new cartridge", "source"),
      F("Laser and head", "2 ball valves each", "source")],
     "Not designed: a bleed valve at the high points, and a vent on the closed tank")

beat(S7, "Flow check: set the three branches",
     ('Set the needle valves for 4.5 L/min to the laser, 5 to the head and 2 to the dump, then the bypass '
     "for 2 bar at the laser's inlet, inside IPG's window."),
     tbl("Flow check (cooling/README.md §2.7, step 3)", ["Setting", "Target", "Read on"],
         [["Laser branch", f"{SEC['laser_branch_lpm']} L/min", "its rotameter"],
          ["Scan head branch", f"{SEC['head_branch_lpm']} L/min", "its rotameter"],
          ["Dump branch (from S2)", f"{SEC['dump_branch_lpm']} L/min", "L9's flow meter"],
          ["Laser inlet", f"{SEC['laser_inlet_bar']} bar", "the inlet gauge"],
          ["Pump outlet", f"about {SEC['pump_bar']} bar", "the outlet gauge"],
          ["Back through the bypass", f"{SEC['bypass_lpm']} L/min ({SEC['bypass_lpm_no_dump']} with no dump)",
           "computed"]],
         ["model"] * 6),
     [F("Pass if", "each branch at its flow; laser inlet 1.5–3.5 bar", "source"),
      F("Tool", "flat screwdriver or wrench for the needle valves", "estimate"),
      F("Time", "30 min", "estimate")], min_s=7)

beat(S7, "Temperature check, and the full-load setting",
     ("Check it holds 22 °C on today's load, the scan head. The full-load setting needs the laser firing "
     'into the dump, so chapter 6 sets the globe valve then.'),
     img(f"{A}/loop-b2.png"),
     [F("Pass if", "holds 22 °C, no alarm", "source"),
      F("Full load: building flow", f"{DES['prim_lpm']} L/min at 7 °C", "model"),
      F("… with half the heat transfer", f"{DES['prim_lpm_half_ua']} L/min", "model"),
      F("Cap", "under 8 L/min", "source"),
      F("Warmest supply that holds", "10.5 °C at 2.5 kW, 4 L/min", "model"),
      F("Full-load setting", "chapter 6, with the dump", "source")])

beat(S7, "Staying above the dew point",
     (("The water must stay above the room's dew point. At 22 °C there's margin up to 24 °C and 70 percent "
     "humidity. Beyond that, a humidity check should block arming, but it isn't written.")),
     tbl("Dew point, °C (cooling.py, Magnus formula)", ["Room", "50 % RH", "60 % RH", "70 % RH"],
         [["22 °C", "11.1", "13.9", "16.3"], ["24 °C", "12.9", "15.8", "18.2"], ["26 °C", "14.8", "17.6", "20.1"]],
         ["model"] * 3),
     [F("Loop", "22 °C; low trip 20.5 °C", "source"),
      F("Margin at 26 °C, 70 %", "0.4 K at the low trip", "model"),
      F("Room sensor", "SHT45 on the Pi", "estimate"),
      F("Arming check", "within 2 K: refuse (design)", "source"),
      F("In ftctl", "not yet", "gap")],
     "Not in ftctl yet: the dew-point arming check (SHT45)")

beat(S7, "Run it with the atomizer heating",
     ('Then run it while the atomizer heats. We take about a fifth of its flow at full load. If the '
     "atomizer's coolant runs warmer than without us, tell Facilities."),
     img(f"{REL}/img/cad-cooling.png", "The atomizer (gray, left) and FT-1 share the building branch"),
     [F("Atomizer", f"{ATOM['atomizer_lpm']} L/min, 10 kW", "source"),
      F("Our draw, full load", f"{ATOM['our_lpm']} L/min ({ATOM['share_pct']:.0f} %)", "model"),
      F("Our heat", f"{ATOM['our_kw_vs_atomizer_pct']:.0f} % of the atomizer's", "model"),
      F("Shared branch's loss", f"+{ATOM['branch_loss_rise_pct']:.0f} % while both run", "model"),
      F("Pass if", "the atomizer's coolant no warmer", "source")])

beat(S7, "If the building water stops",
     ("If the building water stops, the high alarm stops the laser within two to three minutes. That's "
     "safe, but the build is lost, so builds avoid the plant's shutdowns."),
     tbl("Ride-through (cooling.py)", ["Load", "Warms", "To the 25.5 °C trip"],
         [[r["case"], f"{r['K_per_min']} K/min", f"{r['minutes_to_hi_trip']} min"] for r in SIZE["ride_through"]],
         ["model"] * len(SIZE["ride_through"])),
     [F("Loop water", f"{RIDE['design 2.5 kW']['loop_kg']} L", "model"),
      F("Result", "a safe stop; the build is lost", "source"),
      F("Plant schedule", "unknown", "gap")],
     "Open with Facilities: plant shutdowns, notice and winter operation (question 5)")

beat(S7, "If Facilities says no: the chiller",
     ((("If the loop isn't possible, a 3 kW chiller goes on the floor, on its own 20 A circuit. The power "
     'budget still sizes that circuit for a smaller chiller, too weak here.'))),
     lst("The fallback (cooling/README.md §3)", [
         L("TEYU CW-6000DN: cooling", "3.14 kW", "source"),
         L("Its draw at 110 V", "7.5–17.4 A", "source"),
         L("Circuit C: a dedicated 120 V circuit", "20 A", "source"),
         L("Price (eBay snippets)", "$1,700–2,333", "source"),
         L("Heat into the room", "1.9–2.5 kW", "model"),
         L("power-budget.csv's circuit C: CW-5200 class", "6.7 A", "source"),
         L("CW-5200 for this laser: too weak", "1.43 < 1.8 kW", "model")]),
     [F("With the circuit", "$2,000–4,500", "estimate"),
      F("Lead time", "days, plus the circuit", "estimate")],
     "Conflict: power-budget.csv sizes circuit C for a CW-5200 (6.7 A); cooling/ needs a CW-6000DN (17.4 A)")

# --- power ---------------------------------------------------------------------------------------------------
S8 = "Power"
A_, B_, C_, D_ = (power_total(c) for c in "ABCD")
beat(S8, "The machine's circuits",
     (("Circuit A is the laser's own; B is the rest of the machine; C is only for a chiller, and D only for "
     "the lit sign. The loop's pump takes an ordinary outlet.")),
     tbl("control/power-budget.csv", ["Circuit", "Feeds", "Typical", "Max"],
         [["A: 208/240 V, 2-pole, 15 A", "the laser", f"{float(A_['typical_W']):,.0f} W", f"{A_['max_A_at_supply']} A"],
          ["B: 120 V, 20 A", "PC, head, heaters, 24 V, stages, Pi", f"{float(B_['typical_W']):,.0f} W",
           f"{B_['max_A_at_supply']} A"],
          ["C: 120 V, 15–20 A", "a chiller, if used", f"{float(C_['typical_W']):,.0f} W",
           f"{C_['max_A_at_supply']} A"],
          ["D: any 120 V outlet by the doors", "the lit sign, if the LSO wants it", f"{float(D_['typical_W']):,.0f} W",
           f"{D_['max_A_at_supply']} A"],
          ["An outlet, not B", "the loop's pump (W3)", "250–400 W", "5.0 A"]],
         ["estimate", "estimate", "estimate", "source", "source"]),
     [F("Circuit A", "dedicated, lockable disconnect", "source"),
      F("Circuit B, in CB 154", "which circuit: not settled", "gap"),
      F("Mains", "the E-stop doesn't cut it", "source")],
     "Open with Facilities: which 120 V 20 A circuit feeds B (all six NEMA 5-20s are assigned)", min_s=8)

beat(S8, "Circuits A and B at the bench",
     (('Once circuit A is in, check it reads 200 to 240 V and the disconnect locks. Circuit B feeds a fused '
     "strip, peaking near 15 A. The emergency stop doesn't cut mains.")),
     lst("Circuit A (the laser) and circuit B (the rest)", [
         L("A: two-pole breaker", "15 A (IPG: ≤ 20 A)", "source"),
         L("A: disconnect within reach, lockable, labeled"),
         L("A: receptacle to match the laser's cord", "gap", "gap"),
         L("A: measure across the poles", "200–240 V", "source"),
         L("A: panel 1PA across two poles", "208 V likely", "estimate"),
         L("B: typical draw", f"{float(B_['typical_W']):,.0f} W", "estimate"),
         L("B: peak, power-budget.csv", f"{B_['max_A_at_supply']} A of 16 A", "estimate"),
         L("B: peak, configurations study (warm-up)", "14.0 A", "model"),
         L("B: a power strip with per-load fuses")]),
     [F("Who", "Facilities' electrician", "source"),
      F("Tool", "a multimeter", "estimate"),
      F("Pass if", "200–240 V; disconnect locks", "source"),
      F("B's receptacle", "NEMA 5-20", "estimate"),
      F("B's circuit in CB 154", "not settled", "gap"),
      F("E-stop", "through the G9SE and K1, not mains", "source")],
     "Not settled: which CB 154 circuit carries B (all six 20 A circuits are assigned)", min_s=9)

S17 = PARTS["S17"]
beat(S8, "Bonding to ground",
     (('For the aluminum powder, the box, stages and frame are bonded to building ground, at a tenth of an '
     "ohm or less. The ground point hasn't been found yet.")),
     lst("Grounding and bonding (S17; control/README.md §3)", [
         L("Box, stages and laser bonded to PE"),
         L("Two 10 ft grounding wires: frame and box to ground", "2", "source"),
         L("Retracting 10 ft cable, two clamps: container to frame", "1", "source"),
         L("Bond resistance", "≤ 0.1 Ω", "source"),
         L("The building ground point", "not found", "gap")]),
     [F("Parts", "DENIOS M320076W; 2 × Justrite 08496", "source"),
      F("Cost", money(S17["unit_low"], nd=2), "source"),
      F("Tool", "a low-resistance ohmmeter", "estimate"),
      F("Rule", "NFPA 660 bonding", "source")],
     "Not identified: the building ground point for the grounding wires")

S26 = PARTS["S26"]
beat(S8, "Lockout",
     ('The lockout kit has padlocks, hasps, tags and two plug lockouts. Whether a locked plug is enough, '
     "and whether each person needs a lock, is EHS's call."),
     img(f"{REL}/img/cad-safety-inside.png", "The lockout kit on its shelf inside the strip doors (red)"),
     [F("Kit", "3 keyed-alike padlocks, hasps, 12 tags", "source"),
      F("Plug lockouts", "2: the laser's and the machine's", "source"),
      F("Rule", "BYU College of Engineering: lock out", "source"),
      F("Cost", money(S26["unit_low"]), "source")],
     "Open with EHS: is a locked plug enough? One lock per person?")

# --- signs and the safety kit -------------------------------------------------------------------------------
S9 = "Signs and safety kit"
beat(S9, "Outside the strip doors",
     (('Outside the strip doors: the NOTICE sign, the posted procedures and user list, and the eyewash. The '
     "LSO may want other wording, or a sign on CB 154's door.")),
     img(f"{REL}/img/cad-safety-door.png"),
     [F("NOTICE sign", "Thorlabs LSS10N, 10 × 14 in.", "source"),
      F("Its price", money(PARTS["S10"]["unit_low"], nd=2), "source"),
      F("Procedures holder", "two pockets: not chosen", "estimate"),
      F("Eyewash", "self-contained, 15 min", "source"),
      F("Eyewash price", part_cost("S28"), "source"),
      F("Doors", "drawn 4 × 7 ft", "estimate")],
     "Open with the LSO: the sign's wording; a sign on CB 154's own door too?")

beat(S9, "Inside, by the doors",
     ((('Inside: three pairs of eyewear, the Class D extinguisher, first aid, the lockout kit, the spill kit '
     'and the powder cabinet. The eyewear covers first light, before the Class 1 check.'))),
     img(f"{REL}/img/cad-safety-inside.png"),
     [F("Eyewear", "3 × Thorlabs LG1, OD 7+ at 1070 nm", "source"),
      F("Eyewear price", money(float(PARTS["S2"]["unit_low"]) * 3, nd=0), "source"),
      F("Class D extinguisher", part_cost("S3", 0) + "; top ≤ 1.53 m up", "source"),
      F("Spill kit", "Met-L-X 50 lb, bronze dustpan", "source"),
      F("Powder cabinet", "double-wall steel, 1 gal cans", "source"),
      F("First aid", part_cost("S27"), "source")])

beat(S9, "On the machine: labels",
     ('On the machine: a Class 4 danger label, warning labels on the lid and the beam tube, and hot-surface'
     ' labels by the 200 °C plate, with heat-resistant gloves nearby.'),
     lst("Labels and heat (S24, S25)", [
         L("Class 4 DANGER label on the machine", "not chosen", "estimate"),
         L("'When open' labels: the lid, the beam tube", "not chosen", "estimate"),
         L("Rule: 21 CFR 1040.10(g); ANSI Z535.4", "", "source"),
         L("The laser's own IPG labels", "on it", "source"),
         L("WARNING HOT SURFACE on the box door", "200 °C plate", "source"),
         L("Heat-resistant gloves, to 500 °F", "2 pairs", "source")]),
     [F("Labels cost", part_cost("S25"), "estimate"),
      F("Heat kit cost", money(PARTS["S24"]["unit_low"], nd=2), "source")],
     "Not chosen: the machine's laser labels (S25). Does the LSO supply them?")

beat(S9, "The room's oxygen monitor",
     ((("The room's oxygen monitor goes near the bench, at a height EHS picks. Its relay shuts the argon, and"
     ' the machine stops. A kit bump-tests it with 17 percent oxygen.'))),
     lst("The room O₂ monitor (S4, S23; control/README.md §2.1)", [
         L("Macurco OX-6 on the wall near the bench", "S4", "source"),
         L("Height for argon: about 5 ft, or 12–18 in.?", "EHS", "gap"),
         L("Its relay closes the argon through K4"),
         L("ftctl: ROOM_O2_LOW → SAFE_STOP"),
         L("Bump test: OX-FTK, 17.0 % O₂", "S23", "source"),
         L("Argon while lasing (FT-1T3)", "86 L/min", "source")]),
     [F("Monitor price", part_cost("S4"), "source"),
      F("Bump kit price", part_cost("S23"), "source"),
      F("Who bump-tests", "not set", "gap")],
     "Open with EHS: the O₂ sensor's height for argon, its set point, who bump-tests it")

beat(S9, "What CB 154 may already have, and the cost",
     ("The records show a vacuum and cylinder racks in the room, but not their ratings. The trimmed kit costs "
      "about $7,500 to $11,500, or about $4,000 if the room has the shared items."),
     tbl("day0/safety-equipment.md §3.4", ["Item", "The records say", "Priced at"],
         [["Dust vacuum (S20)", "the room has one; Group E?", part_cost("S20")],
          ["Class D extinguisher (S3)", "unknown", part_cost("S3")],
          ["Room O₂ monitor (S4)", "unknown", part_cost("S4")],
          ["O₂ bump-test kit (S23)", "unknown", part_cost("S23")],
          ["Eyewash (S28)", "unknown", part_cost("S28")],
          ["First aid (S27)", "unknown", part_cost("S27")],
          ["Cylinder places (S22)", "R4939 has racks; free?", money(float(PARTS["S22"]["unit_low"]) * 2)],
          ["Powder storage (S21)", "unknown", part_cost("S21")]],
         ["source"] * 8),
     [F("Trimmed kit, FT-1", "$7,326–11,669", "source"),
      F("If the room has the shared items", "about $4,000", "source"),
      F("Option: door curtain (S9a)", "$2,000–3,000", "source"),
      F("Option: barrier (S9b), 5 weeks", "$3,720", "source"),
      F("Option: lit door sign (S7, S8)", "about $500", "source"),
      F("Options' quantity", "0 until the LSO picks one", "source")],
     "Open with EHS: what CB 154 already has (S3, S4, S20–S23, S27, S28)", min_s=9)

# --- hand-over ------------------------------------------------------------------------------------------------
S10 = "Hand-over"
beat(S10, "Ready for chapter 6: the checklist",
     (('Before chapter 6 powers up: bench anchored; machine, laser and mast held; cylinders restrained; '
     'water at temperature; circuits live and lockable; everything bonded; kit in place.')),
     lst("Installed (this chapter)", [
         L("Bench level and anchored (B1, B7)"),
         L("Frame on B2, B3, B10; laser chocked (B4); cabinet on B9"),
         L("Mast on its plate, boom tied to the wall (B5)"),
         L("Argon stand anchored, cylinders double-restrained (B6)"),
         L("Loop tested, filled, flushed; flows set", "4.5 / 5 / 2 L/min", "model"),
         L("Loop holding its set point", "22 °C", "source"),
         L("Circuit A live and lockable; circuit B on its strip"),
         L("Box, stages and frame bonded", "≤ 0.1 Ω", "source"),
         L("Signs, eyewear, extinguisher, spill kit, O₂ monitor")]),
     min_s=10)

beat(S10, "Still open with Facilities, EHS and the LSO",
     ('Still open: the circuits and the chilled water with Facilities; anchoring, cylinders, lockout and '
     'the oxygen monitor with EHS; Class 1, signs and labels with the LSO; and the site measurements.'),
     tbl("The chapter's gaps", ["Who", "Open"],
         [["Facilities", "the laser's 208/240 V circuit; which circuit feeds B"],
          ["Facilities", "chilled water questions 1–7; the tie-in; shutdowns"],
          ["Facilities", "PEX or copper; backflow; insulation"],
          ["EHS", "anchoring; cylinder restraint; lockout rule"],
          ["EHS", "O₂ sensor height; what the room already has"],
          ["EHS, Fire Marshal", "dust analysis; permit; field evaluation"],
          ["LSO", "Class 1 in operation; sign wording; labels"],
          ["On site", "wall, slab, grade, doorway, atomizer position"],
          ["The design", "dew-point check; cooling relay; pump contactor; bleed"],
          ["The design", "the 5 bar test vs the relief; laser lift plan"]],
         ["gap"] * 10), min_s=11)

beat(S10, "Chapter 6 picks up from here",
     (('Chapter 6 picks up from here: first power-on, the interlock proof with each cooling contact, the tap'
     " test, the full-load water setting, and the LSO's Class 1 check.")),
     title("Next: chapter 6, testing and commissioning",
           "First power-on · the interlock proof, with each cooling contact · the tap test on the bench · the "
           "full-load water setting with the dump · the LSO's Class 1 check"), min_s=7)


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
        n = len(re.split(r"(?<=[.!?])\s+", b["say"].strip()))
        if n > 4:
            probs.append(f"{b['id']}: {n} sentences in say")
    return probs


if __name__ == "__main__":
    probs = validate(BEATS)
    for p in probs:
        print("PROBLEM", p)
    story = {"chapter": 5, "title": "Installation in CB 154", "beats": BEATS}
    out = HERE / "storyboard.json"
    out.write_text(json.dumps(story, indent=1, ensure_ascii=False) + "\n")
    words = sum(len(b["say"].split()) for b in BEATS)
    print(f"{out}: {len(BEATS)} beats, {words} words (about {words / 2.55 / 60:.1f} min of speech)")
    if probs:
        raise SystemExit(1)
