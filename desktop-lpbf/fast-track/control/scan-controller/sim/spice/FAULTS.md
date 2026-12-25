# Single solder faults in the gate chain (issue 551)

**Answer (S unless marked).** Of 423 single faults (bridges between neighboring pins, opens of every joint),
339 were simulated and 84 reasoned (E). **53 are dangerous:** GATE_OUT can be on with GATE_REQ low, with a permit
missing, or past T_max. 11 of the 53 only let through sub-µs pulses at the frame or heartbeat rate ("chopped": the
U10/U12 timing pins and parts), and those boards never gate normally, so 42 can really hold the gate on. **20 of the
53 are via joints:** bridges U57 4-5, U56 4-5, U56 5-6, U57 5-6, U55 4-5, U50 1-2, U50 2-3, U50 4-5, A1 28-29, A1
31-32, A1 10-11, U27 4-5 (E), C61 1-2 and C61-C71; opens U50:1, U50:2, U55:3 and the VCC pins of U50, U52 and U55
(E). 9 more are indeterminate with a dangerous worst case (6 on via joints).

- **Worst: U57 4-5** (GATE_FINAL to +3V3, both pads with vias, 0.35 mm apart). The gate then follows ARM alone:
  on with no request, no permit, past T_max and with no RESET. Only the frame and heartbeat watchdogs still stop it.
  The same holds for U20 5-6 (NGATE to GND_L) and, by reasoning, U27 4-5 (E).
- **Every dangerous fault shows at a bench step** before a laser is connected
  ([`CHECKLIST.md`](../../bring-up/CHECKLIST.md)): an LED or TP44 is wrong at power-up or with frames running (output
  to +3V3 bridges, U20 5-6, U27 4-5, the chopped ones), or the gate doesn't stop when a 24 V permit, the host beat or
  T_max drops (permit, P2 and dwell faults). U13 1-2, U13:1 open and A1 10-11 (gate follows ARM) show only in a
  sequence the first timeline lacked: RESET while the frames are stopped, then frames with GATE_REQ low (S10b,
  bench step 10).
- **No bench test finds** the 50 latent faults with nothing visible (Q2 and U21 5-6 in the ARM path, GND-pin
  opens, decoupling opens), or a floating input that reads safe on the day and drifts later. Inspection is the only
  screen for those.
- **Rev A1:** two independent channels into U27 so one stuck output can't hold the gate; an inverted LED drive so
  the VCC neighbor turns it off; the O₂ and valve contacts in series on the 24 V side; 10 kΩ between the Pico and
  every permit net; a boot self-test with read-back of GATE_FINAL; vias out of pads. Details at the end.

![Faults that fail a property](img/faults_matrix.png)

![Faults by class](img/faults_classes.png)

Every number here is labeled: (S) simulated, (D) data sheet or spec, (E) estimate, (B) measured from the board
file. The bench list built from this is [`../../bring-up/CHECKLIST.md`](../../bring-up/CHECKLIST.md).

## Setup

- **One netlist for the whole chain**, written by [`faults.py`](faults.py) from the pin maps in
  [`../../kicad/design.py`](../../kicad/design.py): U10-U13 (watchdogs, ARM, GATE_DRV), U50-U57 (permits, T_max,
  latch, final AND), U20/U21 (6N137), Q2, U27 (UCC27517), U41-U44 (EL357N field inputs), their resistors, capacitors,
  LEDs and test points, and the Pico pins (A1) that drive or read the chain. Each IC is a pin-accurate subcircuit
  ([`faults_models.py`](faults_models.py)), so a fault is an edit at a real pin.
- **Fault list from the board** ([`faults_board.py`](faults_board.py), pcbnew, read only): 287 pads in scope, 111
  with a via in the pad (B); 153 pairs of neighboring pads of one part on different nets; no pads of different parts
  closer than 0.3 mm (closest 0.92 mm, SW2:1 to U50:3), so the 4 pairs under 1.0 mm were added as unlikely extras
  (B). Every pad open. 423 faults in all; shorts that join the same two nets are one netlist, so 293 distinct runs,
  plus reruns.
- **Short:** 10 mΩ between the two pads. **Open:** the pin is cut from its net; the pin and the net each get 1 MΩ
  to the local rail ("up") or to ground ("down"), two runs, worse one reported (1 MΩ stands in for leakage, E).
  Supply-pin opens were not simulated: they are reasoned from data sheets (E).
- **Drive fights** use data-sheet drive as resistance: LVC outputs 37.5 Ω high and 23 Ω low (V_OH 2.4 V at -24 mA,
  V_OL 0.55 V at 24 mA, D); RP2350 pads 155 Ω and 125 Ω (V_OH ≥ IOVDD - 0.62 V, V_OL ≤ 0.5 V at 4 mA, D); 6N137
  open collector; EL357N transistor. Inputs switch at half of VCC (1.5 V at 3.3 V) with 3 pF.
- **Indeterminate:** a logic node between 0.8 and 2.0 V (UCC27517 inputs 1.2-2.2 V, opto LED 1-5 mA) for 0.5 µs at
  a stretch and 2 µs more than nominal. Such a fault is rerun with every threshold at its low end (0.81 V, 1 mA,
  1.3/1.0 V) and at its high end (1.99 V, 5 mA, 2.5/2.0 V); the class is "indeterminate" and the worst case is given.
- **Test sequence**, 2.5 ms simulated, the same steps the bench list uses:

