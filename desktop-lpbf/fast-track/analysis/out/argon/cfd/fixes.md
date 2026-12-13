# Once-through fixes: new gas-sheet cases (issue 426, step 3)

Written by `cfd_fixes.py table`. 2D center-plane cases on PR 397's medium mesh (1500 iterations, the last 500
averaged) unless the case name says 3D (half chamber, coarse mesh, 600 iterations, the last 250 averaged). The first
row is PR 397's own 2D base case. Speeds are the mean and slowest point of the sheet 3 mm over the plate; the target
is 2.5 m/s. PR 397 holds the plate's peak shear under 0.118 Pa, where 63 µm powder lifts; 3D reads it 12-15 %
above 2D.

Convergence: the slot-only cases end with a pressure residual near 3e-4. The cases with a bar end at 0.01-0.05: the
residual falls to about 0.005 by iteration 300 and then climbs to a plateau, because the wake behind the bar sheds.
Their numbers are averages over that plateau. As a check, the 2D bar case at 100 L/min (BAR1_h5_q100: 2.652 / 2.583
m/s, 0.080 Pa) matches PR 397's converged 3D medium-mesh run of the same case (OPT_BAR1: 2.652 / 2.592 m/s, 0.081 Pa,
444k cells).

The two 3D cases (a bar along the flow) end at a pressure residual of 0.008 on the coarse mesh only. The 29 x 8 mm slot
at 45.3 L/min reads 3.25 / 2.74 m/s and 0.112 Pa in 3D against 3.18 / 2.55 m/s and 0.107 Pa in 2D, so the narrow
sheet doesn't spread or fade much over the bar's 112 mm. PR 397's meshes raised the plate's peak 3-5 % from coarse to
fine, so both 3D cases sit at 0.11-0.12 Pa at their run flows: at the lift threshold, with no margin.

