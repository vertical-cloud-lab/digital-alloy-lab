# Structural FEA summary (CalculiX, axisymmetric CAX6)

## B' pot (316L weldment: 3 in ferrule + tube + end cap), 210 mm cup

Pressure +0.12 MPa (1.5 x relief) inside, full vacuum outside, and the 816 g shot field (B_816_adapter) with the run pressure. Hung on the tri-clamp at its ferrule's back taper.

| Case | max von Mises (MPa) | where (r, z mm) | T there (C) | 316L yield there (MPa) | ratio | max displacement (mm) |
|---|---:|---|---:|---:|---:|---:|
| B_pressure | 9.47 |  | 25 | 172 | 0.055 | 0.0023 |
| B_vacuum | 8.94 |  | 25 | 172 | 0.052 | 0.002 |
| B_hot_10s | 14.1 | [37.9, -167.7] | 64.0 | 157.0 | 0.09 | 0.038 |
| B_hot_60s | 60.9 | [31.8, -204.0] | 53.0 | 161.0 | 0.38 | 0.254 |
| B_hot_300s | 53.8 | [31.8, -204.0] | 268.0 | 112.0 | 0.48 | 0.705 |
| B_hot_900s | 55.9 | [36.1, -200.3] | 309.0 | 107.0 | 0.52 | 0.613 |
| B_hot_1800s | 44.5 | [36.3, -199.8] | 241.0 | 116.0 | 0.39 | 0.434 |
| B_hot_3600s | 26.4 | [36.3, -199.8] | 150.0 | 133.0 | 0.2 | 0.24 |

## Glass tube (option C), thermal stress from the hot pile

| Case | Glass | worst max principal (MPa) | at t (s) | long-term design tensile (MPa) | short-term fracture (MPa) |
|---|---|---:|---:|---:|---:|
| C_400 | QUARTZ | 0.77 | 60 | 7.0 | 50.0 |
| C_400_boro | BORO | 5.56 | 60 | 6.0 | 40.0 |
| C_816 | QUARTZ | 1.53 | 60 | 7.0 | 50.0 |
| S_seat_120 | BORO | 0.65 | 10 | 6.0 | 40.0 |
| S_glass_300 | BORO | 55.47 | 10 | 6.0 | 40.0 |

## The B' adapter, shot fused in the bore just under the KF joint

Elastic thermal stress at the worst of the saved times (10, 60, 300, 900, 1800, 3600 s), held on one ring at the KF flange's back taper. Face dish: how far the KF face's O-ring land tilts while hot.

| Case | design | worst at t (s) | max von Mises (MPa) | where (r, z mm) | T there (C) | yield there (MPa) | ratio | part's max T (C) | face dish (um) |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|
| B_hangup_25_adapter | B' | 10 | 240.3 | [25.1, -6.1] | 212 | 119 | 2.01 | 214 | 26.1 |
| B_hangup_100_adapter | B' | 10 | 481.6 | [25.1, -13.1] | 429 | 97 | 4.95 | 432 | 46.2 |
