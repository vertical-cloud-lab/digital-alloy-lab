# `I3-patient-specific`: patient-specific implant (stand-in: KLS Martin IPS mandible reconstruction plate)

*One of six part pages in the [synthesis of the anchor wave on DAL issue 569](README.md). Every number is an estimate or a simulation, and each section ends with the thread file it comes from. Built by [`build_synthesis.py`](build_synthesis.py); edit the prose in [`pages.py`](pages.py).*

<!-- BEGIN generated: takeaway -->
**Rank 5 of 6.** Thread 1 counts 2,250 a year (patient-specific metal implants, US) at $8,330 each printed: $18.7M a year at the mid estimates (low $3.95M, high $85.9M; estimates). Thread 3's route costs $472K and takes 546 days at the mid case ($149K-$796K; 302-790 days), and the rows BYU runs, alone or with an outside lab, are 24% of that cost. On the twin (simulated), for G4 (part qualified) pKGFN gets there first, on day 627 at the median seed (12 of 12 seeds); BOFN on day 658 and standard GP on day 682; the conventional lab on day 760 (11 of 12 seeds). For G5 (approved for service), pKGFN gets there first, on day 825 at the median seed (12 of 12 seeds); BOFN on day 870 and standard GP on day 874; the conventional lab on day 997 (11 of 12 seeds). Thread 4 ranks 9 letter targets, 3 of them in Utah or the rest of the Intermountain West; ATS Colorado Springs (formerly Empirical Technologies) (Colorado Springs, CO) leads with a score of 16 of 25. FT-1 can't print titanium today, so on FT-1 the plate is test geometry only.
<!-- END generated: takeaway -->

