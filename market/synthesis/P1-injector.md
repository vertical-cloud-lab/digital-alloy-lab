# `P1-injector`: NASA 1.2K LOX/GH2 shear-coax injector PC020

*One of six part pages in the [synthesis of DAL issue 568](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 2.** The injector has the second-largest market of the six. About 900 main injectors are built a year, worth $47.2M at printed prices, but most of that is captive: launch companies print their own, so a new alloy reaches them as a qualified material and its data, not as part orders (thread 1). Qualifying a printed flight injector is a NASA-STD-6030 Class A1 program of $1.10M and 552 days at the mid case. The rows BYU runs, alone or with an outside lab, are 14% of that cost; most of the rest is hot fire, special NDE and the review (thread 3). On the twin it is still the vertical lab's clearest win. pKGFN reaches G5 on day 866 at the median seed, 677 days before the conventional lab (day 1,543, which only 14 of 24 seeds reach), and at thread 1's $591K a month those 22 months are worth about $13M. Thread 5's rerun checks hot yield at thread 3's 538 C, and the medians did not move (thread 5). Ursa Major in Berthoud, Colorado, leads the 15 letter targets. No Utah injector maker was found, and 6 of the 15 targets are regional (thread 4).
<!-- END generated: takeaway -->

| | |
|---|---|
| Material | Inconel 625 |
| Market rows count | main injectors built a year (one per engine), Western launch industry, any route; 40-70% printed today (est.) |
| Units a year, low / mid / high | 500 / **900** / 1,300 |
| Printed price vs conventional, mid | $52.5K vs $105K |
| Annual value (units x printed price), mid | $47.2M (low $10.0M, high $260M) |
| Qualification, mid (thread 3) | $1.10M and 552 days (18 months) |
| Twin, days to G4 part qualified (median seed) | pKGFN 797; conventional lab 1,502 |
| Twin, days to G5 approved (median seed) | pKGFN 866; conventional lab 1,543 |
| Letter-of-intent targets | 15 ranked, 6 in Utah or the Intermountain West (1 in Utah); first: Ursa Major |
| Rank in this synthesis | **2 of 6** (score 257.5); the same rank in 25 of 36 one-at-a-time moves, between 1 and 5 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** main injectors built a year (one per engine), Western launch industry, any route; 40-70% printed today (est.).

| Customer type | Role | What the row counts | Units a year, low / **mid** / high | Added to the total |
|---|---|---|---|---|
| government and university test programs | end buyer | subscale LOX/H2 or LOX/CH4 workhorse injectors a year | 1 / **5** / 20 | yes |
| launch and engine OEMs | end buyer (prints in-house) | main injectors a year, any route (mostly printed in-house) | 464 / **790** / 1,090 | yes |
| defense primes | end buyer and maker | main injectors a year for RL10 and RS-25 engines, any route (printed injectors and injector parts on newer builds) | 10 / **25** / 45 | yes |
| startups | end buyer | main injectors a year, any route (nearly all printed) | 25 / **80** / 145 | yes |
| AM service bureaus | maker for others (subset; not added) | injectors printed for others a year (share of the rows above) | 50 / **110** / 200 | no |
| **all (total)** | | | 500 / **900** / 1,300 | |

- **Price per part, printed:** $20K / **$52.5K** / $200K; **conventional:** $40K / **$105K** / $400K. Lead time: 3-12 weeks printed, against 26-78 weeks conventional.
- **Annual value (units x printed price):** $10.0M / **$47.2M** / $260M a year; printing saves $47.2M a year against the conventional price at the mid estimates.
- **Incumbent supplier and process:** Powder-bed fusion, mostly laser (LPBF; Edison's sources describe Rocket Lab's Rutherford parts as electron-beam melted). The exact part: printed for MSFC by Directed Manufacturing (Austin, TX), a service bureau. The family: printed in-house by the engine OEMs (SpaceX on about 26 Velo3D machines, Rocket Lab, Blue Origin, Relativity, L3Harris Aerojet); service bureaus for startups.
- **Qualification difficulty (thread 1's 1-5 scale):** 4.
- **Yearly benefit of a qualified new alloy or process, mid:** $7.09M, so one month sooner is worth $591K (thread 1's value of time, which thread 5 also uses).
- **Status:** estimate.

Source: thread 1, [`market/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/1fa0c42aabb7791353d774131aeba5d6abdef9a5/market/README.md) ([PR 591](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/591), `1fa0c42`).

## 2. Where it sits (thread 2)

![P1-injector in place: the injector at the head of the chamber](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P1-injector-in-place.jpg)

*The injector at the head of the chamber: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills)).*

- **Animation:** the assembly and the test sequence, in [the full cut on YouTube at 0:27](https://www.youtube.com/watch?v=6qb_C5pOjGg&t=27s) (unlisted, a preliminary draft render). The part's own cut, `P1-injector.mp4` with captions, is on thread 2's draft release on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published).
- **Exploded view:** [`P1-injector-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/stills/P1-injector-exploded.jpg).
- **Visibility:** in the assembly shot the part is never less than 76% visible (mean 95%, last frame 100%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `65be096`, from thread 3's `a92010e`) | Matrix (thread 3, `0270678`) |
|---|---|---|
| 1 | P1-T03 ct | P1-T03 CT and first article inspection of each article |
| 2 | P1-T05 proof | P1-T05 Proof pressure |
| 3 | P1-T06 flow | P1-T06 Water cold-flow calibration |
| 4 | P1-T07 hotfire | P1-T07 Hot-fire qualification of two units, to at least 2x the service life... |
| 5 | P1-T08 ct_post | P1-T08 Post-fire CT, flow re-check and sectioning of one unit |
| 6 | P1-T04 cutup | P1-T04 Pre-production article cut-up |
| 7 | P1-T11 burst | P1-T11 Qualification pressure test of the third unit at 1.5x MEOP, then... |

The order and the tests match.

Source: thread 2, [`assemblies/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/65be096d4c336de8e82163f707dda86a0f8b7106/assemblies/test_order.csv) ([PR 598](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/598), `65be096`).

## 3. How it gets qualified (thread 3)

**Planned route.** NASA-STD-6030 Class A1, fracture critical under NASA-STD-5019A, with NASA-STD-6033 for the machine and NASA-STD-5012C for an engine part: a lot-mature material property suite (5 powder lots, 10 builds), T99/95 tensile allowables from 100 specimens, HIP, CT of every unit, a cut-up pre-production article, then proof, cold flow and hot fire of two units. The engine-level campaign is left to the engine program. Reduced route: register a second supplier's process to an existing IN625 property suite (about 50 specimens instead of more than 200), if an owner shares one.

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 29 rows) | $354K | **$1.10M** | $1.85M |
| Calendar days (critical path) | 293 | **552** | 811 |
| Months | 10 | **18** | 27 |

Gates, mid case (thread 3's `gates.csv`):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **20** (10-30) | $7,750 |
| G2 | process locked (machine, parameters and heat treatment) | **225** (120-330) | $290K |
| G3 | design values in hand | **262** (135-390) | $556K |
| G4 | part qualified (qualification-unit tests passed) | **492** (263-721) | $961K |
| G5 | approved for flight or service | **552** (293-811) | $1.10M |

Part-level tests on the qualification article, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | P1-T03 | CT and first article inspection of each article (passages, trapped powder, dimensions) | outside | $2,700-$22K | 7-21 |
| 2 | P1-T05 | Proof pressure (1.2x) and helium leak test of each circuit of each unit | outside | $4,500-$19.5K | 5-15 |
| 3 | P1-T06 | Water cold-flow calibration: flow coefficient per circuit, element uniformity | BYU + outside | $1,500-$24K | 10-30 |
| 4 | P1-T07 | Hot-fire qualification of two units, to at least 2x the service life in starts and seconds | outside | $70K-$500K | 56-140 |
| 5 | P1-T08 | Post-fire CT, flow re-check and sectioning of one unit | BYU + outside | $5,000-$20K | 15-40 |
| 6 | P1-T04 | Pre-production article cut-up: metallography of posts, manifolds and face | BYU | $3,000-$10K | 10-30 |
| 7 | P1-T11 | Qualification pressure test of the third unit at 1.5x MEOP, then taken to failure | outside | $3,000-$12K | 5-20 |

**What BYU can run.** 3 of 29 rows at BYU alone, 8 with an outside lab (BYU for development and screening, an accredited lab for the record), 18 outside only. The rows BYU runs, alone or with an outside lab, are 14% of the mid cost.

- BYU alone: P1-M11 Density, porosity and microstructure; P1-P04 Process control reference distributions; P1-T04 Pre-production article cut-up: metallography of posts, manifolds and face.
- BYU + outside: P1-M01 Powder lot acceptance; P1-M02 Room-temperature tensile for T99/95 allowables; P1-M05 High-cycle fatigue S-N; P1-M10 Chemistry of printed material; P1-P05 Internal-passage finishing qualification; P1-T10 Witness specimens from each article build; P1-T06 Water cold-flow calibration: flow coefficient per circuit; P1-T08 Post-fire CT.

Source: thread 3, [`qualification/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/figures/gantt_P1-injector.png) ([PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590), `0270678`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 24 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for flight or service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **132** (86-224; 24/24) | **256** (220-284; 24/24) | **408** (349-665; 24/24) | **430** (368-685; 24/24) | **589** (530-806; 24/24) | **607** (559-826; 24/24) | **797** (732-1,049; 23/24) | **866** (774-1,089; 23/24) |
| BOFN (vertical lab) | **186** (92-225; 24/24) | **257** (237-287; 24/24) | **380** (317-552; 24/24) | **399** (345-580; 24/24) | **560** (521-759; 24/24) | **597** (547-803; 24/24) | **832** (713-1,135; 21/24) | **894** (751-1,171; 21/24) |
| standard GP (vertical lab) | **202** (106-227; 24/24) | **256** (212-306; 24/24) | **475** (369-612; 24/24) | **492** (390-649; 24/24) | **617** (521-817; 24/24) | **636** (551-846; 24/24) | **870** (717-1,223; 21/24) | **915** (757-1,272; 21/24) |
| conventional lab | **203** (192-211; 24/24) | **562** (532-609; 24/24) | **690** (624-990; 23/24) | **855** (734-1,100; 23/24) | **1,022** (869-1,243; 23/24) | **1,065** (888-1,268; 23/24) | **1,502** (1,148-not reached; 14/24) | **1,543** (1,190-not reached; 14/24) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $591K a month: pKGFN 23.2 months, $13.7M; BOFN 22.0 months, $13.0M; standard GP 20.8 months, $12.3M. The fastest arm to G4 here is pKGFN (vertical lab).

**Caveat for this part.** FT-1 prints the 36 mm face core as a stand-in; its powders are AlSi10Mg, then 316L, so the IN625 process window and properties come from the twin's truth model. Since thread 5's rerun the twin checks hot yield at 538 C, as thread 3 does (it was 650 C). The medians did not move: 53 of the part's 96 campaigns are identical, and a few BOFN and pKGFN seeds move either way.

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_P1-injector.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/fig/dag_floor_P1-injector.png), with each station marked by the nodes it serves.

Source: thread 5, [`vertical-lab/out/parts6/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/394e5fabe8fa122b5888bdd20bdf01774bff3c95/vertical-lab/out/parts6/summary.json) ([byu-vcl PR 580](https://github.com/vertical-cloud-lab/byu-vcl/pull/580), `394e5fa`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 7) | Ursa Major | Berthoud, CO | intermountain west | 16 (4 x 4) | Head of additive manufacturing or liquid-engine combustion devices lead | Element requirements (gap, post, tolerance), alloy choice, CT or flow tests of returned coupons, possibly a hot-fire slot |
| 2 (overall 12) | NASA Marshall Space Flight Center | Huntsville, AL | national | 15 (3 x 5) | RAMPT project manager or MSFC additive manufacturing and combustion devices branch lead; for the agreement itself, MSFC's Partnerships and Opportunities Development Office | Public PC020 data and hot-fire history, requirements, test support under a Space Act Agreement or RAMPT-style partnership (partners contribute up to 25% of costs for access to results) |
| 3 (overall 18) | Sierra Space | Louisville, CO | intermountain west | 12 (3 x 4) | VORTEX engine program manager or propulsion manufacturing lead | Injector-element requirements, LOX/H2 hot-fire test time and spray diagnostics, a route into its AFRL-funded engine maturation |

15 targets for this part, 6 of them in Utah or the rest of the Intermountain West (1 in Utah); 4 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): Ursa Major (16); Sierra Space (12); Agile Space Industries (12).

Source: thread 4, [`market/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_targets.csv), with each part's letter in [`loi_letters.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/465716691d3c7fe0cf6e3973bb0cb98e2ec57d38/market/loi_letters.md) ([PR 626](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/626), `4657166`). Roles only; thread 4's CSV names people only where they spoke in public on the part.

## 6. Where the threads disagree for this part

For all six parts, the volumes in thread 4's letters match thread 1's ([C7](CONSISTENCY.md#c7-small-differences-with-no-downstream-effect)). Thread 5's rerun read threads 1 and 3 one commit before their latest fixes ([C3](CONSISTENCY.md#c3-thread-5s-market-and-test-inputs-match-the-final-files)), which matters for P3's engine row ([C10](CONSISTENCY.md#c10-thread-3s-p3-fix-landed-after-threads-1-2-and-5-read-it)) and P2's value of time ([C11](CONSISTENCY.md#c11-the-twin-still-values-p2s-time-at-thread-1s-earlier-price)). For this part:

- **[C1. Thread 1's qualification columns come from thread 3's superseded draft](CONSISTENCY.md#c1-thread-1s-qualification-columns-come-from-thread-3s-superseded-draft):** resolved in thread 1 (`1fa0c42`): its qualification columns now match thread 3's final $354K-$1.85M and 293-811 days.
- **[C2. Thread 2's test animations follow thread 3's draft order](CONSISTENCY.md#c2-thread-2s-test-animations-follow-thread-3s-draft-order):** resolved in thread 2 (`7b0f06c`): the animation now ends with P1-T11, the third unit taken to failure after the cut-up.
- **[C5. The twin's property checks differ from thread 3's tests (P1, P3, P5, P6)](CONSISTENCY.md#c5-the-twins-property-checks-differ-from-thread-3s-tests-p1-p3-p5-p6):** resolved in thread 5 (`394e5fa`): the twin checks yield at 538 C; P1's medians did not move.
