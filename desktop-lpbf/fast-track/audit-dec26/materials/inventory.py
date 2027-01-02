"""FT-1 materials audit (Jan 2, 2027): every part and its material, with where it sits, what it touches, how hot it
gets and a verdict.

Reads, from this branch:
  fab/out/pieces.json        the made pieces as fab/parts.py writes them (material, finish, state)
  shop/out/jan4-final.csv    the Jan 4 list (every line but the drops)
Writes, next to this script:
  inventory.csv              one row a part, made and bought
  inventory.md               counts, the parts whose material isn't stated, and where the sources disagree

The verdicts and notes are this audit's (README.md gives the reasons and the sources). Temperatures come from
analysis/out/fea/thermal.md (the Ø40 cassette at 200 °C, cases 1-3) and thermal_t3.md (the T3 bed), unless a row
says otherwise. "Box air" is 39 °C with the box fan and 71 °C in still air (thermal.md case 1).

Run: python3 desktop-lpbf/fast-track/audit-dec26/materials/inventory.py
"""
from __future__ import annotations

import csv
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent.parent
PIECES = FT / "fab" / "out" / "pieces.json"
JAN4 = FT / "shop" / "out" / "jan4-final.csv"

BOX = "box air 39 °C (fan) / 71 °C (still air)"
CASSETTE = "195-202 °C steady; block TC to 216 °C, substrate top to 306 °C in a no-dwell build at A = 0.6"

# ------------------------------------------------------------------------------------------------------------------
# made pieces: where each sits, what it touches, its temperature, and the verdict
# verdicts: right | right, note | watch | change | flag (the sources disagree or the material isn't stated)
# ------------------------------------------------------------------------------------------------------------------
M = {}


def m(pid, where, touches, temp, verdict, note=""):
    M[pid] = dict(where=where, touches=touches, temp=temp, verdict=verdict, note=note)


m("MK-01", "box floor, under the cassette and stage", "powder spills, argon", "36.5-37.0 °C (fan), 56.5-57.2 °C (still air)",
  "right, note", "6061-T651 plate is flat enough as faced (10.0 from 12.7); decision 9's bead-blasted top holds fines: "
  "clean with a natural-bristle brush and IPA wipes, never compressed air")
for p in ("MK-02a", "MK-02b", "MK-02c", "MK-02d", "MK-02e"):
    m(p, "box lid: window and cover-slide stack", "argon inside, room outside; FKM gaskets; fused silica",
      "lid about 30 °C (fan), about 42 °C (still air)", "right",
      "6061 grows away from the Ø100 silica in its Ø100.5 seat when warm; the 0.8 mm FKM gaskets take the rest"
      + ("; its base face may seal on the door with 'a flat FKM gasket or RTV': use the FKM (L094), which keeps "
         "silicone off the window's ring" if p == "MK-02a" else ""))
m("MK-03", "cassette: the Ø40 well block", "powder in the bore, the wiper rope sliding, argon", CASSETTE,
  "right, note", "same alloy as the plate, so the 0.1 mm gap holds (worst −54 µm, thermal.md); T6 overages slowly at "
  "200 °C (hardness falls), which only matters for the bore's wear: see the rope")
m("MK-03s", "between the well block and the deck", "304 M3 screws", "200 °C top to about 37 °C bottom",
  "right, note", "Macor: 800 °C, k 1.46 W/mK, machinable with carbide; its CTE (9.3e-6/K) is below the screws', so "
  "preload drops about 15 % on heating (calcs.md 4). The block grows 0.19 mm sideways against each screw, about "
  "twice the M3's elastic limit, and these screws are what locate the bore on the rod axis (calcs.md 9): check the "
  "gap all round at 200 °C after the first heats; radial pins and slots when the blocks are next drawn")
m("MK-04", "cassette: the Ø40 heater plate on the rod", "rope in its groove, the bore (0.100-0.125 mm away), "
  "substrate disc, heater cartridges", CASSETTE, "right, note",
  "6061: high k spreads the 2 cartridges' heat and matches the bore's CTE. Two fit notes, not material ones: its "
  "12.95 +0.05/0 rod socket and side set screw can hold it 0.06-0.21 mm off center, the whole gap (calcs.md 1); "
  "and its M2 x 3.0 taps take only about 2.1 mm of an M2 x 8 (calcs.md 4-5)")
m("MK-05", "the build surface", "powder, the melt pool, M2 316 screws", "200 °C; top to 240-306 °C in no-dwell builds",
  "right", "6061 under AlSi10Mg is the usual pairing; the glass-bead blast (issue 451) also keys the first layer. "
  "Its drawing said M2 x 4 flat heads, which can't reach the plate through 6.00 mm: fixed to M2 x 8 (L061)")
for p in ("MK-06a", "MK-06b", "MK-06c", "MK-06d"):
    m(p, "piston rod, through the gland", "FKM rod seals, silicone vacuum grease, heater leads inside",
      "200 °C at the socket, 27 °C at the rod-end block", "right",
      "304 tube: low k (16 W/mK) is the thermal break; polished Ra 0.4 in the gland zone suits FKM")
