"""The assembly procedure for version 4 of the fast-track video (#363), generated from the merged model.

    python procedure4.py            -> procedure.yaml, PROCEDURE.md, out/check.json, out/check.md (exit 1 if the check fails)

Every unit of units4.load(stage) that is new in a stage (or moved, or gone) gets a step. The order is built, not
hand-listed, from four things, and then checked (check()):

  1. **Sections in a real build order** for each stage: unpack and stage the boxes, the frame, level it, then the bench,
     optics, box, electrical (cables last), gas (Sterling, #363).
  2. **Modules built on the assembly table** (MODULES): the cabinet's back panel, the head plate, the target stand, the
     window stack, the interlock station, the dump, the cassette, the gas panel, the cylinder stand, the HEPA, the piston
     module, the recoater's hopper, the closed-loop box, the T3 bed, the vacuum cube. Each is built part by part in the
     listed order (an exploded view first), then carried to the machine as one unit and fastened there.
  3. **Support and contact from the geometry** (python-fcl on the drawn triangles): a part goes in after what it rests on
     or bolts to; a fastener after every part it joins; a T-nut just before the part whose screws thread into it; a
     cable, hose or tube after the parts at both its ends.
  4. **Tool access**: a screw is driven along its own axis, so nothing placed before it may sit on that axis within
     the tool's reach (a hex key, 120 mm); a part in the way is moved after the screw.

check() fails if any step comes before a prerequisite, if a part has nothing under or beside it that is already in
place (it would float: listed as an open item instead), if a tool's axis is blocked, if a line goes in before either of
its ends, if a unit of the stage is placed twice or never, or if a fastener count differs from parts.csv.
"""
from __future__ import annotations

import collections
import csv
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import units4 as U  # noqa: E402

FT = U.FT
OUT = HERE / "out"
STAGES = ["S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V"]
TOUCH = 1.0            # mm: two parts this close are in contact
REACH = 120.0          # mm: a hex key's reach along a screw's axis

# ------------------------------------------------------------------------------------------------ sections
SECTIONS = {
    "S1": ["frame", "level", "bench", "cabinet", "optics", "deck", "monitoring", "electrical", "lines"],
    "S2": ["box", "dump", "safety", "bench", "monitoring", "electrical", "lines"],
    "FT-0": ["cassette", "drive", "box", "gas-inside", "bench", "monitoring", "electrical", "gas-panel", "argon", "exhaust", "o2",
             "lines"],
    "FT-1": ["drive", "recoater", "cassette", "box", "bench", "monitoring", "electrical", "gas-panel", "argon", "exhaust", "o2",
             "lines"],
    "FT-1T3": ["cassette", "gas-inside", "recoater", "drive", "bench", "monitoring", "electrical", "gas-panel", "argon", "exhaust",
               "lines"],
    "FT-1V": ["frame", "box", "bench", "cassette", "drive", "gas-inside", "recoater", "monitoring", "safety", "vacuum",
              "electrical", "gas-panel", "argon", "exhaust", "o2", "lines"],
}
SECTION_TITLE = {"frame": "Frame", "level": "Square and level", "bench": "Bench", "cabinet": "Control cabinet",
                 "optics": "Optics", "deck": "Deck and target", "monitoring": "Monitoring", "electrical": "Electrical",
                 "lines": "Cables, hoses and tubes", "box": "Box", "dump": "Beam dump", "safety": "Safety",
                 "cassette": "Cassette", "drive": "Piston drive", "gas-inside": "Gas, inside", "gas-panel": "Gas panel",
                 "argon": "Argon supply", "exhaust": "Exhaust", "o2": "Oxygen monitors", "recoater": "Recoater",
                 "vacuum": "Vacuum", "unpack": "Unpack and stage", "check": "Hold point",
                 "remove": "Take off"}


def section_of(u, stage):
    n, sub, pid = u["name"], u["sub"], u["pid"]
    if u["kind"] == "line":
        return "lines"
    if sub == "frame" or re.match(r"(?i)^Cabinet stand", n):
        return "frame" if stage != "S1" or not re.match(r"(?i)^Cabinet stand", n) else "bench"
    if pid == "C1" or pid == "L5b" or re.match(r"(?i)^(IPG|Fiber bend restrictor|IPG labels|PC with)", n) or pid in ("C5",):
        return "bench"
    if pid == "C6" or (sub == "electrical" and re.match(r"(?i)^(DIN rail|Wiring duct|End clamp|Q\d|HDR|Field terminals|"
                                                          r"Mains terminals|DC distribution|K\d|Cabinet gland|Control cabinet|"
                                                          r"SDR|Relay|Omron G9SE|Safety relay unit|Terminal)", n)):
        return "cabinet"
    if sub == "optics" or pid in ("MK-22", "MON4", "MK-22b"):
        return "optics"
    if pid in ("MK-18",) or (stage == "S1" and pid == "MK-01"):
        return "deck"
    if sub == "enclosure":
        return "vacuum" if pid in ("E3", "E5") else "box"
    if pid in ("L9", "MK-31", "L9b"):
        return "dump"
    if sub == "safety":
        return "safety"
    if sub == "cassette":
        return "cassette"
    if sub == "drive":
        return "drive"
    if sub == "recoater":
        return "recoater"
    if sub == "gas":
        if pid in ("E3", "E5") or n.startswith("FT-1V pump") or "feedthrough" in n or "Pirani" in n or "bellows" in n:
            return "vacuum"
        if n.startswith("Gas panel") or n.startswith("Room O2 monitor"):
            return "gas-panel"
        if n.startswith("Argon supply"):
            return "argon"
        if re.match(r"(?i)^(Exhaust|Trace)", n) and pid not in ("MK-11", "MK-27") and "collector" not in n:
            return "o2" if re.search(r"(?i)O2|trace", n) else "exhaust"
        if pid in ("G5", "G6"):
            return "o2"
        return "gas-inside" if pid in ("MK-11", "MK-27", "G3") and not n.startswith("Argon feed line") else "gas-panel" \
            if n.startswith("Argon feed line") else "gas-inside"
    if sub == "monitoring":
        return "monitoring"
    if sub == "bench":
        return "bench"
    return "electrical"


