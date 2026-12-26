| Timer | Parts | Minimum | Nominal | Maximum | Against | How |
|---|---|---|---|---|---|---|
| Frame watchdog window | U10, R10, C14 | 26.9 us | 31.9 us | 37.4 us | frames every 10 us (PR 556): one missing frame is tolerated, two are not at the low end | K 1.06 (Nexperia Fig. 16, 1 nF), +-10 % assumed; R 1 %; C0G 5 % |
| Firmware heartbeat window | U12, R38, C52 | 3.64 ms | 4.99 ms | 6.19 ms | a rising edge every 2 ms (PR 556 tick): a tick late by more than (minimum - 2 ms) drops ARM | K 1.00, +5 % maximum in the data sheet, -7 % assumed; X7R |
| Host heartbeat window (P2) | U51, R60, C60 | 169 ms | 247 ms | 324 ms | a falling edge every 50 ms or less (>= 20 Hz): two beats may be lost | K 0.99 (1 uF), +-10 % assumed; 3 % for 0.25 uA pin leakage against 249 k |
| T_max, JP2 open | U52, R61, C61 | 69.9 ms | 99 ms | 126 ms | the firmware's per-bed gate limit must be below this board's measured value (PR 556 board_gate_max) | as above |
| T_max, JP2 fitted | U52, R61, C61 + C62 | 300 ms | 426 ms | 543 ms | as above | as above |
| Dwell fault filter | R62, C63, U53 | 0.4 us | 0.65 us | 0.954 us | longer than the 5 to 16 ns race at each gate edge; shorter than anything a person sees | RC time to U53's threshold (0.36 to 0.58 of the rail) |
| Power-on clear | R11, C15 | 0.45 ms | 0.65 ms | 0.98 ms | longer than the Pico regulator's 0.65 ms ramp (1 ms maximum, Richtek) for the clear to act | RC time to VT+ (1.20 to 1.90 V of 3.3 V) |
| Gate turn-on delay, GATE_REQ to J3 | U13, U57, U20, U27, R34 | 60 ns | 110 ns | 300 ns | the laser's guide value: 20 us response | logic 2 x 1 to 5 ns; opto 25 to 100 ns; driver 4 to 30 ns; 100 ohm x (1 nF TVS + cable) |
| Frames stop to gate off | U10, U11, U13, U57, U20, U27 | 26.9 us | 31.9 us | 37.7 us | bring-up step: 40 us or less | the frame window plus the gate path |
| 0-10 V step, 10 to 90 % | U24, R26, C43, U26, C44 | 2 us | 3 us | 5 us | the laser's guide value: 100 us | DAC slew 1.8 V/us; two 1 us and 0.66 us poles |
