# `P3-fuelnozzle`: GE LEAP fuel nozzle tip

*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 5.** The fuel nozzle tip is the largest market and the hardest door to open. GE prints every LEAP tip at Auburn, about 42,000 a year, worth $84.0M at an estimated $2,000 each, and no outsider can sell this part (thread 1). Its Part 33 qualification is also the costliest of the six: $13.6M and 768 days at the mid case. 81% of that cost is a notional share of engine tests, and the rows BYU runs are 1% (thread 3). On the twin the standard GP reaches G5 first, on day 1,056. The conventional lab's median seed misses G5 within five years, and only 9 of 24 seeds reach it (thread 5). The regional letter targets, led by Beehive Industries in Centennial, Colorado, build nozzles for other engines. Their qualification routes are lighter than Part 33, so for them thread 3's cost is an upper bound (thread 4; see [C9](CONSISTENCY.md#c9-p3s-letter-targets-qualify-on-lighter-routes-than-part-33)).
<!-- END generated: takeaway -->

| | |
|---|---|
| Material | CoCr (Co-28Cr-6Mo) |
| Market rows count | LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed |
| Units a year, low / mid / high | 27,300 / **42,000** / 57,800 |
| Printed price vs conventional, mid | $2,000 vs $2,900 |
| Annual value (units x printed price), mid | $84.0M (low $19.1M, high $173M) |
| Qualification, mid (thread 3) | $13.6M and 768 days (25 months) |
| Twin, days to G4 part qualified (median seed) | pKGFN 1,070; conventional lab not reached by day 1,826 |
| Twin, days to G5 approved (median seed) | pKGFN 1,172; conventional lab not reached by day 1,826 |
| Letter-of-intent targets | 11 ranked, 5 in Utah or the Intermountain West (1 in Utah); first: Beehive Industries |
| Rank in this synthesis | **5 of 6** (score 30.9); the same rank in 26 of 36 one-at-a-time moves, between 4 and 6 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed.

| Customer type | Role | What the row counts | Units a year, low / **mid** / high | Added to the total |
|---|---|---|---|---|
| aircraft-engine OEMs and their suppliers | end buyer (makes in-house) | tips for new LEAP engines a year | 26,000 / **38,900** / 49,400 | yes |
| depots and MRO shops | end buyer (spares) | replacement tips a year (spares and restoration) | 1,300 / **3,100** / 8,400 | yes |
| AM service bureaus | maker for others (none for this part) | LEAP tips printed outside GE | 0 / **0** / 0 | no |
| **all (total)** | | | 27,300 / **42,000** / 57,800 | |

- **Price per part, printed:** $700 / **$2,000** / $3,000; **conventional:** $1,000 / **$2,900** / $4,300. Lead time: 2-6 weeks printed, against 52-78 weeks conventional.
- **Annual value (units x printed price):** $19.1M / **$84.0M** / $173M a year; printing saves $37.8M a year against the conventional price at the mid estimates.
- **Incumbent supplier and process:** LPBF, made in-house by GE Aerospace at Auburn, AL (more than 40 printers by 2018); a captive part. The nozzle assembly around it is restored under CFM's maintenance manual.
- **Qualification difficulty (thread 1's 1-5 scale):** 5.
- **Yearly benefit of a qualified new alloy or process, mid:** $5.14M, so one month sooner is worth $428K (thread 1's value of time, which thread 5 also uses).
- **Status:** sourced (volumes); estimate (prices).

Source: thread 1, [`market/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8d8776629c996e4cd09d6052139b1fd93646607f/market/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8d8776629c996e4cd09d6052139b1fd93646607f/market/README.md) ([PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591), `8d87766`).

## 2. Where it sits (thread 2)

![P3-fuelnozzle in place: the tip in its swirler cup](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/356a47e207f240fe9fe938a4171881def130000a/assemblies/stills/P3-fuelnozzle-in-place.jpg)

*The tip in its swirler cup: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/356a47e207f240fe9fe938a4171881def130000a/assemblies/stills)).*

- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at 3:45](https://www.youtube.com/watch?v=pXD0CqHUCnk&t=225s) (unlisted, a preliminary draft render). The part's own cut, `P3-fuelnozzle.mp4` with captions, is on thread 2's draft release on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published).
- **Exploded view:** [`P3-fuelnozzle-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/356a47e207f240fe9fe938a4171881def130000a/assemblies/stills/P3-fuelnozzle-exploded.jpg).
- **Visibility:** in the assembly shot the part is never less than 37% visible (mean 90%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's final matrix:

| # | Animated (thread 2, from thread 3's draft `0799ca6`) | Final matrix (thread 3, `a92010e`) |
|---|---|---|
| 1 | P3-T03 ct | P3-T03 CT and first article inspection |
| 2 | P3-T04 proof | P3-T04 Proof pressure |
| 3 | P3-T05 flow | P3-T05 Flow number and spray pattern |
| 4 | P3-T06 vibe | P3-T11 Burst test of three tips |
| 5 | P3-T07 rig | P3-T06 Component vibration endurance on a shaker |
| 6 | P3-T08 coking | P3-T07 Combustor rig |
| 7 | P3-T09 engine | P3-T08 Fuel coking and thermal cycling durability rig |
| 8 | - | P3-T09 Engine tests |

**The two differ**; see [CONSISTENCY.md](CONSISTENCY.md#c2-thread-2s-test-animations-follow-thread-3s-draft-order).

Source: thread 2, [`assemblies/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/356a47e207f240fe9fe938a4171881def130000a/assemblies/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/356a47e207f240fe9fe938a4171881def130000a/assemblies/test_order.csv) ([PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598), `356a47e`).

## 3. How it gets qualified (thread 3)

**Planned route.** 14 CFR Part 33 with FAA AC 33.15-3 (2023) for powder-bed-fusion engine parts: design minimums with MMPDS rigor (C-basis sampling, 100 per orientation from 10 powder heats), proof and burst (33.64), rig tests, and the 150-hour endurance and maintenance-inspection engine tests (33.87, 33.90). Reduced route: a change to an existing type design, as for the GE90-94B T25 housing.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 25 rows) | $2.87M | **$13.6M** | $24.3M |
| Calendar days (critical path) | 395 | **768** | 1,140 |
| Months | 13 | **25** | 37 |

Gates, mid case (thread 3's `gates.csv`):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **28** (15-40) | $15.5K |
| G2 | process locked (machine, parameters and heat treatment) | **235** (130-340) | $555K |
| G3 | design values in hand | **275** (150-400) | $936K |
| G4 | part qualified (qualification-unit tests passed) | **648** (335-960) | $13.4M |
| G5 | approved for flight or service | **768** (395-1,140) | $13.6M |

Part-level tests on the qualification article, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | P3-T03 | CT and first article inspection | outside | $8,700-$102K | 10-30 |
| 2 | P3-T04 | Proof pressure (the greatest of 1.1x max working, 1.33x normal working, or normal + 5 psi; 1-min hold) and leak test of each nozzle | outside | $36K-$156K | 10-25 |
| 3 | P3-T05 | Flow number and spray pattern (patternation) of each nozzle | BYU + outside | $2,400-$36K | 5-20 |
| 4 | P3-T11 | Burst test of three tips (the greatest of 1.15x max possible, 1.5x max working, or max possible + 5 psi) | outside | $9,000-$36K | 10-30 |
| 5 | P3-T06 | Component vibration endurance on a shaker | outside | $24K-$52K | 15-40 |
| 6 | P3-T07 | Combustor rig: ignition, lean blowout, emissions, pattern factor | outside | $300K-$1.40M | 60-180 |
| 7 | P3-T08 | Fuel coking and thermal cycling durability rig | outside | $100K-$600K | 60-180 |
| 8 | P3-T09 | Engine tests: 150-h endurance (25 x 6-h sequence), initial maintenance inspection test, teardown | outside | $2.00M-$20.0M | 120-365 |

**What BYU can run.** 0 of 25 rows at BYU alone, 6 with an outside lab (BYU for development and screening, an accredited lab for the record), 19 outside only. The rows BYU runs, alone or with an outside lab, are 1% of the mid cost.

- BYU + outside: P3-M01 Powder lot acceptance; P3-M02 Room-temperature tensile; P3-M05 High-cycle fatigue at temperature; P3-M08 Chemistry; P3-P04 As-built internal surface roughness and its effect on flow; P3-T05 Flow number and spray pattern.

Source: thread 3, [`qualification/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a92010e16296af06452385784465d8bce1ec8ca3/qualification/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a92010e16296af06452385784465d8bce1ec8ca3/qualification/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a92010e16296af06452385784465d8bce1ec8ca3/qualification/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a92010e16296af06452385784465d8bce1ec8ca3/qualification/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a92010e16296af06452385784465d8bce1ec8ca3/qualification/figures/gantt_P3-fuelnozzle.png) ([PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590), `a92010e`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 24 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **204** (87-226; 24/24) | **278** (259-298; 24/24) | **406** (335-856; 24/24) | **437** (362-895; 24/24) | **625** (507-1,103; 24/24) | **668** (538-1,140; 24/24) | **1,070** (808-1,400; 24/24) | **1,172** (893-1,470; 22/24) |
| BOFN (vertical lab) | **202** (91-235; 24/24) | **290** (252-308; 24/24) | **397** (311-500; 23/24) | **440** (343-539; 23/24) | **615** (485-759; 23/24) | **648** (510-798; 23/24) | **1,070** (720-not reached; 18/24) | **1,168** (791-not reached; 18/24) |
| standard GP (vertical lab) | **201** (106-228; 24/24) | **289** (261-325; 24/24) | **362** (334-448; 24/24) | **393** (363-482; 24/24) | **553** (497-679; 24/24) | **585** (523-718; 24/24) | **949** (766-1,225; 21/24) | **1,056** (840-1,356; 20/24) |
| conventional lab | **204** (192-213; 24/24) | **372** (332-530; 24/24) | **873** (601-991; 23/24) | **996** (759-1,121; 23/24) | **1,133** (896-1,299; 23/24) | **1,356** (1,135-not reached; 16/24) | **not reached** (1,594-not reached; 11/24) | **not reached** (1,663-not reached; 9/24) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $428K a month: pKGFN 24.8 months, at least $10.6M; BOFN 24.8 months, at least $10.6M; standard GP 28.8 months, at least $12.3M. The fastest arm to G4 here is standard GP (vertical lab).

**Caveat for this part.** FT-1 prints the Delavan exit end as the geometry proxy; the alloy (CoCr) is not confirmed for the LEAP tip. The twin's hot property is yield at 760 C (thread 3 tests at about 650 and 870 C), and it makes 5 powder lots for G1 where thread 3 asks for 10.

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/4cd5c94de294a4aee0a33070e93f898ed97f9fda/vertical-lab/out/parts6/fig/dag_P3-fuelnozzle.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/4cd5c94de294a4aee0a33070e93f898ed97f9fda/vertical-lab/out/parts6/fig/dag_floor_P3-fuelnozzle.png), with each station marked by the nodes it serves.

Source: thread 5, [`vertical-lab/out/parts6/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4cd5c94de294a4aee0a33070e93f898ed97f9fda/vertical-lab/out/parts6/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/4cd5c94de294a4aee0a33070e93f898ed97f9fda/vertical-lab/out/parts6/summary.json) ([byu-vcl PR 580](https://github.com/vertical-cloud-lab/byu-vcl/pull/580), `4cd5c94`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 8) | Beehive Industries | Centennial, Colorado (headquarters); Knoxville, Tennessee (printing); Cincinnati area, Ohio (machining) | intermountain west | 16 (4 x 4) | Head of additive manufacturing or combustor and fuel-system design lead | Injector requirements, engine or rig test opportunities, possible cost share on an STTR/AFWERX topic |
| 2 (overall 13) | Parker Aerospace | Mentor, Ohio (division); Clyde, New York (AA TECH); Glendale, Arizona (AA TECH aftermarket) | national | 15 (3 x 5) | AA TECH engineering or aftermarket (Glendale) manager; Parker GTFSD additive manufacturing lead | Nozzle requirements, flow and spray test support, repair findings |
| 3 (overall 14) | Williams International | Ogden, Utah | utah | 12 (4 x 3) | Combustion and fuel-systems engineering manager, or head of advanced manufacturing, Ogden plant | Small-engine injector requirements, flow or spray rig testing, engine-test path; in-kind engineering time |

11 targets for this part, 5 of them in Utah or the rest of the Intermountain West (1 in Utah); 5 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Beehive Industries (16); Parker Aerospace (15); Williams International (12).

Source: thread 4, [`market/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_targets.csv), with each part's letter in [`loi_letters.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_letters.md) ([PR 626](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/626), `4657166`). Roles only; thread 4's CSV names people only where they spoke in public on the part.

## 6. Where the threads disagree for this part

For all six parts, thread 5 read the final files of threads 1 and 3 ([C3](CONSISTENCY.md#c3-thread-5s-market-and-test-inputs-match-the-final-files)), and the volumes in thread 4's letters match thread 1's ([C7](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect)). For this part:

- **[C1. Thread 1's qualification columns come from thread 3's superseded draft](CONSISTENCY.md#c1-thread-1s-qualification-columns-come-from-thread-3s-superseded-draft):** thread 1 used $2.72M-$24.2M and 365-1,060 days; the final is $2.87M-$24.3M and 395-1,140 days (+6% on its value of a faster qualification).
- **[C2. Thread 2's test animations follow thread 3's draft order](CONSISTENCY.md#c2-thread-2s-test-animations-follow-thread-3s-draft-order):** the final matrix adds P3-T11, a burst test of three tips, between the flow test and vibration.
- **[C5. The twin's property checks differ from thread 3's tests (P1, P3, P5, P6)](CONSISTENCY.md#c5-the-twins-property-checks-differ-from-thread-3s-tests-p1-p3-p5-p6):** the twin checks yield at 760 C and fatigue at room temperature; thread 3 tests at about 650 and 870 C, and fatigue at temperature.
- **[C6. The twin makes 5 powder lots for P3, where thread 3 asks for 10](CONSISTENCY.md#c6-the-twin-makes-5-powder-lots-for-p3-where-thread-3-asks-for-10):** the twin makes 5 powder lots for G1; thread 3 asks for 10.
- **[C7. Small differences with no downstream effect](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect):** 19 nozzles per LEAP engine in threads 3 and 4, 18.5 (18 or 19) in thread 1.
- **[C9. P3's letter targets qualify on lighter routes than Part 33](CONSISTENCY.md#c9-p3s-letter-targets-qualify-on-lighter-routes-than-part-33):** the regional targets qualify on lighter routes than Part 33. Without the notional engine-test row ($11.0M), P3 costs about $2.6M and moves from fifth to fourth.
