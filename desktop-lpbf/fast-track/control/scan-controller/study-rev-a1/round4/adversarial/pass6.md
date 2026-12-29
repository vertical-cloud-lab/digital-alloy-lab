# Adversarial pass 6 (16:19 to 16:33 UTC, Dec 25)

Two fresh helpers that had not worked on round 4 were asked to prove wrong what pass 5's fixes left, at the same
time and on separate ground: **I**, the bring-up text in `../../ROUNDS.md`; **J**, the order package. Both read
commit `4a530680` (board `bd74dd59…`, zip `8edd1ae9…`, unchanged since pass 2). Neither split itself into more
helpers. Ratings follow `../../ROUNDS.md`.

**Result: no must-fix. Four should-fix items, all in the text, none on the board or in the order files.** Each
helper returned its report as text; both are copied below as they came, with headings moved down one level.

## What was done about each finding

| Finding | Rated | What was done |
|---|---|---|
| J-S1. The form's "read stock again on the day" command was `bash make_order.sh --stock`, which deletes `order/`, exports the zip again (a new hash, not the one six passes checked), can exit before it rewrites the form, and fails from a fresh clone | should-fix | **Fixed:** the form gives `python3 part-checks/stock_read.py order/jlc/scan-controller-bom.csv /tmp/stock.csv --pages`, run from `round4/`, which touches no upload file |
| I-S1. Step 3 ran with USB unplugged, so the Pico browns out at about 2.1 V on TP2 while +5V_L is still 3 to 4 V: the armed state never reaches the lower gap, where U20 alone can turn the gate on | should-fix | **Fixed:** step 3 runs with USB in (the Pico and ARM then run from USB; D3 keeps VSYS off +5V, and the Pico's VBUS pin is not connected on the board), and TP2 is ramped from 5 V to 0 and back with step 1's stops |
| I-S2. A meter in min/max mode keeps one extreme with no time, so it can't apply limits that depend on +5V_L or on ARM | should-fix | **Fixed:** a meter only with 0.2 V as the limit for the whole run, and only on a resistor whose rule doesn't change during it; otherwise a differential probe on the scope |
| I-S3. Nothing checks that the settled +5V_L is inside Lite-On's 4.5 to 5.5 V; a plain-grade 78L05 may sit at 4.5 V | should-fix | **Fixed:** a new step 5: the settled +5V_L at TP41, cold and after the warm run, at least 4.6 V, or a tighter-grade U22 |
| J-L1. "No other via is in a pad": the mounting holes' pads carry plated holes | later | **Done:** "surface-mount pad" |
| J-L2. "Every file's sha256 is in SHA256SUMS": the form and `stock.csv` are left out by design | later | **Done:** the sentence says so |
| I, later: the sweep's 90 °C is past Lite-On's 85 °C maximum; U22 takes up to 3 W in the armed short; the drop channels' trigger level; ARM replaces `GATE_OUT` on its channel | later | **Folded into `../../ROUNDS.md`** (85 °C, and the swept parts are not fitted afterwards) |

## Helper J's report: the order package

I found nothing that must be fixed. There is one should-fix, in the instructions rather than the order files, and two later items. I edited nothing under /tmp/study. My scratch scripts are in `/tmp/pass6/j/`.

### Should-fix

**J-S1. The form's stock instruction re-runs the whole export, and can delete the form itself.**
- **Where:** `ORDER-FORM.md` line 62, "read it again on the day (`bash make_order.sh --stock`)", written by `order_form.py` lines 149 and 151.
- **What goes wrong:** `make_order.sh` does much more than read stock.
  - **It replaces the reviewed files.** Line 62 runs `rm -rf order`, then the script exports the zip, BOM, placement file and `SHA256SUMS` again. The form itself says the zip's hash changes with every export. So on the day, the person uploads a zip that is not `8edd1ae9…`, the one that `ROUNDS.md`, `ORDER-CHECKS.md` and six passes checked.
  - **It can leave no form at all.** If a stock line is short (exit 2) or the site refuses the reader (exit 3), line 84 exits before line 87 rewrites `ORDER-FORM.md`. The form is then gone, in exactly the case where the person needs it.
  - **From a fresh clone the stock is never re-read.** Step 2 exits 3 unless all 78 of JLCPCB's library records are in `/tmp/dl/easyeda`, and those are not in the repo (script header, lines 12 to 14).
  - **It runs from the wrong folder.** The script lives in `round4/`, not in `order/` beside the form.
- **How I know:** I read `make_order.sh` lines 21 to 88 (the `rm -rf`, the export, and the exit before step 7). As a second check, the form's own sentence on zip hashes, and the Gerber headers (`TF.CreationDate 2026-12-25T14:50:33`), confirm that any new export gets a new zip hash. I did not run the script, because it writes under /tmp/study.
- **Smallest fix:** say "from `round4/`: `python3 part-checks/stock_read.py order/jlc/scan-controller-bom.csv /tmp/stock.csv --pages`". That reads stock and touches no upload file. Keep `make_order.sh` for rebuilding the files.

### Later

**J-L1. The remark says "No other via is in a pad", but the mounting holes have plated holes in their pads.**
- MH1 to MH4 (`MountingHole_3.2mm_M3_Pad_Via`) carry 32 plated 0.5 mm holes, drill tool T3, inside pads that are open on both sides. That breaks "Tented", and taken literally it breaks the remark too.
- The risk of a question from JLCPCB is low: these are through-hole pads with no paste, the drill file labels them component drills, and JLCDFM flagged only U1's four vias.
- **Fix:** "No other via is in a surface-mount pad."

**J-L2. The form says "Every file's sha256 is in SHA256SUMS", but two are not.**
- By design, `SHA256SUMS` leaves out `stock.csv` and `ORDER-FORM.md` (`make_order.sh` line 75). `stock.csv`'s hash is printed in the form itself.

### Checked and found right

- **Hashes:**
  - `sha256sum -c SHA256SUMS` passes.
  - All 16 files in the zip are byte for byte the same as those in `gerbers/`.
  - The board hashes to `bd74dd59…` and `stock.csv` to `2dae082e…`, as the form says.
  - The three upload hashes are the same in the form, `ROUNDS.md` and `ORDER-CHECKS.md`.
- **Counts:**
  - 85 BOM rows, 78 part numbers and 190 designators, the same set in the BOM and the placement file.
  - 13 rows share 6 part numbers; all 190 placement rows are on Top.
  - 354 vias: 350 of 0.3 mm and 4 of 0.4 mm. Smallest track 0.2 mm. 4 layers, 1.6 mm.
  - The outline is 166 x 100 mm, drawn with a 0.1 mm line, with a 6 mm radius notch in the bottom edge. The NPTH drill file is empty.
  - `TABLE.md`'s figure of 284 vias near a pad opening is for this board.
- **Unfitted parts:** the nine the form lists are exactly the board's DNP parts. They are excluded from the BOM and placement file, and their pads are off the paste layer. Test points and mounting holes have no paste either.
- **Rail note:**
  - R66 is 0.99 mm and C8 1.38 mm from the edge (pad to the outer side of the outline line).
  - C8 pad 2 and R1 pad 2 are both on `BUCK_FB`.
  - J1 to J4 sit on the bottom edge, and the Pico's receptacle is on the right edge.
- **Remark:** identical in the form and `ROUNDS.md`, 287 characters.
- **Polarity, checked against JLCPCB's own library records in `/tmp/dl/easyeda`:**
  - C45162's pad 1 is its marked "+" and chamfered side, and at rotation 180 it lands on C1 pad 1 (+24V). So C1 is the right way round.
  - C2286 and C2287 put their pad 1 on the opposite side from C12624's. At the same rotation, their pad 2 sits on the GND pad, which fits "anode first" and the instruction to decline a turn of D5, D6 or D9.
- **Stock:** the table, the flagged line, the thinnest lines and the read window all match `stock.csv` (for example 1154 / 20 = 58 times). The new-part numbers quoted in `ROUNDS.md` match too.
- **JLCDFM timeline:** the Gerbers were made at 14:50:33. The pass 2 fix was committed at 15:14, and JLCDFM's 15:05 run was on the earlier committed zip. This is consistent with "neither saw this zip".

### Not done

- JLCPCB's live form needs a sign-in, so I could not check it: how the rail field behaves with "single pieces", or whether the remark field has a length limit.
- I did not re-derive J2's 4.6 mm shell overhang from Connfly's drawing.

## Helper I's report: the bring-up text

I found no must-fix and three should-fix items. Two are holes in what the gate can catch, and one is a reading the gate never takes. I only read files and ran calculations; nothing under /tmp/study was edited.

### Should-fix

**S1. Step 3 can't test the armed state below 2.7 V of +5V_L.** This is the state where one optocoupler alone, U20, turns the gate on.
- **Where:** step 3, "stop for 10 s with +5V_L at about 4.0 V and, if it gets there, 2.5 V … the board stays armed through most of the ramp."
- **What goes wrong:** USB is unplugged, so the Pico runs from TP2 and browns out near 2.1 V there. At that point +5V_L is still about 3.0 to 4.0 V, so armed and low +5V_L never happen together. The 2.5 V armed stop can't be reached, and neither can the 2.0, 2.4, 2.6 and 1.7 V stops. Armed, the only coverage below 2.7 V is step 2's two 1 to 2 s holds, reached by a fast drop, at voltages set only roughly by U22's limit current. Step 4 with USB in only crosses that range in milliseconds. Pass 3's window for typical parts is narrow (2.2 to 2.7 V going down), and a 2.5 V hold that actually lands at 2.2 or 2.8 V misses it.
- **How I know, two ways:**
  - PS2 is a fixed-ratio 5 V to 12 V module, about 2.4 to 2.7 times its input. At TP2 = 2.1 V, +12V_L is 5.0 to 5.7 V, and after U22's 1.7 to 2 V dropout (ST table) +5V_L is 3.0 to 4.0 V.
  - The text's own step 1 note says U27 is in UVLO at the 2.0 and 2.4 V stops, which means +12V_L is under about 4.2 V there. That needs TP2 under about 1.8 V, where the Pico is already off.
- **Smallest fix:** run step 3 with USB in (the host or a plain 5 V USB supply). ARM then needs only the Pico: SYNC_OK comes from the Pico's XY_SYNC pin (U10), and +3V3 is the Pico's own 3V3 output. D3 blocks VSYS from back-feeding +5V, and the Pico's VBUS pin is not connected on the board. Then ramp TP2 from 5 V to 0 and back, with step 1's stops. Keep step 2 armed as written, for the low range with U27 running.

**S2. The "meter in min/max mode" option can't apply the pass rule.**
- **Where:** "Measure each drop directly: a differential probe, or a meter in min/max mode", read against "under 0.2 V wherever +5V_L is below 2.5 V; the same for R32 whenever ARM is low."
- **What goes wrong:** both limits depend on when the drop happens, and a min/max meter keeps one extreme with no time.
  - Every step 1 run crosses 2.5 V. A recorded maximum of, say, 0.35 V passes if it happened at 4 V and fails if it happened at 1.7 V. That reopens pass 5's G-S1 for anyone who owns one differential probe and uses the meter for the second drop.
  - Across R32 in step 3, the armed part (U21 lit, drop about equal to +5V_L) sets the maximum, so the unarmed tail can't be judged at all.
- **Second check:** pass 5's own derivation puts the drop that turns the gate on at 0.5 V at 1.7 V and 0.2 V at 1.4 V. Only the scope record ties a drop to +5V_L and ARM.
- **Smallest fix:** allow a meter only with 0.2 V as the limit for the whole run, and only on a resistor whose rule doesn't change during that run (R31 in steps 1 to 3, R32 in steps 1 and 2). Everywhere else, use a differential probe on the scope.

**S3. The gate never checks that +5V_L in normal running is inside Lite-On's specified range.**
- **Where:** the whole gate. +5V_L is only watched while it moves.
- **What goes wrong:** U22 is UMW's 78L05 (C347258, from `order/stock.csv`), grade unchecked. ST's plain L78L05C gives 4.6 to 5.4 V at 25 °C and 4.5 to 5.5 V over line, load and temperature (l78l.txt, table 4). Lite-On specifies 4.5 to 5.5 V. A board whose +5V_L settles at or just under 4.5 V when warm runs both optocouplers at the edge of, or inside, the unspecified band all the time, armed included. The gate's 10 s hold at 4.0 V doesn't stand in for hours at about 4.45 V.
- **Second check:** "Still open" already says ST's grade "may sit at 4.5 V", and pass 5 confirmed that, but nothing in the gate measures it.
- **Smallest fix:** add a pass item. Record the settled +5V_L at TP41, board running with the laser side loaded, cold and after the warm run. Require at least 4.6 V, otherwise swap U22 for a tighter-grade part.

### Later
- The sweep's "hot point at about 90 °C" is above Lite-On's absolute-maximum operating temperature of 85 °C (liteon.txt, line 187). The 90 °C result is outside any specification, and those 20 parts should not be fitted to boards afterwards.
- In step 2 armed, the TP40 supply is set 1 V above PS2's unloaded output, which may be 13 to 14 V. +12V_L then reaches about 14.5 V, so U22 takes 2.2 to 2.9 W into the direct short, not "close to 2 W". The thermal limit protects it, but the warning should give the higher figure.
- The trigger level for the separate drop-channel runs is never given. It should be 0.2 V, since fast events cross the low range.
- The roll-mode bullet lists GATE_OUT (TP44) among the channels shown, then puts ARM on that same channel. Say plainly that ARM replaces GATE_OUT there.

### Checked and right
- **Test points:** TP2 (+5V), TP15 (ARM), TP16 (GATE_REQ), TP40 (+12V_L), TP41 (+5V_L), TP44 (GATE_OUT), TP45 (GND_L) and J1 pin 2 (GND) all match design.py.
- **Back-feed in step 3:** +24V carries only the entry parts and the buck, and D1 blocks back-feed to J1. EN sits at 0.518 V.
- **Pass limits:** U27's V_IN_H (2.4 V maximum) and V_IN_L (1.0 V minimum, 1.2 V typical) match the limit derivation. The R32 limits are conservative through Q2's 0.9 to 1.5 V threshold.
- **Sweep statistics:** 0 of 20 gives under 13.9 %, and 0 of 10 under 25.9 %, at 95 % confidence.
- **Upper gap:** the 3.6 to 4.5 V band is covered by ramps and stops in both states, and by step 4 power-down with USB out (armed while +5V_L falls through the gap).
