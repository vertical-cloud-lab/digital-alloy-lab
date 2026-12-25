| Function | Lines that name it (candidates) |
|---|---|
| Gate stays off with no request | CHECKLIST 17,41,44,53,57; ROUNDS 117,120,121,125,135 |
| Frames stop: gate off (frame watchdog, U10) | CHECKLIST 54 |
| Firmware heartbeat stops: gate off (U12) | CHECKLIST 10,20,41,45,55 |
| O2 or valve permit drops: gate off, latched (P1) | CHECKLIST 37,39,47,48 |
| Host beat stops: gate off, latched (P2) | CHECKLIST 11,19,37,39,50 |
| Latch needs RESET to come back | CHECKLIST 48,51,57 |
| Maximum gate time (T_max, U52) | CHECKLIST 17,19,21,34,52,58; ROUNDS 151 |
| T_max under a train of gate pulses | ROUNDS 151 |
| Pico in reset or BOOTSEL: gate off | CHECKLIST 11,37,59 |
| Gate off while the laser side powers up or loses +5V_L | ROUNDS 114,115,117,118,119,121,125 |
| PERMIT stays clear through power-up with the permits already true | CHECKLIST 37,45 |
| The arm path into U27's IN+ alone (Q2, U21, R33) | CHECKLIST 62; ROUNDS 117,124,134,135,136,146 |
| 0-10 V output: zero and clamped when disarmed (Q1) | **none** |
| 0-10 V output: full scale and gain | **none** |
| LASER_PG: the firmware knows the laser side is unpowered | **none** |
| Head link: drivers at J2, STATUS back, fail-safe when unplugged | CHECKLIST 20; ROUNDS 143,144,146; BENCH 15,18 |
| 24 V entry: reverse polarity (D1) | **none** |
| 24 V entry: fuse F1 and surge diode D2 | **none** |
| 24 V entry: buck turn-on and turn-off thresholds | ROUNDS 109,121 |
| Rail voltages (+5V, +3V3, +3V3_H, +12V_L, +5V_L) | CHECKLIST 28; ROUNDS 114,118,119,120,121,122; BENCH 37 |
| Isolation between the four grounds | ROUNDS 136; BENCH 11,16,23 |
| Status inputs: threshold and off-state | CHECKLIST 47; ROUNDS 117,134,135,136,146; BENCH 21 |
| IN4 limited to 5 V | CHECKLIST 11 |
| Temperatures in the closed box (PS2, U22, U20) | ROUNDS 136; BENCH 13,30 |
