# Adversarial pass 3 (15:15 to 15:35 UTC, Dec 25)

Two fresh helpers that had not built round 4 were asked to prove it wrong, at the same time and on separate ground:
**C**, the board and the order files, starting with what changed after pass 2; **D**, the circuit, and whether the
bench gate written for pass 2's B1 is right. C reviewed commit `0f7f78c2` (board sha256 `bd74dd59…`); its worktree
moved to `4c6a7e8a` while it worked, and it checked that the board and every order file were the same at both.
D reviewed `7674caba`, which added the bench gate to `../../ROUNDS.md`. Neither split itself into more helpers.
Ratings follow `../../ROUNDS.md`. Everything is simulated, calculated, read from a data sheet or measured on the
board files, as each line says; nothing was measured on a board.

**Result: no must-fix. Three should-fix items, all in the documents and none on the board, and seven rated later.**
Each helper returned its report as text; both are copied below as they came, with headings moved down one level.
Their scripts are in `pass3/c/` and `pass3/d/`; their paths point at the helpers' scratch copies in `/tmp`.

## What was done about each finding

| Finding | Rated | What was done |
|---|---|---|
| C1. The order form's edge-rail row took J2's overhang from JLCPCB's 3D model, which covers about a fifth of the connector: J2 stands 4.62 mm past the bottom edge by JLCPCB's own body outline and 7.26 mm by its fab outline, not "within 0.73 mm". J1 is 1.16 mm past, not 0.63 mm. The rail side was left to "if JLCPCB asks" | should-fix (conditional) | **Fixed.** `order_form.py` computes the row from each fitted part's fab and courtyard outlines, and the PCB remark now ends "Edge rails: on the two 100 mm sides only, please; J1, J2, J3 and J4 stand past the lower 166 mm edge (J2's D-sub shell by about 7 mm)." `ORDER-FORM.md` regenerated; the zip, BOM and placement file are unchanged |
| D-S1. The bench gate watched only `GATE_OUT`, so one optocoupler conducting while dark goes unseen; its stop at +5V_L of about 2 V was below the window where the gate can come on; a 10 Ω short crosses the gaps in tens of microseconds; no 24 V power cycling, no warm run, nothing after rework | should-fix | **Fixed in `../../ROUNDS.md`.** The gate now watches `NGATE` (R31 pad 2) and `NARM` (R32 pad 2) as well (pass: each within 0.2 V of +5V_L while its LED is dark); stops at 2.0, 2.4, 2.5, 2.6 and 4.0 V; rheostat holds at about 4.0 and 2.5 V as well as the shorts; 20 or more 24 V cycles and a slow 24 V ramp; a warm run on the first board; again after rework of U20, U21, U22, U27 or Q2. D's "better" fix, a sweep of 10 to 20 loose 6N137S-TA1-L at 25 and 70 °C before ordering, is written there as the way to settle B1 on the part |
| D-S2. "C79's footprint can take a divider resistor" (ROUNDS.md) ignored R34's 100 Ω: 68 Ω at C79 for 5 V puts 74 mA through two 0603 parts (0.55 W in R34) and overloads PS2 | should-fix | **Fixed in `../../ROUNDS.md`:** a divider at C79 only with R34 raised to match, both sized against the laser input's measured impedance (for example 1.5 kΩ and 1.0 kΩ: 4.96 V, 5 mA, 37 mW) |
| C2. The form's JLCDFM note was stale | later | **Fixed:** it gives the 15:05 UTC run and the red results to expect |
| D-L2. Safety notes for the gate: leads soldered to the test points, a 0.5 W resistor for the short, a Schottky diode in the +12V_L feed, ramp (don't switch) the +5V feed, step 3 may never disarm | later | **Folded into the gate** in `../../ROUNDS.md` |
| C3. U1's four thermal vias sit inside its exposed pad's paste windows: wicking or voids | later | Left: U1's dissipation is modest; the vias are intended and the remark says so. In "Still open" |
| C4. The Gerber job file says 1 oz inner copper where the form says 0.5 oz; the form gives no quantity and no choice for JLCPCB's order-number mark | later | Left: JLCPCB goes by the form; quantity and mark are the orderer's. In "Still open" |
| D-L1. If U22 fails shorted, or a probe slips between its pins 1 and 3, +5V_L goes to 12 V, past both optocouplers' 7 V maximum: a common route to both outputs conducting, not in the fault list. Since rev A | later (suspected) | Left: a clamp is a new part. Open finding No. 19 in `../../ROUNDS.md` |
| D, question 2: B1 is rated right (should-fix); "no board change plus a bench gate" is defensible once S1 is fixed. The smallest board change is an open-drain 4.38 V class supervisor on +5V_L pulling `ARM_L` low, with no barrier change; the cheapest step is an unfitted footprint | — | Recorded in `../../ROUNDS.md` ("Still open"). Not built in round 4: it reroutes a gate net that no review has seen, while round 5's two reviews read this board |
| D, question 3: B2 indeterminate (and worse than it reads: VE's clamp may hold the part inside the 3.6 to 4.5 V gap), B3 latent, B4 later | agreed | The bench gate's look now includes every pin of U20 and U21 down on its pad |

## Helper C's report: the board and the order files

I found no must-fix. There is one should-fix: the edge-rail row on the order form gets J2's overhang wrong, and it names the rail sides only "if asked". There are three items for later.

The worktree moved from `0f7f78c2` to `4c6a7e8a` while I was working. That commit adds only `layout/silk_picture.py`, `out/silkscreen_top.png` and text in `ROUNDS.md`. I diffed it: the board and every order file are the same as at `0f7f78c2`. I wrote my own findings before reading pass1.md and pass2.md. My scripts are in `/tmp/pass3/c/`, and I wrote nothing under `/tmp/study`.

### Findings

#### C1. Should-fix (conditional): the edge-rail row gets J2 and J1 wrong, and leaves the side to "if asked"

- **Where:** `order/ORDER-FORM.md`, row "Edge rails / fiducials", written by `order_form.py`.
- **What's wrong:**
  - The form says J2 comes "within 0.08 to 0.73 mm" of the bottom edge. The 0.73 mm comes from JLC's 3D-model outline for C77838, which covers only x 31.7 to 42.0 mm of a connector 53 mm wide.
  - J2 actually stands well past the edge:
    - JLC's own body outline (layer 99), placed at the CPL row, reaches y 104.62: 4.62 mm past.
    - KiCad's F.Fab outline is 7.26 mm past, and the courtyard 7.73 mm.
  - J1 is 1.16 mm past by JLC's body, not 0.63 mm. The 0.63 mm comes from the 3D model that `ROUNDS.md` line 88 says is of another part.
  - The gate's own `board_edge` check already lists "bodies past the edge: J1, J2", so `ORDER-CHECKS.md` and `ORDER-FORM.md` disagree.
  - "No part is closer than 1.06 mm to a 100 mm side (R66)" is also false. A1's micro-USB receptacle (an F.Fab polygon, x 160.35 to 166.05) ends 0.05 mm past the right edge; JLC's Pico body leaves the receptacle out. This one is harmless: the receptacle sits on the module, about 1 mm above any rail.
- **Why it matters:** the order form chooses "Added by JLCPCB". JLCPCB's public help says only that rails go on "two sides" by default. If they go on the 166 mm sides, the bottom rail sits under J2's flange and shell and under J1. J2 then can't be seated with the rail attached. That means either an engineering question (about a day's pause) or a D-sub soldered off its seat. JLCDFM already flags "connectors at the board edge" (ROUNDS.md line 88). Pass 2 suggested putting the side in the remark (finding A4); the fix that went in only says to answer if asked.
- **How I know:** measured three ways, and they agree:
  1. JLC's layer-99 bodies placed at the CPL rows with my own transform.
  2. KiCad's F.Fab and F.CrtYd bounding boxes, read through pcbnew.
  3. The gate's own `board_edge` result.
- **Smallest fix:**
  - Put the side in the PCBA remark: "Process rails on the two 100 mm sides only; J1 to J4 sit on the lower 166 mm edge, and J2's shell projects about 7 mm past it."
  - Correct the J1, J2 and R66 sentences in `order_form.py`.
- **Rating:** I call this should-fix only because the fix is one sentence and the downside is an assembler pause or a reworked D-sub. If you trust JLCPCB to pick the short sides on its own, it is later.

#### C2. Later: the form's JLCDFM note is stale

- **Where:** `ORDER-FORM.md`, "Not on the form", written 14:57 UTC.
- **What's wrong:** it says JLCDFM was run on round 2 with "four results, all under U1".
- **What actually happened:** ROUNDS.md line 88 records a JLCDFM run at 15:05 on round 4's previous zip (`b23593fd…`). Besides U1, it gave red results for the connectors at the edge, the Pico's edge pads, and J1's lead length (judged a false alarm).
- **Why it still applies:** the current zip differs from that one only in F.Paste (verified below).
- **Fix:** regenerate the form with the 15:05 result, and list the red results to expect so nobody is surprised on order day.

#### C3. Later: U1's thermal vias sit inside the EP paste windows

- **Where:** U1 pad 9. The four windows are 0.97 × 1.25 mm, centered at (±0.6, ±0.775) mm from U1's center. The four 0.4 mm vias are at (±0.6, ±0.85) mm, so each hole lies entirely inside a window.
- **What goes wrong (calculated):**
  - One window printed with a 0.12 mm stencil (the gate's value) leaves about 0.07 mm³ of solder.
  - One plated barrel holds about 0.15 mm³.
  - So solder wicks into the vias, or the tent on the bottom traps gas, leaving voids under the EP.
- **Impact:** small. U1's dissipation here is modest, and pin 1 is its electrical ground. The gate knows about it (`via_under_paste.json`: U1 has 4 holes under paste) and treats it as intended.
- **Fix if wanted:** move the windows off the via holes, or use 0.3 mm vias.

#### C4. Later: two small gaps in the job file and the form

- `scan-controller-job.gbrjob` gives 0.035 mm inner copper (1 oz) and 0.48 mm dielectrics, while the form says 0.5 oz inner and JLC04161H-7628. JLCPCB goes by the form, so this matters only to someone reading the job file.
- The form gives no PCB or PCBA quantity and no "Mark on PCB" choice. JLCPCB places its order number on the silkscreen somewhere unless told where.

### What I checked and could not break

- **Hashes:**
  - All 21 lines of `SHA256SUMS` pass.
  - The zip equals `gerbers/` byte for byte.
  - The form's hashes for the zip, BOM, CPL, board (`bd74dd59…`) and `stock.csv` all match.
- **The paste change (A1), checked against the Gerber, not the scripts:**
  - I parsed every F.Paste flash and tested it against the board's pads with pcbnew's HitTest: 587 flashes, none without a pad under it.
  - No DNP pad has paste.
  - Every fitted top-side SMD pad has paste except A1's TP2 and TP3 (the override).
  - U1's EP, the U22 and U30 tabs, L1 and the diodes have paste.
  - Compared with the pre-fix export (`0f7f78c2^`), as geometry with aperture numbers resolved:
    - F.Paste lost exactly 23 flashes, all on C12, C13, C51, C79, D24, U2 and U37, and gained none.
    - F.Cu, In1, B.Cu, F.Mask and F.Silkscreen are geometrically identical; their text differs only by aperture renumbering.
    - The BOM and CPL are byte-identical.
- **Zip against the board:**
  - I made a fresh kicad-cli plot of the board (`bd74dd59…`) with export.py's layer list.
  - All 11 Gerber layers are geometrically identical to the zip, and the PTH drill file is identical.
  - The NPTH file is empty, and the board has no NPTH holes.
  - Every drill tool maps one to one onto board pads and vias.
- **Unfitted parts:**
  - The same nine parts are marked not fitted in the schematic, on the board and in `design.py`, and all nine are absent from the BOM and CPL.
  - Fitted parts, BOM designators and CPL rows are the same 190.
- **design.py against the board:** 227 parts, with value, footprint, LCSC number, maker part number, DNP flag and every pin's net identical.
- **Placement:**
  - With my own transform, JLC's pads at each CPL row land on the KiCad pad of the same number within 0.4 mm.
  - The exceptions are expected: D5, D6 and D9 number their pads differently; C1 is off by 0.5 mm; J2 has mounting lugs; and the U22 and U30 tabs and SW2 are numbered differently.
  - I checked U22 and SW2 by hand: U22's tab pad covers JLC's pad 2, and SW2's pads coincide with JLC's.
  - PS1 and PS2 pin 1 is −Vin on GND. U1, U24 and U27 pin names match their nets.
  - The red and yellow LEDs put the cathode at −x, the same side as KiCad's pad 1, so the form's "decline" advice is right.
- **The new LCSC check (A2):** I mutation-tested the real function.
  - U50 changed to C7666 fails.
  - R8 split out at 100 k fails.
  - Extra spaces in a good row pass.
  - A lowercase LCSC number fails, which is a harmless false fail.
  - Gap: it compares the BOM only with the board's LCSC field, not with design.py. I compared design.py with the board separately and found no differences.
- **Vias:**
  - 354 in all: 350 of 0.3 mm (0.6 mm pad) and 4 of 0.4 mm (0.8 mm pad), tented on both sides.
  - No mask opening at any via on either side.
  - Only U1's 4 vias touch an SMD pad, including unfitted and test-point pads, so the PCB remark is exact.
- **Part choices:**
  - The +24V parts are rated 100 V, and 25 V X5R parts sit only on rails of 12 V or less.
  - The 78L05 (SOT-89), AMS1117, REF3025, SMBJ58A and SS210 pinouts match their nets.
- **Form counts:** 85 rows, 78 part numbers, 13 rows sharing 6 numbers, and 190 placements, all on top. Layers, size, thickness, smallest hole and smallest track are right. The bottom-edge notch is intentional (review/placement).

### What I could not check

- Which sides JLCPCB's default rails go on.
- Whether J2's flange reaches below the board's top surface. There is no CONNFLY drawing on disk.
- JLCDFM on the current zip.
- C1's polarity in JLC's preview.
- SW2's internal contact pairs from XKB's drawing; I relied on KiCad's footprint numbering.
- Tape orientation of parts on the reel.

Sources:
- [JLCPCB: common PCBA after-sales issues and FAQ](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq)
- [JLCPCB: how to add edge rails and fiducials for PCB assembly orders](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order)

## Helper D's report: the circuit and the bench gate

I found no must-fix in round 4's circuit. The real problem is the bench gate: as written it cannot settle B1, and I rate that should-fix. I also rate ROUNDS.md's note that C79's footprint can take a divider resistor should-fix, because with R34 at 100 Ω that divider overloads R34 and PS2. Nothing under /tmp/study was touched. My scripts are in /tmp/pass3/d/ (`windows.py`, `step2.cir`, `step2cc.cir`, `tps.py`).

### Findings

#### S1. Should-fix: the bench gate, as written, cannot settle B1
Place: ROUNDS.md, "Before a laser is connected to a round 4 board".

**(a) It only watches `GATE_OUT`, so one optocoupler that conducts while dark goes unseen.** U27 turns on only when IN+ is high and IN− is low, so the gate needs both channels. Two cases pass every step:
- Unarmed (steps 1 and 2): if U21 alone conducts dark, NARM goes low, Q2 turns off and ARM_L goes high. U20 still holds IN− high, so no gate appears.
- Unarmed: U20 alone conducting dark never shows. It shows only in step 3, and only if step 3 reaches the gap while armed (see the safety notes below).

B1 is a question about each part's dark output, so measure the outputs themselves:
- NGATE at R31 pad 2 and NARM at R32 pad 2, both 0603 pads next to U20 and U21 (measured).
- Pass: with the LEDs dark, each stays within about 0.2 V of +5V_L over the whole ramp. Lite-On's I_OH of at most 100 µA into 1 kΩ is a 0.1 V drop.
- This also catches B2's starved part.

How I know: by hand from the logic. Independently, pass 2's own model gives 0 of 2,520 gate runs with only U20 conducting, and gates with only U21 conducting only when U27's thresholds are mismatched.

**(b) The lower stall at "+5V_L about 2 V" is outside the window where a failure can show.** UCC27517 data sheet (SLUSAY4D):

| Parameter | Value |
|---|---|
| V_ON | 3.70 to 4.65 V over temperature |
| V_OFF | 3.45 to 4.35 V |
| V_IN_H | 2.2 V typical, 2.4 V max, no minimum |
| V_IN_L | 1.0 V min, no maximum |

At +5V_L = 2.0 V:
- IN+ is 0.958 × 2.0 = 1.92 V, below the typical V_IN_H.
- VDD is 2.0 V plus the 78L05's 1.0 to 2.0 V headroom, so 3.0 to 4.0 V. That is mostly inside UVLO.

My own quasi-static model (`windows.py`, 27 corners of headroom, UVLO and threshold), with both outputs conducting below 2.7 V:
- A stall at 2.0 V lands in a gate window in 9 of 27 corners; a stall at 2.5 V in 18 of 27.
- With typical parts the window is 2.50 to 2.70 V going up and 2.20 to 2.70 V going down.
- The stall at about 4 V is inside the 3.6 to 4.5 V window in 27 of 27 corners, so that one is fine.

Fix: stall at 2.4, 2.5 and 2.6 V (10 s each), both ways.

**(c) Other gaps.**
- **No normal power cycling.** Nothing cycles the 24 V input with firmware running, which is the commonest event: both sides ramping together at millisecond rates. The simulations cover 0.2 to 20 ms ramps; the gate has only 10 s ramps and short transits. Add 20 or more 24 V on/off cycles plus a slow 24 V ramp through the buck's start (about 12.4 V from R4 and R5).
- **Step 2's 10 Ω short holds +5V_L below the window.** Simulated (`step2.cir`, 140 mA limit, 11.5 µF):
  - it holds +5V_L at 1.35 V for the whole second;
  - it crosses 4.5 to 3.6 V in 37 µs and 2.7 to 2.3 V in 39 µs on the way down, and 35 µs and 84 µs on recovery;
  - so with +12V_L up it never holds inside a gap, which is pass 2's worst case.
  - Add 1 to 2 s holds at about 4.0 V and about 2.5 V, using a rheostat or a load in constant-resistance mode (roughly 30 Ω and 18 Ω), set by watching TP41. U22 will fold back or reach thermal shutdown, which is itself a case worth watching.
  - The constant-current ramp does cross each gap in 0.1 to 0.2 s at 20 mA/s, because the board's own load steadies it (`step2cc.cir`).
- **Room temperature only.** U20 sits about 5 mm from PS2 (measured), the model's hottest part (90.1 °C, −5.1 K margin). Repeat step 1 warm on the first board.
- **Rework.** Repeat the gate after any rework of U20, U21, U22, U27 or Q2.

Smallest fix: amend the text before the first board arrives. **Better:** sweep 10 to 20 loose 6N137S-TA1-L parts from the same LCSC lot now, at 25 °C and about 70 °C: V_CC from 0 to 5.5 V, LED dark, VE tied to V_CC, 1 kΩ pull-up to V_CC, watching V_OUT. B1 is a property of the part. This settles it before ordering, on many more parts than a board-by-board check sees (two optocouplers per board).

#### S2. Should-fix: the "C79 can take a divider resistor" note
Place: ROUNDS.md, the bench list ("if it is a 5 V input"). With R34 at 100 Ω, bringing 12.4 V down to 5.0 V needs 68 Ω at C79. Calculated two ways:
- **Resistors:** 74 mA flows, so R34 dissipates 0.55 W and the C79 part 0.37 W, against 0.1 W for each 0603.
- **PS2:** 74 mA on top of 40 to 66 mA already drawn, against the 83 mA a 1 W module gives at 12 V.

The result is that R34 burns or the laser side browns out. Both fail off, but either costs a bench day. Fix: say that R34 must also change. 1.5 kΩ at R34 with 1.0 kΩ at C79 gives 4.96 V at 5 mA and 37 mW.

#### L1. Later (suspected): overvoltage on +5V_L
If U22 fails shorted input to output, or a probe slips from U22 pin 1 to pin 3 (3.0 mm apart, measured), +5V_L rises to 12 to 13 V. That exceeds U20's and U21's 7 V absolute maximum on V_CC and on V_O. Both parts share that rail, so it is a common-cause route to "both outputs conducting", and the fault list (solder faults only) does not cover it. This has been there since rev A. The fix would be a clamp on +5V_L, which is a new part.

#### L2. Later: safety notes for the gate
- **Connections.** The test points are bare 1.5 mm pads, 7 to 43 mm apart (measured): TP41 to TP45 is 43 mm. Solder leads on them rather than holding probes, and short with a clip lead, not with tweezers at U22.
- **Leads.** Use a resistor of at least 0.5 W for the 10 Ω short. Feed TP40 through a Schottky diode so that PS2 never drives into a bench supply that is switched off.
- **Step 3 supply.** Ramp TP2 rather than switching it on. It back-feeds the LM5164's input through its high-side body diode to about 4.3 V. EN then sits at 0.52 V (R4 and R5), so the buck stays off (calculated); this is benign.
- **Step 3 may never disarm.** The Pico 2's buck-boost runs down to VSYS of about 1.8 V, and indefinitely with USB connected. "Until the board disarms" may not happen, and whether +5V_L can be held at 4 V depends on PS2 still running below its 4.5 V input range, which is unknown.

### Question 2: is B1 rated right?
Should-fix is the right level, not must-fix:
- The failure needs an unspecified behavior of the part.
- If it exists it is systematic, so the first board or the loose parts would show it.
- No laser is connected until it is settled.
- If it fails, the remedy is a respin, which is the should-fix definition.

"No board change plus a bench gate" is a defensible state to order in only once S1 is fixed. As written, the gate can pass a board that has only one working channel.

**Smallest board change, if wanted:** an open-drain voltage supervisor on +5V_L, pulling ARM_L low.
- **Threshold:** about 4.38 V class (4.27 to 4.49 V). That clears the 78L05's 4.75 V minimum; a 4.63 V part would trip on a low 78L05.
- **What it covers:**
  - the whole lower gap, and the upper gap down from about 4.4 V;
  - +5V_L being lost alone;
  - the armed-state race. Its output is guaranteed low down to V_CC of about 1.0 V, and below that IN+ (0.958 V) is already under V_IN_L's 1.0 V minimum.
- **Isolation:** it does not touch a barrier. All three nets (+5V_L, GND_L, ARM_L) are laser-side, near Q2, R33 and U27.
- **Its own risks:**
  - a missing part reverts to round 4's behavior;
  - an output-to-VDD bridge lets Q2 short +5V_L when unarmed (U22 limits it, and the gate stays off);
  - output stuck low means the board cannot arm (fail-safe, and visible at start of day);
  - the reset timeout of about 0.1 to 0.3 s delays arming;
  - a detection delay of about 20 to 40 µs is fine for falls with τ ≥ 0.05 ms.
- **Cheapest version:** an unfitted footprint now, so that a failed gate means rework rather than a respin. It does mean rerunning the board checks.

### Question 3: B2, B3, B4
- **B2:** I agree with indeterminate, and it is worse than it reads. With pin 8 open, the part is likely fed through VE's clamp at about 4.2 to 4.4 V. That is inside the 3.6 to 4.5 V gap, permanently, and without the bypass Lite-On says "must be connected". S1(a)'s direct measurement would expose it, and visual inspection catches a lifted gull-wing pin. Later is fine.
- **B3:** I agree with latent. The worst case is bounded by the dwell chain (U52, U54, U56, U57) to one unrequested gate of at most T_max (100 or 430 ms) while armed and permitted.
- **B4:** I agree with later. PS2 cannot supply 124 mA, so +12V_L sags toward U27's UVLO and the fault limits itself.

### Question 4: other checks I could not break
- **U27's data sheet against the decks.** The decks' 2.2/1.2 V and 4.2/3.9 V are the typical values. V_IN_H indeed has no minimum.
- **Q2's turn-on at power-up.** ARM_L's peak (+5V_L of about 1.5 to 1.75 V) comes while VDD is below V_ON's 3.70 V minimum in every corner except the extreme one, so UVLO covers it (calculated).
- **Step 1's back-feed.** Nothing reaches the logic side, and U23's side-2 defaults hold the DAC at zero. PS2's rectifier should block a back-fed output, but that is my expectation; I read no PS2 data sheet.
- **R8 and R9 at 4.7 kΩ.** Fine against E9 and the Pico's drive.
- **Pico 2 W pins.** No conflict on the header.
- **U57 and U13 at power-up.** Both are cleared through WD_CLR and PERMITS_OK.
- **The Lite-On truth table.** Enable is pulled up internally.

### What I could not check
- How the Lite-On part's output actually behaves when dark below 2.7 V or between 3.6 and 4.5 V. Only S1's measurements can answer that.
- PS2 below a 4.5 V input, and PS2 with its output back-fed.
- The UMW 78L05's current-limit and foldback curve; I assumed 140 mA.
- U20's and U21's own temperatures in the thermal model.
- Whether the firmware can hold "armed, no request" for step 3.
- The board and order files, which are the other reviewer's.
