# FT-1 audit, Dec 26 (1 of 8): does the design agree with itself?

Issue 660. Audited 2026-12-28 and 29 (UTC) on PR 294 (`499a3a4`) and thirteen open branches, by merging them in a scratch
worktree under `/tmp` (nothing merged or pushed) and comparing every part, dimension, connector, wire, setpoint and
price that two places state differently. Nothing here was measured on hardware. No design file, order or other PR
was edited. The first run stopped at 02:27 UTC on Dec 29 when its allowance ran out; a retry run carried on from
its last push, and what it added or corrected is marked "retry run" (C-16, C-38 to C-45, the nine PRs outside the
list, three design-of-record commits).

**Is this part of FT-1 ready for the Jan 4 orders and machining? Ready after named changes.** No finding stops
the orders outright. Of the 79 made pieces, the deck plate has to be redrawn first (its stud holes fit neither box as
the shop file draws them) and the ones drawn for the old piston wait on the piston's layout; the rest can be
machined as planned. The named changes:

- **Before ordering on Jan 4:** regenerate the list from a corrected ledger; decide whether the Wiegmann's feet
  stay or come off before the frame is ordered (eight of the frame's cuts change by 2 to 3 mm if they stay), and check five things
  on the box when it lands (about Dec 30); choose the piston's layout before the bench, screw and rails are ordered; read the
  laser's inlet and its collimator's label before the cord and the dump lens are ordered; order board round 6 as
  soon as it is final, since only it can test the scan head inside its return window; add the PERMIT RESET
  button and the heartbeat's parts; decide whether to buy the percent-oxygen transmitter or carry the software
  change that runs without it.
- **Before machining (Jan 4-6):** cut no box hole from today's programs (the door program would land 15 to 23 mm
  off on the Wiegmann's door), no deck plate with the shop file's stud holes and no long beam tube; answer the
  machining vendor on the MK-05 discs.
- **Before the laser is first connected or fired (no order waits on these):** measure the laser's gate input
  before the board or a generator is plugged into it; write the one power check the dump, the board and the
  firmware all allow; regenerate the build programs and set the 30 mm keep-out; correct the Laser Safety Officer
  sheet; add the ±15 V step.

## The five findings that matter most

1. **The box that is coming is not the box the machine is drawn around, and nothing in the build folder says
   so.** A Wiegmann SSN4161208 arrives about Dec 30; every file under `fast-track/` still describes the Saginaw.
   The repo did fit this exact box into FT-1's model on Dec 12, from its maker's CAD file, in an option study
   outside the build folder; I measured the same file again with my own code. The body, the wall (1.88 mm) and
   the floor studs' positions are the same, so most of the design carries over. Four things do not:
   - It has no holes in its back and stands on four feet that look welded on. The frame is drawn for a box
     screwed through its back to rails 10.50 in. apart. Decide before the frame is ordered on Jan 4: the feet
     come off, or the box rides 3.2 mm higher and eight of the frame's cuts change by 2 to 3 mm.
   - Its door is about 30 mm smaller each way and closes with clamps. The shop's door program measures from the
     door's corner: run as posted, it bores the window 15 to 23 mm off the beam.
   - Its floor studs' collars stand 25.4 mm high, not 12.7, and the shop file's deck plate has 5.5 mm stud holes
     that fit neither box.
   - Its door sits 0.8 mm lower, which changes the cover-slide holder cover and the long beam tube by that much.

   The hole list needs reconciling too: 15 of the 41 programmed features are for the camera and lights that were
   deferred, and the four gas ports the gas design needs are in no program. The one drawing that places the
   relief's hole puts it on the door's gasket, on either box (C-01, C-20, C-37).
2. **The piston that was chosen has no drawings and does not fit under the box.** The plan is a ball-screw piston
   built at BYU. The CAD and shop files still carry the Zaber stage that was not bought, the only fit check says
   the drive is too long for the space under the box (by 85 to 157 mm, depending on the screw), and nothing that
   seals the rod where it leaves the box is on order. The bench, frame, screw and rail lines of the Jan 4 list all
   depend on how this is solved (C-13, C-04, C-06).
3. **Nothing that fires the laser can run as written, and two of the plans could hurt the used laser.** The
   first full-power check is written five ways. Two scan a 10 mm circle into the dump and one rasters a 10 mm
   square; the dump that was bought takes the beam through a 6 mm lens, so the circle would put 73 to 100 % of
   the power on the lens's rim and holder. Two park the beam, which the scan controller refuses, and the
   controller caps power at 300 W, below the 360 W pass mark. A version that fits all of them exists (a 0.5 mm
   circle at 200 mm/s, gated in bursts of 49 ms). The same controller refuses all four committed programs: both first-light ladder
   programs for power, and 216 to 298 of the first coupons' 500 layers. And the process plan keeps every line
   above 50 W at least 30 mm from the lens axis until the head is tilted, to keep reflected light out of the
   laser's fiber, while the software enforces 15 mm: about half of what the two ladder programs and the first
   coupons burn, and an eighth of the T3 bars, is inside the 30 mm. And nothing is drawn to hold the dump or its lens: the only stand in the repo is for the dump that
   was not bought, and the stand and lens holder asked for on Dec 19 (drawn by Jan 6, made by Jan 11) are on no
   branch. The rest is writing and regenerating, due before the laser first runs at power (about Jan 13), with
   nothing to order unless the answer to the keep-out is a tilt mount (C-08, C-21, C-22, C-32).
4. **The Jan 4 order list is stale.** As it stands, or regenerated today, it orders the old revision of the scan
   controller board, a second box and a latch for the wrong box, interlock parts the wiring PR replaced (one read
   at 27 weeks), bracket pieces for the piston stage that was not bought, and a chiller the budget does not carry.
   It lacks about 50 lines (about $3,000) the open PRs need, and three things the software needs that are on no
   list at all: a PERMIT RESET button at the operator's station (the procedures hold every laser-on task until it
   is wired), the small board that makes the controller's heartbeat, and either the percent-oxygen transmitter or
   the software change that runs without it. With everything merged, my estimate is that the $35,000 cap just
   holds with the larger chiller and is about $750 over if the bench is bought as well (L01 to L08, C-26, C-28,
   C-29, M1 to M4).
5. **Four fixes that protect people, the used laser and the used scan head cost nothing.** The scan controller
   board drives the laser's gate at 12 V, and nobody has measured what this laser's gate input accepts; the rule
   "measure it before plugging in" is written only inside the board's review folders, and one bench list drives
   that input at 12 V two steps before it measures it (C-27). The Laser Safety Officer sheet gives a 20 ms stop
   time where the design's own safety path takes up to 515 ms, and 1,015 ms with one loop failed (known, on hold;
   E-01). And the step that sets and meters the head's ±15 V supplies before the head is plugged in is written
   only in a video storyboard, not in the bring-up list or the procedures: the supplies trim up to 18 V, the
   head's limit is 16.5 V, and the supply's own over-voltage trip starts at 18.8 V (E-04). And the head's eBay
   return window probably closes about Jan 23, not Jan 27 as this report first said: eBay counts a late
   package's 30 days from its estimated delivery date (Dec 24 for the head). Only the scan controller board can
   move the head, and round 6 is not ordered, so read the date on the order now and order round 6 as soon as it
   is final (C-16, corrected Dec 29).

## What to do, by date

