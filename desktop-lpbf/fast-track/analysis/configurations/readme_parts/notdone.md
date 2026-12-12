## Not done

State at 00:15 UTC on 2026-12-12. One case is still running: the fine mesh of the three-bar bed's gas flow on today's CAD. If it finishes, it lands in a later commit on the same branch.

| Area | Not done | Why it matters |
|---|---|---|
| Gas | A mesh fine enough near the powder to settle the peak shear on the Ø40 bed. It still moves 4 % (box) and 11 % (cube) between the two finest meshes. | Sheet speeds are settled to 1.0 to 1.4 %. The peak shear is given as a range: 0.064 to 0.067 Pa in the box, 0.067 to 0.076 Pa in the cube. |
| Gas | A fine mesh for the three-bar bed on today's CAD. Its peak shear fell 12 % from coarse to medium. | The table quotes the repo's fine mesh of the same nozzle fix (0.106 Pa); today's medium mesh gives 0.109 Pa. |
| Gas | `PR266`'s flow; 316L's lift range; flow rates other than the design's (one case at 120 % in the cube). | |
| Thermal | Layer-by-layer runs for each class of laser (the per-laser drift comes from the steady sweeps), and a build taller than 10 mm on the Ø40 bed (the 15 mm case did not finish). `FT-1V`'s and `FT-0`'s set points rest on the Ø40 bed's mesh check. | |
| Thermal | `FT-0` beyond its heater set point: it has no recoater, piston stage or build cycle in the model. | |
| Structure | Mesh checks of 36 probe and variant cases, which ran at 12 mm only ([`struct/README.md`](struct/README.md) lists them). The fully bonded frame did not mesh. | Every case in the table has a mesh check; the probes differ from checked cases only in a spring stiffness or a point mass. |
| Structure | `FT-1V`'s cube and `PR266`'s frame. | |
| Powder | Any new DEM run: 316L, the Ø40 hopper with a 1.5 mm slot or a shutter, layers of 30 µm or of 50 µm and more. | The powder columns are PR 355's AlSi10Mg results and hand scaling. |
| Process | 316L beyond an estimate; optics losses; a keyhole or spatter model. | |
| `PR266` | Thermal, gas and structure numbers. Its row has only what its own branch reports: cost, schedule, shop hours, power. | The reference machine is compared on cost and time, not on physics. |

pycalphad, which the request allowed, was not used: no column depends on phase equilibria.
