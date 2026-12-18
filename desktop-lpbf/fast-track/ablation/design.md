# Experiment design: FT-1 ablation study (issue 558)

Written 2026-12-18 01:00 UTC, before the ORC jobs ran.

## The baseline

The baseline is FT-1 as `bom-full/` and `budget-35k/` have it on 2026-12-17:
- 446 unique parts, 1,943 pieces (2,236 with spares).
- $34,001 of `now` hardware: $34,951 with tax and shipping, $34,746 before the scan controller board.
- $24,946 `later`.

It has the Ø40 and T3 beds, a 200 °C plate, the silicone-cord recoater with a vibrated hopper, the slot nozzle with its collector, a low sintered diffuser, the vent through the top of the door, and HEPA and a check valve on the exhaust. The scan head is square to the plate (the 1° shim isn't in the BOM). The window is Ø100 mm with two cover slides, and the scan-head frame is 80/20 on a maple bench.

## The candidates

[`candidates.csv`](candidates.csv) lists 33 design elements and 7 safety items, generated from [`model/ablations.py`](model/ablations.py).

Each candidate is one of four kinds:
- **candidate:** removable or simplifiable.
- **deferred:** already `later`, so the question is whether to ever buy it.
- **absent:** not in FT-1, so the question is whether to add it.
- **safety:** required by the LSO or EHS. These are never ablated, only checked for redundancy beyond the requirement.

## One factor at a time (OAT)

Each candidate is applied alone to the baseline. For each metric, the performance side comes from the stream that owns it (table below). The savings side comes from [`model/cost_parts.py`](model/cost_parts.py):
- unique parts, pieces, `now` and `later` dollars from `bom-full.csv` and `budget-35k/out/plan-rows.csv`;
- assembly hours, an estimate from minutes per piece by category plus commissioning hours.

## Factorials where the physics couples the factors

| Stream | Design | Factors |
|---|---|---|
| gas | full factorial 2³ on the Ø40 box (T3 baseline and G1 if time allows) | door-top vent × diffuser or bare port × 20 or 10 L/min |
| optics_melt | full factorial 2⁵ × 4 plate surfaces | head tilt 0 or 1° × cover slide × window wedge 0 or 2° × return ring × 16 mm keep-out |
| structure | OAT plus pairs (modal → spot error) | braces, foot plates, joint class (fewer screws), bench support, welded frame |
| melt | 2 × 2 | plate at 25 or 200 °C × absorptivity 0.14 or 0.199 (Eagar–Tsai), plus laserbeamFoam at 25 °C |
| recoat_control | OAT on the cord baseline with 501's `posterior_v1` powder | cord, steel blade, two-sided, hopper vibration on or off |

## Screening across the whole machine

A system model, [`model/system_model.py`](model/system_model.py), adds each ablation's effect on every metric. The interaction terms come from the factorials above. Each effect carries an uncertainty set by its label:

| Label | Uncertainty |
|---|---|
| simulated | ±15 % |
| model | ±35 % |
| estimate | ±60 % |

Morris elementary effects (r = 64 trajectories) and Saltelli–Sobol indices (N = 2¹³) run over the candidate switches and those uncertainties, in an ORC CPU array of bootstrap replicates. They rank which ablations drive each metric and its chance of breaking an acceptance limit.

## Metrics and acceptance limits

The limits are taken from the repo where it states one; each stream's README names its source.

| Metric | Limit | Source |
|---|---|---|
| O₂ at the bed | below FT-1's lasing threshold; purge time within FT-1's expectation | gas stream, `README.md` gas section |
| Layer quality | coverage and holes no worse than the cord baseline by more than 5 points | 502 metrics |
| Melt pool | Tang ≤ 1 at a 0.10 mm hatch; King < 30; depth ≥ the 30 µm layer | `process/` |
| Plate distortion | in-build curl below the 30 µm layer (recoater strike) | 503 CalculiX |
| Power back into the fiber | the laser's back-reflection limit | back-reflection README |
| Head-to-bed spot error | the repo's limit | `fixturing.md` |
| Availability | no worse than the baseline by more than 2 points | `reliability/availability_model.py` |
| Build hours, argon per build | reported, no hard limit | `ftctl` simulator |
| Cost, parts, pieces, assembly hours | the savings side | `cost_parts.py` |

**The lean FT-1** is the largest set of candidates whose combined effect keeps every metric inside its limit with 90 % probability under the system model.

Every number is labeled **simulated** (a physics simulation, here or in issues 501–503), **model** (analytic or reduced-order) or **estimate** (judgment, vendor or literature).
