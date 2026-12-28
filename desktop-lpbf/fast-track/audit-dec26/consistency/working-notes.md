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
  panel (NP1612) drawn 0.88 in. from the walls; EXTERNAL mounting feet, 0.44 in. holes, 0.63 in. beyond each end,
  F = 1-1/4 in. from each side when W is 12 in. or less; continuous hinge. No gauge in either document; a distributor
  page (mrosupply) says 14 ga.
- Consequences found on the files:
  1. PR 504 shop/programs/box_holes.py + box/O51001..O51006 (41 holes): docstring says the box "is Saginaw's
     SCE-16EL1208SSLP, bought". O51001 (door, 16 holes) sets G54 on "the outside of the return" of the Saginaw door pan
     and cuts two 20.12 mm square cutouts for moved SCE-DLSBB latches the Wiegmann does not have. O51003 puts the lid
     switch D4NS-2CF on the front (latch-side) wall at model x 132.0, where the Wiegmann has clamps and a hasp.
  2. fab/parts.py MK-01 deck plate (306 x 245) sits on "the box's four #10 panel studs" at Saginaw's 184.15 x 285.75.
     Wiegmann studs are 0.88 in. from the walls: about 10.1 x 14.1 in. (256 x 358 mm): wider than the deck.
  3. cad/ft_model.py rail_dy = 5.25 in.: frame rails under the box's back mounting holes 10.50 in. apart. The Wiegmann
     has no back holes; feet holes are 9.50 in. apart across and 17.26 in. along. The 80/20 frame is not bought.
  4. wiring/GAS.md (PR 506) sets the box relief window 18.5-20 mbar from "the door's corners lift at +22" which is the
     FEA of the Saginaw door on two quarter-turn latches (analysis/out/fea/struct.md).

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

## C-04 Box floor: two different cut-outs
- PR 504 shop/programs/box O51002 (floor): rod hole D20 + 4 x M5 (D5.5) for MK-07's gland.
- PR 562 build-modules/README.md interface item 2: a D57 port through the deck MK-01 and the box floor, four tapped
  holes and two dowel holes, "BYU's shop cuts the port in January"; MK-07 redrawn as port plate S (D100 flange).
- PR 294 budget-35k/bought.csv (row L8 + bed): "MK-07 ... was left out: PR 562 plans a redrawn port plate S".
  So PR 294 already acts on PR 562, and PR 504's floor program is stale. git sees no conflict (different files).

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

## C-08 Commissioning marks (PR 508) were worked out for the dump and controller that were not bought
- PR 508 commissioning/out/marks.md: the calorimeter table (power from the dump's water temperature rise) is at
  2 L/min: 139.15 W/K, 400 W gives 2.875 K. commissioning/README.md lines 172 and 248 name the EKSMA 990-0820.
- Bought (PR 294 budget-35k/bought.csv): Kentek TRAP-IT ABD-2CNP, on tap water at 2.84 L/min
  (shop/jan4-changes/cooling.csv: "wants 2.84 L/min or more above 200 W"). At 2.84 L/min, 400 W gives 2.0 K, so a
  reading taken against the 2 L/min table reads the laser about 30% low unless the flow is set and measured.
- PR 508 also writes the field-correction step around SCANLAB's correXion (10 mentions), SCANLAB's tool for RTC
  correction files; the now set drives the head from the scan controller board. To be checked: does the board's
  software take the same correction table.

## C-09 Laser eyewear: quantity and band differ between files (not bought yet)
- PR 294 README.md and parts.csv: Thorlabs LG1 x 3, "OD 7+ and EN 207 D LB6 at >950-1080 nm"; "At 300 W the beam
  needs OD >= 5.2 ... its EN 207 rating (D LB6) holds the collimated beam only up to 98 W".
- PR 504 shop/execution-plan.md: "Laser safety glasses (2)", "950 - 1070 nm OD7+ ... the LSO should confirm the
  EN 207 rating for 400 W".
- The repo gives the laser as 1070 nm (parts.csv); both bands cover it. Open: 2 or 3 pairs, and whether D LB6 is enough for
  the enclosed machine's worst case. Passed to the safety audit; maker's page not readable from the runner yet.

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

## Disclosure (cold rule)
One search helper of mine put its exclusion globs in the wrong order, so one aggregate count query listed
shop/rubber-duck-dec18.md by name with its mention counts of chiller model numbers. No text of that file was shown
or read. The helper was fixed and re-checked (0 hits) before any further query. I also saw, in passing, commit
subjects on PR 294 that mention the rubber-duck reads, and the header note of cooling/series.md citing its section 5.
