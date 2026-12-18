# `P5-kickbracket`: F-22 cockpit kick-panel bracket

*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 3, with the fuel nozzle tip close behind.** The kick-panel bracket is a sustainment spare with its buyer next door. Hill AFB installed the anchor part in 2018, its F-22 depot is thread 4's first P5 target, and 7 of the part's 11 targets are in Utah. The exact part sells only 10-60 a year, so thread 1 counts the family of printed military aircraft spares instead: about 5,000 a year, worth $7.5M at printed prices. That estimate has the widest range of the six, $0.39M to $100M. Qualification is cheap ($290K at the mid case) but slow, because the in-service evaluation stretches approval to 1,595 days, or 52 months (thread 3). On the twin, checked now against an aluminum bracket as thread 3 tests it, the part is qualified (G4) between day 429 and day 455 in the vertical lab and on day 539 in the conventional lab, 43-90 and 23 days sooner than before (thread 5). Its score is 11% above the fuel nozzle tip's, so P5 keeps third place in 23 of the 36 single moves. Valued by thread 1's yearly benefit of a qualified process, instead of the annual spend, P5 ranks first of the six.
<!-- END generated: takeaway -->

| | |
|---|---|
| Material | titanium (Ti-6Al-4V assumed), replacing aluminum |
| Market rows count | printed metal spare parts a year for US military aircraft (est.) |
| Units a year, low / mid / high | 1,300 / **5,000** / 20,000 |
| Printed price vs conventional, mid | $1,500 vs $3,000 |
| Annual value (units x printed price), mid | $7.50M (low $390K, high $100M) |
| Qualification, mid (thread 3) | $290K and 1,595 days (52 months) |
| Twin, days to G4 part qualified (median seed) | pKGFN 430; conventional lab 539 |
| Twin, days to G5 approved (median seed) | pKGFN 1,159; conventional lab 1,326 |
| Letter-of-intent targets | 11 ranked, 7 in Utah or the Intermountain West (7 in Utah); first: Ogden Air Logistics Complex (USAF) |
| Rank in this synthesis | **3 of 6** (score 180.9); the same rank in 23 of 36 one-at-a-time moves, between 1 and 6 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** printed metal spare parts a year for US military aircraft (est.).

| Customer type | Role | What the row counts | Units a year, low / **mid** / high | Added to the total |
|---|---|---|---|---|
| depots and MRO shops | end buyer | F-22 kick-panel brackets a year | 10 / **24** / 60 | yes |
| depots and MRO shops | end buyer and maker | printed metal spares a year | 1,000 / **3,976** / 15,000 | yes |
| defense primes | end buyer and maker (fleet support) | printed spares supplied under OEM support contracts a year | 290 / **1,000** / 4,940 | yes |
| AM service bureaus | maker for others (subset; not added) | printed spares made for depots and DLA a year (share of the rows above) | 1,300 / **2,000** / 8,000 | no |
| **all (total)** | | | 1,300 / **5,000** / 20,000 | |

