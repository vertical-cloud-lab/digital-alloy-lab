# Cross-flow over the tensile-bar plates (fine mesh, screened layout with the upper slot)

Written by `analysis/tensile/cfd_post.py` from the cases of `analysis/tensile/cfd_cases.py` (issue #338). Horizontal gas speed (m/s) sampled 1, 3 and 10 mm above the powder; bed shear on the floor (Pa).

## base: 200 + 40 L/min, chamber 190 mm deep, inlet slot 120 mm, 442611 cells, 600 iterations

| Region | 1 mm mean | 3 mm mean (min–max), CoV | share ≥ 2.5 m/s at 3 mm | 10 mm mean (min–max) | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (today's L75) | 2.03 | 2.96 (2.61–3.30), 6 % | 100 % | 2.36 (2.20–2.56) | 0.079 / 0.101 |
| rectangle 112 x 34 along x | 2.02 | 2.88 (2.21–3.22), 7 % | 98 % | 2.24 (0.95–2.56) | 0.078 / 0.111 |
| 2 bar blanks 104 x 13 on it | 2.00 | 2.90 (2.53–3.21), 6 % | 100 % | 2.31 (1.67–2.56) | 0.076 / 0.108 |

```
{
 "along_flow_x0_rect": {
  "upstream": 3.2214272017933023,
  "center": 3.1402507186090407,
  "downstream": 3.0420937668472696
 },
 "along_flow_x50_rect": {
  "upstream": 3.0267922021180453,
  "center": 2.920047829722556,
  "downstream": 2.7852174725002263
 },
 "along_flow_x0_d75": {
  "upstream": 3.3008733653010593,
  "center": 3.1402507186090407,
  "downstream": 2.9359046828561715
 },
 "upstream_strip": {
  "mean": 0.09954269975423813,
  "max": 0.13125035166740417
 },
 "upstream_strip_rect": {
  "mean": 0.08894489705562592,
  "max": 0.1254466027021408
 },
 "return_flow_over_plate_z30_120": 0.14522058823529413,
 "under_slide_z121": {
  "mean_speed": 0.1553436281444219,
  "max_speed": 0.2941402789350237,
  "mean_uz": -0.0020702065366086002,
  "mean_uy": -0.15025016437192035
 },
 "pressure_drop_Pa": 607.8524033336083
}
```

