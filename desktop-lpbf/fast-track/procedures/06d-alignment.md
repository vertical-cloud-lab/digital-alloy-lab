# P-06d Alignment procedure: the beam path, the scan field, the focus and the power

> **DRAFT for review with the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Written for the LSO's request of 2026-12-16 (by e-mail), which asked for written alignment procedures, alignment
> training and its records, an emission light and signage, and lockout/tagout where maintenance has a shock hazard.
> Training for this procedure is level L in [P-06c](06c-training-records.md); the records are
> [`forms/alignment-log.csv`](forms/alignment-log.csv) and P-06c's training record. The emission light and the signs
> are [P-06e](06e-emission-light-signs.md); lockout is [P-06f](06f-lockout-tagout.md). Posted with the SOP in the wall
> holder by the strip doors (parts.csv S11). Reviewers: the LSO (all of it; questions LSO-L1 to LSO-L6 in
> [`questions-ehs-lso.md`](questions-ehs-lso.md)).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. What gets aligned on FT-1, and what doesn't

**The beam path** (*source*: README §3.2 and §3.7; `process/README.md`):
the 400 W, 1070 nm fiber laser (IPG YLR-400-SM-EOS, L1) → its fiber and collimator, bolted to the scan head's input →
the hurrySCAN head (L3, 2003 galvos, with an adjustable input lens) → the LINOS f-theta lens (L4; EFL 254.4 mm,
working distance 296.2 mm) → the beam tube (MK-10) → the window stack (MK-02: window L8b and the cover slide) → the
plate at the powder plane, inside the closed 304 stainless box (E1).

**There is no free-space path to align at power.** The fiber ends in a collimator bolted to the head, so the beam
can't be steered by hand between them, and FT-1 has no mirror outside the head (*source*:
`day0/safety-equipment.md` §2, row 4). Alignment on FT-1 means setting and checking six things:

| | What | How it can be off | Set or checked by |
|---|---|---|---|
| a | the head's input lens | not at infinity (collimated), which moves the focus with the LINOS lens | the head's setting at S1; the focus ladder (A9) confirms it |
| b | the head's height and level over the plate | the focus misses the powder plane; the field tilts | the head's mounts (MK-09) as drawn; the focus ladder (A9) finds the real focus |
| c | the scan field's scale, center and distortion | the correction file is wrong, or the window shifts field points (up to 0.5 mm, *model*) | the guide-laser field at S1 (A4); the burned grid at S2 (A11) |
| d | telecentricity k | the window stack's center is off by more than ±1 mm | the crosses at two plate heights (A12) |
| e | power at the plate against the setpoint | the laser, the window or the cover slide loses power | the calorimetric check and the power ladder (A8) |
| f | the galvos' delays and drift | the 2003 galvos lag or drift | the delay pattern (A13); reference crosses every build (A14) |

**Never aligned by us:** the fiber end, the collimator's inside and the laser's inside (IPG only, P-06b §1); the
scan head's mirrors inside the head (SCANLAB, or the head is replaced).

## 2. The rules, for every alignment

