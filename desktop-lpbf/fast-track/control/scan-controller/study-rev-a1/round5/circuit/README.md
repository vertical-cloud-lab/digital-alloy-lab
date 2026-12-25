# Fresh review of round 4, 2 of 2: the circuit, in the machine it goes into

Issue 551, 2026-12-25. I had not worked on this board. The job was to find the reason it would fail, misbehave or
damage something once wired into FT-1, before it is ordered. Review 1 of 2 (the layout and the order files) is in
[`../board/`](../board/).

**Answer: order round 4 as it is.** I found no must-fix, and nothing I found needs a change to the board or its
order files. Four should-fix items stand. Three are fixed off the board: in the wiring plan, the enclosure and the
bring-up text. The fourth is the earlier reviews' B1, the dark gate optocoupler: it concerns two parts on the
board, it has no designed fix, and only a measurement settles it. I missed it in my cold list. All four belong
before the board is wired into the machine or a laser is connected to it (section 1).

On one point this answer differs from `ROUNDS.md`: it would rather sweep 20 loose optocouplers before ordering. I
would not hold the order for that sweep, and say why under the should-fix table. That choice is a trade of time
against a possible rework, and it is the reader's to make.

The ratings are `ROUNDS.md`'s: **must-fix** if the board could fail, hurt someone, damage the laser or scan head, or
be refused by the assembler; **should-fix** if it would cost a day or more on the bench or a respin; **later** for
everything else.

