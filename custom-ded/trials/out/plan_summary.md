# Plan summary (written by plan.py; do not edit by hand)

## 1. Model thresholds at 25 C (delivered W; base = liquid-pool absorptance; band = 0.44-0.76 x base)

| Machine | Alloy | v (mm/s) | feed (g/min) | layer (mm) | plate fusion | plate band | wall fusion | wall band | plate, powder-assisted |
|---|---|---|---|---|---|---|---|---|---|
| CuDED-1 ref | NAB | 5 |  | 0.50 | 1496 | 658-1137 | 515 | 226-391 | 816 |
| CuDED-1 ref | NAB | 10 |  | 0.50 | 1611 | 709-1224 | 677 | 298-515 | 879 |
| CuDED-1 ref | CuNi90 | 5 |  | 0.50 | 1342 | 590-1020 | 482 | 212-366 | 767 |
| CuDED-1 ref | CuNi90 | 10 |  | 0.50 | 1460 | 642-1109 | 642 | 283-488 | 834 |
| X2 | NAB | 5 | 1.47 | 0.40 | 1798 | 791-1366 | 596 | 262-453 | 981 |
| X2 | NAB | 5 | 2.57 | 0.70 | 1835 | 808-1395 | 691 | 304-525 | 1001 |
| X2 | NAB | 10 | 2.93 | 0.40 | 1937 | 852-1472 | 774 | 340-588 | 1057 |
| X2 | NAB | 10 | 5.13 | 0.70 | 2013 | 886-1530 | 937 | 412-712 | 1098 |
| X2 | NAB | 15 | 4.4 | 0.40 | 2076 | 913-1578 | 927 | 408-704 | 1132 |
| X2 | NAB | 15 | 7.7 | 0.70 | 2190 | 963-1664 | 1156 | 509-878 | 1194 |
| X2 | CuNi90 | 5 | 1.72 | 0.40 | 1613 | 710-1226 | 556 | 245-423 | 921 |
| X2 | CuNi90 | 5 | 3.0 | 0.70 | 1651 | 727-1255 | 651 | 286-495 | 944 |
| X2 | CuNi90 | 10 | 3.43 | 0.40 | 1756 | 773-1335 | 731 | 322-556 | 1004 |
| X2 | CuNi90 | 10 | 6.01 | 0.70 | 1834 | 807-1394 | 895 | 394-680 | 1048 |
| X2 | CuNi90 | 15 | 5.15 | 0.40 | 1899 | 836-1443 | 883 | 389-671 | 1085 |
| X2 | CuNi90 | 15 | 9.01 | 0.70 | 2015 | 887-1532 | 1114 | 490-847 | 1152 |
| MX | NAB | 5 | 0.18 | 0.12 | 740 | 326-562 | 178 | 78-135 | 404 |
| MX | NAB | 5 | 0.31 | 0.20 | 744 | 327-566 | 194 | 85-147 | 406 |
| MX | NAB | 10 | 0.37 | 0.12 | 763 | 336-580 | 214 | 94-163 | 416 |
| MX | NAB | 10 | 0.61 | 0.20 | 772 | 339-586 | 238 | 105-181 | 421 |
| MX | NAB | 15 | 0.55 | 0.12 | 786 | 346-598 | 243 | 107-184 | 429 |
| MX | NAB | 15 | 0.92 | 0.20 | 799 | 352-607 | 275 | 121-209 | 436 |
| MX | CuNi90 | 5 | 0.21 | 0.12 | 659 | 290-501 | 164 | 72-125 | 376 |
| MX | CuNi90 | 5 | 0.36 | 0.20 | 663 | 292-504 | 179 | 79-136 | 379 |
| MX | CuNi90 | 10 | 0.43 | 0.12 | 683 | 300-519 | 199 | 87-151 | 390 |
| MX | CuNi90 | 10 | 0.72 | 0.20 | 691 | 304-525 | 222 | 98-169 | 395 |
| MX | CuNi90 | 15 | 0.64 | 0.12 | 707 | 311-537 | 226 | 100-172 | 404 |
| MX | CuNi90 | 15 | 1.07 | 0.20 | 720 | 317-547 | 258 | 114-196 | 411 |
| X2 gradient | CuNi70 | 5 | 1.72 | 0.40 | 1270 | 559-965 | 471 | 207-358 | 735 |
| X2 gradient | CuNi_25 | 5 | 1.72 | 0.40 | 1281 | 564-974 | 474 | 208-360 | 739 |
| X2 gradient | CuNi_20 | 5 | 1.72 | 0.40 | 1402 | 617-1065 | 504 | 222-383 | 806 |
| X2 gradient | CuNi_15 | 5 | 1.72 | 0.40 | 1601 | 704-1217 | 554 | 244-421 | 918 |
| X2 gradient | CuNi90 | 5 | 1.72 | 0.40 | 1613 | 710-1226 | 556 | 245-423 | 921 |
| X2 gradient | CuNi_7.5 | 5 | 1.72 | 0.40 | 2396 | 1054-1821 | 750 | 330-570 | 1331 |
| X2 gradient | CuNi_5 | 5 | 1.72 | 0.40 | 3102 | 1365-2358 | 919 | 404-698 | 1670 |
| X2 gradient | CuNi_2.5 | 5 | 1.72 | 0.40 | 4485 | 1973-3408 | 1229 | 541-934 | 2332 |
| X2 gradient | Cu | 5 | 1.72 | 0.40 | 8518 | 3748-6473 | 2048 | 901-1556 | 4259 |
| X2, 2 mm spot (sensitivity) | NAB | 10 | 4.89 | 0.40 | 3425 | 1507-2603 | 1400 | 616-1064 | 1868 |
| X2, 2 mm spot (sensitivity) | CuNi90 | 10 | 5.72 | 0.40 | 3130 | 1377-2379 | 1326 | 584-1008 | 1788 |

