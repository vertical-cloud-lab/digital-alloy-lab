# `P2-tank`: SDL / Velo3D half-ESPA propellant tank

*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 5, down from 4.** The tank has the best-documented qualification of the six and one of the smallest markets. SDL published its own 2024 campaign, and thread 3 follows it: $725K and 360 days at the mid case. About 85 ESPA-class and smaller tanks are bought a year, $5.1M a year at SDL's 2025 price of $60K, which thread 1 now uses. The higher price lifts P2's score by half, but the fuel nozzle tip passes it once its engine tests leave its qualification cost. All four arms qualify the tank on the twin, and the rerun did not touch it. BOFN is fastest, reaching G5 on day 577, and the conventional lab follows on day 792. At thread 1's $148K a month, that 7-month gap is worth about $1.0M (thread 5, which still uses thread 1's earlier $163K; see [C11](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price)). The anchor's own designer, the Space Dynamics Laboratory in North Logan, is first of thread 4's 76 targets (score 20, tied with two others).
<!-- END generated: takeaway -->

| | |
|---|---|
| Material | Ti-6Al-4V |
| Market rows count | liquid-propellant tanks a year for ESPA-class and smaller spacecraft (CubeSats to about 180 kg), any route |
| Units a year, low / mid / high | 46 / **85** / 136 |
| Printed price vs conventional, mid | $60K vs $200K |
| Annual value (units x printed price), mid | $5.10M (low $1.38M, high $10.9M) |
| Qualification, mid (thread 3) | $725K and 360 days (12 months) |
| Twin, days to G4 part qualified (median seed) | pKGFN 608; conventional lab 716 |
| Twin, days to G5 approved (median seed) | pKGFN 667; conventional lab 792 |
| Letter-of-intent targets | 14 ranked, 9 in Utah or the Intermountain West (1 in Utah); first: Space Dynamics Laboratory (Utah State University) |
| Rank in this synthesis | **5 of 6** (score 63.3); the same rank in 32 of 36 one-at-a-time moves, between 4 and 5 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** liquid-propellant tanks a year for ESPA-class and smaller spacecraft (CubeSats to about 180 kg), any route.

| Customer type | Role | What the row counts | Units a year, low / **mid** / high | Added to the total |
|---|---|---|---|---|
| satellite makers | end buyer | half-ESPA-class printed tanks a year (exact design and close variants) | 2 / **5** / 20 | yes |
| satellite makers | end buyer | small liquid-propellant tanks a year | 21 / **38** / 48 | yes |
| defense primes | end buyer and maker | ESPA-class and smaller tanks a year for defense and government spacecraft | 12 / **21** / 34 | yes |
| startups | end buyer | small tanks a year | 11 / **21** / 34 | yes |
| AM service bureaus | maker for others (subset; not added) | printed tanks made for others a year (share of the rows above) | 2 / **9** / 27 | no |
| **all (total)** | | | 46 / **85** / 136 | |

