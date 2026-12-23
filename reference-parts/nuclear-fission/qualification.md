# Qualifying metal AM parts for nuclear fission: regulators, code cases and irradiation data

Part of the nuclear-fission reference parts (issue 576). This page summarizes the routes by which a printed metal
part gets into a reactor or a nuclear plant, where the ASME code work stands, what the NRC has published, and the
irradiation data on printed 316L, 316H, Alloy 718, Grade 91/92 and ODS steels. Each part's own route is in the
`regulator` column of [`catalog.md`](catalog.md). Status is as read on 2026-12-17 from the public sources linked
below. Where we could not confirm a fact (for example an approval date), we say so rather than guess.

## 1. How printed parts have actually entered reactors so far

Every printed metal part we found in an operating reactor or plant went in **without an AM code case**. Nearly all
were non-pressure-boundary parts. The exceptions are Neles's 3D-printed valve housing, a pressure-retaining body
field-tested at Olkiluoto from 2021 in a service the sources do not name, and ORNL's LPBF 316H irradiation capsules,
which served as sealed pressure and containment boundaries in the HFIR research reactor under HFIR's own insertion
qualification (DOE, not NRC). The parts were either reviewed under the plant's change process (in the US, 10 CFR
50.59) or loaded as lead test assemblies and harvested for inspection:

