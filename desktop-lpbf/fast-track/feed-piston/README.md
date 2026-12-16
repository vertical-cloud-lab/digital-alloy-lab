# A rising powder-feed piston (dose chamber) instead of FT-1's vibrated hopper (issue 422)

Work in progress (2026-12-16). Ronnie Guymon pointed out that the Concept Laser M2 in the Crabtree building feeds
powder from a pocket beside the bed that rises by one dose each layer, which the recoater then sweeps across the
plate. This folder checks that idea against FT-1's Ø40 hopper with its 1.5 mm slit and pulsed vibration (PR 418, DEM
in PR 355, doser in PR 354, bed and recoater Pareto in PR 400, two-sided recoat in PR 425): precedents, DEM, MuJoCo,
a CadQuery concept and a head-to-head. The recommendation will go at the top when the work is done.

| Folder | What it holds |
|---|---|
| [`edison/`](edison/) | The three literature queries. Not run: Edison returned 402, "Insufficient ACU Balance" (0.80 of the 1.00 ACU a task needs), on 2026-12-16 |
