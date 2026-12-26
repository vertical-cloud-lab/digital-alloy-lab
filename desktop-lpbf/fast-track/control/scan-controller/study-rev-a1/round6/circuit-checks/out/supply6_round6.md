# Round 6 supply study (round6)

Simulated (ngspice 45.2, threshold models from data sheet numbers); written by `cc_supply6.py`. The numbers and every case are in `supply6_round6.json`. A legitimate request is GATE_FINAL commanded high with +3V3 at 1.65 V or more. Groups R0 and S0 are the circuit without the dividers (the "before" lines); group U is a separate assumption about U20's input, not a data sheet number.

Circuit (design.py): R12 2200, R39 10000, R31 10000, R33 4700 ohm. Calculated: GATE_IN = 0.8106 x GATE_FINAL (1.338 V from a 1.65 V rail; U20's minimum high threshold is 1.6 V); GATE_L = 0.3153 x U20's output (0.662 V from 2.1 V; U27's minimum low threshold is 1.0 V; 3.47 V with +12V_L at 11 V, 3.85 V with +12V_L at 12.2 V, 4.26 V with +12V_L at 13.5 V; U27's maximum high threshold is 2.4 V).

| Group | Runs | Failed | States with no request: runs with the gate above 0.5 V (above 2 V) of runs | longest (us), highest (V) | States with a request: runs with the gate above 0.5 V while +3V3 is under 1.65 V, of runs | longest (us), highest (V) | Above 2 V with a request (+3V3 at 1.65 V or more), ARM false | Clamp lifted, ARM false (NARM under 2.5 V / under 1 V) | U20 not enabled, no request: GATE_L highest sample (V) / runs where U27 reads it high | State check: finer steps / left |
|---|---|---|---|---|---|---|---|---|---|---|
| R | 936 | 0 | 0 (0) of 702 | 0.0, 0.0 | 121 of 234 | 0.5415, 11.389 | 0 | 922 / 913 | 0.0 / 0 | 0 / 0 |
| R0 | 108 | 0 | 59 (59) of 108 | 0.5211, 11.386 | 0 of 0 | 0.0, 0.0 | 0 | 105 / 102 | 0.0 / 0 | 0 / 0 |
| U | 648 | 0 | 280 (279) of 648 | 1.1501, 11.389 | 0 of 0 | 0.0, 0.0 | 0 | 636 / 624 | 0.0 / 0 | 0 / 0 |
| S | 1464 | 0 | 0 (0) of 732 | 0.0, 0.0 | 0 of 732 | 0.0, 0.0 | 166 | 348 / 348 | 0.727 / 0 | 48 / 0 |
| S0 | 1464 | 0 | 373 (373) of 732 | 2199799.6416, 11.207 | 0 of 732 | 0.0, 0.0 | 174 | 348 / 348 | 2.194 / 520 | 48 / 0 |
| L | 288 | 0 | 0 (0) of 144 | 0.0, 0.0 | 0 of 144 | 0.0, 0.0 | 42 | 90 / 90 | 0.816 / 0 | 0 / 44 |
| A | 7488 | 0 | 0 (0) of 3744 | 0.0, 0.0 | 87 of 3744 | 0.4872, 11.389 | 0 | 4444 / 4444 | 0.0 / 0 | 0 / 0 |
| C | 1880 | 0 | 0 (0) of 940 | 0.0, 0.0 | 0 of 940 | 0.0, 0.0 | 338 | 380 / 380 | 0.0 / 0 | 0 / 0 |
| B | 3328 | 0 | 0 (0) of 1664 | 0.0, 0.0 | 0 of 1664 | 0.0, 0.0 | 379 | 986 / 986 | 0.736 / 0 | 104 / 0 |
| E | 1344 | 0 | 0 (0) of 672 | 0.0, 0.0 | 25 of 672 | 0.627, 6.013 | 0 | 626 / 620 | 0.664 / 0 | 0 / 0 |
| D | 2088 | 0 | 0 (0) of 1044 | 0.0, 0.0 | 0 of 1044 | 0.0, 0.0 | 0 | 0 / 0 | 0.728 / 0 | 60 / 0 |
| F | 1152 | 0 | 0 (0) of 576 | 0.0, 0.0 | 0 of 576 | 0.0, 0.0 | 30 | 864 / 864 | 0.663 / 0 | 0 / 0 |

How to read it. A state with no request has GATE_FINAL commanded low throughout; where +3V3 is under 1.65 V the logic outputs are put at the rail (or at 0 V in the states that say so), so these runs include a request that nobody made. In a state with a request, the only time counted is after +3V3 has fallen under 1.65 V: the gate staying on there is the request's own tail (U20 follows its input for up to 1 us after its VCCI lockout trips). GATE_L's highest sample with U20 not enabled is 0.662 V when settled (2.1 V x 0.3153); a higher sample is the trapezoidal integrator ringing on GATE_L's 32 ns node in the first steps after U20's output goes to 2.1 V (one case rerun with Gear integration: 0.670 V instead of 0.736 V). U27's model reads every sample, ringing included.

| Group | U21 where its data sheet says nothing | Runs | Gate above 0.5 V in a state with no request | Gate above 2 V with a request, ARM false | Gate above 0.5 V with a request commanded, ARM commanded false, +3V3 under 1.65 V | Clamp lifted, ARM false | U27 reads "armed", ARM false |
|---|---|---|---|---|---|---|---|
| C | conducts | 940 | 0 | 220 | 0 | 380 | 440 |
| C | open there | 940 | 0 | 118 | 0 | 0 | 236 |
| B | conducts | 2176 | 0 | 379 | 0 | 986 | 986 |
| B | open there | 1152 | 0 | 0 | 0 | 0 | 114 |
| E | conducts | 672 | 0 | 0 | 8 | 540 | 540 |
| E | open there | 672 | 0 | 0 | 1 | 86 | 112 |

**R.** The residual found on the first round 6 circuit, on this one: +3V3 falls in a straight line from 3.3 V to 0 at a set slew rate, +12V_L and +5V_L up. U20's VCCI lockout (min, typ, max) x IN thresholds (min, typ) x fall delay (1 us, 0), U21's LED threshold 250 uA (and 1.35 mA at the all-minimum corner); states: armed with no request, unarmed with no request, armed with a request (logic outputs at the rail below 1.65 V), and armed with no request with them at 0 V. Largest time step 1 ns (2 ns under 0.3 V/us).

Longest: 0.5415 us above 0.5 V, peak 11.389 V: +3V3 falls from 3.3 V to 0 at 1.2 V/us; request, armed; logic outputs below 1.65 V at the rail; U20 VCCI lockout min, IN thresholds min, fall delay 1 us; U21 LED threshold 250 uA.
Highest: 11.389 V: +3V3 falls from 3.3 V to 0 at 0.7 V/us; request, armed; logic outputs below 1.65 V at the rail; U20 VCCI lockout min, IN thresholds min, fall delay 1 us; U21 LED threshold 250 uA.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, armed; logic outputs below 1.65 V at the rail | 234 | 0 | 0 | 0.0 | 0.0 | 0 | 234 |
| no request, unarmed; logic outputs below 1.65 V at the rail | 234 | 0 | 0 | 0.0 | 0.0 | 0 | 220 |
| request, armed; logic outputs below 1.65 V at the rail | 234 | 121 | 112 | 0.5415 | 11.389 | 0 | 234 |
| no request, armed; logic outputs below 1.65 V at 0 V | 234 | 0 | 0 | 0.0 | 0.0 | 0 | 234 |

**R0.** Before: the same falls on the circuit without the dividers (R12 150 ohm, no R39, R31 1 kohm, no R33). U20's VCCI lockout (min, typ, max), IN thresholds minimum, fall delay 1 us, U21's LED threshold 250 uA; states: armed and unarmed with no request, logic outputs at the rail.

Longest: 0.5211 us above 0.5 V, peak 11.386 V: +3V3 falls from 3.3 V to 0 at 1.2 V/us; no request, armed; logic outputs below 1.65 V at the rail; U20 VCCI lockout min, IN thresholds min, fall delay 1 us; U21 LED threshold 250 uA.
Highest: 11.386 V: +3V3 falls from 3.3 V to 0 at 1.2 V/us; no request, armed; logic outputs below 1.65 V at the rail; U20 VCCI lockout min, IN thresholds min, fall delay 1 us; U21 LED threshold 250 uA.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, armed; logic outputs below 1.65 V at the rail | 54 | 32 | 32 | 0.5211 | 11.386 | 0 | 54 |
| no request, unarmed; logic outputs below 1.65 V at the rail | 54 | 27 | 27 | 0.5151 | 11.386 | 0 | 51 |

**U.** A separate assumption, not a data sheet number: U20's IN thresholds are taken as unspecified once VCCI is under its lockout (the input side still runs for the fall delay, up to 1 us). IN is then read as high above an assumed level: 1.2 V, 0.8 V, 0.4 V, or at any level. The same falls of +3V3 as group R on the circuit with the dividers; VCCI lockout (min, typ, max), IN thresholds minimum above the lockout, fall delay 1 us, U21's LED threshold 250 uA; states: armed with no request (logic outputs below 1.65 V at the rail, and at 0 V) and unarmed with no request (at the rail).

Longest: 1.1501 us above 0.5 V, peak 11.389 V: +3V3 falls from 3.3 V to 0 at 0.6 V/us; no request, armed; logic outputs below 1.65 V at 0 V; U20 VCCI lockout min, IN thresholds min, fall delay 1 us; U21 LED threshold 250 uA; under the VCCI lockout IN is read as high at any level.
Highest: 11.389 V: +3V3 falls from 3.3 V to 0 at 0.1 V/us; no request, armed; logic outputs below 1.65 V at the rail; U20 VCCI lockout min, IN thresholds min, fall delay 1 us; U21 LED threshold 250 uA; under the VCCI lockout IN is read as high at any level.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, armed; logic outputs below 1.65 V at the rail | 216 | 126 | 126 | 1.1501 | 11.389 | 0 | 216 |
| no request, armed; logic outputs below 1.65 V at 0 V | 216 | 50 | 49 | 1.1501 | 11.389 | 0 | 216 |
| no request, unarmed; logic outputs below 1.65 V at the rail | 216 | 104 | 104 | 0.5151 | 11.386 | 0 | 204 |

**S.** U20's output taken as a stiff 2.1 V source whenever its output side is not enabled, with the divider (R31, R33 as in design.py). +12V_L moves, with +5V_L through U22 (dropout 1.7 V) and with +5V_L held at 5 V: ramps both ways at 1 V/s to 100 V/ms, drops and dips with time constants from 1 us to 5 ms, and a staircase with 1 ms on every 0.1 V; +3V3 up. Corners: U20's VDD lockout (min, max) x U27's lockout (min, max) with U27's inputs lowest (rising threshold 1.0 V) and power-up hold 0; then VDD lockout max / U27 lockout min with the hold at its maximum (35 us), and with U27's inputs typical: 6 corners. U21 conducts where its data sheet says nothing.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 366 | 0 | 0 | 0.0 | 0.0 | 0 | 174 |
| no request, armed; logic outputs below 1.65 V at the rail | 366 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| request, unarmed; logic outputs below 1.65 V at the rail | 366 | 0 | 0 | 0.0 | 0.0 | 166 | 174 |
| request, armed; logic outputs below 1.65 V at the rail | 366 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |

**S0.** U20's output taken as a stiff 2.1 V source whenever its output side is not enabled, before: R31 1 kohm and no R33. +12V_L moves, with +5V_L through U22 (dropout 1.7 V) and with +5V_L held at 5 V: ramps both ways at 1 V/s to 100 V/ms, drops and dips with time constants from 1 us to 5 ms, and a staircase with 1 ms on every 0.1 V; +3V3 up. Corners: U20's VDD lockout (min, max) x U27's lockout (min, max) with U27's inputs lowest (rising threshold 1.0 V) and power-up hold 0; then VDD lockout max / U27 lockout min with the hold at its maximum (35 us), and with U27's inputs typical: 6 corners. U21 conducts where its data sheet says nothing.

Longest: 2199799.6416 us above 0.5 V, peak 5.555 V: +12V_L alone (+5V_L held at 5 V) up at 1 V/s; no request, armed; logic outputs below 1.65 V at the rail; U20 VDD lockout max, U27 lockout min, U27 inputs lowest (1.0 V), fall delay 1 us, hold 0.
Highest: 11.207 V: +12V_L (and +5V_L through U22) dips to 5 V and back, time constant 10 us; no request, armed; logic outputs below 1.65 V at the rail; U20 VDD lockout max, U27 lockout min, U27 inputs lowest (1.0 V), fall delay 1 us, hold maximum (35 us).

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 366 | 113 | 113 | 951743.3479 | 5.834 | 0 | 174 |
| no request, armed; logic outputs below 1.65 V at the rail | 366 | 260 | 260 | 2199799.6416 | 11.207 | 0 | 0 |
| request, unarmed; logic outputs below 1.65 V at the rail | 366 | 0 | 0 | 0.0 | 0.0 | 174 | 174 |
| request, armed; logic outputs below 1.65 V at the rail | 366 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |

**L.** Three pad bridges at U20 whose outcome depends on what the laser-side supply can deliver, and the same runs with no bridge. +12V_L comes from review/gate/supply.py's model of PS2: its open-circuit voltage (0 to 12.4 V in 2 ms or in 200 ms, then held for 20 ms) behind 20 ohm, sourcing only (0.62 A into a short, about 1 W at 2 V), with C34 and a 1.5 kohm load; +5V_L through U22; D8 is the fault deck's green LED (no series resistance) with R24 2.2 kohm from +5V_L. The two bridges onto the LED are run a second time with 10 ohm in series with D8 (an assumed number: the rail then stops higher). U20's output while its output side is not enabled: a stiff 2.1 V source, or only the clamp (1.5 ohm above 1.8 V: 2.1 V at 200 mA, the data sheet's maximum; or 1.5 ohm above 1.2 V: 1.5 V at 200 mA, its typical). U20's VDD lockout min and max, U27's lockout minimum and its inputs lowest (1.0 V). The largest time step is 1/4000 of the run. With GATE_ISO_OUT bridged onto the LED and a request present, U20 and the supply oscillate around U20's lockout; those runs are made once (no rerun with finer steps: the state check's count is reported as it is) and stop after 90 s of computing.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 72 | 0 | 0 | 0.0 | 0.0 | 0 | 48 |
| no request, armed; logic outputs below 1.65 V at the rail | 72 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| request, unarmed; logic outputs below 1.65 V at the rail | 72 | 0 | 0 | 0.0 | 0.0 | 42 | 42 |
| request, armed; logic outputs below 1.65 V at the rail | 72 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |

