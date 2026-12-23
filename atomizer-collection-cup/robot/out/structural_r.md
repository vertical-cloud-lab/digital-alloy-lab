# Twist-collar cup: structural FEA of the pot

Written by `robot/structural_r.py` with `analysis/structural.py` (CalculiX, axisymmetric CAX6): the spigot ring, 3 in tube and end cap as one 316L body, with the R_816 temperature field (816 g of shot) from `robot/thermal_r.py`. Under pressure and when hot it hangs on the collar's lip under its shoulder; under vacuum it bears on the socket floor. B′'s pot, from `analysis/out/structural_summary.md`, is in the last column.

| Case | max von Mises (MPa) | where (r, z mm) | T there (°C) | 316L yield there (MPa) | ratio | max displacement (mm) | B′'s pot: max von Mises (MPa), and ratio when hot |
|---|---:|---|---:|---:|---:|---:|---|
| R_pressure | 4.4 | [36.5, -199.3] | 25 | 170 | 0.03 | 0.0014 | 9.47 |
| R_vacuum | 5.4 | [37.7, -43.4] | 25 | 170 | 0.03 | 0.0012 | 8.94 |
| R_hot_10s | 14.4 | [36.6, -166.5] | 67 | 156 | 0.09 | 0.0379 | 14.1, 0.09 |
| R_hot_60s | 60.9 | [31.8, -204.0] | 53 | 161 | 0.38 | 0.2507 | 60.9, 0.38 |
| R_hot_300s | 74.3 | [37.9, -92.3] | 154 | 132 | 0.56 | 0.6233 | 53.8, 0.48 |
| R_hot_900s | 57.6 | [36.3, -199.8] | 306 | 107 | 0.54 | 0.5213 | 55.9, 0.52 |
| R_hot_1800s | 45.1 | [36.3, -199.8] | 237 | 116 | 0.39 | 0.3773 | 44.5, 0.39 |
| R_hot_3600s | 26.0 | [36.3, -199.8] | 146 | 134 | 0.19 | 0.2138 | 26.4, 0.2 |

The worst hot case is R_hot_300s: `out/img/structural_R_hot_300s.png`. Elastic stresses against the minimum yield of 316L at the temperature where the peak sits (ASME II-D style values, as B′'s).
