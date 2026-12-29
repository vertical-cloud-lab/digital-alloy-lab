# The laser gate at every supply voltage (round 6)

Dividers from `design.py`: R12/R39 = 2.2k/10k, R31/R33 = 10k/4.7k. Grid: +3V3 0 to 3.6 V in 0.05 V steps, +12V_L 0 to 16 V in 0.1 V steps, +5V_L 0 V to the lower of 5.5 V and +12V_L in 0.1 V steps, armed and not armed.

## 1. No request (GATE_FINAL low, or its gate below 1.65 V and so unknown)

- Supply points checked: 1091496. Points where GATE_OUT could be high: **0** (nowhere).
- Highest GATE_IN while the logic is unknown or low: 1.32 V; U20 needs at least 1.6 V to turn on, and is locked out below 2.35 V of +3V3 in any case.
- Highest GATE_L with U20 locked out or unpowered (TI's 2.1 V bound): 0.68 V; U27 may read 1.0 V or more as high. Margin 0.32 V.

- The same sweep with U20's input judged against its falling threshold (0.8 V, a gate that was on a moment before): **0** of 1091496.

## 2. A real request, armed: where the gate is promised, and where it may or may not come

- With +5V_L in regulation (+12V_L at 7 V or more): promised for +3V3 2.85 to 3.60 V, +12V_L 7.90 to 16.00 V, +5V_L 5.00 to 5.00 V.
- Possible but not promised (a real request may be missing or chopped, never extra): +3V3 2.35 to 3.60 V, +12V_L 7.00 to 16.00 V, +5V_L 5.00 to 5.00 V.

## 3. GATE_FINAL high but not armed (cannot happen through U13; this is the second channel's own reach)

- With +5V_L at 4.5 V or more: 0 points where U27 could pass the gate (NARM is high, U27 blocks).
- With +5V_L below 4.5 V and +12V_L present: U27 could pass it (+3V3 2.35 to 3.60 V, +12V_L 4.70 to 16.00 V, +5V_L 0.00 to 4.40 V). U21's output is not specified between 3.6 and 4.5 V, and under about 2.4 V NARM is no longer a high for U27. So the arm line stops blocking U27 whenever +5V_L is missing or low while +12V_L is still up.

## 4. One part failed, no request: could the gate come on?

| Fault | Gate possible with no request | Where | Shows up in normal use? |
|---|---|---|---|
| R12 short | no | nowhere | no (the gate still works) |
| R39 open | no | nowhere | no (the gate still works) |
| R12 open | no | nowhere | yes (no gate at all) |
| R39 short | no | nowhere | yes (no gate at all) |
| R31 short | **yes** | +3V3 0.00 to 3.60 V, +12V_L 3.50 to 16.00 V, +5V_L 0.00 to 5.50 V | no (the gate still works) |
| R33 open | **yes** | +3V3 0.00 to 3.60 V, +12V_L 3.50 to 16.00 V, +5V_L 0.00 to 5.50 V | no (the gate still works) |
| R31 open | no | nowhere | yes (no gate at all) |
| R33 short | no | nowhere | yes (no gate at all) |
| R32 open | no | nowhere | no (armed, U21 still pulls NARM low; not armed, U27's own pull-up lifts it) |
| U21 output stuck low | no | nowhere | no (U27 always sees armed; only U20 holds the gate off) |

U20's pins 7 and 8 bridged (output to +12V_L) is not a row here. It is not a level question: U20's own output stage then loads PS2, and what +12V_L settles at depends on PS2's short-circuit current and on U20's pull-down above TI's one test point (2.1 V at 200 mA). Neither is in a data sheet. If +12V_L stays under 3.45 V, U27 is locked out and the gate is off; a meter from U20 pin 7 to TP40 finds the bridge before power.

Rows that say yes for R31 short and R33 open rest on TI's 2.1 V figure, which is measured with 200 mA pushed into the output. Nothing on this board pushes current into U20's output, so the real level is near 0 V; the divider is what makes that true on paper, and those two faults take the paper margin away without changing what a meter would read.

