# Fourth check: the leak-test rewrite, the key paragraph, counts and screens

**Where this file comes from.** Written by a helper agent at the very end of the seventh pass (about 4:43 to 4:47
elapsed), after the lid leak test had been rewritten (correction 20) and the third check's rows applied. Its brief
gave it the rewritten passages in the [`README.md`](README.md) and in the comment, the two calculation files, and
[`final-check3.md`](final-check3.md), and asked it to check the numbers, to think for itself about whether the
rewritten test could still hurt someone, and to say whether the third check's rows had been applied. It is the
helper's text, unedited except for the file names in the next paragraph and this note. All nine rows were applied
to the README and to the comment before the comment was posted in its final form; row 1 is the bullet "The pump
limits the flow, not the pressure" in check 6. No further check was run on those last edits: they are mine alone.
Its count of helpers (sixteen) became seventeen with itself.

**Verdict: every number checks against the two calculations; rows 1 to 9 of `final-check3.md` are all applied; counts and screens pass. Fix before posting: rows 1 to 3 (one real safety gap, two "worst case as the case" wordings). Rows 4 to 9 are small.**

R = this folder's [`README.md`](README.md) at commit 01dd0536; C = the draft of the final comment on issue 664, as it stood before this check; A = [`checks/out/leak_test_relief.md`](checks/out/leak_test_relief.md) (room L/min); H = [`leak-check.md`](leak-check.md) (std L/min).

## Problems

| # | Words quoted | What the source says | Corrected wording |
|---|---|---|---|
| 1 | R check 6: "With a pump that gives a few liters a minute, even a 4 mm tube is a true relief, and the 10 mm tube is a second limit that does not depend on the pump." C: "a small aquarium pump or a hand bulb" | True for flow only. The pump's own pressure limit, "0.1 to 0.25 bar at most" (H: 100 to 250 mbar dead-head; a bulb "can exceed 300 mbar, so keep the tube"), is not a safe limit: 250 mbar is past the low estimate of first yield for 14 gauge (A: 194 to 199 mbar; H: 190) and for 16 gauge (A: 121 to 124), with about 2 to 3 kN on the lid (0.083 and 0.124 m2 x 25 kPa, my arithmetic). The tube is also the only gauge, so a kinked, pinched or submerged tube reads low while the box rises. So there is one limit on pressure, not two. | Add to R check 6 and one clause to C: "The pump limits the flow, not the pressure: with the tube kinked, pinched or its end under water, a pump can reach 100 to 250 mbar and a bulb more. Before each run, see that the two levels part as soon as the pump starts (about 10 mm a second at 2 L/min); if they do not, stop and find the blockage." |
| 2 | R correction 20: "a valve opened wide by mistake outruns a 4 or 6 mm tube and the box goes to hundreds of millibar". C bullet: "a water tube of 4 or 6 mm bore cannot let that out". C item 3: "outruns a narrow tube" | Worst case given as the case. A 6 mm tube holds at Cv 0.05 (A "holds"; H 15 to 26 mbar) and, 1 m long, at Cv 0.1 (H 51). The lowest failing cells are 88 to 93 and 164 to 186 mbar, not hundreds. R's own check 6 has it right: "Wherever the valve outruns the tube ... from about 90 mbar to more than a bar". | R 20: "can outrun a 4 or 6 mm tube, and the box then goes to anywhere from about 90 mbar to more than a bar". C bullet: "a water tube of 4 or 6 mm bore passes only 14 to 56 std L/min, so in most cases it cannot let that out". C item 3: "can outrun". |
| 3 | R: "At each step shut the feed" (C the same) | Neither says how. A pinch clamp is the obvious tool, and on the wrong tube it blocks the gauge and the relief (row 1). A stopped diaphragm pump may also leak back and look like a lid leak (my point, not in A or H). | "shut the feed with a clamp on the pump's hose, between the pump and the tee. Never put a clamp or valve on the water tube." |
| 4 | R: "legs 0.7 m tall and filled to 0.35 m or a little more"; C: "a U-tube with 0.7 m legs" | The rule quoted is right (H section 5), but "or a little more" removes the fill as a cap, so the open leg's height is then the only cap, and the old "no taller" was dropped. A 1 m open leg with 0.45 m of fill blows at 88 mbar. | "the open leg ending 0.7 m above the bottom of the U and no higher" |
| 5 | R: "(10 mm of water is 1 mbar)" | On a U-tube that is the difference between the two levels; each level moves 5 mm per mbar. Read on one leg, the recorded leak pressure is half the true one. Safe, but F5's decision rests on that number. | "read the difference between the two levels (each moves 5 mm per mbar)" |
| 6 | R: "Point the open end into a bucket" (C leaves it out, which is fine) | An end under water in the bucket adds its depth to the blow-out pressure. | "into an empty bucket, the end in air" |
| 7 | C: "(calculated twice, for typical valves)" | R: "flow coefficients of 0.05 to 0.4, no particular valve"; H lists metering-valve figures as from memory. "Typical" is stronger. | "(calculated twice, for flow coefficients of 0.05 to 0.4, no particular valve)" |
| 8 | R: "passes only 17 to 67 L/min at 70 mbar" | Right (A: 4 mm, 2 m, argon 17; 6 mm, 1 m, argon 67), but these are room liters set beside "25 to 190 std". | "17 to 67 L/min at the room's pressure" |
| 9 | C item 3: "If you noted the earlier wording from this comment"; R: "3 to 4 kN at 345 mbar" | C's top says "My earlier summaries here". 345 mbar is 5 psi (H's table row); R does not say why that pressure. | "from an earlier version of this comment or my earlier summaries here"; "at 345 mbar (5 psi)" |

