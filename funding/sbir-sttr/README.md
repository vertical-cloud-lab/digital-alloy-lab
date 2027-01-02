# SBIR and STTR opportunities for the lab's work

*Researched 2026-12-14 for [issue 437](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/437).
Research only: nobody was contacted, and nothing was registered or applied for. Program facts come from
the agencies' own documents (every row of [`topics.csv`](topics.csv) lists its sources); fit scores and
rankings are judgment calls. Dollar amounts in this text are rounded to the nearest $500; `topics.csv`
has the exact figures.*

Two lists, as asked:

- **STTR:** a small business is the prime and a research institution, such as BYU, does at least 30% of
  the work.
- **SBIR:** a small business on its own. A university can still join, but only as a subcontractor.

The lab's work that the topics were matched against:

1. **Desktop LPBF** ([PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294),
   [`desktop-lpbf/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf)):
   the low-cost build, in-situ monitoring
   ([`monitoring.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/monitoring.md)),
   closed-loop control
   ([`fast-track/control/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/control)),
   argon cross-flow and recirculation
   ([`gas-flow.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/gas-flow.md),
   [`fast-track/analysis/argon/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/analysis/argon)),
   and qualification of small parts.
2. **Aerospace AM reference parts** ([issue 430](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/430),
   [aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)).
3. **Alloys and powder:** the ultrasonic atomizer
   ([TMS abstract](../../tms-2027-ultrasonic-atomization-abstract.md)), the alloy campaign
   ([issue 277](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/277)) and Bayesian optimization
   ([`bofn-llm-bo-synthesis.md`](../../bofn-llm-bo-synthesis.md),
   [LPBF parameter abstract](../../tms-2027-lpbf-process-parameter-optimization-abstract.md),
   [`high-throughput-calphad.md`](../../high-throughput-calphad.md)).
4. **Self-driving and remote lab:** the vertical cloud lab ([byu-vcl](https://github.com/vertical-cloud-lab/byu-vcl))
   and its digital twin ([issue 276](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/276)).

## Bottom line

- **The programs are back.** SBIR and STTR authority lapsed on 2025-09-30. The *Small Business Innovation and
  Economic Security Act* (S. 3971, P.L. 119-83) restored it on 2026-04-13, through 2031-09-30. DoD, NASA, DOE, NSF
  and DHS have calls open now. NIST, DOT and USDA have none: DOT and USDA ran calls in 2026 after the restart, and
  NIST's 2026 call couldn't be confirmed. None of DHS's open topics fits.
- **What's open that fits:**
  - **DOE's Fall 2026 Phase I call:** pitches are due **2026-12-16 at 2 pm ET**, and any of its topics can go
    either SBIR or STTR. Its Topic 2 (manufacturing scale-up: AM, powder processing, closed-loop control, digital
    twins) is the best fit of everything found, but only about 2 awards are expected.
  - **NASA Appendix 27A-I** (SBIR only), due **2027-01-20**. GO.01.27A, *Permeable Additive Manufacturing*, is
    coupon-scale LPBF work in alloys the topic names (AlSi10Mg, Al-Fe-Zr and GRCop-42). ENABLE.01.27A, the
    hybrid-AM subtopic Sterling flagged, fits less well: it needs a large-DED partner as prime.
  - **NSF's standing SBIR/STTR solicitations** (NSF 26-510 and 26-511): Project Pitch any time; next full
    proposals 2027-03-04.
  - **DoD's only good open fit is an STTR:** Navy DON27TZ02-NV013, ICME and Bayesian active learning for AM
    alloys (wire DED), due **2027-01-06**. DoD now releases new topics every month.
- **STTR is the thin list.** Only seven fitting STTR opportunities are open or announced (NSF's topics counted as
  one), and only DOE (any topic), DoD
  (the Navy topic, plus whatever later monthly releases bring) and NASA (no STTR call open) let a BYU faculty
  member be the PI. At NSF an STTR PI must work at least 51% for the company, so faculty can only be co-PI.
- **SBIR has more, but the PI has to work mainly for the company.** A university can take up to a third of
  Phase I and half of Phase II as a subcontractor.

## 1. Where the programs stand

### Timeline

| Date | What happened | Source |
|---|---|---|
| 2025-09-15 | The House passed H.R. 5100, a one-year extension, by voice vote. The Senate received it on 2025-09-16, referred it to committee and never acted. | [Congress.gov bill status for H.R. 5100](https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119hr5100.xml) |
| 2025-09-30 | SBIR and STTR authority expired (15 U.S.C. 638(m) ran to "September 30, 2025"), starting what AIP called a "nearly six-month lapse in solicitations and annual funding". | [P.L. 119-83 §9](https://www.govinfo.gov/content/pkg/PLAW-119publ83/html/PLAW-119publ83.htm); [AIP FYI, 2026-03-24](https://www.aip.org/fyi/congress-passes-small-business-research-reauthorization) |
| 2026-03-03 | S. 3971 was introduced in the Senate and passed by voice vote the same day. | [Bill status for S. 3971](https://www.govinfo.gov/bulkdata/BILLSTATUS/119/s/BILLSTATUS-119s3971.xml) |
| 2026-03-17 | The House passed S. 3971, 345 to 41 (roll call 89), under suspension of the rules. | same |
| 2026-04-02 | S. 3971 was presented to the President. | same |
| 2026-04-13 | Signed: **P.L. 119-83**, through **2031-09-30**. | same; [P.L. 119-83](https://www.govinfo.gov/content/pkg/PLAW-119publ83/html/PLAW-119publ83.htm); [SBA news release 26-43](https://legacy.sba.gov/article/2026/04/13/administrator-loeffler-applauds-sbir-sttr-reauthorization) |
| By 2026-04-16 | DoD (now styled the Department of War) had already resumed solicitations. Most other agencies had not: NSF's Project Pitch was still paused, and NASA, DOE, NIH, USDA, DOT and Commerce had posted nothing new. | [SSTI, 2026-04-22](https://ssti.org/blog/sbir-slowly-relaunching-following-presidents-signature) |
| 2026-04-21 to 05-21 | NASA's 2026 appendices (26A-I SBIR, 26B-I SBIR, 26B-I STTR) were open. | [NASA's 2026 program-year hub](https://www.nasa.gov/sbir_sttr/nasa-sbir-sttr-program-program-year-2026-information-hub/) |
| 2026-05-22 and 05-26 | NSF posted NSF 26-510 and 26-511 and announced a $250M restart. | [NSF news, 2026-05-26](https://www.nsf.gov/news/nsf-deploys-250-million-restart-small-business-innovation) |
| 2026-07-22 to 09-10 | DOE's Genesis Mission SBIR/STTR Phase I call, run by its Office of Technology Commercialization (OTC) through ConnectWerx. | [ConnectWerx](https://sbir-sttr.connectwerx.org/portfolio-items/fy26genesismission/) |
| 2026-10-01 | DoD's FY2027 rule took effect: one proposal per company per topic. | DoW 2027 SBIR and STTR BAA prefaces, on [DSIP](https://www.dodsbirsttr.mil/topics-app/) |
| 2026-10-07 | DoD's FY2027 SBIR and STTR BAAs began monthly releases (12 in the year). | same |
| 2026-10-30 | DOE's Fall 2026 Phase I call opened: 25 topics, about 160 awards, up to $50M in all. | [ConnectWerx](https://sbir-sttr.connectwerx.org/portfolio-items/fy26-fall-opportunity/) |
| 2026-12-07 | NASA issued Appendix 27A-I (SBIR Phase I, 11 subtopics on supply-chain risks). Its BAA Amendment 3 of the same date added Direct to Phase II and strategic breakthrough awards. | [Appendix 27A-I](https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf) |

### What the 2026 law changed

From the text of [P.L. 119-83](https://www.govinfo.gov/content/pkg/PLAW-119publ83/html/PLAW-119publ83.htm), section by
section:

- **Research security (§2).** Every agency must now judge whether a company "presents a security risk for any
  reason", through its due-diligence process, the company's disclosures, and coordination with the
  intelligence community and law enforcement. It must deny an award when the company has a security risk
  connecting it to anyone on eight federal lists (DHS's UFLPA Entity List, Treasury's Non-SDN Chinese
  Military-Industrial Complex list, the Section 889 list, the Section 1260H Chinese military companies list,
  Commerce's Military End User and Entity Lists, the FCC's Covered List, and CBP's Withhold Release Orders), a
  risk with a classified source, or any other risk the agency judges warrants denial. The due-diligence review
  now explicitly covers foreign ownership and financial ties (surety, equity and debt), the foreign affiliations
  of owners and key personnel, and investment, licensing, joint-venture and business relationships with a
  "foreign country of concern". Denied companies must be told why where security allows, and a denial does not
  bar them from later cycles.
- **Strategic breakthrough awards (§3), new.** Agencies with more than $100M a year in SBIR may set aside up to
  0.5% of their extramural R&D budget for Phase II awards of up to $30M over up to 48 months. A company needs at
  least one prior Phase II, a 100% match of new private or non-SBIR federal money, and market research showing
  the technology is an effective solution; at DoD it also needs a program-objective-memorandum commitment from a program
  acquisition executive and at least 20% of the match from new DoD money. Agencies must award within 90 days of
  the proposal.
- **Proposal limits (§4), from FY2027.** Each agency must cap how many Phase I and Phase II proposals a company
  may send it, per year, per solicitation or per topic, set at least 90 days before the fiscal year. Agencies
  may waive the limit for time-sensitive, urgent topics, on at most 5% of their topics. What the agencies chose: DoD, one per
  company per topic; NASA Appendix 27A, two per company; DOE's Fall call, three pitches per company; NSF, two
  pitches per company in 12 months, one at a time.
- **Phase III (§§5-6).** SBA must train contracting officers on Phase III awards, and agencies must standardize
  Phase I to III procedures and clauses.
- **Technical and business assistance (§7).** Agencies must let awardees choose TABA: up to $6,500 per Phase I
  project and $50,000 per Phase II project. It may now pay for cybersecurity help, screening for foreign
  involvement, and hiring or training staff. Agencies with an I-Corps program must give awardees the option of an I-Corps course, which TABA money can pay for.
- **Data (§8)** on awards, phases and strategic breakthrough awards in FPDS.
- **Extension (§9)** to 2031-09-30, and agencies may carry unspent FY2026 SBIR and STTR money into FY2027.
- **Pilots extended to 2031 (§10).** Phase flexibility, which allows Direct to Phase II, now also covers DOE and
  NASA and applies to STTR as well as SBIR. Also extended: the civilian Commercialization Readiness Program,
  accelerated awards, the Phase 0 proof-of-concept pilot, administrative funds, the higher performance
  benchmarks for frequent winners, commercialization assistance, due diligence, military academies as STTR
  research institutions, and the SOCOM pilot.

**What it did not change:** the set-asides stay at 3.2% for SBIR and 0.45% for STTR, and the law leaves alone
the STTR work shares (40% at the company, 30% at the research institution), the PI rules, and SBA's
award-size guidelines. The compromise dropped the INNOVATE Act's proposals to halve STTR, to cap a company's
lifetime SBIR awards at $75M, and others
([AIP FYI, 2026-03-24](https://www.aip.org/fyi/congress-passes-small-business-research-reauthorization)).

### Agency status, December 2026

| Agency | Status on 2026-12-14 | Source |
|---|---|---|
| **DoD** (Air Force/AFWERX, Navy, Army, DLA, MDA, DARPA, OSD, SOCOM, DTRA and others) | Open. FY2027 SBIR and STTR BAAs and CSOs with monthly releases: Release 2 closes 2027-01-06, Release 3 opens 2027-01-06 and closes 02-03, and Releases 4 to 12 follow monthly. 134 topics are open or pre-released. SOCOM has none at present. | [DSIP](https://www.dodsbirsttr.mil/topics-app/) |
| **NASA** | Open: Appendix 27A-I SBIR, 2026-12-07 to 2027-01-20. No STTR call open or announced. | [Appendix 27A-I](https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf) |
| **DOE** | Open: OTC's Fall 2026 Phase I call, pitches due 2026-12-16. The Office of Science's own Release 1 and 2 calls are closed and point to OTC. AMMTO has had no topics of its own since FY2024; Topic 2 is the manufacturing topic. | [ConnectWerx](https://sbir-sttr.connectwerx.org/portfolio-items/fy26-fall-opportunity/) |
| **NSF** | Open: NSF 26-510 and 26-511, Project Pitch any time; full proposals 2027-03-04, 07-07 and 11-03. | [NSF 26-510](https://www.nsf.gov/funding/opportunities/small-business-innovation-research-small-business-technology/nsf26-510/solicitation) |
| NIST | Nothing open. A NIST page names an FY2026 NOFO (2026-NIST-SBIR-01) that grants.gov has no record of. NIST's annual NOFO has come out between October and March. | [NIST SBIR](https://www.nist.gov/tpo/small-business-innovation-research-program-sbir) |
| DOT and FAA | Nothing open. FY2026 closed 2026-07-07; FY2027 is usually February to April. (DOT's site blocked the runner, so this is from sbir.gov's copies.) | [sbir.gov](https://www.sbir.gov/) |
| DHS | S&T 27.1 is open to 2027-01-20, but its three topics (deepfake "human digital twins" and two biology topics) don't fit. No CWMD call found. | [DHS S&T, 2026-12-11](https://www.dhs.gov/science-and-technology/news/2026/12/11/dhs-opens-solicitation-small-businesses-accelerate-breakthrough-homeland-security-technologies) |
| USDA | No Phase I since FY2025. Its FY2026 Phase II call, for past awardees only, closed 2026-11-17. The usual Phase I window is June to August, and the topics are agricultural. | [NIFA SBIR](https://www.nifa.usda.gov/grants/programs/small-business-innovation-research-program-sbir) |

## 2. The two ranked lists

Fit, from 1 to 5: **5**, the topic names the lab's work and the lab's assets would produce most of Phase I;
**4**, strong overlap with two or more work areas; **3**, one area strongly, or the lab supports a partner's core;
**2**, the methods transfer but the domain doesn't; **1**, little overlap. Open and announced opportunities rank
first, then by fit and by deadline. In the STTR list, ties go to agencies where a BYU faculty member can be PI.
NSF's topics are one row: they share a solicitation and NSF moves pitches between topics.

### STTR: a small business as prime, with BYU (or another research institution) doing at least 30%

<!-- top10-sttr:begin -->
| # | Agency | Topic | Route | Closes | Fit | Why |
|---|---|---|---|---|---|---|
| 1 | DOE | [Topic 2: Innovations in Manufacturing and Scale-up for Energy Applications](https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf) | SBIR or STTR | 2026-12-16 14:00 ET | 4 | Area (c) names in-line metrology, digital twins, 'SI-enabled design of experiments' and 'closed-loop process control', and area (a) names additive manufacturing and powder processing; but it must be pitched as an energy-manufacturing scale-up bottleneck with one measurable metric, pure materials discovery is excluded, and only about 2 awards are expected. |
| 2 | NSF | [NSF 26-510 / 26-511, Scientific Instrumentation (NSF 26-511 pilot)](https://seedfund.nsf.gov/topics/); also Advanced Manufacturing, Advanced Materials, Instrumentation and Hardware Systems, Super Intelligence Applications, Robotics | SBIR or STTR | pitch any time; next full proposals 2027-03-04 | 4 | A pilot for instruments sold to research labs, which is what a desktop LPBF for small-batch alloy screening, a gram-scale atomizer or a remotely run cloud-lab cell would be; the company has to employ the PI, and the 26-511 mapping is inferred from scope, since NSF moves pitches between topics. |
| 3 | DOE | [Topic 12: Nuclear Energy Enabling Technologies (NEET)](https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf) | SBIR or STTR | 2026-12-16 14:00 ET | 3 | Asks for 'new, high-performance materials enabled by advanced manufacturing for nuclear energy applications' and faster qualification, which suits CALPHAD plus BO plus small-lot powder and LPBF screening; but it needs a nuclear alloy and use case (steels or Ni alloys, not the lab's Al and Cu). |
| 4 | DoD | [DON27TZ02-NV013: Computational Frameworks for the Development and Qualification of Additive Manufacturing-Tailored Wire Feedstock for Naval Directed Energy Deposition](https://www.dodsbirsttr.mil/topics-app/) | STTR only | 2027-01-06 12:00 ET | 3 | ICME plus 'Bayesian active learning' to co-design alloy and process for AM and reach B-basis allowables with less testing is the lab's BO and CALPHAD approach, and the Q&A allows any structural Navy alloy; but the process is wire-fed DED and the deliverable is tailored wire, so a partner with DED and wire capability has to run the experiments. |
| 5 | DOE | [Topic 13: Advanced Technologies for Used Nuclear Fuel and High-Level Waste Disposition](https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf) | SBIR or STTR | 2026-12-16 14:00 ET | 2 | DOE's topic Q&A counts 3D-printed lattices, foams and internal package parts as in scope (for example printed neutron-absorbing aluminum), but it is a new domain with a narrow market. |
| 6 | DOE | [Topic 18: Data, Synthesis, and Characterization Strategies for SI-Driven Materials and Molecular Systems Discovery](https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf) | SBIR or STTR | 2026-12-16 14:00 ET | 2 | The self-driving-lab topic, with 11 awards, and its area (b) wants SI-assisted metadata capture like the lab's agent-run lab logs; but both areas are tied to molecular membranes for critical-mineral separations, so it fits the lab's SDL tooling only with a membrane use case. |
| 7 | DoD | [ARM26TX05-NP002: xTech\|Search 10 Competition](https://www.xtech.army.mil/competitions/) | STTR only | 2027-06-22 (DSIP, finalists only) | 2 | An open-topic prize competition (sensors, immersive and wearables, AI/ML, contested logistics and sustainment, or anything disruptive); a desktop LPBF for point-of-need parts could enter under contested logistics, but only finalists may propose, and commercial traction is scored. |
| 8 | DoD | [FY2027 STTR BAA Releases 4-9: new topics pre-release on the first Wednesday of each month](https://www.dodsbirsttr.mil/topics-app/) | STTR only | 2027-02-24 to 2027-07-21 | watch | Releases 4-9 pre-release 2027-01-06, 02-03, 03-03, 04-07, 05-05 and 06-02 and close four to seven weeks after opening; Navy AI/ML-for-AM and AM-alloy topics have appeared in past releases. |
| 9 | NASA | [2027 STTR appendix (not announced): NASA expects 2-3 appendices a fiscal year; its only 2026 STTR call ran 2026-04-21 to 05-21](https://www.nasa.gov/sbir_sttr/) | STTR only | unknown | watch | By analogy with 2026, a spring 2027 STTR appendix is plausible but unannounced; NASA STTR lets the research institution employ the PI. |
| 10 | DOE | [Topics 3 and 4: Designing Materials with Predictable Functionality; Achieving AI-Driven Autonomous Laboratories](https://sbir-sttr.connectwerx.org/portfolio-items/fy26genesismission/) | SBIR or STTR | closed; watch for a repeat | 4 (closed) | SI-driven inverse materials design and SI-run autonomous laboratories are the alloy and cloud-lab work exactly; closed, and no second Genesis SBIR round is announced. |
<!-- top10-sttr:end -->

### SBIR: a small business on its own

<!-- top10-sbir:begin -->
| # | Agency | Topic | Route | Closes | Fit | Why |
|---|---|---|---|---|---|---|
| 1 | DOE | [Topic 2: Innovations in Manufacturing and Scale-up for Energy Applications](https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf) | SBIR or STTR | 2026-12-16 14:00 ET | 4 | Area (c) names in-line metrology, digital twins, 'SI-enabled design of experiments' and 'closed-loop process control', and area (a) names additive manufacturing and powder processing; but it must be pitched as an energy-manufacturing scale-up bottleneck with one measurable metric, pure materials discovery is excluded, and only about 2 awards are expected. |
| 2 | NASA | [GO.01.27A: Permeable Additive Manufacturing](https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf) | SBIR only | 2027-01-20 17:00 ET | 4 | LPBF coupons whose permeability is set by hatch spacing and energy density, with delamination to catch, in alloys the topic names (AlSi10Mg, Al-Fe-Zr 'CP1', GRCop-42): this is FT-1-sized parameter mapping plus monitoring plus BO; needs a permeability rig and the liquid-acquisition-device use case, and the lab's machine is not running yet. |
| 3 | NSF | [NSF 26-510 / 26-511, Scientific Instrumentation (NSF 26-511 pilot)](https://seedfund.nsf.gov/topics/); also Advanced Manufacturing, Advanced Materials, Instrumentation and Hardware Systems, Super Intelligence Applications, Robotics | SBIR or STTR | pitch any time; next full proposals 2027-03-04 | 4 | A pilot for instruments sold to research labs, which is what a desktop LPBF for small-batch alloy screening, a gram-scale atomizer or a remotely run cloud-lab cell would be; the company has to employ the PI, and the 26-511 mapping is inferred from scope, since NSF moves pitches between topics. |
| 4 | DOE | [Topic 12: Nuclear Energy Enabling Technologies (NEET)](https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf) | SBIR or STTR | 2026-12-16 14:00 ET | 3 | Asks for 'new, high-performance materials enabled by advanced manufacturing for nuclear energy applications' and faster qualification, which suits CALPHAD plus BO plus small-lot powder and LPBF screening; but it needs a nuclear alloy and use case (steels or Ni alloys, not the lab's Al and Cu). |
| 5 | NASA | [ENABLE.01.27A: Hybrid Additive Manufacturing for Large-Scale Metal Components](https://www.nasa.gov/wp-content/uploads/2024/01/nasa2026-2027sbirsttrbaaappendix27a-isbir.pdf) | SBIR only | 2027-01-20 17:00 ET | 3 | Wants LPBF seed parts extended by laser-powder DED to parts over 1 m, with in-situ monitoring and a qualification path for fracture-critical parts; the lab can supply LPBF interface coupons, monitoring and the reference-part catalog (rocket-engine and structural parts), but a partner with large DED has to prime, and alloy development is not the point. |
| 6 | DOE | [Topic 13: Advanced Technologies for Used Nuclear Fuel and High-Level Waste Disposition](https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf) | SBIR or STTR | 2026-12-16 14:00 ET | 2 | DOE's topic Q&A counts 3D-printed lattices, foams and internal package parts as in scope (for example printed neutron-absorbing aluminum), but it is a new domain with a narrow market. |
| 7 | DOE | [Topic 18: Data, Synthesis, and Characterization Strategies for SI-Driven Materials and Molecular Systems Discovery](https://sbir-sttr.connectwerx.org/wp-content/uploads/2026/10/FY26-Phase-I-Topics.pdf) | SBIR or STTR | 2026-12-16 14:00 ET | 2 | The self-driving-lab topic, with 11 awards, and its area (b) wants SI-assisted metadata capture like the lab's agent-run lab logs; but both areas are tied to molecular membranes for critical-mineral separations, so it fits the lab's SDL tooling only with a membrane use case. |
| 8 | DoD | [DON27BZ02-NV023: Attritable Turbine for Low-Cost Attack Systems (ATLAS)](https://www.dodsbirsttr.mil/topics-app/) | SBIR only | 2027-01-06 12:00 ET | 2 | A low-cost, 10-15-hour turbofan for attritable aircraft, where AM cuts part count; the lab could print and qualify small parts, but the prime must be an engine designer. |
| 9 | DoD | [DAF27BZ03-NV044: Mitigation of Environmental Assisted Cracking in 3rd Gen A7XXX alloys](https://www.dodsbirsttr.mil/topics-app/) | SBIR only | 2027-02-03 12:00 ET (opens 2027-01-06) | 2 | An aluminum-alloy topic (hydrogen-assisted intergranular cracking in thick 7085-type parts), but it wants surface treatments for existing aircraft structure, not new alloys or AM. |
| 10 | DoD | [DAF27BX03-DV018: SI-Driven In-Situ Quality Assurance for Robotic Forming of Hypersonic Structures](https://www.dodsbirsttr.mil/topics-app/) | SBIR only | 2027-02-03 12:00 ET (opens 2027-01-06) | 2 | Multimodal in-process sensing, ML and an as-built digital twin are the LPBF monitoring ideas, but the process is robotic dieless forming of superalloy sheet and the route is Direct to Phase II. |
<!-- top10-sbir:end -->

### Looked at and left out

- **DoD, all 134 open or pre-released topics** were read. Those not listed have no tie to the lab's work: radios,
  sensors, UAS, cyber, energy storage, medical and similar. The nearest misses:
  - DLA27BZ03-NV001, solid-rocket-motor nozzle materials: composites, graphite and refractory alloys.
  - MDA27BZ02-DV010, multi-fidelity transfer learning: missile-defense AI, Direct to Phase II only.
  - OSW27BZ03-DP006, OSD's open topic for super intelligence and autonomy: it needs "Awardable" status on the
    Tradewinds marketplace first.
  - DTR27TZ02-NV001, a digital twin of a biolab, for arms-control verification.
  - DAF27TZ03-DV009, a digital twin of personnel workflows.
  - DON27TZ02-NV014, conformal printed antennas.
- **DOE Fall call:** Topic 1 (critical-mineral processing) excludes "final alloy development"; the other 20
  topics are in other fields.
- **Recurring DoD themes worth watching** in the monthly releases, from 2025-2026 topics now closed: Navy
  *AI/ML for Additive Manufacturing* (DON26BZ01-NV030, in `topics.csv`), DARPA's *Cooperative Heuristics for
  Additive Manufacturing Processing* (multi-head DED rates, 2025), the Air Force's Direct to Phase II call for
  dual-purpose manufacturing (2025), and Navy STTR N25A-T004, a design tool for functionally graded materials.

## 3. Deadlines from now to mid-June 2027

| Date (ET unless noted) | What | Route |
|---|---|---|
| **2026-12-16, 2 pm** | DOE Fall Phase I pitches: Topics 2, 12, 13 and 18 | SBIR or STTR |
| 2026-12-23, noon | DoD Release 2 topic Q&A closes | |
| **2027-01-06, noon** | DoD Release 2 closes: Navy STTR DON27TZ02-NV013; Navy SBIR DON27BZ02-NV023 | STTR; SBIR |
| 2027-01-06 | DoD Release 3 opens; Release 4 topics pre-release | |
| Early January 2027 | Latest sensible date for an NSF Project Pitch aimed at the March deadline (NSF takes 1-2 months to answer; an inference, not an NSF date) | SBIR or STTR |
| **2027-01-20, 5 pm** | NASA Appendix 27A-I: GO.01.27A, ENABLE.01.27A | SBIR |
| **2027-02-03, noon** | DoD Release 3 closes: Air Force DAF27BZ03-NV044, DAF27BX03-DV018, DAF27BZ03-DV051 | SBIR |
| 2027-02-24, 03-24, 04-21, 05-26 | DoD Releases 4 to 7 close (topics pre-release about seven weeks earlier, on the first Wednesday of the month) | SBIR and STTR |
| **2027-03-04, 5 pm local** | NSF full proposals, by invitation after a pitch | SBIR or STTR |
| Q1 2027 | DOE invites full applications from the 2026-12-16 pitches | |
| 2027-05-20 to 06-22 | Army xTech Search 10: Phase I proposals from the competition's finalists | SBIR and STTR |
| Not announced | A NASA STTR appendix (2026's ran April to May), NIST's FY2027 NOFO, DOT's FY2027 call | |

## 4. The rules that decide the route

### The two programs

| | STTR | SBIR |
|---|---|---|
| Who does the work | The company does at least **40%** and one research institution at least **30%**; the other 30% can go to either, or to other subcontractors. Set by statute (15 U.S.C. 638(e)(7)), with no deviations. | The company does at least **2/3** in Phase I and **1/2** in Phase II, so all subcontracts together, a university's included, can take up to **1/3** and **1/2**. Set by the SBA Policy Directive §6(a)(2); written deviations are possible but rare. |
| Who can be the PI | The PI must be employed mainly by the company **or** the research institution, at award and during the project (Policy Directive §6(a)(3)). So a full-time BYU faculty member can be the PI, except at NSF (see below). | The PI must spend more than half their working time employed by the company, at award and during the project, which "precludes full-time employment with another organization". A full-time faculty member can't be the PI; a part-time appointment under the agency's limit can continue. |
| Research institution | A US nonprofit, such as a university, or an FFRDC. BYU qualifies as a private nonprofit university. At DoD, federal labs can't be the research partner and can only take part of the remaining 30%. | Optional, as a subcontractor. |
| IP agreement | A written allocation-of-rights agreement between the company and the institution (Policy Directive §8(d), SBA's model agreement). | Not required. |
| Phase I length | Normally up to 1 year (NASA: 13 months). | Normally up to 6 months. |

Both programs require a for-profit company with a place of business in the US, at most **500 employees** including
affiliates, more than 50% owned and controlled by US citizens or permanent residents (or by small businesses that
are), checked **at award**; the research must be done in the US
([13 CFR 121.702](https://www.ecfr.gov/current/title-13/section-121.702),
[121.704](https://www.ecfr.gov/current/title-13/section-121.704)). Firms majority-owned by several venture-capital or
private-equity firms are eligible only for SBIR, and only at agencies that opted in: of those here, DARPA, Navy, Air
Force and Army, but not DOE's main program, NSF or NASA
([sbir.gov](https://www.sbir.gov/vc-ownership-authority)). An agency may award up to about $336,000 for Phase I and
$2,239,500 for Phase II without an SBA waiver, from 2026-10-16 ([sbir.gov/about](https://www.sbir.gov/about)). The
2026 law changed none of these rules. The rules come from the
[Policy Directive](https://www.sbir.gov/sites/default/files/documents/SBA%20SBIR_STTR_POLICY_DIRECTIVE_May2023.pdf)
(effective 2023-05-03, still current; SBA must revise it by 2027-04-13) and the agencies' current solicitations.

A caution for a small company that leans on a university: SBA can treat a subcontractor that does the "primary and
vital" work as an *ostensible subcontractor* and count it toward the company's size
([13 CFR 121.702(c)(7)](https://www.ecfr.gov/current/title-13/section-121.702)).

### By agency

| | DoD | NASA | DOE (OTC Fall call) | NSF |
|---|---|---|---|---|
| STTR now | Yes, in monthly releases (one open topic fits) | No call open or announced | Yes, on every topic | Yes, on every topic |
| STTR PI | Company or institution; the company also needs a manager employed mainly by it and not by the institution | Company or institution; no co-PIs | Company or institution | **At least 51% employed by the company**; the faculty member is the required co-PI from the institution |
| How the STTR shares are measured | Direct plus indirect cost; DSIP won't accept a proposal that falls short | (Subcontract cost + G&A) ÷ (price − profit), TABA left out | Not stated | Share of the total budget |
| STTR IP agreement due | With the proposal (Volume 5) | With the proposal, signed by both | Before work begins | Before NSF recommends an award |
| SBIR PI | More than half of a 40-hour week at the company | More than half; 19.9 h a week or more elsewhere is a conflict | More than half of total working hours | At least 51%; more than 19.6 h a week elsewhere is a conflict. Applies at award, not at submission |
| University share of an SBIR | Up to 1/3 (Phase I), 1/2 (Phase II); written deviations possible | Up to 1/3, 1/2 | Up to 1/3, 1/2 | Up to 1/3, 1/2 of the budget |
| Proposal limits | One per company per topic (from 2026-10-01) | Two per company in Appendix 27A | Three pitches per company | Two pitches per 12 months, one project under review at a time |
| Other | Foreign-affiliation disclosures on the Volume 7 web form; universities can't publish results of export-controlled topics | Foreign-ties form required even with none | Fixed-price milestone awards, Phase I with a conditional Phase II | Nobody who owns part of, works for or is an officer of the company may be paid through the subaward without an exception |

Sources: the DoD [SBIR](https://www.dodsbirsttr.mil/submissions/api/public/download/solicitationDocuments?solicitation=DOD_SBIR_2027_P1_CBZ&release=1&documentType=RELEASE_PREFACE)
and [STTR](https://www.dodsbirsttr.mil/submissions/api/public/download/solicitationDocuments?solicitation=DOD_STTR_2027_P1_CTZ&release=3&documentType=RELEASE_PREFACE)
BAA prefaces (2026-10-07 and 2026-12-02); NASA's BAA
[as amended through Amendment 3](https://sam.gov/api/prod/opps/v3/opportunities/resources/files/3868c45246bd41d99796dd2df85088dd/download)
(2026-12-07) and its [reference guide](https://www.nasa.gov/wp-content/uploads/2024/11/baa-reference-guide-12-2027.pdf);
DOE's [eligibility page](https://sbir-sttr.connectwerx.org/eligibility-criteria/) (2026-07-20) and
[Fall call](https://sbir-sttr.connectwerx.org/portfolio-items/fy26-fall-opportunity/) (2026-12-11);
[NSF 26-510](https://www.nsf.gov/funding/opportunities/small-business-innovation-research-small-business-technology/nsf26-510/solicitation)
and NSF's [eligibility](https://seedfund.nsf.gov/solicitation-eligibility/) and
[budget](https://seedfund.nsf.gov/solicitation-budget/) pages.

**What this means for the lab.** STTR is the route where a BYU faculty member can lead as a BYU employee, at DoD,
DOE and NASA. At NSF the PI has to come from the company, with the faculty member as co-PI. SBIR needs a PI who works
mainly for the company, such as a graduate or staff member who joins it, with BYU as a subcontractor for up to a
third of Phase I.

### BYU's side

From BYU's public policy pages. Five relevant policies need a BYU sign-in and weren't read: Faculty Leaves,
Part-Time One Employer, Supplemental Research Compensation for Externally Sponsored Work, Legal Documents, and
Employee-Vendor.

- **Outside work** ([Conflict of Time or Interest Policy](https://policy.byu.edu/view/conflict-of-time-or-interest-policy), 2025-04-07):
  - A company in which an employee owns more than 10% is a "Related Party", and the employee may not negotiate or
    influence BYU's contracts with it, the STTR subaward included.
  - Running a business, being one of its officers, or consulting needs written approval from the chair, dean or
    supervisor. Faculty may spend up to four days a month on outside work while under contract, with the chair's
    approval.
  - When outside work interferes, the employee may ask for a personal leave or a salary reduction "as a temporary
    solution", approved by the associate academic vice president for faculty development.
- **Financial conflicts in research**
  ([FCOI Policy](https://policy.byu.edu/view/financial-conflict-of-interest-in-research-policy), 2025-04-07):
  - Any equity in a privately held company is a significant financial interest, and the disclosure form goes to the
    department chair before the proposal is submitted.
  - Using students or staff, or university resources that aren't paid for, for a company the investigator owns part
    of is a listed conflict.
- **Consulting and IP** ([Intellectual Property Policy](https://policy.byu.edu/view/intellectual-property-policy), revised 2024-12-16):
  - Employees may consult for a company or do sponsored research for it, but not both at once, unless a management
    plan is approved.
  - University resources may not be used for start-ups.
  - BYU owns inventions made within the job or with substantial university resources. A developer who owns 10% or
    more of the licensee gives up the developer's share of license income.
- **Sponsored research**
  ([Sponsored Projects Handbook](https://finserve.byu.edu/00000193-6566-d995-a9db-eff6a47a0001/sponsored-programs-handbook),
  October 2025; [Getting Started](https://spo.byu.edu/getting-started); [Subrecipients](https://spo.byu.edu/subrecipients)):
  - "Faculty members not on leave are not to be line officers in outside companies", and by default one person
    can't be both consultant and PI on the same project.
  - A subaward under a company's STTR goes through BYU's Research Administration Office as a Kuali proposal naming
    the company as sponsor, and the associate academic vice president for research and graduate studies signs it.
  - Internal review needs at least 5 business days. A proposal with a financial conflict of interest or an industry
    partner counts as "complex" and needs **six weeks'** notice.
  - BYU charges its full negotiated indirect rate: 51.5% of modified total direct costs on campus and 26% off campus,
    fixed for 2024 to 2028.
  - BYU doesn't take classified work, accepts only short publication delays, and discourages work for hire.
- **Spinout help:** BYU has no SBIR or STTR page of its own. Its
  [Technology Transfer Office](https://techtransfer.byu.edu/entrepreneur-and-innovator-toolkit) points to the
  state's SBIR center (below) and offers validation and traction grants for student startups.

### Utah's help

- **[Nucleus Grow](https://nucleusutah.org/grow/)**, formerly the Utah Innovation Center (it moved to the Nucleus
  Institute on 2025-07-01), is Utah's SBIR and STTR office and its SBA FAST partner.
  - Free consultations, editing and reviews, from registration to submission, and a monthly SBIR 101 workshop.
  - The company must be headquartered in Utah and registered with the state.
- **[UTIF](https://nucleusutah.org/downloads/UTIF-Program-Announcement-October-2026.pdf)**, the Utah Technology
  Innovation Funding program (revised October 2026), is the state's Phase 0 money:
  - **Microgrant:** $3,000 ($5,000 in rural counties, which exclude Utah County), paid after submission. It is for
    first-time applicants (no award in five years) aiming at a Phase I of at least $125,000. The proposal has to be
    shared with a Nucleus Grow reviewer at least two weeks before the deadline, and the application is due four
    weeks before it.
  - **Bridge loan:** up to $50,000 ($60,000 rural), at most two per company, for Phase I winners writing their
    Phase II. It is forgiven of interest if the product succeeds commercially, and otherwise repaid over up to five
    years with interest.
  - Funds go first come, first served. No state match of Phase I or II awards was found.
- **Nucleus Fund:** $40M of state-backed venture capital (renamed from the Utah Innovation Fund on 2026-07-01 by
  [H.B. 373](https://le.utah.gov/Session/2026/bills/enrolled/HB0373.pdf)), for companies commercializing technology
  developed with a Utah university's commercialization program, which includes BYU's. It could supply the match for a
  strategic breakthrough award later.
- **FAST:** SBA renewed Utah's FAST grantee on 2026-09-22 ([SBA](https://www.sba.gov/sba-newsroom/2026/09/22/sba-awards-more-8-million-fast-grants-fuel-next-generation-breakthrough-innovators/)).
- **[APEX Accelerator](https://business.utah.gov/apex/)**, funded by DoD: free counseling on SAM registration,
  government bids and cybersecurity rules, at seven locations. It doesn't help write SBIR proposals.
- **[Utah SBDC](https://utahsbdc.org/)** (hosted by Utah State University): free business consulting, with no
  SBIR-specific service.

## 5. What a small business would need ready

1. **A company that fits the rules:** for-profit, at most 500 employees including affiliates, and more than 50% owned
   and controlled by US citizens or permanent residents, checked at award. For Utah's help it must be headquartered
   in Utah and registered with the state.
2. **[SAM.gov](https://sam.gov/) registration**, which issues the UEI and CAGE code and has to be renewed every
   year. Start weeks ahead.
3. **The SBA Company Registry at [SBIR.gov](https://www.sbir.gov/)**, whose Control ID and proof of registration go
   with every proposal. SBA's identity check takes extra time, and DoD warns that "verification cannot be expedited".
4. **Accounts on each submission portal:** DoD's DSIP (through Login.gov), NASA's ProSAMS, Research.gov for NSF, and
   the pitch form for DOE's call. NSF needs none of these for a Project Pitch, only for the full proposal.
5. **A PI who meets the agency's rule.** For SBIR, the PI's main employment has to be at the company by the award. At
   BYU that means a leave or a reduced appointment for a faculty member, so plan instead on someone who joins the
   company.
6. **Foreign-ties disclosures** (the Policy Directive's Appendix III questions; DoD's Volume 7 web form). They are
   screened harder since the 2026 law, so know the company's owners, investors, licenses and partners.
7. **For STTR, from the research institution:**
   - a letter of commitment, a statement of work and a subaward budget at BYU's negotiated rates, through BYU's
     Research Administration Office (5 business days at least, six weeks if there is a conflict of interest);
   - the signed allocation-of-rights agreement, due with the proposal at DoD and NASA.
8. **Conflict-of-interest paperwork** at BYU, before submission, for any faculty member who owns part of or works for
   the company. Also a plan for who negotiates the subaward, since a faculty member who owns more than 10% may not.
9. **Letters of support** from likely customers or partners, and a commercialization plan, since every agency's
   review weighs commercial potential.
10. **Cybersecurity and export control as each topic sets them:** for example, Navy DON27TZ02-NV013 asks for CMMC
    Level 2 (self-assessed). Check every topic's ITAR flag, because BYU doesn't do classified work and universities
    can't publish export-controlled results.
11. **A way to track costs and hours by project,** since the work shares are measured in costs (DoD, NSF) or in hours.

The real budget, letters, disclosures and any partner's terms belong in a proposal's private repo, not here.

## 6. How this was done, and what wasn't

**Method.** Each agency's own documents were read on 2026-12-14:

- **DoD:** all 134 open and pre-released FY2027 topics, their Q&A and the component instructions, through DSIP's
  public API, plus the closed topics from 2025 and 2026.
- **NASA:** Appendix 27A-I and the BAA amendments.
- **DOE:** the ConnectWerx call, the topic PDF and the Q&A files.
- **NSF:** NSF 26-510 and 26-511 and the seedfund pages.
- **The rest:** NIST, DOT, DHS and USDA pages, sbir.gov copies, and the law and bill history from govinfo.

Two Edison literature searches (in [`edison/`](edison/)) covered past topics and the reauthorization. BYU and Utah
facts are from their public pages only. Nobody was contacted, and nothing was registered for or submitted.

**Done**

- Program status, with dates and sources (section 1).
- Every agency asked for searched, with fitting topics recorded in `topics.csv` (23 rows) and ranked into the two
  lists.
- Route rules by agency, BYU's policies, Utah's programs, and a readiness list.
- Sterling's follow-up leads:
  - **ENABLE.01.27A:** checked against NASA's appendix; SBIR only, so a small business is prime with no academic
    partner required.
  - **The ConnectWerx "FY26 Fall" call:** checked against DOE's own announcement. It is **DOE's**, not DoD's; every
    topic can go SBIR (company alone) or STTR (with a research institution), chosen at the full application.

**Not done, or limits**

- **Pages that refused the runner:** congress.gov (bill status came from govinfo's copy), sbir.gov's search API
  (maintenance), DOT's pages, business.utah.gov, a University of Utah page behind a bot check, and BYU's sign-in
  policies. The CubXL Pi tunnel wasn't used: the pages Sterling named loaded directly, and the blocked ones had
  official copies elsewhere.
- **Pages that need a login, not opened:** NSF's Project Pitch portal.
- **Not looked for:** program officers' views, and award databases beyond the Edison searches.
- **Fit scores are judgment.** A topic author or program manager may read a topic differently; DoD's pre-release
  period is the time to ask through DSIP's topic Q&A.
- **Not tracked:** NIH and EPA topics (outside the lab's work), and new DoD releases after 2026-12-14. Topics appear
  every month, so check DSIP on the first Wednesday of each month.

## Files

| File | What it is |
|---|---|
| [`topics.csv`](topics.csv) | one row per fitting topic: agency, number, title, link, route, amounts and periods, dates, eligibility, the matching work, fit and sources |
| [`build_topics.py`](build_topics.py) | holds the records, writes `topics.csv`, and rewrites the two tables above |
| [`edison/`](edison/) | two Edison `LITERATURE_HIGH` searches: past SBIR/STTR topics and awards for work like the lab's, and the reauthorization (answers, metadata and full trajectories) |
