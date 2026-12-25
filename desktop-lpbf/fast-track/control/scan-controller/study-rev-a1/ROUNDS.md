# Rounds

Each round: fix what the last one found, rerun every check, then have reviewers who did not make the fix look again. Stop when a full round finds no must-fix and no should-fix item. Nothing here is ordered.

A finding is a **must-fix** if the board could fail, hurt someone, damage the laser or scan head, or be refused by the assembler. It is a **should-fix** if it would cost a day or more on the bench or a respin. Everything else is **later**.

| Round | Changed | Found afterward |
|---|---|---|
| 1 | 291 vias moved off pads | terminal holes too small, paste on unused test pads |
| 2 | those two fixed | **5 V buck's output capacitors C4 and C5 are 136-139 mm from L1** (two reviewers, re-measured from the board files; also true of rev A). Must-fix. U50's part has no stock |
| 3 | second path to the laser gate | dropped: adds hidden faults no start-of-day test can find |
| 4 | from the placement review's `round2b_no1`: items 1 to 5 of issue 551 (below). Item 6, RESET as a fifth 24 V input, was built and not kept | adversarial pass 1: seven part references printed away from their parts (should-fix, fixed); with item 6, a held RESET button sets the latch again after a dip of the field 24 V (must-fix, so item 6 was dropped). Pass 2: no must-fix; one should-fix, also open on rev A and round 2: the power-up result assumes a dark gate optocoupler stays off at every supply, which Lite-On does not specify (a bench gate before a laser is connected; a board fix is left for a later round). Pass 3: no must-fix; three should-fix items, all in the documents (the order form's edge rails, the bench gate, a note on C79), fixed. Pass 4: running |
| 5 | nothing yet: two fresh reviewers on round 4's final files, one on the board and order files (`round5/board/`), one on the circuit in the machine (`round5/circuit/`), started 14:58 UTC, Dec 25 | running |

## Round 4 (issue 551, Dec 25, from 11:23 UTC)

Everything is in [`round4/`](round4/): the schematic source (`design.py`), the board, the order files in [`round4/order/`](round4/order/), the checks and their results. Every number below is simulated, a model, calculated, read from a data sheet, or measured on the board files, as marked. Nothing was measured on a board.

### What changed

Round 4 is `review/placement/out/fix_no1/round2b_no1/` plus these, in the schematic source and the board together:

| # | Change | How it was checked |
|---|---|---|
| 1 | U50 is C2859595, the same TI chip on a smaller reel. The gate optocouplers U20 and U21 are Lite-On 6N137S-TA1-L (C92651) | JLCPCB's assembly library has both (read live, below). Pins, enable polarity and LED current against Lite-On's data sheet: same pinout; 7 to 14 mA through the LED against 5 to 15 mA recommended (calculated). JLCPCB's library footprint lands pin 1 on pad 1 within 0.22 mm (measured) |
| 2 | Q2 is a Nexperia BSS138P (C75547), threshold 0.9 to 1.5 V (data sheet). R8 and R9 are 4.7 kΩ | Only the Pico drives the two nets: 0.70 mA each (calculated), and the Pico guarantees 2.62 V at 2 mA (data sheet). U13 and U12 are inputs on them and need 2.0 V and 1.90 V. With the Pico's pad left as an input (erratum RP2350-E9), 100 kΩ left `GATE_REQ` at 2.19 V, which reads high; 4.7 kΩ holds it under 0.56 V (model and calculated) |
| 3 | C79, an unfitted 10 nF 0603 footprint from `GATE_OUT` to `GND_L`, 2.5 mm from J3 pin 1's pad (measured) | Not in the BOM or the placement file; marked not fitted on the board. If it is ever fitted, 10 nF behind R34's 100 Ω slows the gate edge to about 1 µs (calculated), so leave it empty unless a bench finding asks for it |
| 4 | Silkscreen: each test point's signal name beside its pad; pin numbers and names at J1, J3, J4 and J9; "5 V max" at IN4; RESET at SW2; the two jumpers named | 24 of 24 test points have their own name as the nearest text; no text's strokes touch another's or cross an outline; 268 of 297 texts are 1.0 mm by 0.15 mm or larger, 25 are 0.8 mm and 4 (J3's pin numbers) 0.7 mm, each where 1.0 mm did not fit; every part's reference is within 1.0 mm of its own part |
| 5 | XY_SYNC is 1.10 mm from MH4's pad (was 0.327 mm). The pours stand 1.0 mm (outer layers) and 0.5 mm (inner layers) from all four mounting pads | Measured on every layer: nothing is closer than 0.5 mm to a mounting pad; the nearest is XY_Y on In2 at 0.596 mm |

