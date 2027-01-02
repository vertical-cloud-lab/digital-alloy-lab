# `I1-interbody-cage`: porous titanium interbody fusion cage (stand-in: Stryker Tritanium PL)

*One of six part pages in the [synthesis of the anchor wave on DAL issue 569](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 1 of 6.** Thread 1 counts 330,000 a year (metal interbody cages, US, any route) at $3,000 each printed: $990M a year at the mid estimates (low $500M, high $2.25B; estimates). Thread 3's route costs $630K and takes 601 days at the mid case ($199K-$1.06M; 327-875 days), and the rows BYU runs, alone or with an outside lab, are 30% of that cost. On the twin (simulated), for G4 (part qualified) BOFN gets there first, on day 981 at the median seed (9 of 12 seeds); pKGFN only in 4 of 12 seeds and standard GP only in 6 of 12 seeds; the conventional lab in none of the 12 seeds. For G5 (approved for service), BOFN gets there first, on day 1,171 at the median seed (9 of 12 seeds); pKGFN only in 4 of 12 seeds and standard GP only in 4 of 12 seeds; the conventional lab in none of the 12 seeds. Thread 4 ranks 18 letter targets, 14 of them in Utah or the rest of the Intermountain West; Nexus Spine (Salt Lake City, UT) leads with a score of 25 of 25. FT-1 can't print Ti-6Al-4V today, and the cage's 0.16-0.37 mm struts are below its estimated 0.4 mm limit.
<!-- END generated: takeaway -->

| | |
|---|---|
| Field | medical implants |
| Material | Ti-6Al-4V ELI |
| FT-1 prints the part's alloy today? | no (Ti-6Al-4V); see [C6](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today) |
| Market rows count | metal interbody cages implanted a year in the US, any route (printed share est. 40-80 %) |
| Units a year, low / mid / high | 250,000 / **330,000** / 450,000 |
| Printed price vs conventional, mid | $3,000 vs $3,000 |
| Annual value (units x printed price), mid | $990M (low $500M, high $2.25B) |
| Qualification, mid (thread 3) | $630K and 601 days (20 months) |
| Twin, G4 part qualified (median seed) | fastest vertical-lab arm: BOFN day 981 (9/12 seeds); conventional lab not reached by day 1,826 (0/12 seeds) |
| Twin, G5 approved for service (median seed) | fastest vertical-lab arm: BOFN day 1,171 (9/12 seeds); conventional lab not reached by day 1,826 (0/12 seeds) |
| Letter-of-intent targets | 18 ranked, 14 in Utah or the Intermountain West (6 in Utah); first: Nexus Spine |
| Rank in this synthesis (PR 629's rule) | **1 of 6** (score 22,006.8); the same rank in 35 of 36 one-at-a-time moves, between 1 and 2 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** metal interbody cages implanted a year in the US, any route (printed share est. 40-80 %).

| Customer type | Role | Units a year, low / **mid** / high | Printed price, mid | Added to the total |
|---|---|---|---|---|
| hospitals and ambulatory surgery centers | end buyer | 250,000 / **330,000** / 450,000 | $3,000 | yes |
| spine device makers | maker and seller (in-house or through contract manufacturers; not added) | 100,000 / **181,500** / 360,000 | $3,000 | no |
| contract manufacturers | maker for others (subset; not added) | 40,000 / **91,000** / 250,000 | $300 | no |
| **all (total)** | | 250,000 / **330,000** / 450,000 | $3,000 | |

- **Price per part, printed:** $2,000 / **$3,000** / $5,000; **conventional:** $2,000 / **$3,000** / $5,000. Lead time: 4-8 weeks printed, against 4-12 weeks conventional.
- **Annual value (units x printed price):** $500M / **$990M** / $2.25B a year.
- **Incumbent supplier and process:** Printed (LPBF or EBM, Ti-6Al-4V ELI) in-house by the large makers (Stryker in Cork, Ireland) or by contract manufacturers (Lincotek, Tecomet, Orchid, Marle, Croom Medical, 3D Systems, Oerlikon, PrinterPrezz, others); conventional cages are machined PEEK or titanium, or titanium-coated PEEK.
- **Qualification difficulty (thread 1's 1-5 scale):** 3.
- **Yearly benefit of a qualified new alloy or process, mid:** $7.34M, so one month sooner is worth $612K (thread 1's value of time, which thread 5 also uses).
- **Status:** sourced (stays, shares); estimate (units, prices).

Source: thread 1, [`market/cross-field/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/README.md) ([PR 643](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/643), `0aeda12`).

## 2. Where it sits (thread 2)

![I1-interbody-cage in place: the cage in the L4-L5 disc space, beside its twin, with pedicle screws and rods](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/I1-interbody-cage-inplace.jpg)

*The cage in the L4-L5 disc space, beside its twin, with pedicle screws and rods: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/cross-field/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills)).*

- **Animation:** the part's own cut, `I1-interbody-cage.mp4` (2:05, with `.srt` captions), and the full cut `cross-field-six-parts-full-cut.mp4` from 5:22, both on thread 2's draft release `anchors-cross-field-assemblies` on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published). Each cut runs the assembly, then the tests in thread 3's order.
- **Exploded view:** [`I1-interbody-cage-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/I1-interbody-cage-exploded.jpg); **real photos and drawings beside the render:** [`I1-interbody-cage-evidence.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/I1-interbody-cage-evidence.jpg).
- **Visibility:** in the assembly shot the part is never less than 40% visible (mean 90%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `b2f263b`) | Matrix (thread 3, `0e7478f`) |
|---|---|---|
| 1 | I1-T02 ct | I1-T02 CT and dimensional inspection of the test cages |
| 2 | I1-T03 spine_static | I1-T03 Static axial compression of the worst-case construct |
| 3 | I1-T04 spine_shear | I1-T04 Static compression-shear of the worst-case construct |
| 4 | I1-T05 spine_torsion | I1-T05 Static torsion of the worst-case construct |
| 5 | I1-T06 spine_fatigue | I1-T06 Dynamic axial compression to 5,000,000 cycles |
| 6 | I1-T07 spine_shear_fatigue | I1-T07 Dynamic compression-shear to 5,000,000 cycles |
| 7 | I1-T08 spine_torsion_fatigue | I1-T08 Dynamic torsion to 5,000,000 cycles |
| 8 | I1-T09 subsidence | I1-T09 Subsidence into polyurethane foam blocks |
| 9 | I1-T10 pushout | I1-T10 Expulsion |
| 10 | I1-T11 impaction | I1-T11 Impaction |
| 11 | I1-T12 debris | I1-T12 Wear debris assessment of the three dynamic series |

The order and the tests match.

Source: thread 2, [`assemblies/cross-field/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/test_order.csv) ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641), `b2f263b`).

## 3. How it gets qualified (thread 3)

**Planned route.** FDA 510(k) to a printed predicate (Stryker's own K152304), under FDA's 2017 guidance on additively manufactured devices and the special controls of 21 CFR 888.3080: the line's IQ/OQ/PQ, worst-case build mapping, a powder reuse study, heat treatment and cleaning validation; ASTM F3001 material (oxygen at most 0.13 wt%) and lattice coupons that tie strut size to fatigue; then CT, the six ASTM F2077 tests, F2267 subsidence, expulsion, impaction and wear debris, with ISO 10993, sterilization, packaging and MR safety in parallel. The cage lattices' 0.16-0.37 mm struts are below FT-1's estimated 0.4 mm limit, so thread 3 takes the coupons from a finer-spot machine. The HDE route does not fit a cage.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 30 rows) | $199K | **$630K** | $1.06M |
| Calendar days (critical path) | 327 | **601** | 875 |
| Months | 11 | **20** | 29 |

Gates, mid case (thread 3's `gates.csv`; day 0 is the start of qualification, not funding):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **20** (10-30) | $4,650 |
| G2 | process locked (machine or line, parameters, heat treatment, cleaning) | **195** (105-285) | $108K |
| G3 | design values in hand | **225** (120-330) | $182K |
| G4 | part qualified (qualification-article tests passed) | **410** (215-605) | $525K |
| G5 | approved for service (FDA 510(k) clearance) | **601** (327-875) | $630K |

Part-level tests on the qualification articles, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | I1-T02 | CT and dimensional inspection of the test cages: residual powder, strut size, lattice defects | outside | $2,000-$10K | 7-21 |
| 2 | I1-T03 | Static axial compression of the worst-case construct (ASTM F2077) | BYU + outside | $2,600-$13.2K | 10-30 |
| 3 | I1-T04 | Static compression-shear of the worst-case construct (ASTM F2077) | BYU + outside | $2,600-$13.2K | 10-30 |
| 4 | I1-T05 | Static torsion of the worst-case construct (ASTM F2077) | BYU + outside | $2,600-$13.2K | 10-30 |
| 5 | I1-T06 | Dynamic axial compression to 5,000,000 cycles: load-cycles curve with at least two at the runout load (ASTM F2077) | BYU + outside | $2,400-$32K | 45-120 |
| 6 | I1-T07 | Dynamic compression-shear to 5,000,000 cycles: load-cycles curve with at least two at the runout load (ASTM F2077) | BYU + outside | $2,400-$32K | 45-120 |
| 7 | I1-T08 | Dynamic torsion to 5,000,000 cycles: load-cycles curve with at least two at the runout load (ASTM F2077) | BYU + outside | $2,400-$32K | 45-120 |
| 8 | I1-T09 | Subsidence into polyurethane foam blocks (ASTM F2267) | BYU + outside | $600-$5,400 | 10-30 |
| 9 | I1-T10 | Expulsion (push-out) of the cage from foam blocks | BYU + outside | $600-$7,200 | 10-30 |
| 10 | I1-T11 | Impaction: the cage driven in with its inserter, checked for lattice damage and particles | BYU + outside | $600-$7,200 | 10-30 |
| 11 | I1-T12 | Wear debris assessment of the three dynamic series: particle count, size and shape | outside | $9,000-$30K | 20-45 |

**What BYU can run.** 2 of 30 rows at BYU alone, 18 with an outside lab (BYU for development and screening, an accredited lab for the record), 10 outside only. The rows BYU runs, alone or with an outside lab, are 30% of the mid cost.

- BYU alone: I1-M04 Porous structure characterization; I1-M09 Density, microstructure and alpha case.
- BYU + outside: I1-M01 Powder lot acceptance, Ti-6Al-4V ELI; I1-P02 Build-volume and orientation mapping; I1-P03 Powder reuse limit; I1-P04 Heat treatment; I1-M02 Room-temperature tensile of printed Ti-6Al-4V ELI, XY, Z...; I1-M03 Axial high-cycle fatigue of the solid alloy, machined and...; I1-M05 Porous structure mechanics; I1-M06 Lattice coupons; I1-M08 Chemistry of printed parts; I1-T03 Static axial compression of the worst-case construct; I1-T04 Static compression-shear of the worst-case construct; I1-T05 Static torsion of the worst-case construct; I1-T06 Dynamic axial compression to 5,000,000 cycles; I1-T07 Dynamic compression-shear to 5,000,000 cycles; I1-T08 Dynamic torsion to 5,000,000 cycles; I1-T09 Subsidence into polyurethane foam blocks; I1-T10 Expulsion; I1-T11 Impaction.

Source: thread 3, [`qualification/cross-field/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/figures/gantt_I1-interbody-cage.png) ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642), `0e7478f`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 12 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates. Simulated.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **94** (74-161; 12/12) | **not reached** (429-not reached; 6/12) | **not reached** (504-not reached; 6/12) | **not reached** (534-not reached; 6/12) | **not reached** (721-not reached; 6/12) | **not reached** (1,230-not reached; 4/12) | **not reached** (1,412-not reached; 4/12) | **not reached** (1,604-not reached; 4/12) |
| BOFN (vertical lab) | **133** (79-197; 12/12) | **357** (339-392; 12/12) | **440** (403-616; 12/12) | **468** (427-640; 12/12) | **626** (586-774; 12/12) | **830** (634-not reached; 9/12) | **981** (802-not reached; 9/12) | **1,171** (982-not reached; 9/12) |
| standard GP (vertical lab) | **151** (99-171; 12/12) | **838** (615-1,175; 11/12) | **1,067** (937-1,373; 11/12) | **1,088** (961-1,400; 11/12) | **1,214** (1,092-1,581; 11/12) | **1,646** (1,241-not reached; 8/12) | **not reached** (1,388-not reached; 6/12) | **not reached** (1,558-not reached; 4/12) |
| conventional lab | **165** (153-175; 12/12) | **not reached** (900-not reached; 4/12) | **not reached** (1,187-not reached; 4/12) | **not reached** (1,312-not reached; 4/12) | **not reached** (1,478-not reached; 4/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) | **not reached** (not reached; 0/12) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $612K a month: pKGFN none (its median seed does not qualify the part); BOFN 27.8 months, at least $17.0M; standard GP none (its median seed does not qualify the part). "At least": the conventional lab's median seed misses G4, so the months are counted to day 1,826 only. The fastest arm to G4 here is BOFN (vertical lab).

**Caveat for this part.** FT-1 can't print Ti-6Al-4V today; the twin's truth supplies its window. Design values (G3) are measured on powder reused ten times against ASTM F3001's 0.13 wt% oxygen, and they fail in 19 of BOFN's 30 programs and 17 of the standard GP's 28. pKGFN passes the coupon screen (D2) in only 6 of 12 seeds. Thread 5 traces this to two mechanisms: in three seeds pKGFN abandons almost every set after a failed tensile, and in three it learns the true oxygen pickup per reuse and screens more strictly than BOFN, which keeps the literature's 0.005 wt% per reuse. **A labeled variant** (thread 5, simulated, beside the grid): a pKGFN whose search knows that a set failing its tensile yields no further data qualifies the cage in 7 of 12 seeds, against 3 for its control on the same runner and 4 in the grid; BOFN still leads at 9. What is left is the model's elongation node. What it would take: [README](README.md#what-it-would-take-e2-and-i1-outside-bofn).

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_I1-interbody-cage.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_floor_I1-interbody-cage.png), with each station marked by the nodes it serves ([`stations.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/stations.md) maps every node to today's DAL equipment).

Source: thread 5, [`vertical-lab/out/parts6-beyond/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/summary.json) ([byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589), `97ef29c`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 1) | Nexus Spine | Salt Lake City, UT | utah | 25 (5 x 5) | President, or head of engineering for the Tranquil line | One lattice or flexure design and its worst-case build data, stiffness and fatigue requirements, ASTM F2077 results to compare against, and in-kind engineering. |
| 2 (overall 2) | Reliance Medical Systems | Bountiful, UT | utah | 25 (5 x 5) | Head of product development or operations | A letter of intent: the cage family and sizes of interest, current printed-cage needs, F2077 test requirements, and a statement that it would consider qualifying printed cages from the lab's process. |
| 3 (overall 3) | Innovasis | Salt Lake City, UT | utah | 20 (4 x 5) | Vice president of engineering or R&D | A lattice design and its worst-case build data, porosity and fatigue requirements, ASTM F2077 results to compare against, and in-kind engineering. |

18 targets for this part, 14 of them in Utah or the rest of the Intermountain West (6 in Utah); 14 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Nexus Spine (25); Reliance Medical Systems (25); Innovasis (20).

Source: thread 4, [`market/cross-field/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi_targets.csv), with the sector letter templates in [`market/cross-field/loi/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi) ([PR 640](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/640), `ce06ab7`). Roles only; nobody has been contacted.

## 6. Where the threads disagree for this part

Status at the threads' heads (second round). For all six parts, the 182 volume figures in thread 4's letters match thread 1's head, and thread 2's animated test order matches thread 3's head ([C8](CONSISTENCY.md#c8-small-differences-with-no-downstream-effect)). For this part:

- **[C3. I1's regional makers: thread 1's FDA lookup against thread 4](CONSISTENCY.md#c3-i1s-regional-makers-thread-1s-fda-lookup-against-thread-4):** resolved (thread 1, `484f1d7` and `0aeda12`; thread 4, `ce06ab7`): thread 1 now counts by company and by each product's current site, Addivation in Reno and Xtant's TiPlus cages in Montana, so both threads count 10 regional cage companies; no market number moves.
- **[C6. Printability: what FT-1 can print today](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today):** resolved (threads 1 and 4): the cage's geometry prints on FT-1 in 316L, and the Ti-6Al-4V cages and lattice coupons come from a finer-spot partner machine, since the struts are below FT-1's limit.
- **[C7. The twin ran on thread 3 at 2b3bc42, not its head](CONSISTENCY.md#c7-the-twin-ran-on-thread-3-at-2b3bc42-not-its-head):** the twin ran on thread 3 at `2b3bc42`, where I1-M05 had 16 specimens instead of 19; the twin doesn't read that row, so no gate day moves. Thread 3's later changes don't touch I1.
