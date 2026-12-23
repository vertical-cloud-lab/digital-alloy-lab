# `N1-debris-filter`: debris-filtering bottom nozzle (stand-in: Westinghouse AMBN)

*One of six part pages in the [synthesis of the anchor wave on DAL issue 569](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 4 of 6.** Thread 1 counts 19,030 a year (bottom nozzles and lower tie plates, world) at $7,820 each printed: $149M a year at the mid estimates (low $53.4M, high $322M; estimates). Thread 3's route costs $3.60M and takes 2,310 days at the mid case ($1.17M-$6.03M; 1,220-3,400 days), and the rows BYU runs, alone or with an outside lab, are 2% of that cost. On the twin (simulated), for G4 (part qualified) BOFN gets there first, on day 1,222 at the median seed (10 of 12 seeds); pKGFN on day 1,335 and standard GP on day 1,482; the conventional lab on day 1,592 (7 of 12 seeds). For G5 (approved for service), no arm's median seed gets there within five years: at most 2 of 12 seeds get there (BOFN), and 0 for the conventional lab. Thread 4 ranks 9 letter targets, 3 of them in Utah or the rest of the Intermountain West; NovaTech (Lynchburg, VA) leads with a score of 16 of 25. FT-1 can't print Alloy 718 today, so on FT-1 the filter strip is test geometry only.
<!-- END generated: takeaway -->

| | |
|---|---|
| Field | nuclear fission |
| Material | Alloy 718 |
| FT-1 prints the part's alloy today? | no (Alloy 718); see [C6](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today) |
| Market rows count | bottom nozzles and lower tie plates loaded a year worldwide (one per fuel assembly), any route |
| Units a year, low / mid / high | 16,900 / **19,030** / 21,200 |
| Printed price vs conventional, mid | $7,820 vs $5,910 |
| Annual value (units x printed price), mid | $149M (low $53.4M, high $322M) |
| Qualification, mid (thread 3) | $3.60M and 2,310 days (76 months) |
| Twin, G4 part qualified (median seed) | fastest vertical-lab arm: BOFN day 1,222 (10/12 seeds); conventional lab 1,592 (7/12 seeds) |
| Twin, G5 approved for service (median seed) | fastest vertical-lab arm: not reached by day 1,826 in any vertical-lab arm (at most 2/12 seeds); conventional lab not reached by day 1,826 (0/12 seeds) |
| Letter-of-intent targets | 9 ranked, 3 in Utah or the Intermountain West (1 in Utah); first: NovaTech |
| Rank in this synthesis (PR 629's rule) | **4 of 6** (score 124.0); the same rank in 30 of 36 one-at-a-time moves, between 4 and 5 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** bottom nozzles and lower tie plates loaded a year worldwide (one per fuel assembly), any route.

| Customer type | Role | Units a year, low / **mid** / high | Printed price, mid | Added to the total |
|---|---|---|---|---|
| utilities: US PWR | end buyer (at each reload) | 3,000 / **3,130** / 3,300 | $10K | yes |
| utilities: US BWR | end buyer (at each reload) | 3,800 / **4,000** / 4,200 | $3,500 | yes |
| utilities: rest of world | end buyer (at each reload) | 10,100 / **11,900** / 13,700 | $8,700 | yes |
| fuel vendors | maker (sells the assembly; not added) | 16,900 / **19,030** / 21,200 | n/a | no |
| AM suppliers | maker (subset; not added) | 300 / **600** / 1,000 | n/a | no |
| utilities: Intermountain West (Arizona Public Service, Palo Verde) | end buyer (subset of US PWR; not added) | 190 / **204** / 220 | $10K | no |
| **all (total)** | | 16,900 / **19,030** / 21,200 | $7,820 | |

- **Price per part, printed:** $3,160 / **$7,820** / $15.2K; **conventional:** $3,160 / **$5,910** / $10.5K. Lead time: 6-12 weeks printed, against 12-26 weeks conventional.
- **Annual value (units x printed price):** $53.4M / **$149M** / $322M a year; at the mid estimates printing costs $36.3M a year more than the conventional route.
- **Incumbent supplier and process:** Made by the fuel vendors in their fabrication plants (Westinghouse Columbia SC, Framatome Richland WA, GNF Wilmington NC): cast or machined 304 stainless nozzles with drilled or etched filter plates. Printed: Westinghouse AMBN (Alloy 718, 8 lead use assemblies since 2024) and VVER-440 flow plates (more than 1,500 since 2023), Westinghouse StrongHold and Framatome printed BWR filters.
- **Qualification difficulty (thread 1's 1-5 scale):** 5.
- **Yearly benefit of a qualified new alloy or process, mid:** $12.6M, so one month sooner is worth $1.05M (thread 1's value of time, which thread 5 also uses).
- **Status:** sourced (US units); estimate (world, prices).

Source: thread 1, [`market/cross-field/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/README.md) ([PR 643](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/643), `0aeda12`).

## 2. Where it sits (thread 2)

![N1-debris-filter in place: the nozzle at the lower end of a 17x17 PWR fuel assembly on the core plate](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/N1-debris-filter-inplace.jpg)

*The nozzle at the lower end of a 17x17 PWR fuel assembly on the core plate: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/cross-field/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills)).*

- **Animation:** the part's own cut, `N1-debris-filter.mp4` (2:34, with `.srt` captions), and the full cut `cross-field-six-parts-full-cut.mp4` from 9:05, both on thread 2's draft release `anchors-cross-field-assemblies` on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published). Each cut runs the assembly, then the tests in thread 3's order.
- **Exploded view:** [`N1-debris-filter-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/N1-debris-filter-exploded.jpg); **real photos and drawings beside the render:** [`N1-debris-filter-evidence.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/N1-debris-filter-evidence.jpg).
- **Visibility:** in the assembly shot the part is never less than 21% visible (mean 81%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `b2f263b`) | Matrix (thread 3, `0e7478f`) |
|---|---|---|
| 1 | N1-T02 ct | N1-T02 CT and dimensional inspection of each nozzle |
| 2 | N1-T03 penetrant | N1-T03 Dye penetrant and visual inspection; 50x microstructure of a witness... |
| 3 | N1-T04 static | N1-T04 Mechanical tests of the nozzle |
| 4 | N1-T05 flowloop | N1-T05 Pressure drop |
| 5 | N1-T06 debrisloop | N1-T06 Debris capture efficiency with standard debris sets |
| 6 | N1-T07 fullloop | N1-T07 Full-assembly flow endurance |
| 7 | N1-T08 gsi191 | N1-T08 GSI-191 in-vessel test |
| 8 | N1-T10 reactor | N1-T10 Fabricate and insert lead use assemblies |
| 9 | N1-T11 pool | N1-T11 Lead use |

The order and the tests match.

Source: thread 2, [`assemblies/cross-field/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/test_order.csv) ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641), `b2f263b`).

## 3. How it gets qualified (thread 3)

**Planned route.** The fuel vendor's qualification under its 10 CFR 50 Appendix B program, then lead use under 10 CFR 50.59 and the plant's Technical Specifications: a strut-scale process window (strut diameter within about 10%), three confirmatory builds, unirradiated and irradiated tensile (N1-M05, the largest single cost), autoclave tests, strut mechanics and fatigue; CT, dye penetrant, mechanical tests and four loop campaigns (pressure drop, debris capture, flow endurance, GSI-191); then the 50.59 package, 8 lead use nozzles over one or two cycles with poolside inspections, and the region-reload review. Thread 3 sizes the test and lead-use nozzles on the AMBN: one 214 mm nozzle per build on the vendor's EOS M 290, 70-140 machine hours each. Reduced route: a second printed nozzle from the same vendor, machine and powder reuses the material data.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 25 rows) | $1.17M | **$3.60M** | $6.03M |
| Calendar days (critical path) | 1,220 | **2,310** | 3,400 |
| Months | 40 | **76** | 112 |

Gates, mid case (thread 3's `gates.csv`; day 0 is the start of qualification, not funding):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **20** (10-30) | $4,650 |
| G2 | process locked (machine or line, parameters, heat treatment, cleaning) | **210** (105-315) | $129K |
| G3 | design values in hand | **842** (470-1,215) | $1.12M |
| G4 | part qualified (qualification-article tests passed) | **842** (470-1,215) | $2.37M |
| G5 | approved for service (50.59 evaluation, lead use assemblies and region-reload review) | **2,310** (1,220-3,400) | $3.60M |

Part-level tests on the qualification articles, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | N1-T02 | CT and dimensional inspection of each nozzle: strut diameters within about 10 %, mesh openings | outside | $9,000-$36K | 10-30 |
| 2 | N1-T03 | Dye penetrant and visual inspection; 50x microstructure of a witness section | BYU + outside | $900-$6,000 | 3-10 |
| 3 | N1-T04 | Mechanical tests of the nozzle: axial load (handling and holddown), lateral bending, thimble-screw joint | BYU + outside | $2,400-$45K | 15-45 |
| 4 | N1-T05 | Pressure drop (loss coefficient) of the nozzle in a hydraulic flow loop at PWR Reynolds numbers | outside | $100K-$600K | 60-180 |
| 5 | N1-T06 | Debris capture efficiency with standard debris sets | outside | $50K-$250K | 30-90 |
| 6 | N1-T07 | Full-assembly flow endurance: flow-induced vibration and fretting wear of the rods at the nozzle | outside | $100K-$500K | 60-180 |
| 7 | N1-T08 | GSI-191 in-vessel test: fibrous and particulate debris head loss at the core inlet with the new nozzle | outside | $100K-$500K | 60-180 |
| 8 | N1-T10 | Fabricate and insert lead use assemblies (the AMBN: 8 at two US utilities from spring 2024) | outside | $138K-$568K | 90-365 |
| 9 | N1-T11 | Lead use: operation with poolside inspection at refueling outages (AMBN: four examined in fall 2025 and reinserted) | outside | $200K-$1.00M | 540-1460 |

**What BYU can run.** 1 of 25 rows at BYU alone, 8 with an outside lab (BYU for development and screening, an accredited lab for the record), 16 outside only. The rows BYU runs, alone or with an outside lab, are 2% of the mid cost.

- BYU alone: N1-M09 Density, porosity and microstructure.
- BYU + outside: N1-M01 Powder lot acceptance, IN718 with the fuel vendor's cobalt...; N1-P02 Strut-scale process window; N1-M02 Room-temperature tensile of printed 718; N1-M06 Strut and mesh mechanics; N1-M07 High-cycle fatigue of mesh struts; N1-M08 Chemistry of printed material, including Co against the...; N1-T03 Dye penetrant and visual inspection; 50x microstructure of...; N1-T04 Mechanical tests of the nozzle.

Source: thread 3, [`qualification/cross-field/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/figures/gantt_N1-debris-filter.png) ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642), `0e7478f`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 12 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates. Simulated.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **100** (72-221; 12/12) | **298** (266-351; 12/12) | **367** (332-408; 12/12) | **387** (354-433; 12/12) | **579** (508-639; 12/12) | **1,201** (1,107-1,425; 11/12) | **1,335** (1,138-not reached; 9/12) | **not reached** (not reached; 1/12) |
| BOFN (vertical lab) | **197** (142-248; 12/12) | **298** (275-308; 12/12) | **337** (316-379; 12/12) | **362** (346-407; 12/12) | **543** (492-600; 12/12) | **1,183** (987-1,431; 11/12) | **1,222** (987-1,550; 10/12) | **not reached** (not reached; 2/12) |
| standard GP (vertical lab) | **185** (131-252; 12/12) | **408** (334-530; 12/12) | **518** (428-609; 12/12) | **544** (460-627; 12/12) | **690** (674-753; 12/12) | **1,438** (1,140-not reached; 9/12) | **1,482** (1,140-not reached; 7/12) | **not reached** (not reached; 0/12) |
| conventional lab | **200** (190-212; 12/12) | **544** (453-668; 10/12) | **603** (511-724; 10/12) | **678** (587-838; 10/12) | **800** (748-1,072; 10/12) | **1,592** (1,275-not reached; 7/12) | **1,592** (1,275-not reached; 7/12) | **not reached** (not reached; 0/12) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $1.05M a month: pKGFN 8.4 months, $8.87M; BOFN 12.2 months, $12.8M; standard GP 3.6 months, $3.81M. "At least": the conventional lab's median seed misses G4, so the months are counted to day 1,826 only. The fastest arm to G4 here is BOFN (vertical lab).

**Caveat for this part.** FT-1 can't print Alloy 718 today; the twin's truth supplies its window, with a placeholder cobalt limit. The pressure drop is computed from the printed struts by a screen formula, not measured in a flow loop. Thread 3's G5 holds lead use over refueling outages after irradiated tensile at G3, so in five years only 0-2 seeds of 12 reach G5 in any arm, though 7-10 reach G4. The twin reads thread 3 at `2b3bc42`, where N1-T01's test nozzles took 20-60 days, not 30-80 (C7).

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_N1-debris-filter.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_floor_N1-debris-filter.png), with each station marked by the nodes it serves ([`stations.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/stations.md) maps every node to today's DAL equipment).

Source: thread 5, [`vertical-lab/out/parts6-beyond/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/summary.json) ([byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589), `97ef29c`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 15) | NovaTech | Lynchburg, VA | national | 16 (4 x 4) | Program manager for the DOE printed fuel-component projects | A letter of collaboration: debris-capture and pressure-drop tests on printed filter strips in its loops, and the test procedure. |
| 2 (overall 25) | Arizona Public Service | Tonopah, AZ | intermountain west | 15 (3 x 5) | Nuclear fuel management or fuel reliability engineering lead | A statement of its debris-failure history as far as releasable, its interest in a finer filter at reload, the acceptance route it would expect from a vendor, and a technical contact. |
| 3 (overall 34) | Utah State University | Logan, UT | utah | 12 (4 x 3) | Director of the Experimental Fluid Dynamics Laboratory | A letter of collaboration: design and run pressure-drop and debris-capture tests on printed filter strips, with validation-grade uncertainty, and student effort. |

9 targets for this part, 3 of them in Utah or the rest of the Intermountain West (1 in Utah); 3 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): NovaTech (16); Arizona Public Service (15); Southern Nuclear (12).

Source: thread 4, [`market/cross-field/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi_targets.csv), with the sector letter templates in [`market/cross-field/loi/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi) ([PR 640](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/640), `ce06ab7`). Roles only; nobody has been contacted.

## 6. Where the threads disagree for this part

Status at the threads' heads (second round). For all six parts, the 182 volume figures in thread 4's letters match thread 1's head, and thread 2's animated test order matches thread 3's head ([C8](CONSISTENCY.md#c8-small-differences-with-no-downstream-effect)). For this part:

- **[C4. Values of time: the twin against thread 1's head](CONSISTENCY.md#c4-values-of-time-the-twin-against-thread-1s-head):** the twin's campaigns were recorded with N1's earlier value of a month ($1.2M, thread 1 at `ae11b5c`), but its tables use the head's $1.05M; they match.
- **[C5. Calendar time: thread 3's mid case against the twin's days](CONSISTENCY.md#c5-calendar-time-thread-3s-mid-case-against-the-twins-days):** thread 3's mid case reaches G5 on day 2,310, already past the twin's five-year horizon.
- **[C6. Printability: what FT-1 can print today](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today):** resolved (threads 1 and 4): the full-size filter strip's geometry prints on FT-1 in 316L, and the Alloy 718 strut coupons and nozzles come from partners' machines.
- **[C7. The twin ran on thread 3 at 2b3bc42, not its head](CONSISTENCY.md#c7-the-twin-ran-on-thread-3-at-2b3bc42-not-its-head):** open: thread 3's N1-T01 now takes 30-80 days instead of 20-60, a step the twin's G4 program reads; the grid was not rerun.
- **[C9. N1's printed price against the cost of printing one](CONSISTENCY.md#c9-new-n1s-printed-price-against-the-cost-of-printing-one):** new and open: thread 1's printed price, $7,820 at the mid ($3,160-$15,200), is below thread 3's cost of one nozzle's M 290 build at service-bureau rates ($11,500-$45,000). A higher price would raise N1's value and score, not lower them.