## 1b. Transfer factors: CuDED-1 power = factor x the power measured on each machine (model, 25 C)

| Machine | Alloy | v (mm/s) | plate factor | one-bead wall factor |
|---|---|---|---|---|
| X2 | NAB | 5 | 0.83 | 0.86 |
| X2 | NAB | 10 | 0.83 | 0.88 |
| X2 | CuNi90 | 5 | 0.83 | 0.87 |
| X2 | CuNi90 | 10 | 0.83 | 0.88 |
| MX | NAB | 5 | 2.02 | 2.89 |
| MX | NAB | 10 | 2.11 | 3.16 |
| MX | CuNi90 | 5 | 2.04 | 2.94 |
| MX | CuNi90 | 10 | 2.14 | 3.24 |

## 1c. Sensitivity: the X2 with a 2 mm spot instead of 1.2 mm (model, 10 mm/s, 0.4 mm layer)

| Alloy | Plate | plate fusion, 1.2 mm | plate fusion, 2 mm | ratio | wall fusion, 1.2 mm | wall fusion, 2 mm | ratio |
|---|---|---|---|---|---|---|---|
| NAB | 25 C | 1937 | 3425 | 1.77 | 774 | 1400 | 1.81 |
| NAB | 400 C | 1402 | 2468 | 1.76 | 553 | 998 | 1.81 |
| CuNi90 | 25 C | 1756 | 3130 | 1.78 | 731 | 1326 | 1.81 |
| CuNi90 | 400 C | 1300 | 2308 | 1.78 | 538 | 974 | 1.81 |

## 2. 400 C plate (if a heater is available), low layer

