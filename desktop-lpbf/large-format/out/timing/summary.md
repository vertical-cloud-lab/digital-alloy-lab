### Build time (h) and average rate (cm³/h), IN718, spreading at 100 mm/s

| part | size (m) | solid (L) | PR 444 fit, real builds (h) | fixed array, 1 laser per 400 mm field | gantry, 8 heads | gantry, 4 heads | gantry train, 2 x 4 heads | 4 roaming heads, local leveler | tiles, 2 lasers | rotary bed, 8 lasers | LP-DED, 1 head | wire arc DED, 1 torch |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ring | 1 | 10 | 275 | 49 h (199) | 71 h (137) | 137 h (71) | 69 h (142) | 134 h (73) | 363 h (27) | 74 h (131) | 146 h (67) | 63 h (155) |
| ring | 2 | 35 | 586 | 120 h (288) | 192 h (180) | 388 h (89) | 194 h (179) | 368 h (94) | 1,118 h (31) | 204 h (170) | 528 h (66) | 235 h (148) |
| nozzle | 1 | 8 | 238 | 87 h (88) | 82 h (93) | 137 h (56) | 69 h (112) | 117 h (65) | 493 h (16) | 77 h (100) | 151 h (51) | 85 h (90) |
| nozzle | 2 | 31 | 545 | 279 h (110) | 301 h (102) | 630 h (49) | 315 h (98) | 470 h (65) | 1,978 h (16) | 308 h (100) | 604 h (51) | 342 h (90) |
| truss | 1 | 15 | 355 | 119 h (126) | 193 h (78) | 380 h (40) | 190 h (79) | 374 h (40) | 927 h (16) | - | n/a | n/a |
| truss | 2 | 120 | 1,230 | 419 h (287) | 1,508 h (80) | 3,016 h (40) | 1,508 h (80) | 2,991 h (40) | 6,974 h (17) | - | n/a | n/a |
| block | 1 | 60 | 813 | 312 h (192) | 302 h (199) | 599 h (100) | 299 h (200) | 594 h (101) | 1,283 h (47) | - | 788 h (76) | 283 h (212) |
| block | 2 | 480 | 2,816 | 839 h (572) | 2,386 h (201) | 4,761 h (101) | 2,381 h (202) | 4,752 h (101) | 9,980 h (48) | - | 6,300 h (76) | 2,260 h (212) |

### Share of the build spent on powder (recoat or leveling), against spreading speed, IN718

| part | size (m) | machine | lasers | 50 mm/s | 100 mm/s | 200 mm/s | build time at 50 / 100 / 200 mm/s (h) |
|---|---|---|---|---|---|---|---|
| ring | 1 | array | 16 | 45 % | 32 % | 23 % | 61 / 49 / 43 |
| ring | 1 | gantry8 | 8 | 8 % | 5 % | 5 % | 74 / 71 / 70 |
| ring | 1 | headxy4 | 4 | 0 % | 0 % | 0 % | 134 / 134 / 134 |
| ring | 1 | rotary8 | 8 | 24 % | 10 % | 10 % | 88 / 74 / 74 |
| ring | 2 | array | 36 | 58 % | 43 % | 31 % | 164 / 120 / 99 |
| ring | 2 | gantry8 | 8 | 5 % | 3 % | 3 % | 197 / 192 / 190 |
| ring | 2 | headxy4 | 4 | 0 % | 0 % | 0 % | 369 / 368 / 368 |
| ring | 2 | rotary8 | 8 | 34 % | 10 % | 10 % | 276 / 204 / 204 |
| nozzle | 1 | array | 16 | 72 % | 60 % | 48 % | 125 / 87 / 68 |
| nozzle | 1 | gantry8 | 8 | 48 % | 29 % | 21 % | 115 / 82 / 74 |
| nozzle | 1 | headxy4 | 4 | 5 % | 2 % | 1 % | 121 / 117 / 116 |
| nozzle | 1 | rotary8 | 8 | 61 % | 25 % | 10 % | 148 / 77 / 63 |
| nozzle | 2 | array | 36 | 75 % | 62 % | 49 % | 424 / 279 / 206 |
| nozzle | 2 | gantry8 | 8 | 38 % | 21 % | 14 % | 390 / 301 / 272 |
| nozzle | 2 | headxy4 | 4 | 4 % | 2 % | 1 % | 485 / 470 / 465 |
| nozzle | 2 | rotary8 | 8 | 62 % | 25 % | 10 % | 601 / 308 / 255 |

### Per-laser rate in the model against real builds (PR 444)

| machine | part, size | lasers | rate (cm³/h) | per laser (cm³/h) |
|---|---|---|---|---|
| big2m | nozzle, 1 m | 36 | 30 | 0.8 |
| big2m | ring, 1 m | 36 | 71 | 2.0 |
| array | nozzle, 1 m | 16 | 88 | 5.5 |
| array | ring, 1 m | 16 | 199 | 12.4 |
| array | nozzle, 2 m | 36 | 110 | 3.1 |
| gantry8 | nozzle, 1 m | 8 | 93 | 11.6 |
| gantry8 | ring, 1 m | 8 | 137 | 17.1 |
| gantry8 | nozzle, 2 m | 8 | 102 | 12.8 |
| rotary8 | nozzle, 1 m | 8 | 100 | 12.5 |
| rotary8 | ring, 1 m | 8 | 131 | 16.4 |
| rotary8 | nozzle, 2 m | 8 | 100 | 12.5 |

PR 444's real builds: median 26 cm³/h for builds over 1 L (n = 7), and 5.6 cm³/h per laser (range 1.4-10.7, n = 10). Its fit, T = 1.13 h x V^0.60 (V in cm³), gives the 'real builds' column; see largest-lpbf-parts/README.md. The model's hours are for 80 um layers at 1 kW with no supports, so they are a lower bound; compare set-ups with each other, not with the fit.
