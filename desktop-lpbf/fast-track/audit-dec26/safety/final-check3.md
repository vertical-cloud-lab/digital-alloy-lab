# Third check of the comment: only the 14 changed passages, the counts and the screens

**Where this file comes from.** Written by a helper agent at the end of the seventh pass (about 4:32 to 4:36
elapsed). The final comment had been checked twice against the [`README.md`](README.md)
([`final-check.md`](final-check.md), [`final-check2.md`](final-check2.md)); I then changed 14 passages for
correction 19 and fault row 38, and asked for a check of only those, the counts and the screens. It is the
helper's text, unedited except for the file names in the next paragraph and this note. All nine rows were
applied to the comment before it was posted in its final form, and rows 6, 8 and 9 to the README as well. Line
numbers are those of the draft and of the README at that commit; both have moved since. Its count of helpers
(fifteen with itself) became sixteen with the leak-test check that ran beside it.

**Verdict: counts and screens pass; six wording fixes are needed before posting (rows 1-6), three more are small (7-9).** The worst-case-as-the-case fault appears once more, in a mild form (row 5). The comment's findings table still claims as new a fact that PR 500 states itself (row 1).

Files: C = the draft of the final comment on issue 664, as it stood before this check; R = this folder's [`README.md`](README.md) at commit 905b8c34; P500 = PR 500 `install/safety-pl.md` (7fdcf98); code = `control/ftctl/commission.py` (499a3a4).

## Problems