- **Price per part, printed:** $30K / **$60K** / $80K; **conventional:** $100K / **$200K** / $500K. Lead time: 8-16 weeks printed, against 35-104 weeks conventional.
- **Annual value (units x printed price):** $1.38M / **$5.10M** / $10.9M a year; printing saves $11.9M a year against the conventional price at the mid estimates.
- **Incumbent supplier and process:** Exact part: LPBF on Velo3D Sapphire, parts from ATI, design and qualification by SDL (Logan, UT). Family incumbents: forged, machined and welded titanium tanks with welded-in PMDs from Northrop Grumman (ex-PSI), L3Harris (ARDE), MT Aerospace, ArianeGroup, Rafael, Nammo, IHI, Moog.
- **Qualification difficulty (thread 1's 1-5 scale):** 3.
- **Yearly benefit of a qualified new alloy or process, mid:** $1.78M, so one month sooner is worth $148K (thread 1's value of time, which thread 5 also uses).
- **Status:** estimate.

Source: thread 1, [`market/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/README.md) ([PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591), `1fa0c42`).

## 2. Where it sits (thread 2)

![P2-tank in place: the tank on the propulsion deck](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P2-tank-in-place.jpg)

*The tank on the propulsion deck: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills)).*

- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at 2:18](https://www.youtube.com/watch?v=6qb_C5pOjGg&t=138s) (unlisted, a preliminary draft render). The part's own cut, `P2-tank.mp4` with captions, is on thread 2's draft release on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published).
- **Exploded view:** [`P2-tank-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P2-tank-exploded.jpg).
- **Visibility:** in the assembly shot the part is never less than 42% visible (mean 99%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `65be096`, from thread 3's `a92010e`) | Matrix (thread 3, `0270678`) |
|---|---|---|
| 1 | P2-T03 ct | P2-T03 CT before testing |
| 2 | P2-T04 proof | P2-T04 Proof test at 1.5x MEOP |
| 3 | P2-T08 hold | P2-T08 Burst pressure hold at 2x MEOP |
| 4 | P2-T07 cycle | P2-T07 Pressure cycling 50-400 psi, 80 cycles |
| 5 | P2-T06 vibe | P2-T06 Random vibration at GEVS qualification level, 14.1 Grms, 3 axes, at... |
| 6 | P2-T11 thermal | P2-T11 Thermal cycling, 12 cycles from -20 C to 80 C, at MEOP with nitrogen... |
| 7 | P2-T05 leak | P2-T05 Leak tests at MEOP |
| 8 | P2-T09 ct_post | P2-T09 CT after testing |
| 9 | P2-T12 cycle_fail | P2-T12 Pressure cycling to failure on SN2 |
| 10 | P2-T13 burst | P2-T13 Burst to failure on SN6 |

The order and the tests match.

Source: thread 2, [`assemblies/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/test_order.csv) ([PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598), `65be096`).

## 3. How it gets qualified (thread 3)

**Planned route.** SDL's own 2024 route, which thread 3 follows: NASA-STD-6030 Class A1, fracture critical, AIAA S-080 and range safety (SSCMAN 91-710 Vol. 3); point-design coupons (68 specimens, not statistical allowables) and a tank campaign on SN1, SN2 and SN6. Added here: what SDL did not have to buy (machine qualification, a CT technique demonstration for the 0.008 in flaw, the range-safety package).

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 28 rows) | $258K | **$725K** | $1.19M |
| Calendar days (critical path) | 178 | **360** | 542 |
| Months | 6 | **12** | 18 |

Gates, mid case (thread 3's `gates.csv`):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **18** (10-25) | $4,650 |
| G2 | process locked (machine, parameters and heat treatment) | **175** (95-255) | $197K |
| G3 | design values in hand | **218** (115-325) | $320K |
| G4 | part qualified (qualification-unit tests passed) | **285** (148-422) | $585K |
| G5 | approved for flight or service | **360** (178-542) | $725K |

Part-level tests on the qualification article, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | P2-T03 | CT before testing: wall thickness, vanes, voids, inclusions, internal volume | outside | $10.5K-$42K | 10-30 |
| 2 | P2-T04 | Proof test at 1.5x MEOP (600 psi) | outside | $3,000-$12K | 3-10 |
| 3 | P2-T08 | Burst pressure hold at 2x MEOP (800 psi) on SN1, no deformation or leak | outside | $3,000-$12K | 3-10 |
| 4 | P2-T07 | Pressure cycling 50-400 psi, 80 cycles (4x mission safe life) on SN1 | outside | $8,000-$30K | 5-20 |
| 5 | P2-T06 | Random vibration at GEVS qualification level, 14.1 Grms, 3 axes, at MEOP with nitrogen, 70% water fill | outside | $12K-$26K | 15-45 |
| 6 | P2-T11 | Thermal cycling, 12 cycles from -20 C to 80 C, at MEOP with nitrogen, 13 thermocouples | outside | $4,000-$15K | 7-21 |
| 7 | P2-T05 | Leak tests at MEOP: helium sniffer, helium vacuum leak, nitrogen pressure decay | outside | $500-$2,500 | 3-10 |
| 8 | P2-T09 | CT after testing: no deformation or damage against the pre-test scan | outside | $3,000-$12K | 7-21 |
| 9 | P2-T12 | Pressure cycling to failure on SN2 (more than 1,000 cycles against the 80 required) | outside | $8,000-$30K | 10-30 |
| 10 | P2-T13 | Burst to failure on SN6 (1,875 psi = 4.7x MEOP; crack through the 0.125 in wall, leak before burst) and fractography | BYU + outside | $5,000-$18K | 7-25 |

**What BYU can run.** 2 of 28 rows at BYU alone, 7 with an outside lab (BYU for development and screening, an accredited lab for the record), 19 outside only. The rows BYU runs, alone or with an outside lab, are 13% of the mid cost.

- BYU alone: P2-M07 Density; P2-M10 Thin-wall specimens: printed wall thickness and soundness at the 0.125 in wall and the vanes.
- BYU + outside: P2-M01 Powder lot acceptance; P2-M02 Room-temperature tensile: 24 E8; P2-M03 Low-cycle fatigue; P2-M04 High-cycle fatigue; P2-M06 Chemistry: O; P2-P05 Structural; P2-T13 Burst to failure on SN6.

Source: thread 3, [`qualification/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/figures/gantt_P2-tank.png) ([PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590), `0270678`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 24 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **107** (70-199; 24/24) | **272** (256-297; 24/24) | **362** (312-537; 24/24) | **384** (333-555; 24/24) | **512** (439-664; 24/24) | **556** (466-692; 24/24) | **608** (517-738; 24/24) | **667** (557-783; 24/24) |
| BOFN (vertical lab) | **99** (59-138; 24/24) | **271** (246-294; 24/24) | **321** (297-343; 24/24) | **345** (318-368; 24/24) | **462** (429-486; 24/24) | **491** (456-525; 24/24) | **538** (496-588; 24/24) | **577** (541-647; 24/24) |
| standard GP (vertical lab) | **112** (72-163; 24/24) | **290** (255-314; 24/24) | **356** (320-387; 24/24) | **375** (339-411; 24/24) | **509** (442-557; 24/24) | **542** (469-586; 24/24) | **592** (512-639; 24/24) | **642** (560-703; 24/24) |
| conventional lab | **164** (157-175; 24/24) | **227** (218-280; 22/24) | **344** (295-669; 22/24) | **497** (452-769; 22/24) | **620** (553-869; 22/24) | **664** (582-896; 22/24) | **716** (623-960; 22/24) | **792** (656-1,030; 22/24) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at the twin's $163K a month (thread 1's value before its C4 fix; thread 1 now has $148K, which scales these by 0.91, [C11](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price)): pKGFN 3.5 months, $577K; BOFN 5.8 months, $947K; standard GP 4.0 months, $657K. The fastest arm to G4 here is BOFN (vertical lab).

**Caveat for this part.** FT-1 prints a wall-and-vane coupon as a stand-in for Ti-6Al-4V. P2, P4 and P5 share one Ti-6Al-4V truth and the same seeds, so P2's and P4's discovery milestones D1 and D2 are identical. The rerun did not touch P2, and its campaigns repeat the earlier run bit for bit. The twin still values a month sooner at thread 1's earlier $163K, where thread 1 now has $148K (C11).

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_P2-tank.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_floor_P2-tank.png), with each station marked by the nodes it serves.

Source: thread 5, [`vertical-lab/out/parts6/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/summary.json) ([byu-vcl PR 580](https://github.com/vertical-cloud-lab/byu-vcl/pull/580), `394e5fa`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 1) | Space Dynamics Laboratory (Utah State University) | North Logan, UT | utah | 20 (4 x 5) | Propulsion tank principal investigator or SDL mechanical engineering lead | Coupon geometry and requirements from its own design, and possibly proof, burst, cycling and vibration test support (not confirmed as an offer to outside work), matching effort |
| 2 (overall 24) | Agile Space Industries | Durango, CO | intermountain west | 12 (4 x 3) | Tank product lead or head of Agile Additive | Tank requirements (MEOP, wall thickness, propellant) for its printed or piston tanks, and system-level engine test support (pressure testing of tanks is not confirmed) |
| 3 (overall 25) | Astroscale U.S. | Denver, CO | intermountain west | 12 (4 x 3) | Refueler program manager or propulsion lead, Denver | Tank requirements (propellant, MEOP, fill cycles) and test support if it offers any |

14 targets for this part, 9 of them in Utah or the rest of the Intermountain West (1 in Utah); 5 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Agile Space Industries (12); Astroscale U.S. (12); Orbit Fab (12).

Source: thread 4, [`market/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_targets.csv), with each part's letter in [`loi_letters.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_letters.md) ([PR 626](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/626), `4657166`). Roles only; thread 4's CSV names people only where they spoke in public on the part.

## 6. Where the threads disagree for this part

For all six parts, the volumes in thread 4's letters match thread 1's ([C7](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect)). Thread 5's rerun read threads 1 and 3 one commit before their latest fixes ([C3](CONSISTENCY.md#c3-thread-5s-market-and-test-inputs-match-the-final-files)), which matters for P3's engine row ([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)) and P2's value of time ([C11](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price)). For this part:

- **[C1. Thread 1's qualification columns come from thread 3's superseded draft](CONSISTENCY.md#c1-thread-1s-qualification-columns-come-from-thread-3s-superseded-draft):** resolved in thread 1 (`1fa0c42`); small for P2.
- **[C2. Thread 2's test animations follow thread 3's draft order](CONSISTENCY.md#c2-thread-2s-test-animations-follow-thread-3s-draft-order):** resolved in thread 2 (`f6e24b1`): the animation follows SDL's campaign in thread 3's order, with thermal cycling on SN1, cycling to failure on SN2 and burst on SN6.
- **[C4. P2's printed price: $40K (thread 1) or under $60K (thread 3)](CONSISTENCY.md#c4-p2s-printed-price-40k-thread-1-or-under-60k-thread-3):** resolved in thread 1 (`1fa0c42`): the printed tank is $60K at the mid estimate, so the annual value is $5.1M; $40K stays as SDL's 2024 estimate at the low end.
- **[C7. Small differences with no downstream effect](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect):** the lead time is resolved in thread 1 (`1fa0c42`): 8-16 weeks printed.
- **[C11. The twin still values P2's time at thread 1's earlier price](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price):** the twin still uses thread 1's earlier $163K a month for P2; at $148K the value of its speed-up falls by 9%. Its days do not change.
