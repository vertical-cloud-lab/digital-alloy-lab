# `P4-pylonbracket`: Arconic A350 XWB pylon bracket

*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 6.** The pylon bracket ranks last. It has the smallest market of the six: about 530 printed titanium brackets a year on the A350 and 787, worth $1.31M. Printing it also costs about twice what machining does ($2,480 against $1,250, both estimates), so its case rests on weight and titanium lead times (thread 1). Qualification is moderate: $482K and 319 days at the mid case, with 35% of the cost in rows BYU runs (thread 3). On the twin the three vertical-lab arms reach G5 between day 541 and day 614, against day 634 for the conventional lab, so the network gains one to three months here. The rerun did not touch P4 (thread 5). The best regional letter targets are Hill's depot and Utah aerostructures shops. They would sign for military or general titanium brackets, not for the A350 part, which only Airbus and its suppliers buy (thread 4; see [C8](CONSISTENCY.md#c8-p4s-top-letter-targets-sign-for-military-or-general-brackets-not-the-a350-part)).
<!-- END generated: takeaway -->

| | |
|---|---|
| Material | Ti-6Al-4V |
| Market rows count | printed titanium brackets and fittings installed a year on the A350 and 787 (documented part types only) |
| Units a year, low / mid / high | 291 / **530** / 1,356 |
| Printed price vs conventional, mid | $2,480 vs $1,250 |
| Annual value (units x printed price), mid | $1.31M (low $233K, high $5.68M) |
| Qualification, mid (thread 3) | $482K and 319 days (10 months) |
| Twin, days to G4 part qualified (median seed) | pKGFN 520; conventional lab 582 |
| Twin, days to G5 approved (median seed) | pKGFN 563; conventional lab 634 |
| Letter-of-intent targets | 10 ranked, 5 in Utah or the Intermountain West (5 in Utah); first: Ogden Air Logistics Complex (USAF) |
| Rank in this synthesis | **6 of 6** (score 13.6); the same rank in 35 of 36 one-at-a-time moves, between 5 and 6 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** printed titanium brackets and fittings installed a year on the A350 and 787 (documented part types only).

| Customer type | Role | What the row counts | Units a year, low / **mid** / high | Added to the total |
|---|---|---|---|---|
| airframers | end buyer | A350 pylon brackets a year | 57 / **120** / 576 | yes |
| airframers | end buyer | other printed Ti brackets and fittings a year | 234 / **410** / 780 | yes |
| AM service bureaus | maker for others (subset; not added) | printed Ti airframe parts made for airframers a year (share of the rows above) | 260 / **480** / 1,100 | no |
| **all (total)** | | | 291 / **530** / 1,356 | |