| Machine | Alloy | v (mm/s) | plate fusion | plate band | ratio to 25 C |
|---|---|---|---|---|---|
| X2 | NAB | 5 | 1304 | 574-991 | 0.73 |
| X2 | NAB | 10 | 1402 | 617-1066 | 0.72 |
| X2 | NAB | 15 | 1500 | 660-1140 | 0.72 |
| X2 | CuNi90 | 5 | 1195 | 526-908 | 0.74 |
| X2 | CuNi90 | 10 | 1300 | 572-988 | 0.74 |
| X2 | CuNi90 | 15 | 1405 | 618-1068 | 0.74 |
| MX | NAB | 5 | 537 | 236-408 | 0.73 |
| MX | NAB | 10 | 554 | 244-421 | 0.73 |
| MX | NAB | 15 | 570 | 251-433 | 0.72 |
| MX | CuNi90 | 5 | 488 | 215-371 | 0.74 |
| MX | CuNi90 | 10 | 505 | 222-384 | 0.74 |
| MX | CuNi90 | 15 | 523 | 230-397 | 0.74 |
| X2, 2 mm spot (sensitivity) | NAB | 10 | 2468 | 1086-1876 | 0.72 |
| X2, 2 mm spot (sensitivity) | CuNi90 | 10 | 2308 | 1016-1754 | 0.74 |

## 3. Gradient steps on a cold one-bead wall, X2, 5 mm/s (model; intermediate steps estimated)

| wt% Ni | wall fusion (base) | band | planned power | where 1 kW sits in the band |
|---|---|---|---|---|
| 30 | 471 | 207-358 | 350 | above it |
| 25 | 474 | 208-360 | 350 | above it |
| 20 | 504 | 222-383 | 400 | above it |
| 15 | 554 | 244-421 | 400 | above it |
| 10 | 556 | 245-423 | 400 | above it |
| 7.5 | 750 | 330-570 | 550 | above it |
| 5 | 919 | 404-698 | 700 | above it |
| 2.5 | 1229 | 541-934 | 950 | above it |
| 0 | 2048 | 901-1556 | 1000 | 15 % of the way up |

## 4. Matrix by block

| Site | Machine | Feedstock | Block | Plan | Specimens | Beam or arc min | Machine min (estimate) |
|---|---|---|---|---|---|---|---|
| Mines | X2 | NAB | single tracks | base | 36 | 3 | 46 |
| Mines | X2 | NAB | single tracks, 400 C plate | option | 18 | 2 | 35 |
| Mines | X2 | NAB | single tracks, fine ladder | base | 5 | 0 | 11 |
| Mines | X2 | NAB | single tracks, tilted | base | 6 | 0 | 28 |
| Mines | X2 | NAB | one-bead walls | base | 4 | 6 | 53 |
| Mines | X2 | NAB | wall | base | 1 | 55 | 93 |
| Mines | X2 | NAB | density cubes | base | 4 | 21 | 70 |
| Mines | X2 | CuNi | single tracks | base | 36 | 3 | 46 |
| Mines | X2 | CuNi | single tracks, 400 C plate | option | 18 | 2 | 35 |
| Mines | X2 | CuNi | single tracks, fine ladder | base | 5 | 0 | 11 |
| Mines | X2 | CuNi | single tracks, tilted | base | 6 | 0 | 28 |
| Mines | X2 | CuNi | one-bead walls | base | 4 | 6 | 53 |
| Mines | X2 | CuNi | wall | base | 1 | 64 | 104 |
| Mines | X2 | CuNi | wall, local shielding | option | 1 | 64 | 104 |
| Mines | X2 | CuNi | density cubes | base | 4 | 25 | 75 |
| Utah | MX | NAB | single tracks | base | 48 | 3 | 38 |
| Utah | MX | NAB | single tracks, 400 C plate | option | 24 | 2 | 26 |
| Utah | MX | NAB | single tracks, fine ladder | base | 5 | 0 | 11 |
| Utah | MX | NAB | single tracks, tilted | base | 6 | 0 | 18 |
| Utah | MX | NAB | one-bead walls | base | 4 | 8 | 65 |
| Utah | MX | NAB | wall | base | 1 | 50 | 84 |
| Utah | MX | NAB | wall, full size (optional) | option | 1 | 600 | 737 |
| Utah | MX | NAB | density cubes | base | 3 | 54 | 114 |
| Utah | MX | CuNi | single tracks | base | 48 | 3 | 38 |
| Utah | MX | CuNi | single tracks, 400 C plate | option | 24 | 2 | 26 |
| Utah | MX | CuNi | single tracks, fine ladder | base | 5 | 0 | 11 |
| Utah | MX | CuNi | single tracks, tilted | base | 6 | 0 | 18 |
| Utah | MX | CuNi | one-bead walls | base | 4 | 8 | 65 |
| Utah | MX | CuNi | wall | base | 1 | 50 | 84 |
| Utah | MX | CuNi | wall, full size (optional) | option | 1 | 600 | 737 |
| Utah | MX | CuNi | density cubes | base | 3 | 54 | 114 |
| Mines | X2 | Cu + C71500 | two-feeder Cu-Ni gradient | base | 9 | 27 | 94 |
| Mines | X2 | CuNi | feeder run-down | base | 1 | 0 | 57 |
| Mines | CMT | ERCuNiAl | beads on plate | base | 9 | 2 | 49 |
| Mines | CMT | ERCuNiAl | beads, torch angle | base | 2 | 1 | 27 |
| Mines | CMT | ERCuNiAl | wall | base | 2 | 11 | 95 |
| Mines or BYU | TIG | Cu9999 | beads in the tent | base | 3 | 2 | 61 |
| Mines or BYU | TIG | Cu9999 | wall | base | 2 | 71 | 180 |
| Mines or BYU | TIG | Cu9999 | wall, local shielding | base | 1 | 41 | 110 |

