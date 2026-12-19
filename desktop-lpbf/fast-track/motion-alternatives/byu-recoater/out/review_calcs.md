# Arithmetic behind argon-review.md (review_calcs.py)

Inputs are labeled in the script. Sources:

- `al6061`: 6061-T6: E 68.9 GPa, CTE 23.2 um/m/K (20-100 C), k 167 W/m/K (AZoM, https://www.azom.com/article.aspx?ArticleID=6636, read 2026-12-18)
- `thk`: THK RSR-M1 catalog (508-2E): rail and block 'average coefficient of linear expansion: 11.8 x 10^-6/C', endplates SUS304, end seals 'high temperature rubber', 150 C max (https://cdn.shopify.com/s/files/1/1148/4670/files/RSR-M1_-_High_Temperature_Type_-_Catalog.pdf, read 2026-12-18)
- `ss430`: AISI 430: mean CTE 10.4 um/m/K (0-100 C), E 200 GPa (AZoM, https://www.azom.com/article.aspx?ArticleID=996, read 2026-12-18)
- `ss416`: AISI 416: mean CTE 9.9 um/m/K (0-100 C), k 24.9 W/m/K, E 200 GPa (AK Steel 416 product data bulletin; the values every 416 sheet repeats, not re-read in this run)
- `argon`: Argon at 0.101325 MPa, 300-360 K: density, cp, viscosity, conductivity (NIST Chemistry WebBook, https://webbook.nist.gov/chemistry/fluid/, read 2026-12-18)
- `air`: Dry air at 1 atm, 300 and 350 K (Incropera and DeWitt, Fundamentals of Heat and Mass Transfer, Table A.4)
- `motor`: StepperOnline 1-CL42T-S05-V41: NEMA 17, 52 N cm holding torque (budget-35k/adds.csv A09, read 2026-12-17)

## 1. Thermal bow of a size-12 rail pair on its plate (model, rails bonded: an upper bound)

Sagitta over the 300 mm rail and over the T3 plate's 112 mm, in µm, for a uniform temperature change. 'y' is sideways (harmless to the blade), 'z' is up and down (the blade's height).

| case | what | dT (K) | bow in y, 300 / 112 mm | bow in z, 300 / 112 mm |
|---|---|---:|---:|---:|
| V1 | concept: 6061 plate on edge, rails on its back face, symmetric about mid-height, plate alone | 16 | 143.4 / 19.98 | 0.0 / 0.00 |
| V1 | concept: 6061 plate on edge, rails on its back face, symmetric about mid-height, plate alone | 2 | 17.9 / 2.50 | 0.0 / 0.00 |
| V1 | concept: 6061 plate on edge, rails on its back face, symmetric about mid-height, plate alone | 1 | 9.0 / 1.25 | 0.0 / 0.00 |
| V2 | as V1, rails 3 mm below symmetric | 16 | 143.0 / 19.94 | 1.5 / 0.21 |
| V2 | as V1, rails 3 mm below symmetric | 2 | 17.9 / 2.49 | 0.2 / 0.03 |
| V2 | as V1, rails 3 mm below symmetric | 1 | 8.9 / 1.25 | 0.1 / 0.01 |
| V3 | as V1, plate bolted along its bottom edge to the 6061 deck (shear-tight) | 16 | 1.4 / 0.20 | 16.3 / 2.28 |
| V3 | as V1, plate bolted along its bottom edge to the 6061 deck (shear-tight) | 2 | 0.2 / 0.02 | 2.0 / 0.28 |
| V3 | as V1, plate bolted along its bottom edge to the 6061 deck (shear-tight) | 1 | 0.1 / 0.01 | 1.0 / 0.14 |
| V4 | as V1, a 25.4 mm thick 6061 plate | 16 | 70.4 / 9.81 | 0.0 / 0.00 |
| V4 | as V1, a 25.4 mm thick 6061 plate | 2 | 8.8 / 1.23 | 0.0 / 0.00 |
| V4 | as V1, a 25.4 mm thick 6061 plate | 1 | 4.4 / 0.61 | 0.0 / 0.00 |
| H1 | plate lying flat, both rails on its top face, plate alone | 16 | 0.0 / 0.00 | 143.4 / 19.98 |
| H1 | plate lying flat, both rails on its top face, plate alone | 2 | 0.0 / 0.00 | 17.9 / 2.50 |
| H1 | plate lying flat, both rails on its top face, plate alone | 1 | 0.0 / 0.00 | 9.0 / 1.25 |
| H2 | as H1, plate bolted flat to the deck (shear-tight) | 16 | 0.2 / 0.02 | 66.3 / 9.24 |
| H2 | as H1, plate bolted flat to the deck (shear-tight) | 2 | 0.0 / 0.00 | 8.3 / 1.15 |
| H2 | as H1, plate bolted flat to the deck (shear-tight) | 1 | 0.0 / 0.00 | 4.1 / 0.58 |
| S1 | 430 stainless plate on edge (CTE 10.4) with the rails (11.8), plate alone | 16 | 14.4 / 2.01 | 0.0 / 0.00 |
| S1 | 430 stainless plate on edge (CTE 10.4) with the rails (11.8), plate alone | 2 | 1.8 / 0.25 | 0.0 / 0.00 |
| S1 | 430 stainless plate on edge (CTE 10.4) with the rails (11.8), plate alone | 1 | 0.9 / 0.13 | 0.0 / 0.00 |
| S2 | as S1, but bolted along its bottom edge to the 6061 deck (shear-tight) | 16 | 4.1 / 0.57 | 38.0 / 5.30 |
| S2 | as S1, but bolted along its bottom edge to the 6061 deck (shear-tight) | 2 | 0.5 / 0.07 | 4.8 / 0.66 |
| S2 | as S1, but bolted along its bottom edge to the 6061 deck (shear-tight) | 1 | 0.3 / 0.04 | 2.4 / 0.33 |
| F1 | final CAD as first drawn: 416 plate 10 x 60.85 on edge, its foot screwed at five points to the 6061 base plate MK-40 (shear-tight) | 16 | 29.8 / 4.15 | 15.3 / 2.13 |
| F1 | final CAD as first drawn: 416 plate 10 x 60.85 on edge, its foot screwed at five points to the 6061 base plate MK-40 (shear-tight) | 2 | 3.7 / 0.52 | 1.9 / 0.27 |
| F1 | final CAD as first drawn: 416 plate 10 x 60.85 on edge, its foot screwed at five points to the 6061 base plate MK-40 (shear-tight) | 1 | 1.9 / 0.26 | 1.0 / 0.13 |
| F1d | as F1, with MK-40 screwed to the 6061 deck MK-01 along its length (shear-tight, an upper bound) | 16 | 0.3 / 0.05 | 42.4 / 5.91 |
| F1d | as F1, with MK-40 screwed to the 6061 deck MK-01 along its length (shear-tight, an upper bound) | 2 | 0.0 / 0.01 | 5.3 / 0.74 |
| F1d | as F1, with MK-40 screwed to the 6061 deck MK-01 along its length (shear-tight, an upper bound) | 1 | 0.0 / 0.00 | 2.7 / 0.37 |
| F2 | final CAD with the fix: as F1, but MK-40's holes are x-slots except the left one, so the plate slides (plate alone) | 16 | 25.1 / 3.49 | 0.1 / 0.01 |
| F2 | final CAD with the fix: as F1, but MK-40's holes are x-slots except the left one, so the plate slides (plate alone) | 2 | 3.1 / 0.44 | 0.0 / 0.00 |
| F2 | final CAD with the fix: as F1, but MK-40's holes are x-slots except the left one, so the plate slides (plate alone) | 1 | 1.6 / 0.22 | 0.0 / 0.00 |

Gradients (model, a single 6061 plate, no rails needed):

- 1 K from the bottom to the top of the 60 mm tall plate on edge bows it in z by 4.3 µm over 300 mm, 0.61 µm over 112 mm.
- 0.1 K through the 12.7 mm plate lying flat bows it in z by 2.1 µm over 300 mm, 0.29 µm over 112 mm.
- Force the rail screws must carry to keep V1's rails bonded through a 16 K warm-up: 1121 N in the two rails (model, bilayer). A 1 K change needs 70 N.

## 2. A NEMA 17 inside the box: case temperature in argon and in air (model)

| box gas | box at | P (W) | h conv (W/m²K) | h rad (W/m²K) | case, free | case, flange on 1.5 W/K |
|---|---:|---:|---:|---:|---:|---:|
| argon | 39 °C | 2 | 4.5 | 6.4 | 58 °C (+19 K) | 40 °C (+1.3 K) |
| argon | 39 °C | 5 | 5.4 | 7.1 | 80 °C (+41 K) | 42 °C (+3.1 K) |
| argon | 39 °C | 8 | 5.8 | 7.8 | 99 °C (+60 K) | 44 °C (+5.0 K) |
| argon | 71 °C | 2 | 4.2 | 8.4 | 87 °C (+16 K) | 72 °C (+1.2 K) |
| argon | 71 °C | 5 | 5.1 | 9.2 | 107 °C (+36 K) | 74 °C (+3.1 K) |
| argon | 71 °C | 8 | 5.5 | 9.9 | 124 °C (+53 K) | 76 °C (+5.0 K) |
| air | 39 °C | 2 | 6.2 | 6.3 | 55 °C (+16 K) | 40 °C (+1.3 K) |
| air | 39 °C | 5 | 7.4 | 6.9 | 74 °C (+35 K) | 42 °C (+3.1 K) |
| air | 39 °C | 8 | 8.1 | 7.5 | 91 °C (+52 K) | 44 °C (+5.0 K) |
| air | 71 °C | 2 | 5.9 | 8.4 | 85 °C (+14 K) | 72 °C (+1.2 K) |
| air | 71 °C | 5 | 7.0 | 9.0 | 103 °C (+32 K) | 74 °C (+3.1 K) |
| air | 71 °C | 8 | 7.7 | 9.6 | 118 °C (+47 K) | 76 °C (+4.9 K) |

Exposed case area 98 cm² (four sides and the back; estimate). Radiation is the same in both gases; argon's lower conductivity cuts the convection by about a quarter.

## 3. Two FKM lip seals on the 10 mm shaft (motor outside): torque and heat (estimate)

| lead | stroke | shaft speed (rev/s) | surface speed (m/s) | seal torque (N m) | seal heat while moving (W) | stroke torque at 1.9 N (N m) |
|---|---|---:|---:|---:|---:|---:|
| 4 mm | spread 40 mm/s | 10.0 | 0.31 | 0.03-0.10 | 1.9-6.3 | 0.0013 |
| 4 mm | return 104 mm/s | 26.0 | 0.82 | 0.03-0.10 | 4.9-16.3 | 0.0013 |
| 10 mm | spread 40 mm/s | 4.0 | 0.13 | 0.03-0.10 | 0.8-2.5 | 0.0034 |
| 10 mm | return 104 mm/s | 10.4 | 0.33 | 0.03-0.10 | 2.0-6.5 | 0.0034 |

The motor holds 0.52 N m (published). The seals take 6-19 % of it; the stroke itself well under 1 %.

The BYU stage returns at 40 mm/s too (requirements R6), so on it both strokes take the 40 mm/s rows; the 104 mm/s rows are ftctl's default return. The drag per seal is the range first taken for O-rings, kept until the bench measures the torque (a spring scale on a lever).

## 4. Small checks quoted in the review (model on estimates)

- Radiation from the T3 block's back face (200 °C) to the bare rail plate about 40 mm away: 0.26 W (ε 0.08 both faces, view factor 0.5); it warms the plate by 0.13 K at 2.0 W/K.
- A 20 µm AlSi10Mg grain settles in argon at 0.026 m/s (Stokes); the pocket's 1.5 L/min leaves 30 mm² of slot at 0.83 m/s.
- Final CAD: the 416 plate's face is 22.5 mm from the block (ε 0.2 plate, 0.08 block, view factor 0.65): 0.50 W, which warms the plate's middle by about 0.33 K. Held steady through a build, the top-to-foot gradient that leaves (at most that much) bows the 416 plate 0.60 µm in z over 300 mm, and it doesn't change from layer to layer.
- The ground strap, 10 mm² of 316 braid, 300 mm long: 22 mΩ.
