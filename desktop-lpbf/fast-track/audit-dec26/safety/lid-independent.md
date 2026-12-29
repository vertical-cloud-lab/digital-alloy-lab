> **Where this file comes from.** A helper agent wrote it on Dec 29, 2026 for the FT-1 safety audit (issue 664), as
> an independent check of the lid's burn-through times in F2: both of the audit's own lid models were written by
> the audit's main session. The helper was given the physical problem (a 304 sheet, the spot sizes, the powers, the
> absorptances) and told to write its own model, check it against exact solutions, and write its tables before
> opening the audit's scripts, tables or README; its section 6 is the comparison, added afterwards. Its scripts and
> raw outputs are in [`checks/lid_independent/`](checks/lid_independent/). I re-ran its `checks.py` there (the two
> exact solutions and the mesh and time-step refinement, 83 s) and three of its lid cases (`quick.py`, 7 s): both
> reproduce its numbers exactly, apart from the run times in the log. I did not re-derive the exact solutions'
> formulas, and I did not re-run its full case tables or its validation fits.
> "The audit" below is this folder's README and scripts. What it found against my tables is acted on in
> [`README.md`](README.md): the unstated emissivity of 0.5 in my first model, the late "front melts" column, and
> the lower bound with the melt removed. I checked its diagnosis of the emissivity against my own scripts
> (`EPS = 0.5` in `checks/burnthrough.py`; emissivity equal to the absorptance in `checks/lid_lobe.py`): it is right.

# Lid burn-through: independent check (stationary 1070 nm spot on the underside of a 304 sheet)

Written by a helper agent for the FT-1 safety audit (issue 664). My model, scripts and raw outputs are in `checks/lid_independent/`.
Order of work: the tables of sections 2, 4 and 5 (my lid numbers, checks and sensitivities) and section 1 were in this file before I opened the audit's burn-through tables, scripts or README. The validation runs of section 3 had been started by then and finished afterwards, with their script unchanged. The reading notes under the tables, section 6 and section 7 were written after that, from the same numbers.

## 1. The model in ten lines

1. Axisymmetric (r, z) finite-volume model of a disc of sheet, radius 200 mm (the 400 x 300 mm lid treated as large; outer edge insulated). Heated face z = 0, back face z = L.
2. The state is enthalpy per cell, so energy is conserved exactly; temperature and conductivity come from 1 K tables. Latent heat is spread linearly between solidus and liquidus.
3. Mesh: 12 cells through the thickness; radial cells of w/16 (0.165 mm for the 5.29 mm spot) out to 3 w, then growing 8 % per cell to 200 mm (107 radial cells).
4. Source: Gaussian flux 2 A P / (pi w^2) exp(-2 r^2 / w^2) on the heated face, integrated exactly over each ring; absorptance A constant; w = 2.645 mm (5.29 mm spot) or 2.48 mm (4.96 mm spot).
5. Losses from both faces: eps sigma (T^4 - 293^4) + h (T - 293), with eps = A and h = 10 W/m2K unless stated.
6. Model A (melt stays in place): stiff integrator (scipy LSODA, banded Jacobian, rtol 1e-6) with root-finding for the events. "Heated face starts to melt" = heated-face center at the solidus; "through" = back-face center at the liquidus. Face temperatures are cell-center values extrapolated half a cell with the local flux.
7. Model B (melt removed as it forms): identical to A until the first cell is fully liquid; from that state on, explicit Euler steps (0.67 ms, 0.8 of the stability limit); a cell is deleted, with its heat, the moment it is fully liquid, and the beam then lands on the next cell of that column. "Through" = the column on the axis is gone.
8. 304 properties (from memory, Mills-type table; they agree with Kim 1975 as quoted in `literature.md` to a few percent): density 7,900 kg/m3 (constant, fixed mesh); k = 14.8 W/mK at 298 K rising linearly to 33.5 W/mK at 1,673 K; liquid 28 W/mK with no stirring (18 and 56 tried); cp = 480, 500, 530, 540, 560, 570, 595, 600, 620, 630, 640, 660, 670, 690, 700 J/kgK at 298, 373, 473, ... 1,673 K (100 K steps from 373 K), liquid 800 J/kgK.
9. Solidus 1,673 K, liquidus 1,727 K, latent heat 270 kJ/kg. Heat needed from 293 K: 830 kJ/kg to the solidus, 1,140 kJ/kg to fully liquid (Kim: about 1,110 kJ/kg).
10. Not modeled: melt flow (Marangoni or buoyant stirring, sagging, dripping), evaporation, any change of absorptance as the surface heats, oxidizes or melts, thermal expansion and buckling, the box frame as a heat sink, warming of the air inside the closed box.

## 2. Checks on my own model

**(a) Steady state, exact solution.** Constant k = 25 W/mK, both faces losing 60 W/m2K (linear), 100 W absorbed, 1/e2 radius 2.645 mm, 1.52 mm sheet. The exact answer is a Hankel-transform integral (finite thickness, both faces lossy). Temperature rise at the spot center:

| mesh (cells through thickness, radial cells per 1/e2 radius) | heated face, model (K) | heated face, exact (K) | back face, model (K) | back face, exact (K) |
|---|---|---|---|---|
| 6, 8 | 1279.3 | 1276.8 | 1045.5 | 1042.5 |
| 12, 16 | 1277.5 | 1276.8 | 1043.3 | 1042.5 |
| 24, 32 | 1277.0 | 1276.8 | 1042.8 | 1042.5 |

Off-axis, thickness-averaged rise, base mesh against exact: 598.6 / 598.2 K at 5 mm, 143.8 / 143.7 K at 20 mm, 9.43 / 9.43 K at 60 mm. The textbook thin-plate formula (no gradient through the thickness), P/(2 pi k L) [ln(2 sqrt2 l/w) - 0.289] with l = sqrt(kL/2h), gives 1113 K, between the two faces as it should.

**(b) Heating transient, exact solution.** Same sheet and source, no losses; the exact answer is the Green's-function integral for a Gaussian source on an insulated slab. Rise at the spot center, base mesh:

| time (s) | heated face, model (K) | heated face, exact (K) | back face, model (K) | back face, exact (K) |
|---|---|---|---|---|
| 0.02 | 129.4 | 128.4 | 0.1 | 0.1 |
| 0.1 | 254.3 | 254.0 | 32.7 | 32.2 |
| 0.5 | 452.9 | 452.7 | 218.5 | 218.1 |
| 2 | 700.0 | 699.8 | 465.5 | 465.1 |
| 10 | 1023.9 | 1023.6 | 789.4 | 788.9 |
| 40 | 1311.8 | 1311.3 | 1077.3 | 1076.6 |

**(c) Mesh and time-step refinement** (304 properties, radiation and convection on, 5.29 mm spot):

| case | mesh | time integration | heated face at solidus (s) | heated face at liquidus (s) | back at solidus (s) | back at liquidus (s) | heated / back face at 300 s (K) |
|---|---|---|---|---|---|---|---|
| 360 W x 0.60, 1.52 mm | 6 x 8 per w | LSODA rtol 1e-6 | 1.49 | 1.80 | 6.10 | 7.64 | - |
| 360 W x 0.60, 1.52 mm | 12 x 16 per w | LSODA rtol 1e-6 | 1.51 | 1.83 | 6.17 | 7.75 | - |
| 360 W x 0.60, 1.52 mm | 24 x 32 per w | LSODA rtol 1e-6 | 1.51 | 1.82 | 6.19 | 7.81 | - |
| 360 W x 0.60, 1.52 mm | 12 x 16 per w | LSODA rtol 1e-8 | 1.51 | 1.83 | 6.17 | 7.75 | - |
| 360 W x 0.60, 1.52 mm | 12 x 16 per w | LSODA rtol 1e-4 | 1.51 | 1.83 | 6.17 | 7.76 | - |
| 360 W x 0.60, 1.52 mm | 12 x 16 per w | explicit Euler, dt 0.67 ms | 1.51 | 1.83 | 6.17 | 7.75 | - |
| 360 W x 0.60, 1.52 mm | 12 x 16 per w | explicit Euler, dt 0.33 ms | 1.51 | 1.83 | 6.17 | 7.75 | - |
| 225 W x 0.35, 1.52 mm | 6 x 8 per w | LSODA rtol 1e-6 | - | - | - | - | 1474.6 / 1320.1 |
| 225 W x 0.35, 1.52 mm | 12 x 16 per w | LSODA rtol 1e-6 | - | - | - | - | 1473.0 / 1318.3 |
| 225 W x 0.35, 1.52 mm | 24 x 32 per w | LSODA rtol 1e-6 | - | - | - | - | 1472.5 / 1317.8 |
| 225 W x 0.35, 1.52 mm | 12 x 16 per w | LSODA rtol 1e-8 | - | - | - | - | 1473.0 / 1318.3 |
| 225 W x 0.35, 1.52 mm | 12 x 16 per w | LSODA rtol 1e-4 | - | - | - | - | 1473.0 / 1318.3 |
| 225 W x 0.35, 1.52 mm | 12 x 16 per w | explicit Euler, dt 0.67 ms | - | - | - | - | 1436.3 / 1278.9 at 100 s |
| 360 W x 0.35, 1.90 mm | 6 x 8 per w | LSODA rtol 1e-6 | 51.34 | 100.62 | - | - | 1784.9 / 1507.3 |
| 360 W x 0.35, 1.90 mm | 12 x 16 per w | LSODA rtol 1e-6 | 53.33 | 100.08 | - | - | 1779.8 / 1504.6 |
| 360 W x 0.35, 1.90 mm | 24 x 32 per w | LSODA rtol 1e-6 | 53.90 | 100.85 | - | - | 1778.7 / 1503.7 |
| 360 W x 0.35, 1.90 mm | 12 x 16 per w | LSODA rtol 1e-8 | 53.33 | 100.08 | - | - | 1779.8 / 1504.6 |
| 360 W x 0.35, 1.90 mm | 12 x 16 per w | LSODA rtol 1e-4 | 53.33 | 100.14 | - | - | 1779.7 / 1504.6 |

