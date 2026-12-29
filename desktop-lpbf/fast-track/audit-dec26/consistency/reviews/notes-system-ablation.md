# Audit findings against two earlier reviews: the whole-machine review (PR 653) and the ablation study (PR 564)

> Written by a helper agent for the consistency audit after the cold report was pushed (commit `4faf3e47`),
> then spot-checked by the lead, who followed up the items in lists (b) and (c) at source. Where the lead
> changed a statement it is marked. The audit's own conclusions are in [`../earlier-reviews.md`](../earlier-reviews.md).


Read-only comparison, 2026-12-28. Labels for every id are in `labels.csv` (78 rows: the 71 rows of
`contradictions.csv` as it stood at 23:46 UTC, commit `0969d227`, plus M1 to M7). The audit gained C-08e, C-08f
and C-20 while this comparison ran; they are labeled.

Short names used below. **SR** = `control/scan-controller/study-rev-a1/review/system/` on PR 653 (`43c39a4`).
**AB** = `ablation/` on PR 564 (`1edb6501`). Paths are under `desktop-lpbf/fast-track/`. "Checked" means I read
it on the `/tmp/ft/<PR>` checkout of that head.

The system review covers the scan controller board's connections only. It has nothing on the box, piston, gas,
chiller, hopper, shop programs, fasteners or the ledger's ids. The ablation study judges which parts could be
removed from the machine as drawn on Dec 17-19 (Zaber piston, maple bench, EKSMA-era mounts); it compares no two
files. So most C-, L- and M- findings are new against both.

## (a) Earlier conclusions that look wrong