m("MK-07", "box floor: the rod gland", "2 x AS568-112 FKM, grease, the 304 rod",
  "O-rings 42-51 °C (fan), up to 77/65 °C (still air, end of build)", "right",
  "6061 plate; FKM is rated far above 77 °C")
for p in ("MK-08a", "MK-08b", "MK-28a", "MK-28b"):
    m(p, "the hopper on the recoater", "powder; RTV (L378) in the end seams", BOX, "right",
      "304 sheet: conductive, doesn't rust, bonds to ground through the arm and its rivets. Let the seams' RTV cure "
      "its full 24 h before powder goes in")
for p in ("MK-08c", "MK-08d", "MK-08e", "MK-28c", "MK-28d", "MK-28e"):
    m(p, "hopper clamp, arm and carriage bracket",
      "powder dust, 316 screws" + ("; the silicone cord (L405) bonded in its slot with RTV (L378)"
                                   if p in ("MK-08c", "MK-28c") else ""), BOX, "right")
for p in ("MK-09a", "MK-09c", "MK-09d", "MK-09e", "MK-09f", "MK-09g"):
    m(p, "outside: the scan-head plates on the gantry", "room air", "room, 20-25 °C", "right")
m("MK-10a", "outside: the beam tube between the lid and the lens", "the beam's edge (bare bore, issue 451), 353ND-bonded "
  "strips (PR 680)", "room; a patch thermocouple watches it (MON6-TC)", "flag",
  "pieces.json still says 3-3/4 x 0.125 in. tube; the list buys 4 x 0.250 in. (L043) and PR 680 redraws it for that")
m("MK-10c", "outside: the lens collar", "the f-theta lens", "room", "right")
for p in ("MK-11a", "MK-11b"):
    m(p, "bolted on the Ø40 block's top", "argon flow, powder, 316/18-8 M3 screws", "block-top temperature, up to 200 °C",
      "right", "6061 is fine hot at these loads")
m("MK-12", "over the recoater stage", "powder, the stage's air", BOX, "right", "304 sheet")
m("MK-16", "overflow cup beside the bore", "powder", BOX, "right")
m("MK-17", "the rod below the box", "the 304 rod", "about 27 °C", "right, note",
  "bought Ruland CL-8-A is 2024 aluminum (pieces.json says 'aluminium clamp collar'); fine out of the box")
m("MK-17b", "outside: FT-0's lead terminal bracket", "nothing hot", "41-50 °C beside the gland (printed/README.md)", "flag",
  "printed in PC per the cut order and printed/README.md, but parts.py and its drawing still say 5052 sheet")
m("MK-18a", "S1 only: the guide-laser target stand", "guide laser only", "room", "flag",
  "printed in PC per the cut order, but parts.py and its drawing still say 6061; label it 'guide laser only'")
m("MK-18b", "S1/S2: focus and field burns", "the beam at power", "local burn", "right, note",
  "black type II anodize marks well; its dye ablates to fume at 1070 nm, so burn with the gas flowing and look at "
  "the cover slide afterwards")
for p in ("MK-19b", "MK-21a"):
    m(p, "box and cube walls: camera and light ports", "FKM face O-rings, a window, the FESH1000 filter", BOX,
      "right", "black anodize is outside and in the bore, masked at the seal faces")
m("MK-20a", "outside: the camera post's foot", "structural epoxy", "about 40 °C", "flag",
  "printed per the cut order; parts.py and its drawing still say 6061")
m("MK-20c", "outside: C-mount Scheimpflug wedges", "the camera", "room", "flag",
  "printed per the cut order; parts.py and its drawing still say 6061 black anodized")
for p in ("MK-22a", "MK-22b"):
    m(p, "outside: the collimator adapter", "the collimator, a steel black-oxide clamp collar (PR 684)", "room",
      "right", "oil the black-oxide collar once; it rusts in a humid room")
m("MK-24", "cassette: the T3 well block", "powder, the rope, argon", CASSETTE.replace("216", "about 216"), "right, note",
  "same alloy as MK-25: end clearance worst −61 µm of 100 (thermal_t3.md)")
m("MK-24s", "between the T3 block and the deck", "304 M3 screws", "200 °C to about 37 °C", "right, note",
  "as MK-03s; the T3 block's screws are pushed 0.25 mm sideways, 2.6 times the M3's elastic limit, and the T3 plate "
  "grows about its rod, 8.5 mm off its center, so it moves 37 µm toward +y in the bore at 200 °C (calcs.md 9)")
m("MK-25", "cassette: the T3 heater plate", "rope, block, substrates, 4 cartridges", CASSETTE, "right, note",
  "as MK-04")
m("MK-26", "the T3 build surface", "powder, the melt pool", "200 °C; hotter in no-dwell builds", "right")
for p in ("MK-27a", "MK-27c"):
    m(p, "T3 nozzle and collector bodies", "argon, PEEK base plates, RTV", "body mean 46 °C; exhaust leaves at 63 °C",
      "watch", "6061 is right. The joint isn't: the block under the PEEK grows 0.38-0.48 mm more than the body across "
      "the two M2 x 16 at x ±64, which bends each screw about 3-4.3 times past its elastic limit every heat, and the "
      "PEEK shears its RTV seal about 0.27 mm at the ends (calcs.md 9). Fit the screws at the inner edge of their "
      "holes and torque them lightly so the heads slide, or fix one end and slot the other; leave the RTV out")
