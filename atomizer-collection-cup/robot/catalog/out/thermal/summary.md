# All-catalog cup: thermal FEA

Written by `robot/catalog/thermal_k.py` with `analysis/thermal.py` (CalculiX, axisymmetric, the charge landing at t = 0, an hour simulated). Shot: C63000 at 1050 °C. Powder: 400 °C. Peak temperatures, °C; times in s after the charge lands.

| Case | Pile (mm tall) | KF O-ring | Upper gasket (FKM) | Lower gasket: hottest point [at s] | its limit first passed at s | mid-face peak | mm in from its bore past: limit, 400 °C | TC bottom: peak, at 60 s, at 5 min, at 1 h | TC top | Cap center |
|---|---:|---:|---:|---:|---:|---:|---|---|---:|---:|
| K_Al_full | 86.0 | 33 | 125 | 187 PTFE [1] | – (260 °C) | 171 | 0.0, 0.0 of 8.76 | 202, 198, 192, 75 | 35 | 156 |
| K_Cu_full | 88.7 | 35 | 139 | 186 PTFE [1] | – (260 °C) | 184 | 0.0, 0.0 of 8.76 | 214, 210, 206, 94 | 37 | 169 |
| K_shot_25 | 1.3 | 26 | 33 | 686 PTFE [0] | 0 (260 °C) | 150 | 0.5, 0.5 of 8.76 | 79, 44, 78, 29 | 26 | 256 |
| K_shot_50 | 2.6 | 26 | 39 | 559 PTFE [0] | 0 (260 °C) | 190 | 0.7, 0.7 of 8.76 | 125, 94, 123, 31 | 26 | 346 |
| K_shot_100 | 5.3 | 27 | 49 | 592 PTFE [0] | 0 (260 °C) | 270 | 8.8, 0.7 of 8.76 | 191, 162, 182, 35 | 27 | 470 |
| K_shot_200 | 10.5 | 28 | 68 | 590 PTFE [0] | 0 (260 °C) | 387 | 8.8, 0.7 of 8.76 | 308, 304, 278, 45 | 29 | 579 |
| K_shot_50_fkm | 2.6 | 26 | 38 | 457 FKM [0] | 0 (200 °C) | 185 | 0.9, 0.0 of 8.26 | 125, 94, 122, 31 | 26 | 342 |
| K_shot_100_fkm | 5.3 | 27 | 48 | 502 FKM [0] | 0 (200 °C) | 265 | 8.3, 0.2 of 8.26 | 190, 161, 181, 35 | 27 | 466 |
| K_shot_100_puck12 | 16.6 | 27 | 48 | 564 PTFE [0] | 0 (260 °C) | 233 | 1.4, 0.7 of 8.76 | 445, 213, 165, 48 | 27 | 189 |
| K_shot_200_puck12 | 21.8 | 28 | 68 | 569 PTFE [0] | 0 (260 °C) | 295 | 8.8, 0.7 of 8.76 | 651, 334, 242, 63 | 29 | 265 |
| K_shot_200_puck25_liner | 12.6 | 28 | 66 | 160 PTFE [450] | – (260 °C) | 158 | 0.0, 0.0 of 8.76 | 124, 57, 109, 63 | 29 | 176 |
| K_Cu_full_shot100 | 5.3 | 42 | 260 | 188 PTFE [1] | – (260 °C) | 186 | 0.0, 0.0 of 8.76 | 213, 206, 211, 97 | 46 | 171 |
| K_Al_full_shot100 | 5.3 | 37 | 197 | 190 PTFE [0] | – (260 °C) | 178 | 0.0, 0.0 of 8.76 | 207, 198, 204, 75 | 40 | 160 |
| K_shot_100_k2 | 5.3 | 27 | 49 | 722 PTFE [0] | 0 (260 °C) | 269 | 8.8, 0.7 of 8.76 | 181, 155, 176, 35 | 27 | 438 |
| K_shot_100_liner | 6.3 | 27 | 51 | 267 PTFE [72] | 46 (260 °C) | 256 | 1.7, 0.0 of 8.76 | 129, 56, 128, 38 | 27 | 494 |
| K_shot_200_liner | 12.6 | 28 | 72 | 379 PTFE [90] | 20 (260 °C) | 366 | 8.8, 0.0 of 8.76 | 196, 86, 195, 50 | 29 | 585 |
| K_shot_100_puck12_liner | 6.3 | 27 | 48 | 143 PTFE [278] | – (260 °C) | 140 | 0.0, 0.0 of 8.76 | 99, 48, 91, 44 | 27 | 169 |
| K_shot_200_puck12_liner | 12.6 | 28 | 69 | 213 PTFE [300] | – (260 °C) | 209 | 0.0, 0.0 of 8.76 | 151, 75, 140, 60 | 29 | 244 |

Limits: FKM 200 °C continuous, 250 °C short; PTFE 260 / 300 °C. Mid-face: the gasket's mid-radius, where its bead seals. Fields: each case's `field.png`.
