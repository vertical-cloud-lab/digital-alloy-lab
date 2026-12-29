# FT-1 audit, Dec 26 (5 of 8): safety, for people first

Report only. Nothing in the design, the orders or another PR was edited. Requested in issue 664.

**How this was done.** Eight passes, each pushed before the next.

1. **Cold** (commit 01a8de0a): my own reading of the design, before opening any earlier review.
2. **My own checks** (0b347052): calculations and simulations, the makers' data sheets, the machine's state after
   every single fault, and the documents for the Laser Safety Officer (LSO), claim by claim.
3. **The earlier reviews, opened only then** (3ba05f3f): `shop/rubber-duck-dec18.md`, `assumptions-audit/` (PR 561),
   `ablation/` (PR 564) and `study-rev-a1/review/system/` (PR 653). Each finding carries a label against them, under
   [Compared with the earlier reviews](#compared-with-the-earlier-reviews). Also the documents for EHS, a second
   model of the lid, the deck's finish, and F11.
4. **Two makers' documents read at first hand** (8a1b224d to b8b6891f): the Wiegmann SSN4161208's drawing and cut
   sheet, and the room oxygen monitor's manual. And two lists for the next week:
   [what this changes on the Jan 4 orders and the Jan 4-6 machining](#what-this-changes-on-the-jan-4-orders-and-the-jan-4-6-machining),
   and [what to measure when the box arrives](#when-the-box-arrives).
5. **Two independent checks, by helpers that had not seen my work:** a recalculation from the CAD of where the beam
   can land ([`reach-check.md`](reach-check.md)), and a cold re-read of this report against the files
   ([`reread.md`](reread.md)). The re-read found 41 things to correct, from a wrong fact in the machining list to
   two ratings. All were corrected; the ones that change a finding are in the list below.
6. **A second re-read, after those corrections** ([`reread2.md`](reread2.md)): of the rewritten sections and the
   parts the first had not reached. It found 19 more things, among them a fault I had not counted as a risk to a
   person (a failed regulator), the power steps of S2 in the wrong column of F2's table (S2 is the design's
   first-light stage: the beam parked on a water-cooled dump in the closed box, at 50 to 400 W), and two pieces of
   my advice that were unsafe as written. All 19 are corrected in this version (corrections 12 to 15 below). In
   the same pass I read the public preview of ISO 14119:2013 for F1, read the powder and fire procedures again, and
   added F12 and fault row 37. And a helper built **an independent model of the lid's burn-through**
   ([`lid-independent.md`](lid-independent.md)), because both of my lid models were my own: it agrees with mine
   on which cases hold in 15 of 16 cells, with times within a factor of 1.06 to 1.43.
7. **Two last checks by helpers** (this version): a third re-read, of only the text added since the first
   re-read's corrections ([`reread3.md`](reread3.md): 20 more things, none of which changes a finding or a
   rating; correction 17), and a check of my final report on the issue against this file
   ([`final-check.md`](final-check.md): 23 statements that were stronger than this file supports, or not in it;
   correction 18), with a second check after the rewrite ([`final-check2.md`](final-check2.md): 16 more, most of
   them small). And one run the three lid models had left open, the lid in air with an absorptance that rises
   as it heats, with an independent check of it ([`rising-check.md`](rising-check.md)). I also read the eyewear
   maker's page at first hand, which a helper had not been able to open (F7). Last, a helper checked two things
   I found late ([`key-check.md`](key-check.md)): F1's credit to PR 500 (correction 19) and one more single
   fault (row 38). A third check of the final report covered the passages changed for that
   ([`final-check3.md`](final-check3.md)). And I calculated whether the lid leak test's water tube is the relief
   I had called it, with an independent calculation by a helper ([`leak-check.md`](leak-check.md)): it is not,
   for a narrow tube, and the test is rewritten (correction 20). A fourth check, of that rewrite
   ([`final-check4.md`](final-check4.md)), found nine more points, one of them a real gap in the new test.
8. **The last safety read, applied in a retry session** (Dec 29, from 03:15 UTC; this version). The seventh
   pass ended with a helper's read of every passage here and in the draft of the final comment that asks a person
   to do something, for whether doing it could hurt someone ([`safety-read.md`](safety-read.md)): 42 instructions,
   one unsafe as written and nine that needed a caution. The first session's allowance ran out before it was
   applied. A retry session, on another model and seat, carried on from the pushed branch: it checked each of
   the ten rows against this file and, where a row turned on a design file, against that file (PR 653's
   guide-beam test and its operating rules, the daily chain test's code, the room monitor's manual as quoted in
   [`datasheets.md`](datasheets.md), the bump-test kit's deferral, the box gauge's range, the room sheet's
   compressed air). It agreed with all ten and applied them (correction 22). It also found every branch head still
   at the commit named in the request (03:20 UTC on Dec 29). An independent check of those edits
   ([`retry-check.md`](retry-check.md)) found four of them wrong as first applied, one unsafe by omission, and
   three small points; I checked its evidence against the files and corrected all of them (correction 23). A
   second check, of only those rewrites ([`retry-check2.md`](retry-check2.md)), found two still unsafe and one
   short of PR 505's procedures; corrected too (correction 24), and not checked again.

**What the request told me that the repo doesn't.** The box is now a Wiegmann SSN4161208 (ordered Dec 23, due about
Dec 30, wall thickness not confirmed), orders go out on Jan 4, and machining is about Jan 4-6. The repo's files still
draw the Saginaw box. Every statement here about "the Wiegmann" and those dates rests on the request.

**Corrections to my own work.** Each of these was pushed, and then found wrong by me or by a helper.

1. **The gate's reach, taken at face value.** Cold finding C1 had a stalled beam landing on the box floor and the
   argon feed tube, from the safety gate's numbers. The gate left the cover-slide holder out of its ray. With the
   holder fitted the direct beam can't reach the box's floor, walls or lid. It can still land on thin stainless
   parts that stand on the deck (F2 lists them), and its reflection off the deck reaches the lid. F2 is the
   corrected finding.
2. **A worst case given as the case.** F2 first gave the lid's burn-through time for a deck that reflects like a
   mirror without saying that is the worst case. The answer depends on the deck's finish, and F2 now says so.
3. **Provo's pressure.** `checks/room_o2.py` used 0.857 atm (85.7 kPa misread); 0.846 atm is right. The oxygen
   figures moved by about 1 %.
4. **A test I should not have advised.** F1's fix first said to time the laser's stop on the bench, the first day
   it has power. That would close the interlock loops with the collimator outside any enclosure, against the
   design's own rule for that stage. Withdrawn within the hour: the test stays where the design has it, as the
   first step at S2 in the closed box.
5. **Tool screws do not cover a stop time,** as my first rewrite of that fix said; they delay only what happens
   before the switch opens. The same wrong reasoning was in F1's remark that the lid's four screw clamps make it
   "the slow guard" (found by the re-read). The lid is second only because the tube's half-shells must come off
   first.
6. **F2's rating.** I had it as must-fix as a whole. The re-read showed that one scanner fault in a build gives a
   line or a creeping spot, which the lid holds, not a spot that stands for the seconds to minutes the lid tables
   need. In a build that takes two faults. F2 became must-fix for the documents and should-fix for the deck. The
   second re-read then checked that rating against my own text, which says one fault is enough at S2: so the deck's
   finish or cover is also a must-fix before S2's first power step (correction 13).
7. **F11's rating.** I had it as should-fix. It needs no fault at all and the person is at arm's length, so by the
   request's own rule it is must-fix, before the first powder build.
8. **A stale lid height in my own check.** `checks/fullfield.py` took the lid's underside at z 148.12 from the
   optics study's list; the CAD has had it at z 163.82 since #350. The independent reach check found it. The
   check now uses the CAD's heights. With the holder fitted the conclusion does not change (no floor, wall or lid
   in the direct beam's reach, at the same margins; the bare-deck area grows by 4 to 23 % at one end of the
   lens's range, and the reflections land 6 to 8 mm farther out on the lid); with it off, the direct beam reaches
   more floor than I had said, and a few reflections reach a wall. The lid tables were run for a spot 6 % too small,
   so their times are 3 to 26 % short (the safe side).
9. **The deck-finish estimate** (`checks/deck_lay.py`) quoted a streak 1.4 times wider than its own model surface
   can throw. Corrected; which finishes hold did not change.
10. **The machining list said the deck's stud holes needed no change.** They do: the shop program drills them for
    #10 studs and the box has 3/8-16 collar studs. See the machining table.
11. **Smaller numbers:** the hand-speed pass mark (75 ms, not 100), the force on a clamped lid (2.9 or 4.3 kN
    depending on the area counted, not "about 3"), the argon for a Ø40 build (now sourced), the validation of the
    burn-through model (six of twelve tests, not all twelve), and where the two lid models disagree.
12. **A failed regulator was not counted as a risk to a person** (found by the second re-read,
    [`reread2.md`](reread2.md)). Fault row 24 had the line relief venting "to the room" and stopped there. By the
    design's own model figure that is up to 950 std L/min, upstream of every valve: 19.5 % in about 2 minutes in a
    closed enclosure. It is now counted, the relief is in the orders list, and F4 no longer says that fresh air
    covers every case (holding 19.5 % against the full flow needs 550 CFM; see correction 17 for what the third
    re-read then found in my replacement). F4's rating gained its two must-fix items at the same time.
13. **S2's power steps were in the wrong column of F2's reach table** (the second re-read). The design's S2 layout
    keeps the cover-slide holder in and takes out only the window and the cover slide. So at S2 the direct beam
    stays on the deck and what stands on it. The reflection case is unchanged, and it is the one that needs only
    one fault there; F2's rating now says so.
14. **Fault row 16 said nothing closes the argon when the room monitor loses power.** The supervisor does, on the
    lost 4-20 mA loop, if that output has been turned on. F4 already said so; the table contradicted it.
15. **Two pieces of my own advice were unsafe as first written** (the second re-read): an oil-filled seal leg as
    the first choice for a second relief, with no word that a cooling box would draw the oil in; and a lid leak
    test "before any hole is cut" that needs a gas fitting and had no limit built in. Both are rewritten.
16. **An unstated input in my first lid model** (found by the independent model, [`lid-independent.md`](lid-independent.md)):
    it fixes the hot face's emissivity at 0.5. That decides two marginal cells of F2's first lid table (14 gauge at
    the recipe's 250 W, which is 225 W on the lid, and an absorptance of 0.80; 16 gauge at 250 W and 0.60), which
    are now marked. And the "front melts" column of its output (`checks/out/burnthrough-lid-long.md`) is the time
    the first cell is fully liquid, which is late for "starts to melt" by a factor of 1.4 to 4.
17. **Twenty more corrections from a third re-read** ([`reread3.md`](reread3.md)), which checked only the text
    added since the first re-read. None changes a finding or a rating. The ones with substance:
    - F4 said that with the stated fresh air a failed regulator "still holds the enclosure at about 18.7 to
      19.0 % for the ten minutes its cylinder lasts". That is the steady state, which the cylinder does not last
      long enough to reach, and a flow through a failed seat falls as the cylinder empties. Rerun
      ([`checks/failed_regulator_fresh_air.py`](checks/failed_regulator_fresh_air.py)): 18.8 to 19.1 % if the
      flow is held at its first value, and 19.6 to 19.7 % if it falls with the cylinder's pressure. So fresh air
      at the stated rate covers that fault by a thin margin or not at all, and F4 now says that.
    - With the melt removed as it forms, four cells of F2's first lid table go through, not three.
    - The room monitor's manual gives the default of its 4-20 mA output both ways; I had written "off by default".
    - "The Wiegmann's heights should differ by millimeters" had nothing behind it: the Saginaw's real collar moved
      its lid 15.7 mm.
    - F12 quoted a lid swing (21°, stopped by the head's mirror block) that the same paragraph of the CAD's notes
      had already replaced (25°, stopped by the beam tube's lens collar).
    - The fiber's "200 mm" in the receiving draft may be a radius or a diameter; the draft says it does not know.
18. **The check of my final report against this file** (a helper; 23 rows) found the report stating several
    things more strongly than this file does, among them a worst case given as the case, for the second time
    (correction 2). The report was rewritten before it was posted. A second check of the rewrite
    ([`final-check2.md`](final-check2.md)) found 16 more, among them the same fault a third time: the lid's times
    in air given without "under a mirror-like deck".
19. **F1's label gave PR 500 too little credit.** I had labeled "the half-shells, the measurement and the lock"
    as new, and cited PR 500 §7 only for asking for the lid's opening time. That section already has the 515 and
    1,015 ms, the rule from ISO 14119, the opening time as a thing to measure, and both a guard-locking switch
    and a slow latch, all for the lid. I found this myself at 4:20, looking for something else, and a helper
    then checked it against PR 500 line by line ([`key-check.md`](key-check.md)). What is new in F1 is narrower:
    the half-shells open before the lid, so PR 500's check and fixes are aimed at the second guard; the reach
    and exposure figures; the tool-screw option; and the decision before the Jan 4-6 machining. The rating and
    the fix do not change. The same helper checked one single fault I had not listed, now row 38, and corrected
    my first wording of it in two places (I had the daily proof test finding it; as coded it may not). A third
    check of the final report, of the passages changed for this ([`final-check3.md`](final-check3.md)), found
    nine more wording points, among them that I still called "the half-shells open first" new, when PR 500
    says so itself: what is new is that the check and the fixes belong on them.
20. **The lid leak test, a second time.** Correction 15 gave the test a limit: a 0.7 m water tube as "its own
    relief". My own calculation at the end of the seventh pass, and a helper's independent one
    ([`leak-check.md`](leak-check.md)), show that this holds only for a wide tube or a weak source. Fed from
    the 30 psig argon line through a needle valve, as I had written it, a valve opened wide by mistake can
    outrun a 4 or 6 mm tube, and the box then goes to anywhere from about 90 mbar to more than a bar. The check
    now asks for a small air pump in place of the cylinder (it also offered a hand bulb, dropped in the retry
    session because a bulb can push past a pump's pressure against a blocked tube), and a 10 mm tube (arrival
    check 6).
    The helper also found that "0.7 m tall" was ambiguous and that I had not said how to see the first leak.
    A fourth check of the final report ([`final-check4.md`](final-check4.md)) then found a gap in the rewrite
    itself: a pump limits the flow but not the pressure, so a blocked water tube would leave nothing to stop
    the rise and nothing to show it. The check now says so and how to see it. It also found the worst case
    given as the case once more, in my first wording of this correction.
21. **One more piece of advice that was unsafe as written,** found in my own last sweep of everything here that
    asks a person to do something: under "The Class 1 enclosure" I had the light survey repeated during a
    full-power scan "with the relief pallet lifted by hand". That puts a hand and a face at an open bore in the
    lid while the laser emits. It now says: prop the pallet with a shim before the box is closed, do that part
    on a bare plate and not on powder, meter at arm's length, eyewear on, and the LSO approves how. This last
    edit was then checked by the last safety read, which added to it (corrections 22 and 23). The same sweep added a caution to the deck's pointer check in F2 (a Class 2
    pointer, the card read from the side). That makes four pieces of my advice that were unsafe as first written,
    one of them twice (corrections 4, 15, 20 and this one). Each asked a person to do something. Read the rest
    of my advice with that in mind, and have whoever will do a thing check it before doing it.
22. **One more piece of advice that was unsafe as written, and nine that needed a caution** (the last safety
    read, [`safety-read.md`](safety-read.md), applied in the retry session). The unsafe one: check 6 still
    offered the argon cylinder through a 0.5 mm orifice "if the cylinder has to be used after all", though the
    comment forbade the cylinder. An orifice limits only the flow, so with the water tube blocked the box would
    climb toward the regulator's 30 psig (about 2 bar), where a stalled pump stops at 0.1 to 0.25 bar. It is
    deleted. That makes the lid leak test unsafe as written three times (corrections 15, 20 and this one): of
    all my advice it is the piece to have checked by whoever does it. The nine cautions, each now in the text:
    - F11: a fixed orifice in the vent's feed if it is shop air and not a pump;
    - the enclosure section: the light survey on the first *full-power* scan on powder, with eyewear for the
      whole survey, and the propping shim flagged, taken out and written off;
    - F5: the laser's key switch off, not merely "not emitting", when the pallet is lifted by hand; and a box
      under vacuum that reads zero on a gauge that reads only upward;
    - F6: how to do PR 653's guide-beam test (guide beam only, loops open, the spot on a card, each break made
      with the head's supply off, as PR 653's own rule A7 asks);
    - the arrival list and F4: a gas test of the room monitor before the first argon;
    - F1: the jumper that the one-loop timing needs;
    - the notes under the fault table: the proof test runs with emission off, as its code already does.

    The same read found six places where this file and the comment told a person different things for the same
    step. The cylinder was one; this file now also uses the comment's stronger room-monitor check (both argon
    valves seen to close), and F4 says which enclosure it means and where a duct should end. The others are
    fixed in the final comment. Four of the nine cautions were themselves wrong as I first applied them;
    correction 23 says how.