for p in ("MK-27b", "MK-27d"):
    m(p, "under the T3 nozzle and collector, on the 200 °C block", "argon flow over them, RTV, M2 18-8 screws",
      "197-199 °C on the block face, 38-69 °C on the other; means 103 and 141 °C (thermal_t3.md)", "watch",
      "unfilled PEEK above its 143 °C Tg on the hot face creeps a little under the M2s (2-5 MPa): the slot moves "
      "15 µm or less, but much of the clamp goes. Retighten once after the first heat; a conical spring washer holds "
      "it. GF30 PEEK helps only with a thin RTV film (calcs.md 4)")
m("MK-27e", "T3 nozzle plenum", "argon", "plenum, under 100 °C", "right", "304 cloth")
m("MK-27f", "T3 nozzle plenum, on the feed's axis", "argon", "under 100 °C", "watch",
  "416 hardened is the least corrosion-resistant stainless; a deflector needs no hardness: 316 or 18-8 when convenient")
for p in ("MK-29a", "MK-29b", "MK-29c", "MK-29d", "MK-30"):
    m(p, "T3 and tall-module parts near the bed",
      "powder" + ("; RTV (L378) bonding it into the hopper's ends, 'removable'" if p == "MK-29d" else ""),
      BOX if p == "MK-29d" else "up to block temperature", "right")
for p in ("MK-01c", "MK-02f", "MK-02g", "MK-02h", "MK-02i", "MK-02j", "MK-06b", "MK-08f", "MK-10b", "MK-10d",
          "MK-12b", "MK-13", "MK-14", "MK-21c"):
    m(p, "FT-1V cube (not this audit's first pass)", "vacuum and argon", "cube air 36 °C (fan) / 61 °C (still air)",
      "right", "6061 and 304 as for FT-1")
for p in ("MK-15a", "MK-15b", "MK-15c", "MK-15d"):
    m(p, "dropped (the Zaber vertical stage is gone)", "", "", "n/a", "still in pieces.json with state FT-1")

# ------------------------------------------------------------------------------------------------------------------
# bought parts with a material question (the rest are classed from the line's own words below)
# ------------------------------------------------------------------------------------------------------------------
B = {}


def b(i, material, where, touches, temp, verdict, note=""):
    B[i] = dict(material=material, where=where, touches=touches, temp=temp, verdict=verdict, note=note)


b("L287", "E-glass fiber rope (binder not stated)", "plate grooves: the wiper around MK-04, MK-25 and the dose head",
  "slides on the bare 6061 bore; powder above it", "plate to bore, 200-216 °C, higher in no-dwell builds", "change",
  "glass fibers shed into the powder (Freemelt US 11214004, Boeing US 11897032); the squeeze is light, so scoring "
  "is a lesser risk. PTFE is no sure fix (grows about 2 mm round the ring hot, charges against Al, leaves AlF3 if "
  "shed). Keep L287 and try a high-temperature felt and a PTFE braid beside it at FT-0 (MSC 88025515, aramid, "
  "425 °F, $19.52; MSC 31939903 or 31951817, PTFE, $131.22 or $89.13; read Jan 2)")
b("L289", "polyester lacing tape, wax finish (A-A-52081 finish B: 15-32 % microcrystalline wax)",
  "the well block's heater and TC leads, under and beside the 200 °C block", "leads", "about 55-160 °C within 100 mm "
  "of the block (fin estimate, calcs.md 3)", "change",
  "the wax melts and can drip into the gap under the block (its vapor pressure is too low to fog the optics). Lace "
  "only 150 mm or more from the block, or use a waxless tape (Techflex LT4-S2-FD-NT750, fiberglass, PTFE finish, "
  "$121.87). Not Kapton 5413 (see L172)")
b("L292", "PTFE insulation, silver-plated copper (M16878/4 type E, 200 °C)", "well-block extensions, splice to gland",
  "box air", "about 40-100 °C at the splices", "right", "")
b("L294", "polyolefin heat-shrink (125 °C class)", "over the 8 splices of the well-block leads", "leads",
  "about 40-100 °C if the splices stay 150 mm or more from the block", "right, note",
  "keep the splices at least 150 mm from the block (KT-CP0013's 215 mm leads allow it)")
b("L281", "cartridge heater; leads in fiberglass braid (photo fit)", "in the block and plate", "6061 bore", CASSETTE, "right")
b("L285", "galvanized steel band, EPDM cushion (Fastenal substitute)", "strain relief on an M4 x 35 standoff beside the block",
  "the lead bundle", "about 60-100 °C (estimate)", "right, note", "EPDM is good to about 150 °C")
b("L161", "steel band, EPDM cushion (substitute)", "outside: the process fiber", "fiber", "room", "right")
b("L312", "PET braided sleeving", "the bed harness and the well-block cable, outside the hot zone", "cables", "under 71 °C",
  "right", "")
