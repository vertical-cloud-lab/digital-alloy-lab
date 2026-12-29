# Fasteners (PR 498, fe653cc): helper's cold audit

Written by a helper agent in this audit run (issue 661), saved here by the lead run. It opened none of the earlier
reviews. **The ratings below are the helper's.** The lead run's ratings, after a second check, are in
[`../README.md`](../README.md); where they differ, the README holds.

Correction by the lead run: the helper took `shop/order-now.md` (Dec 17) at its word that MK-01, MK-09a, MK-09d and
MK-09f were ordered outside and due Dec 28. They were not ordered: `shop/out/jan4.csv` (499a3a4) has all four on
the Jan 4 list at OSH Cut, so their drawings can still change before they are bought.

Second correction by the lead run: the `B0...` row numbers in this file are PR 498's (`schedule.csv` at fe653cc).
The order list has been renumbered since (`row_numbers.py`), so on `shop/out/jan4.csv` (499a3a4) the M6 x 20 socket
heads are row B0037 and the M3 x 35 are row B0183. Go by the vendor part numbers.

---

**FT-1 fastener audit (PR 498 fe653cc against PR 294 499a3a4 and PR 504 cf54bf0): 2 MUST-FIX, 2 SHOULD-FIX, 7 LATER**

I opened none of the excluded review files. The committed `cad/out/ft-1.step` is from Dec 9 and stale (four studs, one latch), so I built the current model from `ft_model.py` in memory (599 parts) and measured on that.

## Top items
- **F-01, MUST-FIX:** the deck plate is drawn and programmed with four 5.5 mm holes for #10 studs, but both boxes have 3/8-16 collar studs. The clamp cups the model relies on are not a made piece.
- **F-02, MUST-FIX:** the scan-head flange plate has a guessed screw pattern, runs into the head's sockets (977 mm³ overlap), and has no holes, screws or pins for the head's own input stack.
- **F-03, SHOULD-FIX:** three screw lengths bottom before they clamp: M6 x 20 into a 9.18 mm T-slot, M3 x 35 into 8 mm holes, M6 x 30 through a 3 mm stage flange.
- **F-04, SHOULD-FIX:** the Wiegmann box breaks or changes 11 scheduled joints, and the six box-hole programs are still posted from the Saginaw.

## MUST-FIX

**F-01. The deck (MK-01) cannot go onto the box's studs.**
- **Place:** `fab/out/pieces.json` and `fab/parts.py` MK-01 holes F, `fab/drawings/MK-01.pdf` (499a3a4); `shop/programs/haas/O10101_MK-01_A.nc` lines 52-125 and `O10102_MK-01_B.nc` lines 799-913 (cf54bf0); `fasteners/schedule.csv` STUD (fe653cc).
- **What goes wrong:** a 9.5 mm stud on a 15.9 mm collar cannot pass a 5.5 mm hole, so the plate that carries the recoater stage and both beds does not fit either box.
- **Measured on the files:**
  - The hole table and drawing give 4 x 5.50 through, with 11 x 4.5 counterbores below and 16 x 3.5 above, "for #10 panel studs". The programs cut exactly that.
  - The model has two 18 mm holes on the front studs, two turned cups and two 3/8-16 nuts, with the back two studs cut off. The schedule's STUD joint follows the model.
  - The cups are not among fab's 79 pieces: no drawing, no program.
  - An 18 mm hole sits 10.12 mm from each deck end, leaving a 1.1 mm web.
- **New box:** collars 25.4 mm tall stand 15.4 mm above the 10 mm deck (2.7 mm before), so the model's 5.7 mm cup does not fit either.
- **Second way:** drawing, G-code and the built model are three separate files. The repo's own BOM hole check (`bom-full/lines/bed-recoater-holes.csv` line 7) already says "a 3/8-16 stud can't pass a 5.5 hole", but fab and the programs were not changed.
- **Fix:**
  - Change holes F to two 18 mm holes, or U-slots open to the deck ends, on the front pair only, with no counterbores; re-post both programs.
  - Add a cup piece (2 off): 30 mm OD, about 18.7 mm tall, bore 15.7 mm deep to suit the collar, 10 mm hole.
  - Measure the Wiegmann's collar diameter and stud positions first: the drawing allows ±0.2 mm, the 18 mm hole gives ±1.06 mm, and welded-stud position on a bought box is not known.
  - The outside-cut blank (due Dec 28) can be reworked, since the 5.5 mm holes are on the right centers.
- **Who and when:** owner of `fab/parts.py` and the shop programs, before MK-01 is machined (Jan 4-6).