Energy balance of the explicit run to burn-through: absorbed 1675 J = stored 1559 J + lost from the faces 116 J (residual 2.3e-13 of the input).

Reading: the model reproduces both exact solutions to better than 0.1 % on the base mesh (from 0.1 s on). Halving or doubling the mesh moves model A's burn-through times by 0.7 to 1.5 %, steady temperatures by 1 to 5 K, and the face-melting time of the near-threshold case by 1 to 4 %. The time integration error is below 0.1 % (the explicit run of the holding case matches LSODA's 1436.3 / 1278.9 K at 100 s). Numerical error in A is negligible next to the absorptance and the melt assumption.

Model B on three meshes (5.29 mm spot):

| case | mesh | A: through (s) | B: through (s) |
|---|---|---|---|
| 360 W x 0.60, 1.52 mm | 6 x 8 per w | 7.64 | 4.21 |
| 360 W x 0.60, 1.52 mm | 12 x 16 per w | 7.75 | 4.43 |
| 360 W x 0.60, 1.52 mm | 24 x 32 per w | 7.81 | 4.57 |
| 360 W x 0.45, 1.90 mm | 6 x 8 per w | holds to 120 s | 58.06 |
| 360 W x 0.45, 1.90 mm | 12 x 16 per w | holds to 120 s | 63.27 |
| 360 W x 0.45, 1.90 mm | 24 x 32 per w | holds to 120 s | 69.80 |

B converges more slowly than A, from below: its time grows by 3 to 5 % per mesh halving in the clear case and by about 10 % in the case near its threshold. On the base mesh B is therefore somewhat short of its converged value, which is the side a lower bound should err on.

## 3. Validation against published burn-through tests (Braunreuther 2014, Table 11)

Tests: stationary 1070 nm fiber-laser beam on bare unalloyed steel sheet (1.0332), 1 to 3 mm thick, 1 to 8 kW, mean time to penetration; all twelve steel rows of Table 11 as copied in `literature.md`. The beam diameters are that file's two estimates (16.8 to 18.9 mm, 26.1 to 29.3 mm and 35.3 to 39.7 mm at 380, 590 and 800 mm from the focus). The source gives no profile, so I ran a Gaussian with that 1/e2 diameter and, for six tests spanning 2.4 to 72 s, also the larger diameter, a top-hat of the smaller diameter, and model B.

Low-carbon steel properties: Eurocode 3 (EN 1993-1-2) to 1,473 K, that is k = 54 - 0.0333 theta W/mK up to 800 C and 27.3 W/mK above, and its cp curve with the peak at 735 C; extended by me to melting (k rising to 33 W/mK and cp to 720 J/kgK at the solidus; liquid 35 W/mK and 820 J/kgK). Density 7,850 kg/m3, solidus 1,768 K, liquidus 1,798 K, latent heat 250 kJ/kg; 1,300 kJ/kg from room temperature to fully liquid. Emissivity = absorptance, 10 W/m2K, disc radius 150 mm (the specimen size is not in the notes). For each test a bisection finds the constant absorptance at which the model's through time equals the measured mean (to about 0.004).


| sheet (mm) | power (kW) | beam diameter, two estimates (mm) | measured mean (s) | absorptance needed, model A, Gaussian, smaller diameter | same, larger diameter | same, top-hat of the smaller diameter | model B, Gaussian, smaller diameter | at the fitted A (smaller diameter): heated face at solidus (s), peak face temperature (K) | model A time with absorptance fixed at 0.50 (s) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1.0 | 16.8 to 18.9 | 13.15 | 0.31 | 0.35 | 0.37 | 0.30 | 9.85, 1840 | 4.8 |
| 1 | 4.5 | 26.1 to 29.3 | 2.94 | 0.27 | not run | not run | not run | 2.18, 1886 | 1.5 |
| 1 | 4.5 | 35.3 to 39.7 | 3.64 | 0.39 | not run | not run | not run | 2.72, 1865 | 2.7 |
| 2 | 1.0 | 26.1 to 29.3 | 37.19 | 0.70 | 0.83 | no match: 39.4 s even at absorptance 1 | 0.66 | 20.73, 1871 | holds to 300 s |
| 2 | 4.5 | 16.8 to 18.9 | 3.45 | 0.28 | 0.32 | 0.37 | 0.25 | 1.83, 2158 | 1.6 |
| 2 | 4.5 | 26.1 to 29.3 | 3.67 | 0.49 | not run | not run | not run | 2.23, 2082 | 3.6 |
| 2 | 8.0 | 26.1 to 29.3 | 2.37 | 0.40 | 0.49 | 0.67 | 0.35 | 1.32, 2212 | 1.9 |
| 3 | 1.0 | 16.8 to 18.9 | 71.98 | 0.61 | 0.67 | 0.69 | 0.55 | 22.47, 2012 | holds to 300 s |
| 3 | 4.5 | 26.1 to 29.3 | 5.05 | 0.62 | not run | not run | not run | 2.37, 2281 | 6.6 |
| 3 | 4.5 | 35.3 to 39.7 | 7.02 | 0.75 | 0.92 | no match: 8.6 s even at absorptance 1 | 0.66 | 3.89, 2132 | 11.8 |
| 3 | 8.0 | 26.1 to 29.3 | 2.72 | 0.59 | not run | not run | not run | 0.91, 2614 | 3.2 |
| 3 | 8.0 | 35.3 to 39.7 | 3.49 | 0.78 | not run | not run | not run | 1.52, 2408 | 5.5 |

Reading:

- **The model matches every test with a physically possible absorptance: 0.27 to 0.78** (Gaussian, smaller diameter). The larger diameter estimate needs 0.04 to 0.17 more. A top-hat needs 0.07 to 0.27 more, and for two of the six tests it cannot match at any absorptance up to 1, so those beams were more peaked than a top-hat of that diameter. Model B needs 0.01 to 0.09 less than A.
- **No single absorptance fits all twelve.** With 0.50 everywhere, model A's time is 0.36 to 1.68 times the measured one in ten tests, and in the two long 1 kW tests (37 and 72 s) it holds for 300 s where the real sheets burned through (model B: through at 224 and 128 s).
- **The pattern is what a rising absorptance would give.** Thin and quick needs little: 0.27 to 0.39 on 1 mm sheet, where the model's face is still solid for three-quarters of the exposure (solidus at 9.9 s of 13.2 s). Thick or slow needs a lot: 0.59 to 0.78 on 3 mm sheet, and 0.70 and 0.61 for the two long 1 kW tests, where the face is molten for most of the exposure (solidus at 22 s of 72 s). That agrees with Hipp et al. 2019 in `literature.md` (304 in air: 0.51 at 1,273 K, 0.65 liquid).
- **What this validates.** The heat flow and the melting criterion, to within the factor of about 2 in time that the unknown absorptance and beam profile allow. It does not validate the lid cases directly: the tests are 1 to 8 kW on 17 to 40 mm beams in mild steel in air, not 225 to 360 W on a 5 mm spot in stainless.
- **What it says for the lid.** The tests most like the lid's slow cases (tens of seconds, in air) need 0.6 to 0.8. For a lid heated in air, the 0.35 and 0.45 rows are optimistic once the face is hot.


