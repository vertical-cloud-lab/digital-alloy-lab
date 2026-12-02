<!--
Edison Scientific LITERATURE_HIGH task (batch 1)
- Task ID: 8cbd52b3-8bfb-41c1-bb18-828974908dcf
- Submitted: 2026-12-02T17:14:45Z
- Fetched: 2026-12-02T17:47:15Z (status: success)
- Raw trajectory JSON: ../raw/b1-01-insitu-xrd-ded.json.gz
- Synthesis: ../README.md
-->

Question:

CONTEXT (do not summarize this back): An academic additive-manufacturing alloy
lab is scoping a joint campaign and proposal. Assets: (a) in-house ultrasonic
atomization of small (0.5-2 kg) lots of custom pre-alloyed powder (AMAZEMET
rePOWDER, induction melting); (b) a compact blown-powder laser DED machine
(InssTek MX-Lab, 300-500 W fiber laser) at a partner university for single
tracks, thin walls and small blocks; (c) a larger blown-powder DED machine
(FormAlloy) for bigger deposits and tensile blanks; (d) Thermo-Calc, including
its Additive Manufacturing (AM) Module (steady-state and transient melt-pool
models, CALPHAD-derived properties, printability maps, G and R, heat-source
calibration against measured single tracks), plus open-source thermodynamics
(pycalphad, ESPEI, kawin, scheil) and open-source melt-pool/thermal codes;
(e) ex-situ characterization: Vickers hardness, SEM, EDS, EBSD, tensile tests,
corrosion (potentiodynamic polarization, EIS, immersion). The new element is
single-track (and few-layer) DED performed AT A SYNCHROTRON BEAMLINE with
in-situ, time-resolved X-ray diffraction, to measure the phase-transformation
sequence, solidification path, lattice parameters and strain during deposition
and reheating, and to test CALPHAD/Scheil and melt-pool model predictions.
Alloy families of interest: copper alloys for marine use (nickel-aluminum
bronze, Cu-Ni 90-10 and 70-30 with Fe/Mn/Cr) and aluminum alloys for AM
(AlSi10Mg baseline; Al-Mn-Cr-Zr, Al-Ce, Al-Ni and other critical-mineral-lean
compositions). The campaign is run as cost-aware Bayesian optimization over a
network of linked models (composition -> powder -> track -> microstructure ->
properties).

QUESTION: What has been done with in-situ, time-resolved synchrotron X-ray
diffraction (and, secondarily, X-ray imaging) DURING blown-powder laser
directed energy deposition (DED / laser metal deposition / laser cladding),
including single tracks, thin walls and few-layer builds? Cover every
facility and setup you can find: e.g. APS (1-ID, 32-ID and post-upgrade
beamlines), CHESS (including the FAST beamline), NSLS-II, SSRL, ALS, Diamond
(I12 and the blown-powder additive manufacturing process replicator,
BAMPR), ESRF, PSI/SLS, DESY/PETRA III, SPring-8, CLS. For each: the DED rig
(purpose-built replicator or a commercial head), how powder, shielding gas
and laser safety were handled on the beamline, X-ray energy and geometry
(transmission vs reflection, beam size), time resolution, what was measured
(phase fractions vs time, solidification path, solid-state transformations
on reheating, lattice strain/residual stress, cooling rates from peak
shifts), and the alloys (Ti-6Al-4V, 316L, IN718/IN625, Al alloys, Cu alloys,
steels, high-entropy alloys). Which studies compared the measured phase
sequence with CALPHAD/Scheil or with a melt-pool thermal model? Has any
group put a COMPACT COMMERCIAL DED machine or head (InssTek, FormAlloy,
Meltio, Optomec, DMG MORI, BeAM or similar) on a beamline? Contrast with
the larger body of in-situ LPBF work (e.g. APS 32-ID imaging, PSI MS
diffraction) only where it informs DED.

OUTPUT FORMAT: For each relevant item give the full citation with DOI, the
facility and beamline (if any), the process (blown-powder DED / laser metal
deposition, wire-laser DED, LPBF, laser remelting of a plate), the alloy and
composition, and the key quantitative details (X-ray energy, beam size,
frame rate or time resolution, detector, laser power, speed, spot size,
cooling rates, phases seen, measured vs predicted values). Tag each item:
[CITE] worth citing; [SETUP] describes hardware we could reuse or copy;
[NUMBERS] gives a quantitative benchmark; [CALPHAD] compares with CALPHAD,
Scheil or a melt-pool model; [NOVELTY-RISK] overlaps the proposed work (say
how); [GAP] shows something not yet done. If the literature does not answer
part of the question, say so plainly instead of padding with loosely related
work. End with a ranked "Top 5 things the team should know" list.

---

Question: CONTEXT (do not summarize this back): An academic additive-manufacturing alloy
lab is scoping a joint campaign and proposal. Assets: (a) in-house ultrasonic
atomization of small (0.5-2 kg) lots of custom pre-alloyed powder (AMAZEMET
rePOWDER, induction melting); (b) a compact blown-powder laser DED machine
(InssTek MX-Lab, 300-500 W fiber laser) at a partner university for single
tracks, thin walls and small blocks; (c) a larger blown-powder DED machine
(FormAlloy) for bigger deposits and tensile blanks; (d) Thermo-Calc, including
its Additive Manufacturing (AM) Module (steady-state and transient melt-pool
models, CALPHAD-derived properties, printability maps, G and R, heat-source
calibration against measured single tracks), plus open-source thermodynamics
(pycalphad, ESPEI, kawin, scheil) and open-source melt-pool/thermal codes;
(e) ex-situ characterization: Vickers hardness, SEM, EDS, EBSD, tensile tests,
corrosion (potentiodynamic polarization, EIS, immersion). The new element is
single-track (and few-layer) DED performed AT A SYNCHROTRON BEAMLINE with
in-situ, time-resolved X-ray diffraction, to measure the phase-transformation
sequence, solidification path, lattice parameters and strain during deposition
and reheating, and to test CALPHAD/Scheil and melt-pool model predictions.
Alloy families of interest: copper alloys for marine use (nickel-aluminum
bronze, Cu-Ni 90-10 and 70-30 with Fe/Mn/Cr) and aluminum alloys for AM
(AlSi10Mg baseline; Al-Mn-Cr-Zr, Al-Ce, Al-Ni and other critical-mineral-lean
compositions). The campaign is run as cost-aware Bayesian optimization over a
network of linked models (composition -> powder -> track -> microstructure ->
properties).

QUESTION: What has been done with in-situ, time-resolved synchrotron X-ray
diffraction (and, secondarily, X-ray imaging) DURING blown-powder laser
directed energy deposition (DED / laser metal deposition / laser cladding),
including single tracks, thin walls and few-layer builds? Cover every
facility and setup you can find: e.g. APS (1-ID, 32-ID and post-upgrade
beamlines), CHESS (including the FAST beamline), NSLS-II, SSRL, ALS, Diamond
(I12 and the blown-powder additive manufacturing process replicator,
BAMPR), ESRF, PSI/SLS, DESY/PETRA III, SPring-8, CLS. For each: the DED rig
(purpose-built replicator or a commercial head), how powder, shielding gas
and laser safety were handled on the beamline, X-ray energy and geometry
(transmission vs reflection, beam size), time resolution, what was measured
(phase fractions vs time, solidification path, solid-state transformations
on reheating, lattice strain/residual stress, cooling rates from peak
shifts), and the alloys (Ti-6Al-4V, 316L, IN718/IN625, Al alloys, Cu alloys,
steels, high-entropy alloys). Which studies compared the measured phase
sequence with CALPHAD/Scheil or with a melt-pool thermal model? Has any
group put a COMPACT COMMERCIAL DED machine or head (InssTek, FormAlloy,
Meltio, Optomec, DMG MORI, BeAM or similar) on a beamline? Contrast with
the larger body of in-situ LPBF work (e.g. APS 32-ID imaging, PSI MS
diffraction) only where it informs DED.

OUTPUT FORMAT: For each relevant item give the full citation with DOI, the
facility and beamline (if any), the process (blown-powder DED / laser metal
deposition, wire-laser DED, LPBF, laser remelting of a plate), the alloy and
composition, and the key quantitative details (X-ray energy, beam size,
frame rate or time resolution, detector, laser power, speed, spot size,
cooling rates, phases seen, measured vs predicted values). Tag each item:
[CITE] worth citing; [SETUP] describes hardware we could reuse or copy;
[NUMBERS] gives a quantitative benchmark; [CALPHAD] compares with CALPHAD,
Scheil or a melt-pool model; [NOVELTY-RISK] overlaps the proposed work (say
how); [GAP] shows something not yet done. If the literature does not answer
part of the question, say so plainly instead of padding with loosely related
work. End with a ranked "Top 5 things the team should know" list.


# In-Situ, Time-Resolved Synchrotron X-ray Diffraction and Imaging During Laser Directed Energy Deposition: A Comprehensive Survey

## 1. Overview