| # | The comment's words (C line) | What the README or the file says | Corrected wording |
|---|---|---|---|
| 1 | Findings table, F1 (C 39): "that the half-shells open first: new" | P500 already says it, three times: lines 21-22 "The lid can't open until the tube's half-shells slide off, which opens both tube switches"; 92-93 "The beam tube's half-shells slide off before the lid can open, every build"; 204. The comment's own F1 paragraph (C 50) says "its own text says they come off first". R line 163 marks as new the consequence, not the fact: "That the half-shells open first, so that the check and the fixes belong on them". | "that the check and the fixes belong on the half-shells, which PR 500 itself says come off first: new" |
| 2 | Corrections item 8 (C 184): "What F1 adds is narrower: the half-shells open first, so the check and the fixes belong on them". Also "I had labeled the lock on the guard as new." | Same as row 1 for the first part. For the second, R item 19 (line 124-126): I had labeled "the half-shells, the measurement and the lock" as new, and cited §7 "only for asking for the lid's opening time". The comment names one of the three, so it understates the error. | "I had labeled the half-shells, the measurement and the lock as new. ... PR 500 says the half-shells come off first, but aims its check and both fixes at the lid. What F1 adds is that they belong on the half-shells; the reach figures; and the deadline before machining." |
| 3 | F1 paragraph (C 50): "it asks nothing of the half-shells" | Too broad, and it contradicts C 132 and C 206 ("PR 500 already asks for each half-shell on its own"). P500 line 71: "With two tube switches it must open each half-shell on its own"; line 311 the same; line 312 "one per half-shell ... or one switch with the halves captured"; line 37 "the tube's half-shells are captured so one can't come off before the other". | "it does not ask for the half-shells' opening time or for a lock on them, though its own text says they come off first" |
| 4 | Five findings, item 1 (C 225): "the half-shells, which come off first, are not asked." | Not clear English for a cold reader, and the same over-reach as row 3. | "it does not ask the same of the half-shells, which come off first." |
| 5 | Key paragraph (C 132): "a switch's key that comes off its half-shell and stays in the switch" and "From then on that half-shell would slide off with no stop at all" | R row 38 (line 1127): "Whether a freed key stays in the head is not known: the files give only the maker's extraction force, 30 N at most" (PR 506 BENCH-TESTS step 1.4: "≤ 30 N"). The comment drops the "not known", so the fault reads as what a loose key does. R also adds "then off within 515 ms" after the other shell's switch opens. | Add after the bold phrase: "Whether a freed key would stay in is not known; the maker gives only the force to pull it out, 30 N at most. If it stays, no device sees it ... until the other one moves, and then up to 515 ms more." |
| 6 | F1, How I know (C 51): "(PR 500 states the same rule, from secondary sources.)" | P500 line 289 states the rule with no source note. Its "secondary sources" row (line 309) lists "ISO 14119's PL d cap with one actuator", not this rule; line 9 is about ISO 13849-1. R item 19 says only "the rule from ISO 14119". "From secondary sources" is credited to PR 500 beyond what the lines I read say. | "(PR 500 states the same rule; it does not say where it read it.)" or drop the last three words |
| 7 | Key paragraph (C 132): "so sliding the good half-shell first passes the step" | Understated, not overstated. Code lines 181-186: the step waits up to 120 s for SAFETY_OK to drop and logs `opened_chain` once it does, so it passes in either order as long as the good shell comes off within the time. R row 38: "finds it only if that half-shell is taken off alone". "Can miss it" is right. | "the step passes as soon as either half-shell's switch opens, so the test finds a stuck key only if that shell is taken off alone" |
| 8 | Key paragraph, the fix (C 132): "a paint mark across each key screw at assembly, and that change to the test (the supervisor's owner, before first light)" | R lines 1136-1138: the mark is "looked at when the shells come off"; the comment drops who looks and when. R gives no owner or deadline for this fix; P500 line 311 names "the supervisor run" and no date, so "before first light" is the comment's own. The mark also covers one of row 38's three causes (the key's M4 screws backing out), not the key arm's two M3 screws and epoxy letting go of the shell (PR 506 drawings README, key arm: "two M3 countersunk ... epoxy under the base") or a broken key. | "a paint mark across each key screw at assembly, looked at each time the shells come off (it shows a screw that has turned, not an arm that has come off the shell or a broken key), and that change to the test, which finds all three at the next daily test (my suggestion: the supervisor's owner, before first light)" |
| 9 | Key paragraph (C 132): "PR 500 already asks for each half-shell on its own; it is not yet written." | True of the daily test: code line 174 `devices=("estop", "key", "lid", "beam_tube")`, PR 505 SOP lines 86-87 "the lid and the beam tube one at a time". But PR 506 BENCH-TESTS lines 39-41 already has it once, at fitting: "Take off each half-shell alone, the other in place." "It" is also unclear. | "PR 500 already asks for each half-shell on its own, and PR 506's bench tests do it once when the switches are fitted; the daily test's code and the operating procedure do not yet." |

## Question 5: is the key paragraph clear and safe to act on?

- Mostly clear, but a cold reader meets three "keys": "a switch's key" (C 132), "the key switch" (C 116, 156, the operator's key) and "the tongue switch" (C 203). None is in "Words used below" (C 14-23), nor are "the chain" and "half-shell" (I did not check whether they are defined in running text). Suggest in C 132: "the key of a guard switch (the metal tongue fixed to the half-shell that slides into the switch; not the operator's key switch)".
- The fix is sensible but can be read as more than it is. Neither part makes the guard safe: both only shorten how long a stuck key stays hidden (to the next look, or the next daily test, so up to a day), and F1's gap (no lock, up to 515 ms) stays. An intact paint mark does not prove the key is on its shell (row 8). One sentence saying so would close this.
- The quotation marks on "the beam tube" suggest the code's words; the code's literal is `beam_tube`, and the phrase is the SOP's. R does the same. Small.

## What is right

- Fault cases: 38 = 37 single faults + the normal end of a build (C 33, C 123; R rows 1-38, row 30 "not a fault"). Seven at risk: R rows 2; 15, 24, 29, 32, 37; 16, and the comment lists 1 + 4 + 1 + 1. Seven seen by nothing: R rows 9, 12, 19, 26, 32, 34, 35, with the stuck argon valve in both lists. "Three more lie hidden" matches R lines 1133-1134 (rows 3, 4, 38).
- 19 corrections (R list ends at item 19). Fourteen helpers (R line 1382 lists 14 files, the last `key-check.md`). 80 = 41 + 19 + 20. 216 = 116 (C 79) + 100 (R line 1161). 23 and 16 match R item 18. No two numbers in the comment disagree.
- F1 "Where" (C 49): the 515 and 1,015 ms, the rule and two fixes, all for the lid: P500 lines 280-296, word for word. "Weighs" is fair, since P500 makes the fixes conditional ("if the gap opens in under about 1 s").
- "The second and third are PR 500's own two fixes for the lid, moved to the half-shells" (C 52): the slow-release knob and the guard-locking switch match P500's slow latch and guard-locking switch; tool screws are the comment's own.
- "The daily test of the chain can miss it" and "may not be possible as drawn ... (suspected, not checked on the CAD)" (C 206) keep the README's "can" and "suspected" (R row 38, R 1329-1331).
- "No device sees it, because every contact follows the key": R row 38, "both channels and the monitor contact follow the key".
- "Not counted among the seven because it also needs someone to slide that shell off during emission": R 1135-1136.
- Item 8's "The rating and the fix do not change" and "a helper then checked it against PR 500 line by line": R item 19. The timeline row and the new "How it was done" bullet match R item 19 and R line 39.
- Screens: no `#` followed by digits, no at-sign, no phone, order or tracking number by pattern; the UK-spelling pattern hit only US words (advised, raised, programmed, otherwise, rising). The comment ends with "The five findings that matter most", the readiness paragraph, then the two links.

## Notes for the author, not errors against the README

- This check is a fifteenth helper and a third check of the comment. C 30 says "two checks", C 185 says "Fourteen helpers", R line 1382 says "Fourteen". If it is to be counted, all three and the timeline row change together.
- C 26 says each check was "by a helper that started cold". The key check was handed my own finding to test (R item 19), so "cold" may not fit that bullet. Not verified.
- "18 scripts of my own" left alone, as told.

## Not reached

- `key-check.md`, `final-check2.md` and the body of the README's F1 section past its first lines were not read.
- The comment was read only at the changed passages and C 9-36, 53-56, 118-136, 168-233; the rest was screened by pattern only, so the vendor-name and cold-reader screens are partial.
- 41 and 19 were checked for arithmetic and against the comment's timeline, not against `reread.md` and `reread2.md`.
- PR 500 was read only at the lines named plus a search for "half-shell", "14119" and "secondary"; if another part of it says the ISO 14119 rule came from a secondary source, row 6 falls away.