1. **SR's fix for the dump circle keeps the Ø10 mm circle.** SR `7-changes.md` section 7a row C1: "The dump circle
   as one loop a gate"; SR `5-software.md` point 16, table row "Dump circle, 32 loops, one loop a gate ... runs:
   32 gates, 0.8 ms apart | 40.7 ms". It follows PR 505's `procedures/06d-alignment.md` task A7 ("the beam circles
   the dump's center (PR 508's Ø10 mm circle at (0, 0), 1000 mm/s), one loop (31 ms) a gate"). Against it: PR 294
   `README.md` lines 756-758 (`57e3c952`, Dec 19, six days before the review): "the lens is 6 mm across, so S2
   fires no vectors into the dump"; the audit's `checks/dump_circle.py` (73 to 100 % of the power outside the
   lens's 5.4 mm clear aperture); Kentek's manual (beam on the target's center). SR has 0 hits for "Kentek" or
   "lens". Its statement that the controller accepts the list is right; the list is wrong for the dump.
2. **AB says no supervisor decision uses the exhaust percent-O2 transmitter.** AB `README.md` lines 40-46 ("Five
   items should stay off the `later` plan, because no supervisor decision would use them") and table row M4
   ("remove"); AB `candidates.csv` row M4 ("the trace analyzer samples the vent"). Against it:
   - SR `README.md` S8 (lines 780-816) ran PR 556's supervisor with that loop open: "`O2_HIGH`, 'o2_pct signal
     lost (4-20 mA loop below 3.6 mA)', at 0.0 s"; with the check bypassed the purge times out because the sample
     valve never opens.
   - PR 294 `control/ftctl/supervisor.py` reads `o2_pct` in 8 places (counted); AB's own branch has no
     `pct_fitted` in its `ftctl` (0 hits).
   - AB's own row G5 keeps the solenoids because they "keep the trace cell isolated above 1.5 % O2", which is a
     decision on this sensor's reading.
   - PR 294 `control/README.md` line 63: the trace cell "should not sit in air", so it cannot stand in for the
     percent sensor at the vent.
   Still open today: see (b)1.
3. **AB's verdicts rest on parts that were replaced** (unsupported for the machine as bought, not shown wrong).
   AB `results/structure/README.md` line 26 simulates "piston stage 29.6 -> 30.1 / 30.4 C (rating 50)" for H2
   (remove the Macor thermal break): that is the Zaber piston stage, and the plan is the screw piston (PR 294
   `budget-35k/README.md` "Motion", `154942fd`). AB F1 halves the screws on L9 and MK-31, the EKSMA dump's mounts.
   AB `README.md` line 44 says "the chiller bought now stays"; no chiller is bought. AB's recoat times
   (`results/recoat_control/README.md` line 24, "Recoat 5.68 -> 4.23 s (T3)") look like the 40 and 104 mm/s
   defaults, not the bought stage's 26 mm/s (C-03); I inferred that from the numbers and did not trace it.
4. **SR's return-window dates are stale, in the safe direction.** SR `7-changes.md` section 8 and row A8: the
   head's window "closes Jan 21-25", the laser's Jan 27-30 (the shop review's dates, for parts then due Dec
   23-31). With the head delivered Dec 28 the audit's "about Jan 27" stands.

Nothing in either review contradicts a maker's data sheet that I could test. SR's figures for the HDR-150-15
(8.55 A, `6-people.md` line 47) agree with the audit's read of Mean Well's sheet.

## (b) In these reviews, within the audit's topic, and not in the audit

Must-fix or should-fix class first. Each was checked on today's heads unless it says otherwise.

1. **The budget defers the percent-O2 transmitter; the supervisors that drive the board cannot start a build
   without it** (SR S8, should-fix; first found by PR 505 and PR 562). PR 294 `budget-35k/decisions.csv` row 16
   (`b3a2edb6`, Dec 19): G6 "defer ... the lid opens after a timed air purge". No timed purge exists on PR 556
   (`6b4855a`) or PR 510 (`bda5bdc`): `pct_fitted` and `--no-pct` are only in PR 562's copy (`85ab455`, four files
   under `control/ftctl/`), which has no driver for the scan board. **Still open.** The audit lists this deferral
   under "Checked and found consistent"; it is consistent in the ledger and not with the code. Class: the machine
   cannot run as bought; decide by Jan 4 (buy the transmitter, about $550 to $600, or carry PR 562's path into
   the supervisor that has `hw/xy2.py`).
2. **The board's 12 V gate against a laser input nobody has measured** (SR S6, must-fix as an arrival rule; SR
   `README.md` lines 710-760). "If the BNC is a TTL input, 12 V can damage it. If it is terminated in 50 Ω, the
   gate reaches only 4 V". The figures come from IPG's guide for a 24-pin connector this laser does not have.
   SR's rule: J3 stays unplugged until the BNC is measured with the laser off (resistance, then current to 5 V at
   10 mA). **Still open:** I found no such rule on PR 649's bring-up files, PR 294 `control/README.md`, PR 505's
   procedures or PR 556's README (one pattern search, 0 hits). Class: could damage the laser. It belongs in the
   audit's "at the laser's unboxing" row with E-02 and E-12. Related and still there: PR 556
   `control/xy2-100/README.md` line 207 calls the gate "a 5 V CMOS inverter"; the board drives 11 to 12 V.
3. **The LSO request says the scan list "stops in hardware"** (SR S7, rows D2 and D3; must-fix for the request).
   PR 294 `day0/README.md` line 74 (`ecf64519`, Dec 17): "A relay on its auxiliary output pulls the scan card's
   /STOP input, so the list stops in hardware." With the board, that output goes to IN3, which only the firmware
   reads (SR `4-safety-split.md` section 3). **Still open.** Same document package as E-01.
4. **The LSO sheet's hazard distances are short by √2** (SR `4-safety-split.md`, "A newer table already has it
   right"; row D1). PR 294 `../pareto/safety/out/nhz-300w.md` lines 15-16: "day0/lso_numbers.py used 1/e², √2
   short". `day0/lso_numbers.py` is unchanged since `4de8afe2` (Dec 13). **Still open.** Fix it with E-01.
