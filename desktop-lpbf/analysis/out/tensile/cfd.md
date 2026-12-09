# Cross-flow over the tensile-bar plates (coarse mesh, screened layout with the upper slot)

Written by `analysis/tensile/cfd_post.py` from the cases of `analysis/tensile/cfd_cases.py` (issue #338). Horizontal gas speed (m/s) sampled 1, 3 and 10 mm above the powder; bed shear on the floor (Pa).

## base: 200 + 40 L/min, chamber 190 mm deep, inlet slot 120 mm, 178251 cells, 800 iterations

| Region | 1 mm mean | 3 mm mean (min–max), CoV | share ≥ 2.5 m/s at 3 mm | 10 mm mean (min–max) | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (today's L75) | 2.18 | 2.94 (2.60–3.31), 6 % | 100 % | 2.34 (2.13–2.54) | 0.080 / 0.090 |
| rectangle 112 x 34 along x | 2.19 | 2.87 (2.08–3.22), 7 % | 97 % | 2.21 (0.81–2.54) | 0.080 / 0.094 |
| 2 bar blanks 104 x 13 on it | 2.19 | 2.89 (2.61–3.21), 6 % | 100 % | 2.28 (1.63–2.54) | 0.080 / 0.094 |

```
{
 "along_flow_x0_rect": {
  "upstream": 3.2202731951050305,
  "centre": 3.1361857433812688,
  "downstream": 3.0404124859131634
 },
 "along_flow_x50_rect": {
  "upstream": 2.9465113738465005,
  "centre": 2.830201764672515,
  "downstream": 2.693500178906082
 },
 "along_flow_x0_d75": {
  "upstream": 3.3093816662701214,
  "centre": 3.1361857433812688,
  "downstream": 2.9263362637258497
 },
 "upstream_strip": {
  "mean": 0.08288802206516266,
  "max": 0.09588922560214996
 },
 "upstream_strip_rect": {
  "mean": 0.08527693897485733,
  "max": 0.09872254729270935
 },
 "return_flow_over_plate_z30_120": 0.1836996336996337,
 "under_slide_z121": {
  "mean_speed": 0.32014541701487714,
  "max_speed": 0.44900744954599886,
  "mean_uz": 0.009869936106558064,
  "mean_uy": -0.3164996745278304
 },
 "pressure_drop_Pa": 586.663179588399
}
```

## wide140: 233 + 47 L/min, chamber 190 mm deep, inlet slot 140 mm, 178126 cells, 800 iterations

| Region | 1 mm mean | 3 mm mean (min–max), CoV | share ≥ 2.5 m/s at 3 mm | 10 mm mean (min–max) | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (today's L75) | 2.28 | 3.00 (2.64–3.45), 7 % | 100 % | 2.33 (2.06–2.54) | 0.085 / 0.098 |
| rectangle 112 x 34 along x | 2.17 | 2.87 (2.49–3.34), 8 % | 100 % | 2.30 (2.02–2.54) | 0.080 / 0.096 |
| 2 bar blanks 104 x 13 on it | 2.17 | 2.89 (2.51–3.32), 8 % | 100 % | 2.30 (2.06–2.54) | 0.080 / 0.096 |

```
{
 "along_flow_x0_rect": {
  "upstream": 3.337330123790281,
  "centre": 3.2261034834905566,
  "downstream": 3.1254313205565345
 },
 "along_flow_x50_rect": {
  "upstream": 2.7172966781367958,
  "centre": 2.625085472955668,
  "downstream": 2.5357206688204026
 },
 "along_flow_x0_d75": {
  "upstream": 3.444430057294666,
  "centre": 3.2261034834905566,
  "downstream": 3.0447943809925584
 },
 "upstream_strip": {
  "mean": 0.08577634394168854,
  "max": 0.09745153784751892
 },
 "upstream_strip_rect": {
  "mean": 0.08558002859354019,
  "max": 0.09814594686031342
 },
 "return_flow_over_plate_z30_120": 0.266679748822606,
 "under_slide_z121": {
  "mean_speed": 0.5005544442431884,
  "max_speed": 0.6980320113410419,
  "mean_uz": 0.02548152946904256,
  "mean_uy": -0.497648898645027
 },
 "pressure_drop_Pa": 641.291530532268
}
```

## r120: 267 + 53 L/min, chamber 234 mm deep, inlet slot 160 mm, 205931 cells, 800 iterations

| Region | 1 mm mean | 3 mm mean (min–max), CoV | share ≥ 2.5 m/s at 3 mm | 10 mm mean (min–max) | bed shear mean / max |
|---|---|---|---|---|---|
| Ø75 (today's L75) | 2.23 | 2.91 (2.51–3.41), 8 % | 100 % | 2.37 (2.07–2.62) | 0.084 / 0.102 |
| Ø110 plate | 2.09 | 2.77 (2.24–3.49), 11 % | 76 % | 2.27 (1.99–2.62) | 0.078 / 0.103 |
| Ø120 plate | 2.06 | 2.73 (2.15–3.51), 12 % | 69 % | 2.26 (1.92–2.62) | 0.077 / 0.103 |
| 3 bar blanks 104 x 14 on Ø120 | 2.11 | 2.78 (2.21–3.33), 10 % | 81 % | 2.30 (2.00–2.62) | 0.078 / 0.100 |

```
{
 "along_flow_x0_d120": {
  "upstream": 3.5032617579096104,
  "centre": 3.190297587588151,
  "downstream": 2.8123384479287536
 },
 "along_flow_x50_bars": {
  "upstream": 2.5470927243774253,
  "centre": 2.4053065009453025,
  "downstream": 2.2373224613087013
 },
 "upstream_strip": {
  "mean": 0.08843524008989334,
  "max": 0.10207231342792511
 },
 "return_flow_over_plate_z30_120": 0.22955246913580246,
 "under_slide_z121": {
  "mean_speed": 0.5204705636975695,
  "max_speed": 0.7864185342158391,
  "mean_uz": 0.022603593292676957,
  "mean_uy": -0.518539161098543
 },
 "pressure_drop_Pa": 704.16631817937
}
```

