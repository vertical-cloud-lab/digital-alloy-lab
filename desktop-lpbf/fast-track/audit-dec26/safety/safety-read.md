# Last safety read: could doing what the report says hurt someone?

**Where this file comes from.** Written by a helper agent at the very end of the seventh pass of the first
session (it finished at 03:15 UTC on Dec 29, about 5:00 elapsed), as that session's last check: a read of every
passage in the [`README.md`](README.md) and in the draft of the final comment that asks a person to do something,
for whether doing it could hurt someone. That session's allowance ran out before the file was read or applied.
The retry session found it on the runner, checked each row (the table at the end of this file says how), and
applied all ten rows to the README (its eighth pass and correction 22). The differences between the README and
the comment are fixed in the README and in the final comment. Above the table at the end, this is the helper's
text, unedited except for this note and the file names in the next paragraph: "README" is this folder's
[`README.md`](README.md) at commit 26d21db4, and "the comment" is the first session's draft of its final comment
on issue 664, as it stood at 03:09 UTC.

**Verdict.** 42 instructions read (33 in the README, 9 groups in the comment). **29 fine, 12 need a caution
(9 distinct; 3 are the same step repeated in the comment), 1 unsafe as written.** The one unsafe item is the
README's fallback that lets the lid leak test be fed from the argon cylinder after all. The comment forbids
the cylinder outright, so the two files tell a person different things for the same step.

README = this folder's [`README.md`](README.md) at commit 26d21db4; comment = the first session's draft of its final comment on issue 664.

