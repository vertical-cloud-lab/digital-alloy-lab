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

## Results at a glance

<!-- BEGIN generated: totals -->
| Part | Rows (BYU / BYU + outside / outside) | Calendar time, days: low / mid / high | Cost: low / mid / high | Mid-case cost run by BYU or BYU + outside | Critical path (mid case) |
|---|---|---|---|---|---|
| `P1-injector` | 29 (3 / 8 / 18) | 293 / 552 / 811 | $354k / $1.1M / $1.8M | 14% | P1-P01 > P1-P02 > P1-P03 > P1-M05 > P1-P04 > P1-T01 > P1-T02 > P1-T03 > P1-T05 > P1-T06 > P1-T07 > P1-T08 > P1-T09 |
| `P2-tank` | 28 (2 / 7 / 19) | 178 / 360 / 542 | $258k / $725k / $1.2M | 13% | P2-P01 > P2-P02 > P2-P04 > P2-T03 > P2-T04 > P2-T08 > P2-T07 > P2-T06 > P2-T11 > P2-T05 > P2-T09 > P2-T10 |
| `P3-fuelnozzle` | 24 (0 / 6 / 18) | 275 / 525 / 775 | $870k / $2.6M / $4.3M | 8% | P3-P01 > P3-P02 > P3-P05 > P3-T03 > P3-T04 > P3-T05 > P3-T07 > P3-T10 |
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
| Proof, leak, burst, pressure cycling, vibration, thermal vacuum, hot fire, combustor rigs, millimeter-wave ranges | None | Outside |

