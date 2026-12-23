# How each part gets qualified outside aerospace: tests, specimen counts, standards, cost and time

Thread 3 of 5 of the next wave of anchor parts outside aerospace, planned on
[DAL issue 569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569)
([issue 638](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/638)). The six parts come from that issue's
cross-field synthesis,
[`ANCHORS_NEXT.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/91b692d0dceb76131b19117168876cff6c68d691/reference-parts/cross-field/ANCHORS_NEXT.md)
([PR 630](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/630)). For each part, this folder lists the tests a
printed version goes through before it goes into service (material, process and part level), how many specimens each
test needs, the standard or rule behind it, what it costs and how long it takes, and whether BYU can run it. It follows
the aerospace wave's qualification thread ([issue 572](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/572),
[PR 590](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/590)) and uses the same columns, so the two waves
merge.

| ID | Part (stand-in) | Field | Route to service |
|---|---|---|---|
| `E1-h2-burner` | Hydrogen-ready premix burner tips (University of Stuttgart micro-injector pilot, IN718) | energy | The OEM's material, process and rig-test specifications, then engine and field validation and the OEM's release |
| `I1-interbody-cage` | Porous titanium interbody fusion cage (Stryker Tritanium PL, Ti-6Al-4V) | medical implants | FDA 510(k), class II with special controls |
| `E2-cooled-vane` | Cooled first-stage vanes and nozzle sectors (Siemens SGT-800 vane 1, nickel superalloy) | energy | The OEM's design data, led by creep rupture, then engine and field validation and the OEM's release |
| `N2-irradiation-capsule` | Irradiation-test capsules (ORNL LPBF 316H HFIR rabbit) | nuclear fission | The test reactor's experiment safety basis, under NQA-1 |
| `I3-patient-specific` | Patient-specific implants (KLS Martin IPS mandible plate, Ti-6Al-4V) | medical implants | FDA 510(k) for a design envelope, then a release of every patient's device |
| `N1-debris-filter` | Debris-filtering bottom nozzles (Westinghouse AMBN, IN718) | nuclear fission | The fuel vendor's 10 CFR 50 Appendix B program, 10 CFR 50.59, lead use assemblies, region reload |

No anchor is swapped ([Alternates considered](#alternates-considered)). The other threads of this wave:
market [#636](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/636),
assemblies and test animations [#637](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/637) (reads
`sequence`), letters of intent [#639](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/639), and the twin's
function networks [byu-vcl #588](https://github.com/vertical-cloud-lab/byu-vcl/issues/588) (reads `gate` and
[`gates.csv`](gates.csv)).

**Everything in dollars and days here is an estimate** unless the row says the number was published. Each row of
[`test_matrix.csv`](test_matrix.csv) says how its estimate was made (`estimate_method`), and
[Costs and durations](#costs-and-durations-how-the-estimates-are-made) explains the unit rates. Specimen counts come
from the rules and from what the real programs published; where a count is a judgment, the row's notes say so.

## Results at a glance

<!-- BEGIN generated: totals -->
| Part | Rows (BYU / BYU + outside / outside) | Calendar time, days: low / mid / high | Cost: low / mid / high | Mid-case cost run by BYU or BYU + outside | Critical path (mid case) |
|---|---|---|---|---|---|
| `E1-h2-burner` | 26 (2 / 9 / 15) | 664 / 1,143 / 1,622 | $666k / $2.0M / $3.4M | 6% | E1-M01 > E1-P02 > E1-P03 > E1-P04 > E1-M02 > E1-T01 > E1-T02 > E1-T03 > E1-T04 > E1-T05 > E1-T06 > E1-T07 > E1-T08 > E1-T10 > E1-T11 |
| `I1-interbody-cage` | 30 (2 / 18 / 10) | 327 / 601 / 875 | $199k / $630k / $1.1M | 30% | I1-M01 > I1-P01 > I1-P02 > I1-P04 > I1-P05 > I1-T01 > I1-T13 > I1-T16 |
| `E2-cooled-vane` | 24 (3 / 4 / 17) | 645 / 1,292 / 1,940 | $485k / $1.5M / $2.5M | 2% | E2-M01 > E2-P01 > E2-P02 > E2-P03 > E2-P04 > E2-M05 > E2-T07 > E2-T08 |
| `N2-irradiation-capsule` | 20 (2 / 9 / 9) | 221 / 518 / 815 | $132k / $489k / $846k | 18% | N2-M01 > N2-P02 > N2-P03 > N2-P04 > N2-T01 > N2-T02 > N2-T03 > N2-T04 > N2-T05 > N2-T06 > N2-T08 > N2-T09 > N2-T10 > N2-T11 |
| `I3-patient-specific` | 18 (1 / 10 / 7) | 302 / 546 / 790 | $149k / $472k / $796k | 24% | I3-M01 > I3-P01 > I3-P03 > I3-P04 > I3-M02 > I3-T01 > I3-T05 > I3-T07 > I3-T08 |
| `N1-debris-filter` | 25 (1 / 8 / 16) | 1,220 / 2,310 / 3,400 | $1.2M / $3.6M / $6.0M | 2% | N1-M01 > N1-P01 > N1-P03 > N1-P04 > N1-M05 > N1-T09 > N1-T10 > N1-T11 > N1-T12 |
<!-- END generated: totals -->

Calendar time is the critical path of a forward-pass schedule with unlimited lab capacity: a test starts when every
test it depends on has finished. The low and high cases use every test's `days_low` and `days_high`, and the mid case
uses their midpoint. Costs add up over all rows. None of the three cases is a probability.
[`gates.csv`](gates.csv) counts days from the start of qualification (G1 is day 20 in the mid case), as one pass
through the matrix at each row's mid duration (the mean of its low and high) with no failures, repeats or wait for
money; the twin ([byu-vcl PR 589](https://github.com/vertical-cloud-lab/byu-vcl/pull/589)) counts from the day the
money arrives, adds discovery before G1 (D1 print window, D2 coupon screen, D3 first article) and retries after
failures, and draws each seed's pace geometrically between each row's low and high days.

What sets each part's calendar:
- **`N1-debris-filter` is the longest and the most expensive.** It needs irradiated tensile data, four full-size loop
  campaigns (pressure drop, debris capture, flow endurance, GSI-191) and one or two fuel cycles of lead use before
  region reload. That matches the real part: Westinghouse ran autoclave tests from 2016 to 2018, began putting lead
  use assemblies into US plants in spring 2024 (8 at two utilities) and targets region-reload readiness for 2028
  ([AMBN flysheet](https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf),
  [ML20344A013](https://www.nrc.gov/docs/ML2034/ML20344A013.pdf)).
- **`E1-h2-burner` and `E2-cooled-vane`** wait on field validation in a customer engine (8,000 h or more), and `E2` also
  on creep rupture tests that run for years.
- **`I1-interbody-cage` and `I3-patient-specific`** are about a year and a half. Process and cleaning validation, then
  ISO 10993 and FDA's review, set the pace; the cage's dynamic tests run alongside.
- **`N2-irradiation-capsule`** is the shortest, and with `I3` the cheapest. Its tests are bench tests, and NSUF
  provides the reactor time at no cost to the researcher (it doesn't pay the researcher's salaries, travel or other
  costs). Getting that time takes an award from DOE's annual call, about 13 months from letter of intent to start,
  which is not in the totals ([N2](#n2-irradiation-capsule-irradiation-test-capsule-ornl-lpbf-316h-hfir-rabbit)).

**Beside the aerospace wave.** Here are all twelve parts sorted by mid-case calendar time, with the aerospace six from
PR 590's
[`summary.csv`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/0270678da69721d73c7b0a1a928796b9d20801d1/qualification/summary.csv):

<!-- BEGIN generated: waves -->
| Part | Wave | Calendar days, mid case | Cost, mid case |
|---|---|---|---|
| `P6-horn` | aerospace (PR 590) | 184 | $120k |
| `P4-pylonbracket` | aerospace (PR 590) | 319 | $482k |
| `P2-tank` | aerospace (PR 590) | 360 | $725k |
| `N2-irradiation-capsule` | outside aerospace (here) | 518 | $489k |
| `P3-fuelnozzle` | aerospace (PR 590) | 525 | $2.6M |
| `I3-patient-specific` | outside aerospace (here) | 546 | $472k |
| `P1-injector` | aerospace (PR 590) | 552 | $1.1M |
| `I1-interbody-cage` | outside aerospace (here) | 601 | $630k |
| `E1-h2-burner` | outside aerospace (here) | 1,143 | $2.0M |
| `E2-cooled-vane` | outside aerospace (here) | 1,292 | $1.5M |
| `P5-kickbracket` | aerospace (PR 590) | 1,595 | $290k |
| `N1-debris-filter` | outside aerospace (here) | 2,310 | $3.6M |
<!-- END generated: waves -->

- **`N2`, `I3` and `I1` take about a year and a half** (518-601 days), as long as the aerospace fuel nozzle and injector
  (`P3` and `P1`).
- **The four slowest parts in either wave all wait on service experience:**
  - `E1` and `E2` on field validation in a customer engine (without those rows, 520 and 1,035 days; see
    [Engine and field tests](#engine-and-field-tests-e1-and-e2));
  - `P5` on its in-service evaluation;
  - `N1` on lead use over fuel cycles.
- **`N1` is also the most expensive of the twelve,** ahead of `P3` and `E1`.

![Overview: time and cost per part](figures/overview.png)

![Who runs the tests](figures/who_runs_it.png)

## Gaps from `ANCHORS_NEXT.md`, answered

[`ANCHORS_NEXT.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/91b692d0dceb76131b19117168876cff6c68d691/reference-parts/cross-field/ANCHORS_NEXT.md)
("What the next wave needs that the field threads didn't record") left five qualification questions for this thread.
Two of them have two parts, so they are answered here as seven.

