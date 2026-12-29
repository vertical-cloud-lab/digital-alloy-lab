> **Where this file comes from.** A helper agent wrote it on Dec 29, 2026 for the FT-1 safety audit (issue 664). It
> was given the audit's README and the design files, and told to check every quote, number and rating against the
> files and to argue against F1 and F2. It had not seen the audit's working. **Its line numbers are for the
> README at commit b8b6891f**, the version it read; the README has since been corrected for every row below, so
> the lines have moved. "The author" is the audit's main session. Rows 3, 4, 6, 7 and 39 rest partly on its own
> estimates, which I checked before acting on them: I agree with all but row 39's distances (the design's README
> puts the dump lens 120 mm above the focus, which gives the larger figure) and with row 8 only in part (its
> corrected numbers are the sine case's hard edge; `checks/deck_lay.py` now gives both lay shapes).

# Re-read of the FT-1 safety audit (Dec 26, 5 of 8)

Checked: `README.md` against `the repo at 499a3a4` (499a3a4) and `the PRs' own heads`.
Started 00:29 UTC, finished 00:54 UTC, Dec 29 (25 minutes).

**The report changed four times while I read it.** I started on commit 8a1b224d (839 lines), and the audit's
repo then moved to 5a4ebbe5, 19dc6f27 and b8b6891f (911 lines). I read each diff. **Line numbers below are for
b8b6891f.** Two things I had found were fixed by the author meanwhile and are not in the table: the bench stop-time
test with the loops closed, and "tool screws cover the stop time". If the report has moved again, re-check the lines.

**And it is still moving.** At 00:50 UTC the audit's working tree had uncommitted edits on top of b8b6891f: F3's
"who" cell (line 67), a new "Lifting the laser" bullet (lines 816-818, so later lines shift by 3), and a re-run of
`checks/fullfield.py` with a second set of heights (`checks/out/fullfield-cad-heights.md`, new). I did not check
those, but see row 40.

Light scripts re-run from a copy (`a scratch copy of `checks/``): stoptime, room_o2, relief, vent, beam,
plate_steady, box_weight, enclosure_light. All eight reproduce the committed `checks/out/` files exactly.
`deck_lay.py` (added in b8b6891f) was not on my list; I read its 51 lines and its output instead.

## 1. Problems found

Severity: wrong fact / wrong number / unsupported / overstated / unclear / nit. Most important sections first.

### Findings table, F1, F2, F3

| # | Where (line, words) | What is wrong | Evidence | Severity | Corrected text or number |
|---|---|---|---|---|---|
| 1 | F1, lines 103-105 "four screw clamps ... So the lid is the slow guard, slower than any stop time here"; fault row 1, line 670 "four screw clamps take longer than the stop" | The reasoning does not hold. The clamps are undone before the lid's switch opens. The tongue switch opens only when the lid lifts 6 ± 3 mm at the key. What counts is the time from the switch opening to access, and the clamps do not lengthen it. The report's own F1 fix says this about tool screws (lines 131-132: "This does not shorten the exposure once a switch opens") | `datasheets.md` line 265 (pretravel 6±3 mm); README lines 131-134 | unsupported | "Not through the lid first: the lid can't lift until the tube's half-shells are off, and that opens the chain (PR 500 `safety-pl.md` lines 20-22, 92-93). Once its clamps are undone the lid opens as fast as any lid, so PR 500 §7's timing still has to be done" |
| 2 | F1 fix 3, lines 129-130 and 140: "about 100 ms as drawn (150 mm or so at ISO 13855's 1.6 m/s)"; "under about 100 ms, the toggle clamps were fine" | ISO 13855 gives 2.0 m/s for a hand at distances up to 500 mm; 1.6 m/s is its figure beyond 500 mm. The report's own table header says "1.6-2.0 m/s". The 150 mm has no drawing dimension behind it | The audit's own `checks/stoptime.py` line 14: "2,000 mm/s (hand, short reach), 1,600 mm/s (walking / longer reach)". 150 mm ÷ 2,000 mm/s = 75 ms | wrong number (unsafe side) | "about 75 ms (150 mm, my estimate, at ISO 13855's 2.0 m/s)"; pass mark 75 ms |
| 3 | F1 table, column "Diffuse reflection seen at 0.3 m ... (reflectance 0.5)", 3.0 / 6.7 / 7.9 | The numbers are right for 400 W landing on a matte surface 0.3 m from the eye. Inside the opened tube there is no such surface: the beam passes through air and the window. What a person sees there is the bed's scatter coming back up through the Ø90 window. The column is then used for row 2 ("open to view") | My estimate: 0.5 × 400 W × cos 10° ÷ (π × 45² cm²) = 31 mW/cm² at 0.45 m from the spot; the 0.5 s limit is 10.6 mW/cm²: about 3 times the limit, not 6.7 | overstated | Say the column is for a hand or tool put in the beam; for a look into the open tube, about 3 times the limit at 515 ms (still over) |
| 4 | F2, lines 229-232: "by a mirror that stops following ... (F6: one fault, unseen), or by one lost data pair ... turns every vector along the dead axis into a standing spot" | One stuck mirror or one dead axis does not make a spot that stands for the 6 to 73 s the lid tables need. The spot stands only for one vector's time. The live axis then steps by the hatch spacing, or sweeps a line. All of the lid tables (`burnthrough-lid-long.md`, `lid_lobe.md`) are for a beam that does not move | PR 653 `3-beam-stopped.md` line 49: "The beam moves on one axis only. A vector that runs along the dead axis becomes a standing spot for as long as that vector lasts, tens of milliseconds, again and again"; line 241: "A dead axis draws a line". The report's line 230 drops "tens of milliseconds". My arithmetic: 0.1 mm hatch, 10 mm vectors at 1 m/s: the spot creeps at about 10 mm/s and crosses a Ø5 mm lid spot in about 0.5 s. A line retraced over 10 mm is the report's own "streak 5 × 15 mm" row, which holds at 225 W at every absorptance (`lid_lobe.md`, 14 ga: 1,226 / 1,381 / 1,534 K) | overstated | "After one scanner fault the lid sees a line or a creeping spot, which the tables say it holds at recipe power. A spot that stands needs both axes stopped with the gate still pulsing, or a commanded dwell with both field limits failed: two faults" |
| 5 | Findings table, line 66: F2 rated **must-fix** | The evidence carries must-fix for the documents (rows verified, see section 2). It does not carry must-fix for the hardware: by the report's own words (line 236) the hole "is unlikely", and with row 4 above it needs two faults, a near-mirror deck and a dirty lid. The rules say "don't inflate" | Lines 227-238; row 4 above; row 9 below | overstated (rating) | Split it as F3 is split: "must-fix for the documents; should-fix for the deck's finish (free if noted before the deck is cut)" |
| 6 | F2 fix 1, lines 292-304: blast the deck; "a blasted face absorbs more, so a stalled full-power beam would melt a pit ... the deck is still the guard" | The fix is not shown to hold in the case it is for. A melted aluminum surface is smooth again, so the blast is gone at the spot exactly when the beam stands on it. What a reflection off a sub-millimeter molten pool does is not looked at. The same margin applies to the faced deck: 370 K is for absorptance 0.2; at the gate's own "hot absorptance 0.40" (`pareto/safety/README.md` line 631, "melt pool 0.48 mm") the faced deck melts too | My recompute of the report's formula: ΔT = A·P ÷ (√(2π)·k·w) = 368 K at 0.2, 551 K at 0.3, 735 K at 0.4 (k 167 W/mK, w 0.52 mm); 6061 melts after a rise of about 560 K | unsupported | Add: "once the spot melts, the surface there is liquid and smooth; the blast is credited only up to melting. Not checked: where a molten pool sends the beam" |
| 7 | F2 fix 1, line 295: "A blasted aluminum cover sheet laid on the deck does the same if the deck is already made" | No thickness is given. The 550 to 740 K figure is for a 10 mm plate. A thin loose sheet has far less conduction, melts through, and the beam is then on the faced deck again | Thin-plate estimate for 1 mm sheet: 140 W ÷ (2π × 167 × 0.001) × ln(100) ≈ 610 K, over the melting rise | unsupported | "a blasted aluminum sheet 3 mm or thicker, screwed down flat" or drop the sentence |
| 8 | F2, lines 219-226 and `checks/deck_lay.py`: "half-width is about 1,600 × Ra ÷ the marks' pitch"; ±10° to ±26°, ±2.6°, ±1.3° | The half-width quoted is larger than the largest deflection the model's own sine surface can make. Max slope of the sine is π²·Ra÷pitch, so the reflection cannot leave ±2π²·Ra÷pitch = ±1,131 × Ra÷pitch degrees. The script takes a Gaussian's 1/e² width (4 × RMS slope), which is √2 past that edge. A sine lay also piles the light at the two ends of the streak, not the middle as `lid_lobe.py` assumes | `deck_lay.py` lines 4-6 and 38; my arithmetic: Ra 3.2/0.5 mm: ±7.2°; 3.2/0.2: ±18°; 0.8/0.5: ±1.8°; 0.4/0.5: ±0.9° | wrong number (unsafe side; conclusion unchanged) | ±7° to ±18° at the drawing's ceiling (still holds), ±1.8° and ±0.9° for the fly-cut faces |
| 9 | F2, line 275: "The two disagree by up to a factor of 1.6 near the threshold and agree on which cases hold" | They do not agree on which cases hold. 14 ga, 225 W, absorptance 0.80: the first model goes through at 73 s, the second has the back not molten in 300 s. That is the one case line 232 and the lid table ("14 ga at 250 W ... 73 s") rest on. Also 16 ga, 360 W, 0.35: "mean molten at 69 s" against "holds" | `checks/out/lid_lobe.md` section 1, rows 5 and 10; `burnthrough-lid-long.md` row 16 | overstated | "agree except at the margin: 14 ga at 225 W and 0.80 goes through at 73 s in one model and holds for 300 s in the other" |
| 10 | F2, line 284: "the same model matches the twelve published times for absorptances of about 0.3 ... to 0.67" | The output shows a fitted absorptance for 6 of the 12 (0.35 to 0.67). Four are "below 0.35" with no value (the model is faster than the test even at 0.35: 1 mm, 4.5 kW, Ø26.1: 1.88 s against 2.94 s). Two are flagged "outside 0.35-0.80". "About 0.3" is not in the output | `checks/out/validate_burnthrough.md`, last column | overstated | "matches six of the twelve with absorptances of 0.35 to 0.67; for four thin-sheet tests the model is faster than the test even at 0.35, and two fall outside the range tried" |
| 11 | F2, line 164: "No full-field check exists. `cad/ft_checks.py` tests the working beam only" | `ft_checks.py` does compute the field each opening passes and says where a full-field command goes: "a command to its full field would put the beam on the window stack and the tube". What is missing is where the beam that passes lands. The report uses that Ø106 itself as a cross-check (line 181) | `cad/ft_checks.py` lines 1303-1313; `fast-track/README.md` lines 393-395 | overstated (minor) | "No check of where a beam that passes the stack lands. `ft_checks.py` has the field each opening passes (#348) and stops there" |
| 12 | F2 table, lines 172-176: "never", "yes, anywhere outside the bed block", "for every one of those points" | The README does not carry the script's own list of what the model leaves out (hopper, collector, cups, the deck's cut-outs). The recoater, the stage and its shield are in neither. Also, the line the report cites for "faced 1/2 in. plate" offers a second route, "3/8 in. plate ... can go to SendCutSend", which would be as-rolled faces, not faced | `checks/fullfield.py` lines 17-19; `fab/README.md` line 1271 | unclear | Add the omissions to the table's caption; make the blast note apply to either plate route |
| 13 | Whole report: "the Wiegmann" as the box, "about Dec 30" (line 67), "machined on Jan 4-6" (lines 65, 127, 294) | The audited files do not say this, and the report gives no source. E1 is still the Saginaw; a stock box is only a fallback with "vendor to choose". "Wiegmann" and "SSN4161208" are in no PR copy. "Jan 4-6" appears only as work and delivery days. F5, F2's gauge and both lists rest on it | `fast-track/parts.csv` line 57; `shop/jan4-changes/power.csv` line 26; `shop/order-now.md` line 805; grep of `every PR's copy of `desktop-lpbf`` (0 hits) | unsupported (source missing) | One line under "What was read": where the box choice, its arrival date and the machining dates come from (the request, an order record) |
| 14 | F2, line 185: "On the lid, 253 mm of path later" | 253 mm is from the focus (52.7 + 200). The lid is 200 mm after the deck. Same paragraph: the faced deck's absorptance is 0.2 for the temperature rise and 0.1 for "about 90 % reflected" | `checks/out/beam.json`; `fullfield.py` (Z_DECK −52.7, Z_LID 148.12) | nit | "200 mm above the deck (253 mm of path from the focus)"; say each absorptance is the safe-side one for its use |
| 15 | Findings table, line 66: "a sooted 14 gauge sheet holds for 6 to 30 s" | In the body, sooted is the 0.80 column: 6 to 9 s. 19 to 31 s is the 0.60 column, "hot or lightly oxidized" | Lines 188-196, 201 | nit | "an oxidized or sooted 14 gauge sheet" |
| 16 | Findings table, line 67: "differs ... in 20 places" | No count of 20 exists. `claims-lso.md` has 23 contradicted and 13 inconsistent; F3's table has 11 rows plus 4 | grep counts in `claims-lso.md`: SUPPORTED 68, CONTRADICTED 23 | unclear | "in 23 places (and 13 more where the documents disagree with each other)" |
| 17 | F3 row 6, line 330: "PR 506 wires three, one on each half-shell" | Reads as three half-shells | PR 500 `safety-pl.md` line 199: "the lid and the beam tube's two half-shells" | nit | "PR 506 wires three: one on the lid and one on each half-shell" |
| 18 | F2 fix 1, line 299: "Check on day 0 with the red guide beam on the deck" | The guide beam has to point at bare deck, off the bed, which both field limits refuse (FIELD_LIMIT, FW-7). The fix does not say how or when | `control/ftctl/supervisor.py` line 777; PR 556 `xy2-100/README.md` line 366 | nit | "at S1, before the bed block is fitted" or name the override |
| 19 | F1 fix 3, lines 135-137: "manually operated delay device"; from memory of ISO 14119, not read here | A quoted term from a standard, by memory, in a fix list. The report says so itself | Line 136 | nit | Read the clause or drop the quotation marks |
| 20 | F1, line 101: "A tongue switch opens after 6 ± 3 mm of travel" | 6 ± 3 mm is pretravel. The guaranteed (direct) opening needs "10 mm min." and "60 N min." | `datasheets.md` line 265 | nit | "opens after 6 ± 3 mm (10 mm for a welded contact)" |
| 40 | F2 table, lines 172-174: "a sliver of floor 2 to 4 mm", "1,000-2,900 mm²", "up to 133-197 mm", "None go to a wall ... the same" | The author's own uncommitted re-run with the CAD's heights gives other values for the same quantities: 254 to 479 mm² of floor with the holder off (committed output: 19 to 107), 68 to 85 mm² of reflections onto a stainless wall with the holder off (committed: 0), 1,282 mm² of bare deck for the T3 bed at k 0.58 (README: 1,000), lid hits out to 141-203 mm (README: 133-197) | `checks/out/fullfield-cad-heights.md` in the working tree at 00:50 UTC, against `checks/out/fullfield.md` at b8b6891f | unclear (two values for one quantity, not yet reconciled) | Say which heights are right, then redo the table; "None go to a wall" does not hold with the holder off in the second run |
| 41 | `checks/out/fullfield.md`, column "Beam center's margin to the deck's front edge", rows B and C at k 0.86: "0.7 mm" | The column is taken only over points that land on the deck (`fullfield.py` line 141), so it reads "0.7 mm inside" in the same rows that put 19 to 107 mm² on the floor | `fullfield.py` lines 124, 141, 153 | nit | Print "past the edge" for rows with floor hits |
| 21 | F2, lines 187-192 against `box_weight.py` | 14 gauge is 1.90 mm in the burn-through runs and 0.0781 in. (1.98 mm) in the weight check; 16 gauge is 1.52 mm and 0.0625 in. (1.59 mm). Safe side | `checks/out/box_weight.txt` | nit | Say the runs use the thinner carbon-steel gauge on purpose |

### F4, F5, F6, F11, the Jan 4 lists, "When the box arrives"

| # | Where | What is wrong | Evidence | Severity | Corrected text or number |
|---|---|---|---|---|---|
| 22 | F4 item 1, line 359: "one first-coupon build on the Ø40 bed (3.3 m³ of argon) ends at about 19.1 %" | 3.3 m³ has no source in the report, in `room_o2.py` or in its outputs. The script itself gives 95 min to 19.5 % at the Ø40's 27 L/min. The design's 15 mm Ø40 build has 4 h 21 min of layers | `checks/out/room_o2.md` row 1; `claims-ehs.md` line 160 (C60, `sim-15mm-d40.json`). 27 L/min × 261 min = 7.0 m³; 20.9 × exp(−7.0/37) = 17.3 %. 3.3 m³ is only 2 h | unsupported (could be worse than stated) | Give the build length. For the 15 mm Ø40 build: "passes 19.5 % at 95 min and ends near 17.3 %" |
| 23 | F5, line 447: "345 mbar is about 3 kN on the lid" | The report's own script gives 12.39 N per mbar on the 16 × 12 in. lid | `checks/out/relief.json`: 2,477 N at 200 mbar → 4,274 N at 345 mbar. 2.9 kN only on the collar opening (342.9 × 241.3 mm, `cad/README.md` line 314), which the report does not name | wrong number (against its own script) | Use one area: "about 3 kN inside the gasket line (4.3 kN on the full 16 × 12 in., as `relief.py` counts it)" |
| 24 | F5 fix, line 467: second relief "a spring check valve of 1/2 in. bore that cracks at 1/3 to 1/2 psi" | The fix asks for "a second relief of a different kind from the pallet" because the pallet can stick. A spring check valve with a soft seat is the same kind: a seat that condensate can glue. It is a second unfiltered path. No flow at its cracking pressure is given, which is GAS.md's own reason for not buying a catalog valve | PR 506 `wiring/GAS.md` line 104: "None of these publishes a flow at the set point" | unsupported (fix may not fix) | Put the oil-filled leg first (it cannot stick); give the check valve's flow at 60 mbar or leave it out |
| 25 | F4 fix, line 419: "a normally closed valve at the regulator's outlet, held open by K4" | Placed before the 40 psig line relief, it dead-ends the regulator with no relief when it closes. GAS.md's order is regulator, relief, hose | PR 506 `wiring/GAS.md` lines 26-27 | unclear | "after the line relief, before the hose" |
| 26 | F11, lines 71 and 540: rated should-fix | By the report's own rule (must-fix = could hurt someone) the evidence carries more. No fault is needed (row 30): in the $35,000 build a timer shows SAFE TO OPEN on a box near 2.5 % oxygen with fresh condensate, "at arm's length". The one barrier is a handheld meter the lab does not own. F2 is must-fix on a chain the report calls unlikely | Verified: `control/README.md` lines 141-143; io-list G-03, G-10 (option, qty 0); `supervisor.py` line 892; `vent.py` re-run | unsupported (rating too low by the report's rule) | "must-fix before the first powder build" (not a Jan 4 blocker) |
| 27 | Machining table, line 606: "The deck's stud holes: No change expected"; line 847: "so the deck's stud holes carry over" | The pattern carries over. The holes do not fit either box. The fab model drills "5.5 through" for "#10 panel studs (4.8)" with Ø11 and Ø16 counterbores. The CAD's README says the studs are "3/8-16 collar studs ... with a Ø15.87 collar whose top is 12.7 mm up, not #10 studs", the back two "are cut off flush" and the deck "clears the front two (Ø18, no longer the fab deck's #10 counterbores)". PRs 504, 511 and 517 still carry the #10 holes. The stud's height differs too: 5/8 in. (15.9 mm) on the Wiegmann's drawing against 28.6 mm in the CAD's Saginaw, so the clamp cups and nuts may not carry over either | `fab/parts.py` lines 439, 472-476, 487; `cad/README.md` lines 309-311; `datasheets.md` line 473 | wrong fact (in a list for Jan 4-6) | "Same stud pattern. But `fab/parts.py` still drills the deck for #10 studs; the studs are 3/8-16 with Ø15.87 collars. Fix MK-01's stud holes before it is cut (mechanical audit)" |
| 28 | Orders table, line 589: "(the argon line's flowmeter starts at 17.7 L/min, above the vent's 10)"; line 586: "the reset button's second contact block" | G-03's tee is after the flowmeter, so vent air never passes the meter, whatever its range. The reset button's second block is needed only with a second relay ("so one press resets both relays"), which the table does not list | PR 506 `wiring/GAS.md` line 32; PR 500 `safety-pl.md` lines 42-44 | nit | Drop the bracket; add "only with the second relay" |
| 29 | "When the room monitor is mounted", line 632 | The list sets the relay to N.C. but does not turn the 4-20 mA loop on. The manual has it "selectable to off (default) or on", and the supervisor faults on a lost loop | `datasheets.md` line 334; io-list G-07 | nit (omission) | Add "turn the 4-20 mA output on" |
| 30 | F5, line 449: 2 L/min reaches 345 mbar "in about 5 minutes" | That is the gross-volume end only. The same range that gives "5 to 7 s" gives 3.3 to 5 min | 345 ÷ (49.4 × 2/86) = 300 s; 345 ÷ (74.1 × 2/86) = 200 s | nit | "in 3 to 5 minutes" |

### Fault table, the enclosure, F7-F10

| # | Where | What is wrong | Evidence | Severity | Corrected text |
|---|---|---|---|---|---|
| 31 | Row 2, line 671 "yes, for up to half a second"; line 709 "no automatic stop that reaches the cause: 2, ..." | Row 2 has an automatic stop that reaches the cause: the chain, within 515 ms. As designed the firmware also drops the gate on SAFETY_OK. Half a second is the rated bound with the firmware not counted and the laser at the maker's limit | PR 556 `xy2-100/README.md` FW-10: "SAFETY_OK (IN3) low stops the list"; `spec.md` line 203 | overstated | "yes, for up to 515 ms if the firmware's gate stop does not act (milliseconds if it does)"; take row 2 out of the "no automatic stop" list or reword the list |
| 32 | Line 710: "Rows 9, 26, 34 and 36 end with no detection at all" | Rows 12 ("nothing on the board"), 19 ("nothing: one analyzer"), 32 ("nothing electrical") and 35 ("nothing") say the same. Row 19 ends in "fire or deflagration in the box" and is in neither summary list | Lines 681, 688, 703, 706 | unclear | Recount both lists from the table |
| 33 | Row 6, line 675: "Safety relay loses 24 V" | The effects listed (argon closed, heaters off, motion stopped, monitor dark) are those of the whole 24 V control supply failing. If only the relay's feed fails, the argon and heaters stay on | PR 506 `control/diagrams/draw.py` line 177 (one 24 V supply feeds all of them) | unclear | Rename "The 24 V control supply fails" |
| 34 | Row 12, line 681: "on, standing still, until the E-stop" | Not shown. While the list runs the beam moves. The row does not say what the power set point and the supervisor's EMOFF do afterwards; the report's own open item (line 793, "What the laser emits at 0 V with the gate high is unknown ... 40 W") bears on it | `control/README.md` line 141 ("End of a build. EMOFF") | unsupported | "on at whatever the set point line holds, until the supervisor's EMOFF or the E-stop" |
| 35 | F9, line 74: "the cross-channel short and the thermostats are **new**" | PR 500 already asks for "The separate cables: run channel 1 and channel 2 from each device in their own cable" and already rates the bimetals PL b. What is new is Omron's wording | PR 500 `safety-pl.md` lines 48 and 72 | overstated (minor) | "known (PR 500 asks for separate cables); Omron's conditions are the new evidence" |
| 36 | Enclosure, line 653: "absorbs all but about 4 %: 18 W" | 18 W is 4.5 % of 400 W | `checks/out/enclosure_light.md` (3.5 % + 1 %) | nit | "about 4.5 %" |

### Compared with the earlier reviews, and the notes for other audits

| # | Where | What is wrong | Evidence | Severity | Corrected text |
|---|---|---|---|---|---|
| 37 | Line 774: "Numbers agree within 5 %" | True for 16.0 % against 15.4 %. The times differ by 13 % (26 against 30 min for 86 L/min) and 200 against 300 L/min are not the same case | PR 561 `recompute/R12-room-o2/result.md` lines 15, 19, 20 | nit | "The percentages agree within 5 %" |
| 38 | Line 792: "the two-step test at first emission" | PR 653 calls it "the two-minute test at first emission (A2)" | PR 653 `review/system/README.md` line 64 | nit | "two-minute" |
| 39 | Line 856: "thousands of times its 150 W/cm² rating" | No calculation is given. It depends on where the lens sits against the focus | My estimate from `fast-track/README.md` lines 745-748 (26.1 mm spot at 140 mm, f −12.24 mm): about Ø2.1 mm at the lens, so the lens is about 107 mm from the focus. Unspread beam on the target: Ø0.65 mm, about 1,600 times at peak, if the lens is above the focus; Ø4.9 mm, about 30 times, if below | unsupported number | "tens to about a thousand times" or show the geometry |

**Count: 41.** Wrong fact 1 (27). Wrong number 3 (2, 8, 23). Unsupported 9 (1, 6, 7, 13, 22, 24, 26, 34, 39).
Overstated 8 (3, 4, 5, 9, 10, 11, 31, 35). Unclear 6 (12, 16, 25, 32, 33, 40). Nit 14 (14, 15, 17-21, 28-30, 36-38, 41).

Rows whose evidence is partly my own estimate rather than a file or a script: 3, 4, 6, 7 and 39. Rows 5 and 26 are
judgments on ratings. I did not open ISO 13855 itself; row 2 uses the two speeds as the audit's own script states them.

## 2. F1 and F2 argued the other way

**F1 survives.**
- The sheet: not in dispute. PR 500 §7 line 280 has "up to 515 ms" and "1,015 ms"; the sheet still has 20 ms
  (`day0/lso-numbers.md` line 24). Nothing has been sent, so it is a draft error with a deadline.
- The tube: I looked for a lock, a delay, a rated fast path or a procedure step that already covers it. None.
  The D4NS-2CF does not lock. The firmware stop FW-10 exists and is not rated ("firmware only", `spec.md` line 203;
  "not a safety function for people", line 98). The procedures open the half-shells on every build (PR 505
  `07a-hopper-fill.md` line 130, `07e-depowder.md` line 75) with no step that waits on the laser. PR 500 §7 times the
  lid only.
- What weakens it: 515 ms is a generic bound, not this laser's; with the firmware working the gate drops in
  milliseconds; the eye column overstates the tube case (row 3); the lid argument is wrong (row 1); the pass mark
  should be 75 ms (row 2). None of these removes the finding.

**F2 survives for the documents, not as a must-fix for the hardware.**
- Stands: the strip is in no build file. A search of `fast-track` at 499a3a4 and of PRs 504, 505, 506 and 562 finds
  it only in `day0/README.md` line 55 and `day0/safety-equipment.md` lines 34, 85, 115, 301. Line 29-34 lists it under
  "What stays as it was". The gate's landing check (LAS-13, `pareto/safety/README.md` line 232) was never run. The
  chain's four thermostats are on the tube and the window ring only (io-list S-12).
- Against: the design already limits the field at the stack and puts an over-field beam "on the window stack and the
  tube", where the thermostats are (row 11); two field limits and the dwell permit stand before a commanded dwell;
  one scanner fault gives a line or a creeping spot (row 4); at recipe power the report's own tables hold the 14 gauge
  lid except sooted over a mirror, and the two models disagree on that case (row 9). A deck dusted with powder after
  the first build is also not a mirror, though nobody can count on that.
- The blast note is cheap and worth doing, with rows 6 and 7 added.

## 3. Checked and found right

| Section | Quotes and file facts confirmed | Numbers recomputed or matched to script output |
|---|---:|---:|
| Findings table and F1 | 14 (lso-numbers lines 23-25; day0/README line 74; fab/README line 1220; README line 388; safety-equipment line 75; PR 500 §7; PR 506 wiring/README line 290; G9SE, IPG, D4NS quotes against `datasheets.md`) | 21 (all 15 cells of the stop-time table by re-run; 6 by hand: 206 J, 0.8-1.0 m, eye 3.0/6.7/7.9, skin 55/625/1,040) |
| F2 | 20 (gate lines 613, 618, 232; options.csv row; CH-04; safety-equipment 29-34, 85, 115, 301; strip absent from parts, BOM, fab, CAD and PRs; S-12; fab/README 886, 1271; `SUB_BLAST_TOL` and the issue 451 text; README 394; spec.md lines 98, 105, 203; PR 556 lines 368, 534-535; P-08b row 7) | 78 (lid table 16 of 16; lobe table 21 of 21; direct-beam table 13 of 13; full-field 10; beam 4; plate_steady 7; box weight 4; deck rise 3) |
| F3 | 9 (windows, PL d, 162 m and 10.6 km, one switch each, /STOP, YLR-300 and 120 V, the parked burn test, Ø62.1 and `config.py` on PRs 510 and 562) | 6 (229 m, 15.0 km; 68 and 23 in `claims-lso.md`; totals 116 and 100) |
| F4 | 16 (GAS.md lines 17, 26-29; tables.md 317; cb154-facility 25; SOP 50 and 249; EHS-O6, O8; gas-water 69; P-08b 141; cores.py 162; draw.py 177; five OX-6 quotes against `datasheets.md`) | 16 (30 and 7 min; 15.4, 14.6, 16.0 %; 175 and 42 CFM; 1.18; 16.5, 13.0, 9.6 %; 22 min; 65 dBA; PR 561's 16.0, 26, 11) |
| F5 | 8 (pallet row and section, "may weep", both hole positions, README 488, chamber README 33 and 70-71, the gauge's range, G-12) | 10 (18.5 mbar, 118 and 570 L/min, 49-74 mbar/s, 5-7 s, half the window's design stress, 23-34 mbar, the hole 9 mm from the stud) |
| F6 | 6 (PosAck line, FW-10, IN3, PR 653 B2, B3 and "save 2 ms") | 0 |
| F11 | 7 (control README 141-143, G-03, GAS.md 32, supervisor's fault text, `vent_flow_Lpm`, README 1041, G-10 an option) | 4 (0.04 mL/min, 2.8 of 23.5 L, 2.5 %, 6.3 min) |
| Jan 4 lists, arrival list | 4 (PR 500's $12, the meter's 17.7 L/min, G6b's price and range, the Class 2 figures) | 2 (7.24 × 11.24 in.; 240 W over 100 VA) |
| Fault table | 13 rows against files (1, 2, 7, 10, 11, 18, 20, 22, 24, 29, 31, 32, 33) | 1 (row 32's 22 min) |
| Enclosure | 2 (step 10; the dump's 3.5 % + 1 %) | 9 (18, 125, 200 W; 47-124 mW/cm²; 9-25 times; 42 mW/cm² by hand; 0.42 µW/cm²) |
| F7 | 2 | 3 (98 W, 0.44 m, 0.51 m at 400 W by hand) |
| "What the LSO and EHS are told", EHS table | 7 rows (1-4 through F4 and F11; 6, 8, 9, 10 by their quotes: questions-ehs-lso lines 97, 105; SOP lines 55, 256; incident plan line 79; lockout table line 84) | 2 (74 and 8 in `claims-ehs.md`) |
| Compared with the earlier reviews | 14 (PR 561: 5 ms, "nearly focus", EHS-08, 10-40 s, R12; PR 653: S3, S7, S8, B2, B3, D1, D2, lines 98 and 118; Dec 18 review: 3; PR 564: 2) | 0 |

Also: no UK spelling in the README (those in `literature.md` and `claims-lso.md` are inside quotations). No e-mail
address, phone number, order, tracking or quote number, exact total paid, or named person at a vendor, by pattern
search of all the audit's `.md` files.

## 4. What I did not get to

- `literature.md` (the Braunreuther data behind `validate_burnthrough.py`, the Jefferson Lab and SLAC 18 % trigger)
  and `compare-system-review.md` itself.
- The Wiegmann drawing and the OX-6 manual at first hand; I checked the README against `datasheets.md` only.
- The geometry inside `fullfield.py`, and the heat models inside `burnthrough.py` and `lid_lobe.py`. I compared
  outputs with the report, not the physics, apart from rows 4, 6, 7 and 8.
- F3 rows 10 and 11 beyond the quotes; the "also inconsistent" list; the laser's 200-240 V.
- EHS table rows 5 and 7 and the "smaller" list; PR 517's cylinder change; PR 562's 28.3 min.
- Fault table rows 3-5, 8, 9, 12-17, 19, 21, 23, 25-28, 30 and 34-36 against the files.
- F8 beyond one quote ("The E-stop does not cut mains"), F10, "Checked, nothing new", "What I could not check".
- The commits table (I did not confirm the branch heads).
- Where the Wiegmann, Dec 30 and Jan 4-6 come from (row 13): my one read of issue 664 returned nothing.
