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
| [11](#11-edison-batch-1) | Edison batch 1: what each job changed; files in [`edison/`](edison/) |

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

**Beamline DED rigs exist, and none is a commercial blown-powder machine.** These rows come from
the facility scan and Edison `b1-01`. Every DOI resolves to the title named (OpenAlex). Rig details
come from the abstract, from the open full text, or from Edison's or the facility scan's reading,
marked (E) or (S).

| Facility | Rig | Diffraction | Alloys | Source |
|---|---|---|---|---|
| APS 1-ID-E | APS laser-melting chamber, 520 W fiber laser and scanner, no powder | 61.3 keV, 250 Hz | Fe-Cr-Ni (AMB2025-08); alloy design guided by phase-transformation dynamics | AMB2025-08 PDF; [10.1016/j.addma.2022.103068](https://doi.org/10.1016/j.addma.2022.103068); [10.1016/j.scriptamat.2023.115946](https://doi.org/10.1016/j.scriptamat.2023.115946) (APS, Mines, Ohio State) |
| APS 1-ID-E | Ohio State blown-powder rig, 400 W, four-nozzle head (S) | real-time XRD | Ti-6Al-4V from scrap-derived powder: martensite near the pool, tempering farther away (abstract) | [10.1016/j.cirp.2026.04.049](https://doi.org/10.1016/j.cirp.2026.04.049) |
| APS 1-ID-E | modified commercial Additec µPrinter, wire-laser DED | 100 keV, 250 Hz (E, S) | IN718, 316L | [10.1016/j.ijmachtools.2023.104089](https://doi.org/10.1016/j.ijmachtools.2023.104089); [10.1038/s41467-025-59988-5](https://doi.org/10.1038/s41467-025-59988-5) |
| CHESS FAST | Cornell's custom powder-fed DED rig, 500 W (S) | 61.3 keV, 100 Hz, MM-PAD or Eiger CdTe (E, S) | 304L, 316L, FeMnCoCr, IN625 | [10.1063/5.0081186](https://doi.org/10.1063/5.0081186) (abstract); [10.1038/s43246-023-00404-0](https://doi.org/10.1038/s43246-023-00404-0) |
| Diamond I12 | UCL's BAMPR blown-powder replicator, 200 W | 70 keV, but diffraction mapped in the melt pool's frame at 6.67 s per point; imaging up to 5,000 fps (E) | IN718; an Al–Ni–Ce–Mn–Fe alloy (below) | [10.1016/j.actamat.2021.116777](https://doi.org/10.1016/j.actamat.2021.116777); [10.1088/2631-7990/ae3349](https://doi.org/10.1088/2631-7990/ae3349) |
| PETRA III | IWT Bremen L-DED; IP Paris mini laser metal deposition at P21.2 (S) | full rings at 10 Hz (Bremen, S) | H13 tool steel; austenitic stainless | [10.1016/j.addma.2023.103408](https://doi.org/10.1016/j.addma.2023.103408) (abstract); [10.1016/j.addma.2023.103602](https://doi.org/10.1016/j.addma.2023.103602) |
| SLS microXAS | ETH wire-laser DED; an earlier laser-melting rig | 17.3 keV, 1 kHz (laser melting; full text) | 316L on IN625; Ti-6Al-4V | [10.1016/j.jmrt.2025.04.278](https://doi.org/10.1016/j.jmrt.2025.04.278) (abstract); [10.1038/s41598-017-16760-0](https://doi.org/10.1038/s41598-017-16760-0) |
| NSLS-II, ALS | none found. NSLS-II's HEX (27-ID, up to 200 keV, open to general users) is the obvious host (S) | — | — | — |
| SSRL | powder-bed rigs only | — | — | [10.1063/1.5017236](https://doi.org/10.1063/1.5017236) |

A review covers the field and its gaps
([10.1016/j.matdes.2022.110790](https://doi.org/10.1016/j.matdes.2022.110790), *Mater. Des.* 2022).
The fastest true diffraction time series are the APS 1-ID-E and CHESS FAST setups, at 100–250 Hz.

**The MX-Lab is not set up to go to a beamline as it is.** Size is not the obstacle: the 2020 data
sheet gives 680 × 684 × 835 mm and 250 kg (S). But every in-situ DED study used a rig built or
modified for the beam. Such a rig needs:

- X-ray windows at deposit height in an inert chamber;
- the substrate moving under a fixed beam and head;
- sub-millimetre coupons;
- laser interlocks wired into the hutch.

The only commercial DED machine adapted so far is the wire-fed Additec µPrinter. Edison (`b1-01`)
rates adapting an InssTek or FormAlloy head as "novel and publishable in its own right", but that
would be a project of its own. The practical route is to borrow an existing rig through its owners:

- the APS 1-ID-E chamber or the Ohio State rig;
- Cornell's rig at CHESS;
- UCL's BAMPR at Diamond.

Then feed it our powder, with the spot and power matched to the MX-Lab's 400 µm and 500 W or less.

**Novelty, after Edison**

- **Aluminum is partly taken.** A 2026 Diamond study designed an Al–Ni–Ce–Mn–Fe DED alloy and
  measured it with correlative in-situ X-ray imaging, XRD and infrared imaging
  ([10.1088/2631-7990/ae3349](https://doi.org/10.1088/2631-7990/ae3349), *Int. J. Extreme Manuf.*,
  abstract). According to Edison (`b1-03`, `b1-04`, `b1-05`):
  - AMAZEMET ultrasonically atomized the powder;
  - the run was five layers at 2 mm/s, with 10 Hz diffraction;
  - its phases were compared with Thermo-Calc 2024b/TCAL8 Scheil, which missed the Al₁₁Ce₃ that
    formed.

  That is our atomizer's maker, our alloy class and our model check. An aluminum proposal must
  therefore claim a specific composition and question, not the method.
- **Copper is open.** Neither Edison (`b1-01`, `b1-04`) nor the facility scan found operando
  diffraction of NAB or Cu-Ni during DED or laser melting.
  - The closest copper-bearing work is a Ni-Cu cracking study
    ([10.1016/j.addma.2025.104950](https://doi.org/10.1016/j.addma.2025.104950)).
  - Edison ranks this question first: does a NAB track keep β′ martensite or form α + κ, and what
    does reheating by the next layer do?
  - The evidence so far is post mortem. Wire-arc NAB, for example, shows κII, κIII and κIV and no β′
    ([10.1016/j.addma.2019.100872](https://doi.org/10.1016/j.addma.2019.100872), per Edison).
- **The full campaign has no precedent that Edison's PRECEDENT check found** (`b1-06`). No
  published work combines single-track blown-powder DED, operando XRD, CALPHAD phase-sequence
  predictions, a closed-loop composition campaign and in-house atomized powder. The closest closed
  loops used ex-situ XRD and bought powder:
  - active learning of NiCoCr with powder-fed L-DED
    ([10.1038/s44334-026-00098-5](https://doi.org/10.1038/s44334-026-00098-5));
  - DED plus ML for multi-principal-element alloys
    ([10.1016/j.msea.2023.145945](https://doi.org/10.1016/j.msea.2023.145945)).
- **In-situ data have already caught Scheil out.** At CHESS, Scheil over-predicted BCC in FeMnCoCr
  at low Mn (Edison's reading of
  [10.1038/s41467-025-56616-0](https://doi.org/10.1038/s41467-025-56616-0)). Stage B exists for
  model tests of exactly this kind.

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

The 0.3 mm sheet format therefore carries over to copper alloys at about 60 keV. A track on a 1–2 mm
DED wall or substrate needs 80–100 keV for copper: the 1/e length in Cu is 1.46 mm at 80 keV and
2.43 mm at 100 keV (same NIST table). APS 1-ID-E has run DED at 100 keV. CHESS FAST's published DED
work, at about 61 keV, suits thin sheets. Aluminum allows plates several millimetres thick, or a
thin DED wall itself.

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
  history, and evaporation.
- **Powder bed fusion only, as of 2026b.** Thermo-Calc's
  [product page](https://thermocalc.com/products/add-on-modules/additive-manufacturing-module/)
  says the module is "primarily designed for modeling the powder bed fusion process". The
  [2026b user guide](https://thermocalc.com/wp-content/uploads/Documentation/Archive/2025-2029/2026b/2026b-additive-manufacturing-module-user-guide.pdf)
  never mentions DED or blown powder (tools scan). Its single-track features carry over all the
  same (the module's
  [release history](https://thermocalc.com/wp-content/uploads/Brochures_and_Flyers/Current/am-module-release-history-sheet.pdf)):
  - steady-state runs on a bare plate or a powder layer, at 1–5 min each;
  - heat-source calibration that fits beam radius or absorptivity to measured width and depth
    (2024a);
  - wavelength-dependent absorptivity (2025a);
  - evaporation with steady state (2026b).

  Thermo-Calc's copper database TCCU7, released with 2026b, includes surface tension and viscosity
  ([page](https://thermocalc.com/products/databases/copper-based-alloys/)). A bare-plate run,
  calibrated to the width and depth of measured DED tracks, can stand in for DED. It gives no bead
  height, powder catchment or dilution, so those must be measured.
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

Licences and costs below come from the tools scan, which read each repository. Costs are rough;
Edison `b1-05` warns that most papers report no per-track runtime.

| Layer | Tool (licence) | Role in the campaign | Cost per track |
|---|---|---|---|
| Thermodynamics | pycalphad (MIT), `scheil` (MIT), ESPEI (MIT), OpenCalphad (GPL-3); MatCalc open `mc_ni` (ODbL) for Cu-Ni-Al-Fe-Mn | phase lists, freezing range, Scheil path; ESPEI refits a database from our DSC and in-situ data | seconds per composition |
| Precipitation | kawin (MIT) | κ in NAB and Al₃Zr in Al alloys, run along computed thermal histories | seconds to minutes |
| Analytical thermal | Eagar–Tsai or Rosenthal (ArroyaveLab `eagar-tsai`; PR #263's fast fit); 3DThesis (BSD-3) | width, depth, G, R and T(t) for every track; the absorptivity fit | milliseconds to seconds |
| Continuum thermal and flow | AdditiveFOAM (GPL-3; DED heat sources, no powder stream) | the tracks the analytical models miss | about 5–11 min on 16 cores for a powder-bed track |
| Deposition (walls) | adamantine (Apache-2.0; adds material along the path); GAMMA (Northwestern, DED-specific; no licence file, so ask first) | thermal history of thin walls and blocks | minutes |
| Grain structure | ExaCA (MIT), with Myna (BSD-3) to chain 3DThesis or AdditiveFOAM into it | grain size and texture to compare with EBSD | minutes on one GPU |
| Validation only | Truchas (BSD-3), laserbeamFoam (GPL-3), JAX-AM (GPL-3), MOOSE-based DED models | a handful of mechanism checks | hours or more |
| Commercial comparator | Thermo-Calc AM Module (steady state via TC-Python), TCCU7 or TCAL | the calibrated reference the open stack is scored against | 1–5 min |

No tool here predicts powder catchment, bead height or dilution, so those stay measured nodes in
the network. Edison `b1-05` and the tools scan suggest the same order: measure catchment and
calibrate on single tracks, then run a cheap thermal model, and save CFD and ExaCA for the
informative candidates.

## 6. Who brings what

| Party | Brings | Gets |
|---|---|---|
| BYU (this lab) | the atomizer and 0.5–2 kg powder lots; CALPHAD and BO over the function network; SEM/EDS/EBSD; corrosion | in-situ data that calibrates the models; access to beamtime |
| University of Utah, Prof. Zak Fang's Metal AM lab | a six-powder InssTek unit, probably an MX-Lab: up to six feeders, 400 µm beam, 150 mm stroke, argon at ≤50 ppm O₂, DMT melt-pool height control. Laser 300 W on the 2020 data sheet, 500 or 700 W on the current [product page](https://www.insstek.com/eng/contents/28); the model and power need confirming | new alloys and powders to run; co-authorship |
| Colorado School of Mines | the FormAlloy X2 for larger deposits: 1 kW laser, four powder stations, 250 × 250 × 300 mm, closed-loop melt-pool control ([Mines](https://adapt.mines.edu/capabilities/)); about 2 kg to fill its hoppers (#219). FormAlloy also sells blue 450 nm lasers, as on UCSD's HT-READ machine | the same |
| Thermo-Calc | AM Module runs and calibration advice (advisory role, per the April 2026 notes) | measured single tracks and in-situ data on alloys the module has not seen |
| The collaborators named in the issue | the roles still to confirm (§8): in-situ synchrotron diffraction and beamline experience; autonomous experiment orchestration; ML with uncertainty; high-throughput corrosion | an alloy and process campaign to run their methods on, with powders, prints and models already in place |
| A synchrotron facility | a laser AM chamber or DED rig with time-resolved XRD (§7) | a user experiment |

## 7. Proposal options

Beamline dates come from each facility's pages, read by the facility scan; "inferred" marks a date projected from earlier cycles.

| Vehicle | Fit | Timing | Notes |
|---|---|---|---|
| APS general user proposal (1-ID-E) | stage B: the AMB2025-08 chamber, the Ohio State DED rig and the Additec rig all ran there, at up to 100 keV | 2027-1 closed Oct 21, 2026. The 2027-2 call is not posted; past second-cycle deadlines were Mar 5, 2025 and Mar 4, 2026, so expect early March 2027 (inferred) | proposals last 2 years; ask the 1-ID beamline scientist whether the laser chamber can be booked, and partner with a rig owner |
| CHESS (FAST; SMB) | stage B with Cornell's DED rig; CHESS says groups bring their own chambers to FAST | 2027_1 proposals closed Nov 18, 2026; later 2027 dates not posted (three cycles a year) | FAST has no Rapid Access. SMB takes monthly Rapid Access with DoD priority, which matters if the copper work is Navy-funded |
| NSLS-II (HEX, 27-ID) | a host with energy to spare, but no DED rig there yet | 2027-2 (May–Aug) due **Jan 31, 2027**; 2027-3 due May 31, 2027 | a rig would have to come with us |
| Diamond I12 (BAMPR), ESRF | the UCL rig, through UCL | ESRF: Mar 1 and Sep 13, 2027. Diamond-II's dark period is planned from about Dec 2027 to mid-2029 (conference talk), so I12 work must happen in 2027 | a collaboration route, not a US user program |
| NSF DMREF | the closest match: closed loop of theory, simulation and experiment, at least two senior personnel | biennial in odd-numbered years; the last window was Jan 21 – Feb 4, 2025 ([NSF 25-508](https://www.nsf.gov/funding/opportunities/dmref-designing-materials-revolutionize-engineer-our-future/nsf25-508/solicitation)), so a 2027 window is expected but not yet announced | $1.5–2.0 M over 4 years. NIST, ONR, DOE EERE, AFRL and DEVCOM ARL are partner agencies. Federal partners join as collaborators without NSF funds, named in the Project Description and the Management Plan; no letters needed. A senior person may be on only one DMREF proposal |
| NSF MPS Materials Research Programs, Metals and Metallic Nanostructures ([NSF 26-521](https://www.nsf.gov/funding/opportunities/mps-materials-mps-materials-research-programs/nsf26-521/solicitation)) | single-PI science on the transformation path | proposals accepted anytime | one proposal per fiscal year as PI or co-PI across all eight programs; DMREF is separate |
| NIST Measurement Science and Engineering grants | measurement science; cooperative agreements with no cost share | the FY25 notice (2025-NIST-MSE-01) closed Sep 15, 2026, and no FY26 or FY27 notice is posted ([Grants.gov](https://simpler.grants.gov/opportunity/9784a84d-b011-480b-b78a-f6410c6ad106)) | watch for the next notice |
| ONR (copper path) | the seawater copper alloys of #218 | depends on the YIP outcome | in-situ data on NAB would strengthen a follow-on or white paper |
| SSRL, ALS | not suited: SSRL's rigs are powder-bed only, with a long 2027 summer shutdown; the ALS takes no new proposals in March 2027, and ALS-U goes dark from October 2027 at the earliest | — | — |
| AM Bench data | validation data; later, a copper or aluminum single-track set in the same format | NIST says AM Bench 2025 data go to its public data repository after the 2025 activities close; I found no AMB2025-08 dataset entry yet ([AM Bench](https://www.nist.gov/ambench)) | once released, the Fe-Cr-Ni patterns can test our Scheil and thermal pipeline before our own beamtime |

## 8. Risks and open questions

For the first conversation with the collaborators:

1. **Roles and goals.** Which part each of them wants to lead: the beamline experiment, the
   autonomy and orchestration layer, or corrosion. Which alloy family they would rather study.
2. **Rig.** Do we use the APS 1-ID-E laser chamber (bare plate, no powder), or a powder-fed rig
   through its owners (Ohio State at APS, Cornell at CHESS, UCL at Diamond)? §2 explains why moving
   the MX-Lab itself is not the easy path.
3. **Novelty.** Lead with copper. The aluminum route overlaps the 2026 Diamond Al–Ce study (§2),
   so it needs a sharper question, such as Zr or Mn supersaturation on reheating in the #277
   alloys.
4. **Copper and the laser.** NAB and Cu-Ni should melt under the beamline lasers in use (≈500 W
   fiber), going by the estimate in §3, but nobody has published it at this power. Plan a power
   ladder, and check that the rig tolerates back-reflection.
5. **Samples.** For the AMB2025-08 format, arc-melt buttons, then roll or
   cut 0.3 mm sheets (#153 plans arc-melting at Utah). Or cut thin slices from MX-Lab walls, so the
   in-situ sample shares the powder lot.
6. **Export control.** The naval-copper framing may touch #305 (ITAR). Settle it before sharing data
   with a federal partner or at a user facility.
7. **Data.** Agree on formats and openness early. An AM Bench-like release of raw patterns, reduced
   phase fractions and the matching ex-situ sections would be a paper in itself.

## 9. Next steps

1. Sterling: confirm the collaborators' roles and the alloy family (§8, items 1–2).
2. Pick a facility and a deadline from §7, and draft a 2-page beamtime proposal. APS 1-ID-E in
   early March 2027 (inferred) is the natural first target; NSLS-II's Jan 31, 2027 deadline only
   makes sense if a rig can travel. The design: 2–4 NAB or Cu-Ni compositions × 2–3 speeds, in the
   AMB2025-08 format, with our predictions included up front.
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

| Topic | Source | Checked against |
|---|---|---|
| Single-track in-situ XRD benchmark (Fe-Cr-Ni, APS 1-ID-E) | [NIST AM Bench AMB2025-08](https://www.nist.gov/document/am-bench-amb2025-08-measurements-and-challenge-problems) | NIST's PDF, read in full |
| Blown-powder DED rig at CHESS | [10.1063/5.0081186](https://doi.org/10.1063/5.0081186), *Rev. Sci. Instrum.* 2022 | abstract |
| Operando XRD of dendrite deformation, CHESS FAST | [10.1038/s43246-023-00404-0](https://doi.org/10.1038/s43246-023-00404-0), *Commun. Mater.* 2023 | title; details via Edison |
| Scheil vs operando XRD, FeMnCoCr (CHESS) | [10.1038/s41467-025-56616-0](https://doi.org/10.1038/s41467-025-56616-0), *Nat. Commun.* 2025 | title; finding via Edison |
| BAMPR imaging and diffraction of DED IN718 (Diamond I12) | [10.1016/j.actamat.2021.116777](https://doi.org/10.1016/j.actamat.2021.116777), *Acta Mater.* 2021 | title and institutions; details via Edison |
| Operando DED of a designed Al–Ni–Ce–Mn–Fe alloy (Diamond) | [10.1088/2631-7990/ae3349](https://doi.org/10.1088/2631-7990/ae3349), *Int. J. Extreme Manuf.* 2026 | abstract; powder source and Scheil comparison via Edison |
| Blown-powder DED of scrap-derived Ti-6Al-4V, real-time XRD (APS) | [10.1016/j.cirp.2026.04.049](https://doi.org/10.1016/j.cirp.2026.04.049), *CIRP Annals* 2026 | abstract |
| Wire-laser DED of IN718, operando (APS) | [10.1016/j.ijmachtools.2023.104089](https://doi.org/10.1016/j.ijmachtools.2023.104089), *Int. J. Mach. Tools Manuf.* 2024 | title; beam and detector via Edison |
| Dislocations during AM solidification (APS) | [10.1038/s41467-025-59988-5](https://doi.org/10.1038/s41467-025-59988-5), *Nat. Commun.* 2025 | title |
| Phase-transformation dynamics guiding AM alloy design (APS) | [10.1016/j.addma.2022.103068](https://doi.org/10.1016/j.addma.2022.103068), *Addit. Manuf.* 2022 | title and institutions |
| Ultrasonic assistance during laser melting, in-situ XRD (APS, Mines, Ohio State) | [10.1016/j.scriptamat.2023.115946](https://doi.org/10.1016/j.scriptamat.2023.115946), *Scripta Mater.* 2023 | title and institutions |
| L-DED of H13 thin walls under HEXRD | [10.1016/j.addma.2023.103408](https://doi.org/10.1016/j.addma.2023.103408), *Addit. Manuf.* 2023 | abstract |
| Wire-laser DED 316L on IN625, operando XRD (PSI) | [10.1016/j.jmrt.2025.04.278](https://doi.org/10.1016/j.jmrt.2025.04.278), *J. Mater. Res. Technol.* 2025 | abstract |
| Laser melting of Ti-6Al-4V with 1 kHz micro-XRD (SLS) | [10.1038/s41598-017-16760-0](https://doi.org/10.1038/s41598-017-16760-0), *Sci. Rep.* 2017 | open-access full text |
| Mini laser metal deposition with reciprocal-space mapping (PETRA III) | [10.1016/j.addma.2023.103602](https://doi.org/10.1016/j.addma.2023.103602), *Addit. Manuf.* 2023 | title and institutions |
| In-situ synchrotron AM review | [10.1016/j.matdes.2022.110790](https://doi.org/10.1016/j.matdes.2022.110790), *Mater. Des.* 2022 | abstract |
| Ni-Cu phase separation and cracking in AM (closest copper-bearing in-situ work) | [10.1016/j.addma.2025.104950](https://doi.org/10.1016/j.addma.2025.104950), *Addit. Manuf.* 2025 | title and institutions |
| Wire-arc NAB microstructure (κII–κIV, no β′) | [10.1016/j.addma.2019.100872](https://doi.org/10.1016/j.addma.2019.100872), *Addit. Manuf.* 2019 | title; phases via Edison |
| NAB repair by DED with in-situ Cu–Al synthesis | [10.1016/j.addma.2025.104787](https://doi.org/10.1016/j.addma.2025.104787), *Addit. Manuf.* 2025 | title |
| HT-READ on a FormAlloy, and its update | [10.1016/j.actamat.2021.117352](https://doi.org/10.1016/j.actamat.2021.117352); [10.1016/j.cossms.2024.101164](https://doi.org/10.1016/j.cossms.2024.101164) | titles; workflow numbers via Edison |
| DED as a combinatorial method for Al-Mn | [10.1016/j.matdes.2021.110290](https://doi.org/10.1016/j.matdes.2021.110290), *Mater. Des.* 2021 | abstract |
| Active learning of NiCoCr with powder-fed L-DED | [10.1038/s44334-026-00098-5](https://doi.org/10.1038/s44334-026-00098-5), *npj Adv. Manuf.* 2026 | abstract |
| DED plus ML for multi-principal-element alloys | [10.1016/j.msea.2023.145945](https://doi.org/10.1016/j.msea.2023.145945), *Mater. Sci. Eng. A* 2024 | title |
| Scanning-droplet-cell corrosion screening | [10.1149/1945-7111/aceeb8](https://doi.org/10.1149/1945-7111/aceeb8), *J. Electrochem. Soc.* 2023; [10.1007/s11837-022-05367-0](https://doi.org/10.1007/s11837-022-05367-0), *JOM* 2022 | titles |
| Autonomous multi-beamline synchrotron experiments | [10.48550/arXiv.2509.22959](https://doi.org/10.48550/arXiv.2509.22959), arXiv 2025 | title |
| Scheduling across instruments in an autonomous lab | [10.1039/d6dd00437g](https://doi.org/10.1039/d6dd00437g), *Digital Discovery* 2026 | title |
| X-ray attenuation, Cu, Fe and Al | NIST X-ray mass attenuation tables ([Cu](https://physics.nist.gov/PhysRefData/XrayMassCoef/ElemTab/z29.html)) | read directly |

Instrument and software facts (MX-Lab, FormAlloy, the AM Module, licences) come from vendor and
repository pages, linked where they are used. Facility deadlines are linked in §7 through the
facility pages the scan read.

## 11. Edison, batch 1

Submitted 17:14 UTC, all six finished by 17:47 UTC (about 30 minutes). The questions are in
[`edison/queries.py`](edison/queries.py); the context block names no people. Answers (question
first) are in [`edison/batch1/`](edison/batch1/), and gzipped verbose trajectories are in
[`edison/raw/`](edison/raw/).

| Job | Type | Question | What it changed here |
|---|---|---|---|
| [`b1-01`](edison/batch1/b1-01-insitu-xrd-ded.md) | LITERATURE_HIGH | in-situ synchrotron XRD during DED: facilities, rigs, alloys, model comparisons | the rig table in §2; diffraction vs imaging rates; no commercial blown-powder head at any beamline |
| [`b1-02`](edison/batch1/b1-02-calphad-meltpool-single-track-validation.md) | LITERATURE | how well CALPHAD-coupled melt-pool models predict single tracks | don't quote a 5% AM Module error for DED: the 4–6% hold-out numbers are LPBF with another solver. Fit width *and* depth, and hold tracks out |
| [`b1-03`](edison/batch1/b1-03-single-track-ded-screening.md) | LITERATURE | single tracks and thin walls as a screening step, and what can be measured on them | measure deposit chemistry, not commanded ratios; mini-tensile needs a matched standard-size set; single-bead corrosion assays are unproven |
| [`b1-04`](edison/batch1/b1-04-cu-al-transformations-for-insitu.md) | LITERATURE | which Cu and Al transformations need in-situ data | NAB β/β′ vs α + κ under cooling and reheating is the top target; pair with TEM for κIV |
| [`b1-05`](edison/batch1/b1-05-open-source-sim-stack.md) | LITERATURE | open-source DED simulation tools | the order of the simulation stack in §5; few tools report per-track cost |
| [`b1-06`](edison/batch1/b1-06-precedent-campaign.md) | PRECEDENT | has the whole campaign been done? | no; the closest studies split the elements (§2) |

Edison's citations were not all re-read. The DOIs cited in this README were checked as §10 says, and
numbers that rest on Edison alone are marked "via Edison" or (E).
