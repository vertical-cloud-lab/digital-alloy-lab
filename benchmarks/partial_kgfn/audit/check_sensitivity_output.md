# Which inputs matter near the LPBF optimum

Written by `audit/check_sensitivity.py`. Each input is moved by 0.1 from the maximizer (toward the
inside of the box where it sits on a bound), the others held. Loss in the true objective, x 1e-3.

| input | at the maximizer | loss as moved | loss after re-tuning power alone |
|---|---|---|---|
| comp_1 | 1.000 | 0.00 | 0.00 |
| comp_2 | 0.285 | 0.02 | 0.00 |
| comp_3 | 0.142 | 0.03 | 0.00 |
| atom_1 | 0.000 | 0.85 | 0.11 |
| atom_2 | 0.766 | 0.31 | 0.01 |
| power | 0.715 | 5.67 |  |
| speed | 1.000 | 29.28 | 0.36 |
| spot_size | 1.000 | 11.19 | 2.11 |
| hatch | 0.013 | 0.18 | 0.18 |
| rotation | 0.338 | 0.00 | 0.00 |
| contour | 0.613 | 0.00 | 0.00 |
| preheat | 1.000 | 0.59 | 0.59 |
| dwell | 1.000 | 0.36 | 0.36 |

Power moved up by 0.1 instead (into keyholing): loss 33.20 x 1e-3.
Power moved by 0.01: 0.537 down, 3.453 up (x 1e-3).