In-situ synchrotron characterization of laser DED is a rapidly growing but still small field relative to in-situ LPBF work. The literature to date clusters around five major synchrotron facilities, with all purpose-built or custom-adapted rigs rather than off-the-shelf commercial DED machines. The following provides a facility-by-facility survey of every setup identified, organized with the requested tags.

The table below consolidates the key quantitative and experimental details across all identified studies:

| Reference | Facility / beamline | Process | Alloy | X-ray energy | Beam size | Detector | Time resolution | Laser power | Key measurements | Tags |
|---|---|---|---|---:|---:|---|---:|---:|---|---|
| Chen et al. (2021), *Acta Materialia*, DOI: 10.1016/j.actamat.2021.116777 | Diamond Light Source, I12-JEEP; BAMPR | Blown-powder DED; multilayer thin wall | IN718 | 70 keV XRD; ≈53 keV imaging | 100 × 100 µm² XRD | Pilatus 2M CdTe; PCO.edge imaging camera | XRD: 6.67 s/exposure; imaging: 200 fps, up to 5,000 fps | 200 W | Transmission XRD mapped liquid → γ → γ+MC → γ+MC+Laves; ≈98.5 vol% γ, 1.5% MC and 0.05% Laves near 800 °C; cooling 150–500 K/s; stresses approached +100 MPa and −70 to −100 MPa during cooling; post-build normal stresses −45 to −125 MPa (chen2021correlativesynchrotronxray pages 9-14, chen2021correlativesynchrotronxray pages 19-23, chen2021correlativesynchrotronxray pages 14-19, chen2021correlativesynchrotronxray pages 33-36) | [CITE] [SETUP] [NUMBERS] [NOVELTY-RISK] |
| Sinclair et al. (2022), DOI: 10.1016/j.ijmachtools.2022.103887 | Diamond Light Source, I12-JEEP; BAMPR | Blown-powder DED imaging | Ti-6242 powder on Ti-6246; CP-Ti controls | 53 keV | Not reported | LuAG:Ce scintillator; PCO.edge | 200 fps; 4 ms exposure | 200 W; 400 µm laser spot | Industrial coaxial nozzle with four powder jets; argon carrier gas and industrial feeder; quantified powder sintering and deposition behavior at ≈3.24 µm effective pixels (sinclair2022sinterformationduring pages 2-3) | [CITE] [SETUP] [NUMBERS] |
| Jin et al. (2024), DOI: 10.1002/adem.202301969 | Diamond Light Source, I12-JEEP; BAMPR | Blown-powder DED; single tracks and four-layer walls | CrMnFeCoNi HEA: 18.2Cr–17.9Mn–19.5Fe–21.2Ni–bal. Co wt% | Not reported | Imaging beam reported as ≈200 µm diameter | Not reported | Not reported | 100–200 W; 200 µm laser spot; 1–2.5 mm/s | Synchrotron melt-pool dimensions combined with CALPHAD and validated FE thermal modeling; estimated G, R and cooling behavior; observed 100 W columnar versus 200 W predominantly equiaxed grains (jin2024towardtheequiaxed pages 4-4, jin2024towardtheequiaxed pages 3-3) | [CITE] [SETUP] [CALPHAD] [NOVELTY-RISK] |
| Dass et al. (2023), DOI: 10.1038/s43246-023-00404-0 | CHESS, FAST beamline | Custom DED-like laser melting/remelting | IN625; 45–150 µm powder | 61.3 keV | 250 × 250 µm² | MM-PAD | 100 Hz; 10 ms frames | 250 W; 500 µm spot; 4.5 mm/s | Operando transmission XRD resolved dendrite torsion, bending, fragmentation, assimilation and oscillation; Nb₂C/secondary-phase signatures; oscillations decreased from ≈50 to 17 Hz (dass2023dendriticdeformationmodes pages 6-7, dass2023dendriticdeformationmodes pages 2-5, dass2023dendriticdeformationmodes pages 5-6) | [CITE] [SETUP] [NUMBERS] |
| Wakai et al. (2024), DOI/preprint: 10.48550/arXiv.2405.03670 | CHESS; FAST-associated custom apparatus | Powder-bed-style laser scan reproducing DED-like cooling; separate conventional DED builds | FeMnCoCr MPEAs: Mn40, Mn45 and Mn50 | 61.322 keV | 750 × 750 µm² | CdTe Eiger 500k; GE 41-RT auxiliary detector | 100 Hz Eiger; 4 Hz GE detector | 200 W operando; 4.5 mm/s | XRD found bcc→fcc for Mn50 but apparently direct fcc solidification for Mn40/Mn45; Thermo-Calc 2023a/TCHEA6 Scheil predicted bcc→fcc for all, exposing kinetic/model limitations; cooling derived from γ(220) peak shifts (wakai2024harnessingmetastabilityfor pages 10-13, wakai2024harnessingmetastabilityfor pages 8-10) | [CITE] [NUMBERS] [CALPHAD] [NOVELTY-RISK] |
| Gao et al. (2024), DOI: 10.1016/j.ijmachtools.2023.104089 | APS, 1-ID-E | Wire-laser DED; modified commercial Additec µPrinter | IN718 wire and substrate; 0.9 mm wire | 100.0 keV | 100 × 30 µm² XRD | PILATUS3X-2M CdTe; Pointgrey CMOS imaging camera | XRD 250 Hz, 3 ms exposure; imaging 80 Hz | 600 W; three ≈1 mm diode-laser spots; 10 mm/s | Correlated imaging and transmission XRD showed incomplete wire melting and small solid particles/carbides near the mushy zone, suppressing columnar growth; 17 mm/s wire feed (gao2024anoperandosynchrotron pages 3-6) | [CITE] [SETUP] [NUMBERS] [NOVELTY-RISK] |
| Gao et al. (2025), DOI: 10.1038/s41467-025-59988-5 | APS, 1-ID-E | Wire-laser DED; modified Additec µPrinter operando; Meltio M450 for bulk comparison builds | 316L stainless-steel, 0.9 mm wire | 100.0 keV | 100 × 30 µm² XRD | PILATUS3X-2M CdTe | 250 Hz; 3 ms exposure | Not reported in retrieved passage | Peak broadening and lattice parameters tracked dislocation generation during rapid solidification, cooling and reheating; commercial Meltio M450 made 40 × 18 × 80 mm³ bulk builds but was not itself placed on the beamline (gao2025evolutionofdislocations pages 9-10, gao2025evolutionofdislocations pages 10-11) | [CITE] [SETUP] [NUMBERS] [NOVELTY-RISK] |
| Sun et al. (2026), DOI: 10.1038/s41467-026-73647-3 | APS, 1-ID-E | Wire-laser DED | IN718 and comparison alloys | Not reported in retrieved text | Not reported | Total-scattering detector configuration not reported | Rapid operando PDF analysis; rate not reported | Not reported | Operando total scattering/pair-distribution-function analysis linked selective consumption of liquid short-/medium-range order to twinned nuclei and abnormal columnar-to-equiaxed transition | [CITE] [NOVELTY-RISK] |
| Xiong et al. (2024), DOI: 10.1080/21663831.2024.2404539 | APS; exact beamline not established in retrieved paper text | Single-layer laser printing/remelting; no demonstrated powder delivery | 304L stainless steel | Not reported | Focused beam; dimensions not reported | Not reported | 250 Hz; 4 ms frames | Not reported | Directly resolved liquid halo → BCC δ at ≈104 ms → FCC γ one frame later; prolonged liquid+BCC+FCC region, peritectic FCC consumption of BCC+liquid, interface velocity ≈0.08–0.14 m/s and peak cooling rate 2.39 × 10⁴ K/s (xiong2024revealinginsituphase pages 5-7, xiong2024revealinginsituphase pages 3-5, xiong2024revealinginsituphase pages 7-9, xiong2024revealinginsituphase pages 1-3) | [CITE] [NUMBERS] [NOVELTY-RISK] |
| Wolff et al. (2020/2021), DOI: 10.1007/s11837-020-04469-x | APS, 32-ID-B | Blown-powder DED imaging; purpose-built low- and industrial-flow rigs | Ti-6Al-4V | Polychromatic, centered ≈24 keV | Not reported | 100 µm LuAG:Ce scintillator; high-speed cameras | 30,000 fps low-flow; 80,000 fps high-flow | Not reported | Individual particle trajectories, impacts, melting and pore formation; industrial pneumatic system used 50–600 mg/s versus <50 mg/s electrostatic delivery; TTL synchronization of laser, powder and X-rays (wolff2021insituobservationsof pages 4-6, wolff2021insituobservationsof pages 1-4) | [CITE] [SETUP] [NUMBERS] |
| Webster et al. (2022), DOI: 10.1063/5.0077140 | APS, 32-ID | Blown-powder DED imaging; multilayer, angled nozzle | Multiple metallic powders; alloy not established in retrieved passage | Not reported | Not reported | High-speed imaging detector not specified in retrieved passage | High-speed imaging; exact rate not established | Up to 500 W; ≈200 µm spot; 50–500 mm/s | Purpose-built high-throughput platform with ≈0.2 g/min powder flow; enabled parameter sweeps and multilayer-interaction studies, but no time-resolved diffraction (webster2022highthroughputinsitu pages 1-2) | [CITE] [SETUP] [GAP] |
| Kenel et al. (2017), DOI: 10.1038/s41598-017-16760-0 | PSI/SLS, microXAS | Cyclic laser melting/remelting that mimicked DED thermal histories; no powder feed | Ti-6Al-4V | 17.3 keV | Microfocused; dimensions not reported | EIGER X 1M, 1030 × 1065 pixels | 1 kHz; 0.99 ms exposure; imaging 500 Hz | Two inclined diode lasers; power/spot not reported | Transmission XRD resolved repeated β↔α′ transformations, temporary β stabilization through V partitioning, β transus 1267 K, martensite start ≈923 K, 37 K melt undercooling, 10.3 mm/s front velocity and ≈4,500 K/s cooling (kenel2017insituinvestigation pages 1-2, kenel2017insituinvestigation pages 2-3, li2020insituand pages 2-3, li2020insituand pages 6-8, kenel2017insituinvestigation pages 5-6) | [CITE] [SETUP] [NUMBERS] [NOVELTY-RISK] |
| Hocine et al. (2020), DOI: 10.1016/j.addma.2020.101194 | PSI/SLS, MS and microXAS beamlines; MiniSLM | LPBF, not DED | Ti-6Al-4V | 12 keV | MS: 130 × 60 µm²; microXAS: 80 × 35 µm² | In-house EIGER, 500k pixels | 20 kHz; 45 µs exposure | Not reported | Mostly reflection geometry at 15° tilt; tracked liquid scattering, α/α′↔β evolution, temperature and residual stress; establishes a compact beamline-safe chamber, powder coating, filtration and inert circulation (hocine2020aminiaturizedselective pages 4-6, hocine2020aminiaturizedselective pages 1-2, krohmer2022revealingdynamicprocesses pages 1-3) | [CITE] [SETUP] [NUMBERS] |
| Özsoy et al. (2025), DOI: 10.1080/17452759.2025.2526798 | PSI/SLS MS; DESY/PETRA III P21.2 | MiniSLM LPBF at SLS; repeated laser remelting at P21.2, not blown-powder DED | CuCrZr on/precombined with 316L | 16.2 keV MS; 52 keV P21.2 | 150 × 80 µm² MS; 150 × 30 µm² P21.2 | Eiger1M; two Eiger1M detectors at P21.2 | 20 kHz/0.05 ms MS; 4 kHz/0.25 ms P21.2 | 460 W MS; 45 µm spot; 600 mm/s | Operando FCC-Cu and FCC-Fe evolution and cracking; Thermo-Calc considered FCC, BCC and liquid in Fe–Cu–Cr–Ni–Mo–Mn–Si mixtures; P21.2 used 100 repeated remelts without powder deposition (ozsoy2025deconvolutingcrackingmechanisms pages 4-5, ozsoy2025deconvolutingcrackingmechanisms pages 5-7) | [CITE] [SETUP] [NUMBERS] [CALPHAD] |
| Krohmer et al. (2022), DOI: 10.1063/5.0077105 | DESY/PETRA III, HEMS | LPBF, not DED | IN625, CMSX-4 and γ-TiAl | 50–200 keV capability | Up to 1 × 1 mm²; IN625 example 700 × 70 µm² | Pilatus3 X CdTe 2M and XRD1621 | 20 Hz in IN625 example | Not reported | Demonstrated strain/stress evolution in IN625, γ′ formation/dissolution in CMSX-4 and melting/solidification transformations in γ-TiAl; chamber aligned on a heavy-duty hexapod with TTL laser synchronization (krohmer2022revealingdynamicprocesses pages 4-5, krohmer2022revealingdynamicprocesses pages 1-3) | [CITE] [SETUP] [NUMBERS] |
| Silveira et al. (2023), DOI: 10.1016/j.addma.2023.103408 | DESY/PETRA III; exact beamline not verified from retrieved full text | Laser DED | Modified tool steel | Not verified | Not verified | Not verified | Not verified | Not verified | Published in-situ synchrotron XRD study of microstructure/phase evolution during laser DED; quantitative setup details require the full paper | [CITE] [GAP] |
| Zhang et al. (2023), DOI: 10.1038/s41467-023-38727-8 | BSRF, 3W1 | Laser remelting of a plate; no powder delivery | Second-generation Ni single-crystal superalloy | Polychromatic white-beam Laue | 100 × 100 µm² | EIGER X 1M | 200 Hz; 5 ms exposure | 266 W; 800 µm spot; 20 mm/s | Transmission Laue diffraction measured crystal rocking/rotation, epitaxial growth, diffraction-spot broadening and stray-grain formation during a 2 mm single track (zhang2023insituobservation pages 8-9, zhang2023insituobservation pages 2-3, zhang2023insituobservation pages 1-2) | [CITE] [SETUP] [NUMBERS] |
| Liu et al. (2024), DOI/preprint: 10.48550/arXiv.2404.06853 | BSRF, 3W1 | Laser DED/remelting imaging; powder-delivery details not established in retrieved passage | 0.6 mm Al2024 plate | High-energy beam; energy not reported | Not reported | Imaging detector not reported | Not reported | Not reported | Horizontal transmission imaging captured melt-pool and pore-formation dynamics in aluminum; diffraction was not demonstrated in the retrieved report (liu2024revealingmechanismof pages 1-2) | [CITE] [GAP] |