# ------------------------------------------------------------------------------------------------ modules (table builds)
# (id, stage, title, [regexes in build order]); a unit belongs to the first module whose regex matches its name.
MODULES = [
    ("cabinet-panel", "S1", "Control cabinet's back panel",
     [r"^Control cabinet.*\[panel\]", r"^DIN rail", r"^Wiring duct", r"^Q\d", r"^HDR-150", r"^K\d", r"(?i)relay",
      r"^Mains terminals", r"^Field terminals", r"^DC distribution", r"^End clamp"]),
    ("head-plate", "S1", "Scan-head flange plate (MK-09) with the hurrySCAN",
     [r"^Scan-head flange plate", r"^Flange-to-beam angle brackets", r"^Head-plate gussets",
      r"^(SCANLAB hurrySCAN|hurrySCAN)"]),
    ("target-stand", "S1", "Guide-laser target stand (MK-18)", [r"^Guide-laser target stand", r"^Anodised target"]),
    ("window-stack", "S2", "Window stack (MK-02)",
     [r"^Window ring, Ø100", r"^Window, Ø100", r"^Window retaining flange", r"^Window-stack screws, M3"]),
    ("station", "S2", "Interlock station (IDEC FB3W)",
     [r"^Safety relay box: interlock station", r"^E-stop", r"^Key switch", r"^RESET push button", r"^EMISSION ON lamp",
      r"^Station gland"]),
    ("lamp", "S2", "Emission lamp (PATLITE LR4)", [r"^Emission lamp: stack-light plate", r"^Emission lamp: PATLITE"]),
    ("dump", "S2", "Beam dump on its stand (L9, MK-31)",
     [r"^Water-cooled beam dump", r"^Dump banjos", r"^Dump stand"]),
    ("cassette", "FT-0", "Ø40 cassette: well block, heaters, plate",
     [r"^Macor standoffs under the well block", r"^Well block, Ø40", r"^Well-block heaters, 4",
      r"^Well-block thermocouple", r"^Heater plate Ø39.8", r"^Plate heaters, 2", r"^Plate thermocouple, 1/16", r"^Substrate disc",
      r"^Fibreglass rope wiper", r"^Overflow cup \(MK-16\)"]),
    ("gland", "FT-0", "Rod gland plate with its seals (MK-07)", [r"^Rod gland plate", r"^Gland O-rings"]),
    ("camera", "FT-0", "Layer camera with its lens (MON1)", [r"^Layer camera: ", r"^Layer camera lens"]),
    ("gas-panel", "FT-0", "Gas panel (G7)",
     [r"^Gas panel: 1/4 in. 6061 plate", r"^Gas panel: valve brackets", r"^Gas panel: argon main valve",
      r"^Gas panel: G-01 fittings", r"^Gas panel: low-flow needle valve", r"^Gas panel: needle valve fittings",
      r"^Gas panel: argon low-flow valve", r"^Gas panel: G-02 fittings", r"^Gas panel: vent valve",
      r"^Gas panel: G-03", r"^Gas panel: union tee", r"^Gas panel: inlet", r"^Gas panel: 3/8 in. 304 tube",
      r"^Room O2 monitor G-07"]),
    ("cylinder-stand", "FT-0", "Cylinder stand (Justrite 35306)",
     [r"^Argon supply: cylinder stand.*: base", r"^Argon supply: cylinder stand.*: uprights",
      r"^Argon supply: cylinder stand.*: channel", r"^Argon supply: cylinder stand.*: bracket",
      r"^Argon supply: cylinder stand.*: panel", r"^Argon supply: cylinder stand.*: bumper"]),
    ("hepa", "FT-0", "Exhaust HEPA filter on its cradle",
     [r"^Exhaust HEPA cradle", r"^Exhaust HEPA housing"]),
    ("piston", "FT-1", "Piston module: X-VSR20A, bracket and rod-end block",
     [r"^Piston-stage bracket plate", r"^Zaber X-VSR20A-E01", r"^X-VSR20A platform", r"^Zaber X-VSR20A knob",
      r"^Rod-end block", r"^Rod clamp screw", r"^AE sensor on the rod-end", r"^AE sensor hold-down",
      r"^Lead terminal block, 6-way pluggable, on the rod-end"]),
    ("hopper", "FT-1", "Ø40 hopper and blade (MK-08, M3)",
     [r"^Hopper, 20 x 46", r"^Hopper rivets", r"^Silicone-cord blade, 3 mm, 46", r"^Cord clamp \(MK-08\)",
      r"^Cord-clamp screws", r"^Vibration motor saddle", r"^Vibration motor,", r"^Vibration motor weight",
      r"^Carriage bracket and arm \(MK-08\)", r"^Arm screws"]),
    ("closed-loop", "FT-1", "Closed-loop box (MON10)",
     [r"^Closed-loop box: Hammond", r"^Standoffs, M3 x 8", r"^Red Pitaya", r"^Front-end board",
      r"^Closed-loop box panel parts", r"^Closed-loop box lid"]),
    ("fan", "FT-1", "Box fan (E7)", [r"^120 mm fan blowing on the enclosure: bracket", r"^120 mm fan blowing",
                                     r"^120 mm fan blowing on the enclosure: finger guard"]),
    ("t3-bed", "FT-1T3", "T3 cassette: well block, heaters, plate, substrate",
     [r"^Heater plate 112", r"^Plate heaters, 4 x .*T3", r"^Dowel pins", r"^Substrate 112", r"^Substrate screws",
      r"^Fiberglass rope wiper", r"^Macor standoffs under the T3", r"^Well block 136", r"^Well-block heaters, 4 x .*T3",
      r"^Overflow cup, T3"]),
    ("t3-nozzle", "FT-1T3", "T3 slot nozzle and exhaust collector (MK-27)",
     [r"^PEEK base plate under the slot", r"^Slot nozzle 120", r"^Deflector pin", r"^Porous strip",
      r"^PEEK base plate under the exhaust", r"^Exhaust collector 125"]),
    ("t3-hopper", "FT-1T3", "T3 hopper and blade (MK-28)",
     [r"^Hopper, 30 x 57", r"^Hopper rivets", r"^Silicone-cord blade, 3 mm, 57", r"^Cord clamp \(MK-28\)",
      r"^Cord-clamp screws", r"^Carriage bracket and arm \(MK-28\)", r"^Arm screws"]),
    ("cube", "FT-1V", "12 in. vacuum cube (Ideal Vacuum)",
     [r"^Ideal Vacuum 12 in. Cube frame", r"^Cube O-rings", r"^Cube bottom plate", r"^Cube back plate",
      r"^Cube left plate", r"^Cube right plate", r"^Cube top plate", r"^Cube plate screws", r"^Door hinges",
      r"^Door hinge screws", r"^Cube front plate", r"^Door quick"]),
    ("cassette-v", "FT-1V", "Ø40 cassette for the cube",
     [r"^Macor standoffs under the well block", r"^Well block, Ø40", r"^Well-block heaters, 4", r"^Heater plate Ø39.8",
      r"^Plate heaters, 2", r"^Substrate disc", r"^Fibreglass rope wiper", r"^Overflow cup \(MK-16\)"]),
    ("hopper-v", "FT-1V", "Ø40 hopper and blade for the cube (MK-08)",
     [r"^Hopper, 20 x 46", r"^Hopper rivets", r"^Silicone-cord blade, 3 mm, 46", r"^Cord clamp \(MK-08\)",
      r"^Cord-clamp screws", r"^Carriage bracket and arm \(MK-08\)", r"^Arm screws"]),
]

