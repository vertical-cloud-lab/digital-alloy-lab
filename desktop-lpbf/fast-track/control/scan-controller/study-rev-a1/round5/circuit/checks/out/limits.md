| Part | What | Stress | Limit | Use of limit | Inside | How it was worked out | If not inside |
|---|---|---|---|---|---|---|---|
| F1 | continuous current at 19.2 V in, typical load | 0.094 A | 0.75 A | 12 % | yes | buck output power / 0.85 / 19.2 V; limit = 75 % of 1 A (Littelfuse rerating at 25 C) |  |
| F1 | continuous current at the buck's 11.6 V turn-off, both modules at full load | 0.31 A | 0.6 A | 52 % | yes | worst load; limit = 60 % of 1 A (75 % x 80 % at 70 C) |  |
| D1 SS210 | reverse voltage, J1 reversed at 28.8 V | 28.8 V | 100 V | 29 % | yes | blocks the reversed supply |  |
| D2 SMBJ58A | supply against stand-off | 28.8 V | 58 V | 50 % | yes | no conduction in normal use |  |
| U1 LM5164 | input voltage with D2 clamping a surge | 93.6 V | 100 V | 94 % | yes | D2 clamp at 6.4 A (data sheet) against VIN absolute maximum |  |
| U1 LM5164 | output current, typical | 0.307 A | 1 A | 31 % | yes | sum of the 5 V loads |  |
| U1 LM5164 | output current, both modules at full load | 0.611 A | 1 A | 61 % | yes | Pico 100 mA + 257 mA + 254 mA |  |
| L1 | peak current in overload against saturation | 1.75 A | 1.65 A | 106 % | **no** | LM5164 peak limit maximum against Isat (30 % drop); only in a fault, the limit still acts each cycle | Only while the output is overloaded or shorted. The part loses 30 % of its inductance at 1.65 A, it does not fail, and the LM5164 limits every cycle. No change. |
| L1 | peak current, typical load | 0.457 A | 1.65 A | 28 % | yes | load + half the 0.30 A ripple |  |
| PS1 B0505S | output current, head plugged in | 96.8 mA | 200 mA | 48 % | yes | +3V3_H load + AMS1117 quiescent + R18 |  |
| PS1 B0505S | minimum load, head unplugged and no frames | 18 mA | 20 mA | 111 % | **no** | R18 + AMS1117 quiescent + idle drivers, isolators, bias, LED; the module wants 10 % (20 mA) | Below 10 % load the module's output rises above its +10 % band. Everything on +5V_H is the AMS1117 (15 V maximum input) and R18, so nothing is stressed. No change. |
| PS2 B0512S | output current, armed and gating, typical | 38.1 mA | 84 mA | 45 % | yes | +5V_L load + 78L05 + OPA197 + U27 + laser inputs |  |
| PS2 B0512S | output current, worst | 54.3 mA | 84 mA | 65 % | yes | data sheet maxima |  |
| U30 AMS1117 | input headroom at the lowest +5V_H | 1.14 V | 1.3 V | 114 % | **no** | lowest +5V_H minus the highest 3.3 V output, against the 1.3 V dropout at 0.8 A (less at 0.1 A) | Only with every tolerance at its bad end and all four drivers at a current they cannot reach into 120 ohm. The result would be +3V3_H a few tens of mV low, and the drivers work down to 3.135 V. Bench: read TP30 with the head plugged in. |
| U30 AMS1117 | dissipation | 0.18 W | 0.72 W | 25 % | yes | (Vin - 3.3) x load + Vin x 5 mA; limit for 125 C at 60 C board and 90 K/W |  |
| SP3485 (U33-U36, U38) | supply range, low | 3.2 V | 3.13 V | 98 % | yes | AMS1117 lowest output against VCC 3.3 V - 5 % |  |
| SP3485 (U33-U36, U38) | supply range, high | 3.4 V | 3.46 V | 98 % | yes | AMS1117 highest output against VCC 3.3 V + 5 % |  |
| U22 78L05 (SOT-89) | dissipation, armed and gating, typical | 0.226 W | 0.4 W | 56 % | yes | (+12V_L - 5) x load + +12V_L x quiescent; limit = UMW absolute maximum |  |
| U22 78L05 (SOT-89) | dissipation, worst | 0.423 W | 0.4 W | 106 % | **no** | data sheet maxima and the highest +12V_L | Finding N1: the part's own absolute maximum, before any derating for the box temperature. Bench: its case temperature in the closed box, armed and gating. |
| U22 78L05 (SOT-89) | input headroom | 5.76 V | 1.7 V | 30 % | yes | lowest +12V_L minus the highest output against the dropout |  |
| U26 OPA197 | supply for 10.02 V out into 10 k | 11 V | 10.2 V | 93 % | yes | full scale + R29 drop + swing limit at 10 k (125 mV maximum) |  |
| U27 UCC27517 | supply | 13.5 V | 18 V | 75 % | yes | highest +12V_L against the recommended maximum (20 V absolute) |  |
| D11 SMAJ15A | gate high level against stand-off | 13.5 V | 15 V | 90 % | yes | highest +12V_L |  |
| D10 SMAJ12A | full scale against stand-off | 10.1 V | 12 V | 84 % | yes | REF3025 +0.2 %, resistors 0.1 % |  |
| U24 DAC8551 | logic high from U23 at 5 V | 4.35 V | 3.67 V | 84 % | yes | isolator VOH (VDD - 0.4 V) against VIH = 0.7 x VDD |  |
| U24 DAC8551, U25, U23, U20, U21 | +5V_L against 5.5 V | 5.25 V | 5.5 V | 96 % | yes | 78L05 highest output |  |
| U20, U21 6N137-L | LED current, nominal | 11.8 mA | 15 mA | 79 % | yes | (3.3 V - 0.15 V gate output drop - 1.38 V typical VF) / 150 ohm against the recommended maximum |  |
| U20, U21 6N137-L | LED current, worst | 7.01 mA | 5 mA | 71 % | yes | low rail, LVC output drop at 12 mA, highest VF; against the 5 mA threshold maximum |  |
| R12, R13 | dissipation | 0.0246 W | 0.1 W | 25 % | yes | 0603 |  |
| R41-R43 (1206) | dissipation at 19.2 V | 0.0479 W | 0.25 W | 19 % | yes | LED current 3.2 mA |  |
| R41-R43 (1206) | dissipation at 24.0 V | 0.0834 W | 0.25 W | 33 % | yes | LED current 4.2 mA |  |
| R41-R43 (1206) | dissipation at 28.8 V | 0.129 W | 0.25 W | 52 % | yes | LED current 5.2 mA |  |
| U41-U43 EL357N | LED current at 19.2 V against what the pull-up needs | 1.6 mA | 0.45 mA | 28 % | yes | collector current available at a saturated transfer ratio of 50 % (estimate) against 0.33 mA + 0.12 mA pad leakage |  |
| R44 (1206) | dissipation with 5 V on IN4 | 0.0307 W | 0.25 W | 12 % | yes | the intended use |  |
| R44 (1206) | dissipation with 24 V on IN4 (a wrong landing) | 1.1 W | 0.25 W | 438 % | **no** | X4:30 sits beside 24 V terminals | Finding C6. |
| U44 EL357N | LED current with 24 V on IN4 | 48.3 mA | 50 mA | 97 % | yes | absolute maximum |  |
| R34 (0603) | dissipation, gate high into a short | 1.51 W | 0.1 W | 1513 % | **no** | J3 pins 1-2 shorted | Finding C5. |
| R34 (0603) | dissipation, gate high into 6 mA | 0.0036 W | 0.1 W | 4 % | yes | the laser's guide value |  |
| R29 (0603) | dissipation, AOUT shorted at full scale | 0.211 W | 0.1 W | 211 % | **no** | OPA197 short-circuit current 65 mA | Only while marking at full power into a shorted cable; twice the 0603's rating. Later: an 0805 or 1206 in a new board. |
| R37 (0805, 0 ohm) | current with J1 reversed in the machine | 15 A | 2 A | 750 % | **no** | supply-limited fault current against a jumper's rating (C1) | Finding C1. |
| A1 Pico 2 | 3V3 pin load | 45 mA | 300 mA | 15 % | yes | LEDs, two opto LEDs, three isolators, logic: estimate |  |