| When | What | Who | Findings |
|---|---|---|---|
| Now | Answer the machining vendor on the MK-05 discs: send the Dec 19 STEP (Ø39.80, with the countersinks) and say who blasts the top face. The order has been on hold since Dec 20 and the parts are needed Jan 6-7 | Sterling | C-15 |
| Now (the laser arrived Dec 28) | Read the laser's power inlet and the collimator's label (5 or 7.5 mm beam), and photograph the rear connectors (interlock, reset, DA-15). They decide the cord, the breaker request, the mating plugs and which dump lens is ordered | Sterling | E-02, E-12, L04, C-08 |
| Now, before the board or a function generator is connected to the laser | Measure the laser's gate input at its BNC (resistance, open-circuit voltage) and write it down; J3 stays unplugged until then | Sterling or whoever unpacks the laser | C-27 |
| Now (the analyzer was due Dec 28) | Read the trace oxygen analyzer's range code off its label. If it has three ranges, take it off Auto and hold it on its top range before it is wired: the software reads its signal on one fixed scale | Sterling or whoever unpacks it | C-36 |
| Now (the eBay packages arrived Dec 28) | Read the return-window date on each eBay order page (scan head, trace analyzer, stage, lens). eBay counts a late package's 30 days from its estimated delivery date, so by `bought.csv`'s estimates the head's window closes about Jan 23, not Jan 27, and its bench test has to fit before that | Sterling | C-16 |
| Now | Send IPG the back-reflection question with the serial number. The answer decides the 300 W ceiling, the 30 mm keep-out and whether the 400 W acceptance can run inside the return window | Sterling | C-08, C-21, C-22, C-16 |
| About Dec 30, when the box lands | Check five things on it against its maker's CAD file (list under C-01): feet welded or bolted; the door's inner face above the floor with the clamps tight; the studs' thread and collar height; the gauge; the door's outline and the clamps' places | Sterling or a student | C-01 |
| By Jan 3 | Decide how the Wiegmann sits on the frame: feet ground off and the back drilled on the Saginaw's pattern (frame as drawn), or feet kept, eight frame cuts changed (support posts 3.2 mm shorter, back posts 3.2 mm longer, side diagonals 2.3 mm longer) and one new hole in each foot's overhang over the rail's T-slot | Sterling | C-01c |
| By Jan 3 | Choose the piston's layout (opening through the bench top, risers or a belt fold), and with it the bench (buy or use CB 154's), the screw and rail lengths, and what seals the rod | Sterling | C-13, C-06, C-04, L20 |
| By Jan 3 | Correct the ledger (box, board round 6, 15 V supplies, chiller with its suffix, interlock parts, cord; a six-hole station with a PERMIT RESET button; the heartbeat's Pico, lead and a USB hub; drop the old piston's bracket pieces), then regenerate the Jan 4 list; replace the stack-light plate's file (B0429) with PR 506's | whoever keeps the ledger | L01-L08, E-14, C-28, C-29, C-42 |
| By Jan 3 | Decide: buy the percent-oxygen transmitter, or run without it on PR 562's software change. Without it, a timer alone says the box is back at air before the lid opens, and nothing in the gas design moves or meters that air (C-35) | Sterling | C-26, C-35 |
| Jan 4 | Order; send 80/20 the per-piece lengths from the BOM lines, not `parts.csv`'s E4 text (C-45). Hold the frame's box rails, the bench and the screw and rails if their decision is not made. Hold the cut-outside row for the deck plate MK-01 until its stud holes are the model's (it can wait until Jan 7); the cover MK-02e can be ordered and faced to the door's measured height. Put the larger-bore exhaust parts back on the list if the T3 bed is to run | Sterling | C-01, C-13, C-07, C-45 |
| Before any box or deck hole is cut (Jan 4-6) | Regenerate PR 504's six box programs (the door program first), MK-01's stud holes and clamp cups, MK-02e and MK-10a from the Wiegmann's CAD file and the box itself, from one reconciled hole list: leave the deferred camera and light ports uncut, add PR 506's four gas ports, with the relief moved off the door's gasket; do not re-make the parts the vendor made | PR 504's next pass, with PR 506's | C-01, C-20, C-37, C-12 |
| Jan 4-7, the day the cut-outside rows are ordered | Export the cut files from the merged drawing source that day. The only committed file of the head-plate top flange MK-09d is 72 mm wide where the source draws 95 mm with a slot over the head's power plug | whoever places the rows | C-34 |
| By Jan 6 (drawn) and Jan 11 (made) | The Kentek dump's stand and its lens holder, or buy Kentek's stand and make only the holder. The stand on PR 517 (MK-31) is for the EKSMA dump | Sterling says which; a CAD run on PR 294 | C-32 |
| Before the beam tube MK-10a is cut (about Jan 7) | Regenerate its two lathe programs for the 4 in. tube the list buys, with a step that turns the outside down to 95.25 mm. They are written for a 3-3/4 in. tube that the suppliers do not stock | PR 504's next pass | C-33 |
| Before the beam-tube switch bracket is cut or the lens collar MK-10c is machined (Jan 4-6) | Redraw PR 506's switch bracket. As drawn it hangs in the door's swing and stops the door at 8 to 10 deg of the 21 the bed swap needs, and its two taps land in air or in the collar's beam bore. Put both switches above about z 245 and the taps in the collar's 9 mm band, then rerun the door-swing check | PR 506's next pass, with PR 504's | C-38 |
| Before the cabinet is wired (Jan 5-7) | Say which board carries the ten inputs; add the booster pump and its relay to the electrical lists; drill no camera gland where PR 506 draws it (it lands on the cabinet table's rail) | Sterling, PR 506's next pass | E-05, E-14, C-44 |
| Before the head's first power-up (about Jan 8-12) | Copy the storyboard's ±15 V set-and-meter step into the bring-up list and the head's power-up procedure | PR 649's next pass | E-04 |
| Before the first power check (about Jan 13) | Write the one power check the Kentek dump, the board and its firmware all allow: a Ø0.5 mm circle at 200 mm/s in 8 segments, five loops a gate (49 ms), with the JP1 step and a named owner for the steps over 300 W. Retire the 10 mm circle and the parked beam. Try the board's gate timer on a train of gates on the bench first | PR 508's next pass, with PR 505's and PR 556's | C-08 |
| Before first light (about Jan 13) | Regenerate the four committed programs against the controller's limits. Set the keep-out to 30 mm until a tilt is fitted and measured, or draw the tilt mount | a follow-up run on `process/`; PR 556's or PR 510's next pass | C-21, C-22 |
| By Jan 13 | Decide the cover slide: uncoated or V-coated | Sterling, with the optics audit's result | C-23 |
| Before the sheet goes to the LSO | Replace 20 ms with 515 ms and 1,015 ms; correct the hazard distances (√2), the "/STOP in hardware" sentence and the kit sheet's 300 W | owner of `day0/` | E-01, C-30 |
| At merge | Renumber colliding ids, re-key the BOM row numbers, hand-merge ten scripts, rerun the cap check; carry PR 562's no-transmitter change onto the branch with the board's driver and into the as-bought set | whoever merges | M1, M2, M4, C-26 |

## What was audited

| PR | Topic | Head given | Head found | Moved? |
|---|---|---|---|---|
| 294 | the design, `claude/desktop-lpbf-fast-track` | `499a3a4` | `499a3a4` | no |
| 506 | wiring and gas | `2837a3a` | `2837a3a` | no |
| 500 | power and safety | `7fdcf98` | `7fdcf98` | no |
| 556 | firmware and supervisor | `6b4855a` | `6b4855a` | no |
| 510 | supervisor features | `bda5bdc` | `bda5bdc` | no |
| 505 | procedures | `59cf1d8` | `59cf1d8` | no |
| 504 | shop programs | `cf54bf0` | `cf54bf0` | no |
| 562 | build modules | `85ab455` | `85ab455` | no |
| 517 | gas monitoring and powder | `4395741` | `4395741` | no |
| 498 | fasteners | `fe653cc` | `fe653cc` | no |
| 508 | commissioning marks | `c7437d4` | `c7437d4` | no |
| 511 | hopper | `cc3a034` | `cc3a034` | no |
| 649 | bring-up | `24ce205` | `24ce205` | no |
| 653 | scan controller, `study/scan-controller-rev-a1` | `43c39a4` | `43c39a4` | no |

No head moved during the audit: I read them again with `git ls-remote` at 00:55, 01:14 and 02:11 UTC on Dec 29, and
the retry run read them again at 02:28, 02:55 and 03:18 UTC.
PR 294's own base is `claude/issue-260-20261113-2332` (`1b0a4b0`), not `main`. Paths below are under
`desktop-lpbf/fast-track/` unless they start with `../`. A commit in brackets after a file is the last commit that
changed that file on that branch.

**How.** Text-only checkouts of all fourteen heads; a merged view for searching; trial merges with
`git merge-tree` and `git commit-tree` (loose objects only). Three slices: mechanical, optical, gas, procedures
and schedule (this file, findings C-); the ledger and the merge ([`ledger/`](ledger/README.md), L-;
[`merge/`](merge/README.md), M-); the electrical side ([`electrical/`](electrical/README.md), E-). The last two
were done by helper agents working cold to the same rules; I spot-checked their main findings on the files.
Checks were written for this audit ([`checks/`](checks/), and the scripts in each slice); the repo's own scripts
were rerun only to see whether their committed output is current. Makers' documents were read directly where the
runner or the lab's browser rig could reach them (list at the end).

**Ratings.** Must-fix: could hurt someone, damage the laser or head, or the machine cannot work. Should-fix:
would cost a week or about $500. The rest is later. Each must-fix and should-fix has a second, independent check,
named in its entry.

## Must-fix

### C-08. The power check at S2 is written five ways, and none of them can run on the hardware that was bought

- **Rating:** must-fix before the first power check (about Jan 13). It holds no order.
- **The five versions** (the fifth, and version 4's exact place, were found by the at-source recheck on Dec 29):

  | | Where | What it says |
  |---|---|---|
  | 1 | PR 508 (`c7437d4`) `commissioning/README.md` section 5 (`898f1489`); `control/ftctl/commission.py` `dump_circle_layer()` and `power_ladder()` (`b87f49fd`) | scan a Ø10 mm circle at the dump's center at 1000 mm/s, in lists 5 s long, from 10 to 100 % power, holds of 120 s or more; pass at 360 W or more. Written for the EKSMA dump (Ø66.3 mm mouth) |
  | 2 | PR 505 (`59cf1d8`) `procedures/06d-alignment.md` rules 10 and 13, tasks A7 and A8 (`9fe69080`) | the same Ø10 mm circle, one 31 ms loop a gate; "Never park the beam, on a plate or in the dump" |
  | 3 | PR 294 (`499a3a4`) `README.md` section 3.2 item 4 (`57e3c952`, Dec 19, the latest) and `budget-35k/bought.csv` row L9 | the dump that was bought is a Kentek ABD-2CNP, under 150 W/cm² on its target, so a Ø6 mm diverging lens (clear aperture 5.4 mm, on the Jan 4 list) sits about 120 mm above the focal plane; "Park the beam at the field's center ... S2 fires no vectors into the dump"; a "5-10 W shot of under 1 s" centers it |
  | 4 | PR 556 (`6b4855a`) `control/xy2-100/README.md` section 7, line 634 (`6b4855a3`); `control/README.md` section 5 on every head (line 496 on PR 294) | "power into the dump with the head parked. The gate comes from a function generator or the controller's gate output"; the gate's response is tested from a function generator "with the beam in the dump" |
  | 5 | PR 510 (`bda5bdc`) `control/README.md` line 1137 (`bda5bdc4`); `control/ftctl/commission.py` `dump_layer()` lines 210-231 (`6e381504`) | the monthly check: "100, 200 and 350 W into the calorimetric dump ..., 30 s each", fired as a 10 x 10 mm raster of 10 mm lines at 200 mm/s (50 ms a line), "so the beam never parks". It fits the gate timer, but not the Ø6 mm lens or the 300 W ceiling |

  A sixth, on a PR outside the audit's list (read by the retry run): PR 563 (`de42c333`, Dec 18)
  `shop/returns.md` test T-L1 step 4, "10 %, 25 %, 50 % for a minute each" into the dump about Jan 13, with no
  word on how the beam is gated, moved or sized on the dump's lens. Whatever procedure replaces the five
  should replace this one too.
- **What the hardware allows:**
  - The board (PR 653 `43c39a4`, `control/scan-controller/design/spec.md` permit P3, `5fa5b235`): a gate-on stretch
    longer than about 100 ms latches the gate off until RESET. The shortest board is 75 ms by its README (line
    120) and 71.9 ms by the round 6 circuit review (`study-rev-a1/round6-review/circuit/README.md` lines 182 and
    473, `43c39a4e`).
  - The board's firmware (PR 556 `control/ftctl/hw/xy2.py` `default_limits()`, `control/xy2-100/PROTOCOL.md` rules
    5 to 8 and 13, `6b4855a3`): it refuses a zero-length mark, a mark slower than 100 mm/s, a gate-on stretch over
    67.77 ms on the S2 bed, and any power over **300 W** ("below 400 W until IPG says whether this laser has
    back-reflection protection"). Its S2 field is still the EKSMA's Ø62.1 mm.
  - The laser: its analog floor is 10 % (40 W; `control/ftctl/config.py` `min_setpoint_pct`), so there is no
    5 to 10 W shot.
- **What goes wrong:**
  - Versions 1 and 2 put the circle on the lens's rim. At the lens the beam is 2.4 mm across, the lens is clear to
    a 2.7 mm radius and the circle is 3.0 to 5.0 mm in radius: 73 to 100 % of the power lands on the rim and the
    holder, at up to 18 kW/cm² at 400 W, for minutes. A flat face there sends the converging beam back to a focus
    56 mm under the f-theta lens and on up the path toward the head and the laser. What it damages depends on a
    holder nobody has drawn.
  - Version 1's 5 s lists are one gate each: the firmware refuses them and the board would cut them.
  - Version 3's parked beam is a zero-length mark: the firmware refuses it, and held on it is one long gate.
  - Version 4 takes the gate around the board's permits (PR 505 already asks the LSO about it).
  - Every step above 300 W (the ladder's 80 to 100 %, the 360 W pass mark, the README's 400 W step, PR 510's
    monthly 350 W) is refused until the limits block is rewritten, which no procedure mentions.
  - So the used laser's full-power acceptance, inside its 30-day guarantee, has no procedure that can run.
- **A version every party allows:** a Ø0.5 mm circle about the lens's center. At 400 W it puts 0.02 W on the
  lens's rim when centered and 0.4 W with the README's own 0.5 mm centering error (calculated,
  [`checks/dump_small_circle.py`](checks/dump_small_circle.py)). I then put it through the controller's own rules on
  PR 556 with its default limits block ([`checks/dump_circle_controller.py`](checks/dump_circle_controller.py), my
  lists, the host's copy of the rules, no hardware):

  | Circle | Speed, segments | Loops a gate | Gate on | Verdict |
  |---|---|---|---|---|
  | Ø0.5 mm | 100 mm/s, any | 1 | 17 to 25 ms | **refused, `RUN_SLOW`** |
  | Ø0.5 mm | 200 mm/s, 8 or 12 | 6 | 58 to 65 ms | accepted |
  | Ø0.5 mm | 300 mm/s, 36 (PR 508's count) | 4 | 58 ms | accepted |
  | Ø1.0 mm | 200 mm/s, 8 or 12 | 3 | 52 to 56 ms | accepted |
  | Ø10 mm (PR 508's) | 1000 mm/s, 36 | 1 | 40.7 ms | accepted by the controller; wrong for the lens |
  | any | any step over 300 W | | | refused, `POWER` |

  The gate stays on through the polygon delay at every corner (0.25 ms each), and `RUN_SLOW` divides the travel by
  the whole gate-on time, so a slow circle of many corners fails. Between gates the laser is off for 0.63 ms, so
  it is on 99 % of the time and the meter reads the set power less 1 %.
  **This corrects the cold report (commit `4faf3e47`), which proposed 100 to 200 mm/s and about 60 ms; 100 mm/s
  would have been refused.** Use 200 mm/s in 8 segments: five loops a gate is 49 ms, inside PR 505's 50 ms
  rule. In 12 segments five loops are about 54 ms, so use four. (Corrected Dec 29: the table's six-loop rows,
  58 to 65 ms, pass the controller but not PR 505's rule, and 65 ms is only 7 ms under the shortest board.)
- **Five things the fix must also settle** (the first two came out of the comparison with the Dec 25 system
  review and were then checked on the code; the cold report had the first one wrong):
  1. The limits block's S2 entry (`s2cal`, Ø62.1 mm) is also the field of the burned calibration grid
     (`default_limits()`, `xy2.py` lines 552 to 557). It can't shrink to Ø1 mm. The dump list needs its own limit:
     the builder refuses a circle over Ø1 mm or off the lens's center, or the block gets one more entry.
  2. The limits block can be rewritten only with the board's SERVICE jumper JP1 fitted (`PROTOCOL.md` lines 18 and
     137). Steps over 300 W mean opening the board's box twice: ceiling up, then back to 300 W before any build.
     The ceiling is there "until IPG says whether this laser has back-reflection protection", so the 400 W
     acceptance of the used laser waits on that answer, or on a decision to go ahead into the dump without it.
     Nobody owns that decision in the files, and the return window has been running since Dec 28.
  3. A train of gates 0.6 ms apart, for minutes, is the pattern of a build's hatches, which the board's gate
     timer has not been tried with on the bench (the system review's B4, still open; PR 649's checklist has no
     such step). If the timer mishandles it the result is a dark trip, not a hazard. Do that bench step before
     this check.
  4. The collimator. Every rim figure above assumes IPG's 5 mm beam. If the label reads 7.5 mm, the Ø6 mm lens
     takes 3.8 W on its rim with the beam centered and still, and 4.5 to 11.6 W with the small circle; the list's
     conditional Ø9 mm lens (row "A35 alt") brings the circle back to 0.02 to 0.1 W (calculated in
     `checks/dump_small_circle.py`, the Ø9 lens's clear aperture taken as 90 % of its diameter). The Dec 19 review
     has the same condition. Read the label before the lens is ordered on Jan 4.
  5. One ladder. The steps are written three ways: 50, 100, 200, 400 W (PR 294's README), 10 to 100 % in ten
     steps and back down (PR 508), and 10, 25, 50 % (PR 505's receiving procedure). The centering shot is
     "5 to 10 W for under 1 s", below the laser's 40 W floor: the same energy is two to four 60 ms gates at 40 W.
- **How I know:** calculated ([`checks/dump_circle.py`](checks/dump_circle.py), lens data from the makers' sheets)
  and measured on the files of five branches.
- **Second check:** Kentek's own page and manual (read through the lab's browser rig): "Maximum power density
  rating 150 W/cm²", "Position the laser beam centerline within the TRAP-IT target center", "expand the beam size
  with a negative lens". My calculation reproduces the README's own rim figures for a parked beam (0.01 W centered,
  0.1 W at 0.5 mm off). Recomputed on Dec 29 with a separate grid integration
  ([`checks/rim_share.py`](checks/rim_share.py)): 72.9 % of the power is outside the lens's clear aperture with the
  beam 3.0 mm off the axis and 100 % at 5.0 mm. The firmware's rules were read from its code, apart from any procedure's text, and then
  run: PR 508's circle cut one loop a gate comes out at 40.68 ms on my list, the figure the system review got
  from the firmware's C core. PR 505's `procedures/README.md` item 21 says the same about version 1's gates, and
  PR 508 has not changed.
- **Smallest fix:** one page that replaces all five: `dump_circle_layer()` at Ø0.5 mm, 200 mm/s, 8 to 12 segments
  and five loops a gate, with its own size limit; the limits-block step with JP1 and a named owner for steps over
  300 W; "park" reworded in PR 294's README; P-06d's A7 and A8 to match. Don't apply the system review's row C1
  (one loop of the Ø10 mm circle a gate): it was written without the Kentek. Also regenerate PR 508's calorimeter table at the flow measured on the day (it assumes 2 L/min; the
  Kentek is fed 2.84 L/min of tap water, where 400 W is a 2.0 K rise, not 2.9 K).
- **Who, when:** PR 508's next pass, with PR 505's and PR 556's; before the laser first runs above its floor.

### E-01. The Laser Safety Officer sheet gives 20 ms where the safety path takes up to 515 ms

- **Rating:** must-fix on the document, before it goes to the LSO. Known to Sterling (the sheet is on hold).
- **Place:** `day0/lso_numbers.py` line 70 and `day0/lso-numbers.md` (PR 294, `4de8afe2`), byte for byte the same
  on all fourteen heads: "safety relay into the laser's interlock loop, 20 ms", 8 J. PR 500 (`7fdcf98`)
  `install/safety-pl.md` section 7 (`2bdea5a4`): "up to 515 ms: 15 ms for the relay and 500 ms for the laser to
  remove diode power. With one loop failed it can take up to 1,015 ms."
- **What goes wrong:** at 400 W that is 206 J and 406 J on a stationary spot, not 8 J, in the number the LSO
  uses to judge the enclosure.
- **How I know:** measured on the files (helper and my own read of all three). **Second check:** Omron's G9SE
  sheet gives the relay's 15 ms. The 500 ms is IPG's: a helper read the YLR user guide on Dec 29, and it gives
  the interlock channels' response as "Typical Response Time < 500 ms". That is a typical figure, not a maximum,
  so the sheet should carry 515 ms as a figure to be timed on this laser.
- **Smallest fix:** in `lso_numbers.py`, 515 ms (206 J) and a row for 1,015 ms (406 J); label the board's 1 ms
  gate row "not a safety function". **Who:** the owner of `day0/` on PR 294. Detail:
  [`electrical/README.md`](electrical/README.md), E-01.
- **Three more statements in the same package that the rest of the design contradicts** (from the comparison
  with the Dec 25 system review; each checked at source, rated later, and best fixed in the same pass):
  1. The hazard distances are short by a factor of √2 (C-30a). `lso_numbers.py` puts the beam's 1/e² divergence
     into a formula that takes the 1/e one; `../pareto/safety/out/nhz-300w.md` (`c261bff3`) says so by name. At
     400 W the sheet's 162 m, 154 m, 10.6 km and 23 m become 229 m, 218 m, 15.1 km and 32 m. Checked twice: a
     helper reran the formula both ways, and I solved a Gaussian beam's on-axis irradiance for the 5 mW/cm² limit
     (229 m). Every one of these is far past the room's walls, so no control changes.
  2. `day0/README.md` line 74 (`ecf64519`): "A relay on its auxiliary output pulls the scan card's /STOP input, so
     the list stops in hardware" (C-30b). With the scan controller board that input is "firmware only" (PR 653
     `spec.md` line 203): the firmware stops the list at its next 1 ms poll. The beam still stops in hardware,
     through the laser's two interlock loops.
  3. `day0/safety_kit.py` line 3 (`5c5478f8`): "The laser is now the 300 W IPG YLR-300-AC" (C-30c). The eyewear
     and barrier figures on that sheet are for 300 W; the laser in hand is 400 W.

### C-22. The keep-out round the lens axis is 30 mm in the process plan and 15 mm in the software (found in the comparison)

- **Rating:** must-fix before the first track above 50 W (FT-0, about Jan 20 or later). It holds no order, unless
  the fix chosen is the head's tilt mount, which is a made part. Known since Dec 19 and still open.
- **Place:** PR 294 (`499a3a4`) `process/README.md` section 2.2 (`bab8a046`): "Until the head is tilted ... every
  line above 50 W goes 30 mm or more from the lens axis", because "With the head level a melt pool returns 4.1 W
  into the fiber's core at 16–20 mm from the axis and 0.9 W beyond 30 mm, at 400 W", and "Re-lay the rung programs
  to suit". Against it: `control/ftctl/config.py` `BackReflection.r_min_mm = 15.0` on all 14 heads (line 279 on
  PR 294, `6c6b16b5`), which is what `backref.py` enforces.
- **What goes wrong:** the software passes programs the process plan forbids, on a used laser whose
  back-reflection protection nobody has confirmed (the question for IPG is written and not sent). Measured on the
  committed programs, by lit length nearer than 30 mm: 50 % of rung 1 (56 % of its length above 50 W, including
  400 W lines 17 mm from the axis), 48 % of rung 2, 45 % of the first coupons and 12 % of the T3 bars. None is
  inside 15 mm, so every one passes the software's check. (Corrected Dec 29: I first gave 56, 48, 45 and 21 %.
  The 56 counts only rung 1's sixteen lines above 50 W, nine of which are inside; the 21 is the share of the T3
  bars' length in whole vectors that cross the circle, which would have to be split or moved. Recounted twice
  with separate code: mine by point sampling,
  [`checks/keepout_share.py`](checks/keepout_share.py), and a helper's by closed-form clipping; they agree to
  0.1 %.) The tilt mount that would lift the rule is on no parts list, drawing or made-
  parts file (searched `parts.csv`, `fab/parts.py`, the Jan 4 list, `adds.csv`, `byu-built.csv`; the Jan 4 list
  has only a $40 angle gauge for "FT-0 head tilt").
- **How I know:** measured on the files (the two values; my own distance count on the four programs). The return
  powers are the repo's model (`analysis/optics/back-reflection/README.md` section 10.4, `98d11043`), which I did
  not re-derive; that study names the laser's fiber end as what is at risk. IPG's answer could lower the rating.
- **Second check:** the Dec 19 review wrote the 30 mm rule into the process README itself and asked for the tilt
  to be "a planned part, not a fallback" (`shop/rubber-duck-dec18.md` section 2, What to do 6); nothing on the
  heads has moved since.
- **Smallest fix:** set `r_min_mm` to 30 until a tilt is fitted and measured (one line; the supervisor then
  refuses the near half of the plate), and re-lay the four programs with C-21. Or draw and make the tilt mount.
  Send IPG the question with the serial number now that the laser is in hand.
- **Who, when:** PR 556's or PR 510's next pass for the limit; the process folder's owner for the programs;
  Sterling for IPG. Before any track above 50 W.

### C-27. The board's gate is 12 V, and nothing the person connecting the laser will read says to measure the laser's input first (found in the comparison)

- **Rating:** must-fix before the board, or a function generator, is first connected to the laser. The laser
  arrived Dec 28, so that is now. It holds no order. Known since the Dec 25 system review and partly handled.
- **Place, three statements of one signal:**
  - PR 653 (`43c39a4`) `control/scan-controller/design/spec.md` lines 128, 155 and 173 (`5fa5b235`): the gate
    output at J3 is "12 V through 100 Ω", from an unregulated isolated supply ("~12-14 V"). The round 6 circuit
    review on the same branch (`study-rev-a1/round6-review/circuit/README.md` finding S1, line 47, `43c39a4e`)
    gives 11.0 to 13.6 V and says "No file gives this laser's input level, threshold or resistance".
  - PR 556 (`6b4855a`) `control/xy2-100/README.md` line 207 (`6b4855a3`): "the gate is a 5 V CMOS inverter on the
    laser side, to the BNC MODULATION INPUT".
  - `control/README.md` section 5 on all 14 heads (line 496 on PR 294): "5-24 V CMOS, 6 mA sink", with the
    connector, the input's impedance and its threshold still "to measure". That figure is IPG's for a 24-pin
    connector; this unit's panel has a BNC instead.
- **The hold exists, but not where it will be read.** PR 653 `study-rev-a1/review/installed/BENCH.md` item 10
  (`b0213cbf`): "Laser connectors, before J3 is plugged: ... Center to shell above 500 Ω ... About 50 Ω means
  stop", and `ROUNDS.md` line 153 says the same. Both are inside the board's review folders. The laser's receiving
  sheet (PR 505 `procedures/01-receiving.md`), the bring-up checklist (PR 649) and the procedures have no such
  line. Two more things disagree:
  - The same bench list says "Do them in order", and its item 8 comes first: "Drive the laser's gate input directly
    with single pulses ... at 5 V and at 12 V" from a function generator.
  - PR 505 (`59cf1d8`) `procedures/06d-alignment.md` rule 12 (`9fe69080`): "Never a function generator, a jumper or
    a wire on the laser's modulation input." `control/README.md` section 5 and BENCH item 8 both put one there.
  - PR 563 (`de42c333`, outside the audit's list; read by the retry run) `shop/returns.md` test T-L1, the laser's
    incoming test, checks the interlock pins unpowered and goes on to power-on and 10 to 50 % into the dump. It
    has no step for the gate input either.
- **What goes wrong:** if this unit's BNC is a 50 Ω or a 5 V logic input, 12 V on it can damage the input of the
  used laser, on the first day the two are connected.
- **How I know:** measured on the files of four branches (I read each line quoted). **Second check:** IPG's YLR
  user guide, read by two helpers independently: the 5 to 24 V figure is pin 15 of the 24-pin interface
  ("Modulation + Digital Input 5 to 24 VDC"), and the guide never mentions EOS or a BNC. My own arithmetic (into
  50 Ω the board pushes 73 to 91 mA, against its isolated supply's 83 mA rating, and 0.27 to 0.41 W into the
  termination; into a 5 V logic input, 54 to 80 mA in the input's clamp) is **not** an independent check: the
  round 6 circuit review's finding S1 has the same case (53 to 79 mA) and the same hold (corrected Dec 29). What
  this finding adds to S1 is where the hold is missing, and the bench list's order.
- **Smallest fix:** one line in the receiving sheet and in `control/README.md` section 5: J3 stays unplugged, and
  no generator goes on the input above 5 V, until the BNC's resistance and open-circuit voltage are written down.
  Put BENCH item 10 before item 8. Correct "5 V CMOS" to 12 V.
- **Who, when:** Sterling or whoever unpacks the laser, now; PR 505's and PR 653's next pass for the text.

## Should-fix

### C-01. The box on order is not the box the design is drawn around (rewritten Dec 29)

- **Correction first (Dec 29, 01:30 UTC).** Until commit `e59ac72f` this section said that no head names the
  Wiegmann, that its wall, door height and studs are not published, and that eight things had to be measured before
  anything could be decided. I had searched `fast-track/` only. The repo's Dec 12 chamber study
  (`../pareto/chamber/README.md` lines 14 and 76-83, `48ec127e`; `out/fit_checks.md` and `.json`, `2eafb0ae`; on
  every head) put the maker's STEP of this exact box in the Saginaw's place in FT-1's model. The at-source recheck
  found it. I then downloaded the same public STEP and measured it with my own code
  ([`checks/wiegmann_step.py`](checks/wiegmann_step.py), results in
  [`checks/wiegmann_step.json`](checks/wiegmann_step.json)). The finding stands, with numbers in place of
  unknowns, one rating lowered (C-01f) and one conclusion of mine withdrawn (under "Against the earlier reviews").
- **Place:** no file under `fast-track/` names SSN4161208, and PR 294 names the Saginaw SCE-16EL1208SSLP in 116
  files there. Its CAD is measured from Saginaw's STEP (`cad/vendor/enclosure-frame/ef_saginaw.py`, `85ef3962`).
  `budget-35k/bought.csv` row E1 (`154942fd`) still says the Saginaw is backordered. The chamber study's three
  changes for the Wiegmann ("cut two of its four floor studs flush under the deck ...; leave off its wall-mount
  feet; expect the window stack to sit about 0.5 mm lower") are in no fast-track file, list or program.
- **The two boxes, from their makers' STEP files** (the Saginaw's as `ef_saginaw.py` records it; the Wiegmann's
  measured by me):

  | | Saginaw (the design) | Wiegmann (arriving) | Effect on FT-1 |
  |---|---|---|---|
  | Body | 304.8 x 406.4 x 203.2 mm | the same | none |
  | Walls, back and door skin | 1.905 mm (0.075 in.) | 1.88 mm | none |
  | Floor studs | four, 184.15 x 285.75 mm apart; neck Ø8.4, collar Ø15.9 with its top 12.7 mm above the floor; stud top 28.6 mm | the same pattern and diameters; collar top 25.4 mm; stud top 41.3 mm | the deck's clamp cups 12.7 mm deeper (C-01b) |
  | Opening inside the collar | 241.3 x 342.9 mm | 235.0 x 336.6 mm | the deck goes in tilted, as before; every door hole still falls inside it |
  | Door | 295.3 x 393.7 mm; two quarter-turn latches; concealed hinges | 263.5 x 360.4 mm at its returns, 268.6 x 370.5 mm over the rolled lip on three sides; two clamps and a hasp on the front rim, a clamp at each end; continuous hinge | the door program's zero moves 12 to 17 mm one way and 10 to 15 mm the other (C-01e) |
  | Door's inner face above the inside floor | 226.52 mm | 225.69 mm, with the gasket drawn pressed 2.3 mm | MK-02e 0.8 mm shorter, MK-10a 0.8 mm longer (C-01f) |
  | Back | four mounting holes, 10.50 x 14.50 in. | no holes; four feet 3.18 mm thick, 50.8 x 63.5 mm, reaching 31.75 mm past each end, with slots 9.50 in. apart | how the box sits on the frame (C-01c) |

- **What goes wrong, file by file:**

  | What | File, branch, commit | Drawn for the Saginaw | On the Wiegmann |
  |---|---|---|---|
  | Six box programs: 39 holes and two latch cutouts | `shop/programs/box_holes.py`, `box/O51001`-`O51006`, `out/box.md`, PR 504 (`6c14cf4a`) | the door program zeroes on the outside corner of the door; two 20.12 mm cutouts for moved latches; the lid switch placed from the door's outer face | run as posted, every door hole lands 15 to 23 mm off, the Ø94 window bore included. The cutouts have no use. The lid switch overlaps the end of a clamp's bracket (3.0 mm³, 1.5 mm along the wall: [`checks/lid_switch_vs_clamps.py`](checks/lid_switch_vs_clamps.py)), and its key's bracket has 11 to 16 mm of door under it in place of 26 mm, so the two screws PR 506's drawing gives that bracket (20 to 30 mm from its bend, `wiring/drawings/README.md`, "Lid switch key bracket") fall at or beyond the door's front edge. The wall and floor programs zero on faces that are the same, but with the feet on the box cannot stand on its end as two of them ask (C-01e) |
  | Deck plate MK-01 | `fab/parts.py` `mk01()`, PR 294 (`fbc41e0a`), and the posted programs `O10101`, `O10102`, PR 504 (`74ff6706`) | four Ø5.5 holes with counterbores for "#10 panel studs". The model has the studs Saginaw's STEP shows: the front two cleared Ø18 under clamp cups, the back two cut off (`cad/ft_model.py` lines 1326-1330 and 1440-1456, `755ca3e0`) | the same studs, so the shop file's holes fit neither box; the cups need 12.7 mm more depth and are not a made piece (C-01b) |
  | Frame rails under the box | `cad/ft_model.py` `rail_dy` (`755ca3e0`); `cad/README.md` line 337 (`c266f224`); Jan 4 list rows B0023, B0376, B0042 | rails 10.50 in. apart under the back's four holes; M6 sealing washers for those screws | no back holes; the feet lie on the rails, their slots 12.7 mm inside the rails' center lines (C-01c) |
  | Cover-slide holder cover MK-02e and beam tube MK-10a | `fab/parts.py` on PR 504 (`7cc6aa68`); programs `O10251`, `O10252`, `O11011`, `O11012` (`74ff6706`) and `O31011` (`c1ce8c4e`); Jan 4 list row B0057 buys MK-02e cut outside, "26.6 tall" | 26.6 mm tall and 108.9 mm long, from the door's inner face at 226.52 mm (`ef_saginaw.py` `LID_IN`) | about 25.8 mm and 109.7 mm (C-01f) |
  | Relief window | `wiring/GAS.md` section 3, PR 506 (`beb60dba`) | "the door's corners lift at +22" mbar: FEA of the Saginaw door on two latches | higher: about 345 mbar by the chamber study's estimate, against 85 mbar for the Saginaw in that same model. Two repo models of one Saginaw door, 22 and 85 mbar; the relief at 18.5 mbar is under both (C-01d) |
  | Fasteners | `fasteners/schedule.csv`, PR 498 (`38c5f36b`) | joints HINGE, LATCH, STUD | none |
  | Ledger | `parts.csv` E1, `bom-full.csv` B0093, Jan 4 list "E1", "E1 alt", second latch | a conditional re-order of the Saginaw, an alternative box at about $700, a latch; row B0087, two hold-down toggle clamps for the Saginaw door's front corners (`parts.csv` E6: "if the delivered door's return is under ~15 mm") | would order a second box and a latch for the wrong one (L05). The toggle clamps are for a door on two latches; the Wiegmann has four clamps of its own, so that row can wait for the box's pressure test (C-01d) |
- **The frame (C-01c).** The Wiegmann's back has no holes on the STEP, under the feet or anywhere else, so the feet
  are welded or bonded on, not screwed. The chamber study says to leave them off; that means grinding four
  stainless feet off a new box and drilling its back on the Saginaw's 10.50 x 14.50 in. pattern. If they stay, the
  box rides 3.18 mm higher on rails that are already under them: the rails are 30 mm wide, 580 mm long and
  centered 133.35 mm out (`cad/ft_model.py` lines 959-965), and each foot spans 95.25 to 146.05 mm out and reaches
  31.75 mm past the box's end. The feet's own slots are 12.7 mm inboard of the rails' T-slots, so one new hole in
  each foot's overhang, over the T-slot, would hold the box down with no hole in the box itself (calculated from
  the STEP and the model; not drawn anywhere). I ran the repo's own
  `fab/parts.py` with the rails' top lowered by 3 mm ([`checks/box_sensitivity.py`](checks/box_sensitivity.py)):
  no made piece changes, and three of the frame's cut-to-length rows do, eight cuts in all: the two back posts
  (561.0 to 564.0 mm), the four support posts (148.0 to 145.0 mm) and the two side diagonals (439.8 to 442.0 mm).
  Moving the rails in under the feet's slots (9.50 in. apart) is refused by `fab/parts.py` itself: its check on the
  head's flange plate MK-09a fails (line 1591 on PR 504, 1553 on PR 294), because the gantry takes its spacing
  from the rails. The frame's other cuts (the four 580 mm rails, the front posts, the cross-beams, the knee
  braces) do not change. The cabinet stand's and the table's cuts, on the same order row, are not drawn by
  `fab/parts.py` and were not run. The frame rows (B0023 and B0376) take 5 to 10 working days and have one
  working day of slack.
- **The door programs (C-01e).** I mapped PR 504's 41 features (`shop/programs/out/box-holes.json`) onto the
  Wiegmann's STEP:

  | Face | Features | On the Wiegmann |
  |---|---|---|
  | Door (`O51001`) | 14 round holes, 2 latch cutouts | all 14 holes fall inside the smaller opening (the window bore by 19.0 mm, the nearest screw hole by 5.6 mm), but the program's zero is the outside of the door's returns at one corner. On the Wiegmann that corner is 11.6 and 10.1 mm from the Saginaw's if the edges are taken on the rolled lip at the foot of the returns (15.4 mm in all), and 16.7 and 15.2 mm if taken on the returns above it (22.5 mm). The window's inner ring clears the door's gasket bead by 4.1 mm. The cutouts have no use |
  | Floor (`O51002`) | 5 | clear of the feet (C-04 and C-20 say which of them are still wanted) |
  | Front, back, left, right (`O51003`-`O51006`) | 20 | plain wall at every one; the zero faces are the same size. The feet stand 3.18 mm proud of the floor's outside and reach past both ends |

- **The made pieces (C-01b, C-01f).** By the sensitivity run, a change in the door's height moves two pieces
  millimeter for millimeter, MK-02e and MK-10a (and, by 0.05 mm a mm, two for the deferred camera); nothing else
  among the 79 depends on the box's numbers that differ. At 0.8 mm, either part's last facing cut takes it up once
  the door's height is read off the box, so C-01f is now rated later. The one piece that must change before it is
  cut is the deck plate MK-01: its stud holes. PR 294's own `fab/parts.py` still carries MK-02e as "NOT RESOLVED
  (#363)" with a program for a 10.9 mm cover; PR 504 settled it at 26.6 mm from thicker plate with longer screws
  (C-31), and is the current one.
- **Correction (Dec 28, 23:54 UTC), still standing.** The cold report (commit `4faf3e47`) said the Wiegmann's
  studs are about 256 x 358 mm apart, wider than the deck plate. That was my misreading of the catalog's drawing.
  The pattern is the Saginaw's, as the STEP confirms to 0.01 mm.
- **How I know:** measured on the files; the maker's STEP, measured by sections and face geometry with my own
  code; the maker's spec sheet and catalog pages E34-E35. **Second check:** the Dec 12 chamber study measured the
  same STEP with other code. It agrees on the opening (235.0 x 336.6 mm), on the two studs under the deck, and on
  the feet's clash with the support rails (2,094 mm³ each). It differs on the door: 0.5 mm lower on its outer
  face, from a bounding box, against my 0.88 mm from a section through the door's center. A STEP is the maker's
  drawing, not the box: the five checks below close that gap.
- **To check on the box when it arrives** (five, in place of the earlier eight):
  1. the feet: welded or screwed on, and their thickness (3.18 mm on the STEP);
  2. the door's inner face above the inside floor with all four clamps tight (225.7 mm on the STEP; it sets MK-02e
     and MK-10a);
  3. the floor studs: thread (the STEP draws an 8.4 mm neck, the same as the Saginaw's 3/8-16 studs; try a nut),
     and the collar's height (25.4 mm);
  4. the wall and door gauge (1.88 mm);
  5. the door's outline and the clamps' places (263.5 x 360.4 mm at the returns; clamps 117.5 mm either side of the middle of
     the front rim, one in the middle of each end), and whether the door and walls are flat where the holes go.
- **Smallest fix:** a Wiegmann module beside `ef_saginaw.py` in `cad/vendor/enclosure-frame/`, built from the
  maker's STEP as the chamber study did, then regenerate MK-01's stud holes and clamp cups, MK-02e, MK-10a, the
  six programs and the box's mounting. Until then mark the six box programs and MK-01's two programs "do not
  run".
- **Who, when:** Sterling decides the feet by Jan 3 and checks the box about Dec 30; a follow-up run on PR 294 and
  PR 504 redraws; before the frame is ordered (Jan 4) and before any box or deck hole is cut.

### C-20. The box's hole list: three branches, three lists

- **Place:** PR 504 (`cf54bf0`) `shop/programs/out/box.md` (`6c14cf4a`): 41 features in six programs (39 holes and two latch cutouts), taken from PR
  294's CAD cuts. PR 294 `budget-35k/decisions.csv` (`b3a2edb6`) and `lean/README.md` line 238 (`4882863c`): the
  layer camera, the raking lights and their port windows and seals are deferred, "the port places stay clear".
  PR 506 (`2837a3a`) `wiring/GAS.md` sections 3 to 6 (`beb60dba`): four gas ports in the box. PR 562 (`85ab455`)
  `build-modules/README.md`: the floor port.
- **What disagrees:**

  | Holes | In PR 504's programs | Wanted |
  |---|---|---|
  | Window bore and its 8 screws; 2 lid-switch holes; back wall's exhaust union, 2 M16 glands and thermocouple union; left wall's feed union; right wall's exhaust union and 2 M25 glands | 19 | yes, once re-located on the Wiegmann |
  | Camera port and 4 screws (door); two light ports and 8 screws (front and left walls) | 15 | no: deferred, with no window or seal bought to close them |
  | Two latch cutouts | 2 | no: the Saginaw's latches (C-01) |
  | Rod hole and 4 gland screws (floor) | 5 | superseded by PR 562's Ø57 port, with four tapped and two dowel holes, which is in no program (C-04) |
  | Relief body (Ø36.5) and vent union (14.6 mm) through the door's top; purge diffuser's union low on the left wall; gauge tap high on the back wall | 0 | yes: PR 506's gas design needs all four |
- **What goes wrong:** run as posted, the programs put three open Ø28 holes in an argon box with nothing to close
  them, and leave out the relief, the purge vent, the purge diffuser and the gauge tap, which then have to be
  drilled by hand in an assembled stainless box.
- **How I know:** measured on the files of four branches; my own count of PR 504's table (16 + 5 + 7 + 4 + 6 + 3).
  **Second check:** the deferral is stated twice on PR 294 (the decision row and the lean plan), and the Jan 4
  list has no row for the port blocks MK-19b or MK-21a.
- **Smallest fix:** one reconciled hole list (the table above) before the programs are regenerated for the
  Wiegmann; leave the camera and light ports uncut. **Who, when:** PR 504's next pass with PR 506's; before any
  box hole is cut.

### C-37. The relief's hole, as PR 506 places it, lands on the door's gasket, on either box (found Dec 29)

- **Place:** PR 506 (`2837a3a`) `wiring/GAS.md` section 3 (`beb60dba`): the relief goes "on the door's top, 50 mm
  from the back edge and 60 mm from the left (estimate) ... Check it against the CAD before cutting".
  `wiring/make_drawings.py` lines 458-468 and `wiring/drawings/README.md` "Box door, top face" (`4f87e99c`) draw it:
  a Ø36.5 hole at (60.0, 254.8) from "the door's front-left corner". The rectangle that drawing calls the door is
  406.4 x 304.8 mm, which is the box body's outline; the Saginaw's door is 393.7 x 295.3 mm. Against it: PR 294
  (`499a3a4`) `cad/vendor/enclosure-frame/ef_saginaw.py` (`85ef3962`), the repo's model of the Saginaw from its
  maker's STEP, and the Wiegmann's STEP.
- **What goes wrong:** the check the text asks for has been run on no branch. I ran it
  ([`checks/relief_hole_on_door.py`](checks/relief_hole_on_door.py)):

  | | Saginaw (the repo's model) | Wiegmann (maker's STEP) |
  |---|---|---|
  | Hole's far edge, from the box's center line | 120.65 mm | 120.65 mm |
  | Opening's edge (the collar's inner face) | 120.65 mm: the hole's edge is on it | 117.48 mm: the hole is 3.2 mm past it |
  | Door's gasket bead starts at | 114.55 mm: the hole is 6.1 mm into it (656 mm³) | 118.81 mm on the hinge side: 1.8 mm into it |
  | The relief's spigot and M36 nut under the door | the nut is 1,112 mm³ into the gasket and 33 mm³ into the collar | the spigot is 210 mm³ into the body's lip; the nut 232 mm³ into the lip and 721 mm³ into the gasket |
  | Stud on the door's inner face | the door's ground stud is 5.2 mm from the hole's center: the hole removes it | a stud 24 mm from the hole's center sits under the nut |
  | The vent's Ø14.6 hole, same drawing | clear (4.9 mm short of the bead) | clear |

  Cut as drawn, the hole takes a bite about 27 mm long out of the door's seal on the only box, and the relief
  cannot be fitted in it: its nut has nowhere to sit. A person who measures from the door's real front edge, as
  the drawing says, lands 7.1 mm nearer the hinge still (the Saginaw's door stops 7.1 mm short of the body's
  front face: `ef_saginaw.py` `door`). The relief is the box's only passive protection against a
  blocked exhaust (PR 506: 52 mbar/s at 86 L/min), so the first purge waits for it.
- **How I know:** simulated on the repo's own Saginaw model and on the maker's STEP of the Wiegmann. **Second
  check:** by hand from `ef_saginaw.py`'s numbers, with no solid model: 152.4 − 50 + 18.25 = 120.65 mm, which is
  half the 241.3 mm opening, and the bead starts at (244.6 − 15.5) / 2 = 114.55 mm. Two boxes from two makers'
  files give the same answer.
- **Smallest fix:** move the relief toward the door's middle, at least 15 mm on the Saginaw's numbers so that the
  nut and a wrench clear the bead, and place it on the Wiegmann's door with the other door holes (C-01e, C-20). In
  `make_drawings.py`, draw the door as the door, with its opening, gasket line and ground stud.
- **Who, when:** PR 506's next pass with PR 504's; before any door hole is cut (Jan 4-6). This matters for the fix
  C-20 asks for: adding PR 506's four gas ports to the programs at PR 506's places would cut this hole by machine.

### C-13, with C-04 and C-06. The piston drive is not drawn, does not fit, and nothing seals its rod

- **Place:**
  - PR 294 `budget-35k/README.md` "Motion" (`154942fd`): the Zaber X-VSR20A is replaced by a BYU-built SFU1204
    ball-screw piston; "The pieces (base plate, nut-to-platen carrier, motor bracket, rail base) are made at BYU
    in January". The basis it cites, `../pareto/byu-built/checks.md` (`5420a486`), checks thrust and resolution,
    not fit. The Jan 4 list buys the parts (rows A07 to A16: a 200 mm screw, 150 mm rails, bar stock).
  - PR 294 `cad/ft_model.py` (`755ca3e0`) still carries the X-VSR20A (`bench_z = -272.6`, "leaves a 10 mm riser
    under the X-VSR20A") and `fab/parts.py` its bracket MK-15. No file under `fab/`, `cad/` or PR 504's
    `shop/programs/` draws any piece of the screw drive (searched on all fourteen heads).
  - PR 562 (`85ab455`) `build-modules/cad/README.md` (`02ce8ab0`), the only CAD of the drive: "The module and the
    port fit FT-1. The drive does not fit as planned." The motor hangs 157 mm under the bench top; it needs a
    141 x 117 mm opening in the bench top, 162 mm risers, or a belt fold. Its "Not done yet" list: the tower,
    hanger and carriage-arm plates are not drawn, and the bar stock on the list does not make them.
  - Rod seal: PR 504's floor program cuts for the gland MK-07; PR 562 replaces MK-07 with a Ø57 port and a "port
    plate S"; `bought.csv` row "L8 + bed" says MK-07 was left out of the machining order for that reason. Port
    plate S is not drawn. So no part that seals the rod hole is on order or drawn, except MK-07's lathe program
    in PR 504.
  - Bench: the Jan 4 list buys one (row B1) and PR 500's `install/bench-assembly.md` (`11a2923c`) is written for
    it; PR 562's `budget-35k/decisions.csv` (`f1e5007f`) uses the bench already in CB 154 and counts the saving.
- **What goes wrong:** machining starts Jan 4-6 with no drawing for four pieces of the piston, and the frame,
  bench, screw and rails are ordered Jan 4 for a layout that has not been chosen. By the list's own estimate the screw kit
  and rails are 2 to 5 working days away, so a wrong length costs about a week and under $100 (L20; the cold
  report said 8 to 12 days and two weeks, which is the motor cable's lead, not the screw's). The frame and the
  bench are the lines that cannot be changed cheaply after Jan 4.
- **How I know:** measured on the files. **Second check:** my own stack-up from catalog sizes
  ([`checks/piston_stack.py`](checks/piston_stack.py)): 208 mm between the box's underside and the bench top; the
  drive is about 293 mm long with the 200 mm screw and 343 mm with the 250 mm one, so it ends 85 or 135 mm under
  the bench top. Different method, same conclusion as PR 562's CAD. For the rod seal, PR 504's own hole table:
  its five floor holes fall inside PR 562's Ø57 port, so cutting them first does no harm (this corrects my first
  summary, which called it a wrong hole in the only box).
- **Smallest fix:** choose the layout; then draw the four pieces and either make MK-07 from PR 504's program or
  draw port plate S; then set the screw (200 or 250 mm), rails (150 or 200 mm), bench and frame lines to match.
- **Who, when:** Sterling decides by Jan 3; PR 562's next pass draws.

### C-02, L01, E-14. Three chillers, and the electrical files size the circuit for the one that was ruled out

- **Current:** PR 294's Dec 19 plan (`shop/jan4-changes/cooling.csv`, `af4cc85c`; header note of
  `cooling/series.md`, `57e3c952`): a Boss CW-6000 only as a 110 V DH or DI, else a CW-5200; a Procon booster
  pump; relief at 35 psi; the laser alone on the chiller line and the dump on tap water.
- **Stale:** the budget's CW-5300DH and 45 psi relief (`budget-35k/adds.csv` A06, A39, `decisions.csv` L10w, the
  body of `series.md`, `shop/order-now.md`); the CW-6000DN in the power budget, PR 500's `install/`, PR 506's
  wiring and PR 510's config; `README.md` section 3.2 "Water", which still puts the dump in the series loop.
- **What goes wrong:** the list orders a chiller about $800 dearer than the budget carries, which fails the cap
  on PR 294 alone: by $40 on a rerun of `budget.py`, and by about $500 once the Dec 19 change lines are counted.
  (The Jan 4 list's own totals, `shop/out/jan4-totals.json`, are $1,256 above the plan it started from, $798 of
  that the chiller and its freight; `budget.py` reads `adds.csv`, which has none of those lines. The Dec 19 review
  said "about $400 over". The cold report gave only the $40.) TEYU's page gives 0.4 to 10.1 A for the DH and DI and 7.5 to
  17.4 A for the DN: with the booster's 5.0 A, a DH or DI is 15.1 A on the 20 A circuit and a DN is 22.4 A. The
  fallback draws less: TEYU's CW-5200 page (read by the retry run, "for reference only") gives its two 110 V
  models 0.5 to 5.5 A (DHTY) and 0.6 to 6.7 A (DITY), so 11.7 A at most with the booster. The booster's motor
  has a row in the power budget, but not on circuit C: row F puts its 5.0 A on "a 120 V receptacle
  with 5 A to spare, not B", and the Dec 19 change line A37 allows circuit C or that receptacle. No file chooses,
  and the booster's dry-run relay is on no electrical list. (Corrected Dec 29: I first wrote that the booster is
  on no electrical list.) At 45 psi a blocked laser line reaches about 3.4 to
  3.7 bar, at or over IPG's 3.5 bar limit.