**After adversarial pass 2 (`0f7f78c2`), with no change to copper:** no solder paste on the 23 pads of the seven unfitted parts; the order gate checks each BOM line's LCSC number against the board's own; and the order form says the board needs JLCPCB's edge rails. See "The adversarial passes" below.

**Item 6 went the "drop" way.** RESET as a fifth isolated 24 V input was built as a variant (J4 a 6-pin with the new terminal on pin 6, a fifth EL357N across barrier B3, SW2 kept, J9 removed). It needs no change to an isolation barrier, and it passes every board check. It is not kept because with the button held or stuck closed, a dip of the field 24 V of 2 ms or more clears the permit latch and sets it again with nobody pressing: IN1 and IN2 come back first, so the latch's clock edge finds the permits true (simulated twice with independent decks). SW2 and J9 stay cleared in that case. The switch that builds the variant stays in `design.py`, off (`RESET_INPUT`); the evidence is in [`round4/circuit-checks/README.md`](round4/circuit-checks/README.md#item-6-reset-as-a-fifth-isolated-24-v-input-built-checked-not-kept) and [`round4/adversarial/pass1.md`](round4/adversarial/pass1.md). See "Still open", No. 11.

**Left out, as asked:** the chassis tie at J3 (No. 6: it goes from J3 pin 2 to the hood's stud, off the board) and everything rated "later" that needs rerouting a gate, supply or isolation net.

### What each check found: rev A, round 2, round 4

One script runs every board check on all three boards ([`round4/checks/`](round4/checks/); the full table, in 12 sections, is [`TABLE.md`](round4/checks/TABLE.md)). The circuit simulations are in [`round4/circuit-checks/`](round4/circuit-checks/). Round 2 has rev A's circuit, so its circuit rows are rev A's.

| Check | Rev A | Round 2 | Round 4 |
|---|---|---|---|
| KiCad DRC with schematic parity: errors / unconnected / parity differences | 199 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| DRC warnings | 93 | 100 | 22 |
| Netlist rebuilt from the Gerbers, two ways: shorts / opens | 0 / 0 | 0 / 0 | 0 / 0 |
| Order gate on the board's own files | passes with 291 vias in pads overridden | passes with the layout review's two patches and one override | passes on its own files with the same override (no paste on the Pico's two bare test pads, which is intended) |
| `placement_check.py --baseline`: failing checks rated "should"; exit with round 2 as the baseline | 7; 1 | 7; 1 | 0; 0 |
| Isolation: copper of one domain over another's | 0 mm² | 0 mm² | 0 mm² |
| Isolation: smallest gap between two domains' tracks, vias and pours | 2.827 mm | 2.827 mm | 2.827 mm |
| Isolation barrier rule areas | 10 | 10, as rev A | the same 10, identical point for point to the start board's |
| 5 V buck: ripple at L1 (simulated, two models) | 52.2 / 32.8 mV | 49.2 / 32.3 mV | 7.4 / 4.3 mV |
| Crosstalk, worst pair, share of its limit (model) | 46.7 % | 46.7 % | 46.7 % |
| Ringing, largest overshoot (model) | 0.055 V | 0.056 V | 0.057 V |
| Thermal: hottest point over all cases; smallest part margin (model) | 89.9 °C; -4.9 K | 90.0 °C; -5.0 K | 90.1 °C; -5.1 K |
| Via holes in a pad / under 0.20 mm from a pad | 289 / 308 | 0 / 18 | 0 / 0 |
| Mounting pads: tracks and pours closer than 0.5 mm | 17 (track 0.327 mm, pour 0.3 mm) | 17 | 0 (track 0.596 mm, pour 0.5 mm) |
| Silkscreen texts under 1.0 mm high | 232 | 232 | 29 |
| Texts whose strokes touch another text / cross an outline | 37 / 55 | 37 / 55 | 0 / 0 |
| Test points with their own signal name beside them | 0 of 24 | 0 of 24 | 24 of 24 |
| Part references printed more than 1.0 mm from their own part | 0 | 0 | 0 |
| Sharp track corners / KiCad track-angle hits | 4 / 12 | 67 / 146 | 72 / 164 |
| Gate: on with no request in power-up and supply drop-out runs (simulated) | 58 of 1,035 at the 2N7002's 2.5 V maximum | as rev A | 0 of 6,210 over the BSS138P's range, with a dark optocoupler taken as off at every supply, which Lite-On does not specify (pass 2, B1: see "Before a laser is connected") |
| Gate: turn-on / turn-off delay, slowest corner (simulated) | 142.0 / 144.0 ns | as rev A | 142.0 / 144.0 ns at 25 °C; 167.0 / 168.9 ns with the Lite-On part's limit over -40 to 85 °C |
| Gate: level at J3, frames-stop and heartbeat-stop times, and the permit section's 21 numbers (simulated) | reference | as rev A | equal to rev A's |
| Solder-fault list with the gate review's numerical fix: faults; dangerous / indeterminate / degraded / latent / no effect / fail-safe (simulated) | 423; 53 / 29 / 30 / 88 / 85 / 138 | as rev A (same circuit, same 157 pad pairs) | 426; 53 / 30 / 30 / 88 / 86 / 139 |

**What got worse than round 2, and why.** Eight rows of the full table, and two circuit items:

- **Ringing on XY_SYNC, 0.056 to 0.057 V (model).** The track is 0.7 mm longer (142.7 to 143.4 mm) because item 5 takes it around MH4's pad. No line recrosses a threshold.
- **Thermal, four rows, at most +0.2 °C in any of the 30 cases (model; the cases are reported to 0.1 °C).** Same parts and power. Item 5 removes about 190 mm² of pour around the four mounting pads (top layer copper 83.47 to 82.95 %). The model's part margin was already negative on rev A (PS2, -4.9 K at the hottest case) and is 0.2 K lower.
- **Sharp track corners 67 to 72, and KiCad's track-angle hits 146 to 164.** Both come with the start board `round2b_no1` (72 and 164), not from round 4's edits. Layout finding 12: no electrical effect.
- **Texts whose box overlaps another text's box, 62 to 94.** KiCad's text boxes are taller than the drawn strokes, and names and references now stand in two lines at the test points. Strokes touching: 0.
- **Gate delay over temperature, 25 ns more per edge (simulated).** Lite-On's limit is 100 ns over -40 to 85 °C where the old part's was 75 ns. Both edges move, so pulse width is unchanged. Quote 167 / 169 ns in the documents.
- **One solder bridge, R13's two pads, goes from "no effect" to "indeterminate" in the typical case.** The Lite-On LED's lower forward voltage puts ARM at 1.87 V instead of 2.01 V. Its worst case is still "no effect". The three new faults are C79's and do nothing.

### Order files

[`round4/order/`](round4/order/), written by `round4/make_order.sh` through the order gate, with [`ORDER-FORM.md`](round4/order/ORDER-FORM.md) (the settings to tick) and `SHA256SUMS` for every file. The three to upload:

| File | sha256 |
|---|---|
| `scan-controller-gerbers.zip` | `8edd1ae9d3c51b8dddd41074b5ca49a4e4ee9933a5cbc050eb4fce42ac772c02` |
| `jlc/scan-controller-bom.csv` | `640b53920b6db98a2b4694da518009ff8d2085096a88a17dd1e7eab3e22b435a` |
| `jlc/scan-controller-cpl.csv` | `bd2d94d8c24133cb5249a9cd236cf91fe86bbd90556a073c6b43a600550d3989` |

Settings: 4 layers, 1.6 mm, ENIG, tented vias, Standard assembly on the top side, edge rails added by JLCPCB (the form's default), and the remark "The 4 vias in U1's thermal pad are intended (thermal vias). No other via is in a pad." Live stock for all 85 BOM lines is in [`order/stock.csv`](round4/order/stock.csv) (read from JLCPCB's and LCSC's public part pages, 14:50 to 14:55 UTC, with no sign-in): none is at zero and every line is enough for five boards. Four are under 1,000 at JLCPCB: J2 (C77838) 460, U50 (C2859595) 581, L1 (C83451) 915 and the Pico 2 (C41407547) 994. L1 has no LCSC record; its JLCPCB page is the one read. The new parts: C92651 98,155, C75547 281,445, and 4.7 kΩ C23162 over 21 million.

**JLCDFM on this zip, BOM and placement file (15:05 UTC, Dec 25; checks only, nothing ordered).** All 85 BOM lines matched. The assembly check gives round 2's counts, with one fewer silkscreen warning. "Lead to hole distance" lists four results, U1's thermal vias. The other red results are the same as round 2's: connectors at the board edge, the Pico's edge pads, and J1's leads read as 0.56 mm too short. That last one is a false alarm: JLCPCB's 3D model for J1 is of another part, and the maker's drawing gives 4.10 mm pins through a 1.6 mm board. The board check, run at 13:09 UTC on the export before the last silkscreen change, matches round 2 except for two sharp-corner warnings and fewer silkscreen ones. D3, C5 and C1 still need a look in the placement preview.

**The zip changed after that run, in the paste layer only (15:15 UTC).** Pass 2's finding A1 takes the paste openings off the 23 pads of the seven unfitted parts, so the zip is now `8edd1ae9…` instead of `b23593fd…`. Drawn at 800 dpi, every Gerber layer is pixel for pixel the same except F.Paste, which loses 38,110 pixels and gains none; the drill files differ only in their dates, and the BOM and placement file are byte for byte the ones JLCDFM checked. A JLCDFM run on the new zip would see only the paste layer change.

### The adversarial passes

A fresh helper that had not built the board tried to prove it wrong; what it found was fixed, and a fresh one looked again.

| Pass | On | Found | Done |
|---|---|---|---|
| 1 ([report](round4/adversarial/pass1.md)) | the board of 13:03 UTC and the item 6 variant | Should-fix: seven part references printed 2.2 to 4.4 mm from their parts, beside another part. Must-fix if item 6 is kept: the held-button case above. Should-fix if kept: a 5-pin plug enters a 6-pin J4 one pin over, and the box cutout is 2 mm too narrow | References fixed (`86b8ba46`) and a check for them added to the harness. Item 6 dropped |
| 2 ([report](round4/adversarial/pass2.md)) | the board of `59c1d57d` (`dee7a5f9…`) and its order files; two fresh helpers, one on the board and order files and one on the circuit, 14:03 to 14:50 UTC (a first attempt at 13:38 was cut off when the first run's allowance ran out) | No must-fix. **Should-fix B1:** "0 of 6,210" assumes a dark optocoupler stays off at every supply; Lite-On specifies 2.7 to 3.6 V and 4.5 to 5.5 V only, and in the helper's own model, if both outputs conduct in the gaps, the gate comes on (up to 12.4 V for 4.8 ms with +5V_L lost alone). Also open on rev A and round 2. Later: paste on the unfitted parts' pads (A1); the order gate passed a BOM line edited to another part of the same package (A2); 0.94 mm gaps at PS1's and PS2's own pins (A3); no edge-rail line on the order form (A4); 29 small texts (A5); an inherited sliver and stub (A6, A7); an open optocoupler supply pin and an open R8 rated too kindly (B2, B3); a short on `GATE_OUT` burns R34 (B4) | B1: the caveat beside the number in `round4/circuit-checks/README.md` and the bench gate below; no board change (a supply detector on `ARM_L` is a new part on a gate net). A1, A2 and A4 fixed (`0f7f78c2`). B2 and B3 re-rated by hand (below). A3, A5 to A7 and B4 left, with reasons in the report |
| 3 ([report](round4/adversarial/pass3.md)) | the board and order files of `0f7f78c2`, the changes since pass 2, and the bench gate of `7674caba`; two fresh helpers, 15:15 to 15:35 UTC | No must-fix. **Should-fix C1:** the order form's edge-rail row took J2's overhang from a 3D model that covers a fifth of the part (its shell stands 4.6 to 7.3 mm past the bottom edge, not 0.73 mm) and left the rail side to "if asked". **Should-fix S1:** the bench gate watched only `GATE_OUT`, which misses one optocoupler conducting alone; its 2 V stop sat below the window where the gate can come on; and it had no power cycling and no warm run. **Should-fix S2:** the note that C79 can take a divider resistor ignored R34's 100 Ω (74 mA through two 0603 parts). Later: the form's stale JLCDFM note (C2); U1's thermal vias inside its paste windows (C3); the job file's inner copper, and no quantity or order-number line on the form (C4); a shorted U22 puts 12 V on both optocouplers (L1); bench safety (L2) | C1: the rail side is in the PCB remark, and the row is computed from the board's outlines (`order_form.py`). S1: the bench gate rewritten (both outputs watched, stops at 2.0 to 2.6 V and 4.0 V, holds as well as shorts, power cycles, a warm run, again after rework), and a sweep of loose parts before ordering proposed. S2: the note corrected. C2 fixed and L2 folded into the gate. C3, C4 and L1 left ("Still open") |
| 4 | the fixes after pass 3 (order form, bench gate, C79 note) and the final order files | running | |

### Before a laser is connected to a round 4 board

A hard gate, on every board that will drive a laser, with J3 unplugged. It settles pass 2's B1 board by board: what a Lite-On 6N137S's output does with its LED dark and its supply below 2.7 V or between 3.6 and 4.5 V, where Lite-On specifies nothing. If both gate optocouplers conduct there, the gate comes on (pass 2's model: in every ramp that stalls in the 3.6 to 4.5 V gap, and at up to 12.4 V for up to 4.8 ms when +5V_L is lost alone; the gate review's what-if agrees). It grew from the gate review's two-part bench check (`review/gate/README.md`, finding 6) and was rewritten after pass 3 (finding S1) so that it watches each optocoupler's output itself and stops where a failure can show.

**Better, before ordering: settle B1 on the part.** Sweep 10 to 20 loose 6N137S-TA1-L (C92651) from JLCPCB's stock, at 25 °C and at about 70 °C: V_CC slowly from 0 to 5.5 V and back, LED dark, VE tied to V_CC, 1 kΩ from the output to V_CC. Pass: the output stays within 0.2 V of V_CC all the way. If any part conducts, put the supply detector ("Still open") on the board before ordering. This sees many more parts than two per board.

- **Watch** on a four-channel scope, all against `GND_L` at TP45, with short leads soldered to the pads rather than probes held on them:
  - `GATE_OUT` at TP44. Trigger single-shot on it rising through 1 V, at a time base that shows a 1 µs pulse.
  - The optocouplers' outputs: `NGATE` at R31's pad 2 and `NARM` at R32's pad 2 (0603 pads beside U20 and U21).
  - +5V_L at TP41.
- **Pass, in every run:** no trigger on `GATE_OUT`; `NGATE` within 0.2 V of +5V_L throughout (U20's LED is dark: no request); and, unarmed, `NARM` within 0.2 V of +5V_L throughout. A dark output may leak 100 µA (data sheet), 0.1 V in 1 kΩ. Watching only `GATE_OUT` would miss one optocoupler that conducts while the other still holds the gate off.
- **1. The laser side ramped slowly, unarmed.** With the board's 24 V off and USB unplugged, feed +12V_L at TP40 through a Schottky diode (so PS2 never drives into a bench supply that is off), from a bench supply limited to about 100 mA. Ramp from 0 to 12 V and back over at least 10 s each way, three times. Then stop for 10 s at each of about 2.0, 2.4, 2.5, 2.6 and 4.0 V of +5V_L, on the way up and on the way down. At 2.0 V, U27's IN+ is below its 2.2 V typical threshold and its supply mostly in undervoltage lockout, so `GATE_OUT` can only come on higher: pass 3's model puts the window for typical parts at 2.5 to 2.7 V going up and 2.2 to 2.7 V going down, and the 4.0 V stop inside the upper gap in all 27 of its corners. On the first board, do this once more with U20 and U21 warm (about 70 °C).
- **2. +5V_L lost alone, with +12V_L up** (bench supply limit about 300 mA). Hold +5V_L at about 4.0 V and then about 2.5 V for 1 to 2 s each, with a rheostat rated 1 W or more from TP41 to TP45 (about 30 Ω and 18 Ω; set it by watching TP41). U22 may fold back or shut down hot, which is a case worth watching too. Then short TP41 to TP45 for 1 s with a clip lead, once through a 10 Ω resistor rated 0.5 W or more and once directly. A short alone crosses the gaps in tens of microseconds (simulated), so it does not replace the holds. Keep each to a second or two: U22 then dissipates close to 2 W.
- **3. Armed with no request** (frames and heartbeat running, so ARM is high at TP15; `GATE_REQ` low at TP16; `NARM` is low, as it should be). Armed, only U20's dark output holds the gate off, and the result depends on each board's U27 and optocouplers. With the 24 V off and USB unplugged, feed the board's +5V at TP2 from a bench supply, ramping it up rather than switching it on. It back-feeds the buck's input through its high-side switch to about 4.3 V; the buck's enable then sits at 0.52 V, so it stays off (calculated). Arm, ramp TP2 down slowly toward 2 V and back, and stop for 10 s with +5V_L at about 4.0 V and, if it gets there, 2.5 V. The Pico runs down to about 1.8 V, so the board may stay armed all the way; and PS2 below its 4.5 V input is unspecified, so +5V_L may not settle where you want it. Then step 2 armed, with the bench supply on TP40 (through its diode) set about 1 V above PS2's own output so that it carries U22's limit current.
- **4. Normal power cycles.** With the firmware loaded, so that it runs and arms as it does in the machine, and no request: switch the 24 V input on and off 20 times or more, and ramp it once slowly up and down through the buck's start (about 12.4 V). Both sides then ramp together in milliseconds, which is the commonest event.
- **Look:** R8 and R9 fitted, at 4.7 kΩ (pass 2, B3), and every pin of U20 and U21 down on its pad (B2).
- **Again after rework** of U20, U21, U22, U27 or Q2.
- **Optional, on a spare board:** lift U20 pin 8 and watch `NGATE` and `GATE_OUT` with ARM high and no request (pass 2, B2).
- **If any run fails,** that board does not drive a laser. The fix is hardware: a +5V_L voltage detector with an open-drain output on `ARM_L` (the gate review's idea; "Still open" has pass 3's sizing), which would also close the armed-state point.

### Still open after round 4

On the board, for a later round (each needs a new part, a moved part or a rerouted net, or is a matter of judgment):

- **No. 11, RESET with the lid on.** Not solved on the board. A 24 V button at the station, whether through item 6's input or through an optocoupler or relay on J9 inside the box (the whole-machine review's W2), sets the latch again by itself if it is held while the field 24 V dips. What would fix it: clock the latch on the button's release, or delay the latch's D input (not its clear) by more than the supply's return time. Either changes the permit logic, so the gate and whole-machine reviews should see it first. Until then: W2 as planned, the dip case added to the bring-up line "held on through a permit drop, it does not set it again", and the firmware's own PERMIT fault (which stays until the host clears it) is the second barrier.
- **Common-mode rating of the gate optocouplers.** Lite-On gives 10 kV/µs with a 350 Ω load; R31 and R32 are 1 kΩ. Scaled by pull-up current, the output-high state has an estimated 3 to 4 kV/µs. 360 to 390 Ω at R31 would meet the rated condition for the gate channel; it changes the simulated gate edge, so it was not done.
- **Q2's margin when hot.** At 70 °C its leakage leaves a factor of 4.7 in current but only 0.11 V of U21's output level (data sheet and calculated). If it leaks, the board disarms; it does not turn the gate on.
- **The armed state** (gate review, 12:57 UTC). Armed with no request, only U27's IN- holds the gate off. A chip whose IN- threshold is 0.1 V or more above its IN+ threshold turns the gate on in a laser-side supply event (simulated by that review). A fix needs a new part at `ARM_L`.
- **A +5V_L supply detector on `ARM_L`** (the gate review's idea, sized in pass 3). The board fix for B1 below and for the armed state: an open-drain supervisor on +5V_L pulling `ARM_L` low, in the 4.38 V class (4.27 to 4.49 V, which clears the 78L05's 4.75 V minimum; a 4.63 V part would trip on a low 78L05). Its output is held low down to about 1 V of supply, and below that IN+ is under U27's 1.0 V minimum low threshold. It needs no change to an isolation barrier: +5V_L, `GND_L` and `ARM_L` are all laser-side, near Q2, R33 and U27. Its own risks: if missing, the board behaves as round 4; if its output sticks low, the board cannot arm (seen at start of day); it adds 0.1 to 0.3 s before arming. The cheapest step is an unfitted footprint, so that a failed bench gate means rework rather than a respin. It is not in round 4 because it reroutes a gate net that no review has seen, while round 5's two reviews read this board.
- **A dark gate optocoupler below 2.7 V or between 3.6 and 4.5 V** (pass 2, B1, should-fix). The bench gate above settles it board by board; the board fix is the same new part at `ARM_L`. Rev A's Everlight part was specified at 4.5 to 5.5 V only, so this was as open on rev A and round 2.
- **The fault list's estimates for an open optocoupler supply pin and an open R8** (pass 2, B2 and B3, later). Re-rated by hand: U20 or U21 pin 8 open is indeterminate (for U20 the worst case is a gate that follows ARM alone), and R8 open is latent (if firmware leaves `GATE_REQ`'s pad an input, erratum E9 holds it near 2.2 V). The simulated counts in the table above are left as they came; by hand, indeterminate and latent gain two each and fail-safe and no effect lose two each.
- **A short on `GATE_OUT` burns R34 open** (pass 2, B4, later): 1.44 W in a 0603, and 120 mA more from PS2. The gate stays off. A 2512 part for R34 is the fix if wiring slips are likely on the bench; it changes no net.
- **+5V_L over 7 V** (pass 3, L1, later, suspected; since rev A). A U22 that fails shorted, or a probe slipping between its pins 1 and 3 (3.0 mm apart), puts 12 V on both optocouplers' supply, past their 7 V absolute maximum: a common route to both outputs conducting, which the fault list (solder faults only) does not cover. A clamp on +5V_L would be a new part.
- **U1's thermal vias inside its paste windows** (pass 3, C3, later). Solder can wick into the four 0.4 mm vias, or gas can be trapped under their tents, leaving voids under the exposed pad. U1's dissipation is modest; the vias are intended, and the remark says so.
- **PS2 in the thermal model** (all three boards). In the hottest of the 30 cases (maximum load, 44 °C air, die-cast box on a shelf), PS2's estimated case is 5.1 K over its 85 °C full-load rating (4.9 K on rev A). The module runs to 105 °C derated; watch it at bring-up. U20 sits about 5 mm from it, hence the bench gate's warm run.
- **Solder bridges to inspect for.** Pico pins 10 and 11 (still rated dangerous; a 1 kΩ in XY_STATUS would cure it, a what-if on no board). R12 or R13 bridged puts about 38 mA through the optocoupler's LED against a 20 mA absolute maximum (data sheet); ARM at TP15 reads 2.95 V normally and 1.87 V with R13 bridged (simulated). U54 pins 1 and 2 is unsettled in simulation.
- **From the layout review, still in the board:** U57's via neighbors (5), C3's path to the buck's input pin (6), the sharp corners (12), J2's flange 2.2 mm short of the box wall (13; fixed off the board by a spacer frame or J2's own jack screws). And the Pico's RUN pin has no net or test point.

On the bench, on the first round 4 board, with the laser disconnected:

- The hard gate above, before a laser is connected. The gate review's optocouplers were a different part from round 4's, so its earlier result does not carry over.
- The gate review's two bring-up checks for the bridges the fault list scores too kindly, the start-of-day measurement of T_max and the host timeout, and the dwell timer under a build's train of gates (whole-machine review, B4).
- Measure the laser's modulation input before J3 is plugged in (whole-machine review, S6). If it is a 5 V input, C79's footprint can take the lower resistor of a divider only with R34 raised to match, both sized against the input's measured impedance: for example 1.5 kΩ at R34 and 1.0 kΩ at C79 give 4.96 V at 5 mA, 37 mW in R34 (pass 3, S2). With R34 at 100 Ω, the 68 Ω a divider would need puts 74 mA through two 0603 parts rated 0.1 W (0.55 W in R34) and overloads PS2.

For the order: JLCDFM was run at 15:05 UTC on the zip before the paste change (above). The form leaves the quantity, and where JLCPCB puts its order number, to the person ordering (pass 3, C4); the Gerber job file says 1 oz inner copper where the form says 0.5 oz, and JLCPCB goes by the form. A person should look at the silkscreen once ([`round4/out/silkscreen_top.png`](round4/out/silkscreen_top.png) draws the top side as JLCPCB would print it), and at D3, C5 and C1 in JLCPCB's preview. If JLCPCB offers to turn D5, D6 or D9, decline (layout finding 10).

## Open findings (updated 15:40 UTC, Dec 25)

Off-board findings: `review/system/7-changes.md`; the firmware and supervisor ones are being fixed on PR #556.

| No. | Finding | Level | From | State |
|---|---|---|---|---|
| 1 | C4 and C5 beside U2 instead of L1. Three models: 32-50 mV of ripple, still stable | should (was must) | three reviews | fixed in `round2b_no1`; in round 4: 7.4 mV (simulated) |
| 2 | U50 (C16360) out of stock | must | layout | fixed in round 4: C2859595 |
| 3 | Round 3's second gate channel: open R51 or R52 blinds both channels, and neither channel can be tested alone | must, for round 3 only | gate | round 3 dropped; one-gate second channel only if it gets its own request pin and read-back |
| 4 | U27 pins 4 and 5 bridged | closed | gate | doesn't turn the gate on with no request |
| 5 | Silkscreen: no test-point names, RESET, pin numbers or "5 V max" at IN4 | should | bring-up, layout, best practices | fixed in round 4 |
| 6 | No GND_L tie to chassis at J3. Upset up to 2.3 us against about 5.4 us the laser needs (model) | should | installed | off the board: 4.7 nF 1 kV and 1 M from J3 pin 2 to the hood's stud. No chassis track can cross barrier B1 |
| 7 | Plain 6N137 has no rated noise immunity | should | installed | round 4: 6N137S-TA1-L (C92651), in JLCPCB's assembly library. Its rating is given at 350 Ω and the board has 1 kΩ (above) |
| 8 | Q2's threshold can let the gate on at power-up in the worst case | should | gate | fixed in round 4: BSS138P; 0 of 6,210 runs (simulated). The armed state is a separate open point (above) |
| 9 | 28 vias too close to a neighboring pad, including R2 at the buck's feedback pin | should | layout | done in round 2b; round 4 has none under 0.20 mm |
| 10 | HASL finish under 0.5 mm pitch parts | should | best practices | order form: ENIG |
| 11 | RESET can't be pressed with the lid on | should | installed, whole-machine (S4) | open. The button belongs at the operator station, not on the box wall. Round 4's isolated input for it was built and not kept (above) |
| 12 | Mounting pads: XY_SYNC 0.33 mm and the pour 0.3 mm from the pads | later | layout (11) | fixed in round 4 |
| 13 | "0 of 6,210" assumes a dark gate optocoupler is off at every supply; Lite-On specifies 2.7-3.6 V and 4.5-5.5 V only | should | round 4 adversarial pass 2 (B1) | open: bench gate before a laser is connected (round 4, above); board fix, a +5V_L detector on `ARM_L`, for a later round with the gate review |
| 14 | Fault-list estimates: open U20 or U21 pin 8 rated fail-safe, open R8 rated no effect | later | round 4 adversarial pass 2 (B2, B3) | re-rated by hand (indeterminate; latent); R8 and R9 on the visual check |
| 15 | Paste on the unfitted parts' pads; the order gate passed a same-package part swap; no edge-rail line on the order form | later | round 4 adversarial pass 2 (A1, A2, A4) | fixed in round 4 (`0f7f78c2`) |
| 16 | The bench gate as first written could not settle No. 13: it watched only `GATE_OUT`, and its low stop sat below the window | should | round 4 adversarial pass 3 (S1) | fixed in this file (round 4, "Before a laser is connected"); a sweep of loose parts before ordering proposed |
| 17 | Order form: edge-rail row wrong about J2's overhang, rail side left to "if asked" | should | round 4 adversarial pass 3 (C1) | fixed: the rail side is in the PCB remark |
| 18 | "C79 can take a divider resistor" ignored R34's 100 Ω | should | round 4 adversarial pass 3 (S2) | fixed in this file |
| 19 | +5V_L over 7 V if U22 fails shorted: both optocouplers past their maximum | later | round 4 adversarial pass 3 (L1) | open; a clamp is a new part |

Edison (`edison/`): treat this gate chain as functional only. It can't be credited as a safety function under ISO 13849, so the separate E-stop, door and contactor circuit must be enough without it.