| | |
|---|---|
| Field | medical implants |
| Material | Ti-6Al-4V (printed; CP Ti when machined) |
| FT-1 prints the part's alloy today? | no (titanium); see [C6](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today) |
| Market rows count | patient-specific metal implants a year in the US, any maker (sum of the four indications) |
| Units a year, low / mid / high | 850 / **2,250** / 5,650 |
| Printed price vs conventional, mid | $8,330 vs $2,570 |
| Annual value (units x printed price), mid | $18.7M (low $3.95M, high $85.9M) |
| Qualification, mid (thread 3) | $472K and 546 days (18 months) |
| Twin, G4 part qualified (median seed) | fastest vertical-lab arm: pKGFN day 627 (12/12 seeds); conventional lab 760 (11/12 seeds) |
| Twin, G5 approved for service (median seed) | fastest vertical-lab arm: pKGFN day 825 (12/12 seeds); conventional lab 997 (11/12 seeds) |
| Letter-of-intent targets | 9 ranked, 3 in Utah or the Intermountain West (0 in Utah); first: ATS Colorado Springs (formerly Empirical Technologies) |
| Rank in this synthesis (PR 629's rule) | **5 of 6** (score 119.0); the same rank in 29 of 36 one-at-a-time moves, between 4 and 6 in all of them ([ranking](README.md#ranking)) |

## 1. Who buys it and how many a year (thread 1)

**What is counted:** patient-specific metal implants a year in the US, any maker (sum of the four indications).

| Customer type | Role | Units a year, low / **mid** / high | Printed price, mid | Added to the total |
|---|---|---|---|---|
| hospitals: mandible reconstruction | end buyer | 500 / **1,200** / 3,000 | $8,000 | yes |
| hospitals: orbital and midface | end buyer | 200 / **600** / 1,500 | $4,000 | yes |
| hospitals: cranial plates | end buyer | 100 / **300** / 750 | $10K | yes |
| hospitals: talus replacement (HDE) | end buyer | 50 / **150** / 400 | $25K | yes |
| CMF device makers and contract printers | maker (not added) | 850 / **2,250** / 5,650 | $1,500 | no |
| **all (total)** | | 850 / **2,250** / 5,650 | $8,330 | |

- **Price per part, printed:** $4,650 / **$8,330** / $15.2K; **conventional:** $1,300 / **$2,570** / $4,710. Lead time: 1.5-4 weeks printed, against 0-1 weeks conventional.
- **Annual value (units x printed price):** $3.95M / **$18.7M** / $85.9M a year; at the mid estimates printing costs $13.0M a year more than the conventional route.
- **Incumbent supplier and process:** Designed from the patient's CT by the maker's engineers and printed by LPBF (titanium) one at a time, in-house (KLS Martin, Materialise, restor3d) or by contract printers; the conventional route is a stock plate bent by hand in surgery, or hand-shaped titanium mesh.
- **Qualification difficulty (thread 1's 1-5 scale):** 4.
- **Yearly benefit of a qualified new alloy or process, mid:** $3.38M, so one month sooner is worth $281K (thread 1's value of time, which thread 5 also uses).
- **Status:** estimate.

Source: thread 1, [`market/cross-field/part_volumes.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/part_volumes.csv) and its [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0aeda12ea59962399725d05c03c7294fa5b679a7/market/cross-field/README.md) ([PR 643](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/643), `0aeda12`).

## 2. Where it sits (thread 2)

![I3-patient-specific in place: the plate bridging a segmental defect at the angle of the jaw, with a fibula flap](https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/I3-patient-specific-inplace.jpg)

*The plate bridging a segmental defect at the angle of the jaw, with a fibula flap: the last frame of thread 2's assembly animation, with the part highlighted and its occluders ghosted (thread 2's [`assemblies/cross-field/stills/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills)).*

- **Animation:** the part's own cut, `I3-patient-specific.mp4` (1:37, with `.srt` captions), and the full cut `cross-field-six-parts-full-cut.mp4` from 7:28, both on thread 2's draft release `anchors-cross-field-assemblies` on the [releases page](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) (visible to repository members until it is published). Each cut runs the assembly, then the tests in thread 3's order.
- **Exploded view:** [`I3-patient-specific-exploded.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/I3-patient-specific-exploded.jpg); **real photos and drawings beside the render:** [`I3-patient-specific-evidence.jpg`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/stills/I3-patient-specific-evidence.jpg).
- **Visibility:** in the assembly shot the part is never less than 88% visible (mean 94%, last frame 92%).

**Test order** as thread 2 animated it, against thread 3's matrix:

| # | Animated (thread 2, `b2f263b`) | Matrix (thread 3, `0e7478f`) |
|---|---|---|
| 1 | I3-T02 scan | I3-T02 Dimensional inspection of the test plates against their CAD |
| 2 | I3-T03 fourpoint | I3-T03 Static four-point bending of the worst-case plate against the... |
| 3 | I3-T04 fourpoint_fatigue | I3-T04 Bending fatigue of the worst-case plate against the predicate |
| 4 | I3-T08 release | I3-T08 Per-patient release, each patient a lot of one |

The order and the tests match.

Source: thread 2, [`assemblies/cross-field/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/README.md) and [`test_order.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/b2f263bb8120b120e9e8946f065a5579f53d881d/assemblies/cross-field/test_order.csv) ([PR 641](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/641), `b2f263b`).

## 3. How it gets qualified (thread 3)

**Planned route.** A 510(k) for the design envelope, as KLS Martin's K163579 (FDA's AM guidance, patient-matched section; 21 CFR 872.4760): IQ/OQ/PQ, the envelope and its validated automated check, build mapping, finishing, cleaning and the steam validation; ASTM F382 static and fatigue bending of worst-case plates against the predicate, ISO 10993 and MR safety; then each patient's plate released on its own record (I3-T08). The HDE route is only for a device with no predicate, as the patient-specific talus spacer (H200001).

| | Low | **Mid** | High |
|---|---|---|---|
| Cost (sum of all 18 rows) | $149K | **$472K** | $796K |
| Calendar days (critical path) | 302 | **546** | 790 |
| Months | 10 | **18** | 26 |

Gates, mid case (thread 3's `gates.csv`; day 0 is the start of qualification, not funding):

| Gate | What it means | Day (low-high) | Spent to reach it, mid |
|---|---|---|---|
| G1 | feedstock accepted | **20** (10-30) | $3,100 |
| G2 | process locked (machine or line, parameters, heat treatment, cleaning) | **205** (110-300) | $137K |
| G3 | design values in hand | **248** (135-360) | $174K |
| G4 | part qualified (qualification-article tests passed) | **345** (185-505) | $365K |
| G5 | approved for service (FDA 510(k) clearance, then each patient's device released) | **546** (302-790) | $472K |

Part-level tests on the qualification articles, in order:

| # | Row | Test | Who runs it | Cost (low-high) | Days (low-high) |
|---|---|---|---|---|---|
| 1 | I3-T02 | Dimensional inspection of the test plates against their CAD: the envelope's dimensions, then a whole-plate 3D scan | BYU + outside | $400-$8,000 | 3-10 |
| 2 | I3-T03 | Static four-point bending of the worst-case plate against the predicate (ASTM F382): bending stiffness and strength | BYU + outside | $2,700-$19.4K | 10-30 |
| 3 | I3-T04 | Bending fatigue of the worst-case plate against the predicate (ASTM F382) | BYU + outside | $1,800-$24K | 20-60 |
| 4 | I3-T08 | Per-patient release, each patient a lot of one: envelope check of the planned design, surgeon sign-off, build with witness coupons, 3D scan against the plan, visual, cleaning check, marking, production record | BYU + outside | $800-$4,000 | 5-15 |

**What BYU can run.** 1 of 18 rows at BYU alone, 10 with an outside lab (BYU for development and screening, an accredited lab for the record), 7 outside only. The rows BYU runs, alone or with an outside lab, are 24% of the mid cost.

- BYU alone: I3-M05 Density and microstructure.
- BYU + outside: I3-M01 Powder lot acceptance, Ti-6Al-4V; I3-P02 Design envelope and its automated check; I3-P03 Build-volume and orientation mapping; I3-M02 Room-temperature tensile of printed Ti-6Al-4V, XY, Z and 45...; I3-M03 Axial high-cycle fatigue of printed Ti-6Al-4V, machined and...; I3-M04 Chemistry of printed material; I3-T02 Dimensional inspection of the test plates against their CAD; I3-T03 Static four-point bending of the worst-case plate against...; I3-T04 Bending fatigue of the worst-case plate against the...; I3-T08 Per-patient release, each patient a lot of one.

Source: thread 3, [`qualification/cross-field/test_matrix.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/test_matrix.csv), [`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/summary.csv), [`gates.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/gates.csv), the [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/README.md) and the [Gantt chart](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0e7478f7c8b9fe336e364455639be52d3470636d/qualification/cross-field/figures/gantt_I3-patient-specific.png) ([PR 642](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/642), `0e7478f`).

## 4. Discovery to qualification on the twin (thread 5)

Days from the day the money arrives, median seed in bold, then the 25th-75th percentile across 12 seeds and how many seeds reached the gate within five years (1,826 days). D1-D3 are the twin's discovery milestones; G1-G5 are thread 3's gates. Simulated.

| Arm | D1 print window | D2 coupon screen | D3 first article (FT-1) | G1 feedstock accepted | G2 process locked | G3 design values in hand | G4 part qualified | G5 approved for service |
|---|---|---|---|---|---|---|---|---|
| pKGFN (vertical lab) | **103** (70-122; 12/12) | **203** (110-231; 12/12) | **284** (271-604; 12/12) | **308** (292-632; 12/12) | **492** (431-818; 12/12) | **534** (464-859; 12/12) | **627** (533-940; 12/12) | **825** (685-1,116; 12/12) |
| BOFN (vertical lab) | **108** (78-149; 12/12) | **209** (155-257; 12/12) | **314** (293-415; 12/12) | **334** (323-446; 12/12) | **511** (476-654; 12/12) | **552** (511-693; 12/12) | **658** (585-774; 12/12) | **870** (749-966; 12/12) |
| standard GP (vertical lab) | **109** (78-147; 12/12) | **239** (210-260; 12/12) | **407** (342-563; 12/12) | **425** (364-585; 12/12) | **564** (511-746; 12/12) | **599** (556-781; 12/12) | **682** (645-855; 12/12) | **874** (808-1,017; 12/12) |
| conventional lab | **165** (153-175; 12/12) | **213** (208-226; 11/12) | **351** (281-744; 11/12) | **463** (395-857; 11/12) | **631** (546-1,002; 11/12) | **671** (582-1,037; 11/12) | **760** (660-1,111; 11/12) | **997** (833-1,274; 11/12) |

**What the speed-up is worth.** Reaching G4 sooner than the conventional lab, at thread 1's $281K a month: pKGFN 4.4 months, $1.23M; BOFN 3.4 months, $944K; standard GP 2.5 months, $718K. "At least": the conventional lab's median seed misses G4, so the months are counted to day 1,826 only. The fastest arm to G4 here is pKGFN (vertical lab).

**Caveat for this part.** FT-1 can't print titanium today; the twin's truth supplies its window. After G4 the twin prints 20 patient plates, each its own lot, and checks them against the envelope (profile deviation at most 0.15 mm): 90-95% pass at the median seed.

Figures: the part's [function network](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_I3-patient-specific.png) in FLAIME's style, and the [network beside the vertical lab's floor plan](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/fig/dag_floor_I3-patient-specific.png), with each station marked by the nodes it serves ([`stations.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/stations.md) maps every node to today's DAL equipment).

Source: thread 5, [`vertical-lab/out/parts6-beyond/tables.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/tables.md) and [`summary.json`](https://github.com/vertical-cloud-lab/byu-vcl/blob/97ef29c1775e0f57e897828a2c1b1081dc5ecbdf/vertical-lab/out/parts6-beyond/summary.json) ([byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589), `97ef29c`). Every number is simulated.

## 5. Letters of intent: the top three (thread 4)

| # | Target | Where | Region | Score (likelihood x value) | Role to approach | Ask them for |
|---|---|---|---|---|---|---|
| 1 (overall 13) | ATS Colorado Springs (formerly Empirical Technologies) | Colorado Springs, CO | intermountain west | 16 (4 x 4) | Director of testing services or business development | A letter of commitment to run ASTM F382 static and fatigue bending tests on the lab's worst-case printed plates at a stated rate, and advice on choosing the worst case. |
| 2 (overall 23) | 3D Systems | Littleton, CO | intermountain west | 15 (3 x 5) | Head of VSP (virtual surgical planning) operations or of healthcare R&D | A design envelope for a titanium CMF device, the per-part inspection it accepts, de-identified test geometries, and comparison prints. |
| 3 (overall 24) | Paragon 28 (Zimmer Biomet) | Englewood, CO | intermountain west | 15 (3 x 5) | Head of patient-specific engineering or R&D for foot and ankle | The talus spacer's design-envelope limits (as far as releasable), the per-part inspection it accepts, and a de-identified test geometry. |

9 targets for this part, 3 of them in Utah or the rest of the Intermountain West (0 in Utah); 3 of the regional ones score 12 or more.
Best companies (thread 4's `sector` column): ATS Colorado Springs (formerly Empirical Technologies) (16); 3D Systems (15); Paragon 28 (Zimmer Biomet) (15).

Source: thread 4, [`market/cross-field/loi_targets.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi_targets.csv), with the sector letter templates in [`market/cross-field/loi/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/ce06ab744415d8991e180540f4a4b5d48bed277e/market/cross-field/loi) ([PR 640](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/640), `ce06ab7`). Roles only; nobody has been contacted.

## 6. Where the threads disagree for this part

Status at the threads' heads (second round). For all six parts, the 182 volume figures in thread 4's letters match thread 1's head, and thread 2's animated test order matches thread 3's head ([C8](CONSISTENCY.md#c8-small-differences-with-no-downstream-effect)). For this part:

- **[C6. Printability: what FT-1 can print today](CONSISTENCY.md#c6-printability-what-ft-1-can-print-today):** resolved (threads 1 and 4): the plate's geometry prints on FT-1 in 316L, and the Ti-6Al-4V plates come from partners' machines.
- **[C7. The twin ran on thread 3 at 2b3bc42, not its head](CONSISTENCY.md#c7-the-twin-ran-on-thread-3-at-2b3bc42-not-its-head):** the twin ran on thread 3 at `2b3bc42`, where I3-T02 cost up to $2,400 at BYU alone; it now costs up to $8,000 with an outside lab. No gate day moves.
- **[C8. Small differences with no downstream effect](CONSISTENCY.md#c8-small-differences-with-no-downstream-effect):** resolved (thread 2, `d695074`; thread 5, `eaaecec`): the printed plate is Ti-6Al-4V in thread 2's narration, title card and README and in thread 5's anchor label, CP titanium only when machined. The sizes agree: 100 x 8 mm on a 120 degree arc has a 89.6 x 29.9 mm bounding box.