- **How I know:** measured on the files; TEYU's page (helper's read); calculated. **Second check:** two slices
  reached it independently from different files.
- **Smallest fix:** write "DH or DI, not DN" on the order row; set A06, A21, A39 and L10w to the choice; one row
  that says whether the booster is on circuit C or on row F's receptacle, with its relay. **Who, when:** Sterling, Jan 4. Detail: [`ledger/`](ledger/README.md) L01,
  [`electrical/`](electrical/README.md) E-14.

### L02 to L08, M7. The Jan 4 list has to be regenerated from a corrected ledger

Detail and evidence for each are in [`ledger/README.md`](ledger/README.md); I confirmed L02 and L08 on the files.

| Id | What the list or ledger says | What is current | What goes wrong |
|---|---|---|---|
| L02 | `adds.csv` and `bought.csv` A30: rev A board, "re-order pending" | round 6, `control/scan-controller/study-rev-a1/round6/order/` on PR 653 (`7cfebea4`); no ledger row or price | regenerating the list today adds a rev A line. Ordered Jan 4 at the ledger's own lead time, the board arrives about Jan 13-18, after its Jan 12 need-by |
| L03 | 15 V supplies "pending"; a conditional line | not bought (Sterling) | a conditional line is easy to skip; the head's incoming test needs them inside its return window |
| L04, E-02 | three laser cords on three branches (molded C13 cord; loose plug on 12/3 cord; a second loose plug) | decided by the laser's inlet, readable Dec 28 | PR 500's cord cannot plug into a C14 inlet; the molded 15 A cord sits behind a 20 A breaker |
| L05 | Saginaw everywhere under `fast-track/`; a conditional re-order, an alternative box, a second latch | Wiegmann, ordered | a second box (about $700) and a latch for the wrong box |
| L06, M7 | list written Dec 19 (`a308c8c4`), ledger Dec 22 (`154942fd`) | neither has Dec 23-26 | rerunning the list's own script changes it (414 to 413 lines) |
| L07 | 50 of the 55 lines the open PRs add to "buy now" (about $3,000) are not on the list; 39 of 47 they removed still are | each PR's `adds.csv` | parts for wiring day, the build powder and the modules are not ordered (corrected Dec 29: PR 517's five lines are the powder, its freight, a bar, cans and isopropyl alcohol, not gas-monitoring parts). Among the lines still there: the old piston's cut-outside bracket and riser, MK-15a and MK-15b (rows B0151, B0152, about $160), which PR 562 removes |
| L08 | interlock station: 4-hole box, IDEC HW1K-2PB11 key switch, 2 x D4NS-2CF | PR 506 (`2837a3a`): 5-hole box with START, Schneider XB5AG21, 3 x D4NS-4CF | no hole for START, a key switch read at 27 weeks, two switches for three positions, G1/2 entries where the glands are M20 |
| E-03 | head and laser cables on the order rows are for the RTC4 card | `shop/jan4-changes/power.csv` (`eb680683`) | wrong cables; POWER IN's mate must be a DE-9 female (SCANLAB's pin-out sheet) |

