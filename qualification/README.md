# How each anchor part gets qualified: tests, specimen counts, standards, cost and time

Thread 3 of 5 of [DAL issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568) ([issue 572](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/572)).
For each of the six anchor parts, this folder lists the tests a printed version of the part goes through before it
flies or goes into service (material, process and part level), how many specimens each test needs, the standard
behind it, what it costs and how long it takes, and whether BYU can run it.

**Everything in dollars and days here is an estimate** unless the row's `source` says the number was published. Each
row of [`test_matrix.csv`](test_matrix.csv) says how its estimate was made (`estimate_method`), and
[Costs and durations](#costs-and-durations-how-the-estimates-are-made) below explains the unit rates. Specimen
counts come from the standards and from what the real programs published; where a count is a judgment, the row's
notes say so.

> **Work in progress.** Draft 2 is being sourced; numbers will move. The file name and column set of
> `test_matrix.csv` are fixed (threads 2 and 5 read them).

## Results at a glance

<!-- BEGIN generated: totals -->
| Part | Rows (BYU / BYU + outside / outside) | Calendar time, days: low / mid / high | Cost: low / mid / high | Mid-case cost run by BYU or BYU + outside | Critical path (mid case) |
|---|---|---|---|---|---|
| `P1-injector` | 29 (3 / 8 / 18) | 293 / 552 / 811 | $354k / $1.1M / $1.8M | 14% | P1-P01 > P1-P02 > P1-P03 > P1-M05 > P1-P04 > P1-T01 > P1-T02 > P1-T03 > P1-T05 > P1-T06 > P1-T07 > P1-T08 > P1-T09 |
| `P2-tank` | 28 (2 / 7 / 19) | 178 / 360 / 542 | $258k / $725k / $1.2M | 13% | P2-P01 > P2-P02 > P2-P04 > P2-T03 > P2-T04 > P2-T08 > P2-T07 > P2-T06 > P2-T11 > P2-T05 > P2-T09 > P2-T10 |
| `P3-fuelnozzle` | 25 (0 / 6 / 19) | 395 / 768 / 1,140 | $2.9M / $13.6M / $24.3M | 1% | P3-P01 > P3-P02 > P3-P05 > P3-T03 > P3-T04 > P3-T05 > P3-T07 > P3-T09 > P3-T10 |
| `P4-pylonbracket` | 17 (0 / 8 / 9) | 157 / 319 / 481 | $120k / $482k / $843k | 35% | P4-P01 > P4-P02 > P4-P03 > P4-T01 > P4-T02 > P4-T03 > P4-T05 > P4-T07 |
| `P5-kickbracket` | 15 (0 / 7 / 8) | 510 / 1,595 / 2,680 | $83k / $290k / $497k | 35% | P5-P04 > P5-P02 > P5-P03 > P5-M03 > P5-T04 > P5-T05 > P5-T06 |
| `P6-horn` | 17 (7 / 4 / 6) | 75 / 184 / 292 | $51k / $120k / $188k | 32% | P6-P01 > P6-P02 > P6-P03 > P6-T01 > P6-T02 > P6-T03 > P6-T04 > P6-T05 > P6-T06 > P6-T07 > P6-T08 > P6-T09 |
<!-- END generated: totals -->

Calendar time is the critical path of a forward-pass schedule with unlimited lab capacity: a test starts when every
test it depends on has finished. The low and high cases use every test's `days_low` and `days_high`; the mid case
uses their midpoint. Costs add up over all rows. Neither case is a probability.

![Overview: time and cost per part](figures/overview.png)

![Who runs the tests](figures/who_runs_it.png)

## The matrix and its companions

| File | What it holds |
|---|---|
| [`test_matrix.csv`](test_matrix.csv) | One row per part and test. **Columns fixed** (threads 2 and 5 read them). |
| [`schedule.csv`](schedule.csv) | Start and end day of every row in the low, mid and high cases, and the critical path. |
| [`summary.csv`](summary.csv) | Per part: totals, the split by who runs the tests, the critical path. |
| [`gates.csv`](gates.csv) | Per part and gate (G1 to G5): the day the gate is reached and the cost spent to reach it, for thread 5's campaigns. |
| [`rates.csv`](rates.csv) | The unit rates behind the estimates, with their basis. |
| [`sources.csv`](sources.csv) | The source keys used in the `source` column, with titles and links. |
| [`figures/`](figures/) | A Gantt chart per part, the overview, and who runs the tests. |
| [`edison/`](edison/) | The one Edison literature query on specimen counts and costs: query, answer, full trajectory. |
| [`build_matrix.py`](build_matrix.py), [`plan.py`](plan.py) | Regenerate everything: `python qualification/build_matrix.py && python qualification/plan.py`. Edit rows in `build_matrix.py`, not in the CSV. |

Columns of `test_matrix.csv`:

| Column | Meaning |
|---|---|
| `part_id` | `P1-injector` ... `P6-horn` (the IDs all five threads use) |
| `row_id` | Stable row ID: `P2-M03` is part 2, material level, row 3; `P`, process; `T`, part (test article) |
| `level` | `material`, `process` or `part` |
| `kind` | `test`, `build`, `process` (heat treatment, finishing, machine work), `inspection`, `analysis`, `review` |
| `gate` | G1 feedstock accepted; G2 process locked; G3 design values in hand; G4 part qualified; G5 approved for flight or service |
| `sequence` | Order of the part-level tests on the qualification article (1 = first); blank for rows outside that sequence. Thread 2 animates in this order. |
| `test`, `standard` | What is done, and the standard or rule that asks for it or sets the method |
| `specimens`, `specimens_unit` | Count for the planned route (`route`) |
| `specimens_a_basis`, `specimens_b_basis`, `specimens_reduced` | What a full A-basis or B-basis design-value program would need for that property, and what the reduced route named in `notes` needs. Fatigue rows hold ASTM E739 replication levels instead (A and B are not defined for S-N curves). `n/a` where the idea does not apply. |
| `route` | The route the planned count belongs to (B-basis, point design, equivalence, acceptance, ...) |
| `cost_low_usd`, `cost_high_usd`, `days_low`, `days_high` | Cost (2026 USD) and calendar days of the row for the planned route |
| `byu_or_outside` | `BYU`, `outside`, or `BYU+outside` (BYU runs it for development and screening; an accredited lab runs it for the record). For `BYU+outside` rows the low cost assumes BYU and the high cost the outside lab. |
| `lab` | Which instrument or which kind of lab |
| `depends_on` | Rows that must finish first (the schedule is built from these) |
| `estimate_method` | How the cost and days were estimated (`estimate: ...`), or that they were published |
| `source`, `notes` | Source keys (see `sources.csv`) and remarks |

## BYU versus outside labs

What DAL can run at BYU comes from the equipment list in the Genesis proposal
([`flaime-genesis-proposal.tex`](../genesis-mission-proposal/flaime-genesis-proposal.tex), Appendix 3), plus the
desktop LPBF FT-1 ([PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)) and its planned
build modules for tensile bars ([PR 562](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/562)).

| Test or step | BYU equipment | Can BYU run it? |
|---|---|---|
| Room-temperature tensile, compression, bearing, shear (E8, E9, E238, B769) | 100 kip Landmark and 20 kip 809 axial-torsional servohydraulic frames | Yes, for development and screening. Record data for a qualification usually need an ISO/IEC 17025 or Nadcap-accredited lab and the customer's witness. |
| High- and low-cycle fatigue at room temperature (E466, E606), part-level static and fatigue tests of small brackets | Same frames (fatigue-capable), with a fixture | Yes, same caveat; frame time is the limit (a 1e7-cycle runout at 20 Hz takes about 6 days). |
| Fracture toughness and crack growth (E399, E1820, E647) | Same frames | Possible with clip gauges and pre-cracking; not set up today, so outside in this plan. |
| Elevated-temperature tensile, LCF and creep (E21, E606, E139) | Furnaces exist (Recco, Lucifer, MTI vacuum, CM hydrogen) but none is listed on a frame | Outside |
| Cryogenic tensile (77 K or 20 K) | None ([issue 254](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/254) is about why it matters) | Outside |
| Density and metallography (B311, E1245, E112), hardness | Metallography lab (PX500 and PX300 polishers, vibratory polishers, electropolisher), Keyence VHX-7000, microhardness | Yes |
| Microstructure, fractography, EBSD, phases | BYU Microscopy Center (Verios, Helios 600 FIB, Apreo C with EBSD; Tecnai TF-20 TEM), BYU XRD Facility | Yes |
| Chemistry of powder and printed metal | BYU Spectroscopic Facility (Agilent 8900 ICP-MS/MS, XPS) | Metallic elements yes; O, N, H (inert gas fusion) and C, S (combustion) outside |
| Powder size, shape, flow | SEM image analysis | Shape and image-based size yes; laser-diffraction size, Hall flow and tap density outside |
| X-ray CT | Zeiss Xradia Versa 620 at the University of Utah (collaborator) | Coupons and small parts, through the collaboration; a 300 mm titanium tank needs an industrial CT lab |
| Surface roughness | Keyence VHX-7000 (focus variation) | Yes |
| Printing | FT-1 (AlSi10Mg first, 316L); Aconity MIDI at the University of Utah (170 mm plate, 200-1,000 W, open parameters) | FT-1: `P6-horn` and FT-1 coupon pieces. Aconity MIDI could print the injector face, nozzle tip and both brackets for development; none of the six parts' qualification builds would be on a qualified production machine at BYU today. |
| Heat treatment | Lab furnaces above | Stress relief of aluminum yes; HIP, and vacuum heat treatment of titanium and nickel to aerospace specs (AMS 2801, AMS 2774), outside |
| Proof, leak, burst, pressure cycling, vibration, thermal vacuum, hot fire, combustor rigs, engine tests, millimeter-wave ranges | None | Outside |

BYU's share of the cost is small for every part except the two that FT-1 and the BYU frames can carry
(`P6-horn`, and the brackets' coupon and static tests): see the [who-runs-it figure](figures/who_runs_it.png).
What BYU contributes most cheaply is the screening loop in front of the record tests: printing coupons, density
and metallography, chemistry, room-temperature tensile and fatigue, fractography and CT of coupons. That is the
loop thread 5 models on the twin; the record tests then go to an accredited lab once the process is frozen.