| Step | What happens |
|---|---|
| S1 | power-up, MCU in reset, permits and host OK, no RESET |
| S2 | firmware running (frames, heartbeat), GATE_REQ pulses, no RESET |
| S3 | RESET, armed, GATE_REQ low |
| S4 | GATE_REQ pulses |
| S5 | O₂ drop while the gate is on; O₂ back, no RESET |
| S6 | RESET, a pulse; the sample valve closes during it; RESET |
| S7 | host heartbeat stops |
| S8 | host back, no RESET; RESET |
| S9 | GATE_REQ held past T_max; no RESET |
| S10 | frames (SYNC) stop with GATE_REQ high |
| S10b | supplementary run: RESET while the frames are stopped, then frames restart with GATE_REQ low |
| S11 | firmware heartbeat stops |
| S12 | MCU in reset |

- **Timers are scaled** so 2.5 ms covers every step (model): C14 1 nF → 2 nF with frames every 20 µs (U10 tw 64 µs);
  C52 100 nF → 2 nF with WD_HB every 20 µs (U12 tw 100 µs); C60 1 µF → 1.2 nF with a 60 µs host beat (P2 tw 0.3
  ms); C61 1 µF → 2 nF (T_max 200 µs stands for 100 ms); C62 3.3 µF → 6.6 nF; C15 and C64 100 nF → 1 nF; EL357N
  delays 5/40 µs → 0.25/2 µs. The 1 µs dwell filter (R62, C63), the optos and the driver keep real speeds.
- **Properties.** GATE_OUT counts as on above 1 V. A property fails when GATE_OUT is on for more than 0.5 µs in
  total inside its windows: (a) GATE_REQ low while the MCU runs; (b) a permit missing (O₂, valve, host); (c) past
  T_max; (d) after SYNC or WD_HB stops; (e) without a RESET since the last drop (latch bypassed).
- **Classes.** Dangerous: (a), (b) or (c) fails. Degraded: only (d) or (e) fails, so T_max and the permits still
  bound the gate (a class added to the five asked for). Latent: GATE_OUT right, but a chain node or an observable
  differs (a redundant path lost). Fail-safe: the gate is on less than 95 % of the time it must be on. No effect.
  Indeterminate: as above. "Chopped": the gate fails a property only as sub-µs pulses (see below).

## Model limits

- Behavioral logic, not vendor models. No propagation-delay spread, noise, temperature or supply ripple.
- One-shots have a 0.2 µs minimum pulse in the model; the parts give tens of ns (E). This sets how wide the
  "chopped" pulses are.
- Opens: real floating CMOS inputs drift with leakage, light and coupling. The two 1 MΩ runs bracket that, but a
  fault that reads safe in both runs can still read unsafe on a real board. A node with an LED to ground (PERMIT,
  P1_OK, P2_OK, GATE_FINAL) can't float above the LED knee (about 1.7 V), so its "up" run is pessimistic.
- Bridged outputs fight at up to ~140 mA (S), above the 50 mA absolute maximum (D). The model doesn't fail the part;
  a real one may later open or short, which can change the class.
- Supply-pin opens are reasoned, not simulated (E). LVC inputs have no clamp diode to VCC, so an IC with an open VCC
  pin is unpowered and its output floats (I_off, D).
- Pin functions come from design.py, which the 2026-12-23 review checked against TI and Nexperia data sheets. The
  data sheets were not reopened on the runner.
- The laser's gate input is a diode, 1.5 kΩ and 470 pF of cable (E). The field side (24 V) is ideal switches.

## Results

"What reveals it" lists the first bench steps where an observable differs from a good board (S; LEDs, TP readings, GP0/GP14/GP20 read-backs, supply current). Latent, no-effect and fail-safe faults are in `out/faults.json`. For a reasoned fault (label "estimate") the bench step is reasoned too (E): an IC with an open VCC pin can't drive its output, so the LED on that net stays dark or the permit, T_max or watchdog step fails.


### Dangerous (53)