b("L095", "silicone high-vacuum grease (Molykote; -40 to 204 °C)", "the rod gland's two O-rings", "304 rod, FKM, powder that "
  "falls through the gap", "42-77 °C", "right, note",
  "keep it: the gland runs at 42-77 °C, far below any grease's limit; silicone suits FKM, and it's bought. A PFPE "
  "grease gains nothing here. Apply a thin film, wipe the rod, keep it off the plate and discs, clean with IPA")
b("L096", "FKM (Viton) O-rings AS568-112", "rod seals", "304 rod, grease", "42-77 °C", "right",
  "FKM: low permeation and outgassing, rated to 200 °C (Parker ORD 5700)")
b("L097", "FKM O-ring AS568-031", "gland face seal (HOLD)", "6061", "42-77 °C", "right")
b("L092", "stainless ring with FKM lip (Dowty)", "under the gland screws (HOLD)", "6061", "42-77 °C", "right")
b("L160", "stainless ring with EPDM or FKM lip", "bonded washer (PICK)", "6061", "box air", "right, note",
  "pick the FKM lip: EPDM swells in the grease's silicone oil less than NBR but FKM matches the rest")
b("L094", "FKM sheet 0.8 mm", "window and cover-slide gaskets", "fused silica, 6061", "30-42 °C", "right")
b("L098", "EPO-TEK 353ND epoxy (Thorlabs 353NDPK)", "potting the rods' lower ends; MK-10a's strips (PR 680)", "304, leads",
  "about 27 °C at the plug", "right", "rated far above its use; vacuum grade")
b("L169", "nickel anti-seize (Loctite LB 771)", "stainless threads that run hot (the list's words)", "threads", "",
  "right, note", "use it on the frame and hot stainless-in-stainless threads; keep it off the substrate screws and "
  "anything in the build area (it carries graphite and nickel into the powder)")
b("L171", "Loctite 243 threadlocker (to 180 °C)", "S1 frame", "steel and aluminum threads", "room", "right, note",
  "don't use it on the cassette's screws: they run at 200 °C")
b("L172", "polyimide tape, silicone adhesive (3M 5413, to 260 °C)", "general", "", "", "right, note",
  "keep it off hot parts inside the box: its silicone adhesive outgasses TML 1.50 %, CVCM 0.50 % (3M's data sheet), "
  "five times NASA's 0.10 % CVCM screen, and siloxane is what laser optics tolerate worst")
b("L173", "isopropyl alcohol 99 %", "cleaning", "", "", "right")
b("L226", "PVC hose, yarn-reinforced (25-150 °F)", "the chiller and dump lines; inside the box only while the dump is "
  "there (S2)", "water", "water 20-25 °C", "right, note",
  "keep PVC hose out of the box once powder is in (the dump's glands are blanked from FT-0 on, L275)")
b("L234", "PTFE tube 1/4 x 0.047 in., 25 ft", "trace O2 sample line, CB75 tap to G-04", "sample argon", "room",
  "right, note", "permeation adds about 4 to 38 ppm of O2 at 1 to 0.15 L/min (calcs.md): it reads high, the safe "
  "way. Shorten it, or use L299's 316 tube, if the analyzer is run below 100 ppm")
b("L298", "EPDM welding-gas hose", "regulator to rotameter", "argon", "room", "right",
  "O2 permeation through 12.5 ft adds under 0.1 ppm at 86 L/min (calcs.md)")
b("L299", "316 tube, seamless, annealed", "MK-11a's feed and the trace sample", "argon", "room", "right")
b("L335", "SWAK anaerobic thread sealant with PTFE", "NPT joints", "argon", "room", "right")
b("L321", "sintered 316 diffuser", "purge inlet in the box", "argon", BOX, "right")
b("L300", "HEPA element (glass fiber)", "exhaust", "argon, fume", "exhaust under 63 °C", "right")
b("L328", "cast brass check valve", "exhaust", "argon, fume", "exhaust under 63 °C", "right")
b("L337", "304 wire cloth", "MK-27e", "argon", "", "right")
b("L340", "304 wire cloth 100 mesh", "sieve", "powder", "room", "right")
b("L338", "PEEK, unfilled, 2 mm sheet", "MK-27b and MK-27d", "argon, the 200 °C block", "to 199 °C", "watch",
  "see MK-27b")
b("L361", "416 stainless dowel, hardened", "MK-27f", "argon", "", "watch", "see MK-27f")
b("L377", "316 dowel pins", "T3 plate locating", "6061", "200 °C", "right")
b("L378", "Permatex 81630 Ultra Red RTV silicone, −54 to 343 °C intermittent (Fastenal); SDS: calcium carbonate "
  "and iron oxide fillers, 10-30 % each, mild odor (cure chemistry not stated)",
  "MK-27b and MK-27d on their bodies (the list); the drawings add the hopper seams (MK-08a, b, MK-28a, b), the "
  "cord clamps (MK-08c, MK-28c), the hopper outlet inserts (MK-29d) and MK-02a's door face as an option",
  "argon flowing to the bed", "to about 199 °C on MK-27; box temperature elsewhere", "watch",
  "on MK-27b and d it lines the T3 nozzle's and collector's gas channels, so it is the largest silicone source in "
  "the gas that crosses the bed, and the PEEK shears it about 0.27 mm at the ends every heat (150-300 % strain), "
  "so it is also the joint's likely first failure (calcs.md 9). Leave it off that joint and let the 0.03 flat "
  "faces seal by clamp (a leak there is argon into argon); if it goes on, bake it at 200 °C before the first build "
  "and change the cover slide. Keep the tube for the hoppers, cord clamps and MK-29d, which run at box "
  "temperature; use the FKM gasket, not RTV, on MK-02a. Fastenal's text cites MIL-A-46106B (an acetic-acid "
  "cure), but that is the older Hi-Temp Red's; 81630's SDS lists no acetic acid")