| case | plate | what | slot_h_mm | slot_w_mm | argon_L_min | exit_m_s | sheet_mean_3mm_m_s | sheet_min_3mm_m_s | share_ge_2p5_pct | tau_max_plate_Pa | tau_mean_plate_Pa | fume_caught_pct | exit_total_Pa | cells | p_residual |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tol_T3_base (PR 397) | T3 | PR 397's 2D base: the recipe at 100 L/min | 5.0 | 128.0 | 100.0 | 2.6 | 2.489 | 2.257 | 52.0 | 0.0711 | 0.0445 | 100.0 | 5.9 | 8436 | 0.0002984672 |
| T3_h5_q80 | T3 | the recipe at 80 L/min (the 2.0 m/s question) | 5.0 | 128.0 | 80.0 | 2.08 | 2.006 | 1.805 | 0.0 | 0.0513 | 0.0315 | 100.0 | 3.8 | 8436 | 0.0003332626 |
| T3_h5_q88 | T3 | the recipe at 88 L/min (the 2.0 m/s question) | 5.0 | 128.0 | 88.0 | 2.29 | 2.201 | 1.989 | 0.0 | 0.059 | 0.0365 | 100.0 | 4.6 | 8436 | 0.0002993607 |
| T3_h4_q90 | T3 | a 4 mm slot at 90 L/min | 4.0 | 128.0 | 90.0 | 2.93 | 2.521 | 2.246 | 52.9 | 0.0826 | 0.0525 | 100.0 | 7.5 | 8436 | 0.0003552583 |
| T3_h4_q84 | T3 | a 4 mm slot at 84 L/min | 4.0 | 128.0 | 84.0 | 2.73 | 2.362 | 2.1 | 21.6 | 0.0747 | 0.0471 | 100.0 | 6.5 | 8436 | 0.0003473772 |
| T3_h3_q80 | T3 | a 3 mm slot at 80 L/min | 3.0 | 128.0 | 80.0 | 3.47 | 2.422 | 2.212 | 19.6 | 0.1056 | 0.0701 | 100.0 | 10.6 | 8340 | 0.0003908376 |
| T3_h3_q72 | T3 | a 3 mm slot at 72 L/min | 3.0 | 128.0 | 72.0 | 3.12 | 2.198 | 1.998 | 0.0 | 0.0899 | 0.0591 | 100.0 | 8.6 | 8340 | 0.0003722778 |
| T3_h3_q64 | T3 | a 3 mm slot at 64 L/min | 3.0 | 128.0 | 64.0 | 2.78 | 1.972 | 1.781 | 0.0 | 0.0753 | 0.0489 | 100.0 | 6.9 | 8340 | 0.000345653 |
| T3_h2_q66 | T3 | a 2 mm slot at 66 L/min | 2.0 | 128.0 | 66.0 | 4.3 | 2.176 | 1.763 | 0.0 | 0.1481 | 0.0982 | 100.0 | 16.2 | 8436 | 0.0004846541 |
| T3_h2_q58 | T3 | a 2 mm slot at 58 L/min | 2.0 | 128.0 | 58.0 | 3.78 | 1.939 | 1.567 | 0.0 | 0.1192 | 0.0785 | 100.0 | 12.6 | 8436 | 0.0003832475 |
| T3_h2_q50 | T3 | a 2 mm slot at 50 L/min | 2.0 | 128.0 | 50.0 | 3.26 | 1.692 | 1.382 | 0.0 | 0.0945 | 0.061 | 100.0 | 9.4 | 8436 | 0.0004008903 |
| BAR1_h5_q100 | BAR1 | one bar across the flow, a 5 mm slot at 100 L/min | 5.0 | 128.0 | 100.0 | 2.6 | 2.652 | 2.583 | 100.0 | 0.08 | 0.0509 | 100.0 | 6.1 | 6140 | 0.03835273 |
| BAR1_h5_q75 | BAR1 | one bar across the flow, a 5 mm slot at 75 L/min | 5.0 | 128.0 | 75.0 | 1.95 | 2.001 | 1.95 | 0.0 | 0.052 | 0.0335 | 100.0 | 3.5 | 6140 | 0.03895725 |
| BAR1_h5_q60 | BAR1 | one bar across the flow, a 5 mm slot at 60 L/min | 5.0 | 128.0 | 60.0 | 1.56 | 1.608 | 1.563 | 0.0 | 0.0373 | 0.0243 | 100.0 | 2.3 | 6140 | 0.04039647 |
| BAR1_h3_q60 | BAR1 | one bar across the flow, a 3 mm slot at 60 L/min | 3.0 | 128.0 | 60.0 | 2.6 | 2.007 | 2.001 | 0.0 | 0.0793 | 0.0498 | 100.0 | 6.3 | 6072 | 0.04706778 |
| BAR1_h3_q50 | BAR1 | one bar across the flow, a 3 mm slot at 50 L/min | 3.0 | 128.0 | 50.0 | 2.17 | 1.707 | 1.701 | 0.0 | 0.0604 | 0.0381 | 100.0 | 4.4 | 6072 | 0.0500234 |
| BAR1_h3_q42 | BAR1 | one bar across the flow, a 3 mm slot at 42 L/min | 3.0 | 128.0 | 42.0 | 1.82 | 1.462 | 1.458 | 0.0 | 0.0464 | 0.0296 | 100.0 | 3.2 | 6072 | 0.04488462 |
| BAR1_h2_q46 | BAR1 | one bar across the flow, a 2 mm slot at 46 L/min | 2.0 | 128.0 | 46.0 | 2.99 | 1.571 | 1.346 | 0.0 | 0.0952 | 0.0651 | 100.0 | 8.3 | 6140 | 0.03642735 |
| BAR1_h2_q38 | BAR1 | one bar across the flow, a 2 mm slot at 38 L/min | 2.0 | 128.0 | 38.0 | 2.47 | 1.333 | 1.142 | 0.0 | 0.0713 | 0.0485 | 100.0 | 5.7 | 6140 | 0.04372246 |
| BAR1_h2_q32 | BAR1 | one bar across the flow, a 2 mm slot at 32 L/min | 2.0 | 128.0 | 32.0 | 2.08 | 1.374 | 1.115 | 0.0 | 0.0741 | 0.0418 | 100.0 | 4.3 | 6140 | 0.00026992 |
| BAR1L_h5_q22.7 | BAR1L | one bar along the flow, a 29 x 5 mm slot at 22.7 L/min | 5.0 | 29.0 | 22.7 | 2.61 | 2.241 | 1.578 | 17.4 | 0.0631 | 0.0382 | 100.0 | 5.5 | 12946 | 0.0110723 |
| BAR1L_h5_q34 | BAR1L | one bar along the flow, a 29 x 5 mm slot at 34 L/min | 5.0 | 29.0 | 34.0 | 3.91 | 3.343 | 2.494 | 99.6 | 0.1115 | 0.0764 | 100.0 | 11.8 | 12946 | 0.01002926 |
| BAR1L_h5_q45.3 | BAR1L | one bar along the flow, a 29 x 5 mm slot at 45.3 L/min | 5.0 | 29.0 | 45.3 | 5.21 | 4.434 | 3.388 | 100.0 | 0.1758 | 0.1272 | 100.0 | 20.4 | 12946 | 0.009258286 |
| BAR1L_h8_q34 | BAR1L | one bar along the flow, a 29 x 8 mm slot at 34 L/min | 8.0 | 29.0 | 34.0 | 2.44 | 2.373 | 1.815 | 32.1 | 0.0705 | 0.0365 | 100.0 | 4.8 | 14586 | 0.02046191 |
| BAR1L_h8_q45.3 | BAR1L | one bar along the flow, a 29 x 8 mm slot at 45.3 L/min | 8.0 | 29.0 | 45.3 | 3.25 | 3.18 | 2.554 | 100.0 | 0.107 | 0.0597 | 100.0 | 8.3 | 14586 | 0.02240251 |
| BAR1L3D_w29_h8_q45.3 | BAR1L | one bar along the flow, 29 x 8 mm slot, 45.3 L/min, 3D coarse | 8.0 | 29.0 | 45.3 | 3.25 | 3.253 | 2.744 | 100.0 | 0.1122 | 0.0661 | 100.0 | 9.5 | 259180 | 0.007898182 |
| BAR1L3D_w40_h8_q60 | BAR1L | one bar along the flow, 40 x 8 mm slot, 60 L/min, 3D coarse | 8.0 | 40.0 | 60.0 | 3.13 | 3.139 | 2.643 | 100.0 | 0.1056 | 0.0605 | 100.0 | 8.8 | 274704 | 0.008399801 |