**Labels.** Every number says where it comes from: *measured on the files* (read from `design.py`, the netlist, the
board file or another PR's files by my own scripts), *data sheet*, *document* (a public interface document),
*calculated*, *simulated*, *estimate*, or *suspected* (a mechanism I can argue but have not shown). Nothing in this
review was measured on hardware: no board exists yet.

## Contents

1. [Findings](#1-findings)
2. [The seven things to look at](#2-the-seven-things-to-look-at)
3. [Compared with the earlier reviews](#3-compared-with-the-earlier-reviews)
4. [What I checked and found right](#4-what-i-checked-and-found-right)
5. [What I could not check](#5-what-i-could-not-check)
6. [How this was done](#6-how-this-was-done)
7. [Checked again by the retry](#7-checked-again-by-the-retry-1747-to-1755-utc)

## 1. Findings

### Must-fix

None.

### Should-fix: four, none needing a board change before the order

| | Place | What goes wrong | How I know | Smallest fix | Second, independent confirmation | New or known |
|---|---|---|---|---|---|---|
| **C1** | J1, R37, the Pico's USB ground; PR 506 wires 200 and 201 (X4:31, X4:32) | With J1's two wires swapped in the installed machine, +24 V lands on the board's `GND`. R37 (0 Ω) ties `GND` to the box and PE, and the USB cable ties it to the Pi's ground, which PR 506 ties to the cabinet's 0 V. That is a short of the cabinet's 24 V supply through the board, and the current leaves the box by whatever bonds it to PE: the strap the installed review asks for, and the DB-25 cable's shield and the head's housing. F1 and D1 sit in the + leg only, so neither is in the loop, and PR 506 has no DC fuse in this feed. R37, an 0805 jumper rated about 2 A, carries 7 to 15 A and the USB ground the rest, up to 5 A; if R37 opens, the USB ground (a contact rated about 1.8 A) carries all 11 to 15 A, for 2 s or more at a time and again each time the supply recovers. Meanwhile the cabinet's 24 V is collapsed for everything else on it. On a floating bench supply the same swap is harmless, which is why it looks safe. | *Measured on the files*: J1 pin 2 is `GND`, R37 joins `GND` to `CHASSIS_E`, the Pico's ground pins are `GND` (board file); PR 506's 0 V bond to PE and the Pi's ground on 0 V (`make_wiring.py`). *Calculated*: common path 0.094 Ω, R37's branch 0.039 Ω, the USB branch 0.082 Ω, from the feed's length and gauge with *estimates* for the cabinet's wires, the PE strap and the USB cable. Those give R37 68 % of the current; the installed review's model of the same paths in normal use gives the strap far more (85 to 88 % against 3 % in the USB cable), hence 7 to 15 A. Either way the loop is well under 1 Ω, so the supply's own limit, 11 to 15 A, sets the total. *Data sheet*: Mean Well SDR-240-24, 10 A rated; from 110 to 150 % of rated power it runs for more than 3 s and then shuts down, above 150 % it limits its current and may shut down after 2 s, and in both cases it recovers by itself. | No board change. PR 506: a fused terminal, 1 to 2 A, in the + feed at X4:31. Bring-up: before J1 is first plugged in the machine, a meter on the plug (pin 1 positive against pin 2, pin 2 at 0 V against PE). | First found by reading `design.py` and PR 506 ([`COLD-FINDINGS.md`](COLD-FINDINGS.md), C1). Confirmed from the board file's own copper and pads, which is a separate description of the circuit, and with the supply's data sheet: [`checks/j1_reversed.py`](checks/j1_reversed.py). | **New.** The earlier reviews call a reversed J1 harmless (section 3.3). |
| **C15** | J4 pin 2, R42, D52; PR 506 X3:22 and X4:28, relay KA4, valve G-04 | IN2 is wired onto the + terminal of G-04's 24 VDC coil, and the wiring plan names no diode across that coil. When KA4 opens, the coil's current goes through the board's input: D52 conducts and R42 (4.7 kΩ, 1206) takes 0.4 to 2 kV for 0.05 to 1 ms and 3 to 97 mJ, at every switch-off. R42 is rated 200 V (LCSC's part record for C17936, UNI-ROYAL 1206W4F4701T5E; its overload rating, typically twice that, was not read). The likely end is R42 drifting or opening, which fails toward "no permit", plus kilovolt edges on a cable that also carries the O₂ permit and the heartbeat. | *Measured on the files*: PR 506 wire 524 and its valve tables. *Simulated* in ngspice over 0.1 to 1 H: clean opening 1.7 to 2.0 kV, arcing contact 376 V, with a diode 2.9 V. The coil's 0.44 A and its inductance are *estimates*. | No board change. A diode (1N4007 class) across G-04's coil at its lever splice, cathode to + (the whole-machine review's W4), before the valve is first switched with J4 plugged. | The simulation's energy agrees with the closed form (½LI² shared by the two resistances) within 0.4 %: [`checks/in2_coil_kick.py`](checks/in2_coil_kick.py). Two earlier reviews found the missing diode on their own. | **Known** as W4, with a conclusion I dispute: "The input survives it" (section 3.3). |
| **C16** | SW2 and J9; the enclosure; PR 506; PR 556's supervisor | The permit latch needs a RESET press after every permit loss: each power-up, each time the O₂ relay or the valve drops, and each pause of the host's beat longer than 0.17 to 0.32 s (*calculated*), which includes every restart of the supervisor. SW2 is inside a die-cast box with six lid screws. J9 is a header "to a panel push button on the box", and no drawing, cutout, wire or parts list has that button. | *Measured on the files*: `design.py` (J9, SW2), the enclosure script's cutout list (the D-sub, three terminals and USB only), PR 506, PR 556's README. | No board change, and nothing better than the earlier reviews' two choices. Their W2: a button at the operator station, through an optocoupler or relay inside the box onto J9, so that no logic node leaves the box; its limit is theirs too (a stuck contact plus a dip of the field 24 V of 2 ms or more sets the latch with no press). Or a plain contact on the box wall wired to J9, which keeps SW2's behavior but puts the press half a meter back under the cabinet. `ROUNDS.md` has chosen the station. My cold list proposed the box wall without knowing where the box sits. Either way, the button, its wire and its optocoupler or cutout are in no drawing or parts list yet. | Two separate file sets say the same: the enclosure's cutouts, and PR 506's wire and terminal lists. | **Known** (No. 11 in `ROUNDS.md`, S4 and W2 in the whole-machine review). |
| **B1** | U20, U21 (Lite-On 6N137S-TA1-L), U27, U22 | Lite-On specifies the optocoupler at 2.7 to 3.6 V and at 4.5 to 5.5 V only. U27 runs from `+12V_L` and leaves its lockout at 3.7 to 4.65 V, when `+5V_L` is only 1.7 to 2.9 V, so the gate driver is awake while both optocouplers pass through supply bands in which nothing says what a dark output does. If it conducts, the gate comes on with no request. | *Data sheet* (my notes agree with the earlier reviews' reading: no statement about the output against supply anywhere in three revisions of the sheet). | The bench gate in `ROUNDS.md` ("Before a laser is connected to a round 4 board"), on every board. | My own bound on the exposure: in a normal power cycle the laser side spends at most about 0.4 ms in each band, per direction, with U27 awake (*simulated*, [`checks/laser_side_gaps.py`](checks/laser_side_gaps.py)). On the way up the DAC is at zero. That is a bound on the pulse, not an answer to the question. | **Known** (pass 2's B1, No. 13). **I missed it cold**: my notes had the two supply ranges, and my race model took a dark output as off. |

Why none of these changes the order:

- C1, C15 and C16 are fixed in the wiring plan, the enclosure and the bring-up text.
- B1 is the one place where I differ from `ROUNDS.md`. It says "Better, before ordering: settle B1 on the part",
  by sweeping 20 loose optocouplers, and "If any part conducts, the order waits for a board fix". I would order
  now and run the sweep meanwhile (*my judgment*):
  - The hard gate on every board, before a laser is connected, is what protects the machine. It is needed
    whatever the sweep shows: `ROUNDS.md` says itself that 20 parts of another lot do not replace it.
  - A sweep that fails has no board to wait for. The board fix is "not yet designed", and passes 3 and 4 found
    that a plain supervisor on `ARM_L` closes it only in part.
  - Nothing else on these boards needs a laser. The head link, the timing chain, the permits and the firmware can
    all be brought up on them while B1 is measured.

  What the order risks, plainly: if this part does conduct while dark, these boards cannot drive a laser as built.
  The way out would be another maker's part in the same footprint that passes the same sweep (I did not check
  that one exists), or the board fix that is not designed yet. If that risk is not acceptable, the sweep comes
  first, and the board files stay as they are until it is done.

### Later: on the board, for a later revision or the bench

None of these needs action before the order. "Bench" means a step for the bring-up list.

| | Place | What goes wrong | How I know | Smallest fix | New or known |
|---|---|---|---|---|---|
| C2 | `IN1`, `IN2`, `IN4` on Pico pins GP22, GP26, GP28 | The permit section is described as logic the RP2350 cannot influence except through `GATE_REQ`. That holds for the latch, `PERMIT`, `P2_OK` and `ARM`. It does not hold for P1 and P2: a pin driven low reads as "optocoupler lit", so firmware that drives GP22 and GP26 low makes `P1_OK` true with the oxygen high, and toggling GP28 keeps `P2_OK` true with the host dead. A person still has to press RESET. PR 556's firmware and PR 649's bring-up program leave these pins as inputs, so it takes a firmware fault. | *Measured on the files* (`checks/pins.py`); *calculated*: the pin has to sink 0.33 mA, the pad's weakest setting is 2 mA | Firmware now: set the pads' output-disable bit for GP22, GP26, GP27 and GP28 at boot and check it in the self-test. A later board: a buffer between each input net and its Pico pin. A series resistor does not do it: 10 kΩ leaves the net at half rail when the pin drives low, and through 100 kΩ the pad can no longer be read (erratum E9). | The exposure is **known** with another cause, a solder bridge at the Pico's pins (rev A1 list); the firmware cause and this fix are **new** |
| C3 | U27 pins 3 and 4, R33, R31 | Armed with no request, IN+ sits at 0.958 of `+5V_L` and IN− at `+5V_L`. If IN+'s threshold is more than 4.2 % below IN−'s, the gate pulses while `+5V_L` ramps or drops out alone: 4.8 µs at 5 % mismatch, 22 µs at 8 %, 89 µs at 20 % on the way up; 4 to 79 µs at 12 V with `+5V_L` dropping alone. 297 of 4,320 data sheet corners give a pulse (a count, not a probability). R33 at 100 kΩ is **not** a fix: with Q2 leaking at its limit the armed level fails. About 22 kΩ from `ARM_L` to `GND_L` is (2.60 V armed at the worst corner, no pulse in any corner). | *Simulated* ([`checks/u27_race.py`](checks/u27_race.py)), closed form within 0.2 µs | The bench gate's step 4. Firmware: C25. A later board: 22 kΩ from `ARM_L` to `GND_L`. | **Known** ("The armed state" in `ROUNDS.md`: 0.1 V of mismatch, which is my 4.2 %). The 22 kΩ value and the 100 kΩ dead end are mine. |
| C25 | PR 556 `main.c`, `tick()` | The firmware toggles its heartbeat whenever frames advance, whether or not `LASER_PG` is high. So with USB in first, the board is armed while the laser side ramps up, which is the one state in which C3 and one-optocoupler B1 can act at power-up. | *Measured on the files* (PR 556 at `25dec3e0`) | Firmware: start the heartbeat only once `LASER_PG` has been high for about 50 ms, and stop it when `LASER_PG` falls. The laser side then always ramps up unarmed. It does not cover a dip that stays above U23's own lockout (1.95 to 2.375 V), or both optocouplers conducting. The bench gate's armed steps (3 and 4) need `ARM` high through the ramps, so they must then be run with a build that beats whatever `LASER_PG` says. | The fact is known; the firmware change is **new** |
| C4 | U56, U51, R11/C15, R63/C64 | U56 has no reset of its own. At power-up it is cleared because `WD_CLR` (R11, C15) holds U51's output low for 0.45 to 0.98 ms, so `PERMITS_OK` is low while the 3.3 V rail comes up. After a dip of the 3.3 V rail that is shorter than about a millisecond with the permits still true, C15 is still charged and that clear does not come; what U51 and U56 then hold rests on U51's internal power-on reset, which has no threshold in either maker's sheet. In the machine the field inputs drop with the 24 V before the 3.3 V does, which clears the latch the designed way. I found no sequence that sets the latch with nominal parts and cannot prove there is none. | *Data sheet*; *suspected* | Bench: with IN1 and IN2 held on from a second supply and the host beating, cycle the board's supply 20 times in each order and interrupt its 24 V for 1, 3, 10, 30 and 100 ms: D62 stays dark. The present list powers up with J4 unwired. | The open point is **known** ("A partial brownout that corrupts a latch cannot be ruled out from the data sheets", gate review); the bench step is new |
| C12 | U52 pins 2 and 3 | B and /CLR are one net, and the function table has no row for both rising together. Nexperia's logic diagram makes the trigger the AND of the three inputs, and the reset is released one stage before /CLR reaches that AND, so either order of arrival gives one clean trigger after the reset is gone: it reduces to the two rows the table does have. | *Data sheet* (reading of a figure) | None. Bring-up step 5 shows it on the first board: if it failed, the gate would never open. | **Known**, same conclusion (best-practices review) |
| C17 | `XY_CLK`, `XY_SYNC`, `XY_X`, `XY_Y`, `XY_Z` | No resistor on these nets. With the Pico in reset or BOOTSEL each rests on the pad's pull-down (36 to 113 kΩ) against the default-high isolator's input current (up to 20 µA): 0.3 V typically, up to 1.3 to 2.3 V at the worst corner, inside the isolator's undefined band. The head may see chatter while the Pico is flashed. The gate stays off. | *Measured on the files*, *data sheet*, *calculated* | Bench: Pico held in reset, meter on TP10 to TP13, scope on J2. A later board: 10 kΩ pull-ups. | **New** in its detail |
| C18 | PR 556 `xy2_100.pio` against U31, U33, the cable, the head, U38, U32 | STATUS is sampled 87 ns after CLK rises. The board's share of the round trip is 70 / 81 / 192 ns (minimum / typical / maximum), so with a fast head and a short cable the sample sits 3 ns from the bit's edge; with typical parts, 14 ns plus the head's delay. A sample in the cell's last cycle would have 90 ns or more on both sides in every case. | *Calculated* ([`checks/link_and_analog.py`](checks/link_and_analog.py)); the head's delay and edge are not public | Firmware: sample in the cell's last cycle. Bench: scope CLK at TP10 against `XY_STATUS` (U32 pin 2) once with the real head. | **Known** as bench work; the board's own delay figures are mine |
| C24 | PR 556 `PROTOCOL.md` line 147 (line 153 at the PR's head, `6b4855a3`) | It says of the firmware's power ceiling: "An analog clamp after the DAC backs it". The board's clamp (Q1) forces the output to zero when disarmed. It is not a ceiling: nothing in hardware limits the 0-10 V output below full scale, and a broken feedback loop can put up to 13.4 V on J3 (*calculated*). | *Measured on the files* | Correct the sentence. | **New** |
| C13, C23 | U12 against PR 556's `tick()` | The heartbeat window is 3.64 to 6.19 ms against a triggering edge every 2 ms (the firmware toggles the pin every 1 ms, and U12 triggers on one polarity). `tick()` runs from the main loop and toggles once per call, and a USB reply that the host does not read blocks for 2 ms. One such timeout stretches the gap between triggering edges to 3 to 4 ms, and replies timing out back to back hold it at 4 ms: over the shortest window, under the nominal 4.99 ms. On a board with a short window `ARM` then blinks and the firmware latches a fault. Fail-safe, a nuisance. | *Calculated*, *measured on the files* | Bench: log the longest gap between `WD_HB` edges under USB load. | **Known** (whole-machine review, software item 6) |
| C8 | PS1, U30 to U38 against U13 and U57 | Nothing in hardware ties the gate to the head's link. If the head side loses power, only the firmware notices (STATUS reads all ones). | *Measured on the files* | None on the board. Bench: pull J2 during a dry run and time `GATE_REQ`. | **Known** in effect (whole-machine review) |
| C10 | U52 | `T_max` restarts at every gate edge, so it bounds one unbroken pulse, not the dose of a pulse train. | *Measured on the files* | Say so in `spec.md`. | **Known** (whole-machine review, B4) |
| C5 | R34 (100 Ω, 0603), J3 pins 1 and 2 | A short on the gate pair puts 1.2 to 1.8 W into a 0.1 W part while the gate is high. It burns open, which is safe, and the board needs a repair. | *Calculated* | Choose R34 after the laser's input is measured on arrival. | **Known** (pass 2, B4) |
| C6 | R44 (470 Ω, 1206), U44 | 24 V on IN4: 49 mA and 1.1 W in a 0.25 W part. Fails toward "no heartbeat". | *Calculated* | A label at X4:30. | **Known** (the silkscreen says 5 V max) |
| C22 | J3, J2 | `AOUT` shorted at a high set point: 0.21 W in R29 (0603) and PS2 at 103 to 119 mA against 83 mA. An XY2-100 pair shorted: up to 250 mA from a driver with no thermal shutdown in its sheet, and PS1 (200 mA) overloaded; the firmware stops because STATUS then reads all ones. | *Calculated*, *data sheet* | None for this order. | **Known** (best-practices and installed reviews) |
| C26 | R21, R22, U33 to U36 | Head on, board off: the head's STATUS driver feeds `+3V3_H` backwards through the 680 Ω bias resistors, about 2 mA, so the rail floats to about 1 V with the drivers' enables tied to it. Starved, not driving. | *Estimate* | Bench: `+3V3_H` at TP30 with only the head powered. | New, minor |
| C28 | R20 (120 Ω, 0603, 100 mW), the STATUS termination | It dissipates the square of the head driver's differential voltage over 120 Ω for as long as the head is on: 33 mW at 2.0 V, 80 mW at 3.1 V, 108 mW at 3.6 V. The head's driver is not public, so which of these applies is unknown. | *Calculated* ([`checks/passives_at_limits.py`](checks/passives_at_limits.py)); the 100 mW is *data sheet* (part record) | Bench: the voltage across R20 with the head on. A later board: an 0805 or 1206 part. | New, minor |
| C27 | J9 pin 1 (`BTN_RC`) | A logic input with 10 kΩ and 100 nF and no series resistor or clamp. If its wire leaves the box, an 8 kV contact discharge lifts it by about 12 V against 6.5 V absolute maximum. | *Calculated* | Keep the button and both wires on the box (C16's fix does). | **Known** (best-practices review) |
| C9 | J1 pin 2, R37, the USB shield | Three return paths for the board's 0 V. With the 0 V core open the board keeps running through PE and the USB shield, and nothing shows it. | *Measured on the files* | Bench: a meter check of the 0 V core. | **Known** (installed review, noise) |
| C11 | J3 and the laser | The 2015 laser's own inputs are not public: input resistance, what it does with the gate input open, what it emits at 0 V on the analog input. | *Document* | Three meter readings on arrival, before J3 is plugged. | **Known** (S6) |
| C19, C20, C21 | U22; U30 and C20; PS1, PS2 | U22: 0.23 W typical, 0.42 W at every maximum against 0.40 W; its tab joins 13 cm² of copper, so 59 to 87 °C in 45 °C air (*estimate*). U30's sheet names a tantalum output capacitor and C20 is ceramic. PS1 is an "rlt" part with 1000 VDC isolation and PS2 an "EVISUN" part, not Mornsun. | *Calculated*, *measured on the files*, *data sheet* | Bench: U22's case temperature in the closed box; TP30 on a scope through a load step. | **Known** (installed and best-practices reviews) |
| C14 | various | STATUS fail-safe bias 254 to 268 mV against 200 mV. The buck's ripple capacitor equals its data sheet minimum. The heartbeat's source and the Pico's USB cable are not in PR 506. | *Calculated*, *measured on the files* | None. | mixed |

C7, the bring-up list's gaps, is item 7 in section 2.

## 2. The seven things to look at

Every check below is a script of mine in [`checks/`](checks/), written for this review; none of the repo's own
scripts was run. Their outputs are in [`checks/out/`](checks/out/).

### Before anything else: one circuit, not three

[`checks/netlist_three_ways.py`](checks/netlist_three_ways.py) reads `design.py`, the schematic's exported netlist and
the board file with its own small parser and compares the net on every pin: 227 parts (9 not fitted), 685 pins, no
difference either way, and a wrong net planted in a copy is caught (*measured on the files*). The three files did
not change between the commit I started from and the branch head this report was finished on (`5a0f7daa`); the
check was run again then.

### Item 1. Every part at its limits

[`checks/limits_and_timing.py`](checks/limits_and_timing.py) → [`checks/out/limits.md`](checks/out/limits.md):
41 rows of voltage, current, power and temperature against absolute maximum and recommended values, over the 24 V
supply's range (19.2 to 28.8 V), part tolerance and 45 °C air inside the box. *Calculated*; limits are *data sheet*.

**8 rows are outside their limit. None needs a board change:**

| Part | Stress | Limit | When | What follows |
|---|---|---|---|---|
| L1 | 1.75 A peak | 1.65 A saturation | only with the buck's output overloaded | 30 % less inductance; the buck still limits each cycle |
| PS1 | 18 mA load | 20 mA minimum | head unplugged, no frames | `+5V_H` rises above its band; only the AMS1117 (15 V) sees it |
| U30 | 1.14 V headroom | 1.3 V dropout at 0.8 A | every tolerance at its bad end | a few tens of mV; the drivers work down to 3.135 V |
| U22 | 0.42 W | 0.40 W absolute maximum | every load at its data sheet maximum | C19: copper measured, bench temperature check |
| R44 | 1.1 W | 0.25 W | 24 V landed on IN4 | C6 |
| R34 | 1.2 to 1.8 W | 0.1 W | `GATE_OUT` shorted, gate high | C5 |
| R29 | 0.21 W | 0.1 W | `AOUT` shorted at a high set point | C22 |
| R37 | 7 to 15 A | about 2 A | J1 swapped in the machine | **C1** |

Rails (*calculated*): `+5V` 4.84 to 5.14 V; `+12V_L` 11.0 / 12.2 / 13.5 V; `+5V_H` 4.54 / 5.08 / 5.69 V.

**Every capacitor and resistor against its nets:**
[`checks/passives_at_limits.py`](checks/passives_at_limits.py) →
[`checks/out/passives_at_limits.md`](checks/out/passives_at_limits.md), 61 fitted capacitors and 55 fitted
resistors. Rated voltages are from LCSC's part record for each capacitor line, checked against a decode of the
maker's part number (*data sheet*, two sources).

- **Capacitors:** none sees more than 54 % of its rated voltage in normal use (C34: 13.5 V on a 25 V part). The
  highest in a fault is C1 to C3 at 94 %, with D2 clamping a surge (93.6 V on 100 V parts). C34 and eight others
  are X5R, rated to 85 °C; C34 sits beside PS2 and loses about half its capacitance at 12 V (*estimate*).
- **Resistors:** eight pass their rating by a bound that takes the largest voltage their two nets allow. Seven
  do so only in a named fault: R29, R34 and R44 (C22, C5, C6), R31 and R32 if U22 fails shorted (`ROUNDS.md`
  No. 19), and R16 and R17 on a short at the unfitted AUX header. One is near its rating in normal use: R20,
  the STATUS termination (C28).

The faults the request names:

- **Inrush and a live plug:** a live J1 plug uses 13.5 to 45.6 % of F1's melting figure on PR 506's feed (24 % at
  the middle value of C1's series resistance) and up to 53.3 % on short bench leads (*simulated* in ngspice,
  [`checks/f1_hotplug.py`](checks/f1_hotplug.py)). By Littelfuse's pulse rule (48 % of the melting figure for 100
  pulses, 38 % for 1,000, 22 % for 100,000) F1 takes many thousands of live plugs at the middle value and about a
  hundred at the worst. F1 is soldered, so plug J1 with the supply off; the installed review says the same. F1's
  interrupting rating is 50 A against a prospective 70 to 120 A at J1 (*calculated*); C1's cabinet fuse settles
  that too.
- **Reverse polarity:** harmless on a floating supply: D1 blocks. The scan controller's README records that the
  buck's input then sits at −0.5 V against its −0.3 V absolute maximum, at microamps (*simulated* there, an open
  rev A1 item). I did not rework it. D2's cathode is on the same net and its anode on `GND` (*measured on the
  files*), so D2 conducts forward beside that pin and shares D1's leakage; I see no harm in it (*reasoned*). In the
  machine: C1.
- **A wrong plug:** J4's 5-pin plug cannot enter J3's 4-pin header, which is the closed type with end walls
  (LCSC's part record and photo for C441184). J3's plug fits J4 in two positions and meets only resistors and
  LEDs. J1 has a different pitch.
- **A shorted output on each connector:** item 6.
- **The real box temperature:** I used one figure, 45 °C air inside the box, and did not build a thermal model. The
  installed review's model gives 38 °C inside at 25 °C room air and 52 to 56 °C at 35 °C with worst-case loads; its
  U22 (61 to 87 °C) agrees with my estimate (59 to 87 °C). In that model PS2 and U20 reach their 85 °C limits
  first, at about 44 °C air with worst-case loads. I have nothing to add to it.

### Item 2. Every IC pin

[`checks/pins.py`](checks/pins.py) → [`checks/out/pins.md`](checks/out/pins.md): 40 ICs, 294 pins, each classed from
the netlist and the data sheets (*measured on the files*).

| Question | Result |
|---|---|
| Inputs with no driver and no pull | 0 |
| Two outputs on one net | 0 |
| Open-collector outputs with no pull-up | 0 |
| Driver-to-receiver level pairs across the supply domains | 39, all inside their thresholds |
| Inputs fed from another rail than their chip's | 1: U27's IN+ and IN− hang on `+5V_L` while U27 runs from `+12V_L` (C3, B1) |
| Inputs that depend on the Pico's pads while it is in reset | 9: the five head lines (C17), the three DAC lines (which agree with their isolator's default low) and U10's B |
| Pins driven while their chip is unpowered | USB only: the isolators' far sides are off, which they are built for. Head on, board off: C26. Field 24 V on, board off: the status optocouplers' transistors only pull nets that are already at 0 V |
| Enables and unused pins | the drivers' DE and /RE tied to `+3V3_H`; U38's tied for receive; both optocouplers' VE on their supply (inside the sheet's range); open pins are outputs or no-connects |

The one thing this table found is C2: `IN1`, `IN2` and `IN4` are Pico pins as well as permit inputs.

**The firmware's pin numbers against the board:** [`checks/firmware_pins.py`](checks/firmware_pins.py) →
[`checks/out/firmware_pins.md`](checks/out/firmware_pins.md) reads PR 556's `main.c` and `xy2_100.pio` at
`25dec3e0` and compares each `PIN_*` name with the net on that Pico pin: all 17 match (*measured on the files*).
Two inputs lie inside pin groups that a PIO program writes, GP7 (`XY_STATUS`) and GP14 (`ARM`); the programs set
neither as an output, so the writes have no effect.

### Item 3. Startup, brownout and shutdown

*Reasoned* from the netlist and the data sheets, with [`checks/u27_race.py`](checks/u27_race.py) and
[`checks/laser_side_gaps.py`](checks/laser_side_gaps.py) (*simulated*); PR 556's firmware behavior is *measured on
the files*.

| State | Laser gate at J3 | 0-10 V at J3 | Scan-head lines at J2 |
|---|---|---|---|
| Nothing powered | 0 V through 10.1 kΩ | 0 V through 100 kΩ | undriven |
| USB only | 0 V (U27 unpowered) | 0 V | undriven. The logic is alive and `ARM` is true; `LASER_PG` is low, so the firmware refuses to arm |
| 24 V arrives after USB | **C3's race and B1's bands, then low** | zero (the DAC resets to zero) | frames start |
| 24 V only, no host | low: P2 is false, so `PERMIT` is false | zero (held by the firmware) | frames |
| 24 V and USB together | as above, but unarmed while the Pico boots | zero | frames start after boot |
| 24 V sagging through 11.6 V | falls with `+12V_L` in under 1 ms (*estimate*); B1's bands on the way | falls with its supply | stop |
| 24 V hovering at 11.6 to 12.45 V, USB in | C3's race at each restart | zero | stop and start; the firmware latches a fault at the first drop |
| PS2 (laser side) drops alone | falls with `+12V_L` | falls | unaffected. `LASER_PG` goes low and the firmware aborts. The hardware alone would gate again on return |
| `+5V_L` drops alone (U22) | C3's falling race at 12 V and B1's worst case (the earlier model: up to 12.4 V for 4.8 ms), then low | about zero | unaffected |
| PS1 (head side) drops alone | **unchanged by hardware** (C8) | unchanged | undriven; STATUS reads all ones and the firmware aborts |
| 3.3 V missing | low (both optocouplers dark) | clamped to zero | static high |
| Pico in reset or BOOTSEL | low within 3.6 to 6.2 ms | clamped | C17 |
| Field 24 V on, board off | 0 V | 0 V | undriven |

In words: the gate is low in every steady state, and the 0-10 V output is zero or clamped in every state without
a running firmware. The exposures are the transitions of the laser side with the board armed (C3, B1), which C25
removes at power-up, and the head side dying alone (C8), which only the firmware sees.

### Item 4. The timing chain

[`checks/out/timing.md`](checks/out/timing.md), *calculated* from `design.py`'s values with 1 % resistors, C0G at
5 %, X7R over tolerance, temperature and aging, and the one-shot's constant at ± 7 to 10 % (*estimate*: the data
sheet gives a typical curve and one maximum).

| Timer | Minimum | Nominal | Maximum | Against what the firmware and the laser need |
|---|---|---|---|---|
| Frame watchdog (U10) | 26.9 µs | 31.9 µs | 37.4 µs | a frame every 10 µs: one missing frame passes, three never do |
| Firmware heartbeat (U12) | 3.64 ms | 4.99 ms | 6.19 ms | a triggering edge every 2 ms: thin (C13, C23) |
| Host heartbeat, P2 (U51) | 169 ms | 247 ms | 324 ms | a beat at 20 Hz or faster: two lost beats pass on every board |
| Maximum gate time, JP2 open (U52) | 70 ms | 99 ms | 126 ms | PR 556's `board_gate_max` must hold this board's measured value |
| Maximum gate time, JP2 fitted | 300 ms | 426 ms | 543 ms | the same |
| Power-on clear (R11, C15) | 0.45 ms | 0.65 ms | 0.98 ms | the Pico's 3.3 V ramp, 0.65 ms |
| Gate turn-on, `GATE_REQ` to J3 | 60 ns | 110 ns | 300 ns | the laser's guide value: 20 µs |
| Frames stop to gate off | 26.9 µs | 31.9 µs | 37.7 µs | the bring-up step's 40 µs |
| 0-10 V step, 10 to 90 % | 2 µs | 3 µs | 5 µs | the laser's guide value: 100 µs |

The permit latch itself: it is set only by RESET's edge while every permit is true, and cleared directly by any
permit going false (*measured on the files*). Its open point is C4. The chain's limits are C10 (the gate timer
restarts at each edge) and C13.

### Item 5. The XY2-100 link and the 0-10 V output

[`checks/link_and_analog.py`](checks/link_and_analog.py) →
[`checks/out/link_and_analog.md`](checks/out/link_and_analog.md): 33 rows, 1 outside (C18). *Calculated* against the
parts' data sheets and the public documents collected in
[`datasheets/FAR-END-documents.md`](datasheets/FAR-END-documents.md).

| Quantity | Value | Against |
|---|---|---|
| Clock | 2.000 MHz, high 233 ns, low 267 ns | 2 MHz |
| Data setup and hold at J2, worst case | 161 ns and 194 ns | 50 ns each (Novanta's XY2-100 timing; SCANLAB publishes none) |
| Driver level | 2.0 V or more into 100 Ω, 1.5 V or more into 54 Ω | a ± 0.2 V receiver threshold: a margin of 7 or more whatever the head's termination is |
| Edges | 5 ns typical, 20 ns maximum | 250 ns half bit |
| Cable | 2, 3 or 5 m drawn in PR 506 | 10 m at most (SCANLAB) |
| Pins | CLK 1/14, SYNC 2/15, X 3/16, Y 4/17, STATUS 6/19, shell to the box; 5/18 and the rest open | SCANLAB's pin-out sheet: the same pairs; 5/18 and the rest "DO NOT CONNECT"; no ground or supply pin |
| STATUS fail-safe bias | 254 to 268 mV | 200 mV |
| Load on the head's STATUS driver | 110 Ω | 100 Ω or more |
| DAC serial clock | 7.5 MHz; setup and hold 59.7 ns after the isolator | 30 MHz; 5 ns and 4.5 ns |
| Full scale | 10.025 V unloaded; 9.970 V into 10 kΩ | 10 V = 100 % (IPG's guide for a sibling laser) |
| Full-scale error, parts at their limits | ± 1.04 % summed, ± 0.59 % root-sum-square | no requirement is written; 1 % of 400 W is 4 W |
| Lowest output | up to 48 mV from the DAC plus 5 to 25 mV from the amplifier | 1 V = 10 % on IPG's scale |
| Disarmed with the DAC at full scale | 20 mV typical, 134 mV at Q1's hot maximum | the same |
| Amplifier headroom at full scale | 0.99 V at the lowest `+12V_L` | 0.33 V |
| Step response | within 1 % after about 6 µs | 100 µs |

SCANLAB's sheet for this head names the channels 1 and 2 without saying which axis each is; a sibling head's manual
has channel 1 as Y. The board calls pins 3/16 X and 4/17 Y, and PR 556 has a `swap_xy` setting for that. Levels,
termination and the STATUS edge for the hurrySCAN 25 are **not public**: the comparison above uses Novanta's and
RAYLASE's manuals for the same interface. The laser comparison uses IPG's guide for a sibling laser; nothing public
describes the lab's 2015 unit.

### Item 6. Off-board loads, cable faults and hot plugging

[`checks/connector_faults.py`](checks/connector_faults.py) →
[`checks/out/connector_faults.md`](checks/out/connector_faults.md): 38 rows, one per pin and fault.

What each connector really meets (*measured on the files*, PR 506; *document*):

| Connector | Far end | Open point at the far end |
|---|---|---|
| J1 | X4:31 and X4:32, from the bridged +24 V field group of a 10 A supply (15 A for 3 s), 1.4 m of 20 AWG, 0 V bonded to PE | no DC fuse (C1) |
| J4 IN1 | the trace analyzer's alarm relay contact | which relay and set point are open in the wiring plan |
| J4 IN2 | the + terminal of valve G-04's coil | no diode (C15) |
| J4 IN3 | the safety relay's auxiliary output (read by the firmware only) | |
| J4 IN4 | the host's heartbeat, 3.3 to 5 V | its source is not chosen; 3.3 V gives 3.8 to 4.5 mA, enough (*calculated*) |
| J3 | the laser's modulation and analog inputs | the 2015 unit's inputs are unknown (C11); this cable is not in PR 506's list |
| J2 | the hurrySCAN 25's DB-25 | its input circuit is not public |
| J9 | nothing | C16 |
| USB | the Pi | the cable is not in PR 506's list |

The 38 rows by outcome: 18 safe, 4 unnoticed, 10 damage a part, 2 make a permit read true, 4 depend on the laser or
the head.

- **The two that make a permit read true:** FIN1 and FIN2 shorted together (P1 becomes "oxygen low OR valve open"
  instead of AND), and a status core shorted to a +24 V core. Both are in the earlier single-fault list. X4:27 and
  X4:28 are neighbors, and so are J4 pins 1 and 2.
- **The ten that damage a part:** C1 (two rows), C15, C6, C5 (two rows), C22 (two rows), a wiring error at the
  laser end that puts 24 V on J3, and C27.
- **Hot plugging:** J1 is covered above. J4: every pin is behind 4.7 kΩ or 470 Ω. J2: the shell meets first, and the
  lines are ± 15 V pins behind TVS diodes. J3: no stress on the board; what the laser does when its inputs open
  with emission on is not public. USB: D3 keeps the two 5 V sources apart.

### Item 7. Bring-up: what a bench supply, a meter and a scope can prove

[`checks/bringup_coverage.py`](checks/bringup_coverage.py) searches PR 649's `CHECKLIST.md`, `ROUNDS.md`'s bench
gate and the installed review's `BENCH.md` for a step that tests each of 24 protective functions
([`checks/out/bringup_coverage.md`](checks/out/bringup_coverage.md); line numbers are those of `ROUNDS.md` at
`a015c239`, of which only the bench gate and the closing bench list are searched). It agrees with my own reading of
the checklist in the cold list (C7).

**Functions with no bench step anywhere (C7, later, bring-up text only).** The whole-machine review already asks
for the first two and for the loop-back plug (its B-2 and B-1), and rates them should-fix; I rate the set later
only because it changes a text and no hardware. They belong in the list before the first board is powered.

| Function | A step that would prove it |
|---|---|
| The 0-10 V output is zero and clamped when disarmed (Q1) | DAC at full scale with frames running: TP43 reads 10.0 V. Stop the heartbeat: under 0.15 V. PR 649's program never writes the DAC, so it needs one command more |
| The 0-10 V scale | the same step, against a meter: 10.02 V unloaded, and one calibration point |
| `LASER_PG` | USB only: the firmware reports it low and refuses to arm. With 24 V: high |
| Reverse polarity (D1) | a floating supply limited to 50 mA, reversed: under 1 mA |
| J1's polarity in the machine (C1) | a meter on the plug before it is first inserted |
| `PERMIT` clear through power cycles with the permits already true (C4) | C4's step. The list powers up with J4 unwired |
| The second way to turn the gate off: `ARM` into U27's IN+ alone | the list says itself that no step finds this. With `ARM` low, clip `NGATE` (R31 pad 2) to TP45: TP44 stays at 0 V. With `ARM` high and the clip on: TP44 goes to `+12V_L`; stop the frames and it falls within 40 µs |
| The head link without a head | scope each pair at J2; a loopback plug from SYNC (15, 2) to STATUS (19, 6) and read the status word; plug out: all ones |

**What those three tools cannot test at all:**

- **The TVS diodes' clamping** (D2, D10, D11, D20 to D25). A diode test shows they are fitted and the right way
  round, nothing more.
- **F1 interrupting a fault.** Continuity only, without blowing it.
- **The isolation barriers at voltage.** A meter shows open circuit between the four grounds; a withstand test
  needs a hipot tester.
- **The optocouplers' and isolators' common-mode immunity.** Needs a kV/µs pulser.
- **B1 beyond the parts and temperatures sampled.** The bench gate sweeps each board at room temperature and once
  warm; behavior at 85 °C or after aging is not shown by it.
- **The timing chain at its tolerance corners.** Only this board's values at this temperature can be measured;
  the corners in item 4 stay calculated.
- **U27's two input thresholds, as such** (C3). They can be measured with a trimmer on each input, which is not in
  the list; the bench gate tests their effect instead.
- **Anything that needs the laser or the head:** STATUS timing (C18), the laser's inputs (C11), noise immunity with
  the laser's supply running.

## 3. Compared with the earlier reviews

My cold list was pushed in two parts (15:54 and 16:25 UTC) before I opened `ROUNDS.md`, `review/`,
`round4/adversarial/`, `round4/checks/`, `round4/circuit-checks/`, `round4/part-checks/` or `round4/README.md`. Two
helpers then read the earlier documents and listed, for each of my findings, the closest earlier statement with its
file and line: [`compare/EARLIER-A.md`](compare/EARLIER-A.md) (the gate and installed reviews, round 4's own
checks, the adversarial passes) and [`compare/EARLIER-B.md`](compare/EARLIER-B.md) (the whole-machine and
best-practices reviews, the README's fault tables, `spec.md` section 7). I checked the citations I lean on myself.

### 3.1 New, known, missed

| Finding | New, known or missed | The closest earlier statement |
|---|---|---|
| **C1** a swapped J1 in the machine | **New**, and against an earlier conclusion | "Harmless (verified in `design.py`)" (`review/installed/CABLES.md` line 139). The pieces are known one by one: R37 as a second bond (same file, line 66; `review/installed/noise/NOISE.md` lines 271 and 272), the missing DC fuse ("F1 protects the board, not the lead", `review/system/1-interfaces.md` line 50), and a fuse as W6, rated later (`review/system/7-changes.md` line 151). Neither helper found a statement that follows +24 V onto the board's `GND` |
| **C2** Pico pins on the permit inputs | The exposure is **known**, with another cause; the firmware cause and its fix are new | The rev A1 list: "IN1-IN4 go straight to A1 pins 29, 31, 32 and 34, so a bridge to the next castellation ... masks an O₂ or valve drop (simulated). Put 10 kΩ or more between each permit net and its Pico pin" (`design/spec.md` line 274). Round 4 has no such resistors. The whole-machine review checked the firmware as written: "read only, never driven" (`review/system/5-software.md` line 26). New: a firmware fault as the cause, the output-disable bit as a fix with no board change, and that 10 kΩ would not be enough (section 3.3) |
| **C3** the armed state at U27 | Known | "IN+ sits at 0.958 × +5V_L ... the gate can come on only if the IN- threshold is above the IN+ threshold by about 0.1 V or more" (`review/gate/README.md` lines 265 to 270); "The armed state" in `ROUNDS.md`. Their 0.958 and mine are the same figure, reached separately. New in it: R33 at 100 kΩ fails, 22 kΩ to `GND_L` works |
| **C4** `PERMIT` through dips with the permits true | The open point is known; the bench step is new | "Fine: WD_CLR holds U51 in reset for the first milliseconds" and "A partial brownout that corrupts a latch cannot be ruled out from the data sheets" (`review/gate/README.md` lines 407 and 470). "Logic-supply power-up with a held button" is under "Not run" in `round4/circuit-checks/README.md` (line 490) |
| **C5** `GATE_OUT` short | Known | pass 2, B4 (1.44 W). The whole-machine review has the 50 Ω case (0.64 W, `review/system/README.md` line 734) and "R34 in a 1206 footprint" as a later board change |
| **C6** 24 V on IN4 | Known | "about 48 mA through its optocoupler's LED (limit 50 mA) and 1.1 W in R44" (`review/installed/CABLES.md` lines 87 to 91) |
| **C7** bring-up gaps | Known for three, new for four | The whole-machine review lists as tested by no list "J2: the four RS-422 drivers, the STATUS receiver, the head-side 5 V" and "J3 pins 3-4: the DAC, `AOUT` and its clamp" (`review/system/6-people.md` lines 92 and 93), and asks for a loop-back step (B-1) and a meter step for `AOUT` and its clamp (B-2), both rated should-fix there and still open. The checklist's own section D names the arm path into IN+. New: no step for `LASER_PG`, for reverse polarity, for J1's polarity in the machine, or for `PERMIT` with the permits already true |
| **C8** the gate is not tied to the head link | Known | "firmware only if a mask is set (S2)" (`review/system/3-beam-stopped.md` line 46). A "status line alive" detector in hardware was considered and not proposed (`review/system/7-changes.md` line 128) |
| **C9** three return paths | Known | `review/installed/noise/NOISE.md` section 4: 12 % of the return current in the 0 V core, 85 to 88 % in the strap, about 3 % in the USB cable (their model). That an open 0 V core goes unnoticed is not said there |
| **C10** `T_max` restarts at each edge | Known | "T_max only limits a steady request" (`review/gate/README.md` line 461); whole-machine review, B4 |
| **C11** the laser's inputs | Known | S6, "must-fix as an arrival rule" |
| **C12** U52's B and /CLR on one net | Known, same conclusion | "not a row of the function table ... it is the documented 'CLR rising' trigger" (`review/best-practices/README.md` line 197) |
| **C13, C23** heartbeat margin | Known | "The heartbeat's margin is 1.65 at the short end of U12's window, and `tick()` runs from the main loop, which can wait up to 2 ms in a USB write" (`review/system/5-software.md` line 137) |
| **C15** G-04's coil on IN2 | Known as W4, rated should-fix there too; its "survives" I dispute | `review/installed/CABLES.md` lines 92 to 94; "A diode across valve G-04's coil at its lever splice" (`review/system/7-changes.md` line 149). No earlier figure for the voltage at the board's input |
| **C16** RESET with the lid on | Known | No. 11; `review/installed/fit/FIT.md` line 432; S4 and W2, where the whole-machine review rates the button must-fix for the machine |
| **C17** head lines on the pad pulls in reset | New in its detail | Pass 2 lists them: "The XY and DAC lines go only to isolator inputs" (`round4/adversarial/pass2.md` line 214), without the level against a default-high isolator. Nearest: "No pull-up on DAC_CS, so the DAC is selected while the Pico is in reset" (`review/best-practices/README.md` line 158) |
| **C18** STATUS sampling point | Known as bench work | "sampled 100 ns after each rising CLK ... the bit order and the mask are bench work" (`review/system/5-software.md` line 28). New: the board's own share of the round trip, and where to sample |
| **C19, C20, C21** U22, U30's capacitor, the modules' makers | Known | U22: "it burns 0.31-0.41 W" (`design/spec.md` line 319) and the installed review's thermal model. U30: `design/spec.md` line 233; `review/best-practices/README.md` line 111. The makers: `review/installed/noise/NOISE.md` lines 312 and 313. Not found earlier: PS1 under its minimum load with the head unplugged |
| **C22** shorted outputs, wrong plugs | Known, except two details | "R29 at about 0.21 W in an 0603 on a shorted output" (`review/best-practices/README.md` line 112); the wrong-plug table in `review/installed/CABLES.md` section 5. Not found earlier: a shorted XY2-100 pair against PS1's rating, and shorts between neighboring pins of J3 |
| **C24** "An analog clamp ... backs it" | New | not found by either helper |
| **C25** the heartbeat ignores `LASER_PG` | The fact is known; the firmware change is new | "USB before 24 V ... ARM is true with the laser and head sides of the board still dead" (`review/system/2-sequences.md` lines 68 and 69); pass 4 lists "Whether the firmware stops frames or the heartbeat when `LASER_PG` falls" as unknown (`round4/adversarial/pass4.md` line 174); pass 7 answers it (line 199) |
| **C26** the head back-feeding `+3V3_H` | New, minor | not found (my own search; the helpers' list ended at C25) |
| **C28** R20 near its rating | New, minor | not found (my own search): R20 appears only as the fail-safe network |
| **C27** J9 with no clamp | Known | "J9, the panel reset, goes to a 100 nF capacitor and a logic input with no clamp" (`review/best-practices/README.md` line 136) |
| **B1** the dark optocoupler | Known; **missed by me** | pass 2, B1; `ROUNDS.md` No. 13 |

In short: **new** are C1, C24, C26, C28, the firmware side of C2 and of C25, four of the bring-up gaps in C7 and the
bench step in C4, plus details inside C3, C15, C17, C18 and C22. **Known** are C2's exposure, C3, C5, C6, C8 to
C13, C15, C16, C18 to C23, C27 and B1. **Missed by me:** B1, and through it the reason the earlier reviews wrote a
bench gate at all.

**Open items of the earlier reviews, inside this review's scope, that my cold list did not have:**

| Earlier item | What | Why I did not have it | My view now |
|---|---|---|---|
| `ROUNDS.md` No. 13 (B1) | a dark gate optocoupler outside its two supply ranges | I read the two ranges and modeled a dark output as off | should-fix, as rated; section 1 |
| No. 6 | no tie from `GND_L` to the chassis at J3: an upset of up to 2.3 µs on the gate (their model) | I did not examine noise coupling at all | no view; their fix is off the board |
| No. 19 | U22 failing shorted puts `+12V_L` on both optocouplers, the DAC, the reference and U23 | I looked at faults on the connectors, not at each part failing | later, as rated. *Suspected:* it can leave the gate on and the 0-10 V output undefined at once, because one rail feeds both optocouplers and the DAC; a clamp on `+5V_L` belongs in a later board |
| No. 14 | an open supply pin on U20 or U21, an open R8 | the same | no view beyond theirs |
| No. 7 and "Q2's margin when hot" | the optocoupler's noise rating is given at 350 Ω against the board's 1 kΩ; Q2's leakage at 70 °C | named in the issue thread I started from, so not cold; I did not rework them | no view beyond theirs |
| The solder-bridge list | bridges at the Pico's castellations (pins 28 and 29 put `IN1` on `GND`; pins 10 and 11), at R12 or R13, at U54 | I did not enumerate solder faults | no view beyond theirs; C2 is the same exposure at pins 29 and 31 by another cause |
| The installed review's IN1 contact | "IN1 is a 10 A relay switching 4.4 mA" (`review/installed/CABLES.md` line 95): power-relay contacts can film over at such a load. It rates the risk small (the input still reads "OK" through about 16 kΩ of contact resistance, their model) and offers a 2.2 kΩ resistor from X4:27 to 0 V if IN1 ever flickers | I checked the input's current against the optocoupler, not against the contact's minimum load | agree. A filmed contact reads as "oxygen high", which fails toward no permit |
| Best-practices LG9 (state "unknown") | the one-shots' timing capacitors, 1 µF and 4.3 µF with JP2, when 3.3 V collapses fast. Older '123 families' sheets ask for a diode; the 74LVC1G123's does not | my notes record that neither maker's 74LVC1G123 sheet has such a note, and I stopped there | later. The older families' rule (the rail must take longer to fall than V × C / 30 mA) gives 0.11 ms for 1 µF and 0.47 ms with JP2 (the best-practices review's arithmetic, which I checked). The 3.3 V rail falls in about a millisecond when its supply goes (*estimate*); a hard short of the rail on the bench would be faster. The capacitor holds 23 µJ at most (*calculated*). No action for this order |

I also did not look at input edge rates: the best-practices review has "U50, a plain gate, on slow optocoupler
edges" (its README, line 113). Having looked now: chatter on `P1_OK` during a slow edge can only clear the latch or
delay P1; it cannot set the latch, which needs RESET's edge (*reasoned*).

### 3.2 Numbers side by side

The earlier figures are the earlier reviews' own (mostly *simulated* in their SPICE decks); mine are *calculated*
from the data sheets with my own tolerance stack, unless marked. Two methods that share only the part values.

| Quantity | Earlier | Mine | |
|---|---|---|---|
| Maximum gate time, JP2 open | 75 to 134 ms | 70 to 126 ms | agree within 7 % |
| Maximum gate time, JP2 fitted | 324 to 574 ms | 300 to 543 ms | agree within 8 % |
| Host heartbeat stops to permit off | 162 to 333 ms | 169 to 324 ms | agree |
| Frames stop to gate off | 27 to 38 µs | 26.9 to 37.7 µs | agree |
| Firmware heartbeat window | 3.3 to 6.1 ms | 3.64 to 6.19 ms | mine is 10 % higher at the short end |
| Gate delay, slowest corner | 142 to 169 ns | 110 ns typical, 300 ns with every data sheet maximum | theirs is inside mine |
| Gate optocoupler LED current | 7.3 to 11.8 mA | 7.0 to 11.8 mA | agree |
| Full scale into 10 kΩ | 9.970 V (PR 556) | 9.970 V | agree |
| A live J1 plug against F1's melting figure | 15 to 39 %, 24 % at best guesses (installed review, which withdrew an older 52 % that the scan controller's README, line 537, still carries) | 13.5 to 45.6 % on PR 506's feed, 24.0 % at the middle value; up to 53.3 % on bench leads (*simulated*) | agree; same melting figure, 0.0423 A²s |
| 24 V on IN4 | 48 mA, 1.1 W | 49 mA, 1.1 W | agree |
| U22's temperature | 61 °C typical, 84 to 87 °C worst (their model) | 59 to 87 °C (*estimate*) | agree |
| U22's dissipation | 0.31 to 0.41 W (`design/spec.md` line 319); about 0.35 W at the Lite-On maxima (pass 2) | 0.23 W typical, 0.42 W with every maximum | agree at the top |
| Data setup and hold at the head | 156 ns of margin after an 89 ns skew budget (*simulated* there) | 161 and 194 ns at J2 against 50 ns needed: 111 and 144 ns of margin | agree in substance |
| Return current in normal use | 12 % in the 0 V core, 85 to 88 % in the strap, 3 % in the USB cable (their model) | not calculated for normal use. For the swapped plug my estimates put 32 % in the USB ground | **differ** on the USB path's resistance; C1 gives the range that covers both |
| Threshold mismatch at U27 that gates | 0.1 V | 4.2 %, about 0.09 V | agree |
| A reversed J1 | "Harmless" | 7 to 15 A through R37 in the machine (7 to 10 A by my path estimates, up to 15 A by the installed review's) | **disagree** (C1) |
| Voltage across R42 at G-04's switch-off | "The input survives it" | 0.4 to 2 kV against 200 V working | **disagree** (C15) |

### 3.3 Earlier conclusions I think are wrong

1. **"24 V plug wired backwards: D1 blocks; nothing powers up. Harmless (verified in `design.py`)"**
   (`review/installed/CABLES.md` line 139, repeated at line 173 and in `review/installed/README.md` line 197), and
   **"a diode blocks a reversed feed"** (`review/system/1-interfaces.md` line 50). True of the board on a floating
   supply. Not true in the machine those reviews were about: the same reviews record R37 as "a second 0 V to PE bond"
   (`review/installed/CABLES.md` line 66) with three parallel 0 V and PE paths, and that the feed has no DC fuse
   (`review/system/1-interfaces.md` line 129; a fuse is their W6, rated later, "if the electrician's review asks
   for one"). Put together, a swapped J1 is a short of the cabinet's supply through R37 and the USB cable (C1).
2. **"The input survives it (4.7 kΩ, and a diode across the LEDs)"** (`review/installed/CABLES.md` line 93), of
   G-04's coil switching off on IN2's wire. The LEDs survive, because D52 carries the current. The resistor that
   carries the voltage does not have the rating: 0.4 to 2 kV at each switch-off (*simulated*) across a part rated
   200 V (part record). The
   same text asks for the diode, so the action is right and only its urgency changes: fit it before the valve is
   first switched with J4 plugged.
3. **"An analog clamp after the DAC backs it"** (PR 556, `PROTOCOL.md` line 147 at `25dec3e0`, line 153 at `6b4855a3`, of the firmware's power ceiling).
   The board has no ceiling below full scale (C24).
4. **"The RP2350 drives only GATE_REQ into it"** (`design.py`'s header for the permit section). True of the
   firmware as written. The Pico's pins GP22, GP26 and GP28 sit on the permit inputs themselves (C2).
5. **Three of my own cold entries were wrong**, corrected in the cold list's second part before the comparison:
   the 100 kΩ candidate for C3 breaks the armed level; C4's "slow ramp" does not exist (the Pico's regulator ramps
   in 0.65 ms); and U22's worry (C19) went away once I measured its copper. A fourth fell in the comparison: my
   cold fix for C16, a button on the box wall, had already been weighed against the operator station and set aside.
6. **Not wrong, but a judgment I do not share:** `ROUNDS.md`'s "Better, before ordering: settle B1 on the part".
   Section 1 says why I would not hold the order for the sweep.
7. **"Put 10 kΩ or more between each permit net and its Pico pin"** (`design/spec.md` line 274, in the rev A1
   list; the scan controller's README, line 458, has it as "10 kΩ"). Not in round 4, and not enough at 10 kΩ: a
   pin held at 0 V then leaves the net at half the rail, 1.65 V, between U50's two thresholds (0.8 and 2.0 V, *data
   sheet*). It takes about 39 kΩ to keep the net above 2.6 V (*calculated*), and through that much the pad cannot
   be read on a chip with erratum E9 unless the firmware switches the pad's input on only while it reads. A
   buffer has neither limit (C2).
8. **Two stale statements in the scan controller's README:** "PS1 and PS2 are Mornsun B0505S-1WR3 and
   B0512S-1WR3" (line 217; by their LCSC numbers they are an RLT and an EVISUN part, as the installed review's
   noise report says), and 52 % for the live plug (line 537; the installed review withdrew it, section 3.2).

### 3.4 Earlier conclusions I checked my own way and agree with

- The polarity of the whole gate chain and of every diode, LED, FET and optocoupler in `design.py`.
- A Pico pin cannot force `ARM`, `PERMIT` or `P2_OK`, and cannot set the latch.
- No wrong plug does damage (J4's plug cannot enter J3).
- The gate is off, and the 0-10 V output zero, with the Pico in reset, in BOOTSEL or absent.
- USB alone leaves the head and laser sides off, and nothing back-feeds `+5V`.
- The timing figures in 3.2.
- B1 and the armed state are real open points, and the bench gate is the right answer to both for this order.

## 4. What I checked and found right

"I found nothing" on these, and what was checked:

- **The netlist** against `design.py` and the board file, pin by pin (685 pins).
- **Every IC's pinout** against its data sheet: the buck, both isolated modules, both regulators, the three
  isolators, six transceivers, both gate optocouplers, the four status optocouplers, the DAC, the reference, the
  amplifier, the gate driver, the FETs, the one-shots, gates and flip-flop, and the Pico's pins.
- **The buck:** 4.99 V, 396 kHz, 0.30 A ripple, on at 12.45 V and off at 11.6 V, minimum on-time, ripple network.
- **Logic levels** across all four domains: 39 pairs.
- **PR 556's firmware pin numbers** against the nets on the Pico's pins: 17 names and two PIO pin groups.
- **The 24 V inputs:** 3.2 to 5.2 mA over 19.2 to 28.8 V, 0.13 W at most in a 0.25 W resistor; reversed, 6 mA.
- **The XY2-100 link:** clock, setup and hold, levels, edges, cable length, pin-out, fail-safe bias.
- **The DAC's serial timing** through its isolator, and the 0-10 V output's scale, error budget, floor, headroom
  and settling.
- **The one-shots' trigger wiring,** including U52's tied B and /CLR (C12).
- **U22's and U30's copper** on the board file.
- **Every fitted capacitor's rated voltage and every fitted resistor's power** against the nets it sits on
  (61 and 55 parts): nothing over its rating in normal use; R20 is the closest (C28).
- **The header type** at J3 and J4 for the wrong-plug case.

## 5. What I could not check

- **Anything on hardware.** No board exists. Every "simulated" above is a model, and the models of the gate
  driver's thresholds, the modules' start-up and the coil are mine, built from data sheet figures.
- **The dark optocoupler (B1).** No document says what it does; only a measurement can.
- **The scan head's inputs:** levels, termination, the STATUS driver, its delay and its edge, and what it does
  with no clock or a dead channel. SCANLAB publishes the pin-out and the cable length only.
- **The laser.** Nothing public describes the 2015 YLR-400-SM-EOS's control inputs; I used IPG's guide for a
  sibling. Its input resistance, thresholds, open-input behavior, emission below 1 V and absolute maxima are
  unknown (C11).
- **The two isolated modules' start-up and overload behavior** ("rlt" and "EVISUN" sheets give little), and the
  UMW 78L05's thermal resistance.
- **The one-shot's constant at its corners,** and its behavior with B and /CLR rising together beyond the logic
  diagram (C12). U52's timing capacitor is 10 to 43 times the largest the maker characterizes (the whole-machine
  review's point), so item 4's gate-time figures rest on the formula holding out there; only the bench can say.
- **The thermal state of the closed box.** I used one air temperature and did not model the box.
- **EMC in the machine:** the laser's supply, the cabinet's contactors and the heaters near these cables. The
  installed review's noise work was not redone.
- **The heartbeat's source and the J3 and USB cables,** which the wiring plan has not chosen.
- **Each part failing open or shorted.** I enumerated faults at the connectors (item 6), not inside the board.
  The earlier reviews have a solder-fault list (426 faults, 53 rated dangerous, *simulated* there); I did not
  rerun or redo it, and the gate chain is single-channel by design once the board is armed.
- **Firmware beyond the parts that touch the board:** I read PR 556's PIO program, `tick()`, `pins_init()` and
  the arm and abort conditions, not its motion planning or host protocol.

## 6. How this was done

- **Cold start.** [`COLD-FINDINGS.md`](COLD-FINDINGS.md) is the list as pushed: part 1 at 15:54 UTC (`6ffce9f9`),
  my first checks at 16:12 (`3ae104fc`), part 2 at 16:25 (`91f36b89`; its heading says 16:27, which was my
  estimate when I wrote it). `ROUNDS.md` and the earlier reviews were opened after that.
- **Not cold in three ways,** all stated in the cold list: the issue thread I was started from names some earlier
  conclusions; `design.py` carries comments from earlier rounds; and two greps printed one fragment of `spec.md`
  section 7 and about fifteen lines of the folder's README before part 2 was pushed.
- **Own checks.** Fifteen scripts in [`checks/`](checks/), all written for this review, with their outputs in
  `checks/out/`. None of the repo's scripts was run. ngspice 45.2 for the three circuit simulations.
- **Data sheets.** Read from the makers' sites or the copies JLCPCB links for each LCSC number; notes with page
  numbers in [`datasheets/`](datasheets/). No PDF is committed.
- **Helpers.** Four, two at a time: two read data sheets and public documents, two extracted the earlier
  reviews' conclusions for the comparison. I verified what I quote.
- **Nothing outside `round5/circuit/` was changed.**

| File | What it is |
|---|---|
| [`COLD-FINDINGS.md`](COLD-FINDINGS.md) | the cold list, parts 1 and 2, as pushed |
| [`checks/netlist_three_ways.py`](checks/netlist_three_ways.py) | `design.py`, netlist and board file compared pin by pin |
| [`checks/first_pass.py`](checks/first_pass.py) | first calculations behind the cold list |
| [`checks/limits_and_timing.py`](checks/limits_and_timing.py), [`checks/passives_at_limits.py`](checks/passives_at_limits.py) | items 1 and 4; every capacitor and resistor against its nets |
| [`checks/pins.py`](checks/pins.py), [`checks/firmware_pins.py`](checks/firmware_pins.py) | item 2: every IC pin; PR 556's pin numbers against the board |
| [`checks/u27_race.py`](checks/u27_race.py), [`checks/laser_side_gaps.py`](checks/laser_side_gaps.py) | item 3: the gate driver's race and the time in the optocouplers' unspecified bands |
| [`checks/link_and_analog.py`](checks/link_and_analog.py) | item 5 |
| [`checks/connector_faults.py`](checks/connector_faults.py), [`checks/in2_coil_kick.py`](checks/in2_coil_kick.py), [`checks/j1_reversed.py`](checks/j1_reversed.py), [`checks/f1_hotplug.py`](checks/f1_hotplug.py) | item 6 |
| [`checks/bringup_coverage.py`](checks/bringup_coverage.py) | item 7 |
| [`checks/regulator_copper.py`](checks/regulator_copper.py) | U22's and U30's copper on the board file |
| [`datasheets/`](datasheets/) | limits from every part's data sheet, and the public documents for the head, the link, the laser and the supply |
| [`compare/`](compare/) | the earlier reviews' conclusions, extracted for the comparison |

## 7. Checked again by the retry (17:47 to 17:55 UTC)

The first attempt (fable) ran out of its allowance after finishing this report. The retry (opus) did not redo it.
It checked these things from the source files, without this review's scripts:

- **Round 4 has not moved under the review.** `design.py`, the board file and the schematic sheets are unchanged
  since `0f7f78c2` (15:14 UTC), before the cold list; since then only `out/silkscreen_top.png` was added (*measured
  on the files*, `git diff`).
- **C1's premises.** `design.py`: J1 pin 1 is `+24V_IN` into F1 and then D1, pin 2 is `GND`; R37 is a 0 Ω 0805
  from `GND` to `CHASSIS_E`, and MH3 puts `CHASSIS_E` on the box through a metal standoff. PR 506
  (`make_wiring.py` at `2837a3a2`): wire 200 runs X3:34 to X4:31 with no fuse ("its own input protection: issue
  551"); 0 V is bonded to PE at X2:8 to X1:9; the Pi's ground is tied "to the control 0 V at X2". So a swapped J1
  closes a loop from +24 V through R37 and the box to PE, and through the USB cable to the Pi's 0 V, with F1 and
  D1 outside it. As stated.
- **C15's premises.** PR 506: X3:22 is "G-04 trace-cell valve + <- KA4:14", and wire 524 runs X3:22 to X4:28,
  "TRACE_SAMPLE coil sense -> the scan controller's IN2"; no diode, suppressor or varistor appears anywhere in
  the file. `design.py`: FIN2 runs through R42 (4.7 kΩ, 1206) to D42 and U42's LED in series, with D52's anode on
  `0V_F` and its cathode on `FA2`. So when KA4 opens, the coil's current returns through D52 and R42. As stated.
- **C16's premises.** No cutout, button or reset in `enclosure/scan_enclosure.py` or `scan_enclosure_extra.py`;
  no J9 or PERMIT RESET wire in PR 506. As stated.
- **PR 556 moved after the review read it:** seven commits, `25dec3e0` to `6b4855a3` (15:46 to 16:48 UTC). They
  touch the host software, `PROTOCOL.md`, `xy2_core.c` (list checks, limits, the step generator, dispatch) and the
  host-beat README. `main.c` and `xy2_100.pio` are unchanged, so C2, C13, C18, C25 and the pin check stand.
  C24's sentence is unchanged and now at line 153.

**One line: order round 4 as it is.**