Machine hours by site and plan: Mines X2 base 12.8 h; Mines X2 option 2.9 h; Utah MX base 11.0 h; Utah MX option 25.4 h; Mines CMT base 2.9 h; Mines or BYU TIG base 5.8 h

## 5. Powder and wire by block (g)

| Site | Machine | Feedstock | Block | Plan | Specimens | Deposit | Used at 30 % | 50 % | 70 % |
|---|---|---|---|---|---|---|---|---|---|
| Mines | X2 | NAB | single tracks | base | 36 | 5 | 58 | 58 | 58 |
| Mines | X2 | NAB | single tracks, 400 C plate | option | 18 | 2 | 21 | 21 | 21 |
| Mines | X2 | NAB | single tracks, fine ladder | base | 5 | 0 | 7 | 7 | 7 |
| Mines | X2 | NAB | single tracks, tilted | base | 6 | 1 | 7 | 7 | 7 |
| Mines | X2 | NAB | one-bead walls | base | 4 | 9 | 35 | 24 | 18 |
| Mines | X2 | NAB | wall | base | 1 | 138 | 468 | 285 | 206 |
| Mines | X2 | NAB | density cubes | base | 4 | 53 | 195 | 124 | 94 |
| Mines | X2 | CuNi | single tracks | base | 36 | 6 | 68 | 68 | 68 |
| Mines | X2 | CuNi | single tracks, 400 C plate | option | 18 | 2 | 25 | 25 | 25 |
| Mines | X2 | CuNi | single tracks, fine ladder | base | 5 | 1 | 8 | 8 | 8 |
| Mines | X2 | CuNi | single tracks, tilted | base | 6 | 1 | 8 | 8 | 8 |
| Mines | X2 | CuNi | one-bead walls | base | 4 | 10 | 41 | 27 | 22 |
| Mines | X2 | CuNi | wall | base | 1 | 161 | 546 | 332 | 240 |
| Mines | X2 | CuNi | wall, local shielding | option | 1 | 161 | 546 | 332 | 240 |
| Mines | X2 | CuNi | density cubes | base | 4 | 62 | 224 | 142 | 107 |
| Utah | MX | NAB | single tracks | base | 48 | 1 | 7 | 7 | 7 |
| Utah | MX | NAB | single tracks, 400 C plate | option | 24 | 0 | 3 | 3 | 3 |
| Utah | MX | NAB | single tracks, fine ladder | base | 5 | 0 | 1 | 1 | 1 |
| Utah | MX | NAB | single tracks, tilted | base | 6 | 0 | 1 | 1 | 1 |
| Utah | MX | NAB | one-bead walls | base | 4 | 2 | 6 | 4 | 3 |
| Utah | MX | NAB | wall | base | 1 | 12 | 39 | 24 | 17 |
| Utah | MX | NAB | wall, full size (optional) | option | 1 | 138 | 459 | 276 | 197 |
| Utah | MX | NAB | density cubes | base | 3 | 12 | 41 | 25 | 18 |
| Utah | MX | CuNi | single tracks | base | 48 | 1 | 8 | 8 | 8 |
| Utah | MX | CuNi | single tracks, 400 C plate | option | 24 | 0 | 3 | 3 | 3 |
| Utah | MX | CuNi | single tracks, fine ladder | base | 5 | 0 | 1 | 1 | 1 |
| Utah | MX | CuNi | single tracks, tilted | base | 6 | 0 | 1 | 1 | 1 |
| Utah | MX | CuNi | one-bead walls | base | 4 | 2 | 7 | 4 | 3 |
| Utah | MX | CuNi | wall | base | 1 | 13 | 46 | 28 | 20 |
| Utah | MX | CuNi | wall, full size (optional) | option | 1 | 161 | 537 | 323 | 231 |
| Utah | MX | CuNi | density cubes | base | 3 | 14 | 48 | 30 | 22 |
| Mines | X2 | Cu + C71500 | two-feeder Cu-Ni gradient | base | 9 | 23 | 81 | 50 | 36 |
| Mines | CMT | ERCuNiAl | beads on plate | base | 9 | 130 | 130 | 130 | 130 |
| Mines | CMT | ERCuNiAl | beads, torch angle | base | 2 | 40 | 40 | 40 | 40 |
| Mines | CMT | ERCuNiAl | wall | base | 2 | 636 | 668 | 668 | 668 |
| Mines or BYU | TIG | Cu9999 | beads in the tent | base | 3 | 23 | 23 | 23 | 23 |
| Mines or BYU | TIG | Cu9999 | wall | base | 2 | 627 | 658 | 658 | 658 |
| Mines or BYU | TIG | Cu9999 | wall, local shielding | base | 1 | 358 | 376 | 376 | 376 |

