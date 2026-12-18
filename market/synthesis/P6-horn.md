# `P6-horn`: PolarCube 118.75 GHz corrugated feed horn

*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 1, in 33 of the 36 one-at-a-time moves.** The feed horn is the only anchor FT-1 can print in its own alloy, AlSi10Mg. It is also the cheapest and quickest to qualify: $120K and 184 days at the mid case. BYU can run 7 of its 17 rows alone and 4 more with an outside lab, together 32% of the cost (thread 3). Its market is mid-sized, about 2,440 satellite feed horns a year worth $9.76M at printed prices (thread 1). It has the most regional letter targets, 12 of 15, led by Weather Stream, Optisys and CU Boulder (thread 4). Thread 5's rerun checks the horn's tensile properties only, as thread 3 does. The vertical lab's three arms now reach G5 within 17 days of each other (pKGFN day 510, BOFN 522, the standard GP 527), so pKGFN's lead on the horn is gone. The conventional lab gets it approved in 6 of 24 seeds instead of 10, so its median seed still misses the five-year horizon (thread 5). The full grid confirms the quick local check this synthesis ran ([C5](CONSISTENCY.md#p6-the-rerun-against-the-quick-local-check)).
<!-- END generated: takeaway -->

| | |
|---|---|
| Material | AlSi10Mg |
| Market rows count | feed horns built a year for satellites, any route (Starlink-type phased arrays excluded) |
| Units a year, low / mid / high | 1,170 / **2,440** / 4,880 |
| Printed price vs conventional, mid | $4,000 vs $6,000 |
| Annual value (units x printed price), mid | $9.76M (low $1.17M, high $48.8M) |
| Qualification, mid (thread 3) | $120K and 184 days (6 months) |
| Twin, days to G4 part qualified (median seed) | pKGFN 492; conventional lab not reached by day 1,826 |
| Twin, days to G5 approved (median seed) | pKGFN 510; conventional lab not reached by day 1,826 |
| Letter-of-intent targets | 15 ranked, 12 in Utah or the Intermountain West (3 in Utah); first: Orbital Micro Systems (doing business as Weather Stream) |
| Rank in this synthesis | **1 of 6** (score 977.8); the same rank in 33 of 36 one-at-a-time moves, between 1 and 4 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** feed horns built a year for satellites, any route (Starlink-type phased arrays excluded).

| Customer type | Role | What the row counts | Units a year, low / **mid** / high | Added to the total |
|---|---|---|---|---|
| government and university test programs | end buyer | mm-wave horns for cubesat radiometers a year | 1 / **5** / 20 | yes |
| satellite makers | end buyer | feed horns for GEO multibeam and large satellites a year | 700 / **1,500** / 3,000 | yes |
| startups | end buyer | horns for non-megaconstellation smallsats a year | 469 / **935** / 1,860 | yes |
| satellite makers | adjacent family (waveguides and filters; not added) | waveguide and RF-filter parts a year (adjacent family, same process) | 3,000 / **9,000** / 18,000 | no |
| AM service bureaus | maker for others (subset; not added) | printed horns made for satellite makers a year (share of the rows above) | 120 / **480** / 1,500 | no |
| **all (total)** | | | 1,170 / **2,440** / 4,880 | |

- **Price per part, printed:** $1,000 / **$4,000** / $10K; **conventional:** $1,500 / **$6,000** / $20K. Lead time: 2-9 weeks printed, against 4-48 weeks conventional.
- **Annual value (units x printed price):** $1.17M / **$9.76M** / $48.8M a year; printing saves $4.88M a year against the conventional price at the mid estimates.
- **Incumbent supplier and process:** Conventional: split-block machining and electroforming (catalog horn makers such as Eravant, Mi-Wave, Pasternack; in-house at satellite primes). Printed: SWISSto12 (feed chains for Northrop Grumman GEOStar-3, Thales Alenia Space, Inmarsat-8), Optisys (West Jordan, UT), Airbus with 3D Systems, Maxar (printed waveguide flown 2021).
- **Qualification difficulty (thread 1's 1-5 scale):** 2.
- **Yearly benefit of a qualified new alloy or process, mid:** $878K, so one month sooner is worth $73.2K (thread 1's value of time, which thread 5 also uses).
- **Status:** estimate.

Source: thread 1, [`market/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/README.md) ([PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591), `1fa0c42`).

## 2. Where it sits (thread 2)

![P6-horn in place: the horn on the receiver, facing the reflector](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P6-horn-in-place.jpg)

*The horn on the receiver, facing the reflector: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills)).*

- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at 8:30](https://www.youtube.com/watch?v=6qb_C5pOjGg&t=510s) (unlisted, a preliminary draft render). The part's own cut, `P6-horn.mp4` with captions, is on thread 2's draft release on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published).
- **Exploded view:** [`P6-horn-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P6-horn-exploded.jpg).
- **Visibility:** in the assembly shot the part is never less than 86% visible (mean 100%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `65be096`, from thread 3's `a92010e`) | Matrix (thread 3, `0270678`) |
|---|---|---|
| 1 | P6-T02 ct | P6-T02 CT and dimensional check of corrugations and aperture |
| 2 | P6-T03 rough | P6-T03 Surface roughness of the bore and corrugations |
| 3 | P6-T04 s11 | P6-T04 Return loss |
| 4 | P6-T05 pattern | P6-T05 Gain and far-field patterns at 118.75 GHz |
| 5 | P6-T06 vibe | P6-T06 Random vibration at protoflight level, 14.1 Grms for 1 min per axis |
| 6 | P6-T07 tvac | P6-T07 Thermal vacuum cycling at protoflight margins |
| 7 | P6-T08 s11_post | P6-T08 Post-environment RF re-check |

The order and the tests match.

Source: thread 2, [`assemblies/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/test_order.csv) ([PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598), `65be096`).

## 3. How it gets qualified (thread 3)

**Planned route.** NASA-STD-6030 Class C, which 6030 allows for a non-safety part on a CubeSat mission: a 6-coupon process qualification, 2 witness coupons per build, no allowables and no NDE requirement; then the RF tests (return loss, gain and patterns at 118.75 GHz) and GEVS protoflight vibration and thermal vacuum.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 17 rows) | $51.4K | **$120K** | $188K |
| Calendar days (critical path) | 75 | **184** | 292 |
| Months | 2 | **6** | 10 |

Gates, mid case (thread 3's `gates.csv`):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **12** (5-20) | $1,550 |
| G2 | process locked (machine, parameters and heat treatment) | **45** (20-70) | $14.8K |
| G3 | design values in hand | **56** (22-90) | $19.9K |
| G4 | part qualified (qualification-unit tests passed) | **156** (65-247) | $102K |
| G5 | approved for flight or service | **184** (75-292) | $120K |

Part-level tests on the qualification article, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | P6-T02 | CT and dimensional check of corrugations and aperture | outside | $600-$3,000 | 5-20 |
| 2 | P6-T03 | Surface roughness of the bore and corrugations | BYU | $150-$600 | 1-5 |
| 3 | P6-T04 | Return loss (S11) near 118.75 GHz | outside | $2,100-$9,000 | 5-20 |
| 4 | P6-T05 | Gain and far-field patterns at 118.75 GHz | outside | $5,000-$20K | 10-45 |
| 5 | P6-T06 | Random vibration at protoflight level, 14.1 Grms for 1 min per axis (component) or CubeSat level | outside | $12K-$26K | 10-30 |
| 6 | P6-T07 | Thermal vacuum cycling at protoflight margins | outside | $17.5K-$50K | 10-30 |
| 7 | P6-T08 | Post-environment RF re-check (S11 and a pattern cut) | outside | $3,000-$15K | 5-30 |

**What BYU can run.** 7 of 17 rows at BYU alone, 4 with an outside lab (BYU for development and screening, an accredited lab for the record), 6 outside only. The rows BYU runs, alone or with an outside lab, are 32% of the mid cost.

- BYU alone: P6-P01 FT-1 machine qualification: laser power, spot, scanner calibration, artifacts; P6-P02 QMP-C and parameter lock for thin features; P6-P03 Stress relief; P6-M03 Density, porosity and microstructure; P6-M04 Chemistry; P6-T01 Build protoflight and spare horns; P6-T03 Surface roughness of the bore and corrugations.
- BYU + outside: P6-M01 Powder lot acceptance; P6-M02 Room-temperature tensile; P6-P04 Surface finishing; P6-T09 Mission M&P and AM control plan sign-off; launch-provider compliance.

Source: thread 3, [`qualification/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/figures/gantt_P6-horn.png) ([PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590), `0270678`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 24 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **171** (81-212; 24/24) | **247** (234-268; 24/24) | **380** (328-452; 24/24) | **394** (337-463; 24/24) | **421** (352-483; 24/24) | **425** (356-492; 24/24) | **492** (418-590; 24/24) | **510** (435-620; 24/24) |
| BOFN (vertical lab) | **175** (112-212; 24/24) | **254** (238-280; 24/24) | **382** (321-441; 24/24) | **400** (339-460; 24/24) | **417** (365-490; 24/24) | **424** (368-500; 24/24) | **508** (423-587; 23/24) | **522** (437-608; 23/24) |
| standard GP (vertical lab) | **175** (81-262; 24/24) | **248** (204-285; 24/24) | **374** (316-538; 24/24) | **389** (333-551; 24/24) | **403** (353-573; 24/24) | **410** (358-577; 24/24) | **508** (423-641; 24/24) | **527** (437-657; 24/24) |
| conventional lab | **441** (365-553; 24/24) | **620** (509-777; 21/24) | **807** (632-1,094; 21/24) | **835** (652-1,109; 21/24) | **872** (675-1,125; 21/24) | **not reached** (1,502-not reached; 7/24) | **not reached** (not reached-not reached; 6/24) | **not reached** (not reached-not reached; 6/24) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $73.2K a month: pKGFN 43.8 months, at least $3.21M; BOFN 43.3 months, at least $3.17M; standard GP 43.3 months, at least $3.17M. The fastest arm to G4 here is pKGFN (vertical lab).

**Caveat for this part.** The only part FT-1 prints in its own alloy. Since thread 5's rerun the twin checks tensile only, as thread 3's P6-M02 does. Nothing checks the horn's fatigue strength, which thread 3 leaves to the part-level vibration test (P6-T06). The conventional lab finds the print window late because it starts at 1.75 wt% copper, where no laser setting prints, and its rules cut copper only after an elongation verdict (thread 5's trace, `why_conventional_p6.md`).

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_P6-horn.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_floor_P6-horn.png), with each station marked by the nodes it serves.

Source: thread 5, [`vertical-lab/out/parts6/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/summary.json) ([byu-vcl PR 580](https://github.com/vertical-cloud-lab/byu-vcl/pull/580), `394e5fa`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 3) | Orbital Micro Systems (doing business as Weather Stream) | Boulder, Colorado | intermountain west | 20 (4 x 5) | CEO, or the payload and antenna lead | Horn requirements and drawings, RF test, flight data, possible cost share. |
| 2 (overall 6) | Optisys | Salt Lake City, Utah | utah | 16 (4 x 4) | CEO, or the CTO, who leads its RF and antenna design (team page, Dec 2026) | Comparison prints, RF measurement in its own anechoic chamber, industry cost share. |
| 3 (overall 9) | University of Colorado Boulder | Boulder, Colorado | intermountain west | 16 (4 x 4) | PolarCube radiometer faculty lead (Center for Environmental Technology) | Horn design and drawings, RF test history, student and lab collaboration. |

15 targets for this part, 12 of them in Utah or the rest of the Intermountain West (3 in Utah); 5 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Orbital Micro Systems (doing business as Weather Stream) (20); Optisys (16); Custom Microwave Inc. (Vitesse Systems, now Lyntris) (12).

Source: thread 4, [`market/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_targets.csv), with each part's letter in [`loi_letters.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_letters.md) ([PR 626](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/626), `4657166`). Roles only; thread 4's CSV names people only where they spoke in public on the part.

## 6. Where the threads disagree for this part

For all six parts, the volumes in thread 4's letters match thread 1's ([C7](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect)). Thread 5's rerun read threads 1 and 3 one commit before their latest fixes ([C3](CONSISTENCY.md#c3-thread-5s-market-and-test-inputs-match-the-final-files)), which matters for P3's engine row ([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)) and P2's value of time ([C11](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price)). For this part:

- **[C1. Thread 1's qualification columns come from thread 3's superseded draft](CONSISTENCY.md#c1-thread-1s-qualification-columns-come-from-thread-3s-superseded-draft):** resolved in thread 1 (`1fa0c42`); small for P6.
- **[C5. The twin's property checks differ from thread 3's tests (P1, P3, P5, P6)](CONSISTENCY.md#c5-the-twins-property-checks-differ-from-thread-3s-tests-p1-p3-p5-p6):** resolved in thread 5 (`394e5fa`): tensile only. The full grid confirms the quick local check: the three vertical-lab arms finish within 17 days of each other, and the conventional lab gets the horn approved in 6 of 24 seeds instead of 10.
- **[C7. Small differences with no downstream effect](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect):** resolved in thread 3 (`155a475`): P6-M01 cites issue 480 for the 319-type alloy. Optisys is still in West Jordan in thread 1 and Salt Lake City in thread 4.
