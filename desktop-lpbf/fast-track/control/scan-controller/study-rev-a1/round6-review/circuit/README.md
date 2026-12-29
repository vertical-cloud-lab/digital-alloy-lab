# Fresh review of round 6, 2 of 2: the circuit, in the machine it goes into

Asked for on [PR 653](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/653) on Dec 26, 2026. I had not
worked on this board. Scope: [`round6/design.py`](../../round6/design.py) and its schematic sheets, against the
wiring (PR 506), safety (PR 500), firmware and supervisor (PR 556), bring-up (PR 649) and purchases (PR 294). The
board layout and order files are the other review, in [`../board/`](../board/). Report only: nothing outside this
folder was edited, nothing was ordered, no vendor was contacted.

**Verdict, from the circuit's side: order round 6 as it is.** Its gate cannot come on without a request at any
combination of supply voltages I could construct, where round 4's can, on paper, over wide bands of them. A second
sweep, written by a helper who saw neither my code nor my results ([`second/`](second/)), reached the same result:
no point for round 6, and within 2 % of my count for round 4. The one protection round 6 gives up needs a second
fault and shows on `LASER_PG`. And I found nothing on the board that `ROUNDS.md`'s bench list does not already catch
before a laser is connected.

Everything here is calculated, simulated, read from a data sheet, or measured on the design files, and is marked
as such; what is only suspected says so. Nothing was measured on a board.

## Contents