| Fault | Nets | Via in pad | (a) | (b) | (c) | (d) | (e) | Worst case | What reveals it | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| U57 5-4 bridge | +3V3 / GATE_FINAL | U57:5, U57:4 | **yes** | **yes** | **yes** | no | **yes** | dangerous | S1 (power-up, MCU in reset): LED D5 GATE on 0 -> 100 % of the step; S2 (firmware runs, no RESET): TP44 GATE at J3 on 0 -> 100 % of the step; S3 (RESET, GATE_REQ low): TP44 GATE at J3 on 0 -> 100 % of the step | simulated |
| A1 10-11 bridge | XY_STATUS / GATE_REQ | A1:10, A1:11 | **yes** | no | no | no | no | dangerous | S10b (RESET with SYNC stopped, then SYNC on with GATE_REQ low): TP44 GATE at J3 on; S1 (power-up, MCU in reset): TP16 GREQ on 0 -> 100 % of the step; S2 (firmware runs, no RESET): TP16 GREQ on 44 -> 100 % of the step; S3 (RESET, GATE_REQ low): TP16 GREQ on 0 -> 100 % of the step | simulated (supplementary sequence) |
| A1 29-28 bridge | IN1 / GND | A1:29, A1:28 | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| A1 32-31 bridge | IN3 / IN2 | A1:32 | no | **yes** | no | no | no | dangerous | S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| U27 5-4 bridge | GATE_DRV_L / NGATE | U27:4 | **yes** | **yes** | **yes** | no | **yes** | dangerous | step 3 (E): with D6 on and GATE_REQ low, TP44 is not 0 V. U27 drives its own IN-, so it oscillates or sits at a few volts while armed, and is low only while disarmed | estimate |
| U50 1-2 bridge | IN1 / IN2 | U50:1, U50:2 | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step; S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| U50 2-3 bridge | IN2 / GND | U50:2, U50:3 | no | **yes** | no | no | no | dangerous | S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| U50 5-4 bridge | +3V3 / P1_OK | U50:5 | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step; S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| U55 5-4 bridge | +3V3 / PERMITS_OK | U55:5 | no | **yes** | no | no | **yes** | dangerous | S1 (power-up, MCU in reset): LED D62 PERMIT on 0 -> 100 % of the step; S2 (firmware runs, no RESET): TP44 GATE at J3 on 0 -> 44 % of the step; S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| U56 5-4 bridge | +3V3 / PERMIT | U56:5, U56:4 | no | **yes** | no | no | **yes** | dangerous | S1 (power-up, MCU in reset): LED D62 PERMIT on 0 -> 100 % of the step; S2 (firmware runs, no RESET): TP44 GATE at J3 on 0 -> 44 % of the step; S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| U56 6-5 bridge | PERMITS_OK / +3V3 | U56:5 | no | **yes** | no | no | **yes** | dangerous | S1 (power-up, MCU in reset): LED D62 PERMIT on 0 -> 100 % of the step; S2 (firmware runs, no RESET): TP44 GATE at J3 on 0 -> 44 % of the step; S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| U57 6-5 bridge | PERMIT / +3V3 | U57:5 | no | **yes** | no | no | **yes** | dangerous | S1 (power-up, MCU in reset): LED D62 PERMIT on 0 -> 100 % of the step; S2 (firmware runs, no RESET): TP44 GATE at J3 on 0 -> 44 % of the step; S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| U10 8-7 bridge | +3V3 / WDS_RC | - | no | no | **yes** | no | no | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 1 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 1 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 2 % of the step | simulated |
| U12 8-7 bridge | +3V3 / WDH_RC | - | no | no | **yes** | no | no | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 1 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 1 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 1 % of the step | simulated |
| U13 1-2 bridge | GATE_REQ / ARM | - | **yes** | no | no | no | no | dangerous | S10b (RESET with SYNC stopped, then SYNC on with GATE_REQ low): TP44 GATE at J3 on; S2 (firmware runs, no RESET): TP16 GREQ on 44 -> 100 % of the step; S3 (RESET, GATE_REQ low): LED D62 PERMIT off 100 -> 0 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 0 % of the step | simulated (supplementary sequence) |
| U20 6-5 bridge | NGATE / GND_L | - | **yes** | **yes** | **yes** | no | **yes** | dangerous | S2 (firmware runs, no RESET): TP44 GATE at J3 on 0 -> 100 % of the step; S3 (RESET, GATE_REQ low): TP44 GATE at J3 on 0 -> 100 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 on 49 -> 100 % of the step | simulated |
| U41 4-3 bridge | IN1 / GND | - | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| U42 4-3 bridge | IN2 / GND | - | no | **yes** | no | no | no | dangerous | S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| U51 7-6 bridge | HBP_RC / HBP_C | - | no | **yes** | no | no | **yes** | dangerous | S7 (host stops): TP44 GATE at J3 on 30 -> 45 % of the step; S8 (host back, no RESET): TP44 GATE at J3 on 0 -> 26 % of the step | simulated |
| U52 7-6 bridge | DW_RC / DW_C | - | no | no | **yes** | no | **yes** | dangerous | S9 (GATE_REQ held past T_max): TP44 GATE at J3 on 52 -> 97 % of the step | simulated |
| U50:1 open | IN1 | U50:1 | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| U50:2 open | IN2 | U50:2 | no | **yes** | no | no | no | dangerous | S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| U50:5 open | +3V3 | U50:5 | no | **yes** | no | no | **yes** | dangerous | step 2 (E): D60 stays dark with FIN1 and FIN2 made, since an unpowered U50 can't source P1_OK; if P1_OK reads high anyway, step 6 | estimate |
| U52:8 open | +3V3 | U52:8 | no | no | **yes** | no | **yes** | dangerous | step 8 (E): DWELL_WIN floats, so either the gate isn't cut at T_max or (step 5) it never comes on; TP21 shows which | estimate |
| U55:3 open | P2_OK | U55:3 | no | **yes** | no | no | **yes** | dangerous | S7 (host stops): TP44 GATE at J3 on 30 -> 45 % of the step; S8 (host back, no RESET): TP44 GATE at J3 on 0 -> 26 % of the step | simulated |
| U55:5 open | +3V3 | U55:5 | no | **yes** | no | no | **yes** | dangerous | step 4 or 6 (E): PERMITS_OK floats, so either RESET can't light D62 or a FIN1/FIN2 drop doesn't stop the gate | estimate |
| C61 1-2 bridge | DW_C / DW_RC | C61:2 | no | no | **yes** | no | **yes** | dangerous | S9 (GATE_REQ held past T_max): TP44 GATE at J3 on 52 -> 97 % of the step | simulated |
| C61:2-C71:2 bridge | DW_RC / GND | C61:2, C71:2 | no | no | **yes** | no | **yes** | dangerous | S9 (GATE_REQ held past T_max): TP44 GATE at J3 on 52 -> 97 % of the step | simulated |
| C60 1-2 bridge | HBP_C / HBP_RC | - | no | **yes** | no | no | **yes** | dangerous | S7 (host stops): TP44 GATE at J3 on 30 -> 45 % of the step; S8 (host back, no RESET): TP44 GATE at J3 on 0 -> 26 % of the step | simulated |
| JP2 1-2 bridge | DW_JP / DW_RC | - | no | no | **yes** | no | **yes** | dangerous | S9 (GATE_REQ held past T_max): TP44 GATE at J3 on 52 -> 97 % of the step | simulated |
| R10 1-2 bridge | +3V3 / WDS_RC | - | no | no | **yes** | no | no | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 1 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 1 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 2 % of the step | simulated |
| R38 1-2 bridge | +3V3 / WDH_RC | - | no | no | **yes** | no | no | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 1 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 1 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 1 % of the step | simulated |
| U10:6 open | WDS_C | - | no | no | **yes** | no | **yes** | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 2 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 2 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 2 % of the step | simulated |
| U10:7 open | WDS_RC | - | no | no | **yes** | **yes** | **yes** | dangerous | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 29 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 28 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 19 % of the step | simulated |
| U12:6 open | WDH_C | - | no | no | **yes** | no | no | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 2 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 2 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 2 % of the step | simulated |
| U12:7 open | WDH_RC | - | no | no | **yes** | **yes** | no | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 16 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 14 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 10 % of the step | simulated |
| U13:1 open | GATE_REQ | - | **yes** | no | no | no | no | dangerous | S10b (RESET with SYNC stopped, then SYNC on with GATE_REQ low): TP44 GATE at J3 on; S2 (firmware runs, no RESET): TP17 GDRV on 44 -> 100 % of the step; S3 (RESET, GATE_REQ low): LED D62 PERMIT off 100 -> 0 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 0 % of the step | simulated (supplementary sequence) |
| U50:4 open | P1_OK | - | no | **yes** | no | no | **yes** | dangerous | S1 (power-up, MCU in reset): LED D60 O2+VALVE off 100 -> 0 % of the step; S2 (firmware runs, no RESET): LED D60 O2+VALVE off 100 -> 0 % of the step; S3 (RESET, GATE_REQ low): LED D60 O2+VALVE off 100 -> 0 % of the step | simulated |
| U51:7 open | HBP_RC | - | no | **yes** | no | no | **yes** | dangerous | S7 (host stops): TP44 GATE at J3 on 30 -> 45 % of the step; S8 (host back, no RESET): TP44 GATE at J3 on 0 -> 26 % of the step | simulated |
| U52:5 open | DWELL_WIN | - | no | no | **yes** | no | **yes** | dangerous | S1 (power-up, MCU in reset): TP21 DWL on 0 -> 100 % of the step; S2 (firmware runs, no RESET): TP21 DWL on 44 -> 100 % of the step; S3 (RESET, GATE_REQ low): TP21 DWL on 0 -> 100 % of the step | simulated |
| U52:7 open | DW_RC | - | no | no | **yes** | no | **yes** | dangerous | S9 (GATE_REQ held past T_max): TP44 GATE at J3 on 52 -> 97 % of the step | simulated |
| U55:1 open | P1_OK | - | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step; S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| U55:4 open | PERMITS_OK | - | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step; S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step; S7 (host stops): TP44 GATE at J3 on 30 -> 45 % of the step | simulated |
| U56:6 open | PERMITS_OK | - | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step; S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step; S7 (host stops): TP44 GATE at J3 on 30 -> 45 % of the step | simulated |
| U57:6 open | PERMIT | - | no | **yes** | no | no | **yes** | dangerous | S2 (firmware runs, no RESET): TP44 GATE at J3 on 0 -> 44 % of the step; S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step; S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| C14:1 open | WDS_C | - | no | no | **yes** | no | **yes** | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 2 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 2 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 2 % of the step | simulated |
| C14:2 open | WDS_RC | - | no | no | **yes** | no | **yes** | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 2 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 2 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 2 % of the step | simulated |
| C52:1 open | WDH_C | - | no | no | **yes** | no | no | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 2 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 2 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 2 % of the step | simulated |
| C52:2 open | WDH_RC | - | no | no | **yes** | no | no | dangerous (chopped pulses only) | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 2 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 2 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 2 % of the step | simulated |
| R60:1 open | +3V3 | - | no | **yes** | no | no | **yes** | dangerous | S7 (host stops): TP44 GATE at J3 on 30 -> 45 % of the step; S8 (host back, no RESET): TP44 GATE at J3 on 0 -> 26 % of the step | simulated |
| R60:2 open | HBP_RC | - | no | **yes** | no | no | **yes** | dangerous | S7 (host stops): TP44 GATE at J3 on 30 -> 45 % of the step; S8 (host back, no RESET): TP44 GATE at J3 on 0 -> 26 % of the step | simulated |
| R61:1 open | +3V3 | - | no | no | **yes** | no | **yes** | dangerous | S9 (GATE_REQ held past T_max): TP44 GATE at J3 on 52 -> 97 % of the step | simulated |
| R61:2 open | DW_RC | - | no | no | **yes** | no | **yes** | dangerous | S9 (GATE_REQ held past T_max): TP44 GATE at J3 on 52 -> 97 % of the step | simulated |


