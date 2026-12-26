# Adversarial pass 7 (16:38 to 16:48 UTC, Dec 25)

Two fresh helpers that had not worked on round 4 tried to prove wrong what pass 6's fixes left. They ran at the same
time, on separate ground:
- **K**, the order package and the round 4 section of `../../ROUNDS.md`;
- **L**, the bench gate in `../../ROUNDS.md` ("Before a laser is connected to a round 4 board").

Both read commit `6f0de1b2`: board `bd74dd59…` and zip `8edd1ae9…`, unchanged since pass 2. Neither split itself
into more helpers. Ratings follow `../../ROUNDS.md`.

**Result: no must-fix.**
- **K: no should-fix.** The order package is clean.
- **L: one should-fix (L-S1)**, in the bench gate's text. It is fixed.

Neither found anything on the board or in the upload files. Each helper returned its report as text; both are copied
below as they came, with headings moved down one level.

## What was done about each finding

| Finding | Rated | What was done |
|---|---|---|
| L-S1. Step 3 ramped TP2 (+5V) from 5 V to 0, so its low stops relied on PS2 running at 1.4 to 2.6 V in. PS2's minimum input is 4.5 V: it may stop, and +5V_L then jumps from about 5 V to 0 and never sits in the window | should-fix | **Fixed:** step 3 leaves TP2 unfed and ramps +12V_L at TP40 exactly as step 1 does (same diode, supply and stops). USB stays in, so the Pico and ARM run from USB. PS2 stays off because its input is +5V. "Then step 2 armed" is done the same way, with TP40 at about 12 V, so the 3 W case and step 4's TP2 feed are gone |
| L-L1, L-L2. Step 5 had no state to measure in, a "warm run" done only on the first board and in step 1, and no upper limit | later | **Done:** step 5 measures on 24 V with the firmware running (so armed), cold and after 30 minutes or more. It passes at 4.6 to 5.4 V; above 5.4 V, suspect U22 |
| L-L3. The TP40 supply left on from step 2 would hold +12V_L | later | **Gone** with L-S1's fix |
| L-L4. "Arm" can mislead (the firmware refuses its own ARM while LASER_PG is low) | later | **Done:** "the firmware running its frames and heartbeat, so ARM is high at TP15: it is whenever they run, even in a fault state" |
| L-L5. The meter rule could be read to allow R32 in step 2's armed run | later | **Done:** "R32 in steps 1 and 2, but not in step 2's armed run" |
| K-L1. `ROUNDS.md` called U1's thermal vias "0.4 mm"; they are 0.3 mm holes on 0.6 mm pads, and the board's four 0.4 mm vias are on +24V elsewhere | later | **Fixed** in `ROUNDS.md`, after checking it with pcbnew. `pass3.md` (line 69, finding C3) is left as that helper wrote it |
| K-L2. The checks table's via row had lost `TABLE.md`'s "(U1's thermal vias apart)" | later | **Fixed:** "(U1's 4 thermal vias apart)" |
| K-L3. `ROUNDS.md` still said `SHA256SUMS` covers every file | later | **Fixed:** "every other file but `stock.csv`" |
| K-L4. "The zip changed after that run (15:15 UTC)": the new zip was exported at 14:50 | later | **Fixed:** exported at 14:50 UTC and committed at 15:14 UTC (`0f7f78c2`), so the branch still held `b23593fd…` when JLCDFM ran at 15:05 |
| K-L5. The form's "No other via is in a surface-mount pad" was a fixed string, and the count behind it tested only each via's center | later | **Fixed** in `order_form.py`. The count now uses the via's ring (`HitTest` with the via's radius). The sentence is printed only when the count equals U1's four; otherwise a bold CHECK. Regenerated: still "4 in U1's pad, 4 in pads in all" |
| K-L6. The form didn't say how to read a stock re-read; the job file says `"Finish": "None"` | later | **Done:** the reader's exit statuses (0, 2, 3), `--proxy 127.0.0.1:1080` and `--boards N` are on the form. The job file's finish is added to `ROUNDS.md`'s sentence on its copper weight |

## Helper K's report: the order package

