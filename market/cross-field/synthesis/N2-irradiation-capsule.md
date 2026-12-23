# `N2-irradiation-capsule`: irradiation-test capsule (stand-in: ORNL's LPBF 316H HFIR rabbit)

*One of six part pages in the [synthesis of the anchor wave on DAL issue 569](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 6 of 6.** Thread 1 counts 455 a year (test-reactor capsules, US, any route) at $8,020 each printed: $3.65M a year at the mid estimates (low $495K, high $22.3M; estimates). Thread 3's route costs $489K and takes 518 days at the mid case ($132K-$846K; 221-815 days), and the rows BYU runs, alone or with an outside lab, are 18% of that cost. On the twin (simulated), for G4 (part qualified) BOFN gets there first, on day 441 at the median seed (12 of 12 seeds); pKGFN on day 452 and standard GP on day 482; the conventional lab on day 506 (11 of 12 seeds). For G5 (approved for service), BOFN gets there first, on day 734 at the median seed (12 of 12 seeds); pKGFN on day 749 and standard GP on day 765; the conventional lab on day 771 (11 of 12 seeds). Thread 4 ranks 7 letter targets, 4 of them in Utah or the rest of the Intermountain West; Utah State University (Logan, UT) leads with a score of 15 of 25. FT-1 prints 316L today, not 316H, and fits the 64 mm capsule only lying down.
<!-- END generated: takeaway -->

| | |
|---|---|
| Field | nuclear fission |
| Material | 316H stainless |
| FT-1 prints the part's alloy today? | near (316L, not 316H); see [C6](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today) |
| Market rows count | capsules inserted a year in US test reactors (HFIR, ATR, MITR), any route and alloy |
| Units a year, low / mid / high | 192 / **455** / 810 |
| Printed price vs conventional, mid | $8,020 vs $11K |
| Annual value (units x printed price), mid | $3.65M (low $495K, high $22.3M) |
| Qualification, mid (thread 3) | $489K and 518 days (17 months) |
| Twin, G4 part qualified (median seed) | fastest vertical-lab arm: BOFN day 441 (12/12 seeds); conventional lab 506 (11/12 seeds) |
| Twin, G5 approved for service (median seed) | fastest vertical-lab arm: BOFN day 734 (12/12 seeds); conventional lab 771 (11/12 seeds) |
| Letter-of-intent targets | 7 ranked, 4 in Utah or the Intermountain West (1 in Utah); first: Utah State University |
| Rank in this synthesis (PR 629's rule) | **6 of 6** (score 29.9); the same rank in 34 of 36 one-at-a-time moves, between 4 and 6 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** capsules inserted a year in US test reactors (HFIR, ATR, MITR), any route and alloy.

| Customer type | Role | Units a year, low / **mid** / high | Printed price, mid | Added to the total |
|---|---|---|---|---|
| test-reactor operators: ORNL (HFIR) | end buyer and maker | 150 / **350** / 600 | $1,500 | yes |
| test-reactor operators: INL (ATR, TREAT) | end buyer and maker | 40 / **100** / 200 | $30K | yes |
| test-reactor operators: MIT (MITR) | end buyer and maker | 2 / **5** / 10 | $25K | yes |
| DOE programs that fund irradiations | funder (not added; units are experiments) | 10 / **20** / 40 | $1.20M | no |
| AM makers of capsules | maker (subset; not added) | 40 / **100** / 200 | n/a | no |
| **all (total)** | | 192 / **455** / 810 | $8,020 | |

- **Price per part, printed:** $2,580 / **$8,020** / $27.5K; **conventional:** $2,970 / **$11K** / $34.1K. Lead time: 2-6 weeks printed, against 8-26 weeks conventional.
- **Annual value (units x printed price):** $495K / **$3.65M** / $22.3M a year; printing saves $1.36M a year against the conventional price at the mid estimates.
- **Incumbent supplier and process:** Machined and welded in national-laboratory shops (most HFIR rabbits are machined aluminum) and at MIT; printed 316H and 316L rabbits at ORNL (40 on one plate), accepted through HFIR's experiment safety basis.
- **Qualification difficulty (thread 1's 1-5 scale):** 2.
- **Yearly benefit of a qualified new alloy or process, mid:** $2.40M, so one month sooner is worth $200K (thread 1's value of time, which thread 5 also uses).
- **Status:** sourced (HFIR); estimate (rest).

Source: thread 1, [`market/cross-field/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/README.md) ([PR 643](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/643), `0aeda12`).

## 2. Where it sits (thread 2)

![N2-irradiation-capsule in place: the capsule in its specimen holder in HFIR's flux trap](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/N2-irradiation-capsule-inplace.jpg)

*The capsule in its specimen holder in HFIR's flux trap: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/cross-field/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills)).*

- **Animation:** the part's own cut, `N2-irradiation-capsule.mp4` (2:53, with `.srt` captions), and the full cut `cross-field-six-parts-full-cut.mp4` from 11:39, both on thread 2's draft release `anchors-cross-field-assemblies` on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published). Each cut runs the assembly, then the tests in thread 3's order.
- **Exploded view:** [`N2-irradiation-capsule-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/N2-irradiation-capsule-exploded.jpg); **real photos and drawings beside the render:** [`N2-irradiation-capsule-evidence.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/N2-irradiation-capsule-evidence.jpg).
- **Visibility:** in the assembly shot the part is never less than 72% visible (mean 95%, last frame 98%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `b2f263b`) | Matrix (thread 3, `0e7478f`) |
|---|---|---|
| 1 | N2-T02 metrology | N2-T02 Dimensional and visual inspection of every component |
| 2 | N2-T03 ct | N2-T03 CT of housings and caps |
| 3 | N2-T04 burst | N2-T04 Out-of-pile burst tests of sample capsules |
| 4 | N2-T05 proof | N2-T05 Hydrostatic pressure test of the welded capsules for insertion |
| 5 | N2-T06 leak | N2-T06 Helium leak test of each sealed capsule |
| 6 | N2-T09 hfir | N2-T09 First irradiation |
| 7 | N2-T10 hotcell | N2-T10 Post-irradiation examination |

The order and the tests match.

Source: thread 2, [`assemblies/cross-field/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/test_order.csv) ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641), `b2f263b`).

## 3. How it gets qualified (thread 3)

**Planned route.** The reactor's experiment safety basis, as ORNL did it: an NQA-1 procurement or dedication plan, the print and weld procedures and witness bars; dimensions, CT, burst tests of sample capsules, a pressure and helium leak test of every insertion capsule, and the thermal analysis; then the authorization, a first irradiation of two capsules, PIE, and acceptance for routine use. The draft ASME Section III Division 5 code case for LPBF 316H is for structural components, and a capsule does not need it. Outside ORNL's programs, reactor time comes through DOE-NE's annual CINR call, about 13 months that are not in the totals (with them the mid case grows from 518 days to about 650). FT-1 prints the 64 mm capsule whole only lying down.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 20 rows) | $132K | **$489K** | $846K |
| Calendar days (critical path) | 221 | **518** | 815 |
| Months | 7 | **17** | 27 |

Gates, mid case (thread 3's `gates.csv`; day 0 is the start of qualification, not funding):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **20** (10-30) | $3,100 |
| G2 | process locked (machine or line, parameters, heat treatment, cleaning) | **112** (55-170) | $96.4K |
| G3 | design values in hand | **112** (55-170) | $104K |
| G4 | part qualified (qualification-article tests passed) | **180** (86-275) | $174K |
| G5 | approved for service (experiment authorization, first irradiation, PIE and acceptance for routine use) | **518** (221-815) | $489K |

Part-level tests on the qualification articles, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | N2-T02 | Dimensional and visual inspection of every component (bore 9.520 mm, counterbores 10.00 mm, cap OD 9.95 mm) | BYU | $500-$3,000 | 3-10 |
| 2 | N2-T03 | CT of housings and caps: wall thickness and porosity in the rupture wall | outside | $1,200-$6,000 | 5-20 |
| 3 | N2-T04 | Out-of-pile burst tests of sample capsules: burst pressure and its spread (destructive) | BYU + outside | $3,500-$28K | 10-30 |
| 4 | N2-T05 | Hydrostatic pressure test of the welded capsules for insertion (ORNL tested its 316H capsules to 6,000 psi) | BYU + outside | $300-$12K | 5-15 |
| 5 | N2-T06 | Helium leak test of each sealed capsule | outside | $3,000-$15K | 3-10 |
| 6 | N2-T09 | First irradiation: two capsules for one HFIR cycle (about 1 dpa) | outside | $40K-$300K | 60-240 |
| 7 | N2-T10 | Post-irradiation examination: visual, dimensions (swelling), leak check, opening and specimen retrieval in a hot cell | outside | $20K-$120K | 30-120 |

**What BYU can run.** 2 of 20 rows at BYU alone, 9 with an outside lab (BYU for development and screening, an accredited lab for the record), 9 outside only. The rows BYU runs, alone or with an outside lab, are 18% of the mid cost.

- BYU alone: N2-M04 Density, porosity; N2-T02 Dimensional and visual inspection of every component.
- BYU + outside: N2-M01 Powder lot acceptance, 316H; N2-P02 Print process lock for the housing wall and the thin...; N2-P03 Heat treatment as the safety basis specifies; N2-M02 Room-temperature tensile of witness bars from each build; N2-M05 Chemistry of printed material; N2-T01 Build capsule sets; N2-T04 Out-of-pile burst tests of sample capsules; N2-T05 Hydrostatic pressure test of the welded capsules for...; N2-T07 Thermal and pressure analysis for the irradiation position.

Source: thread 3, [`qualification/cross-field/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/figures/gantt_N2-irradiation-capsule.png) ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642), `0e7478f`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 12 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates. Simulated.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **95** (55-173; 12/12) | **226** (125-252; 12/12) | **287** (259-301; 12/12) | **312** (289-319; 12/12) | **385** (372-408; 12/12) | **385** (372-408; 12/12) | **452** (420-467; 12/12) | **749** (648-825; 12/12) |
| BOFN (vertical lab) | **142** (91-184; 12/12) | **235** (211-239; 12/12) | **278** (262-289; 12/12) | **300** (283-313; 12/12) | **382** (346-418; 12/12) | **382** (346-418; 12/12) | **441** (396-506; 12/12) | **734** (603-842; 12/12) |
| standard GP (vertical lab) | **141** (98-183; 12/12) | **254** (209-294; 12/12) | **299** (270-331; 12/12) | **326** (292-353; 12/12) | **405** (371-443; 12/12) | **405** (371-443; 12/12) | **482** (420-506; 12/12) | **765** (606-843; 12/12) |
| conventional lab | **187** (178-193; 12/12) | **214** (207-220; 11/12) | **266** (250-272; 11/12) | **376** (358-387; 11/12) | **452** (431-485; 11/12) | **452** (431-485; 11/12) | **506** (480-566; 11/12) | **771** (694-949; 11/12) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $200K a month: pKGFN 1.8 months, $352K; BOFN 2.1 months, $425K; standard GP 0.8 months, $154K. "At least": the conventional lab's median seed misses G4, so the months are counted to day 1,826 only. The fastest arm to G4 here is BOFN (vertical lab).

**Caveat for this part.** The part closest to FT-1's powders: FT-1 prints 316L, and 316H would come from the lab's atomizer. The twin checks the printed wall (0.55 mm nominal) against FT-1's resolution limit and the burst of the 11 mm housing against 30 MPa, a stand-in. N2 is the one part that every arm, the conventional lab included, qualifies at the median seed, and the vertical lab's lead is small.

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_N2-irradiation-capsule.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_floor_N2-irradiation-capsule.png), with each station marked by the nodes it serves ([`stations.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/stations.md) maps every node to today's DAL equipment).

Source: thread 5, [`vertical-lab/out/parts6-beyond/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/summary.json) ([byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589), `97ef29c`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 18) | Utah State University | Logan, UT | utah | 15 (5 x 3) | Faculty lead of the high-throughput creep work in Mechanical and Aerospace Engineering | A letter of collaboration: creep screening of printed capsule-wall specimens, CT of porosity, and student effort; co-author of an NSUF proposal. |
| 2 (overall 22) | Idaho National Laboratory | Idaho Falls, ID | intermountain west | 15 (3 x 5) | ATR experiment design lead (irradiation test engineering), through the NSUF technical lead for ATR | The experiment safety basis requirements for a printed capsule in ATR (wall, material records, tests), a review of the design, and a facility feasibility statement for an NSUF proposal; no endorsement. |
| 3 (overall 29) | Oak Ridge National Laboratory | Oak Ridge, TN | national | 15 (3 x 5) | Group leader for irradiation experiment design at HFIR (role only; national laboratory) | A letter of collaboration through its partnerships office: the capsule acceptance tests it used (burst, dimensional, weld), review of FT-1 prints, and a path to an HFIR or NSUF irradiation. |

7 targets for this part, 4 of them in Utah or the rest of the Intermountain West (1 in Utah); 4 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Kairos Power (12).

Source: thread 4, [`market/cross-field/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi_targets.csv), with the sector letter templates in [`market/cross-field/loi/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi) ([PR 640](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/640), `ce06ab7`). Roles only; nobody has been contacted.

## 6. Where the threads disagree for this part

Status at the threads' heads (second round). For all six parts, the 182 volume figures in thread 4's letters match thread 1's head, and thread 2's animated test order matches thread 3's head ([C8](CONSISTENCY.md#c8-small-differences-with-no-downstream-effect)). For this part:

- **[C5. Calendar time: thread 3's mid case against the twin's days](CONSISTENCY.md#c5-calendar-time-thread-3s-mid-case-against-the-twins-days):** the twin's G5 (day 734-771) and thread 3's mid case (day 518) differ by about the twin's discovery phase; neither waits for the 13 months of a CINR award.
- **[C6. Printability: what FT-1 can print today](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today):** "prints whole on FT-1" holds in 316L, lying down; thread 1's label now says so ("in 316L today and 316H from the atomizer"), as thread 4's letters already did.
