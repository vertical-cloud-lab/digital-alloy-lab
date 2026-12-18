# P-06d Alignment procedure: the beam path, the scan field, the focus and the power

> **DRAFT for review with the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18 (issue 491),
> revised after the independent review, for the `now` machine: the scan controller board (issue 551) drives the head
> and gates the laser in place of the Windows PC and its RTC4.
> Written for the LSO's request of 2026-12-16 (by e-mail), which asked for written alignment procedures, alignment
> training and its records, an emission light and signage, and lockout/tagout where maintenance has a shock hazard.
> Training for this procedure is level L in [P-06c](06c-training-records.md); the records are
> [`forms/alignment-log.csv`](forms/alignment-log.csv) and P-06c's training record. The emission light and the signs
> are [P-06e](06e-emission-light-signs.md); lockout is [P-06f](06f-lockout-tagout.md). Posted with the SOP in the wall
> holder by the strip doors (parts.csv S11). Reviewers: the LSO (all of it; questions LSO-L1 to LSO-L7 in
> [`questions-ehs-lso.md`](questions-ehs-lso.md)).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. What gets aligned on FT-1, and what doesn't

**The beam path** (*source*: README §3.2 and §3.7; `process/README.md`):
the 400 W, 1070 nm fiber laser (IPG YLR-400-SM-EOS, L1) → its fiber and collimator, bolted to the scan head's input →
the hurrySCAN head (L3, 2003 galvos, with an adjustable input lens and a goniometer-adjustable input mirror) → the
LINOS f-theta lens (L4; EFL 254.4 mm, working distance 296.2 mm) → the beam tube (MK-10) → the window stack (MK-02:
window L8b and the cover slide) → the plate at the powder plane, inside the closed 304 stainless box (E1).

**There is no free-space path to align at power.** The fiber ends in a collimator bolted to the head, so the beam
can't be steered by hand between them, and FT-1 has no mirror outside the head (*source*:
`day0/safety-equipment.md` §2, row 4). Alignment on FT-1 means setting and checking seven things:

| | What | How it can be off | Set or checked by |
|---|---|---|---|
| a | the head's input lens | not at infinity (collimated), which moves the focus with the LINOS lens | the head's setting at S1; the focus ladder (A9) confirms it |
| b | the head's height, level and tilt over the plate | the focus misses the powder plane; the field tilts; a tilt the wrong way, or about the wrong pivot, sends more of the plate's return into the fiber (README §3.2) | the head's mounts (MK-09) as drawn; the tilt's sign and pivot with the guide laser (A6); the focus ladder (A9) finds the real focus |
| c | the scan field's scale, center and distortion | the correction file is wrong, or the window shifts field points (up to 0.5 mm, *model*) | the guide-laser field at S1 (A4); the burned grid at S2 (A11) |
| d | telecentricity k | the window stack's center is off by more than ±1 mm | the crosses at two plate heights (A12) |
| e | power at the plate against the setpoint | the laser, the window or the cover slide loses power | the calorimetric check and the power ladder (A8) |
| f | the galvos' delays and drift | the 2003 galvos lag or drift | the delay pattern (A13); the drift test, monthly (A14); a drift check every build is a *gap* (A14) |
| g | the head's input mirror (goniometer-adjustable; README §3.2) | it sends the beam into the galvos off center or at an angle: clipped on the water-cooled aperture or a mirror, or a shifted field (*estimate*) | left as found, never adjusted by us; the guide-laser field (A4) and the burned grid (A11) would show it off, and then SCANLAB's method applies (*gap*: the head came without its manual) |

**Never aligned by us:** the fiber end, the collimator's inside and the laser's inside (IPG only, P-06b §1); the
scan head's input mirror and its galvo mirrors (SCANLAB, or the head is replaced; row g).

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
   the powder enclosure wears the LG1 eyewear (parts.csv S2, OD 7+ at 950–1080 nm), and the NOTICE sign (S10) is
   posted at the strip doors (*source*: `day0/safety-equipment.md` §1; [P-06e](06e-emission-light-signs.md) §4).
