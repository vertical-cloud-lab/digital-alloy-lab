# Thermal FEA summary (CalculiX, axisymmetric, transient)

Every case: the shot (or powder) lands all at once at t = 0 and the run is followed for an hour. Shot: packed bed (60 % dense) at 1050 C, 70 % liquid, k_eff 5 W/m K unless the case says otherwise. Peaks are the hottest node of each part at any of the 180 output times. Seal ratings: FKM 200 C continuous / 230 C short; EPDM 150 / 175 C; FFKM 240 / 325 C. Cases: `analysis/thermal.py` (CASES).

| Case | What lands, where | Joint O-ring max (C) [at s] | Other seal max (C) | TC top max | TC bottom max | Floor/plate max | Glass dT max (K) |
|---|---|---|---|---:|---:|---:|---:|
| B_100_adapter | B': 100 g shot on the puck | 29 [2400] | tri-clamp gasket 35 [1740] | 29 | 107 | 121 |  |
| B_400_adapter | B': 400 g shot on the puck | 40 [1860] | tri-clamp gasket 65 [1170] | 43 | 235 | 260 |  |
| B_816_adapter | B': 816 g shot on the puck (the Nov 13 charge) | 63 [1440] | tri-clamp gasket 129 [810] | 70 | 317 | 344 |  |
| B_816_k2_adapter | B': 816 g, pile k 2 W/m K | 65 [1459] | tri-clamp gasket 133 [870] | 72 | 295 | 318 |  |
| B_816_k20_adapter | B': 816 g, pile k 20 W/m K (fused) | 61 [1590] | tri-clamp gasket 119 [900] | 67 | 342 | 374 |  |
| B_816_puck12_adapter | B': 816 g, 12 mm puck (pile 13 mm lower) | 59 [1620] | tri-clamp gasket 117 [990] | 66 | 399 | 434 |  |
| B_816_adapter_liner105 | B': 816 g, liner 105 mm (not full length) | 60 [1290] | tri-clamp gasket 117 [720] | 66 | 318 | 344 |  |
| B_816_adapter_liner80 | B': 816 g, liner 80 mm (not full length) | 59 [1140] | tri-clamp gasket 114 [630] | 65 | 320 | 347 |  |
| B_816_powder400_adapter | B': 816 g of powder at 400 C (a good run) | 34 [2070] | tri-clamp gasket 48 [1440] | 36 | 86 | 91 |  |
| B_hangup_25_adapter | B': 25 g of shot fused in the bore just under the KF joint | 167 [12] | tri-clamp gasket 60 [240] | 102 | 26 | 26 |  |
| B_hangup_100_adapter | B': 100 g of shot fused in the bore just under the KF joint | 345 [39] | tri-clamp gasket 163 [180] | 354 | 28 | 28 |  |
| B_400 | B (welded upper part, 210 mm cup): 400 g shot on the puck | 35 [810] | tri-clamp gasket 169 [360] | 39 | 241 | 267 |  |
| A_100 | 100 g shot on the puck | 36 [1170] | bottom O-ring 138 [480] | 41 | 107 | 154 |  |
| A_250 | 250 g shot on the puck | 64 [840] | bottom O-ring 215 [630] | 80 | 182 | 234 |  |
| A_400 | 400 g shot on the puck | 108 [690] | bottom O-ring 248 [750] | 140 | 221 | 269 |  |
| A_250_puck60 | 250 g shot, 60 mm puck | 91 [591] | bottom O-ring 148 [990] | 118 | 126 | 160 |  |
| A_400_puck60 | 400 g shot, 60 mm puck | 165 [480] | bottom O-ring 175 [1140] | 221 | 151 | 188 |  |
| C_400 | 400 g shot in the pan, fused quartz | 28 [180] | seal_top 74 [22]; seal_bot 264 [152] | nan | nan | 160 | 131.8 |
| C_816 | 816 g shot in the pan, fused quartz | 32 [300] | seal_top 92 [180]; seal_bot 328 [240] | nan | nan | 217 | 299.7 |
| C_400_boro | 400 g shot in the pan, borosilicate | 28 [180] | seal_top 58 [22]; seal_bot 263 [150] | nan | nan | 160 | 116.4 |
| S_seat_120 | stock cup: 120 g of shot against the EPDM seat (Nov 13) | 49 [180] | seat 1013 [0]; seal_top 48 [720]; seal_bot 28 [180] | nan | nan | nan | 22.1 |
| S_glass_300 | stock cup: 300 g of shot fallen into the glass, against its wall (Nov 13) | 26 [131] | seat 92 [16]; seal_top 56 [10]; seal_bot 412 [0] | nan | nan | nan | 919.3 |