I found no must-fix and no should-fix items in pass 6's three changes or anywhere else in the order package. There are six later items, all in the write-up or the form script; none touches the upload files. I stopped at 16:45 UTC, edited nothing under /tmp/study, and kept scratch files in `/tmp/pass7/k/`.

### Must-fix
None.

### Should-fix
None.

### Later

**K-L1. U1's thermal vias are called "0.4 mm" in two places.**
- **Where:** `ROUNDS.md` line 140 ("Solder can wick into the four 0.4 mm vias") and `round4/adversarial/pass3.md` line 69.
- **What goes wrong:** U1's four vias have 0.3 mm holes on a 0.6 mm pad. The board's four 0.4 mm vias are +24V vias somewhere else.
- **How I know:**
  - pcbnew reads a 0.3 mm drill at all four positions: (151.4/152.6, 36.15/37.85).
  - In `PTH.drl`, all four positions are under tool T1 (0.300 mm). Tool T2's (0.400 mm) four holes are at (146.26, 72.5), (147.898, 36.297), (149.6, 31.49) and (152.35, 43.91), all on +24V.
- **Fix:** change it to "the four 0.3 mm vias".

**K-L2. The checks table drops a qualifier that its source has.**
- **Where:** `ROUNDS.md` line 55, round 4 column: "Via holes in a pad … 0 / 0".
- **What goes wrong:** `TABLE.md` line 129 labels the same row "(U1's thermal vias apart)". Without that, the row reads as contradicting the remark's "4 vias in U1's thermal pad".
- **How I know:**
  - `summary.json` gives `via_holes_in_U1_thermal_pad = 4` and `via_holes_in_or_touching_pad = 0`.
  - My own geometry check finds exactly those four (details in "checked and found right").
- **Fix:** add "(U1's 4 thermal vias apart)" to the row label.

**K-L3. ROUNDS.md still says SHA256SUMS covers every file.**
- **Where:** `ROUNDS.md` line 78: "`SHA256SUMS` for every file".
- **What goes wrong:** the form and `stock.csv` are left out by design. Pass 6's J-L2 fixed this sentence in the form only.
- **How I know:**
  - `SHA256SUMS` has 21 entries, and neither file is among them.
  - `make_order.sh` line 75 excludes both.
- **Fix:** write "for every file but the form and `stock.csv`".

**K-L4. The zip-change timeline in ROUNDS.md is wrong.**
- **Where:** `ROUNDS.md` line 90: "The zip changed after that run … (15:15 UTC)".
- **What goes wrong:** the `8edd1ae9` zip already existed at 14:50, about 15 minutes before the 15:05 JLCDFM run, so "after that run" is wrong. Which zip JLCDFM saw rests only on the run notes. The order is not affected, because the form already says to rerun the board check on the day.
- **How I know:**
  - Every Gerber, both drill files and the job file carry `TF.CreationDate 2026-12-25T14:50:33`.
  - `jlc/ORDER-CHECKS.md` was written at 14:50:41Z and already lists `8edd1ae9…`.
- **Fix:** say the zip was re-exported at 14:50 with pass 2's paste change, and that the 15:05 run used the earlier `b23593fd` upload, or say that this is not known.

**K-L5. The form's via sentence is a fixed string backed by a weak count.**
- **Where:** `order_form.py` lines 39–50 and 98.
- **What goes wrong:**
  - "No other via is in a surface-mount pad." is printed whatever the count says.
  - The count behind it, `in_pads`, only checks whether the via's center point is inside a pad (`p.HitTest(v.GetPosition())`). A via hole overlapping a pad's edge would not be counted.
  - The sentence is true on this board, but a future board would not trip it.
- **How I know:** I read the code, and I regenerated the form in a scratch copy, where the script printed "4 in U1's pad, 4 in pads in all".
- **Fix:** use `p.HitTest(pos, v.GetWidth(pcbnew.F_Cu)//2)`, and print the sentence only when `in_pads == len(in_heat)`; otherwise print a bold "check".

**K-L6. The stock re-read instruction doesn't say how to read the result.**
- **Where:** the form's Stock section.
- **What's missing:**
  - Exit status 0 means every line is in stock, 2 means a line is short, and 3 means the site returned HTTP 403, so rerun with `--proxy 127.0.0.1:1080` through the tunnel.
  - Add `--boards N` if the quantity isn't 5.