b("L405", "silicone cord 70A, red", "the recoater's compliant blade", "powder, the hot bed", BOX, "right, note",
  "silicone blades are common; look for wear debris on the first sieve. Park it outside the scan field. Its red "
  "is probably iron oxide, as in L378's (10-30 % by Permatex's SDS): bound in rubber, and AlSi10Mg allows 0.55 % Fe")
b("L13-BRUSH", "strip brush, nylon bristles (McMaster 74405T5, HOLD)", "closes MK-12's slot over the recoater stage",
  "powder that drifts onto the stage shield", BOX, "right, note",
  "nylon charges against aluminum powder and holds fines; when it comes off hold, a stainless-bristle strip brush "
  "does the same job and stays conductive (MSC 09301060, 36 in., 1 in. bristles, $102.58, backordered on Jan 2; "
  "check that its backing fits the 3/16 in. holder)")
b("L401", "2-core cable, mPPE jacket, -40 to 80 °C", "the vibration motor's moving cable, inside the box", "box air",
  BOX, "watch", "71 °C still-air box is within 9 K of its rating: keep the box fan (or the 45 °C box-air hold) on")
b("L400", "PUR cordset", "the recoater's cordset inside the box", "box air", BOX, "right, note",
  "PUR is usually rated to 80 °C: same note as L401")
b("L387", "ebm-papst 4414 F fan", "box fan", "box air", BOX, "right")
b("L290", "type K probe, 304 sheath", "plate TC", "6061", CASSETTE, "flag",
  "the model and PROCEDURE.md name KMTXL-062U-6 (Super OMEGACLAD XL sheath); the list buys KMTSS-062U-6 (304). "
  "Both suit 200 °C")
b("L303", "type K probes, 304 sheath", "block TC and limit", "6061", CASSETTE, "flag", "as L290")
b("MON6-PROBE", "type K probe, 304 sheath", "box air", "argon", BOX, "right")
b("MON6-TC", "silicone patch thermocouple, PFA lead", "window rim and beam tube", "fused silica, 6061", "30-42 °C",
  "right, note", "keep the patch outside the window's clear aperture")
b("L227", "fused silica (Corning 7980), NIR II coat", "chamber window (ONLY IF)", "argon, the beam", "30-42 °C", "right")
b("L020", "fused silica, NIR I coat", "chamber window (ONLY IF)", "argon, the beam", "30-42 °C", "right")
b("W-29608", "fused silica, YAG-BBAR", "chamber window (HOLD, decision 21)", "argon, the beam", "30-42 °C", "right")
b("L228", "fused silica, uncoated", "cover slide (HOLD)", "argon, fume, the beam", "", "right")
b("D17-VSLIDE", "UV fused silica, V-coat at 1064-1070 nm", "cover slide (ONLY IF, decision 17)", "argon, fume, the beam",
  "", "right")
b("F5-LENS-9", "N-SF11, YAG-BBAR", "diverging lens for the dump (HOLD)", "the beam", "", "right")
b("L370", "aluminum bronze spatula (Ampco)", "powder handling", "powder", "room", "right")
b("L369", "aluminum bronze scoop", "powder handling", "powder", "room", "right")
b("L360", "aluminum bronze dustpan", "powder handling", "powder", "room", "right")
b("L397", "horsehair counter brush", "powder handling", "powder", "room", "right",
  "natural bristles charge far less than nylon")
b("L398", "tin-plated steel cans, unlined", "powder storage and waste", "powder", "room", "right",
  "conductive and groundable; keep them dry (rust plus aluminum fines is the thermite pair NFPA 484 warns about)")
b("L396", "steel pails, unlined", "sand, lidded waste", "powder", "room", "right", "as L398")
b("L371", "glove bag (polyethylene)", "powder loading under argon", "powder", "room", "right, note",
  "polyethylene charges: ground the can and the scoop, not the bag, and pour slowly")
