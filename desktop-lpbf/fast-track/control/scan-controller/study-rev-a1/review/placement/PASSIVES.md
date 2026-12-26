# Every passive: what it serves, and whether it is there (round2.kicad_pcb)

Written by `scripts/passives.py` from this board's rules file; edit `scan_rules.py`, not this.

144 fitted resistors, capacitors, diodes, inductors and fuses. 38 sit farther from what they serve than their limit, 65 are within it, and for 41 the position doesn't matter (pull-ups, LED and bias resistors, indicator LEDs): those are measured and listed, not judged.

Sorted by how far each is off: "x limit" is the measured copper path (or gap) over its limit. The limits are the makers' where they give a number, otherwise working numbers (see `scan_rules.py`, LIMITS).

| Part | Value | Serves (pin or loop) | Measured | x limit | Rating | Placed beside (gen_pcb.py) |
|---|---|---|---|---|---|---|
| C4 | 22uF | output capacitor: closes the output current loop at the inductor | C4.1 to L1.2: 137.0 mm apart, 172.8 mm of copper | 27.4 | should: finding No. 1 | U2 (not fitted), step 2 |
| C5 | 22uF | output capacitor: closes the output current loop at the inductor | C5.1 to L1.2: 133.8 mm apart, 178.3 mm of copper | 26.8 | should: finding No. 1 | U2 (not fitted), step 2 |
| C7 | 3.3nF | ripple injection is referred to the output capacitor's voltage | C7.2 to C4.1: 131.9 mm apart, 181.0 mm of copper | 13.2 | -: goes with finding No. 1: C7 taps +5V near L1, which is right once C4 and C5 move there | R6, step 1 |
| R1 | 31.6k 1% | feedback senses the output at its capacitor | R1.1 to C4.1: 130.7 mm apart, 156.4 mm of copper | 8.7 | -: goes with finding No. 1: R1 taps +5V near L1, which is right once C4 and C5 move there | U1, step 1 |
| C33 | 10uF | a converter's output capacitor at the inductor's output pad (generic rule) | L1.2 (33uH) on +5V: nearest capacitor to ground is C33 (10uF) at 44.9 mm, 62.3 mm of copper | 7.5 | -: the first capacitor on +5V after L1: it is where it belongs (PS2's input), it only shows how far the output loop reaches | PS2, step 2 |
| L1 | 33uH | a converter's output capacitor at the inductor's output pad (generic rule) | L1.2 (33uH) on +5V: nearest capacitor to ground is C33 (10uF) at 44.9 mm, 62.3 mm of copper | 7.5 | should: the other end of finding No. 1: L1 is at U1, where it belongs; its output pad has no capacitor | U1, step 1 |
| R64 | 1k | read-back isolation: the long run to the Pico should be on the Pico's side of the resistor | R64.1 to U56.4: 89.3 mm apart, 105.5 mm of copper | 7.0 | later | A1, step 1 |
| C37 | 100nF | C37 is the capacitor meant for this pin: isolator U23 logic-side supply (VDD1 is pin 1) | C37 (100nF) to U23.1: 7.1 mm apart, 24.3 mm of copper, loop 31.5 mm | 4.8 | later | U23, step 2 |
| R65 | 1k | read-back isolation: the long run to the Pico should be on the Pico's side of the resistor | R65.1 to U51.5: 51.3 mm apart, 70.9 mm of copper | 4.7 | later | A1, step 1 |
| C38 | 100nF | C38 is the capacitor meant for this pin: isolator U23 laser-side supply (VDD2 is pin 16) | C38 (100nF) to U23.16: 5.9 mm apart, 19.5 mm of copper, loop 28.3 mm | 3.9 | later | U23, step 2 |
| C8 | 100nF | ripple-injection coupling capacitor: it is part of the FB node | C8.2 to U1.5: 11.5 mm apart, 22.3 mm of copper | 3.9 | later | C7, step 1 |
| D11 | SMAJ15A | TVS on the laser gate output between the terminal and the driver | D11@GATE_OUT: 11.0 mm of copper from J3.1, on a 11.0 mm stub off the 23.1 mm run to R34@GATE_OUT | 3.7 | later | J3, step 1 |
| C10 | 10uF | C10 is the capacitor meant for this pin: reservoir on VSYS at the Pico's pin | C10 (10uF) to A1.39: 15.4 mm apart, 23.0 mm of copper, loop 44.9 mm | 3.1 | later | A1, step 1 |
| C61 | 1uF 50V X7R | timing capacitor of U52, REXT/CEXT side | C61.2 to U52.7: 5.2 mm apart, 16.2 mm of copper | 2.7 | later | U52, step 1 |
| D22 | SM712 | TVS on X+ between the DB-25 pin and the driver | D22@X_P: 7.7 mm of copper from J2.16, on a 7.7 mm stub off the 22.8 mm run to U35.6 | 2.6 | later | J2, step 1 |
| C19 | 10uF | AMS1117 input capacitor: C19, PS1's output capacitor, is the only one on +5V_H, so it serves both | C19 (10uF) to U30.3: 12.8 mm apart, 20.6 mm of copper, loop 33.2 mm | 2.6 | later | PS1, step 1 |
| R16 | 47R | series resistor at the driving pin | R16.1 to A1.20: 31.3 mm apart, 36.9 mm of copper | 2.5 | later | J7 (not fitted), step 1 |
| R17 | 47R | keeps the AUX header's stub off GATE_FINAL | R17.1 to U57.4: 24.7 mm apart, 32.2 mm of copper | 2.1 | later | J7 (not fitted), step 1 |
| C27 | 100nF | C27 is the capacitor meant for this pin: RS-422 transceiver U34 supply (VCC is pin 8) | C27 (100nF) to U34.8: 6.3 mm apart, 10.8 mm of copper, loop 20.1 mm | 2.1 | later | U34, step 2 |
| C28 | 100nF | C28 is the capacitor meant for this pin: RS-422 transceiver U35 supply (VCC is pin 8) | C28 (100nF) to U35.8: 6.3 mm apart, 10.0 mm of copper, loop 19.3 mm | 2.1 | later | U35, step 2 |
| C29 | 100nF | C29 is the capacitor meant for this pin: RS-422 transceiver U36 supply (VCC is pin 8) | C29 (100nF) to U36.8: 6.3 mm apart, 9.7 mm of copper, loop 19.0 mm | 2.1 | later | U36, step 2 |
| C6 | 2.2nF | bootstrap capacitor at the BST pin | C6.1 to U1.7: 3.0 mm apart, 11.9 mm of copper | 2.0 | later | U1, step 1 |
| C60 | 1uF 50V X7R | timing capacitor of U51, REXT/CEXT side | C60.2 to U51.7: 5.2 mm apart, 7.8 mm of copper | 1.7 | later | U51, step 1 |
| D3 | B5819W | diode-OR into VSYS at the Pico's pin | D3.1 to A1.39: 15.3 mm apart, 25.7 mm of copper | 1.7 | later | A1, step 1 |
| C62 | 3.3uF 50V X7R | second timing capacitor of U52 (in with JP2) | C62.1 to U52.6: 10.3 mm apart, 17.3 mm of copper | 1.7 | later | JP2, step 1 |
| D21 | SM712 | TVS on SYNC- between the DB-25 pin and the driver | D21@SYNC_N: 5.1 mm of copper from J2.2, on a 5.1 mm stub off the 18.2 mm run to U34.7 | 1.7 | later | J2, step 1 |
| D20 | SM712 | TVS on CLK- between the DB-25 pin and the driver | D20@CLK_N: 4.1 mm of copper from J2.1, on a 4.1 mm stub off the 20.1 mm run to U33.7 | 1.4 | later | J2, step 1 |
| D10 | SMAJ12A | TVS on the 0-10 V output between the terminal and the amplifier | D10@AOUT: 4.1 mm of copper from J3.3, on a 4.1 mm stub off the 21.4 mm run to R29@AOUT | 1.4 | later | J3, step 1 |
| C47 | 100nF | C47 is the capacitor meant for this pin: gate optocoupler bypass between pins 8 and 5 | C47 (100nF) to U20.8: 6.6 mm apart, 11.7 mm of copper, loop 16.5 mm | 1.3 | later | U20, step 2 |
| C3 | 2.2uF 100V | input capacitor (the ceramic one): the switching current loop VIN -> GND must be as small as possible | C3 (2.2uF 100V) to U1.2: 2.9 mm apart, 6.5 mm of copper, loop 14.9 mm | 1.3 | later | U1, step 2 |
| C41 | 1uF | C41 is the capacitor meant for this pin: DAC reference input bypass | C41 (1uF) to U24.2: 6.1 mm apart, 9.7 mm of copper, loop 23.6 mm | 1.2 | later | U25, step 1 |
| C46 | 1uF 25V | C46 is the capacitor meant for this pin: amplifier supply bypass | C46 (1uF 25V) to U26.7: 2.1 mm apart, 5.2 mm of copper, loop 17.9 mm | 1.2 | later | U26, step 2 |
| R3 | 31.6k 1% | RON resistor at its pin: the pin is noise-sensitive | R3.2 to U1.4: 3.5 mm apart, 4.5 mm of copper | 1.2 | later | U1, step 1 |
| C67 | 100nF | C67 is the capacitor meant for this pin: supply bypass for U52 | C67 (100nF) to U52.8: 3.4 mm apart, 3.2 mm of copper, loop 13.2 mm | 1.1 | later | U52, step 2 |
| R5 | 13.7k 1% | enable divider | R5.1 to U1.3: 5.1 mm apart, 13.0 mm of copper | 1.1 | later | U1, step 1 |
| C44 | 22pF C0G | feedback capacitor at the inverting input | C44.2 to U26.2: 3.6 mm apart, 8.5 mm of copper | 1.1 | later | U26, step 1 |
| C18 | 10uF | C18 is the capacitor meant for this pin: DC-DC module PS1 input capacitor | C18 (10uF) to PS1.2: 5.2 mm apart, 7.2 mm of copper, loop 17.3 mm | 1.1 | later | PS1, step 2 |
| C30 | 100nF | a supply capacitor within reach of a fitted part on its rail (generic rule) | C30 (100nF) on +3V3_H: placed 1.3 mm from U37.2, which is not fitted; the nearest fitted user is U36.3 at 5.2 mm | 1.1 | later | U37 (not fitted), step 2 |
| C14 | 1nF C0G | timing capacitor of U10, REXT/CEXT side | C14.2 to U10.7: 2.9 mm apart, 5.3 mm of copper | 1.0 | - | U10, step 1 |
| C40 | 1uF | C40 is the capacitor meant for this pin: DAC supply bypass | C40 (1uF) to U24.1: 2.0 mm apart, 4.2 mm of copper, loop 14.2 mm | 0.9 | - | U24, step 2 |
| C45 | 100nF | C45 is the capacitor meant for this pin: amplifier supply bypass | C45 (100nF) to U26.7: 1.3 mm apart, 2.7 mm of copper, loop 13.8 mm | 0.9 | - | U26, step 2 |
| C69 | 100nF | C69 is the capacitor meant for this pin: supply bypass for U54 | C69 (100nF) to U54.5: 1.4 mm apart, 2.5 mm of copper, loop 13.7 mm | 0.9 | - | U54, step 2 |
| C17 | 100nF | C17 is the capacitor meant for this pin: supply bypass for U11 | C17 (100nF) to U11.5: 1.5 mm apart, 2.2 mm of copper, loop 13.5 mm | 0.9 | - | U11, step 2 |
| R4 | 100k 1% | enable divider | R4.2 to U1.3: 5.3 mm apart, 10.6 mm of copper | 0.9 | - | U1, step 1 |
| C24 | 100nF | C24 is the capacitor meant for this pin: isolator U32 logic-side supply | C24 (100nF) to U32.1: 1.7 mm apart, 1.8 mm of copper, loop 11.2 mm | 0.9 | - | U32, step 2 |
| C25 | 100nF | C25 is the capacitor meant for this pin: isolator U32 head-side supply | C25 (100nF) to U32.8: 1.7 mm apart, 2.7 mm of copper, loop 12.1 mm | 0.9 | - | U32, step 2 |
| C68 | 100nF | C68 is the capacitor meant for this pin: supply bypass for U53 | C68 (100nF) to U53.8: 1.4 mm apart, 2.4 mm of copper, loop 13.0 mm | 0.9 | - | U53, step 2 |
| R61 | 100k 1% | timing resistor of U52 on its REXT/CEXT pin | R61.2 to U52.7: 1.4 mm apart, 5.1 mm of copper | 0.8 | - | U52, step 1 |
| C49 | 1uF 25V | C49 is the capacitor meant for this pin: gate driver bypass: it supplies the output edge's current | C49 (1uF 25V) to U27.1: 1.5 mm apart, 2.8 mm of copper, loop 9.9 mm | 0.8 | - | U27, step 2 |
| C52 | 100nF X7R | timing capacitor of U12, REXT/CEXT side | C52.2 to U12.7: 2.5 mm apart, 4.5 mm of copper | 0.8 | - | U12, step 1 |
| C23 | 100nF | C23 is the capacitor meant for this pin: isolator U31 head-side supply | C23 (100nF) to U31.16: 1.6 mm apart, 2.4 mm of copper, loop 9.1 mm | 0.8 | - | U31, step 2 |
| R6 | 100k | ripple-injection resistor taps the switch node | R6.1 to U1.8: 4.0 mm apart, 4.4 mm of copper | 0.8 | - | U1, step 1 |
| C43 | 1nF C0G | filter capacitor at the amplifier's input | C43.1 to U26.3: 3.1 mm apart, 6.3 mm of copper | 0.8 | - | Q1, step 1 |
| C26 | 100nF | C26 is the capacitor meant for this pin: RS-422 transceiver U33 supply (VCC is pin 8) | C26 (100nF) to U33.8: 1.7 mm apart, 2.4 mm of copper, loop 11.7 mm | 0.8 | - | U33, step 2 |
| C64 | 100nF | debounce capacitor: also what keeps noise on the panel-button wire off the latch clock | C64.1 to U53.3: 27.0 mm apart, 31.3 mm of copper | 0.8 | - | SW2, step 1 |
| R27 | 30.1k 0.1% | feedback resistor at the inverting input | R27.2 to U26.2: 3.0 mm apart, 6.3 mm of copper | 0.8 | - | U26, step 1 |
| R28 | 10.0k 0.1% | gain resistor at the inverting input | R28.1 to U26.2: 3.1 mm apart, 4.4 mm of copper | 0.8 | - | U26, step 1 |
| C72 | 100nF | C72 is the capacitor meant for this pin: supply bypass for U57 | C72 (100nF) to U57.5: 1.4 mm apart, 2.2 mm of copper, loop 11.3 mm | 0.8 | - | U57, step 2 |
| R2 | 10k 1% | feedback divider at the FB pin | R2.1 to U1.5: 2.1 mm apart, 4.5 mm of copper | 0.8 | - | U1, step 1 |
| C22 | 100nF | C22 is the capacitor meant for this pin: isolator U31 logic-side supply | C22 (100nF) to U31.1: 1.5 mm apart, 2.2 mm of copper, loop 8.8 mm | 0.7 | - | U31, step 2 |
| C50 | 100nF | C50 is the capacitor meant for this pin: gate driver bypass: it supplies the output edge's current | C50 (100nF) to U27.1: 1.5 mm apart, 2.9 mm of copper, loop 8.9 mm | 0.7 | - | U27, step 2 |
| C2 | 2.2uF 100V | 2.2 uF at the entry: damps the cable's hot-plug ring together with C1 | C2.1 to D2.1: 2.0 mm apart, 6.9 mm of copper | 0.7 | - | D1, step 0 |
| C31 | 100nF | C31 is the capacitor meant for this pin: RS-422 transceiver U38 supply (VCC is pin 8) | C31 (100nF) to U38.8: 1.3 mm apart, 2.8 mm of copper, loop 10.3 mm | 0.7 | - | U38, step 2 |
| D25 | SM712 | TVS on STATUS+ between the DB-25 pin and the receiver | D25@ST_P: 13.7 mm of copper from J2.19, on a 0.9 mm stub off the 28.4 mm run to U38.6 | 0.7 | - | J2, step 1 |
| C71 | 100nF | C71 is the capacitor meant for this pin: supply bypass for U56 | C71 (100nF) to U56.5: 1.4 mm apart, 2.2 mm of copper, loop 10.1 mm | 0.7 | - | U56, step 2 |
| C54 | 100nF | C54 is the capacitor meant for this pin: supply bypass for U13 | C54 (100nF) to U13.5: 1.5 mm apart, 2.2 mm of copper, loop 9.4 mm | 0.6 | - | U13, step 2 |
| C65 | 100nF | C65 is the capacitor meant for this pin: supply bypass for U50 | C65 (100nF) to U50.5: 1.5 mm apart, 2.2 mm of copper, loop 9.4 mm | 0.6 | - | U50, step 2 |
| R26 | 1.00k 0.1% | output filter resistor into the amplifier's input | R26.2 to U26.3: 3.1 mm apart, 6.2 mm of copper | 0.6 | - | Q1, step 1 |
| R20 | 120R | termination at the receiver's pins, the end of the line | R20.2 to U38.7: 3.1 mm apart, 4.9 mm of copper | 0.6 | - | U38, step 1 |
| C70 | 100nF | C70 is the capacitor meant for this pin: supply bypass for U55 | C70 (100nF) to U55.5: 1.4 mm apart, 2.3 mm of copper, loop 8.9 mm | 0.6 | - | U55, step 2 |
| D43 | LED green | input 3 LED, in series with the optocoupler | D43.1 to U43.1: 3.5 mm apart, 5.7 mm of copper | 0.6 | - | U43, step 1 |
| C16 | 100nF | C16 is the capacitor meant for this pin: supply bypass for U10 | C16 (100nF) to U10.8: 1.3 mm apart, 1.6 mm of copper, loop 8.8 mm | 0.6 | - | U10, step 2 |
| C53 | 100nF | C53 is the capacitor meant for this pin: supply bypass for U12 | C53 (100nF) to U12.8: 1.3 mm apart, 1.7 mm of copper, loop 8.8 mm | 0.6 | - | U12, step 2 |
| C66 | 100nF | C66 is the capacitor meant for this pin: supply bypass for U51 | C66 (100nF) to U51.8: 1.3 mm apart, 1.6 mm of copper, loop 8.8 mm | 0.6 | - | U51, step 2 |
| C34 | 10uF 25V | C34 is the capacitor meant for this pin: DC-DC module PS2 output capacitor | C34 (10uF 25V) to PS2.4: 2.7 mm apart, 4.2 mm of copper, loop 13.2 mm | 0.6 | - | PS2, step 2 |
| C42 | 100nF | C42 is the capacitor meant for this pin: reference input bypass | C42 (100nF) to U25.1: 1.5 mm apart, 2.1 mm of copper, loop 8.3 mm | 0.6 | - | U25, step 2 |
| C48 | 100nF | C48 is the capacitor meant for this pin: arm optocoupler bypass between pins 8 and 5 | C48 (100nF) to U21.8: 1.3 mm apart, 2.7 mm of copper, loop 10.9 mm | 0.6 | - | U21, step 2 |
| D23 | SM712 | TVS on Y+ between the DB-25 pin and the driver | D23@Y_P: 9.8 mm of copper from J2.17, on a 1.6 mm stub off the 20.5 mm run to U36.6 | 0.5 | - | J2, step 1 |
| D42 | LED green | input 2 LED, in series with the optocoupler | D42.1 to U42.1: 3.1 mm apart, 5.3 mm of copper | 0.5 | - | U42, step 1 |
| C39 | 100nF | C39 is the capacitor meant for this pin: DAC supply bypass | C39 (100nF) to U24.1: 1.5 mm apart, 2.2 mm of copper, loop 6.7 mm | 0.5 | - | U24, step 2 |
| R29 | 49.9R | isolation resistor at the amplifier's output, before the cable's capacitance | R29.1 to U26.6: 1.4 mm apart, 3.1 mm of copper | 0.5 | - | U26, step 1 |
| R10 | 30.1k 1% | timing resistor of U10 on its REXT/CEXT pin | R10.2 to U10.7: 1.4 mm apart, 2.4 mm of copper | 0.5 | - | U10, step 1 |
| R38 | 49.9k 1% | timing resistor of U12 on its REXT/CEXT pin | R38.2 to U12.7: 1.4 mm apart, 2.4 mm of copper | 0.5 | - | U12, step 1 |
| R60 | 249k 1% | timing resistor of U51 on its REXT/CEXT pin | R60.2 to U51.7: 1.4 mm apart, 2.4 mm of copper | 0.5 | - | U51, step 1 |
| C20 | 22uF | C20 is the capacitor meant for this pin: AMS1117 output capacitor (needed for stability) | C20 (22uF) to U30.2: 1.2 mm apart, 2.5 mm of copper, loop 11.6 mm | 0.5 | - | U30, step 2 |
| C63 | 1nF C0G | 1 us filter capacitor at the Schmitt input it filters | C63.1 to U53.6: 1.8 mm apart, 3.0 mm of copper | 0.5 | - | U53, step 1 |
| D54 | 1N4148W | reverse-protection diode across the optocoupler LED | D54.1 to U44.1: 1.7 mm apart, 3.8 mm of copper | 0.4 | - | U44, step 1 |
| R41 | 4.7k | series resistor at the terminal: the run to the optocoupler carries limited current | R41.1 to J4.1: 1.4 mm apart, 3.8 mm of copper | 0.4 | - | J4, step 1 |
| R42 | 4.7k | series resistor at the terminal: the run to the optocoupler carries limited current | R42.1 to J4.2: 1.4 mm apart, 3.8 mm of copper | 0.4 | - | J4, step 1 |
| R43 | 4.7k | series resistor at the terminal: the run to the optocoupler carries limited current | R43.1 to J4.3: 1.4 mm apart, 3.8 mm of copper | 0.4 | - | J4, step 1 |
| R44 | 470R | series resistor at the terminal: the run to the optocoupler carries limited current | R44.1 to J4.4: 1.4 mm apart, 3.8 mm of copper | 0.4 | - | J4, step 1 |
| C15 | 100nF | power-on clear capacitor, shared by U10, U12 and U51 | C15.1 to U10.3: 1.8 mm apart, 6.4 mm of copper | 0.4 | - | U10, step 1 |
| R34 | 100R | series resistor at the driver's output | R34.1 to U27.5: 1.5 mm apart, 1.9 mm of copper | 0.4 | - | U27, step 1 |
| D2 | SMBJ58A | TVS clamps at the entry, before the 52 mm run to the buck | D2.1 to D1.1: 1.1 mm apart, 3.6 mm of copper | 0.4 | - | D1, step 0 |
| C36 | 10uF | C36 is the capacitor meant for this pin: 78L05 output capacitor | C36 (10uF) to U22.1: 1.2 mm apart, 2.0 mm of copper, loop 8.5 mm | 0.3 | - | U22, step 2 |
| C35 | 1uF | C35 is the capacitor meant for this pin: 78L05 input capacitor | C35 (1uF) to U22.3: 1.2 mm apart, 1.5 mm of copper, loop 8.0 mm | 0.3 | - | U22, step 2 |
| D41 | LED green | input 1 LED, in series with the optocoupler | D41.1 to U41.1: 1.3 mm apart, 2.8 mm of copper | 0.3 | - | U41, step 1 |
| F1 | 1A 63V fast | fuse first: everything after it is protected | F1.1 to J1.1: 1.7 mm apart, 4.1 mm of copper | 0.3 | - | J1, step 1 |
| D53 | 1N4148W | reverse-protection diode across input 3's LEDs | D53.1 to D43.2: 1.0 mm apart, 2.2 mm of copper | 0.2 | - | D43, step 1 |
| D51 | 1N4148W | reverse-protection diode across input 1's LEDs | D51.1 to D41.2: 1.2 mm apart, 1.9 mm of copper | 0.2 | - | D41, step 1 |
| D52 | 1N4148W | reverse-protection diode across input 2's LEDs | D52.1 to D42.2: 1.2 mm apart, 1.8 mm of copper | 0.2 | - | D42, step 1 |
| C32 | 4.7nF 1kV | GND_H to chassis capacitor at the DB-25 shell, where cable-shield current lands | C32.2 to J2.0: 2.6 mm apart, 5.2 mm of copper | 0.2 | - | J2, step 1 |
| C1 | 33uF 100V | 33 uF bulk and damping for the buck's input | C1.1 to U1.2: 1.5 mm apart, 1.4 mm of copper | 0.1 | - | U1, step 2 |
| D1 | SS210 | series Schottky against reverse polarity, after the fuse | D1.2 to F1.2: 1.1 mm apart, 3.0 mm of copper | - | - | F1, step 1 |
| D4 | LED green | PWR LED resistor: shows that the buck runs | R7.1 to L1.2: 137.4 mm apart, 175.3 mm of copper | - | - | R7, step 1 |
| D5 | LED red | GATE LED resistor | R15.1 to U57.4: 1.5 mm apart, 2.3 mm of copper | - | - | R15, step 1 |
| D6 | LED yellow | ARMED LED resistor | R14.1 to U11.4: 7.6 mm apart, 13.4 mm of copper | - | - | R14, step 1 |
| D7 | LED green | HEAD LED resistor | R19.1 to U30.2: 1.2 mm apart, 2.6 mm of copper | - | - | R19, step 1 |
| D8 | LED green | LASER LED resistor | R24.1 to U22.1: 1.6 mm apart, 2.2 mm of copper | - | - | R24, step 1 |
| D9 | LED red | GATE OUT LED resistor | R36.1 to U27.5: 1.4 mm apart, 2.4 mm of copper | - | - | R36, step 1 |
| D60 | LED green | status LED resistor | R67.1 to U50.4: 2.7 mm apart, 4.0 mm of copper | - | - | R67, step 1 |
| D61 | LED green | status LED resistor | R68.1 to U51.5: 10.9 mm apart, 17.3 mm of copper | - | - | R68, step 1 |
| D62 | LED green | status LED resistor | R69.1 to U56.4: 17.3 mm apart, 25.8 mm of copper | - | - | R69, step 1 |
| R7 | 2.2k | PWR LED resistor: shows that the buck runs | R7.1 to L1.2: 137.4 mm apart, 175.3 mm of copper | - | - | U2 (not fitted), step 2 |
| R8 | 100k | pull-down: holds the gate request low while the Pico's pin floats (reset, no firmware) | R8.1 to A1.11: 1.2 mm apart, 3.2 mm of copper | - | - | A1, step 1 |
| R9 | 100k | pull-down: holds the heartbeat low while the Pico's pin floats | R9.1 to A1.12: 1.2 mm apart, 3.2 mm of copper | - | - | A1, step 1 |
| R11 | 10k | power-on clear: pull-up | R11.2 to U10.3: 1.4 mm apart, 2.3 mm of copper | - | - | U10, step 1 |
| R12 | 150R | gate optocoupler LED resistor | R12.2 to U20.2: 1.3 mm apart, 2.7 mm of copper | - | - | U20, step 1 |
| R13 | 150R | arm optocoupler LED resistor | R13.2 to U21.2: 1.3 mm apart, 2.4 mm of copper | - | - | U21, step 1 |
| R14 | 1k | ARMED LED resistor | R14.1 to U11.4: 7.6 mm apart, 13.4 mm of copper | - | - | U13, step 1 |
| R15 | 1k | GATE LED resistor | R15.1 to U57.4: 1.5 mm apart, 2.3 mm of copper | - | - | U57, step 1 |
| R18 | 1k | minimum load for the unregulated DC-DC module | R18.1 to PS1.4: 10.2 mm apart, 16.4 mm of copper | - | - | U30, step 1 |
| R19 | 1k | HEAD LED resistor | R19.1 to U30.2: 1.2 mm apart, 2.6 mm of copper | - | - | U30, step 2 |
| R21 | 680R | fail-safe bias | R21.2 to U38.6: 2.1 mm apart, 4.8 mm of copper | - | - | U38, step 1 |
| R22 | 680R | fail-safe bias | R22.1 to U38.7: 3.3 mm apart, 5.1 mm of copper | - | - | U38, step 1 |
| R23 | 1M | GND_H bleed to chassis | R23.2 to J2.0: 2.5 mm apart, 5.0 mm of copper | - | - | J2, step 1 |
| R24 | 2.2k | LASER LED resistor | R24.1 to U22.1: 1.6 mm apart, 2.2 mm of copper | - | - | U22, step 2 |
| R30 | 100k | 100k to ground on the 0-10 V output | R30.1 to J3.3: 2.8 mm apart, 6.5 mm of copper | - | - | J3, step 1 |
| R31 | 1k | gate optocoupler pull-up | R31.2 to U20.6: 1.3 mm apart, 2.2 mm of copper | - | - | U20, step 1 |
| R32 | 1k | arm optocoupler pull-up | R32.2 to U21.6: 1.3 mm apart, 2.7 mm of copper | - | - | U21, step 1 |
| R33 | 10k | ARM_L pull-up | R33.2 to U27.3: 2.8 mm apart, 5.5 mm of copper | - | - | Q2, step 1 |
| R35 | 10k | gate output pull-down | R35.1 to J3.1: 3.2 mm apart, 4.7 mm of copper | - | - | J3, step 1 |
| R36 | 4.7k | GATE OUT LED resistor | R36.1 to U27.5: 1.4 mm apart, 2.4 mm of copper | - | - | U27, step 1 |
| R37 | 0R | 0 ohm from GND to the chassis hole at the 24 V entry | R37.2 to MH3.1: 1.3 mm apart, 2.5 mm of copper | - | - | MH3, step 0 |
| R51 | 10k | pull-up for status input 1 (optocoupler collector) | R51.2 to U41.4: 23.7 mm apart, 35.3 mm of copper | - | - | A1, step 1 |
| R52 | 10k | pull-up for status input 2 (optocoupler collector) | R52.2 to U42.4: 23.4 mm apart, 33.6 mm of copper | - | - | A1, step 1 |
| R53 | 10k | pull-up for status input 3 (optocoupler collector) | R53.2 to U43.4: 28.3 mm apart, 43.3 mm of copper | - | - | A1, step 1 |
| R54 | 10k | pull-up for status input 4 (optocoupler collector) | R54.2 to U44.4: 15.0 mm apart, 17.3 mm of copper | - | - | A1, step 1 |
| R62 | 1k | 1 us filter resistor | R62.1 to U54.4: 1.4 mm apart, 2.4 mm of copper | - | - | U54, step 1 |
| R63 | 10k | RESET pull-up | R63.2 to SW2.1: 1.6 mm apart, 2.4 mm of copper | - | - | SW2, step 1 |
| R66 | 10k | pull-up for the SERVICE jumper | R66.2 to JP1.1: 2.9 mm apart, 4.9 mm of copper | - | - | JP1, step 1 |
| R67 | 1k | status LED resistor | R67.1 to U50.4: 2.7 mm apart, 4.0 mm of copper | - | - | U55, step 1 |
| R68 | 1k | status LED resistor | R68.1 to U51.5: 10.9 mm apart, 17.3 mm of copper | - | - | U55, step 1 |
| R69 | 1k | status LED resistor | R69.1 to U56.4: 17.3 mm apart, 25.8 mm of copper | - | - | U57, step 1 |