*Table: Facility-organized comparison of operando synchrotron diffraction and imaging during DED, DED-like laser remelting, and selected LPBF benchmarks. It highlights reusable hardware, quantitative performance, model validation, and process/alloy gaps.*

---

## 2. Diamond Light Source — I12 JEEP Beamline and the BAMPR

The most extensive body of combined in-situ X-ray diffraction and imaging during blown-powder laser DED comes from the UCL/University of Birmingham/Rolls-Royce collaboration led by Peter D. Lee and Chu Lun Alex Leung, using the Blown-powder Additive Manufacturing Process Replicator (BAMPR) on Diamond's I12 (JEEP) beamline.

**Chen et al. (2021), Acta Materialia 209, 116777, DOI: 10.1016/j.actamat.2021.116777.** [CITE] [SETUP] [NUMBERS] [NOVELTY-RISK]
- **Process:** Blown-powder DED of multilayer thin walls using an industrial coaxial nozzle.
- **Alloy:** IN718; powder 45–90 µm, median 70 µm, on a 1–2.5 mm thick substrate.
- **Laser:** 200 W, 1070 nm CW Yb-fiber, 1 mm/s traverse, power density up to 6366 W/mm².
- **X-ray (imaging):** ≈53 keV monochromatic, PCO.edge camera at 200 fps (high-resolution, 3.24 µm/pixel) and up to 5000 fps (6.67 µm/pixel) for tracer experiments (chen2021correlativesynchrotronxray pages 5-9, chen2021correlativesynchrotronxray pages 33-36).
- **X-ray (diffraction):** 70 keV monochromatic, 100 × 100 µm² beam, Pilatus 2M CdTe detector collecting full Debye–Scherrer rings in transmission. Each diffraction point required a 6.67 s exposure. The melt-pool region was mapped at 100 µm spacing (chen2021correlativesynchrotronxray pages 9-14, chen2021correlativesynchrotronxray pages 33-36).
- **Key results:** The solidification sequence L → γ → γ + MC → γ + MC + Laves was resolved, with MC carbide formation at ≈1250 °C (chen2021correlativesynchrotronxray pages 9-14, chen2021correlativesynchrotronxray pages 19-23). Phase fractions at 800 °C were ≈98.5 vol% γ, ≈1.5% MC, ≈0.05% Laves. Cooling rates were 150–500 K/s. During cooling, σ_yy reached ≈+100 MPa and σ_xx reached –70 to –100 MPa; post-build residual stresses were compressive (–45 to –125 MPa). No γ′ or γ″ formed, consistent with high cooling rates suppressing precipitation (chen2021correlativesynchrotronxray pages 19-23, chen2021correlativesynchrotronxray pages 14-19).
- **Important caveat:** The 6.67 s diffraction exposure means that phase evolution was mapped spatially across a quasi-steady melt pool, not captured in real-time at a single point. This is a fundamentally different measurement strategy from the sub-second, time-series approach used at CHESS and APS.

**Sinclair et al. (2022), Int. J. Machine Tools and Manufacture 176, 103887, DOI: 10.1016/j.ijmachtools.2022.103887.** [CITE] [SETUP]
- **Alloy:** Ti-6242 on Ti-6246, plus CP-Ti. 53 keV imaging, 200 fps, 200 W laser, 400 µm Gaussian spot, four concentric powder jets with argon carrier gas and an industrial feeder. The study characterized powder sintering, capture and sinter formation, not phase transformations (sinclair2022sinterformationduring pages 2-3).

