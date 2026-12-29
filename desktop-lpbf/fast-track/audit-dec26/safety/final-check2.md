> **Where this file comes from.** A helper agent wrote it on Dec 29, 2026 for the FT-1 safety audit (issue 664).
> It was given the rewritten draft of my final comment on the issue and this folder's README, and told to check
> the rewrite the way the first check ([`final-check.md`](final-check.md)) had checked the first draft. **The draft
> it checked is not kept:** the comment posted on issue 664 is the corrected version, so its `D<n>` line numbers
> point at text that has since changed, and its `R<n>` numbers are for the README at commit 93a83f78. I took all 16 rows and all 8 of its points for a cold reader into the posted comment, except that
> row 16 is taken as an added clause.

# Second check of the issue comment against the safety README

`D<n>` is a line of the draft, `R<n>` a line of the README as it now stands. Placeholders `HEADSHORT`, `HEADLONG`, `ENDTIME` ignored.

## Verdict

Not quite safe to post as it is. The numbers, ratings, labels, owners, deadlines and costs match the README almost everywhere, and the first check's 23 rows are dealt with. Seven things should change first; the first three matter, the rest are one-word fixes.

1. **D222 (fifth of the five findings) and D57: the new in-air figures are given without "a mirror-like deck" and, in D222, without the gauge.** This is the README's correction 2 and 18 again (a worst case given as the case). R369-370: "This is the S2 case: a new, clean lid, a mirror-like deck, a parked beam, the box in air"; R348-350 and R374 give 20 to 29 s at 14 gauge and 8 to 10 s at 16 gauge.
   - D222, corrected: "At the first power tests the box is in air, and there, still under a mirror-like deck, even a new, clean lid of the probable 14 gauge would go in 20 to 29 seconds at the 400 W step (8 to 10 seconds at 16 gauge); at the 200 W step it holds for the five minutes of a run."
   - D57, corrected opening: "*In air, as at S2, and still under a mirror-like deck,* the lid oxidizes as it heats and absorbs more."
2. **D87 "only the cylinder's own valve stops them" and D220 "about $180 of parts close the faults" are stronger than the README for the third fault.** R1083 (row 29, broken high-pressure side): "the whole cylinder, in 1 to 5 min; nothing closes it"; R664-666: for it "the only protection is the alarm and a clear way out, fresh air or not"; R687-688: the valve "does not close" the failed regulator, "only where the relief's outlet goes, or where the cylinder stands, answers it".
   - D87, corrected: "*Three single faults release argon upstream of every valve the room monitor closes.* Only the cylinder's own valve stops the first two, and nothing stops the third:"
   - D220, corrected: "One question to Facilities, one decision and about $180 of parts deal with the hose and the regulator before the first argon. For a broken high-pressure side the only protection is the alarm, a clear way out and where the cylinder stands. An ordinary build still needs fresh air, a duct or a time limit."
3. **D57 "At the 200 W step it holds for the five minutes of a run" can be read as leave to run S2 to 200 W on an unblasted deck.** R595-597: "at the 200 W step and below the lid holds for minutes, though the gasket still chars where the reflection lands on it. That says which steps are the dangerous ones. It is not a reason to leave the deck as it is." R404-406 adds that the slow cases "may be worse than this table".
   - Corrected: "At the 200 W step the lid holds for the five minutes of a run, though the gasket still chars where the reflection lands on it, and at the recipe's 250 W a 16 gauge lid is at the margin. That says which steps are the dangerous ones; it is not a reason to leave the deck as it is."