**Who, when:** whoever keeps the ledger, by Jan 3; Sterling picks the board quantity and the chiller.

### C-07. On the big bed the box runs above the relief's set point, with the exhaust parts the list buys

- **Place:** PR 506 `wiring/GAS.md` section 3 (`beb60dba`) and PR 517 `gas-monitoring/README.md` section 3.3
  (`82b4d09a`) set the relief at 18.5 mbar (window 18.5 to 20) on the strength of "bigger bores": 14.9 mbar while
  lasing, 16.5 with a loaded filter. PR 294's Jan 4 list (`a308c8c4`) buys the smaller parts: a 3/4 x 0.065 in.
  main (B0298), a HEPA housing with 1/2 NPSC ports (B0288) and a reducer into it (B0273), and no 1 in. line.
  `parts.csv` G3b's own note says three of the larger parts (the 3/4 in. bulkhead, the 1 in. hose and its barb)
  were dropped on Dec 10. What the list buys is a mix: its thin-wall 1/2 in. branch tube is one of the larger-bore
  parts.
- **What goes wrong:** at the T3 bed's 86 L/min the box sits at 18.7 mbar with a new filter and 20.2 loaded (the
  line as ordered; the repo's own "as drawn" case is 19.6 and 21.2), so
  the relief is open during every layer, argon goes to the room instead of the exhaust, and the pressure is at
  the lift point PR 506 gives for the Saginaw's door (the Wiegmann's, on four clamps, is higher by the chamber
  study's estimate: C-01d). The Ø40 bed at 27 L/min is not affected (8.5 to
  8.8 mbar), so first coupons can run.
- **How I know:** calculated: [`checks/exhaust_pressure.py`](checks/exhaust_pressure.py) runs the repo's own
  `exhaust_budget()` with the bores as ordered. **Second check:** an independent estimate of the same line
  (friction and fitting losses from first principles) gives 22.8 and 24.4 mbar. Both are over 18.5. Third: the
  design says so itself for the line "as drawn": PR 506 `wiring/out/gas-calc.md` (`08b2b811`) gives it no relief
  window, and PR 505 `procedures/08a-hepa-change.md` (`76bc5972`) quotes PR 517: "don't run". No open PR's
  `adds.csv` has the larger-bore parts, so merging them does not put them on the list.
- **Smallest fix:** put the larger-bore exhaust parts back on the list, or re-derive the relief for the line as
  ordered. **Who, when:** PR 506's next pass and Sterling; before the T3 bed runs. The parts are cheap, so Jan 4
  is the cheap moment.

### C-15. The machining order is on hold over a question the repo can answer

- **Place:** PR 294 `budget-35k/bought.csv` row "L8 + bed" (`154942fd`): window ring, flange, well block, heater
  plate and ten MK-05 discs, "on hold since Dec 20 over a DFM question on MK-05 (countersinks in the drawing,
  plain holes in the STEP)". Needed Jan 6 (window stack) and Jan 7 (bed).
- **What I found:** `fab/out/xometry/step/current/MK-05.step` (added `0605bf17`, Dec 19) has three 45° cones on
  three Ø2.4 holes, and `fab/parts.py` line 1022 (`fbc41e0a`) draws the same: "M2 x 4 flat head ISO 10642; heads
  0.1-0.2 below the top". The discs' top is the powder plane, so the countersinks are needed. The vendor holds an
  older STEP. The repo does not say whether the vendor was answered.
- **Added after the comparison:** the Dec 19 review counted three differences on these discs, not one
  (`shop/rubber-duck-dec18.md` section 3). I re-parsed the Dec 19 STEP: it is Ø39.80 (one cylinder of radius
  19.9 mm) where the vendor's copy measured 39.60, and it has the countersinks. The third difference is not in
  any STEP: the drawing asks for a glass-bead blasted top face and the quote's finish is "Standard". So the answer
  to the vendor has three parts, and the blast is either added to the quote or done at BYU.
- **How I know:** I parsed the STEP. **Second check:** the drawing's source agrees with it.
- **Smallest fix:** send the Dec 19 STEP and say which finish the top face gets. **Who, when:** Sterling, now.

### C-16. Two schedules, and the return windows on the used laser and head

- **Place:** PR 294 `budget-35k/bought.csv` row L1 (`154942fd`, Dec 22): "laser on the bench Jan 8; full power at
  S2 about Jan 13". `shop/out/late-dates.json` (`bab8a046`, Dec 19), the Jan 4 list's own dates: full power Jan 25
  (middle case) to Jan 27. The laser's 30-day guarantee runs from delivery under OCO's own terms (Dec 28), so it
  closes about Jan 27. The head, the trace analyzer, the stage and the lens were bought on eBay and came late,
  and eBay counts a late package's 30 days from its estimated delivery date (its Money Back Guarantee policy:
  "delivered/collected after the estimated delivery date" -> "Estimated delivery date"). By `bought.csv`'s own
  estimates the head's window closes about Jan 23, the analyzer's and the lens's about Jan 22 and the stage's
  about Jan 23; row M1d still says Jan 29, from the estimate eBay replaced. **Corrected Dec 29 by the retry run:**
  this entry first said the head's window closes about Jan 27 as well. PR 563 (`de42c333`, Dec 18), which
  targets PR 294 and had not been read, had the rule (`shop/returns.md` item 6), and PR 620's every-step
  storyboard (`05e4f50d`, Dec 22, `video/every-step/ch6/STORYBOARD.md` line 25) gives the head's eBay window as
  "January 21–25", with the head driven from the board "by Friday January 15", a plan that assumed the board
  ordered on Dec 18.
- **What goes wrong:** by the list's dates the first full-power run falls in the last two days of the guarantee,
  before the box change and the board re-order are counted. **Second check:** PR 505 (`59cf1d8`)
  `procedures/01-receiving.md` (`7a0f8973`) already lists "Whether the laser's 30-day guarantee can cover a
  full-power test" as open.
- **What makes the head's date matter:** PR 563's test of the head (T-L3) pairs it with the RTC4 card in a
  borrowed PC, but PR 294's `budget-35k/decisions.csv` defers the card and the PC ("none now"), so the only thing
  that can move the head is the scan controller board, whose round 6 is not ordered yet. A board ordered around
  Jan 4 leaves little or no bench time before about Jan 20, when a return would have to be opened.
- **Smallest fix:** one schedule; today, read the return-window date on each eBay order page; plan the head's,
  the analyzer's and the stage's tests on the bench by about Jan 20 and the laser's by about Jan 25, apart from
  the machine's build. If the head's window is Jan 23, ask its seller for more time, or at least power the head
  (rails set and metered first, E-04) and read its status inside the window, and order round 6 as soon as it is
  final. **Who, when:** Sterling, today for the dates; the schedule audit; Jan 4.

### E-04. The step that sets and checks the head's ±15 V is only in a video storyboard

- **Place:** `parts.csv` L6 (PR 294, `154942fd`): "adjustable 13.5-18 V, so 16.5 V is in range". No step in
  PR 506's bench tests, PR 649's bring-up, PR 505's procedures, PR 508's marks or `control/README.md` sets or
  meters the rails with the head's plug out (two searches by the helper). PR 563 (`de42c333`, outside the audit's
  list; read by the retry run) `shop/returns.md` test T-L3 step 4 says "Power the head from L6 (±15 V)", also
  with no step that sets and meters the rails first. PR 620's storyboard (`05e4f50d`, ch6 lines 25 and 31) has a
  third version: pins checked by continuity, then the head powered from a bench supply limited to 0.5 A, with
  its own open question whether the lab has one. Any of the three protects the head; none is in a step list.
- **Corrected Dec 29.** This entry first said nothing sets or checks the rails. The every-step video storyboard
  does, on every head: `video/every-step/ch4/STORYBOARD.md` lines 24-25 and 106 (`6b365f70`, Dec 17): "set each
  supply to about 15.3 volts", then "read every pin with a meter on the live cable", head unplugged.
  `cad/out/electrical.md` line 24 also says to set the supplies up by the cable's drop. The at-source recheck
  found both; the first search had left the video folder out. A storyboard is not what a builder works from, so
  the finding and its rating stand.
- **What goes wrong:** the head's limit is 16.5 V a rail. A trimmer at the top of its range gives 18 V a rail.
  The head is used and has no spare. The supplies ship at 15 V, so this needs someone to turn the trimmer; hence
  should-fix, not must-fix.
- **Second check (mine):** Mean Well's HDR-150 spec sheet, read directly: 15 V model adjusts 13.5 to 18 V, and its
  over-voltage protection acts at 18.8 to 22.5 V, so nothing in the supply stops a rail between 16.5 and 18 V.
  It also rates the 15 V model at 8.55 A on 115 V input (9.5 A is the 230 V figure), still over the head's 6 A.
