# Thermal lensing at 500 W (`analysis/optics/thermal_lens.py`)

Fused silica: k 1.38 W/m·K, dn/dT 9.60e-06 /K, χ = dn/dT + (n−1)(1+ν)α = 9.871e-06 /K. N-BK7-type glass χ = 6.74e-06 /K, k 1.114. Static beam (worst case: a small coupon near the field centre). Focus moves toward the lens by Δz = h²D/(1 + hD).

| Collimator D | Element | Absorption | P_abs (W) | Beam w (mm) | ΔT centre, rim fixed / insulated rim (K) | D_eff (1/m) | Central-curvature D0 (1/m) | Focus shift (mm) | × z_R |
|---|---|---|---|---|---|---|---|---|---|
| 5.0 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | clean, uncoated (bulk 20 ppm/cm + 2 x 5 ppm surfaces) | 0.007 | 1.98 | 1 / 1 | 0.00198 | 0.00405 | **0.032** | 0.021 |
| 5.0 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | clean, AR both faces (2 x 30 ppm + bulk) | 0.032 | 1.98 | 4.7 / 4.7 | 0.00905 | 0.0185 | **0.15** | 0.095 |
| 5.0 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | light film 0.05 % | 0.25 | 1.98 | 37 / 37 | 0.0706 | 0.145 | **1.1** | 0.74 |
| 5.0 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | fogged 0.5 % | 2.5 | 1.98 | 3.7e+02 / 3.7e+02 | 0.706 | 1.45 | **10** | 6.8 |
| 5.0 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | sooted 2 % | 10 | 1.98 | 1.5e+03 / 1.5e+03 | 2.82 | 5.78 | **34** | 22 |
| 5.0 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | clean, uncoated (bulk 20 ppm/cm + 2 x 5 ppm surfaces) | 0.013 | 2.30 | 0.57 / 0.6 | 0.00278 | 0.00558 | **0.06** | 0.039 |
| 5.0 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | clean, AR both faces (2 x 30 ppm + bulk) | 0.038 | 2.30 | 1.7 / 1.7 | 0.00812 | 0.0163 | **0.18** | 0.11 |
| 5.0 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | light film 0.05 % | 0.25 | 2.30 | 11 / 11 | 0.0531 | 0.107 | **1.1** | 0.75 |
| 5.0 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | fogged 0.5 % | 2.5 | 2.30 | 1.1e+02 / 1.1e+02 | 0.531 | 1.07 | **11** | 7 |
| 5.0 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | sooted 2 % | 10 | 2.30 | 4.3e+02 / 4.6e+02 | 2.12 | 4.29 | **35** | 23 |
| 3.2 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | clean, uncoated (bulk 20 ppm/cm + 2 x 5 ppm surfaces) | 0.007 | 1.27 | 1.2 / 1.2 | 0.00498 | 0.00988 | **0.08** | 0.021 |
| 3.2 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | clean, AR both faces (2 x 30 ppm + bulk) | 0.032 | 1.27 | 5.5 / 5.6 | 0.0228 | 0.0452 | **0.37** | 0.098 |
| 3.2 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | light film 0.05 % | 0.25 | 1.27 | 43 / 43 | 0.178 | 0.353 | **2.8** | 0.75 |
| 3.2 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | fogged 0.5 % | 2.5 | 1.27 | 4.3e+02 / 4.3e+02 | 1.78 | 3.53 | **23** | 6.2 |
| 3.2 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | sooted 2 % | 10 | 1.27 | 1.7e+03 / 1.7e+03 | 7.11 | 14.1 | **60** | 16 |
| 3.2 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | clean, uncoated (bulk 20 ppm/cm + 2 x 5 ppm surfaces) | 0.013 | 1.47 | 0.65 / 0.68 | 0.00691 | 0.0136 | **0.15** | 0.04 |
| 3.2 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | clean, AR both faces (2 x 30 ppm + bulk) | 0.038 | 1.47 | 1.9 / 2 | 0.0202 | 0.0398 | **0.44** | 0.12 |
| 3.2 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | light film 0.05 % | 0.25 | 1.47 | 13 / 13 | 0.132 | 0.262 | **2.8** | 0.75 |
| 3.2 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | fogged 0.5 % | 2.5 | 1.47 | 1.3e+02 / 1.3e+02 | 1.32 | 2.62 | **24** | 6.4 |
| 3.2 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | sooted 2 % | 10 | 1.47 | 5e+02 / 5.2e+02 | 5.29 | 10.5 | **65** | 17 |
| 2.5 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | clean, uncoated (bulk 20 ppm/cm + 2 x 5 ppm surfaces) | 0.007 | 0.99 | 1.3 / 1.3 | 0.00834 | 0.0162 | **0.13** | 0.022 |
| 2.5 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | clean, AR both faces (2 x 30 ppm + bulk) | 0.032 | 0.99 | 6 / 6 | 0.0381 | 0.074 | **0.61** | 0.1 |
| 2.5 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | light film 0.05 % | 0.25 | 0.99 | 47 / 47 | 0.297 | 0.578 | **4.6** | 0.75 |
| 2.5 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | fogged 0.5 % | 2.5 | 0.99 | 4.7e+02 / 4.7e+02 | 2.97 | 5.78 | **35** | 5.7 |
| 2.5 mm | cover slide (Ø100 x 2, Edmund #29-621, rim on the drawer's Ø88 seat) | sooted 2 % | 10 | 0.99 | 1.9e+03 / 1.9e+03 | 11.9 | 23.1 | **76** | 12 |
| 2.5 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | clean, uncoated (bulk 20 ppm/cm + 2 x 5 ppm surfaces) | 0.013 | 1.15 | 0.7 / 0.73 | 0.0115 | 0.0223 | **0.25** | 0.041 |
| 2.5 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | clean, AR both faces (2 x 30 ppm + bulk) | 0.038 | 1.15 | 2.1 / 2.1 | 0.0336 | 0.0653 | **0.73** | 0.12 |
| 2.5 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | light film 0.05 % | 0.25 | 1.15 | 13 / 14 | 0.22 | 0.429 | **4.6** | 0.75 |
| 2.5 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | fogged 0.5 % | 2.5 | 1.15 | 1.3e+02 / 1.4e+02 | 2.2 | 4.29 | **36** | 5.9 |
| 2.5 mm | window (Ø100 x 8, Edmund #29-631, O-ring seat Ø92.2) | sooted 2 % | 10 | 1.15 | 5.4e+02 / 5.6e+02 | 8.8 | 17.2 | **83** | 14 |

f-theta lens heated by its own absorption (all elements lumped, beam at its collimated size, at H' 160 mm above focus):

| Collimator D | Material | Total absorption | P_abs (W) | D_eff (1/m) | Focus shift (mm) | × z_R |
|---|---|---|---|---|---|---|
| 5.0 mm | fused silica | 0.02 % | 0.1 | 0.0182 | **0.46** | 0.3 |
| 5.0 mm | fused silica | 0.05 % | 0.25 | 0.0455 | **1.2** | 0.75 |
| 5.0 mm | fused silica | 0.10 % | 0.5 | 0.0909 | **2.3** | 1.5 |
| 5.0 mm | fused silica | 0.30 % | 1.5 | 0.273 | **6.7** | 4.4 |
| 5.0 mm | N-BK7-type glass | 0.02 % | 0.1 | 0.0154 | **0.39** | 0.26 |
| 5.0 mm | N-BK7-type glass | 0.05 % | 0.25 | 0.0384 | **0.98** | 0.64 |
| 5.0 mm | N-BK7-type glass | 0.10 % | 0.5 | 0.0768 | **1.9** | 1.3 |
| 5.0 mm | N-BK7-type glass | 0.30 % | 1.5 | 0.23 | **5.7** | 3.7 |
| 3.2 mm | fused silica | 0.02 % | 0.1 | 0.0448 | **1.1** | 0.3 |
| 3.2 mm | fused silica | 0.05 % | 0.25 | 0.112 | **2.8** | 0.75 |
| 3.2 mm | fused silica | 0.10 % | 0.5 | 0.224 | **5.5** | 1.5 |
| 3.2 mm | fused silica | 0.30 % | 1.5 | 0.672 | **16** | 4.1 |
| 3.2 mm | N-BK7-type glass | 0.02 % | 0.1 | 0.0379 | **0.96** | 0.26 |
| 3.2 mm | N-BK7-type glass | 0.05 % | 0.25 | 0.0947 | **2.4** | 0.64 |
| 3.2 mm | N-BK7-type glass | 0.10 % | 0.5 | 0.189 | **4.7** | 1.3 |
| 3.2 mm | N-BK7-type glass | 0.30 % | 1.5 | 0.568 | **13** | 3.6 |
| 2.5 mm | fused silica | 0.02 % | 0.1 | 0.074 | **1.9** | 0.31 |
| 2.5 mm | fused silica | 0.05 % | 0.25 | 0.185 | **4.6** | 0.75 |
| 2.5 mm | fused silica | 0.10 % | 0.5 | 0.37 | **8.9** | 1.5 |
| 2.5 mm | fused silica | 0.30 % | 1.5 | 1.11 | **24** | 3.9 |
| 2.5 mm | N-BK7-type glass | 0.02 % | 0.1 | 0.0626 | **1.6** | 0.26 |
| 2.5 mm | N-BK7-type glass | 0.05 % | 0.25 | 0.157 | **3.9** | 0.64 |
| 2.5 mm | N-BK7-type glass | 0.10 % | 0.5 | 0.313 | **7.6** | 1.2 |
| 2.5 mm | N-BK7-type glass | 0.30 % | 1.5 | 0.939 | **21** | 3.4 |

Sapphire cover slide (c-plane, 2 mm, χ = 1.82e-05 /K, k 27.0), same geometry:

| Collimator D | Absorption | ΔT centre (K) | D_eff (1/m) | Focus shift (mm) | × z_R |
|---|---|---|---|---|---|
| 5.0 mm | 0.05 % | 2.6 | 0.00685 | **0.11** | 0.072 |
| 5.0 mm | 0.50 % | 26 | 0.0685 | **1.1** | 0.71 |
| 5.0 mm | 2.00 % | 1.1e+02 | 0.274 | **4.3** | 2.8 |
| 3.2 mm | 0.05 % | 3 | 0.017 | **0.27** | 0.073 |
| 3.2 mm | 0.50 % | 30 | 0.17 | **2.7** | 0.72 |
| 3.2 mm | 2.00 % | 1.2e+02 | 0.68 | **10** | 2.7 |
| 2.5 mm | 0.05 % | 3.2 | 0.0283 | **0.45** | 0.074 |
| 2.5 mm | 0.50 % | 32 | 0.283 | **4.4** | 0.72 |
| 2.5 mm | 2.00 % | 1.3e+02 | 1.13 | **16** | 2.6 |

Check against mech.md E (500 W, 0.5 %): its formula gives 43.8 mm. mech.md: w = 1.27 mm, D = P dn/dT/(2 pi k w^2), dz = f^2 D: 43.8 mm. Here: the slide is at z 127 (not 145), the central-curvature power is 2x, and dz = h^2 D/(1 + h D) for an element h above focus.

Time constants: local (w = 2 mm) 1.2 s; whole slide (rim r 44 mm) 395 s.