# ------------------------------------------------------------------------------------------------ what each part is
# (regex on the unit's name, what it is (maker, model), why it is there and why it sits where it does)
WHY = [
    (r"^T-slot base and support rails", "80/20 30-3030 T-slot rails (E4)",
     "the base frame on the bench; the two upper rails carry the box at its mounting holes, 10.5 in. apart"),
    (r"^Gantry uprights", "80/20 45-4545 posts (E4)", "carry the two cross-beams that hold the scan head over the plate"),
    (r"^Gantry cross-beam \(", "80/20 30-3030 cross-beam, back (E4)",
     "the head's flange plate hangs from it at the height that puts the lens's focus on the powder plane"),
    (r"^Gantry cross-beam, front", "80/20 30-3030 cross-beam, front (E4)", "carries the head plate's front end"),
    (r"^Gantry braces", "80/20 30-3030 diagonals and knee braces (E4)",
     "stiffen the portal so the head doesn't sway (the frame FEA put the first mode near 50-70 Hz)"),
    (r"^Brace pivots", "80/20 14014 pivot (E4)", "lets a brace meet a post or beam at an angle"),
    (r"^Gantry knee braces, front", "80/20 30-2565 45° support (E4)", "squares the front portal against racking"),
    (r"^Front-post feet", "our 3/8 in. 6061 L foot (E4)",
     "holds a front post to the bench (wood screws) and to the base rail (M6 into a T-nut)"),
    (r"^Frame corner brackets", "80/20 30-4302 inside corner bracket (E4)",
     "joins two members at 90°; two M6 button heads into drop-in T-nuts"),
    (r"^Brace pivot screws", "M8 and M6 socket head screws (ISO 4762)",
     "M8 into the brace's end tap through the pivot; M6 through the pivot into a T-nut in the member's face"),
    (r"T-nuts|T-nut", "80/20 drop-in T-nut", "drops into the slot anywhere along it and turns to lock; a screw threads into it"),
    (r"^Bracket screws, M6 button heads", "M6 button head screw (ISO 7380)", "clamps a bracket to a member through its T-nut"),
    (r"^SCANLAB hurrySCAN|^hurrySCAN", "SCANLAB hurrySCAN 25 galvo scan head (L3, used)",
     "two mirrors steer the beam over the plate; it hangs on the flange plate, entrance face up, over the bed"),
    (r"^LINOS", "LINOS F-Theta-Ronar f-theta lens, f = 254 mm (L4, used)",
     "the black cylinder hanging under the head: it screws into the head's output and focuses the beam on a flat field 254 mm below"),
    (r"^Scan-head flange plate", "our 12 mm 6061 flange plate (MK-09)",
     "bolts to the head's entrance face and hangs between both cross-beams on angle brackets"),
    (r"^Flange-to-beam angle brackets", "our 6061 angle brackets (MK-09)", "carry the flange plate from the cross-beams"),
    (r"^Head-plate gussets", "our 3/8 in. 6061 gussets (MK-09)", "stiffen the flange plate against its top flange"),
    (r"^Head-plate top flange", "our 1/2 in. 6061 top flange (MK-09)", "sits on both cross-beams and carries the gussets"),
    (r"^Head far-side support plate", "our 10 mm 6061 support plate (MK-09)",
     "supports the head's far face between both cross-beams (the FEA's g3 frame)"),
    (r"^Far-side support angle brackets", "our 6061 angle brackets (MK-09)", "hold the far-side plate to the beams"),
    (r"^Collimator adapter", "our collimator adapter (MK-22b)", "clamps the collimator in the head's input port"),
    (r"^Collimator \(IPG", "IPG collimator on the process fiber",
     "turns the fiber's light into a parallel beam and points it down into the head's input port"),
    (r"^Collimator strain relief", "fiber boot (IPG)", "keeps the fiber from bending sharply where it leaves the collimator"),
    (r"^IPG YLR", "IPG YLR-400-SM fiber laser, 400 W, 1070 nm (L1, used)",
     "the laser source, on the bench at the right; its fiber runs up the mast to the head"),
    (r"^Process fiber", "IPG process fiber", "carries the laser light to the collimator; never bent tighter than its minimum radius"),
    (r"^Fiber supports: 80/20 30-3030", "80/20 mast, boom and drop (L12)",
     "holds the fiber up off the bench and brings it down to the collimator"),
    (r"^Fiber supports: cushioned loop", "cushioned loop clamps, 1/4 in. (L12)", "hold the fiber to the mast without crushing it"),
    (r"^Fiber supports: the spare", "spare-fiber reel (L12)", "the fiber's spare length is wound on it, at its safe radius"),
    (r"^Photodiode branch", "coaxial photodiode branch (MON4, Thorlabs)",
     "light coming back up through the head passes the dichroic and is focused on a PDA36A2 through a pinhole: the melt pool's glow"),
    (r"^Deck plate", "our 6061 deck plate (MK-01)", "the floor the bed, the target and the stages sit on"),
    (r"^Guide-laser target stand", "our target stand (MK-18)",
     "holds a target at the powder plane so the guide laser and the scan field can be checked with no powder"),
    (r"^Anodised target", "anodized target, 80 x 80 x 3 mm",
     "the guide laser goes on it (S1 is guide laser only; the first marks are burned at S2, in the closed box)"),
    (r"^Control cabinet", "Saginaw 24 x 24 x 8 in. steel cabinet (C6)",
     "holds the breakers, supplies, relays and terminals; on its own T-slot stand"),
    (r"^Cabinet stand", "30 mm T-slot cabinet stand (C6)", "holds the cabinet at a working height beside the bench"),
    (r"^DIN rail", "35 mm DIN rail (AutomationDirect DN-R35S1)", "the devices clip onto it"),
    (r"^Wiring duct", "slotted wiring duct (Panduit G1X2LG6)", "the wires run in it between the rails"),
    (r"^End clamp", "DIN end clamp (DN-EB35)", "stops a row of terminals sliding"),
    (r"^Q1 main", "Eaton FAZ 2-pole 20 A breaker (Q1)", "the cabinet's main switch and protection"),
    (r"^Q\d", "Eaton FAZ breaker", "protects one supply circuit"),
    (r"^HDR-150", "Mean Well HDR-150-15 supply", "the scan head's ±15 V rails"),
    (r"terminals|DC distribution", "DIN terminal blocks", "where the field wires land"),
    (r"^PC with the RTC4", "Dell tower with the SCANLAB RTC4 card (C1, L5b)",
     "runs the scan program: the RTC4 drives the head over XY2-100 and gates the laser"),
    (r"^Saginaw SCE-16EL1208SSLP", "Saginaw 16 x 12 x 8 in. 304 stainless NEMA 4X box (E1)",
     "the argon-purged build chamber; it sits on the support rails, under the head"),
    (r"^Box door", "the box's lid (E1)", "carries the window stack the beam enters through, and the camera port"),
    (r"^Window ring", "our window ring (MK-02)", "holds the window in the lid"),
    (r"^Window, Ø100", "Edmund #29-606, Ø100 x 5 fused silica", "the beam enters the box through it"),
    (r"^Window retaining flange", "our retaining flange (MK-02)", "clamps the window in its ring"),
    (r"^Cover slide", "Ø101.6 x 1 mm cover slide", "a cheap sacrificial glass under the window that takes the spatter"),
    (r"^Beam-tube lens collar", "our lens collar (MK-10)", "clamps on the lens and starts the beam tube"),
    (r"^Beam tube cent", "our split beam tube (MK-10)", "encloses the beam between the lens and the window: a Class 1 path"),
    (r"^Water-cooled beam dump", "EKSMA 990-0820 water-cooled 1 kW beam dump (L9)",
     "at S2 the full power goes into it, to prove the beam path before any metal is melted"),
    (r"^Dump stand", "our dump stand (MK-31)", "holds the dump under the window, at the beam's focus"),
    (r"^Flowmeter", "Gems FT-110 flowmeter (L9)", "the dump's water flow, for the calorimetric power check"),
    (r"^Thermocouple tees", "Parker tees with Omega probes (L9)", "water temperature in and out: power = flow x rise"),
    (r"(?i)interlock: Omron D4NS|interlock switch", "Omron D4NS-2CF safety switch (S5)", "the laser stops if the lid or tube opens"),
    (r"(?i)interlock key", "Omron D4DS-K1 actuator key (S5)", "on the door; it must be in the switch for the laser to run"),
    (r"^Emission lamp", "PATLITE LR4 stack light (S1)", "red: emission; amber: armed; green: ready"),
    (r"^Safety relay box", "IDEC FB3W interlock station (S1)", "the E-stop, key switch, RESET and EMISSION lamp in one box"),
    (r"^E-stop", "IDEC XW1E 40 mm E-stop", "cuts the laser and the heaters"),
    (r"^Surface thermocouples", "self-adhesive type K patches (MON6)", "beam tube and window ring temperatures"),
    (r"^Macor standoffs", "Macor standoffs (H4)", "hold the hot well block off the deck: Macor insulates"),
    (r"^Well block", "our 6061 well block", "its bore is the build well; heaters in its holes keep it at 200 °C"),
    (r"(?i)heaters", "Ø6 x 20 mm 50 W cartridge heaters (H1)", "heat the block and the plate"),
    (r"(?i)thermocouple", "1/16 in. type K thermocouple (MON6)", "measures the temperature for the heater controller"),
    (r"^Heater plate", "our 6061 heater plate", "the piston's head: it carries the substrate and its own heaters"),
    (r"^Substrate", "6061 substrate", "the build plate the powder is melted onto"),
    (r"(?i)rope wiper", "fiberglass rope wiper (H4)", "seals the gap round the plate so powder doesn't fall past it"),
    (r"^Overflow cup", "overflow cup", "catches the powder the blade pushes past the well"),
    (r"^Slot nozzle", "our slot nozzle", "blows argon across the plate"),
    (r"^Exhaust collector", "our exhaust collector", "takes the argon, the fume and the spatter away to the HEPA"),
    (r"^Piston rod", "our piston rod (MK-06)", "carries the heater plate; its lead plug brings the heater wires out"),
    (r"^Rod gland plate", "our gland plate with two O-rings (MK-07)", "seals the rod where it leaves the box"),
    (r"^FT-0 rod collar", "our rod collar (MK-17)", "holds the plate at the powder plane until the piston stage arrives (FT-1)"),
    (r"^Gas panel", "the gas panel (G7)", "argon valves, the needle valve and the tees on one plate on the cylinder stand"),
    (r"^Argon supply: cylinder stand", "Justrite 35306 two-cylinder stand", "holds the argon cylinders upright, strapped"),
    (r"^Argon supply: size 300 cylinder", "size 300 argon cylinder, UHP (G2)", "the shielding gas"),
    (r"^Argon supply: flowmeter regulator", "flowmeter regulator, CGA 580 (McMaster 78595A5)", "sets the argon flow"),
    (r"^Argon supply: regulator", "Harris 25GX regulator (G1b)", "drops the header's pressure for the panel"),
    (r"^Argon supply: Harris two-cylinder header", "Harris two-cylinder header (G2b)", "switches between the two cylinders"),
    (r"(?i)HEPA", "McMaster HEPA housing and element (G4)", "the exhaust's powder and fume are caught here"),
    (r"(?i)check valve", "Control Devices CB75 check valve (G4)", "lets the exhaust out, not air back in"),
    (r"^Room O2 monitor|^Exhaust percent O2", "Macurco OX-6 O2 monitor (G6)", "warns if argon lowers the room's oxygen"),
    (r"^Trace O2 analyzer", "Alpha Omega Series 3000 trace O2 analyzer (G5)", "reads the ppm oxygen left in the box"),
    (r"(?i)Layer camera:", "Raspberry Pi HQ Camera (MON1)", "photographs each layer through the camera port"),
    (r"(?i)Layer camera lens", "C-mount lens (MON1)", "focuses the layer camera on the plate"),
    (r"(?i)camera port", "camera port (MK-19)", "a window in the lid for the layer camera, angled at the plate"),
    (r"(?i)Camera post", "Thorlabs post and swivel clamp (MK-20)", "holds the camera at its angle"),
    (r"(?i)Raking light", "Thorlabs MCWHL7 white LED (MON2/3)", "low-angle light that shows each layer's surface"),
    (r"(?i)Light port", "light port with a window (MK-21)", "lets the raking light into the box"),
    (r"^Digitizer: PicoScope", "PicoScope 4824A (MON8)", "records the photodiode, AE and laser gate on one clock"),
    (r"^LED drivers", "Thorlabs LEDD1B (MON2)", "drive the raking LEDs"),
    (r"^Zaber X-VSR20A", "Zaber X-VSR20A vertical stage (M2)", "lowers the plate one layer at a time; under the box"),
    (r"^X-VSR20A platform", "X-VSR20A's platform (M2)", "the stage's moving top, which carries the rod-end block"),
    (r"^Piston-stage bracket", "our bracket plate and riser (MK-15)", "holds the X-VSR20A on the base rails"),
    (r"^Rod-end block", "our rod-end block (MK-15)", "clamps the piston rod to the stage's platform"),
    (r"^AE sensor", "MISTRAS R15I-AST acoustic emission sensor (MON5)", "hears cracking and pores through the rod"),
    (r"^Zaber X-LSM", "Zaber X-LSM linear stage (recoater)", "drives the hopper and blade across the plate"),
    (r"^X-LSM carriage", "X-LSM carriage", "the stage's moving block; the hopper's bracket bolts to it"),
    (r"^Stage shield", "our stage shield (MK-12)", "keeps powder out of the stage"),
    (r"^Hopper", "our bent 304 hopper (MK-08/28)", "holds the powder dose and lays it in front of the blade"),
    (r"^Silicone-cord blade", "3 mm silicone cord blade (M3)", "spreads each layer flat"),
    (r"^Cord clamp", "cord clamp", "holds the blade cord"),
    (r"^Vibration motor", "QFF-130 vibration motor (M3)", "pulsed to shake one dose out of the hopper's slit"),
    (r"^Carriage bracket", "our carriage bracket and arm", "joins the hopper to the stage's carriage"),
    (r"(?i)fan blowing", "ebm-papst 4414 F 120 mm fan (E7)", "cools the box's outside while it runs"),
    (r"^Closed-loop box", "Hammond 1590E closed-loop box (MON10)", "the Red Pitaya and the front-end board for closed-loop power"),
    (r"^Red Pitaya", "Red Pitaya STEMlab 125-14 (MON10)", "reads the photodiode and sets the laser power fast"),
    (r"^Ideal Vacuum 12 in. Cube frame", "Ideal Vacuum 12 in. cube frame (E2)", "FT-1V's chamber: pumped down, then argon"),
    (r"^Cube .*plate", "Ideal Vacuum 12 x 12 in. plate (E2)", "a wall of the cube, sealed on an O-ring"),
    (r"^Cube O-rings", "Viton O-rings (E2)", "seal each plate to the frame"),
    (r"(?i)KF25|KF16|KF-25", "KF vacuum fitting", "joins vacuum parts with a centering ring and a clamp"),
    (r"(?i)rotary-vane pump", "rotary-vane vacuum pump (McMaster 4396K21, E3)", "pumps the cube down before the argon fill"),
    (r"(?i)Pirani", "Ideal Vacuum PVG-500 Pirani gauge (E3)", "reads the cube's pressure"),
    (r"(?i)bellows", "Kurt J. Lesker 80 in. bellows hose (E3)", "flexible line from the pump to the cube"),
    (r"(?i)feedthrough", "KF25 feedthrough (E5)", "takes a wire or tube through the cube's wall"),
    (r"(?i)\bcable\b|\bcord\b|\bleads?\b|pigtail|harness", "cable", "carries power or signals between the parts at its two ends"),
    (r"(?i)\bhose\b|\btube\b|\bline\b", "tube or hose", "carries gas or water between the fittings at its two ends"),
    (r"(?i)gland", "cable gland", "seals a cable where it goes through a wall"),
    (r"(?i)plug", "connector", "plugs a cable into its device"),
    (r"(?i)screws?|bolts?|button head|SHCS|flat head", "screw", "fastens the parts it passes through"),
    (r"(?i)washer", "washer", "spreads the screw's load"),
    (r"(?i)nuts?", "nut", "the screw threads into it"),
    (r"(?i)bracket", "bracket", "holds a part to the frame"),
]


