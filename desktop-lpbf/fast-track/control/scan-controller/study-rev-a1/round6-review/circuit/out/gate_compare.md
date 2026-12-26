# Round 4's gate and round 6's under the same worst-case rules

Supply points where GATE_OUT **could** be high. "Every combination" treats the three supplies as independent; "U22 working" keeps only the +5V_L values a working 78L05 can hold for that +12V_L (in regulation, or 1.0 to 2.0 V below its input).

| Case | Round 4, every combination | Round 4, U22 working | Round 6, every combination | Round 6, U22 working |
|---|---|---|---|---|
| A. No request, every part good, not armed | 226738 of 545748 (+3V3 0.0-3.6 V, +12V_L 3.5-16.0 V, +5V_L 1.0-4.4 V) | 12045 of 75409 (+3V3 0.0-3.6 V, +12V_L 3.5-6.4 V, +5V_L 1.5-4.4 V) | 0 of 545748 | 0 of 75409 |
| A. No request, every part good, armed | 256498 of 545748 (+3V3 0.0-3.6 V, +12V_L 3.5-16.0 V, +5V_L 1.0-5.5 V) | 19701 of 75409 (+3V3 0.0-3.6 V, +12V_L 3.5-16.0 V, +5V_L 1.5-5.2 V) | 0 of 545748 | 0 of 75409 |
| B. No request, arm optocoupler's output stuck low | 256498 of 545748 (+3V3 0.0-3.6 V, +12V_L 3.5-16.0 V, +5V_L 1.0-5.5 V) | 19701 of 75409 (+3V3 0.0-3.6 V, +12V_L 3.5-16.0 V, +5V_L 1.5-5.2 V) | 0 of 545748 | 0 of 75409 |
| C. GATE_FINAL high with ARM low (logic-side fault), +3V3 at 3.3 V | 3106 of 7476 (+3V3 3.3-3.3 V, +12V_L 3.5-16.0 V, +5V_L 1.0-4.4 V) | 165 of 1033 (+3V3 3.3-3.3 V, +12V_L 3.5-6.4 V, +5V_L 1.5-4.4 V) | 3990 of 7476 (+3V3 3.3-3.3 V, +12V_L 4.7-16.0 V, +5V_L 0.0-4.4 V) | 88 of 1033 (+3V3 3.3-3.3 V, +12V_L 4.7-6.4 V, +5V_L 3.7-4.4 V) |

## Case C point by point

- Points where round 6 could pass the gate and round 4 could not: 1140 (+3V3 3.3-3.3 V, +12V_L 4.7-16.0 V, +5V_L 0.0-0.9 V). This is what round 6 gives up: with +5V_L under about 1 V, round 4's ARM_L cannot reach U27's threshold, so round 4 holds the gate off; round 6's NARM is then low, which U27 reads as armed.
- Points where round 4 could pass the gate and round 6 could not: 256 (+3V3 3.3-3.3 V, +12V_L 3.5-4.6 V, +5V_L 1.0-4.4 V).
- The exact +5V_L values, at +12V_L = 12.0 V: round 4 could pass it at 1.0 to 2.6, 3.7 to 4.4 V, round 6 at 0.0 to 2.6, 3.7 to 4.4 V. Both block it at 2.7 to 3.6, 4.5 to 5.5 V, where the arm optocoupler is inside one of the two supply ranges its data sheet covers.

In case C the gate is at +12V_L's level, so points with +12V_L under the laser input's threshold do not matter to the laser; the table counts them anyway.