## 6. Each site's need against its lot (g; catchment 30 / 50 / 70 %)

| Site | Feedstock | Scope | Used | On hand needed | Lot | Fits at 50 % | at 30 % |
|---|---|---|---|---|---|---|---|
| Mines (X2) | NAB | base | 770 / 505 / 391 | 2000 / 2000 / 2000 | 2000 | yes | yes |
| Mines (X2) | NAB | with options | 792 / 526 / 412 | 2000 / 2000 / 2000 | 2000 | yes | yes |
| Mines (X2) | CuNi | base | 896 / 585 / 452 | 2000 / 2000 / 2000 | 2000 | yes | yes |
| Mines (X2) | CuNi | with options | 1467 / 942 / 717 | 2000 / 2000 / 2000 | 2000 | yes | yes |
| Utah (MX) | NAB | base | 94 / 62 / 47 | 124 / 92 / 77 | 500 | yes | yes |
| Utah (MX) | NAB | with options | 556 / 340 / 247 | 586 / 370 / 277 | 500 | yes | no |
| Utah (MX) | CuNi | base | 111 / 72 / 56 | 141 / 102 / 86 | 500 | yes | yes |
| Utah (MX) | CuNi | with options | 651 / 398 / 289 | 681 / 428 / 319 | 500 | yes | no |
| Mines (X2) | Cu | base | 40 / 25 / 18 | 2000 / 2000 / 2000 | 2000 | yes | yes |
| Mines (X2) | Cu | with options | 40 / 25 / 18 | 2000 / 2000 / 2000 | 2000 | yes | yes |
| Mines (X2) | C71500 | base | 40 / 25 / 18 | 2000 / 2000 / 2000 | 2000 | yes | yes |
| Mines (X2) | C71500 | with options | 40 / 25 / 18 | 2000 / 2000 / 2000 | 2000 | yes | yes |
| Mines (CMT) | ERCuNiAl | base | 838 / 838 / 838 | 1047 / 1047 / 1047 |  |  |  |
| Mines (CMT) | ERCuNiAl | with options | 838 / 838 / 838 | 1047 / 1047 / 1047 |  |  |  |
| Mines or BYU (TIG) | Cu9999 | base | 1057 / 1057 / 1057 | 1321 / 1321 / 1321 |  |  |  |
| Mines or BYU (TIG) | Cu9999 | with options | 1057 / 1057 / 1057 | 1321 / 1321 / 1321 |  |  |  |

