# Adversarial pass 8 (16:53 to 16:59 UTC, Dec 25)

Two fresh helpers that had not worked on round 4 tried to prove wrong what pass 7's fixes changed (commit `f945787e`).
They ran at the same time, on separate ground:
- **M**, the rewritten steps 3 and 5 of the bench gate in `../../ROUNDS.md`, and the rest of that section against them;
- **N**, the changes to `order_form.py`, `ORDER-FORM.md` and the round 4 section of `../../ROUNDS.md`.

Board `bd74dd59…` and zip `8edd1ae9…` are unchanged since pass 2. Neither helper split itself into more helpers.
Ratings follow `../../ROUNDS.md`.

**Result: no must-fix and no should-fix in either half.** The loop the request asked for stops here. Both helpers'
later items were folded in afterwards (below). They are wording, plus three weaknesses in `order_form.py` that this
board does not trigger; no pass has looked at them since. Each helper returned its report as text; both are copied
below as they came, with headings moved down one level.

## What was done about the later items

| Finding | What was done |
|---|---|
| M-1. "Step 2 armed, the same way" pulled in step 1's 100 mA limit, and step 2 needs about 300 mA. A supply in current limit lets +12V_L sag and puts U27 in undervoltage lockout, silently | **Done:** step 2's 300 mA limit, and check that TP40 holds through each hold and short |
| M-2. "the rest of the logic side unpowered" is wrong: the whole +3V3 net runs from the Pico | **Done:** "the Pico, the whole +3V3 net and ARM run from USB, with +5V, PS1 and PS2 unpowered" |
| M-3. A stop where ARM falls isn't armed, and nothing flags it | **Done:** "A stop where ARM reads low does not count as armed: run it again" |
| M-4. "exactly as in step 1" also pulls in three ramps and the warm run | **Done:** one ramp up and down, then step 1's stops; the warm run is not repeated |
| M-5. Step 5 names no reference; TP2 could show PS2 is off | **Done:** TP41 against TP45 (`GND_L`); TP2 should stay under about 0.5 V in step 3 |
| N-L1. The round 5 bullet was out of date: the board review's final report was in at 16:47 | **Done:** that report cited. The circuit review was still running, with no top-grade item and items to decide named |
| N-L2. The open-findings heading was dated after its own commit | **Done:** the real time |
| N-L3, N-L4, N-L5. `order_form.py`'s via count: a footprint box tested by the via's center; paste-only pads counted; two different counts compared | **Done:** the box is grown by the via's ring; only copper pads count; the sentence is printed only when no via touches a surface-mount copper pad other than U1's heat pad. Regenerated form: unchanged but for its time and the stock sentence ("4 in U1's pad, 4 in pads in all") |
| N-L6. A bad argument also exits with 2 | **Done:** the form says to read the reader's last line |
| N-L7. "Via holes in a pad" against `TABLE.md`'s "in or touching"; J2's shell 4.6 against C-1's 4.7 mm | **Done:** "in or touching a pad"; the round 5 bullet gives both figures and says which one the remark keeps |

## Helper M's report: the rewritten steps 3 and 5

I found no must-fix and no should-fix in the rewritten steps 3 and 5, only five "later" items. I stopped at 16:59 UTC, before the deadline. I worked read-only from design.py, the board's pad nets (dumped with pcbnew by `/tmp/pass8/m/pads.py`), the f945787e diff and pass7.md.

### Must-fix
None found.

### Should-fix
None found.

### Later
1. **"Then step 2 armed, the same way" doesn't say which current limit to use (end of step 3).**
   - **What goes wrong:** Just before it, step 3 says "same diode, supply" as step 1, and step 1's supply is limited to about 100 mA. Step 2 needs about 300 mA. Its 4.0 V hold (30 Ω) draws about 133 mA plus the board's 35 to 40 mA when armed, so a 100 mA supply goes into current limit. +12V_L then drops toward 3 to 4 V and U27 goes into undervoltage lockout. That silently voids the armed "+5V_L lost alone" case, which is the main armed test. None of the captures records TP40 or +12V_L, so the sag wouldn't show. The holds would visibly miss their targets, but the 10 Ω short would sit at about 0.6 V instead of 1 to 2 V and could pass unnoticed.
   - **How I know:** arithmetic from step 2's presets and design.py's +5V_L loads (R32 is 1 kΩ to `NARM`, held low when armed).
   - **Smallest fix:** "Then step 2 armed, the same way (USB in, TP2 unfed), with TP40 at about 12 V and step 2's 300 mA limit; check that TP40 holds during each hold and short."