- **Price per part, printed:** $800 / **$2,480** / $4,190; **conventional:** $520 / **$1,250** / $3,000. Lead time: 2-8 weeks printed, against 8-39 weeks conventional.
- **Annual value (units x printed price):** $233K / **$1.31M** / $5.68M a year; at the mid estimates printing costs $652K a year more than the conventional route.
- **Incumbent supplier and process:** Exact part: LPBF (and electron-beam DED) at Howmet's Austin, TX site, developed with Fraunhofer ILT. Family: Norsk Titanium wire-DED parts on the 787 (installed by Spirit AeroSystems); Airbus in-house wire-DED parts for the A350 cargo door surround (2026). Conventional route: machined from plate or forgings.
- **Qualification difficulty (thread 1's 1-5 scale):** 4.
- **Yearly benefit of a qualified new alloy or process, mid:** $828K, so one month sooner is worth $69.0K (thread 1's value of time, which thread 5 also uses).
- **Status:** estimate.

Source: thread 1, [`market/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/README.md) ([PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591), `1fa0c42`).

## 2. Where it sits (thread 2)

![P4-pylonbracket in place: the bracket on a pylon rib, holding a harness clamp](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P4-pylonbracket-in-place.jpg)

*The bracket on a pylon rib, holding a harness clamp: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills)).*

- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at 6:11](https://www.youtube.com/watch?v=6qb_C5pOjGg&t=371s) (unlisted, a preliminary draft render). The part's own cut, `P4-pylonbracket.mp4` with captions, is on thread 2's draft release on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published).
- **Exploded view:** [`P4-pylonbracket-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P4-pylonbracket-exploded.jpg).
- **Visibility:** in the assembly shot the part is never less than 35% visible (mean 96%, last frame 96%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `65be096`, from thread 3's `a92010e`) | Matrix (thread 3, `0270678`) |
|---|---|---|
| 1 | P4-T03 ct | P4-T03 CT and first article inspection |
| 2 | P4-T04 static | P4-T04 Static test |
| 3 | P4-T05 fatigue | P4-T05 Part fatigue test to 2-3 design lives |
| 4 | P4-T06 fit | P4-T06 Installation and fit check on the pylon |

The order and the tests match.

Source: thread 2, [`assemblies/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/test_order.csv) ([PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598), `65be096`).

## 3. How it gets qualified (thread 3)

**Planned route.** CS-25 / 14 CFR Part 25 with EASA CM-S-008 Issue 04 (2025): A- or B-basis design values (25.613), a test program for the new fabrication method (25.605(b)), casting-style special factors (25.621: three static test articles), and damage tolerance (25.571) only if the bracket is a principal structural element.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 17 rows) | $120K | **$482K** | $843K |
| Calendar days (critical path) | 157 | **319** | 481 |
| Months | 5 | **10** | 16 |

Gates, mid case (thread 3's `gates.csv`):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **18** (10-25) | $4,650 |
| G2 | process locked (machine, parameters and heat treatment) | **140** (75-205) | $108K |
| G3 | design values in hand | **185** (100-270) | $230K |
| G4 | part qualified (qualification-unit tests passed) | **244** (127-361) | $342K |
| G5 | approved for flight or service | **319** (157-481) | $482K |

Part-level tests on the qualification article, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | P4-T03 | CT and first article inspection | outside | $3,300-$30K | 7-21 |
| 2 | P4-T04 | Static test: limit load (no detrimental deformation) and ultimate load (1.5x limit, held 3 s) | BYU + outside | $2,400-$45K | 10-30 |
| 3 | P4-T05 | Part fatigue test to 2-3 design lives | BYU + outside | $4,000-$80K | 30-90 |
| 4 | P4-T06 | Installation and fit check on the pylon | outside | $2,000-$10K | 5-20 |

**What BYU can run.** 0 of 17 rows at BYU alone, 8 with an outside lab (BYU for development and screening, an accredited lab for the record), 9 outside only. The rows BYU runs, alone or with an outside lab, are 35% of the mid cost.

- BYU + outside: P4-M01 Powder lot acceptance; P4-M02 Room-temperature tensile; P4-M03 Compression; P4-M04 High-cycle fatigue S-N; P4-M06 Chemistry; P4-P04 Witness coupons on each qualification build; P4-T04 Static test: limit load; P4-T05 Part fatigue test to 2-3 design lives.

Source: thread 3, [`qualification/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/figures/gantt_P4-pylonbracket.png) ([PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590), `0270678`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 24 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **272** (256-297; 24/24) | **330** (304-378; 24/24) | **348** (319-397; 24/24) | **447** (413-513; 24/24) | **484** (447-552; 24/24) | **520** (482-600; 24/24) | **563** (519-652; 24/24) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **271** (246-294; 24/24) | **327** (292-366; 24/24) | **351** (316-385; 24/24) | **422** (384-504; 24/24) | **456** (413-559; 24/24) | **497** (445-608; 24/24) | **541** (485-653; 24/24) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **290** (255-314; 24/24) | **364** (342-385; 24/24) | **389** (357-406; 24/24) | **481** (432-541; 24/24) | **516** (461-592; 24/24) | **560** (492-632; 24/24) | **614** (526-673; 24/24) |
| conventional lab | **164** (157-175; 24/24) | **227** (218-280; 22/24) | **299** (291-349; 22/24) | **431** (424-470; 22/24) | **491** (472-545; 22/24) | **532** (503-591; 22/24) | **582** (537-642; 22/24) | **634** (572-715; 22/24) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $69.0K a month: pKGFN 2.1 months, $142K; BOFN 2.8 months, $195K; standard GP 0.8 months, $51.7K. The fastest arm to G4 here is BOFN (vertical lab).

**Caveat for this part.** FT-1 prints the bracket at 0.292x as a stand-in for Ti-6Al-4V. P2 and P4 share one Ti-6Al-4V truth and the same seeds, so their discovery milestones D1 and D2 are identical. The rerun did not touch P4, and its campaigns repeat the earlier run bit for bit. Arconic calls the part non-load-bearing; no tests of the real bracket are on record.

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_P4-pylonbracket.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_floor_P4-pylonbracket.png), with each station marked by the nodes it serves.

Source: thread 5, [`vertical-lab/out/parts6/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/summary.json) ([byu-vcl PR 580](https://github.com/vertical-cloud-lab/byu-vcl/pull/580), `394e5fa`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 4) | Ogden Air Logistics Complex (USAF) | Hill AFB, Utah | utah | 16 (4 x 4) | RAPID lab flight chief; 574th AMXS F-22 depot engineering lead | Bracket requirements, legacy part data where releasable, depot fit checks |
| 2 (overall 10) | Wichita State University, National Institute for Aviation Research (NIAR) | Wichita, Kansas | national | 16 (4 x 4) | NIAR additive manufacturing or NCAMP program lead | Specs, equivalency test plans, coupon testing |
| 3 (overall 15) | Barnes Aerospace | Ogden, Utah | utah | 12 (4 x 3) | New product introduction engineering manager, Ogden | Bracket requirements from its assemblies, fit and assembly trials |

10 targets for this part, 5 of them in Utah or the rest of the Intermountain West (5 in Utah); 2 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Barnes Aerospace (12); Norsk Titanium (12); Airbus (10).

Source: thread 4, [`market/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_targets.csv), with each part's letter in [`loi_letters.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_letters.md) ([PR 626](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/626), `4657166`). Roles only; thread 4's CSV names people only where they spoke in public on the part.

## 6. Where the threads disagree for this part

For all six parts, the volumes in thread 4's letters match thread 1's ([C7](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect)). Thread 5's rerun read threads 1 and 3 one commit before their latest fixes ([C3](CONSISTENCY.md#c3-thread-5s-market-and-test-inputs-match-the-final-files)), which matters for P3's engine row ([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)) and P2's value of time ([C11](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price)). For this part:

- **[C1. Thread 1's qualification columns come from thread 3's superseded draft](CONSISTENCY.md#c1-thread-1s-qualification-columns-come-from-thread-3s-superseded-draft):** resolved in thread 1 (`1fa0c42`); small for P4.
- **[C2. Thread 2's test animations follow thread 3's draft order](CONSISTENCY.md#c2-thread-2s-test-animations-follow-thread-3s-draft-order):** same order before and after; the narration's "no yield" is thread 3's "no detrimental deformation" at limit load.
- **[C8. P4's top letter targets sign for military or general brackets, not the A350 part](CONSISTENCY.md#c8-p4s-top-letter-targets-sign-for-military-or-general-brackets-not-the-a350-part):** still open, and no number moves: the top regional targets would sign for military or general titanium brackets, not for Part 25 certification of the A350 part.
