# FT-1's recoat in MuJoCo: today's hopper against a dose chamber

Written by `mujoco/sequence.py`: each axis a slide joint playing ftctl's trapezoid moves (Motion: return 104 mm/s, spread 40 mm/s, 1000 mm/s2; pistons 5 mm/s, 200 mm/s2, 0.10 s settle), in Supervisor.build()'s order. Chamber 30 mm along the stroke, dose factor 2 (layout_time.py).

| Bed | Feed | Stroke (mm) | Return | Steps | Settle | Dose | Spread | Host | Recoat (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| t3 | hopper | 140.5 | 1.46 | 0.024 | 0.10 | 0.05 | 3.55 | 0.50 | **5.68** |
| t3 | dose chamber | 151.0 | 1.56 | 0.069 | 0.10 | 0.00 | 3.81 | 0.50 | **6.04** |
| d40 | hopper | 66.6 | 0.74 | 0.024 | 0.10 | 0.35 | 1.71 | 0.50 | **3.42** |
| d40 | dose chamber | 79.0 | 0.86 | 0.034 | 0.10 | 0.00 | 2.02 | 0.50 | **3.51** |

Cord against the raised dose (MuJoCo mj_geomDistance; negative = the dose would push into the cord):

- t3, dose 0.219 mm: cord at the start, 1.5 mm behind the back lip: +0.64 mm; cord over the pocket's middle: -0.21 mm; cord 1 mm in front of the front lip: +0.26 mm
- d40, dose 0.059 mm: cord at the start, 1.5 mm behind the back lip: +0.73 mm; cord over the pocket's middle: -0.05 mm; cord 1 mm in front of the front lip: +0.38 mm