## Largest shot mass before the hottest seal reaches 150 C / 200 C

Linear interpolation between the mass cases (base cases only).

| Design | Seal | to 150 C (g) | to 200 C (g) | cases (mass g, seal peak C) |
|---|---|---|---|---|
| B' (tri-clamp gasket) | gasket | > 816 (largest case run) | > 816 (largest case run) | 100: 35, 400: 65, 816: 129 |
| B' (KF O-ring) | oring | > 816 (largest case run) | > 816 (largest case run) | 100: 29, 400: 40, 816: 63 |
| A (bottom O-ring) | boring | 123 | 221 | 100: 138, 250: 215, 400: 248 |
| C (bottom glass seal) | seal_bot | < 400 | < 400 | 400: 264, 816: 328 |

## When the alarms would sound (s after the metal lands)

Top thermocouple (the adapter's neck) alarm 85 C, bottom 150 C; blank = never within the hour. A's thermocouples are B's alarm spots on A's nipple, for reference.

| Case | top TC >= 85 C | bottom TC >= 150 C | O-ring >= 150 C | O-ring >= 200 C | bottom TC at 60 s | at 1 h |
|---|---:|---:|---:|---:|---:|---:|
| B_400_adapter |  | 166 |  |  | 53.0 | 103.0 |
| B_816_adapter |  | 144 |  |  | 55.0 | 149.0 |
| B_816_k2_adapter |  | 172 |  |  | 50.0 | 152.0 |
| B_816_powder400_adapter |  |  |  |  | 29.0 | 69.0 |
| B_hangup_25_adapter | 17 |  | 2 |  | 25.0 | 26.0 |
| B_hangup_100_adapter | 1 |  | 1 | 3 | 25.0 | 27.0 |
| A_100 |  |  |  |  | 55.0 | 49.0 |
| A_250 |  | 236 |  |  | 70.0 | 74.0 |

## B against B', both 210 mm long (the room Gage measured)

Same pot diameter, puck, liner and gasket. B's welded upper part (KF stub + 102 mm reducer) puts its tri-clamp 134 mm under the KF face and leaves a short pot; the turned adapter of B' puts it 40.5 mm under. B cannot take 816 g at this length (the pile would reach above its gasket), so the two are compared at 400 g. Peak temperatures (C), B / B':

| What lands | KF O-ring | tri-clamp gasket | TC top | TC bottom |
|---|---|---|---|---|
| 400 g shot on the puck | 35 / **40** | 169 / **65** | 39 / **43** | 241 / **235** |

## Liner length in B' (816 g of shot)

The full-length liner (132.5 mm, its top 3 mm under the pot's ferrule face) carries some heat up to the gasket. Shorter liners standing on the puck:

| Liner | tri-clamp gasket max (C) | KF O-ring max (C) | TC top max (C) |
|---|---:|---:|---:|
| full, 132.5 mm | 129 | 63 | 70 |
| 105 mm | 117 | 60 | 66 |
| 80 mm | 114 | 59 | 65 |

All are well inside PTFE (260 C) and FKM (204 C), so the build keeps the full-length liner, which covers the whole pot wall.

B' top alarm at 85 C: 25 g hung up at the KF joint: 17 s; 100 g hung up at the KF joint: 1 s; 816 g of shot on the puck: peak 72 C at most (B_816_k2_adapter), no alarm.

## Checks on the model

- `analysis/verify_axifea.py`: steady film, radiation and surface-flux cases match closed-form answers to 0.001 K; a lumped transient is within 0.8 %.
- Sensitivity of B_816_adapter to the pile's conductivity (2, 5, 20 W/m K), a shorter puck and a shorter liner: see the tables.
- Mesh convergence (checked on the previous iteration of B, welded shut with no liner): a 0.55x finer mesh moved the 816 g O-ring peak from 38.9 to 38.4 C and the 25 g hang-up from 195 to 188 C.
- Not modelled: wall-to-wall radiation and argon convection inside (the pile's radiation is put on the first wall it reaches, all absorbed: conservative for the walls near the pile); the clamp (it would carry heat from the cup's flange to the cooled cone: conservative); the shot arriving over 30-90 s instead of at once (conservative for peaks).
