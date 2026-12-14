# Printing the corrosion setup on the H2D: one plate, in PETG

On [#180](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180) (2026-11-06) Ben asked
whether all the parts would print at once on the H2D. He left out what the lab already has: the vial
caps, a tip rack, the stir modules and a vial rack. **Everything else fits on one H2D plate:** 42
pieces, laid out, checked and sliced by [`make_h2d_plate.py`](make_h2d_plate.py). **Sent to the H2D on
2026-12-01 at 04:32 UTC,** in Bambu PETG Basic: see [`print-2026-12-01/`](print-2026-12-01/README.md).
Times and grams are Bambu Studio's estimates.

**The electrode carrier (P02) is redrawn, v2, 2026-12-07:** the printer has trouble with v1's legs,
0.5 × 0.8 mm posts 7.5 mm long ([#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7498039895)).
Print v2 from [`carrier-v2/`](carrier-v2/) ([`make_h2d_carrier.py`](make_h2d_carrier.py)): four carriers on the
left nozzle, white PETG Basic, 100 % infill, no supports, turned over as before.

| Nozzle | File to print | Project | Layers | Time | PETG |
| --- | --- | --- | --- | --- | --- |
| 0.4 mm | [`h2d-carrier-v2-0.4.gcode.3mf`](carrier-v2/h2d-carrier-v2-0.4.gcode.3mf) | [`.3mf`](carrier-v2/h2d-carrier-v2-0.4.3mf) | 0.12 mm | 25 min | 0.86 g |
| 0.2 mm | [`h2d-carrier-v2-0.2.gcode.3mf`](carrier-v2/h2d-carrier-v2-0.2.gcode.3mf) | [`.3mf`](carrier-v2/h2d-carrier-v2-0.2.3mf) | 0.10 mm | 37 min | 0.86 g |

Read back from each G-code, all 12 legs print to their full height, and the toolpaths fill each leg's
section ([`carrier-v2/sliced.png`](carrier-v2/sliced.png), [`carrier-v2/plate.json`](carrier-v2/plate.json)).
The plate below and the 0.2 mm reprint still carry v1; they pick up v2 when next sliced. Why v2, and its
checks: [`../../copper/cad/README.md`](../../copper/cad/README.md#the-electrode-carrier-v2-2026-12-07).

**With supports, 2026-12-10,** for Ben on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7600021576):
`make_h2d_carrier.py --supports` slices the same four carriers with the reprint's tree supports, which
go only under the flange's ring round the plug (`carrier-v2/h2d-carrier-v2-supports-0.2` and `-0.4`,
[`supports.png`](carrier-v2/supports.png), [`plate-supports.json`](carrier-v2/plate-supports.json)).
`--legs-down 2` stands the last two on their legs' tips instead, with supports inside the legs under the
sleeve's end and round them under the flange
([`supports-2-legs-down.png`](carrier-v2/supports-2-legs-down.png),
[`plate-supports-2-legs-down.json`](carrier-v2/plate-supports-2-legs-down.json)). That file,
[`h2d-carrier-v2-supports-2-legs-down-0.2.gcode.3mf`](carrier-v2/h2d-carrier-v2-supports-2-legs-down-0.2.gcode.3mf)
(45 min, 1.28 g), was tried twice on 10 Dec and cancelled both times: the nozzle clumped at z 3.9 on the
first try, and on the second the legs-down pair didn't stay on the plate. Print all four plug-down
instead ([`print-2026-12-10/`](print-2026-12-10/README.md)). **That worked the same evening:**
[`h2d-carrier-v2-supports-0.2.gcode.3mf`](carrier-v2/h2d-carrier-v2-supports-0.2.gcode.3mf), all four
legs up, printed in 49.5 min from Send with no alert and no clumping, and all four carriers came out
standing ([`print-2026-12-10b/`](print-2026-12-10b/README.md)).

**The electrode cap for the bent reference (P01, `electrode_cap_bent90`), 2026-12-14:** B19 came
bent, with a 16 mm tip leg and a 6.7 mm wire leg (Ben,
[#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264)), so the caps on the plates
above don't take it. Print two from [`bent-cap/`](bent-cap/) ([`make_h2d_bentcap.py`](make_h2d_bentcap.py)),
with the settings the caps had in the 3 Dec reprint: white PETG Basic, skirt down, 100 % infill,
tree supports, left nozzle.

| Nozzle | File to print | Project | Layers | Time | PETG |
| --- | --- | --- | --- | --- | --- |
| 0.2 mm | [`h2d-bent-cap-0.2.gcode.3mf`](bent-cap/h2d-bent-cap-0.2.gcode.3mf) | [`.3mf`](bent-cap/h2d-bent-cap-0.2.3mf) | 0.10 mm | 4 h 52 min | 16.1 g |
| 0.4 mm | [`h2d-bent-cap-0.4.gcode.3mf`](bent-cap/h2d-bent-cap-0.4.gcode.3mf) | [`.3mf`](bent-cap/h2d-bent-cap-0.4.3mf) | 0.12 mm | 2 h 31 min | 15.5 g |

In both files the slot under the disc comes out empty, with no support in it. Its seat, which sets
the tip's height, has its top layer at z 11.0 (0.2 mm nozzle) or 10.88 (0.4 mm), against the CAD's
11.0 ([`bent-cap/sliced.png`](bent-cap/sliced.png), [`bent-cap/plate.json`](bent-cap/plate.json)).
The cap's design and checks are in
[`copper/cad/README.md`](../../copper/cad/README.md#the-cap-for-b19s-replacement-2026-12-14).

**Re-sliced 2026-12-01 for Bambu PETG Basic,** in the `@claude-print` run that sent it
([#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7300408945)):
- **The lab's white PETG is Bambu PETG Basic,** read from the spool's RFID tag in the H2D's AMS
  slot A3, not PETG HF. Bambu's PETG Basic profile runs 250 °C (245 °C on the first layer) and at most
  18 mm³/s; PETG HF's runs 245 °C and 25 mm³/s, more than PETG Basic is rated for.
- **The same plate otherwise:** the same 42 pieces and layout, the left nozzle, textured PEI at 70 °C,
  and both pauses at the same layers (z 5.8 and 44.8). **15.2 h and 372 g** (was 14.9 h and 381 g in
  PETG HF). Pause 1 comes 4.9 h in and pause 2 12.7 h in.
- **The checks pass as before:** the same toolpath extents, magnet pockets 2.26 mm from the nearest
  plastic before their pause and 0.17–0.19 mm after it, and the key nubs A 6.944 / B 7.665 mm.

**Re-sliced 2026-12-01 in PETG, with four keys under the tray and the cup block,** for Ben on
[#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7298976198)
([`../deck-keys.md`](../deck-keys.md#where-they-go)):
- **The tray (P06) is 15 mm deeper and the cup block's base (P08) 16 mm deeper,** both now reaching
  back to deck y 275, over the y 270 slot row. Each has a second pair of key pockets there, so 4 keys.
- **The tip waste cup (P09) is centred on its key.** The cup moved on the deck, to (387.5, 135); its
  key was 15.2 mm off its centre before.
- **14 keys:** 12 with the 0.05 mm nub (11 to fit and a spare) and the 2 line-to-line keys.
- **PETG:** the *Bambu PETG HF* profile, 245 °C on a 70 °C textured PEI plate. It was PLA.
- **It still fits, re-laid out:** 42 pieces, at least 5.1 mm apart, inside x 35–318 and y 20–312.4.
  **14.9 h and 381 g** (was 12.6 h and 361 g of PLA). Pause 1 comes at 4.8 h and pause 2 at 12.45 h,
  at the same layers as before.
- **The key fit is unchanged in the sliced G-code:** the 0.05 mm nubs are A 6.944 / B 7.665 mm and
  the 11 pockets on the plate A 6.843–6.850 / B 7.564–7.569 mm, a 0.047–0.050 mm press a side.
- The other checks pass as before: every extrusion is inside x 35.2–317.8 mm, within the left
  nozzle's reach; the 20 magnet pockets are 2.26 mm from the nearest plastic before their pause and
  0.17–0.19 mm after it; the 11 key pockets are open at mid-depth and roofed above. Sliced for the
  right nozzle instead, it is the same plate in 14.9 h.

**Re-sliced 2026-11-09 with deck keys** ([`../deck-keys.md`](../deck-keys.md)), for Ben on #180:
- the tray, cup block, tube rack and tip waste cup now have key pockets underneath;
- the tray is 2 mm taller;
- ten keys are on the plate: seven to fit, a spare, and one each of 0.10 and 0.15 mm to test the fit.

It was 28 pieces, 11.4 h and 326 g.

**Re-sliced 2026-11-17 for the left nozzle**, for Ben on
[#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264):
- A single-filament print now goes on the left nozzle by default, so both files now use the left
  nozzle. The project's plate is set to the left nozzle too, so slicing it again keeps it there.
- Nothing else changed: the same parts, layout and settings, the same 12.3 h and 362 g, and both
  pauses at the same layers and times.
- The G-code checks were rerun on the new file and match 9 November's:
  - every extrusion is inside x 49.2–313.7 mm, within the left nozzle's reach (x 0–325);
  - all 20 magnet pockets are 2.26 mm from the nearest plastic before their pause, and 0.17–0.19 mm
    after it;
  - all 7 key pockets are open at mid-depth and roofed above.

  Python was blocked in that session, so an awk script made these checks. It gives the same numbers
  as `make_h2d_plate.py` on the 9 November file. Rerun the script to confirm.

**Re-sliced 2026-11-30 with the clip-in deck keys** from byu-vcl#354, for Ben on
[#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7294155975)
([`../deck-keys.md`](../deck-keys.md#the-key)):
- **The ten keys are new.** Each has the 10.4 mm pill Ben found fitted the deck's slots best, and
  latch arms that clip under the deck. Eight have the nub 0.05 mm a side over the parts' pockets:
  seven to fit and a spare. Two are line to line, in case a pocket prints tight. They replace the
  0.10 and 0.15 mm fit-test keys.
- **They print as Ben's tested keys did:** latch end down, three walls, 20 % infill. They are
  17 mm tall and 11.5 mm across the barbs, so they sit 16.6 mm apart where the old keys were.
- **No other part changed,** and the pockets are the same.
- **The plate is now 12.6 h and 361 g** (was 12.3 h and 362 g). Both pauses are at the same layers.
- **The fit, from the sliced G-code:** every 0.05 mm nub is A 6.944 / B 7.665 mm and every pocket
  A 6.848–6.850 / B 7.564–7.569 mm, so each key presses 0.047–0.050 mm a side into each pocket. The
  line-to-line nubs are within 0.003 mm of the pockets. The pills are 10.40 mm wide.
- The other checks pass as before: every extrusion is inside x 49.2–317.3 mm, within the left
  nozzle's reach (x 0–325); the 20 magnet pockets are 2.26 mm from the nearest plastic before their
  pause and 0.17–0.19 mm after it; the 7 key pockets are open at mid-depth and roofed above. Sliced
  for the right nozzle instead, it is the same plate in 12.6 h.

![The plate, seen from above](plate.png)

| | |
| --- | --- |
| **Print this** | [`h2d-corrosion-all.gcode.3mf`](h2d-corrosion-all.gcode.3mf), already sliced |
| **To change something** | the Bambu Studio project [`h2d-corrosion-all.3mf`](h2d-corrosion-all.3mf) |
| Pieces | 42 |
| Time | **15.2 h** |
| PETG | **372 g** (124 m), *Bambu PETG Basic* profile |
| Pause 1 | before the z 5.8 layer, **4.9 h in**: 14 magnets, two in each of the 7 lids |
| Pause 2 | before the z 44.8 layer, **12.7 h in**, with 2.5 h left: 6 magnets in the cup block |
| Nozzle | sliced for the **left** nozzle, 0.4 mm standard; the right one also works (checked) |

**Start it early.** The second pause comes 12.7 h in. Started at 6:00, the print reaches pause 1 at
about 10:55 and pause 2 at about 18:45, and ends at about 21:15. The printer waits at each pause
until someone presses *Resume*, so a late pause only makes the print longer.

## What's on the plate

| BOM | Part | Qty | Infill |
| --- | --- | --- | --- |
| P03 | Well lid v2, AS568-006 | 5 | 100 % |
| P04 | Well lid v2, AS568-008 (calibration) | 1 | 100 % |
| P05 | Well lid v2, AS568-010 (calibration) | 1 | 100 % |
| P01 | Electrode cap | 2 | 100 % |
| P02 | Electrode carrier | 3 | 100 % |
| P06 | Coupon tray | 1 | 15 % |
| P07 | Shims, 1 mm and 3 mm | 4 + 4 | 15 % |
| P08 | Cup block | 1 | 100 % |
| P09 | Tip waste cup | 1 | 15 % |
| P10 | Tube rack 2 × 8 | 1 | 15 % |
| P12 | Fit strip for the tube rack's holes | 1 | 15 % |
| P15 | Bench cell body | 1 | 100 % |
| P16 | Bench cell clamp plate | 1 | 15 % |
| P17 | Bench cell cover | 1 | 15 % |
| P19 | Deck key, clip-in, 0.05 mm press: 11 to fit and a spare | 12 | 20 %, 3 walls |
| P19 | Deck key, clip-in, line to line: in case a pocket prints tight | 2 | 20 %, 3 walls |

These are the BOM's quantities ([`../README.md` §1](../README.md#1-what-to-print)), and the same
parts, orientations and infill as the A1 mini plates.

**Left off, because the lab has them or doesn't need them:**

| BOM | Part | Why |
| --- | --- | --- |
| P11 | Tip rack 2 × 15 (now keyed) | the lab has a tip rack. For a second one, Cubware's `TipRack.stl` is very likely Ben's rack 1 and is already keyed ([`../deck-keys.md`](../deck-keys.md#two-things-this-turned-up-about-bens-own-items)) |
| P12 (tip) | Fit strip for the tip rack's holes | it only sizes P11's holes |
| P13 | Magnetic vial caps (8) | the lab has vial caps |
| P14 | 9-position vial holder | the lab has a vial rack |
| P18 | Fallback electrode cap with an O-ring | the BOM's quantity is 0 |
| | Stir-module prints ([`../../stirrers/BOM.md` §3](../../stirrers/BOM.md#3-print)) | the lab has the stir modules |

## Why it fits

- The H2D's bed is 350 × 320 mm. Each nozzle reaches 325 mm of the width: the left nozzle x 0–325,
  the right one x 25–350.
- The parts' footprints add up to 404 cm², 42 % of the 300 × 320 mm that both nozzles reach.
- Every part sits at least 5 mm inside the area both nozzles reach, so the plate prints from either
  nozzle. Every part is also clear of the H2D's nozzle-wrap detection zone at the back
  (x 145–256, y 310–320).
- The parts are at least 5 mm apart.
- The tallest part, the bench cell body (P15), is 90 mm, well under the H2D's 325 mm.

The lids are in the front row, so they're easy to reach at the first pause. The cup block is right
behind them, at the front left, in front of the taller bench cell body, for the second pause. The keys
are at the back right, away from both.

## Printing it

1. Open [`h2d-corrosion-all.gcode.3mf`](h2d-corrosion-all.gcode.3mf) in Bambu Studio and send it to
   the H2D.
2. Check that the left nozzle is a 0.4 mm standard one, which is what the file was sliced for. When it
   asks which spool to use, pick a PETG on the **left nozzle's** side.
3. **If your PETG is on the right side,** open the project [`h2d-corrosion-all.3mf`](h2d-corrosion-all.3mf)
   instead, set the filament to the right nozzle, and slice again. The script's check does that:
   15.2 h, the same 372 g, both pauses in place, and every extrusion inside the right nozzle's
   reach.

**If Studio asks which nozzle to use** ("Switch diameter"), the H2D has nozzles of two sizes in, as on
2026-12-01 (left 0.4 mm, right 0.6 mm TPU high flow). Studio then opens this file as a project and wants
to slice it again, which would drop the script's settings. The run of 2026-12-01 sent a copy holding
only the G-code and its metadata instead: Studio opens such a file in its preview-only mode and sends
the G-code as it is. See [`print-2026-12-01/`](print-2026-12-01/README.md).

It was sliced in Bambu Studio 02.09.01.70 with:
- printer: H2D, 0.4 mm standard nozzles on both sides;
- plate: **textured PEI, at 70 °C** (the PETG profile's). Not the smooth or cool plate: PETG can bond to
  smooth PEI hard enough to tear it;
- filament: the *Bambu PETG Basic* profile, at 250 °C (245 °C on the first layer);
- process: *0.20mm Standard @BBL H2D*.

**If the spool isn't Bambu PETG Basic,** set `FILAMENT` in `make_h2d_plate.py` to its profile and run
the script again, as the run of 2026-12-01 did, or open the project, select its profile, and slice
again. For a PETG with no profile of its own, *Generic PETG @BBL H2D* is the cautious choice: 255 °C,
and slower, at 12 mm³/s against PETG Basic's 18. The project keeps the per-part infill, the scarf seams and both
pauses, and the layer heights, so the pauses stay at the same layers. The sliced file has no preview
picture, because the slicer ran without a display.

**At each pause:**
1. Drop a 4 × 2 mm magnet (B08) into each pocket, **with the same pole up in every part**: 14 in the
   lids at pause 1, 6 in the cup block at pause 2.
2. Make sure each magnet sits fully down, and fix it with a small drop of cyanoacrylate so the
   nozzle can't pull it out.
3. **Wipe the nozzle before you resume** if a string or blob of PETG hangs from it. PETG oozes more
   than PLA while the printer waits, and a blob can land on a magnet's cover layer.
4. Press *Resume*.

`make_h2d_plate.py` checked both pauses in the sliced G-code. In the last layer before each pause,
the nearest plastic is 2.26 mm from each pocket's centre, which is the wall around the Ø4.1 mm
pocket, so the pocket is still open. In the next layer it is 0.19 mm, so the pocket gets covered.

## After it prints: the fit checks

The A1 mini plan printed a small fit-check plate first. Here everything prints at once, so check the
fits afterwards, and reprint only a part that fails.

1. **Mark the calibration lids before taking them off the plate.** The 008 (P04) and 010 (P05) lids
   are the two at the right end of the front row. From the outside they look like the five 006 lids.
2. **Cap over boss.** Each cap's skirt (bore Ø16.24) should slide over a lid's Ø16.0 boss by hand,
   with slight play.
   - If it binds, open the project, delete everything but the two caps, give them a small positive
     *X-Y hole compensation* (for example 0.05 mm), and reprint them.
   - If it rattles, use a small negative value instead.
3. **Carrier in cap.** The carrier's Ø5.95 plug should press into the cap's Ø6.0 socket and stay
   there. For v2, also slide a coil wound on the 5.0 mm mandrel up between the legs: it should stop on the
   three 45° seats.
4. **Tube strip.** Its holes run from smallest to largest, left to right as printed: 7.8 → 8.8 mm,
   in 0.2 mm steps. Mark the small end before taking it off. The tube rack's holes are 8.2 mm.
   - If a different hole holds a real 0.5 mL tube by its rim without play, set `TUBE["hole_d"]` in
     [`../cad/cad_build_parts.py`](../cad/cad_build_parts.py) and rerun it (CadQuery). Then reprint
     only the rack.
5. **The lid's counterbore ceiling,** where the O-ring seals, is a short bridge. If it came out rough,
   face it flat ([`../../build-guide.md` §2](../../build-guide.md#the-well-lids-p03p05)).

6. **The deck keys.** Each has three dimples at one end. The 0.05 mm keys also have one at the other
   end; the two line-to-line keys don't.
   - Press a 0.05 mm key into one of the tray's pockets, nub triangle to pocket triangle. It should
     go in with thumb pressure, sit flat, and stay in when the tray is lifted.
   - **If it won't go in by hand,** use a line-to-line key there, with a drop of CA in the pocket.
     If several pockets are tight, set `KEY_PRESS` in [`../cad/deck_keys.py`](../cad/deck_keys.py),
     rerun it, and reprint the keys. Eight took 55 min on the A1 mini on #354.
   - **These keys are PETG, and the ones Ben tested on #354 were PLA.** PETG is less stiff, so the
     same 0.05 mm press grips with less force, and the latch clips in and holds with less. Check
     that a key stays in the tray when the tray is lifted, and that a part with its keys clipped
     in doesn't lift off the deck by hand.
   - **Then try one key alone in a deck slot.** It should drop in without rocking and clip under
     the deck. Push it up from below to take it out.

To check the fits before committing 15 hours, delete everything in the project except one P03 lid,
one cap, one carrier, the tube strip and two keys, and print just those first, in the same PETG.

The rest of the post-processing and assembly is in
[`../../build-guide.md` §2](../../build-guide.md#2-post-process-and-assemble).

## PETG, and the other print choices

These are the same as on the A1 mini plates, which are PETG too since 2026-12-01;
[`../a1-mini/README.md`](../a1-mini/README.md#what-differs-from-the-bom) explains each.
- **PETG, as the BOM asks, since 2026-12-01.** Ben said the lab will print it all in PETG. PETG
  takes up less water than PLA and softens near 80 °C instead of 60 °C, so the lids, cups and cap
  keep their fit better in seawater. Use plain white, black or natural PETG, not blue or green
  (their pigment is usually copper phthalocyanine, and copper is what the ICP-MS measures).
  - **Check the magnets after the print.** The bed is at 70 °C instead of PLA's 55 °C, and the lids'
    magnets sit 3.6–5.6 mm above it for the last 10 hours of the print. They are N52, the grade
    that loses strength at the lowest temperature: about 80 °C is the usual limit, and less for
    thin discs like these. Bench test 1 measures the pull; compare a lid's magnets with a loose
    one from the bag on a steel disc. If they come out weak, print the lids again at a 60 °C bed.
  - **The keys are PETG too,** and untested in PETG (see the fit checks above).
- **100 % infill only where the BOM asks for it:** the lids, caps, carriers, cup block and bench cell
  body.
- **0.20 mm layers,** so that the lid's counterbore, its neck and both pause heights fall on layer
  boundaries.
- **The tube rack prints upside down,** with the hole plate on the bed, like the fit strip. Its key
  pockets are then open at the top of the print. The other parts' pockets are on the bed, under a
  bridged roof; the sliced G-code shows each one open at mid-depth and roofed above.
- **The deck keys print latch end down, nub up, with three walls and 20 % infill,** as Ben's tested
  keys from byu-vcl#354 were. `make_h2d_plate.py` sets the walls for each key.
- **Scarf seams on the lids and caps,** because the cap slides on the boss. Feel the boss after
  printing, and sand off any bump.

## How the plate was made

[`make_h2d_plate.py`](make_h2d_plate.py) takes the parts, their print orientations and infill, and
the mesh and G-code checks from [`../a1-mini/make_plates.py`](../a1-mini/make_plates.py). It then:
1. places each part at its line in `ITEMS`;
2. checks the layout: inside where both nozzles reach with a 5 mm margin, clear of the wrap zone, at
   least 5 mm between parts, and each magnet pocket closing exactly at its pause height;
3. checks the bed numbers it uses against Bambu Studio's H2D profile;
4. writes the project, with the infill and scarf seams set per part and both pauses in
   `Metadata/custom_gcode_per_layer.xml`;
5. slices it for the left nozzle (the file to print), and again for the right nozzle as a check. The
   project's plate is set to the left nozzle as well. Left on Bambu Studio's "Auto For Flush", the
   project would go to the right nozzle whenever it was sliced again;
6. reads the G-code back: two pauses at the right layers, every extrusion inside the nozzle's reach,
   and each pocket open before its pause and covered after it.

The results are in [`plate.json`](plate.json), and the drawing is [`plate.png`](plate.png).

```bash
# Bambu Studio for Linux: the BambuStudio_ubu24-v02.09.01.70 AppImage from
# github.com/bambulab/BambuStudio/releases, unpacked; it slices without a display
cd /tmp/bambu && ./BambuStudio_ubu24-v02.09.01.70-*.AppImage --appimage-extract
sudo apt-get update && sudo apt-get install -y libwebkit2gtk-4.1-0 libjavascriptcoregtk-4.1-0 \
  libgstreamer-plugins-base1.0-0 libwayland-server0
pip install trimesh shapely matplotlib numpy scipy networkx

python make_h2d_plate.py                                   # layout, checks, plate.png
python make_h2d_plate.py --bambu /tmp/bambu/squashfs-root  # and the .3mf and .gcode.3mf files
```

The command-line slicer doesn't know how many nozzles an H2D extruder holds. Without
`--extruder-nozzle-count 1,1 --extruder-nozzle-volume-type Standard,Standard` it stops with "No valid
nozzle found", so the script passes both. A full run takes about a minute and a half.

To move a part, edit its line in `ITEMS` and rerun. The checks fail if it ends up too close to an
edge, to the wrap zone or to another part.

None of the PANDA-BEAR parts (P13, P14) are on this plate, so unlike the A1 mini plates it has no
GPL-licensed meshes.