- **Smallest fix:** copy the storyboard's two steps into the head's power-up list: plug out, set each supply to 15.0 to 15.5 V (the storyboard's 15.3 V is inside that), meter the
  DE-9 (+15 V on 4, 0 V on 3, −15 V on 1), then plug in. **Who, when:** PR 649's next pass; before the head's
  first power-up.

### E-02, E-12. The laser's cord, breaker and control connectors wait on reading the laser itself

Four statements of the laser's supply (15 A or 20 A, terminal block or C14 inlet) and a cabinet cable map for a
24-pin connector this unit does not have ([`electrical/`](electrical/README.md) E-02, E-12; known open in PR
506). **Fix:** read the inlet and photograph the rear panel at the unboxing; then one cord line and the mating
plugs on Jan 4. **Who:** Sterling.

### E-05. Three input boards for the cabinet's ten inputs

Bought Dec 18: an eletechsup 16-channel board (`bought.csv` C3). PR 506 calls that board "the error" and
specifies a BYU-built 12-input opto board; PR 510's I/O list moves two inputs to a Waveshare module nobody has,
while its as-bought setting puts them back on the Pi's pins. **What goes wrong:** on wiring day (Jan 5-7) it is
not settled which board the interlock inputs land on, and if it is the BYU-built one its parts are among PR 506's
lines that are not on the list (L07). **Fix:** read the bought board when it lands and write its job into
`bought.csv`. **Who, when:** Sterling and PR 506's next pass; Jan 5. I could not find the bought board's data
sheet (the vendor's page refused the runner and a search found none).

### C-23. The cover slide: the list buys uncoated, the optics note says V-coated (found in the comparison)

- **Place:** PR 294 `shop/out/jan4.csv` row "L8b (B0096)" (`a308c8c4`, Dec 19) and `parts.csv` L8b: two Esco
  P140040 slides, "uncoated", with the note "the optics reviewer's change file leaves it as the plan has it".
  Against it: `process/out/ft1t3-optics.md` (`5aaa85fe`, the same day): "Use a V-coated slide".
- **What goes wrong:** an uncoated slide reflects 3.4 % a face: 13.5 W a face at 400 W, and 6 % less power at the
  plate than the process settings assume (stack transmission 0.915 against 0.975 in the note's own table). The
  note puts the ghost at 590 kW/cm² where it focuses, against 44 kW/cm² with a V-coat.
- **Which is current:** undecided. The assumptions audit marked it inconsistent (LAS-10); the Dec 19 review
  simulated with the uncoated slide and left the order alone. The list's own slack lets this wait until Jan 13.
- **How I know:** measured on the files. **Second check:** calculated: fused silica at 1070 nm (n 1.4496) reflects
  ((n − 1)/(n + 1))² = 3.37 % a face, which is 13.5 W of 400 W and 6.6 % for the two faces.
- **Smallest fix:** decide it with the optics audit's result; if V-coated, change the row before it is ordered.
- **Who, when:** Sterling, by Jan 13 (the row's own latest approval day).

### C-21. The controller refuses the committed build programs (found after the cold report)

- **Place:** PR 294 (`499a3a4`) `process/out/build_first_coupons_15mm.npz` (`61826046`),
  `build_t3_three_bars_11mm.npz` (`8309e62d`), `rung1_bare_plate.npz` and `rung2_single_tracks.npz` (`a2e3b226`),
  against PR 556 (`6b4855a`) `control/ftctl/hw/xy2.py` `default_limits()` and `check_list()` (`6b4855a3`).
- **What I ran** ([`checks/programs_vs_controller.py`](checks/programs_vs_controller.py), every layer through the
  host's copy of the controller's rules, as stored and as the supervisor hands it over):

  | Program | Layers refused, as stored | As handed over | Rule |
  |---|---|---|---|
  | First coupons, Ø40 bed | 216 of 500 | 298 of 500 | `RUN_SLOW` (marks about 20 µm long), 4 `MARK_SHORT` |
  | T3 bars, default limits block | 366 of 366 | 366 of 366 | `GATE_LONG` until the board's time is measured with JP2 fitted |
  | T3 bars, JP2 fitted and measured | 84 of 366 | 242 of 366 | `RUN_SLOW`, `MARK_SHORT` |
  | Ladder rung 1, bare plate | 1 of 1 | 1 of 1 | `POWER`: four of its 18 settings are 400 W |
  | Ladder rung 2, single tracks | 1 of 1 | 1 of 1 | `POWER`: ten of its 25 settings are 305 or 355 W |
- **What goes wrong:** on the controller that will run them, none of the four committed programs runs as it is.
  The first two are known: PR 556's own README says the coupon program "needs fixing before first light on this
  path", and its supervisor now stops such a program at the recipe check. The two ladder programs are new: they
  were made on Nov 27 for a 400 W ceiling, PR 294's own table still passes them
  (`control/custom-control/out/program_limits.csv`: 400 W and 355 W, 0 layers failed), and PR 556's ceiling is
  300 W until IPG answers on back-reflection protection. The ladder is the first thing run after the power
  check, so this meets the same undecided question as C-08.
- **How I know:** simulated on the files (no hardware). **Second check:** my counts for the first three rows equal
  PR 556's README (216; 298 and 242) and the system review's `checks/refused_layers.json` to the layer; the
  ladder's powers were read from the programs' own settings and agree with PR 294's table.
- **Smallest fix:** regenerate the four programs against PR 556's limits (no marks under the speed floor's
  length, ladder settings at or under the ceiling), and run this check in the process folder's tests. Decide the
  ceiling with C-08's owner.
- **Who, when:** a follow-up run on PR 294's `process/` after PR 556 merges; before first light (about Jan 13).
  It holds no order.

### C-26. The percent-oxygen transmitter is deferred, and the supervisor cannot purge without it (found in the comparison)

- **Place:** PR 294 (`499a3a4`) `budget-35k/decisions.csv` row 16 (`b3a2edb6`): the exhaust's percent-range
  transmitter (G6) is deferred until after first coupons, "the lid opens after a timed air purge". It is on no
  purchase list. Against it: PR 556 (`6b4855a`) `control/ftctl/supervisor.py` lines 290-296 and 483 (`7a28119c`)
  and PR 510 (`bda5bdc`) `supervisor.py` lines 348-354 (`9977d0a6`): a missing percent signal raises the fault
  `O2_HIGH`, and the trace analyzer's sample valve opens only on that reading. PR 510's as-bought set
  (`config.py` `now_set()`, lines 595-605, `25cc70dd`) does not switch the sensor off.
- **What goes wrong:** the software for the machine as bought is spread over three branches, and no head has two
  of the three pieces: PR 562 (`85ab455`) has the path without the transmitter (`Gas.pct_fitted`, `--no-pct` and a
  test), PR 556 has the scan controller board's driver, PR 510 has the as-bought set. On PR 556 or PR 510 as they
  stand the supervisor faults at start-up and never purges. The simulator hides it: it always supplies a percent
  reading.
- **Which is current:** the deferral, with PR 562's change. The cold report listed this deferral under "Checked and
  found consistent" because the ledgers agree with each other; that was too narrow.
- **How I know:** measured on the files: my count over the 14 heads finds `pct_fitted` under `control/ftctl` on
  PR 562 only, `hw/xy2.py` on PR 556 only and `now_set()` on PR 510 only. **Second check:** three branches say it
  in their own words: PR 505 `procedures/06a-operating-sop.md` lines 124-126 ("so it can't purge"), PR 562
  `build-modules/README.md` lines 505-508 ("FT-1 as bought could not have started a build") and lines 808-809
  ("Whichever merges second should set `gas.pct_fitted=False` in `now_set()`"), PR 517 `gas-monitoring/README.md`
  line 371. A helper re-checked each quote at source.
- **Smallest fix:** at merge, carry PR 562's change onto the branch that has `hw/xy2.py` and set it off in
  `now_set()`. Or put G6 back on the Jan 4 list. **Who, when:** whoever merges PRs 556, 510 and 562; Sterling by
  Jan 4 if the transmitter is bought instead.
- **Before choosing the software route (C-35, found Dec 29):** without the transmitter, the only thing that says
  the box is back at air before the lid opens is a timer: 28 min in PR 562's supervisor
  (`config.py` `timed_vent_s()`, `fbe84319`), "at least" 19 min by hand in PR 505's procedure. Both assume
  10 L/min of air through the vent. PR 506's gas design (`wiring/GAS.md` line 32, `beb60dba`) gives the vent one
  normally closed valve on a tee after the argon flowmeter; the exhaust leaves through a check valve; and no pump,
  air supply, inlet filter or vent flowmeter is on any list. With the transmitter fitted, a vent that moves no
  air shows itself (the supervisor waits, then stops on `O2_TIMEOUT`); with the timer it does not. I rated this
  later and passed it to the gas and safety audits, because the hand procedure also has a portable oxygen meter
  read at the lid; it still belongs in this decision.

### C-28, C-29. A button and a beat the software needs are on no list (found in the comparison)

- **Place:** PR 556 `control/ftctl/scanctl.py` lines 227-228 (`7a28119c`): the supervisor prompts "press PERMIT
  RESET at the station (on the bench: SW2 on the scan controller board)". PR 653 `spec.md` lines 112-114 and 211:
  the board's permit latch "sets only on RESET", from SW2 on the board or "a panel button on J9", which is a bare
  2-pin header. Against it: PR 506 (`2837a3a`) `wiring/out/bom-rows.csv` row W17 (`a500af62`): the station's five
  holes are E-stop, key, RESET, START and EMISSION, and that RESET is the safety relay's (`core-maps.csv` line
  10). The Jan 4 list's box has four holes (L08). The board's enclosure has no opening for a button.
- **What goes wrong:** every build starts, and every dropped permit is cleared, by pressing a switch that today
  exists only on the board inside its box. PR 505's own drafts do not allow that: `procedures/06d-alignment.md`
  rule 14 (`9fe69080`) opens the board's box only under lockout, which turns the board off, "So no closed-box
  task can run until J9 has its button or the LSO agrees another way", and question LSO-L5 puts it to the LSO. So
  by the procedures as drafted, nothing with the laser on can run until a part that is on no list is wired.
- **The heartbeat (C-29, rated later):** the gate also needs a 20 Hz beat from the host. PR 556 added its source on
  Dec 25 (a spare Pico, `control/xy2-100/host-beat/`, `c029c66c`) and lists what other documents then need: "one
  more Pico and a USB lead", "a hub as well" (it is the sixth USB serial device on four ports), and a source and
  return for wire 851. PR 506's wire list still has that wire's source "open" (`wire-list.csv` line 184), PR 505
  still says nothing sends the beat, and no purchase list has the Pico, the lead or the hub.
- **How I know:** measured on the files; no row on the 14 heads names PERMIT RESET, a panel RESET or J9 in a
  parts, wiring, bought or Jan 4 list. **Second check:** PR 556's own README says so under "What other documents
  need. They are not changed here" (`control/xy2-100/README.md` lines 509-514); and the two branches give the
  press in different places (after EMON on PR 505, before the laser is configured on PR 556).
- **Smallest fix:** a sixth hole at the station (or a small second box), a momentary button and a 2-core lead to
  J9; the Pico, its lead and a hub; all on the Jan 4 list with L08's station parts. One order of the press in the
  procedure and the code. **Who, when:** PR 506's next pass and whoever keeps the ledger; Jan 4, because it
  changes which station box is ordered.

### C-32. Nothing is drawn to hold the dump that was bought, or its lens (found by building every piece on four branches)

- **Place:** PR 517 (`4395741`) `fab/parts.py` `mk31()` lines 3390-3468 (`31896bd4`, Dec 18), with a posted
  program `fab/gcode/MK-31_B.ngc`: a stand for "The EKSMA 990-0820 beam dump", a Ø88.9 plate on three legs with a
  boss for the M6 tap in that dump's base. PR 294 (`499a3a4`) `cad/ft_model.py` lines 1346-1353 and
  `cad/vendor/laser-optics/lo_parts.py` `dump_stand()` (`755ca3e0`) model the same stand, and
  `shop/out/jan4.csv` row B0330 (`a308c8c4`) still buys its M6 x 30 screw. Against them: `budget-35k/bought.csv`
  row L9 (`154942fd`) and `README.md` section 3.2 item 4 (`57e3c952`): the dump that was bought is Kentek's
  ABD-2CNP, and it works only with a Ø6 mm lens held about 120 mm above the focal plane, on the beam.
- **What goes wrong:** the power check at S2 (about Jan 13) needs two made parts that nobody has drawn. The lens
  holder is the one that matters: the lens's clear aperture is 5.4 mm, and with the lens 0.5 mm off the beam
  0.4 W of 400 W lands on its rim, rising fast beyond that
  ([`checks/dump_small_circle.py`](checks/dump_small_circle.py)). MK-31 as drawn cannot be used: the Kentek is a
  69.8 mm square body 137.9 mm long, sold "No Stand", and its page shows no M6 in a base. With the laser's
  guarantee closing about Jan 27 and the head's return window about Jan 23 (C-16), a week lost here is a week
  of the test time those windows allow.
- **How I know:** simulated: I built every made piece from each branch's own `fab/parts.py`
  ([`checks/pieces_by_head.json`](checks/pieces_by_head.json)). As a made piece MK-31 exists only on PR 517 (the stand
  is in the CAD model and the BOM on every head), and it takes its dimensions from the EKSMA's entry (`M.LO.EKS`). **Second check:** on all 14 heads, no file under `cad/` or
  `fab/` names the Kentek; Kentek's product page gives the body's size, "No Stand", four 4-40 holes on the front
  face and a stand sold separately, and no mounting thread; and the Dec 19 review says the same in its own words
  ("the stand (MK-31) and the lens holder aren't drawn", `shop/rubber-duck-dec18.md` line 1164) and set the dates
  (line 1266: "drawn by Jan 6, made by Jan 11"). No branch has work toward either date.
- **Could not check:** how the Kentek mounts (its drawing is not in the repo and its page gives no thread). Its
  STEP model is on the product page.
- **Smallest fix:** decide between a made stand and Kentek's own (sold separately, in stock on Dec 28); draw the
  lens holder either way, for the lens that is ordered (Ø6 mm, or the Ø9 mm alternative if the collimator turns
  out to be the 7.5 mm one). Drop MK-31's EKSMA version and screw row B0330 when PR 517 merges.
  **Who, when:** Sterling for the choice; a CAD run on PR 294; drawn by Jan 6 and made by Jan 11.

### M1, M2, M4. What the merge breaks without a git conflict

- **M1:** the BOM's row numbers shift when the PRs' lines are merged (578 to 617 rows), and 362 of the 381 row
  numbers that `bought.csv`, `decisions.csv`, `adds.csv` and the Jan 4 list cite then point at another row (the
  laser's purchase would be marked against the scan head's row). Nothing fails.
- **M2:** 18 added-line ids are used twice (A32, A33 on PR 517; A40 to A53 on both PR 506 and PR 562).
- **M4:** the ten scripts two PRs edited do not run after a mechanical merge, so nobody has computed the merged
  plan against the $35,000 cap.
- **Second check on M4 (mine):** [`checks/merged_cap.py`](checks/merged_cap.py) sums each PR's own additions and
  cuts and counts a line two PRs both cut once (PRs 517 and 562 both cut the same $680 of cylinder parts). By
  that estimate the merged plan has about $1,350 to spare; with five assembled boards about $1,200; with the
  CW-6000 and its freight about $400; and if the bench is bought as the Jan 4 list says, it is about $350
  **over**. The Wiegmann box and the round 6 board are priced in no ledger file. Take about $460 off each of these
  figures for the Dec 19 change lines that no `adds.csv` carries, unless they repeat lines the open PRs add
  (not measured): about $900 to spare, about $0 with the CW-6000, about $750 over with the bench as well.
- **Fix, who, when:** in [`merge/README.md`](merge/README.md); whoever merges; the cap result before Jan 4.

## Later

| Id | What | Current | Fix |
|---|---|---|---|
| C-01b | Deck plate MK-01's stud holes: the shop file has four Ø5.5 holes for "#10 panel studs"; the model, both makers' STEP files and the chamber study have Ø8.4 studs with Ø15.9 collars | the model's Ø18 holes at the front pair under clamp cups, the back pair cut flush; cups 12.7 mm deeper on the Wiegmann | redraw MK-01's holes in `fab/parts.py`, add the cups as a made piece, regenerate `O10101` and `O10102`, before MK-01 is cut (detail under C-01) |
| C-01d | Door-lift pressure: PR 506 sets the relief under a 22 mbar lift for the Saginaw's door; the chamber study gives the same door 85 mbar and the Wiegmann's about 345 mbar | the Wiegmann's door lifts later; the figure is an estimate | pressure-test the closed box before setting the relief; say in `GAS.md` which figure it is set under |
| C-01f | MK-02e (26.6 mm tall) and MK-10a (108.9 mm long) follow the door's inner face, 226.52 mm on the Saginaw | 225.69 mm on the Wiegmann's STEP: about 25.8 and 109.7 mm (was should-fix until the STEP was measured) | read the height off the box with the clamps tight, then face either part to it |
| C-03 | Recoater speeds default to 40 and 104 mm/s; the stage that was bought tops out at 26 mm/s (Zaber's page). PR 510's as-bought setting clamps the spread, not the return | 26 mm/s | clamp `return_speed` too; rerun the layer-time figures |
| C-05, L20 | Screw 200 mm and rails 150 mm on the list; PR 562 needs 250 and 200 for the tall module | PR 562's, if the tall module stays | decide with C-13 (should-fix there) |
| C-09 | Eyewear: 3 pairs and ">950-1080 nm" (`parts.csv` S2) against 2 pairs and "950 - 1070 nm" (`execution-plan.md` line 232). The laser is 1070 ± 10 nm | 3 pairs; the band is for the safety audit | read Thorlabs' sheet before buying |
| C-10 | Hopper MK-08: the list cuts PR 294's 35 mm walls; PR 511 (`cc3a034`) made them 60 mm with a dose factor of 2.0; PR 562 still says 30 cm³ and 1.8. Built from source, the wall pieces are 34.0 mm tall on PRs 294, 504 and 517 and 59.0 mm on PR 511, and PR 511 did not regenerate the two flat patterns a cutter is sent (still Dec 12's) | PR 511 | merge PR 511 before the list is regenerated, and regenerate both flat patterns |
| C-11 | Leak test: PR 506 passes at 83 s from +5.0 to +3.0 in. w.c.; PR 510's monthly mark (5 mbar in 10 min) is 6 times tighter, so a box that just passes one fails the other ([`checks/decay_marks.py`](checks/decay_marks.py)) | PR 506 for commissioning | say the monthly mark is a trend check, or align them |
| C-12 | PR 562's port, dowel holes and port plate S are in no file under `fab/` or `cad/`; PR 504 has lathe programs for parts the vendor made; PR 517 changes stock after PR 504 posted its programs | | draw the port in `fab/parts.py` before MK-01 is cut |
| C-14 | Idle argon flow: 5 L/min in `config.py` on every control branch, 2 L/min in PR 506 (set by a needle valve) | PR 506 for the valve; undecided for the cool-down | decide it: the assumptions audit reads 2 L/min (between scans) and 5 L/min (cool-down) as two settings, and PR 506 has no 5 L/min path |
| C-17 | The as-bought machine is the `--now` flag on PR 510 only. PR 510's `Stages.piston` and PR 562's `Motion.drive` are two switches for one choice (20 mm of travel in one, 150 mm in the other); defaults everywhere are the Zaber stages that were not bought | PR 510's as-bought set | one switch, defaulting to what was bought |
| C-18 | PR 498's fastener schedule: 25 of 126 joints are on replaced or box-specific parts (the Zaber piston, the Saginaw's hinges, latches and studs, the EKSMA dump, MK-07); none for their replacements | PR 294 | re-cut after C-01, C-04 and C-13 settle |
| C-29 | The heartbeat's Pico, its USB lead and a hub are on no list; wire 851's source is "open" on PR 506; PR 505 still says nothing sends the beat | PR 556 (`c029c66c`) | add the three parts on Jan 4; see C-28 |
| C-30a, b, c | The safety sheet's hazard distances (√2 short), its "/STOP ... in hardware" sentence, and the kit sheet computed for the 300 W laser | the 1/e form; the board's spec; 400 W | fix with E-01 (must-fix there) |
| C-31 | MK-02e: PR 294's drawing source says "NOT RESOLVED", with a program for a 10.9 mm cover; PR 504 settled 26.6 mm from 1-1/4 in. plate with M4 x 40 | PR 504, for the Saginaw | merge PR 504 first; then C-01f |
| C-33 | Beam tube MK-10a: PR 504's two lathe programs (`7e6c9989`) are for a 3-3/4 x 1/8 in. tube held in jaws bored 95.25; PR 517 (`31896bd4`) and the Jan 4 list (row B0564) say that tube is not stocked and buy a 4 x 1/4 in. one, "the OD turned to 95.25". On the tube that is bought, the program's first rapid (X97.25 Z1.0) ends 1.0 mm inside the sawn face, and no program turns the outside. Regenerating is not enough: the generator (`shop/programs/st25y.py` `mk10()`) fixes the outside at 3.75 in. for its moves and takes only the header's stock text from the drawing source | the 4 in. tube | add an OD-turning step to `mk10()`, then regenerate; for the shop audit |
| C-34 | The committed cut files are records of quotes, not release files. Of the Jan 4 list's 28 cut-outside rows, 27 have a committed file that matches PR 294's drawing source (21 STEP files, six flat patterns); MK-09d's only file (Dec 11) is 72 mm wide where the source draws 95 mm, and PR 504 adds a slot over the head's power plug. Five more pieces have two committed files of different shape, and the hopper walls' two flat patterns go stale when PR 511 merges ([`checks/committed_geometry.py`](checks/committed_geometry.py), [`checks/flat_patterns.py`](checks/flat_patterns.py)) | PR 504's source | export from the merged source the day the rows are ordered; for the shop audit |
| C-35 | The air vent before the lid opens, once the percent-oxygen transmitter is deferred: PR 562's supervisor waits 28 min and reports SAFE TO OPEN; PR 505's procedure says "at least" 19 min by hand, and leaves the time to EHS. Both assume 10 L/min of air "through the inlet filter". I found nothing that moves or meters that air: PR 506's gas design gives the vent one normally closed valve, the exhaust leaves through a check valve, and no pump, air supply, inlet filter or vent flowmeter is on any list. With the transmitter the supervisor would wait and stop on a time-out; with the timer it says safe whatever the box holds | neither | name what moves the air and meter it, or buy the transmitter (C-26); for the gas and safety audits |
| C-36 | The trace oxygen analyzer's signal (found Dec 29). The software and PR 506's cable read its 4-20 mA on one fixed scale, 0 to 10,000 ppm (`control/ftctl/hw/pinode.py` `MA_CHANNELS`, PR 510; `config.py` `analyzer_range_ppm` on every control branch; `io-list.csv` G-05). PR 517 (`gas-monitoring/README.md` lines 376-380) expects "a three-range unit, most likely the 0-100/1,000/10,000 ppm" one, and "Builds run on its 0-1,000 ppm range". The maker's manual (Rev 4.0619, section 5.2.6): a three-range unit changes range by itself (factory default "Auto") and its current is full scale on whichever range is in use; "Without use of the TTL signals, the interface device cannot distinguish which range is in use". Read on the fixed scale, a true 500 ppm comes out as 5,000 ppm, and a layer could start only under a true 10 ppm ([`checks/analyzer_autorange.py`](checks/analyzer_autorange.py)). The error is always on the high side: no hazard, a purge that never ends. The 10,000 ppm in the files is the series' widest range from the data sheet; this unit's range code has not been read | neither until the label is read | at the unboxing read the range code; if it has three ranges, take it off Auto (hold Alarm 1 and Alarm 3 until the top range shows) before it is wired, and write that step into the receiving sheet and FT-0's procedure. If its top range is under 10,000 ppm, the 1,000 and 1,500 ppm limits need rethinking with C-26. Remove any jumper across terminals 12 and 13. For the gas audit |
| C-38 | PR 506's beam-tube switch bracket (`wiring/make_drawings.py` lines 356-378) hangs a plate from the lens collar down to z 200 at the tube's +y seam. Its two M4 holes go into taps "at r 58": about the tube's axis that is 9.5 mm outside the collar's rim (air), about the collar's own center 1.0 mm inside its beam bore. Wherever the plate hangs, the opening door's window flange meets the lower switch at 8.3 to 9.5 deg, on the Saginaw's hinge and on the Wiegmann's, so the door opens less than half the 21 deg the bed swap needs ([`checks/pr506_drawings.py`](checks/pr506_drawings.py); the first attempt's helper found 8 to 10 deg with a solid sweep) | PR 294's collar and door | both switches above about z 245, taps in the collar's 9 mm band (world y about 31.7 at x ±15); rerun the door-swing check with the bracket in the model; before the bracket is cut |
| C-39 | PR 506's two window-ring temperature switches (`ts-window-ring`): their M3 taps at r 54 are "on the ring's annulus outside the retaining flange", but the flange is D120 like the ring, so there is no annulus; on the flange's top they would stand in the half-shells' slide-off path. MK-02a/b are being made outside without the taps | PR 294's ring and flange | another seat (a saddle on the door beside the ring, or on the flange's rim), drilled when the parts come back |
| C-40 | PR 506's relief cap: three D3.4 holes at r 26 in a cup whose wall is r 25 to 28 (3 mm), with no flange for the screws | neither | a flange (about D66) with the holes on D52, with C-37's move |
| C-41 | PR 506's earth stud E1 at (20, 20) on the back panel is 2.06 mm from the panel's own mounting stud (21.46, 21.46), inside its D12.7 hole and under its D18.9 nut | the cabinet's studs | move E1 at least 15 mm in, before the panel is drilled |
| C-42 | The stack-light plate: the Jan 4 list's B0429 has D4 stud holes, a D12 cable hole and D6.6 for an M6 into the post; PR 506's has D3.4, D13 (PATLITE's hole is D12.5), D13 for an M12 into the post's tapped 10 mm core and a dowel. PR 506 does not change B0429 | PR 506's plate | replace B0429's file before the Jan 4 order; add the back-right post's M12 tap to the frame's cut list |
| C-43 | The UPS's second cord: PR 500 (`install/ups.md` lines 153-155, 264-265) says its gland and X0 belong to PR 506's wiring; PR 506 assigns all 11 glands, adds one for the camera and none for the cord | neither | a twelfth gland and X0 in PR 506's lists, or a spare named in PR 500 |
| C-44 | The camera's new M32 gland hole in the cabinet's bottom (PR 506: u 575, w 100, "clear of ... the stand") lands 11.25 mm over the cabinet table's right rail, whose top is 30 mm under the bottom (`cad/ft_electrical.py` `TABLE`, PR 294): no M32 gland fits there. The helper's 25 mm shift puts its nut on the stack light's gland | the model's table | move the hole (for example u about 400, w 100, clear of both rails) or leave it uncut while the camera is deferred |
| C-45 | The scan-head frame's cut lengths: `parts.csv` E4 (on all fourteen heads) and `FIDELITY.md` give the posts as 2 x 760 and 2 x 561 mm, the 30-3030 as 5.34 m and the feet as "two 3/8 in. L feet" (#409 replaced them with B2's 5/8 in. plates); the model-generated BOM lines give 2 x 753.2 (the front posts stand on #409's foot plates) and 2 x 561.0, the 2,629 mm the list orders, and 5,286.9 mm. The Jan 4 list's merged 30-3030 row names only the cabinet stand's four lengths of its 30 cuts | the BOM lines | send 80/20 the per-piece lengths from `bom-full/lines/` (with C-01c's eight changes if the feet stay); correct E4 |
| E-06 | The as-bought piston's two 24 V switches have no feed in PR 506's wire list, which has one spare terminal (the helper rated this should-fix; I lowered it: the consequence is suspected and is a day's work at most) | | two terminals in PR 506's wire list |
| E-07 to E-13 | one analog channel claimed twice after merge; RTC rows in the I/O list; heater bus sized two ways; heartbeat 10 or 20 Hz; a 5 V input between 24 V terminals; stale power-budget rows and no USB hub; three ground schemes for the head's link | see [`electrical/`](electrical/README.md) | |
| L09 to L19, M3, M6 | breakers, balance, cylinder deferral worded twice, fallback card price, lockouts, frame hardware | see [`ledger/`](ledger/README.md) | |

**The pattern behind most of these:** nearly every branch forked before the Dec 17-19 changes (used laser and
head, used recoater stage, screw piston, scan controller board in place of the RTC card, Kentek dump, chiller)
and still describes the parts that were dropped. Only PR 510 encodes the as-bought set, and only as an option.
Counts of such mentions in the lines each branch added are in [`working-notes.md`](working-notes.md).

## Design of record

One table, 75 topics, in [`design-of-record.md`](design-of-record.md) (and `.csv`): topic, file, branch, commit,
and a note where the record is itself out of date. In short:

| Topic | Record |
|---|---|
| What was bought | `budget-35k/bought.csv`, PR 294 (`154942fd`), behind on four rows: box, board, 15 V supplies, arrival dates |
| What to buy Jan 4 | `shop/out/jan4.csv` with `shop/jan4-changes/*.csv`, PR 294 (`a308c8c4`), to regenerate |
| Process box | Wiegmann SSN4161208: in no file under `fast-track/`; fitted into FT-1's model in `../pareto/chamber/out/fit_checks.md` (`2eafb0ae`, Dec 12) |
| Geometry | `cad/ft_model.py`, PR 294 (`755ca3e0`), except the box, piston and dump |
| Made parts | `fab/parts.py`, PR 294 (`fbc41e0a`); hopper on PR 511; shop programs on PR 504 |
| Piston drive | the choice: `budget-35k/README.md`, PR 294. The drawing: none |
| Beam dump and power check | `README.md` section 3.2 item 4, PR 294 (`57e3c952`) |
| Scan controller board | round 6, PR 653 (`43c39a4`); its firmware on PR 556 (`6b4855a`) |
| Cabinet wiring | `wiring/`, PR 506 (`2837a3a`), with PR 500's breaker and heater-bus sizes |
| Power and safety function | `install/power.md`, `install/safety-pl.md`, PR 500 (`7fdcf98`) |
| Gas: relief, flows, leak test | `wiring/GAS.md`, PR 506 (`beb60dba`) |
| Cooling | `shop/jan4-changes/cooling.csv` and the header of `cooling/series.md`, PR 294 (Dec 19) |
| As-bought control configuration | `control/ftctl/config.py` `Config.now_set()`, PR 510 (`25cc70dd`) |
| Commissioning marks, procedures | PR 508 (`c7437d4`) except its dump step; PR 505 (`59cf1d8`) |

## Contradictions

100 rows in [`contradictions.md`](contradictions.md) (and `.csv` with every field): 8 must-fix rows (five facets of
C-08, E-01, C-22 and C-27), 38 should-fix, 54 later. Each row gives both places, both values, which is current and
why, and how it stands against the earlier reviews. Twenty-three rows were added on Dec 29: nine from the comparison
(C-01f, C-26 to C-31), three from building every made piece on four branches and importing the committed STEP
files (C-32 to C-34), one from following the transmitter's deferral into the gas design (C-35), one from
reading the trace oxygen analyzer's manual against the software's scale for it (C-36), and one from running the
check PR 506 asks for on its relief hole (C-37), and seven from checking PR 506's own part drawings against
the model (C-38 to C-44: found by the first attempt's last helper, re-checked by the retry run with its own
arithmetic, [`checks/pr506_drawings.py`](checks/pr506_drawings.py) and, for C-44, the cabinet's and the table's
coordinates in `cad/ft_electrical.py`; all later), and one from reading the frame's cut lengths against the
model-generated BOM (C-45, later).

## A safe merge order, and what each step raises

**649 → 653 → 504 → 508 → 511 → 498 → 505 → 510 → 556 → 562 → 506 → 500 → 517.** Do not merge on this
report's say-so alone: the order is chosen by dependency, and seven orders tried give the same hand work (47
files, 129 to 133 hunks). Git's conflicts are all in ledgers, generated files and ten scripts. Detail, the file
lists and how to resolve each kind are in [`merge/README.md`](merge/README.md).
A second count by the retry run, with its own code and another resolution rule, agrees: steps 1 to 4 clean,
and 46 files to resolve by hand against 47 ([`checks/merge_order_recount.py`](checks/merge_order_recount.py)).

| Step | PR | Git: conflicted files (regenerate / by hand) | Also to settle at this step (git does not flag it) |
|---|---|---|---|
| 0 | PR 294 itself | | write the Dec 23-26 facts into its ledger first (box, board, 15 V supplies, chiller), or every later hand-merge of `budget-35k/README.md` carries the old ones |
| 1 | 649 bring-up | 0 | written for rev A; add the ±15 V step (E-04) |
| 2 | 653 scan controller | 0 | point ledger row A30 at `round6/order/` (L02); its note says heartbeat "10 Hz or more", the rest say 20 (E-10) |
| 3 | 504 shop programs | 0 | six box programs are for the Saginaw (C-01); lathe programs for vendor-made parts (C-12); MK-07's program is the only rod seal (C-04); it settles MK-02e and adds MK-09d's slot (C-31, C-34) |
| 4 | 508 commissioning | 0 | the dump step and `dump_circle_layer()` (C-08); calorimeter flow; balance P4 added again by 517 (M6) |
| 5 | 511 hopper | 1 (0 / 1: `parts.csv`) | regenerate the list's MK-08 rows (C-10) |
| 6 | 498 fasteners | 12 (11 / 1) | 25 joints on replaced parts (C-18) |
| 7 | 505 procedures | 16 (15 / 1: `budget-35k/README.md`) | names the CW-6000DN; its item 21 against PR 508 (C-08) |
| 8 | 510 supervisor features | 0 | make the as-bought set the default (C-17); return speed (C-03); monthly leak mark (C-11) and 30 s gates (C-08); I/O rows for a module nobody has (E-05) |
| 9 | 556 firmware | 14 (7 / 7) | RTC rows in the I/O list (E-08); the 0 V sentence (E-13) |
| 10 | 562 build modules | 18 (6 / 12) | carry its no-transmitter change (`Gas.pct_fitted`) onto PR 556's driver and into PR 510's as-bought set (C-26); second piston switch (C-17); ids A40-A53 collide with 506 (M2); bench (C-06); screw length (L20); analog channel 6 (E-07) |
| 11 | 506 wiring and gas | 13 (7 / 6) | relief window against the exhaust as ordered (C-07); interlock parts (L08); input board (E-05); laser cable map (E-12); idle flow (C-14) |
| 12 | 500 power and safety | 21 (12 / 9) | board row A30 (L02); laser cord (E-02); circuit C and the booster (E-14); heater bus and breaker sizes for 506's wire list (E-09); the 515 ms against the LSO sheet (E-01) |
| 13 | 517 gas monitoring, powder | 27 (17 / 10) | ids A32, A33 (M2); channel 6 (E-07); the beam tube's stock changed after PR 504's programs, which then need an OD-turning step (C-33); its dump stand MK-31 is for the EKSMA dump (C-32); cylinder decision twice (M3) |
| after | | 75 generated files | rerun the generators once; re-key the BOM row numbers (M1); hand-merge the ten scripts, run the control tests and the cap check (M4) |

Totals: 122 conflicted file instances; 75 are generated files to rerun, 47 need a person. My own chained merge
without resolving in between gives 138, with the same four clean PRs. PR 294 into its base conflicts in one file
(`../README.md`); PR 294 into `main` is clean.

## Checked and found consistent

- **Oxygen thresholds** on every head: layer start below 1000 ppm, abort above 1500 ppm, boost on 100 and off
  70 ppm, heat below 10,000 ppm.
- **The f-theta lens:** `process/optics.py` matches the maker's data sheet figure for figure (EFL 254.4, working
  distance 296.2, field 157 x 157 mm); f = 254 mm everywhere under `fast-track/`.
- **Process settings:** 255 W, 1.25 m/s, 0.10 mm hatch, 30 µm layers on every head.
- **Temperatures:** heater limit 240 °C and lid-open 60 °C on every head.
- **The laser's water limits** (1.5 to 3.5 bar, 3.5 L/min or more) on every head.
- **T3 bed:** plate 112.0 x 51.0, bore 112.2 x 51.2 in CAD, fab and control.
- **The board and what plugs into it:** 18 of 18 firmware pins (PR 556) match the round 6 netlist; all 59
  connector pins are the same on rev A, round 4 and round 6; J2 and POWER IN match SCANLAB's pin-out sheet and
  PR 506's terminals; the mating plugs on the Jan 4 list fit round 6.
- **The recoater stage's supply and data** (Zaber's page) match PR 510's I/O rows.
- **The decision to defer the sample pump and the exhaust oxygen transmitter** reads the same in the ledger and in
  PR 517. *Corrected Dec 29:* that is true of the ledgers only. The supervisors on PR 556 and PR 510 cannot purge
  without the transmitter's signal (C-26).
- **The control tests:** 178 of 178 pass on PR 294's head with the build program files in place. The seven
  failures the merge slice saw come from its text-only checkout: without `process/out/build_*.npz` the tests fall
  back to a synthetic program (I reran them both ways).
- **Kentek's figures** in PR 294's README (150 W/cm², 3/4 gpm above 200 W, 50 psi) match Kentek's page and manual.
- **The drawing source after the merge:** git merges `fab/parts.py`, `fab/cam.py`, `fab/tools.py` and
  `cad/ft_model.py` from PRs 504, 511 and 517 without a conflict, and the result builds: 80 made pieces in my
  scratch merge of all 13 branches, each of the nine changed pieces identical to the one on the branch that
  changed it, and the frame's cut list unchanged ([`checks/pieces_by_head.json`](checks/pieces_by_head.json)).
  What does not follow by itself is everything generated from that source: programs, flat patterns, STEP files
  and the list's rows (C-10, C-33, C-34).
- **The Dec 12 fit of the Wiegmann still holds on today's design.** I reran the chamber study's fit check on my
  scratch merge of all 13 branches, with the STEP I downloaded: the same 37 solids, the same opening, and the same
  clash lists as the committed Dec 12 record, to one cable's 0.4 mm³
  ([`checks/fit_check_rerun.json`](checks/fit_check_rerun.json)). So nothing drawn since Dec 12, on any branch,
  adds a clash with this box. That script leaves the lid switch out; I tested it separately, and it touches a
  clamp's bracket (C-01e).
- **Generated files against their own source, branch by branch:** on PRs 294, 504 and 517 all nine committed
  flat patterns and every row of the committed piece table (`fab/out/pieces.json`) match what that branch's
  source draws. PR 511 is the exception: it changed the hopper walls and regenerated neither
  ([`checks/flat_patterns.py`](checks/flat_patterns.py)).
- **The laser's 40 W floor:** no committed program asks for less. The lowest settings are 50 W (rung 1), 155 W
  (rung 2) and 150 W (the contours of both builds), read from each program's own parameter sets (checked Dec 29).
- **The analog power command, from watts to the laser's pin** (checked Dec 29, the last check run). IPG's guide
  (24-pin table, pin 12) gives "Analog Input 1-10 VDC = 10 - 100% Setpoint", a 1 mA sink, with its own isolated
  return. The board's spec on PR 653 gives 0 to 10 V on J3 from a 16-bit converter, held at 0 V unless the board
  is armed. PR 556's supervisor sends 10 V x set point / 100: I ran its own code, and 50 W comes out as 1.25 V,
  255 W as 6.375 V, and the 300 W ceiling as 7.5 V (code 49151 of 65535), which is the ceiling its limits block
  carries ([`checks/analog_command.json`](checks/analog_command.json)). Two things to know, neither a
  contradiction: a request under 40 W is sent as 40 W (the envelope check tests the raised value against the
  region's band, and no committed program asks for less), and the guide is for the 24-pin interface, so the pin
  on this laser's DA-15 is still to be read off the unit (E-12).
- **The supervisor's pins:** on each of the six heads that carry `control/io-list.csv`, and in my scratch
  merge, no GPIO pin is given to two devices. The pins that appear in two rows are a board's row and the row of
  the device wired to that board (checked Dec 29 with a script; the analog channel that two PRs both claim is
  E-07).
- **The focused spot:** 76 µm from a 5 mm beam in `parts.csv` and in `process/README.md`; my own figure from the
  lens's 254.4 mm and M² 1.1 is 76 µm. It becomes about 51 µm if the collimator's label reads 7.5 mm (C-08).
- **The used recoater stage against the one the CAD draws:** Zaber's series page gives the X-LSM150A and the
  X-LSM150B the same travel (152.4 mm), weight (0.41 kg) and mounting interface; they differ in lead screw
  (0.6096 against 2.4384 mm a turn), so in speed, thrust and step size. PR 510's driver carries the A's figures
  and takes its units from Zaber's library, and the stage's 48 V supply and USB lead are on the bought list
  (checked Dec 29). The made parts named for the "X-LSM150B" are a naming matter only; the encoder version the
  CAD names (-E03) may be longer at the motor end, which I did not check.
- **PR 506's relief pallet against its set point** (retry run): 161 g on the seat's land, taken at its mean
  Ø33, lifts at 18.46 mbar and 130 g at 14.91, as the drawing says (8.7 g a mbar). Taken on the bore's Ø32 alone
  it would be 19.6 mbar, so the relief's real lift point is worth setting on the bench, as C-01d asks
  ([`checks/pr506_drawings.py`](checks/pr506_drawings.py)).
- **What PR 506 wires into the board's J4, against round 6** (retry run): the same five terminals in the same
  order: IN1 the trace analyzer's alarm contact, IN2 TRACE_SAMPLE's coil, IN3 SAFETY_OK, IN4 the heartbeat, then
  0V_F (PR 506 `wiring/cores.py` lines 296-304; PR 653 `round6/design.py` lines 403-409 and
  `design/spec.md` lines 200-203). Round 6 is built with `RESET_INPUT = False`, so the station's PERMIT RESET
  button belongs on J9, which no list wires (C-28).
- **PR 506's last three drawings** (retry run, about 03:00 UTC). The cabinet's right side has 19 new M16 and M20
  gland holes on 35 to 45 mm pitches (`make_wiring.py` `NEW_GLANDS`; its note says 40 to 45, and the M16 rows are
  35), and every one of them, with the camera's M32 in the bottom, has a cable in the wire list. With typical
  locknuts (19 and 24 mm across flats; no gland is chosen) that leaves 10 mm or more between nuts, and the lowest
  row clears the bottom's glands in the corner. One of those cables (`k3_stop`) runs to the RTC4's breakout box,
  the deferred fallback (E-08). The gas panel plate follows `GAS.md` section 1's re-plumbed line (the orifice,
  G-01 and the main needle valve ahead of the meter). The CAD model's panel (`cad/vendor/gas-vacuum/gv_model.py`
  `gas_panel()`) still has the meter first, and `GAS.md` says so. The plate's holes and brackets do not
  overlap; J2's outline on the back sits on the right foot's leg (z 50, against a 50.8 mm angle). The saddle is
  bored Ø95 for the beam tube's 95.25 mm OD (MK-10a, on the 3-3/4 in. tube or the 4 in. one turned down), and
  the "M3 x 8 into the wall" option stops about 1 mm short of the bore in the 3.18 mm wall; the drawing has no
  hole for that screw.