def why(name):
    for rx, what, w in WHY:
        if re.search(rx, name):
            return what, w
    return "", ""


# ------------------------------------------------------------------------------------------------ sources
SRC = [
    (r"^(T-slot|Gantry|Frame corner|Drop-in T-nuts|Bracket screws, M6|Brace pivot|Front knee|Front-post|Fiber supports: 80/20)",
     "80/20 product pages and the E4 row of parts.csv", "https://8020.net/30-4302.html"),
    (r"(?i)hurrySCAN", "SCANLAB hurrySCAN 25 product page and the head's drawing (cad/vendor/laser-optics)",
     "https://www.scanlab.de/en/products/scan-heads/hurryscan-series"),
    (r"(?i)LINOS|F-Theta", "Excelitas (LINOS) F-Theta-Ronar datasheet", "https://www.excelitas.com/product-category/f-theta-ronar-lenses"),
    (r"(?i)IPG|Collimator|Process fiber", "IPG YLR series user guide (not public): estimate", ""),
    (r"(?i)Zaber X-VSR|X-VSR20A", "Zaber X-VSR user's manual", "https://www.zaber.com/manuals/X-VSR"),
    (r"(?i)Zaber X-LSM|X-LSM", "Zaber X-LSM-E user's manual", "https://www.zaber.com/manuals/X-LSM-E"),
    (r"(?i)Saginaw|Control cabinet|Box door|Concealed hinges|Quarter-turn", "Saginaw Control & Engineering product pages",
     "https://www.saginawcontrol.com"),
    (r"(?i)Swagelok|Brennan|union|tube fitting|SS-\d|N2\d\d\d", "Swagelok Tube Fitter's Manual (1-1/4 turns past finger-tight)",
     "https://www.swagelok.com/downloads/webcatalogs/en/ms-13-151.pdf"),
    (r"(?i)KF25|KF16|KF-25|centering ring|wing-nut clamp", "Kurt J. Lesker KF technical notes (hand-tight wing-nut clamps)",
     "https://www.lesker.com/newweb/flanges/flanges_technicalnotes_kf_1.cfm"),
    (r"(?i)Ideal Vacuum|Cube", "Ideal Vacuum cube product pages", "https://www.idealvac.com"),
    (r"(?i)Thorlabs|Photodiode branch|SM1|PDA36|LEDD1B|MCWHL7|TR\d|SWC", "Thorlabs product pages", "https://www.thorlabs.com"),
    (r"(?i)IDEC|E-stop|Key switch|RESET push|EMISSION ON", "IDEC panel-mount instructions", "https://us.idec.com"),
    (r"(?i)Omron|D4NS|D4DS", "Omron D4NS datasheet", "https://www.ia.omron.com"),
    (r"(?i)PATLITE|Emission lamp", "PATLITE LR4 instructions", "https://www.patlite.com"),
    (r"(?i)DIN rail|End clamp|terminals|DC distribution|Wiring duct", "AutomationDirect DIN-rail parts", "https://www.automationdirect.com"),
    (r"(?i)Justrite|cylinder stand", "Justrite 35306 assembly instructions", "https://www.justrite.com"),
    (r"(?i)Macurco|OX-6", "Macurco OX-6 manual", "https://www.macurco.com"),
    (r"(?i)HEPA|McMaster|cylinder|regulator|valve", "McMaster-Carr product pages", "https://www.mcmaster.com"),
    (r"(?i)PicoScope", "Pico Technology 4824A", "https://www.picotech.com"),
    (r"(?i)Red Pitaya", "Red Pitaya STEMlab 125-14", "https://redpitaya.com"),
]


def source(name, pid):
    for rx, txt, url in SRC:
        if re.search(rx, name):
            return txt, url
    if pid.startswith("MK-"):
        return "our part: cad/ft_model.py MADE (positions from the model)", ""
    return "estimate (positions from the model)", ""


# ------------------------------------------------------------------------------------------------ fasteners: type and tool
HEX_SHCS = {"M2": "1.5 mm", "M2.5": "2 mm", "M3": "2.5 mm", "M4": "3 mm", "M5": "4 mm", "M6": "5 mm", "M8": "6 mm",
            "M10": "8 mm", "M12": "10 mm"}
HEX_BH = {"M2": "1.3 mm", "M3": "2 mm", "M4": "2.5 mm", "M5": "3 mm", "M6": "4 mm", "M8": "5 mm", "M10": "6 mm", "M12": "8 mm"}


def head_dia(u):
    V, a = u["V"], np.asarray(u.get("axis", (0, 0, 1)), float)
    c = V.mean(0)
    r = np.linalg.norm((V - c) - np.outer((V - c) @ a, a), axis=1)
    return 2 * float(np.percentile(r, 99))


def fastener_spec(u):
    if re.match(r"^Front-post foot screws", u["name"]):       # three kinds in one part: told apart by the head
        hd = head_dia(u)
        if hd > 18:
            return dict(type="M12 flat head (ISO 10642)", tool="8 mm hex key", torque="", src="ISO 10642")
        if hd > 9.5:
            return dict(type="M6 button head (ISO 7380)", tool="4 mm hex key", torque="", src="ISO 7380")
        return dict(type="#10 wood screw", tool="#2 Phillips driver", torque="", src="estimate")
    n = u["part"]
    fk = u.get("fkind", "screw")
    size = re.search(r"\b(M\d+(?:\.\d)?)\b", n)
    size = size.group(1) if size else ""
    inch = re.search(r"(\d/\d+-\d+|#\d+|1/4-20)", n)
    if fk == "tnut":
        typ = re.search(r"\b(13117|13129|13025|13049|13115)\b", n)
        return dict(type=f"80/20 drop-in T-nut {typ.group(1) if typ else ''}".strip(), tool="hand (drop in, turn 90°)",
                    torque="", src="https://8020.net/13117.html")
    if fk == "washer":
        return dict(type="washer", tool="hand", torque="", src="")
    if fk == "nut":
        if "3/8-16" in n:
            return dict(type="3/8-16 nut", tool="9/16 in. socket wrench", torque="", src="estimate")
        return dict(type=f"nut {size}".strip(), tool="wrench", torque="", src="estimate")
    if re.search(r"(?i)rivet", n):
        return dict(type="3/32 in. blind rivet", tool="hand riveter", torque="", src="estimate")
    if re.search(r"(?i)wood screws?", n):
        return dict(type="#10 wood screw", tool="#2 Phillips driver", torque="", src="estimate")
    if re.search(r"(?i)banjo", n):
        return dict(type="M8 x 1.25 banjo bolt", tool="13 mm wrench", torque="", src="estimate")
    if re.search(r"(?i)button head|button\b", n):
        return dict(type=f"{size} button head (ISO 7380)", tool=f"{HEX_BH.get(size, '4 mm')} hex key", torque="",
                    src="ISO 7380")
    if re.search(r"(?i)flat head", n):
        return dict(type=f"{size} flat head (ISO 10642)", tool=f"{HEX_BH.get(size, '2 mm')} hex key", torque="",
                    src="ISO 10642")
    if inch and "1/4-20" in n:
        return dict(type="1/4-20 socket head", tool="3/16 in. hex key", torque="", src="estimate")
    if inch and "#10" in n:
        return dict(type="#10-32 socket head", tool="5/32 in. hex key", torque="", src="estimate")
    return dict(type=f"{size or 'M?'} socket head (ISO 4762)", tool=f"{HEX_SHCS.get(size, '3 mm')} hex key", torque="",
                src="ISO 4762")


# ------------------------------------------------------------------------------------------------ geometry
_BVH = {}


def _bvh(u):
    import fcl
    k = id(u)
    if k not in _BVH:
        m = fcl.BVHModel()
        m.beginModel(len(u["V"]), len(u["F"]))
        m.addSubModel(u["V"].astype(np.float64), u["F"].astype(np.int32))
        m.endModel()
        _BVH[k] = fcl.CollisionObject(m, fcl.Transform())
    return _BVH[k]


def box_gap(a, b):
    return float(np.max(np.maximum(a["lo"] - b["hi"], b["lo"] - a["hi"])))


def dist(a, b):
    import fcl
    if box_gap(a, b) > TOUCH:
        return 1e9
    req = fcl.DistanceRequest()
    res = fcl.DistanceResult()
    return float(fcl.distance(_bvh(a), _bvh(b), req, res))