## 4. Results for the lid

Conditions: 304 sheet starting at 293 K, emissivity = absorptance, 10 W/m2K on both faces, room 293 K, exposure 300 s. Times are from the start of exposure. "Holds" means the back face on the axis had not reached the liquidus (1,727 K) at 300 s. Every A case that held was run on to one hour (last column) to see whether it is a true steady state. B is the lower bound: each cell is taken away the moment it is fully liquid.


**Table 4a. 5.29 mm spot (1/e2 diameter).**

| power at sheet (W) | absorptance | absorbed (W) | sheet (mm) | heated face starts to melt, solidus (s) | heated face fully liquid (s) | back face at solidus (s) | **A: through** (back face at liquidus) (s) | B: through (melt removed) (s) | if A holds: heated / back face at 300 s (K) | A run on to 3,600 s |
|---|---|---|---|---|---|---|---|---|---|---|
| 360 | 0.35 | 126 | 1.52 | 17.0 | 24.2 | 267.5 | **holds** | 93.1 | 1931 / 1674 | steady at 1936 / 1679 K |
| 360 | 0.35 | 126 | 1.59 | 20.8 | 30.5 | - | **holds** | 267.1 | 1899 / 1640 | steady at 1905 / 1645 K |
| 360 | 0.35 | 126 | 1.90 | 53.3 | 100.1 | - | **holds** | holds (crater 8 % of thickness) | 1780 / 1505 | steady at 1790 / 1514 K |
| 360 | 0.35 | 126 | 1.98 | 69.6 | 152.1 | - | **holds** | holds | 1754 / 1473 | steady at 1766 / 1484 K |
| 360 | 0.45 | 162 | 1.52 | 4.6 | 5.9 | 20.4 | **29.1** | 14.5 |  |  |
| 360 | 0.45 | 162 | 1.59 | 5.2 | 6.7 | 27.3 | **41.6** | 18.5 |  |  |
| 360 | 0.45 | 162 | 1.90 | 9.1 | 12.4 | - | **holds** | 63.3 | 2057 / 1671 | steady at 2063 / 1676 K |
| 360 | 0.45 | 162 | 1.98 | 10.5 | 14.5 | - | **holds** | 99.2 | 2030 / 1639 | steady at 2037 / 1645 K |
| 360 | 0.60 | 216 | 1.52 | 1.5 | 1.8 | 6.2 | **7.8** | 4.4 |  |  |
| 360 | 0.60 | 216 | 1.59 | 1.6 | 2.0 | 7.5 | **9.5** | 5.2 |  |  |
| 360 | 0.60 | 216 | 1.90 | 2.3 | 2.9 | 18.7 | **26.3** | 10.4 |  |  |
| 360 | 0.60 | 216 | 1.98 | 2.5 | 3.2 | 24.3 | **36.1** | 12.5 |  |  |
| 360 | 0.80 | 288 | 1.52 | 0.6 | 0.7 | 2.7 | **3.3** | 1.9 |  |  |
| 360 | 0.80 | 288 | 1.59 | 0.6 | 0.8 | 3.1 | **3.8** | 2.1 |  |  |
| 360 | 0.80 | 288 | 1.90 | 0.8 | 0.9 | 6.2 | **7.7** | 3.5 |  |  |
| 360 | 0.80 | 288 | 1.98 | 0.8 | 1.0 | 7.4 | **9.3** | 4.0 |  |  |
| 225 | 0.35 | 79 | 1.52 | - | - | - | **holds** | holds | 1473 / 1318 | steady at 1479 / 1325 K |
| 225 | 0.35 | 79 | 1.59 | - | - | - | **holds** | holds | 1451 / 1289 | steady at 1458 / 1297 K |
| 225 | 0.35 | 79 | 1.90 | - | - | - | **holds** | holds | 1368 / 1176 | steady at 1379 / 1188 K |
| 225 | 0.35 | 79 | 1.98 | - | - | - | **holds** | holds | 1350 / 1151 | steady at 1362 / 1163 K |
| 225 | 0.45 | 101 | 1.52 | - | - | - | **holds** | holds | 1657 / 1473 | steady at 1661 / 1477 K |
| 225 | 0.45 | 101 | 1.59 | - | - | - | **holds** | holds | 1635 / 1442 | steady at 1639 / 1447 K |
| 225 | 0.45 | 101 | 1.90 | - | - | - | **holds** | holds | 1551 / 1323 | steady at 1558 / 1330 K |
| 225 | 0.45 | 101 | 1.98 | - | - | - | **holds** | holds | 1532 / 1295 | steady at 1540 / 1304 K |
| 225 | 0.60 | 135 | 1.52 | 12.5 | 17.7 | - | **holds** | 98.2 | 1918 / 1649 | steady at 1920 / 1651 K |
| 225 | 0.60 | 135 | 1.59 | 15.1 | 22.1 | - | **holds** | holds (crater 67 % of thickness) | 1891 / 1618 | steady at 1893 / 1620 K |
| 225 | 0.60 | 135 | 1.90 | 35.9 | 66.9 | - | **holds** | holds (crater 8 % of thickness) | 1787 / 1493 | steady at 1791 / 1497 K |
| 225 | 0.60 | 135 | 1.98 | 45.7 | 97.2 | - | **holds** | holds (crater 8 % of thickness) | 1765 / 1464 | steady at 1770 / 1469 K |
| 225 | 0.80 | 180 | 1.52 | 3.1 | 3.8 | 15.3 | **22.6** | 10.0 |  |  |
| 225 | 0.80 | 180 | 1.59 | 3.4 | 4.3 | 20.6 | **33.5** | 12.6 |  |  |
| 225 | 0.80 | 180 | 1.90 | 5.5 | 7.4 | - | **holds** | 38.9 | 2080 / 1658 | steady at 2082 / 1660 K |
| 225 | 0.80 | 180 | 1.98 | 6.2 | 8.4 | - | **holds** | 61.7 | 2057 / 1628 | steady at 2060 / 1631 K |

**Table 4b. 4.96 mm spot.**

