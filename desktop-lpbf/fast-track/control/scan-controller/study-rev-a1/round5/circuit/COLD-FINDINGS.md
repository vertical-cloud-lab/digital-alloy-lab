# Cold findings: the round 4 circuit in the machine (versions 1 and 2)

Fresh review 2 of 2 (issue 551, 2026-12-25). This list was written and pushed **before** I opened `ROUNDS.md`,
`review/`, `round4/adversarial/`, `round4/checks/`, `round4/circuit-checks/`, `round4/part-checks/`, `round4/README.md`,
`round2/`, `round3/` or section 7 of `design/spec.md`. The comparison with those comes afterwards, in `README.md`.

**What I read for it:** `round4/design.py` (all of it), `round4/out/scan-controller.net` and
`round4/scan-controller.kicad_pcb` (through my own parser), `design/spec.md` sections 1 to 6, the makers' data sheets
(notes in [`datasheets/`](datasheets/)), PR 506's wiring plan, PR 556's Pico firmware (`xy2_100.pio`, `main.c`,
`CMakeLists.txt`, `frame_ok` in `xy2_core.c`), PR 649's bring-up checklist, and `control/README.md` on the laser.

**Not cold in two ways.** The issue thread I was started from already names some earlier conclusions (U27's armed case
left as a bench check, the 350 Ω condition on the opto's common-mode figure, Q2's margin, R37 as a second 0 V to PE
bond, 5 V at most on IN4, a 10 kΩ series resistor to the Pico, the dwell timer under gate trains). And `design.py`
carries comments from earlier rounds. I did not open the reasoning behind any of them.