## 7. Feedstock totals (on hand needed, g) and what to buy or make

| Feedstock | Scope | At 30 / 50 / 70 % | Lab has | Short at 50 % | Action |
|---|---|---|---|---|---|
| NAB | base | 2124 / 2092 / 2077 | 703 | 1389 | atomize 3 more runs of about 1.08 kg (682 g of 45-150 um powder each at the Oct 27 yield), or none if the X2 can run from a small charge (summary section 8) |
| NAB | with options | 2586 / 2370 / 2277 | 703 | 1667 | atomize 3 more runs of about 1.08 kg (682 g of 45-150 um powder each at the Oct 27 yield), or none if the X2 can run from a small charge (summary section 8) |
| CuNi | base | 2141 / 2102 / 2086 | 0 | 2102 | buy 2.5 kg |
| CuNi | with options | 2681 / 2428 / 2319 | 0 | 2428 | buy 2.5 kg |
| Cu | base | 2000 / 2000 / 2000 | 0 | 2000 | buy 2.0 kg |
| Cu | with options | 2000 / 2000 / 2000 | 0 | 2000 | buy 2.0 kg |
| C71500 | base | 2000 / 2000 / 2000 | 0 | 2000 | buy 2.0 kg |
| C71500 | with options | 2000 / 2000 / 2000 | 0 | 2000 | buy 2.0 kg |
| ERCuNiAl | base | 1047 / 1047 / 1047 | 0 | 1047 | buy one spool: the smallest 1.2 mm ERCuNiAl spool found is 30 lb (13.6 kg) (Zoro listing, search snippet, not verified), or use Mines' stock (question M8) |
| ERCuNiAl | with options | 1047 / 1047 / 1047 | 0 | 1047 | buy one spool: the smallest 1.2 mm ERCuNiAl spool found is 30 lb (13.6 kg) (Zoro listing, search snippet, not verified), or use Mines' stock (question M8) |
| Cu9999 | base | 1321 / 1321 / 1321 | 0 | 1321 | buy 2 kg of 1.0 mm oxygen-free C10100 wire (about 284 m, model) |
| Cu9999 | with options | 1321 / 1321 / 1321 | 0 | 1321 | buy 2 kg of 1.0 mm oxygen-free C10100 wire (about 284 m, model) |

## 8. NAB if the X2 can run from a small charge (heel 100 g, estimate) instead of a 2 kg fill

| Catchment | X2 used + heel | Utah on hand | Total | Lab has | Covered? |
|---|---|---|---|---|---|
| 30% | 870 | 124 | 994 | 703 | no |
| 50% | 605 | 92 | 697 | 703 | yes |
| 70% | 491 | 77 | 568 | 703 | yes |

## 9. Eddy-current skin depth (model: delta = 503 sqrt(rho / f), rho from %IACS in ../sim/meltpool/materials.py)

| Alloy | %IACS | delta at 60 kHz (mm) | 3 x delta at 60 kHz | delta at 960 kHz | 3 x delta at 960 kHz |
|---|---|---|---|---|---|
| Cu (99.99 %) | 101 | 0.27 | 0.8 | 0.07 | 0.2 |
| CuNi 90/10 | 9.07 | 0.90 | 2.7 | 0.22 | 0.7 |
| NAB | 8.02 | 0.95 | 2.9 | 0.24 | 0.7 |
| CuNi 70/30 | 4.6 | 1.26 | 3.8 | 0.31 | 0.9 |

## 10. Decision thresholds: the effective absorptance CuDED-1 needs, and what the X2 and MX would show (model; process power = 1.3 x fusion; 900 W or 1,350 W at the work for a 1 or 1.5 kW laser, estimate)