**1. Who runs `N2`'s out-of-pile burst test** (rows N2-T04 and N2-T05).
- **The reactor's experimenter runs the record test, under its own NQA-1 program.** ORNL burst-tested its printed
  pressure-limiting capsules itself:
  - Equipment: distilled water at 20 C, a manual hydraulic pump rated to 10,000 psi and a logging digital gauge.
  - Results: 5,270 +- 120 psi for monolithic caps and 4,764 +- 36 psi for welded caps, below the capsule's yield
    pressure of about 6,250-6,500 psi.
  - Source: [ORNL/TM-2025/4179](https://www.osti.gov/biblio/3002136). Its 2018 tests of aluminum rabbits (bursts at
    4,300-5,600 psi, [ORNL/TM-2018/897](https://doi.org/10.2172/1479754)) were run the same way.
  - Before insertion, ORNL pressure-tested the welded 316H capsules to 6,000 psi
    ([ORNL, July 2025](https://www.ornl.gov/news/four-ways-3d-printing-innovations-are-fueling-future-nuclear-energy/)).
- **For other reactors.** For a HFIR experiment the experimenter is ORNL. For ATR it would be INL's experiment group and
  for MITR the MIT Nuclear Reactor Laboratory, though no printed capsule for those reactors has a public test record.
- **What BYU can do.** The equipment is bench-scale. With a pump, a gauge and a shield (an estimated $3,000-8,000, the
  fixed part of N2-T04), BYU can burst FT-1-printed 316L caps and housings for development. The experimenter then runs
  or witnesses the record tests.
- **Outside labs.** A commercial hydrostatic test lab (Element, for example) can run the record test if the
  experimenter accepts its quality program.

**2. A flow loop for `N1`'s pressure drop and debris capture** (N1-T05 to N1-T08).
- **The full-size tests belong to the fuel vendor.** It owns the loops that run whole assemblies at PWR flow, and the
  AMBN's published results (debris resistance up from 65 % to 96 %, a mesh that filters particles up to 13 times
  smaller, and a pressure drop equal to existing bottom nozzles) are Westinghouse's own
  ([flysheet](https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf)).
- **Fuel vendors own these loops.** KAERI wrote in 2006 that "most leading nuclear fuel companies in the world have
  already constructed an out-of-pile test facility"
  ([KNS 2006](https://www.kns.org/files/pre_paper/15/123%EC%8B%A0%EC%B0%BD%ED%99%98.pdf)).
- **The public examples are Korean:**
  - **KAERI's PLUTO** runs pressure loss, lift force, flow-induced vibration and long-term wear tests. It works at up
    to 1,400 m3/h, 3 MPa and 210 C, with test sections for one or two full-size PWR assemblies
    ([KNS 2006](https://www.kns.org/files/pre_paper/15/123%EC%8B%A0%EC%B0%BD%ED%99%98.pdf)). By 2014 it had tested
    PLUS7, ACE7, HiPER16x16, HiPER17x17 and SMART fuel
    ([KNS 2014](https://kns.org/files/pre_paper/31/227%EC%98%A4%EB%8F%99%EC%84%9D.pdf)).
  - **KEPCO Nuclear Fuel's debris-filtering loop** published its method
    ([NET, 2018](https://doi.org/10.1016/j.net.2018.03.011)):
    - a full-array test assembly in a transparent housing, run at room temperature with only the flow rate matched;
    - 51 groups of wire, plate and ball debris, with at most 8 objects per run;
    - runs repeated until each group's capture efficiency is known within 5 % at 95 % confidence.
  - **KAERI's 1992 tests** measured the debris-filtering effectiveness and pressure drop of a debris-resistant bottom
    end piece ([KAERI/TR-248/92](https://www.osti.gov/etdeweb/biblio/10112997)).
- **In France,** CEA's full-scale HERMES T and P loops at Cadarache qualify PWR fuel assemblies and other core
  components, with vibration and wear studies
  ([CEA](https://www.cea.fr/energies/iresne/en/Pages/Our%20means%20of%20research/Water-steam%20thermohydraulics%20and%20hydromechanics.aspx)).
- **No US university loop** with a public record of a PWR bottom-nozzle qualification test turned up.
- **GSI-191 in-vessel tests** (N1-T08) are run for the fuel vendor or the owners' group, and Westinghouse planned them
  for the AMBN ([ML20344A013](https://www.nrc.gov/docs/ML2034/ML20344A013.pdf)). For the PWR Owners Group, Westinghouse
  ran them in its own loop in Churchill, PA, and AREVA ran others. The Westinghouse loop held a full-area,
  partial-height assembly with various bottom nozzles, and 46 tests set the fiber limit for Westinghouse fuel
  ([WCAP-17057-NP](https://www.nrc.gov/docs/ML1129/ML11293A103.pdf)).
- **What DAL can do first** (estimate): a water bench at a matched Reynolds number that measures the loss coefficient
  and debris capture of FT-1-printed filter strips. A university hydraulics lab can build that, and it ranks strip
  designs before any vendor loop time. It is not in the totals. The debris test suits a bench because it is a relative
  test run cold: KEPCO Nuclear Fuel matched only the flow rate.

**3. The cobalt limit for a low-cobalt 718** (N1-M01 and N1-M08).
- **The planning limit is 0.05 wt % Co,** the stricter of the two public figures, so powder that meets it meets both
  (judgment).
  - **0.05 %:** a 2021 ORNL report says cobalt "is specified as 0.05% maximum for high Ni alloys for nuclear
    applications", citing a 2012 industry report on nickel alloys for fuel assemblies (A.N.T. International's, which is
    not public) ([ORNL/SPR-2021/2093](https://doi.org/10.2172/1819561), section 6.1).
  - **0.10 %:** in 1982, Westinghouse specified its fuel-assembly Inconel 718 spring sets and top and bottom grids at
    0.10 wt % cobalt (actual 0.04 %), and its 304 stainless top and bottom nozzles at 0.12 % (actual 0.09 %)
    ([EPRI NP-2681, Table B-5](https://www.osti.gov/biblio/6736593)).
- **Commercial 718 allows ten to twenty times that.** ASTM B637 permits up to 1.0 % cobalt, and the 718 sources in
  VTT's 2020 review held 0.47-1.0 % ([VTT-R-00184-20](https://sarjaweb.vtt.fi/julkaisut/muut/2020/VTT-R-00184-20.pdf)).
- **Today's limit for a printed nozzle is not public.** The same ORNL report found that the permissible cobalt levels
  in fuel hardware "were not found in open literature". The planning value is to be confirmed in the letter of intent
  ([#639](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/639)).
- **BYU can check it.** The ICP-MS measures cobalt at these levels.

**4. ASTM F2077 static and fatigue access for `I1`** (I1-T03 to I1-T08).
- **What FDA asks for.** FDA's 2007 cage guidance asks for at least six worst-case constructs in each static and
  dynamic test. Dynamic tests run to 5,000,000 cycles, with at least two samples at the lowest load
  ([FDA](https://www.fda.gov/medical-devices/guidance-documents-medical-devices-and-radiation-emitting-products/intervertebral-body-fusion-device-class-ii-special-controls-guidance-industry-and-fda-staff)).
- **BYU's frames can run the development tests.** The 20 kip 809 axial-torsional frame applies the axial and torsion
  loads; compression-shear needs a 45 deg fixture.
- **Frame time is the limit.** At 5-10 Hz, one 5,000,000-cycle runout takes 6-12 days, so the matrix's 24 dynamic
  constructs need 144-288 frame-days on a single frame.
- **The submission's data come from an ISO/IEC 17025 spine lab** that runs several stations at once, such as ATS
  Colorado Springs or Element. ATS Colorado Springs is the former Empirical Technologies, which ATS bought in 2022. It
  holds A2LA accreditation 2142.01, and ATS lists F2077, F1717 and F382 testing
  ([ATS](https://atslab.com/life-science-testing/spinal-implant-testing)); thread 4
  ([#639](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/639)) pointed to the accreditation. The
  matrix prices these rows as BYU for the low case and the outside lab for the high case.

**5. The oxygen limit with powder reuse for `I1`** (I1-M01 and I1-P03).
- **The limit.** ASTM F3001 caps oxygen in Ti-6Al-4V ELI at 0.13 wt %
  ([NIST, 2021](https://doi.org/10.1016/j.addlet.2021.100023)).
- **How fast reuse uses it up depends on the reuse schema.**
  - Two published LPBF studies reached the limit at about cycle 8. In one, oxygen "exceeded the 0.13% limit for the
    ELI grade after 8 recycles" ([Metals, 2020](https://doi.org/10.3390/met10121700)). In the other, a top-up regime,
    powder oxygen rose from 0.099 to 0.126 wt % over nine cycles and touched 0.130 wt % at cycle 8
    ([Materials, 2022](https://doi.org/10.3390/ma15062238)).
  - A certified medical-device maker topped up from the same powder lot after every build and stayed within
    specification for 175 reuses. Powder oxygen rose 8.2 % and the parts' oxygen 25.1 %
    ([IJAMT, 2026](https://doi.org/10.1007/s00170-026-19064-8)).
  - So the limit can bind within ten reuses, or not for hundreds; the study below fixes the schema.
- **The plan's reuse study (I1-P03)** measures O, N and H in the powder after every cycle (virgin plus 10 cycles,
  3 samples each). It sets the reuse limit below 0.13 % and describes the schema in
  [ASTM F3456](https://store.astm.org/f3456-22.html)'s terms, which FDA's AM guidance asks makers to describe and
  control ([FDA](https://www.fda.gov/media/97633/download)).
- **The inert-gas-fusion analyses are outside;** BYU measures powder size and shape. The Edison medical answers
  ([`edison/medical/answer.md`](edison/medical/answer.md), [`edison/medical-2/answer.md`](edison/medical-2/answer.md))
  list more reuse studies; only the three above were checked.

**6. `E2`'s multi-year rupture tests while they are still running** (E2-M04 to E2-M06).
- **Treat running tests as right-censored.** A specimen still running at time *t* has a life of at least *t*. It enters
  the Larson-Miller fit as a survival term, not as a failure and not as a dropped point
  ([NIST/SEMATECH e-Handbook, Censoring](https://www.itl.nist.gov/div898/handbook/apr/section1/apr131.htm)).
- **The plan has three steps:**
  1. Short tests to about 1,000 h (E2-M04, G3).
  2. Intermediate tests of 3,000-10,000 h (E2-M05, G3) give a provisional curve with the running tests censored.
  3. Long tests of 10,000-30,000 h (E2-M06) run on as G5 confirmation after release, and each rupture or runout updates
     the curve.
- **The release is time-limited.** The rating covers a life no longer than the data support and is extended as the
  long tests and the lead engine set's inspections (E2-T07) come in.
- **The extrapolation limit.** ASME typically asks for 20,000 h tests to justify a 100,000 h design life, a factor of 5
  ([ANL-AMMT-028](https://www.osti.gov/biblio/3729583)). ISO 6303 is stricter, about 3: it calls a value beyond about
  three times the longest tests an "extended time extrapolation", so a 100,000 h value needs tests past 30,000 h on five
  casts ([ISO 6303:1981](https://www.iso.org/standard/12589.html), clause 4.5.4 and Table 2, read in the publisher's
  public preview). By these two rules, E2-M06's 10,000-30,000 h tests support a rated life of 50,000-150,000 h (ASME)
  or 30,000-100,000 h (ISO 6303) (this plan's arithmetic), though ISO 6303 would also want five casts where the plan
  has three lots. Both come from pressure-equipment practice; the vane's OEM sets its own rule.
- **Precedent.** PSM's printed row-1 vanes passed 25,000 h in two units, close to their 32,000 h planned run
  ([GT2023-102648](https://doi.org/10.1115/gt2023-102648)), while creep programs on printed alloys went on: ABD-900AM,
  the candidate for later parts, has more than 67,000 h of creep data
  ([AM-EPRI 2024](https://doi.org/10.31399/asm.cp.am-epri-2024p0074)).

**7. The per-part inspection of a patient-specific device, each patient a lot of one** (I3-T08).
- **Each plate is released on its own record:**
  1. An automated pass-or-fail check that the planned design sits inside the cleared envelope: thickness 1.0-3.0 mm,
     width 7-8.5 mm, length 31-320 mm, hole pitch at least 8 mm, in-plane curvature 90-180 deg, screws 2.0-3.2 mm
     ([K163579](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K163579.pdf)).
  2. The surgeon's sign-off of the plan.
  3. A build with witness coupons (two tensile bars and a density cube per plate).
  4. An optical 3D scan of the finished plate against its plan.
  5. A visual inspection and the cleaning record.
  6. Marking, and a production record for that one device.
- **Why the checks are per device.** Every plate is its own design, so its production record and its release cover one
  device. Since February 2, 2026, 21 CFR 820 is FDA's Quality Management System Regulation, which incorporates
  ISO 13485:2016 and its record for each device or batch
  ([FDA](https://www.fda.gov/medical-devices/postmarket-requirements-devices/quality-management-system-regulation-qmsr)).
  The old Quality System regulation called this record the device history record.
  - FDA's AM guidance sets the envelope (minimum and maximum dimensions and performance limits) before patient
    matching starts, and asks for dimensional tolerances and measurements of the worst-case devices
    ([FDA, 2017](https://www.fda.gov/media/97633/download)).
  - K163579 checks every design iteration by fitting it virtually over the patient's 3D model.
  - A quality-control procedure drawn from three makers of patient-specific implants uses 18 go/no-go gates. It
    measures dimensions and finds defects with a contact CMM, 3D laser scanning and micro-CT
    ([Materials, 2019](https://doi.org/10.3390/ma12193110)).
  - The scan of every printed plate is this plan's choice (judgment): it is the cheapest way to show that each plate
    was built to its plan.
- **Cost and time** (estimate): $800-4,000 and 5-15 days per device. The release repeats for every patient, and only
  the first is in the totals.
- **BYU's role.** BYU can write the envelope check and run it as the twin's automated gate. The device maker owns the
  release and runs the scan: DAL has no optical 3D scanner today (its Keyence VHX-7000 is a digital microscope, suited
  to local features such as thickness and hole pitch), as thread 5
  ([byu-vcl #588](https://github.com/vertical-cloud-lab/byu-vcl/issues/588)) noted.

## The matrix and its companions

| File | What it holds |
|---|---|
| [`test_matrix.csv`](test_matrix.csv) | One row per part and test. **Columns fixed** (threads 2 and 5 read them); the same columns as PR 590's file. |
| [`schedule.csv`](schedule.csv) | Start and end day of every row in the low, mid and high cases, and the critical path. |
| [`summary.csv`](summary.csv) | Per part: totals, the split by who runs the tests, the critical path. |
| [`gates.csv`](gates.csv) | Per part and gate (G1 to G5): the day the gate is reached and the cost spent to reach it, for thread 5. |
| [`rates.csv`](rates.csv) | The unit rates behind the estimates, with their basis. The first 23 are PR 590's, unchanged. |
| [`sources.csv`](sources.csv) | The source keys used in the `source` column, with titles and links. |
| [`figures/`](figures/) | A Gantt chart per part, the overview, and who runs the tests. |
| [`edison/`](edison/) | Five Edison literature queries: one per field (medical, nuclear, energy), then follow-ups on `N1`'s loops and cobalt (`nuclear-2`) and `I3`'s per-device release (`medical-2`). Each has its query, answer and full trajectory. |
| [`build_matrix.py`](build_matrix.py), [`plan.py`](plan.py) | Regenerate everything: `python qualification/cross-field/build_matrix.py && python qualification/cross-field/plan.py`. Edit rows in `build_matrix.py`, not in the CSV. |

Columns of `test_matrix.csv`:

| Column | Meaning |
|---|---|
| `part_id` | `E1-h2-burner` ... `N1-debris-filter` (the IDs all five threads use) |
| `row_id` | Stable row ID: `I1-M03` is part I1, material level, row 3; `P`, process; `T`, part (test article) |
| `level` | `material`, `process` or `part` |
| `kind` | `test`, `build`, `process` (heat treatment, finishing, machine work), `inspection`, `analysis`, `review` |
| `gate` | G1 to G5 ([Gates by field](#gates-by-field)) |
| `sequence` | Order of the part-level tests on the qualification article (1 = first); blank for rows outside that sequence. Thread 2 animates in this order. |
| `test`, `standard` | What is done, and the standard or rule that asks for it or sets the method |
| `specimens`, `specimens_unit` | Count for the planned route (`route`) |
| `specimens_a_basis`, `specimens_b_basis`, `specimens_reduced` | What a full A-basis or B-basis design-value program would need for that property, and what the reduced route named in `notes` needs. Fatigue rows hold ASTM E739 replication levels instead. `n/a` where the idea does not apply (device tests, inspections, reviews). |
| `route` | The route the planned count belongs to (510(k), experiment safety basis, OEM point design, ...) |
| `cost_low_usd`, `cost_high_usd`, `days_low`, `days_high` | Cost (2026 USD) and calendar days of the row for the planned route |
| `byu_or_outside` | `BYU`, `outside`, or `BYU+outside` (BYU runs it for development and screening; an accredited lab or the program's own lab runs it for the record). For `BYU+outside` rows the low cost assumes BYU and the high cost the outside lab. |
| `lab` | Which instrument, or which kind of lab, with candidate organizations |
| `depends_on` | Rows that must finish first (the schedule is built from these) |
| `estimate_method` | How the cost and days were estimated (`estimate: ...`), or that they were published |
| `source`, `notes` | Source keys (see `sources.csv`) and remarks |

## Gates by field

The gate letters are the aerospace wave's. G5 means "approved for service", which is a different act in each field.

| Gate | Medical implants (`I1`, `I3`) | Nuclear fission (`N1`, `N2`) | Energy (`E1`, `E2`) |
|---|---|---|---|
| G1 feedstock accepted | Ti-6Al-4V ELI powder lots meet ASTM F3001 (oxygen at most 0.13 wt %) | 718 lots meet the fuel vendor's spec, cobalt included (`N1`); 316H or 316L lots (`N2`) | IN718 lots meet ASTM F3055 chemistry (`E1`); the OEM's spec for a gamma-prime alloy (`E2`) |
| G2 process locked | Line validated (IQ/OQ/PQ under 21 CFR 820); worst-case build location, powder reuse limit, heat treatment and cleaning validated | Supplier qualified under the vendor's Appendix B program; three confirmatory builds (`N1`). Print, heat treatment and welds locked under the experimenter's NQA-1 plan (`N2`) | Machine qualified; fine features (`E1`) or crack-free printing (`E2`) shown; builds and heat treatment frozen |
| G3 design values in hand | Material tests the submission cites (tensile, fatigue, porous structure, corrosion) | Unirradiated and irradiated tensile, autoclave, strut data (`N1`); witness-bar tensile credited in the safety basis (`N2`) | Tensile, LCF, HCF, creep and oxidation curves at the part's temperatures; `E2`'s provisional creep curve |
| G4 part qualified | F2077 or F382 device tests, ISO 10993, sterilization, MR safety passed | Nozzle CT and mechanical tests and the four loop campaigns passed (`N1`); capsule burst, pressure and leak tests and thermal analysis passed (`N2`) | CT, proof and leak, flow, cut-up and rig tests passed (`E1`); CT, flow, thermography, cut-up and coating passed (`E2`) |
| G5 approved for service | 510(k) clearance; for `I3`, also every patient's release | 50.59 evaluation, lead use assemblies over one or two cycles, region-reload review (`N1`). Experiment authorization, first irradiation, PIE and acceptance for routine use (`N2`) | Engine validation, field validation of a lead set, OEM release; `E2`'s long rupture tests run on past release |

## BYU versus outside labs

What DAL can run at BYU comes from the equipment list in the Genesis proposal
([`flaime-genesis-proposal.tex`](../../genesis-mission-proposal/flaime-genesis-proposal.tex), Appendices 2 and 3), plus
the desktop LPBF FT-1.

| Test or step | BYU equipment | Can BYU run it? |
|---|---|---|
| Room-temperature tensile and compression (E8, E9); static F2077 axial compression and torsion; F382 bending; F2267 subsidence; expulsion; nozzle axial and lateral loads | 20 kip 809 axial-torsional frame (torsion to 10,000 in-lb) and 100 kip Landmark frame | Yes, for development and screening. A submission, a safety basis or an OEM spec needs record data from a lab with the matching quality program (ISO/IEC 17025, NQA-1 or the OEM's approval). |
| F2077 compression-shear | Same frames with a 45 deg fixture | Once the fixture is made (estimate in the rows' fixed part) |
| Dynamic F2077 to 5,000,000 cycles, F382 bending fatigue, HCF of struts and coupons | Same frames | Yes, but frame time is the limit: one 5,000,000-cycle runout takes 6-12 days at 5-10 Hz |
| Elevated-temperature tensile, LCF, TMF, creep rupture (E21, E606, E2368, E139) | Furnaces exist but none is on a frame | Outside. The University of Utah's micro test system runs accelerated surrogate creep screening from -100 to 1,600 C ([U of U, 2025](https://attheu.utah.edu/science-technology/measuring-creep-in-materials-under-extreme-conditions/)). |
| Oxidation and hot corrosion screening | Recco and Lucifer box furnaces (to 2,250 and 2,350 F) | Yes, for screening; record data outside |
| Density, metallography, microstructure, crack density, porous-structure stereology (F1854) | Metallography lab, Keyence VHX-7000, microhardness; BYU Microscopy Center (SEM, EDS, EBSD) | Yes |
| Chemistry | BYU Spectroscopic Facility (Agilent 8900 ICP-MS/MS) | Metallic elements, cobalt included, yes; O, N, H and C, S outside |
| X-ray CT | Zeiss Xradia Versa 620 at the University of Utah (collaborator) | Coupons, cages, injector tips, capsule caps; the 214 mm nozzle and full vanes need an industrial CT lab |
| Hydrostatic burst and proof of capsules | None today; a bench rig (pump, gauge, shield) is an estimated $3,000-8,000 | Development tests once the rig is bought; the record test by the reactor experimenter |
| Flow calibration of injectors, water-flow test of vanes | None listed; a flow bench is buildable | Development; the OEM's bench for the record |
| Corrosion (F2129), ISO 10993, sterilization and packaging validation, MR safety | None | Outside |
| Helium leak test | None | Outside |
| Optical 3D scan of a whole part against its plan (`I3`'s per-device check) | None; the Keyence VHX-7000 measures local features | The device maker's scanner, or one bought for the purpose |
| Combustion rigs, flow loops, autoclaves, irradiation, hot cells, engine and field tests | None | Outside |
| Printing | FT-1 (AlSi10Mg first, 316L second; 11-15 mm build height); Aconity MIDI at the University of Utah (open parameters) | FT-1 prints the capsule caps and housings lying down, 316L filter strips and geometry proxies of the injector; the Aconity can print IN718 and Ti-6Al-4V development builds. No qualification build of the six parts would be on a qualified production machine at BYU today. |
| Heat treatment | Lab furnaces; MTI vacuum tube furnace (40 x 200 mm, 1,100 C) | Stress relief and solution anneal of 316L/316H capsules for development; HIP and record heat treatments outside |

**Candidate outside labs, by organization** (none contacted; none quoted):
- **Medical device tests:** Nelson Labs (Salt Lake City), NAMSA, WuXi AppTec and Eurofins for biocompatibility,
  sterilization and packaging.
- **Spine and orthopedic tests:** ATS Colorado Springs (formerly Empirical Technologies) and Element.
- **Creep and stress rupture:** Westmoreland Mechanical Testing & Research, Element and Metcut Research, with ORNL and
  NETL as research partners.
- **Combustion rigs:** the University of Stuttgart, DLR's Institute of Combustion Technology, Purdue's Zucrow
  Laboratories, Georgia Tech, UC Irvine and NETL. The OEM's own rigs (Siemens Energy ran HYFLEXPOWER's high-pressure
  rig at Ludwigsfelde) cover the record tests.
- **Nuclear:**
  - Hydraulic loops and GSI-191 tests: the fuel vendor's loops (Westinghouse's GSI-191 loop in Churchill, PA, for
    example). The full-size loops with the most public detail are KAERI's PLUTO and KEPCO Nuclear Fuel's debris loop in
    Korea, and CEA's HERMES loops in France ([gap 2](#gaps-from-anchors_nextmd-answered)).
  - Autoclaves: Argonne National Laboratory, Kinectrics or the vendor.
  - Irradiation and PIE: HFIR, ATR and MITR through the Nuclear Science User Facilities
    ([NSUF, 2026](https://nrds.inl.gov/dataset/d8790f41-cbdd-438a-89f1-5c2158bdfd45/resource/846661fa-0806-4917-8366-c27b809b78e2/download/nsuf-user-access-opportunities-foundations-of-irradiations-2026.pdf)), which give reactor and hot-cell access at no cost to the researcher.
    An irradiation in one of these reactors needs an award from DOE-NE's annual CINR call; NSUF's faster
    rapid-turnaround experiments exclude them ([INL/MIS-26-92094](https://nrds.inl.gov/dataset/2026_nsuf_annual_program_review)).

## Part by part

For each part: what the real part (or its stand-in) is known to have gone through, the rules and standards that apply,
the route planned here and the reduced route, the specimen counts of its material tests (generated from the matrix),
and a Gantt chart of the mid case. In the charts, bars are colored by level (material, process, part), the critical
path is outlined, and dashed lines mark the gates.

### `E1-h2-burner`: hydrogen-ready premix burner tip (University of Stuttgart micro-injector pilot, IN718)

**The real part.** The stand-in is a research pilot burner, not a product.
- **Geometry:** 19 micro-tubes of 0.8 mm outer and 0.4 mm inner diameter, with 342 holes of 250 um.
- **Print:** IN718 on a TruPrint 1000 (75 W, 1,000 mm/s, 20 um layers, 30 um spot).
- **Test:** an atmospheric rig in 2025 on 80 % hydrogen and 20 % methane at an equivalence ratio of 0.55
  ([E3S Web Conf. 663, 01012](https://doi.org/10.1051/e3sconf/202566301012)).

The route below is what an OEM's printed hydrogen burner tip goes through, and two Siemens Energy programs show its
shape:
- **A printed SGT-700 burner** ran at E.ON's Philippsthal plant from 2017 and passed 8,000 h in its first year
  ([Siemens, September 2018](https://assets.new.siemens.com/siemens/assets/api/uuid:48d86c9e-7c86-40e2-802e-978e722defca/PR2018090304PSEN.pdf)).
  Siemens Energy now offers printed burners that let the SGT-600, -700 and -800 run on up to 75 vol % hydrogen
  ([E3S Web Conf. 663, 01011](https://doi.org/10.1051/e3sconf/202566301011)).
- **HYFLEXPOWER's burner** went through about 1,000 simulated iterations before manufacturing and 26 distinct burner
  designs ([Siemens case study](https://resources.sw.siemens.com/hu-HU/case-study-siemens-energy-digital-thread/)). It
  ran in a high-pressure single-burner rig at Ludwigsfelde and an SGT-400 test engine at Lincoln before the on-site
  engine tests
  ([Gas Turbine World](https://assets.siemens-energy.com/dam/6852a745-ba3a-4d52-933d-b19400657d20/HYFLEXPOWER-Article-from-GTW-pdf_Original%20file.pdf)).

**Rules and standards.** No regulator approves a burner for a land-based turbine. The OEM's specifications decide, and
the plant owner accepts the OEM's release:
- **Material:** [ASTM F3055-14a(2021)](https://store.astm.org/f3055-14ar21.html) is the public specification for printed IN718
  (chemistry, heat-treated conditions, minimum tensile properties). ISO/ASTM 52907 covers powder, ISO/ASTM 52941 and
  SAE AMS 7032 machines, and ISO/ASTM 52904 and ASTM F3301 the process and heat treatment.
- **Hydrogen on the fuel side:** ASTM G142 and G129 test methods.
- **The part:** the OEM's own proof, leak, flow, rig and engine test specifications.

**Planned route: an OEM point design.**
- **Material data:** 3 powder lots and 6 builds give a tensile set sized for B-basis (30 per orientation). Design
  curves at the tip's temperature: LCF, HCF with the as-built surface, creep and cyclic oxidation, plus a hydrogen
  compatibility screen.
- **The geometry gate (E1-P02).** The twin's node from `ANCHORS_NEXT.md`: the share of the 342 holes and 19 bores that
  print open and to size, checked by CT. FT-1's larger spot may not hold 250 um holes, so FT-1 prints a 316L geometry
  proxy and the Aconity MIDI prints IN718.
- **The part sequence:** CT, proof and leak, flow calibration, cut-up, atmospheric rig, high-pressure rig, post-rig
  inspection, the part's share of an engine validation, and field validation of a lead set for about 8,000 h.

**Reduced route.** If the OEM already holds a printed-IN718 database on the same machine family, it shows equivalence
with 10 tensile specimens per orientation and a short fatigue check (CMH-17 style equivalence) instead of the full set.
The rigs and the field validation stay.

<!-- BEGIN generated: specimens E1-h2-burner -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| E1-M01 | Powder lot acceptance, IN718 (UNS N07718): chemistry, O/N, size, flow and density (3 lots) | OEM material spec (3 lots) | 3 powder lots | n/a | n/a | n/a | BYU + outside |
| E1-M02 | Room-temperature tensile, XY and Z, against ASTM F3055 minimums (30 per orientation over 3 lots and 6 builds) | OEM point design (B-basis-sized) | 60 specimens | 200 | 60 | 20 | BYU + outside |
| E1-M03 | Elevated-temperature tensile at the tip's metal temperature (from the rig, E1-T05), XY and Z | indirect (ratio to RT) | 20 specimens | 20 | 20 | 6 | outside |
| E1-M04 | Low-cycle fatigue at temperature (start-stop thermal strain of the tip), strain controlled, XY and Z | design curves (E739 design level) | 24 specimens | 48 | 24 | 12 | outside |
| E1-M05 | High-cycle fatigue with the as-built surface (combustion dynamics), RT and at temperature | design curves (E739 design level) | 24 specimens | 48 | 24 | 12 | BYU + outside |
| E1-M06 | Creep rupture at the tip's temperature: 3 stress levels x 2 orientations x 2, to about 1,000-3,000 h | design curves | 12 specimens | n/a | n/a | n/a | outside |
| E1-M07 | Cyclic oxidation at 900 and 1,000 C, as-built and machined surfaces (the field file's twin campaign) | screening | 12 coupons | n/a | n/a | n/a | BYU + outside |
| E1-M08 | Hydrogen compatibility of printed IN718 on the fuel side: notched or slow-strain-rate tensile in high-pressure hydrogen, printed and wrought | screening against wrought | 8 specimens | n/a | n/a | n/a | outside |
| E1-M09 | Chemistry of printed material, O/N pickup (1 per build) | spec acceptance | 6 samples | n/a | n/a | n/a | BYU + outside |
| E1-M10 | Density, porosity and microstructure (2 per build) | process control | 12 specimens | n/a | n/a | n/a | BYU |
<!-- END generated: specimens E1-h2-burner -->

<!-- BEGIN generated: drivers E1-h2-burner -->
**Mid case: 1,143 days and $2.0M** (low 664 days and $666k; high 1,622 days and $3.4M). Gates in the mid case: G1 day 20, G2 day 155, G3 day 260, G4 day 460, G5 day 1,143. Largest costs: E1-T06 high-pressure single-burner rig at engine... ($850k, 42%); E1-T08 engine validation ($300k, 15%); E1-T10 field validation ($175k, 9%).

![Gantt chart of E1-h2-burner](figures/gantt_E1-h2-burner.png)
<!-- END generated: drivers E1-h2-burner -->

### `I1-interbody-cage`: porous titanium interbody fusion cage (Stryker Tritanium PL, Ti-6Al-4V)

**The real part.** FDA cleared the Tritanium PL cage as [510(k) K152304](https://www.accessdata.fda.gov/cdrh_docs/pdf15/K152304.pdf)
in November 2015.
- **Classification:** product code MAX, 21 CFR 888.3080, class II with special controls; Ti-6Al-4V made by "laser
  rapid manufacturing".
- **Performance data in the summary:**
  - ASTM F2077 static and dynamic axial compression, compression-shear and torsion;
  - expulsion (a draft ASTM method), ASTM F2267 subsidence, a wear debris assessment and impaction;
  - the porous structure per FDA's 1994 porous-surface guidance, with ASTM F1147, F1044, F1160 and E8;
  - corrosion per ASTM F2129.

**Rules and standards.**
- **FDA's AM guidance** ([2017](https://www.fda.gov/media/97633/download)) covers the worst-case device, build location
  and orientation, powder reuse, post-processing, cleaning and residual powder, and material characterization.
- **FDA's 2007 cage guidance**, the special controls for 21 CFR 888.3080, asks for at least six worst-case constructs per
  static and dynamic test, dynamic runout at 5,000,000 cycles with at least two samples at the lowest load, F2267
  subsidence, and sterility at SAL 1e-6.
- **Standards:**
  - [ASTM F2077-24](https://store.astm.org/f2077-24.html) and F2267 for the device;
  - [ASTM F3001](https://store.astm.org/standards/f3001) for the alloy (oxygen at most 0.13 wt %);
  - ISO 10993-1 under [FDA's ISO 10993-1 guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/use-international-standard-iso-10993-1-biological-evaluation-medical-devices-part-1-evaluation-and)
    for biocompatibility;
  - ISO 11137 or 11135, ISO 11607 and ASTM F1980 for sterilization and packaging;
  - ASTM F2052, F2213, F2182 and F2119 for MR safety.
- **Quality system:** [21 CFR 820](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-820), FDA's
  Quality Management System Regulation, which has incorporated ISO 13485:2016 since February 2, 2026
  ([FDA](https://www.fda.gov/medical-devices/postmarket-requirements-devices/quality-management-system-regulation-qmsr)).
- **The 510(k) itself:** FDA's FY2027 fee is $28,653, or $7,163 for a qualified small business
  ([Federal Register 2026-15335](https://www.federalregister.gov/documents/2026/07/30/2026-15335/medical-device-user-fee-rates-for-fiscal-year-2027)).
  The MDUFA V goal for the average total time to a decision is 112 calendar days
  ([commitment letter](https://www.fda.gov/media/158308/download)).
- **HDE:** the HDE route ([21 CFR 814 Subpart H](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-814/subpart-H))
  is for humanitarian use devices and does not fit a cage.

**Planned route: a 510(k) to a printed predicate.**
- **Process:** the line's IQ/OQ/PQ, build-volume mapping to find the worst case, the powder reuse study
  ([gap 5](#gaps-from-anchors_nextmd-answered)), heat treatment and cleaning validation.
- **Material and porous-structure tests,** as K152304 listed them, plus lattice coupons that tie strut size to fatigue.
  The catalog's cage lattices have 0.16-0.37 mm struts, below FT-1's estimated 0.4 mm limit, so the coupons come from a
  finer-spot machine ([implants field file](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9554d51e434476717db1ccb7ba882fe309c0552/reference-parts/medical-implants/ANCHORS.md)).
- **Device sequence:** CT, the six F2077 tests ([gap 4](#gaps-from-anchors_nextmd-answered)), subsidence, expulsion,
  impaction and wear debris. In parallel: ISO 10993, sterilization and packaging, and MR safety.

**Reduced route** (judgment). A maker that already has a cleared printed cage family can add sizes inside its tested
worst case by documenting why the existing F2077 data cover them, and skip a new dynamic series. A new entrant cannot.

<!-- BEGIN generated: specimens I1-interbody-cage -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| I1-M01 | Powder lot acceptance, Ti-6Al-4V ELI: chemistry with oxygen at most 0.13 wt %, N, H, size and flow (3 lots) | spec acceptance | 3 powder lots | n/a | n/a | n/a | BYU + outside |
| I1-M02 | Room-temperature tensile of printed Ti-6Al-4V ELI, XY, Z and 45 deg, against ASTM F3001 minimums | point design (K152304 ran E8) | 30 specimens | 300 | 90 | 15 | BYU + outside |
| I1-M03 | Axial high-cycle fatigue of the solid alloy, machined and as-built, worst orientation (2 curves) | design curves (E739 design level) | 24 specimens | 48 | 24 | 12 | BYU + outside |
| I1-M04 | Porous structure characterization: porosity, pore size, strut thickness, mean intercept (stereology and CT) | porous characterization | 6 samples | n/a | n/a | n/a | BYU |
| I1-M05 | Porous structure mechanics: static shear (F1044) and tension (F1147) of the porous structure, shear fatigue (F1160), abrasion | porous characterization | 19 specimens | n/a | n/a | n/a | BYU + outside |
| I1-M06 | Lattice coupons: static compression and compression fatigue against strut size (the twin's strut-size node) | screening | 17 specimens | n/a | n/a | n/a | BYU + outside |
| I1-M07 | Corrosion: cyclic potentiodynamic polarization of printed lattice and solid, with wrought controls | as K152304 | 6 specimens | n/a | n/a | n/a | outside |
| I1-M08 | Chemistry of printed parts (O, N, H, C, Fe), 1 per build | spec acceptance | 3 samples | n/a | n/a | n/a | BYU + outside |
| I1-M09 | Density, microstructure and alpha case (2 per build) | process control | 6 specimens | n/a | n/a | n/a | BYU |
<!-- END generated: specimens I1-interbody-cage -->

<!-- BEGIN generated: drivers I1-interbody-cage -->
**Mid case: 601 days and $630k** (low 327 days and $199k; high 875 days and $1.1M). Gates in the mid case: G1 day 20, G2 day 195, G3 day 225, G4 day 410, G5 day 601. Largest costs: I1-T13 biological evaluation for a permanent... ($120k, 19%); I1-T16 510(k) submission and FDA review ($105k, 17%); I1-T14 sterilization validation ($52k, 8%).

![Gantt chart of I1-interbody-cage](figures/gantt_I1-interbody-cage.png)
<!-- END generated: drivers I1-interbody-cage -->

### `E2-cooled-vane`: cooled first-stage vane (Siemens SGT-800 vane 1, nickel superalloy)

**The real part.** Siemens Energy redesigned SGT-800 vane 1 for printing and built it on an EOS M400-4
([GT2023-103771](https://doi.org/10.1115/gt2023-103771)).
- **Quality checks after printing:** a metallurgical cut-up, a hot-air thermography test and a water test.
- **Engine test:** a full-load engine test with thermocouples and thermo-crystals, which showed more than 20 % less
  cooling air and an average metal temperature 56 C below the cast vane's.

The closest service record is PSM's printed row-1 vanes, part of its GTOP7 upgrade:
- **Service:** two Siemens SGT6-5000F units at Vistra's Ontelaunee plant, a 10 MW gain, and more than 25,000 h, close
  to the full 32,000 h planned run ([GT2023-102648](https://doi.org/10.1115/gt2023-102648), open copy at
  [OSTI](https://www.osti.gov/biblio/1999065)).
- **Alloy:** PSM's "own proprietary powder alloy" ([CCJ](https://www.ccj-online.com/ccj-65/special-closed-sessions-psm/)),
  not named in public, as thread 4 ([#639](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/639)) noted.
  GT2023-102648, which reports the vanes' service, tests ABD-900AM against cast IN939 and an earlier printed IN939
  derivative, finds that a super-solvus heat treatment tripled printed ABD-900AM's creep-rupture life, and calls
  ABD-900AM a candidate for future hot-section parts.

Thread 2 ([#637](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/637)) modeled `E2` as PSM's row-1 vane
at grade C, because no public source gives the SGT-800 vane's dimensions. The route below draws on both records: the
SGT-800 vane's checks and engine test, the PSM vane's service hours, and ABD-900AM's published alloy data. It is the
same either way.

**Rules and standards.**
- **No public specification covers a printed gamma-prime alloy.** The OEM's alloy and process specifications govern,
  with ASTM F3055 as the template. Its design system rests on creep-rupture, LCF and TMF curves, its coating
  specification and its engine-test specification. For a third-party replacement vane, the plant owner accepts the
  upgrader's release.
- **Test methods:** ASTM E139 (creep rupture), E606 (LCF), E2368 (TMF), E466 (HCF) and E21 (elevated-temperature
  tensile).

**Planned route: design data for a new alloy, led by creep rupture.** DAL's target is a crack-free printable alloy near
50 % gamma prime, which would let printed vanes move to hotter rows
([energy field file](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/ANCHORS.md)),
so the route is a new alloy's:
- **Crack screening** on FT-1 or the Aconity: 40 coupons over composition and scan strategy.
- **Material data:** 3 powder lots and 6 builds with a super-solvus heat treatment, then three tiers of creep rupture
  ([gap 6](#gaps-from-anchors_nextmd-answered)), LCF, TMF, HCF, oxidation and hot corrosion, and coating compatibility.
- **The part sequence:** CT, water flow and thermography, cut-up, coating, the part's share of an engine validation, and
  a lead row-1 set in a customer engine.
- **Geometry first.** Every energy-catalog vane is grade D, so `ANCHORS_NEXT.md` asks for a row-1 vane rebuilt to
  grade C or better from public papers and patents before the part tests (E2-T01). Thread 2 has rebuilt PSM's row-1
  vane at grade C ([#637](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/637)): 176.4 x 305.0 x
  244.2 mm and 838.5 cm3 of metal, about 6.9 kg (est.,
  [`RECONSTRUCTION.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/95775afb9b9c4d86c3dd5d40c7f387c3ce348623/assemblies/cross-field/vane/psm-gtop7-abd900-am-row1-vane/RECONSTRUCTION.md)).
  Two fit side by side on the 400 x 400 mm plate of an EOS M 400-4, the machine Siemens Energy used, so E2-T01's four
  vanes take two builds. Each build is 250 mm tall and an estimated 50-100 machine hours, by EOS's published IN718
  rate. That puts E2-T01 at $25,000-98,000 (est.) with HIP, heat treatment and machining, rather than at the
  coupon-build rate. The row's `estimate_method` gives the assumptions. At 305 mm long, the vane also needs a
  large-part CT, so E2-T02 scans the four at R-CT-L, the rate N1-T02 uses for the 214 mm nozzle: $12,000-48,000 and
  10-30 days (est.).

**Reduced route.** Print a published alloy whose database a partner already holds (ABD-900AM has more than 67,000 h of
creep data, [AM-EPRI 2024](https://doi.org/10.31399/asm.cp.am-epri-2024p0074)). The program then needs only an
equivalence set on the new machine and shorter confirmatory rupture tests. That gives up DAL's own alloy.

<!-- BEGIN generated: specimens E2-cooled-vane -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| E2-M01 | Powder lot acceptance for the candidate gamma-prime alloy: chemistry including the crack-sensitive minor elements (C, B, Zr, Si), O, N, S; size and flow (3 lots) | new-alloy spec (3 lots) | 3 powder lots | n/a | n/a | n/a | BYU + outside |
| E2-M02 | Room-temperature tensile, XY and Z | new-alloy design data (S-basis-sized) | 20 specimens | 200 | 60 | 20 | BYU + outside |
| E2-M03 | Elevated-temperature tensile at three temperatures across the vane's range, XY and Z | indirect (ratio to RT) | 18 specimens | 18 | 18 | 6 | outside |
| E2-M04 | Creep rupture, short term (to about 1,000 h): 3 temperatures x 3 stresses x 2 orientations, over the 3 lots | new-alloy design data | 18 specimens | n/a | n/a | n/a | outside |
| E2-M05 | Creep rupture, intermediate (3,000-10,000 h): provisional Larson-Miller curve with running tests treated as right-censored | provisional design curve | 12 specimens | n/a | n/a | n/a | outside |
| E2-M06 | Creep rupture, long term (10,000-30,000 h): 3 lots x 3 stresses, running past release; each failure or runout updates the design curve | confirmation of the design curve | 9 specimens | n/a | n/a | n/a | outside |
| E2-M07 | Strain-controlled low-cycle fatigue at the vane's wall temperatures, XY and Z | design curves (E739 design level) | 24 specimens | 48 | 24 | 12 | outside |
| E2-M08 | Thermomechanical fatigue, out of phase (the cooled wall's strain cycle) | design curves | 12 specimens | n/a | n/a | n/a | outside |
| E2-M09 | High-cycle fatigue at temperature with the as-built channel surface | design curves | 12 specimens | 24 | 12 | 6 | outside |
| E2-M10 | Cyclic oxidation (1,000-1,100 C) and type I hot corrosion (about 900 C) screening | screening | 12 coupons | n/a | n/a | n/a | BYU + outside |
| E2-M11 | Coating compatibility: MCrAlY bond coat and thermal barrier coat on printed coupons, furnace cycle test, interdiffusion | coating qualification | 6 coupons | n/a | n/a | n/a | outside |
| E2-M12 | Chemistry, density, gamma-prime fraction, grain structure and crack check (2 per build) | process control | 12 specimens | n/a | n/a | n/a | BYU |
<!-- END generated: specimens E2-cooled-vane -->

<!-- BEGIN generated: drivers E2-cooled-vane -->
**Mid case: 1,292 days and $1.5M** (low 645 days and $485k; high 1,940 days and $2.5M). Gates in the mid case: G1 day 20, G2 day 200, G3 day 500, G4 day 500, G5 day 1,292. Largest costs: E2-T06 engine validation ($300k, 20%); E2-M06 creep rupture, long term (10,000-30,000 h) ($238k, 16%); E2-T07 field validation ($175k, 12%).

![Gantt chart of E2-cooled-vane](figures/gantt_E2-cooled-vane.png)
<!-- END generated: drivers E2-cooled-vane -->

### `N2-irradiation-capsule`: irradiation-test capsule (ORNL LPBF 316H HFIR rabbit)

**The real part.** ORNL printed rabbit capsules in 316H (and pressure-limiting caps in 316L) for HFIR's hydraulic tube.
- **The capsule** is 64 mm long and about 11 mm across, with a 9.520 mm bore
  ([nuclear field file](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/ornl-lpbf-316h-hfir-rabbit-irradiation-capsule/RECONSTRUCTION.md)).
- **The record** ([ORNL/TM-2025/4179](https://www.osti.gov/biblio/3002136)):
  - printing on a Concept Laser M2 (48 full-length capsules; 20 capsule sets in 17 h);
  - XCT, and burst tests at ORNL ([gap 1](#gaps-from-anchors_nextmd-answered));
  - electron-beam-welded caps;
  - a revised Experiment Authorization Bases Document under NQA-1, which credits 316L's lower minimum strength for both
    alloys.
- **Irradiation:** two printed capsules came through a month-long HFIR irradiation intact
  ([ORNL, July 2025](https://www.ornl.gov/news/3d-printed-steel-capsules-endure-nuclear-reactor-testing)). Each had one
  25-day cycle at about 1 dpa; one then went back for a second cycle, about 2 dpa, and neither showed deformation or a
  containment breach ([ORNL/TM-2025/3953](https://www.osti.gov/biblio/2588255)). The AMMT
  roadmap says the capsule was "designed, printed, and qualified for insertion into HFIR" and calls it "the first
  additively manufactured component to function as a safety critical pressure-boundary component within HFIR"
  ([AMMT roadmap 2025](https://doi.org/10.2172/3001694), p. 49).

**Rules and standards.**
- **The reactor's experiment safety basis.** For HFIR, every capsule goes through the reactor's routine review: its
  materials, mass, heat load and stored energy are compared with HFIR-approved safety calculations, and the package goes
  to HFIR quality assurance, safety and operations ([ORNL/TM-2026/4484](https://doi.org/10.2172/3362854)). A new
  printed pressure boundary also needed revised drawings and a revised authorization basis.
- **Quality program:** [ASME NQA-1](https://www.asme.org/codes-standards/find-codes-standards/nqa-1-quality-assurance-requirements-nuclear-facility-applications),
  which ORNL's capsule work followed. DOE's quality assurance order asks each contractor program to rest on a
  consensus standard of this kind
  ([DOE O 414.1F](https://www.energy.gov/documents/doe-o-414-1-fquality-assurance2026-07-23pdf), August 2026, which
  replaced 414.1E).
- **The draft ASME Section III Division 5 code case for LPBF 316H** ([ANL-AMMT-028](https://www.osti.gov/biblio/3729583),
  September 2026) is for structural components of high-temperature reactors.
  - Scope: below 649 C and 100,000 h, solution-annealed material.
  - Basis: data from 3 sites, 3 machine types and 5 powder lots (over 120 tension, 90 creep and 70 cyclic tests).
  - Requirements: at least 15 tension tests per test temperature in process qualification, 15 at each of 2
    temperatures in component qualification, and 5 witness samples per production build (2 tension, 2 creep-fatigue,
    1 chemistry).
  - A capsule does not need it. The matrix shows its counts in N2-M02's A and B columns for comparison.

**Planned route: the experiment safety basis, as ORNL did it.**
- **Process:** an NQA-1 procurement or dedication plan, the print and weld procedures, and witness bars.
- **The part sequence:** dimensions, CT, burst tests of sample capsules, a pressure test and a helium leak test of every
  insertion capsule, and the thermal analysis. Then the authorization, a first irradiation of two capsules, PIE, and
  acceptance for routine use.
- **Spares.** In ORNL's 2026 round robin, 3 of 8 welded capsules failed the first leak test and were cut open and
  rebuilt (ORNL/TM-2026/4484), so the plan prints 20 sets for 6 insertions.
- **Where it prints.** FT-1 is 11-15 mm tall, so it prints the 64 mm capsule whole only lying down; standing capsules
  need a taller machine (the Aconity MIDI or a qualified printer).
- **Getting reactor time.** Outside ORNL's own programs, the first irradiation (N2-T09) comes through an NSUF award or
  a DOE program.
  - NSUF's rapid turnaround experiments, with calls twice a year, exclude irradiations "that require use of" ATR, MITR,
    TREAT or HFIR "due to expense/duration" ([INL/MIS-26-92094](https://nrds.inl.gov/dataset/2026_nsuf_annual_program_review), May 2026). Thread 4
    ([#639](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/639)) caught this in an earlier version
    of N2-T09.
  - That leaves DOE-NE's annual CINR call. In FY2026 ([DE-FOA-0003538](https://simpler.grants.gov/opportunity/5ddbd197-91c8-456e-8474-151dd852b15a)), letters of intent were due January 5,
    2026, selections were expected September 30, 2026 and awards start February 1, 2027: about 13 months.
  - Its access-only topic (NSUF-2) takes university, national laboratory or industry leads and offered up to 3 awards,
    about $6 million of access value in all, with no money to the investigator. A university lead can instead ask for
    access with R&D money (NSUF-1, up to $1 million).
  - Awards with irradiation and PIE may run up to seven years, and the results must be published through OSTI.
  - The 13 months are not in the totals, which assume no waiting for money (Limits). If the letter of intent goes in on
    the program's first day, the award starts around day 390, about 135 days after the mid case's authorization
    (N2-T08 ends on day 256), so the mid case would grow from 518 days to about 650. A program that starts just after
    a call's deadline waits up to a year more (this plan's arithmetic).

**Reduced route.** Once a printed design is accepted for routine use, later capsules of that design need only the
per-capsule checks (dimensions, pressure test, leak test, the routine safety review), at roughly the cost of a
machined capsule (judgment).

<!-- BEGIN generated: specimens N2-irradiation-capsule -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| N2-M01 | Powder lot acceptance, 316H (C 0.04-0.10 wt %) or 316L: chemistry, O, N, size and flow (2 lots) | spec acceptance | 2 powder lots | n/a | n/a | n/a | BYU + outside |
| N2-M02 | Room-temperature tensile of witness bars from each build | experiment safety basis (316L minimums credited) | 6 specimens | 60 | 30 | 6 | BYU + outside |
| N2-M03 | Tensile at the irradiation temperature, witness bars | experiment safety basis | 6 specimens | 30 | 30 | 6 | outside |
| N2-M04 | Density, porosity (CT of thin-wall coupons) and microstructure | process control | 6 specimens | n/a | n/a | n/a | BYU |
| N2-M05 | Chemistry of printed material: C (the 316H range), O, N | spec acceptance | 2 samples | n/a | n/a | n/a | BYU + outside |
<!-- END generated: specimens N2-irradiation-capsule -->

<!-- BEGIN generated: drivers N2-irradiation-capsule -->
**Mid case: 518 days and $489k** (low 221 days and $132k; high 815 days and $846k). Gates in the mid case: G1 day 20, G2 day 112, G3 day 112, G4 day 180, G5 day 518. Largest costs: N2-T09 first irradiation ($170k, 35%); N2-T10 post-irradiation examination ($70k, 14%); N2-P01 quality program for the experiment hardware ($60k, 12%).

![Gantt chart of N2-irradiation-capsule](figures/gantt_N2-irradiation-capsule.png)
<!-- END generated: drivers N2-irradiation-capsule -->

### `I3-patient-specific`: patient-specific implant (KLS Martin IPS mandible plate, Ti-6Al-4V)

**The real part.** FDA cleared KLS Martin's Individual Patient Solutions as
[510(k) K163579](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K163579.pdf) in November 2017.
- **Classification:** product code JEY, 21 CFR 872.4760.
- **Material and process:** laser-sintered Ti-6Al-4V or machined CP titanium, inside a stated design envelope
  ([gap 7](#gaps-from-anchors_nextmd-answered)).
- **Performance data:**
  - every design iteration checked by a virtual fit over the patient's 3D model;
  - ASTM F382 bending and bending fatigue of printed plates against machined predicate plates;
  - validation of the end user's steam cycle (ISO 17665-1, SAL 1e-6, biological-indicator overkill), since the
    plates ship non-sterile;
  - an ISO 10993 battery;
  - no clinical testing.

**Rules and standards.**
- **FDA:** the AM guidance's patient-matched section (an envelope of minimum and maximum dimensions and performance
  limits, set before patient matching; worst-case devices tested and measured) and
  [21 CFR 872.4760](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-872/subpart-E/section-872.4760).
- **Standards:** [ASTM F382-24](https://store.astm.org/f0382-24.html), ISO 10993-1, ISO 17665-1, and the MR safety standards.
- **Quality system:** 21 CFR 820 (the QMSR, with ISO 13485:2016, since February 2026), with a production record for
  every device.
- **HDE, for a device with no predicate.** The other route is a humanitarian use device and an HDE
  ([FDA's HDE guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/humanitarian-device-exemption-hde-program)).
  It shows probable benefit rather than substantial equivalence, as the Patient Specific Talus Spacer did
  ([H200001](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001)).

**Planned route: a 510(k) for the envelope, then a release of every patient's device.**
- **Process:** IQ/OQ/PQ, the envelope and its validated automated check, build mapping, finishing and cleaning, and the
  steam validation.
- **Device tests** on worst-case plates (thinnest, longest, tightest curvature): F382 static and fatigue against the
  predicate, ISO 10993 and MR safety.
- **The per-patient release** (I3-T08) is the twin's pass-or-fail envelope gate in practice.

**Reduced route.** Adding a new anatomy (a cranial plate, say) to a cleared system means testing that anatomy's worst
case. The process and biocompatibility work carry over (judgment).

<!-- BEGIN generated: specimens I3-patient-specific -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| I3-M01 | Powder lot acceptance, Ti-6Al-4V (ELI): chemistry with oxygen at most 0.13 wt %, N, H, size and flow (2 lots) | spec acceptance | 2 powder lots | n/a | n/a | n/a | BYU + outside |
| I3-M02 | Room-temperature tensile of printed Ti-6Al-4V, XY, Z and 45 deg, against ASTM F136 / F3001 minimums | point design | 30 specimens | 300 | 90 | 15 | BYU + outside |
| I3-M03 | Axial high-cycle fatigue of printed Ti-6Al-4V, machined and as-built (2 curves) | design curves (E739 design level) | 24 specimens | 48 | 24 | 12 | BYU + outside |
| I3-M04 | Chemistry of printed material (O, N, H, C, Fe) | spec acceptance | 3 samples | n/a | n/a | n/a | BYU + outside |
| I3-M05 | Density and microstructure | process control | 6 specimens | n/a | n/a | n/a | BYU |
<!-- END generated: specimens I3-patient-specific -->

<!-- BEGIN generated: drivers I3-patient-specific -->
**Mid case: 546 days and $472k** (low 302 days and $149k; high 790 days and $796k). Gates in the mid case: G1 day 20, G2 day 205, G3 day 248, G4 day 345, G5 day 546. Largest costs: I3-T05 biological evaluation (ISO 10993) ($120k, 25%); I3-T07 510(k) for the patient-specific system ($105k, 22%); I3-P01 process validation of the LPBF line ($50k, 11%).

![Gantt chart of I3-patient-specific](figures/gantt_I3-patient-specific.png)
<!-- END generated: drivers I3-patient-specific -->

### `N1-debris-filter`: debris-filtering bottom nozzle (Westinghouse AMBN, IN718)

**The real part.** Westinghouse's additively manufactured bottom nozzle
([flysheet](https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf)):
- **Material and performance:** Alloy 718 in place of 304 stainless; debris resistance up from 65 % to 96 % in
  small-debris tests; a mesh that filters particles up to 13 times smaller; pressure drop equal to existing bottom
  nozzles.
- **Service so far:** 8 lead use assemblies at two US utilities. Four were examined in fall 2025 and reinserted, under
  10 CFR 50.59.
- **Next:** region-reload readiness targeted for 2028.

Westinghouse's public route for printed fuel hardware comes from its thimble plugging device
([ML20344A013](https://www.nrc.gov/docs/ML2034/ML20344A013.pdf)):
- about 50 tensile specimens each of printed 316 and 718, tested unirradiated and after irradiation in MITR, at room
  temperature and 572 F (the deck does not say how many of the 50 were irradiated);
- autoclave tests from 2016 to 2018;
- three confirmatory builds;
- axial pull, lateral bending and weld tests;
- dye penetrant, 50x microstructure, density and E8 bars;
- a PIE plan, and a lead-assembly plan of 4 to 8 with GSI-191 testing.

**Rules and standards.**
- **Quality and licensing:**
  - [10 CFR 50 Appendix B](https://www.ecfr.gov/current/title-10/chapter-I/part-50/appendix-Appendix%20B%20to%20Part%2050) for the
    vendor's quality program;
  - [10 CFR 50.59](https://www.ecfr.gov/current/title-10/section-50.59) for the utility's
    change evaluation;
  - the plant's Technical Specifications on lead assemblies. Standard Technical Specification 4.2.1 lets a limited
    number of lead test assemblies that have not completed representative testing go into nonlimiting core regions
    ([NRC, 2019](https://www.govinfo.gov/content/pkg/FR-2019-07-03/html/2019-14132.htm)).
- **NRC guidance** for advanced manufacturing: [NRC AMT](https://www.nrc.gov/reactors/power/amts.html), including the
  LPBF guidelines (ML21074A040).
- **The fuel vendor's material and component specifications,** cobalt included
  ([gap 3](#gaps-from-anchors_nextmd-answered)).

**Planned route: the fuel vendor's qualification, then lead use.**
- **Process:** supplier qualification under the vendor's Appendix B program, and a strut-scale process window. The
  field file's go criterion is strut diameter within about 10 %; Westinghouse's patent gives struts of 0.13-1.9 mm.
  Then three confirmatory builds.
- **Material data:** unirradiated and irradiated tensile, autoclave tests, and strut mechanics and fatigue.
- **Nozzle tests:** CT, dye penetrant, mechanical tests, and four loop campaigns
  ([gap 2](#gaps-from-anchors_nextmd-answered)): pressure drop, debris capture, flow endurance, and GSI-191.
- **Approval for service:** the 50.59 package, 8 lead use nozzles, one or two cycles with poolside inspections, and the
  region-reload review. For comparison, four printed channel fasteners (fuel-assembly hardware) went into Browns Ferry
  in April 2021 for three full cycles and come out in April 2027 for examination at ORNL. ORNL calls them "the
  first-ever additively manufactured safety-related parts/components to go into a nuclear reactor"
  ([ORNL/TM-2021/2210](https://doi.org/10.2172/1824955), section 2.5.2).
- **One nozzle per build.** The nuclear field file's grade C nozzle is 214.0 x 214.0 x 70.0 mm and 577.7 cm3, about
  4.7 kg of 718
  ([`RECONSTRUCTION.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d9014e48389786574d156a84aec4c579cd5c0dcd/reference-parts/nuclear-fission/westinghouse-am-bottom-nozzle-ambn-farley/RECONSTRUCTION.md);
  its 68 mm height is an estimate, +-15 mm).
  - **The machine.** Westinghouse "owns one (1) EOS M 290 machine for printing in metal with access to additional
    machines at the same facility", with a 250 x 250 x 325 mm build volume
    ([ML23324A243](https://www.nrc.gov/docs/ML2332/ML23324A243.pdf), slide 5). The slides name no larger machine, no
    other public source found here does, and a 400 x 400 mm plate (EOS M 400-4) would also take only one.
  - **How many fit.** Standing on its legs, one nozzle fills the M 290's plate. On their sides three would fit, but the
    10.4 mm cells would then print as flat, unsupported roofs (judgment).
  - **N1-T01's three nozzles therefore take three builds.** Each is an estimated 70-140 machine hours, from EOS's IN718
    rate on the M 290 (4.2 mm3/s at 40 um,
    [data sheet](https://eos.info/05-datasheet-images/Assets_MDS_Metal/EOS_NickelAlloy_IN718/Material_DataSheet_EOS_NickelAlloy_IN718_en.pdf)).
    With heat treatment and machining the row comes to $40,500-159,000 and 30-80 days (est.). It was two builds at the
    coupon-build rate.
  - **The 8 lead use nozzles (N1-T10) are a build each too,** so `R-LUAFAB` is now $17,300-71,000 a nozzle (est.). It
    had been built on the field file's $4,000-13,000 per nozzle, which is a nozzle's value at volume (3-10 % of an
    assembly's fabrication price), not a cost from machine time. At R-BUILD's service-bureau rate, one M 290 build
    alone costs more than that value; an in-house machine hour costs less (estimate).

**Reduced route.** A second printed nozzle design from the same vendor, machine and powder reuses the material data
(irradiated tensile, autoclave) and repeats only the nozzle and loop tests and lead use (judgment). That saves
N1-M05, the largest single cost.

<!-- BEGIN generated: specimens N1-debris-filter -->
| Row | Test | Route | Planned | A-basis program | B-basis program | Reduced route | Who |
|---|---|---|---|---|---|---|---|
| N1-M01 | Powder lot acceptance, IN718 with the fuel vendor's cobalt limit: chemistry including Co, O, N; size and flow (3 lots) | fuel vendor material spec | 3 powder lots | n/a | n/a | n/a | BYU + outside |
| N1-M02 | Room-temperature tensile of printed 718 (unirradiated baseline), XY and Z | fuel vendor qualification | 20 specimens | 200 | 60 | 10 | BYU + outside |
| N1-M03 | Tensile at 300 C (572 F), the reactor-inlet range, XY and Z | fuel vendor qualification | 20 specimens | 20 | 20 | 10 | outside |
| N1-M04 | Autoclave corrosion in simulated PWR primary water: weight change and metallography | fuel vendor qualification | 12 coupons | n/a | n/a | n/a | outside |
| N1-M05 | Irradiated tensile of printed 718: about 50 specimens, irradiated in a research reactor and unirradiated controls, tested at RT and 300 C | fuel vendor qualification (Westinghouse precedent) | 50 specimens | n/a | n/a | n/a | outside |
| N1-M06 | Strut and mesh mechanics: strut tensile, mesh crush and lateral impact (a debris-impact surrogate) | strut-scale data set | 20 specimens | n/a | n/a | n/a | BYU + outside |
| N1-M07 | High-cycle fatigue of mesh struts (flow-induced vibration) | strut-scale data set | 12 specimens | 24 | 12 | 6 | BYU + outside |
| N1-M08 | Chemistry of printed material, including Co against the 0.05 wt % planning limit (1 per build) | spec acceptance | 3 samples | n/a | n/a | n/a | BYU + outside |
| N1-M09 | Density, porosity and microstructure | process control | 6 specimens | n/a | n/a | n/a | BYU |
<!-- END generated: specimens N1-debris-filter -->

<!-- BEGIN generated: drivers N1-debris-filter -->
**Mid case: 2,310 days and $3.6M** (low 1,220 days and $1.2M; high 3,400 days and $6.0M). Gates in the mid case: G1 day 20, G2 day 210, G3 day 842, G4 day 842, G5 day 2,310. Largest costs: N1-M05 irradiated tensile of printed 718 ($900k, 25%); N1-T11 lead use ($600k, 17%); N1-T10 fabricate and insert lead use assemblies ($353k, 10%).

![Gantt chart of N1-debris-filter](figures/gantt_N1-debris-filter.png)
<!-- END generated: drivers N1-debris-filter -->

## Material specifications and test methods

They appear in the matrix's `standard` column.

- **Material specifications for the printed alloys:**
  - ASTM F3055 for IN718 (`E1`, `N1`; with ASTM B637's 1.0 % cobalt maximum for wrought 718);
  - ASTM F3001 for Ti-6Al-4V ELI (`I1`, `I3`);
  - ASTM F3184 for 316L, as a methods template for 316H (`N2`).
  - `E2`'s alloy has none.
- **Powder, machines and process:** ISO/ASTM 52907 (powder), ISO/ASTM 52941 and SAE AMS 7032 (machines),
  ISO/ASTM 52902 (test artifacts), ISO/ASTM 52904 (process practice) and ASTM F3301 (heat treatment).
- **Medical device methods:**
  - spine: ASTM F2077, F2267 (with F1839 foam) and F1877 (wear debris);
  - porous structures: ASTM F1854, F1044, F1147, F1160;
  - bone plates: ASTM F382;
  - corrosion: ASTM F2129;
  - MR safety: ASTM F2052, F2213, F2182, F2119;
  - biocompatibility: ISO 10993-1, -5, -10, -11, -17, -18, -23;
  - sterilization: ISO 11135, 11137, 17665-1;
  - packaging and shelf life: ISO 11607, ASTM F88, F1929, F1980, D4169;
  - cleaning: ASTM F3127, ISO 19227;
  - powder reuse: ASTM F3456;
  - quality system: ISO 13485.
- **Mechanical, chemical and inspection methods:**
  - tensile: E8/E8M, E21;
  - fatigue: E466, E606, E2368;
  - creep: E139;
  - chemistry: E1019, E1409, E1447;
  - density: B311;
  - metallography: E3, E112, E1245;
  - CT: E1570, E1695;
  - penetrant: E165, E1417;
  - leak: E499;
  - hydrogen: G142, G129, F1459.

## Specimen counts: what each framework asks for

| Framework | What it asks for | Used for | Source |
|---|---|---|---|
| **FDA cage guidance** (class II special controls, 21 CFR 888.3080) | At least 6 worst-case constructs per static and per dynamic test; a load-cycles curve to 5,000,000 cycles with at least 2 at the lowest load; F2267 subsidence; possibly expulsion, wear or creep | `I1` device tests (8 per dynamic mode planned, 6 per static mode) | [FDA, 2007](https://www.fda.gov/medical-devices/guidance-documents-medical-devices-and-radiation-emitting-products/intervertebral-body-fusion-device-class-ii-special-controls-guidance-industry-and-fda-staff) |
| **K163579** (patient-specific plates) | F382 bending and bending fatigue of printed plates against machined predicates; no clinical data | `I3` device tests (6 printed + 6 predicate per test, judgment) | [K163579](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K163579.pdf) |
| **Draft ASME III-5 code case, LPBF 316H** | Process qualification: at least 15 tension tests per test temperature (at least 5 parallel and 5 perpendicular), at room temperature, design, maximum service and an intermediate temperature; at least 2 creep-fatigue; 1 chemistry. Component qualification: 15 at each of 2 temperatures, 5 metallographic samples. Every production build: 5 witness samples | Comparison for `N2` (A and B columns of N2-M02) | [ANL-AMMT-028](https://www.osti.gov/biblio/3729583) |
| **HFIR experiment safety basis** (as ORNL used it) | Burst tests of sample capsules, a pressure test and leak test of every insertion capsule, dimensional inspection of safety-critical features | `N2` part sequence | [ORNL/TM-2025/4179](https://www.osti.gov/biblio/3002136), [ORNL/TM-2026/4484](https://doi.org/10.2172/3362854) |
| **Westinghouse's printed fuel hardware** | About 50 tensile specimens per alloy, unirradiated and irradiated; three confirmatory builds; mechanical, autoclave and PIE work; 4 to 8 lead assemblies | `N1` material and process rows | [ML20344A013](https://www.nrc.gov/docs/ML2034/ML20344A013.pdf) |
| **MMPDS** (Volume I ch. 9 and Volume II for AM) | A/C-basis 100 samples from 10 heats, 20 lots, 5 machines, 20 builds; B/D-basis 100 from 10/10/5/10; S-basis 30 from 3/3/3/3 | The A, B and reduced columns of the energy parts' tensile rows, and their 3 lots and 6 builds | [MMPDS-01](https://everyspec.com/FAA/FAA-General/DOT-FAA-AR-MMPDS-01-JAN2003_24102/), [MMPDS Volume II](https://www.nrc.gov/docs/ML2332/ML23324A253.pdf) |
| **ASTM E739** (fatigue) | 6-12 specimens per S-N curve for exploratory work, 12-24 for design allowables and reliability | Fatigue rows' A, B and reduced columns (24, 12 and 6 per curve) | ASTM E739 |
| **Creep for a 100,000 h life** | ASME typically asks for 20,000 h tests to justify a 100,000 h design life; ISO 6303 asks for tests past 30,000 h on five casts | `E2` creep tiers | [ANL-AMMT-028](https://www.osti.gov/biblio/3729583), [ISO 6303:1981](https://www.iso.org/standard/12589.html) |

**How the matrix applies them.** The material rows' A, B and reduced columns follow PR 590:
- **A:** 100 per orientation.
- **B:** 30 per orientation, the distribution-free T90/95 minimum of 29 rounded up.
- **Reduced:** named in each row.
- **Fatigue:** E739 levels.

For the medical and nuclear parts, the planned counts come from the rules that govern them (FDA's six constructs, the
safety basis, Westinghouse's precedent), and the A and B columns only show what a full design-value program would cost.
None of the three fields asks for A- or B-basis values for these parts.

## Costs and durations: how the estimates are made

- **Unit rates.** Most rows are `count x unit rate`, plus a fixed part for fixtures or setup, with the unit rates in
  [`rates.csv`](rates.csv).
  - The first 23 rates are PR 590's, unchanged, with their public bases: university rate sheets, commercial list
    prices, and NASA Space Act Agreement values.
  - The rates added for this wave are mostly labeled estimates, because medical, nuclear and turbine test labs rarely
    publish prices.
  - The exceptions: FDA's FY2027 510(k) fee, NAMSA's published range for a biocompatibility panel ($150,000-500,000
    for a full panel, a vendor estimate,
    [NAMSA](https://namsa.com/resources/blog/biocompatibility-cost-strategic-bep-iso-1099312025/); see Limits), and
    the NASA Glenn combustor-rig agreement, which anchors the high-pressure rig.
- **BYU and outside.** For `BYU+outside` rows the low cost is BYU's (internal rates, student labor), and the high cost
  is an accredited lab's.
- **Rows priced as a whole.** Process validation, the envelope software, NQA-1 records, loop campaigns, rig campaigns
  and reviews are each priced as a whole, with the reasoning in `estimate_method`.
- **Whole parts are sized on their reconstructions and the machine each row names.**
  - **Builds that run past `R-BUILD`'s 10-40 machine hours** are priced from machine hours, at its $150-300/h, by
    scaling EOS's published IN718 rates:
    - E2-T01: two vanes a build on an EOS M 400-4;
    - N1-T01 and N1-T10 (`R-LUAFAB`): one nozzle a build on Westinghouse's EOS M 290.
  - **The other whole-part builds fit `R-BUILD`:**
    - E1-T01: four 87 mm injectors in one build.
    - I1-T01: about 20 cages of 28 x 9 x 10 mm a build.
    - N2-T01: 20 capsule sets on one plate, as ORNL printed 20 sets in 17 h. The 64 mm capsules also stand on the
      Aconity MIDI's 170 mm plate.
    - I3-T01: 24 plates in one build. The representative plate is 86 x 29 x 2.5 mm. A straight 320 mm plate, the
      longest the envelope allows, needs the diagonal of a 250 x 250 mm plate or a larger machine; the contract
      manufacturer's machine isn't named.
  - **CT goes by size:**
    - coupon-scale micro-CT on the Versa 620 (`R-CT-C`) for the 28 mm cages and the 64 mm capsules;
    - `R-CT-P` for parts under about 100 mm, such as E1's 87 mm injector;
    - `R-CT-L` for N1's 214 mm nozzle and E2's 305 mm vane.
  - **3D scans** of I3's plates fit `R-METROLOGY`'s 0.25-2 h a part, even at 320 mm (judgment).
- **Durations** are lab queue plus run time, by judgment, with published anchors where they exist:
  - FDA's review: 112 calendar days on average (MDUFA V goal).
  - NAMSA puts a full ISO 10993 panel at 3-18 months (vendor estimate).
  - A 5,000,000-cycle runout takes 6-12 days at 5-10 Hz.
  - Creep tests run for the hours they name: 10,000 h is 14 months.
  - Field validation runs at about 8,000 h a year of baseload.
  - Lead use takes one or two PWR cycles of 18-24 months.

**Cross-checks against published program figures** (none of them a partner's quote):

| Program | Published cost or time | How the matrix compares | Source |
|---|---|---|---|
| Siemens: generating material data for an AM alloy | "several months to multiple years", "several hundred thousand euros up to 1.5 million EUR" | `E2`'s material and process rows come to about $770k mid case and `E1`'s to about $340k (material rows alone: $660k and $210k), so both sit inside that range, `E1` near its low end | [J. Global Power Propuls. Soc., 2018](https://doi.org/10.22261/jgpps.qjls4l) |
| A full ISO 10993 panel for a device | $150,000-500,000 and 3-18 months (vendor estimate) | `I1` and `I3` price $40,000-200,000, the reduced battery a titanium alloy with implant history usually needs | [NAMSA](https://namsa.com/resources/blog/biocompatibility-cost-strategic-bep-iso-1099312025/) |
| FDA 510(k) fee, FY2027 | $28,653 ($7,163 small business) | Inside R-FDA | [Federal Register 2026-15335](https://www.federalregister.gov/documents/2026/07/30/2026-15335/medical-device-user-fee-rates-for-fiscal-year-2027) |
| NASA Glenn full-annular combustor rig campaign | $900,336 in the agreement; $1,370,473 later, from NASA's agreement list as PR 590 cites it | The high end of `E1`'s high-pressure rig | [SAA3-1675](https://www.nasa.gov/saa/domestic/32093_SAA3-1675.pdf), PR 590's `rates.csv` (R-RIG) |
| ORNL's printed capsules | 20 capsule sets printed in 17 h; 48 full-length capsules for the out-of-pile tests; two capsules through a month-long HFIR irradiation | `N2` builds 20 sets in one build (N2-T01) and irradiates two capsules (N2-T09) | [ORNL/TM-2025/4179](https://www.osti.gov/biblio/3002136), [ORNL, July 2025](https://www.ornl.gov/news/3d-printed-steel-capsules-endure-nuclear-reactor-testing) |
| Westinghouse AMBN | Autoclave tests 2016-2018; lead use assemblies 2024; region reload targeted 2028 | `N1`'s mid case is about 6 years from program start, without the technology development that came before Westinghouse's program | [ML20344A013](https://www.nrc.gov/docs/ML2034/ML20344A013.pdf), [flysheet](https://westinghousenuclear.com/media/va3jxssb/ambn-flysheet_v4.pdf) |

## Engine and field tests (`E1` and `E2`)

The aerospace wave left engine-level campaigns out of its totals: consistency check C9 of the issue 568 synthesis
([PR 629](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/629)) made `P1` and `P3` stop at the part's own
tests.
- **Why this wave keeps them.** A land-based turbine part has no certifying authority, and the OEM's release after
  engine and field validation is its approval for service. This wave keeps two rows per energy part, both priced only
  for the part's own share:
  - the engine validation: instrumenting the printed parts, installing them and reducing the data (E1-T08, E2-T06);
  - the field validation of a lead set: borescope inspections, removal inspection and data review (E1-T10, E2-T07).
- **What stays out.** The engine run itself is the OEM's, and the plant's operating hours are the plant's; neither is
  priced.
- **Same as the aerospace wave's other in-service rows.** This matches how PR 590 kept the part-level in-service
  evaluation of `P5` and how `N1` here keeps its lead use (poolside inspections only).

For merging with the aerospace wave, the table gives both totals:

<!-- BEGIN generated: engine -->
| Part | Rows set aside | With them: days low / mid / high | With them: cost low / mid / high | Without them: days low / mid / high | Without them: cost low / mid / high |
|---|---|---|---|---|---|
| `E1-h2-burner` | E1-T08, E1-T10 | 664 / 1,143 / 1,622 | $666k / $2.0M / $3.4M | 269 / 520 / 772 | $516k / $1.5M / $2.6M |
| `E2-cooled-vane` | E2-T06, E2-T07 | 645 / 1,292 / 1,940 | $485k / $1.5M / $2.5M | 520 / 1,035 / 1,550 | $335k / $1.0M / $1.7M |
<!-- END generated: engine -->

Without those rows, `E2`'s calendar is set by the long rupture tests (E2-M06), which run on after release.

## Alternates considered

The hand-off allowed two swaps if the data argued for them. Neither is made, and all five threads keep the six IDs.

- **`N1-debris-filter` against `T3-vet-tta-cage` (medical instruments, PR 619): keep the nozzle.**
  - The AMBN's route is the most completely published of the nuclear parts: NRC workshop slides, the flysheet's test
    results and lead use. It is the only part in the wave that needs 10 CFR 50 Appendix B and lead use, which no other
    anchor covers.
  - The veterinary cage's route is lighter: the medical-instruments field file notes no FDA premarket review of
    animal devices
    ([PR 619](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/619)). It would also repeat `I1`'s lattice
    and cage-test questions without a regulator's test list behind them.
- **`E2-cooled-vane` against `E3-sour-valve-trim` (energy): keep the vane.**
  - The vane is where `ANCHORS_NEXT.md` puts DAL's alloy work (a crack-free gamma-prime alloy), and its qualification
    turns on creep, the gap this thread was asked to answer.
  - The valve trim has standards (API 20S, DNV-ST-B203), but printed 718 is not in NACE MR0175/ISO 15156. Every
    sour-service use is qualified case by case
    ([energy field file](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/74b8cb1f3d0e4de1631658f0802a3a323307c8c7/reference-parts/energy/ANCHORS.md)),
    and its material tests (718 chemistry, heat treatment, hardness) overlap `N1`'s and `E1`'s.

## Limits

- **Estimates, not quotes.** Unit rates are public prices or agreement values where they exist and labeled estimates
  elsewhere (`rates.csv` says which). No partner's quote or rate is used, and no lab named here was contacted.
- **Unlimited lab capacity and no waiting for money.** Real programs serialize tests that share a frame, a loop or a
  reactor cycle, and wait on contracts and award calls (for `N2`'s reactor time, about 13 months from letter of intent
  to award). Both push the calendar toward the high case or beyond.
- **No failures.** A failed test repeats on the critical path, often with a new build. The capsule leak tests show
  how common that is (3 of 8).
- **One design, one machine, one powder supplier.** A second machine or powder source needs its own process
  qualification and an equivalence check.
- **The per-patient release (`I3`) repeats for every device.** Only the first is in the totals.
- **Reactor and engine time are not priced.** NSUF gives reactor and hot-cell access at no cost to the researcher
  ([NSUF, 2026](https://nrds.inl.gov/dataset/d8790f41-cbdd-438a-89f1-5c2158bdfd45/resource/846661fa-0806-4917-8366-c27b809b78e2/download/nsuf-user-access-opportunities-foundations-of-irradiations-2026.pdf));
  the matrix prices handling and examination only (`R-IRR` and `R-PIE` are estimates). Engine runs and plant hours belong
  to the OEM and the plant.
- **What is not public.**
  - A fuel vendor's cobalt limit for a printed 718 nozzle (the public figures are 0.10 % from 1982 and 0.05 % from a
    2012 industry report, quoted by ORNL in 2021).
  - A per-capsule HFIR price.
  - Loop-campaign prices.
  - OEM rig and engine specifications.
- **Pages that block automated reading.** A few pages showed the runner a bot check, even through the lab's network,
  and none was worked around.
  - NAMSA's post on biocompatibility costs is one, so its range ($150,000-500,000 and 3-18 months for a full panel)
    comes from a search engine's extract of the post, not from the page itself. No archived copy exists.
  - NSUF's own site is another; its terms here come from its 2026 slides on INL's data repository instead.
  - The E3S Web of Conferences site is another (a captcha). The Stuttgart injector's print settings and rig conditions
    (`E1`) are as the energy field file read them from E3S 01012 (sec. 3.4 and Tables 2-4, CC BY); the abstract,
    which is open on Crossref, confirms only the paper's subject.
  - iso.org is another. ISO 6303's clause 4.5.4 and Table 2 (gap 6) were read in the public preview on
    [iTeh Standards](https://standards.iteh.ai/catalog/standards/iso/e6ce6586-b23c-4795-887d-c21596b170b2/iso-6303-1981),
    and the links point to ISO's page for the standard.
  - ScienceDirect refused the runner, so the KEPCO NF debris paper was read on KoreaScience.
- **Standards versions.** FDA guidances as posted on fda.gov in December 2026 and the eCFR of December 2026. The ASTM
  versions active on ASTM's store in December 2026: F2077-24, F2267-24, F1877-24, F382-24, F3001-14(2021),
  F3055-14a(2021) and F3456-22. Not read: the full texts of ASTM F2077, F3001, F3055 and F382 (paywalled). Their
  requirements here come from FDA documents, 510(k) summaries and papers that quote them.
- **Edison.** The five answers in [`edison/`](edison/) were used as leads, and only numbers checked against a primary
  source went into the matrix. The second round (`nuclear-2`, `medical-2`) led to the HERMES loops, the Browns Ferry
  channel fasteners, the 175-reuse powder study and the 18 quality-control gates, each checked before use. Not used:
  - the minimum tensile properties of ASTM F3055, quoted from a secondary paper and not checked;
  - an "ECCC and ISO 6303" rule on test length: ISO 6303's part was then checked in the standard's public preview and
    is in gap 6; ECCC's own wording was not read;
  - industry durations given without sources;
  - a cobalt limit of 0.05 wt % for in-core stainless steel, which the answer itself calls proprietary and unconfirmed
    (the 0.05 % used in gap 3 is ORNL's figure for nickel alloys, found separately);
  - figures from inside the 2026 powder study that its abstract doesn't give (oxygen as a share of the limit, nitrogen,
    hydrogen).

  The nuclear answer said the AMBN's test counts and dates were not public; the Westinghouse flysheet and NRC slides
  above give them.

## Sources

[`sources.csv`](sources.csv) lists every source key used in the matrix with its title and link, and
[`rates.csv`](rates.csv) gives the basis of every unit rate. The primary documents behind this README:

- **FDA and the eCFR:**
  - FDA's AM guidance (2017), cage guidance (2007), porous-surface guidance (1994), ISO 10993-1, sterility, MR and HDE
    guidances;
  - 510(k) summaries K152304 and K163579, and HDE H200001;
  - the MDUFA V commitment letter and the FY2027 user-fee notice;
  - 21 CFR 820 (the QMSR, effective February 2026), 872.4760, 888.3080 and 814 Subpart H.
- **Medical literature:** the powder-reuse studies in Metals (2020), Materials (2022) and IJAMT (2026), and the 18
  quality-control gates for patient-specific implants (Materials, 2019).
- **NRC and the nuclear record:**
  - 10 CFR 50 Appendix B and 50.59, the NRC's AMT pages, and the 2019 notice on lead test assemblies;
  - Westinghouse's NRC workshop slides (ML20344A013, ML23324A243) and the AMBN flysheet;
  - EPRI NP-2681 and ORNL/SPR-2021/2093 (cobalt);
  - ORNL/TM-2025/3953, ORNL/TM-2025/4179, ORNL/TM-2026/4484 and ORNL/TM-2018/897 (capsules), and ORNL/TM-2021/2210 (the Browns Ferry
    channel fasteners);
  - ANL-AMMT-028 (the draft code case) and DOE O 414.1F;
  - reactor access: NSUF's 2026 user-access slides and its May 2026 rapid-turnaround review (INL/MIS-26-92094), and
    DOE's FY2026 CINR call (DE-FOA-0003538);
  - the loops: KAERI/TR-248/92, KAERI's PLUTO and hydraulic-loop papers (Korean Nuclear Society, 2006 and 2014),
    KEPCO Nuclear Fuel's debris-filtering method (NET, 2018), CEA's HERMES loops, and WCAP-17057-NP (GSI-191
    fuel-assembly tests);
  - IAEA NF-T-2.5.
- **Energy:**
  - GT2023-103771 (SGT-800 vane), GT2023-102648 (PSM's vanes in service, ABD-900AM creep), the CCJ report on PSM's
    vane program and the AM-EPRI 2024 creep paper;
  - E3S Web Conf. 663 papers 01011 and 01012, and Siemens' 2018 release on the Philippsthal burner;
  - the HYFLEXPOWER releases;
  - the Siemens framework paper on material data cost;
  - for sizing the whole-part builds: EOS's M 400-4 system data sheet and IN718 material data sheet (its M 400-4 and
    M 290 rates), thread 2's grade C vane reconstruction (PR 641) for E2-T01 and E2-T02, and the nuclear field file's
    AMBN reconstruction with Westinghouse's 2023 NRC slides (one EOS M 290) for N1-T01 and N1-T10;
  - for creep extrapolation, ANL-AMMT-028's statement of ASME practice and ISO 6303:1981 (clause 4.5.4 and Table 2, in
    the publisher's public preview).
- **This wave's field files:** energy (PR 618), medical implants (PR 600), nuclear fission (PR 589), pinned to the
  commits `ANCHORS_NEXT.md` links, and DAL's equipment list in the Genesis proposal.