def contacts(units, tol=TOUCH):
    """{i: set(j)} for units within tol of each other (boxes first, then the triangles)."""
    n = len(units)
    lo = np.array([u["lo"] for u in units])
    hi = np.array([u["hi"] for u in units])
    out = collections.defaultdict(set)
    for i in range(n):
        g = np.max(np.maximum(lo[i] - hi, lo - hi[i]), axis=1)
        for j in np.nonzero(g <= tol)[0]:
            j = int(j)
            if j <= i:
                continue
            if dist(units[i], units[j]) <= tol:
                out[i].add(j)
                out[j].add(i)
    return out


def ray_hits(u, origin, d, L):
    """Does the segment origin + t d (0 < t < L) cross unit u's triangles?"""
    p1 = origin + d * L
    lo = np.minimum(origin, p1) - 0.5
    hi = np.maximum(origin, p1) + 0.5
    if np.any(u["lo"] > hi) or np.any(u["hi"] < lo):
        return False
    V, F = u["V"].astype(np.float64), u["F"]
    v0, v1, v2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    e1, e2 = v1 - v0, v2 - v0
    pv = np.cross(d, e2)
    det = np.einsum("ij,ij->i", e1, pv)
    ok = np.abs(det) > 1e-12
    inv = np.zeros_like(det)
    inv[ok] = 1.0 / det[ok]
    tv = origin - v0
    uu = np.einsum("ij,ij->i", tv, pv) * inv
    qv = np.cross(tv, e1)
    vv = (qv @ d) * inv
    t = np.einsum("ij,ij->i", e2, qv) * inv
    hit = ok & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (t > 0.5) & (t < L)
    return bool(hit.any())


def line_ends(u):
    V = u["V"]
    c = V.mean(0)
    w, Uv = np.linalg.eigh(np.cov((V - c).T))
    t = (V - c) @ Uv[:, 2]
    a = V[np.argmin(t)]
    b = V[np.argmax(t)]
    da = np.linalg.norm(V - a, axis=1)
    b = V[np.argmax(da)]
    db = np.linalg.norm(V - b, axis=1)
    a = V[np.argmax(db)]
    return a.astype(float), b.astype(float)


# ------------------------------------------------------------------------------------------------ the procedure
def module_of(name, stage):
    for mid, st, title, rxs in MODULES:
        if st != stage:
            continue
        for k, rx in enumerate(rxs):
            if re.search(rx, name):
                return mid, k
    return None, None


REFIT = collections.defaultdict(dict)    # stage -> {first fastener unit name: blocker unit name}


# Order fixes from Edison's review of this procedure (out/edison/artifacts/assembly_order_review.md, 2026-12-12):
# (stages or None for all, regex of the device that must wait, regex of the devices that go first, Edison's fix number)
EDISON_AFTER = [
    (None, r"^Gantry braces|^Gantry knee braces|^Brace pivots", r"^Gantry cross-beam", 3),
    (None, r"^(SCANLAB hurrySCAN|hurrySCAN|Scan-head flange plate|Flange-to-beam angle|Head-plate gussets)",
     r"^(Head far-side support plate|Far-side support angle brackets|Head-plate top flange)", 5),
    (None, r"^LINOS", r"^SCANLAB hurrySCAN 25", 5),
    (None, r"^Photodiode branch plate", r"^Photodiode branch standoffs", 6),
    (None, r"^Photodiode branch (fold|optics|cage|detector)", r"^Photodiode branch plate", 6),
    (None, r"^Photodiode branch (optics|detector)", r"^Photodiode branch (fold|cage)", 6),
    (None, r"^Mains cord into the cabinet", r"^Cabinet gland M20, mains", 4),
    (None, r"^FT-0 rod collar", r"^Piston rod", 16),
    (None, r"^Layer camera lens", r"^Layer camera: ", 17),
    (None, r"^Layer camera: ", r"^(Layer camera wedge|Camera post)", 17),
    (None, r"^Camera port window's filter", r"^Camera port window,", 17),
    (None, r"^Gas panel", r"^Argon supply: cylinder stand", 18),
    (None, r"^Argon supply: (flowmeter regulator|regulator)", r"^Argon supply: (size 300 cylinder|Harris two-cylinder header|header outlet)", 18),
    (None, r"^Argon supply: (hose|hose ends|pigtail)", r"^Argon supply: (flowmeter regulator|regulator|Harris)", 18),
    (None, r"^Argon supply: (size 300 cylinder|Harris)", r"^Argon supply: cylinder stand", 26),
    (None, r"^Argon feed line", r"^Gas panel: 1/4 in. 6061 plate", 18),
    (None, r"^Exhaust HEPA housing", r"^Exhaust HEPA cradle", 19),
    (None, r"^Trace sample line", r"^Trace sample: tap fitting", 20),
    (None, r"^Trace sample: 1/4 in. 316 tube", r"^Trace sample: G-04's fittings", 20),
    (None, r"^Stage shield", r"^(Carriage bracket and arm|Hopper, |X-LSM carriage)", 25),
]
# a fastener that only touches a part (not one it joins): the carriage screws brush the stage shield (Edison 25)
FJOIN_DROP = [(r"^Bracket screws to the carriage", r"^Stage shield")]
EDISON_USED = collections.defaultdict(set)      # fix number -> stages it changed the order in


def edison_after(stage, nonf, after):
    for sts, later, earlier, fix in EDISON_AFTER:
        if sts and stage not in sts:
            continue
        L = [d for d in nonf if re.search(later, d)]
        E = [d for d in nonf if re.search(earlier, d)]
        for d in L:
            for e in E:
                if e != d and not re.search(later, e):
                    if e not in after[d]:
                        after[d].add(e)
                    EDISON_USED[fix].add(stage)


# Hold points (Edison's fixes 1, 14, 15, 22, 24, 36, 40): checks that end each stage; nothing is energized before them
HOLDS = {
    "S1": ("Hold point: the frame square, level and plumb under load; every joint reached and tight; nothing energized",
           "tape, level, hex keys", "fixes 1, 3 and 40: de-energized mechanical sign-off before S2 (estimate: diagonals "
           "within 1 mm, level 0.5 mm/m)"),
    "S2": ("Hold point: protective earth, then the interlock chain with the laser's emission inhibited; guide laser only",
           "multimeter, guide laser", "fixes 14 and 15: earth continuity on frame, box, door and cabinet; interlocks, "
           "E-stop, key and reset proven; the LSO signs off before any process emission"),
    "FT-0": ("Hold point: gas leak check, O2 monitors calibrated, heater cutout proven, a powder-free hot test",
             "leak detector, O2 calibration gas", "fixes 18, 21 and 22: within the weakest part's rating; EHS approves "
             "the exhaust and the powder handling before the first tracks"),
    "FT-1": ("Hold point: powder-free motion check of both stages, then a dry run of the dose and stroke",
             "Zaber Launcher", "fixes 24 and 25: limits, home direction and cable travel with the shield on"),
    "FT-1T3": ("Hold point: the FT-1 checks again for the swapped cassette, nozzle and hopper",
               "leak detector, Zaber Launcher", "fixes 29 to 31 and 40: every swap repeats the checks it touched"),
    "FT-1V": ("Hold point: pump-down and leak-rate check of the closed cube; vent path; interlock, gas and heater checks again",
              "vacuum gauge", "fixes 33 to 36 and 40: each KF joint ring-and-clamp checked; no positive pressure in the cube"),
}