| Alloy | v (mm/s) | Case | Laser | CuDED-1 fusion at base A (W) | eta needed | published band | where | X2 threshold at or below (W) | MX threshold at or below (W) |
|---|---|---|---|---|---|---|---|---|---|
| NAB | 5 | plate, 25 C | 1 kW | 1496 | 0.39 | 0.237-0.409 | 88 % up the band | 832 | 342 |
| NAB | 5 | plate, 25 C | 1.5 kW | 1496 | 0.26 | 0.237-0.409 | 13 % up the band | 1248 | 514 |
| NAB | 5 | plate, 400 C | 1 kW | 1087 | 0.28 | 0.237-0.409 | 27 % up the band | 831 | 342 |
| NAB | 5 | plate, 400 C | 1.5 kW | 1087 | 0.19 | 0.237-0.409 | below the band | 1246 | 514 |
| NAB | 5 | wall, 25 C | 1 kW | 515 | 0.13 | 0.237-0.409 | below the band | 802 | 240 |
| NAB | 5 | wall, 25 C | 1.5 kW | 515 | 0.09 | 0.237-0.409 | below the band | 1202 | 360 |
| NAB | 10 | plate, 25 C | 1 kW | 1611 | 0.42 | 0.237-0.409 | above the band | 833 | 328 |
| NAB | 10 | plate, 25 C | 1.5 kW | 1611 | 0.28 | 0.237-0.409 | 25 % up the band | 1249 | 492 |
| NAB | 10 | plate, 400 C | 1 kW | 1168 | 0.30 | 0.237-0.409 | 39 % up the band | 831 | 328 |
| NAB | 10 | plate, 400 C | 1.5 kW | 1168 | 0.20 | 0.237-0.409 | below the band | 1246 | 492 |
| NAB | 10 | wall, 25 C | 1 kW | 677 | 0.18 | 0.237-0.409 | below the band | 791 | 219 |
| NAB | 10 | wall, 25 C | 1.5 kW | 677 | 0.12 | 0.237-0.409 | below the band | 1186 | 328 |
| CuNi90 | 5 | plate, 25 C | 1 kW | 1342 | 0.39 | 0.263-0.455 | 65 % up the band | 832 | 340 |
| CuNi90 | 5 | plate, 25 C | 1.5 kW | 1342 | 0.26 | 0.263-0.455 | below the band | 1248 | 510 |
| CuNi90 | 5 | plate, 400 C | 1 kW | 995 | 0.29 | 0.263-0.455 | 13 % up the band | 831 | 340 |
| CuNi90 | 5 | plate, 400 C | 1.5 kW | 995 | 0.19 | 0.263-0.455 | below the band | 1247 | 509 |
| CuNi90 | 5 | wall, 25 C | 1 kW | 482 | 0.14 | 0.263-0.455 | below the band | 800 | 236 |
| CuNi90 | 5 | wall, 25 C | 1.5 kW | 482 | 0.09 | 0.263-0.455 | below the band | 1199 | 353 |
| CuNi90 | 10 | plate, 25 C | 1 kW | 1460 | 0.42 | 0.263-0.455 | 83 % up the band | 833 | 324 |
| CuNi90 | 10 | plate, 25 C | 1.5 kW | 1460 | 0.28 | 0.263-0.455 | 9 % up the band | 1250 | 486 |
| CuNi90 | 10 | plate, 400 C | 1 kW | 1082 | 0.31 | 0.263-0.455 | 26 % up the band | 831 | 323 |
| CuNi90 | 10 | plate, 400 C | 1.5 kW | 1082 | 0.21 | 0.263-0.455 | below the band | 1247 | 485 |
| CuNi90 | 10 | wall, 25 C | 1 kW | 642 | 0.19 | 0.263-0.455 | below the band | 788 | 214 |
| CuNi90 | 10 | wall, 25 C | 1.5 kW | 642 | 0.12 | 0.263-0.455 | below the band | 1182 | 321 |

## 11a. Prior odds of each laser outcome (model; uniform over the published band, an assumption)