| power at sheet (W) | absorptance | absorbed (W) | sheet (mm) | heated face starts to melt, solidus (s) | heated face fully liquid (s) | back face at solidus (s) | **A: through** (back face at liquidus) (s) | B: through (melt removed) (s) | if A holds: heated / back face at 300 s (K) | A run on to 3,600 s |
|---|---|---|---|---|---|---|---|---|---|---|
| 360 | 0.35 | 126 | 1.52 | 12.9 | 17.9 | 139.5 | **holds** | 68.5 | 1981 / 1691 | steady at 1986 / 1696 K |
| 360 | 0.35 | 126 | 1.59 | 15.6 | 22.1 | - | **holds** | 125.3 | 1949 / 1655 | steady at 1955 / 1660 K |
| 360 | 0.35 | 126 | 1.90 | 35.9 | 59.5 | - | **holds** | holds (crater 17 % of thickness) | 1828 / 1517 | steady at 1838 / 1526 K |
| 360 | 0.35 | 126 | 1.98 | 44.9 | 79.4 | - | **holds** | holds (crater 8 % of thickness) | 1802 / 1485 | steady at 1813 / 1495 K |
| 360 | 0.45 | 162 | 1.52 | 3.6 | 4.6 | 17.9 | **25.1** | 12.4 |  |  |
| 360 | 0.45 | 162 | 1.59 | 4.1 | 5.2 | 23.8 | **35.2** | 15.7 |  |  |
| 360 | 0.45 | 162 | 1.90 | 6.8 | 9.2 | 167.9 | **holds** | 48.9 | 2117 / 1685 | steady at 2123 / 1691 K |
| 360 | 0.45 | 162 | 1.98 | 7.7 | 10.5 | - | **holds** | 71.4 | 2090 / 1652 | steady at 2097 / 1658 K |
| 360 | 0.60 | 216 | 1.52 | 1.2 | 1.4 | 5.6 | **7.0** | 3.8 |  |  |
| 360 | 0.60 | 216 | 1.59 | 1.3 | 1.6 | 6.8 | **8.6** | 4.5 |  |  |
| 360 | 0.60 | 216 | 1.90 | 1.7 | 2.2 | 16.8 | **23.2** | 8.9 |  |  |
| 360 | 0.60 | 216 | 1.98 | 1.9 | 2.4 | 21.8 | **31.5** | 10.8 |  |  |
| 360 | 0.80 | 288 | 1.52 | 0.5 | 0.6 | 2.5 | **3.0** | 1.6 |  |  |
| 360 | 0.80 | 288 | 1.59 | 0.5 | 0.6 | 2.9 | **3.5** | 1.8 |  |  |
| 360 | 0.80 | 288 | 1.90 | 0.6 | 0.7 | 5.6 | **7.0** | 3.0 |  |  |
| 360 | 0.80 | 288 | 1.98 | 0.6 | 0.7 | 6.8 | **8.5** | 3.5 |  |  |
| 225 | 0.35 | 79 | 1.52 | - | - | - | **holds** | holds | 1502 / 1331 | steady at 1508 / 1337 K |
| 225 | 0.35 | 79 | 1.59 | - | - | - | **holds** | holds | 1480 / 1301 | steady at 1487 / 1308 K |
| 225 | 0.35 | 79 | 1.90 | - | - | - | **holds** | holds | 1397 / 1186 | steady at 1408 / 1197 K |
| 225 | 0.35 | 79 | 1.98 | - | - | - | **holds** | holds | 1379 / 1159 | steady at 1391 / 1172 K |
| 225 | 0.45 | 101 | 1.52 | 125.2 | - | - | **holds** | holds | 1691 / 1487 | steady at 1695 / 1491 K |
| 225 | 0.45 | 101 | 1.59 | - | - | - | **holds** | holds | 1669 / 1456 | steady at 1673 / 1460 K |
| 225 | 0.45 | 101 | 1.90 | - | - | - | **holds** | holds | 1585 / 1333 | steady at 1592 / 1341 K |
| 225 | 0.45 | 101 | 1.98 | - | - | - | **holds** | holds | 1566 / 1305 | steady at 1574 / 1314 K |
| 225 | 0.60 | 135 | 1.52 | 9.4 | 13.0 | - | **holds** | 60.8 | 1971 / 1666 | steady at 1973 / 1668 K |
| 225 | 0.60 | 135 | 1.59 | 11.1 | 15.8 | - | **holds** | 139.0 | 1943 / 1634 | steady at 1945 / 1636 K |
| 225 | 0.60 | 135 | 1.90 | 23.9 | 39.1 | - | **holds** | holds (crater 17 % of thickness) | 1838 / 1505 | steady at 1842 / 1510 K |
| 225 | 0.60 | 135 | 1.98 | 29.2 | 50.6 | - | **holds** | holds (crater 17 % of thickness) | 1815 / 1476 | steady at 1820 / 1481 K |
| 225 | 0.80 | 180 | 1.52 | 2.4 | 3.0 | 13.3 | **19.1** | 8.5 |  |  |
| 225 | 0.80 | 180 | 1.59 | 2.7 | 3.4 | 17.7 | **27.3** | 10.6 |  |  |
| 225 | 0.80 | 180 | 1.90 | 4.1 | 5.4 | - | **holds** | 30.2 | 2145 / 1673 | steady at 2147 / 1674 K |
| 225 | 0.80 | 180 | 1.98 | 4.5 | 6.1 | - | **holds** | 43.4 | 2122 / 1642 | steady at 2125 / 1644 K |

Reading of Table 4a (5.29 mm spot):

- **Every case that holds at 300 s under A is a steady state.** Run on to one hour, the faces rise by another 2 to 12 K and nothing goes through.
- **Nothing melts** at 225 W with absorptance 0.35 or 0.45 (79 or 101 W absorbed). The heated face settles 200 to 320 K below the solidus at 0.35, but only 16 K (1.52 mm), 38 K (1.59 mm), 122 K (1.90 mm) and 141 K (1.98 mm) below it at 0.45.
- **The heated face melts but the pool stops inside the sheet (A holds; B mostly goes through):** 360 W at 0.35 on every gauge, 360 W at 0.45 on 14 gauge, 225 W at 0.60 on every gauge, 225 W at 0.80 on 14 gauge. The pool on the axis is up to 60 % of the thickness deep and up to 1.8 mm in radius; the back face sits at 1,460 to 1,675 K. The closest: 360 W, 0.35, 1.52 mm, where the whole thickness on the axis is in the melting range (back face 1,674 K, at the solidus and 53 K short of fully liquid). Under B seven of these twelve go through, in 39 to 270 s; five stall: 360 W at 0.35 and 225 W at 0.60 on 14 gauge (crater under 10 % of the thickness) and 225 W at 0.60 on 1.59 mm (crater two-thirds deep at 300 s).
- **Through under A:** 360 W at 0.45 on 16 gauge in 29 to 42 s; 360 W at 0.60 in 7.8 to 9.5 s (16 gauge) and 26 to 36 s (14 gauge); 360 W at 0.80 in 3.3 to 3.8 s (16 gauge) and 7.7 to 9.3 s (14 gauge); 225 W at 0.80 on 16 gauge in 23 to 34 s.
- **B against A:** where both go through, B takes 0.35 to 0.58 of A's time. B is mesh-dependent near its own threshold (section 2), so read its stall or through verdicts there as approximate.
- **Thickness:** 1.59 against 1.52 mm makes A's times 17 to 48 % longer; 1.98 against 1.90 mm, 21 to 37 % longer. No A verdict changes between the carbon-steel and the stainless gauge thickness. One B verdict does (225 W, 0.60: 1.52 mm through at 98 s; 1.59 mm stalls with a crater two-thirds deep).
- **The heated face melts early whenever it melts at all:** at 360 W it is at the solidus after 0.6 to 0.8 s (0.80), 1.5 to 2.5 s (0.60), 4.6 to 10 s (0.45) and 17 to 70 s (0.35).
- At the moment of through the heated face is at 2,060 to 2,430 K, well below boiling (about 3,100 K), so leaving out evaporation costs nothing here.
- **Table 4b (4.96 mm spot)** has the same A verdicts in all 32 cases, with times 9 to 19 % shorter (section 5).


## 5. Sensitivity (model A, 5.29 mm spot unless stated)

**5a. Emissivity** (base: emissivity = absorptance). Entries: time to through, or the heated / back face temperature at 300 s if it holds.

| power (W) | absorptance | sheet (mm) | emissivity = absorptance | emissivity 0.3 | emissivity 0.8 |
|---|---|---|---|---|---|
| 360 | 0.35 | 1.52 | holds, 1931 / 1674 K | holds, 1955 / 1695 K | holds, 1786 / 1552 K |
| 360 | 0.35 | 1.90 | holds, 1780 / 1505 K | holds, 1797 / 1520 K | holds, 1676 / 1407 K |
| 360 | 0.45 | 1.52 | 29.1 s | 23.9 s | 84.0 s |
| 360 | 0.45 | 1.90 | holds, 2057 / 1671 K | 248.8 s | holds, 1949 / 1581 K |
| 360 | 0.60 | 1.52 | 7.8 s | 6.9 s | 8.5 s |
| 360 | 0.60 | 1.90 | 26.3 s | 19.7 s | 35.3 s |
| 360 | 0.80 | 1.52 | 3.3 s | 3.0 s | 3.3 s |
| 360 | 0.80 | 1.90 | 7.7 s | 6.5 s | 7.7 s |
| 225 | 0.35 | 1.52 | holds, 1473 / 1318 K | holds, 1484 / 1330 K | holds, 1401 / 1241 K |
| 225 | 0.35 | 1.90 | holds, 1368 / 1176 K | holds, 1376 / 1185 K | holds, 1315 / 1118 K |
| 225 | 0.45 | 1.52 | holds, 1657 / 1473 K | holds, 1699 / 1517 K | holds, 1590 / 1401 K |
| 225 | 0.45 | 1.90 | holds, 1551 / 1323 K | holds, 1581 / 1355 K | holds, 1499 / 1266 K |
| 225 | 0.60 | 1.52 | holds, 1918 / 1649 K | 110.8 s | holds, 1861 / 1602 K |
| 225 | 0.60 | 1.90 | holds, 1787 / 1493 K | holds, 1881 / 1575 K | holds, 1742 / 1453 K |
| 225 | 0.80 | 1.52 | 22.6 s | 14.1 s | 22.6 s |
| 225 | 0.80 | 1.90 | holds, 2080 / 1658 K | 59.2 s | holds, 2080 / 1658 K |

