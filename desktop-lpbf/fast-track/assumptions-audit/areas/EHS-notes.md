# EHS and LSO: extraction notes (area EHS, 35 rows in `EHS.csv`)

Headline: the repo records only two things the safety offices actually said. Everything else the design "assumes they
will require" (Class 1, no barrier, what the room already has, the lead times) is our own proposal that no one has
answered.

| Source | Who | Date | What | Where recorded |
|---|---|---|---|---|
| Oxygen and cylinder ruling | College of Engineering industrial hygienist (EHS) | 2026-10-08 | At most two argon/nitrogen cylinders in the CB 154 inert-gas booth, not manifolded, no dewar; no O2 detection needed under that; ask first if volume grows | issue 190 body, issue 143 comment (email quoted verbatim there) |
| Laser safety asks | BYU's laser safety officer | 2026-12-16 | Emission light, signage, written alignment and maintenance procedures, alignment training and records, lockout/tagout where maintenance has a shock hazard | issue 491 comment of 2026-12-17 08:36 UTC (relayed by Sterling); `budget-35k/README.md:161` |
| Aluminum approved | EHS, per Sterling | 2026-12-09 | "EHS has already approved the lab's aluminum work" | `day0/README.md:96` only; no EHS message recorded |
| Fire Marshal | none | none | No contact or reply anywhere | issue 386 only mentions the office |

## Inconsistencies