| Alloy | v (mm/s) | Case | P(1 kW suffices) | P(1.5 kW suffices) |
|---|---|---|---|---|
| NAB | 5 | plate, 25 C | 7% | 80% |
| NAB | 5 | plate, 400 C | 61% | 100% |
| NAB | 5 | wall, 25 C | 100% | 100% |
| NAB | 10 | plate, 25 C | 0% | 64% |
| NAB | 10 | plate, 400 C | 48% | 100% |
| NAB | 10 | wall, 25 C | 100% | 100% |
| CuNi90 | 5 | plate, 25 C | 24% | 100% |
| CuNi90 | 5 | plate, 400 C | 80% | 100% |
| CuNi90 | 5 | wall, 25 C | 100% | 100% |
| CuNi90 | 10 | plate, 25 C | 11% | 85% |
| CuNi90 | 10 | plate, 400 C | 62% | 100% |
| CuNi90 | 10 | wall, 25 C | 100% | 100% |

## 11b. Can each machine see the threshold? (model; same prior)

| Machine | Alloy | v (mm/s) | Case | P(threshold above the machine's maximum) | eta resolution, coarse ladder | fine ladder |
|---|---|---|---|---|---|---|
| X2 | NAB | 5 | plate, 25 C | 64% | +-5% | +-1% |
| X2 | NAB | 5 | plate, 400 C | 0% | +-6% | n/a |
| X2 | NAB | 5 | wall, 25 C | 0% | +-12% | n/a |
| X2 | NAB | 10 | plate, 25 C | 76% | +-5% | +-1% |
| X2 | NAB | 10 | plate, 400 C | 15% | +-6% | n/a |
| X2 | NAB | 10 | wall, 25 C | 0% | +-12% | n/a |
| X2 | CuNi90 | 5 | plate, 25 C | 44% | +-5% | +-1% |
| X2 | CuNi90 | 5 | plate, 400 C | 0% | +-7% | n/a |
| X2 | CuNi90 | 5 | wall, 25 C | 0% | +-12% | n/a |
| X2 | CuNi90 | 10 | plate, 25 C | 60% | +-5% | +-1% |
| X2 | CuNi90 | 10 | plate, 400 C | 0% | +-6% | n/a |
| X2 | CuNi90 | 10 | wall, 25 C | 0% | +-12% | n/a |
| MX | NAB | 5 | plate, 25 C | 26% | +-6% | +-1% |
| MX | NAB | 5 | plate, 400 C | 0% | +-8% | n/a |
| MX | NAB | 5 | wall, 25 C | 0% | +-12% | n/a |
| MX | NAB | 10 | plate, 25 C | 33% | +-5% | +-1% |
| MX | NAB | 10 | plate, 400 C | 0% | +-8% | n/a |
| MX | NAB | 10 | wall, 25 C | 0% | +-12% | n/a |
| MX | CuNi90 | 5 | plate, 25 C | 0% | +-6% | +-1% |
| MX | CuNi90 | 5 | plate, 400 C | 0% | +-9% | n/a |
| MX | CuNi90 | 5 | wall, 25 C | 0% | +-12% | n/a |
| MX | CuNi90 | 10 | plate, 25 C | 9% | +-6% | +-1% |
| MX | CuNi90 | 10 | plate, 400 C | 0% | +-8% | n/a |
| MX | CuNi90 | 10 | wall, 25 C | 0% | +-12% | n/a |

## 12. Substrate and fixture stock (estimate; pieces and kg, base / with options)

| Material | Thickness (mm) | Pieces | kg |
|---|---|---|---|
| NAB plate (C63000, or the nearest stocked Al bronze) | 12 | 6 / 7 | 2.7 / 3.2 |
| CuNi 90/10 plate (C70600) | 12 | 7 / 9 | 3.8 / 4.8 |
| NAB plate (C63000, or the nearest stocked Al bronze) | 10 | 4 / 6 | 0.8 / 1.4 |
| CuNi 90/10 plate (C70600) | 10 | 4 / 6 | 1.0 / 1.7 |
| mild steel plate (A36) | 12 | 6 / 6 | 11.0 / 11.0 |
| Cu plate (C10100) | 12 | 1 / 1 | 0.8 / 0.8 |
| aluminum (6061) wedge stock | 25 | 2 / 2 | 0.5 / 0.5 |
| aluminum (6061) wedge stock | 15 | 2 / 2 | 0.1 / 0.1 |