def build_stage(stage, prev_units, units, arrivals, after=None):
    """Steps for one stage: [dict]. prev_units: the stage before's units (or [])."""
    kept, moved, new, gone = U.diff(prev_units, units) if prev_units else ([], [], [u for u in units], [])
    placed_names = {b["name"] for a, b in kept}
    todo = [u for u in new if u["kind"] != "context"] + [b for a, b in moved]
    moved_names = {b["name"] for a, b in moved}
    ctx = [u for u in units if u["kind"] == "context"]
    idx = {u["name"]: i for i, u in enumerate(units)}
    t0 = time.time()
    C = contacts(units)
    print(f"  {stage}: contacts in {time.time() - t0:.0f} s ({sum(len(v) for v in C.values()) // 2} pairs)", flush=True)
    steps = []

    def add(**kw):
        kw.setdefault("stage", stage)
        kw["id"] = f"{stage}-{len(steps) + 1:03d}"
        steps.append(kw)
        return kw

    # 0. removals (gone) and the parts that move: unfasten first, lines first
    if gone:
        gl = sorted(gone, key=lambda u: (u["kind"] != "line", u["kind"] != "fastener", -u["hi"][2]))
        groups = collections.OrderedDict()
        for u in gl:
            groups.setdefault((u["kind"] == "fastener", u["device"] if u["kind"] != "fastener" else u["part"]), []).append(u)
        for (isf, dev), us in groups.items():
            add(kind="remove", section="remove", title=f"Remove: {short(dev)}", units=[u["name"] for u in us],
                device=dev, tool=fastener_spec(us[0])["tool"] if isf else "hand", prereq=[], support=[],
                what=why(dev)[0], why="not in this stage: taken off and put back on the shelf")
    # 1. unpack and stage the stage's boxes
    for b in arrivals:
        if b.get("pickup"):
            add(kind="pickup", section="unpack", title=f"Pick up: {b['vendor']} ({b['ids']}), ready {b['arrival']}",
                units=[], device=b["vendor"], tool="car", prereq=[], support=[], what=b["items"][:120],
                why="collected on its ship day, 15 minutes from campus: no transit time (Sterling's follow-up)")
        add(kind="unpack", section="unpack", title=f"Unpack: {b['vendor']} ({b['ids']})", units=[], device=b["vendor"],
            tool="box cutter", prereq=[], support=[], what=b["items"][:120],
            why=f"arrived {b['arrival']}{' (picked up at OSH Cut, Spanish Fork)' if b.get('pickup') else ''}; "
                f"packing out, each part set on the staging table")
    # a fastener-named piece of a bought device (a valve's coil nut) travels with its device
    dkinds = collections.defaultdict(set)
    for u in units:
        dkinds[u["device"]].add(u["kind"])
    for u in todo:
        if u["kind"] == "fastener" and dkinds[u["device"]] - {"fastener"}:
            u["kind"] = "part"
    # placement groups: devices (a split member, bracket or screw is its own device)
    by_dev = collections.OrderedDict()
    for u in todo:
        by_dev.setdefault(u["device"], []).append(u)
    nonf = {d: us for d, us in by_dev.items() if us[0]["kind"] != "fastener"}
    fast = [u for u in todo if u["kind"] == "fastener"]
    # fasteners: what each joins (non-fastener units within TOUCH), and its T-nut
    fjoin, ftnut = {}, {}
    for u in fast:
        i = idx[u["name"]]
        js = [units[j] for j in C.get(i, ())]
        fjoin[u["name"]] = [v["name"] for v in js if v["kind"] != "fastener"
                            and not any(re.search(a, u["name"]) and re.search(b, v["name"]) for a, b in FJOIN_DROP)]
        ftnut[u["name"]] = [v["name"] for v in js if v["kind"] == "fastener" and v.get("fkind") in ("tnut", "nut", "washer")]
    # supports: for each device, the touching units below it or the members/large parts it is fixed to
    def supports_of(us):
        names = {u["name"] for u in us}
        lo_z = min(u["lo"][2] for u in us)
        out = set()
        for u in us:
            for j in C.get(idx[u["name"]], ()):
                v = units[j]
                if v["name"] in names or v["kind"] == "fastener":
                    continue
                vol_v = np.prod(np.maximum(v["hi"] - v["lo"], 1))
                vol_u = np.prod(np.maximum(u["hi"] - u["lo"], 1))
                if v["hi"][2] <= lo_z + 3.0 or v["lo"][2] < lo_z - 1.0 or vol_v > 2 * vol_u:
                    out.add(v["name"])
        return out
    sup = {d: supports_of(us) for d, us in nonf.items()}
    for d in nonf:
        if any(u["kind"] == "context" for u in ctx) and min(u["lo"][2] for u in nonf[d]) <= U_bench_z() + 2:
            sup[d].add("Bench top")
    dev_of = {}
    for d, us in nonf.items():
        for u in us:
            dev_of[u["name"]] = d
    # sections and modules
    sec = {d: section_of(us[0], stage) for d, us in nonf.items()}
    mod = {}
    for d, us in nonf.items():
        m, k = module_of(d, stage)
        if m:
            mod[d] = (m, k)
    nb = 0
    for d, us in nonf.items():                       # each brace with the 14014 pivots on its ends: a table build
        if re.match(r"^Gantry braces", d):
            nb += 1
            m = f"brace-{nb}"
            MOD_TITLE[m] = f"Brace {nb} with its 14014 pivots"
            mod[d] = (m, 0)
            for j in C.get(idx[us[0]["name"]], ()):
                v = units[j]
                if re.match(r"^Brace pivots", v["part"]) and v["device"] in nonf:
                    mod[v["device"]] = (m, 1)
    # order devices: sections in order; in a section, modules first (built on the table), then the rest by support
    done = set(placed_names) | {u["name"] for u in ctx}
    order = []

    after = after if after is not None else {}
    after = collections.defaultdict(set, {k: set(v) for k, v in after.items()})
    edison_after(stage, nonf, after)

    def ready(d):
        return (all((s in done) or (s not in dev_of) or dev_of.get(s) in order_set for s in sup[d])
                and all(x in order_set or x not in nonf for x in after.get(d, ())))
    order_set = set()
    mod_devs = collections.defaultdict(list)
    for d, (m, k) in mod.items():
        mod_devs[m].append(d)
    for m in mod_devs:
        mod_devs[m].sort(key=lambda d: (mod[d][1], min(u["lo"][2] for u in nonf[d])))

    def item_ready(it):
        if it.startswith("@"):
            ds = mod_devs[it[1:]]
            ext = {s_ for d in ds for s_ in sup[d] if dev_of.get(s_) not in ds}
            aft = {x for d in ds for x in after.get(d, ())} - set(ds)
            return (all((s_ in done) or (s_ not in dev_of) or dev_of.get(s_) in order_set for s_ in ext)
                    and all(x in order_set or x not in nonf for x in aft))
        return ready(it)

    def item_key(it):
        ds = mod_devs[it[1:]] if it.startswith("@") else [it]
        us_ = [u for d in ds for u in nonf[d]]
        return (min(u["lo"][2] for u in us_), -sum(np.prod(u["hi"] - u["lo"]) for u in us_))
    for s in SECTIONS[stage] + ["electrical", "lines"]:
        devs = [d for d in nonf if sec[d] == s and d not in order_set and d not in mod]
        mods = sorted({mod[d][0] for d in nonf if d in mod and sec[mod_devs[mod[d][0]][0]] == s
                       and not set(mod_devs[mod[d][0]]) <= order_set})
        if s == "lines":
            devs.sort(key=lambda d: min(u["lo"][2] for u in nonf[d]))
            for d in devs:
                order.append(("line", None, [d]))
                order_set.add(d)
            continue
        pend = sorted(devs + [f"@{m}" for m in mods], key=item_key)
        guard = 0
        while pend and guard < 10000:
            guard += 1
            for k, it in enumerate(pend):
                if item_ready(it):
                    break
            else:                                       # a cycle (touching side by side): the lowest goes first,
                def after_met(it):                      # of those whose explicit order (Edison's fixes) is met
                    ds_ = mod_devs[it[1:]] if it.startswith("@") else [it]
                    aft_ = {x for d in ds_ for x in after.get(d, ())} - set(ds_)
                    return all(x in order_set or x not in nonf for x in aft_)
                k = next((k_ for k_, it_ in enumerate(pend) if after_met(it_)), 0)
            it = pend.pop(k)
            if it.startswith("@"):
                ds = mod_devs[it[1:]]
                order.append(("module", it[1:], ds))
                order_set.update(ds)
            else:
                order.append(("place", None, [it]))
                order_set.add(it)
    # leftovers (a section not listed for the stage)
    for d in nonf:
        if d not in order_set:
            order.append(("place", None, [d]))
            order_set.add(d)
    # emit steps: T-nuts before the part whose screws use them, fasteners as soon as all they join is in
    fdone = set()
    tn_of_screw = {}
    for f in fast:
        tn_of_screw[f["name"]] = [t for t in ftnut[f["name"]] if t in {x["name"] for x in fast}]
    in_place = set(done)
    step_of = {}

    def emit_fasteners(force=False, scope=None, module=None):
        groups = collections.OrderedDict()
        rides = {t for s_ in fast if s_.get("fkind") == "screw" and s_["name"] not in fdone for t in ftnut[s_["name"]]}
        for f in fast:
            if f["name"] in fdone or f.get("fkind") in ("tnut",):
                continue
            if (stage == "S1" and "wood screw" in fastener_spec(f)["type"]
                    and not any(s_["kind"] == "level" for s_ in steps)):
                continue                                # anchored to the bench only once square and level (Edison 1)
            if f.get("fkind") in ("washer", "nut") and f["name"] in rides:
                continue
            j = fjoin[f["name"]]
            if scope is not None and not (j and all(x in scope for x in j)):
                continue
            if (j and all(x in in_place for x in j)) or (force and True):
                host = min(j, key=lambda x: 0) if j else ""
                key = (f["part"], tuple(sorted(j)))
                groups.setdefault(key, []).append(f)
        for (part, j), fs in groups.items():
            spec = fastener_spec(fs[0])
            jj = [x for x in j]
            names = [f["name"] for f in fs]
            # washers and nuts that go with these screws
            extra = []
            for f in fs:
                for t in ftnut[f["name"]]:
                    tu = next((x for x in fast if x["name"] == t), None)
                    if tu is not None and tu.get("fkind") in ("washer", "nut") and t not in fdone and t not in names \
                            and t not in extra:
                        extra.append(t)
            pre = [step_of[x] for x in jj if x in step_of]
            pre += [step_of[t] for f in fs for t in tn_of_screw.get(f["name"], []) if t in step_of]
            n = len(fs)
            blk = [REFIT[stage][f["name"]] for f in fs if f["name"] in REFIT[stage]]
            blk = sorted(set(blk))
            if blk:
                add(kind="takeoff", section=steps[-1]["section"] if steps else "frame",
                    title=f"Take off {short(blk[0], 50)} for the hex key's reach", units=blk, device=blk[0], tool="hand",
                    prereq=[], support=[], what=why(blk[0])[0], why="it sits on the screws' axis; it goes back right after")
            st = add(kind="fasten", section=steps[-1]["section"] if steps else "frame",
                     title=f"{n} x {spec['type']}" + (f": {short(dev_of.get(jj[0], jj[0]))}" if jj else ""),
                     units=names + extra, device=part, tool=spec["tool"],
                     fasteners=dict(type=spec["type"], count=n, tool=spec["tool"], torque=spec["torque"] or "not set: no joint in fasteners/schedule.py",
                                    source=spec["src"]),
                     prereq=sorted(set(pre)), support=jj, what=why(part)[0] or spec["type"], why=why(part)[1])
            if blk:
                st["takeoff"] = blk
                add(kind="refit", section=st["section"], title=f"Refit {short(blk[0], 60)}", units=blk, device=blk[0],
                    tool="hand", prereq=[st["id"]], support=[], what=why(blk[0])[0], why="back where it was")
            if module:
                st["module"] = module
                st["kind"] = "module-fasten"
                fdone_module[module].extend(names + extra)
            for x in names + extra:
                fdone.add(x)
                in_place.add(x)
                step_of[x] = st["id"]

    def tnuts_for(us, d):
        tn = []
        for f in fast:
            if f["name"] in fdone:
                continue
            if f.get("fkind") == "tnut" and any(x in {u["name"] for u in us} for x in
                                               [y for s in fast if f["name"] in ftnut.get(s["name"], []) for y in fjoin[s["name"]]]):
                tn.append(f)
        return tn

    def place_tnuts(us, d, section):
        tn = tnuts_for(us, d)
        if tn:
            hosts = sorted({h for t in tn for h in fjoin[t["name"]] if h not in {u["name"] for u in us}})
            st = add(kind="tnut", section=section, title=f"{len(tn)} T-nut{'s' if len(tn) > 1 else ''} into the slot"
                     + (f": {short(dev_of.get(hosts[0], hosts[0]))}" if hosts else ""), units=[t["name"] for t in tn],
                     device=tn[0]["part"], tool="hand", fasteners=dict(type=fastener_spec(tn[0])["type"], count=len(tn),
                                                                       tool="hand (drop in, turn 90°)", torque="",
                                                                       source="https://8020.net/13117.html"),
                     prereq=sorted({step_of[h] for h in hosts if h in step_of}), support=hosts,
                     what="80/20 drop-in T-nut", why="the bracket's screws thread into it")
            for t in tn:
                fdone.add(t["name"])
                in_place.add(t["name"])
                step_of[t["name"]] = st["id"]

    def place(kind, d, module=None, k=None, nmod=None):
        us = nonf[d]
        if not module:                                  # T-nuts the device's screws thread into go in first
            place_tnuts(us, d, sec[d])
        what, w = why(d)
        src = source(d, us[0]["pid"])
        pre = sorted({step_of[s] for s in sup[d] if s in step_of})
        mv = d in {dev_of.get(n) for n in moved_names}
        title = (f"{MOD_TITLE[module]} {k}/{nmod}: {short(d)}" if module else
                 ("Move: " if mv else "") + short(d))
        st = add(kind=("module-part" if module else "move" if mv else kind), section=sec[d], title=title,
                 units=[u["name"] for u in us], device=d, tool="hand", prereq=pre,
                 support=sorted(sup[d]) if not module else ["assembly table"] if k == 1 else sorted(sup[d]),
                 module=module, what=what or short(d), why=w, source=src[0], url=src[1], pid=us[0]["pid"])
        for u in us:
            in_place.add(u["name"])
            step_of[u["name"]] = st["id"]

    def _level():
        add(kind="level", section="level", title="Level the frame: a level on both rails, shim the feet",
            units=[], device="", tool="24 in. level, shims", prereq=[steps[-1]["id"]], support=[],
            what="leveling", why="the box's floor must be level so the powder layer is even (estimate: 0.5 mm/m); "
                                 "then the feet are screwed to the bench and the bracket screws tightened in passes")
        emit_fasteners()                                # the wood screws, now that it is square and level

    for kind, m, ds in order:
        if (stage == "S1" and sec[ds[0]] not in ("frame", "level") and any(s["section"] == "frame" for s in steps)
                and not any(s["kind"] == "level" for s in steps)):
            _level()                                    # level once the frame stands, before anything goes on it
        if kind == "module":
            # build on the table: each part, its fasteners among module parts; then the install
            nmod = len(ds)
            add(kind="module-start", section=sec[ds[0]], title=f"{MOD_TITLE[m]}: laid out on the assembly table (exploded)",
                units=[u["name"] for d in ds for u in nonf[d]], device=m, tool="", prereq=[], support=["assembly table"],
                module=m, what=MOD_TITLE[m], why="built on the table part by part, then carried to the machine as one")
            scope = {u["name"] for d in ds for u in nonf[d]}
            for k, d in enumerate(ds, 1):
                place("place", d, module=m, k=k, nmod=nmod)
                emit_fasteners(scope=scope, module=m)
            msup = set()
            for d in ds:
                msup |= {s for s in sup[d] if dev_of.get(s) not in ds}
            place_tnuts([u for d in ds for u in nonf[d]], ds[0], sec[ds[0]])
            add(kind="install", section=sec[ds[0]], title=f"{MOD_TITLE[m]}: onto the machine",
                units=[u["name"] for d in ds for u in nonf[d]] + [f for f in fdone_module.get(m, [])], device=m,
                tool="hand", prereq=sorted({step_of[s] for s in msup if s in step_of}), support=sorted(msup), module=m,
                what=MOD_TITLE[m], why="carried from the table and set in place")
            emit_fasteners()
        elif kind == "line":
            d = ds[0]
            place("lay", d)
            emit_fasteners()
        else:
            place("place", ds[0])
            emit_fasteners()
        if stage in ("S1",) and kind == "place" and sec[ds[0]] == "frame" and not any(
                s["kind"] == "square" for s in steps) and _frame_closed(steps, nonf, sec):
            add(kind="square", section="level", title="Square the base: measure both diagonals, tap to equal, tighten",
                units=[], device="", tool="tape measure, square, 4 mm hex key", prereq=[steps[-1]["id"]], support=[],
                what="squaring", why="diagonals within 1 mm (estimate), so the posts stand plumb")
    emit_fasteners(force=False)
    left = [f["name"] for f in fast if f["name"] not in fdone]
    if left:
        add(kind="fasten", section="lines", title=f"{len(left)} more fasteners", units=left, device="fasteners",
            tool="hex keys", prereq=[], support=[], what="fasteners", why="(joined parts not found: position from the model)")
        for x in left:
            fdone.add(x)
    if stage == "S1" and not any(s["kind"] == "level" for s in steps):
        _level()
    if stage in HOLDS:
        t_, tool_, why_ = HOLDS[stage]
        add(kind="check", section="check", title=t_, units=[], device="", tool=tool_, prereq=[steps[-1]["id"]],
            support=[], what="hold point (Edison's review)", why=why_)
    return steps