5. **The heartbeat's source is on no list and its wire has no return** (SR S1, rows W1 and P1; must-fix there).
   The audit has the 24 V neighbor terminals and the "open" source (E-10b, later). Not in the audit: (i) the
   Pico and its USB lead are on no parts list (checked: no row in `shop/out/jan4.csv`, `shop/jan4-changes/*.csv`
   or `budget-35k/adds.csv` on PRs 294, 556, 649); (ii) wire 851 is one wire with no return, and X4:32 already
   holds a twin ferrule (checked: one row, 851-1, in PR 506 `wiring/out/wire-list.csv`, `4fd23d68`); (iii) the
   bring-up kit's free-running beat Pico must never be the machine's source (SR rows A9, F17). **Still open.**
   Class: without it the gate never opens.
6. **Two DE-9 plugs that fit each other's sockets** (SR `6-people.md` section 2 point 2, should-fix). The head's
   ±15 V lead ends in a DE-9 female; the laser's RS-232 port and the USB serial adapter are DE-9 too. "Where the
   head's lead fits, it puts +15 V on the serial port's ground pin (pin 5) and −15 V on pins 1, 2 and 6." Fix:
   tags or a keyed lead (row W5). PR 506 has not changed since Dec 18; I did not search its label list. Class:
   could damage the laser's serial port.
7. **The planned ±15 V supplies against the head maker's ripple figure** (SR S9, row P3, should-fix, medium
   confidence). Mean Well HDR-150-15: 120 mV peak to peak; SCANLAB's manual for a sibling head: 10 mV, and "Only
   use a power supply with soft start". **Still open** (no head file mentions ripple). It bears on L03 and E-04:
   see (c)4.
8. **The committed scan programs are refused by the controller** (SR S12, row F13, should-fix). PR 556
   `control/xy2-100/README.md` lines 387-391 (`6b4855a3`): the first-coupon program is refused "at 216 of its 500
   layers" (298 as the supervisor hands them over; 242 of the T3's 366), and "needs fixing before first light on
   this path". PR 294's `process/` programs against PR 556's limits. **Still open.** No order waits on it; first
   coupons do.
9. **The dwell timer has never been tried with a train of gates** (SR B4, row B-6; `ROUNDS.md` line 152 lists it
   as "the dwell timer under a build's train of gates (whole-machine review, B4)"). **Still open:** PR 649's
   `bring-up/CHECKLIST.md` (`c9d03def`, Dec 25) has no such step (0 hits for "train" or "0.6 ms"). It decides
   whether the audit's new power check can run: see (c)1.
10. **Bench tools for the board's bring-up** (SR row B-7, should-fix: "the bench gate has no float"): a 2-channel
    scope, a current-limited 24 V supply and a second Pico. I checked only the Pico (on no list); the scope and
    supply I did not check.

Lesser, one line each:

- PR 505 `06a-operating-sop.md` lines 129-130 has the PERMIT RESET press after EMON, on "the board's panel button
  on J9"; PR 556 `control/ftctl/scanctl.py` line 228 asks for it before EMON, "at the station" (SR row A11).
  Checked, still open.
- The burned calibration grid needs a scan object for the `s2cal` bed; on the Ø40 bed's limits it is refused, and
  nothing in PR 508 or the supervisor makes one (SR row C2). Not re-run.
- The host computer: code defaults `COM3` on one side and `/dev/ttyACM0` on the other; PR 506's cable table has no
  USB lead from the Pi to the board (0 hits for USB in `wiring/out/field-cables.csv`) and no gland (SR S10).
- `control/io-list.csv` row L-05 says the laser "holds its 10 % minimum" below 1 V; the repo's laser model gives
  0 W there (SR `README.md` lines 575-585). It sets what a stuck gate puts on the bed; SR's test A2 measures it.
