# Working notes (cold pass), consistency audit

Written as found, before any earlier review was opened. Times UTC, 2026-12-28.

## Heads
All 13 listed heads match the request. PR 653 head 43c39a4. PR 294's base is `claude/issue-260-20261113-2332`, not `main`.

## C-01 The box on order is not the box the design was drawn around
- Repo: zero mentions of SSN4161208 on any of the 14 heads. PR 294 mentions Wiegmann twice, as a fallback
  candidate with a different part number (N412161208SSC): shop/jan4-changes/power.csv row "1 alt", shop/out/jan4.csv row C3.
- Repo box: Saginaw SCE-16EL1208SSLP, named in 137 files on PR 294 (234 hits). The CAD is measured from Saginaw's STEP
  (cad/vendor/enclosure-frame/ef_saginaw.py, dict S): t 1.905; opening = formed trough collar 9.50 x 13.50 in. inside;
  door = formed pan, 21 mm returns, inner face 226.5 mm above the inside floor, 27.1 mm proud of the flange; one
  SCE-DLSBB quarter-turn latch 57.2 mm in from the latch edge (design buys a second and moves both to the door's front
  corners); two concealed hinges SCE-3918SS at +-120.65; four back mounting holes 10.50 x 14.50 in., 0.4375 in.;
  panel studs at 184.15 x 285.75 mm (7.25 x 11.25 in.).