- **Five later rows re-read at source** (retry run; the at-source recheck had covered only the must-fix and
  should-fix rows): C-03 (`config.py` lines 153-154: 40 and 104 mm/s), C-09 (`parts.csv` S2: three pairs,
  ">950-1080 nm"; `execution-plan.md` line 232: two pairs, "950 - 1070 nm"), C-11 (PR 510 `control/README.md`
  line 1141: 5 mbar in 10 min at +10 mbar), C-14 (`config.py` line 19: 5 L/min; PR 506 `GAS.md` line 55: 2 L/min)
  and E-10a (PR 653 `round6/design.py` line 409: "10 Hz or more"; PR 556 `PROTOCOL.md` line 61: 20 Hz). All as
  stated.
- **The keep-out rule (C-22) re-read at source** (retry run): PR 294 `process/README.md` lines 611-614, "30 mm or
  more from the lens axis"; `control/ftctl/config.py` line 279 on PRs 294 and 556, `r_min_mm: float = 15.0`.

## Could not check

- Anything on hardware. The laser, head, analyzer and stage were due Dec 28; the box about Dec 30.
- The Wiegmann box itself. Every dimension here is from its maker's STEP and catalog, not from the box (the five
  checks under C-01), and a STEP does not say whether the feet are welded.
- The laser's inlet and connectors (listing photos only).
- Vendor pages that refused the runner: Boss Laser (chiller stock and suffix), the input board's seller, IPG's
  own site (the YLR guide was read from a reseller's copy, and no public document for the EOS unit was found),
  Thorlabs' spec sheet for the eyewear.
- A careful hand merge of the ten scripts, so the merged cap total is my estimate, not a `budget.py` result.
- Drawings and diagrams held as PDF, PNG or SVG; KiCad files (the board itself was out of scope).
- How far the Wiegmann's door opens under the lens collar. The CAD gives the Saginaw's door 25 degrees with the
  beam tube's half-shells off (`cad/README.md` lines 512 and 626); the Wiegmann's door is smaller and hangs on a
  continuous hinge in another place, and nobody has run that swing with its camera port. The retry run's
  section check ([`checks/pr506_drawings.py`](checks/pr506_drawings.py)) has the window stack only: with the
  Wiegmann's hinge where the Dec 12 fit check puts it, the door and its window stack meet the collar at 25.9
  deg (25.4 on the Saginaw, where the model's own check finds 25 free and 26 blocked) and PR 506's bracket within
  0.3 deg of where they do on the Saginaw. The camera port, which the model says binds first, is off that
  section and was not modeled. It is one of the deferred camera's features, which C-20 says to leave uncut, so
  on the machine as it will be built the window stack governs: the Wiegmann's door opens about 25.9 deg, above
  the 21 the bed swap needs, once PR 506's switch bracket is out of its way (C-38).
- PR 506's own twenty part drawings (`wiring/drawings/`) one by one against the shop's pieces. Checked: its
  door-top holes (C-37), its lid switch and key bracket (C-01e), and in the last pass the beam-tube switch
  bracket, the window ring's taps, the relief cap, the back panel's earth stud, the stack-light plate and the
  cabinet's glands (C-38 to C-43), and at the end the camera's new M32 gland hole in the cabinet's bottom, which
  lands 11.25 mm over the cabinet table's right rail, as the helper estimated (C-44). Not settled: where the
  beam-tube key arm's base sits against the +y toggle clamp on the half-shell (not drawn). The five gas-panel brackets are fine if they are cut from the 2 x 2 in. angle on the
  list (B0540), which PR 506's drawings do not name. The last three (the cabinet's right side, the gas panel
  plate and the beam tube's 67L075 saddles) were checked at the end of the retry run and agree; see "Checked
  and found consistent".
- PRs outside the list that also target PR 294. The retry run surveyed nine of them (561 and 564 were read as
  reviews): heads fetched at 02:41 UTC, files listed against each one's merge base with PR 294, and a trial merge
  of each into PR 294's head with `git merge-tree`.

  | PR | Head | What it changes | Trial merge into PR 294 | For this audit |
  |---|---|---|---|---|
  | 484 | `50712992` | 129 files, all in `motion-alternatives/` (alternatives to the Zaber stages) | clean | an option study; no design file. It decides whether the used stage goes back, inside the stage's eBay window (about Jan 23, C-16) |
  | 507, 620 | `44784b04`, `05e4f50d` | the every-step video, `video/` only (620: 346 files) | clean | not read for statements; E-04's storyboard lines are on every head |
  | 535, 539, 540 | `8e572bc1`, `b5143e9e`, `501dd45e` | simulations under `desktop-lpbf/analysis/`; 535 also changes 10 lines of `analysis/cfd/geom.py`, 539 two notes in `desktop-lpbf/` | clean | no design file |
  | 545, 548 | `9b9109f4`, `873536b0` (548 targets 545) | the break plan's files in `shop/` | clean | no design content |
  | 563 | `de42c333` | `shop/returns.md` and `returns.csv` (return terms and incoming tests), `shop/order-now.md`, `budget-35k/budget.py` | **conflicts** in `budget-35k/budget.py` and `shop/order-now.md` | corrects C-16 (eBay counts a late package's window from its estimate); a sixth power check (C-08); no gate-input step (C-27) and no ±15 V step (E-04) in its incoming tests; it still plans the RTC4 card in a borrowed PC and a CW-6000DN from Cloudray, both since deferred or changed (C-02). Merge it last, or close it once C-16's dates are carried over |

## For the other audits

Things outside "does the design agree with itself" that turned up on the way. None is rated here.

- **Safety:** E-01 and the three other statements in the same package (C-30a to c); eyewear band against a
  1070 ± 10 nm laser, and 2 or 3 pairs (C-09; the retry run found that the two repo bands are two Thorlabs
  documents: the LG1 spec sheet, as a search engine quotes rev K of 2018 (the file did not open), gives OD 7+ for
  >950-1080 nm and 5+ for >1080-1090 nm, and Thorlabs' selection guide gives 950-1070 nm at OD 7+. The laser's
  band reaches the sheet's 1080 nm edge, so read the current sheet before buying); a back-reflection focus 56 mm under the f-theta if anything flat
  sits in the converging beam (C-08); the board's gate is not a safety function and the sheet should say so;
  `control/README.md` line 495 assumes performance level d where PR 500's `install/safety-pl.md` line 19 says the
  lid, beam-tube and E-stop functions reach c as drawn; the PERMIT RESET question to the LSO (C-28).
- **Wiring:** the laser's connectors (E-12); the input board (E-05); the piston's switch feed (E-06); the 5 V
  heartbeat input between 24 V terminals (E-10) and its source and return (C-29).
  **Two DE-9 leads can be swapped:** the head's ±15 V lead ends in a DE-9 female (SCANLAB's pin-out sheet: POWER
  IN is a 9-pin male), and the USB serial adapter and its extension end in DE-9 males. On a serial plug that lead
  puts +15 V on signal ground and −15 V on pins 1, 2 and 6. No tag, key or step keeps them apart, and no file
  gives the gender of the laser's own RS-232 port. Read it at the unboxing and tag both leads. Where the ±15 V
  midpoint is bonded to earth is also undecided (PR 506 `wiring/out/terminals.csv` line 24).
- **Power and cooling:** chiller suffix and circuit C (E-14); the booster's relay on no list; relief at 35 psi;
  TEYU lists the CW-5200 with three pumps (1.2, 2.5 or 4 bar at most) without saying which model has which, and I
  did not check which pump the Dec 19 blocked-line figures (C-02) assume: read the pump's rating on the unit that
  is bought;
  the dump on tap water at 3/4 gpm, 50 psi at most (Kentek's manual), with no flow switch chosen for that line;
  heater bus sizes (E-09); the flow switch's place (C-24).
- **Optics and bring-up:** the ±15 V step (E-04). **Ripple:** Mean Well's sheet gives the HDR-150-15 120 mV
  peak to peak at most; SCANLAB's manual for a sibling head (hurrySCAN 10, read by a helper from a third-party
  copy) says the supply's ripple "should not exceed 10 mV" and asks for a supply with soft start. No figure was
  found for the hurrySCAN 25. Ask SCANLAB with the head's serial number, and measure the ripple at the head's
  connector in E-04's step. **The dump lens on a leaning beam:** S2's point is 30 mm off the lens axis, so the
  beam arrives leaning by about 4 to 7°, and 120 mm above the focal plane it is 8 to 14 mm from the vertical
  through the target (my geometry, from the lens's sheet; in no file). The lens's holder has to follow the beam.
  Also: the cover slide (C-23); the T3 bed's aperture (C-25); the README's "5-10 W" centering shot is below the
  laser's 40 W floor (C-08); PR 508's field-correction step is written around SCANLAB's own tool, and the
  as-bought machine drives the head from the board; Kentek's STEP model is on its product page, while the repo
  still waits for a drawing and has no stand or lens holder for it (C-32); the board's gate timer has not been tried on a train of gates (C-08), and the bench
  tools for the board's bring-up (a second Pico at least) are on no list.
- **Gas:** C-07, C-11, C-14, C-26, and C-36 (the trace analyzer's range and its signal: read the range code on the
  label and take a three-range unit off Auto before it is wired); the door's lift pressure has two repo figures for the Saginaw (22 and 85 mbar) and an estimate of about 345 mbar
  for the Wiegmann (C-01d). **The vent before the lid
  opens (C-35):** the control README, the I/O list, `config.py` and the procedures all let "air in through the
  inlet filter at ~10 L/min" after a build. PR 506's gas design has the vent valve (G-03, on a tee after the
  argon flowmeter) and nothing that pushes or meters air through it, and the exhaust's check valve stays shut
  without pressure behind it. With the percent-oxygen transmitter deferred, a timer (19 min by hand in PR 505,
  28 min in PR 562's supervisor) is all that says the box is back at air. Please check this before the
  transmitter's deferral is relied on.
- **Shop and machining:** C-37 (the relief's hole on the door's gasket). PR 506 carries its own set of twenty
  drawings (`wiring/drawings/`: the relief's body, pallet and cap, five gas-panel brackets, the lid switch's key
  bracket, the beam-tube switch parts, two M3 taps added to the window ring MK-02, three cabinet drill plans)
  outside `fab/parts.py`, the piece table and PR 504's programs. Seven rows come from them (C-38 to C-44, all
  later; the bracket one stops the door at 8 to 10 deg); the cabinet's right side, the gas panel plate, the
  saddles and the relief's pallet agree ("Checked and found consistent"). C-01 (with the list of which made parts wait on the box and which do not), C-04, C-12,
  C-13, C-15, C-31, and three from building every piece on four branches: the dump's stand and lens holder
  (C-32), the beam tube's programs against the tube that is bought (C-33), and the committed cut files against
  the drawing source (C-34). Only PRs 504, 511 and 517 change the drawing source; they change ten pieces between
  them ([`checks/pieces_by_head.json`](checks/pieces_by_head.json)), and PR 504 and PR 517 both edit
  `fab/parts.py`, so neither head has the other's changes. **Three made pieces carry estimated hole patterns for the scan head:** `fab/parts.py` marks
  "PATTERN EST." on MK-09a (the head's entrance face: "SCANLAB's drawing gives M6 screws and 6 h6 pins, no
  positions ... drill to the drawing"), MK-09f (the far face: "no holes known there") and MK-22a (the mirror
  block's back, "drawn from listing photos"). The Jan 4 list buys MK-09a and MK-09f cut outside, PR 504 has
  programs for them, and the head's row on PR 505's receiving sheet has no step to measure those holes. The head
  is in hand since Dec 28: measure them before these three are cut. Also: `fab/parts.py` still carries "NOT
  RESOLVED (#363)" on the T3 bed's piston rod MK-06c (five overlapping notches), a rod drawn for the old piston.
- **Schedule:** C-16; the board's lead time from a Jan 4 order (L02).
- **Supervisor:** C-03, C-17, C-21, C-22, C-26; the tests pass on a full checkout. No single branch can run the
  machine as bought: PR 556's own note says "No command builds a real machine on this controller yet"
  (`control/xy2-100/host-beat/README.md` lines 109-110). PR 556 carries a tested recipe for joining PR 510's
  supervisor to its own (`control/tests/pr510_join.py`), which the merge should use.
- **Whoever maintains the vendor API script:** Digi-Key's API answered 401 on Dec 28 (Mouser's worked), so the
  Digi-Key rows of the stock check are missing.

## Against the earlier reviews

Written after the cold report was pushed (commit `4faf3e47`, Dec 28, 23:35 UTC). The detail, with each id's label
and where the earlier review has it, is in [`earlier-reviews.md`](earlier-reviews.md) and
[`earlier-reviews.csv`](earlier-reviews.csv).

| Rating | Rows | New | Known, still open | Known, partly fixed | Known and fixed |
|---|---|---|---|---|---|
| Must-fix | 8 | 1 | 6 | 1 | 0 |
| Should-fix | 38 | 16 | 21 | 1 | 0 |
| Later | 54 | 31 | 17 | 6 | 0 |
| Merge items M1 to M7 | 7 | 5 | 2 | 0 | 0 |
| All | 107 | 53 | 46 | 8 | 0 |

Four of the box rows (C-01a, c, d and f) are counted as known on the strength of the Dec 12 chamber study, which
is not one of the four reviews but had the Wiegmann's fit before any of them.

- **Seven of the eight must-fix rows were already in an earlier review:** the power check (Dec 19 review), the
  Laser Safety Officer sheet (assumptions audit, Dec 18), the keep-out round the lens axis (Dec 19 review) and
  the gate's level (system review, Dec 25). On the first three nothing has moved on any head in nine or ten
  days. The reviews find the right things; the findings are not reaching the files, and none has an owner.
- **What is new here** is mostly what only a comparison of branches shows: what the Wiegmann changes in the build
  folder (the door program's zero, the stud collars and the deck plate's holes, the frame's cuts if the feet stay:
  C-01b, c, e), the three hole lists (C-20), the relief's hole on the door's gasket (C-37), PR 506's own part drawings against
  the model (C-38 to C-44), the trace oxygen analyzer's ranges against the software's one scale (C-36), what the merge does to ids and row numbers (M1,
  M2), the Jan 4 list against the open PRs (L02, L05 to L08), the chiller's model in the electrical files, and the
  300 W ceiling against the power check and the ladder programs (C-08e, C-21b).
- **What the cold pass missed and the reviews had,** each checked at source before it went in: C-22 and C-27
  (must-fix), C-26, C-28, C-21a, C-23 and C-32 (should-fix), C-24, C-25, C-29, C-30 (later), the collimator's
  condition on C-08 and two of the three differences on the MK-05 discs.
- **Earlier conclusions I think are wrong** (reasons in [`earlier-reviews.md`](earlier-reviews.md)):
  1. the system review's row C1, which keeps PR 508's Ø10 mm dump circle and cuts it into gates: it was written
     without the Kentek's lens, and that circle lands on the lens's rim. Do not apply it;
  2. **withdrawn Dec 29:** I called the Dec 19 review's "buy an in-stock 16 x 12 x 8 box" wrong as a swap with no
     delay. By the maker's STEP the body, walls and stud pattern are the same, and the Dec 12 chamber study had
     already fitted this box into the model with three changes, which I had not found. The swap still leaves
     work the review does not list (the feet, the door program, the stud collars: C-01), but that is a day or two
     of redrawing, not a wrong conclusion;
  3. the Dec 19 review's parked beam and its 5 to 10 W centering shot: the scan controller refuses a parked
     beam, and the laser's floor is 40 W;
  4. the assumptions audit's "margin 2-3 weeks" before the laser's return window closes (CST-25): 0 to 5 days by
     the list's own later dates;
  5. the assumptions audit's "confirmed" on the 15 A request for the laser's circuit (THM-15): two later files
     say 20 A;
  6. the Dec 19 review's "fix that once merged" for PR 510's as-bought set: it is an option, not the default, so
     a plain start after the merge still expects the stages that were not bought;
  7. the ablation study's verdicts that rest on parts since replaced (unsupported for the machine as bought, not
     shown wrong), and its "remove" for the percent-oxygen transmitter, which holds only with PR 562's software
     change.
- **An earlier conclusion this audit first set aside, and that was right** (retry run): the system review's
  Jan 21-25 for the head's return window. The first pass kept "about Jan 27" because the head was delivered
  Dec 28, but eBay counts a late package from its estimated delivery date (C-16).

## Corrections made after the cold report

Each was found by re-reading a source or by the comparison, and is marked where it stands in the text.

| What the cold report said | What is right | Found how |
|---|---|---|
| The Wiegmann's panel studs are about 256 x 358 mm apart, wider than the deck plate (C-01b) | The catalog's 0.88 in. runs from the optional panel's edge: the studs are 285.5 x 183.9 mm apart, the Saginaw's pattern. What stands is smaller: the deck plate's stud holes are drawn two ways. Rated later | re-read of the catalog's drawing at higher resolution |
| The power check that fits is a Ø0.5 mm circle at 100 to 200 mm/s in gates of about 60 ms; shrink the S2 field (C-08) | 100 mm/s is refused by the controller; use 200 mm/s, five loops a gate, about 50 ms. The S2 field is also the calibration grid's, so the dump circle needs its own limit | running my lists through PR 556's rules |
| A wrong screw length costs 8 to 12 working days (C-13, L20) | 2 to 5 working days: the longer figure was the motor cable's | the Dec 19 review, then the list |
| No file says what inlet the laser has (L04) | `parts.csv` L1 gives a C14 inlet from the listing's photos; PR 500's "terminal block" is the stale statement | the Dec 19 review, then the file |
| The cap fails by $40 with the CW-6000 on PR 294 alone | About $500 over, once the Dec 19 change lines that no `adds.csv` carries are counted | the Dec 19 review, then the list's own totals |
| E-03a to c should-fix | Later: the Jan 4 list's change file already has the right cables; only `bom-full.csv` and PR 506's table are stale | the Dec 19 review, then the file |
| The transmitter's deferral is "consistent" | True of the ledgers only; the supervisor cannot purge without it (C-26) | the Dec 25 system review, then the code |
| The first summary called PR 504's rod hole a wrong hole in the only box (C-04) | Its five floor holes fall inside PR 562's Ø57 port, so cutting them first does no harm | my own re-check before the cold report |

**Corrections after the at-source recheck (Dec 29).** A helper re-read all 46 must-fix and should-fix rows at
their sources, cold ([`reviews/recheck-at-source.csv`](reviews/recheck-at-source.csv)): 28 confirmed, 18 partly, none
wrong. I checked each "partly" myself before changing the text.

| What this report said | What is right | Row |
|---|---|---|
| No head names the Wiegmann; its wall, door height and studs are not published; no model of its door exists | True only under `fast-track/`. The Dec 12 chamber study fitted its maker's STEP into the model. I measured the same STEP: walls 1.88 mm, same stud pattern, door 0.83 mm lower, collars 12.7 mm taller, four feet, no back holes | C-01a, b, c, d, f; L05 |
| The cover MK-02e and the beam tube MK-10a must wait for the box (should-fix) | They move 0.8 mm; either can be faced to the measured height. Now later | C-01f |
| The deck plate's stud holes: neither version is current until the studs are measured | The model's version is right for both boxes (the same studs on both makers' STEP files); the shop file's Ø5.5 holes fit neither | C-01b |
| The Dec 19 review's same-size box swap is a wrong conclusion | Withdrawn | earlier reviews, no. 2 |
| 41 holes and two latch cutouts | 39 holes and two cutouts: 41 features | C-01e, C-20 |
| The power check is written four ways; gate-on stretches of 49 to 65 ms; the shortest board is 75 ms | Five ways (PR 510's monthly check rasters a 10 mm square); 50 ms or less, as PR 505's rule says (49 ms is five loops in 8 segments); 71.9 ms by the round 6 circuit review | C-08b |
| PR 556's parked-beam sentence is in section 5 of its README | Section 7, line 634; the function-generator gate test is `control/README.md` section 5 on every head | C-08f |
| 56, 48, 45 and 21 % of the programs' lit length is inside 30 mm | 50, 48, 45 and 12 % by length inside the circle. The 56 counted only rung 1's lines above 50 W; the 21 counted the T3 bars' whole vectors that cross it | C-22 |
| Run as posted, the door program lands 15 mm off (my figure of 01:30 UTC, from the door's bounding box) | 15 to 23 mm: 15.4 mm if the edges are taken on the door's rolled lip, 22.5 mm on the returns above it (my own later probe of the STEP) | C-01e |
| The gate's 11.0 to 13.6 V is in the board's spec; my arithmetic is the second check | The range is the round 6 circuit review's finding S1, which already has the same case and hold. The second check is IPG's guide, read twice | C-27 |
| The exhaust line as ordered is the repo's "as drawn" line | It is a mix of bores: 18.7 and 20.2 mbar as ordered, 19.6 and 21.2 as drawn; both over the relief | C-07 |
| Nothing sets or checks the head's ±15 V | The video storyboard does; the bring-up list and the procedures do not | E-04 |
| The power budget has no row for the booster pump | It has one (row F, another receptacle); none on circuit C, and no file chooses | E-14b |
| PR 517 adds five gas-monitoring lines the list lacks | They are the build powder, its freight, a bar, cans and isopropyl alcohol | L07 |
| The earlier board order's cancellation was requested Dec 26 | That is Sterling's fact; three PR 294 files say it was canceled and refunded Dec 21. The two statements differ | L02 |
| MK-31 exists only on PR 517 | As a made piece; the stand is in the CAD model and the BOM on every head | C-32 |
| Commit ids of five files | `cooling/series.md` `57e3c952`; `shop/jan4-changes/cooling.csv` `af4cc85c`; `shop/jan4-changes/power.csv`, `jan4-summary.md` and `jan4-totals.json` `eb680683`; `jan4-doc.md` `ef2f4339`; `cad/vendor/laser-optics/lo_parts.py` `7dd2f8c8` | L01, L03, L04, L06, C-32 |


**Corrections by the retry run (Dec 29, after 02:27 UTC).**

| What this report said | What is right | Row |
|---|---|---|
| The laser's guarantee and the head's returns both close about Jan 27 | The laser's, under OCO's own terms, about Jan 27. The head, analyzer, stage and lens were bought on eBay and came late; eBay counts a late package's 30 days from the estimated delivery date, so by `bought.csv`'s estimates they close about Jan 22-23. Found in PR 563, then read in eBay's Money Back Guarantee policy | C-16 |
| PR 506's twenty drawings were not checked one by one | Seven rows come from them (C-38 to C-44); the cabinet's right side, the gas panel plate, the saddles and the relief's pallet agree; the key arm's base is not drawn | C-38 to C-44 |
| Three design-of-record rows' commits | `decisions.csv` b3a2edb6 (was c1cb8fcd); the chiller pick 57e3c952 and af4cc85c (was 1cef963d and a308c8c4); `cooling/parts-loop.csv` b56758f4 (was ac926b63). Found by checking all 199 commit and file references in the table against git ([`checks/dor_integrity.py`](checks/dor_integrity.py)); the other 19 notes are the parser's limits | design of record |

## Cold rule

The cold report is commit `4faf3e47` (Dec 28, 23:35 UTC). Everything in it was found and pushed before the
earlier reviews were opened (`shop/rubber-duck-dec18.md`, `shop/duck/`, `assumptions-audit/`, `ablation/`,
`study-rev-a1/review/system/`). What was added since is marked in its heading ("found in the comparison", "found
after the cold report", "added Dec 29"), and what was corrected is listed above. What leaked before that commit,
in full:

- One of my search wrappers had its exclusions in the wrong order, so one count query listed
  `shop/rubber-duck-dec18.md` by name with its counts of chiller model numbers. No text was shown.
- The electrical helper's first search showed three lines from excluded files, one of which says the 515 ms stop
  time is already an item in two earlier reviews. It had traced both numbers before that (its report, "Cold
  rule"). E-01 is known to Sterling in any case.
- Design files inside the scope cite the Dec 18 review for conclusions they adopted: `README.md` section 3.2
  item 4 (the dump), the header of `cooling/series.md`, `shop/order-now.md`, `budget-35k/README.md` (the chiller)
  and several commit subjects. Those lines were read as part of the design.

## Makers' documents read

None is committed; each is cited by address, with a sha256 where a file was downloaded.

| Document | Read how | Used for |
|---|---|---|
| Wiegmann SSN4161208 spec sheet (`hubbellcdn.com/specsheet/SSN4161208.pdf`, sha256 `7a443444…864d1555`) and catalog section E, pages E34-E35 (sha256 `f575f873…45192601`) | downloaded | C-01 |
| Wiegmann SSN4161208, the maker's STEP (`cdn.automationdirect.com/static/drawings/3d/step/ssn4161208.step`, 3.2 MB, sha256 `6d8ed7ee…b736384f`) | downloaded on Dec 29 and measured with `checks/wiegmann_step.py`; a vendor file, not committed | C-01 |
| Qioptiq LINOS F-Theta-Ronar 4401-288-000-20 data sheet, V4 (sha256 `cb4dcfc3…5e7fbad1`) | downloaded | optics, C-08 |
| Kentek ABD-2CNP product page and TRAP-IT manual (sha256 `916693b5…ca8655da`) | lab's browser rig (the site refuses the runner) | C-08, C-02 |
| Mean Well HDR-150 spec sheet (`meanwell.com/Upload/PDF/HDR-150/HDR-150-SPEC.PDF`, sha256 `5566a589…add75c94`) | downloaded | E-04 |
| Zaber X-LSM150A product page | fetched | C-03 |
| SCANLAB hurrySCAN 20-30 pin-out sheet | fetched (helper) | E-03 |
| TEYU CW-6000 product page | fetched (helper) | E-14 |
| TEYU CW-5200 product page (`teyuchiller.com`, two pages with the same table) | fetched on Dec 29 (retry run) | E-14: the 110 V models' current; the pump options, for the cooling audit |
| Omron G9SE and D4NS, Thorlabs LG1 | search results only | E-01, L08, C-09 |
| IPG YLR-Series user guide, P21-010106 rev. B (a reseller's copy, 190 pages, sha256 `02b754ee…e92d863b`) | fetched (helper); I read its 24-pin table myself on Dec 29 | C-27: the gate figures are the 24-pin interface's; E-01: the interlock's "Typical Response Time < 500 ms"; the analog input's scale |
| Alpha Omega Instruments Series 3000 trace oxygen analyzer manual, Rev 4.0619 (`core.instrumart.com/assets/Alpha-Omega-Series-3000-Manual.pdf`, the address PR 517 cites; 71 pages, sha256 `81be100d…9940de43`) | downloaded on Dec 29 | C-36: sections 1.2, 1.5, 2.2.4, 5.2.6 and 5.2.6.1 |
| SCANLAB hurrySCAN 10 manual, rev. 2.6 e, section 4.5 (a sibling head; third-party copy) | fetched (helper), not as a file | supply ripple, passed to the optics audit |

## Files

| File | What |
|---|---|
| [`design-of-record.md`](design-of-record.md), `.csv` | the design-of-record table (75 rows) |
| [`contradictions.md`](contradictions.md), `.csv` | every contradiction (100 rows), with which value is current, why, and how it stands against the earlier reviews |
| [`merge/`](merge/README.md) | merge order, conflicts at each step, what breaks without a conflict; scripts and outputs |
| [`ledger/`](ledger/README.md) | parts, quantities, vendors, prices, order status |
| [`electrical/`](electrical/README.md) | connectors, pins, wires, supplies, protective devices, timing |
| [`checks/`](checks/) | my own calculations and runs, each with its output: `exhaust_pressure` (C-07), `dump_circle` and `dump_small_circle` (C-08: power on the dump lens's rim), `dump_circle_controller` (C-08: which circles PR 556's rules accept), `programs_vs_controller` (C-21), `box_sensitivity` (C-01f: which made parts and frame cuts follow the box), `pieces_by_head.json` (every made piece built from four branches' own source and compared: C-10, C-31, C-32, C-33), `committed_geometry` (C-34: the 67 committed STEP files against the pieces built from source), `flat_patterns` (C-34, C-10: the committed flat patterns and piece table against the source), `piston_stack` (C-13), `decay_marks` (C-11), `merged_cap` (M4), and Mouser's stock for the contested parts; `wiegmann_step` (C-01: the maker's STEP of the Wiegmann measured, and PR 504's 41 box features tested against it); `lid_switch_vs_clamps` (C-01e) and `fit_check_rerun` (the Dec 12 fit check rerun on the scratch merge); `keepout_share` (C-22); `analog_command` (the power command's scale, found consistent); `analyzer_autorange` (C-36: what the supervisor reads from a three-range analyzer left on Auto); `relief_hole_on_door` (C-37: PR 506's relief and vent holes against both boxes' gasket, collar and studs); `pr506_drawings` (C-38 to C-41: PR 506's switch bracket against the collar and the door's swing, the window ring's taps, the relief cap, the earth stud), with `pr506_drawings_helper.csv`, the first attempt's helper's own table that it re-checks; `dor_integrity` (every commit and file the design-of-record table cites, checked against git); `merge_order_recount` (the merge order's conflicts counted a second way) |
| [`earlier-reviews.md`](earlier-reviews.md), `.csv`, [`earlier_reviews.py`](earlier_reviews.py) | each finding against the four earlier reviews |
| [`reviews/`](reviews/) | the two helpers' label tables and notes behind that comparison |
| [`reviews/recheck-at-source.csv`](reviews/recheck-at-source.csv) | a third helper's cold re-read of every must-fix and should-fix row at its source (Dec 29): verdict, what differs, evidence |
| [`working-notes.md`](working-notes.md) | the cold notes as written, C-01 to C-18 |
| [`tables.py`](tables.py) | builds the two tables from the three slices |

## In plain words: the five findings that matter most

1. **The box that is coming is not the box the machine is drawn around.** The Wiegmann has the same body, wall
   and floor studs as the Saginaw, but no holes in its back, four feet, a smaller clamped door and taller stud
   collars. Decide about the feet before the frame is ordered, and cut no box hole, deck plate or long beam tube
   from today's programs (C-01, C-20, C-37).
2. **The piston that was chosen has no drawings and does not fit under the box.** Choose its layout before the
   bench, screw and rails are ordered, and add what seals its rod (C-13, C-04, C-06).
3. **Nothing that fires the laser can run as written.** The power check is written five ways: its 10 mm
   patterns would put the beam on the dump lens's rim, and the controller refuses a parked beam, caps power below
   the pass mark and refuses all four build programs. The software's keep-out is half the process plan's, and
   nothing holds the dump. Write one check that fits, regenerate the programs, set 30 mm and
   draw the dump's stand before the first power run (C-08, C-21, C-22, C-32).
4. **The Jan 4 list is stale.** It buys parts that were replaced and lacks about 50 lines the PRs need, plus a
   reset button, the heartbeat's board and the oxygen transmitter or its software change. Correct the ledger and
   regenerate it before ordering (L01 to L08, C-26, C-28, C-29).
5. **Four free fixes protect people, the laser and the head:** measure the laser's gate input before the board
   is plugged in; put 515 ms in the safety sheet; copy the ±15 V step into the bring-up list; and read the head's
   eBay return date now (probably about Jan 23) and order board round 6 as soon as it is final (C-27, E-01,
   E-04, C-16).

**Is this part of FT-1 ready for the Jan 4 orders and machining? Ready after named changes:** a corrected ledger and a regenerated list, the feet and the piston's layout decided by Jan 3, no box hole, deck plate or long beam tube cut from today's programs, and board round 6 ordered as soon as it is final.
