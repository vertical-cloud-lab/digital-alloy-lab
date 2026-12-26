# Twist-collar joint: thermal FEA

Written by `robot/thermal_r.py` with `analysis/thermal.py` (CalculiX, axisymmetric, the shot landing at 1050 °C at t = 0, an hour simulated). B′'s numbers are the folder's own runs of the same cases (`analysis/out/thermal/`). Peak temperatures, °C.

| Case | KF O-ring | Radial O-ring [at s] | B′ KF O-ring | B′ tri-clamp gasket | Collar, outside | Collar, ledge face | Tube at the pads | Pads at 1 h | TC bottom (B′) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R_816 | 61 | 96 [1290] | 63 | 129 | 90 | 91 | 268 | 92 | 316 (317) |
| R_816_k2 | 62 | 99 [1260] | 65 | 133 | 93 | 94 | 259 | 92 | 294 (295) |
| R_816_k20 | 60 | 94 [1500] | 61 | 119 | 88 | 89 | 244 | 94 | 341 (342) |
| R_400 | 40 | 55 [1800] | 40 | 65 | 52 | 53 | 115 | 60 | 235 (235) |
| R_816_puck12 | 58 | 91 [1500] | 59 | 117 | 86 | 86 | 234 | 88 | 399 (399) |
| R_816_powder400 | 34 | 42 [2010] | 34 | 48 | 41 | 41 | 68 | 47 | 85 (86) |
| R_hangup_25 | 167 | 42 [300] | 167 | 60 | 31 | 31 | 28 | 26 | 26 (26) |
| R_hangup_100 | 346 | 90 [278] | 345 | 163 | 50 | 50 | 39 | 30 | 28 (28) |

FKM's limits: 200 °C continuous, 230 °C short. The fields are in each case's `field.png`.