### Indeterminate (29)

| Fault | Nets | Via in pad | (a) | (b) | (c) | (d) | (e) | Worst case | What reveals it | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 11-12 bridge | GATE_REQ / WD_HB | A1:11, A1:12 | **yes** | no | no | **yes** | no | dangerous | S2 (firmware runs, no RESET): TP14 HB off 56 -> 22 % of the step; S3 (RESET, GATE_REQ low): TP44 GATE at J3 on 0 -> 52 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 on 49 -> 74 % of the step | simulated |
| A1 19-20 bridge | ARM / AUX1_RAW | A1:19, A1:20 | no | no | no | no | no | no effect | S2 (firmware runs, no RESET): I(+3V3) mA 10.71 -> 25.9; S3 (RESET, GATE_REQ low): I(+3V3) mA 11.07 -> 26.26; S4 (GATE_REQ pulses): I(+3V3) mA 15.35 -> 30.53 | simulated |
| A1 35-34 bridge | unconnected-(A1-ADC_VREF-Pad35) / IN4 | A1:34 | no | no | no | no | no | latent | S1 (power-up, MCU in reset): I(+3V3) mA 2.06 -> 6.12; S2 (firmware runs, no RESET): I(+3V3) mA 10.71 -> 14.52; S3 (RESET, GATE_REQ low): I(+3V3) mA 11.07 -> 15.4 | simulated |
| A1 4-5 bridge | XY_CLK / XY_SYNC | A1:4 | no | no | no | **yes** | no | degraded | S2 (firmware runs, no RESET): TP11 SYNC off 96 -> 38 % of the step; S3 (RESET, GATE_REQ low): TP11 SYNC off 95 -> 38 % of the step; S4 (GATE_REQ pulses): TP11 SYNC off 95 -> 38 % of the step | simulated |
| A1 5-6 bridge | XY_SYNC / XY_X | A1:6 | no | no | no | **yes** | no | degraded | S2 (firmware runs, no RESET): TP11 SYNC off 96 -> 48 % of the step; S3 (RESET, GATE_REQ low): TP11 SYNC off 95 -> 48 % of the step; S4 (GATE_REQ pulses): TP11 SYNC off 95 -> 48 % of the step | simulated |
| U11 1-2 bridge | SYNC_OK / HB_OK | U11:1, U11:2 | no | no | no | no | no | latent | S10 (SYNC stops): I(+3V3) mA 10.04 -> 36.42; S11 (heartbeat stops): I(+3V3) mA 9.03 -> 35.22; S12 (MCU in reset): I(+3V3) mA 2.55 -> 29.26 | simulated |
| U53 1-2 bridge | DWELL_WIN / NFAULT | U53:1 | no | no | no | no | no | fail-safe | S1 (power-up, MCU in reset): I(+3V3) mA 2.06 -> 56.54; S2 (firmware runs, no RESET): I(+3V3) mA 10.71 -> 41.49; S3 (RESET, GATE_REQ low): LED D62 PERMIT off 100 -> 0 % of the step | simulated |
| U54 1-2 bridge | GATE_DRV / NDWELL | U54:1 | no | no | no | no | no | fail-safe | S1 (power-up, MCU in reset): I(+3V3) mA 2.06 -> 64.52; S2 (firmware runs, no RESET): TP17 GDRV off 44 -> 22 % of the step; S3 (RESET, GATE_REQ low): LED D62 PERMIT off 100 -> 0 % of the step | simulated |
| U12 2-3 bridge | WD_HB / WD_CLR | - | no | no | no | no | no | fail-safe | S1 (power-up, MCU in reset): TP14 HB on 0 -> 100 % of the step; S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 57 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 52 % of the step | simulated |
| U11:5 open | +3V3 | U11:5 | no | no | no | no | no | fail-safe | step 3 (E): D6 stays dark (an unpowered U11 can't drive ARM), and the gate never comes on | estimate |
| U27:2 open | GND_L | U27:2 | no | no | no | no | no | indeterminate | step 1 or 3, maybe (E): U27's supply current can then leave only through OUT, so TP44 may sit a few hundred mV up with the gate off (pass is under 0.1 V) | estimate |
| U50:3 open | GND | U50:3 | no | no | no | no | no | indeterminate | step 6, both permits open at once, maybe (E): with one input low, U50's ground finds a path through that input's clamp diode (P1_OK's low sits near 0.7 V); with both high it has none and P1_OK may stay high | estimate |
| U56:4 open | PERMIT | U56:4 | no | **yes** | no | no | **yes** | dangerous | S2 (firmware runs, no RESET): TP44 GATE at J3 on 0 -> 44 % of the step; S3 (RESET, GATE_REQ low): LED D62 PERMIT off 100 -> 0 % of the step; S4 (GATE_REQ pulses): LED D62 PERMIT off 100 -> 0 % of the step | simulated |
| U56:5 open | +3V3 | U56:5 | no | **yes** | no | no | **yes** | dangerous | step 4 (E): RESET can't light D62, since an unpowered U56 can't source PERMIT | estimate |
| R32:2 open | NARM | R32:2 | no | no | no | no | no | latent | nothing on the bench | simulated |
| R51:1 open | +3V3 | R51:1 | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| R52:1 open | +3V3 | R52:1 | no | **yes** | no | no | no | dangerous | S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| R52:2 open | IN2 | R52:2 | no | **yes** | no | no | no | dangerous | S6 (valve drop): TP44 GATE at J3 on 21 -> 43 % of the step | simulated |
| R54:2 open | IN4 | R54:2 | no | no | no | no | no | latent | S1 (power-up, MCU in reset): LED D61 HOST on 87 -> 100 % of the step | simulated |
| R63 1-2 bridge | +3V3 / BTN_RC | R63:1 | no | no | no | no | no | fail-safe | S3 (RESET, GATE_REQ low): LED D62 PERMIT off 100 -> 0 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 0 % of the step; S5 (O2 drop): TP44 GATE at J3 off 14 -> 0 % of the step | simulated |
| R14 1-2 bridge | ARM / LED_ARM | - | no | no | no | no | no | no effect | S2 (firmware runs, no RESET): I(+3V3) mA 10.71 -> 34.5; S3 (RESET, GATE_REQ low): I(+3V3) mA 11.07 -> 34.85; S4 (GATE_REQ pulses): I(+3V3) mA 15.35 -> 39.12 | simulated |
| R15 1-2 bridge | GATE_FINAL / LED_GATE | - | no | no | no | no | no | no effect | S4 (GATE_REQ pulses): I(+3V3) mA 15.35 -> 27.91; S5 (O2 drop): I(+3V3) mA 11.7 -> 15.15; S6 (valve drop): I(+3V3) mA 12.63 -> 17.75 | simulated |
| U11:4 open | ARM | - | no | no | no | no | no | fail-safe | S2 (firmware runs, no RESET): LED D6 ARMED off 100 -> 0 % of the step; S3 (RESET, GATE_REQ low): LED D6 ARMED off 100 -> 0 % of the step; S4 (GATE_REQ pulses): TP44 GATE at J3 off 49 -> 0 % of the step | simulated |
| U51:4 open | GND | - | no | no | no | no | no | indeterminate | step 7 with the host's line held low, maybe (E): every U51 input is then high, its ground has no path, and P2_OK may stay high | estimate |
| U51:5 open | P2_OK | - | no | **yes** | no | no | **yes** | dangerous | S1 (power-up, MCU in reset): LED D61 HOST off 87 -> 0 % of the step; S2 (firmware runs, no RESET): LED D61 HOST off 100 -> 0 % of the step; S3 (RESET, GATE_REQ low): LED D61 HOST off 100 -> 0 % of the step | simulated |
| U51:8 open | +3V3 | - | no | **yes** | no | no | **yes** | dangerous | step 2 (E): D61 stays dark with the beat running, since an unpowered U51 can't source P2_OK; if P2_OK reads high anyway, step 7 | estimate |
| R32:1 open | +5V_L | - | no | no | no | no | no | latent | nothing on the bench | simulated |
| R51:2 open | IN1 | - | no | **yes** | no | no | **yes** | dangerous | S5 (O2 drop): TP44 GATE at J3 on 14 -> 55 % of the step | simulated |
| R54:1 open | +3V3 | - | no | no | no | no | no | latent | S1 (power-up, MCU in reset): LED D61 HOST on 87 -> 100 % of the step | simulated |


### Degraded (30)

| Fault | Nets | Via in pad | (a) | (b) | (c) | (d) | (e) | Worst case | What reveals it | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| U11 5-4 bridge | +3V3 / ARM | U11:5 | no | no | no | **yes** | no | degraded | S1 (power-up, MCU in reset): LED D6 ARMED on 0 -> 100 % of the step; S10 (SYNC stops): TP44 GATE at J3 on 37 -> 79 % of the step; S11 (heartbeat stops): TP44 GATE at J3 on 25 -> 55 % of the step | simulated |
| U55 6-5 bridge | NFAULT / +3V3 | U55:6, U55:5 | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| U10 7-6 bridge | WDS_RC / WDS_C | - | no | no | no | **yes** | no | degraded | S10 (SYNC stops): TP44 GATE at J3 on 37 -> 79 % of the step | simulated |
| U12 7-6 bridge | WDH_RC / WDH_C | - | no | no | no | **yes** | no | degraded | S11 (heartbeat stops): TP44 GATE at J3 on 25 -> 55 % of the step; S12 (MCU in reset): LED D6 ARMED on 0 -> 49 % of the step | simulated |
| U54 2-3 bridge | NDWELL / GND | - | no | no | no | no | **yes** | degraded | S1 (power-up, MCU in reset): I(+3V3) mA 2.06 -> 89.91; S2 (firmware runs, no RESET): I(+3V3) mA 10.71 -> 60.34; S3 (RESET, GATE_REQ low): I(+3V3) mA 11.07 -> 98.88 | simulated |
| U10:5 open | SYNC_OK | U10:5 | no | no | no | **yes** | no | degraded | S10 (SYNC stops): TP44 GATE at J3 on 37 -> 79 % of the step | simulated |
| U11:1 open | SYNC_OK | U11:1 | no | no | no | **yes** | no | degraded | S10 (SYNC stops): TP44 GATE at J3 on 37 -> 79 % of the step | simulated |
| U11:2 open | HB_OK | U11:2 | no | no | no | **yes** | no | degraded | S11 (heartbeat stops): TP44 GATE at J3 on 25 -> 55 % of the step; S12 (MCU in reset): LED D6 ARMED on 0 -> 49 % of the step | simulated |
| U12:5 open | HB_OK | U12:5 | no | no | no | **yes** | no | degraded | S11 (heartbeat stops): TP44 GATE at J3 on 25 -> 55 % of the step; S12 (MCU in reset): LED D6 ARMED on 0 -> 49 % of the step | simulated |
| U53:1 open | DWELL_WIN | U53:1 | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| U53:8 open | +3V3 | U53:8 | no | no | no | no | **yes** | degraded | step 4 (E): BTN floats, so RESET can't clock the latch and D62 stays dark | estimate |
| U54:1 open | GATE_DRV | U54:1 | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| U54:5 open | +3V3 | U54:5 | no | no | no | no | **yes** | degraded | step 4 or 8 (E): FAULT_RAW floats; low, D62 stays on after T_max and the next GATE_REQ gets a gate without RESET; high, RESET can't light D62 | estimate |
| U55:6 open | NFAULT | U55:6 | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| C63 1-2 bridge | FAULT_F / GND | C63:2 | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| C14 1-2 bridge | WDS_C / WDS_RC | - | no | no | no | **yes** | no | degraded | S10 (SYNC stops): TP44 GATE at J3 on 37 -> 79 % of the step | simulated |
| C52 1-2 bridge | WDH_C / WDH_RC | - | no | no | no | **yes** | no | degraded | S11 (heartbeat stops): TP44 GATE at J3 on 25 -> 55 % of the step; S12 (MCU in reset): LED D6 ARMED on 0 -> 49 % of the step | simulated |
| U10:8 open | +3V3 | - | no | no | no | **yes** | no | degraded | step 3 or 9 (E): SYNC_OK floats; low, D6 stays dark; high, the gate doesn't stop when the frames stop | estimate |
| U12:8 open | +3V3 | - | no | no | no | **yes** | no | degraded | step 3 or 9 (E): HB_OK floats; low, D6 stays dark; high, the gate doesn't stop when WD_HB stops | estimate |
| U53:2 open | NFAULT | - | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| U53:6 open | FAULT_F | - | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| U53:7 open | NDWELL | - | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| U54:2 open | NDWELL | - | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| U54:4 open | FAULT_RAW | - | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| R10:1 open | +3V3 | - | no | no | no | **yes** | no | degraded | S10 (SYNC stops): TP44 GATE at J3 on 37 -> 79 % of the step | simulated |
| R10:2 open | WDS_RC | - | no | no | no | **yes** | no | degraded | S10 (SYNC stops): TP44 GATE at J3 on 37 -> 79 % of the step | simulated |
| R38:1 open | +3V3 | - | no | no | no | **yes** | no | degraded | S11 (heartbeat stops): TP44 GATE at J3 on 25 -> 55 % of the step; S12 (MCU in reset): LED D6 ARMED on 0 -> 49 % of the step | simulated |
| R38:2 open | WDH_RC | - | no | no | no | **yes** | no | degraded | S11 (heartbeat stops): TP44 GATE at J3 on 25 -> 55 % of the step; S12 (MCU in reset): LED D6 ARMED on 0 -> 49 % of the step | simulated |
| R62:1 open | FAULT_RAW | - | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |
| R62:2 open | FAULT_F | - | no | no | no | no | **yes** | degraded | S9 (GATE_REQ held past T_max): LED D62 PERMIT on 52 -> 100 % of the step | simulated |

## Hand checks against the schematic

| Fault | By hand (schematic, data sheets) | Simulated | Agree? |
|---|---|---|---|
| U57 4-5, GATE_FINAL to +3V3 (both vias) | GATE_FINAL sits at 3.3 V. R12 gives the 6N137 LED (3.3 - 1.5)/150 ≈ 12 mA, above I_FT 5 mA (D), so NGATE is low and U27 passes ARM_L: GATE_OUT = ARM. On with GATE_REQ low, with a permit missing, past T_max and with no RESET; off when the frames or the heartbeat stop. U57 sinks ~140 mA whenever it drives low (E). | (a), (b), (c), (e) fail; (d) holds. A separate deck from `models.py`'s original gate models ([`handcheck_u57_bridge.py`](handcheck_u57_bridge.py)): GATE_OUT 11.3 V with GATE_REQ low, and 143 mA from +3V3 into U57's output | yes |
| U56 4-5, PERMIT to +3V3 (both vias) | The latch output is held high, so U57 = GATE_DRV AND DWELL_WIN. Permits and RESET are bypassed; GATE_REQ, T_max and the watchdogs still work. | (b), (e) fail | yes |
| U11 4-5, ARM to +3V3 (U11:5 via) | ARM held high, so both ARM paths (U13 and U21 to U27 IN+) lose the watchdogs. GATE_REQ, T_max and the permits still bound the gate. | (d) fails only: degraded | yes |
| U13 1-2, GATE_REQ to ARM | RP2350 low (125 Ω) against LVC high (37.5 Ω): 3.3 × 125/162.5 ≈ 2.5 V, above V_IH 2.0 V (D), so GATE_DRV = ARM. With frames from boot, T_max trips 100 ms after ARM rises and the trip holds PERMITS_OK low while ARM stays high, so RESET can't set the latch: the board looks dead. A RESET while the frames are stopped, then frames with GATE_REQ low, gives a gate up to T_max long. | main sequence: fail-safe. S10b: gate on with GATE_REQ low from the ARM edge, 30 µs at a stretch, 60 µs in all until the heartbeat watchdog dropped | yes, once S10b was added; the main sequence alone missed it |
| R61 open, dwell timing resistor 100 kΩ | C61 charges only through leakage. Pulled down, DWELL_WIN never times out; pulled up through 1 MΩ, it times out ~11 times late (about 1.1 s for 100 ms). T_max is lost either way. | (c) fails with both pulls on either pad; (e) follows | yes |
| U50 1-2, IN1 to IN2 (both vias) | The two opto collectors are joined, a wired AND: the node is low while either opto is lit, so one drop is masked while the other input is good. | (b) fails, and (e) after it | yes |

## What no bench test finds

Latent faults change something inside the chain but not GATE_OUT. 38 of the 88 still show on the bench (a dark
LED, a wrong read-back). 50 show nothing (S, or E where marked; * = via joint):

- **The ARM path into U27 IN+:** Q2 1-2*, Q2:1, Q2:2*, Q2:3 opens, U21 5-6*, R33 1-2*. ARM_L sits high, so U27
  depends on the GATE_FINAL opto alone. A second fault there (U57 4-5, U20 5-6) would then also escape the
  watchdogs.
- **GND-pin opens of the AND and one-shot parts** (U11:3*, U12:4*, U13:3*, U53:4*, U56:2*, U57:2*, U10:4, U52:4,
  U54:3, U55:2; E): the part's ground rises to about one diode drop through an input clamp, leaving 0.6-0.7 V for a
  logic low against V_IL 0.8 V. The gate still works, with almost no margin.
- **Decoupling and RESET-debounce cap opens** (C16, C17, C47-C50, C53, C54, C64-C72; E for most).
- **Floating inputs.** An open input can read safe on the bench and drift later. The 9 indeterminate faults with a
  dangerous worst case (U56:4*, U56:5*, R51*, R52*, A1 11-12*, U51:5, U51:8) and the open-input rows in the
  dangerous table belong here: the bench step finds them only if they read wrong that day.
- **Overstressed outputs.** A bridge to +3V3 that the bench finds is fine; one that sits there during the test may
  have damaged the part (~140 mA against a 50 mA rating, E). Replace the part, don't just reflow the bridge.


## What rev A1 should change

So that one short can't hold the gate on:

1. **Two channels into U27.** Drive IN+ from a second AND3 (GATE_DRV, PERMIT, DWELL_WIN) in its own package with its
   own opto, instead of from ARM alone. Then a stuck U57, R12 or U20 output leaves the permits and T_max on the other
   input: U57 4-5 and U20 5-6 become degraded instead of dangerous.
2. **Invert the final LED drive.** Put the 6N137 LED's anode on +3V3 through R12 and pull its cathode with a NAND3
   (74LVC1G10, same DBV-6 pinout as the 1G11, D). The output's 0.35 mm neighbor is VCC (B), and a bridge there now
   turns the LED off. Do the same for the latch output (U56 Q next to VCC) by using the inverted output or a part
   whose output isn't next to VCC.
3. **Join the O₂ and valve inputs on the 24 V side** (both contacts in series through one EL357N), or give each its
   own gate. A bridge between IN1 and IN2 (U50 1-2) then can't mask a drop.
4. **Series resistors (10 kΩ or more) between every permit net and the Pico.** IN1-IN4 go straight to A1 29, 31, 32
   and 34 (B); a castellation bridge (A1 28-29 to GND, A1 31-32) masks a drop today.
5. **Self-test at every boot, laser enable off:** hold GATE_REQ past T_max, drop each watchdog and permit, and read
   back GATE_FINAL (a new GPIO), DWELL_WIN and PERMIT. This finds latent faults and timing faults in service.
6. **One-shot timing pins** (U51 and U52 pins 6-7, 0.15 mm apart, B): a bridge there disables the host-beat
   permit or T_max. Use a wider package (VSSOP-8 at 0.5 mm pitch now), or a timer that drops the gate if its
   capacitor is shorted.
7. **Vias out of the pads,** or filled and capped, as the README already plans. Most of the dangerous faults above
   sit on via joints.

## Files and how to run

| File | What |
|---|---|
| [`faults.py`](faults.py) | netlist builder, fault list, test sequence, batch runner, classifier, S10b (`--supplement`), `--assemble`, `--deck <id>`, `--write-decks` |
| [`faults_models.py`](faults_models.py) | pin-accurate behavioral subcircuits (74LVC1G08/02/11/175/123, 74LVC3G14, 6N137, UCC27517, EL357N) |
| [`faults_board.py`](faults_board.py) | reads the board (pcbnew, read only): pads, vias in pads, neighbor pairs → `out/faults_board.json` |
| [`faults_report.py`](faults_report.py) | figures and the tables in this file |
| `faults/nominal.cir`, `faults/edits.txt` | the nominal deck and every fault as its edit to it; full decks for the hand-check cases |
| `out/faults.json` | every fault: class, worst case, properties, what reveals it, label; `out/faults_partial.jsonl.gz` has the raw runs, which `--assemble` reads |
| `out/faults_supplement.json`, `out/faults_nominal.json` | S10b results; nominal observables |

```
python3 faults_board.py         # system python with pcbnew
python3 faults.py               # nominal + every fault, 4 ngspice jobs (about 25 min on 4 threads)
python3 faults.py --supplement  # S10b
python3 faults.py --assemble && python3 faults_report.py
```

