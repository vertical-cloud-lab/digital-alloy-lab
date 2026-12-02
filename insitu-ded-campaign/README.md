# Single-track DED with in-situ synchrotron diffraction: a joint campaign and proposal concept

*Scoping notes for issue #317, 2026-12-02. Nothing here has been booked, proposed, bought or sent,
and nobody was contacted. Partners are referred to by role (CLAUDE.md).*

The issue asks for a campaign that joins:

- single-track blown-powder laser DED with **in-situ X-ray diffraction at a synchrotron**;
- powder from our own **ultrasonic atomizer**;
- prints on the **InssTek MX-Lab** at the University of Utah and on a **FormAlloy**;
- **open-source physics and thermodynamics simulations**, next to the Thermo-Calc AM Module and its
  single-track thread;
- **Vickers hardness, SEM, EDS, EBSD, tensile tests and corrosion** on what comes out.

It also asks for Edison and a manual literature search with the Pi. Contents:

| Section | What it covers |
|---|---|
| [1](#1-the-campaign) | The campaign: stages, what each one measures, what it feeds |
| [2](#2-why-diffraction-on-single-tracks) | Why in-situ diffraction on single tracks, the closest precedent, and the gap for copper |
| [3](#3-the-thermo-calc-am-module-and-single-tracks) | Where the Thermo-Calc AM Module and the single-track discussions fit |
| [4](#4-characterization-plan) | Characterization plan |
| [5](#5-simulation-stack) | Simulation stack: open-source physics and thermodynamics, Thermo-Calc as the comparator |
| [6](#6-who-brings-what) | Who brings what |
| [7](#7-proposal-options) | Proposal and beamtime options, with timing |
| [8](#8-risks-and-open-questions) | Risks and open questions to take to the collaborators |
| [9](#9-next-steps) | Next steps |
| [10](#10-literature) | Literature, with how each item was checked |
| [`edison/`](edison/) | Edison batch 1: questions, runner, task IDs, answers and raw trajectories |

## 1. The campaign

```
composition ──► CALPHAD screen (pycalphad + open TDBs; Thermo-Calc for the shortlist)
   │             equilibrium, Scheil, freezing range, phase sequence
   ▼
powder lot, 0.5–2 kg (BYU ultrasonic atomizer) ──► PSD, flow, apparent density, O
   │
   ├──► A. single tracks on the MX-Lab (Utah): power × speed × feed matrix
   │       cross-sections: width, depth, dilution (EDS), porosity, HV, EBSD
   │       ──► calibrate the heat source of every thermal model (AM Module, Eagar–Tsai, CFD)
   │
   ├──► B. single tracks AT THE BEAMLINE: time-resolved XRD (and imaging)
   │       phase sequence, phase fractions vs time, lattice parameter → T(t), strain
   │       ──► test the Scheil/equilibrium sequence and the predicted thermal history
   ▼
C. thin walls and small blocks (MX-Lab) ──► Vickers, SEM/EDS/EBSD, sub-size tensile, corrosion
   ▼
D. larger deposits (FormAlloy) ──► full-size tensile, immersion corrosion
   ▼
cost-aware Bayesian optimization over the network picks the next composition and parameters
```

**The point of stage B.** Stages A, C and D only show the end state: the phases and grains left at
room temperature. The models predict a path, meaning which solid forms first, how fast the track
cools and what reheating by the next pass does. In-situ diffraction measures that path directly on
a handful of tracks. Once a model reproduces those few in-situ tracks, the cheap ex-situ tracks of
stage A can stand in for the in-situ ones on every later composition. In the function-network
picture (#91, `benchmarks/`), stage B is an expensive, rarely queried node that pins down the
calibration of the cheap nodes, much as 30-day immersion does for short electrochemical tests in
the copper/DED draft.

**Alloy families.** Either family works, and the choice belongs to the first conversation (§8):

- **Copper:** nickel-aluminum bronze and Cu-Ni for seawater service, from the ONR YIP copper/DED
  draft (#218, `near-term-submissions/onr-yip/` on branch `claude/onr-yip-fy27`). DED, corrosion
  and both DED machines are already in that plan. NAB has a contested transformation path: β to
  martensite β′, the κ phases and α, all set by cooling rate and reheating. That is exactly what
  in-situ diffraction resolves.
- **Aluminum:** AlSi10Mg and the critical-mineral-lean Al-Mn-Cr-Zr family from the campaign in
  #277. The in-situ questions there are Zr and Mn supersaturation, and what precipitates on
  reheating.

## 2. Why diffraction on single tracks

**The closest precedent is NIST's AM Bench 2025 challenge AMB2025-08**,
[*Phase transformation sequence within single laser tracks on Fe-Cr-Ni alloys*](https://www.nist.gov/document/am-bench-amb2025-08-measurements-and-challenge-problems).
It is a laser track on a bare plate, without powder. It was read from the challenge PDF:

| Item | AMB2025-08 |
|---|---|
| Beamline | APS 1-ID-E, in a custom AM chamber built at the APS (evacuated, back-filled with argon, Kapton windows) |
| Laser | 520 W ytterbium fiber laser (1070 nm, Gaussian), steered by a galvo scanner on top of the chamber |
| X-rays | 61.332 keV monochromatic, focused by CRLs to 32 × 26 µm FWHM, 50 µm below the top surface |
| Detector | Pilatus3 X 2M CdTe, 250 Hz, 1,000 frames per track |
| Tracks | linear scans at 0.01 and 0.1 m/s on every alloy |
| Samples | arc-melted Fe-Cr-Ni at 70 wt% Fe with Cr/Ni from 1.5 to 1.8, homogenized, rolled and recrystallized; 40 × 5 × 0.3 mm sheets polished to a near-mirror finish |
| Challenge | predict the phase sequence from liquid to room temperature (CHAL-AMB2025-08-PTS) and the phase fractions over time (CHAL-AMB2025-08-PTK) |

The format suits our questions. A few compositions sit around a switch in the primary phase, there
are two speeds, and the task is to predict the sequence. A copper version would put NAB and Cu-Ni
compositions on either side of the β/α and κ boundaries, measured the same way.

**Powder-fed DED rigs built for beamlines exist** (details from abstracts, OpenAlex metadata, and
open-access full text where noted):

- CHESS (Cornell): a custom laser powder-fed DED system integrated at the beamline for operando
  diffraction of non-equilibrium solidification and intrinsic heat treatment
  ([doi:10.1063/5.0081186](https://doi.org/10.1063/5.0081186), *Rev. Sci. Instrum.* 2022).
- Diamond I12 with UCL's blown-powder replicator: correlative imaging and diffraction of DED
  ([doi:10.1016/j.actamat.2021.116777](https://doi.org/10.1016/j.actamat.2021.116777), *Acta Mater.* 2021).
- An H13 tool-steel thin wall built by L-DED under high-energy XRD, showing five types of phase
  transformation cycle along the wall
  ([doi:10.1016/j.addma.2023.103408](https://doi.org/10.1016/j.addma.2023.103408), *Addit. Manuf.* 2023).
- Wire-laser DED of 316L on IN625 under operando XRD at PSI: BCC and FCC formation, and temperature
  profiles from the patterns
  ([doi:10.1016/j.jmrt.2025.04.278](https://doi.org/10.1016/j.jmrt.2025.04.278), *J. Mater. Res. Technol.* 2025).
- Laser melting of Ti-6Al-4V with high-speed micro-XRD at the SLS microXAS beamline: 17.3 keV, an
  EIGER 1M at 1 kHz, two 150 W 980 nm diode lasers (open-access full text read)
  ([doi:10.1038/s41598-017-16760-0](https://doi.org/10.1038/s41598-017-16760-0), *Sci. Rep.* 2017).
- A review of in-situ synchrotron imaging, diffraction and SAXS for PBF and DED, with its gaps
  ([doi:10.1016/j.matdes.2022.110790](https://doi.org/10.1016/j.matdes.2022.110790), *Mater. Des.* 2022).

Edison's long answer on this question is
[`edison/batch1/b1-01-insitu-xrd-ded.md`](edison/batch1/), and the facility scan is in §7.

**Copper is the gap.** OpenAlex and web searches turned up no in-situ synchrotron diffraction of a
copper alloy (NAB, aluminum bronze or Cu-Ni) during laser deposition or laser melting, nor of NAB's
κ and martensite transformations under any rapid heating. Edison `b1-04` and the PRECEDENT check
`b1-06` test that claim (§10). If it holds, a copper AM Bench-style dataset is new.

**Sample thickness is not a barrier for copper.** NIST mass attenuation coefficients at 60 keV
([Cu](https://physics.nist.gov/PhysRefData/XrayMassCoef/ElemTab/z29.html),
[Fe](https://physics.nist.gov/PhysRefData/XrayMassCoef/ElemTab/z26.html),
[Al](https://physics.nist.gov/PhysRefData/XrayMassCoef/ElemTab/z13.html)) give these attenuation
lengths (1/µ). The NAB row is my mass-weighted estimate for C95800.

| Material | µ/ρ at 60 keV (cm²/g) | Density (g/cm³) | 1/µ | Transmission through 0.3 mm |
|---|---|---|---|---|
| Fe (AMB2025-08 analogue) | 1.205 | 7.87 | 1.05 mm | 75% |
| Cu | 1.593 | 8.96 | 0.70 mm | 65% |
| NAB (estimate) | ≈1.44 | ≈7.6 | ≈0.9 mm | ≈72% |
| Al | 0.278 | 2.70 | 13 mm | 98% |

The 0.3 mm sheet format therefore carries over to copper alloys at about 60 keV. Aluminum allows
plates several millimetres thick, or a thin DED wall itself.

## 3. The Thermo-Calc AM Module and single tracks

What the repo already holds:

- **The April 2026 call** ([`high-throughput-calphad.md`](../high-throughput-calphad.md),
  Thermo-Calc AM Module section). The AM Module takes absorptivity from the liquid's electrical
  resistivity. That works for steels and nickel alloys, but aluminum needs a pre-factor calibrated
  against the width and depth of measured single tracks. The plan written then: 5–10 AlSi10Mg single
  tracks, sectioned and compared with the module, as a month 1–2 deliverable, "concrete early result
  that also generates data valuable to Thermo-Calc". Al-Zr would need its own calibration.
- **The module's outputs** ([`edison-trajectories/thermocalc_am_module.md`](../edison-trajectories/thermocalc_am_module.md)):
  steady-state and transient melt pools, printability maps, G and R with a CET overlay, thermal
  history, and evaporation. It is built for powder bed fusion. Whether it covers blown-powder DED is
  checked in §5.
- **What we could measure, and SOPs:** PR #263 (`thermo-calc-measurements/` on branch
  `claude/issue-262-20261114-0207`). It has a single-track SOP (`sops/02-single-track-melt-pool.md`)
  and `analysis/melt_pool_calibration.py`, an Eagar–Tsai fit that agrees with ArroyaveLab's
  `eagar-tsai` to within 1.6 µm and runs about 80× faster. That is fast enough to fit absorptivity to
  dozens of tracks.
- **Open CALPHAD for copper:** pycalphad and `scheil` with the MatCalc open `mc_ni` database
  (ODbL), which covers Cu-Ni-Al-Fe-Mn (`near-term-submissions/onr-yip/pycalphad-cu/` on
  `claude/onr-yip-fy27`).
- **Copper on an infrared 500 W machine**
  (`edison-trajectories/cu-ded-2026-10/README.md` §6.1, same branch):
  - Cu-Ni and NAB conduct about a tenth as well as pure copper.
  - A rough estimate gave the minimum absorbed fraction for any melting under a 0.4 mm, 500 W spot:
    4.5% for 70-30 Cu-Ni, 4.7% for NAB and 6.4% for 90-10, against 52% for pure Cu.
  - Power, not wavelength, is the limit. Thick cast substrates are the hard case.

**What the beamline adds.** A single track gives three checks, at rising cost:

1. **The shape of the cross-section** (width, depth) calibrates absorptivity. This works ex situ.
2. **The thermal history** comes from the lattice parameter against time, through thermal expansion,
   with the 1-ID-E optics probing 50 µm below the surface. That tests the modelled cooling rate
   directly, instead of through dendrite arm spacing.
3. **The phase sequence** tests Scheil and equilibrium predictions. So the AM Module and the open
   models are checked on the quantity that matters for alloy design, not only on melt-pool size.

A laser track on a bare plate, as in AMB2025-08, is the cleanest match to the AM Module's
steady-state model. A powder-fed track adds powder catchment and dilution, which the module may not
model. A practical split: run bare-plate tracks for the calibration and the phase sequence, then
powder-fed tracks on the MX-Lab for the process window.

## 4. Characterization plan

| Measurement | Samples | What it gives | What it checks | Where |
|---|---|---|---|---|
| Single-track cross-sections (optical, SEM) | every track of the A matrix | width, depth, height, dilution, porosity, cracks | heat source and absorptivity of every thermal model | BYU (polish, SEM) |
| Vickers (HV0.5–HV1 rows and maps) | track cross-sections, walls, blocks | hardness against depth and reheating | strengthening models, Thermo-Calc yield strength, aging response | in-house or Utah MCL (#262 ranked it #2) |
| EDS | the same sections | dilution from the substrate, segregation, κ and second-phase chemistry | Scheil microsegregation; mixing with the substrate | BYU EMF |
| EBSD | tracks and walls | grain size and shape, texture, phase maps (α, β′, κ in NAB) | the CET overlay on G and R; the phases predicted | BYU EMF |
| Lab XRD | walls and blocks | phases, lattice parameters | equilibrium and Scheil phase lists | BYU Chemistry |
| In-situ synchrotron XRD | 2–4 compositions × 2–3 speeds | phase sequence and fractions vs time, T(t), strain | Scheil vs equilibrium path; the thermal model's cooling rate | beamline (§7) |
| Sub-size tensile | specimens cut from MX-Lab walls | yield, UTS, elongation | property nodes; anisotropy | Utah MCL or BYU |
| Full-size tensile | FormAlloy blocks | the same, at standard size | that sub-size results transfer | Mines or Utah |
| Corrosion, fast | track and wall sections, masked or by scanning droplet cell | open-circuit potential, polarization, EIS | as-deposited corrosion vs microstructure; ranks candidates cheaply | BYU (potentiostat, #221; #256 lists the Ag/AgCl reference electrodes still needed) |
| Corrosion, slow | FormAlloy coupons | immersion in substitute seawater (ASTM D1141) or NaCl | that the fast tests are calibrated | BYU |

The rows follow the issue's list. PR #263 ranks the same measurements for #277. The corrosion rows
follow the copper/DED draft's split between short electrochemical tests and long immersion. For
track-sized areas, scanning-droplet-cell methods
([doi:10.1149/1945-7111/aceeb8](https://doi.org/10.1149/1945-7111/aceeb8), *J. Electrochem. Soc.*
2023; [doi:10.1007/s11837-022-05367-0](https://doi.org/10.1007/s11837-022-05367-0), *JOM* 2022) test
millimetre spots, so one sectioned wall gives several measurements.

## 5. Simulation stack

<!-- filled from the tools scan; see the end of this file for status -->

| Layer | Open-source tool(s) | Role in the campaign | Commercial comparator |
|---|---|---|---|
| Thermodynamics | pycalphad, `scheil`, ESPEI; MatCalc open `mc_ni` (Cu), COST 507-type Al databases | phase lists, freezing range, Scheil path, driving forces | Thermo-Calc (TCCU, TCAL) |
| Kinetics | kawin (precipitation) | κ and Al3Zr precipitation during reheating and aging | TC-PRISMA |
| Analytical thermal | Rosenthal, Eagar–Tsai (ArroyaveLab `eagar-tsai`; PR #263's fast fit) | melt-pool size, G, R and T(t) per track, in milliseconds | AM Module (steady state) |
| Melt-pool CFD and thermal | see the tools scan below | the few tracks the analytical models get wrong, DED catchment | AM Module (transient), FLOW-3D |
| Microstructure | see the tools scan below | grain structure from thermal fields | — |

## 6. Who brings what

| Party | Brings | Gets |
|---|---|---|
| BYU (this lab) | the atomizer and 0.5–2 kg powder lots; CALPHAD and BO over the function network; SEM/EDS/EBSD; corrosion | in-situ data that calibrates the models; access to beamtime |
| University of Utah, Prof. Zak Fang's Metal AM lab | the InssTek MX-Lab: six hoppers, 500 W maximum infrared fiber laser, 400 µm beam, optional argon at ≤50 ppm O₂ (distributor specs in the copper/DED README §6.1) | new alloys and powders to run; co-authorship |
| Colorado School of Mines | the FormAlloy X2 for larger deposits (about 2 kg to fill its hoppers, #219) | the same |
| Thermo-Calc | AM Module runs and calibration advice (advisory role, per the April 2026 notes) | measured single tracks and in-situ data on alloys the module has not seen |
| The collaborators named in the issue | the roles still to confirm (§8): in-situ synchrotron diffraction and beamline experience; autonomous experiment orchestration; ML with uncertainty; high-throughput corrosion | an alloy and process campaign to run their methods on, with powders, prints and models already in place |
| A synchrotron facility | a laser AM chamber or DED rig with time-resolved XRD (§7) | a user experiment |

## 7. Proposal options

<!-- beamline rows completed from the facility scan; see the end of this file for status -->

| Vehicle | Fit | Timing | Notes |
|---|---|---|---|
| Synchrotron beamtime (general user proposal) | stage B itself | see the facility scan below | free at the point of use; the first deliverable to aim for |
| NSF DMREF | the closest match: closed loop of theory, simulation and experiment, at least two senior personnel | biennial in odd-numbered years; the last window was Jan 21 – Feb 4, 2025 ([NSF 25-508](https://www.nsf.gov/funding/opportunities/dmref-designing-materials-revolutionize-engineer-our-future/nsf25-508/solicitation)), so a 2027 window is expected but not yet announced | $1.5–2.0 M over 4 years. NIST, ONR, DOE EERE, AFRL and DEVCOM ARL are partner agencies. Federal partners join as collaborators without NSF funds, named in the Project Description and the Management Plan; no letters needed. A senior person may be on only one DMREF proposal |
| NSF MPS Materials Research Programs, Metals and Metallic Nanostructures ([NSF 26-521](https://www.nsf.gov/funding/opportunities/mps-materials-mps-materials-research-programs/nsf26-521/solicitation)) | single-PI science on the transformation path | proposals accepted anytime | one proposal per fiscal year as PI or co-PI across all eight programs; DMREF is separate |
| NIST Measurement Science and Engineering grants | measurement science; cooperative agreements with no cost share | the FY25 notice (2025-NIST-MSE-01) closed Sep 15, 2026, and no FY26 or FY27 notice is posted ([Grants.gov](https://simpler.grants.gov/opportunity/9784a84d-b011-480b-b78a-f6410c6ad106)) | watch for the next notice |
| ONR (copper path) | the seawater copper alloys of #218 | depends on the YIP outcome | in-situ data on NAB would strengthen a follow-on or white paper |
| AM Bench data | validation data; later, a copper or aluminum single-track set in the same format | NIST says AM Bench 2025 data go to its public data repository after the 2025 activities close; I found no AMB2025-08 dataset entry yet ([AM Bench](https://www.nist.gov/ambench)) | once released, the Fe-Cr-Ni patterns can test our Scheil and thermal pipeline before our own beamtime |

## 8. Risks and open questions

For the first conversation with the collaborators:

1. **Roles and goals.** Which part each of them wants to lead: the beamline experiment, the
   autonomy and orchestration layer, or corrosion. Which alloy family they would rather study.
2. **Rig.** Do we use an existing laser AM chamber, which means laser on a plate with powder only
   if the rig has a nozzle, or a beamline DED rig (CHESS, Diamond I12)? Or is a compact commercial
   DED machine worth carrying to a hutch at all? The facility scan below weighs this.
3. **Copper and the laser.** NAB and Cu-Ni should melt under the beamline lasers in use (≈500 W
   fiber), going by the estimate in §3, but nobody has published it at this power. Plan a power
   ladder, and check that the rig tolerates back-reflection.
4. **Samples.** For the AMB2025-08 format, arc-melt buttons, then roll or
   cut 0.3 mm sheets (#153 plans arc-melting at Utah). Or cut thin slices from MX-Lab walls, so the
   in-situ sample shares the powder lot.
5. **Export control.** The naval-copper framing may touch #305 (ITAR). Settle it before sharing data
   with a federal partner or at a user facility.
6. **Data.** Agree on formats and openness early. An AM Bench-like release of raw patterns, reduced
   phase fractions and the matching ex-situ sections would be a paper in itself.

## 9. Next steps

1. Sterling: confirm the collaborators' roles and the alloy family (§8, items 1–2).
2. Pick a facility and the next proposal deadline from §7, and draft a 2-page beamtime proposal:
   2–4 compositions × 2–3 speeds, the AMB2025-08 format, our models' predictions included up front.
3. Run the first MX-Lab single-track matrix on the next 0.5 kg lot. Section it, then fit absorptivity
   with PR #263's `melt_pool_calibration.py`, as the April 2026 Thermo-Calc plan has it.
4. Ask Thermo-Calc whether the AM Module handles blown-powder DED. Offer the single-track sections
   and, later, the in-situ data.
5. When the AMB2025-08 data are released, run our Scheil and thermal pipeline on them. Until then,
   predict the challenge from its PDF (compositions, speeds, laser): a cheap rehearsal and a
   preliminary result.
6. If DMREF opens in early 2027: pick a second senior person (Utah's MX-Lab lead is the natural
   one) and write the federal collaborators into the Project Description and the Management Plan.

## 10. Literature

**How it was checked.**
- Every DOI below resolves (doi.org or OpenAlex), and each claim comes from the source named.
- "Abstract" means the publisher or OpenAlex abstract.
- "Full text" means the open-access article, read in full.
- AMB2025-08 was read from NIST's PDF.

**The Pi.** The run's SOCKS tunnel through a lab Pi exits on BYU's network (AS6510). Elsevier
(ScienceDirect), AIP and Springer still served bot-challenge pages to scripted requests, both curl
and headless Chrome, so the tunnel did not open paywalled full text. Open-access pages (Nature)
worked. A headed browser on a virtual display, the Onshape-rig route, might pass those challenges.
It was not tried here.

<!-- the reference table is completed at the end of the run -->