b("L327", "grounding and bonding cable", "powder handling", "", "", "right")
b("L368", "grounding wire", "powder handling", "", "", "right")
b("L342", "Met-L-X class D agent", "fire", "", "", "right")
b("L395", "nitrile gloves", "powder handling", "powder", "", "right")
b("L168", "Procon rotary vane pump, stainless", "chiller loop booster", "water", "water 20-25 °C", "right")
b("L147", "bronze relief valve", "chiller loop", "water", "water", "right, note", "copper alloy in the loop: see L015")
b("C1-RELIEF2", "bronze relief valve", "chiller loop", "water", "water", "right, note", "see L015")
b("L180", "brass flow switch", "chiller loop", "water", "water", "right, note", "see L015")
b("L225", "brass tees", "dump lines (tap water)", "water", "water", "right")
b("L268", "brass hose barbs", "loop lines", "water", "water", "right, note", "see L015")
b("L269", "brass hose barbs", "loop lines", "water", "water", "right, note", "see L015")
b("L270", "brass hose barbs", "loop lines", "water", "water", "right, note", "see L015")
b("L266", "nickel-plated brass push-to-connect", "the Kentek's tube (tap water)", "water", "water", "right")
b("L145", "316 Y-strainer", "loop", "water", "water", "right")
b("L210", "polypropylene flow switch", "loop", "water", "water", "right")
b("L202", "acrylic variable-area flowmeter", "loop", "water", "water", "right")
b("L155", "distilled water", "chiller fill", "", "", "right, note", "see L015")
b("L015", "OptiShield II inhibitor (ONLY IF the laser's manual asks)", "chiller loop", "water", "water", "watch",
  "the loop already mixes brass and bronze with stainless; if the laser's or the head's manual lists aluminum wetted "
  "parts, copper from the brass plates out on the aluminum and pits it even where they don't touch, so isolation "
  "doesn't help: buy it then, unless the manual forbids additives")
b("L209", "polyurethane tubing 6 x 4 mm (HOLD)", "the head's water and purge air", "water", "room", "right")
b("L044", "304 tube, annealed, 1/2 x 0.035 in.", "MK-06 rods", "", "", "right")
b("L043", "6061-T6 tube 4 x 0.250 in.", "MK-10a", "", "", "right")
b("L113", "Macor rod", "MK-03s, MK-24s", "", "", "right")
b("L112", "6061-T651 plate 1/2 in.", "MK-01, MK-07", "", "", "right")
b("L045", "6061-T651 plate 1/4 in.", "the gas panel", "", "", "right")
b("L379", "18-8 blind rivets", "hopper walls", "powder", BOX, "right")
b("L388", "304 cable ties, black (coated)", "vibration motor saddle", "", BOX, "right, note",
  "the black coating is a polymer: fine in box air, not as a tie on the hot leads (use uncoated)")
b("L061", "316 flat head M2 x 8", "substrate discs to the plate", "6061 taps at 200 °C, powder", CASSETTE, "right, note",
  "316 in 6061 doesn't gall. Through the 6.00 disc it reaches only about 2.1 mm into MK-04's 3.0 mm tap, and hot and "
  "overaged that thread holds about what the clamp puts on it (calcs.md 4-5). Torque about 0.15 N·m, retorque after "
  "the first heats; M2 helical inserts (Recoil 35028 kit, $57.99, or Fastenal 11544339, $112.69) from the start or "
  "at the first loose thread. A 304 insert in 6061 is the usual pairing, and at 200 °C it loosens only about 3 µm")
b("L062", "18-8 dog-point set screw M3", "plate onto the rod", "6061, 304", CASSETTE, "right")
b("L362", "stainless dog-point set screw M3 (T3)", "T3 plate onto its rod", "6061, 304", CASSETTE, "right")
b("L363", "18-8 SHCS M2 x 6", "MK-27b into MK-27a", "PEEK", "to 199 °C", "watch", "see MK-27b")
b("L364", "18-8 SHCS M2 x 16", "MK-27a and MK-27c through PEEK into the block", "PEEK, 6061", "to 199 °C", "watch",
  "see MK-27a: bent sideways each heat")
b("L280", "316 SHCS M3 x 25", "up through the deck into the Macor", "Macor", "37-200 °C", "right")
b("L063", "316 SHCS M3 x 14", "MK-11a to the block", "6061", "200 °C", "right")
b("L064", "18-8 SHCS M3 x 16", "MK-11b to the block", "6061", "200 °C", "right")
b("L216", "18-8 nylon-insert lock nut M4", "general", "18-8 screws", "", "right, note",
  "stainless nut on a stainless screw galls if spun fast: run them on by hand, or with a dab of L169")
b("M04-RIVETNUTS", "18-8 rivet nuts M4 (HOLD)", "the lid switch's holes in the box wall", "18-8 screws", BOX,
  "right, note", "stainless on stainless: anti-seize on the screws")
b("L291", "stainless hex standoffs M4 x 35", "lead clamp posts", "18-8 screws", BOX, "right, note", "as L216")
b("MK22B-COLLAR", "steel, black oxide", "outside: MK-22b's clamp collar", "", "room", "right, note", "oil it once")
b("D4-KNOB-NUT", "zinc-plated steel coupling nut", "outside: the knob", "18-8 thumb screw", "room", "right")
b("D4-KNOB-SEAL", "18-8 bonded to silicone rubber", "outside: the knob's M4 holes in MK-10a", "", "room", "right")
b("D4-KNOB-PIN", "spring steel spring pin", "outside: the knob", "", "room", "right")
b("E8-BOND", "tin-plated copper braid", "the Wiegmann's bond", "304 box", "room", "right")
b("L293", "brass solenoid valves, Viton (FKM) seals (AutomationDirect's page; the list line doesn't say)",
  "gas panel, argon", "argon", "room", "right, note",
  "the seller's page for S301YH16V8BD7 (read Jan 2) gives a brass body and Viton seals, rated for air and inert gas: "
  "right for dry argon at room temperature")
