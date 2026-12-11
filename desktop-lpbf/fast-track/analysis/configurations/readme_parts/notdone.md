## Not done

State at 22:20 UTC on 2026-12-11. Cases marked "running" land in later commits on the same branch.

| Area | Not done | Why it matters |
|---|---|---|
| Gas | A finer mesh for the Ø40 box (running), whose sheet speed and shear still move 5 to 9 % a refinement. | The Ø40 gas numbers are good to about 10 %, not better. |
| Gas | The three-bar bed on today's CAD at the medium mesh (running) and the fine mesh; today's case is coarse only. | Its peak shear (0.122 Pa) is the one number over the lift range's top, and it rests on one coarse mesh. |
| Gas | The cube at 120 % flow; `PR266`'s flow. | |
| Thermal | The Ø25 sleeve, a block held below 200 °C, a 15 mm tall build, and a third mesh level for the warm-ups (running). | |
| Thermal | `FT-0` beyond its heater set point: it has no recoater, piston stage or build cycle in the model. | |
| Structure | Mesh checks of the joint-range, added-mass and slot-joint cases, which ran at 12 mm only. The fully bonded frame did not mesh. | Those cases differ from mesh-checked ones only in spring stiffness or a point mass. |
| Structure | `FT-1V`'s cube and `PR266`'s frame. | |
| Powder | Any new DEM run: 316L, the Ø40 hopper with a 1.5 mm slot or a shutter, layers of 30 µm or of 50 µm and more. | The powder columns are PR 355's AlSi10Mg results and hand scaling. |
| Process | 316L beyond an estimate; optics losses; a keyhole or spatter model. | |
| `PR266` | Thermal, gas and structure numbers. Its row has only what its own branch reports: cost, schedule, shop hours, power. | The reference machine is compared on cost and time, not on physics. |

pycalphad, which the request allowed, was not used: no column depends on phase equilibria.
