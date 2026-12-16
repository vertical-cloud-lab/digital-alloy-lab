# Custom copper DED (issue 469)

**Work in progress (6-hour run started 2026-12-16 21:00 UTC).** This README will start with the
answer: which machine the lab should build first, custom copper DED or the custom aluminum LPBF
of PR 294, and the leading DED design and its cost.

Planned layout:

| Folder | Contents |
|---|---|
| `process/` | One-page summary of how the desktop LPBF and the CNT growth instrument were developed |
| `survey/` | Commercial, research and open-source copper DED; the physics of copper |
| `routes/` | Laser powder, laser wire, arc wire and other routes compared |
| `lab-fit/` | Alloy discovery, feedstock from the atomizer, the robot arms |
| `design/` | Architecture, BOM with live prices, power and cooling budgets |
| `cad/` | CadQuery CAD, interference and reach checks |
| `sim/` | Melt pool, powder stream, shielding gas and wall distortion models |
| `safety/` | Laser and arc safety, fume, gas, powder |
| `fast-track/` | Cheapest setup for a dense copper test wall; Pareto table |
| `compare/` | Copper DED against PR 294's aluminum LPBF |
| `media/` | Text-free animation |
| `pings/` | Drafted child pings, not posted |
| `edison/` | Edison queries (credits were exhausted; see its README) |