**5b. Convection** (base: 10 W/m2K on both faces).

| power (W) | absorptance | sheet (mm) | h = 10 W/m2K | h = 5 W/m2K | h = 20 W/m2K |
|---|---|---|---|---|---|
| 360 | 0.35 | 1.52 | holds, 1931 / 1674 K | holds, 1957 / 1697 K | holds, 1885 / 1636 K |
| 360 | 0.35 | 1.90 | holds, 1780 / 1505 K | holds, 1804 / 1526 K | holds, 1737 / 1466 K |
| 360 | 0.45 | 1.52 | 29.1 s | 27.7 s | 32.6 s |
| 360 | 0.45 | 1.90 | holds, 2057 / 1671 K | holds, 2078 / 1689 K | holds, 2019 / 1639 K |
| 360 | 0.60 | 1.52 | 7.8 s | 7.7 s | 7.9 s |
| 360 | 0.60 | 1.90 | 26.3 s | 25.4 s | 28.4 s |
| 360 | 0.80 | 1.52 | 3.3 s | 3.2 s | 3.3 s |
| 360 | 0.80 | 1.90 | 7.7 s | 7.6 s | 7.8 s |
| 225 | 0.35 | 1.52 | holds, 1473 / 1318 K | holds, 1495 / 1342 K | holds, 1435 / 1278 K |
| 225 | 0.35 | 1.90 | holds, 1368 / 1176 K | holds, 1388 / 1198 K | holds, 1335 / 1139 K |
| 225 | 0.45 | 1.52 | holds, 1657 / 1473 K | holds, 1676 / 1493 K | holds, 1624 / 1437 K |
| 225 | 0.45 | 1.90 | holds, 1551 / 1323 K | holds, 1568 / 1342 K | holds, 1520 / 1288 K |
| 225 | 0.60 | 1.52 | holds, 1918 / 1649 K | holds, 1936 / 1664 K | holds, 1886 / 1622 K |
| 225 | 0.60 | 1.90 | holds, 1787 / 1493 K | holds, 1804 / 1508 K | holds, 1756 / 1464 K |
| 225 | 0.80 | 1.52 | 22.6 s | 21.7 s | 24.9 s |
| 225 | 0.80 | 1.90 | holds, 2080 / 1658 K | holds, 2093 / 1670 K | holds, 2055 / 1637 K |

**5c. Spot size.**

| power (W) | absorptance | sheet (mm) | 5.29 mm spot | 4.96 mm spot |
|---|---|---|---|---|
| 360 | 0.35 | 1.52 | holds, 1931 / 1674 K | holds, 1981 / 1691 K |
| 360 | 0.35 | 1.59 | holds, 1899 / 1640 K | holds, 1949 / 1655 K |
| 360 | 0.35 | 1.90 | holds, 1780 / 1505 K | holds, 1828 / 1517 K |
| 360 | 0.35 | 1.98 | holds, 1754 / 1473 K | holds, 1802 / 1485 K |
| 360 | 0.45 | 1.52 | 29.1 s | 25.1 s |
| 360 | 0.45 | 1.59 | 41.6 s | 35.2 s |
| 360 | 0.45 | 1.90 | holds, 2057 / 1671 K | holds, 2117 / 1685 K |
| 360 | 0.45 | 1.98 | holds, 2030 / 1639 K | holds, 2090 / 1652 K |
| 360 | 0.60 | 1.52 | 7.8 s | 7.0 s |
| 360 | 0.60 | 1.59 | 9.5 s | 8.6 s |
| 360 | 0.60 | 1.90 | 26.3 s | 23.2 s |
| 360 | 0.60 | 1.98 | 36.1 s | 31.5 s |
| 360 | 0.80 | 1.52 | 3.3 s | 3.0 s |
| 360 | 0.80 | 1.59 | 3.8 s | 3.5 s |
| 360 | 0.80 | 1.90 | 7.7 s | 7.0 s |
| 360 | 0.80 | 1.98 | 9.3 s | 8.5 s |
| 225 | 0.35 | 1.52 | holds, 1473 / 1318 K | holds, 1502 / 1331 K |
| 225 | 0.35 | 1.59 | holds, 1451 / 1289 K | holds, 1480 / 1301 K |
| 225 | 0.35 | 1.90 | holds, 1368 / 1176 K | holds, 1397 / 1186 K |
| 225 | 0.35 | 1.98 | holds, 1350 / 1151 K | holds, 1379 / 1159 K |
| 225 | 0.45 | 1.52 | holds, 1657 / 1473 K | holds, 1691 / 1487 K |
| 225 | 0.45 | 1.59 | holds, 1635 / 1442 K | holds, 1669 / 1456 K |
| 225 | 0.45 | 1.90 | holds, 1551 / 1323 K | holds, 1585 / 1333 K |
| 225 | 0.45 | 1.98 | holds, 1532 / 1295 K | holds, 1566 / 1305 K |
| 225 | 0.60 | 1.52 | holds, 1918 / 1649 K | holds, 1971 / 1666 K |
| 225 | 0.60 | 1.59 | holds, 1891 / 1618 K | holds, 1943 / 1634 K |
| 225 | 0.60 | 1.90 | holds, 1787 / 1493 K | holds, 1838 / 1505 K |
| 225 | 0.60 | 1.98 | holds, 1765 / 1464 K | holds, 1815 / 1476 K |
| 225 | 0.80 | 1.52 | 22.6 s | 19.1 s |
| 225 | 0.80 | 1.59 | 33.5 s | 27.3 s |
| 225 | 0.80 | 1.90 | holds, 2080 / 1658 K | holds, 2145 / 1673 K |
| 225 | 0.80 | 1.98 | holds, 2057 / 1628 K | holds, 2122 / 1642 K |

**5d. Conductivity of the liquid** (base 28 W/mK; 56 W/mK stands for a stirred pool).

| power (W) | absorptance | sheet (mm) | liquid 28 W/mK | liquid 18 W/mK | liquid 56 W/mK |
|---|---|---|---|---|---|
| 360 | 0.35 | 1.52 | holds, 1931 / 1674 K | holds, 2054 / 1673 K | holds, 1817 / 1676 K |
| 360 | 0.35 | 1.90 | holds, 1780 / 1505 K | holds, 1823 / 1504 K | holds, 1740 / 1505 K |
| 360 | 0.45 | 1.52 | 29.1 s | 28.3 s | 33.4 s |
| 360 | 0.45 | 1.90 | holds, 2057 / 1671 K | holds, 2243 / 1667 K | holds, 1882 / 1674 K |
| 360 | 0.60 | 1.52 | 7.8 s | 7.8 s | 8.2 s |
| 360 | 0.60 | 1.90 | 26.3 s | 26.4 s | 29.0 s |
| 360 | 0.80 | 1.52 | 3.3 s | 3.3 s | 3.3 s |
| 360 | 0.80 | 1.90 | 7.7 s | 8.0 s | 7.9 s |
| 225 | 0.35 | 1.52 | holds, 1473 / 1318 K | holds, 1473 / 1318 K | holds, 1473 / 1318 K |
| 225 | 0.35 | 1.90 | holds, 1368 / 1176 K | holds, 1368 / 1176 K | holds, 1368 / 1176 K |
| 225 | 0.45 | 1.52 | holds, 1657 / 1473 K | holds, 1657 / 1473 K | holds, 1657 / 1473 K |
| 225 | 0.45 | 1.90 | holds, 1551 / 1323 K | holds, 1551 / 1323 K | holds, 1551 / 1323 K |
| 225 | 0.60 | 1.52 | holds, 1918 / 1649 K | holds, 2033 / 1648 K | holds, 1811 / 1651 K |
| 225 | 0.60 | 1.90 | holds, 1787 / 1493 K | holds, 1833 / 1493 K | holds, 1744 / 1493 K |
| 225 | 0.80 | 1.52 | 22.6 s | 22.4 s | 25.9 s |
| 225 | 0.80 | 1.90 | holds, 2080 / 1658 K | holds, 2271 / 1653 K | holds, 1896 / 1663 K |

Reading (changes are against the base case of the same row):