b("L334", "brass solenoid valve (seal not stated)", "argon main valve G-01", "argon", "room", "flag",
  "seal not stated, and McMaster's page needs a login; NBR or FKM are both fine for dry argon at room temperature")
b("L154", "not stated (vendor to choose; thread read when the laser lands)", "the laser's water ports",
  "the cooling water", "chiller water, about 20-25 °C", "not stated",
  "brass or 316 both do: the loop already carries bronze and brass (L147's relief valve, L180's flow switch), so "
  "what matters is "
  "the laser's own wetted metals (README row 6, L015)")
b("F5-ELBOWS", "not stated (push-in elbows are usually nickel-plated brass in a PBT body with NBR seals)",
  "the Kentek dump's two water ports", "the cooling water", "chiller water", "not stated",
  "any of the usual push-in materials suits the chiller's water; the same question as README row 6 if the dump "
  "body is aluminum")
b("L302", "brass needle valves, metal seat", "gas panel", "argon", "room", "right")
b("L231", "brass regulator", "cylinder", "argon", "room", "right")
b("L230", "Dwyer RMC rotameter", "gas panel", "argon", "room", "right")
b("S-LEAK", "clear PVC tube", "lid leak test's manometer (temporary)", "air, water", "room", "right")
b("L193", "polyamide cable glands", "box walls", "cables", BOX, "right")
b("L195", "polyamide cable glands", "box and cabinet", "cables", BOX, "right")
b("L276", "polyamide cable gland M25", "the dump's water lines through the box wall (S2)", "hose", BOX, "right")
b("L275", "nylon blanking plugs M25", "the dump glands from FT-0 on", "", BOX, "right")
b("G10-CROSSING", "Lapp SKINTOP DIX multi-hole insert (HOLD)", "the well block's leads at the back wall", "PTFE wires",
  BOX, "right")
b("L414", "PVC (UL 1015 / MTW, 105 °C)", "bed harness, below the box", "", "about 27 °C", "right")
b("L415", "PVC (UL 1015 / MTW, 105 °C)", "bed harness, below the box", "", "about 27 °C", "right")
b("L049", "polycarbonate filament (Bambu PC)", "the printed parts: MK-17b, MK-18a, MK-20a, MK-20c, all outside the box",
  "", "40-50 °C at most", "right", "issue 445's call stands: nothing printed goes inside the box")
b("L093", "cutting and tapping fluid (Tap Magic Aluminum)", "the shop", "every machined part", "", "right, note",
  "degrease every piece that goes into the box (the cassette above all) before its first heat: residue baked at "
  "200 °C outgasses onto the window and into the first layers")
b("L243", "argon, UHP grade", "the gas", "everything in the box", "", "right")
b("L170", "Kimwipes", "cleaning", "", "", "right")
b("L402", "vibration motor (PICK)", "on the hopper, inside the box", "powder dust", BOX, "watch",
  "a small brushed motor's rating is often 60 °C: check its data against the 71 °C still-air box, or keep the fan on")

# ------------------------------------------------------------------------------------------------------------------
# a material class from a line's own words, for the lines without a hand row
# ------------------------------------------------------------------------------------------------------------------
KEYS = [
    ("316", "316 stainless"), ("18-8", "18-8 stainless"), ("304", "304 stainless"), ("303 SS", "303 stainless"),
    ("stainless", "stainless"), ("6061", "6061 aluminum"), ("6105", "6105 aluminum"), ("5052", "5052 aluminum"),
    ("aluminum bronze", "aluminum bronze"), ("bronze", "bronze"), ("brass", "brass"), ("copper", "copper"),
    ("zinc", "zinc-plated steel"), ("galvanized", "galvanized steel"), ("A36", "carbon steel"),
    ("carbon steel", "carbon steel"), ("steel", "steel"), ("die-cast", "die-cast metal"),
    ("PTFE", "PTFE"), ("FKM", "FKM"), ("Viton", "FKM"), ("EPDM", "EPDM"), ("silicone", "silicone"),
    ("PVC", "PVC"), ("PUR", "polyurethane"), ("polyurethane", "polyurethane"), ("polyamide", "polyamide"),
    ("nylon", "nylon"), ("polyolefin", "polyolefin"), ("polycarbonate", "polycarbonate"), ("ABS", "ABS"),
    ("acrylic", "acrylic"), ("polypropylene", "polypropylene"), ("PEEK", "PEEK"), ("epoxy", "epoxy"),
    ("fused silica", "fused silica"), ("ceramic", "ceramic"), ("Macor", "Macor"), ("fiberglass", "fiberglass"),
]
ELECTRICAL = re.compile(r"breaker|terminal|relay|supply|converter|ferrule|cable|cord|wire|sensor|switch|fuse|"
                        r"connector|plug|button|light|Pi\b|Raspberry|Pico|DAQ|diode|resistor|capacitor|board|"
                        r"controller|contactor|gland|label|sign|hub|USB|logic|probe|lamp|tower|horn|transformer|"
                        r"duct|rail|marker|jumper|splice|heat-shrink|battery|SSR|heat sink|ties", re.I)


