# Adversarial pass 4 (15:44 to 16:00 UTC, Dec 25)

Two fresh helpers that had not built round 4 were asked to prove it wrong after pass 3's fixes, at the same time
and on separate ground: **E**, the order form and the final order files; **F**, the bring-up and circuit documents
(the bench gate in `../../ROUNDS.md`, the proposed board fix for B1, and the note on a divider at C79). Both read
commit `b33ca731` (board sha256 `bd74dd59…`, zip `8edd1ae9…`, unchanged since pass 2). Neither split itself into
more helpers. Ratings follow `../../ROUNDS.md`.

**Result: no must-fix. Three should-fix items, all in `../../ROUNDS.md`'s bring-up text and none on the board or
in the order files, and a set of later items.** Each helper returned its report as text; both are copied below as
they came, with headings moved down one level. E's scratch is in `/tmp/pass4/e/`; F kept only a downloaded TI data
sheet, which is not copied here.

## What was done about each finding

| Finding | Rated | What was done |
|---|---|---|
| F-S1. The bench gate's scope setup could not check its own pass rule: a single-shot trigger on `GATE_OUT` records about 10 µs, so `NGATE` and `NARM` are recorded only if the gate fires; roll mode does not trigger; fast events fell back to watching `GATE_OUT` alone; and 0.2 V between two channels near 5 V is at an ordinary scope's accuracy | should-fix | **Fixed in `../../ROUNDS.md`:** separate captures (roll mode with peak detect for ramps and holds; triggers on +5V_L through 4.5 V and runt or edge triggers on `NGATE` and `NARM` for fast events; a run of its own triggered on `GATE_OUT`); the drops across R31 and R32 measured directly (differential probe or a meter's min/max); the limit 0.5 V, still well inside the 1.3 to 2.8 mA it takes to pull `NGATE` below U27's low threshold |
| F-S2. Step 4 said both sides ramp together; with the Pico's USB in (the host link), the board stays armed while the laser side ramps in milliseconds, which is the machine's normal power-up order and was never tested armed | should-fix | **Fixed:** step 4 is run twice, USB unplugged and USB in, recording whether ARM stays high, captured as fast events |
| F-S3. The proposed supervisor would not close B1: a 4.38 V-class part leaves about 4.3 to 4.5 V uncovered, ignores dips under about 10 µs (the gate review's fast drop-outs made 13.5 and 128 µs gate pulses), and a plain-grade 78L05 may sit at 4.5 V, below the part's release point, so a board might never arm | should-fix | **Fixed in the documents:** the board fix for B1 is now "not yet designed", with the supervisor's limits and what a real fix needs (a tighter +5V_L regulator with a threshold near 4.6 V, or a comparator with a stated microsecond response, and the drop-out simulations rerun with the chosen part). The sweep of loose parts now says that a part that conducts holds the order for a board fix |
| E-L1. `ROUNDS.md`'s order settings still quoted the remark without the rail sentence, so ordering from the round log would bring back pass 3's C1 | later (fix before ordering) | **Fixed:** the settings quote the new remark and name `ORDER-FORM.md` as the copy to follow |
| E-L2. The right-hand rail stays on the delivered boards: snapping it flexes the board 1.38 mm from C8 (an 0603 in the buck's ripple-injection network), and it blocks the Pico's USB plug | later | **Added** to `ORDER-FORM.md` ("Not on the form") and `../../ROUNDS.md`: take the rails off before the first USB connection, clamped up to the break line, then look at C8, R66 and the Pico's edge pads; or have JLCPCB remove them |
| E-L3. Remark wording: say "left and right", note that J1, J3 and J4 sit on the edge and only J2 overhangs, and say "leave them as drawn" for U1's vias | later | **Done** (`order_form.py`) |
| E-L4. U1's paste windows over its thermal vias | later | Known (pass 3, C3); left |
| F, later: a stop at about 1.7 V going down; the rheostat's current rating and presetting it; R35 in the C79 divider numbers; the sweep's limits (static, one lot, 0 of 20 bounds the bad fraction only under about 14 %, hot point); TP2's return at J1 pin 2; wires soldered to the 1.5 mm test pads; U20 and U21 pin 6 as probe points; step 3's current limit; the supervisor's output valid from 1.1 V | later | **Folded into `../../ROUNDS.md`** (the 1.1 V point is moot now that the supervisor is not proposed as a fix) |

## Helper E's report: the order form and the final order files

I found no must-fix and no should-fix. The order files match the board, and the rail request ("two 100 mm sides only") is the right choice, the only one that works, and JLCPCB can carry it out. There are four later items. One of them should still be fixed before ordering, because it reopens pass 3's C1: the round log (ROUNDS.md) still quotes the old remark.

I wrote down my own findings at 15:55 UTC, before reading the earlier passes. All my work is in /tmp/pass4/e/. Nothing under /tmp/study was changed.

### Findings

**L1 (later; fix before ordering). The round log gives a different remark from the order form.**
- **Where:** `study-rev-a1/ROUNDS.md` line 86, in the "Order files" section, which ORDER-FORM.md links to.
- **What goes wrong:** that line lists the order settings with "edge rails added by JLCPCB (the form's default)". It quotes the remark without the rail sentence. Anyone who orders from the round log brings back pass 3's C1 problem: if JLCPCB puts its default rails on the 166 mm sides, the bottom rail sits under J2 and J1.
- **How I know:** I read both files and searched every .md, .py and .sh file for the remark. Only these two places carry it.
- **Smallest fix:** replace line 86's settings and remark with "see `round4/order/ORDER-FORM.md`", or quote the new remark there.

**L2 (later). Bench note for the right-hand rail, which stays on the delivered boards.**
- **Where:** the right 100 mm edge.
- **What goes wrong, two things:**
  - **Parts near the break line.** JLCPCB will most likely join this rail along the edge line (suspected: its public pages don't say whether it uses V-cut or tabs). These parts sit right beside that line:
    - R66 (0603): pad 0.99 mm from the edge, courtyard 0.71 mm.
    - C8 (0603 ceramic capacitor, BUCK_RR to BUCK_FB, the buck's ripple-injection network): pad 1.38 mm from the edge.
    - A1, the Pico's pads: 1.57 mm from the edge.

    Snapping the rail by flexing the board can crack C8. A cracked C8 upsets U1's regulation, which costs bench time but is not a laser hazard. C8 runs parallel to the edge, which is the better orientation.
  - **USB is blocked while the rail is on.** The Pico's receptacle is flush with the edge (polygon x 160.35 to 166.05). Its opening is about 2.4 mm above the board. A micro-USB overmold is usually 6 to 8 mm tall, so it reaches 0.5 to 1.5 mm below the board surface and hits the rail. This is calculated from typical plug dimensions, not measured.
- **How I know:** pcbnew pad bounding boxes, cross-checked by hand from pad centers and sizes. Example: C8 at 164.15 + 0.475 = 164.625, which is 1.375 mm from the 166 mm edge.
- **Smallest fix:** add a bench step: "Snap the right rail off before the first USB connection. Clamp the board, bend the rail away with pliers, then look at C8." Or ask JLCPCB to remove the rails (its help page offers this for a fee).

**L3 (later). Remark wording.**
- **What could be clearer:**
  - "The two 100 mm sides" reads correctly, but naming the position too would take a quick reader no effort: "Edge rails on the LEFT and RIGHT edges only (the two 100 mm sides); no rail on the top or bottom 166 mm edges."
  - J1, J3 and J4 are flush with the edge, not past it. Their fab outlines overshoot only by the 0.05 mm half line width, and their courtyards by 0.53 mm. Only J2 really overhangs. Pass 3's wording was more accurate: "J1 to J4 sit on the lower edge, and J2's shell projects about 7 mm past it."
  - "Intended (thermal vias)" doesn't say what JLCPCB asked last time. "Leave them open as drawn (no plugging or filling)" would answer it.

  The remark is about 230 characters. I couldn't check whether the form limits its length.
- **How I know:** I read it against my measured overhangs.
- **Smallest fix:** reword the f-string in `order_form.py`.

**L4 (later, already known).** The paste windows in U1's exposed pad sit directly over its four thermal vias, for example via (151.4, 36.15) and window center (151.4, 36.225). This is pass 3's C3; I only confirmed it.

### The rail request, attacked

- **Size and orientation.** With rails on the short sides the panel is 176 x 100 mm. That is inside JLCPCB's Standard PCBA panel range (70 to 250 mm) and its V-cut minimum (70 x 70 mm). The conveyor would carry the board along its 100 mm length with the 176 mm span across. That is unremarkable for the SMT, reflow and wave lines, and a 166 mm unsupported span at 1.6 mm thickness needs no center support.
- **Copper near the rail lines.** Zone fill stops 0.65 mm from every edge, and the closest track or via is 0.65 mm from the right edge. Both meet JLCPCB's 0.4 mm copper rule for V-cut. The left edge has nothing within 4.6 mm except the plated rings of MH1 and MH2 (1.8 mm).
- **The notch.** It is a 6 mm radius half-circle at x 77 to 89, cut 5.8 mm into the bottom edge. It doesn't touch rails on the left and right sides.
- **The alternatives are worse.**
  - Bottom edge: J1 to J4 sit on it.
  - Top edge: no overhang, but rails need two parallel edges, so a top rail means a bottom rail too.
  - All four sides: puts a rail under J2.
  - No rails: R64 and R8 sit 2.0 mm from the top edge and R66 1.0 mm from the right edge.
- **Not found:** no public JLCPCB rule ties rails to the long sides. PCBWay and others say "usually the longer sides". The worst likely outcome is an engineering question, and the remark already answers it.

### Checked and could not break

- `sha256sum -c SHA256SUMS` gives 21 OK. The zip matches `gerbers/` file for file. The board's and stock.csv's hashes match the form.
- BOM: 85 rows, 78 part numbers, and 13 rows sharing 6 numbers. Its 190 designators are the 190 placement rows exactly, all on Top.
- None of the 9 unfitted parts is in the BOM or the placement file, and none has paste. The 4 mounting holes and 30 test points are left out of both on purpose, with no paste.
- Vias: 354 (350 of 0.3/0.6 mm, 4 of 0.4/0.8 mm on +24V). The drill file agrees (T1 350, T2 4). The smallest track is 0.2 mm.
- Vias in pads: my own shapely test of every via hole against every surface-mount pad's copper (fitted, unfitted and test points) finds exactly U1's 4, and none within 0.2 mm of a pad.
- Overhangs: J2 7.26 / 7.74 mm, J1, J3 and J4 0.05 / 0.53 mm, A1 0.05 / 0.53 mm on the right, nothing past the top.
- The board outline is closed, 166 x 100 mm, 4 layers, 1.6 mm thick.
- Stock table, the flagged line, the thinnest lines and the read window all match stock.csv. The Pico's line says "Standard Only, X-ray".
- The placement offsets of J1 to J4 and JP2 are exactly half a pin row, as they should be (J2: 16.62 = 6 × 2.77).

### Could not check

- Whether the order form fixes the rail sides itself, and whether the remark field has a length limit (that needs a sign-in).
- Whether JLCPCB joins its added rails by V-cut or by tabs.
- JLCDFM on the current zip.
- Whether J2's flange reaches below the board's top surface.
- The landing of U22 (0.72 mm offset) and A1 (0.31 mm offset). I left these to the order gate's check against JLCPCB's own footprints.

Sources: [JLCPCB edge rails/fiducials](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order), [process edges](https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes), [PCBA capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), [PCB capabilities (V-cut)](https://jlcpcb.com/capabilities/pcb-capabilities), [PCBWay rails guidance](https://pcbway.com/helpcenter/design_instruction/PCB_Panelization__Breakaway_Rails__Fiducial_Marks__Tooling_Holes.html).

## Helper F's report: the bring-up and circuit documents

I found no must-fix items in the round 4 bench gate and the related notes. There are three should-fix items: the scope setup cannot check the gate's own pass rule, step 4 gets the machine's power-up wrong, and the proposed supervisor does not close B1. I edited nothing under /tmp/study and wrote no files in the repo; my only file is a TI data sheet in `/tmp/pass4/f/ds/`. I did not run ngspice in the time I had.

### Should-fix

**S1. The scope setup cannot check the gate's own pass rule.** (Places: the "Watch" and "Pass" bullets, step 2's shorts, step 4.)
- **What goes wrong:**
  - A single-shot trigger on `GATE_OUT` at a time base that shows 1 µs records about 10 µs. `NGATE`, `NARM` and +5V_L are only recorded when `GATE_OUT` triggers. Roll mode, which could show a 10 s ramp, does not trigger at all.
  - So in a passing run there is no record that each output stayed within 0.2 V. For the fast events (shorts, 24 V cycles) the gate drops back to watching `GATE_OUT` only, which is pass 3's S1 again: one optocoupler conducting alone goes unseen.
  - The 0.2 V limit is measured between two channels near 5 V. That is about the DC accuracy of an ordinary scope (a few percent of full scale, roughly ±0.2 V per channel at 1 V/div). A good board can fail, and a failed board here "does not drive a laser".
- **How I know:** calculated. A 10 µs window against a 20 s ramp is a factor of 2×10⁶. Even 24 Mpts at 10 MS/s holds only 2.4 s. Second check: the trigger modes as they behave, set against S1's own argument in pass3.md.
- **Fix:**
  - Use separate captures. Record slow ramps and holds in roll mode with peak detect.
  - Measure the drop across R31 and R32 directly: pad 1 minus pad 2, or a DMM with min/max across each resistor.
  - For fast events, trigger on +5V_L crossing 4.5 V at 1 to 2 ms/div, or on a runt trigger on `NGATE` or `NARM`. Keep the 1 V trigger on `GATE_OUT` in its own run.
  - A 0.5 V limit is enough. It takes 1.3 to 2.8 mA through 1 kΩ to pull `NGATE` below U27's 1.0 to 1.2 V low threshold.

**S2. Step 4 says "both sides then ramp together"; in the machine they do not, and the armed fast laser-side ramp is never tested.**
- **What goes wrong:**
  - D3's anode is on +5V and its cathode on VSYS (design.py line 152). The Pico's micro-USB is the link to the Pi 5 (spec.md line 44).
  - The system review says: with USB connected first, ARM is true while the laser side is still dead, and if the cabinet 24 V is lost with USB in, the Pico lives on USB (`review/system/2-sequences.md` lines 68 and 174).
  - So the normal power-up order and every 24 V cycle ramp the laser side in milliseconds while the board is armed. That is the gate review's "laser-side supply event while armed", which it asked to be run armed on every board because the result depends on each U27.
  - Step 3 covers the armed case only slowly (the TP2 ramp) and in step 2's shorts. Step 4, if run with USB unplugged as its wording implies, is never armed while the laser side ramps.
- **How I know:** from the netlist (D3), and independently from the system review's sequence table.
- **Fix:** run step 4 twice, once with USB unplugged and once with USB in (the host, or a plain 5 V USB supply), with ARM high at TP15 throughout. Capture as in S1. Correct the sentence.

**S3. The supervisor proposal does not close B1 as claimed.** (Place: "A +5V_L supply detector on `ARM_L`", and "If any run fails".)
- **What goes wrong:**
  - **(a) Part of the gap is left open.** On a 4.38 V-class part (TI TLV803M) the threshold is 4.28 to 4.48 V, with 60 mV hysteresis. A low part pulls ARM_L low only below 4.28 V and lets go at about 4.34 V. That leaves about 4.3 to 4.5 V of Lite-On's unspecified 3.6 to 4.5 V band uncovered.
  - **(b) The 4.75 V minimum is the wrong grade.** It is ST's L78L05AC/AB figure. U22 is UMW's plain "78L05" (C347258). ST's plain L78L05C is 4.6 V minimum at 25 °C and 4.5 V over line, load and temperature. That is below the TLV803M's highest release point (about 4.54 V), so such a board would never arm. No single threshold covers up to 4.5 V and also clears a 4.5 V regulator.
  - **(c) It is too slow for fast dropouts.** The TLV803 is built to ignore supply dips shorter than about 10 µs (tw = 10 µs), and its output is valid only from 1.1 V. The gate review's fast dropouts made gate pulses of 13.5 µs and 128 µs. The review itself made the idea conditional: "if it responds faster than the rail falls".
- **How I know:** the TLV803 data sheet, the ST L78L data sheet (tables 4 and 13), and review/gate/README.md around line 291.
- **Fix:**
  - Call the supervisor a partial fix in the documents.
  - For a real fix, tighten +5V_L (a ±1 to 2 % LDO in place of U22) with a threshold around 4.6 V, or use a comparator with a stated microsecond response.
  - Simulate the dropout set with the chosen part before adding the footprint, and check UMW's grade.

### Later

- **Step 1's 2.0 V stop.** "At 2.0 V … `GATE_OUT` can only come on higher" is wrong on the way down. U27's inputs have about 1 V of hysteresis, so an IN+ that is already high stays high down to 1.0 to 1.2 V. U27 keeps running down to VOFF, as low as 3.45 V, which is +5V_L of about 1.5 V. Add a stop at about 1.6 to 1.8 V going down.
- **The rheostat in step 2.**
  - "1 W or more" is the wrong spec: what matters is a current rating of at least 0.2 A, since a 1 W, 100 Ω pot is good for only 100 mA.
  - The 30 and 18 Ω values ignore the board's own 20 to 40 mA on +5V_L (each 6N137 alone draws up to 10 mA).
  - Setting the rheostat by watching TP41 keeps U22 at 1.2 to 2 W for many seconds. Preset it with an ohmmeter or use an electronic load.
- **The C79 sentence.** The 4.96 V and 37 mW figures are 12.4 V into 1.5 k + 1.0 k, leaving out R35 (10 k across C79's position) and the laser's load. With R35 it is 4.68 V and 40 mW from a 566 Ω source (4.53 V at 12.0 V), and a 1 mA load takes it to about 4.1 V. "At 5 mA" reads as a load current.
- **The loose-part sweep.**
  - It is static only, while the dropouts and 24 V cycles are fast.
  - It samples one lot. Zero failures in 20 parts only shows the bad fraction is under about 14 % (95 %), so it cannot replace the per-board gate; the text should say so.
  - Add supply steps with edges from 10 µs to 10 ms.
  - 70 °C may be below U20's hot case: it sits 5 mm from PS2, whose case reaches about 90 °C in the hottest thermal case.
- **Practical gaps.**
  - TP2 has no named return; TP3 is 134 mm away, and J1 pin 2 is easier.
  - The test points are 1.5 mm surface pads, so a "clip lead" has to go between soldered wires.
  - U20 and U21 pin 6 are sturdier places for `NGATE` and `NARM` than the end of an 0603.
  - Step 3's supply needs a current limit stated.
  - The supervisor's output is valid from 1.1 V, not 1.0 V.

### Checked and could not break

- Every named point exists with the stated net: TP2, TP15, TP16, TP40, TP41, TP44, TP45. R31 pad 2 is `NGATE` and R32 pad 2 is `NARM`, each 3.5 mm from its optocoupler's pin 6 (checked with pcbnew).
- **Back-feeding the buck in step 3:** the +24V net carries only C1 to C3, D2, R4, R5 and U1, and D1 blocks the path to J1. EN = 4.3 × 13.7/113.7 = 0.52 V. The "about 12.4 V" start matches a 1.5 V enable threshold.
- **Back-feeding TP40:** only PS2's rectifiers and U22, U26 and U27 sit on +12V_L. At up to about 16 V nothing is overstressed (U27 is recommended to 18 V; C34, C46 and C49 are 25 V parts).
- **Step 2:** U22 dissipates 1.2 to 2.3 W and has thermal shutdown. The 10 Ω resistor sees about 0.2 W.
- **The 100 Ω + 68 Ω alternative:** 74 mA, 0.55 W in R34, 0.37 W in the 68 Ω, and more than PS2's 83 mA. All correct.
- **Arming in step 3** works without a host: hardware ARM is just "frames running AND heartbeat running" (U11), and the firmware starts both at boot.
- **The 0.2 V rule** is conservative compared with what actually turns the gate on.
- **The supervisor** needs no barrier change; its nets and neighbors are all laser-side.

### Could not check

- The B0512S-1WR3's behavior when fed from its output and when unloaded (data sheet not fetched).
- UMW's 78L05 grade and its current limit.
- The LM5164's enable thresholds in its own data sheet (I inferred them from the 12.4 V figure).
- Whether the firmware stops frames or the heartbeat when `LASER_PG` falls.
- How the real optocouplers behave.
