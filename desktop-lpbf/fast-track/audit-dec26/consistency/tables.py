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
     "Wiegmann SSN4161208 (Sterling, Dec 26; maker's spec sheet and catalog pages E34-E35). No head names it."),
    ("Process box: the geometry the design is drawn around", "cad/vendor/enclosure-frame/ef_saginaw.py", P294, "85ef3962 (Dec 10)",
     "OUT OF DATE: Saginaw SCE-16EL1208SSLP, measured from Saginaw's STEP. Everything taken from it needs the Wiegmann's numbers (C-01)."),
    ("Machine geometry (frame, deck, optics tower, hopper)", "cad/ft_model.py", P294, "755ca3e0 (Dec 17)",
     "Record, except three things it still draws that were not bought: the Saginaw box, the X-VSR20A piston and the EKSMA dump."),
    ("Made parts: drawings and STEP", "fab/parts.py -> fab/drawings/, fab/out/", P294, "fbc41e0a (Dec 15)",
     "Record. Newer for their parts: hopper MK-08 on PR 511 (a60737fe), beam-tube and bar stock on PR 517 (31896bd4)."),
    ("Outsourced machining order: geometry", "fab/out/xometry/step/current/", P294, "0605bf17 (Dec 19)",
     "Record: MK-05's STEP here has the countersinks the drawing shows. The vendor holds an older STEP (C-15)."),
    ("Shop programs (BYU-made parts)", "shop/programs/", "PR 504 claude/ft1-shop-programs-20261217", "cf54bf05 (Dec 18)",
     "Record for the turned and milled parts BYU makes. Its six box programs are for the Saginaw (C-01). Its lathe programs for MK-02a/b, MK-04, MK-05 are for parts the vendor made (C-12)."),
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
     "Record for the dump (Kentek ABD-2CNP, a D6 lens over it). NO RECORD for the check itself: four versions (PR 508 commissioning/README.md 5; PR 505 procedures/06d-alignment.md; this README; PR 556 xy2-100/README.md 5), none of which the board and its firmware allow (C-08)."),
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
     "Record for the geometry and settings, but NOT RUNNABLE on the scan controller as they are: its rules refuse all four (C-21), and about half of their length is inside the process README's 30 mm keep-out (C-22)."),
    ("Keep-out round the lens axis (back reflection)", "process/README.md section 2.2", P294, "bab8a046 (Dec 19)",
     "Record: 30 mm for every line above 50 W until the head is tilted. control/ftctl/config.py r_min_mm = 15.0 on all 14 heads is older and is what the software enforces (C-22)."),
    ("Cover slide coating", "process/out/ft1t3-optics.md against shop/out/jan4.csv row L8b", P294, "5aaa85fe; a308c8c4 (both Dec 19)",
     "NO RECORD: the optics note says V-coated, the order list buys uncoated and says the optics change file left it so (C-23)."),
    ("Deck plate MK-01: holes for the box's panel studs", "cad/ft_model.py lines 1326-1330 against fab/parts.py mk01()", P294, "755ca3e0 (Dec 17); fbc41e0a (Dec 15)",
     "NO RECORD until the Wiegmann's studs are measured: the model has 18 mm holes round 3/8-16 collar studs with clamp cups, the shop file four 5.5 mm holes for #10 studs (C-01b)."),
    ("Where the cooling flow switch goes", "shop/jan4-changes/cooling.csv row A40", P294, "af4cc85c (Dec 19)",
     "Record: on the laser's own line. control/io-list.csv H-03 and PR 506's water cable still put it in the head's return (C-24)."),
]

HDR = ["id", "kind", "topic", "place_a", "value_a", "place_b", "value_b", "current", "why", "rating", "how_known",
       "second_check", "fix", "who", "by_when"]