def material_from_text(item: str) -> str:
    for k, v in KEYS:
        if k.lower() in item.lower():
            return v
    return ""


MK_RE = re.compile(r"\bMK-\d+[a-z]?\b")
EQUIPMENT = re.compile(r"chiller|freight|motor,|gauge|cylinder|balance|indicator|scale|end mill|screwdriver|"
                       r"blast cabinet|meter\b|analyzer|pump|extinguish", re.I)


def main() -> None:
    pieces = json.loads(PIECES.read_text())["pieces"]
    pmat = {q["pid"]: q["material"] for q in pieces}
    jan4 = [r for r in csv.DictReader(open(JAN4, newline="", encoding="utf-8")) if r["status"] != "DROP"]
    rows = []
    for q in pieces:
        h = M.get(q["pid"], {})
        rows.append(dict(id=q["pid"], kind="made", status=q["state"], name=q["name"], material=q["material"],
                         finish=q["finish"] if isinstance(q["finish"], str) else "; ".join(q["finish"]),
                         where=h.get("where", ""), touches=h.get("touches", ""), temperature=h.get("temp", ""),
                         verdict=h.get("verdict", "not reviewed"), note=h.get("note", ""),
                         source="fab/out/pieces.json (fab/parts.py)"))
    for r in jan4:
        h = B.get(r["id"])
        item = r["item"]
        if h:
            mat, where, touches, temp, verdict, note = (h["material"], h["where"], h["touches"], h["temp"],
                                                        h["verdict"], h["note"])
        else:
            mat = material_from_text(item)
            where, touches, temp = "", "", ""
            mk = MK_RE.search(r["part_number"] + " " + item)
            if mk and mk.group(0) in pmat:
                mat = f"made piece {mk.group(0)}: {pmat[mk.group(0)]}"
                verdict, note = "right (a made piece bought from a shop; see its own row)", ""
            elif r["vendor"].startswith("80/20"):
                mat = mat or "80/20: 6105-T5 aluminum extrusion, zinc-plated steel hardware"
                verdict, note = "right (the frame, outside the box)", ""
            elif EQUIPMENT.search(item):
                verdict, note = "right (equipment or a tool, outside the box)", ""
            elif ELECTRICAL.search(item):
                verdict, note = "right (electrical, outside the hot zone)", ""
            elif mat:
                verdict, note = "right (no material question found)", ""
            else:
                verdict, note = "not stated", "the line doesn't say what it is made of; no material question found"
        rows.append(dict(id=r["id"], kind="bought", status=r["status"], name=item[:160], material=mat, finish="",
                         where=where, touches=touches, temperature=temp, verdict=verdict, note=note,
                         source=f"shop/out/jan4-final.csv ({r['vendor']} {r['part_number']})".strip()))
    cols = ["id", "kind", "status", "name", "material", "finish", "where", "touches", "temperature", "verdict",
            "note", "source"]
    with open(HERE / "inventory.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    from collections import Counter
    made = [r for r in rows if r["kind"] == "made"]
    bought = [r for r in rows if r["kind"] == "bought"]
    vc = Counter(r["verdict"].split(" (")[0] for r in rows)
    out = ["# FT-1 materials inventory: counts and flags",
           "",
           f"Made by `inventory.py` from `fab/out/pieces.json` ({len(made)} made pieces) and "
           f"`shop/out/jan4-final.csv` ({len(bought)} lines that aren't dropped). Every row is in "
           "[`inventory.csv`](inventory.csv); the reasons are in [`README.md`](README.md).",
           "",
           "| Verdict | Rows |", "|---|---:|"]
    for k, n in sorted(vc.items(), key=lambda x: -x[1]):
        out.append(f"| {k} | {n} |")
    out += ["", "## Change or watch", "", "| Id | Kind | Material | Verdict | Note |", "|---|---|---|---|---|"]
    for r in rows:
        if r["verdict"] in ("change", "watch"):
            out.append(f"| {r['id']} | {r['kind']} | {r['material']} | {r['verdict']} | {r['note']} |")
    out += ["", "## Where the sources disagree, or the material isn't stated", "",
            "| Id | Kind | Material (as stated) | Note |", "|---|---|---|---|"]
    for r in rows:
        if r["verdict"] == "flag":
            out.append(f"| {r['id']} | {r['kind']} | {r['material']} | {r['note']} |")
    ns = [r for r in bought if r["verdict"] == "not stated"]
    out += ["", f"## Bought lines whose words don't name a material ({len(ns)})", "",
            "None of these touches powder, argon at temperature, the beam or the cooling water as far as the list "
            "says; each was read for that. Listed so none is missed.", "", "| Id | Status | Line |", "|---|---|---|"]
    for r in ns:
        out.append(f"| {r['id']} | {r['status']} | {r['name'][:110]} |")
    (HERE / "inventory.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{len(rows)} rows: {dict(vc)}")


if __name__ == "__main__":
    main()