- **Emissivity decides the marginal cases and little else.** With emissivity 0.3 in place of the absorptance, three cases that held go through (360 W, 0.45, 1.90 mm at 249 s; 225 W, 0.60, 1.52 mm at 111 s; 225 W, 0.80, 1.90 mm at 59 s) and through times shorten by 8 to 38 %. With emissivity 0.8, no verdict changes; through times lengthen by 0 to 34 %, and by a factor of 2.9 for the one case next to the threshold (360 W, 0.45, 1.52 mm: 29 s becomes 84 s). Holding cases move by +8 to +94 K (emissivity 0.3) and by 0 to -145 K (emissivity 0.8).
- **Convection matters little.** Going from 10 to 5 W/m2K shortens through times by 0 to 5 % and warms the holding cases by 11 to 26 K; 20 W/m2K lengthens times by 1 to 12 % and cools the holding cases by 21 to 46 K. No verdict changes.
- **Spot size.** At 4.96 mm instead of 5.29 mm, A's through times are 9 to 19 % shorter, the holding cases are 9 to 17 K hotter at the back face and 29 to 65 K hotter at the heated face, and no A verdict changes (all four thicknesses; Tables 4a and 4b). B's times are 13 to 16 % shorter in the clear cases and up to 2.1 times shorter next to its threshold, and one B verdict changes (225 W, 0.60, 1.59 mm: through at 139 s at 4.96 mm, stalls at 5.29 mm).
- **Conductivity of the liquid** (a stand-in for stirring in the pool): 18 or 56 W/mK in place of 28 changes through times by -3 to +15 % and the back-face temperature of holding cases by 6 K or less. It changes only how hot the pool's surface gets. A stirred pool does not turn a holding case into a through case in this model.


## 6. Comparison with the audit's tables

Order of work: the audit's tables, scripts and README were opened only after sections 1, 2, 4 and 5 were in this file. The validation runs of section 3 were already running then; their script was not changed afterwards. The audit has two models, so there are two comparisons. I opened the audit's scripts (`burnthrough.py`, `burnthrough_lid_long.py`, `lid_lobe.py`, `lid_cad_height.py`) only to explain the two disagreements below.

**6a. Against the audit's axisymmetric model** (`out/burnthrough-lid-long.md`; 4.96 mm spot, 1.52 and 1.90 mm sheet). Mine is model A at the same spot and thickness.

| power (W) | sheet (mm) | absorptance | audit, axisymmetric model (emissivity 0.5): through | mine, emissivity = absorptance: through | ratio mine / audit | same verdict at 300 s? | mine re-run with the audit's emissivity 0.5 | ratio | mine with emissivity 0.5 and the audit's 80 mm disc | ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| 360 | 1.52 | 0.35 | holds (back 1650 K) | holds (back 1691 K) | - | yes | holds (back 1641 K) | - | holds (back 1641 K) | - |
| 360 | 1.52 | 0.45 | 23.8 s | 25.1 s | 1.06 | yes | 26.9 s | 1.13 | 26.9 s | 1.13 |
| 360 | 1.52 | 0.60 | 6.29 s | 6.97 s | 1.11 | yes | 6.73 s | 1.07 | 6.73 s | 1.07 |
| 360 | 1.52 | 0.80 | 2.69 s | 2.96 s | 1.10 | yes | 2.82 s | 1.05 | 2.82 s | 1.05 |
| 360 | 1.90 | 0.35 | holds (back 1486 K) | holds (back 1517 K) | - | yes | holds (back 1478 K) | - | holds (back 1478 K) | - |
| 360 | 1.90 | 0.45 | holds (back 1681 K) | holds (back 1685 K) | - | yes | holds (back 1669 K) | - | holds (back 1670 K) | - |
| 360 | 1.90 | 0.60 | 18.9 s | 23.2 s | 1.23 | yes | 21.1 s | 1.11 | 21.1 s | 1.11 |
| 360 | 1.90 | 0.80 | 5.98 s | 7.04 s | 1.18 | yes | 6.39 s | 1.07 | 6.39 s | 1.07 |
| 225 | 1.52 | 0.35 | holds (back 1307 K) | holds (back 1331 K) | - | yes | holds (back 1300 K) | - | holds (back 1300 K) | - |
| 225 | 1.52 | 0.45 | holds (back 1483 K) | holds (back 1487 K) | - | yes | holds (back 1475 K) | - | holds (back 1475 K) | - |
| 225 | 1.52 | 0.60 | holds (back 1710 K) | holds (back 1666 K) | - | yes | holds (back 1696 K) | - | holds (back 1696 K) | - |
| 225 | 1.52 | 0.80 | 13.3 s | 19.1 s | 1.43 | yes | 14.5 s | 1.09 | 14.5 s | 1.09 |
| 225 | 1.90 | 0.35 | holds (back 1170 K) | holds (back 1186 K) | - | yes | holds (back 1163 K) | - | holds (back 1164 K) | - |
| 225 | 1.90 | 0.45 | holds (back 1331 K) | holds (back 1333 K) | - | yes | holds (back 1324 K) | - | holds (back 1324 K) | - |
| 225 | 1.90 | 0.60 | holds (back 1538 K) | holds (back 1505 K) | - | yes | holds (back 1529 K) | - | holds (back 1529 K) | - |
| 225 | 1.90 | 0.80 | 73.4 s | holds (back 1673 K) | - | **no** | 95.1 s | 1.30 | 95.1 s | 1.30 |

- **Same verdict in 15 of 16 cases; my through times are 1.06 to 1.43 times the audit's.** No time differs by a factor of 2.
- **The one disagreement on whether a case holds:** 1.90 mm, 225 W, absorptance 0.80. The audit says through at 73 s; mine holds, with the back face steady at 1,673 K (at the solidus).
- **Why.** The audit's axisymmetric model has the emissivity fixed at 0.5 for every absorptance (`EPS = 0.5` in `burnthrough.py`). Mine has emissivity = absorptance, as I was told to assume, and so does the audit's second model. With my model re-run at emissivity 0.5 this case goes through at 95 s, all sixteen verdicts match the audit's, and the time ratios shrink to 1.05 to 1.13 (1.30 for this one, which sits on the threshold). The audit's smaller disc (80 mm radius against my 200 mm) changes nothing. The 5 to 13 % that is left has several small sources that I can name but did not separate: the audit's coarser mesh (0.3 mm by 8 layers), its 298 K start, a linear cp that needs about 2 % less heat to reach the solidus than my table, and a conductivity about 1.5 % lower near melting. All push the audit's times shorter.
- **Which is right.** It is an input, not an error in either model. A face that absorbs 0.80 at 1.07 um because it is sooted or oxidized also emits strongly between 1 and 3 um, where a 1,700 to 2,100 K face radiates, so emissivity 0.8 is the consistent pairing and "holds, with the back face at the solidus" is the better model-A answer for that cell. It is not a safe cell: with emissivity 0.5 it goes through in 73 to 95 s, with 0.3 in 59 s (5.29 mm spot), and with the melt removed (B) in 30 to 62 s.

**6b. The audit's "front melts" and "back starts to melt" columns** (same file).