**A.** +3V3 moves; +12V_L (12.2 V) and +5V_L (5 V) stay up. Corners: U20's VCCI lockout (min, typ, max) x IN thresholds (min, typ, max) x fall delay (1 us, 0) with power-up hold 0, then hold typical (fall delay 1 us) with both at min, at typ and at max, all with U21's LED threshold at 250 uA, and the all-minimum corner again with that threshold at 1.35 and 5 mA: 23 corners on the ramps, the fast drops and dips and the staircase; three corners (all min, all typ, all max) on the 5 ms stalls and dips at each 0.1 V. States: request or none x armed or not, logic outputs at the rail below 1.65 V; the first corner also with them at 0 V.

Longest: 0.4872 us above 0.5 V, peak 11.389 V: +3V3 drops to 0 V, time constant 1 us; request, armed; logic outputs below 1.65 V at the rail; U20 VCCI lockout max, IN thresholds typ, fall delay 1 us, power-up hold 0; U21 LED threshold 250 uA.
Highest: 11.389 V: +3V3 drops to 0 V, time constant 1 us; request, armed; logic outputs below 1.65 V at the rail; U20 VCCI lockout min, IN thresholds min, fall delay 1 us, power-up hold 0; U21 LED threshold 250 uA.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 1739 | 0 | 0 | 0.0 | 0.0 | 0 | 1090 |
| no request, armed; logic outputs below 1.65 V at the rail | 1739 | 0 | 0 | 0.0 | 0.0 | 0 | 1090 |
| request, unarmed; logic outputs below 1.65 V at the rail | 1739 | 39 | 39 | 0.4609 | 11.378 | 0 | 1090 |
| request, armed; logic outputs below 1.65 V at the rail | 1739 | 44 | 44 | 0.4872 | 11.389 | 0 | 1090 |
| no request, unarmed; logic outputs below 1.65 V at 0 V | 133 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| no request, armed; logic outputs below 1.65 V at 0 V | 133 | 0 | 0 | 0.0 | 0.0 | 0 | 42 |
| request, unarmed; logic outputs below 1.65 V at 0 V | 133 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| request, armed; logic outputs below 1.65 V at 0 V | 133 | 4 | 4 | 0.1863 | 11.389 | 0 | 42 |

