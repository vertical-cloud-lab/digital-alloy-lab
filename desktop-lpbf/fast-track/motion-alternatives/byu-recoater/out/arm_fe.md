# The BYU arm's stiffness at the blade (CalculiX, model)

Written by [`../fe/arm_fe.py`](../fe/arm_fe.py). The base FE's hopper, clamp, mesh, materials and loads ([`pareto/bed-recoater/sim/fea/blade_fe.py`](../../../../pareto/bed-recoater/sim/fea/blade_fe.py)), with the BYU arm in place of the upright, held at the seat's three balls. Bonded joints, so lower bounds on the compliance. 1 N spread along the blade line. The seat's contacts are added by Hertz (model, `seat_compliance()`).

| bed | arm | lift, arm on a rigid seat: mean (max) µm/N | seat contacts µm/N | BYU total, mean µm/N | base FE (Zaber upright, carriage rigid): mean (max) µm/N | drag: back / lift µm/N |
|---|---|---:|---:|---:|---:|---:|
| T3 | MK-46 (60 mm riser) | 9.4 (16.3) | 2.8 | **12.2** | 16.8 (26.1) | 11.5 / -0.9 |
| Ø40 | MK-47 (no riser) | 6.9 (9.8) | 3.3 | **10.2** | 11.0 (14.8) | 3.4 / -0.2 |

**The 50 N hit along x at the blade, with the seat jammed** (this model's rigid seat; von Mises, MPa; the 1 N case scaled, linear). 6061-T6 yields at 276 MPa, 304 sheet at about 205 MPa (annealed, minimum).

| bed | 6061 parts: max away from the balls (99.9th percentile) | where (x, y, z, mm, FE frame) | 304 hopper sheet: max away from the balls (99.9th percentile) |
|---|---:|---|---:|
| T3 | 123 (45) | [7.8, 57.6, 87.2] | 143 (90) |
| Ø40 | 78 (36) | [-7.8, 46.6, 27.2] | 168 (60) |

- Seat (model): 9.8 N per contact from 46 N of magnet pull (estimate) and the arm's weight; 11.1 N/µm per contact, 16.6 N/µm per ball upright; 3,010 N·m/rad in tilt about x; the blade line's middle is 91.5 mm in front of the balls' centroid.
- Elements: 145718, 49348 (quadratic tetrahedra); every run's `ccx_ok` is in the JSON.