| Part | Plant | Route | Source |
|---|---|---|---|
| Thimble plugging device, LPBF 316L rodlets on a wrought 304 base plate (Westinghouse) | Byron Unit 1, spring 2020 outage (March 2020). The NRC's 2025 slides (slide 8) say Unit 2; the NRC AMT page, Westinghouse and the NEUP abstract say Unit 1 | 10 CFR 50.59: equivalent in form, fit and function, no Technical Specification change; removed fall 2024 after about 1.8 dpa (est.) for post-irradiation examination | [NRC AMT page](https://www.nrc.gov/reactors/power/amts.html); Westinghouse NRC decks [ML20344A013](https://www.nrc.gov/docs/ML2034/ML20344A013.pdf) and [ML23324A243](https://www.nrc.gov/docs/ML2332/ML23324A243.pdf); [INL NEUP 2025 abstract](https://neup.inl.gov/content/uploads/14/2026/03/2025-CFA-Project-Abstract-25-34084-1.pdf); [row](westinghouse-am-thimble-plugging-device-byron-1/RECONSTRUCTION.md) |
| Four LPBF stainless channel fasteners on ATRIUM 10XM fuel (Framatome, printed by ORNL) | Browns Ferry Unit 2, April 2021 | not named for this part (est.: 10 CFR 50.59, the route the NRC gives for "a couple of components" in US plants, slide 6); one harvested each cycle from 2023 to 2027 | [NRC AMT page](https://www.nrc.gov/reactors/power/amts.html); [NRC slides, April 2025](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf), slide 8; [row](ornl-framatome-am-channel-fastener-browns-ferry-2/RECONSTRUCTION.md) |
| Debris-filtering bottom nozzles (AMBN), LPBF Alloy 718 (Westinghouse) | Farley, lead use assemblies since spring 2024, and a second US plant | 10 CFR 50.59, lead use assemblies; licensing support included GSI-191 testing, coordinated with the NRC | [row](westinghouse-am-bottom-nozzle-ambn-farley/RECONSTRUCTION.md) |
| Others (Krško impeller 2017, Gösgen fuel-assembly parts 2019 (which parts is not stated), Neles valve housing at Olkiluoto 2021, Olkiluoto 2 and Oskarshamn 3 debris filters 2022, Forsmark 3 tie plate grids 2022, VVER-440 flow plates in serial production from 2023, Ringhals 4 anti-debris filters 2024, Saeul 1 impeller 2025, the Leibstadt piping bracket (date not stated), and spares at Dukovany, Ringhals 3 and 4, Belleville-sur-Loire and Daya Bay) | see [`catalog.md`](catalog.md) | not stated in the cited sources (each row's `regulator`) | each row's sources |

The NRC's own summary (April 2025): "A couple of components have been introduced into US plants using the 50.59
process". It calls codes and standards development "a key enabler", says "limited data is a challenge, esp.
environmental effects (corrosion, irradiation)", and calls effective and reliable NDE critical
([slides](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf), slide 6).

**Outside the US.** For the non-US rows in the catalog, the cited sources never describe a licensing step. Most
rows' `regulator` reads "route not stated"; the others say there is no AM route yet (Russia), that no approval was
sought (the NUCOBAM demonstrators), or nothing at all (the KSB and Sulzer impellers). What the sources do say falls
into a few patterns (each claim is sourced in the linked row):

- **The operator qualifies the part itself.** Where the sources name the service, it is outside the nuclear part of
  the plant. EDF limits printed parts to auxiliary circuits, away from the primary circuit and nuclear zones
  ([Belleville-sur-Loire obturator](edf-slm-valve-obturator-belleville-sur-loire/RECONSTRUCTION.md)).
  The other cases:
  - ČEZ used its printed impeller in the non-nuclear part of Dukovany, after its own laboratory and test-stand checks
    ([row](cez-am-chemical-water-treatment-pump-impeller-dukovany/RECONSTRUCTION.md)).
  - Ringhals, which installed printed pipe supports, has its own quality assurance protocols and a qualification
    process for PBF-LB and 316L
    ([row](ringhals-rise-am-anti-vibration-pipe-supports-ringhals-3-4/RECONSTRUCTION.md)).
  - KHNP accepted the Saeul 1 generator-side fan impeller after heat treatment, property and airflow tests
    ([row](khnp-daegun-am-gcb-cooling-fan-impeller-saeul-1/RECONSTRUCTION.md)).
  - Krško accepted Siemens's impeller after several months of joint testing
    ([row](siemens-am-fire-pump-impeller-krsko/RECONSTRUCTION.md)).
- **Fuel vendors use lead or test programs in operating reactors.** These are at Forsmark 3, Ringhals 4 and Gösgen.
  Westinghouse's printed debris filters in Olkiluoto 2 and Oskarshamn 3 are described only as inserted, by the
  maker (see the `lwr-fuel` rows of [`catalog.md`](catalog.md)).
- **There is one series production.** Westinghouse has made printed VVER-440 flow plates in series since 2023,
  for a reload region at Ukraine's Rivne 2. The plates are classified safety related ([row](westinghouse-am-flow-plates-vver-440-nova-e/RECONSTRUCTION.md)).
- **Russia is building its rules from reference parts.** Rosatom plans tests of 10 of them, including the VVER-TOI
  baffle fragment, to form the regulatory basis for AM in its nuclear industry
  ([row](rusat-prometey-dmd-vver-toi-core-baffle-fragment/RECONSTRUCTION.md)).
- **In China and Canada, the sources describe tests, not licensing.** CGN's printed instrument valve body met RCC-M
  limits for chemistry and basic mechanical properties
  ([row](cgn-slm-316l-instrument-valve-body-prototype/RECONSTRUCTION.md)). Kinectrics and Burloak proof-tested a
  17-4PH manifold the way a pressure-boundary component is proof-tested (TSSA), under nuclear quality requirements
  ([row](burloak-kinectrics-am-hydraulic-manifold-candu/RECONSTRUCTION.md)).

## 2. NRC: routes and guidance

**Routes** (NRC slides, April 2025, slide 7): rulemaking; a license amendment; **10 CFR 50.59** (changes, tests and
experiments, the route used so far); and **10 CFR 50.55a**, by which the NRC endorses ASME code editions and code
cases on AMTs or accepts alternatives under 50.55a(z). Design and fabrication code cases are endorsed through
Regulatory Guide 1.84 (background, not on the slide). A pressure-retaining Class 1, 2 or 3 printed part would need
an endorsed code case or a 50.55a(z) alternative (our reading). On new alloys: asked at a July 2020 public meeting
about new materials designed for AM (the example given was functionally graded materials), NRC staff said the draft
AMT guidance framework would apply to them and "there is no difference in process as long as it is demonstrated that
the applicable requirements, regulations, and design criteria are met"
([meeting summary, ML20240A077](https://www.nrc.gov/docs/ML2024/ML20240A077.pdf), p. 5-6).

**The Advanced Manufacturing Technologies (AMT) Action Plan.** January 2019 (ADAMS ML19029B355; listed as a draft
on the NRC AMT page, and as Revision 0 of January 25, 2019 in the Edison answer);
Revision 1 June 2020 (ML19333B980), run from June 2020 to September 2022. Its reports, all public in ADAMS and
listed on the [NRC AMT page](https://www.nrc.gov/reactors/power/amts.html) (the 2025 slides, slide 5, list the same
report numbers except ML24327A005):

| Process | Technical letter report / assessment | Draft guidelines document |
|---|---|---|
| Laser powder bed fusion (LPBF) | ML20351A292 | ML21074A040 |
| Laser directed energy deposition (L-DED) | ML21301A077 | ML22143A951 |
| Cold spray | ML21263A105 | ML22143A952 |
| Electron beam welding | ML22143A927 (NDE of EBW mockups: ML24327A005) | not issued |
| Powder metallurgy and hot isostatic pressing (PM-HIP) | ML22164A437 | not issued |

Generic documents: draft AMT review guidelines (ML21074A037); implementing AMT through 10 CFR 50.59
(ML21155A043); assessment of regulatory guidance (ML20233A693); NDE gap analysis (ML20349A012); modeling gap
analyses for microstructure (ML20269A301) and performance (ML20350B550). Workshops: December 2020 (summary
ML20357B071, research information letters ML21113A081 and ML21113A082) and October 24-26, 2023 (summary
ML23341A120, RILs ML24254A269 and ML24254A268). Wire-arc DED is the next process to be assessed (April 2025
slides, slide 15).

**ADVANCE Act Section 401.** The NRC's report on advanced manufacturing and construction was delivered in January
2025 ([ML24292A171](https://www.nrc.gov/docs/ML2429/ML24292A171.pdf)). Its proposed actions include guidance on
new materials that do not yet have codes and standards (DD3, Q2 FY2025 to Q4 FY2026), on accelerated material
qualification (DD4, to Q1 FY2028) and on examining novel materials (DD5, to Q1 FY2028)
([slides](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf), slide 14). We found no
AM-specific regulatory guide or NUREG in force as of this writing.

## 3. ASME Boiler and Pressure Vessel Code

**Section III, Division 1 (light-water reactors).**
- **PM-HIP 316L, Code Case N-834** (Class 1, Subsection NB): PM-HIP 316L components may use the wrought design
  method when the case's fabrication requirements are met; it rests on ASTM A988 for UNS S31603. PM-HIP is not
  additive manufacturing, but it is the first powder route codified for nuclear service and the model for the AM
  cases. INL/RPT-25-87929 dates the case to 2013 (its ref. 3); the Edison answer gives about 2016, and endorsement without
  conditions in NRC Regulatory Guide 1.84, Rev. 38. We did not see the case itself. The **2021 Edition** then brought about 30 PM-HIP
  grades into Section II through SA-988, SA-989 and SB-834 (with Section II, Part D, Mandatory Appendix 5 as the
  route for qualifying a new product form) and, through record 21-2331, general PM-HIP requirements into Section
  III, Division 1, starting with 316L (Edison answer, citing DOE and lab reports). The non-nuclear PM-HIP cases
  2840 (Section VIII), 2916, 2930 and 2931 (Section I) do not cover Section III.
- **LPBF 316L:** an industry and lab team presented a draft Section III code case at the NRC's December 2020
  workshop, based on ASTM F3184-16, with design stress intensity and allowable stress tables, submitted to the
  Materials, Fabrication and Examination subcommittee for August 2020 Code Week ([NRC ML20344A011](https://ww2.nrc.gov/docs/ML2034/ML20344A011.pdf)).
  By October 2023 Section III had "balloted Code Cases for DED and LPBF for Grade 316L material" ([ASME codification slides, NRC workshop, October 2023 (ML23324A268)](https://www.nrc.gov/docs/ML2332/ML23324A268.pdf),
  slide 13). As of April 2025 the NRC
  described the Section III Working Group on Advanced Manufacturing as still "preparing Arc DED and LPBF code
  cases" and a new Section III appendix for AM materials ([slides](https://lwrs.inl.gov/content/uploads/11/2025/04/17_AMT-NRC.pdf), slide 9). We did not
  find an approved Section III LPBF code case.
- **Wire-arc DED:** Lincoln Electric qualified the gas metal arc AM procedure for the EPRI valve body "in accordance
  with ASME BPVC-IX & Code Case 3020" ([ML23324A242](https://www.nrc.gov/docs/ML2332/ML23324A242.pdf), slide 21);
  we did not see Code Case 3020 itself or its approval date. An Arc DED data package and code case template came
  from ASME's special committee on AM for pressure-retaining equipment (NRC slides, 2025, slide 9). A Section III, Division 1 wire-DED action (record 22-1598) was still in development in 2023: QW-600
  style procedure qualification, one qualification build per weld-metal specification, testing after the final
  heat treatment; electron-beam provisions were dropped from the draft (Edison answer).

**Section III, Division 5 (high-temperature reactors).** A Division 5 task group on AM for high-temperature
applications is developing code actions; the first application is **LPBF 316H** (NRC slides, 2025). A draft
code case for LPBF 316H in Division 5, Classes A and SM, was reported in September 2026: solution-annealed 316H,
below 649 C (1200 F) and 100,000 h, treated as 316 weld metal, no welding, repair or threaded fasteners, with a
three-stage process, component and build qualification; submission waits on FY2027 testing (Edison answer, citing
the ANL draft code case report). DOE's
Advanced Materials and Manufacturing Technologies (AMMT) program wrote the qualification plan
([ANL-AMMT-009, OSTI 1997134](https://www.osti.gov/biblio/1997134), 2023) and reported progress
([OSTI 2440434](https://www.osti.gov/biblio/2440434), 2024). PM-HIP was still not an approved manufacturing method
in Division 5 in a 2025 INL report ([INL/RPT-25-87929](https://gain.inl.gov/content/uploads/4/2025/10/2025-Document-INL-RPT-25-87929.pdf)).

**ASME PTB-13-2021**, *Criteria for Pressure Retaining Metallic Components Using Additive Manufacturing*, published
in May 2021 ([ASME codification slides, NRC workshop, October 2023 (ML23324A268)](https://www.nrc.gov/docs/ML2332/ML23324A268.pdf), slide 12;
[ASME](https://www.asme.org/codes-standards/find-codes-standards/criteria-for-pressure-retaining-metallic-components-using-additive-manufacturing)):
the special committee's qualification criteria for LPBF (NRC slides, 2025, slide 9), to be used with an existing
construction code and as the reference for AM code-case proposals. The Edison answer adds that its materials are
limited to austenitic stainless steels and nonferrous alloys. It has been applied to a Section I code case for PBF
pressure relief valve bodies, and is to be revised so that PBF uses the same material verification testing as DED
(slide 12). In October 2023 ASME's goal was "AM requirements in ASME Construction Codes and Product Standards with
the 2025 Editions with Code Cases preceding the 2025 Edition" (slide 2); the draft criteria then limited the
maximum design temperature to at least 25 C (50 F) below where time-dependent properties govern (slide 2).

## 4. Irradiation data on printed alloys

| Alloy | Process | Irradiation | Result | Source |
|---|---|---|---|---|
| 316L (TCR program) | LPBF; as-built, stress-relieved, solution-annealed; wrought reference | HFIR, 0.2 and 2 dpa at 300 and 600 C targets (measured 260, 390, 610, 690 C); capsules to 8 and 10 dpa followed (the report lists the 10 dpa capsules as to be completed in FY2022) | Unirradiated: AM stronger than wrought at similar ductility; lowest uniform elongation about 15 % (as-built, tested at 300 C). Irradiated: hardening and softening; as-built necked right after yield when tested at 300 C after 2 dpa at 390 C; strength changes smaller in the stronger as-built and stress-relieved conditions; ductilization after irradiation above 600 C; no embrittlement in the conditions tested | [ORNL/TM-2021/2121](https://info.ornl.gov/sites/publications/Files/Pub162427.pdf) (US-gov); J. Nucl. Mater. 548 (2021) 152849, [doi:10.1016/j.jnucmat.2021.152849](https://doi.org/10.1016/j.jnucmat.2021.152849) |
| 316L (TCR program, higher dose) | LPBF | HFIR to 10 dpa | Retained relatively high strength and ductility to the highest dose; no embrittlement up to 10 dpa at the 300 and 600 C targets; irradiation increased the scatter of tensile data, LPBF scatter lower than wrought | [OSTI 1974316](https://www.osti.gov/biblio/1974316) (FY23); [OSTI 3030492](https://www.osti.gov/biblio/3030492) |
| 316L, a real part | LPBF (Westinghouse thimble plugging device) | Byron 1 PWR, 2020 (March, per Westinghouse's 2023 NRC deck) to fall 2024, about 1.8 dpa (est.) | First AM part with a significant commercial PWR dose; post-irradiation examination under way (NSUF-2 CFA 25-34084) | [INL NEUP 2025 abstract](https://neup.inl.gov/content/uploads/14/2026/03/2025-CFA-Project-Abstract-25-34084-1.pdf); [ML23324A243](https://www.nrc.gov/docs/ML2332/ML23324A243.pdf) |
| 316H | LPBF | low dose (HFIR) | Wrought 316H lost much of its fracture toughness on irradiation but stayed tougher than every LPBF 316H condition tested | [OSTI 2586918](https://www.osti.gov/biblio/2586918) |
| 316H | LPBF; stress-relieved, as-built, solution-annealed and cold-worked | dual ions (5 MeV Ni plus 325 keV He) at 600 C to 10 dpa, up to 2,500 appm He | Wrought 316H swelled less than every LPBF condition at 10 dpa | Edison answer (ANL/ORNL 2026 report it cites) |
| Alloy 718 | LPBF, several heat treatments | HFIR, 2 dpa at 300 and 600 C (four capsules inserted FY2021) | Tensile tests of the low-dose capsules reported FY2022 | [OSTI 1963154](https://www.osti.gov/biblio/1963154) |
| Alloy 718 | LPBF | ATR, about 1 dpa at 280-300 C (NSUF) | Tensile, fracture toughness (0.91-1.05 dpa) and crack growth, compared with wrought 718 at about 1 dpa | [NSUF 2024 annual program review, talk 07 (irradiation testing of LWR AM materials)](https://nrds.inl.gov/dataset/2024_nsuf_annual_program_review) |
| Grade 91 | wire-arc AM, as-printed and heat-treated | neutron | As-printed was stronger before irradiation and hardened more than the heat-treated material; build-orientation anisotropy persisted after irradiation | [ORNL publication record](https://impact.ornl.gov/en/publications/neutron-irradiated-mechanical-properties-of-wire-arc-additively-m/) |
| Grade 91 | three AM process variants with integrated thermal processing | dual ions to 200 dpa at 460 C (Michigan Ion Beam Laboratory; NSUF 23-4743) | Swelling test in progress; no result found | [NSUF 23-4743](https://nsuf.inl.gov/Home/Project/4743) |
| ODS 14YWT (ferritic) | cold spray (freestanding cladding tube), as-sprayed and heat-treated, with conventional ODS for reference | 3.7 MeV Fe ions to a peak of 110 dpa at 500 C (Wisconsin Ion Beam Laboratory), characterized at INL under an NSUF rapid-turnaround experiment | In all three conditions (as-sprayed, heat-treated and conventional), the coarse oxide nanoparticles of 10-80 nm were unstable at this damage level and dissolved into the matrix; the heat-treated cold-spray samples showed a high density of <100> loops and line dislocations in the damaged region, which were not clearly seen in the as-sprayed samples (p. 10). We found no neutron irradiation data on a printed ferritic ODS steel, and the Edison answer found no comprehensive AM ODS irradiation campaign with published post-irradiation examination results | [DOE AMM newsletter, Sept. 2020](https://www.energy.gov/sites/default/files/2021/02/f82/ne-amm-newletter-sep-2020.pdf), pp. 8-10; catalog row [`uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype`](uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype/RECONSTRUCTION.md) |

## 5. What this means for the lab

- Printed parts reach reactors today as **non-pressure-boundary hardware** (fuel-assembly end fittings, debris
  filters, plugs, fasteners, pump impellers) through a plant's change process and lead test programs. That is where
  a new alloy or a faster qualification can land first, before any ASME code case exists. The two pressure-boundary
  exceptions so far are the Neles housing at Olkiluoto and the 316H capsules in HFIR, a DOE research reactor.
- A **new alloy** takes the same regulatory route as printed 316L: NRC staff said in 2020 that the AMT framework
  applies to new materials designed for AM, with no difference in process once the applicable requirements are shown
  to be met (ML20240A077, above). What it needs is the data, and for a code part its own acceptance into ASME
  Sections II and III, which wrought 316L already has.
- A **pressure-retaining** printed part in the US needs an ASME Section III code case (LPBF and arc DED 316L in
  preparation; LPBF 316H for Division 5 drafted) and NRC endorsement through RG 1.84, or a 50.55a(z) alternative.
- The **data gap** the NRC names is environmental effects (corrosion, irradiation), with reliable NDE of printed
  parts. For the lab we read that as IASCC in LWR water and corrosion in salt and sodium (our reading). Printed 316L
  has HFIR tensile data to 10 dpa; printed 316H, 718 and Grade 91 have low-dose data; printed ODS steels have only
  ion-irradiation data.

## Edison searches behind this page

[`edison/qualification-irradiation/`](edison/qualification-irradiation/) holds the Edison literature search on
these questions (query, [answer](edison/qualification-irradiation/answer.md), references, full trajectory). Facts
marked "Edison answer" above come from it and the reports it cites, and were not checked against the original
documents in this run. Where it and the sources above differ, both are given.
