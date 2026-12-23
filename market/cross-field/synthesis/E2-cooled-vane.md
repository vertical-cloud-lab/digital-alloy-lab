# `E2-cooled-vane`: cooled first-stage turbine vane (stand-ins: Siemens SGT-800 vane 1; PSM's 501F-class row-1 vane)

*One of six part pages in the [synthesis of the anchor wave on DAL issue 569](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 2 of 6.** Thread 1 counts 33,800 a year (row-1 vane segments, any route) at $51.3K each printed: $1.73B a year at the mid estimates (low $525M, high $6.05B; estimates). Thread 3's route costs $1.50M and takes 1,292 days at the mid case ($485K-$2.52M; 645-1,940 days), and the rows BYU runs, alone or with an outside lab, are 2% of that cost. On the twin (simulated), for G4 (part qualified) no arm's median seed gets there within five years: at most 2 of 12 seeds get there (BOFN), and 0 for the conventional lab. For G5 (approved for service), no arm's median seed gets there within five years: only 1 of 12 seeds gets there (pKGFN), and 0 for the conventional lab. Thread 4 ranks 11 letter targets, 6 of them in Utah or the rest of the Intermountain West; Xcel Energy (Keenesburg, CO) leads with a score of 20 of 25. FT-1 can't print the superalloy today, and thread 2's rebuilt vane doesn't fit it even as a full-size slice, so FT-1 prints a trailing-edge coupon in 316L as a geometry check.
<!-- END generated: takeaway -->

| | |
|---|---|
| Field | energy |
| Material | nickel superalloy (PSM's own, not public; C1) |
| FT-1 prints the part's alloy today? | no (nickel superalloy); see [C6](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today) |
| Market rows count | first-stage vane or nozzle segments made a year worldwide (sets x segments per set), new engines plus hot-gas-path replacements, any route; printed share today under 1 % (est.) |
| Units a year, low / mid / high | 19,800 / **33,800** / 65,600 |
| Printed price vs conventional, mid | $51.3K vs $51.3K |
| Annual value (units x printed price), mid | $1.73B (low $525M, high $6.05B) |
| Qualification, mid (thread 3) | $1.50M and 1,292 days (42 months) |
| Twin, G4 part qualified (median seed) | fastest vertical-lab arm: not reached by day 1,826 in any vertical-lab arm (at most 2/12 seeds); conventional lab not reached by day 1,826 (0/12 seeds) |
| Twin, G5 approved for service (median seed) | fastest vertical-lab arm: not reached by day 1,826 in any vertical-lab arm (at most 1/12 seeds); conventional lab not reached by day 1,826 (0/12 seeds) |
| Letter-of-intent targets | 11 ranked, 6 in Utah or the Intermountain West (3 in Utah); first: Xcel Energy |
| Rank in this synthesis (PR 629's rule) | **2 of 6** (score 6,927.7); the same rank in 35 of 36 one-at-a-time moves, between 1 and 2 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** first-stage vane or nozzle segments made a year worldwide (sets x segments per set), new engines plus hot-gas-path replacements, any route; printed share today under 1 % (est.).

| Customer type | Role | Units a year, low / **mid** / high | Printed price, mid | Added to the total |
|---|---|---|---|---|
| gas-turbine OEMs | end buyer and maker (new engines; cast by foundries) | 9,900 / **15,600** / 25,600 | $30K | yes |
| plant owners (through OEM service agreements) | end buyer (replacement at hot-gas-path inspections) | 6,435 / **11,830** / 26,000 | $80K | yes |
| aftermarket upgraders and independent service providers | end buyer and maker (PMA replacement and upgrade sets) | 3,465 / **6,370** / 14,000 | $50K | yes |
| foundries and AM suppliers | maker for others (subset; not added) | 50 / **300** / 1,500 | n/a | no |
| **all (total)** | | 19,800 / **33,800** / 65,600 | $51.3K | |

- **Price per part, printed:** $26.5K / **$51.3K** / $92.2K; **conventional:** $26.5K / **$51.3K** / $92.2K. Lead time: 8-16 weeks printed, against 40-90 weeks conventional.
- **Annual value (units x printed price):** $525M / **$1.73B** / $6.05B a year.
- **Incumbent supplier and process:** Investment cast (equiaxed or directionally solidified) by Howmet, Precision Castparts, Doncasters, CPP (bought by GE Aerospace in 2026), Chromalloy and OEM foundries, then machined, coated (TBC) and laser-drilled. Printed row-1 vanes are in field validation: PSM's GTOP7 row-1 vane (past 25,000 h), Siemens SGT-800 vane 1 and printed IN939 vanes (30,000 h), Baker Hughes NovaLT12 sectors (20,000 h).
- **Qualification difficulty (thread 1's 1-5 scale):** 5.
- **Yearly benefit of a qualified new alloy or process, mid:** $28.8M, so one month sooner is worth $2.40M (thread 1's value of time, which thread 5 also uses).
- **Status:** estimate.

Source: thread 1, [`market/cross-field/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/README.md) ([PR 643](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/643), `0aeda12`).

## 2. Where it sits (thread 2)

![E2-cooled-vane in place: the vane in the first turbine stage of a 501F-class gas turbine](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/E2-cooled-vane-inplace.jpg)

*The vane in the first turbine stage of a 501F-class gas turbine: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/cross-field/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills)).*

- **Animation:** the part's own cut, `E2-cooled-vane.mp4` (1:54, with `.srt` captions), and the full cut `cross-field-six-parts-full-cut.mp4` from 3:28, both on thread 2's draft release `anchors-cross-field-assemblies` on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published). Each cut runs the assembly, then the tests in thread 3's order.
- **Exploded view:** [`E2-cooled-vane-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/E2-cooled-vane-exploded.jpg); **real photos and drawings beside the render:** [`E2-cooled-vane-evidence.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/E2-cooled-vane-evidence.jpg).
- **Visibility:** in the assembly shot the part is never less than 14% visible (mean 85%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `b2f263b`) | Matrix (thread 3, `0e7478f`) |
|---|---|---|
| 1 | E2-T02 ct | E2-T02 CT and dimensional inspection |
| 2 | E2-T03 thermography | E2-T03 Water flow test of the cooling circuit and hot-air thermography of... |
| 3 | E2-T04 cutup | E2-T04 Metallurgical cut-up of one vane |
| 4 | E2-T05 coat | E2-T05 Coat the test vanes |
| 5 | E2-T06 gtengine | E2-T06 Engine validation |
| 6 | E2-T07 field | E2-T07 Field validation |

The order and the tests match.

Source: thread 2, [`assemblies/cross-field/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/test_order.csv) ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641), `b2f263b`).

## 3. How it gets qualified (thread 3)

**Planned route.** No public specification covers a printed gamma-prime alloy: the OEM's alloy, process, coating and engine-test specifications govern, with ASTM F3055 as the template and ASTM E139, E606, E2368, E466 and E21 as the test methods. Thread 3 plans design data for a new crack-free alloy near 50% gamma prime, led by creep rupture: 40 crack-screening coupons; 3 powder lots and 6 builds with a super-solvus heat treatment; rupture tests to about 1,000 h, 3,000-10,000 h, and 10,000-30,000 h running past release (E2-M06, at G5); LCF, TMF, HCF, oxidation, hot corrosion and coating compatibility; then CT, water flow and thermography, a cut-up, coating, the part's share of an engine validation and a lead row-1 set in a customer engine. The builds and the CT are sized on thread 2's rebuilt vane: two vanes a build on an EOS M 400-4 (E2-T01) and the large-part CT rate (E2-T02). Reduced route: print a published alloy whose database a partner holds (ABD-900AM has more than 67,000 h of creep data), giving up DAL's own alloy.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 24 rows) | $485K | **$1.50M** | $2.52M |
| Calendar days (critical path) | 645 | **1,292** | 1,940 |
| Months | 21 | **42** | 64 |

Gates, mid case (thread 3's `gates.csv`; day 0 is the start of qualification, not funding):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **20** (10-30) | $4,650 |
| G2 | process locked (machine or line, parameters, heat treatment, cleaning) | **200** (100-300) | $115K |
| G3 | design values in hand | **500** (250-750) | $533K |
| G4 | part qualified (qualification-article tests passed) | **500** (250-750) | $648K |
| G5 | approved for service (OEM release after engine and field validation; long rupture tests run on) | **1,292** (645-1,940) | $1.50M |

Part-level tests on the qualification articles, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | E2-T02 | CT and dimensional inspection: cooling channels open, wall thickness, trapped powder | outside | $12K-$48K | 10-30 |
| 2 | E2-T03 | Water flow test of the cooling circuit and hot-air thermography of the channels | BYU + outside | $600-$9,000 | 5-20 |
| 3 | E2-T04 | Metallurgical cut-up of one vane: channel walls, grain structure, defects | BYU | $480-$1,600 | 5-15 |
| 4 | E2-T05 | Coat the test vanes (bond coat and thermal barrier) and inspect the coating | outside | $6,000-$30K | 20-60 |
| 5 | E2-T06 | Engine validation: printed vanes at full load in an OEM test engine with thermocouples and thermo-crystals (the part's instrumentation and data only) | outside | $100K-$500K | 60-180 |
| 6 | E2-T07 | Field validation: one lead row-1 set in a customer engine, borescope at intervals, removal inspection at the first hot-gas-path interval | outside | $50K-$300K | 365-1100 |

**What BYU can run.** 3 of 24 rows at BYU alone, 4 with an outside lab (BYU for development and screening, an accredited lab for the record), 17 outside only. The rows BYU runs, alone or with an outside lab, are 2% of the mid cost.

- BYU alone: E2-P01 Crack-susceptibility screening; E2-M12 Chemistry, density, gamma-prime fraction, grain structure...; E2-T04 Metallurgical cut-up of one vane.
- BYU + outside: E2-M01 Powder lot acceptance for the candidate gamma-prime alloy; E2-M02 Room-temperature tensile, XY and Z; E2-M10 Cyclic oxidation; E2-T03 Water flow test of the cooling circuit and hot-air....

Source: thread 3, [`qualification/cross-field/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/figures/gantt_E2-cooled-vane.png) ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642), `0e7478f`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 12 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates. Simulated.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **250** (204-273; 12/12) | **382** (361-455; 12/12) | **685** (529-845; 12/12) | **715** (559-867; 12/12) | **878** (761-988; 12/12) | **not reached** (1,544-not reached; 4/12) | **not reached** (not reached; 1/12) | **not reached** (not reached; 1/12) |
| BOFN (vertical lab) | **271** (223-357; 12/12) | **520** (460-586; 12/12) | **745** (624-890; 11/12) | **769** (658-918; 11/12) | **919** (839-1,081; 11/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) |
| standard GP (vertical lab) | **309** (240-329; 12/12) | **811** (610-1,056; 12/12) | **1,062** (801-1,172; 11/12) | **1,087** (827-1,194; 11/12) | **1,255** (997-1,367; 11/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |
| conventional lab | **272** (246-290; 12/12) | **995** (878-1,441; 10/12) | **not reached** (1,537-not reached; 6/12) | **not reached** (1,657-not reached; 5/12) | **not reached** (not reached; 3/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $2.40M a month: pKGFN none (its median seed does not qualify the part); BOFN none (its median seed does not qualify the part); standard GP none (its median seed does not qualify the part). "At least": the conventional lab's median seed misses G4, so the months are counted to day 1,826 only. No arm's median seed qualifies the part in five years.

**Caveat for this part.** FT-1 can't print the superalloy today; the twin's truth supplies a gamma-prime family (IN939 / CM247LC class) whose rupture base was raised from 2.30 to 2.35 decades before any campaign ran, when a check of 60,000 random designs found it all but infeasible (0.27% of designs feasible, 0.64% after). Its labels now name PSM's 501F-class vane beside the SGT-800 vane 1, with a trailing-edge coupon as the first article; the relabel moves no result. Design values fail in 14-17 of the vertical lab's 24-28 programs, and first articles in 41 of 73 (pKGFN) and 51 of 78 (BOFN). **A labeled ten-year variant** (simulated): G4 comes in 2-6 seeds of 12 per arm instead of 0-2, and every arm's median seed still misses it, so the limit is the material, not the horizon. The twin still reads thread 3 at `2b3bc42`, where the CT in E2's first article cost $1,200 and 7 days at the low case, not $12,000 and 10 (C7). Why, and what it would take: [README](README.md#what-it-would-take-e2-and-i1-outside-bofn).

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_E2-cooled-vane.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_floor_E2-cooled-vane.png), with each station marked by the nodes it serves ([`stations.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/stations.md) maps every node to today's DAL equipment).

Source: thread 5, [`vertical-lab/out/parts6-beyond/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/summary.json) ([byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589), `97ef29c`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 8) | Xcel Energy | Keenesburg, CO | intermountain west | 20 (4 x 5) | Fleet engineering, turbine division, for Xcel's Colorado combined-cycle plants | A statement of need: inspection findings on its printed row-1 vanes it can release, the interval it wants (24,000 to 32,000 hours), and willingness to share retired vane segments for sectioning. |
| 2 (overall 12) | Colorado School of Mines | Golden, CO | intermountain west | 16 (4 x 4) | ADAPT's director, and the faculty lead for creep of printed nickel alloys | A letter of collaboration: stress-relaxation creep screening of the lab's alloys, conventional creep-rupture frames if it has them, and student effort. |
| 3 (overall 14) | Electric Power Research Institute (EPRI) | Charlotte, NC | national | 16 (4 x 4) | Program manager for gas-turbine materials and additive manufacturing | A letter of support: the creep and oxidation test matrix a printed vane alloy should pass, review of results, and a route to its member utilities. |

11 targets for this part, 6 of them in Utah or the rest of the Intermountain West (3 in Utah); 5 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Xcel Energy (20); Hanwha Power Systems Americas (PSM) (15); PacifiCorp (Rocky Mountain Power) (12).

Source: thread 4, [`market/cross-field/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi_targets.csv), with the sector letter templates in [`market/cross-field/loi/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi) ([PR 640](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/640), `ce06ab7`). Roles only; nobody has been contacted.

## 6. Where the threads disagree for this part

Status at the threads' heads (second round). For all six parts, the 182 volume figures in thread 4's letters match thread 1's head, and thread 2's animated test order matches thread 3's head ([C8](CONSISTENCY.md#c8-small-differences-with-no-downstream-effect)). For this part:

- **[C1. E2's printed alloy: ABD-900AM (thread 2) or not named (thread 4)](CONSISTENCY.md#c1-e2s-printed-alloy-abd-900am-thread-2-or-not-named-thread-4):** resolved (thread 2, `d695074`, `d5b4e53`, `b2f263b`): the vane is now PSM's own (proprietary) nickel superalloy in thread 2's files, captions and re-voiced narration; ABD-900AM stays only as GT2023-102648's candidate alloy.
- **[C2. E2's size: thread 2's rebuilt vane against the field models](CONSISTENCY.md#c2-e2s-size-thread-2s-rebuilt-vane-against-the-field-models):** resolved, and corrected here: the rebuilt vane's 247 mm chord is about three times the SGT-800 vane 1's (82 mm, est.), not twice; the 115 mm the first round gave was the energy thread's earlier model of PSM's own vane. Threads 1, 4 and 5 now describe PSM's vane and a trailing-edge coupon, and thread 3 repriced the vane builds (E2-T01, $25K-$98K) and their CT (E2-T02, $12K-$48K), which raised E2's mid cost from $1.45M to $1.50M; no rank moved.
- **[C5. Calendar time: thread 3's mid case against the twin's days](CONSISTENCY.md#c5-calendar-time-thread-3s-mid-case-against-the-twins-days):** thread 3's G5 (day 1,292 at the mid case) needs field validation and long rupture tests; the twin's G1 alone comes on day 715-1,087, so G5 falls past five years even with no failure.
- **[C6. Printability: what FT-1 can print today](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today):** resolved (threads 1, 2 and 4): every label and all 11 letters say FT-1 prints the trailing-edge coupon's geometry in 316L, and the superalloy coupons come from a partner machine.
- **[C7. The twin ran on thread 3 at 2b3bc42, not its head](CONSISTENCY.md#c7-the-twin-ran-on-thread-3-at-2b3bc42-not-its-head):** open: the twin's E2 first article runs thread 3's E2-T02 at its low case, which thread 3 has since raised from $1,200 and 7 days to $12,000 and 10 days; the grid was not rerun.