2. **"with the rest of the logic side unpowered" is inaccurate (step 3).** The whole +3V3 net is powered from the Pico's pin 36: the watchdogs, the permit chain, U23's side 1, the head isolators' side 1 and the pull-ups. Only +5V, and with it PS1 (so the head side) and PS2, is off. Fix: "with +5V, PS1 and PS2 unpowered".
3. **Step 3 says nothing for the case where ARM falls at a stop.** ARM staying high "even in a fault state" depends on firmware that isn't in the repo. LASER_PG reads 0 below U23's side-2 undervoltage threshold, around the lower stops. If the firmware stops its heartbeat on that, those stops aren't tested armed and nothing flags it. The R32 rule still applies, so the gate check itself isn't lost. Fix: add "a stop where ARM is low doesn't count as armed: rerun it."
4. **"exactly as in step 1" also pulls in the three ramps and the 70 °C warm run (step 3).** Pass 7 says the warm run is step 1 only. Fix: say whether the armed ramp is done once or three times, and that the warm run isn't repeated.
5. **Step 5 doesn't name the reference.** A meter on TP41 against logic GND reads nothing useful across the isolation barrier. Fix: "at TP41 against TP45". Optionally, also record TP2 in step 3: it should stay under about 0.5 V, which shows PS2 is off.

