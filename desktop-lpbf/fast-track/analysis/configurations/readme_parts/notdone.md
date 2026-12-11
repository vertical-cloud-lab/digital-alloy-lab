## Not done

State at 21:00 UTC on 2026-12-11. Cases marked "running" land in later commits on the same branch.

| Area | Not done | Why it matters |
|---|---|---|
| Gas | The cube's fine mesh (running). A finer mesh for the Ø40 box, whose sheet speed and shear still move 5 to 9 % a refinement. | The Ø40 gas numbers are good to about 10 %, not better. |
| Gas | The three-bar bed on today's CAD at medium and fine meshes; today's case is coarse only. | Its peak shear (0.122 Pa) is the one number over the lift range's top, and it rests on one coarse mesh. |
| Gas | The cube at 120 % flow; `PR266`'s flow. | |
| Thermal | The three-bar bed's warm-up (running; the table has the repo's 8.9 and 15.1 min), `FT-1V`'s and `FT-0`'s set points (running), the Ø25 sleeve. | |
| Thermal | The layer-by-layer transients over a build, and the mesh and time-step checks of the laser sweeps and warm-ups (running). | The plate-drift numbers come from steady sweeps; they are checked against the repo's earlier runs (within 4 %), not yet against a finer mesh. |
| Structure | The slot-and-nut joints inside the flat-stacked mount, the 7 mm mesh, and the last joint cases (running). The fully bonded frame did not mesh. | The flat mount's 48.6 Hz treats its stack as one solid piece. |
| Structure | `FT-1V`'s cube and `PR266`'s frame. | |
| Powder | Any new DEM run: 316L, the Ø40 hopper with a 1.5 mm slot or a shutter, layers of 30 µm or of 50 µm and more. | The powder columns are PR 355's AlSi10Mg results and hand scaling. |
| Process | 316L beyond an estimate; optics losses; a keyhole or spatter model. | |
| `PR266` | Thermal, gas and structure numbers. Its row has only what its own branch reports: cost, schedule, shop hours, power. | The reference machine is compared on cost and time, not on physics. |

pycalphad, which the request allowed, was not used: no column depends on phase equilibria.
