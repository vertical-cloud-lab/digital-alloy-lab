# The best outside route for each piece (issue 391)

From `options.csv`: per piece, the cheapest vendor quote made with the drawing's fits in front of the vendor (Xometry as drawn or simplified; JLCCNC with the drawing attached for 13 pieces (jlccnc_drawings.py); OSH Cut and SendCutSend for the flat redesign; OSH Cut for MK-09g and MK-15d, and for the cube's MK-01c, MK-08f and MK-12b drawn the flat study's way; catalog parts) that passes safety, covers the quantity and arrives by the piece's need date (lean/README.md's early-end dates, from a Monday Dec 14 order). Simplified variants compete for their base piece. Lab-made rows are left out. Utah sales tax is not added (Xometry's quotes do not show it; OSH Cut's line prices exclude it).

| scope | pieces with an in-time quote | parts $ | order charges $ | total $ | BYU hours | latest in hand (days after Dec 14) | no in-time quote |
|---|---|---|---|---|---|---|---|
| S1 | 11 | 623.61 | 27.37 | 650.98 | 5.3 | 14 | - |
| S1 + S2 | 18 | 1,008.35 | 42.84 | 1,051.19 | 10.3 | 14 | - |
| through FT-0 | 33 | 2,514.65 | 42.84 | 2,557.49 | 23.2 | 21 | - |
| through FT-1 (first print) | 43 | 2,822.04 | 42.84 | 2,864.88 | 27.9 | 22 | - |
| FT-1T3 add-on | 22 | 2,120.40 | 27.37 | 2,147.77 | 15.1 | 23 | - |
| FT-1V add-on | 14 | 2,347.96 | 40.29 | 2,388.25 | 5.1 | 23 | - |
| all 79 pieces | 79 | 7,290.40 | 55.42 | 7,345.82 | 48.0 | 23 | - |

Floors: the same, but also taking the quotes made from the model alone (JLCCNC's Dec 11 prices and SendCutSend CNC, with no tolerances, threads or finish given; JLCCNC has a person review the price within 2-4 hours) and the prints (Craftcloud, JLC3DP):

| scope | pieces | parts $ | order charges $ | total $ | BYU hours | latest in hand | no in-time quote |
|---|---|---|---|---|---|---|---|
| through FT-1 (first print) | 43 | 2,020.57 | 55.42 | 2,075.99 | 26.2 | 21 | - |
| all 79 pieces | 79 | 5,510.14 | 55.42 | 5,565.56 | 49.2 | 23 | - |

The price of the schedule, through FT-1 (`best_tradeoff.csv`): every piece's need date moved by the same number of days, the cheapest in-time quote with the drawing's fits picked again. 'exp' is the vendor's date; 'high' adds two business days of slip.

| need dates moved (days) | total $ (exp) | latest in hand (exp) | no quote in time (exp) | total $ (high) | latest in hand (high) | no quote in time (high) |
|---|---|---|---|---|---|---|
| -7 | 4,561.17 | 14 | - | 9,375.95 | 15 | MK-07 |
| -5 | 4,561.17 | 14 | - | 7,688.28 | 15 | - |
| -3 | 4,561.17 | 14 | - | 7,688.28 | 15 | - |
| +0 | 2,864.88 | 22 | - | 4,554.49 | 23 | - |
| +3 | 2,856.16 | 23 | - | 2,945.77 | 25 | - |
| +5 | 2,841.59 | 23 | - | 2,856.16 | 25 | - |
| +7 | 2,817.33 | 23 | - | 2,841.59 | 25 | - |
| +10 | 2,817.33 | 23 | - | 2,817.33 | 25 | - |
| +14 | 2,817.33 | 23 | - | 2,817.33 | 25 | - |

Through FT-1 with no need date (the cheapest quote of each piece, any lead): $2,817.33 for 43 pieces, latest in hand day 23.

| piece | state | qty | need (days) | best in-time route | $ | days | BYU h | Xometry standard as drawn $ | cheapest any lead | floor in time |
|---|---|---|---|---|---|---|---|---|---|---|
| MK-01 | S1 | 1 | 16 | OSH Cut flat, standard | 160.11 | 4 | 0.83 | 432.91 | OSH Cut flat, standard $160.11, 4 d | OSH Cut flat, standard $160.11, 4 d |
| MK-09a | S1 | 1 | 16 | OSH Cut flat, standard | 110.16 | 4 | 0.28 | 318.56 | OSH Cut flat, standard $110.16, 4 d | OSH Cut flat, standard $110.16, 4 d |
| MK-09c | S1 | 4 | 16 | SendCutSend, 09c-sendcutsend-flat | 27.28 | 3 | 0.9 | 313.6 | SendCutSend, 09c-sendcutsend-flat $27.28, 3 d | SendCutSend, 09c-sendcutsend-flat $27.28, 3 d |
| MK-09d | S1 | 1 | 16 | OSH Cut flat, standard | 97.08 | 4 | 0.25 | 220.78 | OSH Cut flat, standard $97.08, 4 d | OSH Cut flat, standard $97.08, 4 d |
| MK-09e | S1 | 1 | 16 | SendCutSend, 09e-sendcutsend-flat | 13.87 | 3 | 0.4 | 195.51 | SendCutSend, 09e-sendcutsend-flat $13.87, 3 d | SendCutSend, 09e-sendcutsend-flat $13.87, 3 d |
| MK-09f | S1 | 1 | 16 | OSH Cut flat, standard | 74.52 | 4 | 0.25 | 224.12 | OSH Cut flat, standard $74.52, 4 d | OSH Cut flat, standard $74.52, 4 d |
| MK-09g | S1 | 2 | 16 | OSH Cut flat, standard | 25.71 | 3 | 0.9 | 264.42 | OSH Cut flat, MP MK 09g F oshcut standby $11.14, 21 d | OSH Cut flat, standard $25.71, 3 d |
| MK-18a | S1 | 1 | 16 | SendCutSend, 18a-sendcutsend-flat | 13.92 | 3 | 0.42 | 254.08 | SendCutSend, 18a-sendcutsend-flat $13.92, 3 d | SendCutSend, 18a-sendcutsend-flat $13.92, 3 d |
| MK-18b | S1 | 2 | 16 | SendCutSend, 18b-sendcutsend-flat | 17.70 | 3 | 0.35 | 272.38 | SendCutSend, 18b-sendcutsend-flat $17.7, 3 d | SendCutSend, 18b-sendcutsend-flat $17.7, 3 d |
| MK-22a | S1 | 1 | 16 | SendCutSend, 22a-sendcutsend-flat | 10.89 | 3 | 0.25 | 161.39 | SendCutSend, 22a-sendcutsend-flat $10.89, 3 d | SendCutSend, 22a-sendcutsend-flat $10.89, 3 d |
| MK-22b | S1 | 1 | 16 | JLCCNC, 22b-S-jlccnc-standard-q1 (simplified) | 72.37 | 14 | 0.5 | 466.88 | JLCCNC, 22b-S-jlccnc-economic-q1 $64.67, 22 d | JLCCNC, 22b-jlccnc-standard $47.22, 15 d |
| MK-02a | S2 | 1 | 16 | SendCutSend, 02a-sendcutsend-flat | 47.84 | 3 | 1.9 | 295.98 | SendCutSend, 02a-sendcutsend-flat $47.84, 3 d | JLCCNC, 02a-jlccnc-standard $30.69, 15 d |
| MK-02b | S2 | 1 | 16 | SendCutSend, 02b-sendcutsend-flat | 46.32 | 3 | 0.6 | 312.14 | SendCutSend, 02b-sendcutsend-flat $46.32, 3 d | SendCutSend, 02b-sendcutsend-flat $46.32, 3 d |
| MK-02c | S2 | 1 | 16 | OSH Cut flat, standard | 32.88 | 4 | 0.25 | 202.08 | OSH Cut flat, standard $32.88, 4 d | OSH Cut flat, standard $32.88, 4 d |
| MK-02d | S2 | 1 | 16 | SendCutSend, 02d-sendcutsend-flat | 33.45 | 3 | 0.3 | 233.02 | SendCutSend, 02d-sendcutsend-flat $33.45, 3 d | SendCutSend, 02d-sendcutsend-flat $33.45, 3 d |
| MK-02e | S2 | 1 | 16 | OSH Cut flat, standard | 43.21 | 4 | 0.25 | 228.4 | OSH Cut flat, standard $43.21, 4 d | OSH Cut flat, standard $43.21, 4 d |
| MK-10a | S2 | 1 | 16 | JLCCNC, 10a-S-jlccnc-standard-q1 (simplified) | 87.60 | 14 | 1.0 | 1018.49 | JLCCNC, 10a-S-jlccnc-economic-q1 $80.43, 22 d | JLCCNC, 10a-S-jlccnc-standard-q1 $87.6, 14 d |
| MK-10c | S2 | 1 | 16 | JLCCNC, 10c-S-jlccnc-standard-q1 (simplified) | 93.44 | 14 | 0.67 | 707.62 | JLCCNC, 10c-S-jlccnc-economic-q1 $84.05, 22 d | JLCCNC, 10c-jlccnc-standard $82.56, 15 d |
| MK-03 | FT-0 | 1 | 21 | Xometry CNC, economy (simplified) | 222.28 | 21 | 0.75 | 405.37 | Xometry CNC, economy $222.28, 21 d | JLCCNC, 03-jlccnc-standard $52.7, 15 d |
| MK-03s | FT-0 | 4 | 21 | McMaster, 03s-mcmaster-macor-rod | 68.59 | 3 | 2.18 |  | McMaster, 03s-mcmaster-macor-rod $68.59, 3 d | McMaster, 03s-mcmaster-macor-rod $68.59, 3 d |
| MK-04 | FT-0 | 1 | 21 | Xometry CNC, economy (simplified) | 205.64 | 21 | 0.5 | 383.2 | Xometry CNC, economy $205.64, 21 d | JLCCNC, 04-jlccnc-standard $28.85, 15 d |
| MK-05 | FT-0 | 10 | 21 | SendCutSend, 05-sendcutsend-flat | 37.20 | 4 | 2.27 | 693.99 | SendCutSend, 05-sendcutsend-flat $37.2, 4 d | SendCutSend, 05-sendcutsend-flat $37.2, 4 d |
| MK-06a | FT-0 | 1 | 21 | Xometry CNC, economy (simplified) | 197.48 | 21 | 1.5 | 688.34 | Xometry CNC, economy $197.48, 21 d | JLCCNC, 06a-jlccnc-standard $47.54, 15 d |
| MK-07 | FT-0 | 1 | 21 | JLCCNC, 07-jlccnc-standard-q1 | 32.47 | 14 | 0.5 | 301.4 | JLCCNC, 07-jlccnc-economic-q1 $28.44, 22 d | JLCCNC, 07-jlccnc-standard $16.99, 15 d |
| MK-11a | FT-0 | 1 | 21 | SendCutSend, 11a-sendcutsend-flat | 9.31 | 4 | 1.03 | 248.33 | SendCutSend, 11a-sendcutsend-flat $9.31, 4 d | SendCutSend, 11a-sendcutsend-flat $9.31, 4 d |
| MK-11b | FT-0 | 1 | 21 | SendCutSend, 11b-sendcutsend-flat | 7.43 | 4 | 0.95 | 254.06 | SendCutSend, 11b-sendcutsend-flat $7.43, 4 d | SendCutSend, 11b-sendcutsend-flat $7.43, 4 d |
| MK-16 | FT-0 | 1 | 21 | SendCutSend, 16-sendcutsend-flat | 1.23 | 4 | 0.87 | 178.41 | SendCutSend, 16-sendcutsend-flat $1.23, 4 d | SendCutSend, 16-sendcutsend-flat $1.23, 4 d |
| MK-17 | FT-0 | 1 | 21 | Ruland, 17-ruland-cl-8-a | 6.26 | 7 | 0.1 |  | Ruland, 17-ruland-cl-8-a $6.26, 7 d | Ruland, 17-ruland-cl-8-a $6.26, 7 d |
| MK-17b | FT-0 | 1 | 21 | SendCutSend, 17b-sendcutsend-flat | 3.63 | 3 | 0.25 | 248.06 | SendCutSend, 17b-sendcutsend-flat $3.63, 3 d | SendCutSend, 17b-sendcutsend-flat $3.63, 3 d |
| MK-19b | FT-0 | 2 | 21 | Xometry CNC, economy (simplified) | 290.59 | 21 | 0.83 | 1167.98 | Xometry CNC, economy $290.59, 21 d | Xometry CNC, economy $290.59, 21 d |
| MK-20a | FT-0 | 1 | 21 | SendCutSend, 20a-sendcutsend-flat | 2.59 | 3 | 0.25 | 149.79 | SendCutSend, 20a-sendcutsend-flat $2.59, 3 d | SendCutSend, 20a-sendcutsend-flat $2.59, 3 d |
| MK-20c | FT-0 | 3 | 21 | Xometry CNC, economy (simplified) | 183.23 | 21 | 0.42 | 393.36 | Xometry CNC, economy $178.54, 23 d | JLC3DP, 20c-print-jlc3dp-resin-sla-dlp-cheapest $12.24, 21 d |
| MK-21a | FT-0 | 2 | 21 | Xometry CNC, economy (simplified) | 238.37 | 21 | 0.5 | 804.1 | Xometry CNC, economy $238.37, 21 d | Xometry CNC, economy $238.37, 21 d |
| MK-08a | FT-1 | 1 | 23 | SendCutSend, 08a-sendcutsend-flat | 3.74 | 3 | 0.58 | 302.24 | SendCutSend, 08a-sendcutsend-flat $3.74, 3 d | SendCutSend, 08a-sendcutsend-flat $3.74, 3 d |
| MK-08b | FT-1 | 1 | 23 | SendCutSend, 08b-sendcutsend-flat | 2.59 | 3 | 0.58 | 269.44 | SendCutSend, 08b-sendcutsend-flat $2.59, 3 d | SendCutSend, 08b-sendcutsend-flat $2.59, 3 d |
| MK-08c | FT-1 | 1 | 23 | SendCutSend, 08c-sendcutsend-flat | 7.32 | 4 | 0.68 | 171.14 | SendCutSend, 08c-sendcutsend-flat $7.32, 4 d | SendCutSend, 08c-sendcutsend-flat $7.32, 4 d |
| MK-08d | FT-1 | 1 | 23 | SendCutSend, 08d-sendcutsend-flat | 4.83 | 3 | 0.58 | 163.51 | SendCutSend, 08d-sendcutsend-flat $4.83, 3 d | SendCutSend, 08d-sendcutsend-flat $4.83, 3 d |
| MK-08e | FT-1 | 1 | 23 | OSH Cut flat, standard | 14.45 | 4 | 0.58 | 264.58 | OSH Cut flat, standard $14.45, 4 d | OSH Cut flat, standard $14.45, 4 d |
| MK-12 | FT-1 | 1 | 23 | OSH Cut flat, standard | 22.68 | 4 | 0.25 | 282.91 | OSH Cut flat, standard $22.68, 4 d | OSH Cut flat, standard $22.68, 4 d |
| MK-15a | FT-1 | 1 | 23 | OSH Cut flat, standard | 93.80 | 4 | 0.25 | 246.41 | OSH Cut flat, standard $93.8, 4 d | OSH Cut flat, standard $93.8, 4 d |
| MK-15b | FT-1 | 1 | 23 | SendCutSend, 15b-sendcutsend-flat | 68.87 | 4 | 0.35 | 170.49 | SendCutSend, 15b-sendcutsend-flat $68.87, 4 d | JLC3DP, 15b-print-jlc3dp-pa12-mjf-sls-cheapest $23.07, 21 d |
| MK-15c | FT-1 | 1 | 23 | JLCCNC, 15c-S-jlccnc-economic-q1 (simplified) | 65.42 | 22 | 0.58 | 498.35 | JLCCNC, 15c-S-jlccnc-economic-q1 $65.42, 22 d | JLCCNC, 15c-jlccnc-standard $45.71, 15 d |
| MK-15d | FT-1 | 1 | 23 | OSH Cut flat, MP MK 15d oshcut standby | 23.69 | 21 | 0.25 | 250.45 | OSH Cut flat, MP MK 15d oshcut standby $23.69, 21 d | OSH Cut flat, MP MK 15d oshcut standby $23.69, 21 d |
| MK-06c | FT-1T3 | 1 | 23 | Xometry CNC, economy | 265.31 | 23 | 0.25 | 752.44 | Xometry CNC, economy $265.31, 23 d | Xometry CNC, economy $265.31, 23 d |
| MK-06d | FT-1T3 | 1 | 23 | Xometry CNC, economy | 216.78 | 22 | 0.25 | 516.27 | Xometry CNC, economy $216.78, 22 d | Xometry CNC, economy $216.78, 22 d |
| MK-24 | FT-1T3 | 1 | 23 | Xometry CNC, economy (simplified) | 256.99 | 21 | 0.83 | 495.18 | Xometry CNC, economy $256.99, 21 d | JLCCNC, 24-jlccnc-standard $62.55, 15 d |
| MK-24s | FT-1T3 | 4 | 23 | McMaster, 24s-mcmaster-macor-rod | 68.59 | 3 | 2.18 |  | McMaster, 24s-mcmaster-macor-rod $68.59, 3 d | McMaster, 24s-mcmaster-macor-rod $68.59, 3 d |
| MK-25 | FT-1T3 | 1 | 23 | Xometry CNC, economy | 235.37 | 23 | 0.25 | 406.97 | Xometry CNC, economy $235.37, 23 d | JLCCNC, 25-jlccnc-standard $30.86, 15 d |
| MK-26 | FT-1T3 | 4 | 23 | OSH Cut flat, standard | 54.02 | 4 | 2.17 | 508.46 | OSH Cut flat, standard $54.02, 4 d | OSH Cut flat, standard $54.02, 4 d |
| MK-27a | FT-1T3 | 1 | 23 | JLCCNC, 27a-jlccnc-economic-q1 | 73.02 | 22 | 0.25 | 370.61 | JLCCNC, 27a-jlccnc-economic-q1 $73.02, 22 d | JLC3DP, 27a-print-jlc3dp-al-6061-slm-jlc3dp-chea $32.3, 21 d |
| MK-27b | FT-1T3 | 1 | 23 | Xometry CNC, economy | 179.81 | 21 | 0.25 | 349.75 | Xometry CNC, economy $179.81, 21 d | JLCCNC, 27b-jlccnc-standard $13.57, 15 d |
| MK-27c | FT-1T3 | 1 | 23 | JLCCNC, 27c-jlccnc-economic-q1 | 77.99 | 22 | 0.25 | 421.14 | JLCCNC, 27c-jlccnc-economic-q1 $77.99, 22 d | JLC3DP, 27c-print-jlc3dp-al-6061-slm-jlc3dp-chea $20.52, 21 d |
| MK-27d | FT-1T3 | 1 | 23 | Xometry CNC, economy | 161.66 | 21 | 0.25 | 257.75 | Xometry CNC, economy $161.66, 21 d | Xometry CNC, economy $161.66, 21 d |
| MK-27e | FT-1T3 | 1 | 23 | Motion + Alcobra Metals, 27e-wire-cloth | 57.30 | 6 | 0.83 |  | Motion + Alcobra Metals, 27e-wire-cloth $57.3, 6 d | Motion + Alcobra Metals, 27e-wire-cloth $57.3, 6 d |
| MK-27f | FT-1T3 | 1 | 23 | Zoro, 27f-zoro-dowel-4x12 | 8.99 | 6 | 0.1 |  | Zoro, 27f-zoro-dowel-4x12 $8.99, 6 d | Zoro, 27f-zoro-dowel-4x12 $8.99, 6 d |
| MK-28a | FT-1T3 | 1 | 23 | SendCutSend, 28a-sendcutsend-flat | 9.62 | 3 | 0.83 | 300.59 | SendCutSend, 28a-sendcutsend-flat $9.62, 3 d | SendCutSend, 28a-sendcutsend-flat $9.62, 3 d |
| MK-28b | FT-1T3 | 1 | 23 | SendCutSend, 28b-sendcutsend-flat | 5.82 | 3 | 0.33 | 256.18 | SendCutSend, 28b-sendcutsend-flat $5.82, 3 d | SendCutSend, 28b-sendcutsend-flat $5.82, 3 d |
| MK-28c | FT-1T3 | 1 | 23 | SendCutSend, 28c-sendcutsend-flat | 21.10 | 4 | 0.68 | 168.98 | SendCutSend, 28c-sendcutsend-flat $21.1, 4 d | SendCutSend, 28c-sendcutsend-flat $21.1, 4 d |
| MK-28d | FT-1T3 | 1 | 23 | SendCutSend, 28d-sendcutsend-flat | 4.08 | 3 | 0.58 | 161.98 | SendCutSend, 28d-sendcutsend-flat $4.08, 3 d | SendCutSend, 28d-sendcutsend-flat $4.08, 3 d |
| MK-28e | FT-1T3 | 1 | 23 | OSH Cut flat, standard | 18.02 | 4 | 0.58 | 304.91 | OSH Cut flat, standard $18.02, 4 d | OSH Cut flat, standard $18.02, 4 d |
| MK-29a | FT-1T3 | 1 | 23 | Xometry CNC, economy | 184.32 | 22 | 0.25 | 281.19 | Xometry CNC, economy $184.32, 22 d | JLCCNC, 29a-jlccnc-standard $37.78, 15 d |
| MK-29b | FT-1T3 | 10 | 23 | SendCutSend, 29b-sendcutsend-flat | 19.10 | 3 | 2.11 | 553.59 | SendCutSend, 29b-sendcutsend-flat $19.1, 3 d | SendCutSend, 29b-sendcutsend-flat $19.1, 3 d |
| MK-29c | FT-1T3 | 1 | 23 | Xometry CNC, economy (simplified) | 194.24 | 21 | 0.5 | 340.1 | Xometry CNC, economy $194.24, 21 d | JLCCNC, 29c-jlccnc-standard $25.37, 15 d |
| MK-29d | FT-1T3 | 2 | 23 | OSH Cut flat, standard | 6.88 | 4 | 0.47 | 194.09 | OSH Cut flat, standard $6.88, 4 d | OSH Cut flat, standard $6.88, 4 d |
| MK-30 | FT-1T3 | 1 | 23 | SendCutSend, 30-sendcutsend-flat | 1.39 | 3 | 0.87 | 181.82 | SendCutSend, 30-sendcutsend-flat $1.39, 3 d | SendCutSend, 30-sendcutsend-flat $1.39, 3 d |
| MK-01c | FT-1V | 1 | 23 | OSH Cut flat, MP MK 01c F oshcut standby | 79.38 | 21 | 0.5 | 357.14 | OSH Cut flat, MP MK 01c F oshcut standby $79.38, 21 d | OSH Cut flat, MP MK 01c F oshcut standby $79.38, 21 d |
| MK-02f | FT-1V | 1 | 23 | JLCCNC, 02f-jlccnc-economic-q1 | 69.35 | 22 | 0.25 | 514.79 | JLCCNC, 02f-jlccnc-economic-q1 $69.35, 22 d | JLCCNC, 02f-jlccnc-economic-q1 $69.35, 22 d |
| MK-02g | FT-1V | 1 | 23 | Xometry CNC, economy | 196.52 | 23 | 0.5 | 282.39 | Xometry CNC, economy $196.52, 23 d | Xometry CNC, economy $196.52, 23 d |
| MK-02h | FT-1V | 1 | 23 | JLCCNC, 02h-jlccnc-economic-q1 | 55.71 | 22 | 0.25 | 271.51 | JLCCNC, 02h-jlccnc-economic-q1 $55.71, 22 d | JLCCNC, 02h-jlccnc-economic-q1 $55.71, 22 d |
| MK-02i | FT-1V | 1 | 23 | JLCCNC, 02i-jlccnc-economic-q1 | 20.76 | 22 | 0.25 | 195.42 | JLCCNC, 02i-jlccnc-economic-q1 $20.76, 22 d | JLCCNC, 02i-jlccnc-economic-q1 $20.76, 22 d |
| MK-02j | FT-1V | 1 | 23 | JLCCNC, 02j-jlccnc-economic-q1 | 38.12 | 22 | 0.25 | 181.39 | JLCCNC, 02j-jlccnc-economic-q1 $38.12, 22 d | JLCCNC, 02j-jlccnc-economic-q1 $38.12, 22 d |
| MK-06b | FT-1V | 1 | 23 | Xometry CNC, economy | 263.57 | 23 | 0.25 | 711.72 | Xometry CNC, economy $263.57, 23 d | Xometry CNC, economy $263.57, 23 d |
| MK-08f | FT-1V | 1 | 23 | OSH Cut flat, MP MK 08f F oshcut standby | 5.42 | 21 | 0.58 | 161.48 | OSH Cut flat, MP MK 08f F oshcut standby $5.42, 21 d | OSH Cut flat, MP MK 08f F oshcut standby $5.42, 21 d |
| MK-10b | FT-1V | 1 | 23 | JLCCNC, 10b-jlccnc-economic-q1 | 31.32 | 22 | 0.25 | 458.78 | JLCCNC, 10b-jlccnc-economic-q1 $31.32, 22 d | JLCCNC, 10b-jlccnc-economic-q1 $31.32, 22 d |
| MK-10d | FT-1V | 1 | 23 | JLCCNC, 10d-jlccnc-economic-q1 | 87.30 | 22 | 0.25 | 687.46 | JLCCNC, 10d-jlccnc-economic-q1 $87.3, 22 d | JLCCNC, 10d-jlccnc-economic-q1 $87.3, 22 d |
| MK-12b | FT-1V | 1 | 23 | OSH Cut flat, MP MK 12b oshcut standby | 28.74 | 21 | 0.25 | 279.54 | OSH Cut flat, MP MK 12b oshcut standby $28.74, 21 d | OSH Cut flat, MP MK 12b oshcut standby $28.74, 21 d |
| MK-13 | FT-1V | 1 | 23 | Xometry CNC, economy | 444.37 | 23 | 0.5 | 692.22 | Xometry CNC, economy $444.37, 23 d | Xometry CNC, economy $444.37, 23 d |
| MK-14 | FT-1V | 1 | 23 | Xometry CNC, economy | 429.43 | 23 | 0.5 | 622.25 | Xometry CNC, economy $429.43, 23 d | Xometry CNC, economy $429.43, 23 d |
| MK-21c | FT-1V | 2 | 23 | Xometry CNC, economy | 597.97 | 23 | 0.5 | 863.53 | Xometry CNC, economy $597.97, 23 d | Xometry CNC, economy $597.97, 23 d |