**Jin et al. (2024), Adv. Eng. Mater. 26, 2301969, DOI: 10.1002/adem.202301969.** [CITE] [CALPHAD] [NOVELTY-RISK]
- **Alloy:** CrMnFeCoNi high-entropy alloy (18.2Cr-17.9Mn-19.5Fe-21.2Ni-bal.Co wt%). 100–200 W, 200 µm laser spot, 1–2.5 mm/s. Four-layer single-track walls deposited using the BAMPR. The study combined CALPHAD thermodynamic calculations and finite-element melt-pool modeling with synchrotron imaging. The validated FE model estimated G and R, but Scheil/equilibrium predictions were not explicitly compared with a measured in-situ phase sequence in the retrieved text (jin2024towardtheequiaxed pages 4-4, jin2024towardtheequiaxed pages 3-3).

Additional BAMPR studies have examined Ti alloy oxidation (Iantaffi et al. 2021), TEMHD melt flow with magnetic fields (Fan et al. 2023), and powder delivery characteristics (Cowley et al. 2026), all using X-ray imaging rather than diffraction (chen2020insituand pages 13-17).

---

## 3. CHESS — FAST Beamline (Cornell)

The Moridi group at Cornell has built a custom blown-powder DED simulator for the FAST beamline, with independent control of the powder nozzle and heating laser (sun2022operandosystemsfor pages 3-3).

**Dass et al. (2023), Commun. Mater. 4, 2023, DOI: 10.1038/s43246-023-00404-0.** [CITE] [SETUP] [NUMBERS]
- **Process:** DED-like laser melting of IN625 powder (45–150 µm).
- **Laser:** 250 W, 500 µm spot, 4.5 mm/s.
- **X-ray:** 61.3 keV transmission, 250 × 250 µm² beam, Mixed Mode Pixel Array Detector (MM-PAD) at 100 Hz (10 ms frames) (dass2023dendriticdeformationmodes pages 6-7).
- **Key results:** The first study to use 2D azimuth-vs-time operando diffraction to track individual dendritic deformation modes during AM solidification — torsion, bending, fragmentation, assimilation and oscillation. Post-solidification oscillation frequencies declined from ≈50 to 17 Hz. Secondary phases including Nb₂C were identified (dass2023dendriticdeformationmodes pages 6-7, dass2023dendriticdeformationmodes pages 5-6). Post-mortem EBSD confirmed intragranular misorientations of 0.45–0.52° (median) from torsion.

**Dass (2020), PhD Thesis, DOI: 10.7298/f59s-yn90.** [SETUP]
- Describes the custom DED simulator in detail: 500 W CW 1070 nm laser, minimum 500 µm spot, stainless-steel chamber with Ar purging at 5 psi, motorized x-y stages. At FAST: 40–70 keV Si(311) monochromator, maximum beam 2 mm × 0.25 mm, 0.0006 energy resolution, MM-PAD detector. Kapton windows with >99% X-ray transparency. Powder feeder intended for future powder-fed experiments (adrita2020fundamentalsofsolidification pages 84-90).

**Wakai et al. (2024), Nat. Commun. (preprint DOI: 10.48550/arxiv.2405.03670).** [CITE] [CALPHAD] [NUMBERS] [NOVELTY-RISK]
- **Alloy:** FeMnCoCr MPEAs (Mn40, Mn45, Mn50 compositions).
- **X-ray:** 61.322 keV, 750 × 750 µm² beam, CdTe Eiger 500k at 100 Hz plus GE 41-RT at 4 Hz (wakai2024harnessingmetastabilityfor pages 10-13).
- **Laser:** 200 W, 4.5 mm/s. Powder-bed-style preparation but DED-like cooling rates.
- **Key results (CALPHAD comparison):** Operando XRD observed bcc-to-fcc solidification for Mn50 but apparently direct fcc for Mn40 and Mn45. Thermo-Calc 2023a with TCHEA6 database predicted bcc-to-fcc for all three compositions via Scheil–Gulliver. The discrepancy was attributed to kinetic effects and the limitations of single-projection XRD (wakai2024harnessingmetastabilityfor pages 8-10). This is one of very few direct Scheil-vs-operando comparisons in the DED literature.

---

## 4. APS — 1-ID-E Beamline (Argonne)

The Tao Sun group has established the most advanced high-energy operando diffraction capability for wire-laser DED.

**Gao et al. (2024), Int. J. Machine Tools and Manufacture 194, 104089, DOI: 10.1016/j.ijmachtools.2023.104089.** [CITE] [SETUP] [NUMBERS] [NOVELTY-RISK]
- **Process:** Coaxial wire-laser DED using a modified commercial Additec µPrinter.
- **Alloy:** IN718 wire (0.9 mm) on IN718 substrate.
- **Laser:** 600 W total from three ≈1 mm diode lasers; 10 mm/s; wire feed 17 mm/s.
- **X-ray:** 100.0 keV from superconducting undulator; diffraction beam 100 µm H × 30 µm V; PILATUS3X-2M CdTe at 250 Hz, 3 ms exposure. Imaging at 80 Hz with 1.172 µm pixel (gao2024anoperandosynchrotron pages 3-6).
- **Key results:** Correlated imaging and diffraction revealed that incompletely melted wire produced solid particle debris (primarily carbides) in the mushy zone, suppressing columnar grain growth. This was the first study to use a commercial DED printhead (Additec µPrinter) on a synchrotron beamline.

**Gao et al. (2025), Nat. Commun. 16, DOI: 10.1038/s41467-025-59988-5.** [CITE] [NUMBERS] [NOVELTY-RISK]
- **Process:** Wire-laser DED of 316L stainless steel at APS 1-ID-E with same µPrinter.
- **X-ray:** 100.0 keV, 100 × 30 µm² beam, PILATUS3X-2M CdTe at 250 Hz.
- **Key results:** Semi-quantitative dislocation density evolution tracked through peak broadening during solidification and subsequent cooling/reheating cycles. Showed that eutectic reactions drive initial dislocation generation. Bulk comparison samples were fabricated on a commercial **Meltio M450** system (six coaxial diode lasers, 40 × 18 × 80 mm³ builds), but the M450 itself was not placed on the beamline (gao2025evolutionofdislocations pages 9-10, gao2025evolutionofdislocations pages 10-11).

**Sun et al. (2026), Nat. Commun. 17, DOI: 10.1038/s41467-026-73647-3.** [CITE] [NOVELTY-RISK]
- Operando total X-ray scattering with rapid pair distribution function (PDF) analysis at APS 1-ID-E during wire-laser DED of IN718. Demonstrated that selective consumption of icosahedral short-range order clusters in the melt produces twinned nuclei and abnormal columnar-to-equiaxed transition.

**Xiong et al. (2024), Mater. Res. Lett. 12, 939–946, DOI: 10.1080/21663831.2024.2404539.** [CITE] [NUMBERS] [NOVELTY-RISK]
- **Alloy:** 304L stainless steel, single-layer laser printing (plate remelting).
- **X-ray:** Diffraction at 250 Hz; beam focused on the melt pool.
- **Key results:** First direct in-situ observation of the peritectic reaction during laser AM: L → primary BCC δ (at ≈104 ms) → FCC γ (one frame later, ≈4 ms after BCC). Three-phase coexistence persisted beyond 200 ms. Interface growth velocity increased from 0.08 to 0.14 m/s, and peak cooling rate was 2.39 × 10⁴ K/s (xiong2024revealinginsituphase pages 5-7, xiong2024revealinginsituphase pages 3-5, xiong2024revealinginsituphase pages 7-9).

## 5. APS — 32-ID-B Beamline (Imaging Only, No Diffraction)

**Wolff et al. (2021), JOM 73, 189–200, DOI: 10.1007/s11837-020-04469-x.** [CITE] [SETUP] [NUMBERS]
- Two purpose-built powder-DED rigs for high-speed imaging (not diffraction): a low-flow electrostatic system and an industrial-flow pneumatic system (50–600 mg/s). Ti-6Al-4V. Polychromatic beam centered ≈24 keV, 100 µm LuAG:Ce scintillator, 30,000 fps (low-flow) and 80,000 fps (high-flow) (wolff2021insituobservationsof pages 4-6).

**Webster et al. (2022), Rev. Sci. Instrum. 93, 023701, DOI: 10.1063/5.0077140.** [CITE] [SETUP] [GAP]
- High-throughput multi-layer blown-powder DED with angled nozzle, up to 500 W, 50–500 mm/s. Imaging only; no diffraction demonstrated. This setup could in principle be paired with a diffraction detector (webster2022highthroughputinsitu pages 1-2).

---

## 6. PSI / Swiss Light Source (SLS)

