# Adversarial pass 5 (16:05 to 16:16 UTC, Dec 25)

Two fresh helpers that had not worked on round 4 were asked to prove wrong what pass 4's fixes left, at the same
time and on separate ground: **G**, the bring-up text in `../../ROUNDS.md` (the bench gate, the loose-part sweep,
the board-fix note and the note on a divider at C79); **H**, the order package (`../order/`, the remark, the note
on taking the rails off, and the round log's order section). Both read commit `6f63bf60` (board `bd74dd59…`, zip
`8edd1ae9…`, unchanged since pass 2). Neither split itself into more helpers. Ratings follow `../../ROUNDS.md`.

**Result: no must-fix. Three should-fix items, all in the text, none on the board or in the order files.** Each
helper returned its report as text; both are copied below as they came, with headings moved down one level. Their
scratch is in `/tmp/pass5/g/` and `/tmp/pass5/h/`.

## What was done about each finding

| Finding | Rated | What was done |
|---|---|---|
| G-S1. Below about 2 V of +5V_L the 0.5 V limit no longer catches a conducting optocoupler: the drop that pulls `NGATE` below U27's low threshold is only +5V_L minus 1.0 to 1.2 V (0.5 V at 1.7 V, 0.2 V at 1.4 V), and that is where the 1.7 V stop and the 10 Ω short sit | should-fix | **Fixed:** each drop under 0.5 V, and under 0.2 V wherever +5V_L is below 2.5 V; the 10 Ω short recorded as a hold in the low range; the sweep's pass rule the same; the text says that below about 1.3 V no limit can tell |
| G-S2. The R32 rule applies only while ARM is low, and no capture recorded ARM (a logic-side signal) | should-fix | **Fixed:** ARM is recorded on the `GATE_OUT` channel in the slow and fast captures (which have single-shot `GATE_OUT` runs of their own), against logic GND at J1 pin 2, or with a differential probe |
| H-S1. The note on taking the rails off said to clamp the board up to the break line; at the right edge that presses on the Pico's USB receptacle | should-fix | **Fixed** (`ORDER-FORM.md` and `../../ROUNDS.md`): never clamp the top side at the right edge; lay the board top side up with the break line on a bench edge (the underside is bare there), hold it away from the Pico and press the rail down |
| H-L1. R66 is nearer the edge (0.99 mm) than C8 (1.38 mm), and C8 reaches the feedback node through a via 0.95 mm from it | later | **Done:** R66 named first, and a continuity check from C8 pad 2 to R1 pad 2 added (nets checked with pcbnew) |
| H-L2. JLCDFM ran twice (board check 13:09 on an earlier export, assembly check 15:05), not once; neither saw the final zip | later | **Done:** both runs named in `ORDER-FORM.md` and `../../ROUNDS.md`, with "run the board check again on the final zip on the day" |
| H-L3. The remark was 325 characters (limit unknown); the Pico 2's line says "Standard Only, X-ray" and the form did not mention an X-ray fee | later | **Done:** the remark shortened to 287 characters; the PCBA row mentions the X-ray fee |
| G, later: trigger on the drop channels, not on `NGATE` or `NARM`; remove the TP2 and TP40 feeds before step 4; the step 1 explanation (U27 is in lockout at the lowest stops); TP2's return; 20 parts, not 10, and probably not JLCPCB's lot; an open lower divider resistor at C79 puts 10 to 11 V on the input; a comparator powered from +5V_L has its own unspecified region; hot parts | later | **Folded into `../../ROUNDS.md`** |

Also after this pass, from round 5's board review (C-1 and C-4, read on the branch at 16:10): the remark gives J2's shell as about 4.6 mm past the edge (the part JLCPCB fits) instead of KiCad's 7 mm outline, and the form now asks for Confirm Parts Placement and Confirm Production file and names the mark, the quantity and the defaults.

## Helper H's report: the order package

I found no must-fix items, one should-fix and three later items. The PCB remark is right and clear, and it agrees with the board, the Gerbers and the form's settings. The weak point is the new note on taking the rails off.

### Should-fix