**Labels.** Each number says where it comes from: *files* (read from the round 4 files or another PR's files),
*data sheet*, *calculated* (by [`checks/first_pass.py`](checks/first_pass.py) unless a formula is given), *estimate*, or
*suspected* (a mechanism I can argue but have not shown). Nothing here is simulated or measured yet.

**Weights are provisional** and in my own words, because the must-fix, should-fix and later definitions are in
`ROUNDS.md`, which I had not opened: **A** = I would not order before it is settled; **B** = decide before the order,
or before the board goes into the machine; **C** = a bench check, a note or a later revision.

**So far there is no A.** Nothing I found says that round 4, built as drawn, would fail on the bench or damage the
laser or the head when wired as PR 506 draws it with the right polarity.

## The circuit matches its files

`checks/netlist_three_ways.py` (mine) reads `design.py`, the schematic's exported netlist and the board file with its own
small parser and compares the net on every pin: 227 parts (9 not fitted), 685 pins, no difference and no pin missing
either way (*files*). A wrong net planted on U57 pin 4 in a copy is caught (exit 1). So what follows is about one
circuit, not three.

## Findings

### C1. A reversed J1 is a dead short of the cabinet's 24 V through the board's ground, and nothing fuses it (B, off-board)

- **Place:** J1, R37, the Pico's USB ground; PR 506 wire 200 (X3:34 to X4:31) and wire 201 (X3:30 to X4:32).
- **What goes wrong:** F1 and D1 sit in the + leg only. J1 pin 2 is board `GND`, which R37 (0 Ω) ties to the box and
  the box's stud ties to PE, and which the Pico's USB shell ties to the Pi's ground. PR 506 bonds the 24 V supply's 0 V
  to PE (X2:8 to X1:9) and ties the Pi's ground to that 0 V (wire 206). With the two cores swapped at the J1 plug,
  +24 V lands on `GND`: the current runs feed core, `GND` copper, R37, box, PE, and in parallel through the USB cable's
  ground and the Pi. F1 and D1 are not in that loop. The feed comes straight off the bridged +24 V field group of a
  10 A supply: the plan has one DC fuse (F1, the heater) and breakers on the mains side only. The same is true of a
  short between the cores anywhere along the feed.
- **How I know:** *files* (`design.py` lines 112 to 147; `make_wiring.py` lines 61 to 64, 304, 378 to 380, 461 to 463;
  `out/field-cables.csv`: `scan_24v` is 5 × 20 AWG, 1.41 m needed). *Calculated:* 47 mΩ per core, about 200 A
  prospective, so the supply's own limit sets the current: about 15 A, which is 11 W in an 0805 jumper rated 0.125 W.
  When R37 opens, all of it goes through the USB ground (about 3.8 V across a 1 m cable's ground wire). *Estimate:* the
  supply's limit and how long it holds it (from memory of the maker's sheet; to be read).
- **Smallest fix:** no board change. In PR 506, a fused terminal (1 A to 2 A) in the + feed at X4:31, which also
  protects the 20 AWG cores. In PR 649, one line before J1 is first plugged in the machine: plug out, meter on the
  plug, + on pin 1. A reversed plug on a floating bench supply is harmless (D1 blocks); the checklist can prove that
  with a current-limited supply.
- **Second confirmation:** to do (fault loop from the board file's copper, and the supply's data sheet).

### C2. The Pico can hold permits P1 and P2 true (B)

- **Place:** `IN1`, `IN2`, `IN4`: Pico pins 29 (GP22), 31 (GP26), 34 (GP28) sit directly on the nets that feed U50
  and U51's A input, behind 10 kΩ pull-ups (R51, R52, R54).
- **What goes wrong:** the permit section is described as pure logic that the RP2350 cannot influence except through
  `GATE_REQ`. That holds for the latch (U56: `BTN` only), for `PERMIT` and `P2_OK` (read through 1 kΩ, R64 and R65) and
  for `ARM` (a Pico pin fighting U11 cannot light the arm opto). It does not hold for P1 and P2: a pin driven low reads
  as "opto lit", so firmware that drives GP22 and GP26 low makes `P1_OK` true with the oxygen high and the valve
  closed, and toggling GP28 keeps `P2_OK` true with the host dead. The LEDs D60 and D61 then show a true state, and a
  person pressing RESET sets the latch. PR 556's firmware leaves these pins as inputs (GP28 is never touched), so this
  takes a firmware fault or the wrong firmware.
- **How I know:** *files* (`design.py` lines 155 to 160, 221 to 223, 428 to 438). *Calculated:* the pin has to sink
  0.33 mA; the pad's weakest setting is 2 mA. *Data sheet:* RP2350 pad drive.
- **Smallest fix:** on this board, firmware: set the pads' output-disable bit for GP22, GP26, GP27 and GP28 at boot,
  check it in the self-test, and say in `spec.md` that P1 and P2 rest on that. In a later board, a buffer between each
  input net and the Pico pin. A series resistor is not a fix here: 10 kΩ against the 10 kΩ pull-up leaves the net at
  1.65 V, which is neither level, and 100 kΩ (3.0 V, safe) is too weak to pull an RP2350 pad low (erratum E9).
- **Second confirmation:** to do.

### C3. U27 decides between "gate" and "no gate" on a 4 % margin while the laser side powers up or loses +5V_L (B)

- **Place:** U27 (UCC27517) pins 3 and 4, R33, R31, Q2, U21, U22, PS2.
- **What goes wrong:** PR 556's firmware sends frames and its heartbeat all the time, so `ARM` is true whenever the
  Pico runs, and with USB connected the Pico runs before the 24 V arrives. The arm opto's LED is then lit while
  `+12V_L` and `+5V_L` ramp. Once U21 pulls `NARM` low, Q2 is off and IN+ sits at 0.958 × `+5V_L` (R33 10 kΩ against
  U27's 230 kΩ pull-down), while IN− sits at `+5V_L` (R31, gate opto dark). U27's lockout releases at 4.2 V (3.7 to
  4.65 V), where `+5V_L` is near 2.2 to 2.5 V, right at the input thresholds (2.2 V typical, 2.4 V maximum, no
  minimum). With equal thresholds IN− reads high first and the output stays low. If IN+'s threshold is more than 4 %
  below IN−'s, IN+ reads high first and the output goes high until IN− follows: a pulse of about 4.5 V on `GATE_OUT`
  for as long as `+5V_L` takes to rise through the difference. The same race, at 12 V, happens the other way round if
  `+5V_L` drops out alone (U22 failing or shutting down hot) while `+12V_L` stays up. The data sheet gives no matching
  between the two inputs.
- **What limits the harm:** the laser must be on and enabled at that moment; the firmware holds the DAC at zero when
  no vector is marked; and the laser needs about 20 µs of gate.
- **How I know:** *files* (`design.py` lines 333 to 356); *data sheet* (UCC27517 thresholds, lockout and pull
  resistors: `datasheets/LIMITS-logic-gate.md`); *calculated* (0.958, the lockout crossing); *suspected* (whether U21
  pulls low at 2.2 V, and how far the two thresholds differ in one chip).
- **Smallest fix (candidate, to be simulated):** R33 from 10 kΩ to 100 kΩ, a value already on the BOM. IN+ is then
  0.70 × `+5V_L` (0.62 to 0.75 over ± 30 % on the internal 230 kΩ): still 2.9 V or more when armed at `+5V_L` =
  4.75 V, against the 2.4 V it needs, and it crosses its threshold only when IN− is far above its own. The other way
  is a resistor from `ARM_L` to `GND_L`, which needs a footprint.
- **Bench check either way:** USB in, firmware running, laser plug out, scope on TP44 (`GATE_OUT`) with a single
  trigger at 1 V: switch the 24 V on and off 20 times, and sweep it slowly down through 11.6 V and back up.
- **Second confirmation:** to do (ngspice with a behavioral driver over threshold mismatch and ramp rate).

### C4. Nothing shows that `PERMIT` stays clear through power-up and supply dips with every permit true (C, bench)

- **Place:** U56, U51, U53, R11/C15 (`WD_CLR`), R63/C64 (`BTN_RC`).
- **What goes wrong:** U56 has no power-on reset; it is held clear because U51's output starts low. That rests on
  U51's internal power-on reset (both makers claim one, neither gives a threshold or a ramp condition), because the
  external clear is a bare RC that tracks a slow supply ramp. After a dip of the 3.3 V rail, `BTN_RC` lags below the
  rail and reads as a pressed RESET for about a millisecond; the latch then stays clear only if U51 was cleared by the
  same dip. With both RCs equal (10 kΩ, 100 nF) the order comes down to two parts' thresholds. I could not find a
  sequence that sets the latch with nominal parts, and I cannot prove there is none from the data sheets.
- **How I know:** *files*, *data sheet* (74LVC1G123, both makers); *suspected*.
- **Smallest fix:** a bench step, since PR 649's list powers up with J4 unwired and so never tests this: with IN1 and
  IN2 on, the host beating and nobody touching RESET, cycle the supply 20 times in each order (24 V only; USB then
  24 V; 24 V then USB), then interrupt the 24 V for 1, 3, 10, 30 and 100 ms. D62 must stay dark every time.

### C5. `GATE_OUT` is not short-circuit proof (C)

- **Place:** R34 (100 Ω, 0603), J3 pins 1 and 2.
- **What goes wrong:** *calculated:* a short on the gate pair puts 1.44 W in R34 while the gate is high, and a 50 Ω
  input 0.64 W, against 0.1 W. It burns open, which fails safe, but the board needs a repair. Into the 6 mA input the
  laser's guide values give, it is 3 mW.
- **Smallest fix:** none before the laser's input has been measured on arrival (C11). Then choose R34 for it; 1 kΩ
  would survive a short and still give 8 V into 2 kΩ.

### C6. 24 V on IN4 overloads it (C)

- **Place:** R44 (470 Ω, 1206), U44; X4:30 sits beside three 24 V terminals.
- **What goes wrong:** *calculated:* 48 mA in an LED rated 50 mA and 1.1 W in a 0.25 W resistor. It fails toward "no
  heartbeat", which is safe. Known from the thread as "5 V at most".
- **Smallest fix:** none on this board; a label at X4:30.

### C7. The bring-up list leaves protective functions unproven (B for the list, nothing on the board)

Against PR 649's `CHECKLIST.md`, with a bench supply, a meter and a scope:

| Function | Tested by the list? | A step that would do it |
|---|---|---|
| The second way to turn the gate off (`ARM` through U21 and Q2 into U27 IN+) | no (the list says so) | clip U20 pin 6 to `GND_L` with frames running: TP44 goes to 12 V; stop the frames: it must fall within 40 µs |
| The 0-10 V output and its clamp (Q1) | no | DAC at full scale with frames running: TP43 reads 10.0 V; stop the frames: under 0.1 V |
| J2's four drivers and the STATUS receiver | no | scope each pair at J2; a loopback plug from SYNC± to STATUS± and read the status word |
| `PERMIT` clear at power-up and after dips with permits true | no | C4's step |
| No gate pulse when the laser side powers up or down with the firmware running | no | C3's step |
| Reverse polarity (D1) | no | a floating supply limited to 50 mA, reversed: 0 mA |
| The TVS diodes (D2, D10, D11, D20 to D25) | no | diode test with the meter, both ways, shows they are fitted the right way round; their clamping cannot be tested without stressing them |
| The isolation barriers | no | meter between `GND`, `GND_H`, `GND_L` and `0V_F` on the bare board: open circuit; they cannot be proved at voltage with those three tools |
| The optos' common-mode immunity | no | cannot be tested without a kV/µs pulser |
| F1 | continuity only | cannot be tested without blowing it |

### C8. Nothing in hardware ties the gate to the head's link (C)

- **Place:** PS1, U30, U31 to U38 against U13 and U57.
- **What goes wrong:** if the head side loses power or the cable comes off, the frame watchdog still sees `XY_SYNC` on
  the logic side and the gate stays under firmware control. The firmware notices from the status word (all ones) and
  stops; until then the laser can be on with the mirrors uncommanded. `T_max` is the hardware backstop.
- **How I know:** *files*; `frame_ok` in PR 556.
- **Smallest fix:** none on the board; state the firmware's reaction time as a requirement and test it (pull J2 during
  a dry run and time `GATE_REQ`).

### C9. Three return paths for the board's 0 V (C, known in part)

- **Place:** J1 pin 2, R37 to the box and PE, the USB shell to the Pi.
- **What goes wrong:** with the 0 V core open at X4:32 or J1, the board keeps running with its supply current
  returning through PE and the USB shield, and nobody notices. X4:32 also carries `0V_F` on a twin ferrule; losing
  that drops all four inputs, which is safe.
- **Smallest fix:** a decision for whoever owns the grounding plan (R37 as 0 Ω or 1 MΩ with C51); a meter check of
  the 0 V core at bring-up.

### C10. `T_max` restarts at every gate edge (C, design limit)

- **Place:** U52 (B and CLR both on `GATE_DRV`).
- **What goes wrong:** the window limits one unbroken gate pulse. A gate train of any frequency, with gaps of a few
  nanoseconds or more, gets a fresh window each pulse, so the timer does not bound the dose on a stationary spot.
- **Smallest fix:** none; say it in `spec.md` so nobody reads `T_max` as a dose limit.

### C11. The laser end is still unknown (C)

- **Place:** J3 and the laser's MODULATION and analog inputs.
- **What goes wrong:** the 2015 unit's inputs are guide values. Three things decide whether J3 suits it: its input
  resistance (R34, C5), what it does with the gate input open or unplugged, and what it emits at 0 V on the analog
  input (the 1 to 10 V scale says 10 % at 1 V).
- **Smallest fix:** three measurements on arrival, before J3 is plugged: resistance and open-circuit voltage of both
  inputs with a meter, and emission with the gate input open.

### C12. U52 is triggered in a way the function table does not list (C)

- **Place:** U52 pins 2 and 3.
- **What goes wrong:** B and CLR rise together. Both makers' tables give B rising with CLR high, or CLR rising with B
  high, never both at once. Nexperia's logic diagram shows the trigger as the AND of the three inputs with the reset
  released one stage earlier, so one edge should start one pulse (*reading of a figure*).
- **Smallest fix:** none. Bring-up step 5 (`T_max`) shows it on the first board; if it failed, the gate would never
  open.

### C13. The firmware heartbeat has little margin (C)

- **Place:** U12, R38, C52 against PR 556's `tick()`.
- **What goes wrong:** *calculated:* the window is 5.0 ms nominal and about 3.6 ms at worst (1 % resistor, X7R over
  tolerance and temperature, no minimum for the chip's constant). The firmware gives one rising edge every 2 ms. One
  late tick of more than about 1.6 ms drops `ARM` for a moment, which cuts the gate and clamps the output and then
  lets them back.
- **Smallest fix:** none on the board; on the bench, log the longest gap between `WD_HB` edges under USB load.

### C14. Smaller notes (C)

- **STATUS fail-safe bias:** 268 mV nominal, 257 mV worst case against the receiver's 200 mV (*calculated*).
- **U22 (78L05, SOT-89):** 0.29 W typical, 0.44 W at worst (*calculated*).
- **0-10 V accuracy:** full scale 10.02 V; −0.5 % into 10 kΩ, −1 % into 5 kΩ (*calculated*).
- **STATUS sampling in PR 556's PIO:** the pin is read about 100 ns after the clock's rising edge (earlier still
  through the input synchronizer), so it reads the previous bit as long as the round trip through isolators, drivers,
  cable and head is between about 100 and 500 ns. The firmware's `status_shift` has to absorb that one bit (*files*,
  *estimate*).
- **Gate and arm opto LED current:** about 10 mA nominal, 6.3 mA at worst (low rail, high forward voltage), which is
  the part's recommended minimum (*calculated*).
- **J2 carries no signal ground;** `GND_H` finds the head's ground through the STATUS bias resistors. Fine at DC.
- **The heartbeat's source** (a USB GPIO adapter) is not chosen yet, so IN4's far end cannot be checked.
- **The Pico's USB cable** is not in PR 506's cable list.
- **The buck's ripple capacitor C7** (3.3 nF) equals the data sheet's minimum (3.33 nF by its equation 7).

## Checked and found right (no finding)

- Every diode, LED, FET, regulator, opto and logic pin in `design.py` against the standard pinouts.
- The polarity of the whole chain: gate request, arm, dwell window, permit, both optos, U27, Q1 and Q2.
- LM5164: output 4.99 V, 396 kHz, 0.30 A ripple, on at 12.45 V and off at 11.6 V, minimum on-time, ripple network.
- No path back-feeds `+5V` from USB (D3), and USB alone leaves the head and laser sides off with both outputs at 0 V.
- The Pico's pins during reset and in BOOTSEL: `GATE_REQ` and `WD_HB` are held low by 4.7 kΩ; the DAC isolator's
  inputs default low, so no write happens.
- A Pico pin cannot force `ARM`, `PERMIT` or `P2_OK`.
- The 24 V inputs: 3.2 to 5.2 mA over 19.2 to 28.8 V, 0.13 W at most in a 0.25 W resistor.
- The head's ± 15 V has its own cable and connector in PR 506, so none of it is on J2's unused pins.
- The feed and the USB cable are short (about 1.4 m of cable route from the cabinet), so neither length is a concern.

## Still to do before the comparison

Simulations for C3 and C4, F1's hot-plug stress against its melting figure, the header drawings for the wrong-plug
case (can J4's plug enter J3?), the parts-at-limits table, the supply-order table and the far-end table.

---

## Version 2: added on 2026-12-25 at 16:27 UTC, still before opening the earlier reviews

Version 1 above is left as it was pushed (commit `6ffce9f9`, 15:54 UTC). This part adds what my own checks and the
data sheets showed after it, and corrects three of its entries. `ROUNDS.md`, `review/`, `round4/adversarial/`,
`round4/checks/`, `round4/circuit-checks/`, `round4/part-checks/` and `round4/README.md` were still unopened.

**Not cold in one more way.** Two greps printed lines I had not meant to read: one fragment of `design/spec.md`
section 7 ("mismatch, which drops ARM within about 40 µs (§3), and with it U21 and U27's IN+. This also catches a
fault"), and about fifteen lines of the folder's `README.md` that name earlier results (the 104 mV clamp on an MCU
reset, the 41-201 µs and 162-333 ms permit times, 75-134 ms and 324-574 ms for the dwell limit, and that a power-up
bug in P2 was found and fixed). None of them changed a finding below.

**New labels.** *simulated* now appears: [`checks/u27_race.py`](checks/u27_race.py) (a time-stepped behavioral
model), [`checks/f1_hotplug.py`](checks/f1_hotplug.py) and [`checks/in2_coil_kick.py`](checks/in2_coil_kick.py)
(ngspice). *measured on the files* means read from `design.py`, the netlist or the board file by my own scripts.

### Corrections to version 1

- **C3 goes from B to C, and its candidate fix was wrong.** *Simulated* (`u27_race.py`, agreeing with its closed form
  within 0.2 µs): the pulse needs three things at once: U27's lockout releasing before IN− reads high, IN+'s threshold
  more than 4.2 % below IN−'s, and U21 already pulling low. With typical values (lockout 4.2 V, U22 dropping 1.7 V)
  there is no pulse. At the enabling corner (lockout 3.7 V, drop 1.9 V, 3 ms ramp) it is 4.8 µs at 5 % mismatch,
  22 µs at 8 % and 89 µs at 20 %, about 4 V high; with `+5V_L` dropping alone it is 4 to 79 µs at 12 V. Of 4,320
  data sheet corners, 297 give a pulse (a count, not a probability). **R33 at 100 kΩ removes the race but breaks the
  armed level:** with Q2's leakage at its limit, IN+ cannot reach the 2.4 V it needs (47 kΩ gives 0.77 V). What does
  work is about 22 kΩ from `ARM_L` to `GND_L` (2.60 V armed at the worst corner, no pulse in any corner), which needs
  a footprint, so it belongs to a later board. For this order: the bench check stays, and the firmware can remove the
  case by holding its heartbeat off until `LASER_PG` has been high for about 50 ms.
- **C4's reason was partly wrong.** The Pico's regulator starts at 1.65 to 1.8 V and ramps 3.3 V in 0.65 ms (1 ms at
  most; *data sheet*, Richtek RT6150B), so there is no slow ramp for the RC to track. `BTN`'s only rising edge at
  power-up comes while the latch is still held clear. What remains is a narrow window of dip depth with unlucky
  thresholds. Weight unchanged (C, a bench step).
- **C1, one more reason:** F1's interrupting rating is 50 A (*data sheet*), and the prospective current at J1 is
  about 70 to 120 A (*calculated*: a 10 A supply's output capacitors through 1.4 m of 20 AWG). A cabinet fuse settles
  both.
- **C14, U22:** recomputed at 0.23 W typical and 0.42 W with every part at its data sheet maximum (see C19).

### C15. IN2 sits on a solenoid coil that has no flyback diode (B, off-board)

- **Place:** J4 pin 2, R42 (4.7 kΩ, 1206), D52; PR 506's X3:22 and X4:28, relay KA4, valve G-04.
- **What goes wrong:** PR 506 lands IN2 on the + terminal of G-04's 24 VDC coil ("TRACE_SAMPLE coil sense"), and
  its cable core tables name a suppressor only for G-01's plug. When KA4 opens, the coil's current has to go
  somewhere, and the board's input is one of the places: D52 conducts and R42 takes the voltage. *Simulated*
  (`in2_coil_kick.py`, a 0.44 A coil, inductance swept 0.1 to 1 H): with a clean contact opening, 1.7 to 2.0 kV
  across R42 and 10 to 97 mJ in it; with the contact arcing at 400 V, 376 V and 3 to 31 mJ, for 0.1 to 1 ms. A 1206
  thick-film resistor is typically rated 200 V working and 400 V overload. With a diode across the coil: 2.9 V.
  The likely end is R42 drifting or opening, which is fail-safe (no permit) but a dead input, plus fast transients on
  a cable that also carries the O₂ permit and the heartbeat.
- **How I know:** *files* (PR 506 `make_wiring.py` wire 524, `cores.py` valve tables); *simulated* and *calculated*
  (closed form within 0.4 % on energy); the coil's current and inductance are *estimates* (a 10 W-class DC coil).
- **Smallest fix:** a diode (1N4007 class) across G-04's coil leads in junction box J3, cathode to +, in PR 506. No
  board change.

### C16. The permit's RESET cannot be pressed once the box is closed (B, off-board)

- **Place:** SW2 and J9 on the board; the enclosure; PR 506; PR 556's supervisor.
- **What goes wrong:** the latch needs a RESET press after every permit loss: at each power-up, whenever the O₂
  relay or the valve drops, and whenever the host's beat pauses for more than 0.17 to 0.32 s (*calculated*), which
  includes every restart of the supervisor. PR 556's supervisor asks the operator for that press. SW2 is on the board
  inside a die-cast box whose lid is on six screws, J9 is a bare 2-pin header "to a panel push button on the box",
  and neither the enclosure model (cutouts for the D-sub, three terminals and USB only) nor PR 506 nor any parts
  list has that button. People will run with the lid off (no shielding, 24 V parts exposed) or wire something of
  their own to J9.
- **How I know:** *files* (`design.py` J9 and SW2 notes; `enclosure/scan_enclosure.py` cutout list; PR 506
  README 3.8 and `make_wiring.py`; PR 556 README row S4).
- **Smallest fix:** a momentary push button on the box, wired to J9, added to the enclosure drawing and the parts
  list. No board change. A shorted button or wire only makes RESET impossible (the latch clocks on the press edge).

### C17. Five head lines rest on the Pico's pad pulls while it is in reset or in BOOTSEL (C)

- **Place:** `XY_CLK`, `XY_SYNC`, `XY_X`, `XY_Y`, `XY_Z` between A1 and U31/U32; also U10 pin 2.
- **What goes wrong:** *measured on the files* (`checks/pins.py`): these nets have no resistor. In reset each rests on
  the RP2350 pad's pull-down (36 to 113 kΩ, *data sheet*) against the default-high isolator's input current (up to
  20 µA, *data sheet*; no resistor value given). *Calculated:* 0.3 V typically, up to 1.3 to 2.3 V in the worst
  corner, which is inside the isolator's undefined band (1.0 to 2.3 V). The head could then see chatter instead of a
  quiet line while the Pico is being flashed. The gate stays off (R8, R9, and `ARM` needs the heartbeat).
- **Smallest fix:** none for this order. Bench: with the Pico held in reset, a meter on TP10 to TP13 and a scope on
  J2. A later board can add 10 kΩ pull-ups.

### C18. STATUS is sampled close to its bit edge (C, firmware)

- **Place:** PR 556 `xy2_100.pio` against U31, U33, the cable, the head, U38 and U32.
- **What goes wrong:** the PIO reads STATUS about 87 ns after CLK rises (*files*; no input-synchronizer bypass is
  set). The round trip is about 84 ns plus the head's delay with typical parts, and up to about 190 ns plus the head
  plus 10 ns/m with data sheet maxima (*calculated*: SP3485 driver 17 to 60 ns, receiver 35 to 100 ns, isolators 5 to
  16 ns each way). The sample can fall within tens of nanoseconds of the edge, where one board reads bit n and the
  next reads bit n−1. `status_shift` corrects a fixed shift, not a marginal one.
- **Smallest fix:** in the firmware, sample late in the bit cell; on the bench, scope CLK at TP10 against
  `XY_STATUS` (U32 pin 2; it has no test point) once with the real head and cable.

### C19. U22 (78L05, SOT-89) has little room on paper, and enough copper on the board (C, bench)

- *Calculated* (`checks/limits_and_timing.py`): 0.23 W typical, 0.42 W with every load at its data sheet maximum,
  against the maker's 0.40 W absolute maximum and a 120 °C junction limit (*data sheet*, UMW; no thermal resistance
  given). *Measured on the files* (`checks/regulator_copper.py`): its tab pad is 5.4 mm² and joins a 13 cm² `GND_L`
  pour on the top layer with a solid connection. With 60 to 100 K/W (*estimate* from ST's sibling figures) the
  junction is 59 to 87 °C in 45 °C air. No change. Bench: its case temperature in the closed box, armed and gating.
  If it did shut down hot, that is C3's falling case.

### C20. The AMS1117's output capacitor is not the kind its data sheet names (C, bench)

- U30's sheet says "22µF solid tantalum on the output will ensure stability" and gives no ESR range; C20 is a 22 µF
  ceramic (*data sheet*, *files*). Bench: scope TP30 with the head plugged and unplugged, and through a load step.
- Its input headroom is 1.14 V at the worst corner against a 1.3 V dropout quoted at 0.8 A (*calculated*); at
  0.1 A the dropout is lower, and the drivers work down to 3.135 V.

### C21. The two isolated modules are not the parts their names suggest (C)

- PS1 is an "rlt" part and PS2 an "EVISUN" part (*data sheet* via the LCSC numbers), not Mornsun. rlt's sheet gives
  1000 VDC isolation, where `design.py`'s note says 1.5 kVDC, and says both "no overload protection" and
  self-recovering short-circuit protection. With the head unplugged PS1's load is 18 mA against its 20 mA minimum
  (*calculated*): `+5V_H` then rises above its band, which only the AMS1117 (15 V) sees. No change; in FT-1 all four
  grounds are bonded to PE anyway, so the isolation rating carries no safety function.

### C22. Wrong plugs and neighbor shorts at J3 and J4 (C)

- **Neighbors:** FIN1-FIN2 shorted makes each permit follow the other; FIN3-FIN4 (X4:29-X4:30) puts 24 V into IN4
  (C6) and into the heartbeat adapter's output; `GATE_OUT`-`GND_L` is C5; `AOUT`-`GND_L` at full scale puts 0.21 W
  into R29, an 0603 (*calculated*).
- **Wrong plug:** J3 (4-pin) and J4 (5-pin) are the same 3.81 mm family, side by side. Whether J4's plug, with 24 V
  on it, can be seated in J3 or one pin off depends on the header's end walls, which I could not get from the maker's
  drawing (download refused). *Unresolved.* If it can: 24 V through R41-R43 is current-limited, but FIN pins would
  land on `GATE_OUT` and `AOUT`, whose TVS diodes (15 V and 12 V stand-off) would clamp a 24 V contact with nothing
  but the cabinet's 10 A behind it.
- **Smallest fix:** label the plugs; check the J3 harness's polarity with a meter at the laser end before it meets
  the laser.

### C23. More on the heartbeat (adds to C13)

- `tick()` runs from the main loop and toggles once per call (*files*), and `stdio_usb` "drops it after 2 ms if not
  read". Two replies timing out back to back give a 4 ms gap between rising edges, over the window's worst-case
  minimum of 3.6 ms (*calculated*): `ARM` blinks, the firmware latches fault HW, the job stops. Fail-safe, but a
  nuisance trip tied to how fast the host reads.
- GP28 (IN4) is never initialized by the firmware, so its pad pull-down stays on: IN4's high level is 2.58 to
  3.03 V (*calculated*), which U51 still reads (1.9 V at most).

### Tables

- **Every part at its limits (item 1):** [`checks/out/limits.md`](checks/out/limits.md), 41 rows; 8 are outside
  their limit and each says what follows: L1's saturation current against the buck's peak limit (only in a fault),
  PS1's minimum load, U30's headroom, U22, R44 (C6), R34 (C5), R29 (C22) and R37 (C1).
- **Every IC pin (item 2):** [`checks/out/pins.md`](checks/out/pins.md), 40 ICs and 294 pins: no input without a
  driver or a pull, no two outputs on one net, 39 driver-to-receiver level pairs all inside their thresholds, one
  chip with inputs on another rail (U27, whose IN+ and IN− hang on `+5V_L`: C3), nine isolator inputs that depend on
  the Pico's pads in reset (C17; the three DAC lines agree with their isolator's default-low).
- **The timing chain (item 4):** [`checks/out/timing.md`](checks/out/timing.md).

| Timer | Minimum | Nominal | Maximum | Against |
|---|---|---|---|---|
| Frame watchdog (U10) | 26.9 µs | 31.9 µs | 37.4 µs | a frame every 10 µs: one missing frame passes, three do not |
| Firmware heartbeat (U12) | 3.64 ms | 4.99 ms | 6.19 ms | an edge every 2 ms: C13, C23 |
| Host heartbeat P2 (U51) | 169 ms | 247 ms | 324 ms | a beat at 20 Hz or faster: two lost beats pass on every board |
| T_max, JP2 open (U52) | 70 ms | 99 ms | 126 ms | the firmware's `board_gate_max` is this board's measured value |
| T_max, JP2 fitted | 300 ms | 426 ms | 543 ms | the same |
| Power-on clear (R11, C15) | 0.45 ms | 0.65 ms | 0.98 ms | the Pico's 3.3 V ramp, 0.65 ms |
| Frames stop to gate off | 26.9 µs | 31.9 µs | 37.7 µs | the bring-up step's 40 µs |

All *calculated* from `design.py`'s values with 1 % resistors, C0G at 5 %, X7R over tolerance, temperature and
aging, and the chip's constant at ± 7 to 10 % (*estimate*: the data sheet gives a typical curve and one maximum).

### What the outputs do in each supply state (item 3)

*Reasoned* from the netlist and the data sheets unless a check is named; PR 556's firmware behavior is *files*.

| State | Gate at J3 | 0-10 V at J3 | Head lines at J2 | Notes |
|---|---|---|---|---|
| Nothing powered | 0 V through 10.1 kΩ | 0 V through 100 kΩ | undriven (12 kΩ or more) | |
| USB only | 0 V (U27 unpowered, R35) | 0 V | undriven | the logic is alive: `ARM` true, and `PERMIT` can be set with the field inputs on. `LASER_PG` is low, so the firmware refuses to arm. |
| 24 V arrives after USB | C3's race, then low | zero (the DAC resets to zero) | frames start | the one order in which the laser side powers up with `ARM` true |
| 24 V only, no host | low: P2 is false, so `PERMIT` is false | zero (the firmware holds the DAC at zero; `ARM` is true, so the clamp is off) | frames | |
| 24 V sagging to 11.6 V | falls with `+12V_L` in under 1 ms (*estimate*) | falls with its supply | stop | the logic outlives both isolated sides (the Pico's regulator runs down to 1.8 V) |
| 24 V hovering at 11.6 to 12.45 V with USB in | C3's race at each restart | zero | stop and start | the firmware latches fault HW at the first drop |
| PS2 (laser side) drops alone | falls with `+12V_L` | falls | unaffected | `LASER_PG` low: the firmware aborts within a loop pass and stays faulted. The hardware alone would gate again on return: nothing in it knows the laser side was away. |
| `+5V_L` drops alone (U22) | C3's falling race at 12 V, then low | about zero (the DAC is dead; Q1's clamp is released) | unaffected | |
| PS1 (head side) drops alone | **unchanged by hardware** (C8) | unchanged | undriven | STATUS reads all ones, so the firmware aborts within a frame and a loop pass |
| 3.3 V missing (Pico out or disabled) | low (both optos dark) | clamped | static high (isolator default) | |
| Pico in reset or BOOTSEL | low within 3.6 to 6.2 ms (`ARM` drops) | clamped | C17 | |
| Field 24 V on, board off | 0 V | 0 V | undriven | the optos only sink into unpowered inputs |

### Still open after version 2

The public XY2-100 and laser interface documents (item 5, a helper is reading them), the header drawing for C22, and
second confirmations for whatever ends up above "later".