| Where, and the quoted words | Rating | Why | Words to add or change |
|---|---|---|---|
| README check 6, line ~1106: "If the cylinder has to be used after all: a fixed orifice of 0.5 mm ... and a water tube of 12.7 mm (1/2 in.) bore, so that neither limit needs a valve to be set right" | **unsafe as written** | The orifice limits the flow, not the pressure, exactly as the README says of the pump three bullets up. With the water tube kinked, pinched or its end under water, the pump stops at 0.1 to 0.25 bar; the cylinder goes on to the regulator's 30 psig (about 2 bar, some 30 times the test's stop, roughly 20 kN on the lid). Nothing but the "levels part" look stands in the way, and the sentence reads as if nothing needs watching. The comment says flatly "do not feed the lid leak test from the argon cylinder", so the README contradicts it. | Smallest: delete the sentence. Or end it with: "Even then the orifice limits only the flow: with the water tube blocked the box climbs to the regulator's full pressure, so this is a last resort, with the regulator at its lowest setting, the levels seen to part before each run, and the cylinder valve shut at every hold." |
| README F11, line ~931: "a small diaphragm pump or a regulated air feed with its own flowmeter on G-03's inlet" | needs a caution | Same pattern as the leak test: a regulated feed is slow only while its regulator and flowmeter valve are set right. Set wrong, shop air blows fast onto fresh condensate in the closed box (the flash fire the slow vent exists to prevent) and the pallet is the only relief. The comment's "an air mover" does not offer the feed. | "If it is a regulated air feed and not a pump, put a fixed orifice in it sized to the dust analysis's rate, so that a regulator or valve set wrong cannot blow air onto fresh condensate." |
| README enclosure item 1, line ~1146: "Repeat the survey during a full-power scan: at every seam and each blanked port during the first scan on powder" | needs a caution | (a) "wear the eyewear" sits only in the next sentence, about the relief; a reader can take the seam survey as done without it, on a box not yet shown to be Class 1. (b) It reads as "make the very first scan on powder a full-power one, with a person at the box", against F6's "keep full power off the first builds". | Change to "during the first full-power scan on powder (not the first scan on powder)", and add: "Eyewear stays on for the whole survey, seams and ports included: until it passes, the box is not shown to be Class 1." |
| README enclosure item 1, line ~1148: "Prop the pallet open with a shim before the box is closed and before any emission"; comment, Corrections item 3, third bullet | needs a caution | Nothing says to take the shim out. A shim left in leaves the relief open for the next powder build: argon and unfiltered condensate out at the lid, and a light leak. The propped relief also lets the bare-plate scan's fume out unfiltered beside the person with the meter. | "Tie a flag to the shim, take it out with the laser off before anything else is done, and write its removal on the survey sheet; the propped relief also lets fume out unfiltered, so keep the scan short and stand clear of the cap." |
| README F5, line ~847: "Lift the pallet by hand before every decay test (with the laser off; never during emission)" | needs a caution | "Off" can be read as "not emitting right now" while the laser is armed and a sequence is running; the relief has no switch, and the hand and face are at a Ø32 mm bore with a view into the box. Box gas also puffs out at the cap. (README only; not in the comment.) | Replace the bracket with: "(with the laser's key switch off and the key in your hand, not merely 'not emitting'; face to one side of the cap; never during emission)". |
| README F5, line ~854: "add 'the box's gauge reads zero' before the clamps are undone" | needs a caution | By the README's own figure a sealed box cools to about 100 mbar under room pressure. A gauge that reads only upward shows zero then too; a lid pried off a vacuum lets air rush onto fresh condensate at the operator's hands. | "A gauge that reads only upward also shows zero on a box under vacuum: if the lid resists, do not pry it; let the vent bring the box to room pressure first." |
| README F6, line ~890: "do PR 653's ten-minute guide-beam test ... with the clock, the data or the ±15 V pulled"; comment F6 "run PR 653's guide-beam test before first light at power" | needs a caution | Neither text gives the laser's state, or says where to look. A person pulling plugs at the head with the lid open should know the 1070 nm source cannot emit, and should not look up the red beam. Pulling the ±15 V plug on a live head may also harm it. | "Guide beam only: the interlock loops stay open for the whole test, nobody looks into the lens or along the red beam (watch the spot on a matte card), and the ±15 V is switched off at its supply unless the head's maker allows pulling the plug live." |
| README "When the room monitor is mounted", line ~1121: "run the maker's clean-air calibration; set the alarm relay to N.C.; ... pull the monitor's plug and see K4 drop"; README F4 line ~794 ("needs no test gas, so it doesn't wait for the bump-test kit"); comment "The room monitor" bullet | needs a caution | The four steps prove the 20.9 % point and the loss of power. None shows that the monitor alarms on low oxygen, so the cylinder could be connected behind a sensor that never moves. | "None of these shows that the monitor alarms on low oxygen: before the first argon, also see the alarm and K4 drop on a low reading (the maker's bump test)." |
| README F1 item 2, line ~270: "Give the test two pass marks: both loops, and one loop alone" | needs a caution | Timing "one loop alone" means holding the other loop closed, in practice a jumper on an interlock channel. The step does not say how it goes in or that it comes out. | "For the one-loop run, fit the jumper with the laser's mains locked out, tag it, keep the box closed, and take it out before anything else is done; note its removal on the test sheet." |
| README, paragraph under the fault table, line ~1217: "the proof test opening each half-shell on its own" | needs a caution | The laser's state during the proof test is not given. Read as "during emission" it is F1's own hazard, a shell off with the stop up to 515 ms late. I did not check the test's code. | "(with emission off: the test reads the relay, not the light)". |

