# Cold findings: the round 4 circuit in the machine (version 1)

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