**S1. The rail-removal note tells the person to clamp on top of the Pico's USB receptacle.**
- **Where:** `SA/round4/order/ORDER-FORM.md`, "Not on the form", second bullet. `SA/ROUNDS.md` says the same in its "For the order" paragraph.
- **What goes wrong:** "Clamp the board right up to the break line" can't be done on the top side of the right edge without pressing on parts. A1's fab polygon for the micro-USB receptacle runs x 160.35 to 166.05 mm (y 11.45 to 19.55), so the receptacle sits on top of the break line. It is the tallest thing there, so a vise jaw that reaches the line rests on it. Other parts the jaw would press on:
  - the Pico module's end, at x 164.75;
  - R66's pads, 0.99 mm from the line, and C8's, 1.38 mm;
  - L1, a 4.5 mm tall inductor, 3.0 mm in;
  - JP1's header pins, 4.4 mm in.

  A bent receptacle shell or lifted pads takes out the board's only USB port. Swapping a soldered Pico 2 costs a day on the bench.
- **How I know:** the A1, R66, C8, L1 and JP1 geometry, read with pcbnew. As a second check, the Pico 2 data sheet's drawing has the receptacle about 1.3 mm past the module's end, and 164.75 + 1.3 gives 166.05. The form's own edge-rail row agrees (A1 0.05 mm past the right edge).
- **The underside is bare there:** it has no parts within 4.3 mm of the right edge. JLCPCB only assembles the top side, JP1's pads end at x 161.64, and MH3 is only at y 88 to 98.
- **Smallest fix:** replace the clamp sentence with: "Lay the board top side up with the break line on a bench edge (the underside is bare there). Hold it down by hand away from the Pico, and press the rail down. Never clamp the top side at this edge." "Bend the rail away" doesn't say which way; this does. Or let JLCPCB remove the rails for its fee.

### Later

**L1. The note names the wrong part as the closest, and a visual look misses the weak spot.**
- R66 is closer to the line than C8: pads 0.99 mm away, courtyard 0.71 mm. The form gives the 1.38 mm figure to C8 only, and ROUNDS.md names only C8, leaving out R66 and the Pico's pads.
- C8's pad 2 reaches BUCK_FB only through a via at (165.05, 30.27). That via's center is 0.95 mm from the line and its ring 0.65 mm. A cracked via barrel doesn't show when you look at it.
- The DC feedback path (R1, R2, U1 pin 5) doesn't go through that via, so the worst case is a noisy buck, not overvoltage.
- **Fix:** list R66 first, and add a continuity check after the rails come off, from C8 pad 2 to R1 pad 2.

**L2. The form and the round log disagree on how many times JLCDFM ran.**
- The form says JLCDFM "was run once on round 4 (15:05 UTC)", and that this zip differs from the one it saw "only in the paste layer".
- ROUNDS.md says the board check ran at 13:09 UTC on an export from before the last silkscreen change. The 15:05 run was the assembly check.
- So JLCPCB's fabrication check has never seen the final silkscreen or paste layers.
- **Fix:** say "twice", with what each run covered. Better, run the board check again on the final zip on the day.

**L3. Small items.**
- The remark is now 325 characters (pass 4 measured about 230 for the older text). Whether the form limits its length is still unchecked.
- stock.csv marks the Pico 2 "Standard Only, X-ray". The form doesn't mention X-ray, so a fee line could come as a surprise.

### Checked and found right

- **"Left and right":** Edge_Cuts runs X 0 to 166 and Y 0 to −100, so left and right are the two 100 mm sides. The 6 mm notch (x 77 to 89) is on the bottom edge, and pass 3 records it as intentional.
- **"J1 to J4 sit on the bottom edge":** true. Their centers are at Y −89.3 to −92 in the placement file, which uses the same orientation as the Gerbers.
- **U1's four thermal vias:**
  - They are GND vias, 0.3 mm holes with 0.6 mm pads, and locked.
  - On top they sit inside the exposed-pad mask opening (F_Mask has one flash at 152, −37). On the bottom they are tented: B_Mask has no openings there.
  - So "leave them as drawn, with no plugging or filling" agrees with "Tented". There is no via-in-pad option to clash with, because Epoxy Filled &amp; Capped isn't chosen.
  - All four lie inside the paste windows. That is pass 3's C3, still open and not new.