4. **D56 "A lid that stays clean and bright is not through in five minutes"** has lost the README's "in argon" (R347) and so reads against the next bullet. Corrected: "In argon, a lid that stays clean and bright is not through in five minutes if the melt stays in place, though its inner face starts to melt within 13 to 70 s."
5. **D178 "Twelve helpers were used in all"** matches R1334, but this second check (named at D214) is a thirteenth, so both go out of date on posting (the first check's row 19 again). Corrected: "Thirteen helpers were used in all, the last for a second check of this comment", and the same in R1334; or "Twelve helpers, and one more for a second check of this comment".
6. **D132 `"No. 10 panel studs"` is inside quotation marks but is not the program's wording** (R976 quotes "#10 panel studs"). Drop the quotation marks: "still drills MK-01 for No. 10 panel studs (5.5 mm through; ...)". Do not restore the hash sign.
7. **D218 "about 75 ms after the beam tube's half-shells start to come off"** disagrees with D45 and R224-225 (the 75 ms runs from "a switch opening"; the switch opens after 6 ± 3 mm of travel, R190-191). Corrected: "about 75 ms after a half-shell's switch opens".

## Step 1: numbers and claims

Checked top to bottom against the README, with `rising-check.md` (verdict and its section 3) and `checks/out/failed_regulator_fresh_air.md` read directly. Everything not listed matched.

| # | Draft | Kind | Problem | README | Corrected wording |
|---|---|---|---|---|---|
| 1 | D222, D57 | (b) | In-air figures without the mirror-like deck; D222 without the gauge | R348-350, R369-370, R374 | verdict item 1 |
| 2 | D87, D220 | (a), (b) | "only the cylinder's own valve stops them"; "close the faults" | R664-666, R687-688, R1083 | verdict item 2 |
| 3 | D57 | (b) | 200 W "holds" without the gasket and "not a reason to leave the deck" | R404-406, R595-597 | verdict item 3 |
| 4 | D56 | (b) | "in argon" dropped | R347 | verdict item 4 |
| 5 | D178 (and D26) | (a) on posting | helper count; D26 lists one check of the comment, D214 two | R1334-1344 | verdict item 5 |
| 6 | D132 | (a) | altered text inside quotation marks | R976, R1259 | verdict item 6 |
| 7 | D218 against D45 | (d) | where the 75 ms starts | R224-225 | verdict item 7 |
| 8 | D57 "it found no error" | (b) | The check found no error in the script, and corrected three points of wording | R389-394; `rising-check.md` lines 14-22 | "it found no error in the script, corrected three points of my wording (taken in here), and read the paper behind the curve at first hand" |
| 9 | D35 "the direct beam stays on the thick deck" | (b) | the table line drops "with the cover-slide holder fitted" (D55 and D222 have it) | R150, R274 | "with the cover-slide holder fitted the direct beam stays on the thick deck, but ..." |
| 10 | D175 "it is a thin margin either way" | (d), (b) | D89 and the README say "by a thin margin or not at all" | R109, R653 | "My rerun agrees: fresh air covers it by a thin margin or not at all." |
| 11 | D89 "(18.8 to 19.7 %, depending on how the flow falls ...)" | wording | Figures match (18.8 to 19.1 % with the flow held, 19.6 to 19.7 % falling; one cylinder). The two cases are "held" or "falls" | R654-657; output rows 337 and 391 CFM | "(the room bottoms at 18.8 to 19.1 % if the flow holds and 19.6 to 19.7 % if it falls as the cylinder empties)" |
| 12 | D14 "It was changed on Dec 23" | (a) minor | README: "ordered Dec 23" | R38 | "A Wiegmann SSN4161208 was ordered on Dec 23 in place of the Saginaw, and the repo's files still draw the Saginaw." |
| 13 | D21 "each by a helper that had not seen my work" | (b) minor | True of the reach check, the lid model and the rising check; the re-reads and the comment check read the report itself | R18-19, R28-29, R386 | "each by a helper that started cold" |
| 14 | D91 "its buzzer is the only alarm" | (b) minor | README: "the only sound", and nothing shows the alarm outside the door | R714-717 | "its buzzer is the only sound, and nothing shows the alarm outside the room's door" |
| 15 | D50 "about $200 each, my estimate" | omission | README adds "plus an unlock signal" | R236 | add "plus an unlock signal" |
| 16 | D121 "up to 515 ms late by the makers' bound" | (b) minor | Row 2 adds "if the firmware's gate stop does not act (milliseconds if it does; that stop is not rated)". The README's own summary drops it too, so it matches R1093 | R1056, R1093 | optional: add "if the firmware's unrated gate stop does not act" |

Not in the README, so not checkable from it (keep if true): D10 "no vendor or BYU office was contacted, and no PR was opened" and "made from PR 294's head" (R3 and R947 say only that nothing was edited or ordered); D15 "powder enclosure" and D16 "the larger of the two beds"; D28 "none of the repo's rerun" (R140-141 says the scripts are the author's own); D46 "argued against it" and D75 on the re-reads' recount (both the first check's own wording, from `reread.md`); D169 "My fourth summary called that good news"; D179, the token note; D207-214, the hours, and "six hours" in the heading; D220 "$180" (the sum of about $150 and under $30, R955 and R960).

Checked and matching:

- **Opening and deadline bullets (D3-8):** R53-56, R976, R978, R1013, R1261.
- **Findings table (D32-42):** every rating, label and PR against R149-160 and R1159-1180, including "four items new" for F3, the three "earlier conclusion I think is wrong" labels, "concluded differently" for F6, and both "known and fixed".
- **F1 (D44-52):** 20, 15, 500, 515, 1,015 ms; 8, 206, 406 J; 75 ms, 150 mm, 2 m/s; the ISO 14119 clause 4.2 quotation word for word (R198-199); places (R167-168, R192); owners (R149); "about $200 each" (R236); day-0 test 6 (R218).
- **F2 (D54-71):** 360 W, Ø5.3 mm (R300); 6 to 36 s, 3 to 13 s, 3 to 10 s, 13 to 70 s (R347-353); 20 to 29 s, 8 to 10 s, "half to two-thirds" (R374; `rising-check.md` lines 82-85: "say 8 to 10 s and 20 to 29 s", about half at 14 gauge and two thirds at 16); 250 W at the margin for 16 gauge (R375; `rising-check.md` lines 19-21); 15 of 16 and 1.06 to 1.43 (R519-520); six, four and two of twelve (R551-553); within 1 mm (R274); the fix list (R562-594); both quotations (R1162-1163).
- **F3 (D73-77):** 116, 23, 13 (R605); the eight items (R611-620); 15 km against 10.6 km (R1164).
- **F11 (D79-83):** 0.04 mL against 10,000; 800 times (R858-861); "borrowed from EHS, if EHS can lend one" (R868); limits to the harm (R883-884); owner and date (R879).
- **F4 (D85-99):** 30 minutes (R648); 7 minutes (R673); 2 to 3 minutes (R678: 2.3 and 2.6; R1078); 10 to 40 s (R1083); "about 17 %" and 15.4 % (R690); 16.0 against 15.4 % and 26 against 30 minutes (R726-727); the fix list (R731-739, R961); owners (R152).
- **F5, F6 and the one-line findings (D101-115):** 18.5, 22, 345, 60 mbar (R751-782); F23 first and full power kept off (R834-836); 1080 nm and 10 nm (R156); 25° (R914); "nothing new" topics (R1203-1224).
- **Faults (D117-126):** seven at risk are rows 2, 15, 24, 29, 32, 16, 37 (R1093-1095); seven undetected are rows 9, 12, 19, 26, 32, 34, 35 with row 32 in both (R1095-1096); row 19's wording (R1097-1100).
- **Orders (D139-153):** all eleven rows and costs match R953-964. The README's twelfth row (metal blanks, "stock on hand") is at D135 in the machining list. The machining list matches R970-976.
- **When things arrive (D155-162):** R982-1018, including 2 L/min, 30 psig, 60 mbar, 0.7 m, 70 mbar, 200 mm.
- **Corrections (D164-179):** the README's list has 18 (R44-119). Items 1 to 7 map to corrections 4; 10; 15; 6, 7, 12 and 13; 12 and 17; 8, 13 and 16; 18. "Within the hour" (R55); 148.1 and 163.8 (R68-69); 15 minutes and four against two (R1345-1346).
- **Could not check, other audits (D181-203):** R1226-1249, R1253-1308.
- **Counts in "How it was done":** 41 + 19 + 20 = 80 (R20, R23, R32); 23 (R34, R117); 116 + 100 = 216 (R1115, R1120); 37 rows, row 30 "not a fault" (R1055-1091, R1084); twelve helpers named (R1334-1344). **Scripts:** 19 `.py` files sit directly in `checks/`. Eighteen are the author's, the ones in the README's Checks table (R1314-1332); the nineteenth, `reread3_fresh_air.py`, is the third re-read's own (R1322). "18 scripts of my own" holds. The README gives no count itself.

## Step 2: the first check's rows

| First check | Dealt with | The draft's words |
|---|---|---|
| 1 "Seven more" | yes | D126 "Seven are seen by nothing when they happen (the stuck argon valve is in both lists)" |
| 2 "no stainless is near the focus" | yes | D71 "no wall or floor of the box is within 50 mm of the focus ... for the thin stainless parts on the deck its figure is the right order" |
| 3 fifth finding | partly | D222 now has "asks for a machined face", "With the cover-slide holder fitted", "At worst (...)", "up to the point where the deck itself would melt"; the added in-air sentence repeats the fault (verdict item 1); S2's field made a point is at D68 and D199, not in the five |
| 4 "whole report" | yes | D25 "three re-reads of the report against the files ... The README says what each re-read did not reach" |
| 5 "Both re-reads checked the count" | yes | D75 "The first re-read recounted the claims file; the second checked the sums." |
| 6 "25 times", 75 ms as fact | yes | D218 "may be 25 times too short", "By my estimate"; D45 "this unit's real figure is not known from paper" |
| 7 clean lid, gauge | partly | D56 has "if the melt stays in place", 13 to 70 s, "3 to 10 s; the gauge is not confirmed"; "in argon" is missing (verdict item 4) |
| 8 twelve tests | yes | D63 "matches six, errs on the safe side for four, and fits the two longest only at an absorptance of 0.6 to 0.8" |
| 9 F4 label | yes | D38 "numbers and altitude: known, still open (PR 561); ...; the missing duct, the orifice's place and the relay: new" |
| 10 labels, F6 clauses | yes | D36, D40, D42; D106 "PR 653's F23 has to come first", "Until then, keep full power off the first builds" |
| 11 "nothing measures it", limits | yes | D37 "no installed sensor measures it"; D80 the borrowed meter; D81 and D219 the limits |
| 12 "no valve can stop it", $200 | partly | D220 "where no automatic valve reaches it", "about $180"; "close the faults" is still too strong (verdict item 2) |
| 13 F4 fix and deadline | yes | D95 the duct or time limit; D99 "before the gas panel is plumbed; Sterling, before the first argon"; D88 "with no fresh air" |
| 14 "in agreement" | yes | D92 "close to PR 561's own recompute (16.0 % against my 15.4 %; 26 minutes against my 30)" |
| 15 places, owners | yes | D44, D54, D47 "(the design run and PR 500's owner)", D52 "Sterling measures" |
| 16 "could not shift it" | yes | D46 "the rating stood, and three details were corrected" |
| 17 "37 single faults" | yes | D28 "37 cases ... (36 single faults and the normal end of a build)"; D119 |
| 18 4-20 mA | yes | D123 "unless its 4-20 mA output is on and the supervisor is running (a software stop, not rated)" |
| 19 helper count | partly | D178 "Twelve" matches the README; out of date again with this check (verdict item 5) |
| 20 "20 minutes", F4 rating | yes | D168 "within the hour"; D174, now in the README at R87 |
| 21 whose costs | yes | D139 |
| 22 "read them twice" | yes | D115 "I read the powder and fire procedures twice", "both in the README's F5", six topics named |
| 23 not in the README | yes | D10 "a second confirmation for F1 to F6 and F11"; the rest kept as true and still not in the README |
| Omission 1 box checks, leak test | yes | D157-162 |
| Omission 2 guard-locking switch, tool screws | yes | D148; D48 |
| Omission 3 studs | yes | D8, D132 (the cut-off back studs and the Ø18 clearance are left to the README) |
| Omission 4 valve's place | yes | D97, D144 |
| Omission 5 deck note details | yes | D66-68 |
| Readability 1 S2 | yes | D13 |
| 2 T3 | yes | D16 |
| 3 pallet | yes | D102 |
| 4 "enclosure" | partly | D15 calls the room "the 37 m³ powder enclosure"; D124 "outside every enclosure" means guards. Say "the 37 m³ room" at D15 |
| 5 Saginaw, Wiegmann | yes | D14 |
| 6 "the README" | yes | D198 "the design's `fast-track/README.md`" |
| 7 owners, nicknames | yes | D17-19 |
| 8 PR 500's fix | yes | D47 |
| 9 F6 to F12 | yes | D106-113 |
| 10 cryptic sentences, deadlines | yes | D61, D71, D126; D5-8 |

## Step 3: a cold reader

1. **D57 and D222** (verdict items 1 and 3): the in-air result reads as true of any deck, and "holds at 200 W" as leave to go that far. Rewordings above.
2. **D56:** add "In argon," (verdict item 4).
3. **D52 "Under about 75 ms the toggle clamps can stay"** may be read as "wait for the measurement". R223: decide before machining "because the measurement comes after". Reword: "The fastening has to be decided before Jan 4-6, because the measurement comes after. If the measured stop is then under about 75 ms, toggle clamps would have been enough."
4. **The Jan 4-6 actions are split between the top and the middle.** D5-8 name two; the blast note, the half-shells' fastening, the door layout, the port bores and the gas panel are at D133-137 and D224. Add a third bullet at D8: "The other machining changes (the deck's blast note, the half-shells' fastening, the door's holes, the port bores, room on the gas panel) and the order list are under 'What changes on the Jan 4 orders and the Jan 4-6 machining'." D224 also omits the gas panel (D137).
5. **Terms never explained:** "EHS" (D28), "the supervisor" (D104, D123), "the cover-slide holder" (D55), "the recipe's 250 W" (D57), "FR coat" (D81). Add to "Words used below": "**EHS** is BYU's environmental health and safety office. **The supervisor** is the machine's control program. **The recipe's 250 W** is the build's planned laser power." Add one clause for the cover-slide holder in the design's own words; the README says only that it is the Ø92 holder about 42 mm below the window (R289-290), so I have not written one.
6. **D132 "the holes fit neither box"** is compressed for a machinist. Reword: "the positions carry over, but a 5.5 mm hole does not pass a 3/8-16 stud or its Ø15.87 collar on either box".
7. **D89:** see row 11 above; say that 19.5 % is the alarm point.
8. **D224 "the short list above"** is 70 lines up. Reword: "the orders table above".

## Step 4: screens

- **UK spelling:** none found.
- **`#` followed by a number:** none. **At-signs:** none.
- **E-mail, phone, order or tracking number, total paid, funding source, vendor or lab individuals:** none. "Sterling" at D52, D99, D104, D109. No company is named except Saginaw and Wiegmann. The footer's number is an Actions run.
- **Em or en dashes:** none. Non-ASCII characters are only ³ ± § Ø √ °.
- **Dollar signs:** 20, each after a space and before a digit, so none can close a math span.
- **Tables:** three (4, 3 and 2 cells); every row matches its header.
- **Lists and links:** nesting is consistent (2 spaces under bullets, 3 under "4."). D52 is an indented paragraph after a blank line inside the Fix bullet; it renders, but makes F1's list loosely spaced. Seven links, all well formed; the two commit links use 8-character hashes.
- **D179, the token note:** prints no value.

## Step 5: the ending

Yes. D216-222 give the five findings in plain words, D224 the readiness line ("Ready after named changes"), then only the footer. It agrees with D3 and with the ratings: nothing rated must-fix holds up the Jan 4 order, and the Jan 4-6 items are named. Two of the five need the rewording above (items 3 and 5 at D220 and D222).

## Not reached

- `claims-lso.md`, `claims-ehs.md`, `reach-check.md`, `lid-independent.md` and `reread3.md` were not opened; their figures were checked only as the README states them.
- Of `checks/out/`, only `failed_regulator_fresh_air.md` was read. Of `rising-check.md`, the verdict and section 3.
- The hours in D207-214 and the statements listed as "not in the README" cannot be checked from these files.
- The README was read once, in full; it was not checked against the design.