5. **The person aligning holds the key:** in their pocket while the box is open, in the switch only while they run a
   closed-box emission (*source*: PR 266's `safety.md` §12 item 7, "key held by the person aligning").
6. **Two people** in the room for every closed-box emission until the Class 1 check has passed, and for any task with
   a lockout (*estimate*; question LSO-L2 asks whether the LSO wants to be one of them for first light).
7. **Look at the spot, never along the beam.** Even with only the guide laser on, don't look into the collimator, the
   head's aperture, the lens or a fiber end (*source*: P-06b §2). View the spot on a target, through a camera if
   it's faint.
8. **Nothing shiny in the beam path.** Take off watches and rings, and keep tools, mirrors and polished parts off the
   path and out of the box while aligning. Targets are anodized or bead-blasted (MK-18, MK-18b), never polished
   (*source*: `process/README.md` §6; README §3.2).
9. **No vector within 15 mm of (0, −30); build marks on the back half of the margin.** (0, −30) is the lens axis,
   where `Scan`'s offsets put it. Every vector of the main laser stays 15 mm or more from it along its whole length,
   a cross's arms included: there the plate faces the lens, and a polished plate on the axis returns 276 W of 400 W
   into the fiber (*model*; *source*: `control/README.md`, the back-reflection rules, `BackReflection.r_min_mm`). On a
   build plate, marks go on the back half of its margin (y > 0), never on its front 5 mm, which lies nearer than
   15 mm to the axis: from there up to about 256 W of a polished plate's 342 W return lands on the scan mirrors at
   full power (*model*, `process/README.md`, round 3's short answer, "Back-reflection: keep the beam off the plate's
   front strip"). The guide laser may go anywhere (A4, A6).
10. **Never park the beam,** on a plate or in the dump. Into the dump it circles the dump's center (A7), never at
    galvo zero, which is the lens axis. `ftctl` refuses marks slower than 100 mm/s (`min_speed_mm_s`), and the
    board's firmware is specified to refuse zero- and near-zero-length marks (FW-5): a still beam digs a keyhole that
    returns 40–150 W into the fiber (*model*; *source*: `control/README.md`, the back-reflection rules;
    `process/README.md` §1.4).
11. **Every alignment goes in the alignment log** ([`forms/alignment-log.csv`](forms/alignment-log.csv)), with its
    result, before the machine runs a build again (§7).
12. **Only the scan controller board gates the beam,** with its three permits made: P1 (the trace O₂ analyzer's
    relay and the sample valve's coil), P2 (the host's heartbeat on IN4; *gap*: neither `ftctl` nor PR 556 sends it
    yet) and P3 (the dwell limit, rule 13) (*source*: `control/scan-controller/design/spec.md`, the permit table).
    Never a function generator, a jumper or a wire on the laser's modulation input.
    - **At S2 nothing can make P1:** neither the analyzer nor the sample valve is there. From FT-0 the valve opens
      only once G6 reads under 1.5 % O₂, and the G6 cut leaves nothing to read (*source*: `cad/README.md` S2;
      `supervisor.py`). In air the analyzer's relay holds P1 off in any case.
    - **Until the LSO answers LSO-L4,** a closed-box task makes P1 only with an LSO-approved test plug on IN1/IN2,
      labeled "P1 BYPASS: commissioning only" (*gap*: the plug isn't built). It goes in and comes out only under
      P-06f's lockout for the board's cables ([P-06f](06f-lockout-tagout.md) §4), and every row of the log says
      whether it was in (`permit_bypass`). That lockout locks E2, which turns off the room O₂ monitor (P-06f E6):
      from FT-0 on, shut and bleed the argon (E8) before E2 is locked (*estimate*).
    - **Before any build it comes out, and is checked out:** its fitting and its removal are rows of their own in the
      log (§7), and before each build, with the box in air, the log's last row shows it out and the board reports P1
      not made ([P-06a](06a-operating-sop.md) §4.2 step 9; *gap*: `ftctl` doesn't show the board's permits yet).
    - **The RTC4 fallback** (only if the board misses its Jan 12 bench gate) has no permits: this procedure needs a
      revision before it is used (*gap*).
13. **Short gates.** The board ends any single gate-on after about 100 ms (75–134 ms; 324–574 ms with JP2) and
    latches its permit off (*model*: `control/scan-controller/README.md`, the simulations). Every list for a task
    here breaks its emission into gate-on segments of 50 ms or less (*estimate*; no good program on the Ø40 bed holds
    the gate past 50.2 ms, *source*: `design/spec.md`, P3), with the gate off between them: one loop of the dump
    circle is 31 ms (Ø10 mm at 1000 mm/s, *model*). A8's power is the dump's heat divided by the duty, the fraction
    of the time the gate was on (PR 508's `calorimetric_power`). JP1 (SERVICE) is off for any emission, and JP2 is
    off unless the T3 bed is in ([P-06f](06f-lockout-tagout.md) §4).
14. **PERMIT RESET only when you know why the permit is off.** The board's permit starts off at power-up and drops
    when any permit is lost; it sets again only on PERMIT RESET, and only while every permit holds (*source*:
    `design/spec.md` §3a, the latch). At power-up, press it as §5 step 6 says. After a drop, find the cause in the
    board's report (which permit, FW-12) and log it before pressing it (question LSO-L5).
    - **Until a panel button is wired to J9,** PERMIT RESET is SW2 inside the board's box, and P-06f §4 opens that
      box only with E2 locked out, which turns the board off. So no closed-box task can run until J9 has its button
      or the LSO agrees another way (*gap*: no parts list or station has the button,
      [P-06e](06e-emission-light-signs.md) §7 finding 3; question LSO-L5).

## 3. Who may align

- **Level L (alignment) only** ([P-06c](06c-training-records.md) §2): a level B operator who has done this
  procedure's training and is on the LSO's authorized-user list for alignment.
- **Before S2, nobody can have level L:** it needs level B, and level B's supervised builds need an aligned machine.
  So the LSO authorizes the named commissioning team for A1 to A16, in writing, before S2, and says whether they need
  a baseline eye exam (question LSO-L7; P-06c §2, "The first alignment team").
- **The first time each task is done on FT-1** (S1's checks, S2's first light, the burned grid, the Class 1 check),
  the commissioning team does it together, and the LSO is told before (*estimate*; whether the LSO wants to be there
  is question LSO-L2).
- **A10 (the back-reflection test) and A15 (the Class 1 check)** are done only by a trainer, with the LSO there.
  Level L trains the other closed-box tasks, A7 to A9 and A11 to A14 (question LSO-L7; P-06c §2).
- **Service with the box open on the guide laser only** (target swaps, the guide-spot check after service) is level L,
  which includes level C ([P-06c](06c-training-records.md) §2); the box is open, so [P-06b](06b-service.md)'s rules
  apply as well.

## 4. The alignment tasks

"Box" says where it runs: **open** (guide laser only, §2 rule 1) or **closed** (§2 rule 2). "Gate" says what gates
the main laser: **none** (no emission, or the guide laser only) or **the board** (the scan controller board with its
permits made, §2 rule 12; at S2, P1 by the test plug). Every gated task runs in gate-on segments of 50 ms or less
(§2 rule 13), with every vector 15 mm or more from the lens axis (§2 rule 9). Pass marks marked "PR 508" are the
commissioning run's (issue 489, PR 508, still open on 2026-12-17); use the merged numbers once it merges.

| ID | Task | When | Laser | Gate | Box | The beam ends on | Pass | Source |
|---|---|---|---|---|---|---|---|---|
| A1 | No-emission check on arrival: status, hours, fault log; the guide laser through the collimator (`ABN`, §6 step 3) | day 0 | guide laser only | none | none (the laser on its crate or the bench) | a card at arm's length, the collimator pointed down at the floor and away from people | the guide laser lights with the interlock loops open; `RSN`, `RET`, `STA` read over RS-232; the laser's PS Active and Emission ON outputs read low with the loops open, and each lamp and tier lights from a 24 V bench supply ([P-06e](06e-emission-light-signs.md) §3) | `execution-plan.md` §1.2; `control/README.md` §5 |
| A2 | Scan head on arrival: POWER IN pins by continuity, then ±15 V from a bench supply limited to 0.5 A; PowerOK and TempOK read back through the scan controller board's STATUS line (issue 551; the RTC4 only if the fallback is used); the X and Y mirrors' positions before the lens's first surface, measured with the laser off | S1 | none | none | none | – | the pins match SCANLAB's sheet; the head's status word reads OK (TempOK bit 6, PowerOK bit 7) before any beam; a word of all ones or all zeros is a stuck line, never "head OK" (*source*: PR 556, `control/xy2-100/README.md` §1, §2.2 and §5.2's FW-9). The mirror positions logged against CAD v2's 27.5 and 57.9 mm (*estimate*): the lens's 52.6 and 19.6 mm ghost foci must stay 3 mm or more off the mirrors | `control/README.md` §5; `process/README.md` §6 |
| A3 | The head's input lens set to infinity (collimated) for the LINOS lens | S1, and after any work on the head | guide laser only | none | open | the target | as SCANLAB's manual sets it (*gap*: the method isn't written down; the head came without its manual); A9 confirms it | `process/README.md` §6 |
| A4 | The guide-laser field: the head and the scan controller board talk (GOTO moves, then `ftctl`'s guide-beam squares and calibration grid, PR 556's `xy2-100/README.md` §7; the RTC4 on a borrowed PC only if the board misses its Jan 12 bench gate); field size and distortion on the target at the powder plane | S1; again after work on the board ([P-06f](06f-lockout-tagout.md) §4) | guide laser only | none | none (the S1 bench); open, in the machine | the anodized target on its stand (MK-18, or the printed MK-18a, which is labeled "guide laser only") | axes as configured; a ±20 mm square within ±2 % in scale; every point of a 5 × 5 grid within ±0.5 mm of its best fit; the lens axis within ±2 mm of (0, −30) (PR 508, check 1) | `cad/README.md` S1 row; PR 508 |
| A5 | A faint guide spot (the X mirror's gold-looking coating may reflect red poorly) | S1, if needed | guide laser only | none | open | the target | find the spot with a camera or a sensitive card. **Never switch to the main laser to find it.** If it can't be seen, the alignment burn waits for S2, in the closed box, on the burn plate | `day0/safety-equipment.md` §2, row 3; `process/README.md` §6 |
| A6 | The head's height and level; if it is tilted (1°, a proposal), the tilt's sign and pivot, before any emission | S1 → S2, and after the head is moved | none; the guide laser for the tilt check | none | open | for the tilt check: a card on the plate, a card 50 mm above it, and a card where galvo zero lands (over the nozzle) | the head on its mounts (MK-09) as drawn; the real focus comes from A9, not from the eye. Tilted: a digital angle gauge on the head's mounting face reads it falling toward the nozzle; with one galvo command held, the offset between the spots on the plate's card and the raised card grows by 0.87 mm at 1° (2.6 mm at 3°), and never shrinks; at galvo zero the spot moves 0.24 mm toward −y (0.73 mm at 3°), not about 6 mm toward +y, which means the head turned about its seat (*model*) | README §3.2 (the tilt, and arrival check 6); `cad/README.md` |
| A7 | S2's first emission, into the dump (L9) under the window | S2, first step | the 10 % floor (40 W) | the board | closed | the water-cooled dump (L9) on its stand (MK-31), its mouth under the window: the beam circles the dump's center (PR 508's Ø10 mm circle at (0, 0), 1000 mm/s), one loop (31 ms) a gate with the gate off between loops (§2 rule 13; *gap*: PR 508's `dump_circle_layer` chains about 32 loops into one gate of about 1 s), gated by the board; never with the head parked or unpowered, never at galvo zero (0, −30) | the dump's water warms; no fault; amber at LASER START; the EMISSION lamp lit from EMON to EMOFF, and dark with the chain open ([P-06e](06e-emission-light-signs.md) §3); the stack light seen from the strip doors and the red lamp through LG1 eyewear, with the LSO (P-06e §2; question LSO-S2) | `day0/safety-equipment.md` §2, row 5; PR 508 |
| A8 | The calorimetric power check and the power ladder: power = water flow × heat capacity × temperature rise across the dump ÷ the gate's duty (§2 rule 13) | S2; again after a window change or any beam-path service; monthly. Not after each cover-slide change: while slides are changed every build, each used slide is measured instead (PR 508's slide check; PR 508 also re-checks 300 W after any slide change, which would then be every build, *gap*) | 10 % → 100 % in 10 % steps, then 75, 50, 25 % | the board | closed | the dump (L9), the beam circling its center as in A7, in gate-on segments of 50 ms or less (*gap*: PR 508's ladder holds the gate on for 5 s lists) | 100 % gives ≥ 360 W; repeats within ±2 % or ±3 W; the table rises with every step. Monthly: 300 W within ±5 % of the table; more than 10 % off, the laser is suspect (PR 508, checks 4 and 5) | README §3.2 item 4; `control/README.md` §8; PR 508 |
| A9 | The focus ladder (first light): 50 W, 500 mm/s, 5 mm lines at x = 8 mm drawn toward x = 0, one line per plate height from −1 to +1 mm in 0.5 mm steps | S2; monthly; after any beam-path service | 50 W | the board | closed | the anodized target plate (MK-18b, 6061) on metal standoffs or the flat-cut MK-18a (never the printed one), at the powder plane in the dump's place; from FT-0, a retired Ø40 disc in the bore ([P-07d](07d-substrate-disc.md)), never a disc for a build: the lines at x = 8 mm, y −3 to +3 mm cross its build area (§2 rule 9). Until the piston stage (M2) comes at FT-1, one plate height a run: five runs, the shims under the target changed with the box open and the key out, each run's line at its own y (*gap*: `focus_ladder` steps the piston; question LSO-L4) | the narrowest line gives the focus; no back-reflection bit (STA bit 3) | `control/README.md` §5 step 6 and §8; `ftctl` `commission.focus_ladder` |
| A10 | The back-reflection test: 50 W, the head 30 mm in front of the plate's center; a trainer only, with the LSO there (§3) | S2 | 50 W | the board | closed | a bead-blasted plate at the powder plane, on metal standoffs or the flat-cut MK-18a | the back-reflection bit and the laser's Error/Ready output behave as IPG's guide says (*gap*: whether this unit has back-reflection protection is for IPG, with the serial number) | `day0/safety-equipment.md` §2, row 7; `process/README.md` §1.5 |
| A11 | The burned grid for correXion, through the window and the cover slide: PR 508's 73 crosses (a 9 × 9 grid at 5 mm over ±20 mm, less the 8 that would reach into the 15 mm keep-out), 50 W at 1000 mm/s | S2; after any change to the window stack or the head | 50 W (as PR 508 sets it) | the board | closed | MK-18b's 80 × 80 mm target on metal standoffs or the flat-cut MK-18a (never the printed one), in the dump's place; not the Ø40 build plate, which the grid's corners overrun (29 mm from its center) | after correction, a check grid of 60 crosses at half pitch within ±50 µm, RMS ≤ 25 µm (PR 508, check 7). Not PR 556's grid: 12 of its 113 points lie within 15.6 mm of the lens axis (*model*) | `process/README.md` §1.2; PR 508 |
| A12 | Telecentricity: a cross at two plate heights 2 mm apart, at r = 20, 30 and 50 mm from the lens axis along +y, so at (0, −10), (0, 0) and (0, +20) (*estimate*; r = 10 mm lies inside the keep-out) | S2; after the window stack moves | 50 W (*estimate*, as A9) | the board | closed | MK-18b on metal standoffs or the flat-cut MK-18a (never the printed one); the second height by shims, with the box open and the key out | each cross shifts along the radius (along y here) by 2 mm × k × r / 254.4 mm: 0.09–0.14, 0.14–0.20 and 0.23–0.34 mm for k = 0.58–0.86 (*model*); k from the shift, within the 0.58–0.86 the design allows; the window stack's center within ±1 mm (*source*: `process/README.md` §6) | `process/README.md` §6 |
| A13 | The galvos' delay test pattern (tracking error) | S2 | 50 W (*estimate*, as A9) | the board | closed | MK-18b on metal standoffs or the flat-cut MK-18a (never the printed one) | the delays set so corners and line ends close (*gap*: no numeric mark yet) | `process/README.md` §6 |
| A14 | The drift test: a "+" at (0, 0), (±12, +12) and (±12, −2), all 30 mm or more from the lens axis; after a 30 min warm-up, a 4 h build list with the laser off and the chilled water on (from FT-0, the plate at 200 °C under argon); then a "×" at the same centers. The person aligning stays with the machine while the key is in (§2 rule 5) | S2 or FT-0; monthly; after any service on the head | 50 W (*estimate*, as A9; PR 508 sets none) | the board | closed | a bare MK-18b on metal standoffs or the flat-cut MK-18a at S2; from FT-0, a black-anodized Ø40 disc in the bore at the powder plane | each "×" within 0.15 mm of its "+" (under a microscope, ±10–20 µm); 0.15–0.5 mm: re-run after a 1 h warm-up, and check the chilled water and the room; over 0.5 mm: the head is out of service until it passes (PR 508, check 8). A check every build is a *gap*: it needs a witness mark the end of a build can reach (a CAD change and a field exception in `ftctl`), or the layer camera, which is cut | `process/README.md` §6 and §R3.1; PR 508 |
| A15 | The Class 1 check with the LSO: every seam and window measured at full power; a trainer only, with the LSO there (§3) | after S2, before any build without eyewear | full power | the board | closed (it measures the closed box) | the dump, the beam circling its center as in A7; beyond it, only where the LSO asks (the field's edge, a plate, the worst seams), moving and outside the keep-out (§2 rules 9 and 10), in gate-on segments of 50 ms or less (question LSO-L6) | the LSO's | `day0/safety-equipment.md` §2, row 10 |
| A16 | After beam-path service: the guide spot on the target through the closed path, then A9 (and A8 after a window change) | after P-06b work on the collimator, head, lens, beam tube, window or fiber | guide laser, then 50 W | none, then the board | open, then closed | the target, then MK-18b on metal standoffs or the flat-cut MK-18a | as A9; A8 within ±5 % of the table | P-06b §5; the maintenance plan |

**Steps with no emission at all** (A1's status read, A2, A6's height and level) still go in the log: they are what
makes the next emission safe.

## 5. Steps for a closed-box alignment (A7 to A16)

1. **Plan it in the log:** the task's ID, why (commissioning, monthly, after service job SVnnn), the power, and the
   target (§7). Also the gate: the board, with the P1 test plug in or out (§2 rule 12), JP1 and JP2 (§2 rule 13),
   the firmware version, build id and limits hash the board reports (FW-13), and the correction file in use.
2. **Today's chain proof test has passed** ([P-06a](06a-operating-sop.md) §4.1 step 6), and so has the emission
   light's check ([P-06e](06e-emission-light-signs.md) §3). If either fails, stop.
3. **Fit the target or the dump with the box open, guide laser only.** The key out and in your pocket. Check the
   target: anodized or bead-blasted, on metal standoffs or the flat-cut MK-18a (never the printed MK-18a, labeled
   "guide laser only"), at the powder plane or the run's shim height, and every mark 15 mm or more from the lens axis
   (§2 rule 9). Take every tool out of the box.
4. **Check the cooling before the key goes in:** the chiller running, the dump's flow read on its flowmeter (L9) and
   logged when the dump is the target, and the head's flow switch made (`ftctl` shows WATER_OK; without it the
   supervisor stops on COOLING_FAULT) (*source*: parts.csv L9 and L11; io-list H-03; `supervisor.py`).
5. **Until the Class 1 check has passed:** post the NOTICE sign at the strip doors, and everyone in the powder
   enclosure puts on LG1. Tell the LSO before, as agreed (question LSO-L2).
6. **Close the box and arm, in this order,** with `ftctl` running (*source*: `supervisor.py` `arm()`;
   [P-06e](06e-emission-light-signs.md) §2):
   - close the lid, latch it, and check the beam tube is on;
   - key in and on, then press SAFETY RESET. SAFETY_OK must come up; if it doesn't, find out why before going on;
   - press LASER START: the amber tier lights (*gap*: the `now` station has no LASER START yet,
     [P-06e](06e-emission-light-signs.md) §7 finding 3);
   - `arm()` then sends EMON: the EMISSION lamp (the IDEC pilot light and the red tier of the stack light) lights, and
     stays lit until EMOFF. Nobody reaches for the lid while it is lit (the chain would stop the laser anyway; don't
     test it that way);
   - press the board's PERMIT RESET (§2 rule 14) and check that the board reports its permit set (*gap*: `ftctl`
     neither asks for it nor shows it yet);
   - run the routine from `ftctl` (`commission.focus_ladder` and the routines PR 508 adds; *gap*: `ftctl` can't run at
     S2 as configured, question LSO-L4).
7. **After the last emission:** `ftctl` sends EMOFF; the EMISSION lamp goes out. Key off and out. Leave the dump's
   water running until its outlet is back to its inlet temperature (*estimate*: about a minute).
8. **Open the box** (guide laser only from here), take the target out, and read it: line widths under the
   microscope, crosses against the grid. Put away the eyewear and the sign.
9. **Write the result in the log:** the numbers, pass or fail, and anything that wasn't as expected. A fail stops
   builds until it is understood ([P-06a](06a-operating-sop.md) §7 step 4).

## 6. Steps for an open alignment (guide laser only: A1, A3 to A5, A6's tilt check, the first half of A16)

1. **Make sure the main laser can't emit:** at S1, the interlock loops are open with no jumpers; from S2 on, the lid
   is open or the beam tube is off, so the chain is open. The EMISSION lamp is dark and `ftctl` shows SAFETY_OK
   low. If the lamp is lit with the box open, stop: the chain or the lamp is wired wrong
   ([P-06e](06e-emission-light-signs.md) §3).
2. **Post the NOTICE sign** at the strip doors whenever the box is open for this work (from S2 on), as for any service
   ([P-06b](06b-service.md) §2).
3. **Switch on the guide laser** with `ABN` over the laser's RS-232 link, and off with `ABF` (*source*: io-list L-07
   and L-15: the guide laser is switched over RS-232, not by the 24-pin inputs). `ftctl` has no command for it yet:
   its driver has `guide()` (`hw/ipg.py`), but nothing calls it, and `arm()`'s `configure()` sends `ABF` (*gap*).
   Until it has one, use a serial terminal on the Pi at A1's settings (57,600 8N1, CR-terminated, as
   `control/README.md` quotes IPG's guide; check this unit's), with `ftctl` closed so that one program has the port,
   and type only `ABN`, `ABF`, `STA`, `RET`, `RSN` and `RFV`. The same link takes `EMON`, so use it only with the
   chain open (step 1): a laser whose supply is off can accept `EMON` and still not emit (*source*: `hw/ylr_ac.py`).
   The guide laser's class and power are question LSO-V2 (*gap*: IPG's manual for this unit). Watch the spot on the
   target, or on a phone or USB camera pointed at the target, not along the beam.
4. **Adjust only what the task names** (the input lens, the target's position, the head on its mounts for A6).
   Nothing in this procedure moves the collimator, the fiber, the head's input mirror or its galvo mirrors (§1).
5. **Switch the guide laser off** when done, and log the task (§7).

## 7. Records

- **The alignment log** ([`forms/alignment-log.csv`](forms/alignment-log.csv)): one row per task done, with the date,
  the task's ID, the stage, why, the laser and its power, open or closed, the target, the gate source, whether the P1
  test plug was in, JP1 and JP2, the board's firmware version (with its build id and limits hash), the correction
  file, whether the cooling was checked, whether eyewear was worn and the sign posted, who aligned, the second person,
  whether the LSO was there or told, the result in numbers, pass or fail, and what was different from this procedure.
  The P1 test plug's fitting and removal are rows of their own (task ID `P1-IN` or `P1-OUT`, with the service job's
  ID). It is a machine record, so it holds initials, not names, and the filled log stays with the lab
  ([P-06c](06c-training-records.md) §4).
- **The numbers that matter later** also go where the build reads them: the power table into `ftctl`'s configuration,
  the correction file (`config.Scan.correction_file`), the focus into the build start (P-07d's per-disc setting).
- **A failed check** also gets a downtime-log row (`desktop-lpbf/reliability/downtime-log.csv`) if it stops builds.

## 8. Training for alignment (level L)

In short (the checklist is P-06c §3): this procedure read and initialed; BYU's laser safety course as the LSO directs
(question LSO-O3); the beam path walked through on the machine with the box open and the laser off; the guide-laser
tasks (A3 to A5, and A6's tilt check) done twice with a trainer; each closed-box task (A7 to A9 and A11 to A14) done
once with a trainer before doing it alone, and A10 and A15 only by a trainer, with the LSO there (§3); and the
emergency steps for a suspected exposure ([P-06a](06a-operating-sop.md) §9.3). The LSO signs the person onto the
authorized-user list for alignment (question LSO-L1); before S2, the LSO authorizes the named commissioning team
instead (question LSO-L7). The records are P-06c's training record, with level L rows.

## 9. What this draft doesn't settle

- The guide laser's class and power: IPG's manual for this unit (*gap*; question LSO-V2). A guide-laser command in
  `ftctl`, in place of the serial terminal (§6 step 3) (*gap*).
- How to set the head's input lens to infinity, and how its input mirror is set if A4 or A11 shows it off: SCANLAB's
  manual for this 2003 head (*gap*).
- A numeric pass mark for the galvos' delays (A13) (*gap*).
- Whether the LSO wants to be there for S2's first light, the first burned grid and the Class 1 check, or only told
  (question LSO-L2).
- PR 508's pass marks are quoted as that PR's branch had them on 2026-12-17; check them when it merges.
- The beam's gate before the gas exists: the P1 test plug (not built) or another way, and the gate for the laser's
  30-day check (question LSO-L4). The RTC4 fallback has no permits (§2 rule 12).
- `ftctl` at S2: it would fault on the missing thermocouples, the room monitor and G6 (cut), S2's state has no marked
  bed, the focus ladder steps a piston that S2 and FT-0 don't have, and the board's limits need a field box for the S2
  targets (FW-7) (question LSO-L4).
- PERMIT RESET: a panel button on J9, `ftctl` asking for it and showing the permit, and the host's heartbeat on IN4
  (question LSO-L5; [P-06e](06e-emission-light-signs.md) §7 finding 3).
- PR 508's routines in gate-on segments of 50 ms or less (its power ladder holds the gate on for 5 s lists), with the
  duty in its calorimetric power (§2 rule 13).
- The Class 1 check's positions and duty beyond the dump (A15; question LSO-L6).
- A drift check every build (A14): a witness mark the end of a build can reach (a CAD change and a field exception in
  `ftctl`), or the layer camera, which the cut of the layer camera and its port windows removes (PR 508 §8).
- PR 556's calibration grid: 12 of its 113 points lie within 15.6 mm of the lens axis, (0, −30) among them (*model*);
  A11 uses PR 508's 73 crosses until it filters them.