CON_C = [
    ("C-01a", "part", "Process box model",
     "PR 294 499a3a4 cad/vendor/enclosure-frame/ef_saginaw.py (85ef3962) and 137 files", "Saginaw SCE-16EL1208SSLP",
     "Sterling's facts, Dec 26", "Wiegmann SSN4161208, ordered Dec 23",
     "Wiegmann", "It is the box that will arrive; the Saginaw was backordered and cancellation requested",
     "should-fix", "measured on the files (no head names SSN4161208)", "maker's spec sheet and catalog pages: clamps, hasp, external feet, continuous hinge, collar studs",
     "measure the box on arrival (list in README) and re-derive what was taken from Saginaw's STEP", "Sterling; a follow-up run on PR 294", "before the frame is ordered (Jan 4) and before any box hole is cut"),
    ("C-01b", "dimension", "Deck plate MK-01: the holes for the box's panel studs",
     "PR 294 fab/parts.py (fbc41e0a); posted programs O10101 and O10102 on PR 504 (74ff6706)", "four 5.5 mm holes with 11 mm and 16 mm counterbores for '#10 panel studs' at 184.15 x 285.75 mm",
     "PR 294 cad/ft_model.py lines 1326-1330 (755ca3e0), parts.csv E1 (154942fd), from Saginaw's STEP (ef_saginaw.py, 85ef3962)", "3/8-16 collar studs, collar 15.87 mm across and 12.7 mm tall: the front two cleared 18 mm under two turned clamp cups, the back two cut off flush; no clamp cup in fab/parts.py",
     "neither until the Wiegmann's studs are measured", "For the Saginaw the model is right (it follows the maker's STEP). The Wiegmann's catalog puts its studs on the same pattern (0.88 in. inside the edges of a 13 x 9 in. panel: 285.5 x 183.9 mm) and gives no thread or collar. Corrected Dec 28, 23:54 UTC: this row first said the Wiegmann's studs are wider apart than the plate, a misreading of the drawing",
     "later", "measured on the files; maker's catalog drawing (Section Y-Y, read on an enlarged render)", "the Saginaw's 11.25 x 7.25 in. is a 13 x 9 in. panel less 0.875 in. an edge: the same construction as the Wiegmann drawing's 0.88 TYP",
     "measure the studs' thread, collar and height on arrival; then one version of MK-01's stud holes in fab/parts.py and the model, and the clamp cups as a made part if they stay", "Sterling measures; a follow-up run on PR 294 and PR 504", "before MK-01 is cut"),
    ("C-01c", "dimension", "How the box mounts to the frame",
     "PR 294 cad/ft_model.py rail_dy (755ca3e0); cad/README.md line 337 (c266f224); shop/out/jan4.csv B0042", "screwed through four holes in its back, 10.50 x 14.50 in.; rails 10.50 in. apart",
     "Wiegmann catalog section E", "external feet, holes 9.50 in. apart across and 17.26 in. along; no back holes",
     "Wiegmann (to measure)", "the frame is cut to length by the vendor and is on the Jan 4 list at priority 1",
     "should-fix", "data sheet against the files", "calculated: the feet's holes sit 12.7 mm inside each rail's center line",
     "hold the frame's box-rail lengths and positions until the feet are measured", "Sterling", "Jan 4"),
    ("C-01d", "setpoint", "Door-lift pressure behind the relief window",
     "PR 506 2837a3a wiring/GAS.md section 3 (beb60dba)", "door corners lift at +22 mbar (FEA of the Saginaw door on two quarter-turn latches)",
     "Wiegmann", "clamped door, lift pressure unknown",
     "unknown", "no model of the Wiegmann door exists",
     "later", "measured on the files", "", "pressure-test the closed box with the gauge before setting the relief", "PR 506's next pass", "S1 leak test"),
    ("C-01e", "part", "Box hole programs",
     "PR 504 cf54bf0 shop/programs/box_holes.py, box/O51001-O51006 (6c14cf4a)", "41 holes and two 20.12 mm latch cutouts located from the Saginaw's door return, latches and walls; lid switch on the latch-side wall",
     "Wiegmann", "no latches; clamps and a hasp on that wall; rolled lip",
     "none: to be regenerated", "the programs take their datums from features the Wiegmann lacks",
     "should-fix", "measured on the files", "maker's catalog (clamps, hasp, rolled lip)", "mark the six programs do-not-run; regenerate from the measured box", "PR 504's next pass", "before any box hole is cut (Jan 4-6)"),
    ("C-20", "part", "Which holes go in the box",
     "PR 504 cf54bf0 shop/programs/out/box.md (6c14cf4a)", "41 holes: 15 of them the camera port, two light ports and their screws",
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
     "PR 294 shop/out/jan4.csv B0297/B0298/B0288/B0273 (a308c8c4); parts.csv G3b", "the as-drawn bores are what the list buys: 18.7 and 20.2 mbar by the repo's own model",
     "the list (it is what will arrive)", "parts.csv G3b's note says the bigger-bore parts were dropped Dec 10",
     "should-fix", "calculated: checks/exhaust_pressure.py runs the repo's model with the as-ordered bores", "independent estimate of the same line: 22.8 and 24.4 mbar; both over 18.5. PR 506 wiring/out/gas-calc.md and PR 505 procedures/08a-hepa-change.md say 'no window' and 'don't run' for the line as drawn; no PR's adds.csv has the larger parts",
     "put the bigger-bore exhaust parts on the list, or re-derive the relief for the line as ordered", "PR 506's next pass; Sterling for the order", "before the T3 bed runs; the D40 bed is not affected (8.5-8.8 mbar)"),
    ("C-08a", "procedure", "How full power is put into the dump at S2",
     "PR 508 c7437d4 commissioning/README.md section 5 (898f1489), control/ftctl/commission.py dump_circle_layer() (b87f49fd); PR 505 59cf1d8 procedures/06d-alignment.md A7, A8 (9fe69080)", "scan a D10 mm circle at 1000 mm/s into the dump's mouth (5 s lists on PR 508; one 31 ms loop a gate on PR 505)",
     "PR 294 README.md section 3.2 item 4 (57e3c952); bought.csv L9", "Kentek ABD-2CNP: the beam goes through a D6 mm lens (clear aperture 5.4 mm), 'S2 fires no vectors into the dump'",
     "PR 294 for the dump; none for the pattern", "the Kentek is what was bought; the circle was written for the EKSMA's D66.3 mouth",
     "must-fix", "calculated: checks/dump_circle.py: 73-100 % of the power lands outside the lens's clear aperture, up to 18 kW/cm2", "Kentek's manual and page: beam on the target's center, 150 W/cm2 at most, expand with a negative lens; the README's own rim figures reproduced",
     "one procedure for all: a D0.5 mm circle about the lens's center at 200 mm/s in 8 to 12 segments, five loops a gate (checks/dump_small_circle.py; accepted by PR 556's rules in checks/dump_circle_controller.py, where 100 mm/s is refused)", "PR 508's next pass, with PR 505's", "before the first power check (about Jan 13)"),
    ("C-08b", "setpoint", "Gate length during the power check",
     "PR 508 section 5 and power_ladder(); PR 294 README 3.2; PR 510 bda5bdc control/README.md monthly check (bda5bdc4)", "5 s lists; a parked beam held on; '30 s each'",
     "PR 653 43c39a4 control/scan-controller/design/spec.md P3 (5fa5b235); PR 556 6b4855a control/ftctl/hw/xy2.py default_limits() (6b4855a3)", "the board latches off after a gate-on stretch of about 100 ms (75-134 ms); the firmware refuses more than 67.77 ms on the S2 bed",
     "the board and its firmware", "they are the hardware; PR 505's P-06d rule 13 already gates in 31 ms loops",
     "must-fix", "measured on the files", "PR 505 59cf1d8 procedures/README.md item 21 says the same about PR 508",
     "gate-on stretches of 49 to 65 ms with 0.63 ms between them (the laser is on 99 % of the time); bench-test the board's gate timer on such a train first (the system review's B4)", "PR 508's and PR 510's next pass", "before the first power check"),
    ("C-08e", "setpoint", "Highest power the controller will send",
     "PR 508 commission.py Marks (ladder to 100 %, full_power_min_W 360); PR 294 README 3.2 (50, 100, 200, 400 W); PR 510 control/README.md (350 W monthly); config.py p_max_W 400 on every branch", "400 W",
     "PR 556 6b4855a control/ftctl/hw/xy2.py default_limits() line 523 (6b4855a3)", "300 W ceiling in the firmware's limits block, 'below 400 W until IPG says whether this laser has back-reflection protection'; a power code above it is refused",
     "300 W for builds; the power check needs its own block", "the ceiling protects the laser from the melt pool's return, which a dump does not have",
     "must-fix", "measured on the files", "PR 556 xy2-100/PROTOCOL.md rule 8 (POWER) and README FW-6 state the refusal",
     "a step in the power check: with the SERVICE jumper JP1 fitted, write a limits block with the ceiling the check needs, and set it back to 300 W before any build; name who decides on steps over 300 W before IPG answers", "PR 556's and PR 508's next pass", "before the first power check"),
    ("C-08f", "procedure", "Parked or moving beam on the dump",
     "PR 294 README.md section 3.2 item 4 (57e3c952); PR 556 control/xy2-100/README.md section 5 (head parked, a function generator on the gate)", "park the beam on the lens",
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
     "30 mm until a tilt is fitted", "the process README's rule is the later one (Dec 19) and was written for this reason; no tilt mount is on any list or drawing",
     "must-fix", "measured on the files; calculated: 56 %, 48 %, 45 % and 21 % of the lit length of the four committed programs is nearer than 30 mm. The return power is the repo's model, not re-derived", "the Dec 19 review wrote the 30 mm rule and asked for the tilt as a planned part (shop/rubber-duck-dec18.md section 2, What to do 6); unchanged since",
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
     "later", "measured on the files", "", "merge PR 511 before the list is regenerated", "whoever merges", "Jan 3"),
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
    "E-04": "Mean Well's HDR-150 spec sheet read directly by the parent: the 15 V model adjusts 13.5-18 V and its over-voltage protection acts at 18.8-22.5 V",
    "L03": "Mouser's API, 2026-12-28: HDR-150-15, 38 in stock",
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
        dor.append(dict(topic=r["topic"], file=r["file"], branch=r["branch"], commit=r["commit"], note=r["note"], slice="ledger"))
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