23. **Four of the cautions in correction 22 were wrong as I first applied them, one of them unsafe by omission**
    (an independent check of the retry session's edits, [`retry-check.md`](retry-check.md)). Each was a step a
    person would do, written in the retry session to make an earlier step safer:
    - the light survey, moved to the first *full-power* scan on powder, left the first builds at the recipe's
      250 W with no survey of build scatter and, by the design's own rule, without eyewear once the dump's check
      has passed. It now runs at the first scan on powder and again at each higher power, with eyewear until each
      passes;
    - the one-loop timing asked for a jumper, which PR 505 forbids ("Never jumper, bypass or tape a switch in the
      chain", P-06b §2). It now opens one loop with a test switch in series, which defeats nothing;
    - the guide-beam test had each break made with the head's supply off, which no longer answers PR 653's
      question, and its "switch the ±15 V off at its supply" meant reaching into the live cabinet, which PR 505
      rules out. F6 now says the live breaks need a means made for them;
    - the vent's orifice, sized at the regulator's setting, does not stop a regulator turned up. It is now sized
      at the line's full pressure, and the pump is preferred.

    Smaller: a box under vacuum is brought up with argon, not by the air vent; "the key" is the chain's key
    switch, not the laser's own; the hand bulb is dropped from the leak test. I checked the check's evidence
    against the files before applying it (`day0/safety-equipment.md` §1, P-06b §2, P-06f §4 and §6 and the
    wiring's breaker Q2). Read every instruction here as needing the check of whoever will do it.
24. **A second check, of only the rewrites in correction 23** ([`retry-check2.md`](retry-check2.md)), found two
    of them still unsafe and one short of PR 505's procedures. The survey's eyewear rule covered only powder
    scans, so the bare-plate scan with the relief propped open, an opening several times over the eye limit, had
    none once the dump's check passes; it now covers every scan with the pallet propped open. The fallback for a
    box under vacuum gave a person a job at the machine "if the room's oxygen is low", where the procedure says
    leave the room; it now says leave. The one-loop timing now releases the lockout before the timing, stops if
    the test switch turns out not to be in series, and ends with P-06b §5 step 2's checks. Smaller: with a relief
    after the regulator, the vent's orifice is sized at the relief's pressure; the ±15 V switch drops both rails
    at once; the firmware stops one axis's data rather than freezing a position. I checked its evidence (P-06a
    §9.2, P-06b §5 step 2, P-06f §5 and §6, `GAS.md`) and applied all of it. Nobody has checked these last edits.

## What was read, and at which commits

Every branch head matched the commit named in the request. PR 653's head, which the request did not list, is 43c39a4.

| What | Branch (PR) | Commit |
|---|---|---|
| Fast-track design, safety gate, LSO numbers sheet, kit and questions | `claude/desktop-lpbf-fast-track` (294) | 499a3a4 |
| Power, safety performance level, UPS | PR 500 | 7fdcf98 |
| Wiring, gas line, room facts | PR 506 | 2837a3a |
| Procedures, lockout, questions for EHS and the LSO | PR 505 | 59cf1d8 |
| Gas monitoring and powder | PR 517 | 4395741 |
| Firmware and supervisor | PR 556, PR 510 | 6b4855a, bda5bdc |
| Shop programs, build modules, fasteners, marks, hopper, bring-up | PRs 504, 562, 498, 508, 511, 649 | cf54bf0, 85ab455, fe653cc, c7437d4, cc3a034, 24ce205 |
| Scan controller, round 6 | `study/scan-controller-rev-a1` (653) | 43c39a4 |
| Earlier reviews, opened only after commit 0b347052: the Dec 18 review (`shop/rubber-duck-dec18.md`), the assumptions audit, the ablation study, the system review | 294, 561, 564, 653 | 499a3a4, 7df1093, 1edb650, 43c39a4 |

Ratings: **must-fix** could hurt someone, damage the laser or head, or stop the machine working. **Should-fix** would
cost a week or about $500. Everything else is **later**.

How each thing is known: *measured* (on the repo's files), *calculated* or *simulated* (my own scripts in
[`checks/`](checks/), not the repo's), *data sheet* (the maker's document, quoted in
[`datasheets.md`](datasheets.md)), *published* (tests in the literature, [`literature.md`](literature.md)) or
*suspected*.

## Findings

| # | Rating | Finding | Who, by when | Against the earlier reviews |
|---|---|---|---|---|
| F1 | **must-fix** | The stop time given to the LSO is 20 ms. The path the safety case counts takes up to 515 ms, or 1,015 ms after one fault, and the guard that opens fastest (the beam tube's half-shells, on two toggle clamps, taken off before every lid opening) has no lock and no measured opening time | The LSO sheet is corrected from the makers' figures before it is sent. The design run and PR 500's owner decide the half-shells' fastening (tool screws, a slow-release knob, or a guard lock) before they are machined on Jan 4-6. Sterling measures the time as the first step at S2, in the closed box, before the first emission (the design's own day-0 test 6) | the sheet: **known, still open** (PR 561, Dec 18; PR 653, Dec 25). The 515 and 1,015 ms, the rule that a guard with no lock must take longer to open than the beam takes to stop, the opening time still to be measured, and a guard-locking switch or a slow latch as the fix: **known, still open, for the lid only** (the design's own PR 500, its §7). That the half-shells open first, so that the check and the fixes belong on them; the reach and exposure figures; the decision before the Jan 4-6 machining: **new** |
| F2 | **must-fix for the documents; for the deck, should-fix for builds and must-fix before S2's first power step** | A stalled or misdirected beam: the guard the LSO is told "stays" (the beam-catch strip) is not in the build, the check that was to decide it was never run, and nothing watches the lid or its gasket. My check, confirmed by an independent one: with the cover-slide holder fitted the direct beam cannot reach the floor, a wall or the lid: it stays on the aluminum deck and the parts standing on it. If the deck reflects like a mirror, up to 360 W goes on to the stainless lid and the door gasket; an oxidized or sooted 14 gauge lid holds that for 6 to 36 s by three models (3 to 13 s if the melt is blown clear as it forms), a clean one for five minutes or more in argon; in air, as at S2, a new 14 gauge lid goes in 11 to 29 s at the 400 W step and holds at the 200 W step. If the deck is blasted matte, the lid is safe at any gauge. The deck's finish is not specified. In a build it takes two faults to stand the beam there; at S2, where the beam is parked on purpose, one | The design run puts the build plates' bead-blast note on the deck's top face before the Jan 4-6 machining; the LSO documents are corrected before they go | **new**, and **two earlier conclusions I think are wrong** (PR 561's 5 ms; PR 653's "the housing holds it") |
| F3 | **must-fix for the documents** | The documents for the LSO describe a machine that differs from the one being built in 23 places, with 13 more where the documents disagree with each other (windows and ports, performance level, hazard distances, laser power, switch count, the hardware list stop, a burn test that can't run) | Whoever owns the LSO packet, before anything is sent, and soon: PR 505's question list says three of the LSO's answers block S2's first emission, so the packet is on the path to first light | **partly known, still open** (the √2, the /STOP wording, the switch and contact counts, the Ø62.1 field); the ports, the PL d claim, the 300 W request and the burn test are **new** |
| F4 | should-fix for the figures and the hardening; **must-fix before the first argon:** knowing whether the enclosure's air is fresh, and deciding where the cylinder and its line relief stand | Room oxygen: no exhaust duct is drawn, so an ordinary build's argon ends in the enclosure; the flow-limiting orifice is drawn after the hose; the percentages ignore Provo's altitude; the maker's manual doesn't say what the room monitor's relay does when the monitor loses power; and three single faults release argon upstream of every valve the monitor closes (a hose off, a failed regulator, a broken high-pressure side) | The gas run, before the gas panel is plumbed; Sterling asks Facilities whether the enclosure's air is fresh, and bench-tests the relay | the numbers and the altitude: **known, still open** (PR 561). A failed regulator's flow: **known, deferred** (PR 506 gives the 950 std L/min and leaves the calculation to a later run); what it does to the room's oxygen is **new**. The duct, the orifice's place and the relay: **new** |
| F5 | should-fix | Pressure relief: sized around the Saginaw door, which lifts at 22 mbar. The Wiegmann door is clamped on three sides (the repo's own chamber study puts its seal at about 345 mbar), so the shop-made pallet is the only relief; it is also an unfiltered path from the box to the room that no dust document lists; and one of the two holes drawn in the door lands on its ground stud | Sterling at the bench after the box arrives (about Dec 30), then the gas run | **new** |
| F6 | should-fix | A mirror that stops following its command is seen by nothing: the position-acknowledge bits are left out of the status mask, and the layer camera is deferred. The fast stop when a guard opens is firmware only | The firmware and wiring runs, before first light at power | **known, still open** (PR 653). On the firmware-only stop PR 653 **concluded differently**; I think that waits on F1's measurement |
| F11 | **must-fix before the first powder build** (not a Jan 4 blocker) | The after-build air vent has nothing to move the air: with the argon off, no fan, pump or exhaust draw pushes air through the box, and the sensor that would show it is deferred. A timed vent would open a box still full of argon, with the condensate not yet passivated. It needs no fault: it is the normal end of every build | The gas run and PR 505's owner, before the first powder build | **new** (found by the EHS claim check) |
| F7 | later (a check at ordering) | Eyewear is not bought yet. Read the laser's wavelength off its test sheet before ordering: the pair named (Thorlabs LG1) is rated OD 7+ to 1080 nm, 10 nm above the laser's nominal line (and OD 5+ to 1090 nm, by the maker's page, read at first hand), and its direct-beam figures in the documents are for 300 W | Sterling, at the Jan 4 order | **known, still open** (PR 561 and the Dec 18 review) |
| F8 | later | The E-stop opens the laser chain and the heaters only. It does not cut the motors' power or the argon (the supervisor stops the stages in software, and only while the laser is armed). Say so on the label and in the documents | The procedures run | the fact is recorded in PR 653; **new** as a finding |
| F12 | later (free if decided before the door is drilled) | Nothing holds the lid open. It swings free only to 25° (its front edge about 125 mm up) before its camera port meets the beam tube's lens collar, so it cannot rest open, and no stay, prop or hold-open is in any parts list, drawing or procedure. Hands are under it at every hopper fill, depowdering and wipe-down | The mechanical run, when the door's holes are laid out on the real box | **new** (sixth pass) |
| F9 | known, still open | The chain is below its required performance level, and the bought key switch has too few contacts (PR 500 says so) | PR 500's owner, before first light | **known, still open** (PR 500 already asks for separate cables and rates the thermostats PL b); the relay maker's own conditions are new evidence for both |
| F10 | known, still open | The $35,000 build drops parts the software and the board need (PR 505's README says so) | PR 505's and the budget's owners | **known, still open**; the reset prompt is **known and fixed** in software (PR 556, 4c8bb18a) |

"I found nothing new" is the answer for three topics: powder fire, the HEPA change and lockout. What I checked
there is under [Checked, nothing new](#checked-nothing-new).

### F1. Stop time: 20 ms on the sheet, up to 515 ms on the machine

**Place.** `fast-track/day0/lso-numbers.md` lines 23-25 and `day0/lso_numbers.py` (499a3a4); `day0/README.md` line 74
(499a3a4); PR 500 `install/safety-pl.md` §7 (7fdcf98); `fast-track/fab/README.md` line 1220 (499a3a4).

**What goes wrong.** The sheet gives three rows for "energy on a stationary spot before the beam stops": 1 ms
(0.4 J), 20 ms (8.0 J, "safety relay into the laser's interlock loop") and 100 ms (40 J, "a slow path"). The 20 ms is
the relay alone. The relay opens the laser's interlock loops, and the laser's own shutdown is the rest of the path.

| | Time | Energy at 400 W | A hand moves (ISO 13855, 1.6-2.0 m/s) | Diffuse reflection off a hand or tool in the beam, seen at 0.3 m, times the eye limit (reflectance 0.5) | Skin in the Ø3 mm beam, times the skin limit |
|---|---:|---:|---:|---:|---:|
| The sheet's row | 20 ms | 8 J | 32-40 mm | 3.0 | 55 |
| Relay plus laser, makers' figures | 515 ms | 206 J | 0.8-1.0 m | 6.7 | 625 |
| Same, one interlock loop failed | 1,015 ms | 406 J | 1.6-2.0 m | 7.9 | 1,040 |

The eye column is for something held in the beam. For a look down the opened tube with nothing in the beam, what
comes back is the bed's own scatter through the window, from about 0.45 m: about 3 times the eye limit at 515 ms
(the re-read's estimate, which I checked: 31 mW/cm² against 10.6). Still over.

- *Data sheet:* Omron G9SE-201, "Response time (ON to OFF state): 15 ms Max."; IPG's YLR-series guide, "500 ms
  under normal conditions" and "≤1000 ms" with one discharge channel failed. That guide is the generic 2012 one; the
  EOS variant bought has different connectors, so its real figure is not known from paper.
- *Calculated:* [`checks/stoptime.py`](checks/stoptime.py), table in [`checks/out/stoptime.md`](checks/out/stoptime.md).
- *Measured on the files:* the guard that opens first is not the lid. The beam tube's center section is
  "two half-shells with 2 toggle clamps" (`fab/README.md`), they "slide out sideways" (`README.md` line 388), and PR
  500 notes "The lid can't open until the tube's half-shells slide off", on every build. A tongue switch opens after
  6 ± 3 mm of travel (10 mm and 60 N if it has to force a welded contact open; *data sheet*, Omron D4NS), and then
  the shell is free. PR 500 §7 ("Reaction time and the lid") already has most of the rest, for the lid: the 515 and
  1,015 ms; the rule ("ISO 14119 asks for guard locking when the overall stopping time is longer than the time to
  reach the hazard"); the lid's opening time as a thing to measure "at the arrival checks"; and two fixes, "a
  guard-locking switch that holds the lid" and "a lid latch that takes longer than that to release". It asks none
  of this of the half-shells, though its own text says they come off before the lid. That is what this finding
  adds: the same check and the same two fixes belong on the half-shells, before they are machined (correction
  19). The Wiegmann's door closes with four screw
  clamps (one at each end, two on the opening side) and has a padlock hasp (*data sheet:* the maker's drawing, read
  at first hand). The clamps do not make the lid a slow guard, as I first wrote: they are undone before the lid's
  switch opens, as any screw is. The lid is second only because the tube has to come off first.
- *Standard, read at first hand from its public preview* ([`datasheets.md`](datasheets.md), last section): ISO
  14119:2013 clause 4.2 (the 2013 edition; a 2024 edition exists and was not read), for a guard that is interlocked
  but not locked, "The access time shall be longer than the
  overall system stopping performance." The half-shells are such a guard. By the makers' figures the stopping
  performance is up to 515 ms; the access time is about 75 ms (fix 3 below). As drawn, the clause is not met unless
  this laser stops far faster than its maker's bound. PR 500 §7 states the same rule, without saying where it read
  it; the first-hand reading adds the clause and its wording, not the rule.
- The other two rows are not safety paths. The 1 ms row is the gate line, which is driven by firmware (F6). The day-0
  README still tells the LSO "A relay on its auxiliary output pulls the scan card's /STOP input, so the list stops in
  hardware"; that relay is a "later" fallback for the RTC4 (PR 506 `wiring/README.md`).

**Second confirmation.** A helper that was given the documents and the design, but not this finding, reached it on
its own ([`claims-lso.md`](claims-lso.md), item 1). The makers' figures were read from the makers' documents, not from
the repo's summary. Two earlier reviews, read afterwards, have the same 515 ms and 206 J (PR 561's row EHS-10 and
PR 653's S7), and so does the design itself (PR 500 §7: 515 and 1,015 ms). One caution from PR 561 (its row CTL-02) belongs here: the day-0 pass mark for the chain test is "drop < 500 ms", which
is the maker's bound for a healthy laser, so a unit at its limit would fail, and there is no pass mark for the
one-loop-failed case.

**Smallest fix.**
1. Correct the sheet now, from paper: "the safety path, makers' bound: up to 515 ms (206 J); with one loop failed: up
   to 1,015 ms (406 J); measured on this laser: ___ ms". Drop the 1 ms and 100 ms rows or mark them "not
   safety-rated". Read the interlock response time in the manual that came with this unit; it may differ from the
   2012 guide's.
2. Measure it where the design already plans to: day-0 test 6, at S2, in the closed box, with the laser's supply
   started and emission off (`day0/safety-equipment.md` line 75). Make it the first thing done at S2, before the
   first emission. Then time the light itself on the dump's photodiode by pressing the E-stop with the box closed.
   Give the test two pass marks: both loops, and one loop alone. Time the one-loop case by opening one loop on its
   own, not by jumpering the other: a test switch wired in series with that loop, fitted and removed under PR 505's
   lockout for work on the chain (E1 and E2, the argon closed and bled first, the LSO told; P-06f §4 and §5), with
   the lockout released (P-06f §5 step 9) before the timing, since the timing needs the laser's supply on. Keep the
   box closed and emission off, and time it on PS Active, as test 6 does. If PS Active does not drop when the test
   switch opens, stop: the switch is not in series. Lock out again and take it out. A series opening defeats
   nothing: the relay can still open the other loop. Do each loop in turn and write the switch's removal on the
   test sheet; then, as P-06b §5 step 2 asks after work on the chain, run the chain's proof test, time the drop
   with both loops, and check the emission light. Never jumper a loop (P-06b §2: "Never jumper, bypass or tape a
   switch in the chain"). Without such a switch, take the maker's 1,015 ms for the one-loop case (corrections 22
   to 24). The safety relay's own share can be timed on the bench at any time,
   with no laser.
3. Decide the half-shells' fastening before they are machined on Jan 4-6, because the measurement comes after,
   and decide it together with PR 500's routes to its required performance level (a different matter from its §7),
   which change the same parts. What matters is the time
   between a switch opening and a hand reaching the beam; about 75 ms as drawn (150 mm, my estimate of the reach,
   at the 2.0 m/s that ISO 13855 gives for a hand within 500 mm, by a published summary of the standard). Three choices,
   cheapest first. The second and third are PR 500 §7's two fixes for the lid, moved to the half-shells; the first
   is mine:
   - **Screws that take a tool, switches kept.** This does not shorten the exposure once a switch opens. It makes
     opening during emission a deliberate act with a tool, which is how the design already treats every other
     joint of the beam path (labels and lockout, P-06e and P-06f). Its weakness: these shells come off for every
     build, and screws on such a cover tend to get left out.
   - **A slow-release fastener:** a threaded knob that pulls the switch's key out first and frees the shell only
     several turns later, so that the access time exceeds the stop. Shop-made, no electronics, and it covers a
     stop time of a second by itself. (That the interlock standards name such a fastener is from memory; it was not
     in the pages of ISO 14119 I could read.)
   - **A guard-locking switch** in place of each tube switch (about $200 each, my estimate, plus an unlock signal).
     PR 500 names Omron's D4NL and D4SL-N as switches of this kind, "neither is chosen or priced".

   If the measured time comes out under about 75 ms, the toggle clamps were fine.

**A correction to this fix, made in the fourth pass.** I first wrote that the no-emission timing could be brought
forward to the first day the laser has power, on the bench, and that it "needs no LSO sign-off because there is no
beam". That was wrong on both counts. The test needs the interlock loops closed and the diode supply started, and on
the bench the collimator is outside any enclosure; the design's own rule for that stage is that the loops "stay
open, with no jumpers" (`day0/safety-equipment.md`, step 1), and that rule should stand. And what the LSO signs off
is the LSO's to say, not mine.

### F2. A stalled or misdirected beam, the stainless lid, and the beam-catch strip that isn't there

**Place.** `pareto/safety/README.md` §B, §B2 and rule LAS-13; `pareto/safety/options.csv` row SAF-BEAMCATCH;
`fast-track/day0/safety-equipment.md` lines 29-34, 85, 115 and 301; `fast-track/cad/ft_checks.py`;
`process/out/ft1t3-optics.json` (all 499a3a4); PR 556 `control/xy2-100/README.md` lines 368 and 534 (6b4855a).

**What the documents say.** The safety gate found that a stalled beam "can reach past the deck's front edge, onto the
feed tube and the 1.9 mm floor", and made its fix, a 1/4 in. aluminum beam-catch strip with a thermostat, depend on
"the CAD's full-field beam-hit check". The kit document for the LSO lists the strip under "What stays as it was.
Nothing that makes the machine Class 1 changes".

**What is true on the files** (*measured*, and found independently by the helper, [`claims-lso.md`](claims-lso.md) item 5):

- The strip is in no parts list, BOM, CAD, fab piece, shop program (PR 504), build module (PR 562) or procedure
  (PR 505), and the I/O list has no thermostat for it.
- No check exists of where a beam that passes the stack can land. `cad/ft_checks.py` works out the field each
  opening passes (#348) and notes that a command to the lens's full field "would put the beam on the window stack
  and the tube". It stops there.
- The gate already lists the Wiegmann box (its row CH-04): "its walls don't hold a stalled beam by themselves".

**My full-field check, and an independent one** ([`checks/fullfield.py`](checks/fullfield.py),
[`checks/out/fullfield.md`](checks/out/fullfield.md); *calculated* from the design's own openings, lens data and deck
drawing. The independent check is [`reach-check.md`](reach-check.md): a helper built its own model from the CAD,
with every part of the cassette on the deck, and was shown my numbers only after writing its own).

| | Cover-slide holder fitted (every build, and the S2 power steps as the README lays them out) | Holder off (bed swaps, or the README's alternative S2 layout: "With the holder out, h = 140 works") |
|---|---|---|
| Direct beam on bare floor, a wall or the lid | **never.** The beam's center stays 9 to 19 mm inside the deck's front edge (independent check: 9 to 18 mm, and "not reachable" for floor, walls and lid at any pivot in the repo's range) | the floor in front of the deck, up to 8 to 12 mm past its edge, at the k = 0.86 end of the lens's range (independent check: from k of about 0.77). The argon feed tube is then in reach too (with the holder fitted, only if the lens's pivot is under about 320 mm) |
| Direct beam on the bare aluminum deck | yes. With only the bed block and nozzle on the deck: 1,300-4,300 mm² of field with the T3 bed, 6,600-11,700 mm² with the Ø40 bed. With every part of the FT-1 cassette in place, the independent check leaves one strip in front of the nozzle, about 57 × 5 mm | yes, more: also both sides of the block |
| Where the deck's mirror reflection goes | **onto the stainless lid's underside** (every such point with the T3 bed, 93-98 % with the Ø40 bed), up to 141-203 mm from the window's center. None go to a wall. From the strip in front of the nozzle, by the independent check: **two-thirds onto the door gasket's front run and one-third onto the lid just behind it** | the lid, the gasket's front run and the underside of the body's front flange; at k = 0.86 a few also reach a wall (300-800 mm² of field) |

What my check leaves out: the hopper, the collector, the stage and its shield, the cups and the deck's cut-outs.
They only shadow the deck, so my bare-deck areas are an upper bound; the independent check has them. It also found
what my first run got wrong (a stale lid height, correction 8 above) and that some of the parts I had left out as
"thick aluminum" are thin stainless (below).

Every height in this finding is the CAD's, and the CAD still draws the Saginaw box: its lid, its collar and its
gasket. The Wiegmann is the same nominal size, but its collar, gasket and door are its own and are not in the
repo. When the Saginaw's real collar was drawn, its lid moved 15.7 mm (`cad/README.md` lines 298-300), and
correction 8 shows what that did here. Take these numbers as good to a centimeter or two until the box is
measured (the third re-read's point; I had written "millimeters" with nothing behind it).

The gate's reach (89 mm at the powder plane) is the ray through the Ø90 window's edge. The Ø92 holder, about 42 mm
lower and centered differently, cuts it to 26-33 mm from the lens axis toward the front. The independent check found
a second error in the gate's table: it takes the window's position as an offset from the lens axis. My geometry
reproduces the design's own "round field up to Ø106 on the Ø40 bed (the cover-slide holder limits it)": mine gives
Ø106.3 with the beam counted to twice its radius, which is one more check on it.

**What the reflection does to the lid: the worst case, a mirror-like deck** (*simulated*,
[`checks/burnthrough.py`](checks/burnthrough.py) and the two `_long` runs; second and third checks below). On the deck
the beam is Ø1.04 mm at 94 kW/cm² peak. Ten millimeters of aluminum takes that without melting while the face stays
clean (the gate's own screening, and mine: a 370 K rise at absorptance 0.2, the high end for clean aluminum), so a
smooth deck stays a mirror and returns about 90 % (absorptance 0.1, the low end; each figure is the safe-side one
for its use). On the lid, 216 mm above the deck, that is up to 360 W in a Ø5.3 mm spot. The tables below were run
for Ø5.0 mm, from the stale lid height; at Ø5.3 mm the times are 3 to 35 % longer (so the tables' times are 3 to
26 % short) and the same cases hold
([`checks/out/lid_cad_height.md`](checks/out/lid_cad_height.md)). The runs use 1.52 and 1.90 mm for 16 and 14
gauge; stainless sheet of those gauges is 1.59 and 1.98 mm, which is again slightly on the safe side.

| Lid sheet | Bright steel (absorptance 0.35) | 0.45 | Hot or lightly oxidized (0.60) | Sooted (0.80) |
|---|---:|---:|---:|---:|
| 16 ga, 1.52 mm, 360 W | not through in 300 s (the inner face starts to melt after 13 to 21 s; the back ends within 80 K of melting) | 24 s | 6.3 s | 2.7 s |
| 14 ga, 1.90 mm, 360 W | not through in 300 s (the inner face starts to melt after 36 to 70 s) | back starts to melt at 190 s | 19 s | 6.0 s |
| 16 ga at the recipe's 250 W (225 W reflected) | holds | holds | back starts to melt at 80 s (stays just under melting with the hot face's emissivity at 0.6) | 13 s |
| 14 ga at 250 W | holds | holds | holds | 73 s (holds, at the edge, with the emissivity at 0.8) |

How to read these cells (added after the independent model below was in):

- "Holds" means not melted through in the 300 s each run lasted. A face can be molten and still hold.
- The melt is left in place. If each bit of melt is taken away the moment it forms (blown, spattered or dripped
  clear), the independent model's times are a third to a half as long, and four cells that hold go through: 14
  gauge at 360 W and 0.45 in 49 to 99 s, 16 gauge at 360 W and 0.35 in 68 to 267 s, 14 gauge at the recipe's 250 W
  (225 W on the lid) and 0.80 in 30 to 62 s, and 16 gauge at 250 W and 0.60 in 61 to 139 s (in three of its four
  runs; at the CAD's spot and 1.59 mm the crater stalls two-thirds of the way through).
  A pool a few millimeters wide under a sheet should be held by surface tension, so the table is probably nearer
  the truth than that lower bound, but a heat-flow model can't rule spatter out.
- These cells are from my first model, which fixes the hot face's emissivity at 0.5 whatever the absorptance. I had
  not said so, and it decides the two marginal 250 W cells, as marked.
- The times at which the inner face starts to melt (0.35 column) are the independent model's. My own output gave 24 s
  and 2.5 minutes, which is when the first cell is fully liquid: late for "starts to melt".

**How mirror-like is the deck? Nobody has said, and it decides the answer** (added Dec 29; *measured on the files* and
*simulated*, [`checks/lid_lobe.py`](checks/lid_lobe.py), [`checks/out/lid_lobe.md`](checks/out/lid_lobe.md)). MK-01 is
"faced 1/2 in. plate" with the general finish "Ra 3.2 as machined" (`fab/README.md` lines 886 and 1271). A faced
surface is not a mirror at 1070 nm: its feed marks throw the reflection into a streak. The design already knows this
for the build plates: issue 451 has them glass-bead blasted "so it scatters the beam instead of returning it to the
fiber", to an RMS slope of 0.2 or more (`fab/parts.py`, `SUB_BLAST_TOL`). The deck has no such note. With the
reflection spread into a lobe (the angle is the lobe's 1/e² half-width; 14 gauge lid, 360 W):

| Deck's reflection | Spot on the lid | Absorptance 0.45 | 0.60 | 0.80 (sooted) |
|---|---|---|---|---|
| mirror | Ø5 mm | the back starts to melt after 1 to 3 min, not through in 5 (the inner face has a pool after 9 to 14 s) | 19-36 s | 6-9 s |
| streak ±1° (a wiper-insert finish, by the estimate below) | 5 × 9 mm | holds, at the melting point | about 1 min | 12 s |
| streak ±2° | 5 × 15 mm | holds | starts to melt at 4 min | 32 s |
| streak ±4° | 5 × 29 mm | holds | holds | holds (within 50 K) |
| round ±2° | Ø15 mm | holds | holds | holds, just under melting |
| round ±4° or wider | Ø29 mm or more | holds | holds | holds, 300 K or more to spare |
| bead-blasted to the build plates' spec (slope 0.2: about ±23°) | the whole lid | holds | holds | holds: about 0.25 W/cm² |

A 16 gauge lid is worse by one row: it still goes in 36 s at ±2° and 0.60. So the answer to "burn-through time at the
unconfirmed wall thickness" is: **in argon, a lid that stays clean and bright is not through in 5 minutes at either gauge if the melt stays in
place, though its inner face starts to melt within 13 to 70 s; in air, as at S2, even a new lid goes in 20 to 29 s
at 14 gauge and 8 to 10 s at 16 gauge at the 400 W step (half to two-thirds of that if the melt is removed), and
holds at the 200 W step; under a deck that reflects like a mirror, an oxidized or
sooted lid goes in 6 to 36 s at 14 gauge and 3 to 10 s at 16 gauge by three models (3 to 13 s and 2 to 5 s if the
melt is blown or drips clear as it forms); and a deck blasted like the build plates takes the lid out of the question
at any gauge.** Where the faced deck sits between
those is not knowable from the files. Two things decide whether the lid stays clean:

- **Condensate.** The dust analysis lists the box's walls, the window ring and the cover slide as places where it
  collects (P-08b §3 row 7); the lid's underside lies between them.
- **Air.** A lid that is heated in air oxidizes, and then absorbs more. The two published tests that lasted longer
  than half a minute, both in air, fit an absorptance of 0.6 to 0.8 (below). Inside a purged box the lid's inner
  face stays bright longer. At S2 the box is in air: read the 0.60 column there, or the run below.

**The lid in air, with an absorptance that rises as it heats** (added in the seventh pass; *simulated,*
[`checks/lid_rising_absorptance.py`](checks/lid_rising_absorptance.py),
[`checks/out/lid_rising_absorptance.md`](checks/out/lid_rising_absorptance.md); checked independently,
[`rising-check.md`](rising-check.md)). All three models above hold the absorptance constant through a run, and all
three reports name that as what they could not settle. So I took the independent model and let the absorptance,
and the emissivity with it, follow the face's temperature along the one published curve found for 304 in air at
1.07 µm: about 0.30 up to 650 °C, 0.508 at 1,000 °C and 0.653 in the liquid (Hipp, Mahrle and Beyer 2019,
Materials 12, 2802, DOI 10.3390/ma12172802). This is the S2 case: a new, clean lid, a mirror-like deck, a parked
beam, the box in air. The ranges take in my run and the check's.

| The laser's step (power on the lid) | 16 gauge, 1.52 to 1.59 mm | 14 gauge, 1.90 to 1.98 mm |
|---|---|---|
| 400 W (360 W) | through in 8 to 10 s; 5 to 6 s if the melt is removed as it forms | through in 20 to 29 s; 11 to 14 s if the melt is removed |
| the recipe's 250 W (225 W) | **at the margin.** The back face is partly molten from 80 to 240 s on and within 50 K of fully molten at 5 min; whether it goes through turns on small changes (one of my cases did, at 216 s; the check's same case held, 13 K short, and went through at 228 s when the cold sheet was made to radiate half as much). Through in 51 to 76 s if the melt is removed (my run only) | holds for the 5 min of a run, the back face 125 to 190 K under melting and the inner face molten; holds with the melt removed too (a crater a sixth to a quarter of the way through; my run only) |
| 200 W (180 W) | holds for 5 min, the back face 150 to 220 K under melting; at 1.52 mm the inner face starts to melt after about 140 s | holds, with 390 to 440 K to spare |
| 100 W (90 W) | nothing melts | nothing melts |

What it shows. In air a clean new lid is no protection at the 400 W step, and the rise in absorptance is what
takes it through: held at 0.35, the same 14 gauge sheet is not through in two minutes (the check's run). The
starting value hardly matters there (0.30, 0.35 and 0.40 give the same times within 10 %). At the 200 W step and
below, the lid holds for minutes at either gauge. At the recipe's 250 W a 16 gauge lid is at the margin. A sooted
face is not in this curve: where the reflection lands on the gasket first, read the 0.80 column of the tables above
for the steel behind it.

The independent check. A helper wrote its own model before opening my script or my results, then read the script
line by line, and read the paper, which I had only at second hand.

- It found no error in the script. Its own code gives my numbers to three figures when it uses my property table
  and mesh. With its own 304 properties the 400 W times are 5 to 11 % longer (mine are on the short side, which is
  the safe one) and the cases that hold are 15 to 24 K cooler.
- It corrected three things in my first wording, all taken in above: the 250 W case at 1.52 mm is a margin and
  not a time; 1.59 mm is at the margin too; and at 200 W the 1.52 mm sheet's back face is 160 to 200 K under
  melting, where I had written "200 K or more".
- The paper says what I had taken from it. In air: "Above around 650 °C the energy coupling efficiency in the
  oxidizing environment increases dramatically, reaching a value of ηc = 0.508 at 1000 °C and ηc = 0.653 in the
  liquid phase", and about 0.29 to 0.31 below that (read from its figure 5, so 0.30 is the paper's own case). The
  rise comes from oxidation: "the measured higher coupling efficiency can be directly related to the oxidation
  process".
- **In argon** (under 5 ppm oxygen) the paper's value stays at about 0.28 and falls slightly when hot. So inside a
  well-purged box a clean lid is nearer the 0.35 column of the first table, and in air it is this table. A box
  purged only to the build's 1,000 ppm lies somewhere between; the paper has no data there.

Limits. One study, on polished disks (a brushed or mill-finish sheet should start higher: the paper says smoother
surfaces couple less), each heated for 5 s. A lid held for minutes at 500 to 900 °C grows more oxide than that, so
the slow cases (250 W and below) may be worse than this table. "Holds" means holds for the 300 s of a run, with
the back face still creeping up (4 to 10 K over the next 5 to 10 minutes in the check's runs). The model's sheet
is in effect endless: near an edge of the lid the slow cases run about 30 K hotter. At 250 W half or more of the
absorbed power leaves by radiation and convection, so those verdicts depend on the loss model as much as on the
curve: with the cold sheet's emissivity halved to 0.15 (a bright sheet), the check's 200 W case at 1.52 mm still
holds, 154 K under melting. The check ran 14 of my 60 cases with its own properties and the melt-removed model only
at 400 W. No test at these conditions was found.

**The gasket comes first.** Where the reflection lands on the door gasket (two-thirds of it, from the one strip of
deck a build leaves bare), it meets a poured gasket at about 3 kW/cm², not steel. I did not model that; it
will char at once, which soots the steel behind it and opens a leak in the box's seal. *Suspected:* the gasket's
place is the Saginaw's, as the CAD draws it (the Wiegmann's is not in the repo), and its material, polyurethane,
is from an older Wiegmann catalog page (the current one says only "poured in place").

**Which way the finish pushes it** (*calculated*, a simple model of the feed marks,
[`checks/deck_lay.py`](checks/deck_lay.py), corrected Dec 29). Feed marks throw the reflection into a streak whose
edge is about 1,100 × Ra ÷ pitch degrees if the marks are shaped like a sine wave and about 1,800 if they are
scallops. Put in the table's terms (a streak with the same brightest point on the lid):

| Finish | Streak, in the table's terms | Against the table |
|---|---|---|
| The drawing's ceiling, Ra 3.2 µm, marks 0.2 to 0.5 mm apart | ±5° to ±41° | holds |
| An ordinary fly-cut face, Ra 1.6 µm, marks 0.5 mm apart | ±4° to ±9° | holds, at the edge |
| A good fly-cut face, Ra 0.8 µm | ±2.6° to ±4.5° | a sooted lid goes in about half a minute, or just holds |
| A fine one, Ra 0.4 µm | ±1.6° to ±2.2° | a sooted lid goes in 12 to 32 s |
| A wiper-insert face, Ra 0.4 µm with marks 1 mm apart | ±0.7° to ±1.0° | a sooted lid goes in about 12 s, a hot one in about a minute |
| As-rolled plate (the 3/8 in. route in `fab/README.md` line 1271) | not estimated: mill-finish plate shows a blurred reflection, so it is nearer a mirror than a faced plate is | assume the mirror row |

"Ra 3.2" is a ceiling, not a target, and a careful machinist will beat it. Here the better the finish, the worse the
guard. Real feed marks are neither shape exactly, so this gives the direction and not the number; the card test in
the fix below gives the number.

**What it takes to get there, so the risk is not overstated** (rewritten Dec 29: the cold re-read showed my first
version overstated it). The lid tables are for a spot that stands on the bare deck for seconds to minutes.

- **In a build, one scanner fault does not do that.** A mirror that stops following, or one lost data pair to the
  head (F6; both unseen), leaves the other axis running. The beam then draws a line, or a spot that stands "for as
  long as that vector lasts, tens of milliseconds, again and again" (PR 653, `review/system/3-beam-stopped.md`)
  and, by my reading, creeps one hatch spacing each time. The table's streak rows cover that: at the recipe's
  250 W a 5 × 15 mm streak holds at every absorptance.
- **A beam that is on when it should be off** (the gate line shorted high, or the laser out of modulation mode: fault
  rows 12 and 27) stands between layers at the list's park point. That is the bed's center (PR 556
  `ftctl/hw/xy2.py`: "each list ends at the park point"), not the bare deck. The harm is a burned part or plate,
  and the powder hopper (MK-28, 0.79 mm stainless, open at the top), because "the recoater crosses it on every
  layer" (PR 653, the same file). Between lists the set point is at 0 V, where the laser holds its 10 % minimum
  (io-list L-05): about 40 W, not the recipe's power.
- **By command,** a standing beam on the bare deck needs the host's field limit, the firmware's field limit and the
  speed floor all to fail.
- So in a build a hole in the lid takes two faults at once (the beam on when it should be off, and pointed off the
  bed), a near-mirror deck, and a lid that is no longer clean.
- **At S2 it takes one,** as the README describes S2: the beam is parked on purpose, in steps up to 400 W, on a
  dump lens with a 5.4 mm clear aperture, with the window and cover slide out (`fast-track/README.md` lines
  743-761). The holder stays in for that layout, so the direct beam still cannot reach the floor or a wall. What
  stands on the deck at S2 is not drawn (the Dec 18 review, line 1266: "stand and holder not drawn"), so how much
  bare deck a moved beam can find then is not known. A galvo driver that fails during a step moves a parked beam
  to another parked position, and nothing reads the position bits (F6). `ftctl`'s S2 field is still Ø62.1 mm around a Ø50.8 mm
  target, which the README itself says "still has to be redone". The lid is new then, but the box is in air. The
  Dec 18 review (§6) found that S2 "is written two ways that contradict, and neither can run as written": a parked
  beam, or a beam circling in gates of 50 ms or less. Whoever settles that should have this case in front of them.
- A gate held on continuously is cut by the board's dwell permit in 0.1 to 0.6 s, if the board works.

So with the Wiegmann's probable 14 gauge, a hole in the lid is unlikely: two faults in a build, or one fault in the
few minutes of S2's power steps, together with a near-mirror deck. That is why, for builds, the deck is a
should-fix and not a must-fix. S2 is different: one fault is enough there, which by the request's rule makes the
deck's finish or cover a must-fix, with S2's first power step as its deadline and not Jan 4 (the second re-read
checked my first rating against my own text on this, and the text was right). It is also the case the Class 1 claim has to cover (a guard
must hold a foreseeable fault for as long as nobody intervenes), the documents answer it with a strip that isn't
there, and closing it costs a line on a drawing.

For the direct beam on bare stainless (the case the gate described). It applies to the floor in front of the deck
with the holder out, and to thin stainless parts inside the box. The independent check found four of those within
the direct beam's reach as drawn: the hopper (MK-28, 0.79 mm) at its left park, the stage shield (MK-12, 0.91 mm)
beyond 0.37 rad, the end of the deflector pin in the nozzle's top, and the argon feed tube (0.89 mm wall) when the
holder is out, or with it in if the lens's pivot is under about 320 mm, which is inside the repo's 296 to 439 mm
range (the independent check's figure; my own ray through the holder's lip agrees: it reaches y −61.6 at the
tube's top, and the tube runs from y −64.5 to −60).
That is damage inside the box, not light out of it, and it needs the field limits to fail first; passed to the
mechanical audit.

| Sheet | Melt blown clear (lower bound) | Melt stays, absorptance 0.60 | 0.45 | 0.35 | 0.30 |
|---|---:|---:|---:|---:|---:|
| 16 ga, 1.52 mm | 0.05-0.09 s | 0.9 s | | 10 s | |
| 14 ga, 1.90 mm | 0.07-0.12 s | 2.6 s | 10 s | 62 s to start, 154 s through | holds for 300 s |
| 3.0 mm | 0.11-0.19 s | 55 s | holds | holds | |

**The wall itself.** *Data sheet:* Hubbell's current catalog, spec sheet and product page for the SSN4161208 give no
gauge ("Bodies and doors fabricated from 304 or 316L stainless steel"). I then read the maker's drawing and
AutomationDirect's cut sheet for this part number myself: neither gives a gauge either (the cut sheet says "304
stainless steel, No. 3 intermediate polished finish"). An older Wiegmann catalog page says 14 gauge for the whole SSN4
series, and so does one distributor's listing (seen in a search result only). *Calculated*
([`checks/box_weight.py`](checks/box_weight.py)): the catalog weight, 24 lb, fits 14 gauge (23-25 lb with hardware)
and not 16 gauge (19-20 lb). So it is probably 14 gauge, about 1.9-2.0 mm, the same as the Saginaw. A micrometer on
the door's edge when it arrives settles it.

**What stops a parked beam today.** *Measured on the files:*

- Two software field limits (the supervisor's FIELD_LIMIT and the firmware's FW-7 box) keep a commanded beam on the
  bed. Neither has run on hardware.
- The board's dwell permit ends a gate held high for more than about 100 ms (430 ms with JP2). The spec says it "is
  not a safety function for people", and it does not see a beam that is parked while the gate pulses.
- The firmware stops on the head's PowerOK and TempOK bits. The position-acknowledge bits are left out of the mask
  ("with PosAck in the mask a build would end at its first long jump"), so a mirror that stops following its command
  is not seen.
- Nothing in the safety chain watches the lid, the walls or the floor. The four thermostats are on the beam tube and
  the window ring; the extra thermocouples and the layer camera are deferred.

**Second and third confirmations of the burn-through numbers.**
- *An independent model* ([`lid-independent.md`](lid-independent.md), scripts in
  [`checks/lid_independent/`](checks/lid_independent/); added in the sixth pass). Both models below are mine, so a
  helper that had not seen my scripts or tables wrote its own (an enthalpy model in rings, with a stiff
  integrator), checked it against two exact solutions (within 0.1 % at steady state and from 2 s on; 0.2 % at
  0.5 s and 1.5 % on the back face at 0.1 s) and on three meshes, and wrote its tables
  before opening mine. I re-ran those checks and three of its cases; they reproduce. With the melt left in place:
  - it gives the same verdict as my first model in 15 of 16 cells and as my second in all 22;
  - its burn-through times are 1.06 to 1.43 times my first model's (mine are the shorter) and 0.76 to 0.97 of my
    second model's;
  - the one cell that differs is 14 gauge at 225 W on the lid (the recipe's 250 W) and 0.80: 73 s in my first model, "holds, with the back face at
    the solidus" in its. The cause is an input, not the method: my first model fixes the hot face's emissivity at
    0.5, and my second and the helper's set it equal to the absorptance. With 0.5 in the helper's model that cell
    goes at 95 s and all sixteen verdicts match, with the other times within 5 to 13 %. A sooted face that absorbs 0.80 also
    radiates strongly, so "holds, at the edge" is the better answer for that cell; it is not a safe one;
  - at the CAD's spot (Ø5.29 mm) and the gauges' true thicknesses (1.59 and 1.98 mm), an oxidized or sooted lid at
    360 W goes in 9 to 36 s at 14 gauge and 4 to 10 s at 16 gauge.

  It also ran the lower bound, the melt removed as it forms (the reading notes under the first table), and its
  fit to the twelve published tests needs absorptances from 0.27 to 0.78, rising with the sheet's thickness and
  the length of the exposure: the same pattern as mine. What it could not settle is what I could not: how the
  absorptance changes as the face heats, oxidizes and melts, which decides everything here.
- *A second model* ([`checks/lid_lobe.py`](checks/lid_lobe.py)): a thin plate in x and y (temperature uniform through
  the sheet, with the drop to the back face added from the local flux) instead of rings in r and z. For the mirror
  case on the lid it gives 31 s where the first model gives 19 s (14 ga, 0.60), 8.5 s against 6.0 s (0.80), 27 s against
  24 s and 7.4 s against 6.3 s (16 ga, 0.45 and 0.60), and the same "holds" at 0.35 on 14 ga. The two disagree by up to
  a factor of 1.6 near the threshold, and at the margin they disagree on whether a case holds: 14 gauge at 225 W
  on the lid and 0.80 goes through at 73 s in the first model, while the second has the sheet's middle molten at 32 s and the
  back still solid at 300 s; 16 gauge at 360 W and 0.35 holds in the first and has its middle molten at 69 s in the
  second. Away from the margin they agree. Part of their disagreement is the emissivity (0.5 in the first, equal
  to the absorptance in the second), not the kind of model: the independent model showed that.
- *Analytic* ([`checks/plate_steady.py`](checks/plate_steady.py)): the steady state of a thin plate under a point
  source puts the absorptance at which a 0.5 mm hole opens under the direct beam at 0.23 (16 ga), 0.27 (14 ga) and
  0.41 (3 mm), with a range of about ±0.07 from the inputs. The time-stepping model's thresholds are about 0.3 for
  14 ga and 0.5 for 3 mm. The two agree that 14 gauge sits on the threshold for bright steel and well past it for
  oxidized or sooted steel.
- *Published* ([`checks/validate_burnthrough.py`](checks/validate_burnthrough.py),
  [`checks/out/validate_burnthrough.md`](checks/out/validate_burnthrough.md)): Braunreuther's burn-through tests on
  1-3 mm steel sheet at 1070 nm (TU Munich, 2014; 1-8 kW on 17-35 mm beams). With low-carbon steel's properties the
  same model matches six of the twelve published times with absorptances of 0.35 to 0.67. For four short tests
  (2.9 to 13 s, mostly 1 mm sheet) it burns through sooner than the test even at 0.35, the lowest value tried, by a
  factor of up to 1.6: the safe side. The two longest tests (1 kW; 37 and 72 s) fit only between 0.6 and 0.8; at
  0.35 the model says "holds" for both, where the sheets burned through. So for a sheet heated in air for half a
  minute or more, read the 0.60 and 0.80 columns, not 0.35. That supports the model's heat flow and puts a value
  on the absorptance. It does not test the model at FT-1's irradiance: no published test at 100-400 W on a 1-10 mm
  beam, and none on stainless, was found.
- The first version of my model was wrong (it had no material removal and never burned through); the script's
  docstring records it.

**Smallest fix.**
1. **Give the deck's exposed top face the build plates' finish:** glass-bead blast to issue 451's spec
   (`SUB_BLAST_TOL`: evenly matte, no facing marks left, RMS slope 0.2 or more), with the seal lands and the seats
   of the bed blocks, the stage and the shield's foot masked, and the deck's 0.1 mm flatness checked after the
   blast (the build plates' note measures theirs after blasting too). Say so on MK-01's drawing before it is
   machined on Jan 4-6. This applies to
   either plate route (the faced 1/2 in. plate or the as-rolled 3/8 in. one, which is the shinier of the two). A
   diffuse return spreads the 360 W over the whole lid (about 0.25 W/cm² on the lid), which steel and a gasket
   ignore. If the deck is already made, a blasted aluminum sheet 3 mm or thicker, screwed down flat, does the same;
   a thin loose sheet would melt through. A matte face also holds powder more than a faced one, so the after-build
   wipe (P-07e) has to reach it. The blast cabinet is the same open question as for the build plates (the Dec 18
   review, section 3). Black anodize is not a substitute: it is not a scatterer, and many black dyes pass 1070 nm.
   - **The check,** on the bench before the deck goes into the box: a red laser pointer straight down on the deck
     and a card 200 mm above it. (Use a Class 2 pointer, under 1 mW. Off a shiny deck the beam comes straight
     back up, so read the card from the side and keep faces out of the line above the deck.) A distinct dot, or a streak shorter than about 60 mm, means the deck still needs
     the blast (red light scatters more than 1070 nm does, so the test errs toward passing; the 60 mm is twice the
     length at which the sooted lid just holds). The machine's own guide beam can't do this once the bed is in: the
     field limits keep it off the bare deck.
   - **What the blast does not cover,** *calculated:* a beam that stands at full power long enough to melt the
     face. The rise is 370 K at absorptance 0.2, 550 K at 0.3 and 740 K at 0.4, and 6061 starts to melt about
     560 K above room temperature, so a face that has heated and oxidized may pit, blasted or not. Liquid aluminum
     is smooth again, so the blast is credited only up to melting. Where a pool half a millimeter across sends the
     beam was not looked at; its surface is curved, which should spread the light, but that is a guess. Ten
     millimeters of aluminum contains the pit either way: the deck is still the guard for the direct beam.
2. **Fix the LSO documents:** take the beam-catch strip out of "what stays", or build it; correct the gate's reach
   table (it leaves out the cover-slide holder); say what holds a stalled beam (the deck, 10 mm aluminum) and what
   doesn't (the lid, if the deck is a mirror).
3. **Keep the holder in for every emission step.** The README's S2 layout already does (the dump lens at
   h ≈ 120 mm, under the holder's lip); strike its alternative, "With the holder out, h = 140 works", and make
   "holder fitted" a line of the pre-emission check.
4. Wipe the lid's underside with the rest of the box after each build (P-07e already wipes the box; name the lid).
5. Measure the wall and the door with a micrometer when the box arrives.
6. Before S2's first power step: make S2's scan field a point on the dump lens (the README says the Ø62.1 "still
   has to be redone"), draw what stands on the deck then (the dump's stand is not drawn), and have the deck's
   finish or its cover in place. S2 is where one fault is enough, so this item is a must-fix, due before that step.
   By the rising-absorptance run above, the hole needs the 400 W step, or the recipe's 250 W on a 16 gauge lid;
   at the 200 W step and below the lid holds for minutes, though the gasket still chars where the reflection lands
   on it. That says which steps are the dangerous ones. It is not a reason to leave the deck as it is.

A thermostat on the lid would not help: 100 mm from the spot it responds in minutes, and the hole takes seconds.

### F3. The documents for the LSO describe a different machine

**Place.** `fast-track/day0/lso-numbers.md`, `day0/safety-equipment.md`, `day0/README.md`,
`pareto/safety/day0/requests.md` (499a3a4). The full check, 116 claims with the evidence for each, is in
[`claims-lso.md`](claims-lso.md): 68 supported, 23 contradicted, 13 inconsistent between documents, 6 not in the
design, 6 that files can't settle. A helper did it without seeing my findings; I re-read the evidence for the items
below.

| # | What the LSO is told | What the design says | Checked by me |
|---|---|---|---|
| 1 | Stop within 20 ms, 8 J | up to 515 ms, 206 J (F1) | yes |
| 2 | "The only windows are the laser's entry window and the camera port's window, behind its baffle (SAF-WIN-CAM)", an OD 7+ panel | Three more ports are drawn: a camera port on the door and two light ports on the left and front walls, each a Ø25.4 uncoated fused-silica window with a Thorlabs FESH1000 short-pass filter. No baffle is drawn and no OD 7+ panel is in any parts list. In the $35,000 build the port blocks and windows are deferred, and nothing yet closes their bores (PR 505's README, item 14) | yes |
| 3 | "We estimate the guard function at PL d" | PL c for the lid, tube and E-stop, PL b for the key; the required level may be e (PR 500) | yes |
| 4 | Hazard distances: 162 m direct, 10.6 km collimated | √2 short, as the safety gate's own README says: 229 m and 15.0 km at 400 W | arithmetic checked |
| 5 | The beam-catch strip "stays" | not in the build (F2) | yes |
| 6 | One tongue switch on the lid and one on the beam tube | PR 506 wires three: one on the lid and one on each half-shell | yes |
| 7 | The key switch and station make the chain | the key bought has 1 NO + 1 NC where the I/O list uses three contacts; the station has no LASER START | yes (PR 500, PR 505) |
| 8 | "the list stops in hardware" through a /STOP relay | firmware only on the board being ordered (F6) | yes |
| 9 | `requests.md`: a 300 W YLR-300-AC, 120 V | the laser bought is the 400 W YLR-400-SM-EOS on 200-240 V; every number in that document is for the wrong unit | yes |
| 10 | A burn test with the beam "parked on the strip for the test time ... watched on the camera" | the board ends any gate after 100 ms (430 ms with JP2), the supervisor refuses marks slower than 100 mm/s, P-06d says "Never park the beam", and the camera is deferred | not re-read |
| 11 | "S2's scan field is the dump's mouth (Ø62.1 mm)" | that was the EKSMA dump; the Kentek bought has a 50.8 mm target, and `ftctl/config.py` still says 62.1 on PR 510 and PR 562 | not re-read; passed to the controls audit |

Also inconsistent between the documents: the respirator type, the argon supply (one cylinder, two on a manifold, or
a dewar), the horn and strobe for the room alarm (asked for in `requests.md`, in no parts list), and the 12 µs gate
time (20 µs everywhere else).

**Underneath every number on the sheet:** the collimated beam's diameter is assumed to be 5 mm. The design's README
says it is to be read off the collimator when the laser arrives, and IPG's other standard size is 7.5 mm.

**Smallest fix.** Rebuild the LSO sheet from the machine as it will be built: 400 W, the measured stop time, the
ports as drawn (or their metal blanks), the real switch count and the performance level PR 500 computed. Retire
`requests.md` or mark it superseded. **Who:** the next run on the LSO packet. **When:** before anything is sent.

### F4. Room oxygen

**Place.** PR 506 `wiring/GAS.md` lines 17 and 26-29, `wiring/out/tables.md` line 317, `day0/cb154-facility.md`
line 25 (2837a3a); PR 505 `procedures/questions-ehs-lso.md` rows EHS-O6 and EHS-O8, `06a-operating-sop.md` line 50
(59cf1d8); `control/io-list.csv` rows G-07 and G-08; `bom-full/lines/gas-water.csv` line 69 (499a3a4). Here, as
in the room sheet, "the enclosure" is the containment enclosure built inside the powder room, where the machine
stands (about 37 m³, from the sheet's air figures), not the Class 1 box; the comment on the issue calls it "the room".

1. **No exhaust duct is drawn, so an ordinary build is the case to size for, not only an accident.** *Measured on
   the files:* the SOP's argon row says the box exhausts "to the building exhaust"; the bill of materials draws the
   exhaust's oxygen transmitter at the bench "facing the HEPA's discharge", not in a duct; the execution plan still lists the exhaust connection as an
   approval to get, and the dust analysis itself says "no duct to the building exhaust drawn". *Calculated*
   ([`checks/room_o2.py`](checks/room_o2.py), with no fresh air in the 37 m³ enclosure): the design's own simulation
   of the first-coupon build on the Ø40 bed uses 3.3 m³ of argon over 5.7 hours
   (`video/every-step/ch7/sim-15mm-d40.json`, `argon_used_L`), which ends at about 19 % (19.1 % if those are room
   liters, 18.8 % if they are standard liters): under the alarm point, by a little. At the Ø40's full 27 L/min
   without a break the alarm point comes at 95 minutes. The T3 bed's 86 L/min reaches 19.5 % in 30 minutes. The
   question put to EHS (EHS-O6) is about a whole cylinder released by accident.
2. **Is the enclosure's 337-391 CFM fresh air?** *Measured:* the room sheet says a dehumidifier "supplies 337-391 CFM
   through a MERV 13 filter". If that is outside or building air, the ordinary builds and the hose-off case are
   covered (42 CFM holds 19.5 % against a T3 build, about 175 CFM against the hose-off case below). A broken
   high-pressure side is not covered even then, and a failed regulator only by a thin margin, if at all: holding
   19.5 % against its full 950 std L/min takes 550 CFM. With 337-391 CFM of fresh air, a release held at that flow
   takes the enclosure under 19.5 % after about 4 minutes and to 18.8 to 19.1 % by the time the cylinder is empty;
   if the flow falls with the cylinder's pressure, as it should through a fixed seat, the dip bottoms at 19.6 to
   19.7 %, and with two cylinders behind the seat at 19.4 to 19.5 % (*calculated,*
   [`checks/failed_regulator_fresh_air.py`](checks/failed_regulator_fresh_air.py); I first wrote "every case",
   then a steady-state figure the cylinder does not last long enough to reach, which the third re-read caught).
   If it recirculates, none is. No document for
   EHS says which, and it is the first thing to find out. *Suspected:* a plug-in 120 V dehumidifier
   (`day0/cb154-facility.md` line 25) normally returns the room's own air, so unless this one is ducted to outside
   air, assume none. **The rating hangs on it:** with fresh air this finding is a
   should-fix (wrong figures and cheap hardening). Two things are must-fix before the first argon whatever the answer: knowing the answer, and deciding where the
   cylinder and its line relief stand, because for a broken high-pressure side (and, within the margin above, a
   failed regulator) the only protection is the alarm and a clear way out, fresh air or not. With recirculated air, the room monitor is the only
   thing between
   an ordinary T3 build and a room under 19.5 %, and items 3, 5 and 8 are then gaps in that one layer: must-fix
   before the first argon.
3. **The orifice is drawn after the hose.** *Measured:* GAS.md's text says the flow cap goes "right after the
   regulator"; its line order is regulator, line relief, hose, inlet adapter, orifice. A hose that comes off is then
   upstream of the orifice and of the valves the room monitor closes. *Calculated:* at about 300 std L/min through
   an open 1/4 in. line (my estimate), the enclosure reaches 19.5 % in 7 minutes with no fresh air, and one cylinder
   leaves it near 15 %. **A regulator whose seat fails open** is the same kind of release and a faster one (added
   after the second re-read): it vents at the 40 psig line relief, which is also upstream of every valve.
   *Measured:* GAS.md's own model figure is "about 950 std L/min" (lines 85-87), and it leaves the relief's make,
   its flow and where its outlet points open. *Calculated* ([`checks/out/room_o2.md`](checks/out/room_o2.md)):
   19.5 % in 2.3 minutes in the closed enclosure and the cylinder empty in 10, if the flow is held; 2.6 minutes, with
   the cylinder two-thirds gone at 10, if it falls with the cylinder's pressure. My own arithmetic with the valve
   makers' formula for choked gas flow (from memory of Swagelok's sizing bulletin) gives 950 std L/min for
   Cv 0.042 at 2,015 psia, so the figure stands; the regulator's Cv itself I did not find at first hand, and at
   half or twice that Cv the time is about 5 minutes or 1. With two cylinders on the line (the parts list's G2b
   header, which "can feed both cylinders together", or PR 517's changeover, which switches sides by itself), a
   failed regulator has both behind it (11.4 % in the closed enclosure, my figure for two). Behind the changeover
   the line regulator sees the changeover's outlet pressure and not 2,000 psig, so the 950 std L/min does not
   carry over to that layout.
   The valve proposed for the hose does not close this one; only where the relief's outlet goes, or where the
   cylinder stands, answers it.
4. **Altitude.** *Calculated:* at Provo (85.7 kPa) a standard liter fills 1.18 L, so every release is 18 % bigger
   than the documents' figures (one cylinder into the enclosure: 15.4 %, where EHS is told "about 17 %"). And 19.5 %
   at Provo is the oxygen pressure of 16.5 % at sea level: the alarm point is the legal one, but the margin to
   symptoms is thinner than at sea level. One cylinder in the closed enclosure, 15.4 %, is the oxygen pressure of
   13.0 % at sea level; two cylinders, 11.4 %, is 9.6 %. *Published:* the well-mixed and full-release formulas I used are the ones
   Jefferson Lab and SLAC publish; their trigger for a written risk assessment is a full-release result under 18 %.
5. **The room monitor's relay.** PR 506's wiring table says "set the OX-6's relay fail-safe (energized while OK) so a
   dead monitor also drops K4 (check the OX-6 manual's relay setting)". *Data sheet, read at first hand in the
   fourth pass* (Macurco OX-6 user manual, rev. 02.13.2015): the alarm relay is a two-terminal dry contact,
   "selectable N.O. (default) or N.C.", which "will activate if the gas concentration drops below alarm set point"
   and in any trouble condition ("In this error mode, the Alarm relay will be activated"). The manual never says
   what the contact does when the monitor loses power. Its current figures ("75 mA in alarm (two relays), 50 mA (fan
   relay only) and 23 mA stand by") show relays that draw current while they are on, so they are not the latching
   kind, and a contact set to N.C. by a menu most likely opens when the power goes. That is my inference, not the
   maker's statement. So "a dead monitor closes the argon" still can't be claimed from paper: set N.C., pull the
   monitor's plug on the bench, and see K4 drop. A second path exists in software: the manual says 0 mA on the
   4-20 mA loop "is most likely a connection problem", and the io-list treats a lost loop as a fault.
6. Known (EHS-O8): the monitor runs on the cabinet's 24 V, so it is dark whenever the cabinet is locked out. *Data
   sheet,* new: the manual says "Connect the OX-6 to Class 2 power supply only" and suggests "a separate
   transformer". The cabinet's control supply is 24 V at 10 A (PR 506 `control/diagrams/draw.py` line 177), which is
   over a Class 2 source's 100 VA. A small plug-in Class 2 supply on a wall outlet answers both points. It also
   makes item 5's bench test matter more, because the monitor can then lose power while the argon valves have it.
7. **After any loss of power the monitor is blind for a minute.** *Data sheet:* "The unit will execute the test
   cycle any time power is dropped and reapplied", and it takes "its first sample of the air" at the end of that
   one-minute cycle.
8. **Who hears the alarm.** *Data sheet:* the monitor's own buzzer is "85 dBA at 10cm", which is about 65 dBA at
   1 m. *Measured on the files:* it is the only sound. The stack light is the no-buzzer model (PR 506
   `wiring/cores.py` line 162), the alarm relay is used up by K4, and nothing shows the alarm outside the enclosure's
   door, where the next person to walk in would need it. The procedure's first step on this alarm is "Leave the
   room" (P-06a §9.2). The monitor's second relay (5 A, changeover, set point selectable from 18 to 20.5 %) is not
   used and could drive a horn and light at the door. Partly known: PR 505's attendance draft lists "An alarm that
   reaches a person outside the room" as "not designed (*gap*)" (P-07i line 68), and question EHS-O1 asks where the
   sensor should sit. What is new is the maker's figure for the buzzer, that the stack light has none, and that a
   relay is free to drive a signal at the door. Whether one is wanted is EHS's call.

**Second confirmation.** The published formulas (item 4) bracket my figure for one cylinder: 14.6 % if the argon
displaces air, 16.0 % if nothing leaves the enclosure, 15.4 % well mixed. The assumptions audit's own recompute
(PR 561, R12, read afterwards) used the same altitude factor and got 16.0 % (15.5-16.3) for one cylinder, 26 minutes
for 86 L/min and 11 minutes for 200 L/min, against my 15.4 %, 30 minutes and 7 minutes for 300 L/min. The helper that
checked the EHS documents, without my findings, found the missing duct and the altitude on its own
([`claims-ehs.md`](claims-ehs.md), items 1 and 2). The relay behavior comes from the maker's manual.

**Smallest fix.** Ask Facilities whether the 337-391 CFM is fresh air. Duct the exhaust out of the enclosure, to the building exhaust or
outdoors as Facilities and EHS decide (not into the rest of the room or a corridor), or write a build-time limit
without it. Move the orifice to the regulator's outlet, as the text already says (no cost).
Better, and about $150: a normally closed valve at the cylinder end of the hose, after the line relief (not
between the regulator and its relief), held open by K4. Then the room monitor
shuts off the hose and everything after it, where today it shuts only the two valves on the panel; a hose that comes
off (fault 15) or a panel valve that sticks open (fault 32) no longer empties the cylinder into the enclosure.
Redo the percentages for EHS at Provo's pressure, and put the routine-build case to EHS beside the accident. Bench-test
the relay. Power the monitor from the wall, on a Class 2 plug-in supply (its 4-20 mA loop then needs the two
supplies' commons joined; for the wiring run). Ask EHS whether they want a horn and light at the enclosure's door. From PR 561's R12, still open and worth keeping: calibrate the monitor in Provo's air (if the
cell reads oxygen pressure, a sea-level calibration would read about 17.9 % in fresh air and sit in alarm), and
decide where the cylinder stands. The manual settles how: its "Calibrating the Sensor to Clean Air" takes under three
minutes at the keypad and needs no test gas, so it doesn't wait for the bump-test kit the $35,000 build defers
("The OX-6 runs on its factory calibration until the first test", `budget-35k/README.md`). Do it once the monitor is
mounted and before the cylinder is connected. Calibrating needs no test gas; showing that the monitor alarms on low
oxygen does, once, before the first argon (the arrival list, under the room monitor).

### F5. Pressure relief and the new box

**Place.** PR 506 `wiring/GAS.md`, pallet-relief section (2837a3a); `fast-track/README.md` §3.1 (499a3a4); P-08b §3
and §11 (59cf1d8).

- *Calculated* ([`checks/relief.py`](checks/relief.py)): the pallet's arithmetic is right. 161.3 g on the land's mean
  diameter, Ø33 mm (a Ø32 bore with a 1 mm land), is 18.5 mbar; at 0.62 mm of lift it passes 118 L/min (the document says 114.6); at its 3 mm stop, 570 L/min. A
  blocked box rises at 49-74 mbar/s at 86 L/min, so the relief has to be passive, as the document says.
- *Data sheet, read at first hand in the fourth pass* (the maker's drawing): the Wiegmann's door has a continuous
  hinge along one long side and four screw clamps on the other three, one at each end and two on the opening side,
  with a padlock hasp between those two. The Saginaw's door has two hinges and one latch, and the relief's
  18.5-20 mbar window exists because its front corners lift at 22 mbar (`fast-track/README.md` line 488). That
  backstop is gone.
- *Measured on the files:* the repo's own chamber study already modeled this door. It puts the Wiegmann's door seal
  at "about 345 mbar", "capped at an assumed clamp rating", against about 85 mbar for the Saginaw in the same model
  (`pareto/chamber/README.md` lines 33 and 70-71, 499a3a4). So with the pallet stuck and the exhaust blocked,
  nothing gives until some hundreds of millibar. *Calculated:* 345 mbar is 2.9 kN on the area inside the collar
  (343 × 241 mm; 4.3 kN counted over the whole door, as `relief.py` does) and about half the window's design
  stress; the T3's 86 L/min gets there in 5 to 7 s, and the decay test's 2 L/min (run with the exhaust plugged on
  purpose) in 3 to 5 minutes. The supply behind it is 30 psig (2 bar). Nothing electrical sees it: the box's pressure is on a dial
  gauge that reads to 25 mbar, and the pressure switch in the io-list (G-12) is an option for the gas loop.
- *Data sheet against the files:* the door carries a welded 1/4-20 ground stud, 2 in. in from the hinge side and
  2 in. from one end. GAS.md puts the relief "on the door's top, 50 mm from the back edge and 60 mm from the left"
  and the vent's bulkhead 50 mm from the back edge and 60 mm from the right, both marked as estimates, and the lid
  is hinged at the back. One of the two holes lands on the stud, whichever end goes left. GAS.md says "Check it
  against the CAD before cutting"; the CAD is of the Saginaw.
- *Measured on the files:* the leak-decay test plugs the exhaust on purpose, so that test rests on the pallet alone.
- *Measured on the files:* GAS.md says the pallet's seat "may weep a little" at +16 mbar, 0.5 mbar under the box's
  pressure with a loaded HEPA (16.5 mbar). What weeps is unfiltered box gas with condensate in it, at the lid, by the
  operator. The dust analysis lists the exhaust past the HEPA (its §11 row 6) but not the relief.

**Second confirmation.** My arithmetic against GAS.md's; the door's closures from the maker's drawing and, by a
different route, from the chamber study's model of the same door, which I found only after writing this finding.

**Smallest fix.** When the box arrives, find the pressure at which the clamped lid starts to leak, in steps up to
60 mbar and no further (a water tube on a stick reads it: 10 mm of water is 1 mbar; the panel's gauge stops at 25).
How to do that so that a wrongly set valve cannot over-pressurize the box is check 6 under
[When the box arrives](#when-the-box-arrives): feed it from a small air pump, not from the cylinder.
If the lid is still tight at 60 mbar, it is no backstop, and the box needs a second relief of a different kind from
the pallet. Two candidates, each with a catch. A spring check valve of 1/2 in. bore that cracks at 1/3 to
1/2 psi (23 to 34 mbar): it has a soft seat like the pallet's, and GAS.md's own reason for making the pallet is
that catalog valves don't publish a flow at so low a pressure, so get the maker's flow at 60 mbar before buying.
Or an oil-filled seal leg, which has no seat to stick (not water: it would feed moisture to the box and the
powder). But the box goes under room pressure when it cools, by about 100 mbar if it is sealed (*calculated:*
857 mbar × 40 K ÷ 333 K), and that would draw the oil into a box with a hot plate, powder and the window. A leg
needs a trap on the box side that holds its whole oil charge, and an oil of low vapor pressure. (I first made the
leg my first choice without that warning; the second re-read caught it.)
Re-set the
relief's window from what was measured; a higher set point also stops the weep. Lift the pallet by hand before
every decay test, to see that it is free (with the key out of the chain's key switch and in your pocket, not merely
"not emitting", and your face to one side of the cap; never during emission). Lay out the relief's hole on the real door, clear of the ground stud and the clamps. Add the
relief to P-08b's list of places where condensate can leave the box. Bring back the box-pressure transmitter (PR 517's
G6b, deferred) and have the supervisor close the argon valves on over-pressure, so that something besides the pallet
answers a blocked exhaust. Two things for the procedures and the EHS packet, found on a second reading of PR 505's
drafts: (1) P-07e and P-07a open the box with "undo the two latches" (P-07a: "the two quarter-turn latches"),
and the SOP and the alignment draft close it with "latch it"; those are the Saginaw's. With four screw clamps on a
lid that no longer vents itself, add "the box's gauge reads zero" before the clamps are undone. The
gauge (a Magnehelic 2010, 0 to 25 mbar, PR 506) reads only upward, so it also shows zero on a box under vacuum,
which a sealed box is after it cools (about 100 mbar under, above; after a power cut every valve is closed, fault
row 23): if the lid resists, do not pry it. Once power is back, bring the box to room pressure with argon (the
dwell flow refills it in about a minute; whether `ftctl` can open the dwell valve outside a build is not checked)
and only then vent with air as usual; letting the vent do it would pull
about 2.8 L of air onto the condensate within seconds. If argon can't be used (the cylinder is empty, or closed for a
lockout), open the vent only once the plate is under 60 °C, and keep hands off the lid while it equalizes. If the
room's oxygen is low, leave the room (P-06a §9.2): the sealed box can wait (corrections 22 to 24). (2) The dust
analysis's scenario 2 (a deflagration in the box) describes a box "built for argon at +5 to +10 mbar behind a relief
below +20 mbar" whose "door or window could fail toward the operator". That was written for the Saginaw. A clamped
door holds more before it lets go, so the scenario's consequence should be read again for the Wiegmann; that is
EHS's to judge, and nothing here changes how likely it is.

### F6. A stuck mirror is seen by nothing, and the fast stop is firmware

**Place.** PR 556 `control/xy2-100/README.md` lines 368-369 and 534-535 (6b4855a); PR 506 `wiring/README.md` line 290
(2837a3a); `control/scan-controller/design/spec.md` §3a and its IN3 row (499a3a4; unchanged on PR 653, 43c39a4).

- **The head's side.** The firmware reads the head's status every frame but masks only PowerOK and TempOK. With the
  position-acknowledge bits left out, a mirror that sticks or lags while its driver stays powered lets the list run
  on. With one axis stuck the beam draws a line where a pattern should be; a beam that was parked (S2) stays
  parked, somewhere else. The dwell permit doesn't see it either, because the gate keeps pulsing. The system
  review on PR 653 has the same fact (its B2: "no program reads PosAck"; a whole list ran in its simulation with the
  bit low) and adds a second cause with the same result: one lost data pair to the head makes every vector along the
  dead axis a standing spot for that vector's tens of milliseconds, with the clock and status still good (its B3,
  "seen by nothing").
- **Nobody can see it happen.** In the $35,000 build the layer camera and the extra thermocouples are deferred, and
  the box has no viewing window.
- **The guard's side.** With the RTC card, relay K3 pulled /STOP in hardware. With the Pico board, SAFETY_OK is opto
  input IN3, "firmware only". Between a guard opening and the laser's own shutdown (F1), only code shortens the
  exposure. PR 653's review looked at this and decided against a hardware path ("it would save 2 ms on a path nobody
  may count on, and it adds parts"). I would let F1's measurement decide: if the laser itself stops in tens of
  milliseconds, the firmware path adds nothing that matters and PR 653 is right. If the laser takes most of its
  500 ms, the gate is the only fast stop there is, and a relay contact in the gate lead, outside the board, is then
  worth its part.

Where the beam goes decides the harm: on the part or plate it is a ruined build; a parked beam knocked onto the bare
deck at S2 is F2.

**Second confirmation.** The mask was read in PR 556's firmware notes by me and found independently in PR 653's
review, which also ran it (`checks/posack_ignored.py` there).

**Smallest fix.** Bring PosAck back with a time filter (PR 653's F23 comes first, or every long jump ends the build),
and do PR 653's ten-minute guide-beam test of where the mirrors point with the clock, the data or the ±15 V lost.
Until then, keep full power off the first builds. **Not an order item.** That test is not yet one a
person can do as proposed (corrections 22 and 23). Its question is what the head does when its clock, its data or
its ±15 V stops while it runs (PR 653 `review/system/3-beam-stopped.md` §5, 43c39a4). But PR 653's own rule A7 has
the head's supply off before J2 is unplugged, so that the board survives (its `7-changes.md`); PR 505's lockout
draft puts the board's cables under a full lockout (P-06f §4) and keeps hands out of the cabinet during
guide-laser work (§6, 59cf1d8); and the head's ±15 V has no switch of its own, only breaker Q2 inside the cabinet
(PR 506 `wiring/make_wiring.py`, 2837a3a). A break made with everything off shows only how the head starts up with
no signal, not whether it holds its last position mid-run. So the live breaks need a means made for them, such as
firmware that stops the clock or one axis's data while the head runs, or a two-pole switch outside the cabinet
that drops both ±15 V rails at once: PR 653's owner and the wiring run, before first light at power. During the test: guide laser only, with
the interlock loops open and the key out of the chain's key switch and in your pocket; look at the spot on a matte
card on the deck, from the side, never into the lens or along the red beam (PR 505's `06d-alignment.md` §2 rules
1, 5 and 7); and hold the lid open on a prop or stay, not by hand (F12). Never pull J2 or the head's supply plug
live, and never reach into the live cabinet for Q2.

### F11. The after-build air vent has nothing to move the air

**Place.** `control/README.md` §1.1 "End of a build"; `control/ftctl/supervisor.py` state VENT and `config.py`
`vent_flow_Lpm` ("estimate"); `control/io-list.csv` row G-03 (499a3a4); PR 506 `wiring/GAS.md` line 32 (2837a3a);
PR 505 `06a-operating-sop.md` §6 step 1 and §7 step 3, `08b-dust-hazard-analysis.md` scenario 1 (59cf1d8).

**What the design says.** A build ends with "argon off, trace cell isolated, air in through the inlet filter at
~10 L/min until the percent sensor reads ≥ 19.5 %", then SAFE TO OPEN. Letting air in slowly is also what passivates
the fresh condensate (`README.md` line 1041), and "the lid opens only at SAFE TO OPEN" is the dust analysis's first
control against a flash fire at the open box.

The dust analysis gives the consequence of a flash fire at the open box as "burns to hands and face" and
lists "the lid opens only at SAFE TO OPEN" first among its safeguards (P-08b §11, scenario 1). For air on fresh
condensate its control is the "slow vent below 60 °C" (P-08b §5), and the design's own figure for a controlled
oxidation is air at no more than about 0.3 L/min into a sealed container (P-07h §1, an estimate there).

**What goes wrong.** *Measured on the files:* the vent valve G-03 is a tee on the feed line after the flowmeter, open
to the room through a sintered filter. The box's only other opening is the exhaust: the HEPA, then a check valve that
cracks at 0.1 psi. No fan, pump or air supply is on the vent in any parts list, and no duct pulls on the exhaust
(F4). With the argon off there is no pressure difference across the box. *Calculated*
([`checks/vent.py`](checks/vent.py)): diffusion up the vent branch brings in about 0.04 mL of air a minute against
the 10,000 assumed, and the box cooling from 60 to 20 °C draws in 2.8 of its 23.5 L, which leaves it near 2.5 %
oxygen. Argon's weight doesn't drive it either: over the box's height it makes under 0.01 mbar, 800 times too
little to open the exhaust's check valve.

- In the full design the supervisor would wait for the exhaust's oxygen transmitter and fault after 3 hours ("vent
  did not reach 19.5 % O2 in 3 h"), so the commissioning run would catch it.
- In the $35,000 build that transmitter is deferred and the SOP vents "for a set time instead" (19 minutes; PR 562's
  supervisor uses 28). A timer can't tell. The lid would open on a box still full of argon, with the condensate on
  the cover slide, lid and walls meeting air all at once, by the operator's hands. The SOP does ask for a portable
  oxygen meter at the lid's edge; the lab doesn't own one ("borrowed from EHS, if EHS can lend one").

**Second confirmation.** The helper that checked the EHS documents found it without my findings
([`claims-ehs.md`](claims-ehs.md), item 3); I then re-read the line order, the valve's row and the supervisor's
state, and did the arithmetic above. None of the four earlier reviews has it. The cold re-read checked the same
facts against the files a third time and re-ran `vent.py`; it is the one that argued for the higher rating.

**Smallest fix.** Give the vent something to move air with and something to read it: a small diaphragm pump or a
regulated air feed with its own flowmeter on G-03's inlet (tens of dollars), or the building exhaust's draw once a
duct exists; and a handheld oxygen meter that belongs to the machine. Prefer the pump: it stalls at a
fraction of a bar. If it is a regulated feed off the room's compressed-air line (80 to 100 psi, by PR 506's room
sheet) instead, fit a fixed orifice that passes no more than the vent's rate at the line's full 100 psi (about
0.4 mm for 10 L/min of air, my estimate), so that no setting of the regulator or the flowmeter's valve can exceed
it. An orifice sized at the regulator's setting covers a flowmeter set wrong but not a regulator turned up: the
flow through it rises with the pressure behind it, about four times from 15 to 100 psig. Or add a relief after the regulator,
as the argon line has, and size the orifice at the relief's set pressure (as `GAS.md` sizes the argon line's cap
at its 40 psig relief). Either way, and with the pump too, the orifice or the pump limits only the flow: with the
exhaust blocked, the pallet is still the only pressure limit (corrections 22 to 24). Keep the flow at the slow rate the design
intends: how fast air may meet fresh condensate is the dust analysis's number to set, and a faster vent is not a
safer one. Then run the vent on the empty box at FT-0 and time it for real. **Who:** the gas run, and PR 505's owner for the SOP. **When:** before the first powder build.
**Must-fix before the first powder build** (re-rated Dec 29; I first had it as should-fix, and the cold re-read
argued the request's rule against me). It needs no fault: in the $35,000 build it is how every build ends. What
fails is the design's own first control against a flash fire at the open box, and the person is at arm's length.
What limits the harm: the amount is small (grams or less of condensate a build, the drafts' estimate), and the
person opening the lid is in an FR coat and a full-face respirator, with nitrile gloves (P-07e §2). The parts are
cheap and quick to get, so it does not hold up the Jan 4 orders.

### F7. Eyewear, before it is ordered

*Measured on the files:* `parts.csv` row S2 and `day0/safety-equipment.md` give Thorlabs LG1 as OD 7+ and EN 207
D LB6 + IRM LB7 over ">950-1080 nm", read from Thorlabs' page on Dec 12 and 13. My helper could not open Thorlabs'
pages; a search extract gave the same marking, and one selection guide that ends the OD 7+ band at 1070 nm.
*Data sheet, read at first hand in the seventh pass* (Thorlabs' page for its certified laser safety glasses, opened
on Dec 29 through the lab's browser rig; quoted in [`datasheets.md`](datasheets.md)): for the LG1, ">950 to 1080 nm,
OD = 7+" and, under EN 207, D LB6 + IRM LB7 for the same band, as the repo says. Beyond that it lists ">1080 to
1090 nm, OD = 5+" and ">1080 to 1090 nm (DIRM LB5 S)", so the pair does not stop dead at 1080 nm.
*Published:* D LB6 means 10 MW/m² (1 kW/cm²) for 5 s. The documents say this "holds the collimated beam only up to
98 W, and the full 300 W only from 0.44 m past the" focus. Both figures are for 300 W; at 400 W the distance is about
0.5 m. That is normal for eyewear, and it is why the machine must not rely on it.

The check before buying: the laser's own test sheet gives its wavelength. Lasers of this family are nominally
1070 nm with a tolerance of several nm, and the LG1's OD 7+ band ends at 1080 nm. If the sheet shows a line above
about 1075 nm, pick a pair whose marking runs further: on the same page the LG20 has the same D LB6 from 790 to
1080 nm and a wider skirt ("775 to 1085 nm, OD = 6+", "765 to 1100 nm, OD = 5+"). **Later,** but before the Jan 4
order. The assumptions audit
(PR 561, R11) raised the same band-edge question, and the Dec 18 review put the limit plainly: the eyewear is "a
backup for a leak at the 100-400 W steps, not protection from a direct hit".

### F8. What the E-stop does not do

*Measured:* `control/README.md` §2 and §3, `control/io-list.csv` (499a3a4). The E-stop's two channels open the laser
chain and its third contact drops the heater contactor. Motor power and the argon stay on, and "The E-stop does
not cut mains". While the laser is armed, the open chain makes the supervisor stop both stages in software
(`supervisor.py`: INTERLOCK_OPEN, then `piston.stop` and `recoater.stop`). When it is not armed, during setup and
jogging, nothing stops them, and that is when hands are in the box. Argon staying on is defensible (hot powder stays inert), and P-08c's first step for a fire in the box
is "E-stop; lid shut", which works because of it. But a person told to "hit the E-stop" in a room oxygen alarm will
find the gas still on. Say on the button's label what it stops, and name the argon shutoff beside it.

### F12. Nothing holds the lid open

*Measured on the files:* the lid turns on hinges at the back and swings free to 25°, its front edge about 125 mm
up, before its camera port meets the beam tube's lens collar (`cad/ft_model.py`, `door_free_deg=25.0`: "at 26 the
door's camera port meets the beam-tube lens collar (MK-10)"; P-07a: "It swings free to 25°, its front edge about
12 cm up"). The CAD opens it to 21°. (I first quoted an older limit from `cad/README.md` lines 301-303, 21° at the
head's mirror block, which the same paragraph replaces under issue 493; the third re-read caught it.) At that angle
its weight closes it. A search of the whole fast-track tree at 499a3a4, and of PRs
505 and 562, finds no stay, prop, gas spring or hold-open, in the parts lists, the CAD notes, the shop pieces or the
procedures; the second check is the parts list itself (`parts.csv`), which has no such row. The procedures put
hands under the raised lid at every hopper fill (P-07a), depowdering and wipe-down (P-07e), one of them holding a
can or a spatula of powder. The lid is a stainless door with the window stack on it: a few kilograms (my estimate), falling
about 120 mm onto a wrist across the box's sheet-metal collar, or onto an open can of powder.

**Smallest fix.** A stay that locks at the open angle, drilled for while the door is on the mill. The Wiegmann's
continuous hinge has a different axis from the Saginaw's pins, so the swing itself needs checking on the real box
(in the arrival list). **Later:** a bruise and a spill, not worse; but it costs nothing if it is decided before the
door's holes are cut.

### F9, F10. Known and still open

- **F9.** PR 500's `install/safety-pl.md`: the chain as drawn is PL c (key PL b) against a required d or e; the lid
  and the two tube switches in series mask each other; the fix is $143-340 and is not in the "now" list. *Data sheet,*
  adding to it: Omron's conditions for the relay's own PL e include switches "with Direct Opening Mechanism" and
  wiring in which "a short circuit between the wires of Safety input can be prevented". The thermostats are not
  direct-opening devices, and the relay has no setting that detects a short between its two channels, so the two
  channels to each switch should run in separate cables or shielded pairs. PR 500 already asks for separate cables
  (for its common-cause score) and already rates the thermostats PL b; the maker's conditions are a second reason
  for both, not a new finding.
  Added in the seventh pass: a switch's key that comes off its guard and stays in the head closes both channels
  at once (fault row 38). PR 500 lists "ISO 14119's PL d cap with one actuator" among the values it took from
  secondary sources and does nothing more with it; neither it nor the four reviews names a loose key as a
  fault (the reviews were searched by keyword, not re-read).
- **F10.** PR 505's README: the "now" build defers the exhaust oxygen transmitter that the supervisor needs to finish
  a purge, the extra thermocouples (the supervisor then faults on an open thermocouple), the port windows (open
  bores unless blanked with metal), and the reset and start buttons the board and the laser need.

## What this changes on the Jan 4 orders and the Jan 4-6 machining

Nothing here was ordered, and no drawing was edited. Costs are my rough estimates, not quotes.

**Orders.**

| What | Why | Rough cost |
|---|---|---|
| Laser eyewear: pick the pair only after reading the wavelength on the laser's own test sheet or label. Ask for a pair whose rated band has that line well inside it and whose direct-beam rating is stated at that wavelength | F7 | no change |
| The key switch's two positively opening NC contact blocks; and, only if PR 500's second safety relay is bought, the reset button's second contact block | F9 (PR 500's own list) | about $12 each (PR 500's estimate) |
| A Class 2 plug-in supply for the room oxygen monitor (12-24 V AC or 12-32 V DC, 3 W), so a cabinet lockout doesn't turn the monitor off | F4 | under $30 |
| A handheld oxygen meter, unless EHS lends one. The procedure's lid-opening step already depends on one "borrowed from EHS" | F11 (must-fix before the first powder build), F4 | $100 to $300 |
| An air mover and a flow indicator for the after-build vent (nothing measures flow on the vent's branch: its tee is after the argon line's flowmeter) | F11, must-fix before the first powder build | under $150 |
| Opaque metal blanks with gaskets for any port bore that gets cut before its window and block exist | F3 and the enclosure section | stock on hand |
| For the beam tube's half-shells: nothing for tool screws or a shop-made slow-release knob; a guard-locking switch for each shell otherwise | F1 | none, or about $200 a switch |
| A normally closed 24 V valve for the cylinder end of the hose, after the line relief, held by K4, so the room monitor shuts off the hose too | F4, faults 15 and 32 | about $150 |
| The 40 psig line relief (already on the buy list as W12, make not chosen): pick one with a stated flow and a threaded outlet, and decide where that outlet points or where the cylinder stands. A failed regulator vents there, upstream of every valve: up to about 950 std L/min by PR 506's model figure, which is 19.5 % in about 2 minutes in a closed enclosure | F4, fault 24 | no change, or a little more for the threaded outlet |
| A horn and light at the enclosure's door, only if EHS asks for one | F4 | under $100 |
| A second relief for the box (a 1/2 in. check valve cracking at 1/3 to 1/2 psi whose maker gives its flow at 60 mbar, or a shop-made oil-filled seal leg with a trap that keeps its oil out of a cooling box), only if the clamped lid proves tight at 60 mbar | F5 | under $60 |
| For the lid leak test: a small aquarium air pump and 2 m of clear tube of 10 mm bore or more (check 6 under "When the box arrives"). Both are sold locally; have them before the box's first fitting is in, so that the test does not wait for the Jan 4 order and nobody reaches for the cylinder instead (added in the retry session) | F5 | under $30 |
| The box-pressure transmitter PR 517 chose and the $35,000 build deferred (G6b) | F5, faults 14 and 36 | $250 to $490 (PR 517's estimate, from another model's price of $255) |

**Machining.**

| Piece | Change | Why |
|---|---|---|
| The deck (MK-01) | Put the build plates' bead-blast note on the exposed top face, whichever plate it is cut from (faced 1/2 in. or as-rolled 3/8 in.). Mask the seal lands and the seats of the bed blocks, the stage and the shield's foot, and check the 0.1 mm flatness after the blast | F2 (a must-fix before S2's first power step; free if it is on the drawing now) |
| The box: the three port bores | Don't cut them until their windows and blocks, or blanks, exist | F3 and the enclosure section |
| The box's door: the relief's hole and the vent's bulkhead | Lay both out on the real door, clear of its ground stud and its clamps. If the lid proves tight at 60 mbar, add the port for a second relief while the door is on the mill | F5 |
| The beam tube's half-shells | Decide the fastening before the toggle clamps' holes are drilled, with PR 500's fix: tool screws, a slow-release knob that opens the switch first, or a guard lock | F1 |
| The gas panel plate | Leave room for the vent's air mover and its flow indicator | F11 |
| The box's door: a stay | Drill for a stay that holds the lid at its open angle | F12 |
| The deck's stud holes | **Check before the deck is cut.** The pattern carries over (the Wiegmann's studs are 7.24 × 11.24 in. apart, the Saginaw's 7.25 × 11.25). The holes do not: the shop program still drills MK-01 "5.5 through" for "#10 panel studs" (`fab/parts.py`, unchanged on PR 504 at cf54bf0), while the CAD's notes say the box's studs are 3/8-16 collar studs with a Ø15.87 collar, the back two cut off flush and the front two cleared at Ø18 (`cad/README.md` lines 309-311). The Wiegmann's studs are called 5/8 in. long where the Saginaw's are 28.6 mm, so the clamp cups and nuts may change too. I first wrote "no change expected"; the cold re-read caught it. Not rated here, because it is outside my topic: as programmed the deck would not go over the studs, so for the mechanical audit it is at least a should-fix (a deck cut twice) | for the mechanical audit; measured on the files |

**On hold, and why it should stay there:** the numbers sheet and the packet for the Laser Safety Officer (F1, F2, F3).

## When the box arrives

Half an hour with a micrometer, a ruler and a water tube. Checks 1 to 5 and 7 come before any hole is cut; check 6
needs one gas fitting in a wall, and comes before the door is cut.

1. **Wall, floor and door thickness.** Micrometer on the door's edge and on the body's flange. Expect about 1.9 mm
   (14 gauge). At 1.5 mm, F2's 16 gauge rows apply.
2. **The lid's inside finish.** Bright, dull or brushed; take a photo. It sets how much of a stray beam a clean lid
   absorbs.
3. **The studs.** 7.24 × 11.24 in. between centers, 3/8-16, 5/8 in. long by the drawing. Measure the thread, the
   collar's diameter and height and the stud's length, and hold them against the deck's drawing, which still has
   holes for #10 studs (see the machining table).
4. **The door.** Which long side the hinge is on, where the four clamps, the hasp and the ground stud sit, and how
   far the lid swings before it meets the beam tube's lens collar. Lay out the relief, the vent bulkhead, the lid switch's key and a
   stay (F12) on the real door.
5. **The clamps.** Do they need a tool? Time one full opening of the lid; PR 500 §7 asks for that number.
6. **The lid's leak pressure.** The box comes with no holes, so this waits for the first gas bulkhead in a wall (a
   hole whose place does not depend on the door). Then, with the lid clamped:
   - **Feed air from a source that cannot deliver much:** a small aquarium air pump (typically 1 to 4 L/min and
     0.1 to 0.25 bar at most; typical figures, not a data sheet). Not a hand bulb, which can push past that against
     a blocked tube, and **not the argon cylinder,** not even through an orifice (the correction below says why).
     The test does not need argon.
   - **An open water tube as the gauge and as the relief,** on a tee at the fitting: 10 mm bore or more, with no
     narrower fitting between it and the tee, and set up to blow out at about 70 mbar. For a U-tube that means
     filled to 0.35 m, with the open leg ending 0.7 m above the bottom of the U and no higher (it blows at the
     smaller of the leg's height and twice the fill, so a fill of 0.30 m blows at 59 mbar, under the stop). Read
     the difference between the two levels: 10 mm of difference is 1 mbar, so each level moves 5 mm per mbar.
     Point the open end into an empty bucket, with the end in air.
   - **The pump limits the flow, not the pressure.** With the water tube kinked, pinched or its end under water,
     a pump can reach 100 to 250 mbar and a hand bulb more (typical figures). That is past the low estimates of
     where a wall starts to yield (about 120 mbar at 16 gauge, 190 to 200 at 14 gauge). The tube is also the
     only gauge, so a blocked tube reads low while the box rises. Before each run, see that the two levels part as soon as the pump starts
     (about 10 mm a second at 2 L/min). If they do not, stop and find the blockage. Never put a clamp or a valve
     on the water tube.
   - **Go in steps and stop at 60 mbar.** The box rises about 1.2 mbar a second at 2 L/min (PR 506's model; my
     figure is 1.1 to 1.3). Above 50 mbar, pump in short bursts. At each step shut the feed with a clamp on the
     pump's hose, between the pump and the tee, and watch the level for 30 to 60 s: a leak of 0.1 L/min drops
     it by about 3 mbar a minute (the independent check's figure). Soap solution on the gasket shows where.
     Keep hands and sun off the box during a hold: 1 K moves the reading by about 3 mbar. Write down where the
     gasket first leaks, or "tight at 60".
   - Stand at the hinge side, not over the lid, and wear glasses.

   At 60 mbar the lid carries about 500 to 750 N (the area inside the collar, or the whole door) and a 14 gauge
   wall bows by 1 to 3 mm (*calculated,* flat-plate formulas; the independent check has 0.8 to 1.3 mm once the
   sheet's stretching is counted): well inside what the box takes.

   **A correction to this check, made at the end of the seventh pass (correction 20).** I first wrote "2 L/min in
   through a needle valve and a flowmeter" from the argon line, and called a 0.7 m water tube "its own relief"
   without giving its bore. That holds only while the valve is set right. A needle valve opened wide by mistake
   with 30 psig behind it can deliver some 25 to 190 std L/min (28 to 225 L/min at the room's pressure; flow
   coefficients of 0.05 to 0.4, no particular valve), which raises the box by 16 to 130 mbar a second, and a
   water tube of 4 or 6 mm bore, 1 to 2 m long, passes only 17 to 67 L/min at the room's pressure at 70 mbar. Wherever the valve
   outruns the tube the box goes on rising, to anywhere from about 90 mbar to more than a bar, depending on the
   two. A 14 gauge wall starts to yield at about 200 to 320 mbar (a permanent bow, not a burst), and the lid
   carries 3 to 4 kN at 345 mbar (5 psi, where the design's own chamber study puts this door's seal).
   *Calculated* twice:
   [`checks/leak_test_relief.py`](checks/leak_test_relief.py), and a helper's own calculation
   ([`leak-check.md`](leak-check.md)), which agree within a few percent on the tube and the valve. With a pump
   that gives a few liters a minute, even a 4 mm tube passes all the pump can deliver. That is one limit on the
   pressure, not two, and it holds only while the tube is clear: hence the bullet above on the pump's own
   pressure, which a fourth check of the final report found missing ([`final-check4.md`](final-check4.md)).
   **Do not fall back on the cylinder, even through a fixed orifice.** This paragraph used to offer that (a
   0.5 mm orifice after the regulator, about 4 to 6 std L/min at 30 psig, and a 12.7 mm tube), and the last
   safety read found it unsafe as written (correction 22): an orifice also limits only the flow, so with the
   water tube blocked the box would climb at about 3 to 4 mbar a second toward the regulator's 30 psig (about
   2 bar, some 17 to 25 kN on the lid), where a stalled pump stops at 0.1 to 0.25 bar. If no pump is to hand,
   wait for one. The helper's figures for the box itself are rough, by its own account good to a factor of 2,
   and nobody has a rating for the clamps, the hinge or the seams.
7. **The lid switch's key.** 200 mm or more from the hinge line at the place planned for it.

**When the laser arrives:** before anything else, look along the whole fiber cable for a kink, a dent or a crushed
jacket, and keep every bend above a 200 mm radius while it is handled (the maker's figure for a stressed fiber; the
receiving draft, P-01, has "200 mm" without saying radius or diameter); find in its manual
whether the cable carries a break-detection loop (fault 37). Read its wavelength and its collimator's beam diameter
off its test sheet (F7; every number on the LSO sheet assumes 5 mm); find the interlock response time and the interlock loops'
current in the manual that came with it (F1; the safety relay's contacts need 4 mA or more). Leave the interlock
loops open, with no jumpers, until the box and the chain exist: the stop-time test is S2's first step, in the closed
box.

**When the room monitor is mounted, before the cylinder is connected:** run the maker's clean-air calibration; set
the alarm relay to N.C.; see that the 4-20 mA output is on (the manual gives its default both ways, off on p. 5 and
on on p. 11, and the supervisor faults on a lost loop); pull the monitor's plug and see K4 drop and both argon
valves close (F4). None of these shows that the monitor alarms on low oxygen. **Before the first argon,** see the
alarm and K4 drop once on a low reading, with test gas, as the maker's manual asks ("tested regularly by using
gas"): EHS's test gas, as P-01 §6.1 already suggests, or the bump-test kit (S23) that the $35,000 build defers to
"within the first month" (the last safety read's caution, correction 22).

## The Class 1 enclosure: its openings, and how it is to be checked

*Measured on the files* (`README.md` line 629 and §3.1; PR 506 `wiring/GAS.md`; `cad/README.md` lines 656-664;
`day0/safety-equipment.md` step 10) and *calculated* ([`checks/enclosure_light.py`](checks/enclosure_light.py)).

| Opening in the box | What closes it to light | State |
|---|---|---|
| Above the box: the fiber, the collimator in its slit-sleeve adapter (MK-22b), the scan head, the lens | fasteners that take a tool; no switch | by the design's intent: "when open" labels (P-06e) and a lockout of the laser's mains before any of them comes off (P-06f). The collimated beam is the worst case on the LSO sheet (15 km by my figure, F3). Until the box and the chain exist, the design keeps the laser's interlock loops open with no jumpers, and that rule carries the whole bring-up |
| The laser's window, under the beam tube | the tube: flange, two half-shells, lens collar; three tongue switches | drawn; the half-shells are F1's fast guard |
| The lid, on a poured gasket, with screw clamps and a hasp (the Wiegmann) | the gasket's squeeze | the switch's key and the hinge side are drawn for the Saginaw (passed to the mechanical audit). The gasket's front run is where most of the deck's reflection lands in a build (F2) |
| Camera port in the lid and two light ports in the left and front walls | a window and a short-pass filter each (the camera's also a cover slide) | deferred in the $35,000 build; PR 505's README (item 14) asks what closes the bores. They need metal blanks, or must not be cut yet |
| The pallet relief on the lid, under a cap with side windows | a weight on a Ø32 mm seat | open by 0.6 to 3 mm whenever it lifts (F5) |
| Gas bulkheads, the purge diffuser, the high vent, the exhaust unions, the oxygen sample line | tube and fittings | no straight view of the bed |
| Cable glands, the thermocouple bulkhead, the piston rod's gland in the floor | the glands | no straight view of the bed |

Two things for the LSO's packet:

1. **The seam check is planned on the dump, and a build is about ten times brighter inside.** Step 10 measures "every
   seam and window ... at full power" with the beam in the dump, which absorbs all but about 4.5 %: 18 W loose in the
   box. A build scatters about half the beam off the powder: 125 to 200 W loose, which puts 50 to 120 mW/cm² on every
   wall and seam, 9 to 25 times the eye limit. A box that passes on the dump can still leak in a build. Repeat the
   survey at every seam and each blanked port during the first scan on powder, at whatever power it runs, and
   again at the first scan at each higher power, up to full (F6 keeps full power off the first builds). Survey the
   relief, with its pallet propped open, during a short scan on a bare blasted plate at the highest power the
   builds will use (not on powder: an open relief lets the box's argon out; and its fume leaves unfiltered beside
   the person with the meter, so stand clear of the cap). Until the survey at a power has passed, treat every
   powder scan at that power or above, and every scan with the relief's pallet propped open at any power, as
   Class 4: everyone in the powder enclosure wears the eyewear, as at first
   light, even after the dump's Class 1 check has passed (the design drops the eyewear once that check passes,
   `day0/safety-equipment.md` §1). Prop the pallet open with a shim before the box is closed and before any
   emission. Tie a flag to the shim, take it out with the key out of the chain's key switch and in your pocket
   before anything else is done, and write its removal on the survey sheet: a shim left in leaves
   the relief open for the next build (argon and condensate out at the lid, and light out of the cap). Hold the
   meter at arm's length or on a pole. Nobody's hand or face belongs at an opening of the box while the laser
   emits. How the survey is done is the LSO's to approve. **Later:** it is one more hour with
   the meter, but it belongs in the plan the LSO signs.
   (**A correction, made in my own last sweep, correction 21:** I first wrote "with the relief pallet lifted by
   hand". That would have put a hand and a face at an open Ø32 mm bore during a full-power scan, where by item 2
   an eye with a straight view of the bed is several times over the limit, and on powder it would have let the
   argon out. The last safety read then checked it; the retry session added the shim's removal and the eyewear
   (correction 22), and the independent check of that edit put the survey back at the first scan on powder, and at
   each power as it is first used, with the eyewear on until each passes (correction 23), and for every scan with
   the pallet propped open (correction 24).)
2. **An open port bore is not Class 1.** With a straight view of the bed, an eye 0.35 m from the spot gets about
   40 mW/cm² of scattered light at 400 W, 8 times the limit, before any glint off the melt. The filters as drawn
   (optical density 5 or more at 1070 nm, by the maker's page; not read here) bring that to under a millionth of a
   watt per cm². So a blank or the filter, never a bare window, and the LSO documents should list all three ports.

## The machine after every single fault

One fault at a time, from the wiring, the I/O list, the firmware's notes and the makers' data. "Chain" is the G9SE
and the laser's two loops. *Measured on the files* unless marked.

| # | Single fault | What sees it | Laser | Argon | Heaters | Motion | Is a person at risk |
|---|---|---|---|---|---|---|---|
| 1 | Lid opened while emitting | tongue switch, both channels | off within 515 ms (makers' bound) | stays on | stay on | stopped by the supervisor in software; motor power stays on | not through the lid first: it can't lift until the tube's half-shells are off, and they open the chain (row 2) |
| 2 | A beam-tube half-shell slid off while emitting | its tongue switch, after 6 ± 3 mm | off within 515 ms | on | on | as row 1 | **yes, for up to 515 ms if the firmware's gate stop does not act (milliseconds if it does; that stop is not rated): the tube's inside is open to view and to a hand (F1)** |
| 3 | One switch contact welded or shorted | nothing, until that guard is opened alone at the proof test | emits normally | | | | no, but the next fault is not caught; masking is PR 500's finding (F9) |
| 4 | Short between the two channels in one cable | *data sheet:* not specified as detected | emits normally | | | | no by itself; a later open on one switch may not stop the laser (F9) |
| 5 | One laser interlock loop fails closed | the laser, at the next opening | off within 1,015 ms, then won't restart | | | | exposure time doubles for that one event |
| 6 | The 24 V control supply fails | the safety relay drops, with everything else on that supply | off | closed (valves are normally closed) | off | not cut: the stages have their own 48 V supply, and stop only if the supervisor still runs (my reading) | room monitor is dark too (fault 16) |
| 7 | E-stop pressed | both channels, plus contact 3 | off within 515 ms | **stays on** | off | **motor power stays on.** While armed, the supervisor stops the stages in software; when not armed, nothing does | no; see F8 |
| 8 | Scan head loses ±15 V | status word reads all ones; firmware | gate off within a frame (code) | on | on | | no, if the code runs; the mirrors go limp and the beam, if still on, lands wherever they fall (my reading) |
| 9 | A mirror sticks, driver still powered | **nothing** (PosAck masked out; no camera) | keeps emitting. In a build the other axis still moves: a line, or a spot that creeps one hatch spacing per vector. At S2 the parked beam stays parked, somewhere else (my reading) | on | on | | not directly: in a build, a ruined part or plate; at S2, on the bare deck, the reflection in F2 |
| 10 | Firmware hangs | board's frame and heartbeat one-shots (hardware) | gate off in under 5 ms | | | | no |
| 11 | Host program hangs | board's 250 ms heartbeat permit (hardware) | gate off | on | Pi watchdog drops heat after 5 s | | no |
| 12 | Gate line stuck high after the board (cable short) | nothing on the board; the laser emits at whatever the set-point line holds | **on through every jump, and standing at the park point (the bed's center) between layers, at the laser's 10 % minimum (about 40 W) while the set point is at 0 V, until the supervisor's EMOFF or the E-stop** | | | | not directly: a burned part or plate, and the powder hopper (0.79 mm stainless), which crosses the park point on every layer (PR 653) |
| 13 | Supervisor commands a point off the bed | FIELD_LIMIT (host), FW-7 (firmware) | list refused | | | | no, unless both fail: then F2 |
| 14 | Exhaust blocked or HEPA loaded | pallet relief lifts at 18.5 mbar | on | on, **venting unfiltered at the lid** | | | condensate and argon into the room (F5) |
| 15 | Argon hose off before the orifice | room monitor, minutes later | on | **free flow until the cylinder valve is shut; the monitor's valves are downstream** | | | **yes: 19.5 % in about 7 min in a closed enclosure (F4)** |
| 16 | Room monitor loses its own power | the supervisor, by the lost 4-20 mA loop (software, not rated, and only if the monitor's 4-20 mA output is on: the manual gives its default both ways, off on p. 5 and on on p. 11, so read the setting off the unit). In hardware, *data sheet:* not stated | on | closed by the supervisor while it runs; **in hardware unknown: stays on unless the relay opens on power loss** | | | argon with no monitor, if the 4-20 mA output is left off or the supervisor is not running (F4 item 5) |
| 17 | Room monitor's sensor fails or expires | the monitor: "any internal detector problem will cause the ... alarm relay to activate" | on | closed | | | no |
| 18 | Room oxygen under 19.5 % | monitor's relay drops K4 | **stays on**; the supervisor stops the build in software | closed | | | leave the room; the build ends in a box that is losing its argon |
| 19 | Trace oxygen analyzer reads low when the box isn't | nothing: one analyzer, and the percent transmitter is deferred | fires into air | on | on | | fire or deflagration in the box (P-08b scenario 2) |
| 20 | Heater relay stuck on | the limit controller opens K2 at 240 °C, latching | on | on | off | | no |
| 21 | Thermocouple opens | the PID's sensor-break action; the supervisor | stops in software | on | off | | no |
| 22 | Cover slide fouled, window ring heats | supervisor at 65 °C (if the deferred thermocouple is fitted); thermostats at 75 °C in the chain | off | on | on | | no |
| 23 | Mains fails | everything drops | off | closed | off | stops | box cools in still argon; room monitor dark |
| 24 | Regulator creeps or fails open | line relief at 40 psig (make not chosen) vents by the cylinder; the room monitor, a minute or two later | on | **the relief vents to the room: up to about 950 std L/min with the seat failed open (PR 506's model figure). Every valve is downstream of it;** the orifice still caps the box | | | **yes, for a failed seat: 19.5 % in 2 to 3 min in a closed enclosure and the cylinder empty in 10 or more (F4 item 3). Nothing closes it but the cylinder valve.** A creeping seat only weeps |
| 25 | Cooling water lost | the laser's own protection; the head's flow switch is read in software | off, if the laser trips | | | | no |
| 26 | One data pair to the head lost (a wire, a pin) | **nothing:** the clock and status are still good (PR 653's B3) | keeps emitting; every vector along the dead axis is a standing spot for that vector's tens of milliseconds | on | on | | not directly; as row 9 |
| 27 | Laser not in modulation mode (a setting) | the supervisor reads the mode back before emission (PR 556, 25e8fee7); never yet tried on the laser | would ignore the gate and emit at the analog set point | | | | not while the box is closed; every gate-side protection is void (PR 653's S3), and the harm inside is row 12's |
| 28 | Host program crashes with emission enabled | the board's heartbeat permit drops the gate | emission stays enabled, dark only by the gate, until a person acts; the laser's hardware emission-enable input is not wired (PR 653) | on | Pi watchdog | | no, while the gate holds |
| 29 | The high-pressure side broken open (the regulator's inlet, or a fallen cylinder's valve) | room monitor, too late: 19.5 % in 10 to 40 s through a 1/4 in. opening (PR 561's R12) | on | **the whole cylinder, in 1 to 5 min; nothing closes it** | | | **yes: the two-height strap (S22) is the only guard, and where the cylinder stands decides who is in the room** |
| 30 | Build ends; the air vent runs (not a fault: the normal sequence) | the exhaust's oxygen transmitter in the full design; **a timer in the $35,000 build** | off | off | off | idle | the lid opens on argon and unpassivated condensate (F11) |
| 31 | Window or cover slide cracks (my reading; no document treats it) | nothing direct; the box loses argon into the tube, and the trace analyzer stops the layer above 1,500 ppm | off in software | on | on | | no: the beam tube and its switches still close the path |
| 32 | An argon valve sticks open (the main G-01 or the dwell G-02; they are parallel branches, one valve each) | nothing electrical: the flow is on a float meter read by eye and the box pressure on a dial | on | **flows whatever K4 does: up to the orifice's 96.7 std L/min through G-01, 2 L/min through G-02** | | | **yes, slowly, for G-01: 19.5 % in about 22 min with no fresh air, and a room alarm can't stop it (F4)** |
| 33 | K4's contact welds | the Pi, by K4's second pole and by the monitor's 4-20 mA | on | closed by the supervisor through each valve's own relay (`safe_stop` turns both argon outputs off on this fault, PR 556 `supervisor.py` lines 936-938) | | | no, while the supervisor runs |
| 34 | The power set-point line fails high (a wire, a jumper, a wrong mode) | nothing compares the laser's delivered power with the command: the power monitor is only recorded (io-list L-06); the mode is read back before emission (PR 556) | emits up to 400 W where less was asked | | | | not with the box closed; a "low-power" first light or seam survey would run at full power unnoticed (my reading) |
| 35 | The collimator's clamp left loose after service | nothing; the guide-beam check after beam-path service (P-06d, A16) | emits normally | | | | no while it sits in its sleeve, where gravity holds it (my reading); an open collimated beam if it is ever out with the loops closed |
| 36 | The argon runs out or stops mid-build (in the $35,000 build) | the operator, at the dial gauge. The cylinder and box pressure transmitters are deferred (PR 517's G2d and G6b), and the trace analyzer's sample is pushed only by the box's own pressure (io-list G-05: "no pump as standard"), so the sample stalls when the argon does and the reading stays low (my reading) | keeps firing | none | on | continues | not directly: a fire stays in the closed box. But the one reading that should stop the laser is stale just when it is needed |
| 37 | The delivery fiber is damaged outside the box: bent under its minimum radius, crushed, or hurt in freight (added in the sixth pass; my reading) | not known for this unit. Nothing in the repo says its cable carries a break-detection loop, and the I/O list has no such signal. The laser's own back-reflection trip may or may not act (*suspected*) | emits from the damaged spot until it trips or someone stops it | | | | **yes: the 2 m of fiber from the laser to the head is outside every enclosure** (a bare fiber end is a 23 m hazard distance on the LSO sheet). The guards are the receiving draft's rule (no bend under 200 mm) and the weekly check. The route as drawn has four bends at R 145 (`fast-track/README.md` lines 669-670): above the maker's minimum for an unstressed fiber (100 mm), below its 200 mm for a stressed one, and below the receiving draft's 200 mm if that is a radius (the draft says it does not know whether it is a radius or a diameter) |
| 38 | A guard switch's key comes off its guard and stays in the switch's head: its two M4 screws back out, the tube key arm's two M3 screws and epoxy let go of the shell, or the key breaks (added in the seventh pass and checked by a helper, [`key-check.md`](key-check.md)). As drawn the key's screws have a spring washer and the maker's torque, with no thread-lock or captive screw (PR 506 `wiring/drawings/README.md`). Whether a freed key stays in the head is not known: the files give only the maker's extraction force, 30 N at most | no device: both channels and the monitor contact follow the key, so the relay sees no mismatch. A person may see the key left in the head. The daily proof test finds it only if that half-shell is taken off alone, and as coded (`commission.chain_proof_test`, unchanged on PR 510) and as written in PR 505's operating procedure it opens "the beam tube" as one device, so the other half-shell's switch can hide it. PR 500 asks for each half-shell alone, and PR 506's bench tests do it once, when the switches are fitted; the daily test's code and the operating procedure do not yet | emits normally. With that half-shell slid off it keeps emitting until the other shell's switch opens, then off within 515 ms | | | | not by itself. **If that half-shell is then slid off during emission (row 2's act), the tube is open to view and to a hand with no stop at all until the other shell moves.** A key left in the lid's switch is hidden and harmless by itself: both shells are off before the lid lifts |

Seven rows end with a person at risk after one fault: row 2, where the stop comes but up to 515 ms late; rows
15, 24, 29, 32 and 37, where no automatic stop is known to reach the cause; and row 16, where the only stop is in
software and works only if the monitor's 4-20 mA output is on. Nothing detects rows 9, 12, 19, 26, 32, 34 and 35
when they happen (row 32 is in both lists, so thirteen rows in all); row 36 is left to the operator's eye on a
dial, and rows 3, 4 and 38 are faults that lie hidden until a guard is next opened. Rows 3 and 4 wait for the next
proof test. Row 38 is not reliably found even then, because the test opens the tube as one device, and it leaves
more undone: a welded contact leaves the switch's other channel working, a key left in the head closes both. It
is not among the seven because it needs row 2's act as well, and because whether a freed key stays in the head
is not known. Two small things shorten the time it could stay hidden: a paint mark across each key screw at
assembly, looked at when the shells come off (it shows a screw that has turned, not an arm that has come off its
shell or a broken key), and the proof test opening each half-shell on its own (with emission off, as the test's code and PR 505's operating
procedure already have it: `chain_proof_test` turns emission off first and reads the relay, not the light; the SOP's
step is "The chain's proof test, with the laser off"), which PR 500 already asks for and
which finds all three causes at the next daily test. Neither makes the guard safe by itself: F1's gap (no lock,
up to 515 ms) is the same with or without them. Row 19 is the worst of the undetected ones (the laser fired
into air: a fire or deflagration in the closed box). It is not among the seven because, by my reading, it needs
more than the one fault: the box left un-purged as well as the analyzer reading low, and for a deflagration powder raised and lit.
If it does happen, the dust analysis's own consequence is a "door or window could fail toward the operator", and
the Wiegmann's clamped door holds more before it lets go (F5). Row 14 is an exposure to what weeps at the lid, not
counted as an injury. Row 30 is not a fault, which is the point of F11.

**One deferred part would close three of these gaps.** PR 517's box-pressure transmitter (G6b, $250 to $490 by PR 517's estimate, deferred
until "after first coupons") is the only electrical sign of a box going over pressure behind a clamped lid (F5, row 14), of
argon lost mid-build (row 36) and of a purge that never started (PR 517's own "purge check": "a hose off or the lid
open"). PR 517 §2.6 proposes the over-pressure and under-pressure checks as warnings and the purge check as a
HOLD. With the Wiegmann's lid, the over-pressure one should close the argon valves, not warn. The under-pressure
rule ("box below 0 mbar for 5 s") would not see argon that simply stops, since the box then settles at zero and not
below it (my reading): row 36 needs a threshold above zero. I would buy it on Jan 4.

## What the Laser Safety Officer and EHS are told

**LSO documents** (`day0/lso-numbers.md`, `day0/safety-equipment.md`, `day0/README.md`,
`pareto/safety/day0/requests.md`, 499a3a4): 116 claims checked; 68 supported, 23 contradicted, 13 inconsistent
between documents, 6 not in the design, 6 that files can't settle. The ones that matter are F1, F2 and F3; all of
them are in [`claims-lso.md`](claims-lso.md).

**EHS documents** (PR 505 at 59cf1d8: `questions-ehs-lso.md`, the operating SOP, the incident plan, the lockout
table, the spill response and the attendance rule): 100 claims checked; 74 supported, 8 contradicted, 7 inconsistent
between drafts, 5 not in the design, 4 that rely on a deferred part (each already flagged by the drafts), 2 that
files can't settle. About 25 gaps the drafts state themselves were left out. The drafts are careful: most of what I
would have raised is already marked *gap* in them. What is left, with the evidence in
[`claims-ehs.md`](claims-ehs.md):

| # | What EHS is told | What the design says | Checked by me |
|---|---|---|---|
| 1 | The box exhausts "to the building exhaust" (SOP §4, incident plan) | No duct is drawn or bought; the outlet is at the bench (F4 item 1) | yes |
| 2 | A whole cylinder released would leave "about 17 %" | 15.4 % at Provo's pressure; the formula counts standard m³ as room m³ and keeps all the gas in the room (F4 item 4) | yes |
| 3 | After a build, "open the slow vent ... set the vent's flowmeter" to 10 L/min | No vent flowmeter, inlet pump or air feed exists, and nothing drives air through the box (F11) | yes |
| 4 | Vent "at least the model's 19 min" | PR 562's supervisor vents for 28.3 min; neither works without a flow (F11) | yes |
| 5 | Lockout table: a TEYU CW-6000DN chiller on one plug | The budget's chiller row is now a CW-5300DH with a booster pump on its own 5.0 A motor, which the lockout table does not name. The chiller is not bought yet, so the table has to follow the purchase | yes |
| 6 | The box is "not classified; ... inert while anything is powered and hot" | A power cut or a room oxygen alarm closes the argon on a hot box (the incident plan says so itself), and the heaters may start at 1 % oxygen, not at the 1,000 ppm layer limit | not re-read |
| 7 | The cylinder is "changed between builds", never during | PR 517 has a T3 build change cylinders at about 60 % of the build | yes |
| 8 | "Leaks stop the laser (flow switch)" | The switches sense lost flow, not a leak; no leak sensor or tray switch is in the parts list | not re-read |
| 9 | The room alarm may be reset at 20.5 % at every sensor | `safety.md` and the incident plan say 20.5 % "for 5 minutes"; the SOP and the questions drop the time | not re-read |
| 10 | The HEPA change "locks FT-1's one cylinder shut" | The lockout table says a tag only: "the kit has no valve lockout". It also bleeds the line through "the ARGON and VENT valves", and VENT is the air inlet | not re-read |
| 11 | The dust analysis, scenario 2: the box is "built for argon at +5 to +10 mbar behind a relief below +20 mbar", and its "door or window could fail toward the operator" | That is the Saginaw's door, whose corners lift at 22 mbar. The Wiegmann's is clamped and, by the repo's own chamber study, seals to about 345 mbar (F5) | yes |

Smaller: "$29 is left under the cap" (the base budget has about $760 to $790), "240 V laser circuit" (it is 208 V),
1 kg or 10 kg of powder in the room, the spill kit's "bags" (it has pails) and its sand (not bought), and the
cabinet's cord gauge.

**For both packets,** the same fix: rebuild them from the machine as it will be built on Jan 4, and send nothing
before that. Nothing has been sent yet (`day0/README.md`: "Nobody has been contacted").

## Compared with the earlier reviews

Read only after my findings were pushed (commit 0b347052). Four reviews: the Dec 18 review
(`shop/rubber-duck-dec18.md`, its §6 "Laser safety before full power", 499a3a4), the assumptions audit (PR 561,
7df1093: its top risk 2, rows EHS-01 to EHS-27, CTL-02, GAS-28 to GAS-32, and recomputes R11, R12 and R19), the
ablation study (PR 564, 1edb650, which says it did not ablate the safety items), and the system review of the scan
controller (PR 653, 43c39a4). The comparison with the last, item by item with quotes, is in
[`compare-system-review.md`](compare-system-review.md); a helper wrote it and I checked the quotes that carry a label
here.

| Item | Label | Where the earlier review has it, and what differs |
|---|---|---|
| F1: 20 ms on the LSO sheet against 515 ms | known, still open | PR 561 row EHS-10 (Dec 18): "400 W x 0.5 s = 200 J (400 J at 1 s), not 8 J". PR 653 S7 (Dec 25): must-fix for the documents, its change D1. Same numbers as mine. Both stop at correcting the sheet |
| F1: the half-shells as the guard that opens first, so that the timing check and a lock or slow fastener belong on them; hand travel and exposure at each stop time; the tool-screw option; the fastening decided before machining | new | PR 500 says the half-shells come off before the lid (its lines 21-22 and 92-93), but its §7 measures, locks or slows only the lid. PR 653 has the lid's opening time as unmeasured (from PR 500) and nothing on the tube. PR 561 asks for a photodiode timing "when the lid opens" |
| F1: the 515 and 1,015 ms path; guard locking where the stop takes longer than the access; a guard-locking switch or a slow latch; the opening time to be measured | known, still open | Not from the four reviews: the design's own PR 500 §7, for the lid. I had labeled the lock and the measurement as new until the seventh pass (correction 19) |
| F2: the beam-catch strip is in no build document; the full-field check was never written | new | in none of the four |
| F2: where a stalled beam lands and what it does there | new, and **an earlier conclusion I think is wrong** | PR 561's top risk 2, from its recompute R11: "A focused, stationary 400 W beam goes through 1.9 mm stainless in about 5 ms (0.2-110, C44)", on the premise that "The wall at the plate edge is at nearly focus". In FT-1 no wall or floor is within 50 mm of the focus, the direct beam cannot reach a wall at all, and with the holder fitted it cannot leave the 10 mm deck. (Thin stainless parts inside the box are nearer the focus and in reach, by the independent check: the hopper, the stage shield, a pin. For those PR 561's figure is the right order, and the harm is to the part.) R11's own figures for a defocused beam (0.1 to 0.6 s at 50 to 100 mm) sit beside my lower bounds (0.05 to 0.19 s) for the one place the direct beam can meet the box itself, the floor in front of the deck with the holder out. Its call for a thicker plate in the scan's view and for a burn test is right, and is F2's fix |
| F2: does the closed box hold a standing beam? | **an earlier conclusion I think is wrong** (not shown, at least) | PR 653, on a gate stuck on: "Nothing for people. The housing is closed whenever the laser's interlock loops are", and "The enclosure must hold it passively. Rule LAS-13 ... already require that". It takes the rule as met. Nobody had tested it. My check says it is met if the deck is matte, and not otherwise |
| F3: hazard distances short by √2 | known, still open, and **one earlier conclusion I think is wrong** | The Pareto safety study's own README and PR 653 (D1) call it an error. PR 561 filed it as "bounded; recompute agrees" (row EHS-08, C41), although its own recompute's expected values are 15 km and 228 m against the sheet's 10.6 km and 162 m. It does not change a decision (every distance is longer than the room) but the sheet is for the LSO |
| F3: "/STOP ... in hardware" wording | known, still open | PR 653 change D2, with more places that carry the same wording |
| F3: two guard switches against three; the key's contacts | known, still open | PR 653's evidence file lists both under "Documents disagree"; no change row |
| F3: S2's Ø62.1 mm scan field for a 50.8 mm dump target; the parked beam the software refuses | known, still open | the Dec 18 review, §6 rows 2 and 10: `config.py` "still sets S2's field to Ø62.1 mm", S2 "is written two ways that contradict, and neither can run as written" |
| F3: the ports and the missing baffle and panel; "PL d" in the request; the 300 W request sheet; the burn test | new | PR 653 has PL c as PR 500's finding, but not that an LSO document claims PL d |
| F4: one cylinder into the enclosure; times to 19.5 %; altitude | known, still open | PR 561 R12 and rows EHS-23, GAS-29, GAS-32. The percentages agree within 5 % (16.0 % against my 15.4 %); the times differ by more (26 minutes against my 30 at 86 L/min), and its 200 L/min hose case is not my 300. It adds three things I did not have: the high-pressure break (19.5 % in 10 to 40 s; now row 29 of the fault table), the monitor's calibration at Provo's pressure, and argon pooling low against a sensor at 5 ft |
| F4: no duct, so a routine build is the case; the orifice after the hose; the relay on power loss | new | in none of the four. PR 653 asks the power-loss question of the trace analyzer in the box, not of the room monitor |
| F5: relief sized for the Saginaw door; unfiltered weep | new | PR 564 only notes the relief is the box's one over-pressure path |
| F6: PosAck out of the mask | known, still open | PR 653 B2 ("no program reads PosAck"), rated should-fix as a bench question; its F23 filter has to come first |
| F6: the fast stop is firmware only | known; **concluded differently** | PR 653 considered a hardware path and declined it ("it would save 2 ms on a path nobody may count on, and it adds parts"). I think that is right only if the laser's own stop is fast, which F1's measurement will show |
| F6: head loses ±15 V | known and fixed, in simulation | PR 556 c201c71d (a head's status frame is always required); in the PR 556 head I audited (6b4855a). Never run on the head |
| F7: eyewear band edge and the 300 W figures | known, still open | PR 561 R11 ("check the lens engraving and ask Thorlabs for the transmission at 1070 nm") and row EHS-02; the Dec 18 review §6 row 5 |
| F8: what the E-stop leaves running | new as a finding | PR 653 records the fact and calls the head's supply staying on "by design" |
| F9: PL c against d or e; the key | known, still open | PR 500 itself; PR 561 top risk 2; PR 653. The fixes ($143-340) are not funded |
| F9: a short between channels; thermostats not direct-opening | known (PR 500 asks for separate cables and rates the bimetals PL b); the relay maker's conditions are new evidence | PR 653 gives the thermostats PL b |
| F10: the exhaust oxygen transmitter, the buttons | known, still open | PR 505's README; PR 653 S8 and S4. The reset prompt is known and fixed in software (PR 556 4c8bb18a); the button is open |
| F11: the air vent | new (and re-rated must-fix before the first powder build) | in none of the four |
| Powder fire, vacuum | known, still open | PR 561 R19: the lab's Nilfisk carries "Group E*" with a maker's footnote that alloys need its engineer's approval. The dust analysis on PR 505 already holds the vacuum until both checks pass |

**What the earlier reviews have that I did not find, and that concerns people** (all from PR 653 unless named; states
are its own, on Dec 25):

1. A laser not in modulation mode ignores the gate, and with it every protection on the board. The program check is
   in PR 556 (25e8fee7); the two-minute test at first emission is open and rated must-fix there. Row 27 above.
2. What the laser emits at 0 V with the gate high is unknown for this unit; the I/O list suggests its 10 % floor,
   40 W. Open, measured by the same test.
3. A host crash leaves the laser emission-enabled, dark only by the gate, until a person acts. Row 28.
4. The laser's end of the safety chain (two loops, 500 ms, PL d) is from a generic guide; this unit's interlock
   pin-out and timing are unknown until it is opened. Open. This is the same unknown as F1's.
5. Fire: the rule that lasing needs low chamber oxygen rests on the supervisor and the board's permit P1, neither
   rated; a "P1 BYPASS" plug is planned for commissioning; the trace analyzer's alarm relay is not fail-safe by
   default and its fault relay is not wired. Open. My row 19 had the single analyzer; this is the fuller account.
6. A protective-earth bond for the frame, the box and the head's housing is "not stated", and the 24 V control bus
   has no DC fuse although the performance-level calculation assumes one. Open. Passed to the electrical audit below.
7. From PR 561: EHS's October ruling allows two argon cylinders in the booth and the atomizer already has two, so
   FT-1's first cylinder is a third and nobody has asked. It is the audit's top risk and belongs in the EHS packet.

## Checked, nothing new

- **Powder fire and the dust analysis** (P-08b, P-08c, P-07b on PR 505, 59cf1d8). The lab's input for EHS already
  lists what I would have raised: no limiting oxygen concentration in argon, the HEPA as a dry media collector with
  a KSt of 964 for filter dust, no duct, an untested powder, the glove bag's film, the room monitor dark under
  lockout. *Published,* in support: no limiting oxygen concentration for aluminum in argon was found in the
  literature either (8.5-9.5 % in nitrogen for about 20 µm powder); the machine's 1,000 ppm start limit is far under
  any plausible value. The incident plan's first step for a fire in the box ("E-stop; lid shut") is consistent with
  what the E-stop does. The one addition is the relief as a path out of the box (F5). In the sixth pass I read
  P-08b, P-08c, P-07e and P-07h again, looking only for what could hurt someone that the drafts do not already
  mark as a gap. I found two things, both consequences of the new box and both under F5: the lid-opening step
  names the Saginaw's latches, and the deflagration scenario describes the Saginaw's door.
- **The HEPA change** (P-08a). It holds itself until EHS answers four questions. Nothing to add.
- **Lifting the laser** (PR 500 `install/laser-lift.md`, 7fdcf98). Outside the topics I was given, read because the
  laser arrives this week: a borrowed lift table, not a two-person carry (about 50 kg; the note's own lifting index
  is 1.8). Nothing to add.
- **Lockout** (P-06f). The energy table covers mains (two cords once the UPS comes), the laser's supply, argon
  pressure, the heated plate, stored powder and the chiller. Its own gaps (plug lockouts, the monitor dark under the
  E2 lock) are stated. Nothing to add.
- **Interlock defeat.** The procedures forbid it in three places and `ftctl` has no service mode. The one plug that
  bypasses anything (the P1 oxygen permit, for marks in air) is logged and checked out before a build.
- **The beam dump.** The repo already found the Kentek's 150 W/cm² limit and added a diverging lens (26 mm spot at
  140 mm, 150 W/cm² peak at 400 W). *Data sheet* agrees: "Maximum damage threshold: 150 watts/cm²", and 3/4 gallon a
  minute of water at 201-500 W, so the full-power step waits for the chiller.

## What I could not check

- The laser's real stop time, the collimator's beam diameter, the box's wall thickness and the lid's leak pressure:
  all need the hardware.
- Whether the enclosure's 337-391 CFM is fresh air.
- IEC 60825-4's own burn-through curves (Annex F is paywalled) and IPG's manual for the EOS variant (not found).
- The hurrySCAN's behavior on loss of supply or signal (no manual found), where a mirror goes when its driver
  fails, and the head's hard-stop angle.
- The lens's real exit pupil. The repo brackets the pivot at 296 to 439 mm above the focus; my worst cases and the
  independent check's sit at the 296 end. The lens's exit clear aperture is not in the files either.
- ISO 13855 itself (its hand speeds are from a search extract of a published summary), the part of ISO 14119 on
  delay fasteners, and the 2024 edition of ISO 14119. Clause 4.2 of ISO 14119:2013, which F1 quotes, I did read,
  in the standard's public preview.
- What a door gasket does under the reflected beam, and where a small molten pool on the deck sends the light
  (F2). Neither was modeled.
- Thorlabs' LG1 spec sheet and its raw transmission data. Its product page I did read at first hand, in the
  seventh pass (F7).
- How wide the faced deck's reflection is (F2). A card and a laser pointer settle it in a minute.
- What the room monitor's relay does on loss of power (F4). I read the maker's manual myself in the fourth pass
  and it does not say. A bench test settles it.
- What kind of oxygen cell the room monitor has (pressure-reading or not), and so what it shows in Provo on its
  factory calibration. The manual doesn't say; the clean-air calibration makes the question moot.
- The Wiegmann's wall gauge from the maker: the drawing and the cut sheet, read at first hand, don't give one.
- Electrical shock and earthing. Only this much was checked: the box's heaters run on 24 V (PR 506's wiring), so
  no mains enters the box; the bonding kit (S17) is in the $35,000 build. The rest is passed on below.

## For the other audits

- **Mechanical / CAD:** the door, clamps, hinge and relief position are drawn for the Saginaw. From the Wiegmann's
  drawing, read at first hand: its four collar studs are 3/8-16 × 5/8 in., 2.38 in. in from each wall, which is a
  7.24 × 11.24 in. pattern. The repo's Saginaw model has 3/8-16 studs at 7.25 × 11.25 in.
  (`cad/vendor/enclosure-frame/ef_saginaw.py`), so the pattern carries over.
  (The 9.50 in. on that drawing is the outside mounting feet, not the studs. I misread it at first and caught it
  before writing it down anywhere.) **The deck's holes do not carry over, on either box:** the shop program drills
  MK-01 for "#10 panel studs" (5.5 mm through, Ø11 and Ø16 counterbores; `fab/parts.py` at 499a3a4 and on PRs 504,
  511 and 517), and the CAD's own notes say the studs are 3/8-16 with Ø15.87 collars, the back two cut off and the
  front two cleared at Ø18 (`cad/README.md` lines 309-311). As programmed, the deck would not go over the studs.
  Found by the cold re-read. **Thin stainless parts in the direct beam's reach** (the independent check,
  [`reach-check.md`](reach-check.md) section 6): the hopper MK-28 (0.79 mm 304) at its left park, the stage shield
  MK-12 (0.91 mm 304) beyond 0.37 rad on +y, the end of the 416 deflector pin MK-27f in the nozzle's top (outside
  the T3's scan field, inside what the holder passes), and the 3/8 in. argon feed tube with the holder off, or with it
  on if the lens's pivot is under about 320 mm. The hopper also crosses the scan card's park point on every layer
  (PR 653), so a beam left on between layers lands on it. Damage, not escape. **Stale
  heights:** `process/out/ft1t3-optics.json` and the README's "about 152 mm above the bed" still have the lid 15.7 mm
  lower than the CAD does (163.8), and all of it moves again with the Wiegmann. The door has a continuous hinge, four screw clamps that stand proud of three
  edges, a hasp, and a welded ground stud that sits where the relief or the vent bulkhead is drawn (F5). The lid's
  swing was checked on the Saginaw's hinge pins (25 degrees); the continuous hinge has a different axis. The tongue
  switch needs a key insertion radius of 200 mm or more (*data sheet*), which matters on a 12 in. door.
- **Controls / firmware:** `ftctl/config.py` still sets S2's scan field to Ø62.1 mm, the EKSMA dump's mouth; the
  Kentek bought has a 50.8 mm target, and the diverging lens that protects it has a 5.4 mm clear aperture, to be
  centered within 0.5 mm (`fast-track/README.md` lines 747-748). So at S2 a beam more than about a millimeter off
  center lands on the lens's rim and holder at 18 kW/cm², or goes past them to the dump unspread: with the lens
  120 mm above the focus and the target 140 mm below the lens, as the README draws them, that is a Ø0.4 mm spot at
  about 640 kW/cm², some 4,000 times the target's 150 W/cm² rating (*calculated* from those two distances). S2's
  field should be a point. The harm is a dump and a week, and F2's S2 case if the beam lands on bare deck. The
  Ø62.1 itself is known from the Dec 18 review, and the README says it "still has to be redone". The repo also
  carries two head limits, ±0.26 / ±0.40 rad in `process/optics.py` and ±0.35 rad in `control/ftctl/config.py`
  line 254; the stage shield is in the beam's reach under the first and not the second. PosAck is out of the status mask (F6). The "now" build can't make permit P1
  without the trace analyzer's relay wired, and has no PERMIT RESET or LASER START button. **The daily proof
  test** (`commission.chain_proof_test`, the same on PR 510) opens "the beam tube" as one device; with a switch on
  each half-shell it has to open each on its own, as PR 500 already asks, or one shell's switch hides the other's
  fault (row 38). Its "lid alone" step may not be possible as drawn: by PR 500 the lid can't lift until the
  half-shells are off, which opens the chain first, so the lid's own switch is never shown to open a made chain
  (*suspected:* the checking helper's inference, not checked on the CAD).
- **Laser bring-up:** the G9SE's output contacts need at least 4 mA at 24 V (*data sheet*). The io-list gives the
  laser's interlock loops only an upper bound ("24 VDC from the laser, < 1 A", row L-02), not the real current. If it
  is under 4 mA, the contacts may fail to make (safe, but the laser won't arm). Measure it when the loops are mapped.
  Find in the laser's own manual whether its delivery cable carries a break-detection loop: nothing in the repo
  says, and the 2 m of fiber between the laser and the head is outside every enclosure (fault 37). The route as
  drawn has four bends at R 145 (`fast-track/README.md` lines 669-670): under the maker's 200 mm for a stressed
  fiber, and under the receiving draft's 200 mm (P-01) if that is a radius, which the draft leaves open. Settle it
  from the laser's own manual.
- **Electrical:** PR 653's system review found a protective-earth bond for the frame, the box and the head's
  housing "not stated", no DC fuse on the 24 V control bus (the performance-level calculation assumes one), no fuses
  or switch on the head's ±15 V rails, and two breaker ratings that disagree between documents. Not checked here.
  The Wiegmann's door has its own 1/4-20 ground stud (maker's drawing): the lid needs a bonding jumper to it, since
  a gasketed lid on a hinge is not a reliable bond. The room monitor's maker asks for a Class 2 supply (F4).
- **Gas and process:** the after-build vent needs an air mover (F11), which changes the gas panel. The 28-minute
  timed vent on PR 562 and the 19 minutes in PR 505's SOP are both for a flow that doesn't exist yet. The line
  relief's make is not chosen, so whether it can pass what a failed regulator delivers (PR 506's model figure is
  950 std L/min) is not shown; it also vents by the cylinder, ahead of every valve the room monitor closes
  (fault 24).
- **Shop programs:** the deck's top face needs the build plates' blast note before it is cut (F2), and the port
  bores should not be cut into the Wiegmann until their blanks or blocks exist.
- **Optics:** every number on the LSO sheet assumes a 5 mm collimated beam. If the collimator reads 7.5 mm, the spot
  is 51 µm and the beam on the deck and lid is 1.5 times wider. With nothing on the deck, a beam within about
  29 mm of the lens axis reflects off the bare deck straight back up through the stack toward the lens and head
  (the independent check, section 5). In FT-1 the block and nozzle cover that patch and at S2 the dump does; never
  fire with it bare. The blast note covers this too.

## Checks

| Script | What it does | Output |
|---|---|---|
| [`checks/beam.py`](checks/beam.py) | beam size and irradiance at the deck, floor, window, lid and beyond | `out/beam.json` |
| [`checks/fullfield.py`](checks/fullfield.py) | everywhere the head can point (±0.40 rad both ways), through the stack's openings, onto deck, floor and lid; the CAD's heights since Dec 29 | `out/fullfield.md`; the first run's stale heights in `out/fullfield-study-heights.md` |
| [`checks/burnthrough.py`](checks/burnthrough.py) | transient melt-through of 18, 16 and 14 gauge and 3 mm 304 (72 cases, 30 s) | `out/burnthrough.md` |
| [`checks/burnthrough_long.py`](checks/burnthrough_long.py), [`burnthrough_lid_long.py`](checks/burnthrough_lid_long.py) | the marginal cases and the lid, 300 s | `out/burnthrough-long.md`, `out/burnthrough-lid-long.md` |
| [`checks/plate_steady.py`](checks/plate_steady.py) | analytic thin-plate threshold | `out/plate_steady.md` |
| [`checks/validate_burnthrough.py`](checks/validate_burnthrough.py) | the model against twelve published steel tests | `out/validate_burnthrough.md` |
| [`checks/stoptime.py`](checks/stoptime.py) | energy, hand travel and exposure against the limits at 20, 515 and 1,015 ms | `out/stoptime.md` |
| [`checks/room_o2.py`](checks/room_o2.py) | room oxygen at Provo's pressure, with and without fresh air | `out/room_o2.md` |
| [`checks/failed_regulator_fresh_air.py`](checks/failed_regulator_fresh_air.py) | a failed regulator seat against the stated fresh air, with the flow held or falling with the cylinder's pressure (written to check the third re-read's row 5; its own script is `checks/reread3_fresh_air.py`) | `out/failed_regulator_fresh_air.md` |
| [`checks/relief.py`](checks/relief.py) | pallet set point and flow, box rise rate, lid force and sag, window stress | `out/relief.json` |
| [`checks/box_weight.py`](checks/box_weight.py) | which gauge fits the catalog weight | `out/box_weight.txt` |
| [`checks/lid_lobe.py`](checks/lid_lobe.py) | a second model of the lid (thin plate in x and y), and the lid against the width of the deck's reflection | `out/lid_lobe.md` |
| [`checks/lid_cad_height.py`](checks/lid_cad_height.py) | the same model with the lid at the CAD's height (spot Ø5.29 mm): what the stale height did to the lid tables | `out/lid_cad_height.md` |
| [`checks/lid_independent/`](checks/lid_independent/) | a helper's own model of the lid (enthalpy, rings, stiff integrator; melt left in place, and melt removed as a lower bound), its checks against exact solutions and its fit to the published tests | [`lid-independent.md`](lid-independent.md), and the raw `.json` files in that folder |
| [`checks/lid_rising_absorptance.py`](checks/lid_rising_absorptance.py) | the helper's lid model with the absorptance following the face's temperature (304 in air, one published curve): the S2 case, at each power step | `out/lid_rising_absorptance.md` |
| [`checks/rising_check/`](checks/rising_check/) | a helper's own model for the same case, written before it opened mine, and its runs with my property table | [`rising-check.md`](rising-check.md) |
| [`checks/leak_test_relief.py`](checks/leak_test_relief.py) | the lid leak test: what an open water tube passes at 70 mbar against what a wide-open needle valve delivers from 30 psig, and where the box settles | `out/leak_test_relief.md` |
| [`checks/leak_check/`](checks/leak_check/) | a helper's own calculation of the same, with the box's stresses and the energy at each pressure | [`leak-check.md`](leak-check.md) |
| [`checks/vent.py`](checks/vent.py) | how much air the after-build vent moves as drawn: diffusion, cooling, argon's weight | `out/vent.md` |
| [`checks/deck_lay.py`](checks/deck_lay.py) | how wide a machined deck's reflection is, from its finish (a simple model; corrected Dec 29) | `out/deck_lay.md` |
| [`checks/enclosure_light.py`](checks/enclosure_light.py) | loose light in the box on the dump and in a build; the view through an open port | `out/enclosure_light.md` |

Helpers. Eighteen helper agents in the first session, never more than two started by me at once: makers' data sheets
([`datasheets.md`](datasheets.md)), the literature ([`literature.md`](literature.md)), the LSO documents claim by
claim ([`claims-lso.md`](claims-lso.md)), the EHS documents claim by claim ([`claims-ehs.md`](claims-ehs.md)), the
comparison with the system review, after my findings were pushed
([`compare-system-review.md`](compare-system-review.md)), the independent beam-reach calculation
([`reach-check.md`](reach-check.md)), the cold re-read of this report ([`reread.md`](reread.md)), a second re-read
after its corrections ([`reread2.md`](reread2.md)), an independent model of the lid's burn-through
([`lid-independent.md`](lid-independent.md)), a third re-read of the text added since the first
([`reread3.md`](reread3.md)), a check of my final report against this file
([`final-check.md`](final-check.md)), an independent check of the rising-absorptance lid run
([`rising-check.md`](rising-check.md)), a second check of the final report after its rewrite
([`final-check2.md`](final-check2.md)), a check of one late fault row and of F1's credit to PR 500
([`key-check.md`](key-check.md)), a third check of the final report, of the passages changed after that
([`final-check3.md`](final-check3.md)), an independent calculation of the lid leak test's limits
([`leak-check.md`](leak-check.md)), a fourth check of the final report, of the leak test's rewrite
([`final-check4.md`](final-check4.md)), and the last safety read of every instruction
([`safety-read.md`](safety-read.md), applied in the retry session); and one in the retry session, an independent
check of its edits and of the parts of this file the last read had not reached ([`retry-check.md`](retry-check.md)),
and a second check of the rewrites that followed ([`retry-check2.md`](retry-check2.md)).
Each file says
what was read at first hand and what was not. The literature helper started two helpers of its own without being
asked, so for about 15 minutes four were running, against the request's limit of two. Later briefs forbade it.

What the checking helpers did not reach, so nobody takes them for more than they are. The first re-read did not
check `literature.md`, the insides of the heat models, about half the fault table's rows or the commits table. The
second covered the fault rows and the commits table, but not the bodies of F1, F3, F4, F5 (beyond its fix), F6, F7
and F9 again, nor
`literature.md`, the two claims files or the comparison file. The third read only the text added since the first
re-read's corrections, re-ran no script, and could not check the inferences marked "(my reading)" in the fault
table against any file. The first two checks of the final report compared it with this file and not with the design; the third and the fourth read only the passages changed since the check before, and the fourth did not rerun the two leak-test scripts. The key check searched the four earlier reviews by keyword and did not open the drawings or the CAD. The leak-test check took its plate, valve and pump figures from memory and modeled the tube dry. The reach check could not settle the lens's exit
pupil or the head's hard stop. The independent lid model holds the absorptance constant through each run, as I
asked it to, and so do mine. The rising-absorptance run follows one published curve, measured in 5 s exposures;
its check did not rerun my script, ran 14 of its 60 cases, and checked the melt-removed model only at 400 W. No
published test at the lid's conditions was found. F12 and fault row 37, which were added after the
first two re-reads began, were checked by the third (it corrected both). The retry check did not reach the first
session's draft comment, P-07e, P-07a, PR 500, PR 517, IPG's and SCANLAB's behavior on these points, or the 29
instructions the last read rated fine, and re-ran no script.

## The cold pass, as first pushed (commit 01a8de0a)

| # | Cold rating | Cold finding | Now |
|---|---|---|---|
| C1 | must-fix | A parked beam reaches the thin stainless box; the beam-catch strip is in no parts list | F2. The strip and the missing check stand. The reach was wrong: I had taken the gate's numbers; the direct beam stays on the deck, and the lid is reached by reflection |
| C2 | must-fix | 20 ms on the LSO sheet against 515 ms | F1, with the beam tube's half-shells added |
| C3 | should-fix | The fast stop is firmware only | F6, with the stuck mirror added |
| C4 | should-fix | Room oxygen | F4, with the monitor's relay added |
| C5 | should-fix | Pressure relief sized for the Saginaw door | F5, with the weep path added |
| C6 | later | What the E-stop does not do | F8 |
| C7, C8 | known, open | Performance level; the "now" build's gaps | F9, F10 |