**Kenel et al. (2017), Sci. Rep. 7, DOI: 10.1038/s41598-017-16760-0.** [CITE] [SETUP] [NUMBERS] [NOVELTY-RISK]
- **Process:** Cyclic laser melting/remelting of a small Ti-6Al-4V specimen on a Cu heat-sink tip — not true DED (no powder delivery) but designed to replicate DED-like thermal cycles.
- **Beamline:** SLS microXAS.
- **X-ray:** 17.3 keV, micro-focused beam, EIGER × 1M (1030 × 1065 pixels) at 1 kHz (0.99 ms exposure) in transmission (kenel2017insituinvestigation pages 2-3, li2020insituand pages 2-3).
- **Key results:** Repeated β ↔ α′ transformation tracked in real time. Martensite start temperature estimated as 923 K from β-phase lattice strain. β-transus measured as 1267 K. Cooling rate ≈4500 K/s, solidification-front velocity 10.3 mm/s, melt undercooling 37 K (kenel2017insituinvestigation pages 1-2, li2020insituand pages 6-8, kenel2017insituinvestigation pages 6-8). The 1 kHz acquisition rate is among the fastest for diffraction in this field.

**Hocine et al. (2020), Addit. Manuf. 34, 101194, DOI: 10.1016/j.addma.2020.101194.** [CITE] [SETUP] (LPBF, not DED — but informs DED chamber design)
- **MiniSLM** device for LPBF. 12 keV, reflection geometry at 15° tilt, in-house EIGER (500k pixels) at 20 kHz with 45 µs exposure. Demonstrated α′ ↔ β tracking in Ti-6Al-4V and liquid melt-pool diffuse scattering. The compact chamber design (130 × 135 × 34 mm³, glassy-carbon X-ray windows, inert gas, powder-coating mechanism) is directly relevant to designing a DED-compatible chamber (hocine2020aminiaturizedselective pages 4-6, hocine2020aminiaturizedselective pages 1-2).

**Özsoy et al. (2025), Virtual Phys. Prototyp. 20, DOI: 10.1080/17452759.2025.2526798.** [CITE] [CALPHAD] [NUMBERS]
- Used MiniSLM at SLS MS beamline (16.2 keV, 150 × 80 µm² beam, Eiger1M, 20 kHz) and also at **DESY PETRA III P21.2** (52 keV, 150 × 30 µm², two Eiger1M detectors, 4 kHz) for operando XRD of CuCrZr on 316L steel. Thermo-Calc identified FCC-Cu and FCC-Fe phases. The P21.2 experiment involved 100 repeated laser remelts without powder — a remelting study, not blown-powder DED (ozsoy2025deconvolutingcrackingmechanisms pages 4-5, ozsoy2025deconvolutingcrackingmechanisms pages 5-7).

---

## 7. DESY / PETRA III

**Krohmer et al. (2022), Rev. Sci. Instrum. 93, 065104, DOI: 10.1063/5.0077105.** [CITE] [SETUP] (LPBF only)
- HEMS beamline, 50–200 keV capability (max 5 × 10¹² photons/s at 100 keV), Pilatus3 X CdTe 2M and XRD1621 detectors. IN625 at 20 Hz, 700 × 70 µm² gauge volume; also CMSX-4 and γ-TiAl. Heavy-duty hexapod alignment, TTL synchronization (krohmer2022revealingdynamicprocesses pages 4-5).

**Silveira et al. (2023), Addit. Manuf. 63, 103408, DOI: 10.1016/j.addma.2023.103408.** [CITE] [GAP]
- Microstructure evolution during laser DED of tool steel by in-situ synchrotron X-ray diffraction at PETRA III. The full paper was not accessible to retrieve quantitative details (unobtainable). This is one of the very few true blown-powder DED diffraction studies at DESY.

---

## 8. Beijing Synchrotron Radiation Facility (BSRF) — 3W1

**Zhang et al. (2023), Nat. Commun. 14, DOI: 10.1038/s41467-023-38727-8.** [CITE] [SETUP] [NUMBERS]
- **Process:** Laser remelting of a 0.8 mm Ni-based single-crystal superalloy plate (not blown-powder DED).
- **X-ray:** White-beam (polychromatic) Laue diffraction in transmission, 100 × 100 µm² beam defined by a single-crystal tungsten pinhole, EIGER X 1M at 200 Hz (5 ms exposure), 90.67 mm sample-to-detector distance (zhang2023insituobservation pages 8-9, zhang2023insituobservation pages 2-3).
- **Laser:** 266 W, 0.02 m/s, 800 µm spot, 2 mm track.
- **Key results:** Crystal rocking and rotation tracked during solidification; stray-grain formation mechanisms identified through Laue spot splitting and broadening.

**Liu et al. (2024, preprint), DOI: 10.48550/arxiv.2404.06853.** [CITE] [GAP]
- Synchrotron imaging (not diffraction) of laser DED of Al2024 at BSRF 3W1. Captured pore formation dynamics (liu2024revealingmechanismof pages 1-2). No diffraction was demonstrated for Al alloys.

---

## 9. Other Facilities

**NSLS-II, SSRL, ALS, CLS, SPring-8, ESRF:** No published in-situ DED diffraction studies were identified at these facilities in the accessible literature. The 2026 Cowley et al. paper describing a second-generation BAMPR (DOI: 10.1016/j.matdes.2026.115495, unobtainable) lists Alexander Rack (ESRF) as a co-author, suggesting ESRF imaging may have contributed, but no standalone ESRF DED diffraction study was found. The absence of published DED-synchrotron work at these major facilities represents a gap.

---

## 10. Studies Comparing Measured Phase Sequences with CALPHAD/Scheil or Melt-Pool Models

Only a handful of studies have made direct comparisons: [CALPHAD]

1. **Wakai et al. (2024):** Compared operando XRD solidification pathways in FeMnCoCr MPEAs with Thermo-Calc 2023a/TCHEA6 Scheil–Gulliver predictions. Scheil predicted bcc-to-fcc for all compositions; operando XRD observed bcc-to-fcc only for Mn50, exposing kinetic limitations of equilibrium-based Scheil at AM cooling rates (wakai2024harnessingmetastabilityfor pages 8-10).

2. **Jin et al. (2024):** Combined CALPHAD phase-diagram calculations with FE melt-pool thermal modeling for CrMnFeCoNi HEA DED. Validated FE-predicted cooling rates against measured primary dendrite spacing from synchrotron-informed melt-pool dimensions (jin2024towardtheequiaxed pages 3-3).

3. **Özsoy et al. (2025):** Used Thermo-Calc to predict phase stability in Fe–Cu–Cr–Ni–Mo–Mn–Si mixtures, validated against operando FCC-Cu and FCC-Fe peak evolution during laser processing of CuCrZr on 316L (ozsoy2025deconvolutingcrackingmechanisms pages 5-7).

No study was found that explicitly compared a Thermo-Calc Additive Manufacturing Module steady-state or transient melt-pool model prediction with in-situ synchrotron DED diffraction data.

---

## 11. Commercial DED Machines or Heads on Synchrotron Beamlines

The only identified commercial DED system adapted for synchrotron use is the **Additec µPrinter**, a compact coaxial wire-laser DED system modified by the Tao Sun group for the APS 1-ID-E beamline (gao2024anoperandosynchrotron pages 3-6, gao2025evolutionofdislocations pages 9-10). It has three coaxial diode lasers and was used for both IN718 and 316L wire-DED. The same group used a commercial **Meltio M450** to fabricate bulk comparison samples, but the M450 was not itself placed on the beamline (gao2025evolutionofdislocations pages 9-10).