- **Via sizes:** the four 0.4 mm vias are +24V vias elsewhere on the board, not U1's. The form doesn't say otherwise.
- **Smallest hole and track:** 0.3 mm (Excellon tool T1) and 0.2 mm (smallest of 1,718 tracks).
- **Copper near the edges:** copper stops 0.65 mm from every edge on all four layers, inside JLCPCB's 0.4 mm V-cut rule.
- **Hashes:**
  - `sha256sum -c SHA256SUMS` passes.
  - The zip, BOM and placement-file hashes are the same in ORDER-FORM.md, ROUNDS.md and ORDER-CHECKS.md.
  - The board file hashes to `bd74dd59…`, as the form says.
  - All 16 files in the zip are byte for byte the same as those in `gerbers/`.
- **BOM and placement file:**
  - Both have 190 designators, the same set: 85 rows and 78 part numbers.
  - The nine unfitted parts are marked DNP, excluded from the BOM and placement file, and have no paste.
  - No fitted part carries an exclusion flag.
- **Stock:** the form's table and the "thinnest lines" match stock.csv (for example, 1154 / 20 = 58 times).
- **Remark text:** identical in ORDER-FORM.md and ROUNDS.md.

### Not done

- I didn't confirm whether JLCPCB joins its rails by V-cut or by tabs. S1 holds either way.
- I didn't sign in, so I couldn't see JLCPCB's actual rail options or the remark field's length limit.

My working scripts are in `/tmp/pass5/h/`. I edited nothing under `/tmp/study`.

## Helper G's report: the bring-up text

No must-fix found. There are two should-fix items and several later ones. Everything was read-only; nothing was written outside /tmp/pass5/g.

### Should-fix

**S1. Below about 2 V of +5V_L, the 0.5 V limit no longer catches a conducting optocoupler. That is where the 1.7 V stop and step 2's 10 Ω short sit.**
- *Place:* the "Pass, in every run" rule and its line "1.3 to 2.8 mA… so 0.5 V is conservative"; the sweep's "within 0.5 V of V_CC" uses the same limit.
- *What goes wrong:* 1.3 and 2.8 mA are (2.5 − 1.2)/1 kΩ and (4.0 − 1.2)/1 kΩ. They hold only at the 2.5 V and 4.0 V stops, with U27's typical V_IL.
  - The drop that pulls NGATE below V_IL is +5V_L − V_IL. TI gives V_IL as 1.0 V minimum and 1.2 V typical, with no maximum. That drop is 0.5 V at +5V_L = 1.7 V, 0.3 V at 1.5 V and 0.2 V at 1.4 V.
  - Going down, IN+ (0.958 × +5V_L) that is already high stays high to +5V_L ≈ 1.05–1.25 V.
  - When +5V_L is lost alone, +12V_L stays up, so U27 is running in that range. That is B1's worst case.
  - Step 2's 10 Ω short holds +5V_L at U22's limit × 10 Ω, about 1 to 2 V, for 1 s. A U20 conducting there reads 0.2–0.4 V across R31 and passes.
  - R32 has the same problem through Q2: the BSS138P's V_GS(th) is 0.9–1.5 V at 250 µA. At 1.7 V, a 0.2–0.3 V drop already turns a high-threshold Q2 off.
  - Below 0.5 V the rule cannot fail at all.
- *Second check:* pass4.md line 116 shows the limit was derived only at the 2.5 V and 4.0 V stops. The 1.7 V stop was added later from pass 4's "later" list, and the limit was not looked at again.
  - In step 1, U27 is probably in UVLO at the 1.7 V and 2.0 V stops. VOFF is 3.45–4.35 V, which puts +5V_L at about 1.75–2.6 V. So step 2 is the only place where U27 runs at low +5V_L.
- *Fix:* make the limit relative: each drop under 0.5 V and under 10 % of +5V_L (or under 0.2 V wherever +5V_L is below 2.5 V). Record +5V_L during the 10 Ω short as a hold. Change the sweep's pass rule the same way.