**C.** +5V_L alone, driven directly (U22 shut down, or its output shorted or overloaded), with +12V_L at 12.2 V and +3V3 up. Corners: U27's input thresholds (typ, high, low, wide, lowest) x U21 conducting or open where unspecified: 10 corners.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 470 | 0 | 0 | 0.0 | 0.0 | 0 | 190 |
| no request, armed; logic outputs below 1.65 V at the rail | 470 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| request, unarmed; logic outputs below 1.65 V at the rail | 470 | 0 | 0 | 0.0 | 0.0 | 338 | 190 |
| request, armed; logic outputs below 1.65 V at the rail | 470 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |

**B.** +12V_L moves and +5V_L follows it through U22 (supply.py's 78L05: input less the dropout, 5 V at most, 0.5 ohm, C36 10 uF, 400 ohm load); +3V3 stays up. Corners: U20's VDD lockout (min, typ, max) x U22's dropout (1.0, 1.7, 2.0 V) x U21 conducting or open where unspecified, with U27's lockout minimum; then, from VDD lockout min / dropout 1.7 V / U21 on: U27's lockout typ and max, U27's input thresholds high, low, wide and lowest (1.0 V rising), U20's fall delay 0, and its power-up hold typical: 26 corners. U20's output is a stiff 2.1 V source whenever its output side is not enabled.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 832 | 0 | 0 | 0.0 | 0.0 | 0 | 493 |
| no request, armed; logic outputs below 1.65 V at the rail | 832 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| request, unarmed; logic outputs below 1.65 V at the rail | 832 | 0 | 0 | 0.0 | 0.0 | 379 | 493 |
| request, armed; logic outputs below 1.65 V at the rail | 832 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |

**E.** +3V3 and +12V_L move together in proportion (the board's own power-up and power-down: both come from the logic 5 V), +5V_L through U22. The rates named are +12V_L's. Corners: everything at its minimum (U27's inputs lowest, 1.0 V), typical or maximum x U21 conducting or open where unspecified: 6 corners; logic outputs below 1.65 V at the rail and at 0 V.

Longest: 0.627 us above 0.5 V, peak 6.012 V: all rails together drops to 0 x full, time constant 1 us; request, armed; logic outputs below 1.65 V at the rail; everything minimum, fall delay 1 us, hold 0, U21 LED threshold 250 uA, U21 unspecified = on.
Highest: 6.013 V: all rails together drops to 0 x full, time constant 1 us; request, armed; logic outputs below 1.65 V at the rail; everything typical, fall delay 1 us, hold typical, U21 unspecified = on.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 168 | 0 | 0 | 0.0 | 0.0 | 0 | 95 |
| no request, armed; logic outputs below 1.65 V at the rail | 168 | 0 | 0 | 0.0 | 0.0 | 0 | 81 |
| request, unarmed; logic outputs below 1.65 V at the rail | 168 | 5 | 5 | 0.6167 | 5.383 | 0 | 95 |
| request, armed; logic outputs below 1.65 V at the rail | 168 | 8 | 8 | 0.627 | 6.013 | 0 | 81 |
| no request, unarmed; logic outputs below 1.65 V at 0 V | 168 | 0 | 0 | 0.0 | 0.0 | 0 | 75 |
| no request, armed; logic outputs below 1.65 V at 0 V | 168 | 0 | 0 | 0.0 | 0.0 | 0 | 62 |
| request, unarmed; logic outputs below 1.65 V at 0 V | 168 | 4 | 3 | 0.133 | 4.02 | 0 | 75 |
| request, armed; logic outputs below 1.65 V at 0 V | 168 | 8 | 8 | 0.1504 | 6.012 | 0 | 62 |

**D.** For completeness: +12V_L alone moves while +5V_L is held at 5 V (it cannot be on this board, where U22 feeds +5V_L from +12V_L) and +3V3 is up. Corners: U20's VDD lockout (min, typ, max) x U27's lockout (min, max) x U20's fall delay (1 us, 0) with hold 0, each VDD lockout with everything else typical, and each with U27's lockout minimum, its inputs lowest (1.0 V) and U20's power-up hold maximum (35 us): 18 corners. U20's output is a stiff 2.1 V source whenever its output side is not enabled.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 522 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| no request, armed; logic outputs below 1.65 V at the rail | 522 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| request, unarmed; logic outputs below 1.65 V at the rail | 522 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |
| request, armed; logic outputs below 1.65 V at the rail | 522 | 0 | 0 | 0.0 | 0.0 | 0 | 0 |

**F.** +12V_L ramps (and +5V_L through U22) while +3V3 sits at 0, 1.0, 1.3, 1.62, 2.0, 2.45, 2.6 or 2.8 V. Corners: everything minimum (U27's inputs lowest, 1.0 V), typical, maximum: 3.

| State | Runs | Gate above 0.5 V, no legitimate request | above 2 V | Longest (us) | Highest (V) | Above 2 V with a request, ARM false | Clamp lifted (NARM under 2.5 V), ARM false |
|---|---|---|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | 288 | 0 | 0 | 0.0 | 0.0 | 0 | 288 |
| no request, armed; logic outputs below 1.65 V at the rail | 288 | 0 | 0 | 0.0 | 0.0 | 0 | 144 |
| request, unarmed; logic outputs below 1.65 V at the rail | 288 | 0 | 0 | 0.0 | 0.0 | 30 | 288 |
| request, armed; logic outputs below 1.65 V at the rail | 288 | 0 | 0 | 0.0 | 0.0 | 0 | 144 |

## The residual: +3V3 falling through U20's lockout and 1.65 V inside the fall delay

Armed, no request, logic outputs at the rail below 1.65 V, U20's IN thresholds minimum (1.6 V high, 0.8 V low), fall delay 1 us, U21's LED threshold 250 uA. Pulse at GATE_OUT (gate.py's load): time above 0.5 V / above 2 V (ns) and peak (V). "Before" is the circuit without the dividers (group R0); "now" is design.py's (group R). The calculated column is the pulse at U20's output for the before circuit with the 2.35 V threshold.

| +3V3 slew (V/us) | before, off 2.35 V (min) | before, off 2.5 V (typ) | before, off 2.65 V (max) | before, calculated at U20's output (ns) | now, off 2.35 V | now, off 2.5 V | now, off 2.65 V |
|---|---|---|---|---|---|---|---|
| 0.1 | none | none | none | 0.0 | none | none | none |
| 0.3 | none | none | none | 0.0 | none | none | none |
| 0.5 | none | none | none | 0.0 | none | none | none |
| 0.6 | none | none | none | 0.0 | none | none | none |
| 0.7 | none | none | none | 0.0 | none | none | none |
| 0.75 | 221.6 / 151.1 ns, 9.729 V | none | none | 66.7 | none | none | none |
| 0.8 | 287.6 / 216.1 ns, 10.942 V | none | none | 125.0 | none | none | none |
| 0.9 | 385.6 / 315.1 ns, 11.335 V | 208.6 / 138.1 ns, 9.277 V | none | 222.2 | none | none | none |
| 1 | 463.1 / 392.1 ns, 11.379 V | 311.6 / 241.1 ns, 11.125 V | none | 300.0 | none | none | none |
| 1.2 | 521.1 / 449.5 ns, 11.386 V | 455.1 / 383.5 ns, 11.377 V | 329.6 / 258.1 ns, 11.207 V | 416.7 | none | none | none |
| 1.5 | 449.2 / 378.6 ns, 11.375 V | 449.1 / 378.6 ns, 11.375 V | 449.1 / 378.5 ns, 11.375 V | 533.3 | none | none | none |
| 2 | 378.2 / 306.6 ns, 11.326 V | 378.2 / 306.6 ns, 11.326 V | 378.2 / 306.6 ns, 11.326 V | 424.6 | none | none | none |
| 3 | 306.0 / 235.6 ns, 11.092 V | 306.0 / 235.6 ns, 11.092 V | 306.0 / 235.6 ns, 11.092 V | 283.1 | none | none | none |
| 5 | 246.0 / 175.4 ns, 10.354 V | 246.0 / 175.4 ns, 10.354 V | 246.0 / 175.4 ns, 10.354 V | 169.9 | none | none | none |
| 10 | 195.0 / 123.5 ns, 8.678 V | 195.0 / 123.5 ns, 8.678 V | 195.0 / 123.5 ns, 8.678 V | 84.9 | none | none | none |
| 20 | 163.5 / 92.4 ns, 7.027 V | 163.5 / 92.4 ns, 7.027 V | 163.5 / 92.4 ns, 7.027 V | 42.5 | none | none | none |
| 50 | 136.6 / 64.0 ns, 5.3 V | 136.6 / 64.0 ns, 5.3 V | 136.6 / 64.0 ns, 5.3 V | 17.0 | none | none | none |
| 100 | none | 110.4 / 38.7 ns, 3.756 V | 110.4 / 38.7 ns, 3.756 V | 8.5 | none | none | none |

At 100 V/us the input is above its threshold for 0.5 ns, less than the model's 1 ns state memory: that row is not resolved by the model.

## If U20's IN thresholds are taken as unspecified under the VCCI lockout

The circuit with the dividers; VCCI off threshold 2.35 V (min), fall delay 1 us, armed, no request. IN is read as high above the level named while the lockout is tripped. Columns: logic outputs below 1.65 V at the rail; the last two are for logic outputs at 0 V there. Pulse at GATE_OUT: time above 0.5 V / above 2 V (ns) and peak (V).

| +3V3 slew (V/us) | above 1.2 V | above 0.8 V | above 0.4 V | at any level | above 0.4 V, logic at 0 V | at any level, logic at 0 V |
|---|---|---|---|---|---|---|
| 0.1 | none | none | none | 1147.9 / 1076.6 ns, 11.389 V | none | 1147.9 / 1076.6 ns, 11.389 V |
| 0.3 | none | none | none | 1149.6 / 1079.1 ns, 11.389 V | none | 1149.6 / 1079.1 ns, 11.389 V |
| 0.5 | none | none | none | 1149.6 / 1079.1 ns, 11.389 V | none | 1149.6 / 1079.1 ns, 11.389 V |
| 0.6 | none | none | none | 1149.6 / 1079.1 ns, 11.389 V | none | 1150.1 / 1079.1 ns, 11.389 V |
| 0.7 | none | none | none | 1149.6 / 1079.1 ns, 11.389 V | none | 1139.4 / 1068.8 ns, 11.389 V |
| 0.75 | 203.1 / 132.1 ns, 9.033 V | 202.6 / 132.1 ns, 9.033 V | 202.6 / 132.1 ns, 9.033 V | 1149.6 / 1079.1 ns, 11.389 V | none | 1073.1 / 1001.5 ns, 11.389 V |
| 0.8 | 275.1 / 203.5 ns, 10.808 V | 274.6 / 203.1 ns, 10.808 V | 274.6 / 203.1 ns, 10.808 V | 1149.6 / 1079.1 ns, 11.389 V | none | 1015.1 / 943.6 ns, 11.389 V |
| 0.9 | 339.6 / 268.0 ns, 11.242 V | 373.6 / 302.1 ns, 11.319 V | 373.6 / 302.1 ns, 11.319 V | 1149.6 / 1079.1 ns, 11.389 V | none | 917.2 / 846.6 ns, 11.389 V |
| 1 | 319.6 / 249.0 ns, 11.167 V | 451.1 / 379.6 ns, 11.376 V | 451.1 / 379.6 ns, 11.376 V | 1150.1 / 1078.6 ns, 11.389 V | none | 839.2 / 768.6 ns, 11.389 V |
| 1.2 | 290.6 / 219.0 ns, 10.97 V | 495.1 / 424.5 ns, 11.384 V | 495.1 / 424.5 ns, 11.384 V | 1079.1 / 1007.5 ns, 11.389 V | none | 722.2 / 651.6 ns, 11.389 V |
| 1.5 | 260.0 / 189.0 ns, 10.599 V | 424.6 / 353.6 ns, 11.366 V | 424.2 / 353.6 ns, 11.366 V | 890.2 / 819.6 ns, 11.389 V | none | 605.2 / 534.6 ns, 11.388 V |
| 2 | 226.0 / 154.0 ns, 9.833 V | 353.0 / 281.8 ns, 11.28 V | 353.2 / 281.6 ns, 11.28 V | 703.2 / 632.6 ns, 11.389 V | none | 489.2 / 418.6 ns, 11.383 V |
| 3 | 187.0 / 116.4 ns, 8.322 V | 281.0 / 209.0 ns, 10.875 V | 280.2 / 209.6 ns, 10.875 V | 515.2 / 444.6 ns, 11.386 V | none | 372.2 / 300.6 ns, 11.317 V |
| 5 | 131.5 / 60.1 ns, 5.009 V | 218.0 / 146.4 ns, 9.6 V | 218.6 / 146.6 ns, 9.6 V | 365.2 / 293.6 ns, 11.305 V | none | 277.2 / 206.6 ns, 10.84 V |
| 10 | none | 157.7 / 86.3 ns, 6.633 V | 158.2 / 86.6 ns, 6.666 V | 248.2 / 177.6 ns, 10.398 V | none | 198.1 / 127.6 ns, 8.85 V |
| 20 | none | 96.4 / 25.5 ns, 3.056 V | 97.8 / 26.6 ns, 3.095 V | 178.0 / 107.5 ns, 7.864 V | none | 139.0 / 68.4 ns, 5.499 V |
| 50 | none | none | none | 96.4 / 24.2 ns, 3.021 V | none | none |
| 100 | none | none | none | none | none | none |

## Bridges at U20 with the supply model (group L)

| Bridge | U20's output while not enabled | Runs | +12V_L at the end (V) | +5V_L at the end (V) | GATE_L highest: with no request / in any state (V) | Runs with gate above 0.5 V, no legitimate request | Longest (us) / highest (V) | Above 2 V with a request, ARM false | Gate on, share of the time requested and armed | State check: runs left with a change with no cause (of them with no request) |
|---|---|---|---|---|---|---|---|---|---|---|
| U20 pins 7-8 bridged (GATE_ISO_OUT to +12V_L) | stiff 2.1 V source | 16 | 2.593 to 2.593 | 0.892 to 0.892 | 0.816 / 0.816 | 0 | 0.0 / 0.0 | 0 | 0.0 to 0.0 | None (None) |
| U20 pins 7-8 bridged (GATE_ISO_OUT to +12V_L) | clamp only, 2.1 V at 200 mA | 16 | 2.541 to 2.541 | 0.84 to 0.84 | 0.8 / 0.8 | 0 | 0.0 / 0.0 | 0 | 0.0 to 0.0 | None (None) |
| U20 pins 7-8 bridged (GATE_ISO_OUT to +12V_L) | clamp only, 1.5 V at 200 mA | 16 | 1.984 to 1.984 | 0.284 to 0.284 | 0.624 / 0.624 | 0 | 0.0 / 0.0 | 0 | 0.0 to 0.0 | None (None) |
| U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER) | stiff 2.1 V source | 16 | 3.299 to 3.299 | 1.596 to 1.596 | 0.662 / 0.662 | 0 | 0.0 / 0.0 | 0 | 0.0 to 0.0 | None (None) |
| U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER) | clamp only, 2.1 V at 200 mA | 16 | 3.299 to 3.299 | 1.596 to 1.596 | 0.0 / 0.0 | 0 | 0.0 / 0.0 | 0 | 0.0 to 0.0 | None (None) |
| U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER) | clamp only, 1.5 V at 200 mA | 16 | 3.299 to 3.299 | 1.596 to 1.596 | 0.0 / 0.0 | 0 | 0.0 / 0.0 | 0 | 0.0 to 0.0 | None (None) |
| U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER), D8 with 10 ohm in series | stiff 2.1 V source | 16 | 6.257 to 6.284 | 4.55 to 4.579 | 0.662 / 1.98 | 0 | 0.0 / 0.0 | 4 | 0.174 to 0.933 | None (None) |
| U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER), D8 with 10 ohm in series | clamp only, 2.1 V at 200 mA | 16 | 6.257 to 6.284 | 4.55 to 4.579 | 0.0 / 1.98 | 0 | 0.0 / 0.0 | 4 | 0.174 to 0.933 | None (None) |
| U20 pin 8 to D8 pad 2 bridged (+12V_L to LED_LASER), D8 with 10 ohm in series | clamp only, 1.5 V at 200 mA | 16 | 6.257 to 6.284 | 4.55 to 4.579 | 0.0 / 1.98 | 0 | 0.0 / 0.0 | 4 | 0.174 to 0.933 | None (None) |
| U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER) | stiff 2.1 V source | 16 | 5.084 to 12.236 | 3.378 to 4.993 | 0.662 / 1.089 | 0 | 0.0 / 0.0 | 2 | 0.233 to 0.941 | None (None) |
| U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER) | clamp only, 2.1 V at 200 mA | 16 | 5.084 to 12.236 | 3.378 to 4.993 | 0.568 / 1.099 | 0 | 0.0 / 0.0 | 2 | 0.233 to 0.941 | None (None) |
| U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER) | clamp only, 1.5 V at 200 mA | 16 | 5.084 to 12.236 | 3.378 to 4.993 | 0.379 / 1.123 | 0 | 0.0 / 0.0 | 2 | 0.232 to 0.941 | None (None) |
| U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER), D8 with 10 ohm in series | stiff 2.1 V source | 16 | 7.101 to 12.236 | 4.99 to 4.994 | 0.662 / 1.844 | 0 | 0.0 / 0.0 | 4 | 0.453 to 0.952 | None (None) |
| U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER), D8 with 10 ohm in series | clamp only, 2.1 V at 200 mA | 16 | 7.101 to 12.236 | 4.99 to 4.994 | 0.568 / 1.844 | 0 | 0.0 / 0.0 | 4 | 0.453 to 0.952 | None (None) |
| U20 pin 7 to D8 pad 2 bridged (GATE_ISO_OUT to LED_LASER), D8 with 10 ohm in series | clamp only, 1.5 V at 200 mA | 16 | 7.101 to 12.236 | 4.99 to 4.994 | 0.379 / 1.844 | 0 | 0.0 / 0.0 | 4 | 0.453 to 0.952 | None (None) |
| no bridge | stiff 2.1 V source | 16 | 12.069 to 12.236 | 4.991 to 4.993 | 0.662 / 3.852 | 0 | 0.0 / 0.0 | 4 | 0.561 to 0.952 | None (None) |
| no bridge | clamp only, 2.1 V at 200 mA | 16 | 12.069 to 12.236 | 4.991 to 4.993 | 0.0 / 3.852 | 0 | 0.0 / 0.0 | 4 | 0.561 to 0.952 | None (None) |
| no bridge | clamp only, 1.5 V at 200 mA | 16 | 12.069 to 12.236 | 4.991 to 4.993 | 0.0 / 3.852 | 0 | 0.0 / 0.0 | 4 | 0.561 to 0.952 | None (None) |