- **Laser power for the hazard numbers.** `day0/lso-numbers.md` and `day0/README.md:60` use 400 W (L1, in `now`);
  `day0/safety-kit-numbers.md` (EN 207, barrier, eyewear tables) is at 300 W (L1v1, "not for FT-1"). At 400 W the
  collimated beam is 4.07e7 W/m2 (LG1's D LB6 is 1e7; limit 98 W) and LG1 holds the diverging beam only from ~0.51 m
  past the focus, not the 0.44 m printed. Current laser is 400 W.
- **Interlock stopping energy.** `lso-numbers.md:24` says 20 ms, 8 J on the interlock path. `control/README.md:378`
  says relay 15 ms but diode power off within 500 ms (IPG guide); PR 500's `install/safety-pl.md` says up to 1,000 ms with
  one loop failed. 400 W x 0.5 s = 200 J. The table understates the interlock path by about 25x. Current: 500 ms.
- **OD rounding.** `lso-numbers.md:15` prints ">= 5.3" for 5.318; `safety-kit-numbers.md:13` prints "5.32 (>= 5.4)".
- **Contact status.** `day0/README.md:25` and `:193` say "Nobody has been contacted"; the LSO emailed on Dec 16 and EHS
  on Oct 8 (earlier, so true only for FT-1). Day0's "what CB 154 has" (`safety-equipment.md` §3.4, all "unknown") is
  superseded by `budget-35k` (Class D, vacuum, respirators, storage "already in the lab, with a check").
- **Respirators.** `budget-35k/README.md` says the lab's full-face P3 masks; parts.csv S13/S14 are 3M 6502QL half masks with P100.
- **Cylinder count.** `budget-35k/README.md:177` says the booth rule allows two and the one-cylinder bed is fine;
  Sterling (Dec 17) says the atomizer already has two, so FT-1's one cylinder is the third and the ruling already
  calls for asking EHS.
- **Argon per build.** 1.6 cylinders (86 L/min, `parts.csv` G2b) against 2.0 (110 L/min, `pareto/README.md:418`).
- **Vacuum.** The Nilfisk CFM 118EXP (budget) is a 120 VAC electric unit; `cb154-facility.md:24` describes R4939's
  vacuum as air-powered (35 CFM airline). May be a different machine.
- **Old numbers.** `safety-parts.csv` and `safety_calcs.py` are PR 266's 500 W, Kardex design (OD >= 5.4, 30 m3 room,
  McMaster 6435T23 vs the room's Amerex B570); not FT-1's.

## Open PRs

- PR 505 (procedures 06b service, 06c training, 06d alignment, 06e emission light, 06f LOTO; third plug lockout, cap
  $34,766): answers the Dec 16 asks. Read 06d against "no open-beam work".
- PR 500 (`install/safety-pl.md`): interlock PL d against PLr d (our estimate); laser loops cap it at PL d; relay
  <= 15 ms, diode off <= 500 ms (<= 1,000 ms one loop failed).
- PR 517 (`gas-monitoring/`): second cylinder (G2b), changeover (G2c, ~$2,000) and the gas monitors all in `later`; one FT-1
  cylinder, "pending EHS" (Sterling, Dec 17 08:37). O2 and room monitor (S4) unchanged.
- PRs 544/557 (merged into the fast-track branch): the cut plan the budget rows come from.

## Sources re-read

- Nilfisk CFM 118 EXP listings (Fisher, Thomasnet, brochure): CSA Class I Gr D, Class II Gr E*, F, G, 120 VAC 1,200 W;
  "commercial alloys subject to approval by our application engineer". Group E has an asterisk. Conditions do not
  fully match "approved for AlSi10Mg".
- Z136.1 and IEC 60825-1: paywalled, not returned by search. Checked by recomputation: eye MPE 5.0-5.1 mW/cm2 (repo's own
  9.0 CC t^0.75 at 10 s gives 5.06), IEC Class 1 AEL ~1.95 mW (from memory) vs 1.92.
- NFPA 660 22.10.1.1 "5 lb": not found in public sources. Unverified.
- OSHA 1910.134(b) 19.5 % definition: standard; it is a respirator rule, so an alarm set point is EHS's call.

## Blocked

- BYU laser and radiation safety pages, LCSP and the lab safety program: BYU sign-in. Check on the Pi rig: whether the
  LSO's registration form needs a Class 4 or Class 1 registration for an embedded laser; which set point and bump interval
  EHS wants; the current LCSP "secured independently" wording.
- ANSI Z136.1-2014/2022 Table 5 and IEC 60825-1 Table 3: paywalled.
- Nilfisk's application engineer reply (not a web page).

## Most consequential

1. **No barrier, Class 1 by construction** (EHS-01, -13). Decision: no $7,000-12,500 ring. Flip: LSO calls it Class 4, or wants a
   fallback: +$2,000-4,500, up to +4.6 weeks. Never put to the LSO yet.
2. **Third cylinder and second cylinder** (EHS-19, -20). Flip: EHS says no to manifold or third cylinder: T3 bars wait and
   FT-1 needs a gas location; $680 plus about $1,500 of lines.
3. **Nilfisk vacuum** (EHS-26). $3,190 breaks the $35,000 cap by $1,500-2,900 if the nameplate or Nilfisk's OK fails;
   the 118 EXP's Group E carries an asterisk.
4. **Interlock stop energy 8 J vs 200 J** (EHS-10). Flip: the box wall or beam catch can't take 200 J at 76 um: a burn
   test, not the screening calculation.
5. **Lead times of 5-15 working days for LSO and EHS** (EHS-15, -17). Unsourced; the shops close Dec 18 - Jan 5.
6. **Fire Marshal and UL 2011 field evaluation** (EHS-32). No contact on record; no engineering workaround.

## Cheap measurements (day 0 or 1)

- Read the Nilfisk's nameplate and photograph the room's vacuum, the Amerex B570 mounting and distance to the bench, any O2
  monitor: free, settles about $5,000 of "already in the lab".
- Count cylinders and free rack places in CB 154: settles the third-cylinder question's facts.
- Measure the room and booth volume and ceiling height (tape, minutes): fixes the cylinder-dump O2 (16 % in a 37 m3 booth
  vs 20 % in the room).
- A laser power meter and a Class 4 card test at S2: the LSO's seam check (< 1.9 mW).
- Ask IPG the interlock response of the unit (500 ms): $0, email.

## Design facts

- Laser: used IPG YLR-400-SM-EOS, 400 W CW, 1070 nm, M2 < 1.1, 5 mm collimated, LINOS f = 254 mm f-theta, 76 um spot,
  Rayleigh 3.9 mm, 1.8e7 W/cm2 peak; guide laser (red). Interlock: two loops (24-pin 1-4, 2-3), Cat 3 PL d, < 500 ms.
- Enclosure: Saginaw SCE-16EL1208SSLP 304 stainless 1.9 mm; beam tube from lens to a window ring; Ø100 x 5 mm fused silica
  entry window; camera port window with baffle (SAF-WIN-CAM); beam-catch 1/4 in. 6061 (SAF-BEAMCATCH).
- Chain: Omron G9SE-201 (outputs <= 15 ms), D4NS-2CF on lid and beam tube, E-stop, key switch, four 67L075 75 C bimetals;
  PATLITE stack light, red EMISSION ON lamp; /STOP to the RTC5 through K3.
- Eyewear: Thorlabs LG1 (YG3), OD 7+, EN 207 D LB6 + IRM LB7 at 950-1080 nm, 59 % VLT, $217.47 a pair, 3 pairs.
- Argon: 86 L/min while lasing, ~15 std m3 a T3 build; Airgas size 300 = 336 ft3 (9.5 std m3); Macurco OX-6 (S4, relay K4
  closes both argon valves), alarm 19.5 % O2; S22 two wall brackets, strap per cylinder at 1/3 and 2/3 height.
- Powder kit: Amerex B570 Class D (in CB 154), S19 Met-L-X pail, S17 bonding cables, S18 Ampco scoop, S21 steel cans, S13/S14 3M 6502QL
  + 2091 P100, S15 FR coats, Nilfisk CFM 118EXP (assumed), S26 LOTO kit; CB 154 25.8 x 31.4 ft, enclosure ~1,300 ft3 at 15-18.5 ACH.