- Wiegmann, maker's documents: spec sheet https://hubbellcdn.com/specsheet/SSN4161208.pdf (SSN4 series, "N4X Single
  Door Wall-Mount Clamp 16X12X8 304 Stainless Steel", latches type: clamps, 24 lb) and catalog section E, pages E34-E35
  https://hubbellcdn.com/ohwassets/HCI/Wiegmann/catalog-pages/SectionE_Rev1.pdf : rolled lip around three sides of the
  door and all sides of the opening; door clamps; hasp and staple; poured-in-place gasket; collar studs for a 13 x 9 in.
  panel (NP1612) drawn 0.88 in. from the walls [corrected below: from the panel's edges]; EXTERNAL mounting feet, 0.44 in. holes, 0.63 in. beyond each end,
  F = 1-1/4 in. from each side when W is 12 in. or less; continuous hinge. No gauge in either document; a distributor
  page (mrosupply) says 14 ga.
- Consequences found on the files:
  1. PR 504 shop/programs/box_holes.py + box/O51001..O51006 (41 holes): docstring says the box "is Saginaw's
     SCE-16EL1208SSLP, bought". O51001 (door, 16 holes) sets G54 on "the outside of the return" of the Saginaw door pan
     and cuts two 20.12 mm square cutouts for moved SCE-DLSBB latches the Wiegmann does not have. O51003 puts the lid
     switch D4NS-2CF on the front (latch-side) wall at model x 132.0, where the Wiegmann has clamps and a hasp.
  2. fab/parts.py MK-01 deck plate (306 x 245) sits on "the box's four #10 panel studs" at Saginaw's 184.15 x 285.75.
     Wiegmann studs are 0.88 in. from the walls: about 10.1 x 14.1 in. (256 x 358 mm): wider than the deck.
     CORRECTED Dec 28, 23:54 UTC: wrong. On an enlarged render of the catalog's Section Y-Y the two "0.88 TYP"
     dimensions run from the optional panel's edge to the stud's center line. With the 13 x 9 in. panel (NP1612)
     the studs are 11.24 x 7.24 in. apart (285.5 x 183.9 mm), the Saginaw's pattern to 0.3 mm. What I found while
     re-checking: fab/parts.py (fbc41e0a) drills four 5.5 mm holes for "#10 panel studs" (the estimate in
     cad/ft_vendor.py: stud=(4.8, 12.7)), and PR 504 has posted programs from it (O10101, O10102, 74ff6706); the
     model (cad/ft_model.py lines 1326-1330 and 1441-1454, 755ca3e0) and parts.csv E1 follow Saginaw's STEP
     (ef_saginaw.py, 85ef3962): 3/8-16 collar studs, collar 15.87 mm, 12.7 mm tall, front two cleared 18 mm under
     two turned clamp cups, back two cut off flush. fab/parts.py has no clamp cup. The Wiegmann's thread and
     collar are not in its catalog.
  3. cad/ft_model.py rail_dy = 5.25 in.: frame rails under the box's back mounting holes 10.50 in. apart. The Wiegmann
     has no back holes; feet holes are 9.50 in. apart across and 17.26 in. along. The 80/20 frame is not bought.
  4. wiring/GAS.md (PR 506) sets the box relief window 18.5-20 mbar from "the door's corners lift at +22" which is the
     FEA of the Saginaw door on two quarter-turn latches (analysis/out/fea/struct.md).
  5. The 80/20 frame is on the Jan 4 list at priority 1 with one working day of slack (rows B0023, B0376 and their
     cut charges), cut to length by 80/20. cad/README.md line 337: "the box is screwed to its support rails through
     its back's four mounting holes"; row B0042 buys M6 bonded sealing washers for those screws. The Wiegmann's feet
     put its holes 9.50 in. apart (12.7 mm inside each rail's center line) and 17.26 in. along.
  6. The beam tubes MK-10a/b are turned to a length set by the door's height (PR 504 st25y/ and rotary/ programs).
     Saginaw's door pan stands 27.1 mm proud of the flange; the Wiegmann's door is a different shape.
  7. PR 498's fastener schedule has joints HINGE, LATCH and STUD for Saginaw's hinges, latches and #10 studs.
  8. budget-35k/bought.csv row E1 still says the Saginaw is backordered with a Hammond substitute "decision pending".
- To measure when the box arrives (about Dec 30), before anything is cut: wall and door thickness; the opening (clear
  width and length inside the rolled lip, and the lip's height); the door's inner face above the inside floor, closed
  on its gasket; clamp count and positions, and the hasp; the hinge side and its pin line; the collar studs' thread,
  pattern and height; the feet's hole pattern and thickness; whether the floor and walls are flat where the 41 holes go.

## C-02 Chiller: three generations, one current
- Current: PR 294, Dec 19: cooling/series.md header note, shop/jan4-changes/cooling.csv rows A06/A06 alt/A21/A36-A41,
  shop/out/jan4-doc.md: Boss Laser CW-6000 (SKU 400019, $1,395) only if Boss confirms a 110 V DH or DI and Sterling
  accepts about $400 over the cap, else CW-5200 110 V (SKU 400018, $747). Procon booster stays, relief 35 psi (2.4 bar),
  "loop R": laser alone on the chiller line, head on a needle-valved branch, dump on tap water, Gems FS-380 flow switch on
  the laser's line, L11 switch moved to the dump's tap line.
- Stale on PR 294 itself: cooling/series.md "The answer" (CW-5300DH, relief 45 psi, needle valve across the head);
  budget-35k/decisions.csv L10w row and budget-35k/README.md lines 60, 254, 282, 360-364 (CW-5300DH, 3.1 bar relief);
  shop/order-now.md lines 305, 674 (CW-5300DH).
- Stale on branches: "TEYU CW-6000DN" (ruled out Dec 18: up to 16.3 A, not in stock) in PR 500 install/chilled-water.md
  section 0 and budget-35k/adds.csv A06, PR 510 control/ftctl/config.py now_set() docstring, PRs 505, 506, 517, 556, 562
  budget and README copies; power budget on PRs 500/506 says CW-5200.
- 45 psi vs 35 psi: jan4-changes/cooling.csv row A39: at 45 psi a blocked laser line reads 3.4-3.7 bar at the laser, at
  or over IPG's 3.5 bar limit; 35 psi gives 2.6-2.9 bar (model).

## C-03 Recoater speed: bought stage tops out at 26 mm/s, defaults say 40 and 104
- budget-35k/bought.csv row M1d: used Zaber X-LSM150A (bought Dec 18).
- control/ftctl/config.py Motion on PRs 294, 556, 562, 508: spread_speed 40.0, return_speed 104.0 "the X-LSM150B-E03's
  maximum". PR 510 adds Rehome.vmax 26.0 and Config.now_set(), which clamps spread_speed to 26 but not return_speed.
- Only PR 510 knows the as-bought set (screw piston, X-LSM150A, chiller, no camera, no UPS).

## C-04 Box floor and the rod seal: PR 504 cuts for the gland MK-07, PR 562 plans a port, and neither seal is on order
- PR 504 (cf54bf0) shop/programs/box O51002 (floor): rod hole D20 at (175.20, 107.40) and 4 x D5.5 at +-12.5 mm from
  it, for MK-07's gland. PR 504 also has the lathe program for MK-07.
- PR 562 (85ab455) build-modules/README.md interface item 2: a D57 port through the deck MK-01 and the box floor, four
  tapped holes and two dowel holes, "BYU's shop cuts the port in January"; MK-07 redrawn as port plate S (D100 flange).
- PR 294 (499a3a4) budget-35k/bought.csv row "L8 + bed": "MK-07 ... was left out: PR 562 plans a redrawn port plate S".
- Second check (my arithmetic on PR 504's own hole table): the four M5 holes are 17.7 mm from the rod's axis, so all
  five holes fall inside a D57 port on the same axis. Cutting PR 504's floor first does no harm if PR 562's port
  follows. So this is NOT a wrong hole in the only box, as my first summary said; that rating was too high.
- What is left: MK-07 was dropped from the machining order because of PR 562, port plate S is not drawn (PR 562's own
  "Not done yet" list: "port plate S's boss"), and so no part that seals the rod hole is on order or drawn for the
  shop except MK-07's program in PR 504. The box cannot hold argon without one of them.

## C-05 Screw piston length: Jan 4 list buys 200 mm screw and 150 mm rails; PR 562 needs 250 and 200
- PR 294 shop/out/jan4.csv rows A07 (SFU1204 kit, 200 mm) and A08 (2 x MGN12, 150 mm); same on PRs 500/506/510/517/556.
- PR 562 budget-35k/adds.csv A07: 250 mm ("the 200 mm read here is too short for the tall build module's 120 mm
  stroke"), A08: 200 mm rails.
- PR 510 ScrewPiston.travel_mm = 20.0; PR 562 DRIVES byu-screw = 120.

## C-06 Bench: buy the Global Industrial 606987BL (PR 294 Jan 4 list, PR 500 install) or use CB 154's (PR 562)
- PR 294 shop/out/jan4.csv row B1 (B0004): priority 2, buy. PR 500 install/bench-assembly.md is written for it.
- PR 562 budget-35k/decisions.csv: "The workbench (B1): the bench already in CB 154"; its budget needs that $769.
- PR 562 needs a 141 x 117 mm opening in the bench top for the screw drive; PR 500's bench notes and the fixturing FE
  have no opening.

## C-07 Box pressure on the T3 bed: the exhaust on the Jan 4 list is not the exhaust PR 506 and PR 517 sized the relief for
- PR 506 wiring/GAS.md section 3 and PR 517 gas-monitoring/README.md section 3.3 take "bigger bores, CB75": box 14.9 mbar
  lasing with a new HEPA element, 16.5 loaded, relief set R = 18.5 (window 18.5-20). "As drawn" has no window (19.6, 21.2).
- "Bigger bores" (fast_track.py EXH_BIG, PR 294) = 1/2 x 0.035 in. branches (bore 10.9), 3/4 x 0.049 in. main (16.6), a
  1 in. bore from the bulkhead to the HEPA, a HEPA housing with 3/4 NPT ports or larger.
- PR 294 shop/out/jan4.csv buys: B0297 1/2 x 0.035 in. (yes), B0298 3/4 x 0.065 in. wall (bore 15.75, as drawn),
  B0288 McMaster 5169K72 housing with 1/2 NPSC ports (as drawn), B0273 a 3/4 x 1/2 NPT reducer into it, B0300 CB75,
  no 1 in. line. It also still buys E6 B0101, a bought relief "below +20 mbar" that PR 506 replaced with the BYU pallet.
- checks/exhaust_pressure.py: the repo's own exhaust_budget() with the as-ordered bores gives 18.7 mbar new and 20.2
  loaded at the T3's 86 L/min; an independent estimate of the as-ordered topology gives 22.8 and 24.4. Both are over
  R = 18.5. At the D40's 27 L/min both give 8.5-8.8 mbar, so first coupons are not affected.
- Also: "the box runs at +5-10 mbar" (ftctl config.py idle_flow comment; PR 517 gas-monitoring line 177; PR 505
  procedures 08b; budget-35k/decisions.csv G8 row) is true for the D40 bed only. On T3 the model says 15-20.
- The door-lift limit (+22 mbar) is the Saginaw door's FEA; it is unknown for the Wiegmann door (C-01).

## C-08 The power check at S2: PR 508 scans a circle into the dump; the dump that was bought needs a parked beam
- PR 508 (c7437d4) commissioning/README.md section 5: "Scan a closed D10 mm circle at the dump's center, continuously,
  at 1000 mm/s for the whole hold", 10 % to 100 % power, each hold at least 120 s. Its code does the same:
  control/ftctl/commission.py dump_circle_layer(d_mm=10.0, v_mm_s=1000.0) "the beam never parks", called by
  power_ladder(). Both are written for the EKSMA 990-0820 (D66.3 mouth, absorbing cone). Only PR 508 has this code.
- PR 294 (499a3a4) bought the Kentek TRAP-IT ABD-2CNP instead (budget-35k/bought.csv row L9). README.md section 3.2
  item 4: under 150 W/cm2 on its target, so a D6.0 mm diverging lens (Edmund 21-027, clear aperture 5.4 mm; row A35 of
  shop/jan4-changes/optics.csv, on the Jan 4 list) sits about 120 mm above the focal plane and "S2 fires no vectors
  into the dump"; the beam is parked on the lens to +/-0.5 mm.
- Every control branch (PRs 294, 508, 510, 556, 562, 649) still has config.py FIELDS[("S2", None)] = D62.1 mm,
  "the dump's aperture, D66.3 (EKSMA 990-0820)". README.md says it "still has to be redone for the Kentek".
  PR 508's scan-field check (commissioning/README.md line 342) relies on that D62.1 field.
- checks/dump_circle.py (my calculation, lens data from the maker's sheet): the beam is 2.36 mm across (1/e2) at the
  lens plane; PR 508's circle is 3.0 to 5.0 mm in radius there, against the lens's 2.7 mm clear radius. Between 73 %
  and 100 % of the power lands on the lens's rim and holder, at up to 18 kW/cm2 peak at 400 W, for minutes.
  A flat face there sends the converging beam back to a focus 56 mm under the f-theta and on up the beam path.
  Parked and centered, 99.997 % passes (0.01 W on the rim at 400 W; the README's own figure, reproduced).
- Kentek's listing (read through a search, not the page itself: the site returns 403 to the runner): 0.25 gpm for
  1-200 W, 0.75 gpm (2.84 L/min) for 201-500 W, 50 psi at most, damage threshold under 150 W/cm2.
- Also in PR 508: the calorimeter table (commissioning/out/marks.md) is at 2 L/min (139.15 W/K; 400 W = 2.875 K). The
  Kentek runs on tap water at 2.84 L/min (shop/jan4-changes/cooling.csv), where 400 W = 2.0 K. PR 294's README.md
  section 3.2 item 4 "Water" still says the dump is last in the series loop at 4.5 L/min; cooling.csv (Dec 19) moved
  it to tap water. power_ladder() takes the flow as an argument, so the code is right if the flow is measured.
- A third party to the same step: the scan controller board (PR 653, 43c39a4,
  control/scan-controller/design/spec.md permit P3; README.md line 99; bring-up/CHECKLIST.md step 8) ends any single
  gate-on after about 100 ms (75-134 ms; 324-574 ms with JP2) and latches the permit off until RESET. A parked beam
  held on while the probes are read (PR 294's README) is one long gate. PR 508's lists are 1 s gates (about 32 loops
  of the circle in one gate). PR 505 (59cf1d8) procedures/README.md item 21 says so about PR 508 and asks for one
  31 ms loop a gate; PR 508 has not changed. Nobody has written the parked, chopped version the Kentek needs
  (gate on under 75 ms, a short break, the duty folded into the power).
- PR 510 (bda5bdc) control/README.md monthly check: "100, 200 and 350 W into the calorimetric dump, 30 s each": the
  same long gate.
- PR 508 also writes the field-correction step around SCANLAB's correXion (10 mentions), SCANLAB's tool for RTC
  correction files; the now set drives the head from the scan controller board. To be checked: does the board's
  software take the same correction table.

## C-09 Laser eyewear: quantity and band differ between files (not bought yet)
- PR 294 README.md and parts.csv: Thorlabs LG1 x 3, "OD 7+ and EN 207 D LB6 at >950-1080 nm"; "At 300 W the beam
  needs OD >= 5.2 ... its EN 207 rating (D LB6) holds the collimated beam only up to 98 W".
- PR 294 execution-plan.md line 232 (the same on PR 504): "Laser safety glasses (2)", "950 - 1070 nm OD7+ ... the
  LSO should confirm the EN 207 rating for 400 W".
- The repo gives the laser as 1070 nm (parts.csv); both bands cover it. Open: 2 or 3 pairs, and whether D LB6 is enough for
  the enclosed machine's worst case. Passed to the safety audit; maker's page not readable from the runner yet.

## C-10 Hopper MK-08: the Jan 4 list orders the 35 mm walls; PR 511 made them 60 mm
- PR 294 cad/ft_model.py hopper=(20, 46, 35), "~30 cm3"; shop/out/jan4.csv rows B0216/B0217 (MK-08a/b, SendCutSend,
  priority 4) are cut from PR 294's fab/parts.py.
- PR 511 (cc3a034, Dec 17): hopper_rim=60.0, 46.4 cm3 inside, one fill (about 59 g) doses a 15 mm build (500 strokes
  of 0.100 g); six rivets instead of four; dose factor 2.0, "the control's dose ... was 1.8x, budgets.py's factor,
  which no control code doses" (fast_track.py).
- PR 562 (85ab455) still says MK-08 is 30 cm3 (40 g), dose factor 1.8, "15 mm on the D40: about 50 g. That is over
  MK-08's 40 g, so it needs one refill, or MK-41".
- Current: PR 511 for MK-08 and the dose factor (it is the hopper study and it matches the control code). The Jan 4
  list would cut the short walls unless PR 511 is merged first. Cheap (a few dollars), 4-7 working days.
- Row names are stale too: MK-08d "Hopper arm, D40 (X-LSM150B, 68 long)", MK-08e "foot on the X-LSM100B carriage".
  The stage in hand is an X-LSM150A; Zaber's X-LSM stages share one carriage, so this is naming only (to confirm on
  the stage when it arrives).

## C-11 Leak (pressure-decay) test: three pass marks
- PR 506 (2837a3a) wiring/GAS.md section 7: plug the exhaust, raise to +5.0 in. w.c. (12.4 mbar); pass = at least 83 s
  to fall to +3.0 in. w.c. (7.5 mbar), a leak of 0.1 L/min at +10 mbar. "The final pass mark belongs to the
  commissioning run."
- PR 510 (bda5bdc) control/README.md monthly checks: "+10 mbar, closed, 10 min, read every 10 s", pass = "decay <= 5
  mbar, and <= 1.5 x the first month's".
- PR 505 (59cf1d8) procedures 06b and 08a: "hold the closed box at +10 mbar, log the decay" (no number).
- My calculation (23.5 L, 860 mbar, leak flow proportional to the square root of the pressure): PR 506's 83 s is
  reproduced (82 s). A box that just passes PR 506 loses 5 mbar from +10 in 96 s and is at zero in 5.5 min, so it
  fails PR 510's monthly mark by a factor of about 6 in leak rate (PR 510's mark is about 0.016 L/min at +10 mbar).
- The gauge on PR 506 (Magnehelic 2010) reads in. w.c.: +10 mbar is 4.0 in. w.c.

## C-12 What PR 562's port needs is drawn nowhere a machinist looks
- PR 562 changes no file under fab/ or cad/ (checked: git diff of both folders against its merge base is empty). Its
  D57 port, four tapped holes and two dowel holes in the deck MK-01 and the box floor, and port plate S, live only in
  build-modules/.
- fab/parts.py (the same on PRs 294 and 504: fab/ is unchanged from 169c14b to 499a3a4) still draws MK-01 on the
  Saginaw's studs and MK-07 as the rod gland; PR 504 posts programs for both.
- PR 504's lathe programs also cover MK-02a/b, MK-04, MK-05 and MK-07, which Xometry made (budget-35k/bought.csv) or
  which PR 562 replaced (MK-07).
- PR 517 (4395741) changes fab/parts.py stock (beam tube from 4 x 1/4 in. wall tube turned to 95.25; the 1-3/4 in.
  square bar) after PR 504 posted its programs from the older stock.

## C-13 The piston drive that was chosen is not drawn in the design of record, and it does not fit under the box
- PR 294 (499a3a4) budget-35k/README.md "Motion": the Zaber X-VSR20A is replaced by a BYU-built SFU1204 screw piston;
  "The pieces (base plate, nut-to-platen carrier, motor bracket, rail base) are made at BYU in January". The Jan 4
  list buys its parts (rows A07-A16: 200 mm screw, 150 mm rails, 1/2 x 6 in. bar).
- PR 294's CAD still carries the X-VSR20A: cad/ft_model.py bench_z = -272.6 "leaves a 10 mm riser under the
  X-VSR20A", MK-15 "piston-stage bracket plate, riser and rod-end block". fab/parts.py has no piece of the screw drive,
  and PR 504 has no program for one. PR 498's fastener schedule has the X-VSR20A's joints (VSR-BASE, VSR-BLOC,
  MK15A, MK15-RIS) and none for the screw drive.
- The only CAD of the screw drive is PR 562 (85ab455) build-modules/cad/tall_module.py, a fit check, and its README
  opens: "The module and the port fit FT-1. The drive does not fit as planned." The motor hangs 157 mm under the
  bench top; it needs a 141 x 117 mm opening in the bench top, or 162 mm risers, or a belt fold. Its own "Not done
  yet" list: the tower, hanger and carriage-arm plates are not drawn, and "A15's 1/2 x 6 in. bar doesn't make the
  CAD's 31 mm rail bases, so re-cut the drive's stock list (A15, A43) from the drawings before ordering".
- checks/piston_stack.py (my arithmetic from catalog sizes): 208 mm between the box's underside and the bench top;
  the drive is about 293 mm long with the 200 mm screw and 343 mm with the 250 mm one, so it ends 85 or 135 mm under
  the bench top. It does not fit with either screw.
- What depends on it and is ordered Jan 4: the bench (row B1, priority 2: buy, or use CB 154's; C-06), the frame
  (80/20, priority 1, one working day of slack), the screw and rails (C-05), the drive's stock (A15).

## C-14 Idle (dwell) argon flow: 5 L/min in the control's config, 2 L/min in the gas design
- PRs 294, 556, 562, 508, 510 control/ftctl/config.py: idle_flow_Lpm = 5.0, "keeps the box at +5-10 mbar while
  cooling (estimate)".
- PR 506 (2837a3a) wiring/GAS.md: the dwell is 2 L/min, fixed by the low-flow needle valve and G-02; "the box must
  hold its +2 to +7 mbar dwell pressure on 2 L/min"; the leak pass mark is 5 % of that 2 L/min.
- Current: PR 506 (the flow is set by hardware; the config number feeds the argon-use model and the log). Argon use
  while cooling is 2.5 times lower than the config says.

## C-15 The machining order on hold: MK-05's drawing shows countersinks, the STEP that was sent has plain holes
- PR 294 (499a3a4) budget-35k/bought.csv row "L8 + bed" (window ring MK-02a, flange MK-02b, well block MK-03, heater
  plate MK-04, ten discs MK-05): "on hold since Dec 20 over a DFM question on MK-05 (countersinks in the drawing,
  plain holes in the STEP); earliest ship was Dec 30, now later". Needed Jan 6 (window stack, S2) and Jan 7 (bed).
- fab/parts.py line 1022: MK-05's three M2 holes are countersunk, "M2 x 4 flat head ISO 10642; heads 0.1-0.2 below the
  top". The discs' top is the powder plane, so the heads must sit under it or the recoater blade hits them.
- I read fab/out/xometry/step/current/MK-05.step (added in 0605bf17, Dec 19, a day after the order): it has three
  45-degree cones on three D2.4 holes. So the repo's current STEP agrees with the drawing; the vendor has an older one.
- Current: the drawing and the Dec 19 STEP. The repo does not say whether the vendor was answered.
- Zaber's own page for the X-LSM150A (zaber.com, read 2026-12-28): travel 152.4 mm, maximum speed 26 mm/s, peak
  thrust 55 N, 24-48 V, 350 mA. This is the second source for C-03.

## C-16 Two schedules, and the used laser's and head's return windows
- PR 294 budget-35k/bought.csv (154942fd, Dec 22) row L1: "laser on the bench Jan 8; full power at S2 about Jan 13".
- PR 294 shop/out/late-dates.json (a308c8c4, Dec 19), the Jan 4 list's own dates: S2a (box and interlocks) Jan 22
  middle, Jan 26 high; S2b (full power) Jan 25 middle, Jan 27 high.
- The laser's 30-day guarantee and the scan head's 30-day returns run from delivery (bought.csv "returns" column;
  PR 505 procedures/01-receiving.md lines 90-124). Delivered Dec 28, both close about Jan 27.
- So by the list's own dates the first full-power run falls in the last two days of the laser's guarantee, before the
  Dec 23-26 changes (a new box to measure and re-program, a board not yet re-ordered) are counted.
- PR 505 01-receiving.md line 241 already lists as open: "Whether the laser's 30-day guarantee can cover a full-power
  test". Passed to the schedule and safety audits.

## C-17 The as-bought machine is an option flag, and two branches each add their own switch for the piston
- PR 510 (bda5bdc) control/ftctl/config.py: Stages.piston = "X-VSR20A" by default, "screw" only through
  Config.now_set(), reached by the --now flag (__main__.py lines 102, 327). ScrewPiston.travel_mm = 20.0.
- PR 562 (85ab455) control/ftctl/config.py Motion.drive = "x-vsr20a" by default; modules.py DRIVES =
  {"x-vsr20a": 20.0, "byu-screw": 150.0}.
- After both merge there are two switches for one choice, with 20 mm of travel in one and 150 mm in the other, and
  the default on every branch is the Zaber piston and recoater that were not bought. git flags neither.
- Not dangerous: started without --now, ftctl looks for stages that are not there and stops.

## C-18 Fasteners (PR 498) are scheduled for parts that were replaced, and not for their replacements
- PR 498 (fe653cc, forked 115 commits behind PR 294's head) fasteners/schedule.csv, 126 joints: VSR-BASE, VSR-BLOC,
  MK15A, MK15-RIS (the Zaber piston and its bracket), HINGE, LATCH, STUD (Saginaw's hinges, latches and #10 studs),
  BANJO and MK31 (the EKSMA dump's banjos and stand), GLAND and MK17B (MK-07), CAMPORT and CAMPOST (the camera,
  deferred), LSM-DECK ("the X-LSM150B's base").
- No joint for the screw piston's drive, port plate S, the Kentek's stand and lens holder, or the Wiegmann's clamps.

## Makers' documents read for this audit (none committed; URL and sha256 instead)
- Wiegmann SSN4161208 spec sheet, https://hubbellcdn.com/specsheet/SSN4161208.pdf
  sha256 7a4434441860a6d26a83c3a299ef0a656aff966f799b9dd9d11dddeb864d1555
- Wiegmann catalog section E (pages E34-E35), https://hubbellcdn.com/ohwassets/HCI/Wiegmann/catalog-pages/SectionE_Rev1.pdf
  sha256 f575f873981a69363d5b7844de2e9b24d297ff5aef91b0788810a6cc45192601
- Qioptiq LINOS F-Theta-Ronar 4401-288-000-20 data sheet (O-LM_DS-4401-288-000-20_2021.12-V4), Digi-Key's copy,
  sha256 cb4dcfc3a5b5a5785426e70224cead7c5d3d2e3fedaf7e917c4a5ef15e7fbad1: 1064 nm, EFL 254.4, BFL 299.1, WD 296.2,
  FFL 344.8, beam 20 mm, m1 25.6, m2 23.0, +-17.7 deg, 157 x 157 mm, back-reflex foci 14.2; 19.6; 52.6; 71.3; 72.4;
  142.8; 457.8 mm. Every figure matches process/optics.py's LINOS dict on PR 294.
- Zaber X-LSM150A, zaber.com product page (read 2026-12-28): 152.4 mm, 26 mm/s, 55 N peak, 24-48 V, 350 mA.
- Kentek ABD-2CNP, kenteklaserstore.com product page (read 2026-12-28 through the lab's browser rig; the site refuses
  the runner): 1,000 W average, "Maximum power density rating 150 W/cm2", target 2.00 in., and a STEP model on the
  page ("3D CAD: ABD-2CNP TRAP-IT Beam Dump STEP"). Its operation manual (TRAP-IT Classic Series, 7 pages, sha256
  916693b5e9ae6a90a2b9b9eaad82bf3ad083a29c843ffdb51bc79bdaca8655da): 10 mm OD poly tubing; 50 psi (3.5 bar) at most;
  water 1/4 gpm for 1-200 W, 3/4 gpm (2.83 L/min) for 201-500 W, 1-1/2 gpm for 501-1,000 W; "we recommend users
  expand the beam size with a negative lens to lower the power density level"; "Position the laser beam centerline
  within the TRAP-IT target center". These match PR 294's README. The repo says the CAD still draws the EKSMA
  "until Kentek's drawing is in hand" and asks Kentek for a drawing (shop/out/questions-dec19.md): the STEP is on
  the product page.
- Thorlabs LG1: the product page lists it but its spec sheet did not load in the rig. A search read of Thorlabs'
  spec sheet (Rev K) gives ">950-1080 nm D LB6", OD 7+; a Thorlabs selection guide gives "950-1070 nm OD7+". The
  repo carries both wordings (C-09). The laser is 1070 +- 10 nm (process/README.md line 415), so the band's upper
  edge matters. For the safety audit.

## Cross-cutting: most branches were written before the now set (Dec 17-19) and still describe the old parts
Lines each branch ADDED that name a superseded part (count of mentions):
- PR 498: X-VSR20A 48, X-LSM150B 46, Saginaw 83, RTC4 36, EKSMA 10, PicoScope 17
- PR 506: RTC4 38, PicoScope 19, Saginaw 8
- PR 505: RTC4 10, Windows 17, CW-6000DN 6
- PR 504: Saginaw 29
- PR 562: X-VSR20A 38, KMTS50E 14
- PR 510: PicoScope 245
- PR 556: RTC4 103, RTC5 20, correXion 11, Windows 44
- PR 500: CW-6000DN 15, RTC4 13
- PR 517: X-LSM150B 9, X-VSR20A 8, Saginaw 4
A mention is not always an error (PR 505 names the RTC4 as the fallback on purpose); each is checked in the lists.

## Checked and found consistent (cold)
- O2 thresholds on every head: layer start below 1000 ppm, abort above 1500 ppm, boost on 100 / off 70 ppm,
  heat below 10,000 ppm.
- f-theta lens: 4401-288-000-20, f = 254 mm (EFL 254.4) in fast-track on every head and in code
  (F_LENS_MM = 254.4, focal_mm 254.0). The f = 160 mm lens survives only in the parent desktop-lpbf/ docs of the
  older design.
- IPG water limits: 1.5-3.5 bar at the inlet and at least 3.5 L/min, on every head.

## Added after the two slices came back (still cold)
- Control tests: the merge slice saw 7 of 178 fail on PR 294's head in a text-only checkout. With the four
  process/out/*.npz build programs put back, 178 of 178 pass (130 s). tests/conftest.py falls back to a synthetic
  program when no build file is found, and custom-control/program_limits.py needs the committed ones. So the seven
  are an artifact of the checkout, not a fault.
- The board's permit P3 (PR 653 design/spec.md, 5fa5b235) is a timer on the gate itself: "a window that opens on each
  rising edge and closes when the gate falls ... the gate has been high for less than T_max without a break". A break
  in the gate restarts it, so a parked beam gated in bursts under 75 ms is allowed.
- Mean Well HDR-150 spec sheet, read directly (sha256 5566a58945eb3c5d8fc1f464db34fd4def43a430c39469b48d25d7a2add75c94):
  15 V model 9.5 A (8.55 A on 115 V input), adjustment 13.5-18 V, over-voltage protection 18.8-22.5 V. So the
  supply's own protection does not act between the head's 16.5 V limit and the trimmer's 18 V (E-04).
- The screw piston's cited basis, ../pareto/byu-built/checks.md (5420a486), checks thrust and resolution only. A
  search of every head finds the screw drive in no file under fab/, cad/ or shop/programs/; only in
  build-modules/cad/tall_module.py (PR 562), budget-35k/, and the control code of PRs 510 and 562.
- Merged cap, my estimate (checks/merged_cap.py): each PR's own adds and cuts summed, the $680 of cylinder parts that
  PRs 517 and 562 both cut counted once: about $1,350 to spare; $1,200 with five assembled boards; $400 with the
  CW-6000 and its freight; $350 over if the bench is also bought.
- E-06 (the helper's should-fix) lowered to later: PR 510's I/O rows M-20 to M-28 show the as-bought piston takes
  its 48 V from the stage's supply and its data over USB, so what the cabinet owes it is a 24 V feed for two switches.
- A search for the bought input board's data sheet (eletechsup 24DIA16) found nothing; E-05 stays open until the
  board is read.

## Disclosure (cold rule)
One search helper of mine put its exclusion globs in the wrong order, so one aggregate count query listed
shop/rubber-duck-dec18.md by name with its mention counts of chiller model numbers. No text of that file was shown
or read. The helper was fixed and re-checked (0 hits) before any further query. I also saw, in passing, commit
subjects on PR 294 that mention the rubber-duck reads, and the header note of cooling/series.md citing its section 5.