## +5V_L lost alone with +12V_L up (group C, +5V_L held at 0 V)

| State and corner | U27 reads "armed" with ARM false (us of the 2 ms run) | GATE_OUT (V) | Above 2 V with a request and ARM false (us) | Above 0.5 V with no request (us) |
|---|---|---|---|---|
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs typ, U21 unspecified = on; everything else typical | 1997.8965 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs typ, U21 unspecified = on; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs typ, U21 unspecified = on; everything else typical | 1997.8965 | 11.39 | 1997.8965 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs typ, U21 unspecified = on; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs typ, U21 unspecified = off; everything else typical | 1997.6377 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs typ, U21 unspecified = off; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs typ, U21 unspecified = off; everything else typical | 1997.6377 | 11.39 | 1997.6377 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs typ, U21 unspecified = off; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs high, U21 unspecified = on; everything else typical | 1997.8965 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs high, U21 unspecified = on; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs high, U21 unspecified = on; everything else typical | 1997.8965 | 11.39 | 1997.8965 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs high, U21 unspecified = on; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs high, U21 unspecified = off; everything else typical | 1997.6377 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs high, U21 unspecified = off; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs high, U21 unspecified = off; everything else typical | 1997.6377 | 11.39 | 1997.6377 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs high, U21 unspecified = off; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs low, U21 unspecified = on; everything else typical | 1997.8965 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs low, U21 unspecified = on; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs low, U21 unspecified = on; everything else typical | 1997.8965 | 11.39 | 1997.8965 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs low, U21 unspecified = on; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs low, U21 unspecified = off; everything else typical | 1997.6377 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs low, U21 unspecified = off; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs low, U21 unspecified = off; everything else typical | 1997.6377 | 11.39 | 1997.6377 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs low, U21 unspecified = off; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs wide, U21 unspecified = on; everything else typical | 1997.8965 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs wide, U21 unspecified = on; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs wide, U21 unspecified = on; everything else typical | 1997.8965 | 11.39 | 1997.8965 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs wide, U21 unspecified = on; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs wide, U21 unspecified = off; everything else typical | 1997.6377 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs wide, U21 unspecified = off; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs wide, U21 unspecified = off; everything else typical | 1997.6377 | 11.39 | 1997.6377 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs wide, U21 unspecified = off; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs lowest, U21 unspecified = on; everything else typical | 1997.8965 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs lowest, U21 unspecified = on; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs lowest, U21 unspecified = on; everything else typical | 1997.8965 | 11.39 | 1997.8965 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs lowest, U21 unspecified = on; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |
| no request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs lowest, U21 unspecified = off; everything else typical | 1997.6377 | 0.0 | 0.0 | 0.0 |
| no request, armed; logic outputs below 1.65 V at the rail | U27 inputs lowest, U21 unspecified = off; everything else typical | 0.0 | 0.0 | 0.0 | 0.0 |
| request, unarmed; logic outputs below 1.65 V at the rail | U27 inputs lowest, U21 unspecified = off; everything else typical | 1997.6377 | 11.39 | 1997.6377 | 0.0 |
| request, armed; logic outputs below 1.65 V at the rail | U27 inputs lowest, U21 unspecified = off; everything else typical | 0.0 | 11.39 | 0.0 | 0.0 |