BYU's share of the cost is small for every part except the two that FT-1 and the BYU frames can carry
(`P6-horn`, and the brackets' coupon and static tests): see the [who-runs-it figure](figures/who_runs_it.png).
What BYU contributes most cheaply is the screening loop in front of the record tests: printing coupons, density
and metallography, chemistry, room-temperature tensile and fatigue, fractography and CT of coupons. That is the
loop thread 5 models on the twin; the record tests then go to an accredited lab once the process is frozen.

## Part by part

For each part: what the real part is known to have gone through, the route planned here and the standards behind
it, the reduced route, the specimen counts of its material tests (generated from the matrix), and a Gantt chart
of the mid case. In the charts, bars are colored by level (material, process, part), the critical path is
outlined, and dashed lines mark the gates.

### `P1-injector`: NASA 1.2K LOX/GH2 shear-coax injector PC020 (Inconel 625)

**The real part.** MSFC's workhorse 1,200 lbf LOX/hydrogen injector (32 shear-coax elements, 2.25 in chamber,
720 psia), used to make hot gas for chamber and nozzle tests. The printed copy, built in 2012 in Inconel 625, fired
in MSFC test programs from June 2013 and passed 7,000 s of hot fire
([AIAA-2018-4625](https://ntrs.nasa.gov/citations/20180006344)). It is test-stand hardware and never went through
a flight qualification, so the route below is what a flight injector of the market family (printed LOX/H2 and
LOX/CH4 main injectors) would need.

**Planned route: NASA-STD-6030 Class A1**, fracture critical under NASA-STD-5019A.
- *Class A* because an injector failure is catastrophic; *subclass 1* because the structural demand is high and so
  is the AM risk (internal passages and as-built surfaces that cannot be machined or fully inspected).
- Class A1 brings, on top of the material tests:
  - a lot-mature material property suite (MPS). Table 18 asks for 5 powder lots and 10 build and heat-treat lots
    for tensile and fatigue, and 3 and 5 for fracture, creep and secondary properties;
  - T99/95 tensile allowables from at least 100 specimens, secondary properties from at least 20, and fatigue
    curves from at least 10 tests each, 4 of them within 10% of the fatigue limit;
  - HIP;
  - full-coverage special NDE, with the CT technique demonstrated on seeded flaws (29 of 29 found,
    NASA-STD-5009C);
  - a pre-production article that is cut up, and a dedicated qualification unit (protoflight is not accepted);
  - a proof test of every flight unit;
  - witness specimens on every build: for A1, 6 tensile, 2 HCF, 2 microstructure, 1 chemistry and 1 full-height
    spare, plus a witness article for every 6 flight parts.
- *NASA-STD-6033* for the machine: the OEM's certification, a calibrated machine (optics every 90 days, the rest
  every 180) and one passing qualified material process (QMP). The machine stays active with a QMP every 12 months
  or continuous SPC. MSFC-STD-3716 and MSFC-SPEC-3717 (2017) were the MSFC predecessors of 6030 and 6033.
- *NASA-STD-5012C* for an engine part:
  - proof factor 1.2 and qualification pressure factor 1.5;
  - LCF life at least 4 times and HCF life at least 10 times the service life;
  - qualification hot fire to twice the service life: 6 units for a pump-fed engine, at least 1 for a pressure-fed
    one;
  - acceptance hot fire of every engine.

  The matrix counts the component-level hot fire of two units; the engine-level campaign belongs to the engine
  program ([Engine-level tests](#engine-level-tests-p1-and-p3)).

**Reduced route.** A second supplier registers its QMP to an existing IN625 MPS (6030 Table 17). That takes only
Table 13's QMP-A counts: 15 tensile, 5 restart tensile, 10 HCF, 5 LCF, 5 restart fatigue, 3 KIc, 6 elevated- or
low-temperature tensile and 2 customized specimens. That is about 50 specimens instead of the more than 200 a new
MPS needs, but someone's MPS for the alloy and process has to exist and be shared, and no public one was found.

<!-- BEGIN generated: specimens P1-injector -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| P1-M01 | Powder lot acceptance (5 lots, as a lot-mature MPS needs) | lot-mature MPS (NASA-STD-6030 Table 18) | 5 powder lots | n/a | n/a | n/a | BYU + outside |
| P1-M02 | Room-temperature tensile for T99/95 allowables, spread over the 5 powder lots and 10 builds | lot-mature MPS (T99/95) | 100 specimens | 300 | 90 | 20 | BYU + outside |
| P1-M03 | Cryogenic tensile at 77 K (LOX posts), XY and Z | indirect (ratio to RT) | 20 specimens | 20 | 20 | 6 | outside |
| P1-M04 | Elevated-temperature tensile at 538 C (injector face), XY and Z | indirect (ratio to RT) | 20 specimens | 20 | 20 | 6 | outside |
| P1-M05 | High-cycle fatigue S-N, machined and as-built surface, XY and Z (4 curves) | lot-mature MPS fatigue curves | 40 specimens | 96 | 48 | 10 | BYU + outside |
| P1-M06 | Low-cycle fatigue (thermal strain range of the face), RT and 538 C | lot-mature MPS fatigue curves | 20 specimens | 48 | 24 | 5 | outside |
| P1-M07 | Fracture toughness (fracture control) | fracture mechanics data | 6 specimens | 30 | 30 | 3 | outside |
| P1-M12 | Fatigue crack growth rate and threshold (fracture control) | fracture mechanics data | 6 specimens | n/a | n/a | n/a | outside |
| P1-M08 | Hydrogen environment embrittlement of printed IN625 (GH2 side) | screening against wrought | 8 specimens | n/a | n/a | n/a | outside |
| P1-M09 | LOX compatibility: mechanical impact and promoted ignition | screening | 30 samples | n/a | n/a | n/a | outside |
| P1-M10 | Chemistry of printed material, O/N pickup (1 per build) | spec acceptance | 10 samples | n/a | n/a | n/a | BYU + outside |
| P1-M11 | Density, porosity and microstructure (2 per build) | process control | 20 specimens | n/a | n/a | n/a | BYU |
<!-- END generated: specimens P1-injector -->

<!-- BEGIN generated: drivers P1-injector -->
**Mid case: 552 days and $1.1M** (low 293 days and $354k; high 811 days and $1.8M). Gates in the mid case: G1 day 20, G2 day 225, G3 day 262, G4 day 492, G5 day 552. Largest costs: P1-T07 hot-fire qualification of two units ($285k, 26%); P1-T09 qualification review ($140k, 13%); P1-P06 special NDE ($120k, 11%).

![Gantt chart of P1-injector](figures/gantt_P1-injector.png)
<!-- END generated: drivers P1-injector -->

### `P2-tank`: SDL / Velo3D half-ESPA propellant tank (Ti-6Al-4V)

**What the real part went through.** The Space Dynamics Laboratory (SDL) qualified this tank in 2024 and published
the whole campaign ([SSC24-XI-06](https://digitalcommons.usu.edu/smallsat/2024/all2024/128) and SDL's 2025
presentation, [SDL/25-3921](https://digitalcommons.usu.edu/sdl_pubs/386), read here through the Edison trajectory
in [`edison/`](edison/)). It is the best-documented qualification of the six, so this part's rows follow it
closely.

- **Classification.** NASA-STD-6030 **Class A1** part; **fracture critical** under NASA-STD-5019. Standards SDL
  followed: AFSPCMAN 91-710 Vol. 3 (range safety, flight-hardware pressure systems; replaced by SSCMAN 91-710 Vol. 3 in December 2022), ANSI/AIAA S-080 (metallic
  pressure vessels), NASA-STD-6030 and 6033, NASA-STD-5019, 5009 and 5020, plus SMC-S-016. SDL notes that some launch providers
  take printed tanks only by exception.
- **Process.** Velo3D Sapphire, grade 5 powder; vacuum stress relief 1,100 F for 2 h, HIP 1,650 F for 2 h at
  15 ksi; ports machined to 1/4 in for brazed tubes; precision cleaning to better than Level 100.
- **Material data: a point design, not allowables.** 68 coupons: 30 tensile (24 E8 in Z, XY and 45 deg, machined
  and as-printed, plus 6 rectangular net-shape), 12 low-cycle fatigue and 12 high-cycle fatigue (machined against
  as-printed), 2 fracture toughness (KIc 53.6 ksi-in^0.5), 6 crack-growth-rate (threshold 2.9 ksi-in^0.5), 1
  density, 1 chemistry, 4 thin-wall. Fracture analysis (NASGRO SC30) used printed-material properties with a
  0.008 in initial flaw and conventional ones with 0.0875 in; the requirement was 80 cycles, **4x the mission's
  safe life**. A full NASA-STD-6030 material property suite is listed as future work.
- **Part tests.** SN1: CT, proof at 600 psi (1.5x MEOP), burst hold at 800 psi (2x), 80 pressure cycles from 50 to
  400 psi, random vibration at GEVS qualification level (14.1 Grms) pressurized to MEOP and 70 % full of water,
  12 thermal cycles from -20 to 80 C at MEOP, helium sniffer, helium vacuum and pressure-decay leak tests, CT again
  (no change). SN2: pressure cycling to failure (more than 1,000 cycles). SN6: burst to failure at 1,875 psi
  (4.7x MEOP), a crack through the 0.125 in wall, leak before burst. The "1,005 cycles" in the hand-off is SN2's
  cycles to failure, not the requirement.
- **Published time and cost.** SDL offers a printed, heat-treated tank of this design for under $60,000 in under
  16 weeks, against "often more than $200k" and "often 18-24+ months" for a conventional tank. That is the
  recurring price of a tank once the design is qualified, not what the qualification program cost.

**Planned route here.** SDL's: point-design coupons and a protoqualification-style tank campaign, plus what SDL
did not have to buy (machine qualification, a CT technique demonstration for the 0.008 in flaw, the range-safety
package). The A- and B-basis columns show what statistically based Ti-6Al-4V allowables would add if a launch
provider asked for them.

**What the range rules ask.** SSCMAN 91-710 Vol. 3 (2022):
- burst factor at least 1.5;
- proof at (1 + burst factor)/2 x MEOP, or 1.5 x MEOP when the burst factor is 2 or more, held 5 minutes;
- NDE and proof of every flight unit, and a leak test at operating pressure;
- a fatigue life factor of 4;
- qualification: one vessel taken straight to burst, and a second cycled before its burst test, either at
  1.5 x MEOP for 2 lifetimes or at MEOP for 4 lifetimes (at least 50 cycles).

GEVS (GSFC-STD-7000B) makes 14.1 Grms the generalized random-vibration level for qualification and protoflight of
components up to 22.7 kg on expendable launch vehicles. Qualification runs 2 minutes per axis and protoflight
1 minute; acceptance is at 10.0 Grms. GEVS asks no thermal cycling of a static propulsion tank, but SDL ran 12
cycles anyway.

**Reduced and full routes.** SDL's point design is already the reduced route. The A- and B-basis columns show what
a statistically based Ti-6Al-4V database would add. The nearest public cost for one is JMADD: about $4.2M over four
years for Ti-6Al-4V on one machine model (see [Costs](#costs-and-durations-how-the-estimates-are-made)).

<!-- BEGIN generated: specimens P2-tank -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| P2-M01 | Powder lot acceptance (Ti-6Al-4V grade 5; SDL used a 53/20 um grade 5 powder; oxygen is the watch item) | spec acceptance | 3 powder lots | n/a | n/a | n/a | BYU + outside |
| P2-M02 | Room-temperature tensile: 24 E8 (Z, XY, 45 deg; machined and as-printed) + 6 rectangular net-shape | point design (SDL) | 30 specimens | 300 | 90 | 30 | BYU + outside |
| P2-M03 | Low-cycle fatigue, strain controlled, R = 0.1, machined and as-printed Z (pressure cycles drive it) | point design (SDL) | 12 specimens | 48 | 24 | 12 | BYU + outside |
| P2-M04 | High-cycle fatigue, stress controlled, R = 0.1, machined and as-printed (random vibration drives it) | point design (SDL) | 12 specimens | 48 | 24 | 12 | BYU + outside |
| P2-M05 | Fracture toughness, EDM-notched printed specimens (SDL: KIc 53.6 ksi-in^0.5, used in NASGRO) | point design (SDL) | 2 specimens | n/a | n/a | 2 | outside |
| P2-M09 | Fatigue crack growth rate, C(T), full da/dN curve to threshold (SDL: dKth 2.9 ksi-in^0.5) | point design (SDL) | 6 specimens | n/a | n/a | 6 | outside |
| P2-M06 | Chemistry: O, N, H, C and elements | point design (SDL) | 1 sample | n/a | n/a | n/a | BYU + outside |
| P2-M07 | Density (and a metallographic section from the same blank) | point design (SDL) | 1 specimen | n/a | n/a | n/a | BYU |
| P2-M10 | Thin-wall specimens: printed wall thickness and soundness at the 0.125 in wall and the vanes | point design (SDL) | 4 specimens | n/a | n/a | n/a | BYU |
| P2-M08 | Propellant compatibility (only for a green monopropellant; hydrazine has Ti-6Al-4V heritage) | if needed | 6 coupons | n/a | n/a | n/a | outside |
<!-- END generated: specimens P2-tank -->

<!-- BEGIN generated: drivers P2-tank -->
**Mid case: 360 days and $725k** (low 178 days and $258k; high 542 days and $1.2M). Gates in the mid case: G1 day 18, G2 day 175, G3 day 218, G4 day 285, G5 day 360. Largest costs: P2-T10 range-safety and qualification data package ($140k, 19%); P2-P04 CT technique qualification and flaw-detection... ($120k, 17%); P2-T01 build test tanks ($100k, 14%).

![Gantt chart of P2-tank](figures/gantt_P2-tank.png)
<!-- END generated: drivers P2-tank -->

### `P3-fuelnozzle`: GE LEAP fuel nozzle tip (CoCr), printed as the Delavan exit end

**The real part.** GE's LEAP fuel nozzle tip replaced 20 welded parts with one printed cobalt-chrome piece:
25% lighter and five times more durable, by GE's account, with 18 or 19 nozzles per engine. It was certified with the
LEAP-1A engine type certificate (joint EASA and FAA, 20 November 2015), after 34 test engines ran more than 6,500 h
and 13,450 cycles. GE notes that every new machine has to be calibrated to the material, and that the procedure is
repeated each time a machine is added. Nozzle-level test counts, allowables and FAA issue papers are not public.
The catalog geometry is grade D, so the Delavan nozzle tip's exit end is the print proxy.

**Planned route: 14 CFR Part 33 with FAA AC 33.15-3** (*Powder Bed Fusion Additive Manufacturing Process for
Aircraft Engine Parts*, June 2023).
- **Part 33:**
  - 33.15: materials established by experience or tests, to approved specifications.
  - 33.64, pressurized static parts:
    - proof at the greatest of 1.1 x the maximum working pressure, 1.33 x the normal working pressure, or normal
      + 5 psi, held 1 minute;
    - burst at the greatest of 1.15 x the maximum possible pressure, 1.5 x the maximum working pressure, or
      maximum possible + 5 psi;
    - both with minimum properties representative of the material *and* the process, at temperature, and with the
      worst geometry the type design allows.
  - 33.87: an endurance test of at least 150 h (a 6-h sequence run 25 times).
  - 33.90: the initial maintenance inspection test.
  - 33.91: component tests where the endurance test is not enough.
- **AC 33.15-3 gives no specimen counts.** It asks for:
  - specimens spread over builds, plate locations, orientations, heights, thicknesses and powder lots;
  - design minimums per MMPDS "with the same rigor" as conventional materials;
  - debits for thermal exposure and part features;
  - properties shown at the powder reuse limit;
  - frozen key process variables, where a change means requalification;
  - a separate process validation on each machine;
  - periodic destructive sampling at a frequency set by SPC;
  - record data from ISO/IEC 17025 or Nadcap labs.

  Life-limited parts are outside its scope, and a nozzle tip is not one. Because the AC points to MMPDS, the
  planned counts use MMPDS Volume II's C-basis (T99) sampling: 100 per orientation from 10 powder heats, 20 lots,
  5 machines and 20 builds.

**Scope, as for `P1`.** The matrix counts the part's own tests: proof, flow, burst and vibration of the tips, the
combustor rig and the coking rig, and the FAA's compliance findings on them (P3-T10). The engine-level tests of
33.87 and 33.90 belong to the engine program and are not counted, just as P1's engine-level hot fire is not
([Engine-level tests](#engine-level-tests-p1-and-p3)).

**Reduced route.** A change to an existing type design, with component tests carrying the substantiation and an
S-basis-size coupon set (30 per property from 3 heats, 3 lots, 3 machines and 3 builds). The precedent is the
GE90-94B T25 sensor housing. It is also cobalt-chrome and was the first printed part FAA-certified in a GE
commercial engine: final design in October 2014, certification in February 2015, retrofit to more than 400 engines.

**Where the money goes.** The two rigs are almost half of it: the combustor rig ($850k in the mid case, priced from
NASA Glenn's full-annular campaign) and the coking rig ($350k). Validating the process on five machines comes next
(machine qualification, builds, heat treatment and the CT technique, about $540k), then the material tests at MMPDS
Volume II C-basis scale (about $400k). Up to commit `a92010e` the matrix also counted a notional share of the engine
tests (row P3-T09, $2M-$20M), which put P3 at $13.6M in the mid case. It is now outside the totals, as P1's
engine-level campaign always was ([Engine-level tests](#engine-level-tests-p1-and-p3)).

<!-- BEGIN generated: specimens P3-fuelnozzle -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| P3-M01 | Powder lot acceptance (Co-28Cr-6Mo), 10 powder heats | MMPDS Volume II C-basis scale | 10 powder lots | n/a | n/a | n/a | BYU + outside |
| P3-M02 | Room-temperature tensile, XY, Z and 45 deg (design minimums with MMPDS rigor) | C-basis (T99/95), OEM type design | 300 specimens | 300 | 90 | 30 | BYU + outside |
| P3-M03 | Elevated-temperature tensile at two temperatures (about 650 and 870 C) | indirect (ratio to RT) | 40 specimens | 40 | 40 | 12 | outside |
| P3-M04 | Low-cycle fatigue at temperature (thermal cycling of the tip) | design allowables (E739) | 48 specimens | 96 | 48 | 24 | outside |
| P3-M05 | High-cycle fatigue at temperature, machined and as-built internal surface | design allowables (E739) | 48 specimens | 96 | 48 | 24 | BYU + outside |
| P3-M06 | Creep and stress rupture | design curves | 18 specimens | n/a | n/a | n/a | outside |
| P3-M07 | Cyclic oxidation and hot corrosion | screening | 6 coupons | n/a | n/a | n/a | outside |
| P3-M08 | Chemistry, density and microstructure of printed CoCr | process control | 12 specimens | n/a | n/a | n/a | BYU + outside |
| P3-M09 | Debits for thermal exposure and part features: thin-wall and as-built-surface coupons after aging | debits on the baseline | 36 specimens | n/a | n/a | n/a | outside |
<!-- END generated: specimens P3-fuelnozzle -->

<!-- BEGIN generated: drivers P3-fuelnozzle -->
**Mid case: 525 days and $2.6M** (low 275 days and $870k; high 775 days and $4.3M). Gates in the mid case: G1 day 28, G2 day 235, G3 day 275, G4 day 405, G5 day 525. Largest costs: P3-T07 combustor rig ($850k, 33%); P3-T08 fuel coking and thermal cycling durability rig ($350k, 14%); P3-P01 machine qualification and a separate process... ($188k, 7%).

![Gantt chart of P3-fuelnozzle](figures/gantt_P3-fuelnozzle.png)
<!-- END generated: drivers P3-fuelnozzle -->

### `P4-pylonbracket`: Arconic A350 XWB pylon bracket (Ti-6Al-4V)

**The real part.** In September 2017 Airbus installed the first printed titanium bracket on a series-production
A350 XWB, "part of the aircraft pylon, the junction section between wings and engines". Arconic printed it in
Austin, Texas, and called it "a significant step forward in the qualification of more complex 3D printed parts for
production aircraft". Neither release gives the qualification route, the part's classification or any test data.
Trade press called the bracket non-load-bearing, but neither release says so.

**Planned route: CS-25 / 14 CFR Part 25 and EASA CM-S-008 Issue 04** (3 September 2025).
- **Part 25:**
  - 25.603: materials suitable and to approved specifications.
  - 25.605(b): "each new aircraft fabrication method must be substantiated by a test program".
  - 25.613: design values at 99/95 (A-basis) for a single load path and 90/95 (B-basis) for redundant structure.
  - 25.619: special factors where manufacturing makes strength uncertain.
  - 25.303 and 25.305: ultimate load is 1.5 x limit, held for 3 s without failure.
  - 25.571: damage tolerance, if the bracket is a principal structural element.
- **25.621 casting factors**, which the FAA's 2017 AM roadmap named as the model for AM "special factors":
  - a critical casting with a factor of 1.25 needs 3 castings static tested, and with 1.5 it needs 1;
  - the static-test count here (3 articles) follows that pattern.
- **CM-S-008:**
  - Classes A to D, taken from ASTM F3572-22.
  - EASA's policy so far covers early engagement and Class C and D parts only.
  - For those, S-basis values (MMPDS or CMH-17) can support a "simplified" means of compliance, with point-design
    tests.
  - Machine and process qualification need "statistical relevance over multiple builds".
- **AC 20-107B's building block** (coupons, elements, details, components) is the analog the FAA uses; AC 33.15-3
  reuses its wording.

**Counts.** Planned: **B-basis**, 30 per orientation from 3 powder lots and 5 builds. A-basis for a single load path:
100 per orientation. **Reduced: S-basis**, 30 in all from 3 lots and 3 builds, if Airbus classed the bracket C or D.

<!-- BEGIN generated: specimens P4-pylonbracket -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| P4-M01 | Powder lot acceptance | spec acceptance | 3 powder lots | n/a | n/a | n/a | BYU + outside |
| P4-M02 | Room-temperature tensile, XY, Z and 45 deg | B-basis | 90 specimens | 300 | 90 | 30 | BYU + outside |
| P4-M03 | Compression, bearing and shear (indirect) | indirect (ratio to tensile) | 30 specimens | 60 | 60 | 30 | BYU + outside |
| P4-M04 | High-cycle fatigue S-N, machined and as-built, XY and Z | design allowables (E739) | 48 specimens | 96 | 48 | 24 | BYU + outside |
| P4-M05 | Fracture toughness and crack growth (only if 25.571 damage tolerance applies) | if needed | 12 specimens | n/a | n/a | 12 | outside |
| P4-M06 | Chemistry, density and microstructure | process control | 12 specimens | n/a | n/a | n/a | BYU + outside |
<!-- END generated: specimens P4-pylonbracket -->

<!-- BEGIN generated: drivers P4-pylonbracket -->
**Mid case: 319 days and $482k** (low 157 days and $120k; high 481 days and $843k). Gates in the mid case: G1 day 18, G2 day 140, G3 day 185, G4 day 244, G5 day 319. Largest costs: P4-T07 compliance review (CS 25.603, 25.605, 25.613 ($140k, 29%); P4-M04 high-cycle fatigue S-N ($52k, 11%); P4-P01 machine qualification and supplier approval ($50k, 10%).

![Gantt chart of P4-pylonbracket](figures/gantt_P4-pylonbracket.png)
<!-- END generated: drivers P4-pylonbracket -->

### `P5-kickbracket`: F-22 cockpit kick-panel bracket (titanium, replacing aluminum)

**The real part.**
- In December 2018 the 574th Aircraft Maintenance Squadron installed a titanium powder-bed bracket in the cockpit
  kick panel of an operational F-22, during depot maintenance at Hill AFB.
- It replaced a corrosion-prone aluminum part that is replaced 80% of the time in maintenance.
- Testing reported: drawing changes and "stress testing", on a part chosen because it is secondary and lightly
  loaded.
- The part was to be monitored in service and inspected when the aircraft returned to Hill; if validated, it would
  go on every F-22 during maintenance. A bracket can be delivered "as quickly as three days".
- How long the approval took, who printed the part and its classification are not public.

**Planned route: the USAF substitution of a new material and process on a certified weapon system.**
- *DoDI 5000.93* (2021) asks for risk-informed qualification but sets no categories or counts.
- *AWB-1015* (2015) sets the path, with no durations given:
  1. The weapon system's chief engineer assesses the airworthiness impact.
  2. AFLCMC/EZP and a Change Evaluation Team (AFLCMC and AFRL) evaluate the change with EZ-SB-13-001.
  3. An airworthiness plan and a business case follow.
  4. The qualification program is approved per weapon system.
- *EZ-SB-13-001A* (2019):
  - **Classes and risk.** Parts are critical, semi-critical or non-critical (normal controls). Any AM substitution
    rates as high risk.
  - **Static data.** Critical and semi-critical parts need A- or B-basis data, as the chief engineer decides; S-basis
    may serve a non-critical part.
  - **Fatigue equivalence.** 9 tests at each of 3 stress levels and 2 R ratios, 54 in all, or at least 5 per
    combination when 9 is impractical. It passes when mean and R90 life exceed 80% of the baseline in 5 of the 6
    combinations.
  - **Crack growth.** At least 3 replicates per condition.
  - **Inspection.** Volumetric NDI on every critical and semi-critical AM part.
  - **Precedent.** An AM titanium pylon rib for the F-15 cost about 3 times the aluminum part, and production stopped
    after about 15.
- *EZ-SB-19-01* (2019):
  - Durability applies to all four part classes; damage tolerance only to fracture-critical parts.
  - Initial flaw for a normal-controls part's durability analysis: 0.01 in.
  - Process control by dissecting production parts or by validated in-process monitoring.
  - Start with normal-controls parts, then durability-critical, then fracture-critical.
- *MIL-STD-1530D* (structural integrity program, part classes) and *MIL-HDBK-516C* (A-basis for critical parts,
  B-basis otherwise) frame the rest.

**Counts.** Planned, for a normal-controls part:
- S-basis tensile, 30 from 3 lots;
- the reduced fatigue equivalence, 30;
- 6 crack-growth tests for the durability analysis;
- 3 static tests, CT and a fit check;
- the in-service evaluation.

Reduced: a point design with 10 witness coupons if the part-level static test carries the substantiation, which is
closest to what was reported for the real part.

**Why it takes years.** The long bar is the in-service evaluation: the part flies until the aircraft's next depot
visit, taken here as 1 to 6 years (an estimate; the F-22 depot interval is not cited here). Everything up to the
trial installation takes well under a year.

<!-- BEGIN generated: specimens P5-kickbracket -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| P5-M01 | Powder lot certification review and check test | S-basis (3 lots) | 3 powder lots | n/a | n/a | n/a | BYU + outside |
| P5-M02 | Room-temperature tensile, XY and Z, against the aluminum part's design values | S-basis | 30 specimens | 200 | 60 | 10 | BYU + outside |
| P5-M03 | Fatigue equivalence to the baseline (5 per combination: 3 stress levels x 2 R ratios) | fatigue equivalence (reduced) | 30 specimens | 54 | 30 | 12 | BYU + outside |
| P5-M05 | Fatigue crack growth for the durability analysis (0.01 in initial flaw) | durability analysis | 6 specimens | n/a | n/a | n/a | outside |
| P5-M04 | Chemistry, density and microstructure | process control | 6 specimens | n/a | n/a | n/a | BYU + outside |
<!-- END generated: specimens P5-kickbracket -->

<!-- BEGIN generated: drivers P5-kickbracket -->
**Mid case: 1,595 days and $290k** (low 510 days and $83k; high 2,680 days and $497k). Gates in the mid case: G1 day 18, G2 day 122, G3 day 182, G4 day 182, G5 day 1,595. Largest costs: P5-T04 engineering authority approval of the AM spare ($48k, 16%); P5-P01 depot machine and process qualification ($38k, 13%); P5-M03 fatigue equivalence to the baseline ($32k, 11%).

![Gantt chart of P5-kickbracket](figures/gantt_P5-kickbracket.png)
<!-- END generated: drivers P5-kickbracket -->

### `P6-horn`: PolarCube 118.75 GHz corrugated feed horn (AlSi10Mg)

**The real part.** The feed horn of the PolarCube CubeSat's 118.75 GHz radiometer, printed in AlSi10Mg. NIST measured
its gain at 20.32 dB (plus or minus 0.5 dB) and its aperture at 13.98 mm against 13.91 mm designed. It is the
aluminum part of the six, and the one FT-1 can print, since AlSi10Mg is FT-1's first powder.

**Planned route: NASA-STD-6030 Class C**, which 6030's Appendix B (guidance for uncrewed missions) allows for a
non-safety part on a Class D (CubeSat) mission. Fracture control is not relaxed by mission class, but a feed horn is
not fracture critical.
- **What Class C asks.**
  - a QMP-C of 6 tensile coupons;
  - 2 tensile witness coupons per production build;
  - no NDE requirement and no pre-production article;
  - no MPS or statistical allowables: typical properties go through a materials usage agreement or the part
    production plan.
- **The European equivalent: ECSS-Q-ST-70-80C class 3** (non-critical, non-structural, contained).
  - Machine and process pre-verification: 9 tensile, 3 density and 3 metallography specimens, not repeated for a
    machine of the same model with a valid procedure.
  - Qualification: one full-height blank with 3 sections, or 3 tensile.
  - Every production build: 3 tensile or one blank.
- **Environments: GEVS protoflight.** Random vibration at 14.1 Grms for 1 minute per axis, and thermal vacuum with
  10 C margins beyond the predicted temperatures.
- **The RF tests are the real acceptance:** return loss, and gain and patterns at 118.75 GHz.

**BYU's share is largest here.**
- At BYU: FT-1 prints the horn and its tensile bars (on the build modules of
  [PR 562](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/562)); BYU frames test the bars; BYU
  metallography and ICP-MS cover density and chemistry; the Keyence measures roughness.
- Elsewhere: CT on the University of Utah's Versa 620; the millimeter-wave range, vibration and thermal vacuum go
  outside.

**Tie to [issue 480](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/480)
([PR 481](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/481)).** There the lab atomizes a 319-type
Al-Si-Cu alloy for an outside academic group. Printed in place of AlSi10Mg, it would need its own powder acceptance
and QMP-C. Class C asks for no allowables, so the alloy change costs a few tensile bars and builds, not a database.

<!-- BEGIN generated: specimens P6-horn -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| P6-M01 | Powder lot acceptance (AlSi10Mg; or 319-type Al-Si-Cu, issue 480) | spec acceptance | 1 powder lot | n/a | n/a | n/a | BYU + outside |
| P6-M02 | Room-temperature tensile (sub-size E8), XY and Z, against ASTM F3318 minimums | typical properties (Class C) | 12 specimens | 200 | 60 | 6 | BYU + outside |
| P6-M03 | Density, porosity and microstructure | process control | 6 specimens | n/a | n/a | n/a | BYU |
| P6-M04 | Chemistry (Si, Mg, Fe) of printed material | spec acceptance | 3 samples | n/a | n/a | n/a | BYU |
<!-- END generated: specimens P6-horn -->

<!-- BEGIN generated: drivers P6-horn -->
**Mid case: 184 days and $120k** (low 75 days and $51k; high 292 days and $188k). Gates in the mid case: G1 day 12, G2 day 45, G3 day 56, G4 day 156, G5 day 184. Largest costs: P6-T07 thermal vacuum cycling at protoflight margins ($34k, 28%); P6-T06 random vibration at protoflight level ($19k, 16%); P6-T09 mission M&P and AM control plan sign-off ($18k, 15%).

![Gantt chart of P6-horn](figures/gantt_P6-horn.png)
<!-- END generated: drivers P6-horn -->

## Material specifications and test methods (ASTM F42 / ISO TC 261 and SAE AMS)

The routes above say how many specimens are needed and why. The material specifications and test methods say what
each specimen must meet and how to test it. They appear in the matrix's `standard` column:

- **Material specifications for the printed alloys:**
  - ASTM F3056 and SAE AMS 7000/7001 for Inconel 625;
  - ASTM F2924 and F3001 (and F3302) for Ti-6Al-4V;
  - ASTM F3213 for cobalt-chrome;
  - ASTM F3318 for AlSi10Mg.
- **Powder and process:** ISO/ASTM 52907 (powder), SAE AMS 7002 (powder production) and AMS 7003 (the LPBF process).
- **Machines and post-processing:** ISO/ASTM 52941 and SAE AMS 7032 (machine acceptance and qualification),
  ISO/ASTM 52902 (test artifacts), ISO/ASTM 52904 (process practice for critical metal parts) and ASTM F3301
  (heat treatment).
- **Test methods:**
  - mechanical: E8/E8M and E21 (tensile); E466 and E606 (fatigue); E399, E1820 and E647 (fracture); E139 (creep);
    E9, E238 and B769 (compression, bearing and shear);
  - chemistry: E1019, E1409, E1447, E2371;
  - powder and density: B212, B213, B311, B527, B822;
  - metallography and CT: E1245, E112, E1570, E1695;
  - leak testing: E499, E1603.

## Specimen counts: what each framework asks for

Every material test in the matrix carries four counts:
- the planned route's count;
- what a full A-basis program would need;
- what a full B-basis program would need;
- what the reduced route named in the row needs.

The frameworks behind them:

| Framework | A-basis or T99 | B-basis or T90 | S-basis, reduced and equivalence routes | Source |
|---|---|---|---|---|
| **MMPDS** ch. 9, Table 9.2.4 (Volume I) | 100 or more when a distribution fits, or 299 distribution-free; 10 or more heats or lots | Computed from the same 100 or more (MMPDS publishes B only with A); distribution-free T90 needs 29 | S-basis: 30 from 3 heats or lots. Derived (ratio) properties: at least 10 paired measurements from 10 lots and 3 heats. KIc: 30 from 3 heats and 10 lots. Fatigue: 6 tests per R ratio at 3 R ratios. | [MMPDS-01](https://everyspec.com/FAA/FAA-General/DOT-FAA-AR-MMPDS-01-JAN2003_24102/) (2003, the public edition) |
| **MMPDS Volume II** (AM). Counts are samples / heats / lots / machines / builds | C-basis (T99): 100 / 10 / 20 / 5 / 20; distribution-free: 299 / 10 / 20 / 5 / 20 | D-basis (T90): 100 / 10 / 10 / 5 / 10 | S-basis: 30 / 3 / 3 / 3 / 3. Indirect: 20 plus 20 reference, 10 / 10 / 5 / 10. KIc: 30 / 3 / 10 / 3 / 10. | [MMPDS secretariat to the NRC, 2023](https://www.nrc.gov/docs/ML2332/ML23324A253.pdf) |
| **NASA-STD-6030** (spaceflight AM) | Lot-mature MPS (Table 18): 5 powder lots and 10 build and heat-treat lots for tensile and fatigue, 3 and 5 for the rest. Tensile T99/95 from 100 or more; secondary properties from 20 or more; fatigue 10 or more per curve | (no B-basis) | QMP minimums (Table 13, Class A / B / C): tensile 15 / 15 / 6; restart tensile 5 / 5 / -; HCF 10 / 5 / -; LCF 5 / 5 / -; restart fatigue 5 / 5 / -; KIc 3 / 0 / -; elevated or low temperature tensile 6 / 3 / -. Registering to an existing MPS needs only these (Table 17). Witness per build (Table 5): 6 tensile for Classes A and B, 2 for C. Minimum CoV (Table 21): 5% up to 30 specimens, 3.5% at 100 to 299. | [NASA-STD-6030](https://standards.nasa.gov/system/files/tmp/2021-04-21%20NASA-STD-6030-REVALIDATED%204-3-2026.pdf) |
| **CMH-17 / DOT/FAA/AR-03/19** (composites; the batch template the FAA and NCAMP borrow for AM) | Robust sampling: 5 batches x 11 = 55 | Reduced sampling: 3 batches x 6 = 18 (B only) | Equivalency: 1 batch x 8 per condition. NCAMP puts equivalency at about 10-15% of the cost of a new qualification. | [AR-03/19](https://www.abbottaerospace.com/?p=17011); [NCAMP NSP 100](https://wichita.edu/industry_and_defense/NIAR/Research/nsp100-sop.php) |
| **ECSS-Q-ST-70-80C** (ESA, 2021) | - | - | Machine and process pre-verification: at least 9 tensile (x or y, and z), 3 density, 3 metallography. Classes 1.1, 1.2 and 2: tensile from at least 2 builds x 10 (20 or more) in the weakest direction; 6 metallographic sections; fatigue 12 from one build, or 24 from two at 4 or more load levels for fatigue-critical parts, with CT of the fatigue specimens. Class 3: one full-height blank with 3 sections, or 3 tensile. Each production build: 3 tensile plus 1 or 2 full-height blanks and a powder sample (class 3: 3 tensile or one blank). | [ECSS-Q-ST-70-80C](https://ecss.nl/wp-content/uploads/2021/08/ECSS-Q-ST-70-80C(30July2021).pdf), Tables 7-1, 7-2, 8-1 |
| **EZ-SB-13-001A** (USAF substitution) | A- or B-basis for critical and semi-critical parts, per MMPDS Table 9.2.4 | | S-basis may serve a non-critical part. Fatigue equivalence: 54 tests (9 x 3 stress levels x 2 R ratios), at least 5 per combination. Crack growth: at least 3 per condition. | [EZ-SB-13-001A](https://daytonaero.com/_files/ugd/742fa6_668f1ebfa63f4a7eb4c280d9e035353e.pdf) |
| **MASAAG Paper 124** (UK military aviation, 2022) | 100 or more for a direct A value; 299 by order statistics | 29 by order statistics; an interim B value from 30 | Def Stan 00-970 fallback: the mean of at least 15 coupons, with at least 5 from each source and 3 batches | [MASAAG 124](https://assets.publishing.service.gov.uk/media/6380b093d3bf7f153eedbe8e/MASAAG_Paper_124.pdf) |
| **FAA AC 33.15-3** (engines) | none given: MMPDS "with the same rigor" | | Component testing plus statistics is an accepted alternative | [AC 33.15-3](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_33.15-3.pdf) |
| **ASTM E739** (fatigue) | | | Per S-N curve: 6-12 for exploratory and R&D work, 12-24 for design allowables and reliability data | ASTM E739 |
| **SDL's point design** (`P2-tank`) | | | 68 coupons: 30 tensile, 12 LCF, 12 HCF, 2 KIc, 6 da/dN, 1 density, 1 chemistry, 4 thin wall | SDL/25-3921 |

**How the matrix applies them.**

| Column | Count | Basis |
|---|---|---|
| A | 100 per orientation | MMPDS direct computation, the NASA-STD-6030 minimum, and JMADD's reading of MMPDS ("100 specimens in each orientation") |
| B | 30 per orientation | the distribution-free T90/95 minimum of 29, rounded up. It equals the S-basis count. MMPDS's own B-basis values come from the same 100 as A. |
| Reduced | named in each row | QMP registration, equivalence, S-basis or a point design |

Fatigue rows use the counts of the framework that governs the part: NASA-STD-6030 asks for 10 per curve, and
EZ-SB-13-001A for 54 tests. Where none applies, they use ASTM E739's replication levels (24, 12 and 6 per curve),
since A- and B-basis are not defined for S-N curves. MMPDS is now published yearly (MMPDS-2026), and its 2025 and
2026 editions revised chapter 9, so check the counts against the current handbook before a proposal quotes them.

**Two claims in the Edison answer that the standards do not support.** The answer in [`edison/`](edison/) is useful
for program costs and timelines, but two of its specimen claims fail against the primary documents:
- It cites a "NASA-HDBK-6030" that cuts a test campaign "from 30 to 6 specimens per condition" for small uncrewed
  spacecraft. No NASA-HDBK-6030 exists, and NASA-STD-6030 has no mass or mission-length threshold. The AM handbook that does exist,
  [NASA-HDBK-5026](https://standards.nasa.gov/sites/default/files/standards/NASA/Baseline/0/NASA-HDBK-5026-Final-8-12-2024.pdf)
  (2024, strength, fatigue and fracture control of AM hardware), has no such reduced campaign either.
  NASA-STD-6030's own reduced counts are the QMP tables above; Class C's 6-coupon QMP is probably where the "6" came
  from.
- It says ECSS-Q-ST-70-80C needs "6 per condition x 3 orientations x 3 campaigns = 54" specimens. The standard says
  no such thing: its counts are in the ECSS row above.

## Costs and durations: how the estimates are made

- **Unit rates.** Most rows are `count x unit rate` (+ a fixed part for fixtures or setup), with the unit rates in
  [`rates.csv`](rates.csv). Each rate's `basis` column gives its public sources: university rate sheets, commercial
  list prices, the Hawaii Space Flight Laboratory's posted rates, and the dollar values of NASA reimbursable Space
  Act Agreements. Where nothing public exists, the rate says so and is a labeled estimate. That covers per-part
  proof, burst and leak tests, cryogenic tensile, LPBF build time and HIP runs. A row's `estimate_method` names the
  rate it used.
- **BYU and outside.** For `BYU+outside` rows the low cost is BYU's (internal rates, student labor), and the high
  cost is an accredited lab's.
- **Rows priced as a whole.** Machine qualification, finishing trials and reviews are each priced as a whole, with
  the reasoning in `estimate_method`.
- **Durations** are lab queue plus run time, by judgment. Published anchors:
  - Measurlabs quotes two weeks for tensile.
  - Commercial fatigue programs take 4 to 12 weeks.
  - Element completes standard vibration tests in 1 to 2 weeks.
  - The Hawaii HSFL books vibration for about 1 week and thermal vacuum for about 2.
  - MSFC's Test Stand 115 agreement runs about 20 weeks from signing to the end of hot fire.
  - The Glenn combustor rig wants the test plan 6 weeks ahead.
  - Hardware deliveries are not on the critical path unless a row says so.

**Cross-checks against whole programs** (published figures; none of them is a partner's quote):

| Program | What it cost and how long it took | Source |
|---|---|---|
| JMADD: Ti-6Al-4V allowables on the EOS M290 for MMPDS | $4.24M, Oct 2020 to Oct 2024. 1,029 tension, 501 compression, 508 shear, 397 bearing, 395 fracture toughness and 412 fatigue specimens across 5 machines | [NIAR, SAMPE 2025](https://www.wichita.edu/industry_and_defense/NIAR/Documents/JMADD_and_JMADX-SAMPE_2025_v2.pdf) |
| Norsk Titanium, 787 parts (Ti-6Al-4V, wire DED) | 2,000 specimens for $700,000 (about $350 each), about 10 months for the 2017 fittings | [Aerospace America, 2018](https://aerospaceamerica.aiaa.org/departments/making-3d-printed-parts-for-boeing-787s/) |
| One Ti-6Al-4V part on one machine | about $500,000 and 6 months or more | [NPS SYM-AM-26-149, 2026](https://dair.nps.edu/bitstream/123456789/5593/1/SYM-AM-26-149.pdf) |
| One material characterized across temperature | more than $500,000, and more than $1M for exotic alloys | [Quality Magazine, 2022](https://www.qualitymag.com/articles/96823-quality-in-additive-manufacturing) |
| SDL's tank, once qualified | under $60,000 per tank, in under 16 weeks | SDL/25-3921 |
| MSFC Test Stand 115 hot fire of a partner's printed hardware | $71,174, about 20 weeks from signing | [SAA8-2339939](https://www.nasa.gov/wp-content/uploads/static/saa/domestic/39939_39939_SAA8-2339939_eSign_Final.pdf) |
| NASA Glenn full-annular combustor rig campaign | $900,336, later $1,370,473 | [SAA3-1675](https://www.nasa.gov/saa/domestic/32093_SAA3-1675.pdf) |

The matrix's totals sit inside these ranges. `P2-tank` and `P4-pylonbracket` come close to the NPS figure for one
titanium part on one machine. `P1-injector` is higher because Class A1 asks for a lot-mature property set, special
NDE and hot fire. `P3-fuelnozzle` is higher again, mostly because of its two rigs, and a full MMPDS database like
JMADD's would add about $4M to any of them. Neither engine part counts engine-level tests
([Engine-level tests](#engine-level-tests-p1-and-p3)).

## Engine-level tests (P1 and P3)

Two of the six parts go into engines: the injector (`P1`) and the fuel nozzle tip (`P3`). For both, the matrix
stops at the part's own tests and the certifying authority's findings on them. The engine-level campaign that
follows belongs to the engine program, and neither part's totals include it. Up to commit `a92010e`, `P3` carried a
notional share of it and `P1` did not; consistency check C9 of the issue 568 synthesis
([PR 629](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/629)) found the mismatch, and `P3` is now
scoped as `P1` is.

| Part | Last part-level tests in the matrix | Engine-level tests left to the engine program | What a real engine program ran | The part's share (not in the totals) |
|---|---|---|---|---|
| `P1-injector` | hot fire of two units (P1-T07), qualification pressure test (P1-T11), qualification review (P1-T09) | NASA-STD-5012C qualification hot fire to twice the service life on 6 engines for a pump-fed engine (at least 1 for a pressure-fed one); acceptance hot fire of every engine | no public program figure found | not estimated |
| `P3-fuelnozzle` | burst (P3-T11), vibration (P3-T06), combustor rig (P3-T07), coking rig (P3-T08), FAA compliance findings (P3-T10) | 14 CFR 33.87 150-h endurance test (a 6-h sequence run 25 times), 33.90 initial maintenance inspection test, teardown | LEAP-1A type certificate: 34 engines, more than 6,500 h and 13,450 cycles; GE9X: 9 engines, about 5,000 h and 8,000 cycles | a notional $2M-$20M and 120-365 days (`R-ENGINE` in [`rates.csv`](rates.csv)); no public figure separates a nozzle's share |

With that notional share added back, `P3` would take 395 / 768 / 1,140 days and cost $2.9M / $13.6M / $24.3M (low /
mid / high), against 275 / 525 / 775 days and $870k / $2.6M / $4.3M without it. A new nozzle in an existing engine
may need much less engine testing than a new engine's type certificate: the GE90 T25 housing went through as a change
to the type design in about four months.

## Alternates considered

The hand-off allowed three swaps if the data argued for them. None is made, and all five threads keep the same six
IDs.

- **`P2-tank` against the Bradford Comet bracket: keep the tank.** Its qualification is the most completely
  published in the catalog: coupon plan, test sequence and results, standards, and classification. The Comet
  bracket is "tested to NASA standards" on more than 25 flown units, but its test record is not public.
- **`P3-fuelnozzle` against the GE90-94B T25 sensor housing: keep the nozzle tip.**
  - The T25 housing is the cleaner regulatory precedent: the first printed part FAA-certified in a GE commercial
    engine (February 2015), retrofitted to more than 400 engines. It is used here as the precedent for the reduced
    route.
  - But its test record is no more public than the nozzle's, both are cobalt-chrome LPBF parts under Part 33 and
    AC 33.15-3, and the nozzle is the market family thread 1 sizes.
- **`P6-horn` against the Trident II D5 connector backshell: keep the horn.**
  - The backshell flew first and fits FT-1 full size, but its route runs through the Navy's Strategic Systems
    Programs and is not public.
  - The horn's route is public (GEVS, and the NASA-STD-6030 or ECSS-Q-ST-70-80C classes), NIST published its RF
    measurements, and it ties to FT-1's AlSi10Mg and to the 319-type alloy of issue 480.

## Limits

- **Estimates, not quotes.** Unit rates are public list prices or agreement values where they exist and labeled
  estimates elsewhere (`rates.csv` says which). No partner's quote or rate is used.
- **Unlimited lab capacity and no waiting for money.** Real programs serialize tests that share a frame, a furnace
  or a test stand, and wait on contracts and purchase orders. Both push the calendar toward the high case or beyond.
- **No failures.** A failed test repeats its duration (and often a build and its post-processing) on the critical
  path. First AM qualifications rarely pass every gate the first time.
- **One part number, one machine (except `P3`), one powder supplier.** A second machine or powder source needs its
  own machine qualification and an equivalence check against the first; that check is what the reduced counts are.
- **No engine-level tests.** The injector's and the nozzle tip's engine-level campaigns belong to the engine program
  and are not in the totals ([Engine-level tests](#engine-level-tests-p1-and-p3)).
- **Some rows are only needed in some cases**: hydrogen and LOX compatibility, the brackets' damage-tolerance
  coupons, the kick bracket's durability test. They are in the totals, and a program that shows it does not need
  them saves their cost.
- **Classifications are this thread's reading.** The real `P3`, `P4` and `P5` classifications are not public; the
  rows say which class was assumed and what the next class up would add.
- **Review rows** carry the hours to write the engineering and data package, at loaded rates. The certifying
  authority's own time is not billed and is not included.
- **Standards versions.** NASA standards were read in their 2026 revalidated forms, the eCFR as of 2026-12-15, CM-S-008
  Issue 04, ECSS-Q-ST-70-80C (2021), and the public MMPDS-01 text plus the 2023 MMPDS Volume II slides.
  The EZ-SB bulletins and AWB-1015 are Distribution A PDFs read from a third-party host. Not read:
  - the current MMPDS chapter 9;
  - AIAA S-080's text (paywalled);
  - the A350 bracket's and the LEAP nozzle's certification records (not public).

## Sources

[`sources.csv`](sources.csv) lists every source key used in the matrix with its title and link, and
[`rates.csv`](rates.csv) gives the public basis of every unit rate. The primary documents behind this README:

- **NASA:** NASA-STD-6030, 6033, 5012C, 5019A, 5009C and GSFC-STD-7000B (all on
  [standards.nasa.gov](https://standards.nasa.gov/)).
- **Range safety:** SSCMAN 91-710 Vol. 3.
- **FAA, EASA and the eCFR:** FAA AC 33.15-3 and AC 20-107B; 14 CFR Parts 25 and 33
  ([eCFR](https://www.ecfr.gov/current/title-14)); EASA CM-S-008 Issue 04.
- **Allowables:** MMPDS-01 and the MMPDS Volume II slides; DOT/FAA/AR-03/19; NCAMP NSP 100.
- **ESA:** ECSS-Q-ST-70-80C.
- **US military:** MIL-STD-1530D; MIL-HDBK-516C; DoDI 5000.93; AWB-1015; EZ-SB-13-001A; EZ-SB-19-01.
- **UK military:** MASAAG Paper 124.
- **What the real parts went through:** SDL's papers, NASA's AIAA-2018-4625, the Hill AFB, Airbus, Arconic, GE and
  CFM releases, and NIST's horn measurements. All are linked in `sources.csv`.
