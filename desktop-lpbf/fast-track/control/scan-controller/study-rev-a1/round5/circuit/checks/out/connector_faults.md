# Every off-board pin and its cable faults (item 6)

Written by `checks/connector_faults.py` from `design.py`'s values, PR 506's wiring plan and the public documents. *Calculated* unless the basis column says otherwise.

| Connector | Pin | Fault or condition | What happens | Outcome | Basis | Finding or note |
|---|---|---|---|---|---|---|
| J1 | 1 +24V_IN | open | board off; with USB in, the Pico and the logic stay up (USB-only state): gate and 0-10 V at 0 V, LASER_PG low | safe | files |  |
| J1 | 2 GND | open | the board keeps running: its 0.1 to 0.2 A returns through R37, the box and PE, and through the USB shield | unnoticed | files | C9 |
| J1 | 1-2 | shorted in the cable or plug | not through the board: the cabinet supply's 10 A (15 A for 2 to 3 s at a time) through 20 AWG cores, and no DC fuse in the feed | damage (cable, off-board) | files | C1 |
| J1 | 1-2 | swapped | +24 V on board GND: 7 to 10 A through R37 (0805 jumper), 4 to 5 A through the USB ground; F1 and D1 are not in the loop | damage (R37, USB cable, the Pi's ground) | j1_reversed.py | C1 |
| J1 | 1 | plugged live | 13 to 53 % of F1's melting figure per plug | safe | f1_hotplug.py (simulated) |  |
| J4 | 1-3 FIN1-FIN3 | normal, on | 3.2 / 4.2 / 5.2 mA, 0.13 W at most in a 0.25 W resistor | safe | calculated |  |
| J4 | 1-3 | reversed against 0V_F | 6.0 mA through the 1N4148W, 0.17 W in the resistor; the LEDs see 0.7 V | safe | calculated |  |
| J4 | 1-3 | open, or shorted to 0V_F or the shield | input off: no permit (IN1, IN2) or SAFETY_OK false (IN3). A short to 0 V also shorts the 24 V source behind it, which has no fuse | safe for the board | files |  |
| J4 | 1-2 FIN1-FIN2 | shorted together | each input follows the other, so P1 becomes O2_OK OR valve-open instead of AND: with the valve open and the oxygen high, P1 reads true | unsafe | files | in the gate review's fault list as 'the two bridged' |
| J4 | 1-3 | shorted to a +24 V core | the input reads on whatever its source does | unsafe | files | same class as the row above |
| J4 | 2 FIN2 | valve G-04 switched off with no diode across its coil | 0.4 to 2 kV across R42, 3 to 97 mJ in it, for 0.05 to 1 ms each time | damage (R42, in time) | in2_coil_kick.py (simulated) | C15 |
| J4 | 4 FIN4 | normal, 3.0 / 3.3 / 5.0 V high level | 3.8 / 4.5 / 8.1 mA; the opto has to sink 0.33 mA | safe | calculated |  |
| J4 | 3-4 FIN3-FIN4, or 4 to +24 V | shorted | 49 mA (LED limit 50 mA) and 1.1 W in a 0.25 W resistor (up to 1.6 W at 28.8 V); 24 V also reaches the heartbeat source's output pin | damage (R44, U44, the heartbeat source) | calculated | C6 |
| J4 | 4 FIN4 | open, shorted to 0V_F, or stuck high | no falling edges: P2 drops within 169 to 324 ms | safe | limits_and_timing.py |  |
| J4 | 5 0V_F | open | all four inputs dark | safe | files |  |
| J4 | plug | the laser's 4-pin plug put in J4 (two positions fit) | the laser's inputs meet resistors and LEDs; J4 drives nothing | safe | files; header type from LCSC's part record |  |
| J4 | plug | J4's 5-pin plug offered to J3 | does not enter: the header is the closed type, 4 positions | safe | LCSC's part record and photo for C441184 |  |
| J3 | 1 GATE_OUT | shorted to GND_L (pin 2) while the gate is high | 1.21 / 1.49 / 1.82 W in R34, a 0.1 W part; it burns open and the gate is dead | damage (R34), then safe | calculated | C5 |
| J3 | 1 GATE_OUT | a laser input of 50 ohm | 4.1 V at the laser, 664 mW in R34 | damage (R34) | calculated | a 50 ohm input would be C5 again |
| J3 | 1 GATE_OUT | a laser input of 2000 ohm | 11.6 V at the laser, 3 mW in R34 | safe | calculated | IPG's guide: 6 mA sink, 5 to 24 V |
| J3 | 1 GATE_OUT | a laser input of 4000 ohm | 11.9 V at the laser, 1 mW in R34 | safe | calculated | IPG's guide: 6 mA sink, 5 to 24 V |
| J3 | 1 GATE_OUT | open | the laser's modulation input is left to itself | unknown | document | C11: measure the open input on arrival |
| J3 | 3 AOUT | shorted to GND_L (pin 2 or 4) at a high set point | the amplifier limits at about 65 mA: 0.21 W in R29, a 0.1 W part, and PS2 at about 103 to 119 mA against its 83 mA rating | damage (R29 in time; PS2 overloaded) | calculated | C22 |
| J3 | 3 AOUT | open | the laser's analog input is left to itself | unknown | document | C11 |
| J3 | 2, 4 GND_L | one open | the other carries both returns | unnoticed | files |  |
| J3 | 1, 3 | 24 V put on the pin by a wiring error at the laser end | D11 (15 V) or D10 (12 V) conducts with the laser side's supply behind it, if GND_L finds that supply's return | damage (D10 or D11) | suspected | meter the harness at the laser end before it meets the laser |
| J3 | plug | plugged or pulled live | gate low and output at its set point through 100 and 49.9 ohm: no stress on the board. What the laser does when its inputs open with emission on is not public | unknown | document | C11 |
| J2 | CLK, SYNC, X or Y pair | one wire or the pair open | the head gets no valid frame or one dead channel; whether its status word shows that is not public. Nothing in hardware ties the gate to it | unknown | document | C8: pull each pair once at bring-up and watch STATUS and the firmware |
| J2 | CLK, SYNC, X or Y pair | the two wires shorted together | the driver's limit is up to 250 mA: 0.82 W in a 0.6 W package with no thermal shutdown in its data sheet, and PS1 (200 mA) overloaded, so the head side sags; STATUS then reads all ones and the firmware stops | damage (driver, PS1, in time) | data sheet, calculated | C22 |
| J2 | ST pair | open or head off | fail-safe bias 268 mV: STATUS reads all ones, the firmware refuses to arm | safe | link_and_analog.py |  |
| J2 | ST pair | head on, board off | the head's driver feeds +3V3_H backwards through R21 and R22 (680 ohm each): 2 mA at most, so the rail floats to about 1 V and the drivers, whose enables are tied to that rail, are starved rather than driving | safe | estimate | bench: +3V3_H at TP30 with only the head powered |
| J2 | any line | shorted to the shell or the cable's shield | GND_H is tied to the box only through 1 Mohm and 4.7 nF, so no current flows | unnoticed | files |  |
| J2 | 5, 18 (Z) | as built | not driven (U37 and D24 not fitted); SCANLAB marks them do-not-connect without the z option | safe | files, document |  |
| J2 | plug | plugged live | the shell meets first and both chassis are at PE; the lines are RS-485 pins (15 V absolute) behind SM712 diodes | safe | data sheet |  |
| J9 | 1-2 | shorted, or the button stuck | the latch clocks only on the press's edge: no RESET is possible after the next permit loss | safe | files |  |
| J9 | 1 BTN_RC | a wire leaving the box | a logic input with 10 kohm and 100 nF and no series resistor or clamp: an 8 kV contact discharge (150 pF) lifts it by about 12 V against a 6.5 V absolute maximum | damage (U53) if the wire leaves the box | calculated | keep the button and its wires on the box itself |
| USB | shield and ground | as wired | ties board GND to the Pi's ground, which PR 506 ties to the cabinet's 0 V: a third return path, and the fault path of a swapped J1 | unnoticed | files | C1, C9 |
| USB | plug | plugged or pulled live | D3 keeps the board's +5 V and the USB supply apart; the Pico's VBUS pin is not connected on the board | safe | files |  |

Outcomes: damage 10, safe 18, unknown 4, unnoticed 4, unsafe 2 (38 rows).