**F-02. The scan-head plates cannot be bolted to the real head as drawn.**
- **Place:** `pieces.json` MK-09a holes A and its change notes, MK-09f A, MK-09d notes (499a3a4); programs O10911-O10913 (cf54bf0); `schedule.csv` MK09A-A, MK09F-A (fe653cc); `cad/ft_model.py` lines 1160-1177.
- **What goes wrong:** the head cannot be hung until the plate is re-made or reworked, and improvised screws on the head's own optics risk its alignment.
- **Measured and simulated:**
  - The four M6 positions are marked "PATTERN EST."
  - The fab plate has no window for the DIGITAL_IN and POWER IN sockets: fab plate against the model's sockets overlaps 977 mm³, 7.1 mm deep; the model's own plate overlaps 0.
  - The design moves the head's input stack (turret base plate, rail, mirror block) 12 mm out onto the plate's outer face. The plate has no holes for it, and neither the schedule nor the BOM has the longer screws or the 6 mm pins.
  - MK-09f's four M5 have "no holes known there" to go into.
  - `shop/order-now.md` lists MK-09a, MK-09d and MK-09f as outside-cut, due Dec 28.
- **Second way:** fab's own change note says the window and stack holes are "not here yet"; the Boolean check and a search of the schedule and BOM agree.
- **Fix:**
  - Measure the head on the bench: M6 and pin positions, tap depths, socket outline, the stack's screw sizes.
  - Put the real pattern, the window, the stack's holes and two reamed 6 mm pin holes on MK-09a.
  - Add the stack's screws (12 mm longer) and pins to the schedule and BOM.
  - Decide how MK-09f is fixed.
- **Who and when:** the builder with the head, before O10911-13 run (Jan 4-6).

## SHOULD-FIX

**F-03. Three screw lengths bottom before they clamp.** Each stalls a build step for a reorder, and (a) and (b) still click the torque driver. Calculated from the hole tables.

| Joint (BOM line) | Scheduled | Why it bottoms | Use | Second way |
|---|---|---|---|---|
| (a) MK09D-A (B0038) | 4 x M6 x 20 into T-nuts in the cross-beams' top slots | 5.4 mm under the head leaves 14.6 mm for a 9.18 mm slot: the flange carrying the scan-head plate is not clamped | M6 x 12 (5.9 mm in the nut) | Ray cast on the built model gives 9.18 mm; a 30 mm profile with a 6.65 mm bore (maker's listing) cannot take more than 11.7 mm |
| (b) MK03-STANDOFF, T3-STANDOFF (B0188) | 8 x M3 x 35 | 6.6 mm of deck plus 12.7 mm Macor leaves 15.7 mm for a hole drilled 8.0 | M3 x 25 (5.7 mm in a 6 mm thread) | Model levels: deck top -52.7, block bottom -40.0 |
| (c) VSR-BASE (B0191) | 4 x M6 x 30 | Zaber's base flange is 3.0 mm with holes at 3 corners; 27 mm cannot go into a riser drilled 14 | 3 x M6 x 12 | `derived/x_vsr20a.json` (from Zaber's STEP) and the vendor folder's README item 11 |

The BOM marks (a) "ok", and (c) assumed a 20 mm base. Who and when: BOM owner, on the Jan 4 order.

**F-04. The Wiegmann box changes or breaks 11 joints** (`enclosure-swap.csv`). The maker's numbers are yours; I checked each against the model and programs, but did not re-measure the box.

| Joint | What the new box changes | Needs now |
|---|---|---|
| BOX-MOUNT | No holes through the back. The feet's holes at ±120.65 mm land 12.7 mm inboard of the rail slots (`ft_model.py` line 161, rails at ±133.35), over the rail's lip | Move both support rails 12.7 mm inboard; M6 with 18 mm fender washers over the 11.1 mm holes; drop the four sealing washers (B0043); the box rises by the feet's thickness |
| STUD | Collars 25.4 mm tall | Taller cups (F-01) |
| HINGE | Continuous hinge fitted by the maker | Delete the joint |
| LATCH | Four screw-down clamps, no quarter-turn latch | Delete the joint and both 20.12 mm cutouts; add the clamps |
| WINDOW | Lid thickness not confirmed | Each 0.1 mm of lid comes off the 3.8 mm of thread |
| CAMPORT | Smaller lid | Re-place the port and the camera post foot |
| KEY-BRACKET, KEYS, LID-SWITCH | Lid edge about 20 mm inside each wall; clamps on that wall | New bracket reach and switch position |
| LIGHTPORT | Wall thickness not confirmed | M3 x 10 is fine up to about 2.9 mm of wall |
| FAN-WALL | The hinge runs along that side | Check the feet clear it; choose the rivet nut's grip range |
| GLAND | Floor thickness not confirmed | Screw length follows the floor |
| Box programs O51001-O51006 (cf54bf0) | Datums are the Saginaw door's edges, hinges' L-pins and latch cutouts | Re-post from the new box and locate the window bore from the studs: run as they are, the window lands about 16 mm off the beam axis |

