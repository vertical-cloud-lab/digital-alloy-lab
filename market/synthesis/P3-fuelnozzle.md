# `P3-fuelnozzle`: GE LEAP fuel nozzle tip

*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 4, close behind the kick-panel bracket.** The fuel nozzle tip is the largest market and the hardest door to open. GE prints every LEAP tip at Auburn, about 42,000 a year, worth $84.0M at an estimated $2,000 each, and no outsider can sell this part (thread 1). Thread 3 scopes it as it scopes the injector, with the engine-level tests left to the engine program: $2.58M and 525 days at the mid case, instead of $13.6M and 768 days with them. The two rig campaigns are about half the cost, and the rows BYU runs with an outside lab are 8% (thread 3). Threads 1, 2 and 5 now use the same scope. On the twin, thread 3's hot checks make P3 the slowest part, but without the engine row every vertical-lab arm qualifies it. pKGFN reaches G5 on day 1,251 (20 of 24 seeds), the standard GP on day 1,279 and BOFN on day 1,287 (17 of 24 seeds each), and the conventional lab qualifies it in no seed (thread 5). P3 ran on another machine than the other parts, which accounts for 39 of pKGFN's 97 days sooner at G4 ([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)). The regional letter targets, led by Beehive Industries in Centennial, Colorado, build nozzles for other engines on lighter routes than Part 33 (thread 4; see [C9](CONSISTENCY.md#c9-p3s-letter-targets-qualify-on-lighter-routes-than-part-33)).
<!-- END generated: takeaway -->

| | |
|---|---|
| Material | CoCr (Co-28Cr-6Mo) |
| Market rows count | LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed |
| Units a year, low / mid / high | 27,300 / **42,000** / 57,800 |
| Printed price vs conventional, mid | $2,000 vs $2,900 |
| Annual value (units x printed price), mid | $84.0M (low $19.1M, high $173M) |
| Qualification, mid (thread 3) | $2.58M and 525 days (17 months) |
| Twin, days to G4 part qualified (median seed) | pKGFN 1,168; conventional lab not reached by day 1,826 |
| Twin, days to G5 approved (median seed) | pKGFN 1,251; conventional lab not reached by day 1,826 |
| Letter-of-intent targets | 11 ranked, 5 in Utah or the Intermountain West (1 in Utah); first: Beehive Industries |
| Rank in this synthesis | **4 of 6** (score 162.8); the same rank in 25 of 36 one-at-a-time moves, between 2 and 5 in all of them ([ranking](README.md#ranking)) |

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

Source: thread 1, [`market/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ecbe7c8e0902d4ab54fa1796ecb23cedf3e2af27/market/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ecbe7c8e0902d4ab54fa1796ecb23cedf3e2af27/market/README.md) ([PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591), `ecbe7c8`).

## 2. Where it sits (thread 2)

![P3-fuelnozzle in place: the tip in its swirler cup](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/83c8b68346952dcb8288368a8ae2b9af053dd502/assemblies/stills/P3-fuelnozzle-in-place.jpg)

*The tip in its swirler cup: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/83c8b68346952dcb8288368a8ae2b9af053dd502/assemblies/stills)).*

- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at 4:44](https://www.youtube.com/watch?v=sNtYsQkBKns&t=284s) (unlisted, a preliminary draft render). The part's own cut, `P3-fuelnozzle.mp4` with captions, is on thread 2's draft release on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published).
- **Exploded view:** [`P3-fuelnozzle-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/83c8b68346952dcb8288368a8ae2b9af053dd502/assemblies/stills/P3-fuelnozzle-exploded.jpg).
- **Visibility:** in the assembly shot the part is never less than 37% visible (mean 90%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `83c8b68`) | Matrix (thread 3, `0270678`) |
|---|---|---|
| 1 | P3-T03 ct | P3-T03 CT and first article inspection |
| 2 | P3-T04 proof | P3-T04 Proof pressure |
| 3 | P3-T05 flow | P3-T05 Flow number and spray pattern |
| 4 | P3-T11 burst | P3-T11 Burst test of three tips |
| 5 | P3-T06 vibe | P3-T06 Component vibration endurance on a shaker |
| 6 | P3-T07 rig | P3-T07 Combustor rig |
| 7 | P3-T08 coking | P3-T08 Fuel coking and thermal cycling durability rig |

The order and the tests match.

Source: thread 2, [`assemblies/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/83c8b68346952dcb8288368a8ae2b9af053dd502/assemblies/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/83c8b68346952dcb8288368a8ae2b9af053dd502/assemblies/test_order.csv) ([PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598), `83c8b68`).

## 3. How it gets qualified (thread 3)

**Planned route.** 14 CFR Part 33 with FAA AC 33.15-3 (2023) for powder-bed-fusion engine parts: design minimums with MMPDS rigor (C-basis sampling, 100 per orientation from 10 powder heats), proof and burst (33.64), vibration, the combustor and coking rigs, then the FAA's findings on the part's material, process and component tests. The engine-level tests (33.87 endurance, 33.90 inspection, teardown) are left to the engine program, as for P1. Reduced route: a change to an existing type design, as for the GE90-94B T25 housing.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 24 rows) | $870K | **$2.58M** | $4.29M |
| Calendar days (critical path) | 275 | **525** | 775 |
| Months | 9 | **17** | 25 |

Gates, mid case (thread 3's `gates.csv`):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **28** (15-40) | $15.5K |
| G2 | process locked (machine, parameters and heat treatment) | **235** (130-340) | $555K |
| G3 | design values in hand | **275** (150-400) | $936K |
| G4 | part qualified (qualification-unit tests passed) | **405** (215-595) | $2.44M |
| G5 | approved for flight or service | **525** (275-775) | $2.58M |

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

**What BYU can run.** 0 of 24 rows at BYU alone, 6 with an outside lab (BYU for development and screening, an accredited lab for the record), 18 outside only. The rows BYU runs, alone or with an outside lab, are 8% of the mid cost.

- BYU + outside: P3-M01 Powder lot acceptance; P3-M02 Room-temperature tensile; P3-M05 High-cycle fatigue at temperature; P3-M08 Chemistry; P3-P04 As-built internal surface roughness and its effect on flow; P3-T05 Flow number and spray pattern.

Source: thread 3, [`qualification/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/figures/gantt_P3-fuelnozzle.png) ([PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590), `0270678`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 24 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **208** (87-229; 24/24) | **335** (302-368; 24/24) | **844** (463-994; 24/24) | **877** (494-1,032; 24/24) | **1,037** (637-1,193; 24/24) | **1,069** (659-1,236; 24/24) | **1,168** (744-1,427; 20/24) | **1,251** (840-1,551; 20/24) |
| BOFN (vertical lab) | **197** (91-235; 24/24) | **380** (327-479; 24/24) | **711** (464-1,116; 24/24) | **756** (506-1,166; 24/24) | **918** (675-1,310; 24/24) | **953** (709-1,377; 21/24) | **1,185** (833-not reached; 17/24) | **1,287** (936-not reached; 17/24) |
| standard GP (vertical lab) | **202** (106-229; 24/24) | **457** (380-546; 24/24) | **837** (689-1,095; 24/24) | **880** (719-1,134; 24/24) | **1,011** (855-1,271; 24/24) | **1,038** (880-1,299; 22/24) | **1,190** (963-not reached; 17/24) | **1,279** (1,039-not reached; 17/24) |
| conventional lab | **204** (192-213; 24/24) | **not reached** (1,378-not reached; 10/24) | **not reached** (not reached; 4/24) | **not reached** (not reached; 2/24) | **not reached** (not reached; 1/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) | **not reached** (not reached; 0/24) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $428K a month: pKGFN 21.6 months, at least $9.26M; BOFN 21.1 months, at least $9.02M; standard GP 20.9 months, at least $8.94M. The fastest arm to G4 here is pKGFN (vertical lab).

**Caveat for this part.** FT-1 prints the Delavan exit end as the geometry proxy; the alloy (CoCr) is not confirmed for the LEAP tip. Since thread 5's rerun with thread 3's checks, the twin checks yield at 870 and 650 C and fatigue at 650 C, as thread 3 does, and makes 10 powder lots. Its stand-in factors for the hot properties (0.36 and 0.90 of room temperature) shrink the feasible region from 6.5% to 1.7% of designs, which is why P3 is the slowest part. Its 96 campaigns were then rerun without the engine row (P3-T09), on another machine than the other five parts, with a control on the old matrix on the same machine. Of pKGFN's 97 days sooner at G4, 39 are the machine's and 58 the row's; the standard GP's 68 are all the row's, and BOFN's median seed qualifies again. The twin draws each G4 verdict from the stream discovery also uses, so a G4 that comes sooner is drawn again: in 26 of the 72 optimizer campaigns the first G4 came out differently, both ways. The four arms share one machine on P3, so they compare fairly with each other; P3's days beside another part's come from two machines (C10).

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/27ca4d1aa7c2228a5e23807f2126937c450b6b03/vertical-lab/out/parts6/fig/dag_P3-fuelnozzle.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/27ca4d1aa7c2228a5e23807f2126937c450b6b03/vertical-lab/out/parts6/fig/dag_floor_P3-fuelnozzle.png), with each station marked by the nodes it serves.

Source: thread 5, [`vertical-lab/out/parts6/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/27ca4d1aa7c2228a5e23807f2126937c450b6b03/vertical-lab/out/parts6/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/27ca4d1aa7c2228a5e23807f2126937c450b6b03/vertical-lab/out/parts6/summary.json) ([byu-vcl PR 580](https://github.com/vertical-cloud-lab/byu-vcl/pull/580), `27ca4d1`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 8) | Beehive Industries | Centennial, Colorado (headquarters); Knoxville, Tennessee (printing); Cincinnati area, Ohio (machining) | intermountain west | 16 (4 x 4) | Head of additive manufacturing or combustor and fuel-system design lead | Injector requirements, engine or rig test opportunities, possible cost share on an STTR/AFWERX topic |
| 2 (overall 13) | Parker Aerospace | Mentor, Ohio (division); Clyde, New York (AA TECH); Glendale, Arizona (AA TECH aftermarket) | national | 15 (3 x 5) | AA TECH engineering or aftermarket (Glendale) manager; Parker GTFSD additive manufacturing lead | Nozzle requirements, flow and spray test support, repair findings |
| 3 (overall 14) | Williams International | Ogden, Utah | utah | 12 (4 x 3) | Combustion and fuel-systems engineering manager, or head of advanced manufacturing, Ogden plant | Small-engine injector requirements, flow or spray rig testing, engine-test path; in-kind engineering time |

11 targets for this part, 5 of them in Utah or the rest of the Intermountain West (1 in Utah); 5 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Beehive Industries (16); Parker Aerospace (15); Williams International (12).

Source: thread 4, [`market/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/03bc3867862862693a870d981d749dd024118a1c/market/loi_targets.csv), with each part's letter in [`loi_letters.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/03bc3867862862693a870d981d749dd024118a1c/market/loi_letters.md) ([PR 626](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/626), `03bc386`). Roles only; thread 4's CSV names people only where they spoke in public on the part.

## 6. Where the threads disagree for this part

For all six parts, the volumes in thread 4's letters match thread 1's head ([C7](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect)), and what thread 5 reads from threads 1 and 3 matches their heads ([C3](CONSISTENCY.md#c3-thread-5s-market-and-test-inputs-match-the-final-files)). For this part:

- **[C1. Thread 1's qualification columns come from thread 3's superseded draft](CONSISTENCY.md#c1-thread-1s-qualification-columns-come-from-thread-3s-superseded-draft):** resolved in thread 1 (`ecbe7c8`): P3's columns now come from thread 3 at `0270678`, $870K-$4.29M and 9.0-25.5 months, and its value of a 40% faster qualification is $2.98M.
- **[C2. Thread 2's test animations follow thread 3's draft order](CONSISTENCY.md#c2-thread-2s-test-animations-follow-thread-3s-draft-order):** resolved in thread 2: the burst test, P3-T11, is animated in place (`962afc3`), and the sequence now ends at the coking rig, P3-T08 (`50df319`, re-cut and re-spliced at `83c8b68`).
- **[C5. The twin's property checks differ from thread 3's tests (P1, P3, P5, P6)](CONSISTENCY.md#c5-the-twins-property-checks-differ-from-thread-3s-tests-p1-p3-p5-p6):** resolved in thread 5 (`394e5fa`): hot yield at 870 and 650 C, fatigue at 650 C. P3 got slower for every arm.
- **[C6. The twin makes 5 powder lots for P3, where thread 3 asks for 10](CONSISTENCY.md#c6-the-twin-makes-5-powder-lots-for-p3-where-thread-3-asks-for-10):** resolved in thread 5 (`1ae4030`): the twin makes 10 powder lots.
- **[C7. Small differences with no downstream effect](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect):** resolved in thread 4 (`03bc386`): its P3 letter and its Parker and GE Aerospace rows say 18 or 19 nozzles per LEAP engine, as threads 1, 2 and 3 do.
- **[C9. P3's letter targets qualify on lighter routes than Part 33](CONSISTENCY.md#c9-p3s-letter-targets-qualify-on-lighter-routes-than-part-33):** resolved in thread 3 (`155a475`): P3 is scoped as P1, with the engine-level tests left to the engine program. Its mid cost falls from $13.6M to $2.58M and it moves from fifth to fourth.
- **[C10. Thread 3's P3 fix landed after threads 1, 2 and 5 read it](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it):** resolved in thread 1 (`ecbe7c8`), thread 2 (`83c8b68`) and thread 5 (`27ca4d1`): none includes the engine row now. On the twin pKGFN reaches G5 on day 1,251 instead of 1,365; about 39 of its 97 days at G4 are the machine's, not the row's.
