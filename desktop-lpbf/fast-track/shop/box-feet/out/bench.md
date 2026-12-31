# The leaning check with the bench under the frame

Made by [`feet_bench.py`](../feet_bench.py); every number is in [`bench.json`](bench.json). Sterling's follow-up (Dec 30): no bench is bought; bench 1 (beside the robot arm enclosure, wheels off) or bench 2 (across from the atomizer in CB 154). Neither is measured, so the bench is a range here and measuring-sheet row W1 says what to read. The lid's top face is 441 mm above the bench top, so it is at 1.15 m on a 28 in. bench, 1.20 m on 30 in., 1.30 m on 34 in. and 1.35 m on 36 in.

## What it means

- **The screws and feet pass on every bench modeled.** The worst twist any of them gives the frame is 0.65 mm (a lean on the top's front edge; 0.37 mm leaning on the lid's front corner), and the box takes 1.0 mm with no pad lifting (screw tension changes 538 N or less from 3 kN, the seats 27 um or less out of plane, 59 MPa or less away from the feet).
- **So the bench is chosen for the rest of the printer** (measuring-sheet row W1): the frame's modes (#409: the bench sets their ceiling) and the opening for the piston drive.
- **Don't lean your weight on the lid:** 1,000 N on its front edge takes the lid and its clamps past the 140 MPa working limit in the model (where the lid is tied at the clamps, which the model overstates). 500 N, a forearm lean, stays under it.

## The bench: how much a lean twists the frame

500 N down 10 mm in from the top's front edge, moved along it in 100 mm steps; the largest twist at the four support posts' feet (one foot out of the plane of the other three), and how far the edge goes down under the load in front of the frame's posts (what a dial indicator reads). Leans on the lid pass to the posts by statics. Sway: a 250 N push at the top's front edge.

| bench | twist, worst edge lean (mm per 500 N) | edge down under the lean, at the frame (mm) | twist / edge down | lean on the lid, centered / corner: twist (mm) | 300 N on the rim, back / sideways: twist (mm) | sway, 250 N sideways / back (mm) |
|---|---|---|---|---|---|---|
| modeled: Global 606987BL, 1-3/4 in. maple, 36 in., anchored | 0.020 (at x 384) | 0.269 | 0.07 | 0.003 / 0.065 | 0.007 / 0.008 | 0.172 / 0.167 |
| the same at 30 in. (wheels off), on its feet, not anchored | 0.019 (at x 384) | 0.259 | 0.07 | 0.004 / 0.065 | 0.007 / 0.008 | 0.294 / 0.210 |
| 1-1/4 in. maple, 34 in., on its feet | 0.029 (at x 284) | 0.370 | 0.08 | 0.005 / 0.131 | 0.015 / 0.020 | 0.435 / 0.289 |
| 1-1/8 in. laminate on board, no aprons, 30 in., on its feet | 0.652 (at x 284) | 6.317 | 0.10 | 0.072 / 0.375 | 0.086 / 0.020 | 1.201 / 0.589 |

## The box: the posts twisted, then a lean on the lid

Screws preloaded to 3000 N (about 3.6 N m at a nut factor of 0.2), then springs; 30-3030 as beams, E 69 GPa, I 2.79 cm4, pinned on the posts at Y = -+275 mm, torsionally rigid; the posts' tops moved by the twist. The worse of the two signs of twist is shown.

| lid | twist at the posts (mm) | screw tension change, worst (N) | a pad lifts | bearing nodes left, fewest of 252 | seats' plane residual (um) | floor out-of-flat (um) | max VM away from the feet (MPa) | seal washer wedge (um) |
|---|---|---|---|---|---|---|---|---|
| lid open | 0.05 | 1 | no | 72 | 1.0 | 90 | 8 | 3.8 |
| lid open | 0.10 | 2 | no | 63 | 2.1 | 94 | 8 | 4.7 |
| lid open | 0.20 | 4 | no | 61 | 4.5 | 102 | 10 | 6.1 |
| lid open | 0.30 | 3 | no | 61 | 7.1 | 110 | 15 | 7.5 |
| lid open | 0.50 | 26 | no | 69 | 12.5 | 127 | 25 | 10.2 |
| lid open | 1.00 | 254 | no | 57 | 26.7 | 168 | 48 | 16.4 |
| lid closed | 0.05 | 1 | no | 70 | 1.9 | 86 | 8 | 3.8 |
| lid closed | 0.10 | 4 | no | 61 | 3.4 | 87 | 9 | 4.7 |
| lid closed | 0.20 | 4 | no | 56 | 6.0 | 88 | 14 | 6.3 |
| lid closed | 0.30 | 7 | no | 63 | 8.3 | 91 | 20 | 7.8 |
| lid closed | 0.50 | 75 | no | 62 | 12.2 | 95 | 32 | 10.6 |
| lid closed | 1.00 | 538 | no | 47 | 19.6 | 108 | 59 | 16.8 |

| lean (lid closed) | twist at the posts (mm) | screw tension change, worst (N) | shear, worst (N) | a pad lifts | bearing nodes left, fewest | seats' plane residual (um) | max VM away from the feet (MPa) | max VM lid (MPa) |
|---|---|---|---|---|---|---|---|---|
| 500 N down on the lid's front edge | 0.00 | 3 | 28 | no | 68 | 0.0 | 102 | 88 |
| 500 N down on the lid's front edge | 0.05 | 6 | 31 | no | 66 | 1.9 | 104 | 91 |
| 500 N down on the lid's front edge | 0.10 | 10 | 34 | no | 60 | 3.9 | 105 | 94 |
| 500 N down on the lid's front edge | 0.20 | 23 | 41 | no | 54 | 7.8 | 108 | 99 |
| 500 N down on the lid's front edge | 0.30 | 35 | 48 | no | 55 | 11.0 | 110 | 106 |
| 500 N down on the lid's front edge | 0.50 | 65 | 59 | no | 45 | 16.0 | 115 | 118 |
| 1000 N down on the lid's front edge | 0.00 | 32 | 50 | no | 56 | 0.0 | 203 | 174 |
| 1000 N down on the lid's front edge | 0.05 | 41 | 52 | no | 52 | 2.0 | 204 | 177 |
| 1000 N down on the lid's front edge | 0.10 | 51 | 56 | no | 52 | 4.0 | 206 | 180 |
| 1000 N down on the lid's front edge | 0.20 | 75 | 62 | no | 51 | 8.0 | 208 | 185 |
| 1000 N down on the lid's front edge | 0.30 | 103 | 69 | no | 46 | 12.0 | 211 | 191 |
| 1000 N down on the lid's front edge | 0.50 | 169 | 82 | no | 42 | 18.6 | 216 | 202 |
| 300 N pushing the rim back | 0.00 | 4 | 80 | no | 64 | 0.0 | 13 | 18 |
| 300 N pushing the rim back | 0.05 | 6 | 84 | no | 63 | 1.7 | 16 | 18 |
| 300 N pushing the rim back | 0.10 | 6 | 86 | no | 63 | 3.3 | 19 | 20 |
| 300 N pushing the rim back | 0.20 | 12 | 92 | no | 61 | 6.1 | 25 | 26 |
| 300 N pushing the rim back | 0.30 | 36 | 97 | no | 59 | 8.3 | 30 | 32 |
| 300 N pushing the rim back | 0.50 | 132 | 106 | no | 58 | 12.1 | 41 | 43 |