### Checked and found right
Each was checked in both design.py and the board's pads unless noted.
- **D3:** pad 1 is VSYS (cathode) and pad 2 is +5V. The VSYS net is only A1.39, C10 and D3.1, so VSYS can't feed +5V. The one path is D3's reverse leakage into R1+R2 (41.6 kΩ), a few tenths of a volt, as pass 7 estimated. Even at 1 mA, PS1/PS2 would clamp +5V near 1 V, and PS2 would then make far less than the +3.4 V or more on +12V_L at any stop.
- **VBUS:** A1.40 is unconnected (`"40": ""`), and so is 3V3_EN (A1.37).
- **ARM runs from the Pico's 3.3 V:** U10.8, U11.5 and U12.8 are on +3V3, which only A1.36 feeds (U2 feeds the separate +3V3_AUX and is not fitted). WD_CLR is R11 and C15 from +3V3, with no dependence on +5V. R13 runs from ARM to U21.2, and U21.3 is on GND. R12 runs from GATE_FINAL to U20.2, which is low with no request.
- **Nothing back-feeds +5V with the logic side partly powered:** the +5V net (C4, C5, C7, C12, C18, C33, D3.2, J6.9, L1, PS1.2, PS2.2, R1, R7, TP2, U2.3) has no logic input pin. J6 and U2 are not fitted. Every crossing (U20, U21, U23, U31, U32, PS1, PS2) is an isolation barrier.
- **PS2 stays off:** its input (pin 2) is +5V. Its output rectifiers block TP40's feed, which step 1 already relies on.
- **+5V_L follows the bench supply through U22 alone:** U22.1 is the only source on +5V_L. +12V_L is only PS2.4, TP40, U22.3, U26.7, U27.1 and capacitors.
- **The stops are reachable armed:** +5V_L tracks TP40 about 1:1 above U22's dropout, and arming adds only about 5 to 10 mA, well under the 100 mA limit.
- **The armed logic matches the text:** Q2 has its gate on `NARM` and pulls `ARM_L` low. U27's IN+ is `ARM_L` and IN- is `NGATE`. Armed, only U20 holds the gate off, as step 3 says. The R31 rule still catches U20 conducting even where U27 is in lockout or U21 doesn't conduct.
- **Test points:** TP2, TP15, TP16, TP40, TP41, TP44, TP45, J1 pin 2, R31/R32 pad 2 and U20/U21 pin 6 are all on the nets the text names.
- **The rest of the section is consistent with the two changes:** the meter rule (R31 in steps 1 to 3; R32 not in step 3 or in step 2's armed run, since ARM is high), the "Watch" step lists, step 4 removing only TP40, and step 2's "about 2 W" (about 11.6 V times U22's limit current).
- **Step 5's 4.6 to 5.4 V is well defined and sensible.** It is a plain 78L05 grade's 25 °C limit, as I recall it. It sits inside Lite-On's 4.5 to 5.5 V and inside U23's, U24's and U25's maximum of 5.5 V. Armed is near the board's highest +5V_L load. The lower bound leaves only 0.1 V above Lite-On's floor, which is by intent.

### Not done
- I checked no data sheets offline: not UMW's 78L05 grade or its short-circuit current, the B5819W's leakage at 4.7 V, CA-IS3741's undervoltage thresholds, or UCC27517's internal input pulls (if IN- is pulled up to VDD, the R31 drop reads slightly negative, which still passes).
- There's no firmware in the repo, so I couldn't check its behavior on LASER_PG or fault states.
- I didn't re-check D3's rotation in the assembly files, and ran no simulation of the 78L05 below dropout.

## Helper N's report: the form script and the write-up

No must-fix and no should-fix in commit `f945787e`. I found seven "later" items: five are wording or timing slips in the documents, and two are latent weaknesses in `order_form.py` that this board doesn't trigger. I stopped at about 16:58 UTC. Scratch files are in `/tmp/pass8/n/`, and nothing under `/tmp/study` was changed.

All paths below are under `/tmp/study/desktop-lpbf/fast-track/control/scan-controller/study-rev-a1/`.

### Must-fix
None.

### Should-fix
None.

### Later

**L1. The round 5 bullet in `ROUNDS.md` (line 146) is out of date.**
- **What goes wrong:** it says both reviews were "still running when round 4 closed" and quotes their "latest summaries" at 16:21 and 16:26 UTC. But the board review's final report was committed at 16:47:37 UTC (`ae28f2d6`, "No must-fix or should-fix on the board or the order files"). That is 4.5 minutes before `f945787e` (16:52:04). The circuit review also committed again at 16:42 (`fcfcbdc8`).
- **Also:** "neither had found anything that stops the order" is true only on the circuit review's own A grade (`round5/circuit/COLD-FINDINGS.md` line 22). Its B grade means "decide before the order, or before the board goes into the machine", and it lists B items: C1 (a reversed J1 shorts the 24 V, off-board), C2 (the Pico can hold permits P1 and P2 true) and C7 (the bring-up list).
- **How I know:** `git log` times and the two review files. I could not read issue 551.
- **Fix:** cite the board review's final report at 16:47 UTC. Say the circuit review was still running with no A item, and name its B items.

**L2. The open-findings heading is dated after its own commit.**
- **What goes wrong:** `ROUNDS.md` line 156 says "updated 16:55 UTC", but the commit is 16:52:03 UTC.
- **Fix:** use the real time.

**L3. `order_form.py` can still miss a via near a footprint's edge.**
- **What goes wrong:** before testing pads, the script checks `fp.GetBoundingBox().Contains(v.GetPosition())`. That tests only the via's center. A via centered just outside a footprint's box, with its ring over an edge pad, is skipped before `HitTest` runs.
- **This board:** not affected. A separate count with no pre-check finds the same 4 vias (method under "Checked and found right"), and no other via comes within 0.05 mm of a pad.
- **Fix:** grow the box by the via's radius before testing, or drop the pre-check.

**L4. `order_form.py` counts paste-only "pads" as surface-mount pads.**
- **What goes wrong:** the 4 hits the script records are U1's four F.Paste-only window pads (empty pad number, SMD attribute, no copper), not copper pad 9. They come first in `fp.Pads()`, and the loop stops at the first hit.
- **This board:** harmless, since each via is also in pad 9. But a via under an aperture with no copper would turn the remark into the CHECK text.
- **Fix:** also require a copper layer, e.g. `p.IsOnCopperLayer()`.

**L5. The test behind the remark's sentence compares two different counts.**
- **What goes wrong:** `in_pads == len(in_heat)` compares "center inside the heat pad's box" with "ring touches any SMD pad". The two could come out equal while the sentence is false (one heat via missed, one other via counted). If `in_pads < len(in_heat)`, the CHECK text prints a negative number.
- **This board:** both are 4, and they are the same four vias.
- **Fix:** count the vias touching an SMD copper pad other than `heat`, and print the sentence only when that count is zero.

**L6. The form lists the stock reader's exit statuses correctly, but not all of them.**
- **What goes wrong:** a bad argument makes argparse exit with 2, the same code the form gives for "a line is short". Missing BOM columns exit with 1 (`sys.exit(msg)`, line 161). And "unread" means no JLCPCB record only: a line missing only its LCSC record is flagged but exits 0.
- **Fix:** add "read the last line ('N lines flagged, M of them stop an order')".

**L7. Small wording mismatches.**
- `ROUNDS.md` says "Via holes in a pad", where `checks/TABLE.md` says "in or touching a pad" (the check counts `hole_to_pad <= 0`).
- The new bullet says round 4 takes J2's shell figure from round 5's C-1, but C-1 says 4.7 mm and the form and `ROUNDS.md` say "about 4.6 mm".

### Checked and found right
- **Checksums:** `sha256sum -c SHA256SUMS` gives 21 OK. Comparing the folder's files with the list, the only unlisted files are `ORDER-FORM.md`, `SHA256SUMS` and `stock.csv`, so "every other file but `stock.csv`" is right.
- **Form matches the script:** I ran `order_form.py` on a copy in `/tmp/pass8/n/r4`. The only difference from the committed `ORDER-FORM.md` is the "Written … UTC" line. The script reports 354 vias, 4 in U1's pad, 4 in pads in all.
- **`HitTest`:** `HitTest(VECTOR2I, int aAccuracy)` is a real overload in KiCad 9.0.8 (it appears in the SWIG docstring). The accuracy works as a distance: for points 0.1, 0.2 and 0.3 mm outside the pad, it returns False at d − 1 µm and True at d + 1 µm. So a via whose ring touches a pad is counted, and the two `break`s mean no via is counted twice.
- **Independent via count:** every pad, F.Cu and B.Cu shapes, tested against a circle of the via's radius, finds 4 vias, all in U1 pad 9.
- **U1's thermal vias are 0.3 mm**, checked two ways:
  - pcbnew: 4 vias, 0.3 mm drill, 0.6 mm width.
  - `PTH.drl`: the 4 holes inside U1's pad are T1 (0.300 mm). T2 (0.400 mm, 4 holes) is elsewhere.
  - 350 at 0.3 mm plus 4 at 0.4 mm matches the form's row. No other `.md` file still says 0.4 mm.
- **Via row qualifier:** `checks/tools/summarize.py` line 416 leaves U1's thermal vias out of both counts (round 4 gives 0 / 0). So putting "(U1's 4 thermal vias apart)" over both halves of the row in `ROUNDS.md` is right; `TABLE.md`'s 0.20 mm row is the one missing it.
- **Zip timeline:**
  - Every Gerber, drill and job file has CreationDate 14:50:33, and the zip entries say 14:50 (the old zip's say 13:43).
  - `0f7f78c2` was committed at 15:14:09 UTC.
  - `59c1d57d` and `4758abc0` (the JLCDFM result, 15:05:28) hold `b23593fd…`; `0f7f78c2` and the zip now in the folder are `8edd1ae9…`.
  - This fits pass 2 ending at 14:50.
- **Job file:** `"Finish": "None"` and 0.035 mm (1 oz) copper on the inner layers. The form says ENIG and 0.5 oz inner, as the sentence states.
- **Stock reader:** exit 0, 2 and 3 for the stated reasons, `--proxy` and `--boards` (default 5) all match `stock_read.py`'s docstring and code.
- **Round 5 references:** C-4 is about the form and C-1 about J2. Circuit C3's 100 kΩ R33 was withdrawn because Q2's leakage keeps IN+ below 2.4 V.
- **Pass 7 row and finding 24:** labels K-L1 to K-L6, L-S1 and L-L1 to L-L5 all exist in `pass7.md`, and finding 24 is L-S1.

### Not done
- Issue 551's 16:21 and 16:26 summaries (no network).
- The bench-gate steps, finding 13's new wording, and `pass7.md` beyond its labels.
- The CHECK branch with a test via, since I edited no board.
- The 800 dpi pixel comparison claim.