- PR 506 keeps K3 and its cable; with the board in, K3 does nothing (SR `4-safety-split.md` section 3).
- Two shield rules (cabinet end only in the wiring plan; all round at the board's box), a 4 mm² strap from the
  box stud that is in no wire list, no DC fuse on the 20 AWG 24 V lead to the board (SR `1-interfaces.md` lines
  50 and 112; row W6). Passed on from the installed review; not re-checked.
- The trace analyzer powered on room air at receiving against "its cell should not sit in air" (SR row A10). The
  analyzer lands today. I did not read the receiving table it cites (the shop review was out of my scope).
- Head supply "last on, first off", and off before the Pico is flashed or J2 unplugged (SR `1-interfaces.md`
  "Power order"): no rule written. It fits in the same list as E-04's step.
- Outside the audit's topic but in the "damage the laser" class, for the optics audit: AB finds 4.1 W back into
  the fiber core as drawn against about 1 W (AB `README.md` lines 73-79; a 1° head tilt and a 2° wedged window
  bring it to 0.89 W; PR 294's Jan 4 list carries the wedged window as a quote-only option, `shop/out/jan4.csv`
  line 6), a T3 scan cone 4.6 mm wider than the window's clear aperture at the low end of the head's k (lines
  80-81), and the recoater stage at 64 to 67 °C in still air against a 50 °C rating (lines 85-87).

## (c) Where a review says an audit finding is wrong, settled, or rated differently

1. **C-08 (must-fix): the rating stands; two numbers in the new fix need checking against SR before it is
   written into a procedure.**
   - *Gate time per loop.* SR measured PR 508's circle on PR 556's controller: "it holds the gate for 40.7 ms,
     not the 31 ms that the circle's length gives: the gate stays on through the polygon delay at each of its 36
     corners" (SR `3-beam-stopped.md` lines 159-161; `5-software.md` point 16). That is about 9.3 ms a loop, or
     0.26 ms a corner. `checks/dump_small_circle.py` uses `loop_s = pi * d / v`, travel only. With the same 36
     segments a Ø0.5 mm loop at 100 mm/s is about 25 ms of gate, so four loops are about 100 ms, over the 67.77 ms
     limit; and the run's travel over its gate-on time is about 63 mm/s (91 mm/s at 200 mm/s), under the 100 mm/s
     floor of rule 7 (`RUN_SLOW`: "a run whose travel over its gate-on time is under the floor", PR 556
     `control/xy2-100/PROTOCOL.md`). By this arithmetic the circle needs about 250 mm/s or more with 36 segments,
     or fewer segments. This is my arithmetic from SR's one measured loop; I could not run the controller's check
     (no numpy, and the checkouts lack the timing file). SR's `checks/commissioning_lists.py` is the script that
     would settle it.
   - *The train of gates.* The fix is a gate of about 60 ms, a break, and again for minutes: the pattern SR's B4
     says is untried on the dwell timer ("a window that comes up short clears the latch"; SR
     `3-beam-stopped.md` lines 198-232). PR 505 also limits gated tasks to "gate-on segments of 50 ms or less"
     (`06d-alignment.md` rule 13), under the audit's 60 ms.
   - *Agreement.* SR supports the audit's reading that a parked beam cannot go through the board: "a mark under
     the speed floor is refused" (SR `3-beam-stopped.md` lines 33-35), and that the function generator is ruled
     out (SR row A1).
   - *One side effect of C-08c's fix* is in `labels.csv`: the S2 field entry also sizes the controller's
     calibration bed.
   - *C-08e's fix* needs the SERVICE jumper: see `labels.csv`.
2. **E-08 (rated later): its last clause is must-fix in SR.** "J9 has no button or wire on any list" is SR's S4:
   every build needs one press of the board's RESET after the purge, SW2 is inside the board's box, and "nothing
   fires until the button is wired" (SR `README.md` lines 604-673; rows W2, P5). Checked, still open: 0 hits for
   J9 or PERMIT RESET in PR 506's `wiring/README.md`, `make_wiring.py` and `wire-list.csv`; no button on any list.
   By the audit's own rule (the machine cannot work) this clause is must-fix, or should-fix if a bench press with
   the lid off is accepted for first light. It also touches L08: PR 506's 5-hole station box uses its fifth hole
   for START (`wiring/README.md` line 363), so the button needs a place before the box is ordered. SR adds a
   wiring caution from round 4: a stuck button fed from the field 24 V can set the latch by itself after a 24 V
   dip, so use an illuminated button and a resistor across the optocoupler's LED (row W2).
3. **E-10b (rated later): the missing source is must-fix in SR (S1).** The program half is fixed on PR 556
   (`control/xy2-100/host-beat/main.py`, `99015eb3`; `control/ftctl/hw/beat.py`, `c029c66c`). The Pico, its lead,
   the return wire and its terminal are not on any list or wire table ((b)5). Suggest should-fix with a line on
   the Jan 4 list; the parts are a few dollars but the gate cannot open without them.
4. **L03 and E-04: SR's S9 argues against making the HDR-150-15 line firm as it is.** Either order a low-noise
   ±15 V supply instead, or keep the HDRs and add a filter a rail and a ripple reading at the head's connector
   before the head is plugged in. That reading and E-04's voltage step are one visit with one meter and a scope.
   No rating change; a decision for Jan 4.
5. **"Checked and found consistent", the deferred exhaust oxygen transmitter:** add the caveat in (b)1.
6. **E-01: confirmed, not settled.** SR S7 has the same two numbers and the same energies, credits PR 561's
   EHS-10 for the 20 ms row, and adds the 1 ms gate row (which the audit's fix already covers), the "/STOP"
   sentence and the √2 ((b)3, (b)4). SR also names a table that already has it right:
   `../pareto/safety/out/nhz-300w.md`.
7. **L02: consistent.** SR `7-changes.md` section 8: "from the machine's side the first round that passes its
   order checks is the one to order", and nothing it found needs a board change. It counted on an order on
   Dec 28 (arrival Jan 7 to 12); a Jan 4 order is a week later, which is the audit's Jan 13 to 18. SR's row A8
   softens the consequence for the head: its bench test can be written with `GOTO` steps, which need no armed
   board, no 24 V inputs and no beat.
8. **E-11b (later): SR rates the same finding should-fix** (S10, row P4) and adds that the firmware's own failure
   table lists a hub reset by EMI as a risk. A hub is a small next-day part; I would leave the rating.
9. **M4: a tested recipe exists for the control half.** PR 556 `control/tests/pr510_join.py` (`b09cdbf4`, with
   `pr510_scenarios.py` and `test_xy2_pr510.py`) joins PR 510's supervisor to PR 556's and lists the five
   conflicts in three files and one change to PR 510's loop (SR `README.md` lines 323-326). The merge note should
   point at it. SR line 326 also says those tests are skipped, not failed, when PR 510's commit is not in the
   clone, which probably accounts for most of the 30 skips in M5's table (not re-run).
10. **C-07: AB offers a third fix.** AB G3 removes the exhaust check valve and its fittings (B0300, B0273,
    B0268) after a seam leak test; `candidates.csv` says the box then "sits at the building exhaust's pressure
    instead of +5 to +10 mbar". B0273 is one of C-07's as-ordered parts. AB did not compute the T3 flow's
    pressure, and its seam model is for the door as drawn, not the Wiegmann's.
11. **C-06: AB supports using an existing bench** (S6: drop the $769 bench if an existing one can be anchored and
    passes a tap test), with no knowledge of the opening the screw drive needs through the bench top.

## Could not check

- The controller's verdict on a Ø0.5 mm circle (needs numpy, the C core build and `process/out/*.npz`).
- SR's simulations and its `checks/*.json`; I read results, I did not re-run them.
- AB's simulations and its model scripts; I read the README, `design.md`, the results READMEs, `tables.md`,
  `candidates.csv` and `data/skipped.md` by search, not line by line.
- SR `2-sequences.md`, `5-software.md` and `6-people.md` beyond the passages cited, and both `evidence/` files.
- PR 506's label list (for (b)6), and whether a scope and bench supply are in hand (for (b)10).
- The shop review, the duck files and the assumptions audit: out of scope here. SR credits them for parts of
  E-01, E-12, C-08b and the mating plugs; the other helper should confirm those at source.
