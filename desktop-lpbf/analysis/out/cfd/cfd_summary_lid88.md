# Chamber cross-flow CFD: key numbers per case

Written by `analysis/cfd/post.py` from `cfd_lid88.json` and, for the 2026-12-05 columns, `cfd_fold.json`. Speeds in m/s (horizontal speed on discs centered on the plate), shear in Pa, pressures in Pa above the outlet flange. 'fix' = screens in both slots, 35 mm outlet channel with a KF-40 boot, 100 x 4 mm upper slot under the lid (see gas-flow.md). The 2026-11-20 cases had the outlet boot and its port at the right end of the under-floor channel (x = +86); the round-5 model moved them to the left end (x = -86). Dose zone: the floor at x -96 to -60, |y| < 50 (fresh powder before it is spread); '-' = not computed in that run.

| | coarse, 2026-12-05 | coarse, 2026-12-09 |
|---|---|---|
| outlet boot / port at x (mm) | -86 | -86 |
| floor slot width (mm) | 8 | 8 |
| cells / iterations | 174k / 1500 | 172k / 1500 |
| bed slot + upper slot (+ slide purge) flow (L/min) | 115 + 0 | 115 + 0 |
| speed at 1 mm over Ø25: mean (min-max), CoV | 1.84 (1.65-2.06), CoV 6 % | 1.84 (1.65-2.06), CoV 6 % |
| speed at 1 mm over Ø50: mean (min-max), CoV | 1.84 (1.49-2.31), CoV 12 % | 1.83 (1.47-2.30), CoV 12 % |
| speed at 1 mm over Ø75: mean (min-max), CoV | 1.84 (1.34-2.56), CoV 18 % | 1.83 (1.31-2.56), CoV 18 % |
| speed at 3 mm over Ø25: mean (min-max), CoV | 1.62 (1.50-1.77), CoV 5 % | 1.61 (1.48-1.77), CoV 5 % |
| speed at 3 mm over Ø50: mean (min-max), CoV | 1.62 (1.38-1.92), CoV 9 % | 1.61 (1.34-1.93), CoV 10 % |
| speed at 3 mm over Ø75: mean (min-max), CoV | 1.62 (1.29-2.11), CoV 13 % | 1.61 (1.24-2.12), CoV 14 % |
| speed at 10 mm over Ø25: mean (min-max), CoV | 0.49 (0.37-0.59), CoV 12 % | 0.46 (0.33-0.58), CoV 15 % |
| speed at 10 mm over Ø50: mean (min-max), CoV | 0.48 (0.24-0.65), CoV 23 % | 0.46 (0.20-0.68), CoV 28 % |
| speed at 10 mm over Ø75: mean (min-max), CoV | 0.47 (0.13-0.69), CoV 32 % | 0.46 (0.07-0.75), CoV 38 % |
| share of Ø25 >= 2.5 m/s at 3 mm | 0 % | 0 % |
| share of Ø50 >= 2.5 m/s at 3 mm | 0 % | 0 % |
| share of Ø75 >= 2.5 m/s at 3 mm | 0 % | 0 % |
| speed at 3 mm over Ø75: left half / right half mean | 1.66 / 1.59 | 1.67 / 1.56 |
| inlet slot: min / max / middle-third share | 0.94 / 2.99 / 47 % | 0.94 / 2.99 / 47 % |
| outlet slot: min / max (m/s) | -0.12 / 6.65 | -0.21 / 6.59 |
| outlet slot: share drawn by its left / right half | 84 / 16 % | 84 / 16 % |
| pressure drop flange to flange (Pa) | 527 | 527 |
| bed shear over Ø75: mean / max (Pa) | 0.069 / 0.106 | 0.069 / 0.107 |
| bed shear on the strip upstream of the plate (y 38-52, |x| < 50): mean / max (Pa) | 0.113 / 0.125 | 0.114 / 0.125 |
| bed shear on the dose zone: mean / max (Pa) | 0.042 / 0.087 | 0.041 / 0.087 |
| bed shear on the strip x -60 to -37.5: mean / max (Pa) | 0.068 / 0.114 | 0.070 / 0.114 |
| gas over the dose zone at 3 / 10 mm: mean (max) speed | 1.38 (2.42) / 1.17 (2.22) | 1.36 (2.42) / 1.22 (2.22) |
| gas across the falling dose (x -94 to -86, z 1-36): mean (max) speed, mean Ux, Uy | 1.05 (1.89), -0.12, -1.00 | 1.03 (1.88), -0.12, -0.99 |
| highest shear on the floor (Pa) at (x, y) mm | 0.16 at (-62, -88) | 0.17 at (-58, -86) |
| under the slide (z 121): mean speed, mean Uy | 0.39, +0.29 | 0.62, +0.43 |
| gas over the plate at z 30-120 flowing toward the inlet | 93 % | 92 % |
| condensate from 1-10 mm: out in 12 s / median time (s) | 96 % / 0.11 | 95 % / 0.11 |
| condensate from 1-10 mm: near the window / into the slide recess | 4.5 % / 1.0 % | 4.6 % / 2.6 % |
| condensate from 1-10 mm: passed below z 10 over the dose zone / left-half share of exits | 4.1 % / 48 % | 2.1 % / 52 % |
| condensate from 10-30 mm: out in 12 s / median time (s) | 89 % / 0.84 | 87 % / 0.29 |
| condensate from 10-30 mm: near the window / into the slide recess | 19.9 % / 3.8 % | 16.0 % / 8.3 % |
| condensate from 10-30 mm: passed below z 10 over the dose zone / left-half share of exits | 16.0 % / 46 % | 8.3 % / 43 % |
| spatter 50 um: back on Ø75 / lid / slide footprint | 7 / 0 / 0 % | 12 / 0 / 0 % |
| spatter 100 um: back on Ø75 / lid / slide footprint | 15 / 7 / 2 % | 16 / 6 / 5 % |
| spatter 150 um: back on Ø75 / lid / slide footprint | 7 / 34 / 10 % | 7 / 32 / 16 % |
| spatter 50 um: on the dose zone / on the dose chute / into the outlet slot | 0.0 / 0.0 / 18.7 % | 0.0 / 0.0 / 21.2 % |
| spatter 100 um: on the dose zone / on the dose chute / into the outlet slot | 4.8 / 3.2 / 3.0 % | 4.5 / 3.8 / 3.0 % |
| spatter 150 um: on the dose zone / on the dose chute / into the outlet slot | 1.5 / 7.2 / 0.7 % | 2.0 / 7.3 / 0.7 % |

Shao & Lu (2000) entrainment threshold for loose AlSi10Mg spheres in argon (Pa):

| d | γ = 1.65e-4 N/m | 3e-4 | 5e-4 |
|---|---|---|---|
| 20 um | 0.108 | 0.191 | 0.314 |
| 40 um | 0.064 | 0.105 | 0.167 |
| 63 um | 0.053 | 0.079 | 0.118 |