## Question 2, the rest

- Dead-head: yes, it matters (row 1). The slow rise helps (60 to 250 mbar takes over 80 s at 4 L/min, my arithmetic) only if someone sees it, and a blocked tube shows nothing.
- "Set up to blow out at about 70 mbar" is clear enough with the U-tube in brackets, given rows 4 and 5.
- "Stop at 60" against 68.6 mbar: enough for safety, thin for convenience. An overshoot only spills water into the bucket and the test is refilled; 8.6 mbar is 4 to 15 s of pumping at 1 to 4 L/min. Suggest "above 50 mbar, pump in short bursts". A 10 mm tube may start to bubble a little under 68.6 mbar, which errs safe.
- The cylinder fallback (0.5 mm orifice, 12.7 mm tube) stands: H has the 12.7 mm tube at 35 mbar or less up to Cv 0.4.
- Nothing else found. I did not find a way for water to be drawn into the box in a half-hour test (it needs about 70 mbar of vacuum, some 23 K of cooling).

## What is right

- "25 to 190 std L/min (28 to 225 ...)": A 24 to 191 std, 28 to 225 room; H 24 to 190. "16 to 130 mbar a second": A 16 to 128; H 16 to 130.
- "about 90 mbar to more than a bar": A 92 to "over 1,000"; H 88 to 1,779. "about 200 to 320 mbar": A 194 to 199; H 190 linear, 310 to 325 with stretch.
- "3 to 4 kN at 345 mbar": A and H 2.9 to 4.3. "about 4 to 6 std L/min": A 4.9; H 3.6 to 5.7. "1.1 to 1.3": A 1.14 and 1.34.
- U-tube: H section 5, "0.30 m of fill blows at 59 mbar"; my own geometry agrees (a fill up to 0.39 m spills only above 60 mbar).
- "about 3 mbar a minute": H 3.4. "1 K ... about 3 mbar": H 2.9. Pump "1 to 4 L/min and 0.1 to 0.25 bar": H the same, both marked typical.
- "even a 4 mm tube is a true relief" (for flow): A 2 mbar at 2 L/min and 5 mbar at 5 L/min through 2 m of 4 mm; H 17 to 24 std L/min.
- "agree within a few percent on the tube and the valve": H x 1.2 against A is within 3 % in every cell.
- "500 to 750 N", "1 to 3 mm", "0.8 to 1.3 mm", "good to a factor of 2", no rating for clamps, hinge or seams: all in H.
- C against R: the top bullet, the four bullets, item 3, the orders row (same words, under $30), the "How it was done" bullet, the time-table row and "Could not check" agree with R. C is stricter than R on the cylinder (it leaves out the orifice fallback), which does not contradict.
- `final-check3.md` rows 1 to 9: all applied in C as worded there (F1 table row; item 8; F1 "What goes wrong"; item 1 of the five; "not known ... 30 N at most ... up to 515 ms more"; "without saying where it read it"; "as soon as either half-shell's switch opens"; the paint mark's limits and "my suggestion"; PR 506's bench tests). Its two suggestions are in too (the tongue sentence; "Neither makes the guard safe by itself"). The key paragraph matches R row 38 and the paragraph under the fault table. No new overstatement found.
- Counts: 20 corrections (R's list ends at 20); sixteen helpers (R says sixteen and lists 16 files; C's "last four" match R's last four); 23, 16 and 9 (R items 18 and 19); 19 scripts (20 `.py` files less `reread3_fresh_air.py`); 38 cases (rows 1 to 38, row 30 not a fault).
- Screens on the 24 changed lines: no UK spelling, no `#` with digits, no at-sign.

## Not reached

- `key-check.md`, PR 500, PR 506 and the code were not opened; row checks rest on `final-check3.md`'s quotes.
- The two scripts were not rerun; only their outputs were read.
- C outside the changed passages was not read, apart from its first 12 lines.
- Whether 345 mbar is explained elsewhere in R; whether R's F5 section repeats any old wording beyond "Smallest fix".
- No pump or bulb data sheet was looked up; the dead-head figures are H's, from memory.
