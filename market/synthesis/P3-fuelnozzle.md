# `P3-fuelnozzle`: GE LEAP fuel nozzle tip

*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 4, up from 5.** The fuel nozzle tip is the largest market and the hardest door to open. GE prints every LEAP tip at Auburn, about 42,000 a year, worth $84.0M at an estimated $2,000 each, and no outsider can sell this part (thread 1). Thread 3 now scopes it as it scopes the injector, with the engine-level tests left to the engine program. That takes its qualification from $13.6M to $2.58M and from 768 to 525 days at the mid case. The two rig campaigns are now about half the cost, and the rows BYU runs with an outside lab are 8% (thread 3). On the twin, thread 3's hot checks made P3 the slowest part. pKGFN and the standard GP qualify it in 17 of 24 seeds and reach G5 on day 1,365 and day 1,327, BOFN's median seed misses, and the conventional lab qualifies it in none (thread 5). The twin still runs the dropped engine row; without it, pKGFN's and the standard GP's median seeds would reach G5 about 140-180 days sooner ([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)). The regional letter targets, led by Beehive Industries in Centennial, Colorado, build nozzles for other engines on lighter routes than Part 33 (thread 4; see [C9](CONSISTENCY.md#c9-p3s-letter-targets-qualify-on-lighter-routes-than-part-33)).
<!-- END generated: takeaway -->

| | |
|---|---|
| Material | CoCr (Co-28Cr-6Mo) |
| Market rows count | LEAP fuel nozzle tips made a year (new engines plus spares and work in progress); all printed |
| Units a year, low / mid / high | 27,300 / **42,000** / 57,800 |
| Printed price vs conventional, mid | $2,000 vs $2,900 |
| Annual value (units x printed price), mid | $84.0M (low $19.1M, high $173M) |
| Qualification, mid (thread 3) | $2.58M and 525 days (17 months) |
| Twin, days to G4 part qualified (median seed) | pKGFN 1,265; conventional lab not reached by day 1,826 |
| Twin, days to G5 approved (median seed) | pKGFN 1,365; conventional lab not reached by day 1,826 |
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

Source: thread 1, [`market/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/README.md) ([PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591), `1fa0c42`).

## 2. Where it sits (thread 2)

![P3-fuelnozzle in place: the tip in its swirler cup](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P3-fuelnozzle-in-place.jpg)

*The tip in its swirler cup: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills)).*

- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at 4:44](https://www.youtube.com/watch?v=6qb_C5pOjGg&t=284s) (unlisted, a preliminary draft render). The part's own cut, `P3-fuelnozzle.mp4` with captions, is on thread 2's draft release on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published).
- **Exploded view:** [`P3-fuelnozzle-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P3-fuelnozzle-exploded.jpg).
- **Visibility:** in the assembly shot the part is never less than 37% visible (mean 90%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `65be096`, from thread 3's `a92010e`) | Matrix (thread 3, `0270678`) |
|---|---|---|
| 1 | P3-T03 ct | P3-T03 CT and first article inspection |
| 2 | P3-T04 proof | P3-T04 Proof pressure |
| 3 | P3-T05 flow | P3-T05 Flow number and spray pattern |
| 4 | P3-T11 burst | P3-T11 Burst test of three tips |
| 5 | P3-T06 vibe | P3-T06 Component vibration endurance on a shaker |
| 6 | P3-T07 rig | P3-T07 Combustor rig |
| 7 | P3-T08 coking | P3-T08 Fuel coking and thermal cycling durability rig |
| 8 | P3-T09 engine | - |

**The two differ**: the animation still ends with a test that thread 3 has since dropped; see [C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it).

Source: thread 2, [`assemblies/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/test_order.csv) ([PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598), `65be096`).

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
| pKGFN (vertical lab) | **208** (87-229; 24/24) | **335** (302-368; 24/24) | **623** (436-913; 24/24) | **668** (490-941; 24/24) | **850** (672-1,065; 24/24) | **881** (700-1,101; 24/24) | **1,265** (964-not reached; 17/24) | **1,365** (1,048-not reached; 17/24) |
| BOFN (vertical lab) | **197** (91-235; 24/24) | **380** (327-445; 24/24) | **711** (464-1,058; 24/24) | **756** (506-1,108; 24/24) | **918** (675-1,237; 23/24) | **953** (709-1,264; 21/24) | **not reached** (1,000-not reached; 11/24) | **not reached** (1,089-not reached; 11/24) |
| standard GP (vertical lab) | **202** (106-229; 24/24) | **457** (380-546; 24/24) | **760** (641-1,129; 24/24) | **792** (669-1,161; 24/24) | **993** (808-1,321; 24/24) | **1,030** (832-1,353; 22/24) | **1,259** (1,074-not reached; 17/24) | **1,327** (1,172-not reached; 17/24) |
| conventional lab | **204** (192-213; 24/24) | **not reached** (1,378-not reached; 10/24) | **not reached** (not reached-not reached; 4/24) | **not reached** (not reached-not reached; 2/24) | **not reached** (not reached-not reached; 1/24) | **not reached** (not reached-not reached; 0/24) | **not reached** (not reached-not reached; 0/24) | **not reached** (not reached-not reached; 0/24) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $428K a month: pKGFN 18.4 months, at least $7.90M; BOFN none (its median seed does not qualify the part); standard GP 18.6 months, at least $7.98M. The fastest arm to G4 here is standard GP (vertical lab).

**Caveat for this part.** FT-1 prints the Delavan exit end as the geometry proxy; the alloy (CoCr) is not confirmed for the LEAP tip. Since thread 5's rerun the twin checks yield at 870 and 650 C and fatigue at 650 C, as thread 3 does, and makes 10 powder lots. Its stand-in factors for the hot properties (0.36 and 0.90 of room temperature) shrink the feasible region from 6.5% to 1.7% of designs, which is why P3 got slower. The twin still runs thread 3's engine-test row (P3-T09), which thread 3 dropped after the twin read it. Without it, every qualification program would reach G4 and G5 about 120-320 days sooner (C10).

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_P3-fuelnozzle.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_floor_P3-fuelnozzle.png), with each station marked by the nodes it serves.

Source: thread 5, [`vertical-lab/out/parts6/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/summary.json) ([byu-vcl PR 580](https://github.com/vertical-cloud-lab/byu-vcl/pull/580), `394e5fa`). Every number is simulated.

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

For all six parts, the volumes in thread 4's letters match thread 1's ([C7](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect)). Thread 5's rerun read threads 1 and 3 one commit before their latest fixes ([C3](CONSISTENCY.md#c3-thread-5s-market-and-test-inputs-match-the-final-files)), which matters for P3's engine row ([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)) and P2's value of time ([C11](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price)). For this part:

- **[C1. Thread 1's qualification columns come from thread 3's superseded draft](CONSISTENCY.md#c1-thread-1s-qualification-columns-come-from-thread-3s-superseded-draft):** resolved for the other parts, but thread 1 read thread 3 at `a92010e`, as this check asked, while thread 3 was fixing P3: its P3 columns still say $2.87M-$24.3M and 13.0-37.5 months (C10).
- **[C2. Thread 2's test animations follow thread 3's draft order](CONSISTENCY.md#c2-thread-2s-test-animations-follow-thread-3s-draft-order):** resolved in thread 2 (`962afc3`): P3-T11, the burst test, is animated in place. The animation still ends with the engine test, which thread 3 has since dropped (C10).
- **[C5. The twin's property checks differ from thread 3's tests (P1, P3, P5, P6)](CONSISTENCY.md#c5-the-twins-property-checks-differ-from-thread-3s-tests-p1-p3-p5-p6):** resolved in thread 5 (`394e5fa`): hot yield at 870 and 650 C, fatigue at 650 C. P3 got slower for every arm.
- **[C6. The twin makes 5 powder lots for P3, where thread 3 asks for 10](CONSISTENCY.md#c6-the-twin-makes-5-powder-lots-for-p3-where-thread-3-asks-for-10):** resolved in thread 5 (`1ae4030`): the twin makes 10 powder lots.
- **[C7. Small differences with no downstream effect](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect):** thread 3 now says 18 or 19 nozzles per LEAP engine; thread 4's P3 letter still says 19.
- **[C9. P3's letter targets qualify on lighter routes than Part 33](CONSISTENCY.md#c9-p3s-letter-targets-qualify-on-lighter-routes-than-part-33):** resolved in thread 3 (`155a475`): P3 is scoped as P1, with the engine-level tests left to the engine program. Its mid cost falls from $13.6M to $2.58M and it moves from fifth to fourth.
- **[C10. Thread 3's P3 fix landed after threads 1, 2 and 5 read it](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it):** thread 1's qualification columns, thread 2's animation and thread 5's campaigns all still include the engine row.
