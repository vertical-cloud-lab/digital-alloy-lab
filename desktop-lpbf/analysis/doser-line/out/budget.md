# Doser line budget (line_budget.py)

Per layer, AlSi10Mg. *need (repo)* is budgets.py's area x t x rho x 0.50; *need (steady)* counts the melted area at full density (the gap over a part settles at t/phi). The line carries need (steady) x D.

| bed | t (µm) | need, repo (g) | need, steady (g) | repo's 1.8 dose / steady need | line at D 1.3 (g) | mg/mm at D 1.2 / 1.3 / 1.5 |
|---|---|---|---|---|---|---|
| FT-1T3 | 30 | 0.230 | 0.393 | 1.05 | 0.510 | 9.1 / 9.8 / 11.3 |
| FT-1T3 | 40 | 0.306 | 0.524 | 1.05 | 0.681 | 12.1 / 13.1 / 15.1 |
| FT-1T3 | 50 | 0.383 | 0.654 | 1.05 | 0.851 | 15.1 / 16.4 / 18.9 |
| FT-1 D40 | 30 | 0.051 | 0.065 | 1.40 | 0.084 | 1.8 / 1.9 / 2.2 |
| FT-1 D40 | 40 | 0.067 | 0.086 | 1.40 | 0.112 | 2.4 / 2.5 / 2.9 |
| FT-1 D40 | 50 | 0.084 | 0.108 | 1.40 | 0.140 | 2.9 / 3.2 / 3.7 |
| S25 | 30 | 0.020 | 0.026 | 1.38 | 0.034 | 0.7 / 0.8 / 0.9 |
| S25 | 40 | 0.027 | 0.035 | 1.38 | 0.045 | 0.9 / 1.0 / 1.2 |
| S25 | 50 | 0.033 | 0.043 | 1.38 | 0.056 | 1.2 / 1.3 / 1.4 |
| M50 | 30 | 0.081 | 0.105 | 1.38 | 0.136 | 1.8 / 1.9 / 2.2 |
| M50 | 40 | 0.107 | 0.140 | 1.38 | 0.181 | 2.4 / 2.6 / 3.0 |
| M50 | 50 | 0.134 | 0.174 | 1.38 | 0.227 | 3.0 / 3.2 / 3.7 |
| L75 | 30 | 0.181 | 0.236 | 1.38 | 0.307 | 3.0 / 3.2 / 3.7 |
| L75 | 40 | 0.242 | 0.314 | 1.38 | 0.409 | 4.0 / 4.3 / 5.0 |
| L75 | 50 | 0.302 | 0.393 | 1.38 | 0.511 | 5.0 / 5.4 / 6.2 |

FT-1T3 at 40 µm and D 1.3 needs **13.1 mg/mm** over 52 mm.

| doser | rpm | mg/rev | mg/s | gantry (mm/s) | pulse spacing (mm) | line time (s) |
|---|---|---|---|---|---|---|
| rig tube, 22.5 deg, 1 start | 15 | 375 | 94 | 7.2 | 28.7 | 7.3 |
| line tube (half the rig's mg/rev), 2 starts | 15 | 188 | 47 | 3.6 | 7.2 | 14.5 |
| rig tube, 22.5 deg, 1 start | 30 | 294 | 147 | 11.2 | 22.5 | 4.6 |
| line tube (half the rig's mg/rev), 2 starts | 30 | 147 | 74 | 5.6 | 5.6 | 9.2 |
| rig tube, 22.5 deg, 1 start | 60 | 231 | 231 | 17.6 | 17.6 | 2.9 |
| line tube (half the rig's mg/rev), 2 starts | 60 | 116 | 116 | 8.8 | 4.4 | 5.9 |
| rig tube, 22.5 deg, 1 start | 90 | 200 | 301 | 23.0 | 15.3 | 2.3 |
| line tube (half the rig's mg/rev), 2 starts | 90 | 100 | 150 | 11.5 | 3.8 | 4.5 |
| rig tube, 22.5 deg, 1 start | 120 | 181 | 362 | 27.7 | 13.8 | 1.9 |
| line tube (half the rig's mg/rev), 2 starts | 120 | 91 | 181 | 13.8 | 3.5 | 3.8 |

Load cell, before-and-after weighing of one line (dose 681 mg):

| readings averaged | time (s) | σ of the dose (mg) | σ / dose |
|---|---|---|---|
| 5 | 1.8 | 9.5 | 1.4 % |
| 10 | 2.8 | 6.7 | 1.0 % |
| 20 | 4.8 | 4.7 | 0.7 % |

Heat while over the 200 °C bed (box air 39 °C):

| doser body | ε eff. | W over the plate | mean W | mean rise (K) | rise per 15 s pass (K) |
|---|---|---|---|---|---|
| 6061 tube, bare | 0.09 | 0.26 | 0.05 | 0.5 | 0.07 |
| PC / PA-CF tube | 0.47 | 1.36 | 0.26 | 2.7 | 0.68 |

One FT-1T3 build (11 mm at 40 µm, D 1.3): **187 g**.

| tube | free volume (mL) | AlSi10Mg (g) |
|---|---|---|
| Ø21 × 250 mm | 69 | 102 |
| Ø25 × 120 mm | 47 | 69 |
| Ø32 × 150 mm | 97 | 142 |

Dose factor needed against the line's CV at the heap's mixing length (10 % lost at the blade's ends):

| CV | z = 2 | z = 3 |
|---|---|---|
| 0.02 | 1.15 | 1.17 |
| 0.05 | 1.22 | 1.29 |
| 0.10 | 1.38 | 1.57 |
| 0.15 | 1.57 | 2.00 |
| 0.20 | 1.83 | 2.75 |
| 0.30 | 2.75 | 11.00 |