Who and when: before any box hole is cut, and before the frame is squared.

## LATER

- **F-05. Beam-tube interlock switch mount.** MK-10c and MK-10d holes A are M3 x 4 deep, 12 mm apart, but the D4NS takes M4 at 20 or 22 mm and the schedule has M4 x 35. Tap M4 x 5 deep at most: the wall is 7.4 mm and the lens body is 0.7 mm behind it. Fix on the drawing before MK-10c is cut.
- **F-06. Thread condition is never stated.** The schedule assumes μ 0.12 "clean, dry"; the BOM buys nickel anti-seize and Loctite 243.
  - Dry stainless (μ 0.2-0.3) gives 44-64 % of the modeled preload: the head's M6 at 3.5 N·m gives 2.2-1.5 kN, not 3.4 kN.
  - Lubricated (μ 0.08), several classes reach 0.92-0.94 of proof at the same torque.
  - Loctite 243 is rated to 180 °C, below the 200 °C bed.
  - An 18-8 nut on the box's welded stainless studs can gall.
  - Fix: state the condition per joint.
- **F-07. Heated joints** (`hot-joints.csv`).
  - Heating adds 0.28-0.85 kN: SUB40, T3-SUB and MK11A reach 0.84-0.94 of hot proof at μ 0.12, and 1.02-1.12 with anti-seize. Cut those torques by about 25 % if anti-seize is used.
  - The Macor standoff joint loses about 0.2-0.4 kN of its 0.66 kN (it goes to zero if dry), the opposite of the class note. Add disc springs or re-torque hot.
- **F-08. Other lengths and callouts** (`engagement.csv`).
  - GLAND M5 x 25 stands 5.6 mm above the deck, 2.1 mm under the heater plate at the bottom of its stroke: use x 20.
  - T3-SUB M3 x 25 wants 4.4 mm in 4.0 mm of thread: add a washer or tap deeper.
  - The 4 x 10 dowel substitute stands 5.0 mm proud of 3.2 mm holes: drill MK-25's press holes 7 mm deep.
  - MK-07's 9.5 mm counterbore is smaller than an M5 bonded seal (9.8 mm OD).
  - Thin margins: VSR-BLOCK 0.4 mm, B3 0.2 mm (use two washers), C6B-CAB 0-0.3 mm.
  - Stale callouts: MK-09d (x 25, x 20), MK-05 (M2 x 4), MK-02c/e (M4 x 25), MK-15c (x 35); the schedule's "3 mm" reel disc is 6.35 mm in the model.
- **F-09. Short threads in bought aluminum units.** Suspected: tap depths unknown.
  - Head M6: 6.6 mm (1.1 d). Use x 16 if the taps allow.
  - Collimator flange M4 x 12: 4.0 mm, strip factor 2.4 (1.7 lubricated).
  - Zaber carriage M3 x 6: 3.4 mm, factor 2.7.
- **F-10. Access and order** (`access.csv`, 180 screws ray-cast).
  - 26 of 52 corner-bracket screws have under 60 mm clear (2 under 30 mm) because of the knee braces: torque them before the braces go on, or use an L-key.
  - The carriage screws sit 2.4 mm under the stage shield.
  - The head's screws are buried once the input stack is back on.
- **F-11. Completeness** (`counts.csv`).
  - Nine fastener lines have no part number: B0078, B0093, B0132, B0208, B0261, B0486, B0487, B0488, B0500.
  - MK-18b has no holes, and the port blocks MK-19b and MK-21a have no hole table.
  - There are no disc springs.

## Found fine
- **Torques:** 27 recomputed from thread geometry agree with `torques.csv` within about 3 % at μ 0.12. No screw yields (0.73 of proof at most), and thread-strip factors are 2.4 or more.
- **Scan-head joint strength:** slip factor is 6.6 or more on 1 g with one screw lost and dry threads; prying is 88 N a screw.
- **Other precious hardware:** the collimator stands on a 3 mm lip, so it cannot drop onto the mirror. The window flange seats on a metal stop. The lens collar grips about 18 times its weight.
- **Holes:** clearance, tap-drill and counterbore sizes are standard, and no flat head is deeper than its plate.
- **Counts:** 19 joint groups match their hole tables.

## Could not check
- **Web:** Bolt Depot, 80/20, Omron and McMaster part pages were blocked or gave nothing. Only the 13117 T-nut's size and the 30-3030's 8.13 mm slot and 6.65 mm bore were confirmed on resellers' listings.
- **Hardware not on disk:** the head's real pattern and tap depths; the Wiegmann's collar diameter and wall, lid and foot thickness.
- **Not traced:** port-block nuts inside the box, and the cube (FT-1V) joints.
