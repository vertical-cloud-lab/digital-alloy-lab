## Not done

State at the end of the run, 01:00 UTC on 2026-12-12. Nothing is still running.

| Area | Not done | Why it matters |
|---|---|---|
| Gas | A mesh fine enough near the powder to settle the peak shear on the Ø40 bed. It still moves 4 % (box) and 11 % (cube) between the two finest meshes. | Sheet speeds are settled to 1.0 to 1.4 %. The peak shear is given as a range: 0.064 to 0.067 Pa in the box, 0.067 to 0.076 Pa in the cube. |
| Gas | A mesh study that settles the three-bar bed's peak shear on today's CAD. Three meshes give 0.122, 0.109 and 0.142 Pa, and the fine case ran 650 iterations where the others ran 800. | The table quotes the repo's fine mesh of the same nozzle fix (0.106 Pa). The peak is at the top of the lift range (0.118 Pa) and possibly over it. |
| Gas | `PR266`'s flow; 316L's lift range; flow rates other than the design's (one case at 120 % in the cube). | |
| Thermal | Layer-by-layer runs for each class of laser (the per-laser drift comes from the steady sweeps), and a build taller than 10 mm on the Ø40 bed (the 15 mm case did not finish). `FT-1V`'s and `FT-0`'s set points rest on the Ø40 bed's mesh check. | |
| Thermal | `FT-0` beyond its heater set point: it has no recoater, piston stage or build cycle in the model. | |
| Structure | Mesh checks of 36 probe and variant cases, which ran at 12 mm only ([`struct/README.md`](struct/README.md) lists them). The fully bonded frame did not mesh. | Every case in the table has a mesh check; the probes differ from checked cases only in a spring stiffness or a point mass. |
| Structure | `FT-1V`'s cube and `PR266`'s frame. | |
| Powder | A DEM run of the Ø40 hopper's shutter, of a narrower slit for 316L, of AlSi10Mg with no pulse, of a drier or more cohesive lot, of the return stroke, or of layers of 50 µm and more. Issue 413 ran the re-cut 1.5 mm slit for 316L and three AlSi10Mg lots. | The parked-dose columns are issue 413's DEM; the rest are PR 355's AlSi10Mg results and hand scaling. Whether the shutter doses 316L well is open. |
| Process | 316L beyond an estimate; optics losses; a keyhole or spatter model. | |
| `PR266` | Thermal, gas and structure numbers. Its row has only what its own branch reports: cost, schedule, shop hours, power. | The reference machine is compared on cost and time, not on physics. |

pycalphad, which the request allowed, was not used: no column depends on phase equilibria.
