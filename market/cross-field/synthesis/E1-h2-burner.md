# `E1-h2-burner`: hydrogen-ready premix burner tip (stand-in: University of Stuttgart micro-injector pilot)

*One of six part pages in the [synthesis of the anchor wave on DAL issue 569](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 3 of 6.** Thread 1 counts 20,920 a year (premix burners, any route) at $17.6K each printed: $368M a year at the mid estimates (low $113M, high $1.16B; estimates). Thread 3's route costs $2.02M and takes 1,143 days at the mid case ($666K-$3.38M; 664-1,622 days), and the rows BYU runs, alone or with an outside lab, are 6% of that cost. On the twin (simulated), for G4 (part qualified) pKGFN gets there first, on day 1,161 at the median seed (11 of 12 seeds); BOFN on day 1,342 and standard GP only in 6 of 12 seeds; the conventional lab only in 2 of 12 seeds. For G5 (approved for service), no arm's median seed gets there within five years: at most 5 of 12 seeds get there (pKGFN), and 0 for the conventional lab. Thread 4 ranks 11 letter targets, 5 of them in Utah or the rest of the Intermountain West; University of Utah (Salt Lake City, UT) leads with a score of 15 of 25. FT-1 can't print IN718 today, so on FT-1 the injector is geometry in 316L; the IN718 article comes from another machine (thread 3: the Aconity MIDI).
<!-- END generated: takeaway -->

| | |
|---|---|
| Field | energy |
| Material | IN718 |
| FT-1 prints the part's alloy today? | no (IN718); see [C6](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today) |
| Market rows count | premix burner assemblies (one per combustor can, or per burner position in an annular combustor) made a year worldwide, new units plus replacements and rebuilt tips, any route |
| Units a year, low / mid / high | 12,605 / **20,920** / 32,760 |
| Printed price vs conventional, mid | $17.6K vs $21.1K |
| Annual value (units x printed price), mid | $368M (low $113M, high $1.16B) |
| Qualification, mid (thread 3) | $2.02M and 1,143 days (38 months) |
| Twin, G4 part qualified (median seed) | fastest vertical-lab arm: pKGFN day 1,161 (11/12 seeds); conventional lab not reached by day 1,826 (2/12 seeds) |
| Twin, G5 approved for service (median seed) | fastest vertical-lab arm: not reached by day 1,826 in any vertical-lab arm (at most 5/12 seeds); conventional lab not reached by day 1,826 (0/12 seeds) |
| Letter-of-intent targets | 11 ranked, 5 in Utah or the Intermountain West (3 in Utah); first: University of Utah |
| Rank in this synthesis (PR 629's rule) | **3 of 6** (score 910.8); the same rank in 36 of 36 one-at-a-time moves, between 3 and 3 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** premix burner assemblies (one per combustor can, or per burner position in an annular combustor) made a year worldwide, new units plus replacements and rebuilt tips, any route.

| Customer type | Role | Units a year, low / **mid** / high | Printed price, mid | Added to the total |
|---|---|---|---|---|
| gas-turbine OEMs | end buyer and maker (prints in-house) | 6,300 / **10,800** / 17,600 | $20K | yes |
| aftermarket upgraders and plant owners | end buyer (replacement, upgrade and repair) | 6,300 / **10,100** / 15,100 | $15K | yes |
| university and national-lab burner rigs | end buyer (test articles) | 5 / **20** / 60 | $10K | yes |
| plant owners (US fleet with announced hydrogen blending) | end buyer (subset of the rows above; not added) | 120 / **185** / 250 | n/a | no |
| AM service bureaus | maker for others (subset; not added) | 300 / **1,000** / 3,000 | n/a | no |
| **all (total)** | | 12,605 / **20,920** / 32,760 | $17.6K | |

- **Price per part, printed:** $9,000 / **$17.6K** / $35.4K; **conventional:** $10.8K / **$21.1K** / $42.5K. Lead time: 4-10 weeks printed, against 20-44 weeks conventional.
- **Annual value (units x printed price):** $113M / **$368M** / $1.16B a year; printing saves $73.2M a year against the conventional price at the mid estimates.
- **Incumbent supplier and process:** Conventional: machined, welded and brazed multi-piece burners made by the OEMs and their suppliers. Printed (LPBF) at every major OEM: Siemens Energy (Finspang; more than 2,000 burners repaired by printing new tips since 2013; the SGT-600/700/800 burner from 13 parts and 18 welds to one), GE Vernova (Greenville; DLN 2.6e premixers), Baker Hughes, Doosan (EOS M 400-4, STS 321); repair shops rebuild tips by DED.
- **Qualification difficulty (thread 1's 1-5 scale):** 3.
- **Yearly benefit of a qualified new alloy or process, mid:** $15.2M, so one month sooner is worth $1.26M (thread 1's value of time, which thread 5 also uses).
- **Status:** estimate.

Source: thread 1, [`market/cross-field/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/README.md) ([PR 643](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/643), `0aeda12`).

## 2. Where it sits (thread 2)

![E1-h2-burner in place: the injector at the center of a hydrogen burner face in one can of a 501F-class combustor](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/E1-h2-burner-inplace.jpg)

*The injector at the center of a hydrogen burner face in one can of a 501F-class combustor: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/cross-field/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills)).*

- **Animation:** the part's own cut, `E1-h2-burner.mp4` (2:46, with `.srt` captions), and the full cut `cross-field-six-parts-full-cut.mp4` from 0:42, both on thread 2's draft release `anchors-cross-field-assemblies` on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published). Each cut runs the assembly, then the tests in thread 3's order.
- **Exploded view:** [`E1-h2-burner-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/E1-h2-burner-exploded.jpg); **real photos and drawings beside the render:** [`E1-h2-burner-evidence.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/E1-h2-burner-evidence.jpg).
- **Visibility:** in the assembly shot the part is never less than 16% visible (mean 81%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `b2f263b`) | Matrix (thread 3, `0e7478f`) |
|---|---|---|
| 1 | E1-T02 ct | E1-T02 CT and dimensional inspection of every article |
| 2 | E1-T03 leak | E1-T03 Proof and helium leak test of the fuel circuit |
| 3 | E1-T04 flow | E1-T04 Flow calibration of each circuit |
| 4 | E1-T09 cutup | E1-T09 Cut-up of one article |
| 5 | E1-T05 rig | E1-T05 Atmospheric combustion rig |
| 6 | E1-T06 hprig | E1-T06 High-pressure single-burner rig at engine pressure and preheat... |
| 7 | E1-T07 ct_post | E1-T07 Post-rig inspection |
| 8 | E1-T08 gtengine | E1-T08 Engine validation |
| 9 | E1-T10 field | E1-T10 Field validation |

The order and the tests match.

Source: thread 2, [`assemblies/cross-field/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/test_order.csv) ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641), `b2f263b`).

## 3. How it gets qualified (thread 3)

**Planned route.** No regulator approves a burner for a land-based turbine: the OEM's specifications decide, with ASTM F3055 for printed IN718 (and ISO/ASTM 52907, 52941, 52904 and ASTM F3301 for powder, machine and process). Thread 3 plans an OEM point design: 3 powder lots and 6 builds for a tensile set sized for B-basis (30 per orientation), with LCF, HCF, creep, cyclic oxidation and a hydrogen screen; the geometry gate (E1-P02: the 342 holes and 19 bores open and to size, by CT); then CT, proof and leak, flow, a cut-up, the atmospheric and high-pressure rigs, the part's share of an engine validation, and about 8,000 h of field validation. FT-1 prints a 316L geometry proxy and the Aconity MIDI prints IN718. Reduced route: equivalence to an OEM's printed-IN718 database (10 tensile specimens per orientation and a short fatigue check); the rigs and field validation stay.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 26 rows) | $666K | **$2.02M** | $3.38M |
| Calendar days (critical path) | 664 | **1,143** | 1,622 |
| Months | 22 | **38** | 53 |

Gates, mid case (thread 3's `gates.csv`; day 0 is the start of qualification, not funding):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **20** (10-30) | $4,650 |
| G2 | process locked (machine or line, parameters, heat treatment, cleaning) | **155** (80-230) | $138K |
| G3 | design values in hand | **260** (140-380) | $341K |
| G4 | part qualified (qualification-article tests passed) | **460** (239-682) | $1.41M |
| G5 | approved for service (OEM release after engine and field validation) | **1,143** (664-1,622) | $2.02M |

Part-level tests on the qualification articles, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | E1-T02 | CT and dimensional inspection of every article: all 342 holes and 19 bores open and to size, trapped powder, wall thickness | outside | $2,200-$20K | 7-21 |
| 2 | E1-T03 | Proof and helium leak test of the fuel circuit | outside | $6,000-$26K | 7-21 |
| 3 | E1-T04 | Flow calibration of each circuit: effective area and hole-to-hole uniformity (water or air) | BYU + outside | $2,000-$32K | 5-20 |
| 4 | E1-T09 | Cut-up of one article: metallography of holes, tube walls and joints; density | BYU | $360-$1,200 | 5-15 |
| 5 | E1-T05 | Atmospheric combustion rig: flashback margin from natural gas to 100 % hydrogen, lean blowout, NOx and CO, dynamics, tip metal temperature | outside | $50K-$250K | 30-90 |
| 6 | E1-T06 | High-pressure single-burner rig at engine pressure and preheat, hydrogen blends to 100 % | outside | $300K-$1.40M | 60-180 |
| 7 | E1-T07 | Post-rig inspection: CT, dimensional and metallography of the hot tip (oxidation, cracks, hole erosion) | BYU + outside | $1,500-$12K | 10-30 |
| 8 | E1-T08 | Engine validation: printed burners in an OEM test engine or a site engine on hydrogen blends (the part's instrumentation and data only) | outside | $100K-$500K | 30-120 |
| 9 | E1-T10 | Field validation: lead burner set in a customer engine; borescope at intervals and removal inspection after about 8,000 equivalent operating hours | outside | $50K-$300K | 365-730 |

**What BYU can run.** 2 of 26 rows at BYU alone, 9 with an outside lab (BYU for development and screening, an accredited lab for the record), 15 outside only. The rows BYU runs, alone or with an outside lab, are 6% of the mid cost.

- BYU alone: E1-M10 Density, porosity and microstructure; E1-T09 Cut-up of one article.
- BYU + outside: E1-M01 Powder lot acceptance, IN718; E1-P02 Fine-feature window; E1-P05 Powder removal and cleaning of the micro-tubes and holes...; E1-M02 Room-temperature tensile, XY and Z, against ASTM F3055...; E1-M05 High-cycle fatigue with the as-built surface; E1-M07 Cyclic oxidation at 900 and 1,000 C, as-built and machined...; E1-M09 Chemistry of printed material, O/N pickup; E1-T04 Flow calibration of each circuit; E1-T07 Post-rig inspection.

Source: thread 3, [`qualification/cross-field/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/figures/gantt_E1-h2-burner.png) ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642), `0e7478f`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 12 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates. Simulated.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **100** (72-221; 12/12) | **538** (468-608; 11/12) | **753** (508-1,150; 11/12) | **771** (531-1,168; 11/12) | **877** (663-1,259; 11/12) | **976** (791-1,335; 11/12) | **1,161** (1,003-1,466; 11/12) | **not reached** (1,614-not reached; 5/12) |
| BOFN (vertical lab) | **197** (142-248; 12/12) | **607** (511-635; 12/12) | **820** (648-964; 12/12) | **843** (679-990; 12/12) | **943** (841-1,128; 12/12) | **1,105** (967-1,317; 11/12) | **1,342** (1,183-1,566; 10/12) | **not reached** (1,773-not reached; 4/12) |
| standard GP (vertical lab) | **183** (125-252; 12/12) | **1,048** (665-1,512; 11/12) | **1,173** (762-1,553; 11/12) | **1,194** (785-1,575; 11/12) | **1,306** (896-1,664; 10/12) | **not reached** (1,003-not reached; 6/12) | **not reached** (1,240-not reached; 6/12) | **not reached** (not reached; 3/12) |
| conventional lab | **200** (190-212; 12/12) | **1,646** (1,127-not reached; 9/12) | **1,692** (1,170-not reached; 9/12) | **1,774** (1,262-not reached; 7/12) | **not reached** (1,435-not reached; 5/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 2/12) | **not reached** (not reached; 0/12) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $1.26M a month: pKGFN 21.8 months, at least $27.6M; BOFN 15.9 months, at least $20.1M; standard GP none (its median seed does not qualify the part). "At least": the conventional lab's median seed misses G4, so the months are counted to day 1,826 only. The fastest arm to G4 here is pKGFN (vertical lab).

**Caveat for this part.** FT-1 can't print IN718 today (its powders are AlSi10Mg, then 316L), so the twin's truth model supplies IN718's window and properties, and the holes are measured on a tip printed beside the bars. E1's hole tolerance was widened from +-40 to +-50 um before any campaign ran, when a check of 60,000 random designs found 0.06% of them feasible (0.31% after); thread 5 labels it a judgment call. Thread 3's G5 holds about 8,000 h of field validation in a customer engine (E1-T10), so in five years 3-5 seeds of 12 reach G5 in the vertical lab and none in the conventional lab.

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_E1-h2-burner.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_floor_E1-h2-burner.png), with each station marked by the nodes it serves ([`stations.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/stations.md) maps every node to today's DAL equipment).

Source: thread 5, [`vertical-lab/out/parts6-beyond/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/summary.json) ([byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589), `97ef29c`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 16) | University of Utah | Salt Lake City, UT | utah | 15 (5 x 3) | Assistant professor leading the flashback research | A letter of collaboration: flashback simulations on the printed micro-injector's measured geometry and roughness, student effort, and a co-investigator role; no rig. |
| 2 (overall 32) | Intermountain Power Agency | Delta, UT | utah | 12 (3 x 4) | IPP Renewed project lead at IPA, with the plant engineering staff of its operating agent (LADWP) | A statement of need: the blend schedule, how often burner hardware is replaced, what limits it at higher blends, and what the nozzle change for 100 % hydrogen involves; operating data it can release; an introduction to its turbine maker's combustion group. No purchase language. |
| 3 (overall 35) | National Institute of Standards and Technology (NIST), Boulder | Boulder, CO | intermountain west | 12 (3 x 4) | Leader of the hydrogen materials testing project (role only; federal laboratory) | A letter of collaboration through its partnerships office: hydrogen fatigue or crack-growth tests on printed coupons, under a cooperative agreement or a joint proposal. |

11 targets for this part, 5 of them in Utah or the rest of the Intermountain West (3 in Utah); 4 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Intermountain Power Agency (12); Solar Turbines (12); GE Vernova (10).

Source: thread 4, [`market/cross-field/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi_targets.csv), with the sector letter templates in [`market/cross-field/loi/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi) ([PR 640](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/640), `ce06ab7`). Roles only; nobody has been contacted.

## 6. Where the threads disagree for this part

Status at the threads' heads (second round). For all six parts, the 182 volume figures in thread 4's letters match thread 1's head, and thread 2's animated test order matches thread 3's head ([C8](CONSISTENCY.md#c8-small-differences-with-no-downstream-effect)). For this part:

- **[C4. Values of time: the twin against thread 1's head](CONSISTENCY.md#c4-values-of-time-the-twin-against-thread-1s-head):** still matches: the twin values a month sooner at thread 1's head, $1.26M.
- **[C5. Calendar time: thread 3's mid case against the twin's days](CONSISTENCY.md#c5-calendar-time-thread-3s-mid-case-against-the-twins-days):** resolved (thread 3, `845ca5a`): thread 3's mid case reaches G5 on day 1,143 counting from the start of qualification, as its README now says; the twin counts from funding and includes finding the print window.
- **[C6. Printability: what FT-1 can print today](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today):** resolved (threads 1 and 4, `484f1d7` and `ce06ab7`): thread 1's label and all 11 letters now say FT-1 prints the injector's geometry in 316L, and the IN718 tips come from a partner's machine.