- **Price per part, printed:** $300 / **$1,500** / $5,000; **conventional:** $600 / **$3,000** / $10K. Lead time: 0.4-3 weeks printed, against 17-121 weeks conventional.
- **Annual value (units x printed price):** $390K / **$7.50M** / $100M a year; printing saves $7.50M a year against the conventional price at the mid estimates.
- **Incumbent supplier and process:** LPBF; Lockheed Martin (F-22 maker and product-support lead) did the stress testing; the printer and vendor were not named. Family: depot labs (Ogden ALC's RAPID lab, more than 20 AM machines; Tinker; Navy fleet readiness centers), OEMs (GE printed the F110 sump cover) and bureaus through DLA's competitive buys.
- **Qualification difficulty (thread 1's 1-5 scale):** 2.
- **Yearly benefit of a qualified new alloy or process, mid:** $6.56M, so one month sooner is worth $547K (thread 1's value of time, which thread 5 also uses).
- **Status:** estimate.

Source: thread 1, [`market/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/README.md) ([PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591), `1fa0c42`).

## 2. Where it sits (thread 2)

![P5-kickbracket in place: the bracket on the floor against the left kick panel](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P5-kickbracket-in-place.jpg)

*The bracket on the floor against the left kick panel: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills)).*

- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at 7:22](https://www.youtube.com/watch?v=6qb_C5pOjGg&t=442s) (unlisted, a preliminary draft render). The part's own cut, `P5-kickbracket.mp4` with captions, is on thread 2's draft release on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published).
- **Exploded view:** [`P5-kickbracket-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P5-kickbracket-exploded.jpg).
- **Visibility:** in the assembly shot the part is never less than 89% visible (mean 98%, last frame 90%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `65be096`, from thread 3's `a92010e`) | Matrix (thread 3, `0270678`) |
|---|---|---|
| 1 | P5-T01 ct | P5-T01 First article inspection, CT and fit check against the kick panel |
| 2 | P5-T02 static | P5-T02 Static |
| 3 | P5-T03 fatigue | P5-T03 Durability test of the bracket |
| 4 | P5-T05 fit | P5-T05 Trial installation on one aircraft and in-service monitoring until it... |

The order and the tests match.

Source: thread 2, [`assemblies/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/test_order.csv) ([PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598), `65be096`).

## 3. How it gets qualified (thread 3)

**Planned route.** USAF substitution of a new material and process on a certified weapon system (AWB-1015, EZ-SB-13-001A and EZ-SB-19-01, 2019): S-basis tensile and a reduced fatigue equivalence against the aluminum part's design values, crack growth for the durability analysis, three static tests, then a trial installation that flies until the aircraft's next depot visit (1 to 6 years, an estimate).

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 15 rows) | $83.1K | **$290K** | $497K |
| Calendar days (critical path) | 510 | **1,595** | 2,680 |
| Months | 17 | **52** | 88 |

Gates, mid case (thread 3's `gates.csv`):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **18** (10-25) | $4,650 |
| G2 | process locked (machine, parameters and heat treatment) | **122** (55-190) | $97.2K |
| G3 | design values in hand | **182** (85-280) | $154K |
| G4 | part qualified (qualification-unit tests passed) | **182** (85-280) | $208K |
| G5 | approved for flight or service | **1,595** (510-2,680) | $290K |

Part-level tests on the qualification article, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | P5-T01 | First article inspection, CT and fit check against the kick panel | BYU + outside | $1,900-$16K | 7-21 |
| 2 | P5-T02 | Static ("stress") test of the bracket to limit and ultimate load | BYU + outside | $2,400-$45K | 10-30 |
| 3 | P5-T03 | Durability test of the bracket (only if the part category calls for it) | BYU + outside | $2,000-$40K | 20-60 |
| 4 | P5-T05 | Trial installation on one aircraft and in-service monitoring until it returns to depot | outside | $5,000-$30K | 365-2190 |

**What BYU can run.** 0 of 15 rows at BYU alone, 7 with an outside lab (BYU for development and screening, an accredited lab for the record), 8 outside only. The rows BYU runs, alone or with an outside lab, are 35% of the mid cost.

- BYU + outside: P5-M01 Powder lot certification review and check test; P5-M02 Room-temperature tensile; P5-M03 Fatigue equivalence to the baseline; P5-M04 Chemistry; P5-T01 First article inspection; P5-T02 Static; P5-T03 Durability test of the bracket.

Source: thread 3, [`qualification/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/figures/gantt_P5-kickbracket.png) ([PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590), `0270678`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 24 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **238** (143-260; 24/24) | **288** (265-313; 24/24) | **315** (289-340; 24/24) | **383** (357-425; 24/24) | **430** (391-494; 24/24) | **430** (391-494; 24/24) | **1,159** (989-1,607; 19/24) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **229** (155-252; 24/24) | **292** (260-317; 24/24) | **318** (278-341; 24/24) | **389** (340-415; 24/24) | **429** (379-469; 24/24) | **429** (379-469; 24/24) | **1,154** (927-1,569; 20/24) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **246** (176-270; 24/24) | **311** (276-339; 24/24) | **336** (295-364; 24/24) | **405** (349-433; 24/24) | **455** (381-496; 24/24) | **455** (381-496; 24/24) | **1,185** (966-1,646; 20/24) |
| conventional lab | **164** (157-175; 24/24) | **227** (217-234; 22/24) | **302** (294-319; 22/24) | **460** (449-472; 22/24) | **499** (482-510; 22/24) | **539** (522-563; 22/24) | **539** (522-563; 22/24) | **1,326** (1,058-not reached; 17/24) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $547K a month: pKGFN 3.6 months, $1.95M; BOFN 3.6 months, $1.97M; standard GP 2.8 months, $1.51M. The fastest arm to G4 here is BOFN (vertical lab).

**Caveat for this part.** Read P5 at G4: thread 3's G5 is the in-service evaluation, so 4 to 7 of 24 seeds per arm miss G5 within five years. Since thread 5's rerun the twin checks the bracket against a 7075-T6 aluminum bracket, a labeled stand-in because the original's alloy is not public, as thread 3's equivalence tests do. Every arm qualifies it sooner: 43-90 days sooner in the vertical lab and 23 in the conventional lab.

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_P5-kickbracket.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_floor_P5-kickbracket.png), with each station marked by the nodes it serves.

Source: thread 5, [`vertical-lab/out/parts6/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/summary.json) ([byu-vcl PR 580](https://github.com/vertical-cloud-lab/byu-vcl/pull/580), `394e5fa`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 2) | Ogden Air Logistics Complex (USAF) | Hill AFB, Utah | utah | 20 (4 x 5) | Director, 574th AMXS (end user), through the Ogden ALC engineering directorate | Statement of need, removed aluminum brackets and failure history, fit checks during depot visits; end-user point of contact on an AFWERX Phase II memorandum. |
| 2 (overall 5) | Ogden Air Logistics Complex (USAF) | Hill AFB, Utah | utah | 16 (4 x 4) | RAPID Labs flight chief or supervisor | Scans and fit checks, comparison prints on its metal LPBF machine, a possible technical point of contact (TPOC) for an AFWERX award (not confirmed). |
| 3 (overall 11) | Air Force Life Cycle Management Center, F-22 Division | Hill AFB, Utah (program director); Wright-Patterson AFB, Ohio (Portfolio Acquisition Executive) | utah | 15 (3 x 5) | F-22 Product Support Manager | Primary-customer signature on an AFWERX Phase II Government Engagement Memorandum, requirements and technical data, Phase III path. |

11 targets for this part, 7 of them in Utah or the rest of the Intermountain West (7 in Utah); 5 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): KIHOMAC (12); Kitco Defense (Wencor, a HEICO company) (12); Lockheed Martin Aeronautics, F-22 Sustainment (10).

Source: thread 4, [`market/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_targets.csv), with each part's letter in [`loi_letters.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_letters.md) ([PR 626](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/626), `4657166`). Roles only; thread 4's CSV names people only where they spoke in public on the part.

## 6. Where the threads disagree for this part

For all six parts, the volumes in thread 4's letters match thread 1's ([C7](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect)). Thread 5's rerun read threads 1 and 3 one commit before their latest fixes ([C3](CONSISTENCY.md#c3-thread-5s-market-and-test-inputs-match-the-final-files)), which matters for P3's engine row ([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)) and P2's value of time ([C11](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price)). For this part:

- **[C1. Thread 1's qualification columns come from thread 3's superseded draft](CONSISTENCY.md#c1-thread-1s-qualification-columns-come-from-thread-3s-superseded-draft):** resolved in thread 1 (`1fa0c42`): $83.1K-$497K and 17-88 months.
- **[C5. The twin's property checks differ from thread 3's tests (P1, P3, P5, P6)](CONSISTENCY.md#c5-the-twins-property-checks-differ-from-thread-3s-tests-p1-p3-p5-p6):** resolved in thread 5 (`394e5fa`): the twin checks P5 against a 7075-T6 stand-in for the aluminum part it replaces.