**No InssTek, FormAlloy, Optomec, DMG MORI, BeAM, or Meltio head has been used on a synchrotron beamline for in-situ characterization.** All other setups are purpose-built process replicators (BAMPR at Diamond, custom rigs at CHESS and APS 32-ID, Kenel's diode-laser tip at PSI, MiniSLM at PSI). This represents a significant gap — particularly for compact blown-powder DED heads that could fit in a beamline hutch.

---

## 12. Contrast with In-Situ LPBF Work

The LPBF in-situ synchrotron literature is substantially larger and more mature. Key contrasts with DED:

- **PSI MiniSLM** achieves 20 kHz diffraction at 12 keV in reflection geometry — far faster than any DED diffraction study (hocine2020aminiaturizedselective pages 4-6). However, the 12 keV energy limits penetration; DED's thicker tracks (1–3 mm) require ≥50 keV for transmission geometry.
- **DESY PETRA III LPBF** (Krohmer et al.) achieves 20 Hz with 50–200 keV, suitable for high-energy transmission through thicker samples (krohmer2022revealingdynamicprocesses pages 4-5).
- **APS 32-ID** LPBF imaging reaches 50,000+ fps for keyhole and spatter dynamics — DED imaging at 32-ID reaches 80,000 fps, comparable, but no DED diffraction has been demonstrated at 32-ID (wolff2021insituobservationsof pages 4-6).
- LPBF setups benefit from simpler powder containment and no need for a powder feeder or carrier gas, which complicate beamline integration for DED.

---

## 13. Gaps Relevant to the Proposed Campaign

**[GAP] Cu alloys for marine use:** No in-situ synchrotron DED study of nickel-aluminum bronze, Cu-Ni 90-10/70-30, or any Cu marine alloy was found. The only Cu-related work involves CuCrZr processed by LPBF/remelting at PSI (ozsoy2025deconvolutingcrackingmechanisms pages 4-5).

**[GAP] Aluminum alloys for AM:** Only Al2024 imaging (no diffraction) at BSRF was found (liu2024revealingmechanismof pages 1-2). No in-situ synchrotron DED study of AlSi10Mg, Al-Mn-Cr-Zr, Al-Ce, or Al-Ni exists. These alloys are almost entirely unstudied by operando DED diffraction.

**[GAP] Blown-powder DED diffraction at APS:** All APS diffraction work uses wire-laser DED. The blown-powder imaging rigs at 32-ID lack diffraction detectors.

**[GAP] Compact commercial DED heads on beamlines:** Only the Additec µPrinter (wire-laser) has been used. No blown-powder commercial head has been adapted.

**[GAP] CALPHAD/AM-module validation:** No study has compared Thermo-Calc's AM Module (steady-state or transient melt-pool models) against operando DED diffraction data.

---

## Top 5 Things the Team Should Know

**1. The Diamond BAMPR is the closest precedent for what you plan to do**, but its diffraction was spatial-mapping at 6.67 s/point (quasi-steady-state), not true time-resolved. The CHESS and APS 1-ID approaches (100–250 Hz time-series at 61–100 keV) deliver genuine time-resolved solidification dynamics and are the setups to emulate for single-track DED diffraction (chen2021correlativesynchrotronxray pages 9-14, dass2023dendriticdeformationmodes pages 6-7, gao2024anoperandosynchrotron pages 3-6).

**2. No one has done operando synchrotron DED diffraction on Cu alloys or Al alloys.** Both alloy families represent completely open territory. For Al alloys, the low X-ray absorption is favorable but weak scattering from light elements may require longer exposures or higher flux. For Cu-Ni alloys, the moderate absorption at 60–100 keV is tractable for 1–2 mm tracks (liu2024revealingmechanismof pages 1-2).

**3. CALPHAD/Scheil-vs-operando comparisons exist but are few and show significant discrepancies.** Wakai et al.'s comparison of Thermo-Calc Scheil with operando FeMnCoCr diffraction showed that Scheil overpredicts BCC formation at low Mn, likely because Scheil assumes local equilibrium at the solid-liquid interface and ignores the very high and variable solidification rates in AM. This is exactly the type of validation the proposed campaign should target (wakai2024harnessingmetastabilityfor pages 8-10).

**4. No compact commercial blown-powder DED head (InssTek MX-Lab class) has been used on a beamline.** The only commercial system adapted is the Additec µPrinter for wire DED. Adapting an InssTek or FormAlloy head for a beamline would be novel and publishable in its own right, but requires solving powder containment, shielding gas, and laser safety in a hutch.

**5. For planning beamtime, target a high-energy beamline (≥60 keV) with a CdTe photon-counting detector (Pilatus or Eiger) for ≥100 Hz diffraction.** The APS 1-ID-E configuration (100 keV, 100 × 30 µm² beam, PILATUS3X-2M CdTe at 250 Hz) represents the current gold standard for time-resolved DED diffraction (gao2024anoperandosynchrotron pages 3-6, gao2025evolutionofdislocations pages 10-11). CHESS FAST (61 keV, MM-PAD/Eiger at 100 Hz) is a proven alternative. For US-based proposals, APS-U and CHESS are the primary options; for UK access, Diamond I12 with the BAMPR has the most established DED infrastructure.

References

1. (chen2021correlativesynchrotronxray pages 9-14): Yunhui Chen, Samuel J. Clark, David M. Collins, Sebastian Marussi, Simon A. Hunt, Danielle M. Fenech, Thomas Connolley, Robert C. Atwood, Oxana V. Magdysyuk, Gavin J. Baxter, Martyn A. Jones, Chu Lun Alex Leung, and Peter D. Lee. Correlative synchrotron x-ray imaging and diffraction of directed energy deposition additive manufacturing. May 2021. URL: https://doi.org/10.1016/j.actamat.2021.116777, doi:10.1016/j.actamat.2021.116777. This article has 131 citations and is from a highest quality peer-reviewed journal.

2. (chen2021correlativesynchrotronxray pages 19-23): Yunhui Chen, Samuel J. Clark, David M. Collins, Sebastian Marussi, Simon A. Hunt, Danielle M. Fenech, Thomas Connolley, Robert C. Atwood, Oxana V. Magdysyuk, Gavin J. Baxter, Martyn A. Jones, Chu Lun Alex Leung, and Peter D. Lee. Correlative synchrotron x-ray imaging and diffraction of directed energy deposition additive manufacturing. May 2021. URL: https://doi.org/10.1016/j.actamat.2021.116777, doi:10.1016/j.actamat.2021.116777. This article has 131 citations and is from a highest quality peer-reviewed journal.

3. (chen2021correlativesynchrotronxray pages 14-19): Yunhui Chen, Samuel J. Clark, David M. Collins, Sebastian Marussi, Simon A. Hunt, Danielle M. Fenech, Thomas Connolley, Robert C. Atwood, Oxana V. Magdysyuk, Gavin J. Baxter, Martyn A. Jones, Chu Lun Alex Leung, and Peter D. Lee. Correlative synchrotron x-ray imaging and diffraction of directed energy deposition additive manufacturing. May 2021. URL: https://doi.org/10.1016/j.actamat.2021.116777, doi:10.1016/j.actamat.2021.116777. This article has 131 citations and is from a highest quality peer-reviewed journal.

4. (chen2021correlativesynchrotronxray pages 33-36): Yunhui Chen, Samuel J. Clark, David M. Collins, Sebastian Marussi, Simon A. Hunt, Danielle M. Fenech, Thomas Connolley, Robert C. Atwood, Oxana V. Magdysyuk, Gavin J. Baxter, Martyn A. Jones, Chu Lun Alex Leung, and Peter D. Lee. Correlative synchrotron x-ray imaging and diffraction of directed energy deposition additive manufacturing. May 2021. URL: https://doi.org/10.1016/j.actamat.2021.116777, doi:10.1016/j.actamat.2021.116777. This article has 131 citations and is from a highest quality peer-reviewed journal.

5. (sinclair2022sinterformationduring pages 2-3): Lorna Sinclair, Samuel J. Clark, Yunhui Chen, Sebastian Marussi, Saurabh Shah, Oxana V. Magdysyuk, Robert C. Atwood, Gavin J. Baxter, Martyn Jones, D. Graham McCartney, Chu Lun Alex Leung, and Peter D. Lee. Sinter formation during directed energy deposition of titanium alloy powders. International Journal of Machine Tools and Manufacture, 176:103887, May 2022. URL: https://doi.org/10.1016/j.ijmachtools.2022.103887, doi:10.1016/j.ijmachtools.2022.103887. This article has 35 citations and is from a highest quality peer-reviewed journal.

6. (jin2024towardtheequiaxed pages 4-4): Min-Seok Jin, Yunhui Chen, Bogdan Dovgyy, Peter Lee, and Minh-Son Pham. Toward the equiaxed grain microstructure in crmnfeconi high‐entropy alloy fabricated by directed‐energy deposition. Advanced Engineering Materials, Jul 2024. URL: https://doi.org/10.1002/adem.202301969, doi:10.1002/adem.202301969. This article has 15 citations and is from a peer-reviewed journal.

7. (jin2024towardtheequiaxed pages 3-3): Min-Seok Jin, Yunhui Chen, Bogdan Dovgyy, Peter Lee, and Minh-Son Pham. Toward the equiaxed grain microstructure in crmnfeconi high‐entropy alloy fabricated by directed‐energy deposition. Advanced Engineering Materials, Jul 2024. URL: https://doi.org/10.1002/adem.202301969, doi:10.1002/adem.202301969. This article has 15 citations and is from a peer-reviewed journal.

8. (dass2023dendriticdeformationmodes pages 6-7): Adrita Dass, Chenxi Tian, Darren C. Pagan, and Atieh Moridi. Dendritic deformation modes in additive manufacturing revealed by operando x-ray diffraction. Communications Materials, Oct 2023. URL: https://doi.org/10.1038/s43246-023-00404-0, doi:10.1038/s43246-023-00404-0. This article has 14 citations and is from a peer-reviewed journal.

9. (dass2023dendriticdeformationmodes pages 2-5): Adrita Dass, Chenxi Tian, Darren C. Pagan, and Atieh Moridi. Dendritic deformation modes in additive manufacturing revealed by operando x-ray diffraction. Communications Materials, Oct 2023. URL: https://doi.org/10.1038/s43246-023-00404-0, doi:10.1038/s43246-023-00404-0. This article has 14 citations and is from a peer-reviewed journal.

10. (dass2023dendriticdeformationmodes pages 5-6): Adrita Dass, Chenxi Tian, Darren C. Pagan, and Atieh Moridi. Dendritic deformation modes in additive manufacturing revealed by operando x-ray diffraction. Communications Materials, Oct 2023. URL: https://doi.org/10.1038/s43246-023-00404-0, doi:10.1038/s43246-023-00404-0. This article has 14 citations and is from a peer-reviewed journal.

11. (wakai2024harnessingmetastabilityfor pages 10-13): Akane Wakai, Jenniffer Bustillos, Noah Sargent, Jamesa Stokes, Wei Xiong, Timothy M. Smith, and Atieh Moridi. Harnessing metastability for grain size control in multiprincipal element alloys during additive manufacturing. Nature Communications, May 2024. URL: https://doi.org/10.48550/arxiv.2405.03670, doi:10.48550/arxiv.2405.03670. This article has 31 citations and is from a highest quality peer-reviewed journal.

12. (wakai2024harnessingmetastabilityfor pages 8-10): Akane Wakai, Jenniffer Bustillos, Noah Sargent, Jamesa Stokes, Wei Xiong, Timothy M. Smith, and Atieh Moridi. Harnessing metastability for grain size control in multiprincipal element alloys during additive manufacturing. Nature Communications, May 2024. URL: https://doi.org/10.48550/arxiv.2405.03670, doi:10.48550/arxiv.2405.03670. This article has 31 citations and is from a highest quality peer-reviewed journal.

13. (gao2024anoperandosynchrotron pages 3-6): Lin Gao, Andrew C. Chuang, Peter Kenesei, Zhongshu Ren, Lilly Balderson, and Tao Sun. An operando synchrotron study on the effect of wire melting state on solidification microstructures of inconel 718 in wire-laser directed energy deposition. International Journal of Machine Tools and Manufacture, 194:104089, Jan 2024. URL: https://doi.org/10.1016/j.ijmachtools.2023.104089, doi:10.1016/j.ijmachtools.2023.104089. This article has 58 citations and is from a highest quality peer-reviewed journal.

14. (gao2025evolutionofdislocations pages 9-10): Lin Gao, Yan Chen, Xuan Zhang, Sean R. Agnew, Andrew C. Chuang, and Tao Sun. Evolution of dislocations during the rapid solidification in additive manufacturing. Nature Communications, May 2025. URL: https://doi.org/10.1038/s41467-025-59988-5, doi:10.1038/s41467-025-59988-5. This article has 119 citations and is from a highest quality peer-reviewed journal.

15. (gao2025evolutionofdislocations pages 10-11): Lin Gao, Yan Chen, Xuan Zhang, Sean R. Agnew, Andrew C. Chuang, and Tao Sun. Evolution of dislocations during the rapid solidification in additive manufacturing. Nature Communications, May 2025. URL: https://doi.org/10.1038/s41467-025-59988-5, doi:10.1038/s41467-025-59988-5. This article has 119 citations and is from a highest quality peer-reviewed journal.

16. (xiong2024revealinginsituphase pages 5-7): Lianghua Xiong, Shuya Zhang, Cang Zhao, Niranjan Parab, Tao Sun, Andrew Chihpin Chuang, Kamel Fezzaa, Anping Dong, and Baode Sun. Revealing in-situ phase transition during laser additive manufacturing via high-speed synchrotron x-ray diffraction and imaging. Materials Research Letters, 12:939-946, Sep 2024. URL: https://doi.org/10.1080/21663831.2024.2404539, doi:10.1080/21663831.2024.2404539. This article has 9 citations and is from a peer-reviewed journal.

17. (xiong2024revealinginsituphase pages 3-5): Lianghua Xiong, Shuya Zhang, Cang Zhao, Niranjan Parab, Tao Sun, Andrew Chihpin Chuang, Kamel Fezzaa, Anping Dong, and Baode Sun. Revealing in-situ phase transition during laser additive manufacturing via high-speed synchrotron x-ray diffraction and imaging. Materials Research Letters, 12:939-946, Sep 2024. URL: https://doi.org/10.1080/21663831.2024.2404539, doi:10.1080/21663831.2024.2404539. This article has 9 citations and is from a peer-reviewed journal.

18. (xiong2024revealinginsituphase pages 7-9): Lianghua Xiong, Shuya Zhang, Cang Zhao, Niranjan Parab, Tao Sun, Andrew Chihpin Chuang, Kamel Fezzaa, Anping Dong, and Baode Sun. Revealing in-situ phase transition during laser additive manufacturing via high-speed synchrotron x-ray diffraction and imaging. Materials Research Letters, 12:939-946, Sep 2024. URL: https://doi.org/10.1080/21663831.2024.2404539, doi:10.1080/21663831.2024.2404539. This article has 9 citations and is from a peer-reviewed journal.

19. (xiong2024revealinginsituphase pages 1-3): Lianghua Xiong, Shuya Zhang, Cang Zhao, Niranjan Parab, Tao Sun, Andrew Chihpin Chuang, Kamel Fezzaa, Anping Dong, and Baode Sun. Revealing in-situ phase transition during laser additive manufacturing via high-speed synchrotron x-ray diffraction and imaging. Materials Research Letters, 12:939-946, Sep 2024. URL: https://doi.org/10.1080/21663831.2024.2404539, doi:10.1080/21663831.2024.2404539. This article has 9 citations and is from a peer-reviewed journal.

20. (wolff2021insituobservationsof pages 4-6): Sarah J. Wolff, Samantha Webster, Niranjan D. Parab, Benjamin Aronson, Benjamin Gould, Aaron Greco, and Tao Sun. In-situ observations of directed energy deposition additive manufacturing using high-speed x-ray imaging. JOM, 73:189-200, Nov 2020. URL: https://doi.org/10.1007/s11837-020-04469-x, doi:10.1007/s11837-020-04469-x. This article has 112 citations and is from a peer-reviewed journal.

21. (wolff2021insituobservationsof pages 1-4): Sarah J. Wolff, Samantha Webster, Niranjan D. Parab, Benjamin Aronson, Benjamin Gould, Aaron Greco, and Tao Sun. In-situ observations of directed energy deposition additive manufacturing using high-speed x-ray imaging. JOM, 73:189-200, Nov 2020. URL: https://doi.org/10.1007/s11837-020-04469-x, doi:10.1007/s11837-020-04469-x. This article has 112 citations and is from a peer-reviewed journal.

22. (webster2022highthroughputinsitu pages 1-2): Samantha Webster, Marco Giovannini, Yi Shi, Nicolas Martinez-Prieto, Kamel Fezzaa, Tao Sun, Kornel Ehmann, and Jian Cao. High-throughput, in situ imaging of multi-layer powder-blown directed energy deposition with angled nozzle. The Review of scientific instruments, 93 2:023701, Feb 2022. URL: https://doi.org/10.1063/5.0077140, doi:10.1063/5.0077140. This article has 5 citations.

23. (kenel2017insituinvestigation pages 1-2): C. Kenel, Daniel Grolimund, Xiaoshuang Li, Ezequiel Panepucci, V. Samson, D. F. Sanchez, Federica Marone, and C. Leinenbach. In situ investigation of phase transformations in ti-6al-4v under additive manufacturing conditions combining laser melting and high-speed micro-x-ray diffraction. Scientific Reports, Nov 2017. URL: https://doi.org/10.1038/s41598-017-16760-0, doi:10.1038/s41598-017-16760-0. This article has 174 citations and is from a peer-reviewed journal.

24. (kenel2017insituinvestigation pages 2-3): C. Kenel, Daniel Grolimund, Xiaoshuang Li, Ezequiel Panepucci, V. Samson, D. F. Sanchez, Federica Marone, and C. Leinenbach. In situ investigation of phase transformations in ti-6al-4v under additive manufacturing conditions combining laser melting and high-speed micro-x-ray diffraction. Scientific Reports, Nov 2017. URL: https://doi.org/10.1038/s41598-017-16760-0, doi:10.1038/s41598-017-16760-0. This article has 174 citations and is from a peer-reviewed journal.

25. (li2020insituand pages 2-3): Xiaoshuang Li, Kai Zweiacker, Daniel Grolimund, Dario Ferreira Sanchez, Adriaan B. Spierings, Christian Leinenbach, and Konrad Wegener. In situ and ex situ characterization of the microstructure formation in ni-cr-si alloys during rapid solidification—toward alloy design for laser additive manufacturing. Materials, 13:2192, May 2020. URL: https://doi.org/10.3390/ma13092192, doi:10.3390/ma13092192. This article has 8 citations.

26. (li2020insituand pages 6-8): Xiaoshuang Li, Kai Zweiacker, Daniel Grolimund, Dario Ferreira Sanchez, Adriaan B. Spierings, Christian Leinenbach, and Konrad Wegener. In situ and ex situ characterization of the microstructure formation in ni-cr-si alloys during rapid solidification—toward alloy design for laser additive manufacturing. Materials, 13:2192, May 2020. URL: https://doi.org/10.3390/ma13092192, doi:10.3390/ma13092192. This article has 8 citations.

27. (kenel2017insituinvestigation pages 5-6): C. Kenel, Daniel Grolimund, Xiaoshuang Li, Ezequiel Panepucci, V. Samson, D. F. Sanchez, Federica Marone, and C. Leinenbach. In situ investigation of phase transformations in ti-6al-4v under additive manufacturing conditions combining laser melting and high-speed micro-x-ray diffraction. Scientific Reports, Nov 2017. URL: https://doi.org/10.1038/s41598-017-16760-0, doi:10.1038/s41598-017-16760-0. This article has 174 citations and is from a peer-reviewed journal.

28. (hocine2020aminiaturizedselective pages 4-6): Samy Hocine, Steven Van Petegem, Ulrich Frommherz, Gemma Tinti, Nicola Casati, Daniel Grolimund, and Helena Van Swygenhoven. A miniaturized selective laser melting device for operando x-ray diffraction studies. Additive manufacturing, 34:101194, Aug 2020. URL: https://doi.org/10.1016/j.addma.2020.101194, doi:10.1016/j.addma.2020.101194. This article has 86 citations and is from a highest quality peer-reviewed journal.

29. (hocine2020aminiaturizedselective pages 1-2): Samy Hocine, Steven Van Petegem, Ulrich Frommherz, Gemma Tinti, Nicola Casati, Daniel Grolimund, and Helena Van Swygenhoven. A miniaturized selective laser melting device for operando x-ray diffraction studies. Additive manufacturing, 34:101194, Aug 2020. URL: https://doi.org/10.1016/j.addma.2020.101194, doi:10.1016/j.addma.2020.101194. This article has 86 citations and is from a highest quality peer-reviewed journal.

30. (krohmer2022revealingdynamicprocesses pages 1-3): Erwin Krohmer, Felix Schmeiser, Benjamin Wahlmann, Jan Rosigkeit, Gloria Graf, Petra Spoerk-Erdely, Helmut Clemens, Peter Staron, Carolin Koerner, Walter Reimers, and Eckart Uhlmann. Revealing dynamic processes in laser powder bed fusion with in situ x-ray diffraction at petra iii. The Review of scientific instruments, 93 6:065104, Jun 2022. URL: https://doi.org/10.1063/5.0077105, doi:10.1063/5.0077105. This article has 18 citations.

31. (ozsoy2025deconvolutingcrackingmechanisms pages 4-5): Andaç Özsoy, William A. Hearn, Steve Gaudez, Rijuta Jeswani, Yunhui Chen, Alexander Rack, Zoltan Hegedüs, Nicola Casati, Roland E. Logé, and Steven Van Petegem. Deconvoluting cracking mechanisms in fusion processing of steel-copper multi-materials via operando x-ray characterisation. Virtual and Physical Prototyping, Jul 2025. URL: https://doi.org/10.1080/17452759.2025.2526798, doi:10.1080/17452759.2025.2526798. This article has 7 citations and is from a peer-reviewed journal.

32. (ozsoy2025deconvolutingcrackingmechanisms pages 5-7): Andaç Özsoy, William A. Hearn, Steve Gaudez, Rijuta Jeswani, Yunhui Chen, Alexander Rack, Zoltan Hegedüs, Nicola Casati, Roland E. Logé, and Steven Van Petegem. Deconvoluting cracking mechanisms in fusion processing of steel-copper multi-materials via operando x-ray characterisation. Virtual and Physical Prototyping, Jul 2025. URL: https://doi.org/10.1080/17452759.2025.2526798, doi:10.1080/17452759.2025.2526798. This article has 7 citations and is from a peer-reviewed journal.

33. (krohmer2022revealingdynamicprocesses pages 4-5): Erwin Krohmer, Felix Schmeiser, Benjamin Wahlmann, Jan Rosigkeit, Gloria Graf, Petra Spoerk-Erdely, Helmut Clemens, Peter Staron, Carolin Koerner, Walter Reimers, and Eckart Uhlmann. Revealing dynamic processes in laser powder bed fusion with in situ x-ray diffraction at petra iii. The Review of scientific instruments, 93 6:065104, Jun 2022. URL: https://doi.org/10.1063/5.0077105, doi:10.1063/5.0077105. This article has 18 citations.

34. (zhang2023insituobservation pages 8-9): Dongsheng Zhang, Wei Liu, Yuxiao Li, Darui Sun, Yu Wu, Shengnian Luo, Sen Chen, Ye Tao, and Bingbing Zhang. In situ observation of crystal rotation in ni-based superalloy during additive manufacturing process. Nature Communications, May 2023. URL: https://doi.org/10.1038/s41467-023-38727-8, doi:10.1038/s41467-023-38727-8. This article has 68 citations and is from a highest quality peer-reviewed journal.

35. (zhang2023insituobservation pages 2-3): Dongsheng Zhang, Wei Liu, Yuxiao Li, Darui Sun, Yu Wu, Shengnian Luo, Sen Chen, Ye Tao, and Bingbing Zhang. In situ observation of crystal rotation in ni-based superalloy during additive manufacturing process. Nature Communications, May 2023. URL: https://doi.org/10.1038/s41467-023-38727-8, doi:10.1038/s41467-023-38727-8. This article has 68 citations and is from a highest quality peer-reviewed journal.

36. (zhang2023insituobservation pages 1-2): Dongsheng Zhang, Wei Liu, Yuxiao Li, Darui Sun, Yu Wu, Shengnian Luo, Sen Chen, Ye Tao, and Bingbing Zhang. In situ observation of crystal rotation in ni-based superalloy during additive manufacturing process. Nature Communications, May 2023. URL: https://doi.org/10.1038/s41467-023-38727-8, doi:10.1038/s41467-023-38727-8. This article has 68 citations and is from a highest quality peer-reviewed journal.

37. (liu2024revealingmechanismof pages 1-2): Wei Liu, Yuxiao Li, Chunxia Yao, Dongsheng Zhang, Darui Sun, Sen Chen, Yu Wu, Jun Wang, Lei Lud, Sheng-Nian Luo, Ye Tao, and Bingbing Zhang. Revealing mechanism of pore defect formation in laser directed energy deposition of aluminum alloy via in-situ synchrotron x-ray imaging. Jan 2024. URL: https://doi.org/10.48550/arxiv.2404.06853, doi:10.48550/arxiv.2404.06853. This article has 6 citations.

38. (chen2021correlativesynchrotronxray pages 5-9): Yunhui Chen, Samuel J. Clark, David M. Collins, Sebastian Marussi, Simon A. Hunt, Danielle M. Fenech, Thomas Connolley, Robert C. Atwood, Oxana V. Magdysyuk, Gavin J. Baxter, Martyn A. Jones, Chu Lun Alex Leung, and Peter D. Lee. Correlative synchrotron x-ray imaging and diffraction of directed energy deposition additive manufacturing. May 2021. URL: https://doi.org/10.1016/j.actamat.2021.116777, doi:10.1016/j.actamat.2021.116777. This article has 131 citations and is from a highest quality peer-reviewed journal.

39. (chen2020insituand pages 13-17): Yunhui Chen, Samuel J. Clark, Lorna Sinclair, Chu Lun Alex Leung, Sebastian Marussi, Thomas Connolley, Oxana V. Magdysyuk, Robert C. Atwood, Gavin J. Baxter, Martyn A. Jones, David G. McCartney, Iain Todd, and Peter D. Lee. In situ and operando x-ray imaging of directed energy deposition additive manufacturing. Preprint, Jan 2020. URL: https://doi.org/10.48550/arxiv.2006.09087, doi:10.48550/arxiv.2006.09087. This article has 22 citations.

40. (sun2022operandosystemsfor pages 3-3): Tao Sun. Operando systems for synchrotron studies of additive manufacturing processes. The Review of scientific instruments, 93 11:111601, Nov 2022. URL: https://doi.org/10.1063/5.0131804, doi:10.1063/5.0131804. This article has 6 citations.

41. (adrita2020fundamentalsofsolidification pages 84-90): Adrita Dass. Fundamentals of solidification in directed energy deposition type additive manufacturing of inconel 625. Text, Jan 2020. URL: https://doi.org/10.7298/f59s-yn90, doi:10.7298/f59s-yn90. This article has 5 citations and is from a peer-reviewed journal.

42. (kenel2017insituinvestigation pages 6-8): C. Kenel, Daniel Grolimund, Xiaoshuang Li, Ezequiel Panepucci, V. Samson, D. F. Sanchez, Federica Marone, and C. Leinenbach. In situ investigation of phase transformations in ti-6al-4v under additive manufacturing conditions combining laser melting and high-speed micro-x-ray diffraction. Scientific Reports, Nov 2017. URL: https://doi.org/10.1038/s41598-017-16760-0, doi:10.1038/s41598-017-16760-0. This article has 174 citations and is from a peer-reviewed journal.