- **Smaller note:** the Gerber job file says `"Finish": "None"`. JLCPCB goes by the form, as ROUNDS already says for the copper weight.
- **Fix:** one sentence in the form.

### Checked and found right

**Pass 6's three changes**
- **Stock command:**
  - `part-checks/stock_read.py` exists and its argparse takes `bom out --pages`; both paths resolve from `round4/`.
  - It writes only the output path (plus `--raw` if given), and only at the end.
  - It sets `dont_write_bytecode` before importing `fetch_live`, whose top level is only constants and functions, with a fallback if `requests` is missing. It makes public reads only.
  - So it touches no upload file and does what the form says.
- **"No other via is in a surface-mount pad":** true, checked two ways:
  - Shapely polygons of all 633 SMD pad layers, tested against each via's hole and ring: only U1 pad 9's four vias, and no ring touches any other pad.
  - pcbnew `HitTest` with the via's radius gives the same four (the extra hits were U1's unnumbered pads at the same four positions).
  - The closest other via hole is 0.232 mm from U53 pad 2, which matches `summary.json`.
- **SHA256SUMS sentence:** correct.

**Order package**
- **Hashes:** `sha256sum -c SHA256SUMS` passes all 21. The three upload hashes are the same in the form, `ROUNDS.md` and `ORDER-CHECKS.md`, and match my own recomputation. The board hash `bd74dd59…` and the `stock.csv` hash `2dae082e…` also recompute correctly. The zip's 16 files are byte-identical to `gerbers/`.
- **The form itself:** regenerated in a scratch copy, it is identical to the committed one apart from the timestamp.
- **Board figures:**
  - 354 vias (350 at 0.3 mm, 4 at 0.4 mm), matching the drill file.
  - All vias are tented on both sides in the board file.
  - Smallest track 0.2 mm, 4 layers, 1.6 mm.
  - The outline is 166 x 100 mm by the Edge.Cuts endpoints. The NPTH drill file is empty.
- **BOM, placement file and stock:**
  - BOM: 85 rows, 78 part numbers, 190 designators; 13 rows share 6 part numbers.
  - Placement file: 190 rows, all Top; its designators match the BOM's exactly.
  - `stock.csv` matches the BOM line for line.
  - The stock table, the L1 flag, the three thinnest lines, the read window and the three new parts all check.
  - The Pico 2 is Standard-only with X-ray.
- **Remark:** identical in both places (string compare).
- **Unfitted parts:** exactly the nine listed are marked not fitted; none is in the BOM or placement file, and none of their pads has paste. The seven surface-mount ones have 23 pads, as ROUNDS says.
- **Edge rails and the rail-removal notes**, recomputed separately:
  - J2 overhangs by 7.26 / 7.735 mm, J1, J3 and J4 by 0.05 / 0.525 mm, and A1 on the right by 0.05 / 0.525 mm. Nothing overhangs the top or left edge.
  - R66 is 0.985 mm and C8 1.375 mm from the right edge, and the BUCK_FB via is 0.95 mm from it. C8 pad 2 and R1 pad 2 are both on BUCK_FB.
  - There is no fiducial footprint and no JLC mark text. The job file's inner copper is 1 oz, as ROUNDS says.
- **Six rows of the checks table:**
  - DRC: 0/0/0 and 22 warnings, from the raw `drc.json` and my own `kicad-cli` rerun, with the same counts by type.
  - Silk texts under 1.0 mm: 29, from `summary.json` and my own pcbnew count.
  - Via holes in a pad / near a pad: 0 / 0 (see K-L2 for the label).
  - Sharp corners 72 and track-angle hits 164, from `summary.json` and `TABLE.md` only.
  - Test points 24 of 24.
  - Mounting pads: 0 (track 0.596 mm).

### Not done
- Which zip JLCDFM saw, and any JLCDFM result.
- A live run of `stock_read.py` (I read its code only).
- The rotations of D3, C5, C1, D5, D6 and D9 against JLCPCB's library.
- An independent count of the "284 vias within 0.35 mm of a pad opening".
- A second source for the sharp-corner counts.
- The isolation, simulation, thermal, crosstalk and ringing rows.
- Whether the BOM and placement file really stay the same on re-export.
- The bring-up text.