1. [Findings](#1-findings)
2. [The eight things to look at](#2-the-eight-things-to-look-at)
3. [Round 4's gate against round 6's](#3-round-4s-gate-against-round-6s)
4. [Compared with the earlier reviews](#4-compared-with-the-earlier-reviews)
5. [What I could not check](#5-what-i-could-not-check)
6. [How this was done](#6-how-this-was-done)

## 1. Findings

Levels are `ROUNDS.md`'s: must-fix if the board could fail, hurt someone, damage the laser or scan head, or be
refused by the assembler; should-fix if it would cost a day or more on the bench or a respin; everything else later.

### Must-fix: none

### Should-fix on the board: none

### Should-fix off the board: four, all found before me, all still open in the files I read

None changes the order. Each is listed because the board is the part that suffers. Each is confirmed a second way:
S1 and S3 by closed form ([`checks/offboard.py`](checks/offboard.py), [`out/offboard.md`](out/offboard.md)) and
by my own ngspice run ([`checks/spice_offboard.py`](checks/spice_offboard.py),
[`out/spice_offboard.md`](out/spice_offboard.md)); S2 and S4 on `design.py` and, separately, on PR 506's own wire
list and cable tables read on its branch.

| | Place | What goes wrong | How I know | Smallest fix | Found by |
|---|---|---|---|---|---|
| S1 | J3 pin 1, R34; the laser's BNC MODULATION INPUT | The board gives 11.0 to 13.6 V through 100 Ω. No file gives this laser's input level, threshold or resistance. If it is a 5 V logic input, its protection carries 53 to 79 mA for as long as the gate is high. If it is 50 Ω, R34 takes 0.54 to 0.82 W against 0.1 W and PS2 is overloaded. This is the one way I found for the board to damage the laser. | *Calculated* and *simulated* (the simulation, with U27's output resistance taken from 0 to 7.5 Ω, gives 49 to 77 mA and 0.49 to 0.82 W); *document*: IPG's guide gives "5 - 24 VDC" for the 24-pin interface, not for this unit's BNC | Keep the rule the whole-machine review wrote (A1): J3 is not plugged into the laser until the input is measured, resistance first. Add one reading: the input's open-circuit voltage with the laser's control power on and emission off. If it is not near 0 V the input pulls up, and a board that is off holds it low only through 10 kΩ (item 3). If the input needs less than 12 V, a divider in the BNC adapter | whole-machine review (S6, A1), round 5 (C11) |
| S2 | J1, R37, the Pico's USB ground; PR 506 wires 200 and 201 | With J1's two wires swapped in the machine, the cabinet's +24 V lands on the board's `GND`, which R37 (0 Ω) ties to the box and the USB cable ties to the Pi. PR 506 bonds the cabinet's 0 V to earth, so that is a short of a 10 A supply through an 0805 jumper and a USB ground. F1 and D1 are in the other leg. A floating bench supply does not show it. | *Measured on the files*: `design.py` (J1 pin 2, R37, MH3, the Pico's ground pins) and PR 506's `wire-list.csv` on its branch (rows 31, 181, 185 and 186: the 0 V bond to earth, the Pi's ground on 0 V, and the board's feed with no fuse) | A 1 to 2 A fuse in the cabinet's feed to X4:31, and a meter check of polarity at the loose plug before J1 is first plugged in the machine | round 5 (C1). **I missed it cold** |
| S3 | J4 pin 2 (IN2), R42, D52; valve G-04's coil | IN2 is wired onto the coil's + terminal and no diode is drawn across the coil. At each switch-off the coil's current returns through D52 and R42: 1.2 to 2.1 kV across a 200 V part for 20 to 200 µs, 3 to 97 mJ, unless the relay's contact arcs first. R42 drifts or opens, which reads as "valve shut". | *Calculated* (closed form) and *simulated* (mine: 0.7 to 2.0 kV with 0.3 to 3 nF of cable on the node, the same energy; round 5's: 1.7 to 2.0 kV); *measured on the files*: PR 506's `wire-list.csv` rows 131 and 182, and no diode at G-04 in its tables. The coil's current and inductance are estimates | A diode across G-04's coil before the valve is first switched with J4 plugged | installed review, whole-machine review (W4), round 5 (C15). **I missed it cold** |
| S4 | SW2, J9; the enclosure; PR 506 | The permit latch needs a RESET press after every permit loss, and the only button is inside a screwed-shut box. J9 has no cable, button or cutout in any drawing or parts list. | *Measured on the files*: `design.py` (`RESET_INPUT = False`; SW2 and J9 on `BTN_RC`); PR 506's cable tables give the status cable five cores (IN1 to IN4 and 0 V) and the supply cable two, and none of its wiring files names J9; the enclosure's hole list has a D cutout, three terminal cutouts and a USB slot, and no button | The station button through an optocoupler onto J9, as `ROUNDS.md` No. 11 has it | installed and whole-machine reviews (S4, W2), round 5 (C16) |

Three bring-up steps the whole-machine review asked for (should-fix there) are also still open. Two are in no
list: a loop-back step for J2 (B-1), and the maximum gate time with JP2 fitted (B-3). The third, a meter step for
the 0-10 V output and its clamp (B-2), is in the bench list only as "if the firmware can set the DAC while
disarmed", and neither firmware can. See item 8 below.

### Later

What my cold list ([`COLD-FINDINGS.md`](COLD-FINDINGS.md), pushed before I opened any earlier review) holds up as,
after comparing. "L" numbers are this file's; the cold list's own numbers are in brackets.

| | Place | What goes wrong | How I know | Smallest fix | New or known |
|---|---|---|---|---|---|
| L1 [2] | U21, R32, U27 pin 4, Q1 | With `+5V_L` missing or low and `+12V_L` up, `NARM` is low, which U27 reads as armed, and Q1's clamp on the set point lets go. Round 4 forced the gate off in that state. The gate still needs U20's output, which carries the whole logic including ARM, so this is the second channel only. | *Calculated* ([`checks/gate_supply.py`](checks/gate_supply.py) part 3, [`checks/gate_compare.py`](checks/gate_compare.py) case C) | Section 3 | Known (No. 25) |
| L2 [3, 4] | R31, R33, R12, R39, R32 | Five resistors carry the paper margins. R31 shorted or R33 open puts U20's locked-out level (2.1 V at most) on U27 undivided; R12 shorted or R39 open takes away the second line at U20's input; R32 open lets U27's own pull-up lift `NARM` to as much as 13.6 V on a 7 V output. None shows in normal use. | *Calculated* (`gate_supply.py` part 4) | The bench list's steps 7b and 8 read the two ratios and `NARM` | Known (round 6's fault list) |
| L3 [5] | U20, U27 | Between U20's lockout and about 7.9 V of `+12V_L`, a real request may not reach J3. A request can be cut short in a brownout, never added. | *Calculated* | None | Known as a margin (bench step 6 asks for 11.0 V or more, where the margin was calculated); the 7.9 V figure is mine, and minor |
| L4 [12] | U23 pin 11, `LASER_PG` | It reads 1 from about 2 V of `+5V_L` and says nothing about `+12V_L`. A sagging `+12V_L` clips the set point below what was asked with `LASER_PG` still high. Less power, not more. | *Data sheet*, *calculated* | A line in the firmware's notes | Known in part (round 6's adversarial pass 1, C-L8) |
| L5 [8] | U22 | 160 mW typical, 307 mW at the worst corner, against UMW's 400 mW (its sheet names no ambient temperature for that; I took 25 °C) and 120 °C junction limit: about 295 mW allowed in a 50 °C box, so no margin at the worst corner. If it shuts down, that is L1's state plus an abort. Round 6 is cooler here than round 4. | *Calculated*, *data sheet* | Measure its case temperature in the closed box, armed, gate on | Known (round 5, C19) |
| L6 [14] | U12, R38, C52; PR 556 `tick()` | The heartbeat window is 3.6 to 6.7 ms. One tick held 2 ms on an unread USB reply puts edges 4.0 ms apart, past a shortest-corner board; that and a 1.3 ms hold in the same period, 5.3 ms, past a nominal one. A build would stop with a hardware fault and no visible cause. | *Calculated* (`offboard.py` part 4); the hold times are the firmware's own notes, not measured | Firmware: toggle `WD_HB` from a timer that does not wait on USB | Known (round 5, C13 and C23) |
| L7 [14] | U52, C61, C62 | The one-shot's retrigger time is 10 ms typical at 100 µF (Nexperia's table), which scales to about 0.1 ms at 1 µF and 0.4 ms with JP2 fitted. Gates that start closer together than that are outside what the data sheet describes, and a missed window would clear the permit latch. | *Data sheet*; the scaling and the consequence are *suspected* | One more train in the bench step the whole-machine review asked for (B-6): 100 µs on and 100 µs off for a minute, JP2 open and fitted: no trip | The retrigger question is known (the best-practices review's LG6; the whole-machine review's B4, whose bench step is B-6); short on-times are new, and minor |
| L8 [7] | PS1, PS2; `design.py` lines 234 and 292 | The parts JLCPCB would fit are RLT's and EVISUN's, not Mornsun's. RLT gives 1000 VDC for PS1's barrier where the note says 1.5 kVDC, asks for 10 % minimum load (20 mA; I estimate 20 to 27 mA with the head unplugged), and says in a note that its output has no overload protection, while the same sheet lists continuous, self-recovering short-circuit protection. Its table gives 10 µF for the output capacitor and says a larger one can make the module over-current at start or start badly, with no maximum. The board has 10 µF on PS1's pin and 22.8 µF more behind U30, which PS1 charges through the regulator at start (nominal values). (PS2 charges 24.8 µF nominal against EVISUN's 560 µF.) | *Data sheet*, *measured on the files* | Correct the note; keep any isolation test at or under 1000 VDC; scope `+5V_H` and TP30 at each board's first power-up | Known (round 5, C21; the output capacitance is the Dec 23 review's item 4, which I missed until a last pass) |
| L9 [9-11, 18] | R34, R29, R44, R20, PS1 | Four fault cases: a shorted gate lead (R34 0.7 to 1.8 W), a shorted set-point lead (R29 0.21 W), 24 V on J4 pin 4 (R44 1.1 W, 48 mA in the optocoupler) and a shorted DB-25 cable (PS1 overloaded). Each fails toward "off". And one that is steady operation, not a fault: R20 takes 80 mW from a typical 5 V STATUS driver in the head and 114 mW from a strong one, against 100 mW. The head's driver is not documented. | *Calculated* ([`checks/limits.py`](checks/limits.py)) | None for this order. On the bench: the voltage across R20 with the head on (round 5's C28) | Known (round 5: C5, C6, C22, C28) |
| L10 [15] | J9 | A short on the RESET cable is a press, and an 8 kV discharge puts about 12 V on a 6.5 V pin. | *Calculated* | With S4: an optocoupler inside the box | Known (round 5, C27) |
| L11 [17] | J2; the head's 0 V | The DB-25 carries no ground and PR 506 draws no bond for the head's 0 V, so `GND_H` meets it only through the STATUS bias resistors and the receivers. | *Suspected*: a hand estimate in the cold list (within about 0.4 V at DC) that assumes a 26LS32-class receiver in the head; no document gives the receiver | Bench: TP31 against the head's 0 V with the head on, DC and on a scope | Known (installed review, noise section 5) |
| L12 [21] | Pico pin 34 (GP28) | The firmware never sets it up, so its reset pull-down stays on IN4: the high level is about 2.6 to 3.0 V, still a high for U51. | *Measured on the files*, *calculated* | Firmware: set it up like the other inputs | Known (whole-machine review) |

## 2. The eight things to look at

### Item 1. Every part at its limits

[`checks/limits.py`](checks/limits.py), [`out/limits.md`](out/limits.md): 42 rows, *calculated* from
`design.py`'s values against the makers' sheets, over supply tolerance, part tolerance and a 50 °C box.

- **Rails.** `+5V` 4.84 to 5.15 V. `+12V_L` 11.03 to 13.57 V at 16 to 48 mA of PS2's 84 mA, inside U20's 6 to 18 V,
  U27's 4.5 to 18 V and U22's input range. TI's power-supply section says 9.2 V for U20's output side where its
  table says 6.0 V; the rail is above both.
- **The new parts.** U20's input gets 2.45 V from a real request at 3.135 V of `+3V3` (it needs 2.0 V) and never
  more than 0.82 of `+3V3` (TI: "must not exceed VCCI"). `GATE_L` is 3.41 V at the lowest `+12V_L` (U27 needs 2.4 V)
  and 4.40 V at the highest. R31 and R33 take 13 mW.
- **Power.** U22 is L5. Two more sit near a limit in normal use: R20, if the head's STATUS driver is a strong 5 V
  one (L9), and U21's LED, 14.9 mA at the worst corner against the 15 mA Lite-On recommends (20 mA absolute).
- **Inrush.** Plugging J1 live at 24 V puts 18 to 46 % of F1's melting I²t through it. At start PS2 charges 24.8 µF
  (nominal) against EVISUN's 560 µF at most. PS1 charges 32.8 µF (nominal), where RLT's sheet recommends 10 µF and
  names no maximum (L8).
- **Reverse polarity.** D1 blocks it for the board's circuits. The machine case is S2.
- **A wrong plug.** J1 is 5.08 mm, J3 and J4 are 3.81 mm with 4 and 5 pins. I checked pitch and pin count only; the
  installed review's cable study is the place for the rest. 24 V on J4 pin 4 is in L9.
- **A shorted output on each connector.** L9. J4 and J1 are inputs.

**Limits I did not compute myself.** `limits.py` covers the rails, the new gate parts, the field inputs, the two
outputs, the STATUS pair, the timers and the fuse. It is not a row for each of the 229 parts. For the rest I rely
on the data-sheet notes a helper and the three it started made at the start (maker's text against `design.py`,
part by part). Its flags that are not in the tables of section 1 are the seven in the table below and five more.
The five are not carried over, and I did not check them: the one-shots' timing parts beyond Nexperia's curves and
`WD_CLR`'s slow edge (the best-practices review's LG6), U56's power-up state, that nothing watches `+3V3`, U32's
creepage (the board review's), and the DAC's missing power-on threshold. Of the seven, all but the last, and C8's
dielectric, are in an earlier review, none changes anything, and the first version of this report left them out:

| Part | What the data sheet says against the board (the helper's reading; not recomputed by me) | Known from |
|---|---|---|
| U30, C20 | AMS's sheet names a 22 µF tantalum on the output for stability, and C20 is ceramic. With every tolerance at its bad end `+5V_H` leaves U30 less than its 1.3 V of dropout, so `+3V3_H` can sag by a few tens of mV | round 5 (C20 and its margin table), the best-practices review (PW6), the Dec 23 review (item 4) |
| U50 | Plain 74LVC inputs on optocoupler collectors with 10 kΩ pull-ups: edges of about 85 µs where TI asks for 10 ns/V. Chatter there can only clear the permit latch | the best-practices review (LG4), the Dec 23 review, round 5 |
| L1 | Saturates at 1.65 A against a peak current limit of up to 1.75 A in the buck. Only with the 5 V output overloaded | round 5's margin table |
| C7, C8 | The buck's ripple network: C7 is 1 % under TI's equation for its least value, and C8 is X7R where TI uses C0G | round 5 (C14) for C7; the best-practices review (PW7) for C8's value (100 nF where TI's example has 56 pF); C8's dielectric is in no review I read |
| C34 and the other 10 µF parts | 25 V X5R parts: about 2 µF is left at 12 V, so C34 is a small bulk capacitor on `+12V_L` | the Dec 23 review (BOM report, item 5); round 5 (as an estimate); the best-practices review (S8, at 5 V) |
| The Pico | Erratum E9: on an A2 chip a pad with its input on sources about 120 µA | the best-practices review, round 5 (C2) |
| C82 | 100 nF at U20's output-side supply pin. TI's tables are taken with 1 µF there, and its power-supply section suggests about 10 µF with 100 nF or less. The rail also has C34 and three 1 µF parts, and U20 drives only a 14.7 kΩ divider, so I see no consequence | not raised in the reviews I read; how near C34 sits is the board review's |

Three earlier reviews asked for a scope on `+3V3_H` at bring-up (clean start, no oscillation, a load step). The
kit's step 1 reads TP30 on a meter (3.3 V) and looks at D7, which shows a PS1 that did not start. No step in the
kit or the bench list puts a scope on it, and J2 is unplugged throughout, so an oscillation, a slow start or a sag
under the drivers' load would pass (item 8).

### Item 2. Every IC pin

[`checks/pins.py`](checks/pins.py), [`out/pins.md`](out/pins.md), *measured on the files* against pin tables read
in the makers' sheets. [`checks/netcheck.py`](checks/netcheck.py) first: `design.py`, the schematic netlist and the
board's pads agree on all 688 pins of 229 parts and 130 nets, and round 4 to round 6 is the nine listed changes and
nothing else.

- Of the 85 input pins of fitted ICs, 84 are driven or biased on the board. The other is the Pico's GP16 (pin 21),
  which goes only to the unfitted Ethernet option and has nothing but the RP2350's own pull-down, as reset leaves
  it. Supply pins are on the right rails. No net crosses a barrier outside an isolator, PS1 or PS2.
- U20 matches TI's table (1 IN, 2 and 3 VCCI, 4 GND, 5 and 6 VSS, 7 OUT, 8 VDD); U27 matches (1 VDD, 2 GND,
  3 IN+, 4 IN−, 5 OUT). The DB-25 matches SCANLAB's sheet pin for pin, with pins 7 to 13 and 20 to 25 open.
- Logic levels across domains: every crossing is an isolator powered on both sides by the rail of that side.
- No pin is driven while its chip is unpowered by anything on the board. Two cases come from outside: the head
  driving U38 with the board off (inside the SP3485's −7 to +12 V), and a laser input that pulls up on `GATE_OUT`.
- Notes: GP16 is the one pin above; GP28 is L12; the Pico's pins for IN1, IN2 and IN4 sit
  directly on the permit inputs, so firmware that drove them low would fake two permits (round 5's C2, which I did
  not see cold).

### Item 3. Startup, brownout and shutdown

*Reasoned from the data sheets*, with the gate's part swept in item 7. The table is the cold list's.

| Condition | Gate at J3 | 0-10 V at J3 | Scan-head lines | What the firmware sees |
|---|---|---|---|---|
| USB only | off: U20's output side and U27 unpowered | 0 V | not driven | `LASER_PG` 0, status all ones, ARM refused |
| 24 V only | follows the logic | follows the DAC | frames from boot | normal |
| PS2 dead, or `+12V_L` lost | off | 0 V | frames | `LASER_PG` 0: abort |
| `+5V_L` lost alone | follows `GATE_FINAL`; second channel gone (L1) | near 0 V: the DAC and its reference are off | frames | `LASER_PG` 0: abort within 1 ms |
| PS1 dead, or `+3V3_H` lost | follows the logic: the board cannot see that the head gets no frames | follows the DAC | none | status all ones: stops at the next 1 ms poll |
| `+3V3` lost with `+5V` up | off: U20 locked out | the clamp pulls it to 0 V | static, no clock | nothing: the MCU is off |
| 24 V dip | may be missing below 7.9 V of `+12V_L`; off below 4.7 V | clipped, then 0 V | stop when `+3V3_H` falls | `LASER_PG` 0, status all ones |
| `+3V3` dip to 0.8 to 1.65 V | off: U20 locked out | as above | unknown | the permit latch's state afterward is not on its data sheet; the firmware reboots disarmed |
| J4's field 24 V only (J1 and USB out; added by the retry) | off: nothing on the laser side is powered | 0 V | not driven | nothing: only the field side is live. Its four inputs light their own LEDs and the input optocouplers' LEDs; the transistors sit on an unpowered `+3V3` and feed nothing back |

The row to underline is PS1: the frame watchdog watches the Pico's SYNC pin, not the cable, so only the
firmware's status check ties the gate to the head's link (round 5's C8).

**The board off, with the laser on.** With no supply on the laser side, `GATE_OUT` is held low by R35 (10 kΩ) and
by whatever U27's unpowered output does through R34. TI says U27 holds its output low below its lockout, with no
level and without saying how far down that goes, so with no supply at all I count R35 alone. That is enough for a
laser input that needs current to read high (the sibling unit's 6 mA). Against an input that pulls itself up to
5 V, R35 holds a TTL low (0.8 V) only if the pull-up is above about 52 kΩ (*calculated*). So the whole-machine
review's "An unpowered board holds the gate line low" rests on the laser's input too. Its arrival check A3 (input
open, emission on: does it stay dark?) asks this at first light. One meter reading asks it before any light, and
I have added it to S1: the BNC's open-circuit voltage with the laser's control power on and emission off.

### Item 4. The timing chain

*Calculated* in `limits.py` with 1 % resistors, the X7R parts at 10 % and their full ±15 % over temperature, and the
one-shot's constant at 0.95 to 1.05. The frame watchdog's capacitor is a 5 % C0G of 1 nF, where Nexperia's curve
for the constant rises: I took 1.0 to 1.3 there, and that spread is most of its range.

| Timer | Shortest / nominal / longest | Fed every | Against the firmware and the laser |
|---|---|---|---|
| Frame watchdog U10 | 28.2 / 33.1 / 41.6 µs | 10 µs | one lost frame always passes, four never do |
| Heartbeat watchdog U12 | 3.6 / 5.0 / 6.7 ms | 2 ms | thin when a tick is late (L6) |
| Host heartbeat U51 | 179 / 249 / 334 ms | 20 ms from PR 556's second Pico (50 Hz); 50 ms from the bench kit's Pico, and at the least rate PR 506's wire list allows (20 Hz) | seven lost beats pass on every board at 50 Hz, two at 20 Hz. `design.py`'s note allows 10 Hz, at which one lost beat trips a shortest board |
| Maximum gate time, JP2 open | 71.9 / 100 / 134 ms | | firmware limit 67.77 ms; its default for the board, 75.3 ms, is described there as "the shortest it could be with JP2 open; simulated" |
| Maximum gate time, JP2 fitted | 309 / 430 / 577 ms | | the T3 programs need 292.72 ms |

- My shortest corners sit 4 to 5 % under the firmware's 75.3 ms, and round 5's were lower still (70 ms). The plan to
  measure each board and write its own figure into the limits block is the right one; measure it warm.
- The latch is set only by RESET's edge with every permit true, and cleared directly by any permit going false.
- The maximum gate time bounds one unbroken gate. There is no run-time gate timer in the firmware, so U52 is the
  only thing that ends a stuck request while frames and the heartbeat keep going. L7 is the one thing I would add.
- Gate delay through the new parts: U20 40 ns at most and U27 about 13 ns (data sheets), plus about 30 ns in the
  `GATE_L` divider (my estimate, for 10 pF on the node), against the 20 µs IPG's guide gives. I did not simulate it.

### Item 5. The XY2-100 link and the 0-10 V output

- **Pin-out.** J2 against SCANLAB's public sheet for the hurrySCAN 20 to 30: CLOCK, SYNC, CHAN1, CHAN2 and STATUS on
  the same pins and polarities; the sheet has no ground pin and the board connects none (*document*, *measured on
  the files*).
- **Levels and edges.** An SP3485 at 3.3 V gives 2 V or more into 100 Ω; 2 MHz is far inside its 10 Mbps. Round 5
  found that the firmware samples STATUS 87 ns after CLK rises: 3 ns from the bit's edge with a fast head and a
  short cable, and 14 ns plus the head's delay with typical parts (C18). I had the outgoing timing right and did
  not check the return path cold.
- **Termination and cable.** R20 terminates STATUS (L9). The outgoing pairs rely on the head's own termination,
  which is not public for a 2003 head. PR 506 has no cable row for J2; PR 294 names a cable class and no part.
- **0-10 V.** Gain 4.010, full scale 10.025 V, 1.00 V of headroom at the lowest `+12V_L`. R29 outside the loop costs
  0.5 % into 10 kΩ. With the clamp on and the DAC at full scale the output is 70 mV with Q1 at 7 Ω (the bench list
  has 0.08 V with 7.5 Ω; JSCJ's sheet gives both, as an on-resistance and as an on-voltage). Settling is about
  10 µs (the DAC's own; R26 and C43 after it are 1 µs) against the guide's 100 µs. IPG's guide gives 1 to 10 V for
  10 to 100 % on the generic interface; this unit's DA-15 is not documented in the repo.

### Item 6. Off-board loads

What each connector meets, from PR 506, PR 500 and PR 294 as read by a helper and the helpers it started
(section 6). The rows for J1, J4 and J9 I read again myself on PR 506's wire list, cable list and tables:

| Connector | Far end as drawn | Not drawn or not bought |
|---|---|---|
| J1 | the cabinet's 24 V control supply (10 A), 1.4 m of 20 AWG, no fuse in this feed, not cut by the E-stop | the fuse (S2) |
| J2 | the head's DIGITAL IN | no cable row in PR 506; the head's ±15 V supply is separate and its 0 V has no drawn bond (L11) |
| J3 | the laser's BNC and DA-15 | no cable row; the harness waits for the laser's unboxing (S1) |
| J4 pin 1 | the trace O₂ analyzer's alarm relay | the contact's form and setting are open until the analyzer arrives |
| J4 pin 2 | a tap on valve G-04's coil | the diode (S3) |
| J4 pin 3 | the safety relay's auxiliary transistor output, on one node with K3's coil, the Pi's optocoupler and, as an option, the door-sign relay | read by the firmware only. No diode is drawn across those coils either, but K3's 9 mA can put at most 42 V across R43, and 30 mA of coils 141 V, against 200 V (*calculated*, [`out/offboard.md`](out/offboard.md) part 2b). The valve on IN2 is six to ten times over (S3) |
| J4 pin 4 | the host's heartbeat. PR 506 draws a USB GPIO adapter on the Pi, 20 Hz or more, and leaves its choice open; PR 556 uses a second Pico, 3.3 V at 50 Hz, on a lease from the host | which of the two it is. Neither has a row of its own on a parts list: PR 556's host-beat README says the purchase list needs one more Pico and a USB lead (and a hub), and PR 556's `parts.csv` row L5p buys three bare Pico 2 boards for the bench kit |
| J4 pin 5 | the cabinet's 0 V, the same terminal as J1's | so the FIELD barrier is bridged at the cabinet by design |
| J9 | nothing | the button, its cable and its cutout (S4) |
| USB | the Pi 5 | not in PR 506's cable list |

Hot plugging: J1 is covered in item 1. J2's pairs each have an SM712. J3's two outputs have a TVS each and a
series resistor. Cable faults are L9 and L10. PR 500 does not credit this board with any safety function: the
safety relay opens the laser's own interlock loops.

### Item 7. The laser gate at every supply voltage

[`checks/gate_supply.py`](checks/gate_supply.py), [`out/gate_supply.md`](out/gate_supply.md), *calculated*. It takes
`+3V3`, `+12V_L` and `+5V_L` as three independent voltages from 0 V to full, so a slow rise, a stall, a fall and
each supply lost alone are all single points. A chip outside its guaranteed range is given the worst output it can
physically make. The wiring is asserted from `design.py` first.

- **No request, every part good: the gate could be high at 0 of 1,091,496 points,** armed or not. The same with
  U20's input judged against its falling threshold (a gate that was on a moment before): 0.
- The two margins behind it: U20's input reaches 1.36 V at most while the 74LVC logic is below its 1.65 V and so
  unknown, against 1.6 V to turn on (and U20 ignores its input below 2.35 V of `+3V3` in any case); U27's pin 3
  reaches 0.68 V at most while U20 is locked out or unpowered, against 1.0 V. (My first summary gave the first
  margin as 0.28 V; that was the sweep's last grid point. It is 0.24 V.)
- A real request, armed, is promised from 2.85 V of `+3V3` and 7.9 V of `+12V_L` upward.
- One part failed, no request: R31 shorted and R33 open are the two that could let the gate on, on paper. Both rest
  on TI's 2.1 V, which is measured with 200 mA pushed into the output; nothing here pushes current into it.
- Two planted errors: R33 as 47 kΩ gave 669,964 points and a failing exit code. R12 as 0 Ω gave none, because
  U20's own lockout still covers it: the input divider is a second line, as designed.

What it rests on, none of which I could test: TI's 2.1 V is a DC figure; U27's 1.0 V and 2.4 V are tabled at 12 V
and described as independent of its supply; U27's output is "held low" below its lockout with no level given; U20's
input levels are tabled at 3.3 V and 5 V of `+3V3` (its recommended range starts at 3.0 V) and I use them down to
2.35 V; 74LVC logic does what its table says from 1.65 V. And one reading: a U20 or U27 anywhere inside its lockout
band is taken as locked out or working, whichever is worse, which is what TI's logic tables say. Section 3 gives
the counts under a stricter reading. Fast edges are in section 5.

### Item 8. Bring-up

Could a person with a bench supply, a meter and a scope prove every protective function on each board before a
laser is connected? **Nearly.** With PR 649's kit and `ROUNDS.md`'s bench list, each protective function has a
test, with these exceptions:

- **Cannot be tested with those tools:** the isolation barriers' withstand, and the fuse and surge parts beyond
  their presence.
- **Can be, but no list has the step:** J2's link (B-1), a scope on the head-side supply, the maximum gate time
  with JP2 fitted (B-3), reverse polarity at J1, and a meter across the head's and the field's barriers.
- **In the bench list, but neither firmware can run it:** the set-point clamp against a full-scale DAC, and with it
  any reading of the 0-10 V output above 0 V (B-2). It needs one test command in the firmware.

The bench list already has the tests my cold list called missing.

| Protective function | Proved by | Left over |
|---|---|---|
| Frame and heartbeat watchdogs | kit steps 9a, 9b | |
| Permits P1 and P2, the latch | kit steps 2, 4, 6, 7, 8b | the latch through J9 (a wire across it would do) |
| Maximum gate time | kit step 8 | **JP2 fitted: in no list (B-3)** |
| No gate without a request; MCU in reset | kit steps 1, 3, 4, 10, 11; bench step 7a | |
| U20's lockouts, both sides | bench steps 1, 2, 3a, 3b | needs the Pico's regulator switched off at pin 37 |
| The arm path alone | bench step 7b | needs a 470 Ω resistor soldered on, and off again |
| The two dividers | bench steps 7b and 8, as ratios | a good U20 reads about 0 V when locked out, so TI's 2.1 V itself can't be provoked |
| `LASER_PG` | bench step 4 | |
| The set-point clamp, and the 0-10 V output at all | the bench list's rule for every run with no request (AOUT under 0.15 V whenever ARM is low and `+5V_L` is 4.6 V or more), and step 7b, "if the firmware can set the DAC while disarmed" | with the DAC at 0 the rule passes whether the clamp holds or not (it does find a bridge that puts `NARM` on the op-amp's input). **Neither firmware can set the DAC while disarmed: the kit never writes it and PR 556's sends 0 outside a list. Needs one test command (B-2)** |
| J2's drivers and receiver, and the head-side supply | the supply only, as a DC value: the kit's step 1 reads TP30 on a meter and looks at D7, so a PS1 that did not start (L8) shows there. The pairs carry frames with J2 unplugged; nothing loads or scopes them | **a scope on each pair and on TP30, and a plug that loops CLK back to STATUS (B-1)** |
| Reverse polarity at J1 | none | a bench supply reversed at 0.05 A, board out of its box |
| The isolation barriers | bench step 0, as "open on a meter", for the laser barrier only (TP3 to TP45) | the head's and the field's barriers have no step; **withstand can't be tested with these tools;** PS1 is rated 1000 VDC |
| Fuse and surge parts | by eye | **presence only** |
| U22's temperature in the closed box (a margin, not a protective function) | none. Bench step 6 records the supplies cold and after 30 minutes with J3 unplugged: that shows a U22 that has shut down, not how near it is, and it does not say the box is closed | a thermocouple, 30 minutes armed with the gate on |

Also not testable until they arrive: anything about the laser's and the head's own inputs.

## 3. Round 4's gate against round 6's

[`checks/gate_compare.py`](checks/gate_compare.py), [`out/gate_compare.md`](out/gate_compare.md), *calculated*:
round 4's gate from `round4/design.py` and round 6's from `round6/design.py`, under the same rules and on the same
grid. Counts are supply points where the gate **could** be high; they are not probabilities. "U22 working" keeps
only the `+5V_L` values a working 78L05 can hold for that `+12V_L`.

| Case | Round 4 | Round 4, U22 working | Round 6 | Round 6, U22 working |
|---|---|---|---|---|
| No request, every part good, armed or not | 256,498 of 545,748 | 19,701 of 75,409 | 0 | 0 |
| No request, the arm optocoupler's output stuck low | 256,498 of 545,748 | 19,701 of 75,409 | 0 | 0 |
| Request path high with ARM low (a logic-side fault), `+3V3` at 3.3 V | 3,106 of 7,476 | 165 of 1,033 | 3,990 of 7,476 | 88 of 1,033 |

"Armed or not" is one row because round 4's count is the same either way: with `+3V3` under 1.65 V the gate that
makes ARM is itself unspecified, so "not armed" cannot be promised there. (Until the second sweep showed it, my
not-armed row took the firmware's intent at its word and read 226,738. That number was posted on the pull request
and is corrected here.)

### What round 6 adds

1. **An off state that is on a data sheet at every supply.** Round 4's two optocouplers are specified at 2.7 to
   3.6 V and 4.5 to 5.5 V of `+5V_L` only, while U27 can be awake from 3.45 V of `+12V_L` up. Round 6's U20 holds
   its output low below either lockout and with either side unpowered. That is the first row.
2. **The request and arm paths no longer share a supply.** In round 4 both optocouplers hang on `+5V_L`, so one
   regulator (U22, the part with the least thermal margin) can upset both at once. In round 6 the request path is
   on `+3V3` and `+12V_L` and only the arm path is on `+5V_L`. That is the second row: with the arm path stuck
   "armed", round 6 still has no point.
3. **A lockout on the logic side.** Below 2.35 V of `+3V3` U20 ignores its input, so the band where the 74LVC logic
   is unspecified cannot reach the laser side, and the divider at its input is a second line. Round 4's optocoupler
   LED takes whatever U57 puts out: its count includes `+3V3` from 1.05 to 1.6 V with the laser side fully up,
   where both LEDs may light.
4. **Armed with no request, U27's pin 3 is held low by a driven output.** In round 4 its two inputs track the same
   `+5V_L` and the result depends on their thresholds matching (round 5's C3).
5. A cooler U22: one optocoupler and 5 mA fewer on `+5V_L`. (*Calculated*: 160 mW typical; round 5 gave 0.23 W
   for round 4.)
6. From the makers' sheets, not checked by me beyond reading them: 100 kV/µs of common-mode immunity on the request
   path against 10 kV/µs.

### What round 6 gives up

1. **The gate forced off when `+5V_L` is down.** In round 4, U27's pin 3 is pulled up to `+5V_L`, so with `+5V_L`
   under about 1 V nothing can turn the gate on. In round 6 a low `NARM` reads as armed. Point by point in the last
   row: round 6 could pass the gate and round 4 could not at 1,140 points (`+12V_L` 4.7 V and up, `+5V_L` 0 to
   0.9 V); round 4 could and round 6 could not at 256 (`+12V_L` 3.5 to 4.6 V). From 1.0 to 2.6 V and from 3.7 to
   4.4 V of `+5V_L` neither board promises to block it; from 2.7 to 3.6 V and from 4.5 V up both do. It takes two
   things at once: `+5V_L` down, and a fault that raises the request without ARM (U57 or U20 failed high, or U20's
   pins 1 and 2 bridged). `LASER_PG` reads 0 below about 2 V of `+5V_L`, D8 goes dark, and the firmware aborts.
2. The set-point clamp is lifted in the same state, as it already was in round 4.
3. `NARM` now sits on U27's pin 4, which has its own pull-up to `+12V_L`: with R32 open that puts up to 13.6 V
   on U21's 7 V output. It reads "not armed".
4. A real request is promised only from about 7.9 V of `+12V_L` (L3), where round 4 promised it from 4.7 V with
   `+5V_L` inside one of its optocouplers' two ranges (the second sweep's figure). This is not a protection, and
   the rail is 11.0 V or more in use.
5. From `ROUNDS.md`, not checked by me: one new dangerous solder bridge (U20's pins 1 and 2) for two that go, about
   25 ns more gate delay, and a part with 130 in stock and no second source for its footprint.

### A second, independent way

A helper worked the same comparison out from the two `design.py` files and the makers' data-sheet text alone. It
did not see this folder, my code or my results, and it wrote its own model and sweep on the same grid. Its script,
output, notes and report are in [`second/`](second/); the copy of its script there, run again, gives a
`results.json` identical to its own.

| Quantity | My sweep | The second sweep |
|---|---|---|
| Round 6, no request, every part good | 0 of 545,748 | 0 of 545,748 |
| Round 4, the same | 256,498 | 252,260 |
| Round 4, the same, with U22 at exactly 1.7 V of dropout | not run | 8,003 of 39,055 |
| Most `GATE_L` can reach with U20 locked out (U27 reads low up to 1.0 V) | 0.68 V | 0.68 V |
| Most U20's input can reach with `+3V3` under 1.65 V (U20 is then locked out) | 1.36 V | 1.31 V at 1.60 V, its last grid point |
| A stuck request with ARM low, at 3.3 V of `+3V3`: round 6 | 3,990 | 3,990 |
| The same: round 4 | 3,106 | 2,980 |
| Of those, where round 4 would block and round 6 would not (`+5V_L` under about 1 V) | 1,140 | 1,254 |
| A real request promised from, round 6 | 7.9 V of `+12V_L` | 8.0 V |

The differences are conventions: whether a value exactly on a threshold counts, and 0.9 V or 1.0 V for the least an
optocoupler's LED needs. The second sweep's two lists, what each round has that the other lacks, name three things and
one, and all four are in mine above (items 1 to 3 of what round 6 adds, item 1 of what it gives up).

**A stricter reading, which neither of us adopted, and what it would change.** TI tables U20's levels at 3.3 V or
5 V of `+3V3` and 12 V of `+12V_L`, and recommends 3.0 V and 6.0 V as the least; for U27 it recommends 4.5 V. Each
lockout can sit lower: the lowest falling thresholds are 2.35 V, 4.7 V and 3.45 V (the lowest rising ones 2.55 V,
5.0 V and 3.70 V). Between a lockout and the recommended minimum, TI gives the logic (held low while locked out;
following its input once released), and that is what both sweeps use. If a chip in that band were instead treated
as unspecified, output anywhere, round 6 would have points too:

| No request, every part good | Round 4 | Round 6, not armed | Round 6, armed |
|---|---|---|---|
| As above | 256,498 | 0 | 0 |
| U20 unspecified from 2.35 to 3.0 V and from 4.7 to 6.0 V: mine | 256,498 | 82,014 | 124,044 |
| The same: the second sweep | 252,260 | 82,488 | 119,541 |
| And U27 unspecified from 3.45 to 4.5 V: mine | 269,837 | 111,579 | 153,609 |
| The same: the second sweep | 266,131 | 112,053 | 149,106 |

- With U20 alone read that way, round 6's points are in two bands and nowhere else: `+12V_L` from 4.7 to 5.9 V, or
  `+3V3` from 2.35 to 2.95 V with `+12V_L` at 6.0 V or more. With U27 read that way too there is a third: `+12V_L`
  from 3.5 to 4.4 V. Round 4 still has 1.8 to 3.1 times as many.
- I did not adopt it because TI's recommended minimums sit at the top of the lockout bands (6.0 V against 5.9 V,
  3.0 V against 2.85 V). Inside a band a part is either still locked out or already released, and TI's text says
  what it does in each state. TI describes the lockout's fast response as "designed to ensure safe operation
  during VCCI or VDD brownouts". Lite-On says nothing at all about a 6N137S between 3.6 and 4.5 V.
- The bench list already stops inside all three bands on every board (steps 1 and 2 at 3.5 and 4.0 V and at 5.0
  and 5.5 V of `+12V_L`; step 3b at 2.8, 2.6 and 2.4 V of `+3V3`), at room temperature. It drops round 4's warm
  run on the ground that U20 is specified at every supply. Anyone who prefers the stricter reading should repeat
  those stops once warm, on one board. I rate that later.

### Which board leaves the machine safer

**Round 6.** What it removes can happen with every part good, at supply voltages the board passes through on every
power cycle, and in round 4 it is settled only by a bench test on each board. What it gives up needs two independent
faults and is announced by `LASER_PG`.

### The smallest fix for what is lost

- **For this order: none on the board.** Bench step 4 (`+5V_L` lost alone) shows the state, and the firmware
  already refuses to arm and aborts on `LASER_PG`.
- **For a later round, the fix that holds on paper** is `ROUNDS.md`'s: Q2 back, with an inverter after U20, so
  that U27's pin 3 again needs `+5V_L`.
- **A smaller one that holds in practice but not on paper:** feed `NARM`'s pull-up from `+12V_L` through a divider
  (R32 as 2.2 kΩ to `+12V_L` and one new 1.5 kΩ to `GND_L`: 4.5 to 5.5 V on `NARM` over the rail's range, 5.5 mA
  for U21 to sink). Then `NARM` is high whenever U27 is alive, with `+5V_L` present or not, and the clamp holds too,
  which round 4 did not have. It rests on an unpowered 6N137S output not conducting, which Lite-On does not state,
  so by this review's rule ("where a data sheet is silent, assume the worst") it does not count. It also takes
  5 mA off U22.

## 4. Compared with the earlier reviews

Read after the cold list was pushed: `ROUNDS.md`, round 6's `README.md`, `part-checks/REPORT.md`,
`circuit-checks/README.md` and both adversarial circuit reports, round 5's circuit review, and the gate and
whole-machine reviews' findings and change lists.

### New, known, missed

- **New from me, all later:** the two gates on one grid under one set of rules (section 3), with the exact reach of
  what round 6 gives up; the smaller fix for it and why it does not count; L7's short on-times; the
  open-circuit reading at the laser's gate input, which asks before first light what the whole-machine review's
  A3 asks at first light (item 3); and the sum for IN3's node, which comes out inside R43's rating (item 6).
- **Known already:** every other finding of my cold list. The tables in section 1 give the earlier finding for
  each, with one exception: cold entry 6 (U52's B and CLR on one net is not a row of Nexperia's function table) has
  no row. The best-practices review settled it from Nexperia's logic symbol, and the kit's step 8 shows it. Cold
  entries 1, 13, 19, 20 and 22 are results, not findings; they are items 7, 3, 5, 5 and 8 of section 2.
- **Missed by me cold, found by earlier reviews:** S2 (swapped J1), S3 (the coil), round 5's C2 (the Pico's pins on
  the permit inputs), C17 (the XY lines' levels with the Pico in reset), C18 (the STATUS sample point), C25 (the
  firmware arms while the laser side ramps) and C26 (the head feeding `+3V3_H` backward). I also made no
  solder-fault list, so round 6's new bridge at U20's pins 1 and 2 is theirs. And my limits check left out what
  each isolated module must charge at start until a last pass at 11:20 UTC: the Dec 23 review already had PS1's
  (L8).
- **Two things of mine were wrong.** My first sweep listed "U20's pins 7 and 8 bridged: gate on whenever armed".
  It is not a level question: U20's own output stage then loads PS2, and `ROUNDS.md` rates it fail-safe for the
  gate. The row is gone from `gate_supply.py` and the reason is in its output. And my not-armed count for round 4
  was 226,738: with `+3V3` under 1.65 V, ARM cannot be promised low, and the count is 256,498 (section 3). The
  second sweep showed it.

### Numbers side by side

| Quantity | Mine | Earlier |
|---|---|---|
| Gate with no request, every part good | 0 of 1,091,496 static points | 0 of 10,218 transient runs (round 6) |
| `GATE_L` with U20 locked out | 0.68 V with 1 % parts | 0.66 to 0.67 V |
| U20's input from a 1.65 V rail | 1.36 V | 1.34 V |
| U20's input from a real request at 3.135 V | 2.45 V | 2.46 V |
| `GATE_L` at the lowest `+12V_L` | 3.41 V at 11.03 V | 3.47 V at 11.0 V |
| `+12V_L` | 11.03 to 13.57 V | 11.0 to 13.5 V |
| Frame watchdog | 28.2 to 41.6 µs | 26.9 to 37.4 µs (round 5); the kit passes up to 40 µs |
| Heartbeat watchdog | 3.6 to 6.7 ms | 3.64 to 6.19 ms |
| Host heartbeat | 179 to 334 ms | 169 to 324 ms |
| Maximum gate time, JP2 open; fitted | 71.9 to 134 ms; 309 to 577 ms | 70 to 126 ms; 300 to 543 ms |
| Coil kick on R42 | 1.2 to 2.1 kV closed form, 0.7 to 2.0 kV simulated with the cable's capacitance; 3 to 97 mJ | 1.7 to 2.0 kV, 3 to 97 mJ (round 5, simulated) |

The timer corners differ by what each of us took for the capacitor and for the one-shot's constant K. X7R
capacitor: mine 0.765 to 1.265 (10 % tolerance times the full ±15 % over temperature); round 5's 0.795 to 1.144
(10 %, about 5 % from 15 to 70 °C, and 7 % of aging on the low side). K: mine 0.95 to 1.05; round 5's 1.00 ± 7 % for
the heartbeat and 0.99 ± 10 % for the other two. For the frame watchdog's 1 nF, mine is 1.0 to 1.3 and round 5's
1.06 ± 10 %, both read off Nexperia's curve. Nexperia's table gives 1.05 times the typical at most at 100 nF and
1.10 at 10 nF (10 kΩ), its formula has K = 1 above 10 nF, and it gives no minimum.

### Earlier conclusions I think are wrong

None that matters to the order. Three small ones, then two that say more than their sources do:

- `design.py`'s notes on PS1 and PS2 still say "1.5 kVDC". For the part JLCPCB fits as PS1 it is 1000 VDC (L8).
- The firmware's default `board_gate_max`, 75.3 ms, is described as the shortest a board could be. Mine is 71.9 ms
  and round 5's 70 ms. The per-board measurement makes it moot.
- The bring-up kit's 40 µs limit in step 9a is inside my longest corner for U10 (41.6 µs). A board that reads 40
  to 42 µs there is slow, not broken.
- The whole-machine review's "An unpowered board holds the gate line low" holds for a laser input that needs
  current, not for one that pulls up (item 3). Nobody knows yet which this laser has.
- The bench list's "U20's output is specified at every supply" is right for the logic. TI's tables of levels are
  at 3.3 V or 5 V and 12 V, and its recommended range starts at 3.0 V and 6.0 V (section 3, the stricter reading).
  The bench list's own stops cover the gap at room temperature.

### Earlier conclusions I checked my own way and agree with

- The gate cannot come on without a request at any supply (theirs transient, mine static).
- No. 25's level, later.
- Round 6 is not worse than round 4 for a Pico running below 3.135 V.
- The bench list's own numbers where I recomputed them: 2.61 V at `GATE_IN` with step 7b's 470 Ω, the 0.309 to
  0.324 and 0.806 to 0.823 ratios, and about 0.08 V at AOUT with the clamp on (70 mV if Q1 is taken at 7 Ω).
- Round 5's four should-fix items and their levels.

## 5. What I could not check

- **Fast edges.** My sweep is static. I ran no transient simulation of U20 and U27 (no maker's models here), so
  the sub-microsecond behavior on a supply edge rests on TI's text and on round 6's own supply study, which I read
  and did not rerun. Its open case ("group U", up to 1.15 µs of gate) I can neither confirm nor rule out.
- **The laser's inputs and the head's receivers.** Neither is documented for these units.
- **The solder-fault list, the thermal model, the crosstalk model and the gate-delay simulation.** Not redone.
- **The firmware.** Read, not run. The hold times in L6 are its authors' notes.
- **PRs 506, 500, 649 and 294.** Read through helpers' notes (section 6) with file and line references. I checked
  PR 506's wire list and cable tables myself for what S2, S3 and S4 rest on; I did not read those branches end to
  end.
- **Mechanical keying of the plugs.** Pitch and pin count only.
- **Anything on hardware.**

## 6. How this was done

| File | What it does |
|---|---|
| [`COLD-FINDINGS.md`](COLD-FINDINGS.md) | The cold list, pushed at 09:21 UTC before any earlier review was opened |
| [`checks/sexp.py`](checks/sexp.py), [`checks/netcheck.py`](checks/netcheck.py) | My own reader for KiCad files; `design.py` against the netlist against the board, and round 4 against round 6 |
| [`checks/pins.py`](checks/pins.py) | Every IC pin against pin tables typed in from the makers' sheets |
| [`checks/limits.py`](checks/limits.py) | Rails, levels, power, timers, fuse energy |
| [`checks/gate_supply.py`](checks/gate_supply.py) | Round 6's gate at every supply voltage |
| [`checks/gate_compare.py`](checks/gate_compare.py) | Round 4's gate beside round 6's |
| [`checks/offboard.py`](checks/offboard.py) | The swapped J1, the coil, the laser's input, the heartbeat |
| [`checks/spice_offboard.py`](checks/spice_offboard.py) | The coil and the laser's input again, in ngspice 45.2 |
| [`out/`](out/) | Each script's output |
| [`second/`](second/) | The gate comparison a second way: a helper's own model and sweep, with its output, notes and report |

Run any of them with `python3 -B checks/<name>.py` from this folder. They read `round4/` and `round6/` and only print;
`--md FILE` (`--json FILE` for `netcheck.py`) also writes the output, which is how the files in `out/` were made.
`spice_offboard.py` needs ngspice and writes its decks to a temporary folder. `python3 -B second/gate_sweep.py`
writes `second/results.json`. None of the repo's own check scripts was run.

- **Planted errors.** `netcheck.py` caught U27's pins 3 and 4 swapped and U10 on a wrong rail; `pins.py` caught the
  wrong rail; `gate_supply.py` caught R33 as 47 kΩ. All on copies under `/tmp`.
- **Data sheets** were downloaded from the makers or from LCSC's part pages and read as text. They are not in the
  repository.
- **Order of reading.** Cold: `round6/design.py`, `design/spec.md`, the data sheets and notes on PR 556's firmware.
  Two things I could not avoid seeing first: the PR thread's earlier comments, and `design.py`'s own comments.
- **Helpers.** Two at a time was the rule. My first two started five helpers of their own (three and two), so seven
  ran at once for about 18 minutes against the cap of two. Two of the five finished at 09:05 UTC and I stopped the
  other three at 09:06 UTC. One read the data sheets and one read the five PRs for what each connector meets, each
  with the helpers it had started. The red flags carried into this report were checked against the earlier
  reviews: all but two were known (C82 and C8's dielectric, item 1). The data-sheet helper listed 22; those that
  bear on a limit are in section 1's tables, in item 1's last table, or under the item of section 2 they belong
  to, except the five named in item 1 as not carried over. Later, never more than two at once: one wrote the
  second sweep ([`second/`](second/)), one checked this report against its sources, line by line, and one checked
  the changes made after that (below).
- **That fact-check** found 34 things to correct: 5 wrong, 7 not supported by the source named, 22 imprecise. None
  changes a finding, a level or the verdict, and all are corrected in this file. The ones that were numbers or
  labels: U22's typical dissipation is 160 mW, not 178 mW (I had taken 3.5 mA for its own current where UMW gives 2
  mA typical), which also moves PS2's least load from 17 to 16 mA and the top of `+12V_L` from 13.55 to 13.57 V;
  [`out/limits.md`](out/limits.md) had 40 rows, not "about 55" (42 since the last pass); L4's earlier finding is in
  round 6's adversarial pass 1, not round 5; L7's is the best-practices review's LG6 and the whole-machine review's
  B4; L11 was marked calculated and is suspected; R20 was listed as a fault case and is steady operation; the
  bring-up answer said "except five" and miscounted; and one cell of [`out/gate_supply.md`](out/gate_supply.md) said
  an open R32 shows at once, where it is latent. The cold list is left as pushed, with a dated note for the first of
  these.
- **One error after that fact-check, mine, caught within ten minutes.** At 11:21 and 11:26 UTC I pushed text and
  two commit messages (`2661642c`, `ea97af68`) saying that no bench step reads the head-side supply at TP30. The kit's step 1 does, on a
  meter. I had searched an older copy of the checklist. What stands is narrower: nothing scopes or loads that
  supply. Corrected at 11:28 UTC.
- **The check of the changes made after the fact-check** (`5eebb576` to `1ae3dd17`) found 19 more: 4 wrong, 2 not
  supported, 13 imprecise. None changes a finding, a level or the verdict. The session that wrote this report ran
  out of allowance at 12:25 UTC, three minutes after that check finished; a retry read each point against its
  source and applied all 19. The wrong ones: [`out/gate_compare.md`](out/gate_compare.md) still listed two bench
  stops that fall outside the bands they were said to test (6.0 V and 3.0 V), and still said TI tables its levels
  only from the recommended minimums up; the helper count above (seven ran at once, not five); the error just above
  was in two commit messages, not one; and this section said every helper flag was known, where C82 was not. The
  rest: the five data-sheet flags not carried over (item 1), the sources for C7, C8 and C34, K3's part in PR 506,
  Nexperia's K, and smaller wording. Counts in `out/` are unchanged on rerun.
- **The retry's own check of what the verdict rests on**, by hand from `round6/design.py` and TI's text, without the
  scripts above. U20's pins against TI's DWV table (1 IN, 2 and 3 VCCI, 4 GND, 5 and 6 VSS, 7 OUT, 8 VDD) and
  U27's against its DBV table (1 VDD, 2 GND, 3 IN+, 4 IN−, 5 OUT): both as drawn. TI's rows: U20's VINH 1.6 to 2.0 V,
  VINL 0.8 to 1.25 V, VOAPD 2.1 V at most, input-side lockout 2.35 to 2.85 V; U27's VIN_H 2.4 V at most, VIN_L
  1.0 V at least, "OUT held LOW if IN- is unbiased or floating". With 1 % resistors: U20's input from a 74LVC
  output at 1.65 V is 1.36 V at most (needs 1.6 V; U20 is locked out there anyway); `GATE_L` from a locked-out U20
  is 0.68 V at most (needs 1.0 V); a real request at 3.135 V of `+3V3` gives at least 2.42 V at U20's input,
  allowing 0.15 V of drop in U57 and the pull-down inside U20 at TI's typical 200 kΩ (2.35 V at a quarter of
  that; needs 2.0 V); and 11.0 V of `+12V_L` gives at least 3.47 V on `GATE_L` from the resistors alone, about
  3.4 V with U27's own input current (needs 2.4 V). These agree with section 2 within 0.06 V, and nothing in
  the check changes the verdict.

**Order round 6 as it is.** From the circuit's side nothing needs to change first; the laser's input must be
measured before J3 is plugged into it, and the bench list in `ROUNDS.md` run on every board before that.
