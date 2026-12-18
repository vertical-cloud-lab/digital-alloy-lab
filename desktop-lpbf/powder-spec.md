# Powder specification: the 20–63 µm cut, what qualification asks of it, and what each lot records (decisions.md item 18)

For [`decisions.md`](decisions.md) item 18 (the sieve cut, decided 20–63 µm on 2026-12-09) and Sterling's question that
day: *"Industrially, e.g., for NASA or defense applications, do people do a lower threshold sieve? If so, i.e., if this is
important for qualification, add that in."* Two passes answered it on 2026-12-09, and this file folds them into one:

- D5's first pass on [PR #266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) (`fafdc9d`), which
  wrote a specification and re-ran the spreading numbers on 20–63 µm;
- the deeper pass of [PR #340](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/340)
  ([issue #337](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/337)): an Edison literature review
  ([`edison/powder-spec-psd/`](edison/powder-spec-psd/answer.md)) and a manual search of NASA-STD-6030, MSFC-SPEC-3717,
  the FAA's and ESA's documents and SAE AMS7018, with the dust hazard and the checks on each lot.

They gave the same answer, cut and limits. Where they differed, this file takes PR 340's checks on each run, hydrogen, the
route for a lot that fails, the cost and the sources, and D5's re-run of the spreading numbers (§10). Only suppliers'
public sheets are cited (§3).

Nothing here has been bought, measured on our aluminum powder, or reviewed by BYU EHS for this purpose (EHS has approved
the lab's aluminum work, [`decisions.md`](decisions.md) item 5). Prices are public list prices read on 2026-12-09 or marked
estimates, and totals are rounded to the nearest $500.

## 1. The answer

**Is removing the fines part of qualification?** The *limit* on fines is; the *step* that removes them is not.

- **NASA requires a written fines limit.** NASA-STD-6030 (Table 9, row d) and MSFC-SPEC-3717 ([PCQR-2] d) both require the
  powder specification to give "explicit limits in weight percent on the quantity of coarse and fine particles outside the
  PSD range". It must also give the sampling and measuring method, and (6030 only) the powder's flow and spreading
  behavior. That specification is one of the three things that define a qualified process (6030 [AMR-36]); once the
  process is approved, "changes are prohibited without formal reevaluation and approval". Reused powder must still meet
  the original specification, and virgin powder may not be added to bring it back.
- **The defense and aerospace documents we could read say the same in general terms.** These are NAVSEA's 2018 AM letter,
  the Air Force's AM bulletin EZ-SB-19-01, the America Makes/NIAR operational-qualification guidance (AFRL-2025-1254),
  NCAMP-DRAM's LPBF specifications, the FAA's AC 33.15-3 for engine parts ("particle size distribution (including size
  limits)") and ESA's ECSS-Q-ST-70-80C. The size distribution goes into the approved powder specification and is then
  frozen:
  - powder bought to a different specification means a full requalification of the machine;
  - a new vendor to the same specification means a partial one;
  - a new heat needs only verification.
- **Only SAE's AlSi10Mg powder specification names a cut, and no document read gives a tolerance or method for it.**
  AMS7018's scope lists Class A as "20-63 μm, maximum oxygen concentration of 0.10% (1,000 ppm)". It sits beside Classes B
  (15–53 µm), C (10–90 µm) and D (20–90 µm). How much of a Class A lot may lie outside 20–63 µm, and how that is measured,
  is in AMS7018's paywalled body and in SAE's size-class document AMS7025. Neither was seen. No document read says the
  fines must be taken out by a classifier rather than avoided by the atomizer. §2 lists what was read in full and what
  only as a scope page.
- **In industry the fines come out where the powder is made,** in the gas atomizer's cyclones and air classifiers (§5).
  Supplier datasheets name only sieving. NASA Glenn's 2023 short course on feedstock calls removing fines with a
  635-mesh (20 µm) sieve "borderline impossible" and says air-based separation does it better.

**What our specification says** (§7 gives it row by row, in NASA-STD-6030 Table 9's order):

- **Cut: 20–63 µm.** The decided cut stands. It is AMS7018's Class A and the commonest aluminum LPBF cut (§3). It suits
  30–60 µm layers, and nothing found argues for another.
- **Limits: at most 5 wt % above 63 µm and at most 5 vol % below 20 µm.** Höganäs publishes these for its 20–63 µm grade,
  and both passes chose them. Oxygen is at most 0.10 %, as in AMS7018 Class A.
- **How each limit is checked.** The 63 µm top is a sieve (No. 230) and is checked by sieve analysis. The 20 µm bottom
  is checked by laser diffraction on every run and lot, because sieve analysis (ASTM B214, ISO 4497) stops at 45 µm.
- **The limits are provisional** until three lots have been measured (§7, row d). Then D10, D50 and D90 windows are set
  from those lots and frozen, as NASA-STD-6030 Table 18 asks of design data from 3 to 5 lots.

**How our atomizer's powder gets its lower cut.** It doesn't need a fines-removal step, so the cut is a measurement, not a
sieve:

- **There is almost nothing to remove.** Our only measured size distribution is the NAB lot of PR 226 (5,937 particles,
  SEM). Below 20 µm it holds 0.054 % of the mass that passes 63 µm. Rescaled for aluminum, it holds 0.044 %
  ([PR 175](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/175)'s analysis, re-read for §9). Every
  ultrasonically atomized aluminum lot in the literature has D10 of 36–45 µm (PR 175).
- **A 20 µm sieve would only blind and slow the step.** The step the powder needs is the 63 µm sieve.
- **If a lot fails the fines limit,** for instance from a 60 kHz plate or heavy satellites, it goes to development builds.
  If our process starts making fines routinely, the next step is an ultrasonic 25 µm sieve in the glovebox (about $8,500)
  or toll air classification for kilogram lots (§5). Don't buy an air classifier at this scale, and don't sieve wet.

**What it does to yield.** The lower cut costs almost nothing; the top cut sets the yield:

- **Below 20 µm:** about 0.01 % of a run's mass on the NAB-based estimate, and about 1 % at most on a log-normal model of
  35–40 kHz powder.
- **20–63 µm:** our NAB lot rescaled for aluminum puts about 17 % of a run here (PR 175's interval 8–30 %). Yankin et al.
  2025 passed about 75 % of ultrasonically atomized AlSi12 (35 kHz) through 63 µm, and AMAZEMET's public figure is "up to
  80 %" usable.
- **The coarse fraction goes back into the next charge.** The first aluminum run's sieve masses settle which number holds
  (modules.md §3.1, check 4).

**What each lot is checked for, and the cost** (§8):

- **Each atomizer run, before it is blended:** the mass of every fraction in the lab, plus laser-diffraction size and
  O and H by inert-gas fusion, sent out. These use about 5 g.
- **Each lot:**
  - in the lab: Hall or Carney flow, and apparent and tap density, none of which uses up powder;
  - sent out: chemistry by ICP-OES;
  - SEM at BYU's microscopy facility;
  - the exposure history.

  Qualification lots add N and the full certificate.
- **Cost:** about **$500 a lot** of one run when samples go out in batches, and **$1,000** for a lot sent alone (order
  minimums). The lab's own flow and density kit is about **$5,000** once (range $4,000–6,000). Laser diffraction
  in-house (about $15,000 used) pays for itself only after roughly 40–150 measurements.

**The fines are also the most dangerous part of the powder** (§6). Below about 10–20 µm aluminum ignites more easily
and burns harder. A 20–63 µm aluminum powder is still explosible, and any fines collected in a pan, a jar or a filter
are the worst material in the lab. NFPA 484 is now part of NFPA 660 (2025), Chapter 22.

## 2. What the standards and programs require

### 2.1 NASA: NASA-STD-6030, NASA-STD-6033 and MSFC-SPEC-3717 (read in full)

NASA qualifies a **material process** (QMP), not a powder. Each QMP is fixed by three things: the feedstock specification
and its controls, the machine and build controls, and the post-processing (NASA-STD-6030 [AMR-36]). Once approved, "a QMP
record defines a fixed process for which changes are prohibited without formal reevaluation and approval" (§5.5.4). So
whatever the powder specification says about fines is frozen with the process; a different cut is a different QMP.

What the powder specification has to contain is 6030's Table 9, *Virgin Powder Feedstock Controls* ([AMR-38]); MSFC-SPEC-3717
[PCQR-2] (2017, still active) has the same list, minus row j:

| Row | Requirement (quoted or closely paraphrased) | What it means for the lower cut |
|---|---|---|
| a | producer and distributor under an AS9100 / AS9120 QMS, or an equivalent the cognizant engineering organization (CEO) approves | our atomizer is the producer; the lab's own procedure stands in for the QMS |
| b | "Specifying unambiguously the method of powder manufacture" | the cut steps (sieve, classifier, none) are part of the method |
| c | chemistry, with methods and tolerance | O, N, H included |
| **d** | **"Specifying particle size distribution (PSD) requirements and the acceptable methods for powder sampling and determining the PSD, including explicit limits in weight percent on the quantity of coarse and fine particles outside the PSD range."** | **a fines limit is required**, in weight percent, with its method |
| e | morphology, at least qualitatively, and "limits on satellite/agglomerated particles" (ASTM F1877, B243 terms) | |
| f | each heat or batch blended into a lot meets the whole specification on its own | each atomizer run checked before runs are blended |
| **g** | **"Prohibiting post-production additions to the powder lot for control of PSD or chemistry (doping)"** | fines (or coarse) can't be added back to tune a lot |
| h | cleanliness and contamination, "including moisture content for sensitive materials" | Al is moisture-sensitive (hydrogen porosity) |
| i | packaging, labeling, environmental controls | |
| j | "Specifying rheological (flow and spreading) behavior of the powder and associated method of verification" (6030 only) | fines are what spoil flow |
| k | a certificate of compliance for every requirement, with heat and lot identifiers and the dates and places of production | the lot record |

Reuse ([AMR-39]; 3717 [PCQR-3]) adds: powder at the reuse limit "continues to meet all requirements of the original feedstock
specification" (so the fines limit too); "used feedstock is sieved in accordance with the coarse particle limits" after
every build, i.e. reuse sieving is a top cut only; and "When a reused feedstock no longer meets the virgin feedstock
requirements, the addition of virgin feedstock or other additions to bring the feedstock back into specification is not
allowed." MSFC-SPEC-3717 suggests starting limits "for powders that readily oxidize, (e.g., titanium or aluminum alloys)":
500 hours of machine operation, 30 days, or 10 build operations, whichever comes first.

3717's non-mandatory Appendix A says why the fines get their own limit and how to see them: "large particle control and
verification is typically feasible with a sieve process. The quantity of the smallest particles (fines) will influence the
powder rheology characteristics and therefore also requires control. Verification of particle size distribution below 45
microns requires methods such as light scattering, sedimentation, or image analysis. Examples include ASTM B215 (sampling),
ASTM B214 (sieving), ASTM B822 (light scattering), and ISO 13322 (image analysis)." 6030 itself names no PSD method.

Lot counts: a "lot-mature" design allowable in 6030 needs 3 (physical properties) to 5 (tensile, fatigue) feedstock lots,
nominally balanced (Table 18), because "Variations in the chemistry and morphology of the feedstock, even within
specification limits, result in variability". A **powder lot** is powder "manufactured by the same process and equipment and
blended simultaneously"; it may hold several heats "when all heats independently meet the powder specification".

NASA-STD-6033 (equipment and facility control; revalidated 2026-01-07 with no changes) sets no PSD limits. It governs the
powder's handling: traceability of the lot and its certificate for the life of the part [EFCR-3]; storage and handling
procedures that cover health and fire hazards, SDSs, a lot number on every container, humidity, opened containers and
disposal [EFCR-4]; **one material per powder machine** [EFCR-5], tailored in the facility plan for machines built to change
materials; **one feedstock lot at a time in a machine of 0.05 m³ build volume or less** [EFCR-6]; documented cleanout and
a cleanliness check before a new lot or material [EFCR-8] ("Should materials be switched, the system has to be verified
clean before qualification or requalification activities begin"); controlled blending [EFCR-9]; and sieve equipment
named among the "critical associated equipment" kept under maintenance.

### 2.2 SAE, ASTM, ISO/ASTM and AWS (mostly scope pages)

These are paywalled. The scope pages say what each covers; the clauses with numbers were not seen, except where a public
document quotes them. Read status is in the table of §2.4 and in the sources list.

- **SAE AMS7002 / AMS7002A** (powder production, 2018 and 2022) is "intended to be used in conjunction with AMS powder
  specifications for additive manufacturing", so the size distribution is left to the alloy's powder specification. The
  America Makes/NIAR operational-qualification guidance (AFRL-2025-1254, read in full), in its section that "relates to
  AMS 7002", says a powder specification "should include… Chemistry, Production Method, Particle size distribution,
  Morphology, Lot definitions", and optionally "Entrapped porosity limits… Moisture, Powder flow, Tap and apparent density,
  Repose angle, and/or spreadability".
- **SAE AMS7025** (2021, reaffirmed 2025), *Metal Powder Feedstock Size Classifications*, "covers particle size
  classifications and corresponding particle size distribution requirements for metal powder feedstock conforming to a
  classification". This is where SAE would put an undersize limit for a class. Its table was not seen.
- **SAE aluminum powder specifications** exist for AlSi10Mg (**AMS7018**, 2020), the A20X-type 4.6Cu-3.4Ti-1.4B-0.75Ag-0.27Mg
  (**AMS7033**, 2021), 7.0Si-0.55Mg-0.12Ti (**AMS7020**, 2021, the F357 family) and Aheadd CP1 (**AMS7074**, 2025), with
  **AMS7030** (2024) for AlSi10Mg LPBF parts. No SAE specification for an Al-Mg-Sc-Zr (Scalmalloy-type) powder was found.
  Their size clauses were not seen, except AMS7018's classes, which its scope (in Standard Norge's catalog) lists:
  - Class A "20-63 μm, maximum oxygen concentration of 0.10% (1,000 ppm)";
  - Class B 15–53 µm and Class C 10–90 µm, both at 0.15 % oxygen;
  - Class D 20–90 µm at 0.10 %.

  A class's tolerance and its method are in the body.
- **SAE AMS7003 / AMS7003A** (the LPBF process) asks for a powder-management process control document (§3.1.6, per the
  OQ guidance) and a moisture and contamination control plan (§3.1.7). The guidance lists what goes in it: incoming
  inspection, storage "Environmental control/monitoring (humidity, temperature)", "Labeling (lot, powder type, uses)", a
  "Lot control strategy", "Reuse counting" and the "Definition of what constitutes a 'use'", and sieving instructions with
  sieve inspection.
- **SAE AMS7031** (reuse): "Unless otherwise specified, powder prepared for reuse… is intended to be conforming in physical
  and chemical attributes as defined by the originating virgin powder specification." **ARP7044** sets a two-part label
  for used powder's history. **AMS7032** (machine qualification) has a table of changes and the requalification each
  needs; the OQ guidance's own version gives a full OQ for "New powder ordered to different specification", a partial one
  for a new vendor to the same specification, and verification only for a new heat.
- **ASTM F3049** is a guide to characterization methods, "a reference for existing standards", with no limits.
  **ISO/ASTM 52907:2019** (also ASTM F3382) is the feedstock standard. Its preview (read) shows it covers "documentation and
  traceability; sampling; particle size distribution; chemical composition; characteristic densities; morphology;
  flowability; contamination; packaging and storage" and used powder. Its normative references are ISO 13320 (laser
  diffraction), ISO 4497 (sieving), ISO 13322-1/-2 (image analysis), ISO 3923 (apparent density), ISO 3953 (tap density)
  and ISO 3954 (sampling). It has an example certificate (Annex B). Its size clause (§4.4) was not seen.
  **ISO/ASTM 52928:2024** extends it to the life cycle of used powder.
- **ASTM B822** (laser scattering, 0.4–2000 µm) "may be used… for establishing conformance, as in acceptance testing",
  but "cannot guarantee directly comparable results from different types of instruments", so the specification names the
  instrument and method. **ASTM B214** (sieve analysis) covers sieves with openings from 45 to 850 µm, and
  ISO 4497 is "not applicable to metallic powders having a particle size wholly or mostly under 45 µm". **So a 20 µm
  limit can only be verified by laser diffraction or image analysis;** sieving can verify the 63 µm top.
- **ASTM F3001** (Ti-6Al-4V ELI), **F3055** (alloy 718) and **F3318** (AlSi10Mg) are part specifications. Their
  abstracts list feedstock among what they cover (F3318: "chemical composition of feedstock (pre-alloyed metal powder…)",
  with supplementary requirements S1–S16). Their powder size, blending and reuse clauses were not seen. Edison's sources
  describe F3318 as leaving the powder's size limits to the purchaser.
- **AWS D20.1** (fabrication by AM) was not read. Only an AWS magazine article on its 2026 revision was.

### 2.3 Defense and aerospace programs

- **US Navy.** NAVSEA's AM guidance letter Ser 05T/2018-024 (read in full) says "powder requirements (chemistry, size
  distribution, morphology, and rheology) shall be included in the TDP" and "Powder may be re-used with a NAVSEA-approved
  process control procedure". NAVSUP's 2025 source-approval brochure: "Once the manufacturer's process is qualified, the
  PCDs are fixed and any changes… will require requalification". NAVSEA's powder bed fusion requirements document,
  S9074-A2-GIB-010/AM-PBF (January 2020, public), was not found and not read.
- **US Air Force.** Structures bulletin EZ-SB-19-01 (read in full): "The AM raw material shall be demonstrated to be in
  control through specifications, acceptance testing, and material re-use limitations as approved by the procuring
  agency", with traceability to "raw material source and lot, material re-use".
- **NCAMP-DRAM** (NIAR's shared AM database, distribution unlimited, read in full). Its LPBF operational qualification
  (ND-ME 001) says "OQ should be performed with the maximum reused powder" and lists "New powder supplier" among the events
  that trigger requalification. Its Ti-6Al-4V material specification (ND-ME 004) fixes the process after approval and
  traces each part to "build number, powder lot, and heat treatment". Its metals appendix lists "Powder Specs: Chemistry,
  Powder Size Distribution (PSD), Morphology" and a "Feedstock Management Plan", and records the "Number of lots" and
  "Powder reuse number".
- **America Makes and ANSI's standardization roadmap** (v3, 2023; §2.2.1 read) withdrew its size-distribution gap (PM3). It
  keeps a gap on error in measuring the size distribution (PM17) and a gap for a "Test Method to Assess Hydrogen Content in
  Aluminum Powder Feedstocks" (PM14). It also notes that used powder "can currently only be verified against precursor
  material specifications defined in their virgin state" (PM18).
- **NASA Glenn's feedstock short course** (AIAA, October 2023, NTRS 20230014532, read in full) is the clearest public
  statement of practice:
  - a cut by mesh "is the simplest way but lacks some specificity", while d values (for example "d10 = 20µm, d50 = 30µm,
    d90 = 50µm", per ASTM B822) "require actual knowledge of the PSD";
  - "Fines in LPBF cuts can greatly impact flowability. Removing fines (e.g. 635 mesh) is borderline impossible", and
    "Air-based techniques (e.g. cyclone separation) can remove fines more efficiently";
  - "Specification of fines (d10) is based on weight/volume";
  - the share of an atomizer's output in the LPBF range "is proprietary, but often <50%".
- **The FAA.** AC 33.15-3 (2023), on powder bed fusion for aircraft engine parts; §8.1 read in full. "The key
  characteristics of the powder, such as powder chemistry, particle shape, particle size distribution (including size
  limits), cleanliness, and powder flow characteristics should be identified and defined in the feedstock specification
  along with acceptance testing requirements. The feedstock specification should also identify the powder production
  method." Reused powder must still conform to the feedstock specification. The applicant sets the reuse limits ("number
  of build cycles, number of build hours, hours in the machine, and powder oxygen level") and shows that parts still meet
  their requirements at the limit.
- **ESA.** ECSS-Q-ST-70-80C (2021), on metal powder bed fusion for space; clause 13 read in full.
  - Every powder is tested for chemistry (light elements included), size distribution, apparent and tapped density, and
    flow.
  - The procurement specification sets limits on each of these, and the certificate gives the measured values.
  - Its notes name the methods: B214 or ISO 4497, B822 or ISO 13320, and ISO 13322 for size; ASTM E3061 for aluminum
    chemistry. They also warn that aluminum powders pick up moisture, which can be measured by Karl Fischer titration or
    thermogravimetry.
  - Powder lots may not be mixed for its class 1.1, 1.2 and 2 parts, though batches within a lot may.
  - Recycled powder is allowed once it has been validated.
- **Not covered:** MMPDS (only its 2026 highlights, which have no powder bed aluminum), CMH-17 (polymers), and Airbus's
  and Boeing's internal specifications (not public).

### 2.4 Summary

| Document | A fines limit required? | How the size distribution is set | Method named | Other lot records | Read |
|---|---|---|---|---|---|
| NASA-STD-6030 (2021) | **Yes: explicit weight-% limits on fines and coarse** (Table 9 d) | in the feedstock specification, frozen with the QMP; reused powder must still meet it | sampling and method must be specified; none named | method of manufacture, chemistry, morphology and satellites, blending, no doping, moisture, packaging, flow and spreading, certificate per heat and lot | **full** (powder clauses) |
| MSFC-SPEC-3717 (2017, active) | **Yes** ([PCQR-2] d, same words) | the same; reuse starting limits for aluminum: 10 builds, 30 days or 500 h | B215 sampling, B214, B822, ISO 13322 (examples, Appendix A) | as 6030, without the flow row | **full** (powder clauses, appendices) |
| NASA-STD-6033 (2021, revalidated 2026) | no size limits | follows 6030 | – | traceability, storage and handling, one lot in a machine of ≤ 0.05 m³, one material per machine, cleanout | **full** (§4.3) |
| SAE AMS7002 / 7002A | not seen | left to the alloy's AMS powder specification | not seen | per the OQ guidance: chemistry, production method, size, morphology, lot definition; optional moisture, flow, densities, porosity | scope page + secondary |
| SAE AMS7025 (size classes) | possibly (undersize per class); not seen | size classes | not seen | – | scope page |
| SAE AMS7018 (AlSi10Mg powder) | the classes are size ranges; their tolerance not seen | Class A 20–63 µm with O ≤ 0.10 %; B 15–53, C 10–90, D 20–90 µm | not seen | not seen | scope (Standard Norge) |
| SAE AMS7033, 7020, 7074 (other aluminum powders) | not seen | not seen | not seen | not seen | scope pages |
| SAE AMS7003 / 7003A, AMS7031, AMS7032, ARP7044 | no | powder-management PCD; reused powder meets the virgin specification; a different powder specification means a full OQ | – | incoming inspection, storage humidity and temperature, labels, lot control, reuse count and definition of a use, sieve inspection | scope pages + secondary |
| ASTM F3049 | no (guide) | points to methods | B214, B822 and others | – | scope page |
| ISO/ASTM 52907 (= F3382) | not seen (§4.4) | §4.4 | ISO 13320, 4497, 13322 | traceability, sampling, chemistry, densities, morphology, flow, contamination, packaging and storage, used powder, example certificate | partial (official preview) |
| ASTM B822 / B214 / ISO 4497 | – | – | laser scattering 0.4–2000 µm; sieves 45–850 µm only | – | scope pages |
| ASTM F3001, F3055, F3318 | not seen | not seen | not seen | feedstock chemistry (F3318) | abstracts |
| AWS D20.1 | not seen | not seen | not seen | not seen | secondary only |
| NAVSEA 2018 letter, NAVSUP 2025 | no | in the TDP; process control documents fixed after qualification | – | chemistry, size distribution, morphology, rheology; approved reuse | full |
| USAF EZ-SB-19-01 | no | specification, acceptance testing and reuse limits approved by the procuring agency | – | source and lot, reuse | full |
| NCAMP-DRAM ND-ME 001 / 004, appendix | no | in the powder specification; process fixed after approval | – | powder lot traceability, number of lots, reuse number; OQ at maximum reuse | full |
| FAA AC 33.15-3 (2023, engine parts) | "size limits" required; no number | feedstock specification, with acceptance tests and the production method | – | chemistry, shape, cleanliness, flow; reuse limits by cycles, hours or oxygen | full (§8.1) |
| ESA ECSS-Q-ST-70-80C (2021) | limits required; no number | procurement specification; measured values on the certificate | B214 / ISO 4497, B822 / ISO 13320, ISO 13322 | chemistry with light elements, apparent and tapped density, flow; moisture advised; no mixing of lots for class 1.1–2 parts | full (clause 13) |
| America Makes/NIAR OQ guidance (AFRL-2025-1254) | no | in the powder specification; a different specification means a full OQ | – | as AMS7002 / 7003 above | full |
| NASA Glenn short course (2023) | practice: fines limited through d10 | mesh cut or d values | ASTM B822 | – | full |

## 3. What qualified aluminum powders are sold as

Every supplier and machine maker found sells aluminum at or near **20–63 µm**. Few publish a limit on the fines, and none
says how they are taken out. All entries are from the public datasheet or web page (read in full), as of 2026-12-09:

| Supplier, powder | Cut (µm) | Fines limit as published | Size method | Flow and density | Oxygen |
|---|---|---|---|---|---|
| Carpenter Additive, PowderRange AlSi10Mg | 20–63 | **≤ 10 vol % below 20 µm**; ≤ 10 wt % above 63 µm | laser diffraction (ASTM B822) for the fines; sieve (B214) for the top | Carney (B964) and apparent density (B212), measured and reported | 0.10 % (N 0.05 %) |
| Höganäs, forAM AlSi10Mg 20-63 GA | 20–63 | **"max 5 % over and under size"** | sieve (MPIF 05, ASTM B214, ISO 4497) | Carney 19 s/50 g; AD 1.35 g/cm³ | 0.02 % typical |
| ECKART, AMspheres AlSi10Mg 20-63 (2023) | 20–63 | **D10 23–30 µm** (D50 36–46, D90 57–65) | laser diffraction (B822) | Carney ≤ 25 s/50 g (B964); AD ≥ 1.3 g/cm³ (B417) | – |
| ECKART, A20X (A205) | 20–63 "as standard" | D10 20, D90 63 µm | – | – | – |
| Gränges, AlSi10Mg for AM | – | **D10 26–32 µm** (D50 40–45, D90 53–61) | dynamic image analysis | AD 1.3 (ISO 3923-2), tap 1.6 g/cm³ (ISO 3953) | – |
| Valimet, AM series, "C" grade | −63/+20 | nominal D10/D50/D90 26/42/64 µm | laser diffraction; its quality page names B822 and B214 | a guaranteed minimum Hall flow (value not published) | Scalmalloy (made under APWORKS's license) < 0.10 %, H < 0.05 % |
| AP&C (Colibrium Additive), aluminum | 15–53, 15–63 (white paper also 15–45, 20–63) | "sieved to the requirements of each customer" | – | Hall 76–109 s | 0.06–0.07 % typical |
| Equispheres, F357 | – | D10 > 40, D90 < 80 µm typical | – | Hall ≤ 45 s, Carney ≤ 11 s/50 g | – |
| Toyal, Kymera, Tekna, m4p | 20–63 among their cuts (Kymera: "15-45, 20-63, 25-75 and 45-106") | – | – | – | – |
| Xact Metal's sheet for IMR AlSi10Mg (measured, not a limit) | – | d10 31.6–32.1 µm | laser diffraction (B822) | – | – |

**Machine makers** qualify their parameters on a size range and leave the fines to the powder maker:
- Nikon SLM gives 20–63 µm for all its aluminum alloys (AlSi10Mg, AlSi7Mg0.6, F357, Scalmalloy, A2024-RAM2C) and says "All
  SLM® systems allow the use of materials from any supplier".
- Renishaw recommends 20–60 µm (2026 sheet; 20–63 µm in 2024) with O and N ≤ 0.20 %, and says its own powder is
  "supplied to a tighter specification".
- EOS's AlSi10Mg sheet gives 25–70 µm as a "Generic Particle Size Distribution", and its machines sieve used powder at
  90 µm.
- Colibrium Additive uses 15–63 µm, with chemistry to ASTM F3318 or AMS7018. Additive Industries: "15-45μm or 20-63μm".
  AddUp: 20–63 µm. Trumpf's aluminum sheet (archived) listed ECKA Granules' AlSi10Mg at 20–56 µm and IMR's at
  20–63 µm.

**A20X and Scalmalloy** follow the same pattern. A20X is 20–63 µm at ECKART and 10–53 µm for Colibrium's 40 µm layers.
Scalmalloy is 20–63 µm on Colibrium's and Nikon SLM's sheets.

**AMAZEMET**, which makes our atomizer, publishes the d50 for each plate frequency but no size distribution for aluminum
(§9). Its LPBF page recommends 15–45 µm for fine detail and 15–52 or 15–63 µm otherwise, and says "minimizing sub-15- or
sub-20-µm particles improves operational safety".

What the sheets show:

- **20–63 µm is the default** for aluminum, and AMS7018's Class A, which is why decisions.md item 18 chose it.
- **Of the sheets read, only two publish a percentage limit on fines.** Carpenter allows ≤ 10 vol % below 20 µm by laser
  diffraction, and Höganäs max 5 % under size by sieve. ECKART and Gränges bound the fines through a D10 window instead
  (23–30 and 26–32 µm). PR 175 found that commercial AlSi10Mg that prints well has about 10 % of its mass below
  18–27 µm.
- **None says how the fines are removed.** Gränges, AP&C and ECKART name sieving. No sheet mentions air classification.
  The bottom of a gas-atomized lot is set where it is made, by the atomizer's cyclones and classifiers (§5).
- **Flow for aluminum is usually Carney** (Carpenter, Höganäs, ECKART, Equispheres); Hall is used where the powder flows
  through the smaller funnel.
- **Oxygen limits are rare:** Carpenter 0.10 %, Valimet's Scalmalloy < 0.10 %, Renishaw ≤ 0.20 %. No sheet gives a
  moisture limit or a reuse rule.

## 4. Why fines matter for aluminum, and how much

The case for limiting fines in aluminum is mostly about **flow and spreading**, then moisture. Oxygen is only a weak
reason:

- **Cohesion.** The van der Waals pull between two particles grows with their size, but their weight grows with its cube.
  So the granular Bond number goes as 1/(ρd²). Aluminum is a third as dense as steel, so an aluminum fine is about three
  times as cohesive as a steel one of the same size. [`powder-spreading.md`](powder-spreading.md) works this through for
  our blade, with Bond numbers at 20, 36 and 63 µm. Rezaei et al.'s 2026 review of aluminum powders says particles below
  20 µm "are reported to be more cohesive, to pack poorly, and to reduce apparent density". A Hausner ratio above 1.25
  marks a cohesive powder (Edison §1.1). In reuse, AlSi10Mg flowed better after ten cycles as its sub-10 µm particles were
  lost, and AlSi7Mg0.6 improved over about 6–15 cycles (same review).
- **Packing.** A little fine powder can fill the gaps between coarse particles. Past roughly 1.5 % (Talebi 2021, a
  thesis on Ti-6Al-4V), agglomeration wins and packing and flow fall. Solyaev et al. (arXiv 2507.23422) sieved one
  AlSi10Mg into fractions. The finest (d10 17 µm) packed worst in a thin layer (0.380 against 0.432 for the as-received
  powder) but absorbed the laser best (PR 175). Several studies on other alloys printed dense parts from wider or
  bimodal distributions after re-tuning the parameters (Stegman 2023 on alloy 718; Xue 2023 on Ti-6Al-4V). That is the
  point for qualification: **a process tuned on one fines content is not qualified for another.**
- **Moisture and hydrogen.** Hydroxide on the oxide film releases hydrogen in the melt pool. That is the usual cause of the
  round gas pores in aluminum LPBF parts; drying AlSi10Mg at 200 °C reportedly halved part porosity (Cattano 2019, via
  Edison). More surface per gram means more water per gram.
- **Oxygen.** Fresh gas-atomized aluminum carries an oxide film of 2–5 nm, with bulk O ≤ 0.05 wt % (Rezaei 2026). A film
  puts oxygen in proportion to the surface area, so per gram:
  - O = (6 / ρd) × t × ρ_oxide × 48/102, taking ρ = 2.67 g/cm³ for the alloy and 3.05 g/cm³ for the film;
  - a 10 µm sphere then carries about 3.6 times the oxide of a 36 µm one (about 970 against 270 ppm O for a 3 nm film).

  But in the log-normal powder that [`powder-spreading.md`](powder-spreading.md) assumed before the cut was decided (D50
  36 µm, σ_ln 0.36, sieved 15–63 µm), the particles below 20 µm are only 4.7 % of the mass and 8.7 % of the surface.
  Removing them lowers the bulk oxygen by only about 4 % (293 to 281 ppm at a 3 nm film). Oxygen picked up in the
  machine matters more than the fines' own film; that pickup comes from spatter with 50–125 nm oxide scales and from
  condensate.
- **Spatter and entrainment.** Light particles are the first to be lifted by the gas flow and the vapor jet. This widens
  the denuded zone and loads the filter (Dietrich 2016).
- **Reuse makes fines as well as losing them.** Condensate and broken spatter add fine material, and reuse sieving at
  63 µm does not take it out. So a reused lot is checked against the fines limit too (§7).
- **Safety.** Fines are the most ignitable part of the powder (§6).

## 5. How the lower cut is made

**Industrially** the lower cut is made where the powder is made:

- **Cyclones and air classifiers.** The gas atomizer's cyclones take out the finest dust (Edison puts their cut at 10–30 µm,
  not sharp). An air classifier then sets the bottom of the cut by the balance of drag and centrifugal force:
  - Hosokawa Alpine's Turboplex ATP cuts at about 5–120 µm, in argon or nitrogen in closed loop;
  - NETZSCH's lab CFS units cover d97 2.5–100 µm, with a nitrogen version. In NETZSCH's AM note a stainless powder went
    from 5 % below 11 µm to a D5 of 21 µm with 1.3 % loss.
- **Sieving sets the top.** It is done in ultrasonic screeners, some built inert with a glovebox (AZO's UFS 765).

This matches NASA Glenn's slide: fines removal by 635 mesh is "borderline impossible", and air-based separation "can
remove fines more efficiently".

**At our scale**, for 0.1–2 kg runs of which 17–75 % passes 63 µm:

| Way | Cost (list, 2026-12-09) | Fit for our powder | Verdict |
|---|---|---|---|
| **No fines step**: ultrasonic atomization makes few fines; each lot is measured | laser diffraction per lot (§8) | expected < 1 % below 20 µm (§9) | **the default** |
| Woven 20 µm sieve (8 in No. 635 with backing cloth, $545 at Gilson) on a shaker (Retsch AS 200 basic $4,320.60) | about $5,000 with a pan and a 63 µm sieve | blinds. DIN 66165 allows only about 10 g retained per pass on a 25 µm, 200 mm sieve (PR 175). In Solyaev et al. (arXiv 2507.23422) the AlSi10Mg that *passed* a 20 µm sieve still measured d50 25.8 µm by laser diffraction. The cut is neither sharp nor checkable by sieving | no |
| Ultrasonic lab sieve, 200 mm, to 500 mesh (25 µm) (MSE PRO, $8,369.95); or a 20 µm sonic sifter (GilSonic GA-8, about $9,000, PR 175; 10 g at a time below 38 µm), D5's choice | about $8,500–9,000 | less blinding; whether either fits and runs in the glovebox is not checked, and no maker gives a throughput at 20 µm | **the fallback**, if our runs start making fines |
| Air-jet sieve (Alpine e200 LS $12,521–29,899 plus a $2,268 vacuum; Gilson AJ-103B $7,788.80 and a refurbished Retsch AS 200 jet $5,500, both from PR 175) | $6,000–32,000 | analytical, 0.3–100 g a run; it draws room air, not argon, through the powder into a vacuum that must be listed for aluminum dust | no |
| Lab air classifier (NETZSCH CFS 5 HD-S, Alpine 50 ATP, Blue Power AC 1000 G) | no public price; estimate $150,000–400,000 new | inert-gas versions exist. Hold-up makes about 1 kg the practical minimum batch (estimate), and it must be cleaned between alloys | no |
| Toll classification (Elcan, Hosokawa Micron, Custom Processing Services, AVEKA; Valimet lists custom size distributions) | no public prices; estimate $2,000–5,000 a trial, plus dangerous-goods shipping | kilogram lots; Elcan documents screening aluminum AM powder under nitrogen (PR 175) | for an occasional kilogram lot |
| Wet sieving | low | water makes hydrogen and oxidizes aluminum | no |

The ultrasonic-atomization papers mostly cut only the top. Yankin 2025 sieved AlSi12 at 63 µm, and Ge 2025 (a preprint,
per PR 175) printed aluminum from a rePOWDER with no cut at all, to > 99.95 % density.

**How the cut is checked.** Laser diffraction per ASTM B822 or ISO 13320 is the method for the fines. Dynamic image
analysis (ISO 13322-2) and SEM image analysis (ISO 13322-1, what PR 226 did) also see below 45 µm, but a count by image
is weak on the mass in the tails. Sieve analysis checks the 63 µm top. A sieve cut and a laser-diffraction size don't
line up, for three reasons:
- AlSi12 that had passed 63 µm measured D90 66–73 µm (Yankin 2025);
- laser diffraction reports an equivalent sphere;
- agglomerates read as single particles.

So the specification gives each limit with its method, and the instrument, dispersion and optical model are fixed. B822
"cannot guarantee directly comparable results from different types of instruments". The roadmap's gap PM17 is the same
point.

## 6. The fines' dust hazard (NFPA 484, now NFPA 660)

**Where the rules are now.** NFPA 484 (*Combustible Metals*) is now Chapter 22 of NFPA 660 (2025), *Standard for
Combustible Dusts and Particulate Solids*, which took effect on 2024-12-06 and merged NFPA 61, 484, 652, 654, 655 and
664. Aluminum is a "legacy metal" (22.17) and additive manufacturing has its own section (22.15); the dust hazard analysis
is Chapter 7. The published text needs an NFPA account and was not read. What follows comes from:
- the committee's public second-draft report, which carries the requirement text (section numbers mapped from its 12.x to
  the published 22.x by the table of contents);
- the 2019 and 2022 committee documents for NFPA 484;
- OSHA's 2013 interpretation.

What applies to opening, sieving and storing our powder:

- **Size.** Dust is now any particle ≤ 500 µm (No. 35), up from 420 µm (No. 40), unless testing (ASTM E1226/E1515)
  says otherwise. All our powder is dust.
- **Powder made in argon is more reactive.** "Metal powder produced without oxygen is more highly reactive than metal
  powder produced by conventional means" (NFPA 484-2019, A.11.5.2.4). Our atomizer makes it in argon. This is why
  [`modules.md`](modules.md) §3.1 opens the pot only in the glovebox.
- **Sieves.** Sieves and other separators "shall be designed to control fugitive dust emissions" (NFPA 652, carried
  forward).
- **Handling aluminum:**
  - avoid spills and airborne dust;
  - conductive, grounded scoops and spark-resistant tools;
  - conductive, covered containers;
  - bond containers to the machine when filling or emptying it, and to each other (one of them grounded) when pouring;
  - keep water and rust away (spontaneous heating; thermite).
- **Collecting dust.** No dry filter collector for metal dust with KSt above 150 bar·m/s unless a risk assessment the
  authority accepts supports it; cyclones are preferred, ideally with a liquid last stage. The annex: "an eventual
  explosion can be expected where a bag- or media-type collector is used to collect combustible metal fines". Portable
  vacuums must be listed for the metal (UL 4040 wet-type, EN 17348, UL/CSA 60335-2-69).
- **AM (22.15):**
  - the dust hazard analysis documents the maximum powder kept in AM areas;
  - oxygen setpoints for inerted enclosures follow NFPA 69;
  - metal vapor condensate on filters and in containers "shall be passivated using mineral oil or water" unless the
    analysis shows another way works as well.
- **Quantity.** Anyone "storing or processing 5 lb (2.27 kg) or more of powder, dusts, fines" notifies the local emergency
  response agency and keeps a written emergency plan (22.10.1.1). The atomizer's charges, its surplus and oversize jars
  and any bought powder will cross that together. No laboratory exemption was found.

**Explosibility against size** (20 L sphere unless noted; the 20 L sphere understates aluminum, KSt 162 against 328 in
1 m³ in one test, Taveau 2019):

| Powder | Size | MEC (g/m³) | KSt (bar·m/s) | MIE (mJ) | Source |
|---|---|---:|---:|---:|---|
| Aluminum 99.5 % | mean 16 / 33 / 88 µm | 40 / 60 / 125 | 503 / 42 / 26 | – | Han & Han 2014 |
| Aluminum | median 1 / 7 / 15 / 40 µm | 85 / 90 / 90 / 120 | – | – | Cashdollar & Zlochower 2007 |
| Inert-gas-atomized aluminum, 2 % below 10 µm | median 26 µm | 60 (1 m³) | 316 (1 m³) | 30–100 | Stahmer 2019 |
| AlSi1MgMn dust, 13 % below 10 µm | median 29 µm | 30 | 510 | 10–30 | Stahmer 2019 (GESTIS entry) |
| **AlSi10Mg AM powder** | D50 33.4 µm | 75 | 151 (St 1) | 80 | Sun et al. 2023 |
| Aluminum filter dust | D50 about 5 µm | – | 964 | < 3 | Leksin & Hohmann 2025, via Scotton 2026 |

**What removing fines does.** It cuts both sensitivity and severity, and the fine tail matters more than the median:

- Stahmer's two powders have nearly the same median, but the one with 13 % below 10 µm needs a third of the ignition
  energy.
- Cashdollar found that broad distributions are more explosible than narrow ones of the same mean, "probably due to the
  tail of fine particles".
- A 20–63 µm aluminum powder is still explosible (St 1, MEC about 75 g/m³, MIE in the tens of mJ).
- **The fines that are removed are the most dangerous material in the lab.** They sit in a classifier's fines, a sieve's
  pan and a filter cake. Filter dust runs at two to three times the bulk powder's KSt, with MIE below 3 mJ at a D50 near
  5 µm (Scotton 2026). The machine's condensate is finer still.

**For us.** The default (§1) collects no fines jar, which is safer than cutting at 20 µm. The fine material is the
atomizer's filters and the machine's condensate, which NFPA 660 22.15 treats. Even so:
- keep any fines (a sieve pan, a failed lot's fines) under argon in small, labeled, bonded containers;
- passivate them deliberately before they meet air, by a slow controlled bleed or mineral oil, as the dust hazard
  analysis decides;
- clean up with a listed wet vacuum, never a shop vacuum;
- keep a Class D extinguisher or dry sand by the glovebox; no water or CO₂.

[`safety.md`](safety.md) has the machine's side.

## 7. Our specification, row by row

**Two specifications, one per source.** NASA-STD-6030 makes the method of manufacture part of the powder specification
(row b). So powder from our atomizer and bought gas-atomized powder have separate specifications, and parameters developed
on one are not qualified for the other. The America Makes/NIAR guidance gives powder bought to a different specification
a full requalification. Each alloy has its own specification too. Below, "ours" is the atomizer's specification. The
bought-powder one is the supplier's specification plus the same acceptance checks, and it differs only where noted.

**Revision 0, provisional.** The cut and the methods are set. Every number marked (P) holds until three lots of the first
aluminum alloy have been measured. Then they are frozen as revision A (6030 Table 18 asks for 3–5 lots behind design data).

| Row (6030 Table 9) | Requirement | Method and record |
|---|---|---|
| a. Producer's quality system | Ours: the lab's written procedures (this file, [`modules.md`](modules.md) §3.1 and the atomizer's run sheet) stand in for AS9100. A program that buys parts from us would have to accept them, as 6030 allows "an equivalent" its cognizant engineering organization (CEO) approves. Bought: a supplier under AS9100 or ISO 9001, with its certificate | the procedures' revision, on the lot record |
| b. Method of manufacture | Ours: ultrasonic atomization (AMAZEMET rePOWDER) in argon; plate metal and frequency, power, melt route, superheat and charge recorded. Then sieved in the glovebox's argon through No. 60 (250 µm) and No. 230 (63 µm), **with no step for the fines**. Changing any of these (another plate frequency, adding a fines step, another sieve) is a new revision of the specification. Bought: gas atomization and the supplier's classification, as its certificate states | run log; certificate |
| c. Chemistry | The alloy's composition limits: F3318 / AMS7018 for AlSi10Mg; for our own alloys, the target and tolerance set when the alloy is chosen. Pickups such as Fe and the plate's metal reported. **O ≤ 0.10 wt %** in virgin powder (AMS7018 Class A). **H reported for every run**, no limit yet. N for qualification lots | ICP-OES (ASTM E3061 is the aluminum method, as ECSS notes); O, N and H by inert-gas fusion. ASTM E2792 covers H in aluminum alloys, not powders; the roadmap's gap PM14 |
| **d. Size** | **Top: ≤ 5 wt % above 63 µm. Bottom: ≤ 5 vol % below 20 µm.** D10, D50, D90 and the % below 10 µm reported for every run and lot. After three lots, windows for D10, D50 and D90 are set from them and frozen (P). For our powder, **> 2 vol % below 20 µm or > 2 wt % above 63 µm opens an investigation of the run**, even though it still passes. Bought powder: the supplier's limits, which may be looser (Carpenter's 20–63 µm grade allows 10 % each side). For one alloy, volume and mass fractions are equal, so a volume limit meets 6030's "weight percent" | top by sieve analysis, ASTM B214, on a No. 230 sieve. The rest by laser diffraction, ASTM B822 / ISO 13320, dry, with the instrument, dispersion pressure and optical model fixed and recorded. Samples split per ASTM B215 / ISO 3954 |
| e. Morphology | Spherical. Satellites, agglomerates, splats, flakes and hollow particles graded qualitatively against the lab's reference images; a lot graded worse than the references is held. Circularity by image analysis is optional (ECKART specifies ≥ 0.94, ISO 13322-2) | SEM at about 100× and 500×, three fields; ASTM F1877 terms |
| f. Heats and blending | Each atomizer run meets this specification by itself before runs are blended into a lot. Blending is in argon, with its proportions recorded (NASA-STD-6033 [EFCR-9]) | lot record |
| g. No additions | Nothing is added to a lot to adjust its size or chemistry. No fines or coarse powder go back in, and no virgin powder goes into a reused lot to bring it back into specification | lot record |
| h. Cleanliness and moisture | Ours: the pot is opened only in the glovebox and the powder sees only argon. Any air exposure is logged, and that powder is dried before use (modules.md §3.1). No foreign particles in the SEM fields. A carry-over check after each change of alloy (NASA-STD-6033 [EFCR-8]; [`powder-recovery.md`](powder-recovery.md)). No supplier publishes a moisture limit, so H stands in for one. A lot that has seen air can also be measured by Karl Fischer titration or thermogravimetry (ECSS-Q-ST-70-80C's note) | exposure log; SEM; H |
| i. Packaging and storage | Sealed, conductive containers under argon, labeled with lot id, alloy, date and reuse count; the reservoir's NFC tag carries the lot id. Storage and handling per §6 and NASA-STD-6033 [EFCR-4] | labels; storage log |
| j. Flow and spreading | **Carney ≤ 25 s/50 g** (P); Hall recorded if the powder flows through it. **Apparent density ≥ 1.30 g/cm³** (P). Tap density and Hausner ratio reported; above 1.25 flags a cohesive lot. **Spreading:** one full layer at the qualified thickness on the machine, with no streaks or bare patches (P) | ASTM B964, B213; B212 or B417; B527; the spreading check of [`powder-spreading.md`](powder-spreading.md) |
| k. Certificate | The signed lot record (§8), answering every row, kept for the life of any part made from the lot (NASA-STD-6033 [EFCR-3]) | lot record |

**Where the numbers come from:**

- **5 % on each side** is Höganäs's published limit for its 20–63 µm grade, and what both passes chose.
  - Carpenter allows 10 % on each side. It checks the fines by laser diffraction, the only published fines limit found
    whose method can see them.
  - Our powder is expected near 0.05 % below 20 µm, so either cap passes it, and the tighter one says more about the
    powder the process was qualified on.
  - Höganäs checks its fines by sieve, which cannot see below 45 µm reliably. So ours takes Höganäs's number and
    Carpenter's method.
  - If AMS7018 or AMS7025 gives a class tolerance once read, the caps follow it.
- **The frozen D10/D50/D90 windows are what keep a qualified process inside what it was tested on.** Our powder is
  expected near 0.05 % below 20 µm, so even a 5 % cap will never be tested. NASA-STD-6030 qualifies a process on the lots
  it actually ran. ECKART's and Gränges' D10 windows (23–30 and 26–32 µm) are the published form of the same idea.
- **The 2 % alert** puts a number on PR 175's trigger, which was to revisit the cut if more than a few percent by volume
  is below 20 µm. Past it, the plate, the frequency or the melt delivery has changed, so the run is examined before more
  like it are made.
- **0.10 % O** is AMS7018 Class A's limit, and Carpenter's, and Valimet's for Scalmalloy; Renishaw's 0.20 % is the
  loosest found. AMS7018 allows 0.15 % only in its finer Classes B and C, which fits fines carrying more oxide per gram.
  Powder that sees only argon should be well below it, so the limit catches air exposure.
- **Carney ≤ 25 s/50 g and AD ≥ 1.30 g/cm³** are ECKART's limits; Höganäs's typical values are 19 s and 1.35 g/cm³.
  Ultrasonically atomized powder is rounder and coarser, so it should flow through the Hall funnel as well.

**Reuse** (6030 [AMR-39]; MSFC-SPEC-3717 [PCQR-3]):

- **Starting limits:** 10 builds, 30 days from first filling, or 500 h of machine operation, whichever comes first (3717's
  suggestion for aluminum).
- **After every build:** sieve at 63 µm (a top cut only). Reused powder keeps its lot id with a suffix (`-R1`, `-R2`).
- **No virgin top-up** to bring a lot back (row g). Blending used powder of one alloy makes a new lot, recorded as such.
- **Before qualification:** one reuse study per alloy and process. Powder at the reuse limit must still meet this whole
  specification, including the fines limit, O, H and flow. NCAMP-DRAM runs the operational qualification at the maximum
  reuse.
- **The reuse count** records builds, days, hours and blends, after ARP7044's idea of a used-powder history label.

**The machine** (NASA-STD-6033):

- **One lot in the machine at a time.** [EFCR-6] applies to machines of 0.05 m³ build volume or less, and ours is far
  smaller. The dock reads the reservoir's NFC tag, so it can refuse a second lot.
- **Alloy changes.** The machine is built to change alloys, so the facility plan has to say so, which tailors [EFCR-5].
  Each change gets a documented cleanout and a carry-over check before any build that counts ([EFCR-8];
  [`powder-recovery.md`](powder-recovery.md) has the cleaning numbers).

## 8. The lot record, the checks on each lot, and the cost

**A lot** has three possible sources:
- one atomizer run;
- several runs of one alloy blended at the same time, after each has met the specification on its own (NASA-STD-6030's
  definition and Table 9 row f);
- one supplier lot.

A reused lot keeps its id with a suffix (`<run id>-R1`, `-R2`), as [`modules.md`](modules.md) §3.1 step 15 does. One
record per lot, kept with the powder log of modules.md §3.1; the reservoir's NFC tag carries the lot id. Whoever logs the
transfer step, a person or the robot of item 17, writes these fields.

| Group | Field | How | Where |
|---|---|---|---|
| Identity | lot id; alloy and nominal composition; source: our run ids and dates, or the supplier's product, heat and lot numbers | run log; certificate | lab |
| Method | ours: melt route, plate frequency and power, gas, superheat, sieves used; bought: atomizing gas and how it was classified | run log; certificate | lab |
| Cut | the mass of every fraction: above 250 µm, 63–250 µm (back to the charge), 20–63 µm, and below 20 µm if anything is cut there; yield = 20–63 µm / pot net | glovebox balance (0.01 g, line P2) | lab |
| Size | D10, D50, D90 by volume; % below 10 µm and below 20 µm; % above 63 µm; instrument, dry dispersion pressure, optical model; sample split by riffle (ASTM B215, ISO 3954) | laser diffraction, ASTM B822 / ISO 13320 | outside lab |
| Oversize | % retained on 63 µm | sieve, ASTM B214 (No. 230) | lab |
| Shape | SEM at about 100× and 500×, three fields; satellites and agglomerates graded against the lab's reference images; any splats, flakes or hollow particles | SEM; terms from ASTM F1877 | BYU microscopy |
| Chemistry | major and minor elements, and pickups such as Fe and the atomizer's plate metal; O and H for every run; N for qualification lots | ICP-OES; inert-gas fusion | outside lab |
| Flow and density | Hall flow (ASTM B213), or Carney (B964) if it won't flow, with "no flow" recorded as a result; apparent density (B212 or B417); tap density (B527); Hausner ratio | funnels, cup, cylinder | lab |
| Moisture | exposure history (argon only, or air and for how long); drying if any (temperature, time, gas); storage humidity | log | lab |
| Use | reuse count; builds, days since first filled, machine hours; sieved at 63 µm after each build; what it was blended with | machine and powder log | lab, robot |
| Storage | container, gas, place, opened or sealed, dates | log | lab |
| Decision | accepted for development builds, accepted for qualification builds, or rejected; by whom; date | – | lab |

**Two levels of checking:**

- **Every run and every lot**, including development lots for single tracks, cubes and test bars:
  - **each run, before it is blended:** fraction masses, plus laser-diffraction size and O and H, sent out.
    NASA-STD-6030 lets a lot hold several heats only when each one meets the specification on its own;
  - **each lot:** in the lab, Hall or Carney flow, apparent and tap density, and the exposure log; at BYU, SEM.

  This is PR 175's minimum ("the PSD by laser diffraction or calibrated image analysis; one flow measurement; apparent
  and tap density; oxygen"), plus H, which matters for aluminum (the roadmap's gap PM14).
- **Sample mass** (estimate):
  - the destructive checks take about 5 g a run: laser diffraction 2–3 g, inert-gas fusion 1–2 g, ICP-OES under 1 g;
  - flow and density take about 50 g each but use nothing up. Done in the glovebox, that powder goes back to the lot.

  A 100 g charge at 17 % gives only 17 g in the cut (a 172 g charge, about 29 g: modules.md §3.1, check 4). So small runs
  are better blended into lots of several runs, each run checked for size, O and H, than tested whole. D5's first pass
  tested flow, density and SEM only on the first lot of each alloy, to save powder; done in the glovebox, flow and density
  use nothing up, so here they are checked on every lot.
- **Qualification lots** add three things: full chemistry by ICP-OES with N; a retained sample; and a signed lot record
  that answers every row of §7. The reuse protocol also asks for one study per alloy and process: size, O, H and flow on
  powder at the reuse limit.

**Cost.** Public prices read on 2026-12-09; estimates marked; totals to the nearest $500.

| Item | Price | Source |
|---|---|---|
| Laser diffraction, one dry sample | $100.95 with a $250 order minimum (MSE Supplies); $385 (Micromeritics); University of Utah's lab $9.10 a sample plus $64.40 a job, if it takes aluminum powder (PR 175) | price pages |
| O and H (and N) by inert-gas fusion | estimate $150–300 a sample | no public price found |
| ICP-OES chemistry | $50 academic or $100 corporate a sample plus $28.75–50 digestion, $300 minimum (University of South Florida) | price page |
| SEM | $30/h for BYU Engineering users (PR 175) | BYU microscopy |
| Hall flowmeter with apparent-density cup | €1,980 (about $2,300) | Luminix |
| Carney funnel and Scott volumeter | estimate $1,500 | – |
| Tap density tester | $400–2,000 basic | search snippets |
| Used laser diffraction analyzer | one 2019 Mastersizer 3000 listed at €10,127; estimate $15,000 with a dry unit | snippet |

- **Per lot of one run: about $500** when several lots go out together: laser diffraction about $100, O and H $150–300,
  ICP-OES about $100–150, SEM about $30–60. **About $1,000** for a lot sent on its own, because of order minimums. Each
  further run blended into a lot adds its own size, O and H checks, $250–400. Shipping aluminum powder (a dangerous
  good) is extra.
- **Once:** the flow and density kit, about **$5,000** (range $4,000–6,000).
- **Laser diffraction in-house** (about $15,000 used) pays for itself only after roughly 40–150 measurements at
  $100–385 each, so outsource it until runs are routine.
- **A qualification set** (three to five lots, Table 18) costs about $1,500–2,500 in powder testing. That is before any
  build or specimen testing.

## 9. Yield

**Our atomizer.** Its only quantitative size distribution is still the NAB lot `k7m2q9` (PR 226: 5,937 particles, SEM,
edge-corrected). PR 175 rescaled it for aluminum by Lang's law, which puts Al-12Si droplets at about 1.26 times the NAB
size at the same frequency. Recomputed here from PR 175's committed `empirical_distributions.csv` (by volume, which is by
mass for one alloy):

| Window | NAB, measured (% of run mass) | Aluminum, rescaled estimate (% of run mass) |
|---|---:|---:|
| below 20 µm | 0.02 | 0.01 |
| **20–63 µm (the cut)** | **30.5** | **16.8** |
| 20–75 µm | 38.0 | 27.9 |
| 20–90 µm | 44.8 | 36.4 |
| 63–250 µm (back to the charge) | 60.7 | 68.5 |
| above 250 µm (scalped) | 8.8 | 14.7 |
| below 20 µm, as a share of what passes 63 µm | 0.054 | 0.044 |

PR 175's field-bootstrap interval on the aluminum estimate's −63 µm fraction is 8–30 %. This is one stub of another
alloy moved by a scaling law, and the NAB lot had a coarse tail (13.5 % of its volume above 200 µm) that may come from
our melt delivery. Other numbers:

- **Ultrasonic atomization in the literature:**
  - Yankin et al. 2025 (*Sci. Rep.* 15:20524): AlSi12 at 35 kHz, about 75 % through 63 µm, with D10 38.7–44.7, D50
    52.3–54.7 and D90 66.4–72.7 µm.
  - Bałasz et al. 2023: Ti-6Al-4V at 35 kHz, 70.3 % in 20–63 µm.
  - Dodge et al. 2026 (via Edison): a refractory high-entropy alloy at 40 kHz, about 20 % in 15–63 µm, with 62 % in
    63–125 µm.
- **AMAZEMET's public figures** for d50: 80–100 µm at 20 kHz, 45–60 µm at 40 kHz, 35–45 µm at 60 kHz, and "up to 80 %"
  usable.
- **Lang's equation** for an Al-Si melt gives about 60 µm at 40 kHz and 46 µm at 60 kHz.
- **A log-normal model** of 35–40 kHz powder (d50 55 µm, geometric SD 1.4) puts 0.1 % below 20 µm, 66 % in 20–63 µm and
  34 % above. At d50 40 µm and SD 1.5 (roughly a 60 kHz plate) it puts 4.4 % below 20 µm, which is where a lower-cut
  step would start to matter.
- **Gas atomization** (for bought powder) yields about 30 % in 20–50 µm on a lab atomizer (Politecnico di Torino,
  *Materials* 15:7565) and 48–56 % in 25–63 µm for AlSi10Mg and AlSi9Cu3 (Stella 2026, via Edison). NASA Glenn says
  "often <50%" for the LPBF range.

**So:** the 20 µm cut costs 0.01–1 % of a run at 35–40 kHz. The 63 µm cut leaves 17–75 % of it, and the oversize
returns to the next charge, so it is metal recycled, not lost. Weigh every fraction of the first aluminum run (modules.md
§3.1, check 4); that one number replaces this table. **The evidence does not argue for moving the top cut.** A 20–75 µm
cut would hold about 28 % on the NAB-based estimate. But it would make our powder unlike every commercial aluminum lot it
is compared with. It would also need the spreading numbers re-run for coarser powder, and the oversize isn't lost anyway.

## 10. The spreading numbers on 20–63 µm

D5's re-run. `analysis/powder/powder_theory.py` reads the cut from `POWDER_CUT` (default `20,63` since 2026-12-09). The
20–63 µm results are in [`theory.md`](analysis/out/powder/theory.md), and the old 15–63 µm ones are kept as
[`theory-15-63.md`](analysis/out/powder/theory-15-63.md). The PSD is still the assumed log-normal (D50 36 µm, σ_ln 0.36),
only cut differently.

| | 15–63 µm | 20–63 µm |
|---|---|---|
| D10 / D50 / D90 (µm) | 22.7 / 35.2 / 52.0 | 24.4 / 35.9 / 52.4 |
| Under 20 µm: mass, particles | 4.7 %, 22 % | 0, 0 |
| Mass with Bo > 100 at rms 3 nm | 0.35 | 0.32 |
| Too coarse to pass a 60 µm gap over a part (Rz 10 µm) | 12.9 % | 13.6 % |
| Same, 50 µm gap | 34.8 % | 36.6 % |
| Too coarse at 75 µm and more | 0 | 0 |
| A full water meniscus between two D50 spheres | 4.0 µN | 4.1 µN |

**The DEM stands as it is.** `dem_spread.py` already dropped everything under 20 µm ("The DEM keeps 20-63 um"), so its
eleven cases were 20–63 µm runs. Its tables quote gap/D90 against 57 µm; against the cut's 52.4 µm the ratios are 9 %
higher. The settings in [`powder-spreading.md`](powder-spreading.md) do not change. What the cut changes is the number of
particles under 20 µm, which the bulk numbers above hide: one particle in five of the 15–63 µm powder was under 20 µm,
and those carry the largest Bond numbers (Bo 345 at 20 µm against 65 at D50, rms 3 nm).

**Our powder will likely be coarser than this assumed one.** Ultrasonically atomized aluminum has D10 of 36–45 µm in the
literature (§9), against 24.4 µm above, and almost no mass below 20 µm. That lowers its Bond numbers further, so it should
flow more easily than these numbers say, but more of it is too coarse for a thin gap over a part: the thinnest layer it
spreads cleanly goes up, and the gap-to-D90 ratios go down. Re-run `powder_theory.py` and the DEM with the first lot's measured size distribution before the layer step
and the blade gap are fixed ([`powder-spreading.md`](powder-spreading.md)).

## 11. What changed elsewhere, and what is not done

**Applied on 2026-12-09** (PR 340's list of what the specification changes in other files, which it left for this pass):

- **[`modules.md`](modules.md) §3.1:** the size, O and H check on each run before runs are blended (steps 9 and 10,
  reordered); flow and apparent and tap density on every lot, in the glovebox, so the powder goes back (fixture F11); and
  §5's route for a lot that fails (F10 is now the ultrasonic sieve, bought only if failures become routine).
- **[`decisions.md`](decisions.md) item 18** links this file. Its decision (20–63 µm) stands.
- **[`powder-spreading.md`](powder-spreading.md)** says our powder is expected to be coarser, with almost no fines, and that
  its numbers are re-run on the first lot's measured distribution (§10).
- **[`bom.csv`](bom.csv):** line P4, the lot checks of §8, at qty 0 and outside the printer's total, since they are the
  lab's costs: the flow and density kit ($4,000–6,000 once) and outside testing (about $500 a lot). Line P3's note follows
  §5's route for a failing lot.
- **[`safety.md`](safety.md) §7.4:** the dust hazard analysis (NFPA 660 Chapter 7) and the 5 lb notification; a vacuum
  listed for aluminum, a Class D extinguisher, and conductive, bonded containers; and what happens to fines that are
  collected (a sieve pan, the atomizer's filters, the machine's condensate). EHS has approved the lab's aluminum work;
  whether that approval covers these steps is EHS's to say.

**Not done:**

- **Not read**, because they are paywalled or were not found:
  - the bodies of SAE AMS7025 and AMS7018 (a class's tolerance and method), and the size clauses of AMS7033, AMS7020 and
    AMS7074;
  - the feedstock clauses of ASTM F3318, F3001 and F3055, and ISO/ASTM 52907 §4.4; the bodies of ASTM F3049, B214 and
    B822;
  - AWS D20.1, and NAVSEA's S9074-A2-GIB-010/AM-PBF;
  - the published text of NFPA 660;
  - Airbus's and Boeing's specifications.

  Any of them could hold a number. Buying AMS7018 and AMS7025 (under $500) would settle how a class is toleranced and
  measured, and the 5 % caps would then follow AMS7018. If a sponsor names SAE, those two are the ones to buy or borrow
  from a library first.
- **Some leads were not followed.** PR 340's web-search allowance ran out partway through, so leads such as AMS7025's
  table and NAVSEA's powder bed fusion document were not chased further.
- **Some prices are estimates.** No public price was found for O, N and H by inert-gas fusion, so those are estimates,
  and nothing was quoted.
- **Nothing was measured.** Every number about our powder comes from the NAB lot rescaled for aluminum, or from the
  literature. No aluminum lot has been measured.
- **Not checked:** whether an ultrasonic sieve or a sonic sifter fits and runs inside the glovebox, and whether it keeps
  up with a whole lot at 20–25 µm (no maker's throughput was found); that is a check on the first lot that fails.
- **Not reviewed by BYU EHS** for this specification.

## Sources

Read status: **full** means the relevant text was read in full (for long standards, every powder clause); **partial** means
part of the text; **scope** means only the publisher's scope or abstract page; **via Edison** or **secondary** means the
claim was taken from Edison's answer or from another document that quotes it, and the source itself was not opened.

**NASA**
- NASA-STD-6030, *Additive Manufacturing Requirements for Spaceflight Systems* (2021): full (§4–5 powder and QMP clauses,
  Tables 9 and 18). https://standards.nasa.gov/sites/default/files/standards/NASA/Baseline/0/2021-04-21_nasa-std-6030-approveddocx.pdf
- NASA-STD-6033, *Additive Manufacturing Requirements for Equipment and Facility Control* (2021, revalidated 2026-01-07):
  full (§4.3). https://standards.nasa.gov/system/files/tmp/2026-01-071%20NASA-STD-6033%20-%20Final%20revalidated.pdf
- MSFC-SPEC-3717, *Specification for Control and Qualification of Laser Powder Bed Fusion Metallurgical Processes* (2017):
  full (powder clauses and appendices). https://standards.nasa.gov/sites/default/files/standards/MSFC/Baseline/0/msfc-spec-3717.pdf
- NASA Glenn, AIAA short course on AM feedstock (October 2023), NTRS 20230014532: full.
  https://ntrs.nasa.gov/api/citations/20230014532/downloads/20230014532%20Doc.pdf

**SAE, ASTM, ISO/ASTM, AWS**
- SAE AMS7002A: scope. https://saemobilus.sae.org/standards/ams7002a-process-requirements-production-metal-powder-feedstock-use-additive-manufacturing-aerospace-parts
- SAE AMS7025: scope. https://saemobilus.sae.org/content/AMS7025
- SAE AMS7003A: scope. https://saemobilus.sae.org/standards/ams7003a-laser-powder-bed-fusion-process
- SAE AMS7031: scope. https://saemobilus.sae.org/content/AMS7031 ; ARP7044: scope. https://saemobilus.sae.org/content/arp7044 ;
  AMS7032: scope. https://saemobilus.sae.org/content/AMS7032
- SAE AMS7018: scope, with its classes (Standard Norge's catalog). https://online.standard.no/nb/sae-ams7018-2 ;
  https://saemobilus.sae.org/content/ams7018/ ; AMS7033: scope. https://saemobilus.sae.org/content/AMS7033 ;
  AMS7020: scope. https://saemobilus.sae.org/content/AMS7020 ; AMS7074: scope. https://saemobilus.sae.org/content/AMS7074 ;
  AMS7030: title and date only.
- ASTM F3049: scope. https://store.astm.org/f3049-14r21.html
- ASTM B822: scope and significance. https://store.astm.org/b0822-25.html
- ASTM B214: scope. https://store.astm.org/b0214-22.html ; ISO 4497: scope. https://committee.iso.org/standard/77183.html
- ASTM F3318, F3001, F3055: abstracts. https://store.astm.org/f3318-18.html , https://store.astm.org/f3001-14r21.html ,
  https://store.astm.org/f3055-14ar21.html
- ASTM E2792 (H in aluminum alloys by inert-gas fusion): scope. https://store.astm.org/e2792-21.html ; ASTM E3061
  (aluminum by ICP atomic emission): named in ECSS-Q-ST-70-80C, not opened.
- ISO/ASTM 52907:2019 (ASTM F3382): partial (official preview: foreword, introduction, clauses 1–2, contents).
  https://normy.normoff.gov.sk/norma/130840/nahlad ; https://committee.iso.org/standard/73565.html
- ISO/ASTM 52928:2024: abstract. https://committee.iso.org/standard/78527.html
- AWS D20.1: not read; secondary (AWS *Welding Digest*, 2026). https://www.aws.org/magazines-and-media/welding-digest/understanding-whats-new-in-aws-d20/

**Defense and aerospace programs**
- America Makes / NIAR, *Operational Qualification Guidance Document* (AFRL-2025-1254, Distribution A): full.
  https://www.wichita.edu/industry_and_defense/NIAR/Documents/Operational_Qualification_Guidance_Document_AFRL-2025-1254.pdf
- NCAMP-DRAM ND-ME 001 (LPBF OQ): full. https://www.wichita.edu/industry_and_defense/NIAR/Documents/ND-ME-001-OQ-Spec_Issued.pdf ;
  ND-ME 004 (Ti-6Al-4V): full. https://www.wichita.edu/industry_and_defense/NIAR/Documents/ND-ME-004_Ti64_spec_Issued.pdf ;
  metals appendix: full. https://www.wichita.edu/industry_and_defense/NIAR/Documents/NCAMP-DRAM-Appendix-Metals-202505.pdf
- NAVSEA letter 4870 Ser 05T/2018-024 (2018-08-17): full. https://ammo.ncms.org/wp-content/uploads/024-4870-Ser-05T-2018-024-20180817.pdf
- NAVSUP WSS AM source-approval brochure, Rev 1 (April 2025): full.
  https://www.navsup.navy.mil/Portals/65/BUSINESS%20OPPORTUNITIES/Documents/AM%20SAR%20Brochure_APR2025_REV1.pdf
- USAF structures bulletin EZ-SB-19-01: full. https://www.daytonaero.com/_files/ugd/742fa6_f655412ea39b4ab89e7fa86686e6e8f6.pdf
- FAA AC 33.15-3, *Powder Bed Fusion Additive Manufacturing Process for Aircraft Engine Parts* (2023-06-23): full (§8.1).
  https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_33.15-3.pdf
- ESA ECSS-Q-ST-70-80C (2021-07-30): full (clause 13, powders).
  https://ecss.nl/wp-content/uploads/2021/08/ECSS-Q-ST-70-80C(30July2021).pdf
- America Makes and ANSI AMSC roadmap v3 (July 2023): partial (§2.2.1).
  https://share.ansi.org/Shared%20Documents/Standards%20Activities/AMSC/AMSC_Roadmap_July_2023.pdf

**Suppliers and machine makers** (public datasheets and web pages, full, read 2026-12-09)
- Carpenter Additive, PowderRange AlSi10Mg: https://www.carpenteradditive.com/datasheet-powderrange-alsi10mg
- Höganäs, forAM AlSi10Mg 20-63 GA: https://www.hoganas.com/globalassets/downloads/libary/additive-manufacturing_foram-alsi10mg-20-63-ga_3313hog.pdf
- ECKART, AMspheres AlSi10Mg 20-63: https://www.eckart.net/en/download/document/view/id/36097/ ; 20-75:
  https://www.eckart.net/en/download/document/view/id/37990/ ; A20X: https://www.eckart.net/download/document/view/id/216/
- Gränges, AlSi10Mg for AM: https://inte.granges.com/contentassets/4931f1a18787412b848327d26ec5334e/granges_gpm_alsi10mg---am.pdf
- Valimet: https://valimet.com/am-series-data/ ; https://www.valimet.com/quality/
- AP&C (Colibrium Additive): https://www.advancedpowders.com/sites/default/files/2022-06/AP&C_Overview_Bro_A4_EN_8_v3.pdf ;
  aluminum white paper: https://go.additive.ge.com/rs/706-JIU-273/images/AP%26C_Aluminum_White%20paper_v1.pdf
- Equispheres F357: https://equispheres.com/wp-content/uploads/Material-Data-Sheet-Performance-Powder-F357.pdf
- Toyal: https://toyal-europe.com/produit/powdalloy/ ; Kymera: https://kymerainternational.com/solutions/additive-manufacturing/ ;
  Tekna: https://www.tekna.com/powders/aluminum/
- Xact Metal (IMR AlSi10Mg): https://xactmetal.com/wp-content/uploads/2025/03/IMR-AlSiMg10-Technical-Datasheet-250313.pdf
- EOS AlSi10Mg: https://www.eos.info/metal-solutions/metal-materials/data-sheets/mds-eos-aluminium-alsi10mg
- Nikon SLM AlSi10Mg: https://nikon-slm-solutions.com/wp-content/uploads/2026/01/MDS_AlSi10Mg_2026-01.1_EN.pdf
- Renishaw AlSi10Mg-0403: https://www.renishaw.com.cn/media/pdf/en/1117b684ce0a45b99de402efe77df558.pdf
- Colibrium Additive AlSi10Mg parameters: https://colibriumadditive.com/sites/default/files/Xline_AlSi10MG_1kW_CMDS_20241112_RevA.pdf
- AMAZEMET: https://www.amazemet.com/repowder/ ; https://www.amazemet.com/laser-powder-bed-fusion/

**Literature**
- Yankin et al. 2025, *Sci. Rep.* 15:20524 (AlSi12, ultrasonic): full. https://doi.org/10.1038/s41598-025-06086-7
- Bałasz et al. 2023 (Ti-6Al-4V, ultrasonic): full. https://doi.org/10.5604/01.3001.0016.3393
- Dodge et al. 2026 (refractory high-entropy alloy, ultrasonic): via Edison. https://doi.org/10.3390/powders5030025
- Solyaev et al. (AlSi10Mg fractions): full. https://arxiv.org/abs/2507.23422
- Politecnico di Torino lab gas atomizer, *Materials* 15:7565: full. https://iris.polito.it/bitstream/11583/2972737/1/materials-15-07565.pdf
- Rezaei et al. 2026 (review, aluminum powder degradation and recycling): via Edison. https://doi.org/10.3390/app16136822
- Stegman et al. 2023 (alloy 718): via Edison. https://doi.org/10.3390/met13081384
- Xue et al. 2023 (Ti-6Al-4V): via Edison. https://doi.org/10.3390/met13030604
- Dietrich et al. 2016: via Edison. https://doi.org/10.1016/j.promfg.2016.11.012
- Talebi 2021, Cattano 2019 and Stella 2026 (theses): via Edison.

**Dust hazard** (§6)
- NFPA 660 second-draft report, combustible metals committee: full.
  https://docinfofiles.nfpa.org/files/AboutTheCodes/660/660_F2024_CMD_CMM_SD_SRReport.pdf ; fundamentals committee:
  partial. https://docinfofiles.nfpa.org/files/AboutTheCodes/660/660_F2024_CMD_FUN_SD_SRReport.pdf
- NFPA 484 committee documents (2019 and 2022 cycles): partial.
  https://docinfofiles.nfpa.org/files/AboutTheCodes/484/484_A2018_CMD_CMM_SD_SRStatements.pdf ;
  https://docinfofiles.nfpa.org/files/AboutTheCodes/484/484_A2021_CMD_CMM_FD_PIResponses.pdf
- OSHA interpretation, 2013-12-27: full. https://www.osha.gov/laws-regs/standardinterpretations/2013-12-27
- Cashdollar 2000: full. https://stacks.cdc.gov/view/cdc/220401/cdc_220401_DS1.pdf ; Cashdollar & Zlochower 2007: full.
  https://stacks.cdc.gov/view/cdc/8758/cdc_8758_DS1.pdf
- Han & Han 2014: full. https://koreascience.kr/article/JAKO201431057369623.pdf
- Stahmer 2019: full. https://doi.org/10.3303/CET1977113 ; Taveau 2019: full. https://doi.org/10.3303/CET1977002
- Sun et al. 2023, *Processes* 11:2943: full. https://www.mdpi.com/2227-9717/11/10/2943
- Scotton 2026 (conference manuscript, quoting Leksin & Hohmann 2025): full. https://www.aidic.it/cisap12fex26/programma/100Scotton.docx

**Methods and prices** (read 2026-12-09)
- Gilson 8 in No. 635 with backing: https://globalgilson.com/8-sieve-all-stainless-full-height-635-with-back-up-cloth ;
  Retsch AS 200 basic: https://certifiedmtp.com/retsch-as-200-basic-sieve-shaker ; MSE PRO ultrasonic sieve:
  https://msesupplies.com/products/mse-pro-8-diameter-200mm-lab-ultrasonic-vibrating-sieve-with-three-sieves-100-200-325-mesh ;
  Alpine e200 LS: https://blog-oh.haverboecker.com/alpine/alpine-air-jet-sieve-purchase
- NETZSCH lab classifiers: https://grinding.netzsch.com/_Resources/Persistent/b/b/e/b/bbeb101d012cf19e73dbec408074c63d768b1e87/NETZSCH_LaboratoryPlants_en.pdf ;
  NETZSCH AM note: https://grinding.netzsch.com/en/application-literature/dedusting-of-metal-powder-for-additive-manufacturing-3d-printing ;
  Hosokawa Alpine: https://hosokawa-alpine.com/powder-particle-processing/industries/chemicals/additive-manufacturing-metal ;
  Blue Power: https://romanoff.com/products/indutherm-blue-power-air-classifier-ac-1000 ; AZO UFS 765:
  https://www.azo.com/en-de/solutions/azo-ultrasonic-screener-ufs-765
- Elcan: https://elcanindustries.com/toll-processing/how-to-sieve-below-20-microns-without-screen-blinding-without-using-air-classification/ ;
  https://elcanindustries.com/lab-scale-air-classifying-services/
- Testing prices: MSE Supplies laser diffraction https://www.msesupplies.com/products/particle-size-characterization-laser-diffraction-analytical-service ;
  Micromeritics https://micromeritics.com/?p=3571 ; University of South Florida ICP
  https://usf.edu/arts-sciences/departments/geosciences/documents/website/icp-lab-pricing-update-for-2024-2025.pdf ;
  Luminix Hall flowmeter https://www.luminixhealth.com/products/apparatus-for-flow-ratehall-flowmeter-din-en-iso-4490-fill-density-iso-3923

**The lab's own**
- [PR 175](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/175): `docs/sieve-order.md` and
  `outputs/pr-175-lower-cut/` (the lower cut, the NAB rescaling, prices); [PR 226](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/226)
  (the NAB lot's size distribution).
- D5's first pass (`fafdc9d` on PR #266, folded into this file on 2026-12-09), which pointed to AMS7018's classes, the
  FAA's AC and ESA's ECSS standard, and re-ran the spreading numbers on 20–63 µm (§10).
- [`modules.md`](modules.md) §3.1, [`powder-spreading.md`](powder-spreading.md), [`decisions.md`](decisions.md),
  [`powder-recovery.md`](powder-recovery.md), [`safety.md`](safety.md); the spreading results
  [`theory.md`](analysis/out/powder/theory.md) and [`theory-15-63.md`](analysis/out/powder/theory-15-63.md).
- Edison literature task `d94c2e3c` (LITERATURE_HIGH, 2026-12-09): [`edison/powder-spec-psd/`](edison/powder-spec-psd/answer.md),
  with its query, answer, references, artifacts and trajectory. **Corrections to it:**
  - its standards table says MSFC-SPEC-3717 sets no size limits and leaves them to the feedstock specification. That
    is true of the numbers, but it misses that 3717's [PCQR-2] (d), like 6030, requires that specification to carry
    explicit weight-percent limits on fine and coarse particles;
  - its example clause "D10 = 20 ± 5, D50 = 35 ± 5, D90 = 55 ± 5 µm, ≤ 5 % below 15 µm" has no source and is not used;
  - it names ASTM E1409 and E1447 for O, N and H, which are methods for titanium. ASTM E2792 is the method for H in
    aluminum.