## Helper L's report: the bring-up text

I found no must-fix and one should-fix: the voltage stops in step 3 may not be reachable the way it now ramps them. Pass 6's other two changes, the meter rule and the 4.6 V line in step 5, hold up, with small wording gaps. I read files and ran pcbnew queries only; scratch scripts are in `/tmp/pass7/l/`, and nothing under `/tmp/study` was edited. I stopped at about 16:47 UTC.

### Must-fix

None.

### Should-fix

**L-S1. Step 3's ramp of TP2 relies on PS2 running at 1.4 to 2.6 V in, which nobody specifies. The step's lower stops may be unreachable.**

- **Where:** step 3, "ramp TP2 slowly from 5 V to 0 and back, with step 1's stops at +5V_L".
- **What goes wrong:**
  - **The low stops need PS2 at 1.4 to 2.6 V in.** In step 3 +5V_L comes from TP2 through PS2 (roughly 2.4 to 2.7 times its input), then U22 (about 1.7 to 2 V of dropout). The 1.7 to 2.6 V stops need TP2 at about 1.4 to 1.9 V, far below PS2's 4.5 V minimum.
  - **PS2 may simply stop.** If it stops oscillating, or hiccups, somewhere above that, +5V_L jumps from about 5 V to 0. The armed board then never sits in the 2.2 to 2.7 V window where U20 alone can turn the gate on.
  - **Where it does run, the stops are hard to hold.** +5V_L moves about 2.5 times as fast as TP2, so the 2.4, 2.5 and 2.6 V stops need TP2 set to about 40 mV, and PS2's ratio drifts with load.
  - **There is no fallback.** The text only says +5V_L "may not settle exactly where you want it". The step can then pass without ever reaching the case it exists for.
  - I rate it from the circuit and the spec, not from a PS2 data sheet. I didn't confirm whether the module has an input undervoltage lockout.
- **How I know:**
  1. **design.py:** PS2 is the only source on +12V_L besides TP40, and U22 is the only source on +5V_L. No other route can set +5V_L in step 3.
  2. **The board's pad nets:** they show the same. +12V_L is PS2 pin 4, TP40, U22 pin 3, U26 pin 7, U27 pin 1 and capacitors. +5V_L has no pad on any logic-side net.
  3. **The arithmetic:** step 1's own note that U27 is in undervoltage lockout at the lowest stops puts +12V_L under about 4.2 V there, which means TP2 at about 1.6 V or less.
- **Smallest fix:**
  - **Ramp TP40 instead.** In step 3, keep USB in and the 24 V off, leave TP2 unfed, and ramp +12V_L at TP40 exactly as in step 1: same Schottky diode, same supply, same stops.
  - **Why this is safe:** step 1 already back-feeds PS2's output with its input dead.
  - **What changes:** this removes PS2's unspecified range, the back-feed of the buck's input, and the steep gain.
  - **What stays:** ARM needs only the Pico, so it stays up exactly as now. Keep "then step 2 armed" as written.

### Later

- **L-L1. Step 5's "after the warm run" has no referent on most boards.**
  - The warm run is done on the first board only, and in step 1, where the board isn't "running" (bench feed on TP40, no 24 V, no USB).
  - The warm run heats U20 and U21, not U22, and U22's own temperature is what sets its drift.
  - The step also doesn't say which state to measure in. Armed, with NARM low, draws about 5 mA more than unarmed.
  - Fix: "board on its 24 V, firmware running, so armed; cold, then after 30 minutes or more running". Measuring with the gate on as well would be better, if the bench can set the permit.