def U_bench_z():
    import ft_model as M
    return float(M.P["bench_z"])


def _frame_closed(steps, nonf, sec):
    n = sum(1 for s in steps if s["kind"] == "place" and s["section"] == "frame")
    return n >= 10


MOD_TITLE = {m[0]: m[2] for m in MODULES}
fdone_module = collections.defaultdict(list)


def emit_fasteners_module(m, ds):
    return None


def short(s, n=70):
    s = re.sub(r"\s*\(([^()]*)\)\s*$", "", s) if len(s) > n else s
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


# ------------------------------------------------------------------------------------------------ arrivals
def arrivals():
    rows = list(csv.DictReader(open(FT / "orders" / "out" / "boxes.csv")))
    by = collections.defaultdict(list)
    for r in rows:
        by[r["first_stage"]].append(dict(vendor=r["vendor"], ids=r["ids"], items=r["items"], arrival=r["arrival_date"],
                                         cost=r["display"], pickup="OSH Cut" in r["vendor"]))
    # Sterling's follow-up (2026-12-12): OSH Cut is in Spanish Fork, 15 minutes from campus; its parts are collected on
    # their ship day (Priority Rush: 2 business days, so ordered Mon Dec 14, ready Wed Dec 16; Standard: Fri Dec 18)
    by["S1"].append(dict(vendor="OSH Cut, Spanish Fork", ids="MK (flat set)", arrival="2026-12-16",
                         items="the flat set: laser-cut, bent, tapped and countersunk plates (flat/README.md)",
                         cost="$1,500-2,500", pickup=True))
    by["S1"].sort(key=lambda b: b["arrival"])
    return by


# ------------------------------------------------------------------------------------------------ check
def early_units(all_steps, stage_units):
    """stage_units, plus the units a step puts in at a stage before the one whose model first draws them. A fix can
    move a step to an earlier stage: the box and its mounting screws go on in S1, before the scan head (shop/box-feet,
    fasteners/apply_procedure.py), though the model draws them from S2. Each such unit joins every stage from its
    step's on, so the check sees it where the procedure puts it: placed, holding up what rests on it, in a tool's way,
    and kept (not new) in the stage that draws it."""
    first = {}
    for k, st in enumerate(STAGES):
        for u in stage_units[st]:
            first.setdefault(u["name"], (k, u))
    out = {st: list(us) for st, us in stage_units.items()}
    for s in all_steps:
        k = STAGES.index(s["stage"])
        for n in s.get("units", []):
            if n in first and first[n][0] > k:
                for st in STAGES[k:first[n][0]]:
                    if all(v["name"] != n for v in out[st]):
                        out[st].append(first[n][1])
    return out


