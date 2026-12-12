# Decision video v3.1: every chart slide, checked

Stills from `decision.mp4` at the middle of each panel state's passage, in [`contact-charts-1.jpg`](contact-charts-1.jpg), [`contact-charts-2.jpg`](contact-charts-2.jpg), [`contact-charts-3.jpg`](contact-charts-3.jpg), [`contact-charts-4.jpg`](contact-charts-4.jpg). Built by `contact.py`.

| Slide | At | States | Panel headings | Panel labels | Estimate tags | Tool and setup | How to read | Source line |
|---|---|---|---|---|---|---|---|---|
| `machine-cost` | 3:24 | 2 | How it is computed / How to read it | Tool, Bought, Laser, Made, Bars, Blue, PR 266, Left out | 2 | yes | yes | fast_track.py costs() on parts.csv; orders/mock_orders.py for FT-1, Ø40 · data/machines.csv |
| `window` | 6:51 | 3 | Tool and model / Calibration and limits / How to read it | Tool, Model, Inputs, Fit, Keyhole, Fusion, Materials, Rows, Blue, Light blue, Lines | 3 | yes | yes | Eagar–Tsai model (process/meltpool.py) · analysis/out/configurations/README.md §1 |
| `buildrate` | 8:26 | 2 | How it is computed / How to read it | Rate, Setting, 200 W, Larger spot, Bars, Blue, Orange, Middle pair | 2 | yes | yes | Eagar–Tsai model · analysis/out/configurations/process/process_by_laser.csv (README.md §1) |
| `hours` | 10:40 | 1 | How it is computed | Hours, Flat, Still machined, Bars | 1 | yes | yes | fab/hours.py via flat/hours_flat.py · flat/README.md §Hours and calendar days saved |
| `gantt` | 12:46 | 2 | How it is computed / How to read it | Tool, Case, Approvals, Steps, Rows, Blue, Dates, Thin gray, Shading | 2 | yes | yes | flat/schedule_flat.py on cad/ft_progression.py's tasks · flat/README.md §The 3-week schedule |
| `first-coupons` | 13:46 | 2 | How it is computed / How to read it | Tool, Laser, Hours, Approvals, Bars, Blue, Line | 1 | yes | yes | flat/schedule_flat.py · flat/README.md §The 3-week schedule (first coupons by run) |
| `sims-intro` | 14:29 | 1 | (table) tool: the table itself: each model's tool, and what it rests on / reading: the footnote: how every chart in the chapter reads | (none) | 0 | yes | yes | analysis/out/configurations/README.md §1–8 (the final simulation run, PR 377) |
| `sims-build` | 15:06 | 3 | Tool and model / Loads and materials / How to read it | Tool, Model, Mesh, Heaters, Losses, Absorbed, Contact, Materials, Bars, Blue, Orange, 10 K | 2 | yes | yes | ft_thermal.py · analysis/out/configurations/README.md §2 and §8 · thermal/README.md |
| `sims-build-est` | 16:27 | 2 | How to read it / What it rests on | Bars, Blue, Gray, Tool, Absorbed, No pause, In a layer, To settle it | 3 | yes | yes | ft_thermal.py · analysis/out/configurations/README.md §2 and §8 · thermal/README.md |
| `sims-frame` | 16:58 | 3 | Tool and model / Joints, feet and material / How to read it | Tool, Model, Mesh, Head, Joints, Feet, Foot plates, Material, Bars, Line, Feet, Blue, Mode 1 | 4 | yes | yes | CalculiX 2.21 · analysis/out/configurations/README.md §4 and §8 · struct/README.md |
| `sims-gas` | 18:15 | 4 | Tool and model / Mesh and its check / Against what / How to read it | Tool, Model, Flow, Walls, Meshes, Runs, Ø40 box, Not settled, Peak, Lift range, Cohesion, Bars, Wash, Blue | 1 | yes | yes | OpenFOAM v2406 (simpleFoam, k-ω SST) · analysis/out/configurations/README.md §3 and §8 |
| `sims-spatter` | 19:43 | 2 | Tool and model / How to read it | Tool, Physics, Droplets, Bars, Blue, Orange, Mesh, Check | 1 | yes | yes | gas_spatter.py on OpenFOAM's flow · analysis/out/configurations/README.md §3 and §8 |
| `sims-powder` | 20:19 | 3 | Tool and model / Contact and settings / How to read it | Tool, Model, Grains, Check, Contact, Stiffness, Vibrator, Rows, A stroke, A fill | 2 | yes | yes | LAMMPS DEM (PR 355, no new run) · desktop-lpbf/powder-deposit.md §1, §6 and §7 |
| `config-cost` | 22:55 | 2 | How it is computed / How to read it | Tool, Shop time, Laser swap, Chiller, E, Colors, Gray, Blue name | 2 | yes | yes | configs.py build() · video/decision/out/configurations.csv |
| `allin` | 23:45 | 2 | How it is computed / How to read it | Tool, Build, Total, Bars, Blue, Gray, The plan | 1 | yes | yes | lean/lean_cost.py · lean/out/summary.json (variant 1) · lean/README.md §The answer |
| `config-dates` | 24:32 | 2 | How it is computed / How to read it | A to C, D, used, D, new, D, then, F, Bars, Blue, Line, E | 3 | yes | yes | configs.py · flat/out/schedule_flat.json · sourcing/2026-12-11-120v-lasers.md §3 and §8 |
| `config-perf` | 25:15 | 1 | (table) tool: the source line: the Eagar-Tsai, thermal and power results by laser / reading: column units and the footnote (316L and oxygen are estimates) | (none) | 0 | yes | yes | analysis/out/configurations/configurations.csv (README.md §1, §2 and §6, by laser) |

17 chart slides, 37 stills. Every one names its tool and setup, says how to read it, and has a source line.
