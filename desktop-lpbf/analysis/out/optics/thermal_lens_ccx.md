# CalculiX cross-check of the cover-slide thermal lens (`analysis/optics/thermal_lens_ccx.py`)

2° sector of the slide (C3D6 at the axis, C3D8 elsewhere), absorbed power in the bottom element row, rim at the mount temperature, *FILM h = 10 W/m²K on both faces. Same inputs as the finite-volume solve in thermal_lens.py.

| Case | Beam w on slide (mm) | P_abs (W) | Mesh (nodes / elements) | ΔT centre, CalculiX / FV (K) | D_eff, CalculiX / FV (1/m) | Central curvature D0 (1/m) | Focus shift, CalculiX / FV (mm) |
|---|---|---|---|---|---|---|---|
| 3.2 mm beam, fogged 0.5 % | 1.27 | 2.50 | 1833 / 840 | 434.1 / 432.2 | 1.731 / 1.777 | 3.529 | 22.9 / 23.4 |
| 5 mm beam, fogged 0.5 % | 1.98 | 2.50 | 1833 / 840 | 367.9 / 366.5 | 0.698 / 0.706 | 1.446 | 10.3 / 10.4 |
| 3.2 mm beam, light film 0.05 % | 1.27 | 0.25 | 1833 / 840 | 43.4 / 43.2 | 0.173 / 0.178 | 0.353 | 2.7 / 2.8 |
| 2.5 mm beam (drawn), light film 0.05 % | 0.99 | 0.25 | 1833 / 840 | 47.2 / 47.0 | 0.285 / 0.297 | 0.578 | 4.4 / 4.6 |