**S2. The R32 rule depends on ARM, and no capture records ARM.**
- *Place:* the "Watch" setup gives four channels, all against GND_L: +5V_L, GATE_OUT and the two drops. The rule applies only "whenever ARM (TP15) is low".
- *What goes wrong:* ARM is a fifth signal, and it sits on the logic side, referenced to GND (U11, TP15 at y = 21.8 mm, above the barrier at y = 50).
  - It changes during captures. In step 4 the Pico keeps running from VSYS while the laser side collapses. In step 3 the Pico browns out near 2.1 V at TP2: D3's roughly 0.3 V drop comes before VSYS's 1.8 V minimum, so the board does not "stay armed all the way".
  - A large R32 drop is normal while armed and a failure while unarmed. The record cannot tell which.
- *Second check:* design.py has ARM = SYNC_OK AND HB_OK on +3V3/GND, and the board file has TP15 on ARM on the logic side. A four-channel scope is already full.
- *Fix:* in the slow and fast captures, put ARM on the GATE_OUT channel (GATE_OUT has its own single-shot run). Clip its ground to logic GND, and say that this ties GND to GND_L through the scope, which is harmless here with J3 unplugged.

### Later
- **Fast-event triggers:** an "edge or runt trigger on NGATE and NARM" on the single-ended net fires on every supply move, because NGATE follows +5V_L through R31. Trigger on the differential channel (the drop) instead. The 4.5 V trigger on +5V_L already covers the events.
- **TP2's return:** "against GND at J1 pin 2 (TP3 is 134 mm away)" reads as if J1 were closer. It is 139 mm from TP2 (board file). Give the screw terminal as the reason, not the distance.
- **Step 4:** it never says to remove the TP2 and TP40 bench feeds. If TP40 stays on, +12V_L stays up and step 4 tests nothing; if TP2 stays on, the bench supply fights the buck's output.
- **"Going up… above about 2.2 V":** 2.2/0.958 is 2.3 V, and TI gives no minimum V_IH. In step 1 the floor comes from U27's UVLO (VON 3.7–4.65 V), not from the input threshold. "U27 runs down to about 1.5 V" is the optimistic end; typical VOFF puts it near 2.2 V.
- **Sweep sample size:** "10 to 20" parts. Zero failures in 10 bounds the lot only below 26 %, so say 20. Loose C92651 bought from LCSC is probably not the lot JLCPCB assembles from.
- **C79 divider:** an open lower resistor (a hand-fitted 0603) puts about 10–11 V through 1.5 kΩ onto a 5 V input, up to about 8 mA. Check that input's clamp rating before choosing the divider.
- **Board-fix note:** a comparator powered from +5V_L has its own unspecified region below its minimum supply, the same kind of problem as B1. It needs an output defined down to about 1.05 V, or it should be powered from +12V_L.
- **Safety wording:** U22 runs at 1.2–2 W in step 2, and the warm runs heat parts; warn people not to touch them.

### Checked and right
- **Numbers, recomputed:**
  - The C79 divider gives 4.68 V open-circuit (4.53 V at 12.0 V), a 566 Ω source, 4.11 V at 1 mA and 39.7 mW in R34.
  - The 68 Ω case gives 74 mA, 0.548 W in R34 and 0.37 W in the 68 Ω.
  - Zero failures in 20 bounds the lot below 13.9 % at 95 % confidence.
  - The 0.96 factor is 10 k against U27's 230 k pull-down on IN+.
  - The buck's enable is at 0.518 V when back-fed, and the buck starts at 12.45 V.
  - U22 dissipates 1.1 to 2 W in step 2.
- **Data sheets:** Lite-On's I_OH is at most 100 µA in both bands. ST's plain L78L05C is 4.5–5.5 V (IO 1–40 mA, VI 7–20 V), so "may sit at 4.5 V" is fair. The Pico 2's VSYS minimum is 1.8 V.
- **Board:** pad 2 of R31 and R32 is NGATE and NARM. TP40, 41, 44, 45, 15 and 16 are on the nets the text names. U20 is about 5 mm from PS2.
- **Board-fix note:** otherwise fair: a supervisor is only a partial fix, a regulator of ±1–2 % plus a threshold near 4.6 V is needed, and no isolation barrier is involved.
- **Safety:** with J3 unplugged, current limits set and short durations, no step endangers the person, the equipment or the board.

Scripts are in /tmp/pass5/g/ (pads.py, the board query).
