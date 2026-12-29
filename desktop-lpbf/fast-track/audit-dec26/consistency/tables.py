#!/usr/bin/env python3
"""Build the audit's two tables from its three slices.

  design-of-record.csv / .md   topic, file, branch, commit, note
  contradictions.csv / .md     one row a disagreement: both places, both values, which is current and why

Slices: this file's own rows (mechanical, optical, gas, procedures, schedule: the C- findings), ledger/ (L-) and
electrical/ (E-). If earlier-reviews.csv exists (id, label, where, note), its label is joined onto each row.

Run:  python3 tables.py
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
P294 = "PR 294 claude/desktop-lpbf-fast-track"

# topic, file, branch, commit, note
DOR_C = [
    ("Process box: what is on order", "(not in the repo)", "", "",
     "Wiegmann SSN4161208 (Sterling, Dec 26; maker's spec sheet, catalog pages E34-E35 and STEP). No file under fast-track/ names it."),
    ("Process box: the Wiegmann fitted into FT-1's model", "../pareto/chamber/README.md lines 76-83, out/fit_checks.md, out/fit_checks.json (option CH-04)", "every head (PR 294 499a3a4)", "48ec127e, 2eafb0ae (Dec 12)",
     "Record for the fit: the maker's STEP in the Saginaw's place, with three changes named. An option study outside fast-track/; nothing in fast-track/ points to it. This audit's own measurement of the same STEP is checks/wiegmann_step.json (C-01)."),
    ("Process box: the geometry the design is drawn around", "cad/vendor/enclosure-frame/ef_saginaw.py", P294, "85ef3962 (Dec 10)",
     "OUT OF DATE: Saginaw SCE-16EL1208SSLP, measured from Saginaw's STEP. By the Wiegmann's STEP the body, walls and stud pattern carry over; the door, the opening, the stud collars' height, the feet and the back's holes do not (C-01)."),
    ("Machine geometry (frame, deck, optics tower, hopper)", "cad/ft_model.py", P294, "755ca3e0 (Dec 17)",
     "Record, except three things it still draws that were not bought: the Saginaw box, the X-VSR20A piston and the EKSMA dump."),
    ("Made parts: drawings and STEP", "fab/parts.py -> fab/drawings/, fab/out/", P294, "fbc41e0a (Dec 15)",
     "Record. Newer for their parts: hopper MK-08 on PR 511 (a60737fe), beam-tube and bar stock on PR 517 (31896bd4)."),
    ("Outsourced machining order: geometry", "fab/out/xometry/step/current/", P294, "0605bf17 (Dec 19)",
     "Record: MK-05's STEP here has the countersinks the drawing shows. The vendor holds an older STEP (C-15)."),
    ("Shop programs (BYU-made parts)", "shop/programs/", "PR 504 claude/ft1-shop-programs-20261217", "cf54bf05 (Dec 18)",
     "Record for the turned and milled parts BYU makes. Its six box programs are for the Saginaw: the door program would land 15 to 23 mm off on the Wiegmann's door (C-01e). Its lathe programs for MK-02a/b, MK-04, MK-05 are for parts the vendor made (C-12)."),
    ("Piston drive (as bought)", "budget-35k/README.md 'Motion'; ../pareto/byu-built/checks.md", P294, "154942fd (Dec 22); 5420a486 (Dec 14)",
     "Record for the choice and the parts list only. No drawing of any piece exists; the one fit check (PR 562 build-modules/cad/, 02ce8ab0) says it does not fit (C-13)."),
    ("Build modules, floor port, port plate S", "build-modules/README.md", "PR 562 claude/build-modules-20261217", "85ab4559 (Dec 18)",
     "Record for the interface, but none of it is in fab/ or cad/ (C-12)."),
    ("Recoater stage (as bought) and its speed", "budget-35k/bought.csv M1d; control/ftctl/config.py now_set()", "PR 294; PR 510 claude/ft1-ftctl-features-20261217", "154942fd; 25cc70dd (Dec 18)",
     "Used Zaber X-LSM150A, 26 mm/s (Zaber's page). Defaults on every branch are the X-LSM150B's 40 and 104 mm/s (C-03)."),
    ("Hopper MK-08 and dose factor", "cad/ft_model.py, fast_track.py, fab/parts.py", "PR 511 claude/ft1-hopper-capacity-20261217", "cc3a0340, a60737fe (Dec 17)",
     "Record: 60 mm walls, 46 cm3, dose factor 2.0. The Jan 4 list cuts PR 294's 35 mm walls (C-10)."),
    ("Optics: lens, spot, field", "process/optics.py", P294, "a2e3b226 (Nov 27)",
     "Record; every figure matches the lens maker's data sheet."),
    ("Beam dump and the S2 power check", "README.md section 3.2 item 4", P294, "57e3c952 (Dec 19)",
     "Record for the dump (Kentek ABD-2CNP, a D6 lens over it). NO RECORD for the check itself: five versions (PR 508 commissioning/README.md 5; PR 505 procedures/06d-alignment.md; this README; PR 556 xy2-100/README.md 7; PR 510 control/README.md's monthly check), none of which the dump, the board and its firmware all allow (C-08)."),
    ("What the scan controller's firmware will accept", "control/ftctl/hw/xy2.py default_limits(); control/xy2-100/PROTOCOL.md", "PR 556 claude/xy2-100-linux-20261217", "6b4855a3 (Dec 25)",
     "Record: no zero-length or slow mark, gate-on 67.77 ms (300 ms on T3 with JP2), power ceiling 300 W, S2 field D62.1 (stale)."),
    ("Scan fields at each stage", "control/ftctl/config.py FIELDS", P294, "6c6b16b5 (Dec 17)",
     "Record, except the S2 dump field (D62.1, the EKSMA's mouth), stale on every control branch (C-08)."),
    ("Process settings (power, speed, hatch, layer)", "process/", P294, "499a3a4",
     "Record; consistent on every head: 255 W, 1.25 m/s, 0.10 mm hatch, 30 um layers."),
    ("Gas: flows, relief set point, leak test", "wiring/GAS.md", "PR 506 claude/ft1-wiring-gas-20261217", "beb60dba (Dec 18)",
     "Record: relief 18.5 mbar, dwell 2 L/min, decay test 83 s. Its relief window assumes exhaust parts the Jan 4 list does not buy (C-07)."),
    ("Exhaust line as ordered", "shop/out/jan4.csv rows B0297, B0298, B0288, B0273, B0300; parts.csv G3b", P294, "a308c8c4 (Dec 19); 154942fd",
     "Record for what will arrive: 3/4 x 0.065 in. main, 1/2 NPSC HEPA housing, no 1 in. line."),
    ("Oxygen thresholds", "control/ftctl/config.py", P294, "6c6b16b5",
     "Record; the same on every head (start below 1000 ppm, abort above 1500 ppm)."),
    ("Gas monitoring and powder handling", "gas-monitoring/README.md", "PR 517 claude/ft1-gas-powder-order-gaps-20261217", "82b4d09a (Dec 18)",
     "Record for the monitors; it reuses PR 506's relief window (C-07)."),
    ("Cooling loop layout and relief", "shop/jan4-changes/cooling.csv; cooling/series.md (header note)", P294, "af4cc85c; 57e3c952 (Dec 19)",
     "Record: loop R, laser alone on the chiller line, dump on tap water, relief 35 psi. The body of series.md, budget-35k/ and README.md section 3.2 'Water' are older (C-02)."),
    ("Commissioning pass marks", "commissioning/README.md", "PR 508 claude/ft1-commissioning-marks-20261217", "898f1489 (Dec 17)",
     "Record, except section 5 (the dump step) and the field-correction step written around SCANLAB's own tool."),
    ("Procedures", "procedures/", "PR 505 claude/ft1-procedures-20261217", "59cf1d81 (Dec 18)",
     "Record. Its README item 21 already notes the board's dwell limit against PR 508."),
    ("Fastener schedule", "fasteners/schedule.csv", "PR 498 claude/ft1-fasteners-20261217", "38c5f36b (Dec 17)",
     "Record for joints on parts that were kept; 25 of 126 joints are on replaced or box-specific parts (C-18)."),
    ("Bench", "shop/out/jan4.csv row B1; PR 562 budget-35k/decisions.csv", "PR 294; PR 562", "a308c8c4; f1e5007f",
     "UNDECIDED: buy (PR 294's list, PR 500's assembly notes) or use the one in CB 154 (PR 562). Depends on the piston drive (C-06, C-13)."),
    ("Schedule", "shop/out/late-dates.json; budget-35k/bought.csv need-by column", P294, "bab8a046 (Dec 19); 154942fd (Dec 22)",
     "Two schedules a week or two apart; neither has the Dec 23-26 changes (C-16)."),
    ("Laser eyewear", "parts.csv S2", P294, "154942fd",
     "Thorlabs LG1 x 3 (not bought). execution-plan.md line 232 says 2 and gives the band another way (C-09)."),
    ("Supervisor (ftctl)", "control/ftctl/", "PR 294 + PR 510 + PR 556 + PR 562", "6c6b16b5 base; 25cc70dd; 6b4855a; fbe84319",
     "No single branch: PR 510 has the as-bought set (the --now flag), PR 556 the board's driver, PR 562 the modules. Defaults on all are the Zaber stages that were not bought (C-17)."),
    ("Build programs (ladder rungs, first coupons, T3 bars)", "process/out/*.npz", P294, "a2e3b226, 61826046 (Nov 27); 8309e62d (Dec 11)",
     "Record for the geometry and settings, but NOT RUNNABLE on the scan controller as they are: its rules refuse all four (C-21), and about half of the lit length of the two ladder rungs and the coupons, and an eighth of the T3 bars', is inside the process README's 30 mm keep-out (C-22)."),
    ("Keep-out round the lens axis (back reflection)", "process/README.md section 2.2", P294, "bab8a046 (Dec 19)",
     "Record: 30 mm for every line above 50 W until the head is tilted. control/ftctl/config.py r_min_mm = 15.0 on all 14 heads is older and is what the software enforces (C-22)."),
    ("Cover slide coating", "process/out/ft1t3-optics.md against shop/out/jan4.csv row L8b", P294, "5aaa85fe; a308c8c4 (both Dec 19)",
     "NO RECORD: the optics note says V-coated, the order list buys uncoated and says the optics change file left it so (C-23)."),
    ("Deck plate MK-01: holes for the box's panel studs", "cad/ft_model.py lines 1326-1330 against fab/parts.py mk01()", P294, "755ca3e0 (Dec 17); fbc41e0a (Dec 15)",
     "The model is the record: 18 mm holes round the front two collar studs under clamp cups, the back two cut flush. The shop file's four 5.5 mm holes for #10 studs fit neither box; the Wiegmann's collars stand 12.7 mm higher, so its cups are deeper (C-01b)."),
    ("Where the cooling flow switch goes", "shop/jan4-changes/cooling.csv row A40", P294, "af4cc85c (Dec 19)",
     "Record: on the laser's own line. control/io-list.csv H-03 and PR 506's water cable still put it in the head's return (C-24)."),
]

HDR = ["id", "kind", "topic", "place_a", "value_a", "place_b", "value_b", "current", "why", "rating", "how_known",
       "second_check", "fix", "who", "by_when"]

CON_C = [
    ("C-01a", "part", "Process box model",
     "PR 294 499a3a4 cad/vendor/enclosure-frame/ef_saginaw.py (85ef3962) and 116 files under fast-track/", "Saginaw SCE-16EL1208SSLP; no file under fast-track/ names the Wiegmann's part number",
     "Sterling's facts, Dec 26; desktop-lpbf/pareto/chamber/README.md lines 14 and 76-83 and out/fit_checks.md (48ec127e and 2eafb0ae, Dec 12; the same on all 14 heads)", "Wiegmann SSN4161208, ordered Dec 23. The Dec 12 chamber study put its maker's STEP in the Saginaw's place in FT-1's model: it fits with three changes (cut two floor studs flush, leave off its feet, expect the window stack about 0.5 mm lower)",
     "Wiegmann", "It is the box that will arrive. The study's three changes, and the four this audit adds (C-01b, c, e, f), are in no fast-track file, list or program. Corrected Dec 29, 01:30 UTC: this row first said no head names SSN4161208; that holds only under fast-track/ (found by the at-source recheck)",
     "should-fix", "measured on the files; the maker's STEP measured by me (checks/wiegmann_step.py): the same 304.8 x 406.4 x 203.2 mm body, walls 1.88 mm (the model has 1.905), the same 184.15 x 285.75 mm stud pattern; a smaller door and opening, taller stud collars, four feet and no holes in the back", "the Dec 12 study measured the same STEP with its own code and agrees on the opening (235.0 x 336.6 mm against my 234.96 x 336.56) and on the two studs to cut; maker's catalog pages: clamps, hasp, external feet, continuous hinge, collar studs",
     "carry the swap through fast-track before any box hole is cut (C-01b, c, e and f), and check five things on the box when it arrives (README)", "Sterling; a follow-up run on PR 294", "before the frame is ordered (Jan 4) and before any box hole is cut"),
    ("C-01b", "dimension", "Deck plate MK-01: the holes for the box's panel studs",
     "PR 294 fab/parts.py mk01() (fbc41e0a); posted programs O10101 and O10102 on PR 504 (74ff6706)", "four 5.5 mm holes with 11 mm and 16 mm counterbores for '#10 panel studs' at 184.15 x 285.75 mm",
     "PR 294 cad/ft_model.py lines 1326-1330 and 1440-1456 (755ca3e0), from Saginaw's STEP (ef_saginaw.py, 85ef3962); the Wiegmann's STEP", "collar studs with an 8.4 mm neck and a 15.9 mm collar on both boxes (the model calls the Saginaw's 3/8-16): the front two cleared 18 mm under two turned clamp cups, the back two cut off flush. The collar's top is 12.7 mm off the floor on the Saginaw and 25.4 mm on the Wiegmann; no clamp cup is a made piece in fab/parts.py",
     "the model's holes, with clamp cups 12.7 mm deeper for the Wiegmann", "Both makers' STEP files have the same kind of stud on the same pattern, so the shop file's 5.5 mm holes fit neither box. Corrected twice: Dec 28, 23:54 UTC (this row first said the Wiegmann's studs are wider apart than the plate, a misreading of the catalog drawing) and Dec 29 (it then said neither is current until the studs are measured; the maker's STEP gives them)",
     "later", "measured on the files; the maker's STEP measured by me (checks/wiegmann_step.py): four studs at +-92.08 x +-142.88 mm, neck 8.38 mm, collar 15.88 mm with its top 25.40 mm above the inside floor, stud top 41.27 mm", "the Dec 12 chamber study's fit check of the same STEP puts the Wiegmann's four studs on the Saginaw's four positions (pareto/chamber/out/fit_checks.json: two clash with MK-01, two overlap the Saginaw's front studs)",
     "in fab/parts.py give MK-01 the model's 18 mm holes at the front pair and none at the back pair, and add the two clamp cups as a made piece, 12.7 mm deeper than drawn; confirm the thread and the collar's height on the box", "a follow-up run on PR 294 and PR 504; Sterling checks the studs", "before MK-01 is cut (O10101, O10102)"),
    ("C-01c", "dimension", "How the box mounts to the frame",
     "PR 294 cad/ft_model.py rail_dy (755ca3e0); cad/README.md line 337 (c266f224); shop/out/jan4.csv B0042", "screwed through four holes in its back, 10.50 x 14.50 in.; rails 10.50 in. apart",
     "Wiegmann catalog section E; the maker's STEP", "no holes in its back; four feet 3.18 mm thick under its corners, reaching 31.75 mm past each end, with slots 9.50 in. apart across",
     "Wiegmann (to check on the box)", "the frame is cut to length by the vendor and is on the Jan 4 list at priority 1. The Dec 12 chamber study says 'leave off its wall-mount feet', but the STEP shows no screw hole in the back under them, so they look welded on",
     "should-fix", "the maker's STEP measured by me (checks/wiegmann_step.py); data sheet against the files", "the Dec 12 study's fit check finds the same clash with its own code: each foot overlaps a support rail by 2,094 mm3 (pareto/chamber/out/fit_checks.json). Calculated: the feet lie on the rails, with their slots 12.7 mm inside each rail's center line. Simulated (checks/box_sensitivity.py): with a 3 mm foot under the box, eight of the frame's cut lengths change (two back posts 561.0 to 564.0, four support posts 148.0 to 145.0, two side diagonals 439.8 to 442.0); moving the rails to 9.50 in. is refused by fab/parts.py's own check on the head flange plate MK-09a",
     "decide before the frame rows B0023 and B0376 are ordered: grind the feet off and drill the back on the Saginaw's 10.50 x 14.50 in. pattern (frame as drawn), or keep them, change the eight cuts (support posts 3.2 mm shorter, back posts 3.2 mm longer, side diagonals 2.3 mm longer) and fasten each foot to its rail through one new hole in the part of the foot that reaches past the box's end, 12.7 mm outboard of the foot's own slot (the rails are 580 mm long, so they run under it; no hole in the box)", "Sterling; a follow-up run on PR 294", "Jan 4 (the frame has one working day of slack)"),
    ("C-01d", "setpoint", "Door-lift pressure behind the relief window",
     "PR 506 2837a3a wiring/GAS.md section 3 (beb60dba)", "door corners lift at +22 mbar (FEA of the Saginaw door on two quarter-turn latches)",
     "desktop-lpbf/pareto/chamber/README.md lines 68-72 and out/lid_fea.md (Dec 12, on all heads)", "the Saginaw's door seals to about 85 mbar and the Wiegmann's, on four clamps, to about 345 mbar ('return depth and gauge ... assumed (15 mm, 14 ga)')",
     "the Wiegmann's door lifts later than the Saginaw's; the figure is an estimate", "two models in the repo put the same Saginaw door at 22 and at 85 mbar; either way the relief (18.5 mbar) opens before the door, and four clamps hold more than two latches. Corrected Dec 29: this row first said no model of the Wiegmann's door exists",
     "later", "measured on the files", "the maker's STEP: the door skin is 1.88 mm (the study assumed 14 gauge, 1.9 mm) on four clamps and a full-length hinge", "pressure-test the closed box with the gauge before setting the relief; say in GAS.md which door figure the relief is set under", "PR 506's next pass", "S1 leak test"),
    ("C-01e", "part", "Box hole programs",
     "PR 504 cf54bf0 shop/programs/box_holes.py, box/O51001-O51006, out/box.md (6c14cf4a)", "39 holes and two 20.12 mm latch cutouts. The door program O51001 takes its zero from the outside corner of the Saginaw's door (295.3 x 393.7 mm); the lid switch's holes follow the door's outer face, and its key the door's edge",
     "the maker's STEP of the Wiegmann", "door 263.5 x 360.4 mm at its returns (268.6 x 370.5 over the rolled lip on three sides), no latches; two clamps and a hasp on the front rim and a clamp at each end; the body and walls the same size",
     "none: to be regenerated", "run as posted from the Wiegmann door's corner, every door hole lands 15 to 23 mm from where the model wants it, the 94 mm window bore included: 11.6 and 10.1 mm if the edges are taken on the door's rolled lip, 16.7 and 15.2 mm if on the returns above it. Corrected Dec 29: 39 holes and two cutouts, not 41 and two",
     "should-fix", "calculated: checks/wiegmann_step.py maps PR 504's 41 features (out/box-holes.json) onto the maker's STEP: all 14 round door holes still fall inside the Wiegmann's smaller opening (the nearest 5.6 mm from its edge), the two latch cutouts have no use, the five floor holes miss the feet, and the 20 wall holes are on plain wall", "read from the programs' own setup notes (out/box.md, 'G54 for each setup'): the wall and floor programs zero on the body's outside faces, which are the same size on both boxes, but the floor's outside now carries feet 3.18 mm proud that reach 31.75 mm past each end, so the box cannot stand on its end as O51005 and O51006 ask, and 'Y0 the floor's outside' has to be taken on the sheet, not on a foot. The lid switch, built with the repo's own ef_parts.box_interlock() and intersected with the STEP (checks/lid_switch_vs_clamps.py), overlaps the end of a clamp's bracket (3.0 mm3: 1.5 mm along the wall), and its key's bracket has 11 to 16 mm of door under it in place of 26 mm, so the two screws PR 506's drawing gives that bracket (20 to 30 mm from its bend, wiring/drawings/README.md 'Lid switch key bracket') fall at or beyond the door's front edge. The Dec 12 fit check leaves the lid interlock parts out, so it could not see this. The window's inner ring clears the door's gasket bead by 4.1 mm",
     "mark the six programs do-not-run; regenerate them from the Wiegmann's STEP and the box itself, the door program first; move the lid switch a few millimeters toward the end wall", "PR 504's next pass", "before any box hole is cut (Jan 4-6)"),
    ("C-20", "part", "Which holes go in the box",
     "PR 504 cf54bf0 shop/programs/out/box.md (6c14cf4a)", "41 features (39 holes and two latch cutouts): 15 of them the camera port, two light ports and their screws",
     "PR 294 budget-35k/decisions.csv (b3a2edb6), lean/README.md line 238; PR 506 2837a3a wiring/GAS.md (beb60dba)", "camera and lights deferred, 'the port places stay clear'; four gas ports (relief D36.5 and vent in the door's top, diffuser union low on the left wall, gauge tap high on the back wall) that are in no program",
     "PR 294's deferral and PR 506's ports", "nothing is bought to close a camera or light port; the gas design cannot work without its four",
     "should-fix", "measured on the files of four branches; counted on PR 504's table", "the deferral is stated twice on PR 294, and the Jan 4 list has no row for the port blocks MK-19b or MK-21a",
     "one reconciled hole list before the programs are regenerated for the Wiegmann", "PR 504's next pass, with PR 506's", "before any box hole is cut (Jan 4-6)"),
    ("C-02", "setpoint", "Cooling relief valve and loop layout",
     "PR 294 budget-35k/adds.csv A39, decisions.csv L10w, cooling/series.md body; README.md section 3.2 'Water' (57e3c952)", "45 psi (3.1 bar); dump last in the series loop at about 4.5 L/min",
     "PR 294 shop/jan4-changes/cooling.csv (af4cc85c), cooling/series.md header", "35 psi (2.4 bar); loop R: dump on tap water at 2.84 L/min",
     "35 psi, loop R", "latest (Dec 19) and it keeps a blocked line under IPG's 3.5 bar",
     "should-fix", "measured on the files", "my estimate: 45 psi lets a blocked laser line reach about 3.4-3.7 bar; Kentek's manual: 3/4 gpm for 201-500 W, 50 psi at most",
     "set A39 and L10w to 35 psi; rewrite README 3.2 'Water'", "follow-up run on PR 294", "Jan 4"),
    ("C-03", "setpoint", "Recoater speeds",
     "PR 294/508/556/562 control/ftctl/config.py (6c6b16b5)", "spread 40 mm/s, return 104 mm/s",
     "PR 294 budget-35k/bought.csv M1d; PR 510 config.py now_set() (25cc70dd)", "stage tops out at 26 mm/s; now_set() clamps spread only",
     "26 mm/s for both", "the stage that was bought",
     "later", "measured on the files", "Zaber's product page: 26 mm/s", "clamp return_speed in now_set(); rerun layer-time figures", "PR 510's next pass", "before first spread (S1)"),
    ("C-04", "part", "What seals the piston rod where it leaves the box",
     "PR 504 cf54bf0 shop/programs (floor O51002, MK-07 lathe program)", "gland MK-07 on a D20 hole and 4 x D5.5",
     "PR 562 85ab455 build-modules/README.md; PR 294 bought.csv 'L8 + bed'", "a D57 port and a redrawn port plate S; MK-07 left out of the machining order",
     "undecided", "port plate S is not drawn and MK-07 is not on order",
     "should-fix", "measured on the files", "calculated from PR 504's hole table: its five holes fall inside the D57 port, so cutting them first does no harm",
     "decide: make MK-07 at BYU from PR 504's program now, or draw port plate S", "Sterling; PR 562's next pass", "before the floor is cut (Jan 4-6)"),
    ("C-06", "part", "Bench",
     "PR 294 shop/out/jan4.csv B1 (a308c8c4); PR 500 install/bench-assembly.md (11a2923c)", "buy the Global Industrial bench (priority 2)",
     "PR 562 budget-35k/decisions.csv (f1e5007f)", "use the bench already in CB 154; its budget needs that saving",
     "undecided", "depends on the piston drive: it needs an opening through the bench top or risers",
     "should-fix", "measured on the files", "PR 562's own CAD note: a 141 x 117 mm opening in the bench top", "decide with C-13", "Sterling", "Jan 4"),
    ("C-07", "setpoint", "Box pressure on the T3 bed against the relief set point",
     "PR 506 wiring/GAS.md section 3 (beb60dba); PR 517 gas-monitoring/README.md 3.3 (82b4d09a)", "14.9 mbar lasing (16.5 with a loaded filter) with 'bigger bores'; relief 18.5 mbar",
     "PR 294 shop/out/jan4.csv B0297/B0298/B0288/B0273 (a308c8c4); parts.csv G3b", "the list buys a mix of bores (the thin-wall 1/2 in. branch tube, with the 3/4 x 0.065 in. stub and the 1/2 in. filter housing as drawn): 18.7 and 20.2 mbar by the repo's own model, against 19.6 and 21.2 for its 'as drawn' case",
     "the list (it is what will arrive)", "parts.csv G3b's note drops three of the bigger-bore parts (the 3/4 in. bulkhead, the 1 in. hose and its barb) on Dec 10. Corrected Dec 29: this row first called the ordered line 'as drawn'",
     "should-fix", "calculated: checks/exhaust_pressure.py runs the repo's model with the as-ordered bores", "independent estimate of the same line: 22.8 and 24.4 mbar; both over 18.5. PR 506 wiring/out/gas-calc.md and PR 505 procedures/08a-hepa-change.md say 'no window' and 'don't run' for the line as drawn; no PR's adds.csv has the larger parts",
     "put the bigger-bore exhaust parts on the list, or re-derive the relief for the line as ordered", "PR 506's next pass; Sterling for the order", "before the T3 bed runs; the D40 bed is not affected (8.5-8.8 mbar)"),
    ("C-08a", "procedure", "How full power is put into the dump at S2",
     "PR 508 c7437d4 commissioning/README.md section 5 (898f1489), control/ftctl/commission.py dump_circle_layer() (b87f49fd); PR 505 59cf1d8 procedures/06d-alignment.md A7, A8 (9fe69080)", "scan a D10 mm circle at 1000 mm/s into the dump's mouth (5 s lists on PR 508; one 31 ms loop a gate on PR 505)",
     "PR 294 README.md section 3.2 item 4 (57e3c952); bought.csv L9", "Kentek ABD-2CNP: the beam goes through a D6 mm lens (clear aperture 5.4 mm), 'S2 fires no vectors into the dump'",
     "PR 294 for the dump; none for the pattern", "the Kentek is what was bought; the circle was written for the EKSMA's D66.3 mouth",
     "must-fix", "calculated: checks/dump_circle.py: 73-100 % of the power lands outside the lens's clear aperture, up to 18 kW/cm2", "Kentek's manual and page: beam on the target's center, 150 W/cm2 at most, expand with a negative lens; the README's own rim figures reproduced",
     "one procedure for all: a D0.5 mm circle about the lens's center at 200 mm/s, five loops a gate in 8 segments (49 ms) or four in 12 (about 43 ms) (checks/dump_small_circle.py; accepted by PR 556's rules in checks/dump_circle_controller.py, where 100 mm/s is refused)", "PR 508's next pass, with PR 505's", "before the first power check (about Jan 13)"),
    ("C-08b", "setpoint", "Gate length during the power check",
     "PR 508 section 5 and power_ladder(); PR 294 README 3.2; PR 510 bda5bdc control/README.md monthly check, line 1137 (bda5bdc4), and control/ftctl/commission.py dump_layer() lines 210-231 (6e381504)", "5 s lists; a parked beam held on; '30 s each' at 100, 200 and 350 W, which PR 510's code fires as a 10 x 10 mm raster of 10 mm lines at 200 mm/s (50 ms a line): a fifth pattern, sized for the EKSMA's mouth",
     "PR 653 43c39a4 control/scan-controller/README.md line 120 and design/spec.md P3 (5fa5b235), study-rev-a1/round6-review/circuit/README.md lines 182 and 473 (43c39a4e); PR 556 6b4855a control/ftctl/hw/xy2.py default_limits() (6b4855a3)", "the board latches off after a gate-on stretch of about 100 ms (75-134 ms in its README; 71.9 ms at the shortest by the round 6 circuit review); the firmware refuses more than 67.77 ms on the S2 bed",
     "the board and its firmware", "they are the hardware; PR 505's P-06d rule 13 already asks for gate-on segments of 50 ms or less",
     "must-fix", "measured on the files", "PR 505 59cf1d8 procedures/README.md item 21 says the same about PR 508. A helper re-read every place at source on Dec 29 and found two things this row had missed: PR 510's raster, and the round 6 review's 71.9 ms",
     "gate-on stretches of 50 ms or less, as PR 505's rule 13 says (five loops of the D0.5 mm circle in 8 segments are 49 ms), with 0.63 ms between them; bench-test the board's gate timer on such a train first (the system review's B4). Corrected Dec 29: this row first allowed 49 to 65 ms, which is over PR 505's rule and only 7 ms under the shortest board", "PR 508's and PR 510's next pass", "before the first power check"),
    ("C-08e", "setpoint", "Highest power the controller will send",
     "PR 508 commission.py Marks (ladder to 100 %, full_power_min_W 360); PR 294 README 3.2 (50, 100, 200, 400 W); PR 510 control/README.md (350 W monthly); config.py p_max_W 400 on every branch", "400 W",
     "PR 556 6b4855a control/ftctl/hw/xy2.py default_limits() line 523 (6b4855a3)", "300 W ceiling in the firmware's limits block, 'below 400 W until IPG says whether this laser has back-reflection protection'; a power code above it is refused",
     "300 W for builds; the power check needs its own block", "the ceiling protects the laser from the melt pool's return, which a dump does not have",
     "must-fix", "measured on the files", "PR 556 xy2-100/PROTOCOL.md rule 8 (POWER) and README FW-6 state the refusal",
     "a step in the power check: with the SERVICE jumper JP1 fitted, write a limits block with the ceiling the check needs, and set it back to 300 W before any build; name who decides on steps over 300 W before IPG answers", "PR 556's and PR 508's next pass", "before the first power check"),
    ("C-08f", "procedure", "Parked or moving beam on the dump",
     "PR 294 README.md section 3.2 item 4 (57e3c952); PR 556 control/xy2-100/README.md section 7, line 634 (6b4855a3); control/README.md section 5 on all 14 heads (line 496 on PR 294)", "park the beam on the lens; 'power into the dump with the head parked. The gate comes from a function generator or the controller's gate output'; the gate tested from a function generator 'with the beam in the dump'",
     "PR 505 procedures/06d-alignment.md rule 10 (9fe69080); PR 556 xy2-100/PROTOCOL.md rules 5-7; PR 294 control/ftctl/backref.py (c1ef1772)", "'Never park the beam, on a plate or in the dump'; the firmware refuses a zero-length mark and anything under 100 mm/s",
     "moving (the firmware)", "a parked beam cannot be commanded through the board; a D0.5 mm circle stays inside the lens's centering tolerance",
     "must-fix", "measured on the files", "calculated: checks/dump_small_circle.py: 0.02 W on the rim centered, 0.4 W at 0.5 mm off, at 400 W",
     "reword PR 294's README; keep the gate on the board (no function generator on the laser's gate)", "follow-up run on PR 294; PR 556's next pass", "before the first power check"),
    ("C-08c", "dimension", "S2 scan field",
     "PRs 294/508/510/556/562/649 control/ftctl/config.py FIELDS", "D62.1 mm, 'the dump's aperture, D66.3 (EKSMA 990-0820)'",
     "PR 294 README.md section 3.2", "the Kentek's lens has a 5.4 mm clear aperture; the field 'still has to be redone'",
     "README", "the EKSMA was not bought",
     "must-fix", "measured on the files", "calculated with C-08a; the s2cal entry is also the burned grid's field (PR 556 xy2.py lines 552-557), so it cannot simply shrink", "give the dump list its own limit (the builder refuses a circle over 1 mm or off the lens's center), or add an entry to the limits block; keep D62.1 for the grid", "PR 294 follow-up", "before the first power check"),
    ("C-21a", "setpoint", "Build programs against the controller's rules",
     "PR 294 499a3a4 process/out/build_first_coupons_15mm.npz (61826046), build_t3_three_bars_11mm.npz (8309e62d)", "500 and 366 layers with marks down to 0.001 mm and gates to 292.7 ms; PR 294 control/custom-control/out/program_limits.csv: 0 layers failed the card's check",
     "PR 556 6b4855a control/ftctl/hw/xy2.py default_limits() and check_list() (6b4855a3)", "refuses a run slower than 100 mm/s over its gate-on time, a zero-length mark, and a gate over the bed's limit",
     "the controller's rules", "the board is what will be ordered; PR 556's README says the program 'needs fixing before first light on this path'",
     "should-fix", "simulated: checks/programs_vs_controller.py: 216 of 500 coupon layers refused as stored and 298 as the supervisor hands them over; 242 of 366 T3 layers with JP2 fitted, all 366 on the default block", "the same counts in PR 556 control/xy2-100/README.md lines 387-391 and in the system review's checks/refused_layers.json",
     "regenerate the programs against PR 556's limits and run the check in the process folder's tests", "a follow-up run on PR 294's process/, after PR 556 merges", "before first light (about Jan 13)"),
    ("C-21b", "setpoint", "Ladder programs' power against the controller's ceiling",
     "PR 294 499a3a4 process/out/rung1_bare_plate.npz and rung2_single_tracks.npz (a2e3b226, Nov 27); control/custom-control/out/program_limits.csv", "rung 1 runs four of its 18 settings at 400 W; rung 2 runs ten of its 25 at 305 or 355 W; the table passes both",
     "PR 556 6b4855a control/ftctl/hw/xy2.py default_limits() line 523 (6b4855a3)", "300 W ceiling: a list with any power code over it is refused whole",
     "300 W until IPG answers", "the ceiling is the newer decision and the hardware enforces it",
     "should-fix", "simulated: checks/programs_vs_controller.py: both programs refused, rule POWER", "the powers read from the programs' own settings (max 400 W and 355 W), which agree with PR 294's program_limits.csv",
     "regenerate the two ladders at or under the ceiling, or decide the ceiling with C-08's owner first", "a follow-up run on PR 294's process/", "before the ladder's first rung (about Jan 13)"),
    ("C-22", "setpoint", "Keep-out round the lens axis (back reflection)",
     "PR 294 499a3a4 process/README.md section 2.2 (bab8a046)", "until the head is tilted, every line above 50 W goes 30 mm or more from the lens axis (4.1 W into the fiber's core at 16-20 mm, 0.9 W beyond 30 mm, at 400 W: the repo's model)",
     "control/ftctl/config.py BackReflection.r_min_mm on all 14 heads (PR 294 line 279, 6c6b16b5)", "15 mm; the committed programs sit 16 to 80 mm from the axis and pass",
     "30 mm until a tilt is fitted", "the process README's rule is the later one (Dec 19) and was written for this reason; no tilt mount is on any list or drawing (the Jan 4 list has only a $40 angle gauge for 'FT-0 head tilt')",
     "must-fix", "measured on the files; calculated twice on Dec 29 with separate code (checks/keepout_share.py, mine, by point sampling; a helper's closed-form clipping, reviews/recheck-at-source.csv): of the lit length of the four committed programs, 50 % (rung 1; 56 % of its length above 50 W), 48 % (rung 2), 45 % (first coupons) and 12 % (T3 bars) lies nearer than 30 mm; none is nearer than 16.1 mm. Corrected Dec 29: this row first gave 56, 48, 45 and 21 %, which are the shares in whole vectors that cross the circle. The return power is the repo's model, not re-derived", "the Dec 19 review wrote the 30 mm rule and asked for the tilt as a planned part (shop/rubber-duck-dec18.md section 2, What to do 6); unchanged since",
     "set r_min_mm to 30 until a tilt is fitted and measured, re-lay the programs with C-21, send IPG the back-reflection question", "PR 556's or PR 510's next pass; the process folder's owner; Sterling for IPG", "before any track above 50 W (about Jan 20)"),
    ("C-23", "part", "Cover slide coating",
     "PR 294 499a3a4 shop/out/jan4.csv row L8b (B0096) (a308c8c4); parts.csv L8b", "two Esco P140040, uncoated",
     "PR 294 process/out/ft1t3-optics.md lines 70, 227, 300 (5aaa85fe)", "'Use a V-coated slide': 0.975 stack transmission against 0.915; ghost 44 kW/cm2 against 590 kW/cm2",
     "undecided", "two files of the same day; the assumptions audit marked it inconsistent (LAS-10) and the Dec 19 review left the order alone",
     "should-fix", "measured on the files", "calculated: fused silica at 1070 nm reflects 3.37 % a face, 13.5 W of 400 W",
     "decide with the optics audit's result; change the row before it is ordered if V-coated", "Sterling", "Jan 13 (the row's own latest approval day)"),
    ("C-24", "connector", "Where the WATER_OK flow switch goes",
     "control/io-list.csv row H-03 (PR 294 3c346487; the same on PRs 500, 506, 510); PR 506 wiring: the water cable to the head's return hose", "in the scan head's water return",
     "PR 294 shop/jan4-changes/cooling.csv row A40 (af4cc85c)", "Gems FS-380, 0.5 gpm, moved to the laser's own line, in series with the chiller's alarm contact",
     "the laser's line", "under the Dec 19 loop the head is on a needle-valved branch of about 1.2 L/min (cooling/series.md), below the switch's 1.9 L/min",
     "later", "measured on the files", "calculated: 0.5 gpm is 1.89 L/min, above the head branch's 1.2 L/min, so in the head's return the switch never closes",
     "move the row in io-list.csv and PR 506's water cable to the laser's line", "PR 506's next pass", "before the cooling loop is plumbed"),
    ("C-25", "dimension", "T3 bed: margin of the scanned beam in the flange's bore",
     "PR 294 cad/ft_checks.py (9a10defa) and cad/out/checks.md", "one scale factor for both mirrors: the bore clears",
     "PR 294 process/out/ft1t3-optics.md lines 173-177 (5aaa85fe)", "with each mirror on its own pivot, MK-02b's 88 mm bore is short by 0.84 mm at k2 0.60 and clears the whole plate only from k2 0.727",
     "the optics note", "it is the later one and models the head's two mirrors",
     "later", "measured on the files", "", "add the two-pivot model to the CAD check; measure k along both mirrors at S2", "a CAD run; the optics audit", "before T3 builds"),
    ("C-08d", "setpoint", "Calorimeter flow",
     "PR 508 commissioning/out/marks.md (2a17be2b)", "2 L/min: 400 W = 2.9 K",
     "PR 294 shop/jan4-changes/cooling.csv", "tap water at 2.84 L/min: 400 W = 2.0 K",
     "2.84 L/min, measured on the day", "Kentek's manual asks 3/4 gpm above 200 W",
     "later", "calculated", "", "regenerate the table at the measured flow", "PR 508's next pass", "S2"),
    ("C-09", "part", "Laser eyewear count and band",
     "PR 294 parts.csv S2 (154942fd)", "3 pairs, D LB6 at >950-1080 nm",
     "PR 294 execution-plan.md line 232", "2 pairs, '950 - 1070 nm OD7+'",
     "parts.csv (3 pairs)", "later file; the band is for the safety audit: the laser is 1070 +- 10 nm",
     "later", "measured on the files", "", "confirm the band on Thorlabs' sheet before buying", "safety audit; Sterling", "Jan 4"),
    ("C-10", "dimension", "Hopper MK-08 wall height",
     "PR 294 cad/ft_model.py, shop/out/jan4.csv B0216/B0217", "35 mm walls, about 30 cm3",
     "PR 511 cc3a034 (cc3a0340)", "60 mm walls, 46 cm3, dose factor 2.0; PR 562 still says 30 cm3 and 1.8",
     "PR 511", "the hopper study; it matches the control code",
     "later", "measured on the files", "simulated: checks/pieces_by_head.json: MK-08a and MK-08b build 34.0 mm tall on PRs 294, 504 and 517 and 59.0 mm on PR 511. PR 511 did not regenerate the flat patterns the cutter is sent (fab/out/dxf/MK-08a.dxf and MK-08b.dxf are still 6981900f, Dec 12, on its head), so the committed ones are for the 34 mm walls: checks/flat_patterns.py finds both differ from PR 511's own source, as do its two rows of fab/out/pieces.json",
     "merge PR 511 before the list is regenerated, and regenerate both flat patterns", "whoever merges", "Jan 3"),
    ("C-11", "setpoint", "Leak-test pass mark",
     "PR 506 wiring/GAS.md section 7", "+5.0 to +3.0 in. w.c. in 83 s or more (0.1 L/min at +10 mbar)",
     "PR 510 control/README.md monthly checks", "from +10 mbar, 5 mbar or less in 10 min",
     "PR 506 for commissioning", "PR 510's mark is 6 times tighter; a box that just passes PR 506 fails it",
     "later", "calculated: checks/decay_marks.py", "", "state one mark, or say the monthly one is a trend check", "PR 510's next pass", "S1"),
    ("C-12", "part", "Where PR 562's port and port plate are drawn",
     "PR 562 build-modules/", "D57 port, four tapped and two dowel holes in the deck and floor, port plate S",
     "PR 294 and PR 504 fab/, cad/, shop/programs/", "MK-01 without a port; MK-07 gland",
     "PR 562 if the modules stay", "PR 562 changes no file under fab/ or cad/",
     "later", "measured on the files (empty diff of both folders)", "", "draw the port in fab/parts.py before MK-01 is cut", "PR 562's next pass", "before MK-01 is cut"),
    ("C-13", "part", "Piston drive: what is drawn and whether it fits",
     "PR 294 budget-35k/README.md 'Motion' (154942fd); shop/out/jan4.csv A07-A16", "BYU-built SFU1204 screw piston, pieces 'made at BYU in January'",
     "PR 294 cad/ft_model.py (755ca3e0), fab/parts.py; PR 562 build-modules/cad/README.md (02ce8ab0)", "CAD and fab still carry the X-VSR20A; the only CAD of the screw drive says 'The drive does not fit as planned'",
     "the screw piston (bought plan); its layout is open", "no drawing or program exists for any of its pieces",
     "should-fix", "calculated: checks/piston_stack.py: the drive ends 85 mm (200 mm screw) or 135 mm (250 mm) under the bench top", "PR 562's CAD: the motor hangs 157 mm under the bench top",
     "pick the layout (bench opening, risers or belt fold), then draw the four pieces and fix the screw, rail, bench and frame lines", "Sterling; PR 562's next pass", "before the Jan 4 orders"),
    ("C-14", "setpoint", "Idle argon flow",
     "PRs 294/508/510/556/562 control/ftctl/config.py", "5 L/min",
     "PR 506 wiring/GAS.md", "2 L/min, fixed by a needle valve",
     "PR 506", "the flow is set by hardware",
     "later", "measured on the files", "", "decide it: 2 L/min between scans and 5 L/min for the cool-down may be two settings (assumptions audit GAS-18); PR 506 has no 5 L/min path", "PR 506's next pass", "later"),
    ("C-15", "part", "MK-05 discs: countersinks",
     "PR 294 fab/parts.py line 1022 (fbc41e0a); fab/out/xometry/step/current/MK-05.step (0605bf17)", "three countersunk M2 holes (in the drawing and in the Dec 19 STEP)",
     "PR 294 budget-35k/bought.csv 'L8 + bed'", "the STEP the vendor has shows plain holes; order on hold since Dec 20",
     "the drawing", "the heads must sit under the powder plane",
     "should-fix", "measured: I parsed the STEP (three 45-degree cones on D2.4 holes)", "the drawing source in fab/parts.py agrees",
     "answer the vendor with the Dec 19 STEP (it also corrects the diameter to 39.80 from the 39.60 the vendor measured) and say whether the top face is blasted by the vendor or at BYU", "Sterling", "now; the parts are needed Jan 6-7"),
    ("C-16", "date", "First full-power run against the return windows",
     "PR 294 budget-35k/bought.csv L1 (154942fd)", "laser on the bench Jan 8, full power about Jan 13",
     "PR 294 shop/out/late-dates.json (bab8a046)", "S2b (full power) Jan 25 middle, Jan 27 high",
     "neither", "both predate the Dec 23-26 changes; the laser's guarantee and the head's returns close about Jan 27",
     "should-fix", "measured on the files", "PR 505 procedures/01-receiving.md lists the guarantee question as open",
     "one schedule; test the laser and head on the bench inside their windows", "schedule audit; Sterling", "Jan 4"),
    ("C-17", "setpoint", "Which machine the supervisor starts as",
     "PR 510 control/ftctl/config.py Stages.piston (25cc70dd)", "X-VSR20A by default; the as-bought set only with --now; screw travel 20 mm",
     "PR 562 control/ftctl/config.py Motion.drive (fbe84319), modules.py", "x-vsr20a by default; byu-screw travel 150 mm",
     "PR 510's now set, made the default", "it matches what was bought",
     "later", "measured on the files", "", "one switch; default to the as-bought set", "whoever merges 510 and 562", "at merge"),
    ("C-18", "part", "Fastener schedule against what was bought",
     "PR 498 fe653cc fasteners/schedule.csv (38c5f36b)", "joints for the X-VSR20A, Saginaw hinges, latches and studs, EKSMA dump, MK-07, camera",
     "PR 294 bought.csv; Sterling's facts", "screw piston, Wiegmann, Kentek dump",
     "PR 294", "PR 498 forked before the Dec 17-19 changes",
     "later", "measured on the files (25 of 126 joints)", "", "re-cut the schedule after C-01, C-04 and C-13 settle", "PR 498's next pass", "before assembly"),
    # ---- added Dec 29 after the comparison with the earlier reviews; each checked at source and by a second way ----
    ("C-01f", "dimension", "Made parts whose size follows the box's door height",
     "PR 504 cf54bf0 fab/parts.py (7cc6aa68): MK-02e 26.6 mm tall, programs O10251 and O10252 (74ff6706); MK-10a 108.9 mm long, programs O11011, O11012 (74ff6706) and O31011 (c1ce8c4e). PR 294 shop/out/jan4.csv row B0057 (a308c8c4) buys MK-02e cut outside, '26.6 tall'", "both from the Saginaw's door, whose inner face is 226.52 mm above the inside floor (cad/vendor/enclosure-frame/ef_saginaw.py LID_IN, from Saginaw's STEP)",
     "the maker's STEP of the Wiegmann; desktop-lpbf/pareto/chamber/out/fit_checks.md line 44 (2eafb0ae, Dec 12)", "door inner face 225.69 mm above the inside floor, 0.83 mm lower (my section through the door's center; its outer face is 0.88 mm lower). The Dec 12 study gives the outer face as 0.5 mm lower, from a bounding box. The STEP draws the gasket pressed 2.3 mm into the collar's lip, so the built height depends on the clamps",
     "about 225.7 mm, to confirm on the box with the clamps tight", "MK-02e's height is the door's inner face above the inside floor less 199.9 mm; MK-10a's length is 337.3 mm less that height and less the door's thickness: about 25.8 mm and 109.7 mm for the Wiegmann. Corrected Dec 29: this row first said the door's height is not published and rated it should-fix; the maker's STEP gives it, and 0.8 mm is one facing cut on either part",
     "later (was should-fix: the maker's STEP puts the change at 0.8 mm)", "simulated: checks/box_sensitivity.py builds all 79 pieces with the door 1 and 5 mm lower and 5 mm higher: MK-02e and MK-10a move millimeter for millimeter, and the only other pieces that move are two for the deferred camera. Measured: checks/wiegmann_step.py", "static read of fab/parts.py: mk02_box() and mk10_tube() are the functions that read L_BOX['roof_in'] and ['roof_out']; the Dec 12 study's own figure for the same door (0.5 mm lower). The STEP's walls are 1.88 mm, as modeled, so the 16 gauge case run earlier no longer applies",
     "set LID_IN from the box (about 225.7 expected) before MK-02e's row is ordered and MK-10a is cut; either part can be faced to the measured height", "Sterling measures; PR 504's next pass", "before MK-02e is ordered or MK-10a is cut"),
    ("C-31", "dimension", "Cover-slide holder cover MK-02e: height, stock and screws",
     "PR 294 499a3a4 fab/parts.py (fbc41e0a)", "'NOT RESOLVED (#363)': 26.6 mm tall by the model, more than the 1/2 in. plate listed, the M4 x 25 no longer reach; 'the program and the hours are still for the 10.9 mm cover'",
     "PR 504 cf54bf0 fab/parts.py (7cc6aa68), shop/programs/README.md row 2.0078 (commit e2869e1b)", "settled: 26.6 mm from 1-1/4 in. plate faced both sides, M4 x 40 with a 2.5 mm spacer",
     "PR 504, for the Saginaw", "it is the later one; and the height changes again with the Wiegmann (C-01f)",
     "later", "simulated: checks/box_sensitivity.py run on both heads (PR 294 carries the unresolved note, PR 504 does not)", "simulated: checks/pieces_by_head.json: four pieces build differently on the two heads: MK-02e (stock), MK-02j (26.7 against 10.9 mm tall), MK-09d (the slot and notch, C-34) and MK-09g (holes moved)", "merge PR 504 before the list is regenerated; then C-01f", "whoever merges", "before MK-02e is ordered"),
    ("C-26", "part", "Exhaust percent-oxygen transmitter (G6): deferred, and required by the supervisor",
     "PR 294 499a3a4 budget-35k/decisions.csv row 16 (b3a2edb6)", "deferred until after first coupons: 'the lid opens after a timed air purge'. On no purchase list",
     "PR 556 6b4855a control/ftctl/supervisor.py lines 290-296 and 483 (7a28119c); PR 510 bda5bdc supervisor.py lines 348-354 (9977d0a6), config.py now_set() lines 595-605 (25cc70dd)", "a missing percent signal is a fault (O2_HIGH), and the trace analyzer's sample valve opens only on its reading; the as-bought set does not switch the sensor off",
     "the deferral, with PR 562's change", "PR 562 (85ab455, config.py fbe84319) has the path without the transmitter (Gas.pct_fitted False, --no-pct, a test), but no driver for the scan controller board; PR 556 has the driver and PR 510 the as-bought set. No head has two of the three",
     "should-fix", "measured on the files: pct_fitted is under control/ on PR 562 only, hw/xy2.py on PR 556 only, now_set() on PR 510 only (my count over 14 heads)", "three branches say so in their own words: PR 505 procedures/06a-operating-sop.md lines 124-126 (9fe69080) 'so it can't purge'; PR 562 build-modules/README.md lines 505-508 'FT-1 as bought could not have started a build'; PR 517 gas-monitoring/README.md line 371. A helper re-checked each quote at source",
     "at merge, port PR 562's Gas.pct_fitted onto the branch with hw/xy2.py and set it False in PR 510's now_set(); or put G6 back on the Jan 4 list", "whoever merges PRs 556, 510 and 562; Sterling if G6 is bought instead", "Jan 4 if buying; else before the first purge under the supervisor"),
    ("C-27", "connector", "The gate's level into the laser's MODULATION INPUT",
     "PR 653 43c39a4 control/scan-controller/design/spec.md lines 128, 155 and 173 (5fa5b235); study-rev-a1/round6-review/circuit/README.md finding S1, line 47 (43c39a4e)", "the board drives 12 V through 100 ohm from an unregulated isolated supply; 11.0 to 13.6 V by the round 6 circuit review, which says 'No file gives this laser's input level, threshold or resistance'",
     "PR 556 6b4855a control/xy2-100/README.md line 207 (6b4855a3); control/README.md section 5 on all 14 heads (line 496 on PR 294)", "'a 5 V CMOS inverter on the laser side'; the input's figures (5-24 V, 6 mA sink) are IPG's for a 24-pin connector this unit does not have, and its BNC input is 'to measure'",
     "12 V is what the board gives; the input is unknown until measured", "the laser arrived Dec 28 and no head records a reading",
     "must-fix", "measured on the files of four branches. The hold exists only inside the board's review folders on PR 653 (review/installed/BENCH.md item 10, 'before J3 is plugged', b0213cbf; ROUNDS.md line 153); no receiving sheet (PR 505 procedures/01-receiving.md), bring-up list (PR 649) or procedure has it. The same bench list, 'do them in order', drives the laser's gate input from a function generator at 12 V in item 8, before item 10 measures it; and PR 505 procedures/06d-alignment.md rule 12 (9fe69080) says 'Never a function generator, a jumper or a wire on the laser's modulation input'", "IPG's YLR user guide, read by two helpers independently: the 5-24 V figure is pin 15 of the 24-pin interface ('Modulation + Digital Input 5 to 24 VDC'); the guide has no mention of EOS or of a BNC. Calculated by me: into 50 ohm the board pushes 73 to 91 mA (its isolated supply is rated 83 mA) and 0.27 to 0.41 W into the termination; into a 5 V logic input, 54 to 80 mA flows in its clamp. That arithmetic is not an independent check: the round 6 circuit review's finding S1 has the same case (53 to 79 mA) and the same hold. What this row adds is that the hold is in no document the person connecting the laser will read, and that the bench list drives the input before it measures it",
     "one line where the person connecting the laser will read it (PR 505's receiving sheet and control/README.md section 5): J3 stays unplugged, and no generator goes on the input above 5 V, until the BNC's resistance and open-circuit voltage are written down. Put BENCH item 10 before item 8. Correct '5 V CMOS' to 12 V", "Sterling or whoever unpacks the laser; PR 505's and PR 653's next pass", "before the board or a generator is first connected to the laser"),
    ("C-28", "part", "PERMIT RESET: the button the software asks the operator to press",
     "PR 556 6b4855a control/ftctl/scanctl.py lines 227-228 (7a28119c); PR 505 59cf1d8 procedures/06a-operating-sop.md line 129 (9fe69080)", "'press PERMIT RESET at the station'; 'the scan controller board's panel button on J9'. Needed before every build, and again whenever a permit drops",
     "PR 506 2837a3a wiring/out/bom-rows.csv row W17 (a500af62), core-maps.csv line 10 (4fd23d68); PR 294 shop/out/jan4.csv (a308c8c4); PR 653 spec.md line 211", "the station's five holes are E-stop, key, RESET (the safety relay's), START and EMISSION; the Jan 4 list's box has four. J9 is a bare 2-pin header; the board's own switch SW2 is inside its box. No button, lead or hole for it is on any list",
     "PR 556's prompt (the button is needed)", "PR 556's README says so itself under 'What other documents need' (lines 509-514): 'They are not changed here'",
     "should-fix", "measured on the files: no row names PERMIT RESET, a panel RESET or J9 in any parts, wiring, bought or Jan 4 list on the 14 heads (helper's count; I read the five places)", "PR 505 procedures/06d-alignment.md rule 14 (9fe69080): the board's box opens only under lockout, 'So no closed-box task can run until J9 has its button or the LSO agrees another way'; the board's enclosure list (PR 653 control/scan-controller/enclosure/README.md line 59) has no opening for a button; and the two branches disagree on when the press comes (after EMON on PR 505, before the laser is configured on PR 556)",
     "a sixth hole at the station (or a small second box), one momentary button and a 2-core lead to J9, on the Jan 4 list with L08's station parts; one order of the press in PR 505 and PR 556", "PR 506's next pass; whoever keeps the ledger", "Jan 4 (it changes which station box is ordered)"),
    ("C-29", "part", "What makes the heartbeat the board's gate needs",
     "PR 556 6b4855a control/xy2-100/host-beat/README.md lines 16, 99-108 (c029c66c, Dec 25)", "a spare Pico on USB running main.py; 'one more Pico and a USB lead', 'a hub as well'; wire 851's source is its GP15 with a return to J4-5",
     "PR 506 2837a3a wiring/out/wire-list.csv line 184 (4fd23d68); PR 505 procedures/06d-alignment.md line 88 (9fe69080); every purchase list", "wire 851's source is 'a USB GPIO adapter ... open', one conductor; 'neither ftctl nor PR 556 sends it yet'; no Pico, lead or hub for it on any list (PR 556's parts.csv row L5p has three Picos for the bench kit)",
     "PR 556", "it is the later one and has the code",
     "later", "measured on the files", "", "add the Pico, its lead and a hub to the Jan 4 list with L07's lines; name wire 851's source and return in PR 506; delete the stale note in PR 505", "whoever keeps the ledger; PR 506's next pass", "Jan 4"),
    ("C-30a", "setpoint", "Laser safety sheet: hazard distances",
     "PR 294 499a3a4 day0/lso_numbers.py lines 35-50 and day0/lso-numbers.md lines 12-15 (4de8afe2), the same on all 14 heads", "162 m (direct, from the focus), 154 m (off a bare plate), 10.6 km (collimated), 23 m (bare fiber): the 1/e2 divergence put into a formula that takes the 1/e one",
     "PR 294 ../pareto/safety/out/nhz-300w.md lines 15-16 (c261bff3); day0/safety_kit.py lines 5-7 (5c5478f8)", "'1/e2 angle / root 2 = the 1/e angle Z136.1's formula takes ... day0/lso_numbers.py used 1/e2, root 2 short'",
     "the 1/e form", "229 m, 218 m, 15.1 km and 32 m at 400 W",
     "later (fix with E-01; every distance is far past the room's walls, so no control changes)", "calculated twice: a helper reran the formula both ways; I solved the Gaussian beam's on-axis irradiance for the 5 mW/cm2 limit, which gives 229 m", "", "divide both divergences by root 2 in lso_numbers.py and regenerate", "the owner of day0/", "before the sheet goes to the LSO"),
    ("C-30b", "wire", "Laser safety sheet: how the scan list stops",
     "PR 294 499a3a4 day0/README.md line 74 (ecf64519), the same on all 14 heads", "'A relay on its auxiliary output pulls the scan card's /STOP input, so the list stops in hardware'",
     "PR 653 43c39a4 control/scan-controller/design/spec.md line 203 (5fa5b235); PR 556 control/xy2-100/PROTOCOL.md lines 389-390", "IN3 SAFETY_OK is 'firmware only': the firmware stops the list at its next 1 ms poll. The RTC4 card and its /STOP are the fallback, bought later",
     "the board's spec", "the beam itself still stops in hardware, through the laser's two interlock loops; only the list stop moved to firmware",
     "later (fix with E-01)", "measured on the files", "", "reword the sentence", "the owner of day0/", "before the sheet goes to the LSO"),
    ("C-30c", "setpoint", "Safety kit sheet: which laser",
     "PR 294 499a3a4 day0/safety_kit.py line 3 (5c5478f8) and day0/safety-kit-numbers.md (4de8afe2)", "'The laser is now the 300 W IPG YLR-300-AC'; eyewear and barrier figures at 300 W",
     "PR 294 budget-35k/bought.csv L1 (154942fd); day0/safety-equipment.md (83b7c326)", "the 400 W YLR-400-SM-EOS was bought; 400 W figures",
     "400 W", "it is the laser in hand",
     "later (for the safety audit)", "measured on the files", "", "rerun safety_kit.py at 400 W", "the owner of day0/", "before eyewear and the barrier are ordered (Jan 4)"),
    # ---- added Dec 29 from two more of my own runs: every piece built on four heads, and the committed STEP files against their source ----
    ("C-32", "part", "What holds the dump and its lens at S2",
     "PR 517 4395741 fab/parts.py mk31() lines 3390-3468 (31896bd4, Dec 18), with a posted program fab/gcode/MK-31_B.ngc; PR 294 499a3a4 cad/ft_model.py lines 1346-1353 (755ca3e0) and cad/vendor/laser-optics/lo_parts.py dump_stand() (7dd2f8c8); shop/out/jan4.csv row B0330 (a308c8c4)", "a stand MK-31 (a D88.9 plate on three legs with an M6 boss) for the EKSMA 990-0820 dump, D80 x 140 with an M6 tap in its base; the Jan 4 list still buys its M6 x 30 screw",
     "PR 294 budget-35k/bought.csv row L9 (154942fd); README.md section 3.2 item 4 (57e3c952)", "the dump bought is Kentek's ABD-2CNP, sold without a stand, with a D6 mm lens (Edmund 21-027) held about 120 mm above the focal plane and centered on the beam",
     "the Kentek; nothing is drawn to hold it or its lens", "the EKSMA was not bought. The stand is in the CAD model and the BOM on every head; as a made piece with a program it exists only on PR 517",
     "should-fix", "simulated: checks/pieces_by_head.json: of the four heads whose drawing source differs, only PR 517 builds MK-31, from the EKSMA's dimensions (M.LO.EKS). Measured on the files: on all 14 heads no file under cad/ or fab/ names the Kentek", "Kentek's product page (read through the lab's browser rig): the body is 137.9 x 69.8 x 69.8 mm, 'No Stand', with four 4-40 holes on its front face and a stand sold separately; the page gives no mounting thread. The Dec 19 review says the same and set dates that have no work behind them yet (shop/rubber-duck-dec18.md lines 1164, 1266 and 1299: 'stand and holder not drawn', 'drawn by Jan 6, made by Jan 11')",
     "draw the Kentek's stand and the lens holder (the holder sets the lens within about 0.5 mm of the beam: checks/dump_small_circle.py), or buy Kentek's stand and make only the holder; drop MK-31's EKSMA version and screw row B0330 when PR 517 merges", "a CAD run on PR 294, after Sterling says which of the two", "drawn by Jan 6 and made by Jan 11, for the power check about Jan 13"),
    ("C-33", "part", "Beam tube MK-10a: the stock its lathe programs are written for",
     "PR 504 cf54bf0 shop/programs/st25y/O21011_MK-10a_OP1.nc and O21012 (7e6c9989, Dec 17); PR 294 499a3a4 fab/parts.py (fbc41e0a)", "6061 round tube 3-3/4 x 0.125 in. wall (95.25 OD), held in soft jaws bored 95.25; the first move is a rapid to X97.25 Z1.0",
     "PR 517 4395741 fab/parts.py line 1867 (31896bd4, Dec 18); PR 294 shop/out/jan4.csv row B0564 (a308c8c4) and bom-full/order-rows.csv line 467 (8bca4e2b)", "'neither Speedy nor McMaster stocks a 3-3/4 x 1/8 in. 6061 tube': a 4 x 1/4 in. wall tube (101.6 OD, the same 88.9 bore), 'the OD turned to 95.25'. That is the tube the Jan 4 list buys",
     "the 4 in. tube", "it is the one that can be bought, and the list already has it",
     "later (for the shop audit)", "simulated: checks/pieces_by_head.json (PR 517's MK-10a has the same finished size and another stock); measured on the files: the program's header and first moves", "calculated: on a 101.6 mm tube standing 2.0 mm proud of the finished end, a rapid to X97.25 Z1.0 puts the insert 1.0 mm into the sawn face, 2.2 mm inside the OD; and the jaws as bored cannot hold it. PR 504 has no program that turns the OD. Regenerating is not enough: shop/programs/st25y.py mk10() (line 625) sets the approach and the jaws from a fixed 3.75 in. outside and takes only the header's stock text from fab/parts.py, so on the merged source it would print the 4 in. tube above moves written for the 3-3/4 in. one",
     "add an OD-turning step and its holding to mk10() in st25y.py, then regenerate MK-10a's two programs on the merged source; the same check for MK-15c, whose bar PR 517 also changed", "PR 504's next pass", "before MK-10a is cut (about Jan 7)"),
    ("C-34", "dimension", "The files a cutter can be sent, against the drawing source",
     "PR 294 499a3a4 fab/out/xometry/step/MK-09d.step (4a08a56f, Dec 11): the only committed file of MK-09d, which shop/out/jan4.csv row B0028 buys cut outside", "12.0 x 72.0 x 359.2 mm, 301.6 cm3",
     "PR 294 fab/parts.py (fbc41e0a, Dec 15); PR 504 cf54bf0 fab/parts.py (7cc6aa68), shop/programs/README.md row 2.0060", "12.0 x 95.0 x 359.2 mm: 400.7 cm3 on PR 294, 359.4 cm3 on PR 504, which adds the slot over the scan head's POWER IN plug and a notch",
     "PR 504's source", "the committed STEP files are records of what went up for quotes (analysis/outsourcing/xometry/fast_track_manifest.py lines 21-23), not release files, and no file says which one a cutter is sent",
     "later (for the shop audit)", "measured: checks/committed_geometry.py imports all 67 committed STEP files and compares each with the piece built from source on four heads. Of the 28 cut-outside rows on the Jan 4 list: 8 have a current/ STEP that matches the source, 13 only an older STEP that matches, 6 only a flat pattern (DXF), and MK-09d only an older STEP that differs. checks/flat_patterns.py compares the flat patterns and the committed piece table (fab/out/pieces.json) the same way: on PRs 294, 504 and 517 all nine flat patterns and every row of the table match their own source; on PR 511 the hopper walls' two flat patterns and rows do not (C-10)", "five more pieces on that list have two committed STEP files with different geometry (MK-02d, MK-02e, MK-08c, MK-08d, MK-28d: the older copy is stale); current/MK-02j.step is the height PR 504 rejected (26.7 against 10.9 mm); and against the scratch merge of all 13 branches, PR 294's committed piece table is out of date in nine pieces (the nine the three branches changed)",
     "export the cut files from the merged source the day they are ordered (fast_track_manifest.py --export) and check MK-09d's width and slot on the cutter's preview", "whoever places the cut-outside rows; PR 504's next pass", "Jan 4-7"),
    ("C-35", "setpoint", "The air vent before the lid opens, with the percent-oxygen transmitter deferred",
     "PR 562 85ab455 control/ftctl/config.py timed_vent_s() lines 103-107, vent_margin 1.5, vent_flow_Lpm 10.0 'estimate' (fbe84319); supervisor.py lines 994-1000", "a timed vent of 28 min (1.5 x the slow-mixing time for 23.5 L at 10 L/min of air), then SAFE TO OPEN",
     "PR 505 59cf1d8 procedures/06a-operating-sop.md section 7 step 3 (9fe69080) and questions-ehs-lso.md EHS-O4", "by hand: 'at least the 19 min of the model ... which assumes a 10 L/min air flow through the inlet filter ... set the vent's flowmeter to at least that'; how long 'is for EHS to set'",
     "neither", "the time is EHS's to set, and it means nothing until something moves and meters the air: PR 506 2837a3a wiring/GAS.md line 32 (beb60dba) and control/io-list.csv row G-03 (8363c172) give the vent a normally closed solenoid on a tee after the argon flowmeter and nothing else",
     "later (for the gas and safety audits; it bears on C-26's choice)", "measured on the files: no fan, pump or air supply, no 'inlet filter' and no flowmeter on the vent is on parts.csv, bought.csv, the Jan 4 list or PR 506's rows (only the unchosen loop option has a vent flowmeter); the exhaust leaves through a check valve (GAS.md lines 100-102), which stays shut with nothing pushing", "calculated: 18.8 min and 28.2 min reproduce from the two formulas; argon against air over the box's 0.2 m height is 0.9 Pa, against a check valve that cracks at 2 mbar or more. With the transmitter fitted the supervisor would wait and then stop on O2_TIMEOUT; with the timer it reports SAFE TO OPEN whatever the box holds",
     "say what moves the air (a small pump or filtered shop air into the purge line), meter it, and put it on the Jan 4 list; or buy the transmitter (C-26). Until then the hand procedure's portable oxygen meter at the lid is the only check", "PR 506's next pass; Sterling, with EHS's answer to EHS-O4", "before the first build under argon"),
    ("C-36", "setpoint", "The trace oxygen analyzer's signal: one fixed scale in the software and wiring, three ranges in the gas monitoring plan",
     "PR 510 bda5bdc control/ftctl/hw/pinode.py MA_CHANNELS 'o2_ppm': (0, 0.0, 10_000.0) (7518021e); control/ftctl/config.py analyzer_range_ppm = 10_000.0 on every control branch (line 36 on PR 294, 6c6b16b5); control/io-list.csv G-05 (12c76891); PR 506 2837a3a wiring/out/core-maps.csv cable ao3000 (4fd23d68)",
     "the analyzer's 4-20 mA is read on one fixed scale, 0 to 10,000 ppm; the cable carries the supply, the current loop and one alarm contact, with cores 7 to 11 spare and no range signal",
     "PR 517 4395741 gas-monitoring/README.md lines 376-380 (82b4d09a)",
     "'it is a three-range unit, most likely the 0-100/1,000/10,000 ppm \"Y\" range (estimate: the listing doesn't give its model code). Builds run on its 0-1,000 ppm range'; the 500 ppm span gas is chosen for that range",
     "neither until the range code on the unit's label is read: the io-list's 10,000 ppm is the series' widest range from the data sheet, not this unit's",
     "the maker's manual (Rev 4.0619, sections 5.2.6 and 5.2.6.1) says a three-range unit changes range by itself (factory default 'Auto'), that its 4-20 mA is full scale on whichever range is in use, and that 'Without use of the TTL signals, the interface device cannot distinguish which range is in use'. Read on the fixed scale, the supervisor's figure is right on the top range and 10 or 100 times high below it",
     "later (for the gas audit; the error is always on the high side, and the cure is a front-panel setting once it is known)",
     "data sheet: the maker's manual, read directly (sha256 81be100d...9940de43, from the address PR 517 cites); measured on the files of four branches; simulated: checks/analyzer_autorange.py steps a three-range unit down through a purge, and the supervisor would let a layer start only under a true 10 ppm (or in a sliver just before each step down), reading 5,000 ppm at a true 500",
     "the manual's own example (12 mA at 25, 250 or 2,500 ppm on a 0-50/500/5,000 unit) is the same statement in the maker's words; and the assumptions audit's row GAS-24 (Dec 17) already says the listed unit's range is unknown and that the 10,000 ppm range is good to +-100 ppm, without the range signal",
     "at the unboxing read the model's range code. If it has three ranges, take it off Auto (hold Alarm 1 and Alarm 3 until the top range shows) before it is wired, write that step into the receiving sheet and FT-0's procedure, and keep analyzer_range_ppm equal to the range that is set. If its top range is under 10,000 ppm, the 1,000 and 1,500 ppm limits and the valve's opening rule need rethinking with C-26. To use the lower ranges later, bring RNG1 to RNG3 back on three of the spare cores and scale by range. Also remove any jumper across terminals 12 and 13 (manual, section 2.2.4)",
     "Sterling or whoever unpacks the analyzer; PR 517's and PR 510's next pass for the text", "at the unboxing; before FT-0's purge (about Jan 12)"),
    ("C-37", "dimension", "Where PR 506 puts the relief's hole in the door",
     "PR 506 2837a3a wiring/GAS.md section 3 'Where' (beb60dba); wiring/make_drawings.py lines 458-468 and wiring/drawings/README.md 'Box door, top face' (4f87e99c)",
     "a 36.5 mm hole 'on the door's top, 50 mm from the back edge and 60 mm from the left (estimate) ... Check it against the CAD before cutting'. The drawing's 'door' is a 406.4 x 304.8 mm rectangle, which is the box body's outline, and it calls its origin 'the door's front-left corner'",
     "PR 294 499a3a4 cad/vendor/enclosure-frame/ef_saginaw.py (85ef3962): open, collar, gasket, gstud_door; and the Wiegmann's maker's STEP",
     "Saginaw: the opening is 241.3 mm wide inside its collar, the door's gasket bead runs from 114.55 to 130.05 mm out from the center line, and the door's ground stud is at (-97.28, -144.15). Wiegmann: opening 234.96 mm wide, bead from 118.81 mm out on the hinge side",
     "neither: the hole has to move toward the middle of the door, on either box",
     "the check GAS.md asks for has been run on no branch. Run here: the hole's edge is 120.65 mm from the center line, which is the Saginaw collar's inner face to the hundredth and 6.1 mm into its gasket bead; the door's ground stud is 5.2 mm from the hole's center, so the hole removes it; the nut cannot seat. On the Wiegmann the hole's edge is 3.2 mm past the opening's lip and 1.8 mm into the bead, and the spigot and nut meet the lip, the bead and a stud on the door",
     "should-fix",
     "simulated: checks/relief_hole_on_door.py builds the hole, the spigot and the nut from PR 506's drawing and intersects them with the repo's own Saginaw model and with the Wiegmann's STEP. Saginaw: 656 mm3 of the gasket and 396 mm3 of the ground stud are inside the hole, and the nut is 1,112 mm3 into the gasket and 33 mm3 into the collar. Wiegmann: the spigot is 210 mm3 into the body's lip and 74 mm3 into the gasket, the nut 232 and 721 mm3. The vent's hole on the same drawing is clear on both boxes",
     "calculated by hand from ef_saginaw.py's numbers, with no solid model: 152.4 - 50 + 18.25 = 120.65 mm, half the 241.3 mm opening; the bead starts at (244.6 - 15.5) / 2 = 114.55 mm. And two boxes, from two makers' files, give the same answer",
     "move the relief toward the door's middle: at least 15 mm on the Saginaw's numbers, so that the nut and a wrench clear the bead; place it on the Wiegmann's door with the other door holes (C-01e, C-20). In make_drawings.py draw the door as the door, with its gasket line, opening and ground stud",
     "PR 506's next pass, with PR 504's", "before any door hole is cut (Jan 4-6)"),
    # Added Dec 29 by the retry run: PR 506's own drawings against PR 294's model (checks/pr506_drawings.py; the first
    # attempt's last helper, checks/pr506_drawings_helper.csv, found them, and each was re-checked here)
    ("C-38", "dimension", "PR 506's beam-tube switch bracket: where it hangs, against the lens collar and the door's swing",
     "PR 506 2837a3a wiring/make_drawings.py lines 356-378 (tube-switch-bracket) and wiring/drawings/README.md",
     "a 140 x 85 mm plate hung under the lens collar at the tube's +y seam, from z 285 down to z 200, switch 2 at z 206.5 to 237.5 and switch 1 at z 246.5 to 277.5; its foot's two M4 holes go 'into a new M4 tap in the lens collar's underside at r 58 (MK-10)'",
     "PR 294 499a3a4 fab/parts.py lines 1918-1950 (MK-10c); cad/ft_model.py lines 195 and 281-302; cad/out/ef-checks.json swing.box_lid",
     "the collar's rim is r 68 about the lens axis, the tube's center 20 mm off it, and its floor is bored r 40.0 about the tube's center, so at the holes' x (+-15 mm) its metal is a band 9.2 mm wide (world y 27.1 to 36.3); the door turns about y 188.0, z 154.6 and the bed swap opens it to 21 deg",
     "PR 294's collar and door; the bracket has to be redrawn",
     "r 58 about the tube's axis (the drawing's own frame) puts the taps 9.5 mm outside the collar's rim, in air; r 58 about the collar's own center puts them 1.0 mm inside the floor's beam bore. Wherever the plate hangs (y 52 to 72), the opening door's window flange meets switch 2 at 8.3 to 9.5 deg and the plate at 8.6 to 16.3 deg, on the Saginaw's hinge and on the Wiegmann's: the door stops at less than half the 21 deg the bed swap needs (front edge up about 45 mm, not 103)",
     "later (on paper now, about a day, before the bracket is cut; found at the first bed swap it is a redesign then)",
     "calculated: checks/pr506_drawings.py, plane geometry in the x = 0 section from the model's own numbers. As a check on the method, with no bracket the same code has the door meet the collar at 25.4 deg on the Saginaw, where the model's own swing check finds 25 deg free and 26 blocked",
     "the first attempt's last helper swept the door's solids about the hinge with cadquery (first contact 7 to 18 deg; 8 to 10 deg with the switches on the tube side) and tested the four tap points against MK-10c's solid: none in the metal",
     "put both switches side by side above about z 245 (at 21 deg the door's window stack reaches z 226 to 245 over y 30 to 80; switch 1's height clears only just, at 20.4 to 23 deg), stop the plate above that, and put the two M4 taps in the collar's 9 mm band (world y about 31.7 at x +-15) or clamp the bracket round the collar; then rerun ft_checks' door_swing with the bracket in the model. MK-10c's feature A (2 x M3 for the old single switch on +x, cut by PR 504's program) goes or is reused",
     "PR 506's next pass, with PR 504's for MK-10c's program", "before the bracket is cut or MK-10c is machined (Jan 4-6)"),
    ("C-39", "dimension", "PR 506's two window-ring temperature switches: their taps are under the window flange",
     "PR 506 2837a3a wiring/make_drawings.py lines 408-417 (ts-window-ring)",
     "two M3 taps at r 54 in the window ring's top face, at 210 and 330 deg; 'the switches lie flat on the ring's annulus outside the retaining flange'",
     "PR 294 499a3a4 cad/ft_model.py lines 283 and 1522 (ring_or 60; the flange is cut as a cylinder of the same radius); budget-35k/bought.csv row 13 (MK-02a and MK-02b at the vendor since Dec 18)",
     "ring D120 and flange D120: there is no annulus outside the flange, and both taps are under it",
     "PR 294's ring and flange (being made outside, without the taps)",
     "the two switches have nowhere to sit as drawn. Moved onto the flange's top at the same places, each would stand 4.8 mm outside the half-shells' D95, on the side each half slides off",
     "later (about a day: another seat for the two switches)",
     "calculated: checks/pr506_drawings.py; read on the files",
     "the first attempt's helper tested both points against the ring's and the flange's solids: ring metal below, flange metal above",
     "choose a seat clear of the half-shells' slide-off path and the door's gasket (a saddle on the door beside the ring, or on the flange's rim) and add its holes to the drawing; drill them when the ring and flange come back",
     "PR 506's next pass", "before the window stack is assembled (about Jan 11)"),
    ("C-40", "dimension", "PR 506's relief cap: its screw holes are wider than its wall",
     "PR 506 2837a3a wiring/make_drawings.py lines 449-456 (relief-cap)",
     "a cup D56 x 30, 3 mm thick, with three D3.4 holes at r 26, 'M3 clearance to the body's taps'",
     "PR 506 2837a3a wiring/make_drawings.py lines 421-433 (relief-body)",
     "the body's three M3 taps are on a D52 circle, under the cup's wall (r 25 to 28)",
     "neither: the cap needs a flange or tabs for its screws",
     "a D3.4 hole at r 26 spans r 24.3 to 27.7, wider than the 3 mm wall, and the drawing gives the cup no flange; the 3 mm lift stop does not follow from the dimensions given either (the helper: 11.5 mm from the disc's top to the cap's underside)",
     "later",
     "calculated: checks/pr506_drawings.py",
     "the first attempt's helper found the same from the drawing's dimensions",
     "give the cup a flange (about D66) with the three holes on D52, and state the lift stop's height; do it with C-37's move",
     "PR 506's next pass", "before the relief is made"),
    ("C-41", "dimension", "PR 506's protective-earth stud on the cabinet's back panel",
     "PR 506 2837a3a wiring/out/holes-back-panel.csv line 44 (E1)",
     "E1, an M5 tap for the PE stud at (20.0, 20.0) from the panel's lower-left corner, 'clear of rail D's left end and the duct'",
     "PR 294 499a3a4 desktop-lpbf/cad/vendor/electronics/catalog.py lines 33-36 and enclosures.py line 76",
     "the panel hangs on four 3/8-16 collar studs 21.46 mm from both edges at each corner, through D12.7 holes, under D18.9 flange nuts",
     "the cabinet's studs (the maker's model)",
     "E1's 4.2 mm drill is 2.06 mm from a stud's center, wholly inside the panel's own stud hole and under its nut: the earth stud cannot be made where drawn",
     "later (move it before the panel is drilled)",
     "calculated: checks/pr506_drawings.py",
     "the first attempt's helper read the same numbers; all four studs are 21.46 mm from both edges, so reading the corner mirrored gives the same answer",
     "move E1 at least 15 mm in from the corner, clear of the nut and of rail D, in holes-back-panel.csv",
     "PR 506's next pass", "before the back panel is drilled"),
    ("C-42", "part", "The stack-light plate: two hole sets",
     "PR 294 499a3a4 shop/out/jan4.csv line 213 (B0429, SendCutSend)",
     "85 x 50 x 3 mm 6061: three D4 stud holes, a D12 cable hole and a D6.6 hole for the screw into the post",
     "PR 506 2837a3a wiring/make_drawings.py lines 304-318 (stack-light-plate)",
     "a D13 hole for an M12 x 20 into the 45-4545's 10.00 mm core, tapped M12; a D6 pressed dowel; three D3.4 stud holes on D30; a D13 cable hole (PATLITE's wire hole is D12.5)",
     "PR 506's plate (it follows the post's core and PATLITE's hole); PR 506 does not change B0429",
     "cut from the list's file, the plate's M6 has nothing to thread into in a 10 mm bore and its cable hole is 0.5 mm under PATLITE's own; the back-right post's M12 tap is on no other branch (the list taps only the front posts)",
     "later (a $15 part; the file before the Jan 4 order)",
     "read on the files of both branches",
     "the first attempt's helper read the same two hole sets",
     "replace B0429's file with PR 506's plate and add the back-right post's M12 tap to the frame's cut list",
     "whoever regenerates the Jan 4 list (with L07)", "Jan 4"),
    ("C-43", "part", "The UPS's second cord: each PR leaves its gland to the other",
     "PR 500 7fdcf98 install/ups.md lines 153-155 and 264-265",
     "'A second gland for the new cord is needed in the cabinet's bottom ... The second cord, its gland and X0 aren't drawn. That belongs to the wiring run (issue 488, PR 506)'",
     "PR 506 2837a3a wiring/out/holes-cabinet-body.csv; wiring/cores.py lines 334-335",
     "all 11 of the model's glands assigned and one new hole for the camera; the UPS appears only as a relay input (U12 in 8, ON_BATTERY), with 'the cooling run's and the UPS's wires' left to others",
     "neither",
     "if the UPS is kept, a gland hole and X0 go into a wired cabinet later",
     "later (before the cabinet's holes are cut)",
     "read on the files; the absence on PR 506 checked by a search of wiring/",
     "the first attempt's helper found the same",
     "add a twelfth gland and X0 to PR 506's hole list and wire list, or say in PR 500 that the cord takes a spare",
     "PR 506's next pass", "before the cabinet's holes are cut"),
    ("C-44", "dimension", "The camera's new M32 gland hole in the cabinet's bottom lands over the cabinet table's right rail",
     "PR 506 2837a3a wiring/make_wiring.py lines 599-615 (NEW_GLANDS) and wiring/out/holes-cabinet-body.csv row 'camera'",
     "an M32 hole, D32.5, 575 mm from the hinge-side wall and 100 mm from the back, with the basis 'clear of the door's return and the stand'",
     "PR 294 499a3a4 cad/ft_electrical.py lines 83-85 and 97 (35e3aa18, Dec 12; the same on PR 506): the cabinet at x 437 (its back), y -180 (its hinge side), z 140 (its bottom); the table of #408",
     "the table's right side rail, a 30 mm T-slot bar, runs front to back under the cabinet at y 400-430 (u 580-610), x 432-600 (w -5 to 163), its top at z 110, 30 mm under the cabinet's bottom. The hole's center is at u 575, w 100, so 11.25 mm of the D32.5 hole is over the rail",
     "the model's table (built for #408 and checked for sway there)",
     "an M32 gland's body and dome hang about 35 to 45 mm under the wall (none is chosen), so it cannot be fitted over a rail 30 mm down, and the HDMI cable has no room to bend. The camera is deferred, so nothing needs the hole yet. The helper's fix (25 mm toward the hinge side) puts the gland's nut on the stack light's M16 at u 525, w 100",
     "later (the camera is deferred; move the hole before the bottom is drilled)",
     "calculated from the two files' coordinates (the cabinet's width runs along world +y from its hinge side at y -180; its right side is +y)",
     "the first attempt's helper found 11 mm from the same files with its own code (checks/pr506_drawings_helper.csv, row 8); the retry run recomputed it from PR 294's and PR 506's constants",
     "move the camera's gland where no rail runs and no nut meets another: for example u about 400, w 100 (clear of both rails, 55 mm from the nearest gland), or the right side above its top row; correct the basis note. Or leave the hole uncut while the camera is deferred",
     "PR 506's next pass", "before the cabinet's bottom is drilled"),
    ("C-45", "dimension", "The scan-head frame's cut lengths: the parts list's text against the model-generated BOM",
     "PR 294 499a3a4 parts.csv E4 (252ca988, Dec 17; the same on all fourteen heads), copied into shop/out/order-now.csv and budget-35k/out/order-now-cap.csv; cad/vendor/enclosure-frame/FIDELITY.md line 138 (c19d190c)",
     "'30-3030 5.34 m in 16 pieces ... 45-4545 2.64 m in 4 posts (2 x 760, 2 x 561 mm) ... our two 3/8 in. L feet'; FIDELITY.md: front posts 760, back 561, 'side diagonals 576 mm at 60.4 deg'",
     "PR 294 499a3a4 bom-full/lines/frame.csv lines 4 and 8 (77009bd0, Dec 17), counted from the model (cad/ft_model.py lines 984-986: the front posts stand on #409's 5/8 in. foot plates)",
     "front posts 2 x 753.2 ('on B2's foot plates') and back 2 x 561.0 = 2,628.4 mm, the Jan 4 list's 2,629 (B0023); the 16 pieces of 30-3030 total 5,286.9 mm, the side diagonals 389.6 and 439.8. The Jan 4 list's merged 30-3030 row (B0376, 12,520 mm, 30 cuts) names only the cabinet stand's four lengths; the other 26 are in the BOM lines' count notes",
     "the BOM lines (generated from the model after #409)",
     "the 760, the 576 and the 3/8 in. L feet are #350's, before #409 stood the front posts on B2's 5/8 in. foot plates (parts.csv B2) and before the braced gantry; a front post cut to 760 is 6.8 mm long, which a saw fixes, but an order placed from the parts list's text has no lengths for the other pieces",
     "later (take the 80/20 cut list from the BOM lines after the feet decision, C-01c)",
     "read on the files",
     "the arithmetic: 2 x 753.2 + 2 x 561.0 = 2,628.4, the quantity the list orders, against 2,642 for 760 and 561; the 30 cuts of B0377 are the BOM lines' 16 + 6 + 4 + 4 pieces; the retry run's own geometry of the cabinet table gives the BOM's 369.9, 688, 197.1, 168.5 and 61.6",
     "send 80/20 the per-piece lengths from bom-full/lines/frame.csv and electrical.csv (with C-01c's eight changes if the feet stay) and correct parts.csv E4 and FIDELITY.md",
     "whoever places the 80/20 order (with C-01c)", "Jan 4"),
]


# Ratings the parent changed after reading a slice, with the reason (shown in the row's rating).
OVERRIDE = {
    "E-06": "later (suspected; the slice said should-fix: the as-bought piston needs only a 24 V feed for two switches, a day's work at most)",
    # After the comparison with the Dec 18-19 review: these three are already right in shop/jan4-changes/power.csv,
    # which the Jan 4 list is built from. Only bom-full's order rows and PR 506's cable table are stale.
    "E-03a": "later (was should-fix: the Jan 4 list's change file already buys the right cable; PR 506's cable table still says 16 AWG)",
    "E-03b": "later (was should-fix: the Jan 4 list's change file already names the genders; bom-full's rows are stale)",
    "E-03c": "later (was should-fix: the Jan 4 list's change file already drops the RTC4 cable; bom-full's row is stale)",
}


# Second checks the parent ran on a slice's row; appended to that row's second_check.
SECOND = {
    "L08": "Mouser's API, read 2026-12-28 23:40 UTC (checks/vendor-stock-2026-12-28.csv): the list's key switch HW1K-2PB11 has 0 in stock and its 4-hole box FB3W-413Z 0 in stock with 189 days' lead; PR 506's key switch XB5AG21 has 27 in stock, its 5-hole box FB3W-512Z 0; both door switches are in stock",
    "E-04": "Mean Well's HDR-150 spec sheet read directly by the parent and again by a second helper: the 15 V model adjusts 13.5-18 V and its over-voltage protection acts at 18.8-22.5 V",
    "L03": "Mouser's API, 2026-12-28: HDR-150-15, 38 in stock",
    "E-12": "Added Dec 29 (the parent's own read): IPG's YLR-series user guide, the only public IPG document found, describes a 24-pin interface (15 mentions) and never an EOS model, a BNC or a 15-pin connector (no mention of any), so the cabinet's cable map cannot be checked against a document and has to wait for the unit's own rear panel",
    "E-01": "IPG's YLR user guide, read by a helper on Dec 29: the interlock channels' response is 'Typical Response Time < 500 ms', a typical figure and not a maximum, so the sheet should give 515 ms as a figure to be timed on this laser",
}


# Corrections to the two slices' rows after the at-source recheck of Dec 29 (reviews/recheck-at-source.csv): each is
# (id, field, text as the slice wrote it, corrected text). The slices' own files keep what was first written.
PATCH = [
    # retry run, Dec 29: the head's eBay window counts from the estimated delivery date (C-16)
    ("L03", "second_check", "The scan head's 30-day return window (delivery Dec 28) needs these supplies for its incoming test",
     "The scan head's return window (about Jan 23 by eBay's rule for late packages, C-16) needs these supplies for its incoming test"),
    ("L01", "place_b", "(PR 294 499a3a4; a308c8c4, Dec 19); cooling/series.md header (1cef963d, Dec 19)",
     "(PR 294 499a3a4; cooling.csv af4cc85c and jan4.csv a308c8c4, Dec 19); cooling/series.md header (57e3c952, Dec 19)"),
    ("L02", "current", "Round 6 on PR 653, not ordered; the earlier order's cancellation was requested Dec 26",
     "Round 6 on PR 653, not ordered. On the earlier order two statements differ: Sterling's facts say JLCPCB was asked on Dec 26 to cancel it; "
     "bought.csv, budget-35k/README.md and shop/order-now.md on PR 294 say 'cancelled and refunded Dec 21'. Either way no board is on order"),
    ("L02", "fix", "set bought.csv A30 to 'not ordered (rev A canceled)'",
     "set bought.csv A30 to 'not ordered (rev A canceled)' with the date the refund was confirmed"),
    ("L03", "place_b", "(PR 294 499a3a4; a308c8c4)", "(PR 294 499a3a4; jan4.csv a308c8c4, power.csv eb680683)"),
    ("L03", "current", "the only other 15 V model named is the LRS-100-15 it was chosen over (parts.csv L6)",
     "under fast-track/ the only other 15 V model named is the LRS-100-15 it was chosen over (parts.csv L6; an option study under pareto/controls/ also names the HRP-150-15)"),
    ("L04", "place_a", "(PR 294 499a3a4; a308c8c4)", "(PR 294 499a3a4; jan4.csv a308c8c4, power.csv eb680683)"),
    ("L03", "current", "named in 64 to 91 files on each of the fourteen heads", "named in 64 to 95 files on each of the fourteen heads"),
    ("L05", "why", "The Saginaw part number is in 115 files on PR 294 (24 under cad/, 18 under bom-full/, 8 under shop/); Wiegmann is named in 2, as an untried candidate of another model (N412161208SSC)",
     "Under fast-track/ the Saginaw part number is in 116 files on PR 294 (24 under cad/, 18 under bom-full/, 8 under shop/) and Wiegmann is named in 2, as an untried candidate of another model (N412161208SSC). "
     "Outside it, the Dec 12 chamber and safety studies (desktop-lpbf/pareto/) name SSN4161208 in 16 files on every head and fit-check its maker's STEP (C-01a). Corrected Dec 29: the counts were first given without that scope"),
    ("L05", "second_check", "none names SSN4161208; Wiegmann is named in 2 files on PRs 294, 649 and 653 and in none on the others)",
     "none names SSN4161208 under fast-track/; Wiegmann is named there in 2 files on PRs 294, 649 and 653 and in none on the others)"),
    ("L05", "second_check", "An estimate, not a maker's figure",
     "An estimate, not a maker's figure; the maker's STEP agrees, with 1.88 mm walls (checks/wiegmann_step.json)"),
    ("L06", "place_a", "(PR 294 499a3a4; last written a308c8c4, Dec 19 06:13 UTC)",
     "(PR 294 499a3a4; jan4.csv last written a308c8c4, Dec 19 06:13 UTC; the summary and totals eb680683, 05:07; the document ef2f4339, 06:18)"),
    ("L07", "value_b", "517's gas monitoring 5 (about $1,000)",
     "517's powder lines 5 (the build powder, its hazmat freight, a bar, cans and isopropyl alcohol; about $1,000)"),
    ("L07", "value_b", "506's wiring 23 (about $1,000)",
     "506's wiring 23 (about $1,000; one of them, a third D4DS-K1 key, is one more of a part the list already carries)"),
    ("E-04", "why", "16.5 V is the head limit, not a target; no step list has the check",
     "16.5 V is the head limit, not a target. The check is in the every-step video storyboard on every head (video/every-step/ch4/STORYBOARD.md lines 24-25 and 106, 6b365f70: "
     "'set each supply to about 15.3 volts', every pin metered with the head unplugged) and in none of the five step lists a builder works from. Corrected Dec 29: this row first said nothing sets or checks it"),
    ("E-04", "fix", "add one line to the head power-up list", "copy the storyboard's two steps into the head power-up list and the bring-up list"),
    ("E-14b", "value_a", "17.4 A, the CW-6000DN alone (87 % of 20 A); no row for the booster",
     "17.4 A, the CW-6000DN alone (87 % of 20 A); no row for the booster on circuit C. Row F of the same file has the loop pump's 5.0 A on 'a 120 V receptacle with 5 A to spare, not B', "
     "and the change list's A37 line allows either (corrected Dec 29: this row first said the budget has no row for the booster)"),
    # Corrected Dec 29 by the retry run: eBay counts a late package's 30 days from its estimated delivery date
    ("C-16", "why", "the laser's guarantee and the head's returns close about Jan 27",
     "the laser's guarantee (OCO's own terms, 30 days from delivery) closes about Jan 27. The eBay buys came late, and "
     "eBay counts a late package's 30 days from its estimated delivery date: by bought.csv's own estimates the head's "
     "window closes about Jan 23, the trace analyzer's and the lens's about Jan 22 and the stage's about Jan 23 "
     "(bought.csv row M1d still says Jan 29, from the Dec 29-30 estimate eBay replaced with Dec 24). Corrected Dec 29 "
     "by the retry run: this row first said the head's window closes about Jan 27 too"),
    ("C-16", "second_check", "PR 505 procedures/01-receiving.md lists the guarantee question as open",
     "PR 505 procedures/01-receiving.md lists the guarantee question as open. For the eBay windows: eBay's Money Back "
     "Guarantee policy (read Dec 29), whose table gives 'When tracking shows the item was delivered/collected after the "
     "estimated delivery date' -> 'Estimated delivery date'; and PR 563 (de42c333, Dec 18) shop/returns.md item 6, "
     "'eBay counts from the estimated delivery date when a package comes late'; and PR 620 (05e4f50d, Dec 22) "
     "video/every-step/ch6/STORYBOARD.md line 25, which gives the head's eBay window as 'January 21-25'"),
    ("C-16", "fix", "one schedule; test the laser and head on the bench inside their windows",
     "one schedule; today, read the date each eBay order page gives for its return window; test the head, the "
     "analyzer and the stage on the bench by about Jan 20 and the laser by about Jan 25, apart from the machine's build"),
    ("E-14b", "fix", "change circuit C row to the chiller plus the booster; correct 16.3 A to 17.4 A",
     "say in both files whether the booster is on circuit C or on row F's receptacle, and name the relay that switches it; correct 16.3 A to 17.4 A"),
]


# Design-of-record commit ids corrected Dec 29 by the retry run (checks/dor_integrity.py): the ledger slice's rows
# cited a commit that is not the last one to change the file named. topic -> (as written, corrected)
DOR_FIX = {
    "What waits for a later budget": ("c1cb8fcd", "b3a2edb6 (Dec 19; corrected Dec 29, was c1cb8fcd)"),
    "Chiller pick": ("1cef963d and a308c8c4 (Dec 19)",
                     "57e3c952 (the header) and af4cc85c (cooling.csv), both Dec 19; corrected Dec 29, was 1cef963d and a308c8c4"),
    "Cooling loop parts": ("ac926b63, c1cb8fcd", "b56758f4 (parts-loop.csv, Dec 17), c1cb8fcd (adds.csv); corrected Dec 29, was ac926b63, c1cb8fcd"),
}


def norm_rating(r):
    """must-fix / should-fix / later, whatever note follows."""
    for k in ("must-fix", "should-fix", "later"):
        if r.strip().startswith(k):
            return k
    return "later"


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def md_escape(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def main():
    labels = {}
    lab_path = HERE / "earlier-reviews.csv"
    if lab_path.exists():
        for r in read_csv(lab_path):
            labels[r["id"]] = r

    # design of record
    dor = [dict(topic=t, file=f, branch=b, commit=c, note=n, slice="mechanical, optical, gas") for t, f, b, c, n in DOR_C]
    for r in read_csv(HERE / "ledger" / "dor.csv"):
        c = r["commit"]
        if r["topic"] in DOR_FIX:
            assert c == DOR_FIX[r["topic"]][0], (r["topic"], c)
            c = DOR_FIX[r["topic"]][1]
        dor.append(dict(topic=r["topic"], file=r["file"], branch=r["branch"], commit=c, note=r["note"], slice="ledger"))
    for r in read_csv(HERE / "electrical" / "dor.csv"):
        br = f"PR {r['pr']} {r['branch']}" if r.get("pr") else r["branch"]
        dor.append(dict(topic=r["topic"], file=r["file"], branch=br, commit=r["commit"], note=r["note"], slice="electrical"))
    cols = ["slice", "topic", "file", "branch", "commit", "note"]
    with open(HERE / "design-of-record.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(dor)
    with open(HERE / "design-of-record.md", "w") as f:
        f.write("# Design of record, by topic\n\n")
        f.write("Which file on which branch is current for each topic, at the heads audited on 2026-12-28. Written by\n"
                "[`tables.py`](tables.py) from the three slices. A note in capitals marks a record that is itself out of date.\n"
                "Paths are under `desktop-lpbf/fast-track/`.\n\n")
        for sl in ("mechanical, optical, gas", "ledger", "electrical"):
            f.write(f"## {sl.capitalize()}\n\n| Topic | File | Branch | Commit | Note |\n|---|---|---|---|---|\n")
            for r in dor:
                if r["slice"] == sl:
                    f.write("| " + " | ".join(md_escape(r[c]) for c in cols[1:]) + " |\n")
            f.write("\n")

    # contradictions
    con = [dict(zip(HDR, row)) for row in CON_C]
    for sl in ("ledger", "electrical"):
        con += read_csv(HERE / sl / "contradictions.csv")
    done = set()
    for r in con:
        for i, (rid, field, old, new) in enumerate(PATCH):
            if r["id"] == rid:
                assert r[field].count(old) == 1, (rid, field, old[:60])
                r[field] = r[field].replace(old, new)
                done.add(i)
    assert len(done) == len(PATCH), sorted(set(range(len(PATCH))) - done)
    for r in con:
        if r["id"] in OVERRIDE:
            r["rating"] = OVERRIDE[r["id"]]
        if r["id"] in SECOND:
            r["second_check"] = (r.get("second_check", "").rstrip(". ") + ". " if r.get("second_check") else "") + SECOND[r["id"]]
        lab = labels.get(r["id"], {})
        r["earlier_reviews"] = lab.get("label", "")
        r["earlier_where"] = lab.get("where", "")
    cols = HDR + ["earlier_reviews", "earlier_where"]
    with open(HERE / "contradictions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(con)
    order = {"must-fix": 0, "should-fix": 1, "later": 2}
    with open(HERE / "contradictions.md", "w") as f:
        f.write("# Contradictions: every part, dimension, connector, wire, setpoint and price stated two ways\n\n")
        f.write(f"{len(con)} rows, written by [`tables.py`](tables.py); the full fields (how known, second check, fix, who, when) "
                "are in [`contradictions.csv`](contradictions.csv). Ids: C- this report, L- [`ledger/`](ledger/README.md), "
                "E- [`electrical/`](electrical/README.md).\n\n")
        f.write("| Id | Rating | Topic | One place says | Another says | Current, and why |" + (" Earlier reviews |" if labels else "") + "\n")
        f.write("|---|---|---|---|---|---|" + ("---|" if labels else "") + "\n")
        for r in sorted(con, key=lambda r: (order[norm_rating(r["rating"])], r["id"])):
            a = f"{md_escape(r['value_a'])} ({md_escape(r['place_a'])})"
            b = f"{md_escape(r['value_b'])} ({md_escape(r['place_b'])})"
            cur = f"**{md_escape(r['current'])}.** {md_escape(r['why'])}"
            line = f"| {r['id']} | {md_escape(r['rating'])} | {md_escape(r['topic'])} | {a} | {b} | {cur} |"
            if labels:
                line += f" {md_escape(r['earlier_reviews'])} |"
            f.write(line + "\n")
    import collections
    print(len(dor), "design-of-record rows;", len(con), "contradiction rows;",
          dict(collections.Counter(norm_rating(r["rating"]) for r in con)))


if __name__ == "__main__":
    main()