def check(all_steps, stage_units):
    F0 = None
    """Fail on: a step before a prerequisite, a part with nothing in place under or beside it, a blocked screw, a line
    before either end, a unit placed twice or never. Returns (ok, findings)."""
    drawn = stage_units                                 # as the model draws each stage
    stage_units = early_units(all_steps, stage_units)
    first = {}
    for k, st in enumerate(STAGES):
        for u in drawn[st]:
            first.setdefault(u["name"], k)
    # what the model keeps from the stage before: a blocker in it needs a take-off and refit, not a new order. A step
    # moved to an earlier stage (the box's screws, into S1) is judged by the stage that draws its units
    drawn_kept = {st: {a["name"] for a, b in U.diff(drawn[STAGES[k - 1]], drawn[st])[0]} if k else set()
                  for k, st in enumerate(STAGES)}
    F = collections.defaultdict(list)
    F["refit"] = []
    F["_refit"] = []
    pos = {s["id"]: k for k, s in enumerate(all_steps)}
    for s in all_steps:
        for p in s.get("prereq", []):
            if p not in pos or pos[p] >= pos[s["id"]]:
                F["order"].append(f"{s['id']} needs {p} first")
    for stage in STAGES:
        units = stage_units[stage]
        um = {u["name"]: u for u in units}
        steps = [s for s in all_steps if s["stage"] == stage]
        prev = stage_units[STAGES[STAGES.index(stage) - 1]] if stage != STAGES[0] else []
        kept = {a["name"] for a, b in U.diff(prev, units)[0]} if prev else set()
        placed = set(kept) | {u["name"] for u in units if u["kind"] == "context"}
        count = collections.Counter()
        mod_units = collections.defaultdict(set)
        for s in steps:
            if s["kind"] in ("module-part", "module-fasten") and s.get("module"):
                pass
        for s in steps:
            if s["kind"] in ("module-part", "module-fasten") and s.get("module"):
                mod_units[s["module"]].update(s["units"])
            if s["kind"] in ("remove", "unpack", "pickup", "check", "square", "level", "module-start", "takeoff", "refit"):
                continue
            us = [um[n] for n in s["units"] if n in um]
            if s["kind"] == "install":
                for n in s["units"]:
                    placed.add(n)
                continue
            for u in us:
                count[u["name"]] += 1
            # support: something already in place within TOUCH (in the module: on the table or an earlier module part)
            if s["kind"] in ("place", "move", "lay", "module-part"):
                if s["kind"] == "module-part" and s.get("support") == ["assembly table"]:
                    pass
                else:
                    pool = [um[n] for n in placed if n in um] + ([um[n] for n in s.get("support", []) if n in um])
                    near = [v for v in pool if v["name"] not in s["units"] and any(box_gap(u, v) <= TOUCH for u in us)]
                    ok = any(dist(u, v) <= TOUCH for u in us for v in near)
                    if not ok:
                        F["floats"].append(f"{s['id']} {short(s['device'], 80)}: nothing in place within {TOUCH} mm")
            # lines: after both ends
            if s["kind"] == "lay":
                for u in us:
                    for e in line_ends(u):
                        near = [v for v in units if v["kind"] not in ("line", "context") and
                                np.all(v["lo"] - 15 <= e) and np.all(e <= v["hi"] + 15)]
                        if near and not any(v["name"] in placed for v in near):
                            F["line_ends"].append(f"{s['id']} {short(s['device'], 60)}: an end at {np.round(e).tolist()} "
                                                  f"is not connected yet ({short(near[0]['name'], 50)})")
            # tool access along each screw's axis
            if s["kind"] in ("fasten", "module-fasten"):
                for u in us:
                    if u.get("fkind") != "screw":
                        continue
                    d = np.asarray(u["axis"], float)
                    o = np.asarray(u["head"], float) + d * 1.0
                    joined = set(s.get("support", []))
                    pool_ = (set(mod_units.get(s.get("module"), ())) if s["kind"] == "module-fasten" else placed)
                    blockers = [v for n_, v in um.items() if n_ in placed and n_ in pool_ and n_ not in joined
                                and v["name"] != u["name"] and v["kind"] != "context" and n_ not in s.get("takeoff", [])
                                and ray_hits(v, o, d, REACH)]
                    ms = STAGES[max([STAGES.index(stage)] + [first[n] for n in s["units"] if n in first])]
                    if blockers and blockers[0]["name"] in drawn_kept[ms]:
                        F["_refit"].append((stage, s["device"], s["units"][0], blockers[0]["name"]))
                        F["refit"].append(f"{s['id']} {short(u['name'], 60)}: take off {short(blockers[0]['name'], 60)} first")
                        blockers = []
                    if blockers:
                        F["access"].append(f"{s['id']} {short(u['name'], 60)}: {short(blockers[0]['name'], 60)} on its axis")
                        F["_blocks"].append((stage, blockers[0]["device"], [um[n]["device"] for n in s.get("support", []) if n in um]))
            for n in s["units"]:
                placed.add(n)
        new = [u["name"] for u in units if u["name"] not in kept and u["kind"] != "context"]
        for n in new:
            if count[n] == 0 and n not in placed:
                F["never"].append(f"{stage}: {short(n, 80)} never placed")
        for n, c in count.items():
            if c > 1:
                F["twice"].append(f"{stage}: {short(n, 80)} placed {c} times")
    hard = ["order", "access", "line_ends", "twice", "never"]
    F.setdefault("_blocks", [])
    F.setdefault("_refit", [])
    ok = all(not F[k] for k in hard)
    return ok, F


# ------------------------------------------------------------------------------------------------ BOM counts
BOM = [  # (parts.csv row, what, regex for the count in the row's item text, regex on the model's fastener part names)
    ("E4", "30-4302 corner brackets", r"(\d+) x 30-4302", r"^Frame corner brackets"),
    ("E4", "M6 button heads", r"(\d+) M6 button heads", r"^Bracket screws, M6 button heads"),
    ("E4", "drop-in T-nuts at the brackets (13117 and 13129)", (r"\((\d+) x 13117", r"; (\d+) x 13129 and"), r"^Drop-in T-nuts"),
    ("E4", "14014 pivots", r"(\d+) x 14014", r"^Brace pivots"),
    ("E4", "30-2565 supports", r"(\d+) x 30-2565", r"^Gantry knee braces, front"),
    ("L12", "30-4302 brackets", r"(\d+) x 30-4302", r"^Fiber supports: 80/20 30-4302"),
    ("L12", "13117 T-nuts", r"(\d+) x 13117", r"^Fiber supports: 13117"),
    ("L12", "MS21919 loop clamps", r"(\d+) x MS21919", r"^Fiber supports: cushioned loop"),
    ("E2", "1/4-20 plate screws (P108176)", r"(\d+) x P108176", r"^Cube plate screws"),
]


def bom_counts(stage_units):
    rows = {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}
    out = []
    allu = {}
    for st in STAGES:
        for u in stage_units[st]:
            allu.setdefault(u["name"], u)
    for pid, what, rx, mrx in BOM:
        r = rows.get(pid, {})
        txt = " ".join(r.get(k, "") for k in ("item", "part_number"))
        ms = [int(x) for r_ in ((rx,) if isinstance(rx, str) else rx) for x in re.findall(r_, txt)]
        csvn = sum(ms) if ms else None
        mod = sum(1 for n, u in allu.items() if re.search(mrx, u["part"]))
        out.append(dict(row=pid, item=what, parts_csv=csvn, model=mod,
                        match=(csvn == mod) if csvn is not None else None))
    return out


# ------------------------------------------------------------------------------------------------ main
def main():
    OUT.mkdir(exist_ok=True)
    stage_units = {st: U.load(st) for st in STAGES}
    arr = arrivals()
    after = {st: collections.defaultdict(set) for st in STAGES}
    for it in range(5):
        steps = []
        prev = []
        for st in STAGES:
            t = time.time()
            fdone_module.clear()
            steps += build_stage(st, prev, stage_units[st], arr.get(st, []), after=after[st])
            print(f"{st}: {sum(1 for s in steps if s['stage'] == st)} steps, {time.time() - t:.0f} s", flush=True)
            prev = stage_units[st]
        ok, F = check(steps, stage_units)
        new = 0
        for st, dev, first, b in F.get("_refit", []):
            if first not in REFIT[st]:
                REFIT[st][first] = b
                new += 1
        for st, b, joined in F.get("_blocks", []):
            for j in joined:
                if j != b and j not in after[st][b]:
                    after[st][b].add(j)
                    new += 1
        print(f"pass {it + 1}: {len(F.get('access', []))} blocked screws, {new} new constraints", flush=True)
        if not new:
            break
    F.pop("_blocks", None)
    F.pop("_refit", None)
    json.dump({st: {k: sorted(v) for k, v in a.items()} for st, a in after.items()}, open(OUT / "constraints.json", "w"),
              indent=1)
    bom = bom_counts(stage_units)
    write(steps, ok, F, bom)
    return 0 if ok else 1


def schedule_fasteners(steps):
    """FT-1's fastener schedule (issue 485): the torque, torque tool and label fixes of every fastener step a joint in
    fasteners/schedule.py matches, made by fasteners/apply_procedure.py's label(). Its order fixes and new steps are
    keyed to v4's step ids (MOVES and the joints' new steps there): after a regeneration, map those by hand."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("apply_procedure", HERE.parent.parent / "fasteners" / "apply_procedure.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.label(steps, leave=())


def write(steps, ok, F, bom):
    import yaml
    schedule_fasteners(steps)
    doc = dict(meta=dict(title="Desktop LPBF fast track: assembly procedure, S1 to FT-1V (video version 4)",
                         generated_by="desktop-lpbf/fast-track/video/v4/procedure4.py", model=U.model_sig(),
                         stages=STAGES, check_ok=ok), steps=steps)
    (HERE / "procedure.yaml").write_text(yaml.safe_dump(doc, sort_keys=False, width=140, allow_unicode=True))
    (OUT / "check.json").write_text(json.dumps(dict(ok=ok, findings=F, bom=bom), indent=1))
    md = [f"# Procedure check: {'PASS' if ok else 'FAIL'}", ""]
    for k, v in F.items():
        md += [f"## {k}: {len(v)}", ""] + [f"- {x}" for x in v[:80]] + ([f"- ... {len(v) - 80} more"] if len(v) > 80 else []) + [""]
    md += ["## Fastener counts against parts.csv", "", "| Row | Item | parts.csv | Model | Match |", "|---|---|---|---|---|"]
    md += [f"| {b['row']} | {b['item']} | {b['parts_csv']} | {b['model']} | {b['match']} |" for b in bom]
    (OUT / "check.md").write_text("\n".join(md) + "\n")
    print("check:", "PASS" if ok else "FAIL", {k: len(v) for k, v in F.items()})


if __name__ == "__main__":
    sys.exit(main())