**Fine as written** (README unless marked): F1 item 1 (the sheet), item 2 (stop time at S2 in the closed box,
E-stop with the box closed; the relay alone on the bench with no laser) and item 3 (the three fastenings);
F2 item 1 (blast, masking, flatness, the screwed-down cover sheet), "The check" with the pointer (its own
caution is enough: Class 2, read from the side, faces out of the line), items 2, 3, 5 and 6; F2 item 4 (wipe
the lid's underside: by P-07e's method, and it is one more reason for F12's stay); F4 (ask Facilities, duct or
time limit, move the orifice, the valve "after the line relief (not between the regulator and its relief)",
bench-test the relay, wall supply, calibrate before the cylinder is connected); F5's second-relief candidates
(the oil leg now carries its warning) and the relief's new window; F12's stay; arrival checks 1 to 5 and 7;
check 6 with the pump (not the cylinder, the open tube, the blocked-tube look, steps to 60 mbar, clamp on the
pump's hose only, hinge side and glasses); "When the laser arrives" (loops open, no jumpers; nothing asks for
power); enclosure item 2 (a blank or the filter, never a bare window); the paint mark on the key screws.
Comment: "Three things come first"; the Fix bullets of F1, F2, F3, F11, F4 and F5; the box and laser bullets
of "When things arrive"; Corrections item 3's first two bullets.

**Where the README and the comment differ for the same step**
- Leak test feed: the comment says never the cylinder; the README keeps a cylinder fallback (the unsafe row).
- Leak test: the comment offers "a hand bulb" as equal to the pump; only the README says a hand bulb can reach
  more pressure than the pump, and only the README has "end in air, into an empty bucket", the short bursts
  above 50 mbar and the soap. The comment does point to the README for the list.
- F4: the README says "duct the exhaust out of the enclosure" and "into the enclosure"; the comment says "the
  room". One word should be used, and it helps to say where the duct ends (outdoors or the building exhaust,
  as Facilities and EHS decide, not a corridor).
- Room monitor: the README says "see K4 drop"; the comment says "see the argon valves drop" (the stronger check).
- Survey: the comment drops "before any emission" and "or on a pole"; no change in meaning.
- F11: the comment says "an air mover"; only the README offers the regulated air feed.
- F5's "lift the pallet by hand" is in the README only.

**Not reached**
- PR 653's guide-beam test, PR 505's procedures (P-07e, P-07a), the day-0 documents and the proof test's code
  were not opened, so the cautions on F6 and the proof test rest on the report's wording alone.
- README lines outside the listed passages, the 21 corrections at its top, and the fault table's rows.
- No numbers were checked. The 2 bar and 20 kN in the unsafe row are my arithmetic from the task's 30 psig and
  the box's 16 x 12 in. door; treat them as rough.
- One read, alone, in about six minutes: nobody has checked these ratings.

## What the retry session did with each row

Each row was checked before it was applied; "checked against" names what was read in the retry session, at the
commits in the README's table. Line numbers are the helper's, from the README at 26d21db4.