| power (W) | sheet (mm) | absorptance | audit "front melts" (first cell fully liquid, emissivity 0.5) (s) | mine: heated face at solidus (s) | mine: heated face at liquidus (s) | mine: first cell fully liquid (s) | mine, emissivity 0.5: first cell fully liquid (s) | audit "back starts to melt" (s) | mine: back face at solidus (s) | mine, emissivity 0.5: back face at solidus (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| 360 | 1.52 | 0.35 | 23.5 | 12.9 | 17.9 | 21.1 | 23.9 | - | 140 | - |
| 360 | 1.52 | 0.45 | 5.29 | 3.61 | 4.57 | 5.26 | 5.31 | 17.1 | 17.9 | 18.7 |
| 360 | 1.52 | 0.60 | 1.69 | 1.19 | 1.44 | 1.67 | 1.66 | 5.09 | 5.57 | 5.42 |
| 360 | 1.52 | 0.80 | 0.699 | 0.476 | 0.557 | 0.68 | 0.673 | 2.24 | 2.46 | 2.36 |
| 360 | 1.90 | 0.35 | 149 | 35.9 | 59.5 | 84.9 | 139 | - | - | - |
| 360 | 1.90 | 0.45 | 11.7 | 6.79 | 9.16 | 11.3 | 11.5 | 193 | 168 | - |
| 360 | 1.90 | 0.60 | 2.77 | 1.74 | 2.19 | 2.71 | 2.69 | 14.5 | 16.8 | 15.6 |
| 360 | 1.90 | 0.80 | 0.964 | 0.579 | 0.701 | 0.922 | 0.91 | 4.93 | 5.64 | 5.22 |
| 225 | 1.52 | 0.35 | - | - | - | - | - | - | - | - |
| 225 | 1.52 | 0.45 | - | 125 | - | - | - | - | - | - |
| 225 | 1.52 | 0.60 | 14.3 | 9.38 | 13 | 15.4 | 14.6 | 79.3 | - | 100 |
| 225 | 1.52 | 0.80 | 3.33 | 2.39 | 2.99 | 3.46 | 3.32 | 10.2 | 13.3 | 11 |
| 225 | 1.90 | 0.35 | - | - | - | - | - | - | - | - |
| 225 | 1.90 | 0.45 | - | - | - | - | - | - | - | - |
| 225 | 1.90 | 0.60 | 49.2 | 23.9 | 39.1 | 56.3 | 48.4 | - | - | - |
| 225 | 1.90 | 0.80 | 6.45 | 4.09 | 5.42 | 6.74 | 6.34 | 43 | - | 48.9 |

- **The only times that differ by more than a factor of 2 are in the "front melts" column:** 360 W, 0.35, 1.90 mm (audit 149 s; my heated face is at the solidus at 36 s) and 225 W, 0.60, 1.90 mm (49 s against 24 s). The explanation below uses the first.
- **Why.** The audit's column is the time at which the first cell on the axis (0.3 mm in radius, 0.24 mm deep) is fully liquid, with emissivity 0.5. My column is the time the face itself reaches the solidus, with emissivity 0.35. With the audit's emissivity my face reaches the solidus at 41 s; with the audit's definition as well, my model gives 139 s against its 149 s. Across the table the two models agree within 1 to 7 % on the audit's definition. So the models agree; the definitions do not.
- **What it means.** Read as "when the lid's inner face starts to melt", the audit's column is late by a factor of 1.4 to 2.1 in most rows and by 4 in the marginal one. In one row (225 W, 0.45, 1.52 mm) my face reaches the solidus at 125 s where the audit's column says "not in 300 s". The face starting to melt is the moment the constant-absorptance assumption ends, so the earlier time is the one that matters.

**6c. Against the audit's thin-plate model** (`out/lid_lobe.md` part 1 at 4.96 mm, `out/lid_cad_height.md` mirror rows at 5.29 mm; emissivity = absorptance, as in mine).

| spot (mm) | power (W) | sheet (mm) | absorptance | audit, thin-plate model (emissivity = absorptance): back molten | its "mean molten" time (s) | mine: through | ratio mine / audit | same verdict at 300 s? |
|---|---|---|---|---|---|---|---|---|
| 4.96 | 360 | 1.52 | 0.35 | not in 300 s (hottest mean 1789 K) | 68.6 | holds (back 1691 K) | - | yes |
| 4.96 | 360 | 1.52 | 0.45 | 26.7 s | 13 | 25.1 s | 0.94 | yes |
| 4.96 | 360 | 1.52 | 0.60 | 7.42 s | 4.18 | 6.97 s | 0.94 | yes |
| 4.96 | 360 | 1.52 | 0.80 | 3.1 s | 1.86 | 2.96 s | 0.96 | yes |
| 4.96 | 360 | 1.90 | 0.35 | not in 300 s (hottest mean 1613 K) | - | holds (back 1517 K) | - | yes |
| 4.96 | 360 | 1.90 | 0.45 | not in 300 s (hottest mean 1827 K) | 50.2 | holds (back 1685 K) | - | yes |
| 4.96 | 360 | 1.90 | 0.60 | 30.6 s | 9.58 | 23.2 s | 0.76 | yes |
| 4.96 | 360 | 1.90 | 0.80 | 8.5 s | 3.4 | 7.04 s | 0.83 | yes |
| 4.96 | 225 | 1.52 | 0.60 | not in 300 s (hottest mean 1771 K) | 62.7 | holds (back 1666 K) | - | yes |
| 4.96 | 225 | 1.52 | 0.80 | 20.7 s | 8.96 | 19.1 s | 0.92 | yes |
| 4.96 | 225 | 1.90 | 0.60 | not in 300 s (hottest mean 1609 K) | - | holds (back 1505 K) | - | yes |
| 4.96 | 225 | 1.90 | 0.80 | not in 300 s (hottest mean 1831 K) | 32.1 | holds (back 1673 K) | - | yes |
| 5.29 | 360 | 1.52 | 0.45 | 30.1 s | 15 | 29.1 s | 0.97 | yes |
| 5.29 | 360 | 1.52 | 0.60 | 8.04 s | 4.64 | 7.75 s | 0.96 | yes |
| 5.29 | 360 | 1.52 | 0.80 | 3.4 s | 2.01 | 3.25 s | 0.96 | yes |
| 5.29 | 360 | 1.90 | 0.45 | not in 300 s (hottest mean 1801 K) | 65.5 | holds (back 1671 K) | - | yes |
| 5.29 | 360 | 1.90 | 0.60 | 32.4 s | 11 | 26.3 s | 0.81 | yes |
| 5.29 | 360 | 1.90 | 0.80 | 8.81 s | 3.87 | 7.71 s | 0.88 | yes |
| 5.29 | 225 | 1.52 | 0.60 | not in 300 s (hottest mean 1741 K) | 111 | holds (back 1649 K) | - | yes |
| 5.29 | 225 | 1.52 | 0.80 | 23.9 s | 10.5 | 22.6 s | 0.95 | yes |
| 5.29 | 225 | 1.90 | 0.60 | not in 300 s (hottest mean 1588 K) | - | holds (back 1493 K) | - | yes |
| 5.29 | 225 | 1.90 | 0.80 | not in 300 s (hottest mean 1795 K) | 42.3 | holds (back 1658 K) | - | yes |

- **Same verdict in all 22 cases.** My through times are 0.92 to 0.97 of the thin-plate model's on 1.52 mm and 0.76 to 0.88 on 1.90 mm (its fixed allowance for the drop to the back face is cruder for the thicker sheet). Its "mean molten" times fall between my "heated face fully liquid" and my "through", as they should.

**6d. Against the README's F2 lid table.** The README's cells come from the axisymmetric model (4.96 mm, emissivity 0.5).

| lid sheet, power at the lid | absorptance | README F2 table | mine at the audit's inputs (4.96 mm spot; 1.52 or 1.90 mm): A | same: B | mine at the CAD spot and stainless gauge (5.29 mm; 1.59 or 1.98 mm): A | same: B |
|---|---|---|---|---|---|---|
| 16 ga, 360 W | 0.35 | holds for 300 s (within 80 K of melting through) | holds (face melts at 12.9 s; back 1691 K, back at solidus at 140 s) | 68.5 s | holds (face melts at 20.8 s; back 1640 K) | 267 s |
| 16 ga, 360 W | 0.45 | 24 s | 25.1 s | 12.4 s | 41.6 s | 18.5 s |
| 16 ga, 360 W | 0.60 | 6.3 s | 6.97 s | 3.83 s | 9.52 s | 5.17 s |
| 16 ga, 360 W | 0.80 | 2.7 s | 2.96 s | 1.64 s | 3.8 s | 2.11 s |
| 14 ga, 360 W | 0.35 | holds | holds (face melts at 35.9 s; back 1517 K) | holds | holds (face melts at 69.6 s; back 1473 K) | holds |
| 14 ga, 360 W | 0.45 | back starts to melt at 190 s | holds (face melts at 6.79 s; back 1685 K, back at solidus at 168 s) | 48.9 s | holds (face melts at 10.5 s; back 1639 K) | 99.2 s |
| 14 ga, 360 W | 0.60 | 19 s | 23.2 s | 8.9 s | 36.1 s | 12.5 s |
| 14 ga, 360 W | 0.80 | 6.0 s | 7.04 s | 3.04 s | 9.34 s | 3.99 s |
| 16 ga, 225 W | 0.35 | holds | holds (nothing melts; back 1331 K) | holds | holds (nothing melts; back 1289 K) | holds |
| 16 ga, 225 W | 0.45 | holds | holds (face melts at 125 s; back 1487 K) | holds | holds (nothing melts; back 1442 K) | holds |
| 16 ga, 225 W | 0.60 | back starts to melt at 80 s | holds (face melts at 9.38 s; back 1666 K) | 60.8 s | holds (face melts at 15.1 s; back 1618 K) | holds |
| 16 ga, 225 W | 0.80 | 13 s | 19.1 s | 8.47 s | 33.5 s | 12.6 s |
| 14 ga, 225 W | 0.35 | holds | holds (nothing melts; back 1186 K) | holds | holds (nothing melts; back 1151 K) | holds |
| 14 ga, 225 W | 0.45 | holds | holds (nothing melts; back 1333 K) | holds | holds (nothing melts; back 1295 K) | holds |
| 14 ga, 225 W | 0.60 | holds | holds (face melts at 23.9 s; back 1505 K) | holds | holds (face melts at 45.7 s; back 1464 K) | holds |
| 14 ga, 225 W | 0.80 | 73 s | holds (face melts at 4.09 s; back 1673 K) | 30.2 s | holds (face melts at 6.2 s; back 1628 K) | 61.7 s |

What my numbers support in F2:

- Which cells hold and which go through, in 15 of 16 cells, and the times within a factor of 1.06 to 1.43 (mine longer).
- "At 5.3 mm the times are 3 to 35 % longer and the same cases hold": mine are 10 to 23 % longer under A, with the same A verdicts.
- "1.59 and 1.98 mm ... slightly on the safe side": mine are 17 to 48 % longer under A, with the same A verdicts.
- "An oxidized or sooted lid goes in 6 to 30 s at 14 gauge and 3 to 7 s at 16 gauge": at the audit's inputs my model A gives 7.0 to 23 s and 3.0 to 7.0 s. At the CAD spot and the stainless gauge thickness it gives 9.3 to 36 s and 3.8 to 9.5 s. With the melt removed (B) it is 4.0 to 12.5 s and 2.1 to 5.2 s.
- The README's warning that the two audit models "disagree on whether a case holds" at the margin: my runs show the same band of cases (heated face molten, back face just short of melting).

What my numbers do not support, or support only with a caveat:

1. **"14 ga at 250 W, sooted (0.80): 73 s."** That needs emissivity 0.5 on a face that absorbs 0.80. With emissivity 0.80, model A holds (back face 1,628 to 1,673 K); with the melt removed it goes through in 30 to 62 s. "Holds if the melt stays, about a minute if it does not" is what I get.
2. **"16 ga at 225 W, 0.60: back starts to melt at 80 s."** Also an emissivity-0.5 result (mine at 0.5: 100 s). With emissivity 0.60 the back face stays 7 to 55 K below the solidus (1,666 K at 4.96 mm and 1.52 mm; 1,618 K at 5.29 mm and 1.59 mm).
3. **The README puts the gap between its two models down to the model type.** Part of it is that the first uses emissivity 0.5 and the second emissivity = absorptance, which the README does not say anywhere. That is the whole of their disagreement on whether 14 gauge at 225 W and 0.80 holds, and most of the gap at 16 gauge, 225 W, 0.80 (13 s against 21 s; mine 14.5 s and 19.1 s with the two emissivities). At 14 gauge, 360 W, 0.60 (19 s against 31 s) emissivity explains little (mine 21 s and 23 s); there the thin-plate shortcut is the cause.
4. **"Mirror, 14 gauge, 360 W, 0.45: starts to melt after 1 to 3 min, not through in 5."** That describes the back face. The heated face is at the solidus after 7 to 10 s and has a pool after 9 to 14 s. "Not through in 5 min" holds only if the melt stays: with the melt removed it is through in 49 to 99 s.
5. **"A lid that stays clean and bright holds at either gauge."** True in model A for all sixteen runs at 0.35, with three caveats from my runs. At 360 W the heated face melts (solidus after 13 to 21 s on 16 gauge, 36 to 70 s on 14 gauge), so it does not stay bright. On 1.52 mm the whole thickness on the axis is then in the melting range (back face 1,674 to 1,691 K, 36 to 53 K short of fully liquid). With the melt removed, 16 gauge goes through in 68 to 267 s. At 225 W and 0.35 nothing melts (heated face 1,350 to 1,500 K).
6. **The "front melts" column** of `burnthrough-lid-long.md` is late as a time for the face starting to melt (6b).


**6e. The two validations against Braunreuther's tests.** The audit ran its axisymmetric model at absorptance 0.35, 0.60 and 0.80 (`out/validate_burnthrough.md`, opened after my section 3 was written); I searched for the matching value.

| sheet (mm) | power (kW) | beam (mm) | measured (s) | audit: absorptance that would match | mine (model A, Gaussian, same diameter) |
|---|---|---|---|---|---|
| 1 | 1.0 | 16.8 | 13.15 | below 0.35 | 0.31 |
| 1 | 4.5 | 26.1 | 2.94 | below 0.35 | 0.27 |
| 1 | 4.5 | 35.3 | 3.64 | below 0.35 | 0.39 |
| 2 | 1.0 | 26.1 | 37.19 | between 0.60 and 0.80 | 0.70 |
| 2 | 4.5 | 16.8 | 3.45 | below 0.35 | 0.28 |
| 2 | 4.5 | 26.1 | 3.67 | 0.45 | 0.49 |
| 2 | 8.0 | 26.1 | 2.37 | 0.35 | 0.40 |
| 3 | 1.0 | 16.8 | 71.98 | between 0.60 and 0.80 | 0.61 |
| 3 | 4.5 | 26.1 | 5.05 | 0.56 | 0.62 |
| 3 | 4.5 | 35.3 | 7.02 | 0.67 | 0.75 |
| 3 | 8.0 | 26.1 | 2.72 | 0.52 | 0.59 |
| 3 | 8.0 | 35.3 | 3.49 | 0.67 | 0.78 |

- Same pattern, and my values are 0.04 to 0.11 above the audit's where it gives one (my model is a little slower at a given absorptance, as in 6a). The README's summary of its validation (six of twelve between 0.35 and 0.67; the short thin-sheet tests below 0.35; the two long 1 kW tests only between 0.6 and 0.8; "read the 0.60 and 0.80 columns" for a sheet heated in air for half a minute or more) is what I find too.



## 7. What I could not settle

1. **The absorptance, and how it changes during an exposure.** It decides everything: at 360 W on 14 gauge the answer goes from "holds" at 0.45 to "through in 26 to 36 s" at 0.60. I was asked to hold it constant. In every 360 W case and in the 225 W cases from 0.60 up, the heated face melts within seconds to about a minute, and the published tests fit a value that rises from about 0.3 to 0.6 or more as the face heats and melts. A run with the absorptance rising with face temperature would be the realistic case for a lid in air; I did not run it.
2. **A or B in the marginal band** (twelve cases at the 5.29 mm spot where A holds with a pool; seven of them go through under B in 39 to 270 s). A pool about 3 mm wide and 1 mm deep under a sheet should be held by surface tension (gravity against surface tension is of order 0.1 for that size), which favors A, but a conduction model cannot rule out spatter, vapor recoil or oxide-driven flow. B's own stall-or-through verdicts near its threshold depend on the mesh (section 2: 58, 63 and 70 s on three meshes for one case).
3. **The hot face's emissivity against its absorptance.** With emissivity 0.3, three more cases go through; this is also the whole of my one disagreement with the audit's axisymmetric model.
4. **No experiment at the lid's conditions.** The validation is on mild steel in air at 1 to 8 kW with 17 to 40 mm beams of unknown profile; nothing published at 100 to 400 W on a 5 mm spot or on stainless was in `literature.md`. The model's heat flow is checked against exact solutions; its absolute times for the lid are not checked against a test.
5. **The absorptance threshold for each gauge and power.** I only have brackets from the four values run: at 360 W through starts between 0.35 and 0.45 on 16 gauge and between 0.45 and 0.60 on 14 gauge; at 225 W between 0.60 and 0.80 on 16 gauge and above 0.80 on 14 gauge (model A, emissivity = absorptance).
6. **The lid as built.** Not modeled: the box frame and flange as heat sinks, the gasket, air inside the closed box warming up (convection from 5 to 20 W/m2K moves times by -5 to +12 %), a spot near an edge or a bend, and buckling of the hot sheet toward or away from the beam.
7. **304 liquid conductivity** is from memory (28 W/mK; Kim 1975 gives about 18). It turned out not to matter for through times (-3 to +15 % between 18 and 56 W/mK).

Files (all in `checks/lid_independent/`): `lidmodel.py` (the model), `runner.py` and `cases.py` (lid cases and sensitivities, `cases_*.json`), `checks.py` (`checks_out.json`), `b_refine.py`, `validate.py` (`validate_out.json`), `compare.py` (section 6 tables), `write_report.py` (builds this file).