- **L-L2. Step 5 has no upper limit.** Lite-On's range ends at 5.5 V. Add "and at most 5.4 V". A reading above that means a faulty U22, which matters because 7 V is the optocouplers' absolute maximum.
- **L-L3. Step 3 doesn't say to switch off the TP40 supply left on from step 2.** If it stays on, +12V_L holds about 11.5 V through the diode and +5V_L won't follow TP2. This goes away with L-S1's fix.
- **L-L4. "Arm" in step 3 can mislead.**
  - The firmware (PR 556) refuses its own ARM while LASER_PG is low. It would also have nothing to accept ARM from with the 24 V off, J4 and J2 unplugged, or only a plain USB supply.
  - The hardware ARM line is high whenever the firmware runs, which is what the step needs.
  - Fix: "with the firmware running (ARM at TP15 is high whenever it runs, even in a fault)".
- **L-L5. The meter wording could let it onto R32 in an armed run.** "R32 in steps 1 and 2" could be read to cover the "step 2 armed" run inside step 3, where U21 is lit. Add "not in step 2 armed".

### Checked and found right

- **Nothing else holds +5V up when TP2 is turned down.**
  - The +5V net, from design.py and from the board's pads: C4, C5, C7, C12 (not fitted), C18, C33, D3 pin 2, J6 pin 9 (not fitted), L1, PS1, PS2, R1, R7, TP2 and U2 (not fitted).
  - None of these parts has a pin on +3V3 or on a Pico pin.
  - PS1 and PS2 are isolated converters. The only paths into +5V are D3's reverse leakage from VSYS (about 4.7 V on USB) and, through L1, U1's high-side body diode, which is reverse-biased while the +24V net's capacitors hold about 4.3 V.
  - The board's own load (PS1, PS2, R1 with R2, the LED) sinks far more than D3 leaks. I estimated, without a data sheet, that the leakage could lift +5V to a few tenths of a volt at the very bottom of the ramp, which is harmless. The Ethernet option (U2 and J6) could add a path only if it were fitted.
- **D3 is the right way round and VBUS is open.** D3 pad 1 is VSYS and pad 2 is +5V, so its cathode faces VSYS. The VSYS net is only A1 pin 39, C10 and D3. Pico pad 40 (VBUS) is unconnected, and so are its RUN, 3V3_EN and bottom test pads.
- **ARM stays high from USB.** Frames and heartbeat run in the firmware's idle, armed, list and fault states. machine.py's `frames()` and `hb()` say so, citing main.c. `review/system/2-sequences.md` line 68 agrees: "USB before 24 V … ARM is true with the laser and head sides of the board still dead." A fault caused by LASER_PG going low doesn't drop the hardware ARM line. ARM's own parts (U10, U11, U12) and U21's LED drive (R13) run on +3V3.
- **The meter rule (item 2) is sound.**
  - U20's LED is dark through all of steps 1 to 3 (no permit with J4 unplugged).
  - ARM is low in steps 1 and 2.
  - A dark output leaks at most 100 µA, or 0.1 V across 1 kΩ, so 0.2 V for the whole run is stricter than the scope rule and still has margin.
  - A meter's roughly 100 ms response is fine for 10 s holds. The fast events keep their own triggers on the drop channels.
- **Test points and nets match in design.py and on the board:**
  - TP2 is +5V, TP15 ARM, TP16 GATE_REQ, TP40 +12V_L, TP41 +5V_L, TP44 GATE_OUT and TP45 GND_L.
  - J1 pin 2 is GND.
  - R31 pad 2 and U20 pin 6 are NGATE; R32 pad 2 and U21 pin 6 are NARM; NGATE goes to U27 pin 4.
- **Step 5's test point and line (item 3).** TP41 is the same net as U20's and U21's pins 7 and 8. 4.6 V leaves 0.1 V over Lite-On's minimum. That covers U22's typical drift from bench to a hot box (about -0.65 mV/K for ST's part, about -40 mV) and its load steps of a few tens of mV.
- **Step 3's logic.** Armed with no request, only U20's dark output holds the gate off. ARM_L is pulled up through R33 once Q2 is off. U22's dissipation figures in step 2 are plausible.

### Not done

- No data sheet for PS2's behavior below 4.5 V or for an input undervoltage lockout, the B5819W's leakage at about 4.7 V reverse, the LM5164's enable thresholds, or the UCC27517's internal input pull values.
- I didn't model PS2 at low input, and I didn't simulate anything.
- I didn't read pass2.md to pass5.md in full; I relied on ROUNDS.md's summary table and pass6.md.