| Row | Agreed? | Checked against | Now in the README |
|---|---|---|---|
| Check 6, the cylinder fallback (unsafe) | yes | The README's own bullet on the pump ("limits the flow, not the pressure") holds for an orifice too. My arithmetic: a 0.5 mm orifice at 30 psig passes about 4.5 std L/min of argon (choked flow, discharge coefficient 0.8), which raises the 23.5 L box about 3 to 4 mbar a second against a blocked tube, past 60 mbar in about 20 s, toward the regulator's 30 psig (2.07 bar: 17 kN on the area inside the collar, 25 kN on the whole door; the README's chamber-study figure is 3 to 4 kN at 345 mbar) | the fallback deleted; check 6 says never the cylinder, not even through an orifice (correction 22) |
| F11, a regulated air feed | yes | PR 506's room sheet, `day0/cb154-facility.md` (2837a3a): the room's compressed-air line is "35 CFM at 80–100 psi", so a regulated feed would hang off a line that can deliver far more than the vent's 10 L/min | F11's fix asks for a fixed orifice sized to the vent's rate in any shop-air feed |
| Enclosure item 1, the survey | yes | F6 in the README ("keep full power off the first builds"); in the old text "wear the eyewear" followed the relief's clause | the first full-power scan on powder, whenever that comes; eyewear for the whole survey |
| Enclosure item 1, the shim | yes | The README's table of openings: the relief sits "under a cap with side windows", so a shim left in is a gas path and a light path at the next build | a flag on the shim, out with the key switch off before anything else, its removal on the survey sheet; stand clear of the cap's fume |
| F5, lifting the pallet by hand | yes | nothing beyond the README; the helper's reading of "off" stands | "the laser's key switch off and the key in your pocket", face to one side of the cap |
| F5, "the box's gauge reads zero" | yes | PR 506 `wiring/GAS.md` line 22 (2837a3a): the box gauge is a Dwyer Magnehelic 2010, "0-10 in. w.c., i.e. 0-24.9 mbar", so it reads only upward. The README's fault row 23 has every valve closed after a power cut, and F5 has a sealed box about 100 mbar under after cooling | if the lid resists, don't pry it; let the vent bring the box to room pressure first |
| F6, the guide-beam test | yes, with one addition | PR 653 at 43c39a4: `review/system/3-beam-stopped.md` §5 proposes the bench test "pulling J2 and then each pair in turn"; `7-changes.md` row A7 asks for the "head supply last on and first off, and off before the Pico is flashed or J2 unplugged", and `6-people.md` says those connector rules are "what the board survives". So each break is made with the head's supply off. PR 505's alignment draft (`06d-alignment.md`, 59cf1d8) already has the guide laser only with the loops open (§2 rule 1, §6 step 1) and "Look at the spot, never along the beam" (§2 rule 7); the README now says so | guide beam only, loops open, the spot on a matte card seen from the side, each break made with the head's supply off, the ±15 V switched off at its supply |
| Room monitor, no test of the alarm | yes | The maker's manual as quoted in `datasheets.md` ("The detector's performance should be tested regularly by using gas"); the $35,000 build defers the kit (S23) "before the room O2 monitor's first scheduled bump test (within the first month)" (`budget-35k/README.md`, 499a3a4); P-01 §6.1 says to borrow EHS's test gas until then (59cf1d8); `commission.room_o2_bump_test` exists as a monthly check (bda5bdc) | a gas test of the alarm and K4 before the first argon, in the arrival list and in F4's fix |
| F1, the one-loop timing | yes | the README's own F1 item 2: the relay opens both loops together, so timing one loop alone means holding the other closed | the jumper named as a deliberate defeat: the LSO approves it, mains locked out, tagged, box closed, out and recorded before anything else; or take the maker's 1,015 ms |
| The proof test's laser state | yes, and the code already does it | `control/ftctl/commission.py`, `chain_proof_test` (bda5bdc, the same at 6b4855a and 499a3a4): its docstring says "with the laser off", and its first line is `sup.m.laser.emission(False)`. PR 505's operating SOP (`06a-operating-sop.md` line 89, 59cf1d8): "The chain's proof test, with the laser off" | "(with emission off, as the test's code and PR 505's operating procedure already have it)" |

**Four of these rows were wrong as first applied** (the survey, F1, F6 and F11), and two small ones (the box
under vacuum, "the key"), as an independent check found ([`retry-check.md`](retry-check.md)). The "Now in the
README" column above records what was first applied; the README's correction 23 says what replaced it: the survey
at the first scan on powder and at each power as it is first used, with eyewear until each passes; the one-loop
timing with a test switch in series, never a jumper; the guide-beam test's live breaks left to a means made for
them; the vent's orifice sized at the line's full pressure; argon, not the air vent, to bring up a box under
vacuum; the chain's key switch; and no hand bulb.

Of the helper's six differences between the README and the comment: the cylinder is fixed by the first row; the
README now asks to see both argon valves close, as the comment did; F4 in the README now says which enclosure it
means and where a duct should end. The final comment recommends the pump and not the hand bulb (and the README now does too), says "an air
mover" with the orifice caution, and gives the pallet-lifting step's new wording only by pointing to the README.

What this table does not cover: of the helper's own "Not reached" list above, the retry session opened PR 653's
guide-beam test, the proof test's code, PR 505's alignment draft and its operating SOP for these rows, but not
P-07e, P-07a or the day-0 documents. The retry session's
own edits were checked once more by an independent helper; see the README's eighth pass.