1. **With the box open, the guide laser only.** "Open" means the lid open, the beam tube off, or the S1 bench with no
   box at all. Only the laser's red guide laser may light (*source*: README §3.7a; `day0/safety-equipment.md` §1).
   - **At S1 the chain isn't built yet.** The laser's two interlock loops stay open, with no jumpers, so the main
     laser can't emit (*source*: `day0/safety-equipment.md` §2, row 1).
   - **At the no-emission check on arrival, confirm that the guide laser lights with the loops open.** If it doesn't,
     stop and ask IPG and the LSO before S1 (day 0's LSO question 8). **Never jumper the loops** to get the guide
     laser.
2. **Anything above the guide laser runs in the closed, interlocked box,** at S2 or later. "Closed" means the lid shut
   and latched, the beam tube on, and the chain made (*source*: `day0/safety-equipment.md` §2). That includes an
   alignment burn when the guide spot is too faint to see (A5).
3. **No open-beam alignment at any power.** #412's open-path alignment at 30 W is dropped: nothing in the plan needs it,
   and `ftctl` has no mode that could do it (its setpoint floor is 10 %, 40 W on L1; *source*: `config.py`
   `min_setpoint_pct`). If a task ever seems to need the main laser with the box open, stop. It needs its own written
   procedure, the LSO's approval and one of the fallback barriers (parts.csv S9a, S9b; `day0/safety-equipment.md` §4).
   This procedure doesn't cover it.
4. **Until the LSO's Class 1 check has passed** (A15), every closed-box emission is treated as Class 4. Everyone in
   the powder enclosure wears the LG1 eyewear (S2, OD 7+ at 950–1080 nm), and the NOTICE sign (S10) is posted at the
   strip doors (*source*: `day0/safety-equipment.md` §1; [P-06e](06e-emission-light-signs.md) §4).
5. **The key stays in the pocket of the person aligning** for the whole task (*source*: PR 266's `safety.md` §12
   item 7, "key held by the person aligning").
6. **Two people** in the room for every closed-box emission until the Class 1 check has passed, and for any task with
   a lockout (*estimate*; question LSO-L2 asks whether the LSO wants to be one of them for first light).
7. **Look at the spot, never along the beam.** Even with only the guide laser on, don't look into the collimator, the
   head's aperture, the lens or a fiber end (*source*: P-06b §2). View the spot on a target, through a camera if
   it's faint.
8. **Nothing shiny in the beam path.** Take off watches and rings, and keep tools, mirrors and polished parts off the
   path and out of the box while aligning. Targets are anodized or bead-blasted (MK-18, MK-18b), never polished
   (*source*: `process/README.md` §6; README §3.2).
9. **Marks go on the back half of the plate's margin (y > 0).** Keep focus ladders, crosses and grids off the plate's
   front 5 mm, which lies nearer than 15 mm to the lens axis: from there up to about 256 W of a polished plate's
   342 W return lands on the scan mirrors at full power (*model*, `process/README.md` §1, "Back-reflection: keep the
   beam off the plate's front strip").
10. **Never park the beam at full power on a plate,** only in the dump (*source*: `process/README.md` §1.4).
11. **Every alignment goes in the alignment log** ([`forms/alignment-log.csv`](forms/alignment-log.csv)), with its
    result, before the machine runs a build again (§7).

## 3. Who may align

- **Level L (alignment) only** ([P-06c](06c-training-records.md) §2): a level B operator who has done this
  procedure's training and is on the LSO's authorized-user list for alignment.
- **The first time each task is done on FT-1** (S1's checks, S2's first light, the burned grid, the Class 1 check),
  a trainer does it with the trainee watching, and the LSO is told before (*estimate*; whether the LSO wants to be
  there is question LSO-L2).
- **Service with the box open on the guide laser only** (target swaps, the guide-spot check after service) is level C
  as well as level L: the box is open, so [P-06b](06b-service.md) applies.

## 4. The alignment tasks

"Box" says where it runs: **open** (guide laser only, §2 rule 1) or **closed** (§2 rule 2). Pass marks marked
"PR 508" are the commissioning run's (issue 489, PR 508, still open on 2026-12-17); use the merged numbers once it
merges.

| ID | Task | When | Laser | Box | The beam ends on | Pass | Source |
|---|---|---|---|---|---|---|---|
| A1 | No-emission check on arrival: status, hours, fault log; the guide laser through the collimator | day 0 | guide laser only | none (the laser on its crate or the bench) | a card at arm's length, the collimator pointed down at the floor and away from people | the guide laser lights with the interlock loops open; `RSN`, `RET`, `STA` read over RS-232 | `execution-plan.md` §2; `control/README.md` §5 |
| A2 | Scan head on arrival: POWER IN pins by continuity, then ±15 V from a bench supply limited to 0.5 A; PowerOK and TempOK read back through the scan controller board's STATUS line (issue 551; the RTC4 only if the fallback is used) | S1 | none | none | – | the pins match SCANLAB's sheet; the head's status word reads OK (TempOK bit 6, PowerOK bit 7) before any beam; a word of all ones or all zeros is a stuck line, never "head OK" (*source*: PR 556, `control/xy2-100/README.md` §1, §2.2 and §5.2's FW-9) | `control/README.md` §5 |
| A3 | The head's input lens set to infinity (collimated) for the LINOS lens | S1, and after any work on the head | guide laser only | open | the target | as SCANLAB's manual sets it (*gap*: the method isn't written down; the head came without its manual); A9 confirms it | `process/README.md` §6 |
| A4 | The guide-laser field: the head and the scan controller board talk (GOTO moves, then `ftctl`'s guide-beam squares and calibration grid, PR 556's `xy2-100/README.md` §7; the RTC4 on a borrowed PC only if the board misses its Jan 12 bench gate); field size and distortion on the target at the powder plane | S1 | guide laser only | none (the S1 bench) | the anodized target on its stand (MK-18, or the printed MK-18a, which is labeled "guide laser only") | axes as configured; a ±20 mm square within ±2 % in scale; every point of a 5 × 5 grid within ±0.5 mm of its best fit; the lens axis within ±2 mm of (0, −30) (PR 508, check 1) | `cad/README.md` S1 row; PR 508 |
| A5 | A faint guide spot (the X mirror's gold-looking coating may reflect red poorly) | S1, if needed | guide laser only | open | the target | find the spot with a camera or a sensitive card. **Never switch to the main laser to find it.** If it can't be seen, the alignment burn waits for S2, in the closed box, on the burn plate | `day0/safety-equipment.md` §2, row 3; `process/README.md` §6 |
| A6 | The head's height and level | S1 → S2, and after the head is moved | none | open | – | the head on its mounts (MK-09) as drawn; the real focus comes from A9, not from the eye | `cad/README.md`; README §3.2 |
| A7 | S2's first emission, into the dump (L9) under the window | S2, first step | the 10 % floor (40 W) | closed | the water-cooled dump (L9) on its stand (MK-31), its mouth under the window | the dump's water warms; no fault; the EMISSION lamp lit only while the laser is on ([P-06e](06e-emission-light-signs.md) §3) | `day0/safety-equipment.md` §2, row 5 |
| A8 | The calorimetric power check and the power ladder: power = water flow × heat capacity × temperature rise across the dump | S2; again after a cover-slide change or any beam-path service; monthly | 10 % → 100 % in 10 % steps, then 75, 50, 25 % | closed | the dump (L9) | 100 % gives ≥ 360 W; repeats within ±2 % or ±3 W; the table rises with every step. Monthly: 300 W within ±5 % of the table; more than 10 % off, the laser is suspect (PR 508, checks 4 and 5) | README §3.2 item 4; `control/README.md` §8; PR 508 |
| A9 | The focus ladder (first light): 50 W, 500 mm/s, 5 mm lines at x = 8 mm drawn toward x = 0, one line per plate height from −1 to +1 mm | S2; monthly; after any beam-path service | 50 W | closed | the anodized target plate (MK-18b, 6061) on metal standoffs at the powder plane in the dump's place, or the build plate at FT-0 | the narrowest line gives the focus; no back-reflection bit (STA bit 3) | `control/README.md` §5 step 6 and §8; `ftctl` `commission.focus_ladder` |
| A10 | The back-reflection test: 50 W, the head 30 mm in front of the plate's center | S2 | 50 W | closed | a plate at the powder plane | the back-reflection bit and the laser's Error/Ready output behave as IPG's guide says (*gap*: whether this unit has back-reflection protection is for IPG, with the serial number) | `day0/safety-equipment.md` §2, row 7; `process/README.md` §1.5 |
| A11 | The burned grid for correXion, through the window and the cover slide | S2; after any change to the window stack or the head | low (as PR 508 sets it) | closed | MK-18b's 80 × 80 mm target in the dump's place, or the build plate | 9 × 9 crosses at 5 mm over ±20 mm; after correction, a half-pitch check grid within ±50 µm, RMS ≤ 25 µm (PR 508, check 7) | `process/README.md` §1.2; PR 508 |
| A12 | Telecentricity: a cross at two plate heights 2 mm apart, at r = 10 and 30 mm (r = 50 mm needs the T3 plate) | S2; after the window stack moves | low | closed | MK-18b | k from the shift, within the 0.58–0.86 the design allows; the window stack's center within ±1 mm (*source*: `process/README.md` §6) | `process/README.md` §6 |
| A13 | The galvos' delay test pattern (tracking error) | S2 | low | closed | MK-18b | the delays set so corners and line ends close (*gap*: no numeric mark yet) | `process/README.md` §6 |
| A14 | Reference crosses on the plate margin at the start and end of each build, and the focus check at the start | every build | low | closed | the back half of the plate's margin | drift ≤ 0.15 mm passes; 0.15–0.5 mm: the build stands, the head is checked; over 0.5 mm: the build fails and the head is out of service (PR 508, check 8) | `process/README.md` §6 and §R3.1; PR 508 |
| A15 | The Class 1 check with the LSO: every seam and window measured at full power | after S2, before any build without eyewear | full power | closed (it measures the closed box) | the dump | the LSO's | `day0/safety-equipment.md` §2, row 10 |
| A16 | After beam-path service: the guide spot on the target through the closed path, then A9 (and A8 after a slide or window change) | after P-06b work on the collimator, head, lens, beam tube, window or fiber | guide laser, then 50 W | open, then closed | the target, then MK-18b | as A9; A8 within ±5 % of the table | P-06b §5; the maintenance plan |

**Steps with no emission at all** (A1's status read, A2, A6 and the daily chain proof test) still go in the log:
they are what makes the next emission safe.

## 5. Steps for a closed-box alignment (A7 to A16)

1. **Plan it in the log:** the task's ID, why (commissioning, monthly, after service job SVnnn), the power, and the
   target (§7).
2. **Today's chain proof test has passed** ([P-06a](06a-operating-sop.md) §4.1 step 6), and so has the emission
   light's check ([P-06e](06e-emission-light-signs.md) §3). If either fails, stop.
3. **Fit the target or the dump with the box open, guide laser only.** The key out and in your pocket. Check the
   target: anodized or bead-blasted, at the powder plane, marks planned for the back half (§2 rule 9). Take every
   tool out of the box.
4. **Close the lid,** latch it, check the beam tube is on, and press RESET. SAFETY_OK must come up; if it doesn't,
   find out why before going on.
5. **Until the Class 1 check has passed:** post the NOTICE sign at the strip doors, and everyone in the powder
   enclosure puts on LG1. Tell the LSO before, as agreed (question LSO-L2).
6. **Key in, then run the routine from `ftctl`** (`commission.focus_ladder` and the routines PR 508 adds). The
   EMISSION lamp (the IDEC pilot light and the red tier of the stack light) lights while the laser can emit. Nobody
   reaches for the lid while it is lit (the chain would stop the laser anyway; don't test it that way).
7. **After the last emission:** `ftctl` sends EMOFF; the EMISSION lamp goes out. Key off and out. Leave the dump's
   water running until its outlet is back to its inlet temperature (*estimate*: about a minute).
8. **Open the box** (guide laser only from here), take the target out, and read it: line widths under the
   microscope, crosses against the grid. Put away the eyewear and the sign.
9. **Write the result in the log:** the numbers, pass or fail, and anything that wasn't as expected. A fail stops
   builds until it is understood ([P-06a](06a-operating-sop.md) §7 step 4).

## 6. Steps for an open alignment (guide laser only: A1, A3 to A5, the first half of A16)

1. **Make sure the main laser can't emit:** at S1, the interlock loops are open with no jumpers; from S2 on, the lid
   is open or the beam tube is off, so the chain is open. The EMISSION lamp is dark and `ftctl` shows SAFETY_OK
   low. If the lamp is lit with the box open, stop: the chain or the lamp is wired wrong
   ([P-06e](06e-emission-light-signs.md) §3).
2. **Post the NOTICE sign** at the strip doors whenever the box is open for this work (from S2 on), as for any service
   ([P-06b](06b-service.md) §2).
3. **Switch on the guide laser** as IPG's manual for this unit says (*gap*: the manual comes with the laser; the
   guide laser's class and power are question LSO-V2). Watch the spot on the target, or on a phone or USB camera
   pointed at the target, not along the beam.
4. **Adjust only what the task names** (the input lens, the target's position). Nothing in this procedure moves the
   collimator, the fiber or the head's mirrors.
5. **Switch the guide laser off** when done, and log the task (§7).

## 7. Records

- **The alignment log** ([`forms/alignment-log.csv`](forms/alignment-log.csv)): one row per task done, with the date,
  the task's ID, the stage, why, the laser and its power, open or closed, the target, whether eyewear was worn and
  the sign posted, who aligned, the second person, whether the LSO was there or told, the result in numbers, pass or
  fail, and what was different from this procedure. It is a machine record, so it holds initials, not names, and the
  filled log stays with the lab ([P-06c](06c-training-records.md) §4).
- **The numbers that matter later** also go where the build reads them: the power table into `ftctl`'s configuration,
  the correction file (`config.Scan.correction_file`), the focus into the build start (P-07d's per-disc setting).
- **A failed check** also gets a downtime-log row (`desktop-lpbf/reliability/downtime-log.csv`) if it stops builds.

## 8. Training for alignment (level L)

In short (the checklist is P-06c §3): this procedure read and initialed; BYU's laser safety course as the LSO directs
(question LSO-O3); the beam path walked through on the machine with the box open and the laser off; the guide-laser
tasks (A3 to A5) done twice with a trainer; each closed-box task (A8, A9, A11, A12, A14) done once with a trainer
before doing it alone; and the emergency steps for a suspected exposure ([P-06a](06a-operating-sop.md) §9.3). The
LSO signs the person onto the authorized-user list for alignment (question LSO-T1). The records are P-06c's training
record, with level L rows.

## 9. What this draft doesn't settle

- The guide laser's class and power, and how to switch it on: IPG's manual for this unit (*gap*; question LSO-V2).
- How to set the head's input lens to infinity: SCANLAB's manual for this 2003 head (*gap*).
- A numeric pass mark for the galvos' delays (A13) (*gap*).
- Whether the LSO wants to be there for S2's first light, the first burned grid and the Class 1 check, or only told
  (question LSO-L2).
- PR 508's pass marks are quoted as that PR's branch had them on 2026-12-17; check them when it merges.
